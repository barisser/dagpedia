import networkx as nx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import LearnerMastery, LearnerProfile
from app.schemas import (
    DiagnosticNextRequest,
    DiagnosticPromptOut,
    LearnerCreateRequest,
    LearnerProfileOut,
    LearningPathOut,
    LearningPathRequest,
    MasteryBatchUpdateRequest,
    MasteryStatus,
)
from app.services.graph_engine import (
    compute_knowledge_frontier,
    compute_learning_path,
    load_graph_from_db,
    pick_diagnostic_nodes,
)

router = APIRouter(prefix="/api/learners", tags=["learners"])


def _get_learner_or_404(db: Session, token: str) -> LearnerProfile:
    learner = (
        db.query(LearnerProfile)
        .filter(LearnerProfile.share_token == token)
        .first()
    )
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")
    return learner


def _build_learner_out(db: Session, learner: LearnerProfile) -> LearnerProfileOut:
    g, node_map, _ = load_graph_from_db(db)
    mastery_map: dict[str, MasteryStatus] = {
        rec.concept_id: rec.status  # type: ignore[misc]
        for rec in learner.mastery_records
        if rec.concept_id in node_map
    }
    frontier_ids = compute_knowledge_frontier(g, mastery_map)
    known_count = sum(1 for v in mastery_map.values() if v == "known")
    familiar_count = sum(1 for v in mastery_map.values() if v == "familiar")
    total_nodes = len(node_map)

    return LearnerProfileOut(
        id=learner.id,
        share_token=learner.share_token,
        display_name=learner.display_name,
        mastery=mastery_map,
        frontier_ids=frontier_ids,
        stats={
            "known": known_count,
            "familiar": familiar_count,
            "unknown": max(0, total_nodes - known_count - familiar_count),
            "frontier_count": len(frontier_ids),
            "total_nodes": total_nodes,
        },
    )


@router.post("", response_model=LearnerProfileOut, status_code=201)
def create_learner(payload: LearnerCreateRequest, db: Session = Depends(get_db)):
    learner = LearnerProfile(display_name=payload.display_name.strip() or "Explorer")
    db.add(learner)
    db.commit()
    db.refresh(learner)
    return _build_learner_out(db, learner)


@router.get("/{token}", response_model=LearnerProfileOut)
def get_learner(token: str, db: Session = Depends(get_db)):
    learner = _get_learner_or_404(db, token)
    return _build_learner_out(db, learner)


@router.put("/{token}/mastery", response_model=LearnerProfileOut)
def update_mastery(
    token: str,
    payload: MasteryBatchUpdateRequest,
    db: Session = Depends(get_db),
):
    learner = _get_learner_or_404(db, token)
    g, node_map, _ = load_graph_from_db(db)

    existing_records = {
        rec.concept_id: rec for rec in learner.mastery_records
    }

    def upsert(cid: str, status: MasteryStatus, source: str) -> None:
        if cid not in node_map:
            return
        if cid in existing_records:
            existing_records[cid].status = status
            existing_records[cid].source = source
        else:
            rec = LearnerMastery(
                learner_id=learner.id,
                concept_id=cid,
                status=status,
                source=source,
            )
            db.add(rec)
            existing_records[cid] = rec

    for item in payload.updates:
        if item.concept_id not in node_map:
            continue
        upsert(item.concept_id, item.status, item.source)

        # Optional upward/downward prerequisite cascading when marking a node Known
        if item.cascade_prerequisites and item.status == "known":
            for anc_id in nx.ancestors(g, item.concept_id):
                # Only upgrade unknown/familiar ancestors to inferred known
                curr = existing_records.get(anc_id)
                if curr is None or curr.status != "known":
                    upsert(anc_id, "known", "inferred")

    db.commit()
    db.refresh(learner)
    return _build_learner_out(db, learner)


@router.post("/{token}/path", response_model=LearningPathOut)
def get_learning_path(
    token: str,
    payload: LearningPathRequest,
    db: Session = Depends(get_db),
):
    learner = _get_learner_or_404(db, token)
    g, node_map, _ = load_graph_from_db(db)
    mastery_map: dict[str, MasteryStatus] = {
        rec.concept_id: rec.status  # type: ignore[misc]
        for rec in learner.mastery_records
        if rec.concept_id in node_map
    }
    return compute_learning_path(
        g=g,
        node_map=node_map,
        mastery=mastery_map,
        target_ids=payload.target_ids,
        include_familiar=payload.include_familiar,
    )


@router.post("/{token}/diagnostic", response_model=list[DiagnosticPromptOut])
def next_diagnostic(
    token: str,
    payload: DiagnosticNextRequest,
    db: Session = Depends(get_db),
):
    learner = _get_learner_or_404(db, token)
    g, node_map, _ = load_graph_from_db(db)
    mastery_map: dict[str, MasteryStatus] = {}
    explicit_ids: set[str] = set()
    for rec in learner.mastery_records:
        if rec.concept_id in node_map:
            mastery_map[rec.concept_id] = rec.status  # type: ignore[misc]
            if rec.source in ("self", "diagnostic"):
                explicit_ids.add(rec.concept_id)

    return pick_diagnostic_nodes(
        g=g,
        node_map=node_map,
        mastery=mastery_map,
        explicit_ids=explicit_ids,
        domain=payload.domain,
        target_id=payload.target_id,
        exclude_ids=set(payload.exclude_ids),
        count=payload.count,
    )
