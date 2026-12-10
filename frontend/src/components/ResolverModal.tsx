import { useCallback, useEffect, useState } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  GitBranch,
  Loader2,
  Play,
  X,
} from "lucide-react";
import { api } from "../api/client";
import type { ConceptNode, ResolveUnsatisfiedResult } from "../types/graph";

interface ResolverModalProps {
  onClose: () => void;
  onGraphUpdated: () => Promise<void>;
  onOpenArticle: (nodeId: string) => void;
}

export function ResolverModal({
  onClose,
  onGraphUpdated,
  onOpenArticle,
}: ResolverModalProps) {
  const [queue, setQueue] = useState<ConceptNode[]>([]);
  const [loadingQueue, setLoadingQueue] = useState(true);
  const [batchSize, setBatchSize] = useState(5);
  const [running, setRunning] = useState(false);
  const [lastRun, setLastRun] = useState<ResolveUnsatisfiedResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const fetchQueue = useCallback(async () => {
    setLoadingQueue(true);
    try {
      const items = await api.listUnsatisfied();
      setQueue(items);
    } finally {
      setLoadingQueue(false);
    }
  }, []);

  useEffect(() => {
    void fetchQueue();
  }, [fetchQueue]);

  const handleRunBatch = async (specificIds?: string[]) => {
    setRunning(true);
    setError(null);
    try {
      const savedProv = localStorage.getItem("learngraph_ai_provider") || undefined;
      const savedKey = localStorage.getItem("learngraph_ai_key") || undefined;
      const res = await api.resolveUnsatisfied({
        batch_size: specificIds ? specificIds.length : batchSize,
        node_ids: specificIds,
        provider: savedKey ? savedProv : undefined,
        api_key: savedKey || undefined,
      });
      setLastRun(res);
      await onGraphUpdated();
      await fetchQueue();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Cleanup job failed");
    } finally {
      setRunning(false);
    }
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Dependency Cleanup Job"
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
    >
      <div className="flex max-h-[88vh] w-full max-w-2xl flex-col rounded border border-neutral-300 bg-white shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-neutral-300 bg-[#f8f9fa] px-5 py-3.5">
          <div>
            <h3 className="font-wiki-serif text-base font-bold text-neutral-900">
              Dependency Cleanup Job ({queue.length} Unsatisfied)
            </h3>
            <p className="text-xs text-neutral-600">
              Resolves immediate 1-step prerequisites for unsatisfied nodes, deduplicates against the DAG, and marks newly added prerequisites unsatisfied for the next pass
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
          {/* Controls */}
          <div className="flex flex-wrap items-center justify-between gap-3 rounded border border-neutral-300 bg-[#f8f9fa] p-3">
            <label className="flex items-center gap-2 text-xs text-neutral-700">
              <span>Nodes per cleanup pass:</span>
              <input
                type="number"
                min={1}
                max={20}
                value={batchSize}
                onChange={(e) => setBatchSize(Number(e.target.value) || 5)}
                className="w-16 rounded border border-neutral-300 bg-white px-2 py-1 text-center text-xs"
              />
            </label>

            <button
              onClick={() => void handleRunBatch()}
              disabled={running || queue.length === 0}
              className="inline-flex items-center gap-1.5 rounded border border-neutral-900 bg-neutral-900 px-4 py-1.5 text-xs font-medium text-white hover:bg-neutral-700 disabled:opacity-50"
            >
              {running ? (
                <Loader2 className="h-3.5 w-3.5 animate-spin" />
              ) : (
                <Play className="h-3.5 w-3.5" />
              )}
              {running
                ? "Resolving 1-Step Dependencies..."
                : `Run Cleanup Pass (up to ${Math.min(batchSize, queue.length)})`}
            </button>
          </div>

          {error && (
            <div className="flex items-center gap-2 rounded border border-red-300 bg-red-50 px-3 py-2 text-xs text-red-800">
              <AlertTriangle className="h-4 w-4 shrink-0" />
              {error}
            </div>
          )}

          {/* Last Run Summary */}
          {lastRun && (
            <div className="rounded border border-emerald-300 bg-emerald-50/70 p-3.5 text-xs space-y-2">
              <div className="flex items-center justify-between gap-2">
                <span className="flex items-center gap-1.5 font-bold text-emerald-900">
                  <CheckCircle2 className="h-4 w-4 text-emerald-700" />
                  Satisfied {lastRun.newly_satisfied_ids.length} nodes · Added{" "}
                  {lastRun.created_nodes.length} new prerequisites · Added{" "}
                  {lastRun.created_edges.length} edges
                </span>
                <span className="text-[11px] text-emerald-800">
                  {lastRun.remaining_unsatisfied_count} remaining
                </span>
              </div>
              {lastRun.reused_existing_ids.length > 0 && (
                <div className="flex flex-wrap items-center gap-1 text-[11px] text-emerald-900">
                  <span className="inline-flex items-center gap-1 font-medium">
                    <GitBranch className="h-3 w-3" /> Reused existing DAG nodes (no duplicates):
                  </span>
                  {lastRun.reused_existing_ids.slice(0, 8).map((id) => (
                    <span
                      key={id}
                      className="rounded border border-emerald-300 bg-white px-1.5 py-0.5 font-mono text-[10px]"
                    >
                      {id}
                    </span>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Unsatisfied Queue List */}
          <div>
            <div className="text-[11px] font-bold uppercase tracking-wider text-neutral-500">
              Unsatisfied Nodes Queue ({queue.length})
            </div>

            {loadingQueue ? (
              <div className="py-8 text-center text-xs text-neutral-500">
                <Loader2 className="mx-auto h-5 w-5 animate-spin" />
              </div>
            ) : queue.length === 0 ? (
              <div className="mt-2 rounded border border-neutral-300 bg-[#f8f9fa] p-6 text-center">
                <CheckCircle2 className="mx-auto h-7 w-7 text-emerald-700" />
                <div className="mt-2 font-wiki-serif text-sm font-bold text-neutral-900">
                  All DAG Nodes Are Satisfied
                </div>
                <p className="mt-1 text-xs text-neutral-600">
                  Every concept in the graph has its immediate 1-step prerequisites resolved.
                </p>
              </div>
            ) : (
              <div className="mt-2 divide-y divide-neutral-200 rounded border border-neutral-300 bg-white">
                {queue.map((node) => (
                  <div
                    key={node.id}
                    className="flex items-center justify-between gap-3 px-3 py-2 text-xs"
                  >
                    <div className="min-w-0">
                      <button
                        onClick={() => {
                          onOpenArticle(node.id);
                          onClose();
                        }}
                        className="font-wiki-serif font-bold text-[#0645ad] hover:underline text-left"
                      >
                        {node.title}
                      </button>
                      <div className="text-[11px] text-neutral-500">
                        {node.domain} · Lv.{node.difficulty} · {node.prerequisite_ids.length} current prereqs
                      </div>
                    </div>
                    <button
                      onClick={() => void handleRunBatch([node.id])}
                      disabled={running}
                      className="shrink-0 rounded border border-neutral-300 bg-[#f8f9fa] px-2.5 py-1 text-[11px] font-medium text-neutral-800 hover:border-neutral-900 hover:bg-white disabled:opacity-50"
                    >
                      Resolve Now
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
