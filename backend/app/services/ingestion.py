import networkx as nx
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import ConceptEdge, ConceptNode, IngestionJob
from app.services.ai_provider import extract_knowledge_dag
from app.services.graph_engine import load_graph_from_db, slugify, would_create_cycle


def validate_and_sanitize_extraction(
    db: Session,
    raw_nodes: list[dict],
    raw_edges: list[dict],
) -> tuple[list[dict], list[dict], dict]:
    """
    Validate extracted nodes & edges against the live DAG:
    - Normalizes IDs and fields
    - Deduplicates against existing DB nodes
    - Guarantees strict DAG acyclicity by rejecting any edge that would form a cycle
    """
    g, existing_map, _ = load_graph_from_db(db)
    sim_g = g.copy()

    clean_nodes: list[dict] = []
    seen_batch_ids: set[str] = set()
    existing_linked: list[str] = []
    skipped_duplicates: list[str] = []

    for item in raw_nodes:
        title = str(item.get("title", "")).strip()
        if not title:
            continue
        cid = slugify(str(item.get("id") or title))
        if cid in seen_batch_ids:
            skipped_duplicates.append(cid)
            continue
        seen_batch_ids.add(cid)

        if cid in existing_map:
            existing_linked.append(cid)
            continue

        difficulty = int(item.get("difficulty", 3))
        difficulty = max(1, min(5, difficulty))
        est_hours = float(item.get("estimated_hours", 3.0))
        est_hours = max(0.5, min(40.0, est_hours))

        clean_node = {
            "id": cid,
            "title": title[:200],
            "domain": str(item.get("domain") or "Frontier Research")[:80],
            "subdomain": str(item.get("subdomain") or "General")[:120],
            "summary": str(item.get("summary") or f"Academic concept: {title}"),
            "difficulty": difficulty,
            "estimated_hours": round(est_hours, 1),
            "is_frontier": bool(item.get("is_frontier", difficulty >= 5)),
            "satisfaction_status": str(item.get("satisfaction_status") or "satisfied"),
            "keywords": [str(k).strip() for k in (item.get("keywords") or []) if str(k).strip()][:10],
            "resources": item.get("resources") if isinstance(item.get("resources"), list) else [],
            "learning_material": str(item.get("learning_material") or ""),
            "diagnostic_question": item.get("diagnostic_question"),
        }
        clean_nodes.append(clean_node)
        sim_g.add_node(cid)

    clean_edges: list[dict] = []
    rejected_cycles: list[dict] = []
    rejected_missing: list[dict] = []
    existing_edge_pairs = set(g.edges())
    batch_edge_pairs: set[tuple[str, str]] = set()

    for e in raw_edges:
        src = slugify(str(e.get("source_id", "")))
        tgt = slugify(str(e.get("target_id", "")))
        if not src or not tgt or src == tgt:
            continue
        if src not in sim_g or tgt not in sim_g:
            rejected_missing.append({"source_id": src, "target_id": tgt})
            continue
        if (src, tgt) in existing_edge_pairs or (src, tgt) in batch_edge_pairs:
            continue
        if would_create_cycle(sim_g, src, tgt):
            rejected_cycles.append({"source_id": src, "target_id": tgt, "reason": "Would create cycle"})
            continue

        sim_g.add_edge(src, tgt)
        batch_edge_pairs.add((src, tgt))
        strength = e.get("strength", "required")
        if strength not in ("required", "recommended"):
            strength = "required"
        clean_edges.append(
            {
                "source_id": src,
                "target_id": tgt,
                "strength": strength,
                "rationale": e.get("rationale"),
            }
        )

    is_dag = nx.is_directed_acyclic_graph(sim_g)
    report = {
        "new_nodes_count": len(clean_nodes),
        "new_edges_count": len(clean_edges),
        "existing_nodes_linked": existing_linked,
        "skipped_duplicates": skipped_duplicates,
        "rejected_cycle_edges": rejected_cycles,
        "rejected_missing_endpoints": rejected_missing,
        "dag_valid": is_dag,
    }
    return clean_nodes, clean_edges, report


def commit_ingestion_job(db: Session, job: IngestionJob) -> IngestionJob:
    """Merge a validated ingestion job into the live knowledge DAG."""
    if job.status == "committed":
        return job

    # Re-validate right before committing to handle concurrent imports safely
    clean_nodes, clean_edges, report = validate_and_sanitize_extraction(
        db, job.extracted_nodes or [], job.extracted_edges or []
    )

    for n in clean_nodes:
        db.add(ConceptNode(**n))
    db.flush()

    for e in clean_edges:
        db.add(ConceptEdge(**e))

    job.extracted_nodes = clean_nodes
    job.extracted_edges = clean_edges
    job.validation_report = {**report, "committed": True}
    job.status = "committed"
    db.commit()
    db.refresh(job)
    return job


async def run_ingestion_job_background(
    job_id: str,
    domain_hint: str | None = None,
    target_node_count: int = 12,
    requested_provider: str | None = None,
) -> None:
    """Async background worker that processes a queued bulk ingestion job."""
    db = SessionLocal()
    try:
        job = db.query(IngestionJob).filter(IngestionJob.id == job_id).first()
        if not job:
            return
        job.status = "processing"
        db.commit()

        existing_nodes = db.query(ConceptNode).all()
        anchors = [{"id": n.id, "title": n.title} for n in existing_nodes]

        provider_used, extracted = await extract_knowledge_dag(
            mode=job.mode,
            title=job.title,
            input_payload=job.input_payload,
            existing_anchors=anchors,
            domain_hint=domain_hint,
            target_node_count=target_node_count,
            requested_provider=requested_provider,
        )

        clean_nodes, clean_edges, report = validate_and_sanitize_extraction(
            db,
            extracted.get("nodes", []),
            extracted.get("edges", []),
        )

        job.provider_used = provider_used
        job.extracted_nodes = clean_nodes
        job.extracted_edges = clean_edges
        job.validation_report = report
        job.status = "preview_ready"
        db.commit()

        if job.auto_commit:
            commit_ingestion_job(db, job)
    except Exception as exc:
        job = db.query(IngestionJob).filter(IngestionJob.id == job_id).first()
        if job:
            job.status = "failed"
            job.error_message = str(exc)
            db.commit()
    finally:
        db.close()
