import { useEffect, useState } from "react";
import {
  AlertTriangle,
  BookOpen,
  CheckCircle2,
  GitBranch,
  Loader2,
  Plus,
  Target,
  X,
} from "lucide-react";
import { api } from "../api/client";
import type { AIProviderStatus, BacktrackResult } from "../types/graph";

interface BacktrackModalProps {
  initialKeyword?: string;
  onClose: () => void;
  onAddedToGraph: (targetNodeId: string) => Promise<void>;
  onOpenArticle: (nodeId: string) => void;
}

export function BacktrackModal({
  initialKeyword = "",
  onClose,
  onAddedToGraph,
  onOpenArticle,
}: BacktrackModalProps) {
  const [keyword, setKeyword] = useState(initialKeyword);
  const [domainHint, setDomainHint] = useState("");
  const [maxNewNodes, setMaxNewNodes] = useState(6);
  const [autoCommit, setAutoCommit] = useState(true);

  const [providerStatus, setProviderStatus] = useState<AIProviderStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [committing, setCommitting] = useState(false);
  const [result, setResult] = useState<BacktrackResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    void api.getAIStatus().then(setProviderStatus).catch(() => {});
  }, []);

  const handleRun = async (e?: React.FormEvent) => {
    e?.preventDefault();
    const trimmed = keyword.trim();
    if (trimmed.length < 2) {
      setError("Enter a concept or keyword (at least 2 characters).");
      return;
    }

    setError(null);
    setLoading(true);
    setResult(null);
    try {
      const res = await api.backtrackKeyword({
        keyword: trimmed,
        domain_hint: domainHint || undefined,
        max_new_nodes: maxNewNodes,
        auto_commit: autoCommit,
      });
      setResult(res);
      if (res.status === "committed") {
        await onAddedToGraph(res.target_node_id);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Backtrack failed");
    } finally {
      setLoading(false);
    }
  };

  const handleCommitPreview = async () => {
    if (!result) return;
    setCommitting(true);
    setError(null);
    try {
      const updated = await api.commitIngestionJob(result.job_id);
      setResult({ ...result, status: updated.status });
      await onAddedToGraph(result.target_node_id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Commit failed");
    } finally {
      setCommitting(false);
    }
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Add Concept and Backtrack Prerequisites"
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
    >
      <div className="flex max-h-[90vh] w-full max-w-2xl flex-col rounded border border-neutral-300 bg-white shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-neutral-300 bg-[#f8f9fa] px-5 py-3.5">
          <div>
            <h3 className="font-wiki-serif text-base font-bold text-neutral-900">
              Add Concept &amp; Backtrack Prerequisites
            </h3>
            <p className="text-xs text-neutral-600">
              Enter any keyword — AI adds it and backtracks atomic prerequisite nodes until every branch connects to existing concepts in the DAG
            </p>
          </div>
          <button
            onClick={onClose}
            className="rounded p-1 text-neutral-500 hover:bg-neutral-200 hover:text-neutral-900"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Body */}
        <div className="flex-1 overflow-y-auto p-5 space-y-4">
          <form onSubmit={(e) => void handleRun(e)} className="space-y-3.5">
            <div>
              <label className="block text-[11px] font-bold uppercase tracking-wider text-neutral-600">
                Target Keyword / Academic Concept
              </label>
              <div className="mt-1 flex gap-2">
                <input
                  type="text"
                  autoFocus
                  value={keyword}
                  onChange={(e) => setKeyword(e.target.value)}
                  placeholder="e.g. Kalman Filter, Black-Scholes Equation, Attention Sinks, Galois Theory..."
                  className="flex-1 rounded border border-neutral-400 bg-white px-3 py-2 text-sm text-neutral-900 focus:border-neutral-900 focus:outline-none"
                />
                <button
                  type="submit"
                  disabled={loading}
                  className="inline-flex shrink-0 items-center gap-1.5 rounded border border-neutral-900 bg-neutral-900 px-4 py-2 text-xs font-medium text-white hover:bg-neutral-700 disabled:opacity-60"
                >
                  {loading ? (
                    <Loader2 className="h-3.5 w-3.5 animate-spin" />
                  ) : (
                    <Plus className="h-3.5 w-3.5" />
                  )}
                  {loading ? "Backtracking..." : "Add & Backtrack"}
                </button>
              </div>
            </div>

            <div className="flex flex-wrap items-center justify-between gap-3 text-xs text-neutral-700">
              <div className="flex flex-wrap items-center gap-3">
                <label className="flex items-center gap-1.5">
                  <span className="text-neutral-500">Domain:</span>
                  <select
                    value={domainHint}
                    onChange={(e) => setDomainHint(e.target.value)}
                    className="rounded border border-neutral-300 bg-white px-2 py-1 text-xs text-neutral-900"
                  >
                    <option value="">Auto-detect</option>
                    <option value="High School Math">High School Math</option>
                    <option value="Mathematics">Mathematics</option>
                    <option value="Computer Science">Computer Science</option>
                    <option value="Machine Learning">Machine Learning</option>
                    <option value="Physics">Physics</option>
                    <option value="Biology">Biology</option>
                    <option value="Economics">Economics</option>
                    <option value="Frontier Research">Frontier Research</option>
                  </select>
                </label>

                <label className="flex items-center gap-1.5">
                  <span className="text-neutral-500">Max new nodes:</span>
                  <input
                    type="number"
                    min={1}
                    max={20}
                    value={maxNewNodes}
                    onChange={(e) => setMaxNewNodes(Number(e.target.value) || 6)}
                    className="w-14 rounded border border-neutral-300 px-2 py-1 text-center text-xs"
                  />
                </label>
              </div>

              <label className="flex items-center gap-1.5 cursor-pointer select-none">
                <input
                  type="checkbox"
                  checked={autoCommit}
                  onChange={(e) => setAutoCommit(e.target.checked)}
                  className="rounded border-neutral-400"
                />
                Commit directly to DAG
              </label>
            </div>

            {providerStatus && (
              <div className="text-[11px] text-neutral-500">
                Active AI provider:{" "}
                <strong className="uppercase text-neutral-800">
                  {providerStatus.active_provider}
                </strong>
                {providerStatus.active_provider === "heuristic" &&
                  " (set GEMINI_API_KEY, OPENAI_API_KEY, or ANTHROPIC_API_KEY in backend/.env for full LLM backtracking)"}
              </div>
            )}
          </form>

          {error && (
            <div className="flex items-center gap-2 rounded border border-red-300 bg-red-50 px-3 py-2 text-xs text-red-800">
              <AlertTriangle className="h-4 w-4 shrink-0" />
              {error}
            </div>
          )}

          {/* Result Summary */}
          {result && (
            <div className="rounded border border-neutral-300 bg-[#f8f9fa] p-4 space-y-3.5">
              <div className="flex items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4 text-emerald-700" />
                  <span className="font-wiki-serif text-sm font-bold text-neutral-900">
                    {result.status === "committed"
                      ? `Added "${result.keyword}" and backtracked prerequisites into DAG`
                      : `Preview ready for "${result.keyword}"`}
                  </span>
                </div>
                <span className="shrink-0 whitespace-nowrap rounded border border-neutral-300 bg-white px-2 py-0.5 text-[10px] font-semibold uppercase text-neutral-700">
                  +{result.added_nodes.length} nodes · +{result.added_edges.length} edges
                </span>
              </div>

              {result.connected_anchor_ids.length > 0 && (
                <div className="flex flex-wrap items-center gap-1.5 text-xs">
                  <span className="inline-flex items-center gap-1 font-medium text-neutral-600">
                    <GitBranch className="h-3.5 w-3.5" /> Connected to existing DAG anchors:
                  </span>
                  {result.connected_anchor_ids.map((aid) => (
                    <span
                      key={aid}
                      className="rounded border border-neutral-300 bg-white px-2 py-0.5 font-mono text-[11px] text-neutral-800"
                    >
                      {aid}
                    </span>
                  ))}
                </div>
              )}

              {result.added_nodes.length > 0 && (
                <div className="divide-y divide-neutral-200 rounded border border-neutral-300 bg-white">
                  {result.added_nodes.map((n, idx) => {
                    const nid = String(n.id || idx);
                    const isTarget = nid === result.target_node_id;
                    return (
                      <div
                        key={nid}
                        className="flex items-center justify-between gap-2 px-3 py-2 text-xs"
                      >
                        <div className="min-w-0">
                          <div className="flex items-center gap-1.5">
                            <span className="font-wiki-serif font-bold text-neutral-900">
                              {String(n.title || nid)}
                            </span>
                            {isTarget && (
                              <span className="rounded bg-neutral-900 px-1.5 py-0.5 text-[9px] font-bold uppercase text-white">
                                Target
                              </span>
                            )}
                          </div>
                          <div className="mt-0.5 line-clamp-1 text-[11px] text-neutral-600">
                            {String(n.summary || "")}
                          </div>
                        </div>
                        {result.status === "committed" && (
                          <button
                            onClick={() => {
                              onOpenArticle(nid);
                              onClose();
                            }}
                            className="shrink-0 text-[11px] font-medium text-[#0645ad] hover:underline"
                          >
                            Article
                          </button>
                        )}
                      </div>
                    );
                  })}
                </div>
              )}

              <div className="flex flex-wrap items-center justify-end gap-2 pt-1">
                {result.status === "preview_ready" ? (
                  <button
                    onClick={() => void handleCommitPreview()}
                    disabled={committing}
                    className="inline-flex items-center gap-1.5 rounded border border-emerald-800 bg-emerald-700 px-3.5 py-1.5 text-xs font-medium text-white hover:bg-emerald-800 disabled:opacity-60"
                  >
                    {committing && <Loader2 className="h-3.5 w-3.5 animate-spin" />}
                    Commit to Live DAG &amp; Trace Path
                  </button>
                ) : (
                  <>
                    <button
                      onClick={() => {
                        onOpenArticle(result.target_node_id);
                        onClose();
                      }}
                      className="inline-flex items-center gap-1.5 rounded border border-neutral-300 bg-white px-3 py-1.5 text-xs font-medium text-neutral-800 hover:bg-neutral-100"
                    >
                      <BookOpen className="h-3.5 w-3.5" /> Open Target Article
                    </button>
                    <button
                      onClick={onClose}
                      className="inline-flex items-center gap-1.5 rounded border border-neutral-900 bg-neutral-900 px-3.5 py-1.5 text-xs font-medium text-white hover:bg-neutral-700"
                    >
                      <Target className="h-3.5 w-3.5" /> View Full Path on DAG
                    </button>
                  </>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
