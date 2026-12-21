import type {
  AIProviderStatus,
  AuthConfig,
  AuthLoginResponse,
  AuthSession,
  BacktrackResult,
  ClusterExpandPayload,
  ClusterGraphPayload,
  ConceptNode,
  DiagnosticPrompt,
  GraphPayload,
  IngestionJob,
  LearnerProfile,
  LearningPath,
  ManuscriptIngestResult,
  MasteryStatus,
  PathwayWindow,
  PipelineRun,
  PipelineSource,
  PipelineStatus,
  PipelineTaskType,
  ResolveUnsatisfiedResult,
  SearchResult,
} from "../types/graph";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
    ...init,
  });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(body || `Request failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getAuthConfig: () => request<AuthConfig>("/api/auth/config"),

  getAuthMe: () => request<AuthSession>("/api/auth/me"),

  loginWithGoogle: (credential: string, guestShareToken?: string | null) =>
    request<AuthLoginResponse>("/api/auth/google", {
      method: "POST",
      body: JSON.stringify({
        credential,
        guest_share_token: guestShareToken || null,
      }),
    }),

  logout: () =>
    request<{ status: string }>("/api/auth/logout", {
      method: "POST",
    }),

  getGraph: (domain?: string) =>
    request<GraphPayload>(
      domain ? `/api/graph?domain=${encodeURIComponent(domain)}` : "/api/graph"
    ),

  getClusters: (level = 0) =>
    request<ClusterGraphPayload>(`/api/graph/clusters?level=${level}`),

  expandCluster: (clusterId: string, leaf = false) =>
    request<ClusterExpandPayload>(
      `/api/graph/clusters/${encodeURIComponent(clusterId)}/expand?leaf=${leaf ? "true" : "false"}`
    ),

  rebuildClusters: (opts?: { use_llm?: boolean; force_rename?: boolean; provider?: string }) =>
    request<ClusterGraphPayload>("/api/graph/clusters/rebuild", {
      method: "POST",
      body: JSON.stringify(opts || {}),
    }),

  getPipelineStatus: () => request<PipelineStatus>("/api/pipeline/status"),

  listPipelineSources: () => request<PipelineSource[]>("/api/pipeline/sources"),

  createPipelineSource: (payload: {
    name: string;
    query: string;
    domain_hint?: string;
    max_papers_per_run?: number;
    enabled?: boolean;
  }) =>
    request<PipelineSource>("/api/pipeline/sources", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  updatePipelineSource: (
    sourceId: string,
    payload: {
      enabled?: boolean;
      max_papers_per_run?: number;
      query?: string;
      domain_hint?: string;
    }
  ) =>
    request<PipelineSource>(`/api/pipeline/sources/${encodeURIComponent(sourceId)}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),

  deletePipelineSource: (sourceId: string) =>
    request<{ status: string; id: string }>(
      `/api/pipeline/sources/${encodeURIComponent(sourceId)}`,
      { method: "DELETE" }
    ),

  runPipelineTask: (payload: {
    task_type: PipelineTaskType;
    max_items?: number;
    source_ids?: string[];
    provider?: string;
    api_key?: string;
  }) =>
    request<PipelineRun>("/api/pipeline/run", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getNode: (nodeId: string) =>
    request<ConceptNode>(`/api/nodes/${encodeURIComponent(nodeId)}`),

  getNodePathway: (nodeId: string, spineLen = 4) =>
    request<PathwayWindow>(
      `/api/nodes/${encodeURIComponent(nodeId)}/pathway?spine_len=${spineLen}`
    ),

  getRandomSpotlight: (opts?: {
    domain?: string;
    minDifficulty?: number;
    exclude?: string[];
    spineLen?: number;
  }) => {
    const params = new URLSearchParams();
    if (opts?.domain) params.set("domain", opts.domain);
    if (opts?.minDifficulty) params.set("min_difficulty", String(opts.minDifficulty));
    if (opts?.exclude?.length) params.set("exclude", opts.exclude.join(","));
    params.set("spine_len", String(opts?.spineLen ?? 4));
    return request<PathwayWindow>(`/api/nodes/random/spotlight?${params.toString()}`);
  },

  enrichNode: (
    nodeId: string,
    opts?: { provider?: string; api_key?: string }
  ) =>
    request<ConceptNode>(`/api/nodes/${encodeURIComponent(nodeId)}/enrich`, {
      method: "POST",
      body: JSON.stringify(opts || {}),
    }),

  searchNodes: (q: string, domain?: string) => {
    const params = new URLSearchParams({ q });
    if (domain) params.set("domain", domain);
    return request<SearchResult[]>(`/api/nodes/search?${params.toString()}`);
  },

  createLearner: (displayName = "Explorer") =>
    request<LearnerProfile>("/api/learners", {
      method: "POST",
      body: JSON.stringify({ display_name: displayName }),
    }),

  getLearner: (token: string) =>
    request<LearnerProfile>(`/api/learners/${encodeURIComponent(token)}`),

  updateMastery: (
    token: string,
    updates: Array<{
      concept_id: string;
      status: MasteryStatus;
      cascade_prerequisites?: boolean;
      source?: "self" | "inferred" | "diagnostic";
    }>
  ) =>
    request<LearnerProfile>(`/api/learners/${encodeURIComponent(token)}/mastery`, {
      method: "PUT",
      body: JSON.stringify({ updates }),
    }),

  computePath: (token: string, targetIds: string[], includeFamiliar = true) =>
    request<LearningPath>(`/api/learners/${encodeURIComponent(token)}/path`, {
      method: "POST",
      body: JSON.stringify({
        target_ids: targetIds,
        include_familiar: includeFamiliar,
      }),
    }),

  getDiagnostic: (
    token: string,
    opts: { domain?: string; target_id?: string; exclude_ids?: string[]; count?: number }
  ) =>
    request<DiagnosticPrompt[]>(
      `/api/learners/${encodeURIComponent(token)}/diagnostic`,
      {
        method: "POST",
        body: JSON.stringify(opts),
      }
    ),

  getAIStatus: () => request<AIProviderStatus>("/api/ingestion/status"),

  listIngestionJobs: () => request<IngestionJob[]>("/api/ingestion/jobs"),

  getIngestionJob: (jobId: string) =>
    request<IngestionJob>(`/api/ingestion/jobs/${encodeURIComponent(jobId)}`),

  createIngestionJob: (payload: {
    mode: "topic" | "text" | "json";
    title: string;
    input_payload: string;
    domain_hint?: string;
    target_node_count?: number;
    auto_commit?: boolean;
    provider?: string;
  }) =>
    request<IngestionJob>("/api/ingestion/jobs", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  commitIngestionJob: (jobId: string) =>
    request<IngestionJob>(`/api/ingestion/jobs/${encodeURIComponent(jobId)}/commit`, {
      method: "POST",
    }),

  backtrackKeyword: (payload: {
    keyword: string;
    domain_hint?: string;
    max_new_nodes?: number;
    auto_commit?: boolean;
    provider?: string;
  }) =>
    request<BacktrackResult>("/api/ingestion/backtrack", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  ingestManuscript: async (payload: {
    file?: File | null;
    title?: string;
    textContent?: string;
    domainHint?: string;
    maxTotalNodes?: number;
    autoCommit?: boolean;
    provider?: string;
    apiKey?: string;
  }): Promise<ManuscriptIngestResult> => {
    const form = new FormData();
    if (payload.file) form.append("file", payload.file);
    if (payload.title) form.append("title", payload.title);
    if (payload.textContent) form.append("text_content", payload.textContent);
    if (payload.domainHint) form.append("domain_hint", payload.domainHint);
    if (payload.provider) form.append("provider", payload.provider);
    if (payload.apiKey) form.append("api_key", payload.apiKey);
    form.append("max_total_nodes", String(payload.maxTotalNodes ?? 15));
    form.append("auto_commit", String(Boolean(payload.autoCommit)));

    const res = await fetch(`${API_BASE}/api/ingestion/manuscript`, {
      method: "POST",
      body: form,
    });
    if (!res.ok) {
      const body = await res.text();
      throw new Error(body || `Manuscript ingestion failed (${res.status})`);
    }
    return res.json() as Promise<ManuscriptIngestResult>;
  },

  listUnsatisfied: () => request<ConceptNode[]>("/api/ingestion/unsatisfied"),

  resolveUnsatisfied: (payload: {
    batch_size?: number;
    node_ids?: string[];
    provider?: string;
    api_key?: string;
  }) =>
    request<ResolveUnsatisfiedResult>("/api/ingestion/resolve-unsatisfied", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
};
