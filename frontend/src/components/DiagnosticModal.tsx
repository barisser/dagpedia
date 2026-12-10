import { useCallback, useEffect, useState } from "react";
import { CheckCircle2, Loader2, X } from "lucide-react";
import { api } from "../api/client";
import type { DiagnosticPrompt, MasteryStatus } from "../types/graph";

interface DiagnosticModalProps {
  token: string;
  targetId?: string;
  onClose: () => void;
  onAnswer: (
    conceptId: string,
    status: MasteryStatus,
    cascadePrerequisites: boolean
  ) => Promise<void>;
}

export function DiagnosticModal({
  token,
  targetId,
  onClose,
  onAnswer,
}: DiagnosticModalProps) {
  const [prompt, setPrompt] = useState<DiagnosticPrompt | null>(null);
  const [loading, setLoading] = useState(true);
  const [answeredCount, setAnsweredCount] = useState(0);
  const [seenIds, setSeenIds] = useState<string[]>([]);

  const fetchNext = useCallback(
    async (exclude: string[]) => {
      setLoading(true);
      try {
        const res = await api.getDiagnostic(token, {
          target_id: targetId,
          exclude_ids: exclude,
          count: 1,
        });
        setPrompt(res[0] || null);
      } finally {
        setLoading(false);
      }
    },
    [token, targetId]
  );

  useEffect(() => {
    void fetchNext([]);
  }, [fetchNext]);

  const handleRate = useCallback(
    async (status: MasteryStatus) => {
      if (!prompt || loading) return;
      setLoading(true);
      const nextSeen = [...seenIds, prompt.node.id];
      setSeenIds(nextSeen);
      setAnsweredCount((c) => c + 1);
      await onAnswer(prompt.node.id, status, status === "known");
      await fetchNext(nextSeen);
    },
    [prompt, loading, seenIds, onAnswer, fetchNext]
  );

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "1") void handleRate("known");
      if (e.key === "2") void handleRate("familiar");
      if (e.key === "3") void handleRate("unknown");
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [handleRate, onClose]);

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Adaptive Frontier Assessment"
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
    >
      <div className="w-full max-w-xl rounded border border-neutral-300 bg-white shadow-2xl overflow-hidden">
        <div className="flex items-center justify-between border-b border-neutral-300 bg-[#f8f9fa] px-5 py-3.5">
          <div>
            <h3 className="font-wiki-serif text-base font-bold text-neutral-900">
              Adaptive Frontier Assessment
            </h3>
            <p className="text-xs text-neutral-600">
              Binary-search probing over the DAG to calibrate what you know
            </p>
          </div>
          <button
            onClick={onClose}
            className="rounded p-1 text-neutral-500 hover:bg-neutral-200 hover:text-neutral-900"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="p-6">
          {loading ? (
            <div className="flex flex-col items-center justify-center py-10 text-neutral-500">
              <Loader2 className="h-6 w-6 animate-spin text-neutral-700" />
              <span className="mt-2 text-xs">Selecting highest information-gain concept...</span>
            </div>
          ) : !prompt ? (
            <div className="py-8 text-center">
              <CheckCircle2 className="mx-auto h-9 w-9 text-emerald-700" />
              <h4 className="mt-2 font-wiki-serif text-lg font-bold text-neutral-900">
                Frontier Calibrated
              </h4>
              <p className="mt-1 text-xs text-neutral-600">
                You assessed {answeredCount} concepts. Your knowledge frontier is updated.
              </p>
              <button
                onClick={onClose}
                className="mt-4 rounded border border-neutral-900 bg-neutral-900 px-4 py-1.5 text-xs font-medium text-white hover:bg-neutral-700"
              >
                Return to Knowledge DAG
              </button>
            </div>
          ) : (
            <div>
              <div className="flex items-center justify-between text-xs text-neutral-500">
                <span>
                  {prompt.node.domain} · Lv.{prompt.node.difficulty}
                </span>
                <span>
                  {answeredCount} answered · Infers {prompt.ancestors_count} prereqs if Known
                </span>
              </div>

              <h4 className="mt-2 font-wiki-serif text-2xl font-bold text-neutral-900">
                {prompt.node.title}
              </h4>
              <p className="mt-1 text-xs leading-relaxed text-neutral-600">
                {prompt.node.summary}
              </p>

              <div className="mt-4 rounded border border-neutral-300 bg-[#f8f9fa] p-4">
                <div className="text-[10px] font-bold uppercase tracking-wider text-neutral-500">
                  Self-Assessment Prompt
                </div>
                <p className="mt-1 text-sm font-medium text-neutral-900 leading-relaxed">
                  {prompt.question}
                </p>
              </div>

              <div className="mt-5 grid grid-cols-3 gap-2">
                <button
                  onClick={() => void handleRate("known")}
                  className="rounded border border-emerald-700 bg-emerald-50 py-2.5 text-center text-emerald-900 transition hover:bg-emerald-700 hover:text-white"
                >
                  <div className="text-xs font-bold">Known</div>
                  <div className="text-[10px] opacity-75">Press 1</div>
                </button>
                <button
                  onClick={() => void handleRate("familiar")}
                  className="rounded border border-amber-600 bg-amber-50 py-2.5 text-center text-amber-900 transition hover:bg-amber-600 hover:text-white"
                >
                  <div className="text-xs font-bold">Familiar</div>
                  <div className="text-[10px] opacity-75">Press 2</div>
                </button>
                <button
                  onClick={() => void handleRate("unknown")}
                  className="rounded border border-neutral-400 bg-white py-2.5 text-center text-neutral-800 transition hover:bg-neutral-900 hover:text-white"
                >
                  <div className="text-xs font-bold">Unknown</div>
                  <div className="text-[10px] opacity-75">Press 3</div>
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
