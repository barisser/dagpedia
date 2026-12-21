"""
Organic Hierarchical Leiden Clustering + Cached LLM Naming for DAGpedia.

Computes a 2-level hierarchy (Level 0 = macro areas, Level 1 = meso sub-areas,
Level 2 = individual concept cards) PURELY from prerequisite edge topology —
zero manual domain/subdomain labels are used in partitioning.

- Algorithm: Leiden (RBConfigurationVertexPartition) via igraph + leidenalg,
  guaranteeing internally connected communities in near-linear O(E) time.
- Macro ordering: Mean topological depth of member concepts, preserving
  Foundations -> Frontier progression even if rare inter-area cross-links exist.
- Naming: Persistent ClusterSummaryCache keyed by SHA-256 member_signature;
  batches uncached clusters into a single LLM call when use_llm=True, with
  zero-cost centrality-hub naming as instant fallback.
"""

from __future__ import annotations

import hashlib
import json
import logging
from collections import defaultdict
from pathlib import Path

import igraph as ig
import leidenalg
import networkx as nx
from sqlalchemy.orm import Session

from app.models import ClusterSummaryCache, ConceptCluster, ConceptEdge, ConceptNode
from app.schemas import (
    ClusterEdgeOut,
    ClusterExpandOut,
    ClusterGraphPayloadOut,
    ClusterNodeOut,
    ExternalContextNodeOut,
)
from app.services.ai_provider import get_provider_status
from app.services.graph_engine import (
    compute_depths,
    load_graph_from_db,
    serialize_edge,
    serialize_node,
)
from app.services.manuscript_ingest import _call_llm_json

logger = logging.getLogger(__name__)

LEVEL0_RESOLUTION = 0.78
LEVEL1_RESOLUTION = 1.15
MIN_SUBCLUSTER_SIZE = 10  # Only split Level-0 clusters with >= 10 nodes into Level-1 sub-clusters
SEED_CACHE_PATH = Path(__file__).with_name("seed_cluster_cache.json")


def _load_seed_cache_into_db(db: Session) -> dict[str, ClusterSummaryCache]:
    """Hydrate ClusterSummaryCache from seed_cluster_cache.json if present (zero LLM cost on cold start)."""
    existing = {row.member_signature: row for row in db.query(ClusterSummaryCache).all()}
    if SEED_CACHE_PATH.exists():
        try:
            seed_data = json.loads(SEED_CACHE_PATH.read_text(encoding="utf-8"))
            added = False
            for sig, entry in seed_data.items():
                if sig not in existing and entry.get("title"):
                    row = ClusterSummaryCache(
                        member_signature=sig,
                        title=str(entry["title"])[:200],
                        summary=str(entry.get("summary", ""))[:400],
                        provider_used=str(entry.get("provider_used", "gemini")),
                    )
                    db.add(row)
                    existing[sig] = row
                    added = True
            if added:
                db.flush()
        except Exception as exc:
            logger.warning("Could not load seed_cluster_cache.json: %s", exc)
    return existing


def _member_signature(member_ids: list[str]) -> str:
    joined = ",".join(sorted(member_ids))
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()[:24]


def _run_leiden_partition(
    member_ids: list[str],
    edges: list[tuple[str, str]],
    resolution: float,
    seed: int = 42,
) -> list[list[str]]:
    """Run Leiden community detection on the undirected projection of (member_ids, edges)."""
    if not member_ids:
        return []
    ordered = sorted(member_ids)
    idx_map = {nid: i for i, nid in enumerate(ordered)}

    # Deduplicate undirected edges strictly within member_ids
    undirected_edges: set[tuple[int, int]] = set()
    for s, t in edges:
        if s in idx_map and t in idx_map and s != t:
            a, b = idx_map[s], idx_map[t]
            undirected_edges.add((min(a, b), max(a, b)))

    g_ig = ig.Graph(n=len(ordered), edges=list(undirected_edges), directed=False)
    partition = leidenalg.find_partition(
        g_ig,
        leidenalg.RBConfigurationVertexPartition,
        resolution_parameter=resolution,
        seed=seed,
    )
    groups: list[list[str]] = []
    for comm in partition:
        if comm:
            groups.append(sorted(ordered[i] for i in comm))
    return groups


def _build_quotient_graph(
    groups: list[list[str]],
    sub_g: nx.DiGraph,
) -> tuple[nx.DiGraph, dict[str, int]]:
    node_to_idx: dict[str, int] = {}
    for idx, grp in enumerate(groups):
        for u in grp:
            node_to_idx[u] = idx
    q = nx.DiGraph()
    for idx in range(len(groups)):
        q.add_node(idx)
    for u, v in sub_g.edges():
        cu = node_to_idx.get(u)
        cv = node_to_idx.get(v)
        if cu is not None and cv is not None and cu != cv:
            q.add_edge(cu, cv)
    return q, node_to_idx


def _run_strict_dag_leiden(
    member_ids: list[str],
    edges: list[tuple[str, str]],
    g_nx: nx.DiGraph,
    resolution: float,
    merge_threshold: int = 4,
    seed: int = 42,
) -> list[list[str]]:
    """
    Organic Leiden clustering refined to guarantee a STRICTLY ACYCLIC quotient DAG:
    1. Partition via Leiden (purely from edge topology, zero manual labels).
    2. While the quotient graph has any cycle (SCC of size > 1), split an
       SCC-participating cluster into (early, late) by SCC source-reachability.
       Because the underlying graph is a DAG, this provably terminates with 0 cycles.
    3. Greedily consolidate tiny slivers (<= merge_threshold) into their highest-
       connectivity neighbor ONLY if the merge preserves strict acyclicity.
    """
    if not member_ids:
        return []
    sub_g = g_nx.subgraph(member_ids)
    groups = _run_leiden_partition(member_ids, edges, resolution=resolution, seed=seed)

    # Step 1: Provably break all quotient cycles
    while True:
        q, _ = _build_quotient_graph(groups, sub_g)
        if nx.is_directed_acyclic_graph(q):
            break
        sccs = [s for s in nx.strongly_connected_components(q) if len(s) > 1]
        scc = sccs[0]
        scc_nodes: set[str] = set()
        for cid in scc:
            scc_nodes.update(groups[cid])
        scc_sub = sub_g.subgraph(scc_nodes)

        best_split: tuple[int, int, list[str], list[str]] | None = None
        for cid in sorted(scc):
            grp = set(groups[cid])
            entries = {
                v for v in grp if any(u in (scc_nodes - grp) for u in scc_sub.predecessors(v))
            }
            late: set[str] = set()
            for e_node in entries:
                late.add(e_node)
                late.update(nx.descendants(scc_sub, e_node) & grp)
            early = grp - late
            if early and late:
                balance = min(len(early), len(late))
                if best_split is None or balance > best_split[0]:
                    best_split = (balance, cid, sorted(early), sorted(late))

        if best_split is None:
            break
        _, cid, early_list, late_list = best_split
        groups[cid] = early_list
        groups.append(late_list)

    # Step 2: Acyclicity-preserving consolidation of tiny slivers
    changed = True
    while changed and len(groups) > 1:
        changed = False
        _, node_to_idx = _build_quotient_graph(groups, sub_g)
        small_indices = [i for i, grp in enumerate(groups) if len(grp) <= merge_threshold]
        small_indices.sort(key=lambda i: len(groups[i]))
        for idx in small_indices:
            grp = set(groups[idx])
            neighbor_counts: dict[int, int] = {}
            for u in grp:
                for v in list(sub_g.predecessors(u)) + list(sub_g.successors(u)):
                    c_other = node_to_idx.get(v)
                    if c_other is not None and c_other != idx:
                        neighbor_counts[c_other] = neighbor_counts.get(c_other, 0) + 1
            for other_idx, _ in sorted(neighbor_counts.items(), key=lambda x: -x[1]):
                cand = [list(g) for g in groups]
                cand[other_idx] = sorted(cand[other_idx] + list(grp))
                cand.pop(idx)
                q_cand, _ = _build_quotient_graph(cand, sub_g)
                if nx.is_directed_acyclic_graph(q_cand):
                    groups = cand
                    changed = True
                    break
            if changed:
                break

    return groups


def _rank_hub_nodes(
    member_ids: list[str],
    g_nx: nx.DiGraph,
    node_map: dict[str, ConceptNode],
) -> list[ConceptNode]:
    """Rank member nodes by internal degree + global degree to identify central hub concepts."""
    sub = g_nx.subgraph(member_ids)
    scored: list[tuple[float, str]] = []
    for nid in member_ids:
        internal_deg = sub.degree(nid)
        global_deg = g_nx.degree(nid)
        score = internal_deg * 2.0 + global_deg * 0.5
        scored.append((score, nid))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [node_map[nid] for _, nid in scored if nid in node_map]


def _heuristic_cluster_label(
    member_ids: list[str],
    g_nx: nx.DiGraph,
    node_map: dict[str, ConceptNode],
) -> tuple[str, str, list[str]]:
    """Zero-cost organic label derived strictly from top central hub nodes in the cluster."""
    hubs = _rank_hub_nodes(member_ids, g_nx, node_map)
    hub_titles = [h.title for h in hubs[:3]]

    if not hubs:
        return "Knowledge Cluster", "Organically clustered group of concepts.", []

    def _short(title: str) -> str:
        # Trim parentheticals for crisp card titles
        base = title.split("(")[0].strip()
        return base if len(base) <= 34 else base[:31].rstrip() + "..."

    if len(hubs) == 1:
        title = _short(hubs[0].title)
    else:
        title = f"{_short(hubs[0].title)} & {_short(hubs[1].title)}"
        if len(title) > 54:
            title = _short(hubs[0].title)

    sample_names = ", ".join(h.title for h in hubs[:4])
    summary = f"Organic cluster of {len(member_ids)} connected concepts centered on {sample_names}."
    return title, summary, hub_titles


async def _name_clusters_with_llm(
    clusters_to_name: list[dict],
    node_map: dict[str, ConceptNode],
    provider: str | None = None,
    api_key: str | None = None,
) -> tuple[dict[str, tuple[str, str]], str]:
    """
    Batch-name all uncached clusters in a SINGLE LLM call.
    Returns ({member_signature: (title, summary)}, provider_used).
    """
    if not clusters_to_name:
        return {}, "cache"

    status = get_provider_status()
    req_prov = (provider or "").lower().strip()
    if req_prov == "heuristic":
        return {}, "heuristic"

    active_provider = req_prov if req_prov in ("gemini", "openai") else status["active_provider"]
    if active_provider == "heuristic" and not api_key:
        return {}, "heuristic"

    payload_items = []
    for c in clusters_to_name:
        titles = [node_map[nid].title for nid in c["member_ids"][:28] if nid in node_map]
        payload_items.append(
            {
                "signature": c["member_signature"],
                "level": c["level"],
                "count": len(c["member_ids"]),
                "central_hubs": c["hub_titles"][:3],
                "member_titles": titles,
            }
        )

    system_prompt = (
        "You are an academic encyclopedia editor naming organically clustered regions of a knowledge graph. "
        "For each cluster, synthesize a crisp, authoritative 2-to-5 word academic area title (like a Wikipedia portal "
        "or textbook part title, e.g. 'Relativity & Observational Cosmology', 'Convex Optimization & PEP', "
        "'Quantum Error Correction', 'Transformer & LLM Systems') and a concise 1-sentence summary (<= 22 words). "
        "Return ONLY valid JSON of the form: "
        '{"clusters": [{"signature": "...", "title": "...", "summary": "..."}]}.'
    )
    user_prompt = json.dumps({"clusters": payload_items}, ensure_ascii=False)

    try:
        used_prov, raw = await _call_llm_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            provider=active_provider,
            api_key_override=api_key,
        )
        result: dict[str, tuple[str, str]] = {}
        for item in raw.get("clusters", []):
            sig = str(item.get("signature", "")).strip()
            title = str(item.get("title", "")).strip()
            summary = str(item.get("summary", "")).strip()
            if sig and title:
                result[sig] = (title[:120], summary[:300] or f"Academic concepts in {title}.")
        return result, used_prov
    except Exception as exc:
        logger.warning("LLM cluster naming failed, falling back to hub labels: %s", exc)
        return {}, "heuristic"


def _compute_bundled_edges(
    clusters: list[ConceptCluster],
    edges: list[ConceptEdge],
) -> list[ClusterEdgeOut]:
    """Aggregate directed concept edges into weighted directed inter-cluster bundles."""
    node_to_cluster: dict[str, str] = {}
    cluster_depth: dict[str, float] = {}
    for c in clusters:
        cluster_depth[c.id] = c.mean_depth
        for nid in c.member_ids:
            node_to_cluster[nid] = c.id

    directed_counts: dict[tuple[str, str], int] = defaultdict(int)
    for e in edges:
        ca = node_to_cluster.get(e.source_id)
        cb = node_to_cluster.get(e.target_id)
        if ca and cb and ca != cb:
            directed_counts[(ca, cb)] += 1

    seen_pairs: set[tuple[str, str]] = set()
    bundled: list[ClusterEdgeOut] = []
    for (ca, cb), fwd in sorted(directed_counts.items()):
        pair = (min(ca, cb), max(ca, cb))
        if pair in seen_pairs:
            continue
        seen_pairs.add(pair)
        rev = directed_counts.get((cb, ca), 0)

        # Orient along dominant prerequisite flow; tie-break by shallower mean topological depth
        if fwd > rev or (fwd == rev and cluster_depth.get(ca, 0.0) <= cluster_depth.get(cb, 0.0)):
            src, tgt, main_cnt, back_cnt = ca, cb, fwd, rev
        else:
            src, tgt, main_cnt, back_cnt = cb, ca, rev, fwd

        bundled.append(
            ClusterEdgeOut(
                id=f"ce-{src}--{tgt}",
                source_id=src,
                target_id=tgt,
                edge_count=main_cnt,
                reverse_edge_count=back_cnt,
            )
        )
    bundled.sort(key=lambda e: (-e.edge_count, e.source_id, e.target_id))
    return bundled


def _serialize_cluster(
    c: ConceptCluster,
    children_by_parent: dict[str, list[str]],
) -> ClusterNodeOut:
    return ClusterNodeOut(
        id=c.id,
        parent_id=c.parent_id,
        level=c.level,
        title=c.title,
        summary=c.summary,
        mean_depth=round(c.mean_depth, 2),
        min_difficulty=c.min_difficulty,
        max_difficulty=c.max_difficulty,
        node_count=len(c.member_ids),
        member_ids=list(c.member_ids),
        hub_titles=list(c.hub_titles or []),
        child_cluster_ids=children_by_parent.get(c.id, []),
        is_llm_named=bool(c.is_llm_named),
    )


async def rebuild_clusters(
    db: Session,
    use_llm: bool = False,
    force_rename: bool = False,
    provider: str | None = None,
    api_key: str | None = None,
) -> ClusterGraphPayloadOut:
    """
    Recompute the full 2-level organic Leiden hierarchy from the current graph,
    reusing cached LLM titles/summaries wherever member_signature is unchanged.
    """
    g_nx, node_map, edges = load_graph_from_db(db)
    depths = compute_depths(g_nx)
    all_ids = sorted(node_map.keys())
    edge_pairs = [(e.source_id, e.target_id) for e in edges]

    # Existing LLM summary cache keyed by member_signature
    cache_rows = _load_seed_cache_into_db(db)

    # Level 0: Macro clusters
    l0_groups = _run_strict_dag_leiden(
        all_ids, edge_pairs, g_nx, resolution=LEVEL0_RESOLUTION, merge_threshold=4, seed=42
    )
    # Sort Level-0 clusters by mean topological depth so IDs and layout follow Foundations -> Frontier
    l0_groups.sort(
        key=lambda grp: (
            sum(depths.get(nid, 0) for nid in grp) / max(len(grp), 1),
            -len(grp),
            grp[0],
        )
    )

    drafts: list[dict] = []
    for idx0, grp0 in enumerate(l0_groups):
        c0_id = f"area-{idx0}"
        sig0 = _member_signature(grp0)
        mean_d0 = sum(depths.get(nid, 0) for nid in grp0) / max(len(grp0), 1)
        diffs0 = [node_map[nid].difficulty for nid in grp0 if nid in node_map]
        h_title0, h_sum0, hubs0 = _heuristic_cluster_label(grp0, g_nx, node_map)

        drafts.append(
            {
                "id": c0_id,
                "parent_id": None,
                "level": 0,
                "member_ids": grp0,
                "member_signature": sig0,
                "mean_depth": mean_d0,
                "min_difficulty": min(diffs0) if diffs0 else 1,
                "max_difficulty": max(diffs0) if diffs0 else 1,
                "hub_titles": hubs0,
                "heuristic_title": h_title0,
                "heuristic_summary": h_sum0,
            }
        )

        # Level 1: Meso sub-clusters for larger macro areas
        if len(grp0) >= MIN_SUBCLUSTER_SIZE:
            l1_groups = _run_strict_dag_leiden(
                grp0, edge_pairs, g_nx, resolution=LEVEL1_RESOLUTION, merge_threshold=2, seed=42
            )
            # Only keep sub-clustering if Leiden actually splits into >= 2 meaningful parts
            if len(l1_groups) >= 2:
                l1_groups.sort(
                    key=lambda grp: (
                        sum(depths.get(nid, 0) for nid in grp) / max(len(grp), 1),
                        -len(grp),
                        grp[0],
                    )
                )
                for idx1, grp1 in enumerate(l1_groups):
                    c1_id = f"sub-{idx0}-{idx1}"
                    sig1 = _member_signature(grp1)
                    mean_d1 = sum(depths.get(nid, 0) for nid in grp1) / max(len(grp1), 1)
                    diffs1 = [node_map[nid].difficulty for nid in grp1 if nid in node_map]
                    h_title1, h_sum1, hubs1 = _heuristic_cluster_label(grp1, g_nx, node_map)
                    drafts.append(
                        {
                            "id": c1_id,
                            "parent_id": c0_id,
                            "level": 1,
                            "member_ids": grp1,
                            "member_signature": sig1,
                            "mean_depth": mean_d1,
                            "min_difficulty": min(diffs1) if diffs1 else 1,
                            "max_difficulty": max(diffs1) if diffs1 else 1,
                            "hub_titles": hubs1,
                            "heuristic_title": h_title1,
                            "heuristic_summary": h_sum1,
                        }
                    )

    # Identify clusters needing LLM naming (respecting cache unless force_rename=True)
    llm_results: dict[str, tuple[str, str]] = {}
    llm_provider_used = "heuristic"
    if use_llm:
        uncached = [
            d
            for d in drafts
            if force_rename
            or d["member_signature"] not in cache_rows
            or cache_rows[d["member_signature"]].provider_used == "heuristic"
        ]
        if uncached:
            llm_results, llm_provider_used = await _name_clusters_with_llm(
                uncached, node_map, provider=provider, api_key=api_key
            )
            for sig, (t, s) in llm_results.items():
                existing_cache = cache_rows.get(sig)
                if existing_cache:
                    existing_cache.title = t
                    existing_cache.summary = s
                    existing_cache.provider_used = llm_provider_used
                else:
                    row = ClusterSummaryCache(
                        member_signature=sig,
                        title=t,
                        summary=s,
                        provider_used=llm_provider_used,
                    )
                    db.add(row)
                    cache_rows[sig] = row

    # Replace ConceptCluster rows cleanly
    db.query(ConceptCluster).delete()
    db.flush()

    persisted: list[ConceptCluster] = []
    for d in drafts:
        sig = d["member_signature"]
        cached = cache_rows.get(sig)
        if cached and cached.provider_used != "heuristic":
            title, summary, is_llm = cached.title, cached.summary, True
        else:
            title, summary, is_llm = d["heuristic_title"], d["heuristic_summary"], False

        row = ConceptCluster(
            id=d["id"],
            parent_id=d["parent_id"],
            level=d["level"],
            title=title,
            summary=summary,
            mean_depth=d["mean_depth"],
            min_difficulty=d["min_difficulty"],
            max_difficulty=d["max_difficulty"],
            member_ids=d["member_ids"],
            hub_titles=d["hub_titles"],
            member_signature=sig,
            is_llm_named=is_llm,
        )
        db.add(row)
        persisted.append(row)

    db.commit()
    return get_cluster_graph(db, level=0)


def ensure_clusters_built(db: Session) -> None:
    """Synchronously ensure Leiden clusters exist and match the current concept count."""
    node_count = db.query(ConceptNode).count()
    if node_count == 0:
        return
    l0_clusters = db.query(ConceptCluster).filter(ConceptCluster.level == 0).all()
    covered = sum(len(c.member_ids) for c in l0_clusters)
    if l0_clusters and covered == node_count:
        return

    # Synchronous heuristic build (uses any existing LLM summaries already in ClusterSummaryCache!)
    g_nx, node_map, edges = load_graph_from_db(db)
    depths = compute_depths(g_nx)
    all_ids = sorted(node_map.keys())
    edge_pairs = [(e.source_id, e.target_id) for e in edges]
    cache_rows = _load_seed_cache_into_db(db)

    l0_groups = _run_strict_dag_leiden(
        all_ids, edge_pairs, g_nx, resolution=LEVEL0_RESOLUTION, merge_threshold=4, seed=42
    )
    l0_groups.sort(
        key=lambda grp: (
            sum(depths.get(nid, 0) for nid in grp) / max(len(grp), 1),
            -len(grp),
            grp[0],
        )
    )

    db.query(ConceptCluster).delete()
    db.flush()

    for idx0, grp0 in enumerate(l0_groups):
        c0_id = f"area-{idx0}"
        sig0 = _member_signature(grp0)
        mean_d0 = sum(depths.get(nid, 0) for nid in grp0) / max(len(grp0), 1)
        diffs0 = [node_map[nid].difficulty for nid in grp0 if nid in node_map]
        h_title0, h_sum0, hubs0 = _heuristic_cluster_label(grp0, g_nx, node_map)
        cached0 = cache_rows.get(sig0)
        if cached0 and cached0.provider_used != "heuristic":
            t0, s0, is_llm0 = cached0.title, cached0.summary, True
        else:
            t0, s0, is_llm0 = h_title0, h_sum0, False

        db.add(
            ConceptCluster(
                id=c0_id,
                parent_id=None,
                level=0,
                title=t0,
                summary=s0,
                mean_depth=mean_d0,
                min_difficulty=min(diffs0) if diffs0 else 1,
                max_difficulty=max(diffs0) if diffs0 else 1,
                member_ids=grp0,
                hub_titles=hubs0,
                member_signature=sig0,
                is_llm_named=is_llm0,
            )
        )

        if len(grp0) >= MIN_SUBCLUSTER_SIZE:
            l1_groups = _run_strict_dag_leiden(
                grp0, edge_pairs, g_nx, resolution=LEVEL1_RESOLUTION, merge_threshold=2, seed=42
            )
            if len(l1_groups) >= 2:
                l1_groups.sort(
                    key=lambda grp: (
                        sum(depths.get(nid, 0) for nid in grp) / max(len(grp), 1),
                        -len(grp),
                        grp[0],
                    )
                )
                for idx1, grp1 in enumerate(l1_groups):
                    c1_id = f"sub-{idx0}-{idx1}"
                    sig1 = _member_signature(grp1)
                    mean_d1 = sum(depths.get(nid, 0) for nid in grp1) / max(len(grp1), 1)
                    diffs1 = [node_map[nid].difficulty for nid in grp1 if nid in node_map]
                    h_title1, h_sum1, hubs1 = _heuristic_cluster_label(grp1, g_nx, node_map)
                    cached1 = cache_rows.get(sig1)
                    if cached1 and cached1.provider_used != "heuristic":
                        t1, s1, is_llm1 = cached1.title, cached1.summary, True
                    else:
                        t1, s1, is_llm1 = h_title1, h_sum1, False

                    db.add(
                        ConceptCluster(
                            id=c1_id,
                            parent_id=c0_id,
                            level=1,
                            title=t1,
                            summary=s1,
                            mean_depth=mean_d1,
                            min_difficulty=min(diffs1) if diffs1 else 1,
                            max_difficulty=max(diffs1) if diffs1 else 1,
                            member_ids=grp1,
                            hub_titles=hubs1,
                            member_signature=sig1,
                            is_llm_named=is_llm1,
                        )
                    )
    db.commit()


def get_cluster_graph(db: Session, level: int = 0) -> ClusterGraphPayloadOut:
    """Return all clusters at the requested level plus bundled directed edges."""
    ensure_clusters_built(db)
    _, node_map, edges = load_graph_from_db(db)

    all_clusters = db.query(ConceptCluster).all()
    children_by_parent: dict[str, list[str]] = defaultdict(list)
    for c in all_clusters:
        if c.parent_id:
            children_by_parent[c.parent_id].append(c.id)

    level_clusters = [c for c in all_clusters if c.level == level]
    level_clusters.sort(key=lambda c: (c.mean_depth, -len(c.member_ids), c.id))
    bundled_edges = _compute_bundled_edges(level_clusters, edges)

    return ClusterGraphPayloadOut(
        level=level,
        clusters=[_serialize_cluster(c, children_by_parent) for c in level_clusters],
        edges=bundled_edges,
        total_concepts=len(node_map),
        llm_named_count=sum(1 for c in level_clusters if c.is_llm_named),
    )


def expand_cluster(
    db: Session,
    cluster_id: str,
    leaf: bool = False,
) -> ClusterExpandOut | None:
    """
    Expand a cluster into its Level-1 sub-clusters (if present and leaf=False),
    or directly into its leaf ConceptNode cards + internal prerequisite edges.
    """
    ensure_clusters_built(db)
    cluster = db.query(ConceptCluster).filter(ConceptCluster.id == cluster_id).first()
    if not cluster:
        return None

    g_nx, node_map, edges = load_graph_from_db(db)
    depths = compute_depths(g_nx)

    all_clusters = db.query(ConceptCluster).all()
    children_by_parent: dict[str, list[str]] = defaultdict(list)
    for c in all_clusters:
        if c.parent_id:
            children_by_parent[c.parent_id].append(c.id)

    child_clusters = [c for c in all_clusters if c.parent_id == cluster_id]
    child_clusters.sort(key=lambda c: (c.mean_depth, -len(c.member_ids), c.id))

    if child_clusters and not leaf:
        child_edges = _compute_bundled_edges(child_clusters, edges)
        return ClusterExpandOut(
            cluster=_serialize_cluster(cluster, children_by_parent),
            child_clusters=[_serialize_cluster(c, children_by_parent) for c in child_clusters],
            child_cluster_edges=child_edges,
            nodes=[],
            edges=[],
        )

    member_set = set(cluster.member_ids)
    nodes_out = [
        serialize_node(node_map[nid], g_nx, depths)
        for nid in sorted(member_set, key=lambda x: (depths.get(x, 0), node_map[x].title))
        if nid in node_map
    ]
    edges_out = [
        serialize_edge(e)
        for e in edges
        if e.source_id in member_set and e.target_id in member_set
    ]

    # Map every concept to its Level-0 macro area so external context portals know where to jump
    node_to_area: dict[str, tuple[str, str]] = {}
    for c in all_clusters:
        if c.level == 0:
            for nid in c.member_ids:
                node_to_area[nid] = (c.id, c.title)

    ext_prereq_ids: set[str] = set()
    ext_unlock_ids: set[str] = set()
    ext_edges_out = []
    for e in edges:
        if e.source_id not in member_set and e.target_id in member_set and e.source_id in node_map:
            ext_prereq_ids.add(e.source_id)
            ext_edges_out.append(serialize_edge(e))
        elif e.source_id in member_set and e.target_id not in member_set and e.target_id in node_map:
            ext_unlock_ids.add(e.target_id)
            ext_edges_out.append(serialize_edge(e))

    # Avoid placing the same external node in both prereqs and unlocks
    ext_unlock_ids -= ext_prereq_ids

    external_prereq_nodes = [
        ExternalContextNodeOut(
            node=serialize_node(node_map[nid], g_nx, depths),
            area_id=node_to_area.get(nid, (None, None))[0],
            area_title=node_to_area.get(nid, (None, None))[1],
        )
        for nid in sorted(ext_prereq_ids, key=lambda x: (depths.get(x, 0), node_map[x].title))
    ]
    external_unlock_nodes = [
        ExternalContextNodeOut(
            node=serialize_node(node_map[nid], g_nx, depths),
            area_id=node_to_area.get(nid, (None, None))[0],
            area_title=node_to_area.get(nid, (None, None))[1],
        )
        for nid in sorted(ext_unlock_ids, key=lambda x: (depths.get(x, 0), node_map[x].title))
    ]

    return ClusterExpandOut(
        cluster=_serialize_cluster(cluster, children_by_parent),
        child_clusters=[],
        child_cluster_edges=[],
        nodes=nodes_out,
        edges=edges_out,
        external_prereq_nodes=external_prereq_nodes,
        external_unlock_nodes=external_unlock_nodes,
        external_edges=ext_edges_out,
    )
