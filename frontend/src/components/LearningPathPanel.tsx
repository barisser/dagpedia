import { BookOpen, CheckCircle2, Clock, X } from "lucide-react";
import type { LearningPath, MasteryStatus } from "../types/graph";

interface LearningPathPanelProps {
  path: LearningPath;
  selectedNodeId: string | null;
  onSelectNode: (nodeId: string) => void;
  onOpenConceptPage: (nodeId: string) => void;
  onUpdateMastery: (conceptId: string, status: MasteryStatus) => void;
  onClearPath: () => void;
}

export function LearningPathPanel({
  path,
  selectedNodeId,
  onSelectNode,
  onOpenConceptPage,
  onUpdateMastery,
  onClearPath,
}: LearningPathPanelProps) {
  return (
    <aside className="z-20 flex h-full w-80 xl:w-96 shrink-0 flex-col border-r border-neutral-300 bg-white">
      {/* Header */}
      <div className="border-b border-neutral-300 bg-[#f8f9fa] p-4">
        <div className="flex items-start justify-between gap-2">
          <div>
            <h2 className="font-wiki-serif text-base font-bold text-neutral-900">
              Learning Path
            </h2>
            <p className="text-xs text-neutral-600">
              Ordered prerequisite sequence from your frontier
            </p>
          </div>
          <button
            onClick={onClearPath}
            title="Clear active path"
            className="rounded p-1 text-neutral-500 hover:bg-neutral-200 hover:text-neutral-900"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Progress Bar */}
        <div className="mt-3 rounded border border-neutral-300 bg-white p-2.5">
          <div className="flex items-center justify-between text-xs">
            <span className="font-medium text-neutral-700">
              Prerequisite Readiness
            </span>
            <span className="font-bold text-neutral-900">
              {path.completion_percent}%
            </span>
          </div>
          <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-neutral-200">
            <div
              className="h-full bg-neutral-900 transition-all duration-300"
              style={{ width: `${Math.min(100, path.completion_percent)}%` }}
            />
          </div>
          <div className="mt-2 flex items-center justify-between text-[11px] text-neutral-600">
            <span className="flex items-center gap-1">
              <Clock className="h-3 w-3" /> ~{path.estimated_hours_remaining}h remaining
            </span>
            <span>
              <strong>{path.already_known_ids.length} / {path.total_nodes_in_cone}</strong> · {path.already_known_ids.length} known, {path.remaining_nodes} remaining
            </span>
          </div>
        </div>
      </div>

      {/* Ordered Steps */}
      <div className="flex-1 overflow-y-auto divide-y divide-neutral-200">
        {path.steps.length === 0 ? (
          <div className="p-6 text-center">
            <CheckCircle2 className="mx-auto h-7 w-7 text-emerald-700" />
            <div className="mt-2 font-wiki-serif text-sm font-bold text-neutral-900">
              Target Mastered
            </div>
            <p className="mt-1 text-xs text-neutral-600">
              All concepts in this prerequisite cone are marked Known.
            </p>
          </div>
        ) : (
          path.steps.map((step) => {
            const isSelected = selectedNodeId === step.node.id;
            return (
              <div
                key={step.node.id}
                onClick={() => onSelectNode(step.node.id)}
                className={`cursor-pointer px-3.5 py-2.5 transition ${
                  isSelected ? "bg-blue-50/60" : "hover:bg-[#f8f9fa]"
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-start gap-2 min-w-0">
                    <span
                      className={`mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-[2px] text-[10px] font-bold ${
                        step.is_target
                          ? "bg-neutral-900 text-white"
                          : step.is_frontier_entry
                          ? "bg-[#0645ad] text-white"
                          : "border border-neutral-300 bg-[#f8f9fa] text-neutral-700"
                      }`}
                    >
                      {step.order}
                    </span>
                    <div className="min-w-0">
                      <div className="font-wiki-serif text-xs font-bold text-neutral-900 leading-snug">
                        {step.node.title}
                      </div>
                      <div className="mt-0.5 flex flex-wrap items-center gap-1.5 text-[11px] text-neutral-500">
                        <span>{step.node.domain}</span>
                        <span>·</span>
                        <span>{step.effective_hours}h</span>
                        {step.is_frontier_entry && (
                          <span className="font-semibold text-[#0645ad]">
                            · Start here
                          </span>
                        )}
                        {step.is_target && (
                          <span className="font-semibold text-neutral-900">
                            · Target
                          </span>
                        )}
                      </div>
                    </div>
                  </div>

                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      onOpenConceptPage(step.node.id);
                    }}
                    title="Open concept article"
                    className="shrink-0 rounded border border-neutral-300 bg-white p-1 text-neutral-600 hover:border-neutral-800 hover:text-neutral-900"
                  >
                    <BookOpen className="h-3.5 w-3.5" />
                  </button>
                </div>

                {/* Inline 3-way mastery quick toggles */}
                <div
                  className="mt-2 grid grid-cols-3 gap-1"
                  onClick={(e) => e.stopPropagation()}
                >
                  {(["known", "familiar", "unknown"] as MasteryStatus[]).map(
                    (st) => {
                      const active = step.mastery === st;
                      const style =
                        st === "known"
                          ? active
                            ? "border-emerald-700 bg-emerald-700 text-white"
                            : "border-neutral-300 bg-white text-neutral-600 hover:border-emerald-700 hover:text-emerald-800"
                          : st === "familiar"
                          ? active
                            ? "border-amber-600 bg-amber-600 text-white"
                            : "border-neutral-300 bg-white text-neutral-600 hover:border-amber-600 hover:text-amber-800"
                          : active
                          ? "border-neutral-800 bg-neutral-200 text-neutral-900 font-semibold"
                          : "border-neutral-300 bg-white text-neutral-600 hover:border-neutral-500";

                      return (
                        <button
                          key={st}
                          onClick={() => onUpdateMastery(step.node.id, st)}
                          className={`rounded-[3px] border py-0.5 text-[11px] capitalize transition ${style}`}
                        >
                          {st}
                        </button>
                      );
                    }
                  )}
                </div>
              </div>
            );
          })
        )}
      </div>
    </aside>
  );
}
