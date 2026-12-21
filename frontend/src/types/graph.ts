export type MasteryStatus = "known" | "familiar" | "unknown";

export interface ResourceItem {
  title: string;
  url: string;
  kind?: string;
}

export interface DependencyLink {
  node_id: string;
  title: string;
  domain: string;
  difficulty: number;
  strength: string;
  rationale?: string | null;
}

export interface ConceptNode {
  id: string;
  title: string;
  domain: string;
  subdomain: string;
  summary: string;
  difficulty: number;
  estimated_hours: number;
  is_frontier: boolean;
  satisfaction_status?: "satisfied" | "unsatisfied" | string;
  keywords: string[];
  resources: ResourceItem[];
  learning_material?: string;
  diagnostic_question?: string | null;
  depth: number;
  prerequisite_ids: string[];
  unlock_ids: string[];
  prerequisites_detail?: DependencyLink[];
  unlocks_detail?: DependencyLink[];
}

export interface ConceptEdge {
  id: number;
  source_id: string;
  target_id: string;
  strength: "required" | "recommended" | string;
  rationale?: string | null;
}

export interface GraphPayload {
  nodes: ConceptNode[];
  edges: ConceptEdge[];
  domains: string[];
  stats: {
    total_nodes: number;
    total_edges: number;
    frontier_research_nodes: number;
    unsatisfied_nodes?: number;
    max_depth: number;
  };
}

export interface SearchResult {
  node: ConceptNode;
  score: number;
  match_reason: string;
}

export interface LearnerProfile {
  id: string;
  share_token: string;
  display_name: string;
  mastery: Record<string, MasteryStatus>;
  frontier_ids: string[];
  stats: {
    known: number;
    familiar: number;
    unknown: number;
    frontier_count: number;
    total_nodes: number;
  };
}

export interface AuthUser {
  id: string;
  email: string;
  name: string;
  avatar_url?: string | null;
  learner_share_token: string;
}

export interface AuthConfig {
  google_enabled: boolean;
  google_client_id: string | null;
  ga_measurement_id?: string | null;
}

export interface AuthSession {
  authenticated: boolean;
  user: AuthUser | null;
  profile: LearnerProfile | null;
}

export interface AuthLoginResponse {
  user: AuthUser;
  profile: LearnerProfile;
  merged_count: number;
}

export interface LearningPathStep {
  order: number;
  node: ConceptNode;
  mastery: MasteryStatus;
  is_frontier_entry: boolean;
  is_target: boolean;
  effective_hours: number;
  prerequisite_ids_in_path: string[];
}

export interface LearningPath {
  target_ids: string[];
  steps: LearningPathStep[];
  already_known_ids: string[];
  frontier_entry_ids: string[];
  total_nodes_in_cone: number;
  remaining_nodes: number;
  estimated_hours_remaining: number;
  completion_percent: number;
}

export interface DiagnosticPrompt {
  node: ConceptNode;
  question: string;
  ancestors_count: number;
  descendants_count: number;
  information_gain: number;
}

export interface IngestionJob {
  id: string;
  mode: "topic" | "text" | "json";
  title: string;
  provider_used: string;
  status: "queued" | "processing" | "preview_ready" | "committed" | "failed";
  auto_commit: boolean;
  extracted_nodes: Array<Record<string, unknown>>;
  extracted_edges: Array<Record<string, unknown>>;
  validation_report: {
    new_nodes_count?: number;
    new_edges_count?: number;
    existing_nodes_linked?: string[];
    skipped_duplicates?: string[];
    rejected_cycle_edges?: Array<{ source_id: string; target_id: string; reason: string }>;
    dag_valid?: boolean;
    committed?: boolean;
  };
  error_message?: string | null;
  created_at: string;
  updated_at: string;
}

export interface AIProviderStatus {
  active_provider: string;
  configured_providers: string[];
  models: Record<string, string>;
}

export interface BacktrackResult {
  job_id: string;
  keyword: string;
  target_node_id: string;
  provider_used: string;
  status: string;
  added_nodes: Array<Record<string, unknown>>;
  added_edges: Array<Record<string, unknown>>;
  connected_anchor_ids: string[];
  validation_report: Record<string, unknown>;
}

export interface ResolveUnsatisfiedResult {
  provider_used: string;
  processed_node_ids: string[];
  newly_satisfied_ids: string[];
  created_nodes: Array<Record<string, unknown>>;
  created_edges: Array<Record<string, unknown>>;
  reused_existing_ids: string[];
  remaining_unsatisfied_count: number;
  pedagogical_audit: Record<string, unknown>;
}

export interface ManuscriptIngestResult {
  job_id: string;
  manuscript_title: string;
  primary_concept_id: string;
  provider_used: string;
  status: string;
  pages_parsed: number;
  extracted_nodes: Array<Record<string, unknown>>;
  extracted_edges: Array<Record<string, unknown>>;
  connected_anchor_ids: string[];
  recursion_trace: Array<Record<string, unknown>>;
  pedagogical_audit: {
    rules_passed: boolean;
    overloaded_nodes: Array<{ id: string; title: string; reason: string }>;
    implausible_jumps: Array<{
      source_title: string;
      source_difficulty: number;
      target_title: string;
      target_difficulty: number;
      difficulty_gap: number;
    }>;
    redundant_shortcuts: Array<{ source_id: string; target_id: string }>;
    connected_anchors: string[];
    max_difficulty_jump_observed: number;
  };
  validation_report: Record<string, unknown>;
}

export interface ResolveUnsatisfiedResult {
  provider_used: string;
  processed_node_ids: string[];
  newly_satisfied_ids: string[];
  created_nodes: Array<Record<string, unknown>>;
  created_edges: Array<Record<string, unknown>>;
  reused_existing_ids: string[];
  remaining_unsatisfied_count: number;
  pedagogical_audit: Record<string, unknown>;
}

export interface ClusterNode {
  id: string;
  parent_id?: string | null;
  level: number;
  title: string;
  summary: string;
  mean_depth: number;
  min_difficulty: number;
  max_difficulty: number;
  node_count: number;
  member_ids: string[];
  hub_titles: string[];
  child_cluster_ids: string[];
  is_llm_named: boolean;
}

export interface ClusterEdge {
  id: string;
  source_id: string;
  target_id: string;
  edge_count: number;
  reverse_edge_count: number;
}

export interface ClusterGraphPayload {
  level: number;
  clusters: ClusterNode[];
  edges: ClusterEdge[];
  total_concepts: number;
  llm_named_count: number;
}

export interface ExternalContextNode {
  node: ConceptNode;
  area_id: string | null;
  area_title: string | null;
}

export interface ClusterExpandPayload {
  cluster: ClusterNode;
  child_clusters: ClusterNode[];
  child_cluster_edges: ClusterEdge[];
  nodes: ConceptNode[];
  edges: ConceptEdge[];
  external_prereq_nodes?: ExternalContextNode[];
  external_unlock_nodes?: ExternalContextNode[];
  external_edges?: ConceptEdge[];
}

export type PipelineTaskType =
  | "arxiv_sync"
  | "discover_connections"
  | "resolve_dependencies"
  | "enrich_articles"
  | "rebuild_clusters"
  | "full_cycle";

export interface PipelineSource {
  id: string;
  name: string;
  source_type: string;
  query: string;
  domain_hint: string;
  enabled: boolean;
  max_papers_per_run: number;
  total_papers_imported: number;
  total_concepts_added: number;
  seen_count: number;
  last_polled_at?: string | null;
}

export interface PipelineRun {
  id: string;
  task_type: PipelineTaskType | string;
  trigger: "manual" | "scheduled" | "webhook" | string;
  status: "running" | "completed" | "failed" | string;
  provider_used: string;
  nodes_added: number;
  edges_added: number;
  nodes_enriched: number;
  summary: string;
  details: Record<string, unknown>;
  error_message?: string | null;
  started_at: string;
  finished_at?: string | null;
}

export interface PipelineStatus {
  auto_scheduler_enabled: boolean;
  interval_minutes: number;
  cron_secret_configured: boolean;
  total_nodes: number;
  total_edges: number;
  unsatisfied_nodes: number;
  thin_articles_count: number;
  underconnected_nodes_count: number;
  active_sources_count: number;
  total_sources_count: number;
  recent_runs: PipelineRun[];
}

export interface PathwayNodeSummary {
  id: string;
  title: string;
  domain: string;
  subdomain: string;
  summary: string;
  difficulty: number;
  estimated_hours: number;
  is_frontier: boolean;
  depth: number;
  prereq_count: number;
  unlock_count: number;
  rationale?: string | null;
}

export interface PathwayWindow {
  focus: PathwayNodeSummary;
  spine: PathwayNodeSummary[];
  hidden_earlier_steps: number;
  side_prereqs: PathwayNodeSummary[];
  unlocks: PathwayNodeSummary[];
  alternate_branches: Record<string, PathwayNodeSummary[]>;
  total_ancestors: number;
  total_descendants: number;
  estimated_cone_hours: number;
}
