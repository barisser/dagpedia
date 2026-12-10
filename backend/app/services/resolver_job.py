"""
Dependency Resolution Cleanup Job:
Processes a batch of `unsatisfied` ConceptNodes, resolves their immediate
1-step prerequisites (reusing existing DAG nodes to prevent duplicates),
marks newly created prerequisite nodes as `unsatisfied` (unless Lv.1 roots),
and flips the processed nodes to `satisfied`.
"""

import re
from typing import Any

from sqlalchemy.orm import Session

from app.models import ConceptEdge, ConceptNode
from app.services.ai_provider import get_provider_status
from app.services.dag_rules import (
    DAG_RULES_PROMPT_BLOCK,
    audit_pedagogical_rules,
    prune_redundant_shortcuts,
)
from app.services.graph_engine import load_graph_from_db, slugify, would_create_cycle
from app.services.manuscript_ingest import _call_llm_json


RESOLVE_UNSATISFIED_PROMPT = f"""You are running a Dependency Resolution Cleanup Job for LearnGraph's universal academic DAG.

{DAG_RULES_PROMPT_BLOCK}

TASK:
For each UNSATISFIED concept node listed below, determine its **COMPLETE set of immediate 1-step prerequisites** so that a learner who has mastered those prerequisites (and their transitive dependencies) has EVERYTHING needed to learn this concept without any missing link or insurmountable leap!

STRICT ENFORCEMENT RULES FOR CLEANUP:
1. FEASIBLE LEAPS ONLY (`difficulty(target) - difficulty(source) <= 1`):
   - Every edge `source_id -> target_id` MUST be a realistic 1-step learning leap.
   - NEVER connect a Lv.5 node directly to a Lv.1-3 foundational node (such as `matrices`, `derivatives`, `bayes-theorem`). If the only existing anchor in the DAG is 2+ levels below, DO NOT link it directly — instead create the intermediate Lv.4 atomic prerequisite node in `new_nodes` (marked `unsatisfied` automatically) so the next cleanup pass steps down cleanly!
2. COMPLETE COVERAGE (DIRECT OR TRANSITIVE):
   - Cover EVERY conceptual axis required (mathematical foundation, algorithmic mechanism, systems/domain context). For Lv.3-5 concepts, typically 2-5 direct immediate prerequisites are needed.
   - Check whether each prerequisite is truly sufficient together with its transitive dependencies — do not leave out crucial theorems, loss terms, or architectures.
3. ZERO DUPLICATES:
   - ALWAYS inspect the EXISTING DAG NODES list first! If an immediate 1-step prerequisite already exists in the DAG (even under a slightly different name), REUSE its exact `id` in `edges` — NEVER create a duplicate.
   - Any newly created node (> Lv.1) will automatically be marked `unsatisfied` so the next cleanup pass resolves ITS prerequisites.
   - If a node is a foundational Level 1 concept needing no prerequisites, return no incoming edges for it.

Return ONLY valid JSON:
{{
  "edges": [
    {{
      "source_id": "existing-or-new-prereq-id",
      "target_id": "unsatisfied-node-id",
      "strength": "required | recommended",
      "rationale": "Exact 1-step reason why source is directly needed for target"
    }}
  ],
  "new_nodes": [
    {{
      "id": "kebab-case-slug",
      "title": "Single Atomic Concept Title",
      "domain": "Mathematics | Computer Science | Machine Learning | Physics | Biology | Economics | Frontier Research",
      "subdomain": "Specific subfield",
      "summary": "1-2 crisp encyclopedia sentences",
      "difficulty": 1-5,
      "estimated_hours": 3.0,
      "is_frontier": false,
      "keywords": ["kw1", "kw2", "kw3"],
      "resources": [{{"title": "Wikipedia: ...", "url": "https://en.wikipedia.org/wiki/...", "kind": "wiki"}}],
      "learning_material": "### Motivation & Problem Statement\\n...\\n\\n### Formal Definition & Core Mechanics\\n...\\n\\n### Concrete Example & Intuition\\n...\\n\\n### Pitfalls & Edge Cases\\n...",
      "diagnostic_question": "One sharp conceptual question"
    }}
  ]
}}
"""


def _normalize_title_key(title: str) -> str:
    """Normalized key for duplicate detection across minor punctuation/casing differences."""
    base = re.sub(r"\([^)]*\)", "", title.lower())
    return re.sub(r"[^a-z0-9]+", "", base)


def _find_duplicate_existing_id(
    candidate_id: str,
    candidate_title: str,
    existing_map: dict[str, ConceptNode],
    title_index: dict[str, str],
) -> str | None:
    if candidate_id in existing_map:
        return candidate_id
    norm = _normalize_title_key(candidate_title)
    if norm and norm in title_index:
        return title_index[norm]
    return None


def _heuristic_resolve_batch(
    batch: list[ConceptNode],
    existing_nodes: list[ConceptNode],
) -> dict[str, Any]:
    """Deterministic fallback resolver when running in heuristic mode."""
    edges: list[dict] = []
    new_nodes: list[dict] = []

    for node in batch:
        target_diff = max(1, node.difficulty - 1)
        # Find existing nodes 1 step below (prefer same domain + keyword overlap)
        candidates = [
            n
            for n in existing_nodes
            if n.id != node.id and n.difficulty in (target_diff, node.difficulty)
        ]
        n_words = set(re.findall(r"[a-z0-9]{4,}", f"{node.title} {node.summary}".lower()))

        def score(c: ConceptNode) -> tuple[int, int, int]:
            c_words = set(re.findall(r"[a-z0-9]{4,}", f"{c.title} {' '.join(c.keywords or [])}".lower()))
            overlap = len(n_words & c_words)
            same_dom = 1 if c.domain.lower() == node.domain.lower() else 0
            exact_step = 1 if c.difficulty == target_diff else 0
            return (overlap, same_dom, exact_step)

        candidates.sort(key=score, reverse=True)
        chosen = candidates[:2]
        for anc in chosen:
            edges.append(
                {
                    "source_id": anc.id,
                    "target_id": node.id,
                    "strength": "required",
                    "rationale": f"Immediate 1-step prerequisite ({anc.title}, Lv.{anc.difficulty} -> Lv.{node.difficulty})",
                }
            )

    return {"edges": edges, "new_nodes": new_nodes}


async def run_resolve_unsatisfied_job(
    db: Session,
    batch_size: int = 5,
    node_ids: list[str] | None = None,
    requested_provider: str | None = None,
    api_key_override: str | None = None,
) -> dict[str, Any]:
    """
    Resolve immediate 1-step prerequisites for a batch of unsatisfied nodes.
    Prevents duplicates against existing DAG nodes, marks newly created
    prerequisites as `unsatisfied` (unless Lv.1), and flips processed nodes to `satisfied`.
    """
    g, existing_map, _ = load_graph_from_db(db)
    existing_nodes = list(existing_map.values())
    title_index = {_normalize_title_key(n.title): n.id for n in existing_nodes}

    # Pick batch of unsatisfied nodes (highest difficulty first -> clean top-down cascade)
    if node_ids:
        batch = [
            existing_map[nid]
            for nid in node_ids
            if nid in existing_map and existing_map[nid].satisfaction_status == "unsatisfied"
        ][:batch_size]
    else:
        unsat = [n for n in existing_nodes if n.satisfaction_status == "unsatisfied"]
        unsat.sort(key=lambda n: (-n.difficulty, n.created_at))
        batch = unsat[:batch_size]

    if not batch:
        return {
            "provider_used": "none",
            "processed_node_ids": [],
            "newly_satisfied_ids": [],
            "created_nodes": [],
            "created_edges": [],
            "reused_existing_ids": [],
            "remaining_unsatisfied_count": 0,
            "pedagogical_audit": {"rules_passed": True, "connected_anchors": []},
        }

    status = get_provider_status()
    req_prov = (requested_provider or "").lower().strip()
    if api_key_override and req_prov in ("gemini", "openai", "anthropic"):
        provider = req_prov
    elif req_prov in status["configured_providers"]:
        provider = req_prov
    else:
        provider = status["active_provider"]

    use_live_llm = provider in ("gemini", "openai", "anthropic")
    provider_used = "heuristic:resolver-v1"

    if use_live_llm:
        anchor_lines = "\n".join(
            f"- {n.id} (Lv.{n.difficulty}, {n.domain}): {n.title}"
            for n in sorted(existing_nodes, key=lambda x: (-x.difficulty, x.title))[:220]
        )
        batch_lines = "\n".join(
            f"- {n.id} (Lv.{n.difficulty}, {n.domain}): {n.title} — {n.summary}"
            for n in batch
        )
        user_prompt = (
            f"UNSATISFIED NODES TO RESOLVE (find immediate 1-step prerequisites for each):\n"
            f"{batch_lines}\n\n"
            f"EXISTING DAG NODES (REUSE THESE EXACT IDs TO PREVENT DUPLICATES!):\n"
            f"{anchor_lines}"
        )
        provider_used, res = await _call_llm_json(
            RESOLVE_UNSATISFIED_PROMPT,
            user_prompt,
            provider,
            api_key_override=api_key_override,
        )
    else:
        res = _heuristic_resolve_batch(batch, existing_nodes)

    # 1. Deduplicate proposed new_nodes against existing DAG & within batch
    id_remap: dict[str, str] = {}
    created_nodes: list[dict] = []
    reused_existing: set[str] = set()
    sim_g = g.copy()

    for raw in res.get("new_nodes", []):
        title = str(raw.get("title", "")).strip()
        if not title:
            continue
        raw_id = slugify(str(raw.get("id") or title))
        dup_id = _find_duplicate_existing_id(raw_id, title, existing_map, title_index)
        if dup_id:
            id_remap[raw_id] = dup_id
            reused_existing.add(dup_id)
            continue

        if raw_id in id_remap:
            continue

        diff = max(1, min(5, int(raw.get("difficulty", 3))))
        # Newly created prerequisites start as `unsatisfied` unless Lv.1 foundational root!
        sat_status = "satisfied" if diff <= 1 else "unsatisfied"

        node_dict = {
            "id": raw_id,
            "title": title[:200],
            "domain": str(raw.get("domain") or "Mathematics")[:80],
            "subdomain": str(raw.get("subdomain") or "General")[:120],
            "summary": str(raw.get("summary") or f"Academic concept: {title}"),
            "difficulty": diff,
            "estimated_hours": round(max(0.5, min(20.0, float(raw.get("estimated_hours", 3.0)))), 1),
            "is_frontier": bool(raw.get("is_frontier", diff >= 5)),
            "satisfaction_status": sat_status,
            "keywords": [str(k).strip() for k in (raw.get("keywords") or []) if str(k).strip()][:10],
            "resources": raw.get("resources") if isinstance(raw.get("resources"), list) else [],
            "learning_material": str(raw.get("learning_material") or ""),
            "diagnostic_question": raw.get("diagnostic_question"),
        }
        created_nodes.append(node_dict)
        id_remap[raw_id] = raw_id
        title_index[_normalize_title_key(title)] = raw_id
        sim_g.add_node(raw_id)

    # 2. Validate edges (remap deduped IDs, prevent cycles, HARD-ENFORCE feasible 1-step leaps <= 1)
    existing_edge_pairs = set(g.edges())
    batch_edge_pairs: set[tuple[str, str]] = set()
    created_edges: list[dict] = []
    created_nodes_map: dict[str, dict] = {nd["id"]: nd for nd in created_nodes}
    bridged_jumps = 0

    def _node_diff(nid: str) -> int:
        if nid in created_nodes_map:
            return int(created_nodes_map[nid]["difficulty"])
        if nid in existing_map:
            return int(existing_map[nid].difficulty)
        return 3

    def _node_title(nid: str) -> str:
        if nid in created_nodes_map:
            return str(created_nodes_map[nid]["title"])
        if nid in existing_map:
            return str(existing_map[nid].title)
        return nid

    def _node_domain(nid: str) -> str:
        if nid in created_nodes_map:
            return str(created_nodes_map[nid]["domain"])
        if nid in existing_map:
            return str(existing_map[nid].domain)
        return "Mathematics"

    for e in res.get("edges", []):
        raw_src = slugify(str(e.get("source_id", "")))
        raw_tgt = slugify(str(e.get("target_id", "")))
        src = id_remap.get(raw_src, raw_src)
        tgt = id_remap.get(raw_tgt, raw_tgt)

        if not src or not tgt or src == tgt:
            continue
        if src not in sim_g or tgt not in sim_g:
            continue
        if (src, tgt) in existing_edge_pairs or (src, tgt) in batch_edge_pairs:
            continue
        if would_create_cycle(sim_g, src, tgt):
            continue

        # Hard-enforce feasible 1-step learning leap: if target.difficulty - source.difficulty > 1,
        # intercept the jump and insert an intermediate Lv.(target-1) `unsatisfied` bridge node!
        d_src = _node_diff(src)
        d_tgt = _node_diff(tgt)
        if d_tgt - d_src > 1:
            bridge_diff = d_tgt - 1
            src_title = _node_title(src)
            tgt_title = _node_title(tgt)
            bridge_id = slugify(f"{src}-bridge-for-{tgt}")
            if bridge_id not in sim_g:
                bridge_node = {
                    "id": bridge_id,
                    "title": f"{src_title} Foundations for {tgt_title}",
                    "domain": _node_domain(tgt),
                    "subdomain": "Intermediate Prerequisite",
                    "summary": f"Intermediate Level {bridge_diff} prerequisite bridging {src_title} (Lv.{d_src}) to {tgt_title} (Lv.{d_tgt}).",
                    "difficulty": bridge_diff,
                    "estimated_hours": 3.0,
                    "is_frontier": bridge_diff >= 5,
                    "satisfaction_status": "unsatisfied",
                    "keywords": [w.lower() for w in re.findall(r"[A-Za-z0-9]{4,}", f"{src_title} {tgt_title}")[:6]],
                    "resources": [
                        {
                            "title": f"Wikipedia Search: {tgt_title}",
                            "url": f"https://en.wikipedia.org/wiki/Special:Search?search={tgt_title.replace(' ', '+')}",
                            "kind": "wiki",
                        }
                    ],
                    "learning_material": (
                        f"### Motivation & Problem Statement\n"
                        f"Directly jumping from [[{src}|{src_title}]] (Lv.{d_src}) to [[{tgt}|{tgt_title}]] (Lv.{d_tgt}) skips crucial intermediate machinery. "
                        f"Run the next Dependency Cleanup pass to expand this node's own 1-step prerequisites."
                    ),
                    "diagnostic_question": f"What intermediate formulation connects {src_title} to {tgt_title}?",
                }
                created_nodes.append(bridge_node)
                created_nodes_map[bridge_id] = bridge_node
                sim_g.add_node(bridge_id)
                bridged_jumps += 1

            # Wire ONLY the feasible 1-step edge bridge -> target; the bridge itself stays `unsatisfied`
            # so the next cleanup pass steps cleanly down toward `src`!
            if (bridge_id, tgt) not in batch_edge_pairs and not would_create_cycle(sim_g, bridge_id, tgt):
                sim_g.add_edge(bridge_id, tgt)
                batch_edge_pairs.add((bridge_id, tgt))
                created_edges.append(
                    {
                        "source_id": bridge_id,
                        "target_id": tgt,
                        "strength": "required",
                        "rationale": f"1-step bridge (Lv.{bridge_diff} -> Lv.{d_tgt}) replacing implausible jump from {src_title} (Lv.{d_src})",
                    }
                )
            continue

        sim_g.add_edge(src, tgt)
        batch_edge_pairs.add((src, tgt))
        if src in existing_map:
            reused_existing.add(src)

        strength = e.get("strength", "required")
        if strength not in ("required", "recommended"):
            strength = "required"
        created_edges.append(
            {
                "source_id": src,
                "target_id": tgt,
                "strength": strength,
                "rationale": e.get("rationale"),
            }
        )

    created_edges = prune_redundant_shortcuts(created_edges)
    audit = audit_pedagogical_rules(
        existing_nodes=existing_map,
        new_nodes=created_nodes,
        new_edges=created_edges,
        max_difficulty_jump=1,
    )
    audit["bridged_implausible_jumps"] = bridged_jumps

    # 3. Persist new nodes, edges, and flip processed batch nodes to `satisfied`
    # ONLY if they are Lv.1 roots OR have >= 1 incoming prerequisite edge (completeness safeguard!)
    for nd in created_nodes:
        db.add(ConceptNode(**nd))
    db.flush()

    for ed in created_edges:
        db.add(ConceptEdge(**ed))

    processed_ids = [n.id for n in batch]
    newly_satisfied_ids: list[str] = []
    for n in batch:
        in_count = sim_g.in_degree(n.id) if n.id in sim_g else 0
        if n.difficulty <= 1 or in_count >= 1:
            n.satisfaction_status = "satisfied"
            newly_satisfied_ids.append(n.id)

    db.commit()

    remaining_unsat = (
        db.query(ConceptNode)
        .filter(ConceptNode.satisfaction_status == "unsatisfied")
        .count()
    )

    return {
        "provider_used": provider_used,
        "processed_node_ids": processed_ids,
        "newly_satisfied_ids": newly_satisfied_ids,
        "created_nodes": created_nodes,
        "created_edges": created_edges,
        "reused_existing_ids": sorted(reused_existing),
        "remaining_unsatisfied_count": remaining_unsat,
        "pedagogical_audit": audit,
    }
