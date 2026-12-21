from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field


MasteryStatus = Literal["known", "familiar", "unknown"]


class ResourceItem(BaseModel):
    title: str
    url: str
    kind: str = "paper"  # wiki | paper | textbook | lecture | interactive | reference


class DependencyLinkOut(BaseModel):
    node_id: str
    title: str
    domain: str
    difficulty: int
    strength: str = "required"
    rationale: str | None = None


class ConceptNodeOut(BaseModel):
    id: str
    title: str
    domain: str
    subdomain: str
    summary: str
    difficulty: int
    estimated_hours: float
    is_frontier: bool
    satisfaction_status: str = "satisfied"
    keywords: list[str]
    resources: list[dict]
    learning_material: str = ""
    diagnostic_question: str | None = None
    depth: int = 0
    prerequisite_ids: list[str] = Field(default_factory=list)
    unlock_ids: list[str] = Field(default_factory=list)
    prerequisites_detail: list[DependencyLinkOut] = Field(default_factory=list)
    unlocks_detail: list[DependencyLinkOut] = Field(default_factory=list)


class ConceptNodeCreate(BaseModel):
    id: str | None = None
    title: str
    domain: str = "Computer Science"
    subdomain: str = "General"
    summary: str
    difficulty: int = Field(default=2, ge=1, le=5)
    estimated_hours: float = Field(default=2.0, gt=0)
    is_frontier: bool = False
    keywords: list[str] = Field(default_factory=list)
    resources: list[dict] = Field(default_factory=list)
    learning_material: str = ""
    diagnostic_question: str | None = None
    prerequisite_ids: list[str] = Field(default_factory=list)


class ConceptEdgeOut(BaseModel):
    id: int
    source_id: str
    target_id: str
    strength: str
    rationale: str | None = None


class ConceptEdgeCreate(BaseModel):
    source_id: str
    target_id: str
    strength: Literal["required", "recommended"] = "required"
    rationale: str | None = None


class GraphPayloadOut(BaseModel):
    nodes: list[ConceptNodeOut]
    edges: list[ConceptEdgeOut]
    domains: list[str]
    stats: dict


class SearchResultOut(BaseModel):
    node: ConceptNodeOut
    score: float
    match_reason: str


class LearnerCreateRequest(BaseModel):
    display_name: str = "Explorer"


class LearnerProfileOut(BaseModel):
    id: str
    share_token: str
    display_name: str
    mastery: dict[str, MasteryStatus]
    frontier_ids: list[str]
    stats: dict


class UserOut(BaseModel):
    id: str
    email: str
    name: str
    avatar_url: str | None = None
    learner_share_token: str


class AuthConfigOut(BaseModel):
    google_enabled: bool
    google_client_id: str | None = None
    ga_measurement_id: str | None = None


class AuthSessionOut(BaseModel):
    authenticated: bool
    user: UserOut | None = None
    profile: LearnerProfileOut | None = None


class GoogleLoginRequest(BaseModel):
    credential: str = Field(..., min_length=10)
    guest_share_token: str | None = None


class AuthLoginResponse(BaseModel):
    user: UserOut
    profile: LearnerProfileOut
    merged_count: int = 0


class MasteryUpdateItem(BaseModel):
    concept_id: str
    status: MasteryStatus
    cascade_prerequisites: bool = False
    source: Literal["self", "inferred", "diagnostic"] = "self"


class MasteryBatchUpdateRequest(BaseModel):
    updates: list[MasteryUpdateItem]


class LearningPathRequest(BaseModel):
    target_ids: list[str] = Field(..., min_length=1)
    include_familiar: bool = True


class LearningPathStep(BaseModel):
    order: int
    node: ConceptNodeOut
    mastery: MasteryStatus
    is_frontier_entry: bool
    is_target: bool
    effective_hours: float
    prerequisite_ids_in_path: list[str]


class LearningPathOut(BaseModel):
    target_ids: list[str]
    steps: list[LearningPathStep]
    already_known_ids: list[str]
    frontier_entry_ids: list[str]
    total_nodes_in_cone: int
    remaining_nodes: int
    estimated_hours_remaining: float
    completion_percent: float


class DiagnosticNextRequest(BaseModel):
    domain: str | None = None
    target_id: str | None = None
    exclude_ids: list[str] = Field(default_factory=list)
    count: int = Field(default=1, ge=1, le=5)


class DiagnosticPromptOut(BaseModel):
    node: ConceptNodeOut
    question: str
    ancestors_count: int
    descendants_count: int
    information_gain: float


class IngestionJobCreateRequest(BaseModel):
    mode: Literal["topic", "text", "json"]
    title: str
    input_payload: str
    domain_hint: str | None = None
    target_node_count: int = Field(default=12, ge=3, le=60)
    auto_commit: bool = False
    provider: str | None = None


class IngestionJobOut(BaseModel):
    id: str
    mode: str
    title: str
    provider_used: str
    status: str
    auto_commit: bool
    extracted_nodes: list[dict]
    extracted_edges: list[dict]
    validation_report: dict
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime


class AIProviderStatusOut(BaseModel):
    active_provider: str
    configured_providers: list[str]
    models: dict[str, str]


class BacktrackRequest(BaseModel):
    keyword: str = Field(..., min_length=2, max_length=160)
    domain_hint: str | None = None
    max_new_nodes: int = Field(default=8, ge=1, le=20)
    auto_commit: bool = True
    provider: str | None = None
    api_key: str | None = None


class EnrichNodeRequest(BaseModel):
    provider: str | None = None
    api_key: str | None = None


class BacktrackResultOut(BaseModel):
    job_id: str
    keyword: str
    target_node_id: str
    provider_used: str
    status: str
    added_nodes: list[dict]
    added_edges: list[dict]
    connected_anchor_ids: list[str]
    validation_report: dict


class ManuscriptIngestOut(BaseModel):
    job_id: str
    manuscript_title: str
    primary_concept_id: str
    provider_used: str
    status: str
    pages_parsed: int = 0
    extracted_nodes: list[dict]
    extracted_edges: list[dict]
    connected_anchor_ids: list[str]
    recursion_trace: list[dict]
    pedagogical_audit: dict
    validation_report: dict


class ResolveUnsatisfiedRequest(BaseModel):
    batch_size: int = Field(default=5, ge=1, le=20)
    node_ids: list[str] | None = None
    provider: str | None = None
    api_key: str | None = None


class ResolveUnsatisfiedOut(BaseModel):
    provider_used: str
    processed_node_ids: list[str]
    newly_satisfied_ids: list[str]
    created_nodes: list[dict]
    created_edges: list[dict]
    reused_existing_ids: list[str]
    remaining_unsatisfied_count: int
    pedagogical_audit: dict


class ClusterNodeOut(BaseModel):
    id: str
    parent_id: str | None = None
    level: int
    title: str
    summary: str
    mean_depth: float
    min_difficulty: int
    max_difficulty: int
    node_count: int
    member_ids: list[str]
    hub_titles: list[str]
    child_cluster_ids: list[str] = Field(default_factory=list)
    is_llm_named: bool = False


class ClusterEdgeOut(BaseModel):
    id: str
    source_id: str
    target_id: str
    edge_count: int
    reverse_edge_count: int = 0


class ClusterGraphPayloadOut(BaseModel):
    level: int
    clusters: list[ClusterNodeOut]
    edges: list[ClusterEdgeOut]
    total_concepts: int
    llm_named_count: int


class ExternalContextNodeOut(BaseModel):
    node: ConceptNodeOut
    area_id: str | None = None
    area_title: str | None = None


class ClusterExpandOut(BaseModel):
    cluster: ClusterNodeOut
    child_clusters: list[ClusterNodeOut] = Field(default_factory=list)
    child_cluster_edges: list[ClusterEdgeOut] = Field(default_factory=list)
    nodes: list[ConceptNodeOut] = Field(default_factory=list)
    edges: list[ConceptEdgeOut] = Field(default_factory=list)
    external_prereq_nodes: list[ExternalContextNodeOut] = Field(default_factory=list)
    external_unlock_nodes: list[ExternalContextNodeOut] = Field(default_factory=list)
    external_edges: list[ConceptEdgeOut] = Field(default_factory=list)


class ClusterRebuildRequest(BaseModel):
    use_llm: bool = False
    force_rename: bool = False
    provider: str | None = None
    api_key: str | None = None


class PipelineSourceOut(BaseModel):
    id: str
    name: str
    source_type: str
    query: str
    domain_hint: str
    enabled: bool
    max_papers_per_run: int
    total_papers_imported: int
    total_concepts_added: int
    seen_count: int
    last_polled_at: datetime | None = None


class PipelineSourceCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=160)
    query: str = Field(..., min_length=2, max_length=240)
    domain_hint: str = Field(default="Frontier Research", max_length=80)
    max_papers_per_run: int = Field(default=2, ge=1, le=5)
    enabled: bool = True


class PipelineSourceUpdate(BaseModel):
    enabled: bool | None = None
    max_papers_per_run: int | None = Field(default=None, ge=1, le=5)
    query: str | None = Field(default=None, min_length=2, max_length=240)
    domain_hint: str | None = Field(default=None, max_length=80)


class PipelineRunOut(BaseModel):
    id: str
    task_type: str
    trigger: str
    status: str
    provider_used: str
    nodes_added: int
    edges_added: int
    nodes_enriched: int
    summary: str
    details: dict = Field(default_factory=dict)
    error_message: str | None = None
    started_at: datetime
    finished_at: datetime | None = None


class PipelineRunRequest(BaseModel):
    task_type: Literal[
        "arxiv_sync",
        "discover_connections",
        "resolve_dependencies",
        "enrich_articles",
        "rebuild_clusters",
        "full_cycle",
    ] = "full_cycle"
    max_items: int = Field(default=3, ge=1, le=12)
    source_ids: list[str] | None = None
    provider: str | None = None
    api_key: str | None = None


class PipelineStatusOut(BaseModel):
    auto_scheduler_enabled: bool
    interval_minutes: int
    cron_secret_configured: bool
    total_nodes: int
    total_edges: int
    unsatisfied_nodes: int
    thin_articles_count: int
    underconnected_nodes_count: int
    active_sources_count: int
    total_sources_count: int
    recent_runs: list[PipelineRunOut] = Field(default_factory=list)


class PathwayNodeSummary(BaseModel):
    id: str
    title: str
    domain: str
    subdomain: str
    summary: str
    difficulty: int
    estimated_hours: float
    is_frontier: bool
    depth: int
    prereq_count: int
    unlock_count: int
    rationale: str | None = None


class PathwayWindowOut(BaseModel):
    focus: PathwayNodeSummary
    spine: list[PathwayNodeSummary] = Field(default_factory=list)
    hidden_earlier_steps: int = 0
    side_prereqs: list[PathwayNodeSummary] = Field(default_factory=list)
    unlocks: list[PathwayNodeSummary] = Field(default_factory=list)
    alternate_branches: dict[str, list[PathwayNodeSummary]] = Field(default_factory=dict)
    total_ancestors: int = 0
    total_descendants: int = 0
    estimated_cone_hours: float = 0.0
