"""
Recursive PDF Manuscript Ingestion Pipeline.
1. Extracts text from uploaded PDF bytes (pypdf) or pasted manuscript text.
2. Extracts major atomic concepts from the manuscript (1 topic per node).
3. Compares concepts against the existing live DAG to reuse existing nodes.
4. Recursively backtracks 1-step prerequisites layer-by-layer until every
   branch grounds at existing DAG anchors (no implausible jumps > 1 difficulty).
5. Audits & enforces all 4 rules in dag_rules.py before preview/commit.
"""

import io
import re
from typing import Any

import httpx
from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import ConceptNode, IngestionJob
from app.services.ai_provider import (
    _extract_gemini_text,
    _extract_json_block,
    _gemini_endpoint_url,
    _gemini_generation_config,
    get_provider_status,
)
from app.services.dag_rules import (
    DAG_RULES_PROMPT_BLOCK,
    audit_pedagogical_rules,
    prune_redundant_shortcuts,
)
from app.services.graph_engine import slugify
from app.services.ingestion import commit_ingestion_job, validate_and_sanitize_extraction


STAGE1_MANUSCRIPT_PROMPT = f"""You are a senior research scientist and curriculum architect ingesting a complex academic manuscript into LearnGraph's universal knowledge DAG.

{DAG_RULES_PROMPT_BLOCK}

TASK (PHASE 1 — EXTRACT ATOMIC CONCEPT LIST FROM MANUSCRIPT):
Extract ALL major atomic academic concepts introduced or used in this manuscript (1 concept per node, like Wikipedia articles — every distinct algorithm, theorem, estimator, loss term, architectural mechanism, or mathematical object gets its own node!).
DO NOT recursively invent deep foundational prerequisites in this pass — every newly created concept will be saved as `unsatisfied`, and a separate Dependency Cleanup Job will later resolve their 1-step prerequisites layer-by-layer without duplicates!

Instructions:
1. Check the EXISTING DAG NODES list carefully so you NEVER duplicate a concept that already exists in the graph!
2. Extract up to the requested budget of **atomic 1-topic concepts** from the manuscript into `nodes`.
3. Add directed `edges` ONLY for:
   - Internal dependencies *between* the concepts extracted from this manuscript, AND
   - Direct 1-step dependencies (`difficulty(target) - difficulty(source) <= 1`) from EXISTING DAG nodes that are immediately used by the paper.
4. Every node's `learning_material` MUST follow Rule 5 (Motivation, Formal Definition & LaTeX Equations, Concrete Example, Pitfalls, and inline `[[concept-id|Label]]` hyperlinks).

Return ONLY valid JSON:
{{
  "manuscript_title": "Detected paper title",
  "primary_concept_id": "kebab-case-id-of-main-paper-concept",
  "nodes": [
    {{
      "id": "kebab-case-slug",
      "title": "Single Atomic Concept Title",
      "domain": "Frontier Research | Machine Learning | Mathematics | Physics | Computer Science | Biology | Economics",
      "subdomain": "Specific subfield",
      "summary": "1-2 crisp encyclopedia sentences",
      "difficulty": 4 or 5,
      "estimated_hours": 3.0,
      "is_frontier": true,
      "keywords": ["kw1", "kw2", "kw3"],
      "resources": [{{"title": "Wikipedia / Paper", "url": "https://...", "kind": "wiki | paper"}}],
      "learning_material": "### Motivation & Problem Statement\\n...\\n\\n### Formal Definition & Core Mechanics\\n...\\n\\n### Concrete Example & Intuition\\n...\\n\\n### Pitfalls & Edge Cases\\n...",
      "diagnostic_question": "One sharp conceptual question"
    }}
  ],
  "edges": [
    {{
      "source_id": "existing-or-extracted-prereq-id",
      "target_id": "extracted-concept-id",
      "strength": "required | recommended",
      "rationale": "Exact 1-step reason why source is directly needed for target"
    }}
  ]
}}
"""


STAGE2_RECURSIVE_PROMPT = f"""You are recursively backtracking 1-step prerequisites for LearnGraph's universal knowledge DAG.

{DAG_RULES_PROMPT_BLOCK}

TASK (RECURSIVE 1-STEP EXPANSION):
For each UNRESOLVED concept listed below, determine its **immediate 1-step prerequisites** (`difficulty(concept) - difficulty(prereq) <= 1`).
- Prefer connecting to EXISTING DAG anchor IDs ONLY when the existing anchor is genuinely **1 learning step** below the concept (NEVER jump 2+ difficulty levels!).
- If no existing anchor is within 1 learning step, create a new atomic intermediate concept in `new_prerequisites` (with difficulty at most 1 below the concept) so the next recursion round can continue backtracking cleanly down to the DAG.

Return ONLY valid JSON:
{{
  "edges": [
    {{
      "source_id": "existing-anchor-or-new-prereq-id",
      "target_id": "unresolved-concept-id",
      "strength": "required | recommended",
      "rationale": "Exact 1-step pedagogical reason"
    }}
  ],
  "new_prerequisites": [
    {{
      "id": "kebab-case-slug",
      "title": "Single Atomic Concept Title",
      "domain": "Domain",
      "subdomain": "Subfield",
      "summary": "1-2 crisp sentences",
      "difficulty": 1-5,
      "estimated_hours": 2.5,
      "is_frontier": false,
      "keywords": ["kw1", "kw2"],
      "resources": [{{"title": "Wikipedia: ...", "url": "https://en.wikipedia.org/wiki/...", "kind": "wiki"}}],
      "learning_material": "Detailed markdown with LaTeX math assuming its prerequisites",
      "diagnostic_question": "One sharp self-check question"
    }}
  ]
}}
"""


def extract_text_from_pdf_bytes(pdf_bytes: bytes, max_pages: int = 30) -> tuple[str, int]:
    """Extract clean text from a PDF manuscript using pypdf."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    total_pages = len(reader.pages)
    chunks: list[str] = []
    for idx, page in enumerate(reader.pages[:max_pages]):
        txt = page.extract_text() or ""
        if txt.strip():
            chunks.append(f"--- Page {idx + 1} ---\n{txt.strip()}")
    full_text = "\n\n".join(chunks)
    # Trim trailing References/Bibliography block if very long so we keep technical body
    ref_match = re.search(r"\n(?:References|REFERENCES|Bibliography)\s*\n", full_text)
    if ref_match and ref_match.start() > 2500:
        full_text = full_text[: ref_match.start()]
    return full_text[:45000], total_pages


async def _call_llm_json(
    system_prompt: str,
    user_prompt: str,
    provider: str,
    api_key_override: str | None = None,
) -> tuple[str, dict[str, Any]]:
    settings = get_settings()
    gem_key = api_key_override if (provider == "gemini" and api_key_override) else settings.gemini_api_key
    oai_key = api_key_override if (provider == "openai" and api_key_override) else settings.openai_api_key
    ant_key = api_key_override if (provider == "anthropic" and api_key_override) else settings.anthropic_api_key

    if provider == "gemini" and gem_key:
        url = _gemini_endpoint_url(settings.gemini_model, gem_key)
        headers = {"x-goog-api-key": gem_key}
        payload = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": _gemini_generation_config(0.15),
        }
        async with httpx.AsyncClient(timeout=180.0) as client:
            resp = await client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            raw = _extract_gemini_text(resp.json())
        return f"gemini:{settings.gemini_model}", _extract_json_block(raw)

    if provider == "openai" and oai_key:
        url = "https://api.openai.com/v1/chat/completions"
        headers = {"Authorization": f"Bearer {oai_key}"}
        payload = {
            "model": settings.openai_model,
            "temperature": 0.15,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        async with httpx.AsyncClient(timeout=150.0) as client:
            resp = await client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            raw = resp.json()["choices"][0]["message"]["content"]
        return f"openai:{settings.openai_model}", _extract_json_block(raw)

    if provider == "anthropic" and ant_key:
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": ant_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        payload = {
            "model": settings.anthropic_model,
            "max_tokens": 8192,
            "temperature": 0.15,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
        }
        async with httpx.AsyncClient(timeout=150.0) as client:
            resp = await client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            raw = resp.json()["content"][0]["text"]
        return f"anthropic:{settings.anthropic_model}", _extract_json_block(raw)

    raise RuntimeError("No live LLM provider configured")


def _extract_manuscript_concepts_heuristic(
    manuscript_title: str,
    text: str,
    existing_map: dict[str, ConceptNode],
    domain_hint: str | None,
) -> dict[str, Any]:
    """
    Deterministic multi-stage manuscript analyzer (works with no API keys):
    - Detects technical section headings & named methods/mechanisms in the manuscript
    - Matches existing DAG nodes mentioned in the paper
    - Builds strictly 1-step-removed recursive prerequisite chains down to existing anchors
    """
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    detected_title = manuscript_title.strip()
    if not detected_title and lines:
        for ln in lines[:10]:
            if not ln.startswith("--- Page") and 8 <= len(ln) <= 140:
                detected_title = ln
                break
    detected_title = detected_title or "Academic Manuscript"

    text_lower = f"{detected_title}\n{text}".lower()

    # 1. Identify existing DAG concepts referenced in the manuscript (sorted by difficulty desc so we attach to closest frontier!)
    matched_existing: list[ConceptNode] = []
    for node in existing_map.values():
        t_low = node.title.lower()
        kw_hits = any(len(k) >= 4 and k.lower() in text_lower for k in (node.keywords or []))
        if t_low in text_lower or kw_hits:
            matched_existing.append(node)
    matched_existing.sort(key=lambda n: (-n.difficulty, n.title))

    domain = domain_hint or (matched_existing[0].domain if matched_existing else "Frontier Research")
    if any(w in text_lower for w in ("transformer", "attention", "diffusion", "llm", "neural", "rlhf", "policy", "token")):
        domain = domain_hint or "Frontier Research"

    # 2. Extract atomic section/method concepts from numbered headings or capitalized technical phrases
    candidate_titles: list[str] = []
    heading_re = re.compile(r"^(?:\d+(?:\.\d+)*\.?\s+|#{1,3}\s+)([A-Z][A-Za-z0-9\-\(\)\s]{4,64})$")
    skip_headings = {
        "abstract", "introduction", "related work", "background", "conclusion",
        "conclusions", "discussion", "experiments", "experimental setup", "results",
        "evaluation", "limitations", "acknowledgments", "appendix", "references",
        "method", "methodology", "approach", "overview", "ablation study", "ablations",
    }
    for ln in lines:
        m = heading_re.match(ln)
        if m:
            cand = m.group(1).strip().rstrip(":.")
            if cand.lower() not in skip_headings and len(cand.split()) <= 7:
                # Split if heading bundles two things with ":"
                if ":" in cand:
                    cand = cand.split(":", 1)[0].strip()
                if cand and cand not in candidate_titles:
                    candidate_titles.append(cand)

    # Ensure the primary manuscript concept itself is included (cleaned to 1 concise topic)
    primary_title = detected_title.split(":")[0].strip()[:75]
    if primary_title.lower() in skip_headings or len(primary_title) < 4:
        primary_title = detected_title[:75]

    if primary_title not in candidate_titles:
        candidate_titles.append(primary_title)

    # Keep up to 4 distinct atomic paper concepts (excluding ones already in the DAG)
    paper_concepts: list[str] = []
    for ct in candidate_titles:
        cid = slugify(ct)
        if cid not in existing_map and ct not in paper_concepts:
            paper_concepts.append(ct)
    paper_concepts = paper_concepts[:4]
    if not paper_concepts:
        paper_concepts = [f"{primary_title} Mechanism"]

    # Pick the closest high-difficulty existing anchors (prefer Lv.4-5 so jumps are 1 step!)
    anchor_pool = [n for n in matched_existing if n.difficulty >= 4][:3]
    if not anchor_pool:
        anchor_pool = matched_existing[:2]
    if not anchor_pool:
        for fallback_id in ("kv-caching", "scaled-dot-product-attention", "ddpm", "ppo", "svd"):
            if fallback_id in existing_map:
                anchor_pool.append(existing_map[fallback_id])
                if len(anchor_pool) >= 2:
                    break

    primary_id = slugify(paper_concepts[-1])
    nodes: list[dict] = []
    edges: list[dict] = []
    unresolved: list[dict] = []

    # Build atomic paper nodes: supporting mechanisms (Lv.5) -> primary paper concept (Lv.5)
    supporting = paper_concepts[:-1]
    for s_title in supporting:
        sid = slugify(s_title)
        nodes.append(
            {
                "id": sid,
                "title": s_title,
                "domain": domain,
                "subdomain": primary_title[:70],
                "summary": f"Core technical mechanism introduced or analyzed in '{detected_title}' for {s_title}.",
                "difficulty": 5,
                "estimated_hours": 3.5,
                "is_frontier": True,
                "keywords": [w.lower() for w in re.findall(r"[A-Za-z0-9]{3,}", s_title)[:5]],
                "resources": [
                    {
                        "title": f"arXiv Search: {s_title}",
                        "url": f"https://arxiv.org/search/?query={s_title.replace(' ', '+')}&searchtype=all",
                        "kind": "paper",
                    }
                ],
                "learning_material": (
                    f"### Role in Manuscript\n"
                    f"**{s_title}** is a self-contained technical component extracted from *{detected_title}*.\n\n"
                    f"### Prerequisite Bridge\n"
                    f"Builds directly on its 1-step prerequisite concepts before composing into **{paper_concepts[-1]}**."
                ),
                "diagnostic_question": f"How does {s_title} operate mechanically, and what role does it play inside {paper_concepts[-1]}?",
            }
        )
        edges.append(
            {
                "source_id": sid,
                "target_id": primary_id,
                "strength": "required",
                "rationale": f"{s_title} is a direct building block of {paper_concepts[-1]}",
            }
        )

    # Primary paper concept node
    nodes.append(
        {
            "id": primary_id,
            "title": paper_concepts[-1],
            "domain": domain,
            "subdomain": "Research Manuscript",
            "summary": f"Frontier research concept from '{detected_title}', synthesizing its component mechanisms.",
            "difficulty": 5,
            "estimated_hours": 4.5,
            "is_frontier": True,
            "keywords": [w.lower() for w in re.findall(r"[A-Za-z0-9]{3,}", paper_concepts[-1])[:6]],
            "resources": [
                {
                    "title": f"arXiv Search: {paper_concepts[-1]}",
                    "url": f"https://arxiv.org/search/?query={paper_concepts[-1].replace(' ', '+')}&searchtype=all",
                    "kind": "paper",
                },
                {
                    "title": f"Wikipedia Search: {paper_concepts[-1]}",
                    "url": f"https://en.wikipedia.org/wiki/Special:Search?search={paper_concepts[-1].replace(' ', '+')}",
                    "kind": "wiki",
                },
            ],
            "learning_material": (
                f"### Manuscript Overview\n"
                f"**{paper_concepts[-1]}** is the primary frontier concept extracted from *{detected_title}*.\n\n"
                f"### Building on Immediate Prerequisites\n"
                f"Assuming mastery of its direct 1-step prerequisites, study how the manuscript formulates the objective, derives theoretical guarantees, and validates empirical gains."
            ),
            "diagnostic_question": f"What specific bottleneck does {paper_concepts[-1]} solve compared to its immediate prerequisite methods?",
        }
    )

    # Connect leaf paper nodes to 1-step-removed intermediate prerequisites or Lv.4-5 anchors
    leaf_paper_ids = [slugify(s) for s in supporting] if supporting else [primary_id]
    for leaf_id in leaf_paper_ids:
        attached = False
        for anc in anchor_pool[:2]:
            if 5 - anc.difficulty <= 1:
                edges.append(
                    {
                        "source_id": anc.id,
                        "target_id": leaf_id,
                        "strength": "required",
                        "rationale": f"{anc.title} (Lv.{anc.difficulty}) is a direct 1-step prerequisite referenced in the manuscript",
                    }
                )
                attached = True
        if not attached:
            # Create a Lv.4 unresolved 1-step prerequisite so Stage 2 recursively bridges down to lower-level anchors!
            bridge_title = f"Theoretical Basis of {next(n['title'] for n in nodes if n['id'] == leaf_id)}"
            bridge_id = slugify(bridge_title)
            if bridge_id not in existing_map:
                unresolved.append(
                    {
                        "id": bridge_id,
                        "title": bridge_title,
                        "domain": domain,
                        "subdomain": primary_title[:70],
                        "summary": f"Intermediate Level 4 formalism bridging foundational concepts to {leaf_id}.",
                        "difficulty": 4,
                        "estimated_hours": 3.5,
                        "is_frontier": False,
                        "keywords": [w.lower() for w in re.findall(r"[A-Za-z0-9]{4,}", bridge_title)[:5]],
                        "resources": [
                            {
                                "title": f"Wikipedia Search: {bridge_title}",
                                "url": f"https://en.wikipedia.org/wiki/Special:Search?search={bridge_title.replace(' ', '+')}",
                                "kind": "wiki",
                            }
                        ],
                        "learning_material": f"### 1-Step Prerequisite Bridge\nEstablishes the exact intermediate equations required immediately prior to studying **{leaf_id}**.",
                        "diagnostic_question": f"Explain the core mathematical step in {bridge_title}.",
                    }
                )
                edges.append(
                    {
                        "source_id": bridge_id,
                        "target_id": leaf_id,
                        "strength": "required",
                        "rationale": "Immediate 1-step prerequisite (Lv.4 -> Lv.5) preventing an implausible conceptual jump",
                    }
                )

    return {
        "manuscript_title": detected_title,
        "primary_concept_id": primary_id,
        "nodes": nodes,
        "edges": edges,
        "unresolved_prerequisites": unresolved,
        "matched_existing_anchors": [n.id for n in anchor_pool],
    }


def _bridge_implausible_jumps(
    existing_map: dict[str, ConceptNode],
    nodes_by_id: dict[str, dict],
    edges: list[dict],
) -> tuple[list[dict], list[dict], int]:
    """
    Programmatic Rule 3 enforcement:
    If any edge source -> target has difficulty_gap > 1, replace that direct jump
    with a chain of intermediate 1-step bridging nodes so EVERY edge has gap <= 1.
    """
    def get_diff(nid: str) -> int:
        if nid in nodes_by_id:
            return int(nodes_by_id[nid].get("difficulty", 3))
        if nid in existing_map:
            return int(existing_map[nid].difficulty)
        return 3

    def get_title(nid: str) -> str:
        if nid in nodes_by_id:
            return str(nodes_by_id[nid].get("title", nid))
        if nid in existing_map:
            return str(existing_map[nid].title)
        return nid

    def get_domain(nid: str) -> str:
        if nid in nodes_by_id:
            return str(nodes_by_id[nid].get("domain", "Mathematics"))
        if nid in existing_map:
            return str(existing_map[nid].domain)
        return "Mathematics"

    new_edges: list[dict] = []
    bridges_inserted = 0

    for e in edges:
        src = e["source_id"]
        tgt = e["target_id"]
        d_src = get_diff(src)
        d_tgt = get_diff(tgt)
        gap = d_tgt - d_src

        if gap <= 1:
            new_edges.append(e)
            continue

        # Insert (gap - 1) intermediate 1-step bridging nodes
        prev_id = src
        tgt_title = get_title(tgt)
        src_title = get_title(src)
        for step_diff in range(d_src + 1, d_tgt):
            bridge_title = f"Intermediate {tgt_title} Foundations (Lv.{step_diff})"
            bridge_id = slugify(f"{src}-to-{tgt}-lv{step_diff}")
            if bridge_id not in nodes_by_id and bridge_id not in existing_map:
                nodes_by_id[bridge_id] = {
                    "id": bridge_id,
                    "title": bridge_title,
                    "domain": get_domain(tgt),
                    "subdomain": "Prerequisite Bridge",
                    "summary": f"1-step bridging concept connecting {src_title} (Lv.{d_src}) toward {tgt_title} (Lv.{d_tgt}).",
                    "difficulty": step_diff,
                    "estimated_hours": 3.0,
                    "is_frontier": step_diff >= 5,
                    "keywords": [w.lower() for w in re.findall(r"[A-Za-z0-9]{4,}", tgt_title)[:4]],
                    "resources": [
                        {
                            "title": f"Wikipedia Search: {tgt_title}",
                            "url": f"https://en.wikipedia.org/wiki/Special:Search?search={tgt_title.replace(' ', '+')}",
                            "kind": "wiki",
                        }
                    ],
                    "learning_material": (
                        f"### 1-Step Pedagogical Bridge\n"
                        f"Bridges **{src_title}** (Lv.{d_src}) one step closer to **{tgt_title}** (Lv.{d_tgt}) so no single DAG edge skips multiple mastery tiers."
                    ),
                    "diagnostic_question": f"How does {src_title} extend at Level {step_diff} to support {tgt_title}?",
                }
                bridges_inserted += 1

            new_edges.append(
                {
                    "source_id": prev_id,
                    "target_id": bridge_id,
                    "strength": "required",
                    "rationale": f"1-step progression from Lv.{step_diff - 1} to Lv.{step_diff}",
                }
            )
            prev_id = bridge_id

        new_edges.append(
            {
                "source_id": prev_id,
                "target_id": tgt,
                "strength": e.get("strength", "required"),
                "rationale": e.get("rationale") or f"1-step prerequisite for {tgt_title}",
            }
        )

    return list(nodes_by_id.values()), new_edges, bridges_inserted


async def ingest_manuscript_recursive(
    db: Session,
    manuscript_title: str,
    manuscript_text: str,
    domain_hint: str | None = None,
    max_total_nodes: int = 15,
    max_recursion_depth: int = 5,
    auto_commit: bool = False,
    requested_provider: str | None = None,
    api_key_override: str | None = None,
    pages_parsed: int = 0,
) -> dict[str, Any]:
    """
    Full multi-stage recursive manuscript ingestion pipeline.
    Stops adding new atomic nodes once `max_total_nodes` is reached, grounding
    remaining prerequisites cleanly to existing DAG anchors.
    """
    existing_nodes = db.query(ConceptNode).all()
    existing_map = {n.id: n for n in existing_nodes}
    anchor_lines = "\n".join(
        f"- {n.id} (Lv.{n.difficulty}, {n.domain}): {n.title}"
        for n in sorted(existing_nodes, key=lambda x: (-x.difficulty, x.title))[:180]
    )

    status = get_provider_status()
    req_prov = (requested_provider or "").lower().strip()
    if api_key_override and req_prov in ("gemini", "openai", "anthropic"):
        provider = req_prov
    elif req_prov in status["configured_providers"]:
        provider = req_prov
    else:
        provider = status["active_provider"]

    use_live_llm = provider in ("gemini", "openai", "anthropic")
    recursion_trace: list[dict[str, Any]] = []

    nodes_by_id: dict[str, dict] = {}
    all_edges: list[dict] = []
    unresolved_queue: list[dict] = []
    provider_used = "heuristic:recursive-manuscript-v1"

    # ---- PHASE 1: Extract atomic concept list -> mark newly extracted nodes `unsatisfied` ----
    # Dependencies are then resolved cleanly in batches by the Dependency Cleanup Job!
    if use_live_llm:
        stage1_prompt = (
            f"Manuscript Title Hint: {manuscript_title or 'Auto-detect'}\n"
            f"Domain Hint: {domain_hint or 'Auto-detect'}\n"
            f"Max Atomic Concepts to Extract: {max_total_nodes}\n\n"
            f"EXISTING DAG NODES (reuse these IDs; NEVER duplicate an existing concept!):\n"
            f"{anchor_lines}\n\n"
            f"MANUSCRIPT TEXT:\n{manuscript_text[:38000]}"
        )
        provider_used, s1 = await _call_llm_json(
            STAGE1_MANUSCRIPT_PROMPT, stage1_prompt, provider, api_key_override=api_key_override
        )
    else:
        s1 = _extract_manuscript_concepts_heuristic(
            manuscript_title=manuscript_title,
            text=manuscript_text,
            existing_map=existing_map,
            domain_hint=domain_hint,
        )

    final_title = str(s1.get("manuscript_title") or manuscript_title or "Academic Manuscript").strip()
    primary_id = slugify(str(s1.get("primary_concept_id") or final_title))

    for n in s1.get("nodes", []):
        if len(nodes_by_id) >= max_total_nodes:
            break
        nid = slugify(str(n.get("id") or n.get("title", "")))
        if nid and nid not in existing_map:
            n["id"] = nid
            # Mark every newly extracted concept `unsatisfied` (unless Lv.1 root)
            # so the regular Dependency Cleanup Job resolves its 1-step prerequisites!
            diff = int(n.get("difficulty", 4))
            n["satisfaction_status"] = "satisfied" if diff <= 1 else "unsatisfied"
            nodes_by_id[nid] = n

    all_edges.extend(s1.get("edges", []))
    recursion_trace.append(
        {
            "depth": 0,
            "stage": "concept_extraction_unsatisfied",
            "concepts_extracted": len(nodes_by_id),
            "marked_unsatisfied": sum(
                1 for n in nodes_by_id.values() if n.get("satisfaction_status") == "unsatisfied"
            ),
        }
    )

    # Prune redundant shortcuts and validate against DAG rules (zero cycles, <=1 step jump)
    candidate_nodes = list(nodes_by_id.values())
    candidate_edges = prune_redundant_shortcuts(all_edges)

    clean_nodes, clean_edges, val_report = validate_and_sanitize_extraction(
        db, candidate_nodes, candidate_edges
    )
    pedagogical_audit = audit_pedagogical_rules(
        existing_nodes=existing_map,
        new_nodes=clean_nodes,
        new_edges=clean_edges,
        max_difficulty_jump=1,
    )

    if primary_id not in existing_map and not any(n["id"] == primary_id for n in clean_nodes):
        if clean_nodes:
            primary_id = clean_nodes[-1]["id"]

    full_report = {
        **val_report,
        "pages_parsed": pages_parsed,
        "recursion_trace": recursion_trace,
        "unsatisfied_added": sum(
            1 for n in clean_nodes if n.get("satisfaction_status") == "unsatisfied"
        ),
        "pedagogical_audit": pedagogical_audit,
    }

    job = IngestionJob(
        mode="text",
        title=f"Manuscript: {final_title[:160]}",
        input_payload=manuscript_text[:20000],
        provider_used=provider_used,
        status="preview_ready",
        auto_commit=auto_commit,
        extracted_nodes=clean_nodes,
        extracted_edges=clean_edges,
        validation_report=full_report,
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    if auto_commit:
        job = commit_ingestion_job(db, job)

    return {
        "job_id": job.id,
        "manuscript_title": final_title,
        "primary_concept_id": primary_id,
        "provider_used": job.provider_used,
        "status": job.status,
        "pages_parsed": pages_parsed,
        "extracted_nodes": job.extracted_nodes or [],
        "extracted_edges": job.extracted_edges or [],
        "connected_anchor_ids": pedagogical_audit["connected_anchors"],
        "recursion_trace": recursion_trace,
        "pedagogical_audit": pedagogical_audit,
        "validation_report": job.validation_report or {},
    }
