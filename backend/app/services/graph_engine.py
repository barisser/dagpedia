import heapq
import re
from collections import deque

import networkx as nx
from sqlalchemy.orm import Session

from app.models import ConceptEdge, ConceptNode
from app.schemas import (
    ConceptEdgeOut,
    ConceptNodeOut,
    DependencyLinkOut,
    DiagnosticPromptOut,
    LearningPathOut,
    LearningPathStep,
    MasteryStatus,
    SearchResultOut,
)


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:110] or "concept"


def build_nx_graph(
    nodes: list[ConceptNode], edges: list[ConceptEdge]
) -> tuple[nx.DiGraph, dict[str, ConceptNode]]:
    g = nx.DiGraph()
    node_map: dict[str, ConceptNode] = {}
    for n in nodes:
        g.add_node(n.id)
        node_map[n.id] = n
    for e in edges:
        if e.source_id in node_map and e.target_id in node_map and e.source_id != e.target_id:
            g.add_edge(e.source_id, e.target_id, strength=e.strength, id=e.id, rationale=e.rationale)
    return g, node_map


def compute_depths(g: nx.DiGraph) -> dict[str, int]:
    """Longest-path depth from any root node (in-degree 0) in a DAG."""
    depths: dict[str, int] = {n: 0 for n in g.nodes()}
    try:
        order = list(nx.topological_sort(g))
    except nx.NetworkXUnfeasible:
        return depths
    for u in order:
        for v in g.successors(u):
            if depths[u] + 1 > depths[v]:
                depths[v] = depths[u] + 1
    return depths


def would_create_cycle(g: nx.DiGraph, source_id: str, target_id: str) -> bool:
    if source_id == target_id:
        return True
    if source_id not in g or target_id not in g:
        return False
    # Adding source -> target creates a cycle iff target can already reach source
    return nx.has_path(g, target_id, source_id)


def serialize_node(
    node: ConceptNode,
    g: nx.DiGraph,
    depths: dict[str, int],
    node_map: dict[str, ConceptNode] | None = None,
    include_details: bool = False,
) -> ConceptNodeOut:
    prereqs = sorted(g.predecessors(node.id)) if node.id in g else []
    unlocks = sorted(g.successors(node.id)) if node.id in g else []

    prereqs_detail: list[DependencyLinkOut] = []
    unlocks_detail: list[DependencyLinkOut] = []
    if include_details and node_map is not None:
        for pid in prereqs:
            if pid in node_map:
                edata = g.get_edge_data(pid, node.id) or {}
                pnode = node_map[pid]
                prereqs_detail.append(
                    DependencyLinkOut(
                        node_id=pid,
                        title=pnode.title,
                        domain=pnode.domain,
                        difficulty=pnode.difficulty,
                        strength=edata.get("strength", "required"),
                        rationale=edata.get("rationale"),
                    )
                )
        for uid in unlocks:
            if uid in node_map:
                edata = g.get_edge_data(node.id, uid) or {}
                unode = node_map[uid]
                unlocks_detail.append(
                    DependencyLinkOut(
                        node_id=uid,
                        title=unode.title,
                        domain=unode.domain,
                        difficulty=unode.difficulty,
                        strength=edata.get("strength", "required"),
                        rationale=edata.get("rationale"),
                    )
                )

    return ConceptNodeOut(
        id=node.id,
        title=node.title,
        domain=node.domain,
        subdomain=node.subdomain,
        summary=node.summary,
        difficulty=node.difficulty,
        estimated_hours=node.estimated_hours,
        is_frontier=node.is_frontier,
        satisfaction_status=getattr(node, "satisfaction_status", "satisfied") or "satisfied",
        keywords=node.keywords or [],
        resources=node.resources or [],
        learning_material=node.learning_material or "",
        diagnostic_question=node.diagnostic_question,
        depth=depths.get(node.id, 0),
        prerequisite_ids=prereqs,
        unlock_ids=unlocks,
        prerequisites_detail=prereqs_detail,
        unlocks_detail=unlocks_detail,
    )


def serialize_edge(edge: ConceptEdge) -> ConceptEdgeOut:
    return ConceptEdgeOut(
        id=edge.id,
        source_id=edge.source_id,
        target_id=edge.target_id,
        strength=edge.strength,
        rationale=edge.rationale,
    )


def compute_knowledge_frontier(
    g: nx.DiGraph, mastery: dict[str, MasteryStatus]
) -> list[str]:
    """
    Knowledge frontier = concepts NOT yet marked 'known' whose prerequisites
    are ALL marked 'known' (or which have no prerequisites).
    """
    frontier: list[str] = []
    for node_id in g.nodes():
        if mastery.get(node_id, "unknown") == "known":
            continue
        prereqs = list(g.predecessors(node_id))
        if all(mastery.get(p, "unknown") == "known" for p in prereqs):
            frontier.append(node_id)
    return sorted(frontier)


def compute_learning_path(
    g: nx.DiGraph,
    node_map: dict[str, ConceptNode],
    mastery: dict[str, MasteryStatus],
    target_ids: list[str],
    include_familiar: bool = True,
) -> LearningPathOut:
    """
    Trace the minimal learning path from the learner's current knowledge frontier
    to one or more target concept nodes.
    """
    valid_targets = [t for t in target_ids if t in g]
    if not valid_targets:
        return LearningPathOut(
            target_ids=[],
            steps=[],
            already_known_ids=[],
            frontier_entry_ids=[],
            total_nodes_in_cone=0,
            remaining_nodes=0,
            estimated_hours_remaining=0.0,
            completion_percent=100.0,
        )

    # 1. Full prerequisite cone for progress metrics
    full_cone: set[str] = set(valid_targets)
    for t in valid_targets:
        full_cone.update(nx.ancestors(g, t))

    already_known_in_cone = sorted(
        n for n in full_cone if mastery.get(n, "unknown") == "known"
    )

    # 2. Reverse traversal from targets, stopping at 'known' nodes (frontier pruning)
    needed: set[str] = set()
    queue: deque[str] = deque()
    for t in valid_targets:
        status = mastery.get(t, "unknown")
        if status != "known":
            needed.add(t)
            queue.append(t)

    while queue:
        curr = queue.popleft()
        for prereq in g.predecessors(curr):
            if prereq in needed:
                continue
            status = mastery.get(prereq, "unknown")
            if status == "known":
                continue
            if not include_familiar and status == "familiar" and prereq not in valid_targets:
                continue
            needed.add(prereq)
            queue.append(prereq)

    # 3. Priority topological sort of the needed subgraph
    # Prefer familiar nodes first, then lower depth, then lower difficulty
    depths = compute_depths(g)
    sub = g.subgraph(needed)
    in_deg = {n: sub.in_degree(n) for n in sub.nodes()}

    def node_priority(nid: str) -> tuple[int, int, int, str]:
        status = mastery.get(nid, "unknown")
        status_rank = 0 if status == "familiar" else 1
        return (status_rank, depths.get(nid, 0), node_map[nid].difficulty, node_map[nid].title)

    heap: list[tuple[tuple[int, int, int, str], str]] = []
    for nid, deg in in_deg.items():
        if deg == 0:
            heapq.heappush(heap, (node_priority(nid), nid))

    ordered_ids: list[str] = []
    while heap:
        _, u = heapq.heappop(heap)
        ordered_ids.append(u)
        for v in sub.successors(u):
            in_deg[v] -= 1
            if in_deg[v] == 0:
                heapq.heappush(heap, (node_priority(v), v))

    # Fallback if somehow a cycle existed in DB
    if len(ordered_ids) < len(needed):
        for nid in needed:
            if nid not in ordered_ids:
                ordered_ids.append(nid)

    steps: list[LearningPathStep] = []
    frontier_entry_ids: list[str] = []
    total_hours = 0.0
    target_set = set(valid_targets)

    for idx, nid in enumerate(ordered_ids, start=1):
        node = node_map[nid]
        status = mastery.get(nid, "unknown")
        prereqs_in_path = sorted(p for p in g.predecessors(nid) if p in needed)
        is_entry = len(prereqs_in_path) == 0
        if is_entry:
            frontier_entry_ids.append(nid)

        eff_hours = round(node.estimated_hours * (0.4 if status == "familiar" else 1.0), 1)
        total_hours += eff_hours

        steps.append(
            LearningPathStep(
                order=idx,
                node=serialize_node(node, g, depths),
                mastery=status,
                is_frontier_entry=is_entry,
                is_target=nid in target_set,
                effective_hours=eff_hours,
                prerequisite_ids_in_path=prereqs_in_path,
            )
        )

    total_cone = len(full_cone)
    # Credit known=1.0, familiar=0.5 for completion bar
    weighted_done = sum(
        1.0
        if mastery.get(n, "unknown") == "known"
        else (0.5 if mastery.get(n, "unknown") == "familiar" else 0.0)
        for n in full_cone
    )
    completion_pct = round((weighted_done / total_cone) * 100.0, 1) if total_cone else 100.0

    return LearningPathOut(
        target_ids=valid_targets,
        steps=steps,
        already_known_ids=already_known_in_cone,
        frontier_entry_ids=frontier_entry_ids,
        total_nodes_in_cone=total_cone,
        remaining_nodes=len(steps),
        estimated_hours_remaining=round(total_hours, 1),
        completion_percent=completion_pct,
    )


def search_concepts(
    g: nx.DiGraph,
    node_map: dict[str, ConceptNode],
    query: str,
    domain: str | None = None,
    limit: int = 12,
) -> list[SearchResultOut]:
    q = query.strip().lower()
    if not q:
        return []

    tokens = [t for t in re.split(r"\s+", q) if t]
    depths = compute_depths(g)
    results: list[SearchResultOut] = []

    for nid, node in node_map.items():
        if domain and node.domain.lower() != domain.lower():
            continue

        title_l = node.title.lower()
        summary_l = node.summary.lower()
        domain_l = f"{node.domain} {node.subdomain}".lower()
        keywords_l = [k.lower() for k in (node.keywords or [])]

        score = 0.0
        reason = ""

        if title_l == q:
            score += 100.0
            reason = "Exact title match"
        elif title_l.startswith(q):
            score += 75.0
            reason = "Title prefix match"
        elif q in title_l:
            score += 55.0
            reason = "Title match"

        for kw in keywords_l:
            if kw == q:
                score += 65.0
                reason = reason or f"Exact keyword: {kw}"
            elif q in kw:
                score += 35.0
                reason = reason or f"Keyword: {kw}"

        if q in domain_l:
            score += 20.0
            reason = reason or f"Domain: {node.domain}"

        if q in summary_l:
            score += 15.0
            reason = reason or "Concept summary match"

        # Multi-token partial matching
        token_hits = 0
        for tok in tokens:
            if tok in title_l:
                score += 14.0
                token_hits += 1
            elif any(tok in kw for kw in keywords_l):
                score += 10.0
                token_hits += 1
            elif tok in summary_l or tok in domain_l:
                score += 5.0
                token_hits += 1

        if token_hits == len(tokens) and len(tokens) > 1:
            score += 18.0
            reason = reason or "All query terms matched"

        if score > 0:
            results.append(
                SearchResultOut(
                    node=serialize_node(node, g, depths),
                    score=round(score, 2),
                    match_reason=reason or "Related concept",
                )
            )

    results.sort(key=lambda r: (-r.score, r.node.difficulty, r.node.title))
    return results[:limit]


def pick_diagnostic_nodes(
    g: nx.DiGraph,
    node_map: dict[str, ConceptNode],
    mastery: dict[str, MasteryStatus],
    explicit_ids: set[str],
    domain: str | None = None,
    target_id: str | None = None,
    exclude_ids: set[str] | None = None,
    count: int = 1,
) -> list[DiagnosticPromptOut]:
    """
    Adaptive DAG binary-search diagnostic:
    Selects concepts that maximize information gain across unassessed nodes.
    If the learner knows a mid-level concept, we can infer its ancestors;
    if they don't, we know their frontier lies below it.
    """
    exclude = exclude_ids or set()
    candidates = set(g.nodes())

    if target_id and target_id in g:
        candidates = set(nx.ancestors(g, target_id)) | {target_id}

    if domain:
        candidates = {n for n in candidates if node_map[n].domain.lower() == domain.lower()}

    # Only probe nodes not yet explicitly assessed and not already known
    unassessed = {
        n
        for n in candidates
        if n not in exclude and n not in explicit_ids and mastery.get(n, "unknown") != "known"
    }
    if not unassessed:
        return []

    depths = compute_depths(g)
    scored: list[tuple[float, str, int, int]] = []
    for nid in unassessed:
        anc = len(nx.ancestors(g, nid) & unassessed)
        desc = len(nx.descendants(g, nid) & unassessed)
        # Poset binary search heuristic: maximize balance min(anc+1, desc+1) + reach
        info_gain = min(anc + 1, desc + 1) * 2.0 + 0.35 * (anc + desc)
        # Slight boost for nodes that already have a crafted diagnostic question
        if node_map[nid].diagnostic_question:
            info_gain += 0.5
        scored.append((info_gain, nid, anc, desc))

    scored.sort(key=lambda x: (-x[0], abs(x[2] - x[3]), node_map[x[1]].difficulty))

    prompts: list[DiagnosticPromptOut] = []
    for gain, nid, anc, desc in scored[:count]:
        node = node_map[nid]
        q = node.diagnostic_question or (
            f"Could you explain the core idea of {node.title} and apply it to a new problem without looking it up?"
        )
        prompts.append(
            DiagnosticPromptOut(
                node=serialize_node(node, g, depths),
                question=q,
                ancestors_count=anc,
                descendants_count=desc,
                information_gain=round(gain, 2),
            )
        )
    return prompts


def load_graph_from_db(db: Session) -> tuple[nx.DiGraph, dict[str, ConceptNode], list[ConceptEdge]]:
    nodes = db.query(ConceptNode).all()
    edges = db.query(ConceptEdge).all()
    g, node_map = build_nx_graph(nodes, edges)
    return g, node_map, edges
