from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ConceptEdge, ConceptNode
from app.schemas import (
    ClusterExpandOut,
    ClusterGraphPayloadOut,
    ClusterRebuildRequest,
    ConceptEdgeCreate,
    ConceptEdgeOut,
    ConceptNodeCreate,
    ConceptNodeOut,
    EnrichNodeRequest,
    GraphPayloadOut,
    SearchResultOut,
)
from app.services.clustering import (
    expand_cluster,
    get_cluster_graph,
    rebuild_clusters,
)
from app.services.dag_rules import DAG_RULES_PROMPT_BLOCK
from app.services.graph_engine import (
    compute_depths,
    load_graph_from_db,
    search_concepts,
    serialize_edge,
    serialize_node,
    slugify,
    would_create_cycle,
)
from app.services.manuscript_ingest import _call_llm_json
from app.services.ai_provider import get_provider_status

router = APIRouter(prefix="/api", tags=["graph"])


@router.get("/graph", response_model=GraphPayloadOut)
def get_graph(
    domain: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    g, node_map, edges = load_graph_from_db(db)
    depths = compute_depths(g)

    all_domains = sorted({n.domain for n in node_map.values()})

    if domain:
        filtered_ids = {
            nid for nid, n in node_map.items() if n.domain.lower() == domain.lower()
        }
        nodes_out = [
            serialize_node(node_map[nid], g, depths)
            for nid in sorted(filtered_ids, key=lambda x: (depths.get(x, 0), node_map[x].title))
        ]
        edges_out = [
            serialize_edge(e)
            for e in edges
            if e.source_id in filtered_ids and e.target_id in filtered_ids
        ]
    else:
        nodes_out = [
            serialize_node(node_map[nid], g, depths)
            for nid in sorted(node_map.keys(), key=lambda x: (depths.get(x, 0), node_map[x].title))
        ]
        edges_out = [serialize_edge(e) for e in edges]

    frontier_count = sum(1 for n in node_map.values() if n.is_frontier)
    unsatisfied_count = sum(
        1 for n in node_map.values() if getattr(n, "satisfaction_status", "satisfied") == "unsatisfied"
    )
    max_depth = max(depths.values(), default=0)

    return GraphPayloadOut(
        nodes=nodes_out,
        edges=edges_out,
        domains=all_domains,
        stats={
            "total_nodes": len(node_map),
            "total_edges": len(edges),
            "frontier_research_nodes": frontier_count,
            "unsatisfied_nodes": unsatisfied_count,
            "max_depth": max_depth,
        },
    )


@router.get("/graph/clusters", response_model=ClusterGraphPayloadOut)
def get_graph_clusters(
    level: int = Query(default=0, ge=0, le=1),
    db: Session = Depends(get_db),
):
    """Return organically computed Leiden hierarchical clusters + bundled directed edges."""
    return get_cluster_graph(db, level=level)


@router.get("/graph/clusters/{cluster_id}/expand", response_model=ClusterExpandOut)
def expand_graph_cluster(
    cluster_id: str,
    leaf: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    """Expand a cluster into its sub-clusters (or leaf concept cards when leaf=true or indivisible)."""
    out = expand_cluster(db, cluster_id=cluster_id, leaf=leaf)
    if out is None:
        raise HTTPException(status_code=404, detail="Cluster not found")
    return out


@router.post("/graph/clusters/rebuild", response_model=ClusterGraphPayloadOut)
async def rebuild_graph_clusters(
    payload: ClusterRebuildRequest,
    db: Session = Depends(get_db),
):
    """Recompute the Leiden hierarchy and optionally name uncached clusters via LLM."""
    return await rebuild_clusters(
        db,
        use_llm=payload.use_llm,
        force_rename=payload.force_rename,
        provider=payload.provider,
        api_key=payload.api_key,
    )


@router.get("/nodes/search", response_model=list[SearchResultOut])
def search_nodes(
    q: str = Query(..., min_length=1),
    domain: str | None = Query(default=None),
    limit: int = Query(default=12, ge=1, le=50),
    db: Session = Depends(get_db),
):
    g, node_map, _ = load_graph_from_db(db)
    return search_concepts(g, node_map, query=q, domain=domain, limit=limit)


@router.get("/nodes/{node_id}", response_model=ConceptNodeOut)
def get_node(node_id: str, db: Session = Depends(get_db)):
    g, node_map, _ = load_graph_from_db(db)
    if node_id not in node_map:
        raise HTTPException(status_code=404, detail="Concept node not found")
    depths = compute_depths(g)
    return serialize_node(node_map[node_id], g, depths, node_map=node_map, include_details=True)


@router.post("/nodes/{node_id}/enrich", response_model=ConceptNodeOut)
async def enrich_node_lesson(
    node_id: str,
    payload: EnrichNodeRequest,
    db: Session = Depends(get_db),
):
    """
    Expand a concept's Learning Material into a thorough, 5-section academic wiki
    explanation with LaTeX equations and inline [[concept-id|Label]] wiki hyperlinks.
    """
    g, node_map, _ = load_graph_from_db(db)
    if node_id not in node_map:
        raise HTTPException(status_code=404, detail="Concept node not found")

    node = node_map[node_id]
    prereqs = [node_map[pid] for pid in g.predecessors(node_id) if pid in node_map]
    unlocks = [node_map[uid] for uid in g.successors(node_id) if uid in node_map]

    status = get_provider_status()
    req_prov = (payload.provider or "").lower().strip()
    if payload.api_key and req_prov in ("gemini", "openai", "anthropic"):
        provider = req_prov
    elif req_prov in status["configured_providers"]:
        provider = req_prov
    else:
        provider = status["active_provider"]

    if provider in ("gemini", "openai", "anthropic"):
        prereq_desc = "\n".join(f"- [[{p.id}|{p.title}]]: {p.summary}" for p in prereqs) or "(None — foundational root)"
        unlock_desc = "\n".join(f"- [[{u.id}|{u.title}]]: {u.summary}" for u in unlocks) or "(Current frontier leaf)"
        sys_prompt = (
            f"You are writing a high-rigor academic encyclopedia lesson for LearnGraph.\n{DAG_RULES_PROMPT_BLOCK}\n"
            f'Return ONLY valid JSON: {{"learning_material": "markdown string with LaTeX and [[concept-id|Label]] links", "diagnostic_question": "sharp question"}}'
        )
        usr_prompt = (
            f"Concept: {node.title} (id: {node.id}, Domain: {node.domain}, Lv.{node.difficulty})\n"
            f"Overview: {node.summary}\n\n"
            f"Direct Prerequisites (ASSUME the reader already understands these — link to them using [[id|Title]]):\n{prereq_desc}\n\n"
            f"Unlocks Next (link to these where helpful):\n{unlock_desc}\n\n"
            f"Write a thorough, clear, textbook-grade Learning Material section (300-500 words) with exact equations, a worked example, and pitfalls."
        )
        _, res = await _call_llm_json(sys_prompt, usr_prompt, provider, api_key_override=payload.api_key)
        if res.get("learning_material"):
            node.learning_material = str(res["learning_material"])
        if res.get("diagnostic_question"):
            node.diagnostic_question = str(res["diagnostic_question"])
    else:
        # Structured deterministic expansion when no LLM key is provided
        prereq_links = ", ".join(f"[[{p.id}|{p.title}]]" for p in prereqs) or "foundational mathematical reasoning"
        unlock_links = ", ".join(f"[[{u.id}|{u.title}]]" for u in unlocks) or "advanced frontier research"
        existing_body = (node.learning_material or "").strip()
        if "### Pitfalls" not in existing_body:
            expanded = (
                f"### Motivation & Problem Statement\n"
                f"**{node.title}** addresses a specific conceptual or computational limitation left open by {prereq_links}. "
                f"{node.summary}\n\n"
                f"{existing_body}\n\n"
                f"### Connections & Downstream Impact\n"
                f"Building directly on {prereq_links}, mastering **{node.title}** provides the exact machinery needed to study {unlock_links}.\n\n"
                f"### Pitfalls, Assumptions & Edge Cases\n"
                f"- Verify every prerequisite assumption from {prereq_links} before applying **{node.title}** to out-of-distribution or high-dimensional regimes.\n"
                f"- *Configure a Gemini, OpenAI, or Anthropic API key to generate full mathematical derivations and custom worked numerical examples for this page.*"
            )
            node.learning_material = expanded.strip()

    db.commit()
    db.refresh(node)
    g, node_map, _ = load_graph_from_db(db)
    depths = compute_depths(g)
    return serialize_node(node_map[node_id], g, depths, node_map=node_map, include_details=True)


@router.post("/nodes", response_model=ConceptNodeOut, status_code=201)
def create_node(payload: ConceptNodeCreate, db: Session = Depends(get_db)):
    g, node_map, _ = load_graph_from_db(db)
    cid = slugify(payload.id or payload.title)
    if cid in node_map:
        raise HTTPException(status_code=409, detail=f"Concept '{cid}' already exists")

    node = ConceptNode(
        id=cid,
        title=payload.title,
        domain=payload.domain,
        subdomain=payload.subdomain,
        summary=payload.summary,
        difficulty=payload.difficulty,
        estimated_hours=payload.estimated_hours,
        is_frontier=payload.is_frontier,
        keywords=payload.keywords,
        resources=payload.resources,
        learning_material=payload.learning_material,
        diagnostic_question=payload.diagnostic_question,
    )
    db.add(node)
    db.flush()

    for prereq_id in payload.prerequisite_ids:
        if prereq_id in node_map and prereq_id != cid:
            db.add(ConceptEdge(source_id=prereq_id, target_id=cid, strength="required"))

    db.commit()
    g, node_map, _ = load_graph_from_db(db)
    depths = compute_depths(g)
    return serialize_node(node_map[cid], g, depths)


@router.post("/edges", response_model=ConceptEdgeOut, status_code=201)
def create_edge(payload: ConceptEdgeCreate, db: Session = Depends(get_db)):
    g, node_map, _ = load_graph_from_db(db)
    if payload.source_id not in node_map or payload.target_id not in node_map:
        raise HTTPException(status_code=404, detail="Source or target node does not exist")
    if would_create_cycle(g, payload.source_id, payload.target_id):
        raise HTTPException(
            status_code=400,
            detail="Edge rejected: adding this prerequisite would create a cycle in the DAG",
        )

    existing = (
        db.query(ConceptEdge)
        .filter(
            ConceptEdge.source_id == payload.source_id,
            ConceptEdge.target_id == payload.target_id,
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail="Prerequisite edge already exists")

    edge = ConceptEdge(
        source_id=payload.source_id,
        target_id=payload.target_id,
        strength=payload.strength,
        rationale=payload.rationale,
    )
    db.add(edge)
    db.commit()
    db.refresh(edge)
    return serialize_edge(edge)
