"""REST endpoints for DAGpedia's ongoing knowledge update pipeline."""

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models import PipelineRun, PipelineSource
from app.schemas import (
    PipelineRunOut,
    PipelineRunRequest,
    PipelineSourceCreate,
    PipelineSourceOut,
    PipelineSourceUpdate,
    PipelineStatusOut,
)
from app.services.graph_engine import slugify
from app.services.pipeline import (
    get_pipeline_status,
    run_pipeline_task,
    seed_default_pipeline_sources,
    serialize_run,
    serialize_source,
)

router = APIRouter(prefix="/api/pipeline", tags=["pipeline"])


@router.get("/status", response_model=PipelineStatusOut)
def pipeline_status(db: Session = Depends(get_db)):
    return get_pipeline_status(db)


@router.get("/sources", response_model=list[PipelineSourceOut])
def list_pipeline_sources(db: Session = Depends(get_db)):
    seed_default_pipeline_sources(db)
    rows = db.query(PipelineSource).order_by(PipelineSource.enabled.desc(), PipelineSource.name).all()
    return [serialize_source(r) for r in rows]


@router.post("/sources", response_model=PipelineSourceOut, status_code=201)
def create_pipeline_source(payload: PipelineSourceCreate, db: Session = Depends(get_db)):
    seed_default_pipeline_sources(db)
    sid = f"arxiv-{slugify(payload.name)[:48]}"
    existing = db.query(PipelineSource).filter(PipelineSource.id == sid).first()
    if existing:
        raise HTTPException(status_code=409, detail=f"Source '{sid}' already exists")

    src = PipelineSource(
        id=sid,
        name=payload.name.strip(),
        source_type="arxiv_query",
        query=payload.query.strip(),
        domain_hint=payload.domain_hint.strip() or "Frontier Research",
        enabled=payload.enabled,
        max_papers_per_run=payload.max_papers_per_run,
    )
    db.add(src)
    db.commit()
    db.refresh(src)
    return serialize_source(src)


@router.patch("/sources/{source_id}", response_model=PipelineSourceOut)
def update_pipeline_source(
    source_id: str,
    payload: PipelineSourceUpdate,
    db: Session = Depends(get_db),
):
    seed_default_pipeline_sources(db)
    src = db.query(PipelineSource).filter(PipelineSource.id == source_id).first()
    if not src:
        raise HTTPException(status_code=404, detail="Pipeline source not found")

    if payload.enabled is not None:
        src.enabled = payload.enabled
    if payload.max_papers_per_run is not None:
        src.max_papers_per_run = payload.max_papers_per_run
    if payload.query is not None:
        src.query = payload.query.strip()
    if payload.domain_hint is not None:
        src.domain_hint = payload.domain_hint.strip()

    db.commit()
    db.refresh(src)
    return serialize_source(src)


@router.delete("/sources/{source_id}")
def delete_pipeline_source(source_id: str, db: Session = Depends(get_db)):
    src = db.query(PipelineSource).filter(PipelineSource.id == source_id).first()
    if not src:
        raise HTTPException(status_code=404, detail="Pipeline source not found")
    db.delete(src)
    db.commit()
    return {"status": "deleted", "id": source_id}


@router.get("/runs", response_model=list[PipelineRunOut])
def list_pipeline_runs(db: Session = Depends(get_db)):
    rows = db.query(PipelineRun).order_by(PipelineRun.started_at.desc()).limit(30).all()
    return [serialize_run(r) for r in rows]


@router.post("/run", response_model=PipelineRunOut)
async def trigger_pipeline_run(payload: PipelineRunRequest, db: Session = Depends(get_db)):
    """Manually trigger any ongoing maintenance task from the Pipeline UI."""
    return await run_pipeline_task(
        db=db,
        task_type=payload.task_type,
        trigger="manual",
        max_items=payload.max_items,
        source_ids=payload.source_ids,
        provider=payload.provider,
        api_key=payload.api_key,
    )


@router.post("/tick", response_model=PipelineRunOut)
async def scheduled_pipeline_tick(
    payload: PipelineRunRequest | None = None,
    x_pipeline_secret: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    """
    Webhook endpoint designed for Google Cloud Scheduler / GitHub Actions cron.
    If PIPELINE_CRON_SECRET is set in the environment, requests must pass
    matching X-Pipeline-Secret header.
    """
    settings = get_settings()
    expected = settings.pipeline_cron_secret.strip()
    if expected and (x_pipeline_secret or "").strip() != expected:
        raise HTTPException(status_code=403, detail="Invalid or missing X-Pipeline-Secret header")

    req = payload or PipelineRunRequest(task_type="full_cycle", max_items=3)
    return await run_pipeline_task(
        db=db,
        task_type=req.task_type,
        trigger="webhook",
        max_items=req.max_items,
        source_ids=req.source_ids,
        provider=req.provider,
        api_key=req.api_key,
    )
