import { useEffect, useMemo, useRef, useState } from "react";
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Clock,
  ExternalLink,
  Loader2,
  Network,
  PanelLeftClose,
  PanelLeftOpen,
  Route,
  Sparkles,
  Target,
} from "lucide-react";
import { api } from "../api/client";
import { RichMathMarkdown } from "./RichMathMarkdown";
import type { ConceptNode, LearningPath, MasteryStatus } from "../types/graph";

interface ConceptPageProps {
  nodeId: string;
  goalId: string;
  goalPath: LearningPath | null;
  allNodes: ConceptNode[];
  mastery: Record<string, MasteryStatus>;
  onBackHome: () => void;
  onNavigateConcept: (nodeId: string, keepGoal?: boolean) => void;
  onSetGoal: (nodeId: string) => void;
  onOpenPathStudio: (targetId: string) => void;
  onOpenInGraph: (targetId: string) => void;
  onUpdateMastery: (
    conceptId: string,
    status: MasteryStatus,
    cascadePrerequisites?: boolean
  ) => Promise<void>;
}

export function ConceptPage({
  nodeId,
  goalId,
  goalPath,
  allNodes,
  mastery,
  onBackHome,
  onNavigateConcept,
  onSetGoal,
  onOpenPathStudio,
  onOpenInGraph,
  onUpdateMastery,
}: ConceptPageProps) {
  const [node, setNode] = useState<ConceptNode | null>(null);
  const [loading, setLoading] = useState(true);
  const [enriching, setEnriching] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [cascadePrereqs, setCascadePrereqs] = useState(true);
  const [showPathRail, setShowPathRail] = useState(true);
  const scrollRef = useRef<HTMLDivElement>(null);

  const nodeTitleMap = useMemo(() => {
    const m = new Map<string, ConceptNode>();
    allNodes.forEach((n) => m.set(n.id, n));
    return m;
  }, [allNodes]);

  const handleEnrich = async () => {
    if (!node || enriching) return;
    setEnriching(true);
    try {
      const savedProv = localStorage.getItem("learngraph_ai_provider") || undefined;
      const savedKey = localStorage.getItem("learngraph_ai_key") || undefined;
      const updated = await api.enrichNode(node.id, {
        provider: savedProv,
        api_key: savedKey,
      });
      setNode(updated);
    } finally {
      setEnriching(false);
    }
  };

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: 0, behavior: "instant" });
  }, [nodeId]);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    api
      .getNode(nodeId)
      .then((data) => {
        if (!cancelled) setNode(data);
      })
      .catch((e) => {
        if (!cancelled) {
          setError(e instanceof Error ? e.message : "Failed to load concept");
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [nodeId]);

  const pathSteps = goalPath?.steps ?? [];
  const currentStepIdx = pathSteps.findIndex((s) => s.node.id === nodeId);
  const prevStep = currentStepIdx > 0 ? pathSteps[currentStepIdx - 1] : null;
  const nextStep =
    currentStepIdx >= 0 && currentStepIdx < pathSteps.length - 1
      ? pathSteps[currentStepIdx + 1]
      : currentStepIdx === -1 && pathSteps.length > 0
      ? pathSteps[0]
      : null;

  const goalNode = nodeTitleMap.get(goalId);

  if (loading) {
    return (
      <div className="flex flex-1 flex-col items-center justify-center bg-white text-neutral-600">
        <Loader2 className="h-6 w-6 animate-spin text-neutral-700" />
        <p className="mt-2 text-xs">Loading monograph article...</p>
      </div>
    );
  }

  if (error || !node) {
    return (
      <div className="flex flex-1 flex-col items-center justify-center bg-white p-6 text-center">
        <p className="text-sm text-red-700">{error || "Concept not found."}</p>
        <button
          onClick={onBackHome}
          className="mt-4 inline-flex items-center gap-1.5 rounded border border-neutral-900 bg-neutral-900 px-3.5 py-1.5 text-xs font-medium text-white hover:bg-neutral-700"
        >
          <ArrowLeft className="h-3.5 w-3.5" /> Back to Explore
        </button>
      </div>
    );
  }

  const currentStatus: MasteryStatus = mastery[node.id] || "unknown";
  const prereqs = node.prerequisites_detail ?? [];
  const unlocks = node.unlocks_detail ?? [];
  const wordCount = (node.learning_material || "")
    .trim()
    .split(/\s+/)
    .filter(Boolean).length;

  const wikiRefs = node.resources.filter((r) => r.kind === "wiki");
  const paperRefs = node.resources.filter((r) => r.kind === "paper");
  const externalRefs = node.resources.filter(
    (r) => r.kind !== "wiki" && r.kind !== "paper"
  );

  const handleCompleteAndNext = async () => {
    await onUpdateMastery(node.id, "known", cascadePrereqs);
    if (nextStep && nextStep.node.id !== node.id) {
      onNavigateConcept(nextStep.node.id, true);
    }
  };

  return (
    <div className="flex flex-1 overflow-hidden bg-white">
      {/* Left Rail: Pinned Personalized Educational Path */}
      {showPathRail && (
        <aside className="hidden lg:flex w-72 xl:w-80 shrink-0 flex-col border-r border-neutral-200 bg-[#f8f9fa]">
          <div className="border-b border-neutral-200 bg-white px-4 py-3">
            <div className="flex items-center justify-between gap-2">
              <div className="inline-flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-neutral-600">
                <Route className="h-3.5 w-3.5 text-[#0645ad]" />
                Educational Path
              </div>
              <button
                onClick={() => setShowPathRail(false)}
                title="Collapse study path sidebar"
                className="rounded p-1 text-neutral-500 hover:bg-neutral-100 hover:text-neutral-900"
              >
                <PanelLeftClose className="h-3.5 w-3.5" />
              </button>
            </div>

            <div className="mt-1.5 font-wiki-serif text-sm font-bold leading-snug text-neutral-950">
              {goalNode?.title || node.title}
            </div>

            {goalId !== node.id && (
              <div className="mt-1 flex items-center justify-between text-[11px]">
                <span className="text-neutral-500">Studying prerequisite step</span>
                <button
                  onClick={() => onSetGoal(node.id)}
                  className="font-medium text-[#0645ad] hover:underline"
                >
                  Set this as goal
                </button>
              </div>
            )}

            {goalPath && (
              <div className="mt-2.5">
                <div className="flex items-center justify-between text-[11px] text-neutral-700">
                  <span>
                    <strong className="text-emerald-800">
                      {goalPath.already_known_ids.length}
                    </strong>{" "}
                    / {goalPath.total_nodes_in_cone} known
                  </span>
                  <span className="inline-flex items-center gap-1 text-neutral-500">
                    <Clock className="h-3 w-3" /> ~{goalPath.estimated_hours_remaining}h
                  </span>
                </div>
                <div className="mt-1 h-1.5 w-full overflow-hidden rounded-full bg-neutral-200">
                  <div
                    className="h-full bg-emerald-700 transition-all duration-300"
                    style={{
                      width: `${Math.min(100, goalPath.completion_percent)}%`,
                    }}
                  />
                </div>
              </div>
            )}

            <div className="mt-2.5 flex gap-1.5">
              <button
                onClick={() => onOpenPathStudio(goalId)}
                className="flex flex-1 items-center justify-center gap-1 rounded border border-neutral-300 bg-[#f8f9fa] py-1 text-[11px] font-medium text-neutral-800 hover:border-neutral-800 hover:bg-white"
              >
                <BookOpen className="h-3 w-3" /> Curriculum
              </button>
              <button
                onClick={() => onOpenInGraph(goalId)}
                className="flex flex-1 items-center justify-center gap-1 rounded border border-neutral-300 bg-[#f8f9fa] py-1 text-[11px] font-medium text-neutral-800 hover:border-neutral-800 hover:bg-white"
              >
                <Network className="h-3 w-3" /> Path DAG
              </button>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto divide-y divide-neutral-200/80">
            {!goalPath ? (
              <div className="p-4 text-xs text-neutral-500">
                Computing prerequisite path...
              </div>
            ) : goalPath.steps.length === 0 ? (
              <div className="p-5 text-center">
                <CheckCircle2 className="mx-auto h-6 w-6 text-emerald-700" />
                <div className="mt-1.5 font-wiki-serif text-sm font-bold text-neutral-900">
                  Path Complete
                </div>
                <p className="mt-1 text-xs text-neutral-600">
                  You have marked every topic on this path Known.
                </p>
              </div>
            ) : (
              goalPath.steps.map((step) => {
                const isCurrent = step.node.id === node.id;
                return (
                  <button
                    key={step.node.id}
                    onClick={() => onNavigateConcept(step.node.id, true)}
                    className={`flex w-full items-start gap-2.5 px-3.5 py-2.5 text-left transition ${
                      isCurrent
                        ? "bg-white border-l-[3px] border-l-neutral-950"
                        : "hover:bg-white/75"
                    }`}
                  >
                    <span
                      className={`mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-[2px] text-[10px] font-bold ${
                        isCurrent
                          ? "bg-neutral-950 text-white"
                          : step.is_frontier_entry
                          ? "bg-[#0645ad] text-white"
                          : step.is_target
                          ? "border border-neutral-900 bg-white text-neutral-900"
                          : "border border-neutral-300 bg-white text-neutral-600"
                      }`}
                    >
                      {step.order}
                    </span>
                    <div className="min-w-0 flex-1">
                      <div
                        className={`font-wiki-serif text-xs leading-snug ${
                          isCurrent
                            ? "font-bold text-neutral-950"
                            : "font-medium text-neutral-800"
                        }`}
                      >
                        {step.node.title}
                      </div>
                      <div className="mt-0.5 flex items-center gap-1.5 text-[10px] text-neutral-500">
                        <span>Lv.{step.node.difficulty}</span>
                        <span>·</span>
                        <span>{step.effective_hours}h</span>
                        {step.is_frontier_entry && !isCurrent && (
                          <span className="font-semibold text-[#0645ad]">
                            · Start here
                          </span>
                        )}
                        {step.is_target && (
                          <span className="font-semibold text-neutral-900">
                            · Goal
                          </span>
                        )}
                      </div>
                    </div>
                  </button>
                );
              })
            )}
          </div>
        </aside>
      )}

      {/* Main Scrollable Reading Area */}
      <div ref={scrollRef} className="flex-1 overflow-y-auto bg-white">
        <article className="mx-auto max-w-5xl px-6 py-6 sm:px-10 pb-24">
          {/* Top Breadcrumb & Controls */}
          <div className="mb-4 flex flex-wrap items-center justify-between gap-2 text-xs">
            <div className="flex items-center gap-2">
              {!showPathRail && (
                <button
                  onClick={() => setShowPathRail(true)}
                  className="hidden lg:inline-flex items-center gap-1 rounded border border-neutral-300 bg-[#f8f9fa] px-2 py-1 text-[11px] font-medium text-neutral-800 hover:bg-neutral-100"
                >
                  <PanelLeftOpen className="h-3.5 w-3.5" /> Show Study Path
                </button>
              )}
              <button
                onClick={onBackHome}
                className="text-[#0645ad] hover:underline"
              >
                Explore
              </button>
              <span className="text-neutral-400">›</span>
              <span className="text-neutral-600">{node.domain}</span>
              <span className="text-neutral-400">›</span>
              <span className="text-neutral-600">{node.subdomain}</span>
            </div>

            <div className="flex items-center gap-2">
              {currentStepIdx >= 0 && goalPath && (
                <span className="rounded border border-neutral-300 bg-[#f8f9fa] px-2 py-0.5 text-[11px] font-semibold text-neutral-800">
                  Step {currentStepIdx + 1} of {goalPath.steps.length} remaining
                </span>
              )}
              <button
                onClick={() => onOpenInGraph(node.id)}
                className="inline-flex items-center gap-1 text-[#0645ad] hover:underline"
              >
                <Network className="h-3.5 w-3.5" /> Inspect in DAG
              </button>
            </div>
          </div>

          {/* Academic Monograph Header */}
          <header className="border-b border-[#a2a9b1] pb-3">
            <div className="flex flex-wrap items-center gap-2 text-[11px] font-medium text-neutral-600">
              <span className="rounded bg-neutral-100 px-2 py-0.5 font-semibold text-neutral-800">
                Level {node.difficulty} / 5
              </span>
              <span>~{node.estimated_hours}h study time</span>
              <span>·</span>
              <span>{wordCount} words</span>
              <span>·</span>
              <span>{node.resources.length} references</span>
              {node.is_frontier && (
                <span className="rounded border border-neutral-900 bg-neutral-900 px-1.5 py-0 text-[10px] font-semibold uppercase tracking-wider text-white">
                  Frontier Research
                </span>
              )}
            </div>
            <h1 className="mt-2 font-wiki-serif text-3xl font-normal tracking-tight text-neutral-950 sm:text-[34px]">
              {node.title}
            </h1>
          </header>

          {node.satisfaction_status === "unsatisfied" && (
            <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border border-amber-600 bg-amber-50 px-4 py-2.5 text-xs text-amber-950">
              <span>
                <strong>Unsatisfied Node:</strong> Recently imported concept whose immediate 1-step prerequisites have not yet been resolved.
              </span>
              <button
                onClick={async () => {
                  const savedProv = localStorage.getItem("learngraph_ai_provider") || undefined;
                  const savedKey = localStorage.getItem("learngraph_ai_key") || undefined;
                  await api.resolveUnsatisfied({
                    batch_size: 1,
                    node_ids: [node.id],
                    provider: savedKey ? savedProv : undefined,
                    api_key: savedKey || undefined,
                  });
                  const refreshed = await api.getNode(node.id);
                  setNode(refreshed);
                }}
                className="rounded border border-amber-800 bg-white px-2.5 py-1 text-[11px] font-semibold text-amber-950 hover:bg-amber-100"
              >
                Resolve Dependencies Now
              </button>
            </div>
          )}

          {/* 2-Column Article Body + Right Infobox */}
          <div className="mt-6 flex flex-col-reverse gap-8 xl:flex-row xl:items-start">
            {/* Center Reading Column */}
            <div className="min-w-0 flex-1 space-y-8">
              {/* 1. Overview Lead */}
              <section id="section-overview">
                <div className="text-[16px] leading-[1.78] text-[#202122]">
                  <RichMathMarkdown
                    content={`**${node.title}** — ${node.summary}`}
                    currentNodeId={node.id}
                    allNodes={allNodes}
                    mastery={mastery}
                    onNavigateConcept={(id) => onNavigateConcept(id, true)}
                  />
                </div>
              </section>

              {/* Compact Visual Prerequisite Strip (1-Step Local Context) */}
              <section
                id="section-dependencies"
                className="rounded-[4px] border border-neutral-300 bg-[#f8f9fa] p-4"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h2 className="font-wiki-serif text-base font-bold text-neutral-950">
                    Local Prerequisite Map
                  </h2>
                  <button
                    onClick={() => onOpenPathStudio(node.id)}
                    className="inline-flex items-center gap-1 text-xs font-medium text-[#0645ad] hover:underline"
                  >
                    <Route className="h-3.5 w-3.5" /> Full study curriculum to here →
                  </button>
                </div>

                <div className="mt-3 grid grid-cols-1 gap-3 md:grid-cols-3 md:items-center">
                  {/* Direct Prerequisites */}
                  <div className="space-y-1.5">
                    <div className="text-[10px] font-bold uppercase tracking-wider text-neutral-500">
                      Direct Prerequisites ({prereqs.length})
                    </div>
                    {prereqs.length === 0 ? (
                      <div className="rounded border border-dashed border-neutral-300 bg-white px-2.5 py-2 text-xs text-neutral-500">
                        Foundational root concept
                      </div>
                    ) : (
                      prereqs.map((dep) => {
                        const st = mastery[dep.node_id] || "unknown";
                        return (
                          <button
                            key={dep.node_id}
                            onClick={() => onNavigateConcept(dep.node_id, true)}
                            title={dep.rationale || undefined}
                            className="flex w-full items-start justify-between gap-2 rounded border border-neutral-300 bg-white px-2.5 py-1.5 text-left text-xs transition hover:border-neutral-900"
                          >
                            <div className="min-w-0">
                              <div className="font-medium text-[#0645ad] hover:underline">
                                {dep.title}
                              </div>
                              {dep.rationale && (
                                <div className="mt-0.5 line-clamp-1 text-[10px] text-neutral-500">
                                  {dep.rationale}
                                </div>
                              )}
                            </div>
                            <span
                              className={`mt-1 h-2 w-2 shrink-0 rounded-full ${
                                st === "known"
                                  ? "bg-emerald-600"
                                  : st === "familiar"
                                  ? "bg-amber-500"
                                  : "bg-neutral-300"
                              }`}
                              title={`Status: ${st}`}
                            />
                          </button>
                        );
                      })
                    )}
                  </div>

                  {/* Current Concept Center */}
                  <div className="flex flex-col items-center justify-center py-2">
                    <div className="w-full rounded border-2 border-neutral-950 bg-white px-3 py-2.5 text-center shadow-2xs">
                      <div className="text-[10px] font-bold uppercase tracking-wider text-neutral-500">
                        You Are Here
                      </div>
                      <div className="mt-0.5 font-wiki-serif text-sm font-bold text-neutral-950">
                        {node.title}
                      </div>
                      <div className="mt-1 text-[11px] capitalize text-neutral-600">
                        Lv.{node.difficulty} · {currentStatus}
                      </div>
                    </div>
                  </div>

                  {/* Direct Unlocks */}
                  <div className="space-y-1.5">
                    <div className="text-[10px] font-bold uppercase tracking-wider text-neutral-500">
                      Unlocks Next ({unlocks.length})
                    </div>
                    {unlocks.length === 0 ? (
                      <div className="rounded border border-dashed border-neutral-300 bg-white px-2.5 py-2 text-xs text-neutral-500">
                        Frontier leaf concept
                      </div>
                    ) : (
                      unlocks.slice(0, 6).map((dep) => {
                        const st = mastery[dep.node_id] || "unknown";
                        return (
                          <button
                            key={dep.node_id}
                            onClick={() => onNavigateConcept(dep.node_id, false)}
                            title={dep.rationale || undefined}
                            className="flex w-full items-start justify-between gap-2 rounded border border-neutral-300 bg-white px-2.5 py-1.5 text-left text-xs transition hover:border-neutral-900"
                          >
                            <div className="min-w-0">
                              <div className="font-medium text-[#0645ad] hover:underline">
                                {dep.title}
                              </div>
                              {dep.rationale && (
                                <div className="mt-0.5 line-clamp-1 text-[10px] text-neutral-500">
                                  {dep.rationale}
                                </div>
                              )}
                            </div>
                            <span
                              className={`mt-1 h-2 w-2 shrink-0 rounded-full ${
                                st === "known"
                                  ? "bg-emerald-600"
                                  : st === "familiar"
                                  ? "bg-amber-500"
                                  : "bg-neutral-300"
                              }`}
                            />
                          </button>
                        );
                      })
                    )}
                    {unlocks.length > 6 && (
                      <div className="text-[11px] text-neutral-500">
                        + {unlocks.length - 6} more unlocked topics
                      </div>
                    )}
                  </div>
                </div>
              </section>

              {/* 2. Deep Learning Material */}
              <section id="section-learning-material">
                <div className="flex flex-wrap items-end justify-between gap-2 border-b border-[#a2a9b1] pb-1.5">
                  <h2 className="font-wiki-serif text-2xl font-normal text-neutral-950">
                    Lesson &amp; Mathematical Mechanics
                  </h2>
                  <button
                    onClick={() => void handleEnrich()}
                    disabled={enriching}
                    className="inline-flex items-center gap-1 rounded border border-neutral-300 bg-[#f8f9fa] px-2.5 py-1 text-[11px] font-medium text-neutral-800 hover:border-neutral-800 hover:bg-white disabled:opacity-60"
                  >
                    {enriching ? (
                      <Loader2 className="h-3 w-3 animate-spin" />
                    ) : (
                      <Sparkles className="h-3 w-3" />
                    )}
                    {enriching ? "Expanding..." : "Expand Lesson with AI"}
                  </button>
                </div>

                <p className="mt-2.5 text-xs italic text-neutral-600">
                  {prereqs.length > 0 ? (
                    <>
                      Assumed background:{" "}
                      {prereqs.map((p, idx) => (
                        <span key={p.node_id}>
                          {idx > 0 && ", "}
                          <button
                            onClick={() => onNavigateConcept(p.node_id, true)}
                            className="not-italic text-[#0645ad] hover:underline"
                          >
                            {p.title}
                          </button>
                        </span>
                      ))}
                      .
                    </>
                  ) : (
                    "Self-contained foundational monograph."
                  )}
                </p>

                <div className="mt-5 text-[15.5px] leading-[1.78]">
                  <RichMathMarkdown
                    content={node.learning_material || ""}
                    currentNodeId={node.id}
                    allNodes={allNodes}
                    mastery={mastery}
                    onNavigateConcept={(id) => onNavigateConcept(id, true)}
                  />
                </div>

                {node.diagnostic_question && (
                  <div className="mt-8 rounded-[4px] border border-[#a2a9b1] bg-[#f8f9fa] p-4">
                    <div className="text-xs font-bold uppercase tracking-wider text-neutral-700">
                      Self-Check Exercise
                    </div>
                    <p className="mt-1.5 text-sm leading-relaxed text-neutral-900">
                      {node.diagnostic_question}
                    </p>
                    <div className="mt-3 flex flex-wrap items-center gap-2">
                      <button
                        onClick={() =>
                          void onUpdateMastery(node.id, "known", cascadePrereqs)
                        }
                        className="rounded border border-emerald-800 bg-emerald-700 px-3 py-1 text-xs font-medium text-white hover:bg-emerald-800"
                      >
                        I Can Answer This (Mark Known)
                      </button>
                      <button
                        onClick={() =>
                          void onUpdateMastery(node.id, "familiar", false)
                        }
                        className="rounded border border-amber-700 bg-white px-3 py-1 text-xs font-medium text-amber-800 hover:bg-amber-50"
                      >
                        Partially Clear (Mark Familiar)
                      </button>
                    </div>
                  </div>
                )}
              </section>

              {/* 3. References & Primary Citations */}
              <section id="section-references">
                <h2 className="border-b border-[#a2a9b1] pb-1.5 font-wiki-serif text-2xl font-normal text-neutral-950">
                  References &amp; Further Reading
                </h2>

                <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-3">
                  <div className="rounded-[3px] border border-neutral-300 bg-[#f8f9fa] p-3.5">
                    <div className="text-xs font-bold uppercase tracking-wider text-neutral-700">
                      Primary Papers ({paperRefs.length})
                    </div>
                    <ul className="mt-2 space-y-2 text-xs">
                      {paperRefs.length === 0 ? (
                        <li className="text-neutral-500">
                          Classical topic (see textbooks &amp; wikis).
                        </li>
                      ) : (
                        paperRefs.map((r, i) => (
                          <li key={i}>
                            <a
                              href={r.url}
                              target="_blank"
                              rel="noreferrer"
                              className="inline-flex items-start gap-1 text-[#0645ad] hover:underline"
                            >
                              <span>{r.title}</span>
                              <ExternalLink className="mt-0.5 h-3 w-3 shrink-0" />
                            </a>
                          </li>
                        ))
                      )}
                    </ul>
                  </div>

                  <div className="rounded-[3px] border border-neutral-300 bg-[#f8f9fa] p-3.5">
                    <div className="text-xs font-bold uppercase tracking-wider text-neutral-700">
                      Encyclopedia &amp; Wikis ({wikiRefs.length})
                    </div>
                    <ul className="mt-2 space-y-2 text-xs">
                      {wikiRefs.length === 0 ? (
                        <li className="text-neutral-500">None listed.</li>
                      ) : (
                        wikiRefs.map((r, i) => (
                          <li key={i}>
                            <a
                              href={r.url}
                              target="_blank"
                              rel="noreferrer"
                              className="inline-flex items-start gap-1 text-[#0645ad] hover:underline"
                            >
                              <span>{r.title}</span>
                              <ExternalLink className="mt-0.5 h-3 w-3 shrink-0" />
                            </a>
                          </li>
                        ))
                      )}
                    </ul>
                  </div>

                  <div className="rounded-[3px] border border-neutral-300 bg-[#f8f9fa] p-3.5">
                    <div className="text-xs font-bold uppercase tracking-wider text-neutral-700">
                      Textbooks &amp; Resources ({externalRefs.length})
                    </div>
                    <ul className="mt-2 space-y-2 text-xs">
                      {externalRefs.length === 0 ? (
                        <li className="text-neutral-500">None listed.</li>
                      ) : (
                        externalRefs.map((r, i) => (
                          <li key={i}>
                            <a
                              href={r.url}
                              target="_blank"
                              rel="noreferrer"
                              className="inline-flex items-start gap-1 text-[#0645ad] hover:underline"
                            >
                              <span>{r.title}</span>
                              <ExternalLink className="mt-0.5 h-3 w-3 shrink-0" />
                            </a>
                          </li>
                        ))
                      )}
                    </ul>
                  </div>
                </div>
              </section>

              {/* Guided Study Progression Bar */}
              <section className="flex flex-wrap items-center justify-between gap-3 rounded-[4px] border-2 border-neutral-900 bg-[#f8f9fa] p-4">
                <div>
                  {prevStep ? (
                    <button
                      onClick={() => onNavigateConcept(prevStep.node.id, true)}
                      className="inline-flex items-center gap-1.5 rounded border border-neutral-300 bg-white px-3 py-1.5 text-xs font-medium text-neutral-800 hover:border-neutral-900"
                    >
                      <ChevronLeft className="h-3.5 w-3.5" />
                      Prev: {prevStep.node.title}
                    </button>
                  ) : (
                    <span className="text-xs text-neutral-600">
                      {prereqs.length > 0
                        ? "Need a refresher? Click any direct prerequisite above."
                        : "Foundational starting lesson."}
                    </span>
                  )}
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  {nextStep && nextStep.node.id !== node.id ? (
                    <button
                      onClick={() => void handleCompleteAndNext()}
                      className="inline-flex items-center gap-1.5 rounded border border-neutral-950 bg-neutral-950 px-4 py-2 text-xs font-semibold text-white hover:bg-neutral-800"
                    >
                      Mark Known &amp; Continue: {nextStep.node.title}
                      <ChevronRight className="h-3.5 w-3.5" />
                    </button>
                  ) : unlocks.length > 0 ? (
                    <button
                      onClick={async () => {
                        await onUpdateMastery(node.id, "known", cascadePrereqs);
                        onNavigateConcept(unlocks[0].node_id, false);
                      }}
                      className="inline-flex items-center gap-1.5 rounded border border-emerald-800 bg-emerald-700 px-4 py-2 text-xs font-semibold text-white hover:bg-emerald-800"
                    >
                      Mark Known &amp; Advance to {unlocks[0].title}
                      <ArrowRight className="h-3.5 w-3.5" />
                    </button>
                  ) : (
                    <button
                      onClick={() => void onUpdateMastery(node.id, "known", cascadePrereqs)}
                      className="inline-flex items-center gap-1.5 rounded border border-emerald-800 bg-emerald-700 px-4 py-2 text-xs font-semibold text-white hover:bg-emerald-800"
                    >
                      <CheckCircle2 className="h-3.5 w-3.5" />
                      Complete Frontier Goal (Mark Known)
                    </button>
                  )}
                </div>
              </section>
            </div>

            {/* Right Academic Infobox & Controls */}
            <aside className="w-full xl:w-64 shrink-0 space-y-4 text-xs">
              <div className="border border-[#a2a9b1] bg-[#f8f9fa]">
                <div className="border-b border-[#a2a9b1] bg-[#eaecf0] px-3 py-2 text-center font-wiki-serif text-sm font-bold text-neutral-900">
                  {node.title}
                </div>

                {/* Mastery Controls */}
                <div className="p-3 space-y-2.5 bg-white border-b border-[#a2a9b1]">
                  <div className="text-[10px] font-bold uppercase tracking-wider text-neutral-600">
                    Your Mastery
                  </div>
                  <div className="grid grid-cols-3 gap-1">
                    {(["known", "familiar", "unknown"] as MasteryStatus[]).map(
                      (st) => {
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
                              void onUpdateMastery(
                                node.id,
                                st,
                                st === "known" ? cascadePrereqs : false
                              )
                            }
                            className={`rounded-[3px] border py-1 text-[11px] capitalize transition ${style}`}
                          >
                            {st}
                          </button>
                        );
                      }
                    )}
                  </div>

                  <label className="flex items-center gap-1.5 text-[11px] text-neutral-600 cursor-pointer select-none">
                    <input
                      type="checkbox"
                      checked={cascadePrereqs}
                      onChange={(e) => setCascadePrereqs(e.target.checked)}
                      className="rounded border-neutral-400"
                    />
                    Infer prerequisites as Known
                  </label>

                  <button
                    onClick={() => onOpenPathStudio(node.id)}
                    className="flex w-full items-center justify-center gap-1.5 rounded border border-neutral-900 bg-neutral-900 py-1.5 text-xs font-medium text-white hover:bg-neutral-700"
                  >
                    <Target className="h-3.5 w-3.5" />
                    Open Path Studio Here
                  </button>
                </div>

                {/* Metadata Table */}
                <table className="w-full border-collapse">
                  <tbody className="divide-y divide-neutral-200">
                    <tr>
                      <th className="w-24 px-3 py-1.5 text-left font-semibold text-neutral-700">
                        Domain
                      </th>
                      <td className="px-3 py-1.5 text-neutral-900">{node.domain}</td>
                    </tr>
                    <tr>
                      <th className="px-3 py-1.5 text-left font-semibold text-neutral-700">
                        Subfield
                      </th>
                      <td className="px-3 py-1.5 text-neutral-900">{node.subdomain}</td>
                    </tr>
                    <tr>
                      <th className="px-3 py-1.5 text-left font-semibold text-neutral-700">
                        Depth
                      </th>
                      <td className="px-3 py-1.5 text-neutral-900">
                        Lv.{node.difficulty}/5 (DAG depth {node.depth})
                      </td>
                    </tr>
                    <tr>
                      <th className="px-3 py-1.5 text-left font-semibold text-neutral-700">
                        Citations
                      </th>
                      <td className="px-3 py-1.5 text-neutral-900">
                        {node.resources.length} sources
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>

              {/* Compact On-Page TOC */}
              <nav
                aria-label="Contents"
                className="border border-neutral-300 bg-[#f8f9fa] px-3.5 py-3"
              >
                <div className="text-[10px] font-bold uppercase tracking-wider text-neutral-600">
                  On This Page
                </div>
                <ol className="mt-2 space-y-1 text-[#0645ad]">
                  <li>
                    <a href="#section-overview" className="hover:underline">
                      1. Overview
                    </a>
                  </li>
                  <li>
                    <a href="#section-dependencies" className="hover:underline">
                      2. Prerequisite Map ({prereqs.length} in / {unlocks.length} out)
                    </a>
                  </li>
                  <li>
                    <a href="#section-learning-material" className="hover:underline">
                      3. Lesson &amp; Mechanics
                    </a>
                  </li>
                  <li>
                    <a href="#section-references" className="hover:underline">
                      4. References ({node.resources.length})
                    </a>
                  </li>
                </ol>
              </nav>
            </aside>
          </div>
        </article>
      </div>
    </div>
  );
}
