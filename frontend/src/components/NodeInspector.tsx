import { useState } from "react";
import { BookOpen, ExternalLink, Target, X } from "lucide-react";
import type { ConceptNode, MasteryStatus } from "../types/graph";

interface NodeInspectorProps {
  node: ConceptNode;
  nodeMap: Record<string, ConceptNode>;
  mastery: Record<string, MasteryStatus>;
  onClose: () => void;
  onSelectNode: (nodeId: string) => void;
  onOpenConceptPage: (nodeId: string) => void;
  onSetTarget: (nodeId: string) => void;
  onUpdateMastery: (
    conceptId: string,
    status: MasteryStatus,
    cascadePrerequisites?: boolean
  ) => void;
}

export function NodeInspector({
  node,
  nodeMap,
  mastery,
  onClose,
  onSelectNode,
  onOpenConceptPage,
  onSetTarget,
  onUpdateMastery,
}: NodeInspectorProps) {
  const [cascadePrereqs, setCascadePrereqs] = useState(true);
  const currentStatus: MasteryStatus = mastery[node.id] || "unknown";

  return (
    <aside className="absolute right-0 top-0 bottom-0 z-20 flex h-full w-80 xl:static xl:w-96 shrink-0 flex-col border-l border-neutral-300 bg-white shadow-xl xl:shadow-none">
      {/* Header */}
      <div className="border-b border-neutral-300 bg-[#f8f9fa] p-4">
        <div className="flex items-start justify-between gap-2">
          <div className="min-w-0">
            <div className="text-[11px] text-neutral-500">
              {node.domain} / {node.subdomain}
            </div>
            <h2 className="mt-0.5 font-wiki-serif text-lg font-bold text-neutral-900 leading-snug">
              {node.title}
            </h2>
          </div>
          <button
            onClick={onClose}
            className="rounded p-1 text-neutral-500 hover:bg-neutral-200 hover:text-neutral-900"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="mt-1.5 text-xs text-neutral-600">
          Difficulty Lv.{node.difficulty}/5 · ~{node.estimated_hours}h · Depth {node.depth}
        </div>

        <div className="mt-3 grid grid-cols-1 gap-1.5">
          <button
            onClick={() => onOpenConceptPage(node.id)}
            className="flex w-full items-center justify-center gap-1.5 rounded border border-neutral-900 bg-neutral-900 px-3 py-2 text-xs font-medium text-white hover:bg-neutral-700"
          >
            <BookOpen className="h-3.5 w-3.5" />
            Open Full Concept Page & Lesson
          </button>
          <button
            onClick={() => onSetTarget(node.id)}
            className="flex w-full items-center justify-center gap-1.5 rounded border border-[#0645ad] bg-white px-3 py-2 text-xs font-medium text-[#0645ad] hover:bg-blue-50/60"
          >
            <Target className="h-3.5 w-3.5" />
            Trace Learning Path Here
          </button>
        </div>
      </div>

      {/* Body */}
      <div className="flex-1 overflow-y-auto p-4 space-y-5">
        {/* Mastery */}
        <section>
          <div className="text-[11px] font-bold uppercase tracking-wider text-neutral-500">
            Knowledge State
          </div>
          <div className="mt-2 grid grid-cols-3 gap-1.5">
            {(["known", "familiar", "unknown"] as MasteryStatus[]).map((st) => {
              const active = currentStatus === st;
              const style =
                st === "known"
                  ? active
                    ? "border-emerald-700 bg-emerald-700 text-white"
                    : "border-neutral-300 bg-white text-neutral-700 hover:border-emerald-700"
                  : st === "familiar"
                  ? active
                    ? "border-amber-600 bg-amber-600 text-white"
                    : "border-neutral-300 bg-white text-neutral-700 hover:border-amber-600"
                  : active
                  ? "border-neutral-900 bg-neutral-200 text-neutral-900 font-semibold"
                  : "border-neutral-300 bg-white text-neutral-700 hover:border-neutral-600";

              return (
                <button
                  key={st}
                  onClick={() =>
                    onUpdateMastery(
                      node.id,
                      st,
                      st === "known" ? cascadePrereqs : false
                    )
                  }
                  className={`rounded border py-1.5 text-xs capitalize transition ${style}`}
                >
                  {st}
                </button>
              );
            })}
          </div>
          <label className="mt-2 flex items-center gap-2 text-xs text-neutral-600 cursor-pointer select-none">
            <input
              type="checkbox"
              checked={cascadePrereqs}
              onChange={(e) => setCascadePrereqs(e.target.checked)}
              className="rounded border-neutral-400 text-neutral-900"
            />
            Infer prerequisites as Known
          </label>
        </section>

        {/* Overview */}
        <section>
          <div className="text-[11px] font-bold uppercase tracking-wider text-neutral-500">
            Overview
          </div>
          <p className="mt-1 text-sm leading-relaxed text-neutral-800">
            {node.summary}
          </p>
        </section>

        {/* Prerequisites */}
        <section>
          <div className="text-[11px] font-bold uppercase tracking-wider text-neutral-500">
            Dependencies ({node.prerequisite_ids.length})
          </div>
          {node.prerequisite_ids.length === 0 ? (
            <p className="mt-1 text-xs text-neutral-500">
              Foundational root concept.
            </p>
          ) : (
            <ul className="mt-1.5 space-y-1">
              {node.prerequisite_ids.map((pid) => {
                const p = nodeMap[pid];
                if (!p) return null;
                const st = mastery[pid] || "unknown";
                return (
                  <li key={pid} className="flex items-center justify-between text-xs">
                    <button
                      onClick={() => onSelectNode(pid)}
                      className="truncate text-left text-[#0645ad] hover:underline"
                    >
                      {p.title}
                    </button>
                    <span
                      className={`ml-2 shrink-0 capitalize text-[11px] ${
                        st === "known"
                          ? "text-emerald-700 font-medium"
                          : st === "familiar"
                          ? "text-amber-700 font-medium"
                          : "text-neutral-500"
                      }`}
                    >
                      {st}
                    </span>
                  </li>
                );
              })}
            </ul>
          )}
        </section>

        {/* Unlocks */}
        {node.unlock_ids.length > 0 && (
          <section>
            <div className="text-[11px] font-bold uppercase tracking-wider text-neutral-500">
              Unlocks ({node.unlock_ids.length})
            </div>
            <ul className="mt-1.5 space-y-1">
              {node.unlock_ids.map((uid) => {
                const u = nodeMap[uid];
                if (!u) return null;
                return (
                  <li key={uid} className="text-xs">
                    <button
                      onClick={() => onSelectNode(uid)}
                      className="truncate text-left text-[#0645ad] hover:underline"
                    >
                      {u.title}
                    </button>
                  </li>
                );
              })}
            </ul>
          </section>
        )}

        {/* References */}
        {node.resources.length > 0 && (
          <section>
            <div className="text-[11px] font-bold uppercase tracking-wider text-neutral-500">
              References
            </div>
            <ul className="mt-1.5 space-y-1.5">
              {node.resources.map((res, idx) => (
                <li key={idx}>
                  <a
                    href={res.url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 text-xs text-[#0645ad] hover:underline"
                  >
                    <span>{res.title}</span>
                    <ExternalLink className="h-3 w-3 shrink-0" />
                  </a>
                </li>
              ))}
            </ul>
          </section>
        )}
      </div>
    </aside>
  );
}
