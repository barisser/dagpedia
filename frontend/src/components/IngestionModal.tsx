import { useEffect, useState } from "react";
import { AlertTriangle, CheckCircle2, Loader2, X } from "lucide-react";
import { api } from "../api/client";
import type { AIProviderStatus, IngestionJob } from "../types/graph";

interface IngestionModalProps {
  onClose: () => void;
  onGraphUpdated: () => Promise<void>;
}

const SAMPLE_JSON = JSON.stringify(
  {
    nodes: [
      {
        id: "equivariant-neural-networks",
        title: "SE(3)-Equivariant Neural Networks",
        domain: "Frontier Research",
        subdomain: "AI for Science",
        summary: "Neural architectures preserving 3D rotational and translational symmetries for molecular and protein modeling.",
        difficulty: 5,
        estimated_hours: 5,
        is_frontier: true,
        keywords: ["equivariance", "se3", "alphafold", "molecules"],
        resources: [
          {
            title: "SE(3)-Transformers (Fuchs et al., 2020)",
            url: "https://arxiv.org/abs/2006.10503",
            kind: "paper",
          },
        ],
        learning_material:
          "### Building on Graph Neural Networks\nA map $f$ is $G$-equivariant if $f(g \\cdot x) = g \\cdot f(x)$ for every rigid 3D rotation/translation $g \\in \\mathrm{SE}(3)$, dramatically improving sample efficiency in molecular and protein folding tasks.",
      },
    ],
    edges: [
      {
        source_id: "message-passing-gnns",
        target_id: "equivariant-neural-networks",
        strength: "required",
        rationale: "SE(3)-equivariant layers extend GNN message passing with spherical harmonics",
      },
    ],
  },
  null,
  2
);

export function IngestionModal({
  onClose,
  onGraphUpdated,
}: IngestionModalProps) {
  const [mode, setMode] = useState<"topic" | "text" | "json">("topic");
  const [title, setTitle] = useState("");
  const [domainHint, setDomainHint] = useState("Frontier Research");
  const [inputPayload, setInputPayload] = useState("");
  const [targetCount, setTargetCount] = useState(12);
  const [autoCommit, setAutoCommit] = useState(false);

  const [providerStatus, setProviderStatus] = useState<AIProviderStatus | null>(null);
  const [jobs, setJobs] = useState<IngestionJob[]>([]);
  const [activeJob, setActiveJob] = useState<IngestionJob | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [committing, setCommitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    void api.getAIStatus().then(setProviderStatus).catch(() => {});
    void api.listIngestionJobs().then(setJobs).catch(() => {});
  }, []);

  useEffect(() => {
    if (!activeJob || !["queued", "processing"].includes(activeJob.status)) {
      return;
    }
    const timer = setInterval(async () => {
      try {
        const updated = await api.getIngestionJob(activeJob.id);
        setActiveJob(updated);
        if (!["queued", "processing"].includes(updated.status)) {
          const all = await api.listIngestionJobs();
          setJobs(all);
          if (updated.status === "committed") {
            await onGraphUpdated();
          }
        }
      } catch {
        // ignore
      }
    }, 900);
    return () => clearInterval(timer);
  }, [activeJob, onGraphUpdated]);

  const handleSubmit = async () => {
    setError(null);
    const trimmedInput = inputPayload.trim();
    const trimmedTitle = title.trim() || trimmedInput.slice(0, 60) || "Bulk Import";
    if (!trimmedInput) {
      setError("Please enter a topic, syllabus/paper text, or JSON payload.");
      return;
    }

    setSubmitting(true);
    try {
      const job = await api.createIngestionJob({
        mode,
        title: trimmedTitle,
        input_payload: trimmedInput,
        domain_hint: domainHint,
        target_node_count: targetCount,
        auto_commit: autoCommit,
      });
      setActiveJob(job);
      setJobs((prev) => [job, ...prev]);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to submit ingestion job");
    } finally {
      setSubmitting(false);
    }
  };

  const handleCommit = async (jobId: string) => {
    setCommitting(true);
    setError(null);
    try {
      const updated = await api.commitIngestionJob(jobId);
      setActiveJob(updated);
      setJobs((prev) => prev.map((j) => (j.id === jobId ? updated : j)));
      await onGraphUpdated();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to commit job");
    } finally {
      setCommitting(false);
    }
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="AI Bulk Knowledge Ingestion Studio"
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
    >
      <div className="flex max-h-[90vh] w-full max-w-4xl flex-col rounded border border-neutral-300 bg-white shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-neutral-300 bg-[#f8f9fa] px-5 py-3.5">
          <div>
            <h3 className="font-wiki-serif text-base font-bold text-neutral-900">
              AI Bulk Knowledge Ingestion
            </h3>
            <p className="text-xs text-neutral-600">
              Import atomic concepts from topics, syllabi, papers, or JSON with cycle validation
            </p>
          </div>
          <div className="flex items-center gap-3">
            {providerStatus && (
              <span className="rounded border border-neutral-300 bg-white px-2 py-0.5 text-[11px] text-neutral-700">
                Provider:{" "}
                <strong className="uppercase">{providerStatus.active_provider}</strong>
              </span>
            )}
            <button
              onClick={onClose}
              className="rounded p-1 text-neutral-500 hover:bg-neutral-200 hover:text-neutral-900"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>

        {/* Body */}
        <div className="grid flex-1 grid-cols-1 md:grid-cols-12 overflow-hidden">
          {/* Left Form */}
          <div className="md:col-span-7 overflow-y-auto border-b md:border-b-0 md:border-r border-neutral-300 p-5 space-y-4">
            <div className="grid grid-cols-3 gap-1 rounded border border-neutral-300 bg-[#f8f9fa] p-1">
              {[
                { id: "topic", label: "Topic Expansion" },
                { id: "text", label: "Syllabus / Paper" },
                { id: "json", label: "Bulk JSON" },
              ].map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => {
                    setMode(tab.id as "topic" | "text" | "json");
                    if (tab.id === "json" && !inputPayload) {
                      setTitle("SE(3)-Equivariant Neural Networks");
                      setInputPayload(SAMPLE_JSON);
                    }
                  }}
                  className={`rounded-[3px] py-1.5 text-xs font-medium transition ${
                    mode === tab.id
                      ? "bg-neutral-900 text-white"
                      : "text-neutral-700 hover:bg-neutral-200"
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-[11px] font-bold uppercase tracking-wider text-neutral-600">
                  Import Title
                </label>
                <input
                  type="text"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="e.g. Causal Inference"
                  className="mt-1 w-full rounded border border-neutral-300 bg-white px-2.5 py-1.5 text-xs text-neutral-900 focus:border-neutral-900 focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-[11px] font-bold uppercase tracking-wider text-neutral-600">
                  Domain
                </label>
                <select
                  value={domainHint}
                  onChange={(e) => setDomainHint(e.target.value)}
                  className="mt-1 w-full rounded border border-neutral-300 bg-white px-2.5 py-1.5 text-xs text-neutral-900 focus:border-neutral-900 focus:outline-none"
                >
                  <option>Frontier Research</option>
                  <option>High School Math</option>
                  <option>Mathematics</option>
                  <option>Computer Science</option>
                  <option>Machine Learning</option>
                  <option>Physics</option>
                  <option>Biology</option>
                  <option>Economics</option>
                </select>
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between">
                <label className="block text-[11px] font-bold uppercase tracking-wider text-neutral-600">
                  {mode === "topic"
                    ? "Topic or Frontier Area"
                    : mode === "text"
                    ? "Paste Syllabus, Paper Abstract, or Notes"
                    : "Bulk DAG JSON"}
                </label>
                {mode === "json" && (
                  <button
                    onClick={() => {
                      setTitle("SE(3)-Equivariant Neural Networks");
                      setInputPayload(SAMPLE_JSON);
                    }}
                    className="text-[11px] text-[#0645ad] hover:underline"
                  >
                    Load Sample JSON
                  </button>
                )}
              </div>
              <textarea
                rows={mode === "topic" ? 4 : 8}
                value={inputPayload}
                onChange={(e) => setInputPayload(e.target.value)}
                placeholder={
                  mode === "topic"
                    ? "e.g. Causal Inference and Do-Calculus"
                    : mode === "text"
                    ? "Paste syllabus items or paper text..."
                    : '{"nodes": [...], "edges": [...]}'
                }
                className="mt-1 w-full rounded border border-neutral-300 bg-[#f8f9fa] p-2.5 font-mono text-xs text-neutral-900 focus:border-neutral-900 focus:bg-white focus:outline-none"
              />
            </div>

            <div className="flex flex-wrap items-center justify-between gap-3">
              {mode !== "json" && (
                <div className="flex items-center gap-2 text-xs text-neutral-700">
                  <span>Target nodes:</span>
                  <input
                    type="number"
                    min={3}
                    max={60}
                    value={targetCount}
                    onChange={(e) => setTargetCount(Number(e.target.value) || 12)}
                    className="w-16 rounded border border-neutral-300 px-2 py-1 text-center text-xs"
                  />
                </div>
              )}

              <label className="flex items-center gap-2 text-xs text-neutral-700 cursor-pointer">
                <input
                  type="checkbox"
                  checked={autoCommit}
                  onChange={(e) => setAutoCommit(e.target.checked)}
                  className="rounded border-neutral-400"
                />
                Auto-commit validated DAG immediately
              </label>
            </div>

            {error && (
              <div className="flex items-center gap-2 rounded border border-red-300 bg-red-50 px-3 py-2 text-xs text-red-800">
                <AlertTriangle className="h-4 w-4 shrink-0" />
                {error}
              </div>
            )}

            <button
              onClick={handleSubmit}
              disabled={submitting}
              className="flex w-full items-center justify-center gap-2 rounded border border-neutral-900 bg-neutral-900 py-2 text-xs font-medium text-white hover:bg-neutral-700 disabled:opacity-60"
            >
              {submitting && <Loader2 className="h-3.5 w-3.5 animate-spin" />}
              Queue AI Ingestion Job
            </button>
          </div>

          {/* Right Preview & Queue */}
          <div className="md:col-span-5 flex flex-col overflow-hidden bg-[#f8f9fa]">
            <div className="border-b border-neutral-300 px-4 py-2.5 text-[11px] font-bold uppercase tracking-wider text-neutral-600">
              Preview & Queue ({jobs.length})
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-3">
              {activeJob ? (
                <div className="rounded border border-neutral-300 bg-white p-3.5 space-y-3">
                  <div className="flex items-center justify-between gap-2">
                    <span className="truncate font-wiki-serif text-sm font-bold text-neutral-900">
                      {activeJob.title}
                    </span>
                    <span className="shrink-0 whitespace-nowrap rounded border border-neutral-300 bg-[#f8f9fa] px-2 py-0.5 text-[10px] font-semibold uppercase text-neutral-800">
                      {activeJob.status.replace("_", " ")}
                    </span>
                  </div>

                  {["queued", "processing"].includes(activeJob.status) && (
                    <div className="flex items-center gap-2 text-xs text-neutral-600">
                      <Loader2 className="h-4 w-4 animate-spin" />
                      Extracting nodes & checking DAG acyclicity...
                    </div>
                  )}

                  {activeJob.status === "failed" && (
                    <p className="text-xs text-red-700">{activeJob.error_message}</p>
                  )}

                  {(activeJob.status === "preview_ready" ||
                    activeJob.status === "committed") && (
                    <>
                      <div className="grid grid-cols-2 gap-2 text-center">
                        <div className="rounded border border-neutral-200 bg-[#f8f9fa] p-2">
                          <div className="text-base font-bold text-neutral-900">
                            +{activeJob.validation_report.new_nodes_count ?? 0}
                          </div>
                          <div className="text-[10px] text-neutral-600">New Nodes</div>
                        </div>
                        <div className="rounded border border-neutral-200 bg-[#f8f9fa] p-2">
                          <div className="text-base font-bold text-neutral-900">
                            +{activeJob.validation_report.new_edges_count ?? 0}
                          </div>
                          <div className="text-[10px] text-neutral-600">DAG Edges</div>
                        </div>
                      </div>

                      <div className="max-h-40 overflow-y-auto divide-y divide-neutral-200 border border-neutral-200 rounded">
                        {activeJob.extracted_nodes.map((n, i) => (
                          <div
                            key={i}
                            className="flex items-center justify-between px-2.5 py-1.5 text-[11px]"
                          >
                            <span className="truncate font-medium text-neutral-900">
                              {String(n.title || n.id)}
                            </span>
                            <span className="ml-2 shrink-0 text-[10px] text-neutral-500">
                              Lv.{String(n.difficulty ?? 3)}
                            </span>
                          </div>
                        ))}
                      </div>

                      {activeJob.status === "preview_ready" ? (
                        <button
                          onClick={() => void handleCommit(activeJob.id)}
                          disabled={committing}
                          className="flex w-full items-center justify-center gap-1.5 rounded border border-emerald-800 bg-emerald-700 py-2 text-xs font-medium text-white hover:bg-emerald-800 disabled:opacity-60"
                        >
                          {committing ? (
                            <Loader2 className="h-3.5 w-3.5 animate-spin" />
                          ) : (
                            <CheckCircle2 className="h-3.5 w-3.5" />
                          )}
                          Commit to Live Knowledge DAG
                        </button>
                      ) : (
                        <div className="flex items-center justify-center gap-1.5 rounded border border-emerald-300 bg-emerald-50 py-1.5 text-xs font-medium text-emerald-800">
                          <CheckCircle2 className="h-3.5 w-3.5" /> Merged into DAG
                        </div>
                      )}
                    </>
                  )}
                </div>
              ) : (
                <div className="rounded border border-dashed border-neutral-300 bg-white p-5 text-center text-xs text-neutral-500">
                  Submit a topic, syllabus, or JSON batch to preview extracted atomic concepts and merge into the DAG.
                </div>
              )}

              {jobs.length > 0 && (
                <div className="pt-2 space-y-1">
                  <div className="text-[10px] font-bold uppercase tracking-wider text-neutral-500">
                    Recent Jobs
                  </div>
                  {jobs.slice(0, 6).map((j) => (
                    <button
                      key={j.id}
                      onClick={() => setActiveJob(j)}
                      className={`flex w-full items-center justify-between rounded border px-2.5 py-1.5 text-left text-xs ${
                        activeJob?.id === j.id
                          ? "border-neutral-900 bg-white font-semibold"
                          : "border-neutral-300 bg-white hover:bg-neutral-50"
                      }`}
                    >
                      <span className="truncate text-neutral-900">{j.title}</span>
                      <span className="ml-2 shrink-0 text-[10px] uppercase text-neutral-500">
                        {j.status.replace("_", " ")}
                      </span>
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
