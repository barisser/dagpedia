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
