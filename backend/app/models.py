from datetime import datetime, timezone
import uuid

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ConceptNode(Base):
    __tablename__ = "concept_nodes"

    id: Mapped[str] = mapped_column(String(120), primary_key=True)  # slug id, e.g. "linear-algebra"
    title: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    domain: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    subdomain: Mapped[str] = mapped_column(String(120), nullable=False, default="General")
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    difficulty: Mapped[int] = mapped_column(Integer, nullable=False, default=1)  # 1 (Foundational) .. 5 (Frontier)
    estimated_hours: Mapped[float] = mapped_column(Float, nullable=False, default=2.0)
    is_frontier: Mapped[bool] = mapped_column(default=False)
    # "satisfied" | "unsatisfied" (dependencies not yet resolved in DAG)
    satisfaction_status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="satisfied", index=True
    )
    keywords: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    resources: Mapped[list[dict]] = mapped_column(JSON, nullable=False, default=list)
    learning_material: Mapped[str] = mapped_column(Text, nullable=False, default="")
    diagnostic_question: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    outgoing_edges: Mapped[list["ConceptEdge"]] = relationship(
        "ConceptEdge",
        foreign_keys="ConceptEdge.source_id",
        back_populates="source",
        cascade="all, delete-orphan",
    )
    incoming_edges: Mapped[list["ConceptEdge"]] = relationship(
        "ConceptEdge",
        foreign_keys="ConceptEdge.target_id",
        back_populates="target",
        cascade="all, delete-orphan",
    )


class ConceptEdge(Base):
    """Directed edge: source_id is a prerequisite for target_id (source -> target)."""

    __tablename__ = "concept_edges"
    __table_args__ = (UniqueConstraint("source_id", "target_id", name="uq_edge_source_target"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_id: Mapped[str] = mapped_column(
        String(120), ForeignKey("concept_nodes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    target_id: Mapped[str] = mapped_column(
        String(120), ForeignKey("concept_nodes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    strength: Mapped[str] = mapped_column(String(20), nullable=False, default="required")  # required | recommended
    rationale: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    source: Mapped[ConceptNode] = relationship(
        "ConceptNode", foreign_keys=[source_id], back_populates="outgoing_edges"
    )
    target: Mapped[ConceptNode] = relationship(
        "ConceptNode", foreign_keys=[target_id], back_populates="incoming_edges"
    )


class LearnerProfile(Base):
    """Anonymous/shareable learner profile (ready to link to user auth later)."""

    __tablename__ = "learner_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    share_token: Mapped[str] = mapped_column(
        String(24), unique=True, nullable=False, index=True, default=lambda: uuid.uuid4().hex[:12]
    )
    display_name: Mapped[str] = mapped_column(String(120), nullable=False, default="Explorer")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    mastery_records: Mapped[list["LearnerMastery"]] = relationship(
        "LearnerMastery", back_populates="learner", cascade="all, delete-orphan"
    )
    user_account: Mapped["UserAccount | None"] = relationship(
        "UserAccount", back_populates="learner_profile", uselist=False
    )


class UserAccount(Base):
    """Authenticated user account (Google OAuth) linked 1-to-1 with a persistent LearnerProfile."""

    __tablename__ = "user_accounts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    google_sub: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    avatar_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    learner_profile_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("learner_profiles.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
    last_login_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    learner_profile: Mapped["LearnerProfile"] = relationship(
        "LearnerProfile", back_populates="user_account"
    )


class LearnerMastery(Base):
    __tablename__ = "learner_mastery"
    __table_args__ = (UniqueConstraint("learner_id", "concept_id", name="uq_learner_concept"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    learner_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("learner_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    concept_id: Mapped[str] = mapped_column(
        String(120), ForeignKey("concept_nodes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # "known" | "familiar" | "unknown"
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="unknown")
    source: Mapped[str] = mapped_column(String(20), nullable=False, default="self")  # self | inferred | diagnostic
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    learner: Mapped[LearnerProfile] = relationship("LearnerProfile", back_populates="mastery_records")


class IngestionJob(Base):
    """Tracks bulk AI ingestion jobs in the server-side queue."""

    __tablename__ = "ingestion_jobs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    mode: Mapped[str] = mapped_column(String(32), nullable=False)  # topic | text | json
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    input_payload: Mapped[str] = mapped_column(Text, nullable=False)
    provider_used: Mapped[str] = mapped_column(String(40), nullable=False, default="auto")
    status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="queued"
    )  # queued | processing | preview_ready | committed | failed
    auto_commit: Mapped[bool] = mapped_column(default=False)
    extracted_nodes: Mapped[list[dict]] = mapped_column(JSON, nullable=False, default=list)
    extracted_edges: Mapped[list[dict]] = mapped_column(JSON, nullable=False, default=list)
    validation_report: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class ClusterSummaryCache(Base):
    """Persistent cache of LLM-generated cluster titles/summaries keyed by member_signature."""

    __tablename__ = "cluster_summary_cache"

    member_signature: Mapped[str] = mapped_column(String(32), primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    provider_used: Mapped[str] = mapped_column(String(40), nullable=False, default="heuristic")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class ConceptCluster(Base):
    """Organically computed Leiden hierarchical cluster (Level 0 = macro, Level 1 = meso)."""

    __tablename__ = "concept_clusters"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    parent_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    level: Mapped[int] = mapped_column(Integer, nullable=False, default=0, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False, default="")
    mean_depth: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    min_difficulty: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    max_difficulty: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    member_ids: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    hub_titles: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    member_signature: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    is_llm_named: Mapped[bool] = mapped_column(default=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class PipelineSource(Base):
    """Watched external feed (e.g. arXiv category or search query) for ongoing topic discovery."""

    __tablename__ = "pipeline_sources"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    source_type: Mapped[str] = mapped_column(String(32), nullable=False, default="arxiv_category")
    query: Mapped[str] = mapped_column(String(240), nullable=False)  # e.g. "cat:cs.LG" or "all:quantum error correction"
    domain_hint: Mapped[str] = mapped_column(String(80), nullable=False, default="Frontier Research")
    enabled: Mapped[bool] = mapped_column(default=True, index=True)
    max_papers_per_run: Mapped[int] = mapped_column(Integer, nullable=False, default=2)
    seen_external_ids: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    total_papers_imported: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_concepts_added: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    last_polled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class PipelineRun(Base):
    """Audit trail of ongoing knowledge-graph update runs (manual, scheduled, or Cloud Scheduler webhook)."""

    __tablename__ = "pipeline_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_type: Mapped[str] = mapped_column(
        String(40), nullable=False, index=True
    )  # arxiv_sync | discover_connections | resolve_dependencies | enrich_articles | rebuild_clusters | full_cycle
    trigger: Mapped[str] = mapped_column(String(24), nullable=False, default="manual")  # manual | scheduled | webhook
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="running")  # running | completed | failed
    provider_used: Mapped[str] = mapped_column(String(60), nullable=False, default="heuristic")
    nodes_added: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    edges_added: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    nodes_enriched: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    summary: Mapped[str] = mapped_column(Text, nullable=False, default="")
    details: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
