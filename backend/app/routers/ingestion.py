import re

import httpx
from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ConceptNode, IngestionJob
from app.schemas import (
    AIProviderStatusOut,
    BacktrackRequest,
    BacktrackResultOut,
    ConceptNodeOut,
    IngestionJobCreateRequest,
    IngestionJobOut,
    ManuscriptIngestOut,
    ResolveUnsatisfiedOut,
    ResolveUnsatisfiedRequest,
)
from app.services.ai_provider import backtrack_concept_dag, get_provider_status
from app.services.graph_engine import compute_depths, load_graph_from_db, serialize_node, slugify
from app.services.ingestion import (
    commit_ingestion_job,
    run_ingestion_job_background,
    validate_and_sanitize_extraction,
)
from app.services.manuscript_ingest import (
    extract_text_from_pdf_bytes,
    ingest_manuscript_recursive,
)
from app.services.resolver_job import run_resolve_unsatisfied_job

router = APIRouter(prefix="/api/ingestion", tags=["ingestion"])


def _serialize_job(job: IngestionJob) -> IngestionJobOut:
    return IngestionJobOut(
        id=job.id,
        mode=job.mode,
        title=job.title,
        provider_used=job.provider_used,
        status=job.status,
        auto_commit=job.auto_commit,
        extracted_nodes=job.extracted_nodes or [],
        extracted_edges=job.extracted_edges or [],
        validation_report=job.validation_report or {},
        error_message=job.error_message,
        created_at=job.created_at,
        updated_at=job.updated_at,
    )


@router.get("/status", response_model=AIProviderStatusOut)
def ingestion_provider_status():
    return AIProviderStatusOut(**get_provider_status())


@router.get("/jobs", response_model=list[IngestionJobOut])
def list_ingestion_jobs(db: Session = Depends(get_db)):
    jobs = (
        db.query(IngestionJob)
        .order_by(IngestionJob.created_at.desc())
        .limit(30)
        .all()
    )
    return [_serialize_job(j) for j in jobs]


@router.get("/jobs/{job_id}", response_model=IngestionJobOut)
def get_ingestion_job(job_id: str, db: Session = Depends(get_db)):
    job = db.query(IngestionJob).filter(IngestionJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Ingestion job not found")
    return _serialize_job(job)


@router.post("/jobs", response_model=IngestionJobOut, status_code=202)
def create_ingestion_job(
    payload: IngestionJobCreateRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    job = IngestionJob(
        mode=payload.mode,
        title=payload.title.strip(),
        input_payload=payload.input_payload,
        auto_commit=payload.auto_commit,
        provider_used=payload.provider or "auto",
        status="queued",
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    background_tasks.add_task(
        run_ingestion_job_background,
        job.id,
        payload.domain_hint,
        payload.target_node_count,
        payload.provider,
    )
    return _serialize_job(job)


@router.post("/jobs/{job_id}/commit", response_model=IngestionJobOut)
def commit_job(job_id: str, db: Session = Depends(get_db)):
    job = db.query(IngestionJob).filter(IngestionJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Ingestion job not found")
    if job.status not in ("preview_ready", "committed"):
        raise HTTPException(
            status_code=400,
            detail=f"Job cannot be committed from status '{job.status}'",
        )
    job = commit_ingestion_job(db, job)
    return _serialize_job(job)


def _safe_llm_error_detail(exc: Exception) -> str:
    msg = re.sub(r"key=[^&\s'\"]+", "key=REDACTED", str(exc))
    if isinstance(exc, httpx.HTTPStatusError):
        body = exc.response.text[:300] if exc.response is not None else ""
        return f"AI provider error ({exc.response.status_code}): {body or msg}"
    return f"AI extraction error: {msg}"


@router.post("/backtrack", response_model=BacktrackResultOut)
async def backtrack_keyword(
    payload: BacktrackRequest,
    db: Session = Depends(get_db),
):
    """
    Add a keyword to the DAG and let AI backtrack all missing atomic prerequisite
    concepts until every branch connects to existing anchor nodes in the graph.
    """
    existing_nodes = db.query(ConceptNode).all()
    existing_ids = {n.id for n in existing_nodes}
    anchors = [{"id": n.id, "title": n.title} for n in existing_nodes]

    try:
        provider_used, extracted = await backtrack_concept_dag(
            keyword=payload.keyword.strip(),
            existing_anchors=anchors,
            domain_hint=payload.domain_hint,
            max_new_nodes=payload.max_new_nodes,
            requested_provider=payload.provider,
            api_key_override=payload.api_key,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=_safe_llm_error_detail(exc)) from exc

    clean_nodes, clean_edges, report = validate_and_sanitize_extraction(
        db,
        extracted.get("nodes", []),
        extracted.get("edges", []),
    )

    # Mark any newly created node (> Lv.1) that isn't directly grounded to an existing anchor as `unsatisfied`
    grounded_targets = {
        e["target_id"] for e in clean_edges if e["source_id"] in existing_ids
    }
    for n in clean_nodes:
        if int(n.get("difficulty", 3)) > 1 and n["id"] not in grounded_targets:
            n["satisfaction_status"] = "unsatisfied"

    target_id = slugify(str(extracted.get("target_node_id") or payload.keyword))
    if target_id not in existing_ids and not any(n["id"] == target_id for n in clean_nodes):
        if clean_nodes:
            target_id = clean_nodes[-1]["id"]

    job = IngestionJob(
        mode="topic",
        title=f"Backtrack: {payload.keyword.strip()}",
        input_payload=payload.keyword.strip(),
        provider_used=provider_used,
        status="preview_ready",
        auto_commit=payload.auto_commit,
        extracted_nodes=clean_nodes,
        extracted_edges=clean_edges,
        validation_report=report,
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    if payload.auto_commit:
        job = commit_ingestion_job(db, job)

    connected_anchors = sorted(
        {
            e["source_id"]
            for e in (job.extracted_edges or [])
            if e["source_id"] in existing_ids
        }
    )

    return BacktrackResultOut(
        job_id=job.id,
        keyword=payload.keyword.strip(),
        target_node_id=target_id,
        provider_used=job.provider_used,
        status=job.status,
        added_nodes=job.extracted_nodes or [],
        added_edges=job.extracted_edges or [],
        connected_anchor_ids=connected_anchors,
        validation_report=job.validation_report or {},
    )


@router.post("/manuscript", response_model=ManuscriptIngestOut)
async def ingest_manuscript(
    file: UploadFile | None = File(default=None),
    title: str = Form(default=""),
    text_content: str = Form(default=""),
    domain_hint: str = Form(default=""),
    max_total_nodes: int = Form(default=15),
    max_recursion_depth: int = Form(default=5),
    auto_commit: bool = Form(default=False),
    provider: str = Form(default=""),
    api_key: str = Form(default=""),
    db: Session = Depends(get_db),
):
    """
    Upload a PDF manuscript (or paste manuscript text/LaTeX).
    Extracts major atomic concepts, compares them to the live DAG,
    recursively backtracks 1-step prerequisites up to max_total_nodes,
    and returns a full pedagogical audit ready to preview or commit.
    """
    pages_parsed = 0
    combined_text = text_content.strip()
    effective_title = title.strip()

    if file is not None:
        raw_bytes = await file.read()
        if not raw_bytes:
            raise HTTPException(status_code=400, detail="Uploaded PDF file is empty")
        try:
            pdf_text, pages_parsed = extract_text_from_pdf_bytes(raw_bytes)
        except Exception as exc:
            raise HTTPException(
                status_code=400, detail=f"Could not parse PDF manuscript: {exc}"
            ) from exc
        combined_text = (pdf_text + "\n\n" + combined_text).strip()
        if not effective_title and file.filename:
            effective_title = file.filename.rsplit(".", 1)[0].replace("_", " ").replace("-", " ")

    if len(combined_text) < 40:
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF manuscript or paste at least a short abstract/section of text.",
        )

    total_budget = max(3, min(40, max_total_nodes))
    depth = max(1, min(6, max_recursion_depth))
    try:
        result = await ingest_manuscript_recursive(
            db=db,
            manuscript_title=effective_title,
            manuscript_text=combined_text,
            domain_hint=domain_hint.strip() or None,
            max_total_nodes=total_budget,
            max_recursion_depth=depth,
            auto_commit=auto_commit,
            requested_provider=provider.strip() or None,
            api_key_override=api_key.strip() or None,
            pages_parsed=pages_parsed,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=_safe_llm_error_detail(exc)) from exc
    return ManuscriptIngestOut(**result)


@router.get("/unsatisfied", response_model=list[ConceptNodeOut])
def list_unsatisfied_nodes(db: Session = Depends(get_db)):
    """List all concepts currently marked `unsatisfied` awaiting dependency resolution."""
    g, node_map, _ = load_graph_from_db(db)
    depths = compute_depths(g)
    unsat = [
        n for n in node_map.values() if getattr(n, "satisfaction_status", "satisfied") == "unsatisfied"
    ]
    unsat.sort(key=lambda n: (-n.difficulty, n.title))
    return [serialize_node(n, g, depths) for n in unsat]


@router.post("/resolve-unsatisfied", response_model=ResolveUnsatisfiedOut)
async def resolve_unsatisfied_batch(
    payload: ResolveUnsatisfiedRequest,
    db: Session = Depends(get_db),
):
    """
    Regular Dependency Cleanup Job:
    Resolves immediate 1-step prerequisites for a batch of `unsatisfied` nodes,
    reusing existing DAG nodes to prevent duplicates, marking newly created
    prerequisites `unsatisfied`, and flipping processed nodes to `satisfied`.
    """
    try:
        res = await run_resolve_unsatisfied_job(
            db=db,
            batch_size=payload.batch_size,
            node_ids=payload.node_ids,
            requested_provider=payload.provider,
            api_key_override=payload.api_key,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=_safe_llm_error_detail(exc)) from exc
    return ResolveUnsatisfiedOut(**res)
