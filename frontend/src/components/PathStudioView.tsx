import { useMemo, useState } from "react";
import {
  ArrowRight,
  BookOpen,
  CheckCircle2,
  Clock,
  Network,
  Play,
  Route,
  Search,
  Target,
} from "lucide-react";
import { KnowledgeGraph } from "./KnowledgeGraph";
import { FormattedNotation } from "../lib/formatNotation";
import type {
  ConceptEdge,
  ConceptNode,
  LearningPath,
  MasteryStatus,
} from "../types/graph";

interface PathStudioViewProps {
  nodes: ConceptNode[];
  edges: ConceptEdge[];
  domains: string[];
  targetId: string | null;
  learningPath: LearningPath | null;
  mastery: Record<string, MasteryStatus>;
  frontierIds: string[];
  onSelectTarget: (targetId: string) => void;
  onStartGuidedStudy: (firstStepId: string, goalId: string) => void;
  onOpenArticle: (nodeId: string, goalId?: string) => void;
  onUpdateMastery: (
    conceptId: string,
    status: MasteryStatus,
    cascadePrerequisites?: boolean
  ) => Promise<void>;
  onOpenFullGraph: () => void;
}

export function PathStudioView({
  nodes,
  edges,
  domains,
  targetId,
  learningPath,
  mastery,
  frontierIds,
  onSelectTarget,
  onStartGuidedStudy,
  onOpenArticle,
  onUpdateMastery,
  onOpenFullGraph,
}: PathStudioViewProps) {
  const [pickerQuery, setPickerQuery] = useState("");
  const [showDagPane, setShowDagPane] = useState(true);

  const nodeMap = useMemo(() => {
    const m = new Map<string, ConceptNode>();
    nodes.forEach((n) => m.set(n.id, n));
    return m;
  }, [nodes]);

  const targetNode = targetId ? nodeMap.get(targetId) ?? null : null;

  const pickerResults = useMemo(() => {
    const q = pickerQuery.trim().toLowerCase();
    const list = q
      ? nodes.filter(
          (n) =>
            n.title.toLowerCase().includes(q) ||
            n.summary.toLowerCase().includes(q) ||
            n.domain.toLowerCase().includes(q)
        )
      : nodes.filter((n) => n.is_frontier || n.difficulty >= 4);
    return [...list]
      .sort((a, b) => b.difficulty - a.difficulty || b.depth - a.depth)
      .slice(0, 18);
  }, [pickerQuery, nodes]);

  // Projected ancestor cone for the interactive DAG pane
  const { coneNodes, coneEdges } = useMemo(() => {
    if (!learningPath) return { coneNodes: [], coneEdges: [] };
    const ids = new Set<string>([
      ...learningPath.steps.map((s) => s.node.id),
      ...learningPath.already_known_ids,
    ]);
    return {
      coneNodes: nodes.filter((n) => ids.has(n.id)),
      coneEdges: edges.filter((e) => ids.has(e.source_id) && ids.has(e.target_id)),
    };
  }, [learningPath, nodes, edges]);

  // Group remaining path steps into contiguous sequential phases so numbering stays strictly 1..N
  const groupedStages = useMemo(() => {
    if (!learningPath || learningPath.steps.length === 0) return [];
    const steps = learningPath.steps;
    if (steps.length <= 8) {
      return [
        {
          title: `Complete Study Sequence (${steps.length} lessons)`,
          desc: "Strict topological prerequisite order from your frontier to the goal",
          steps,
        },
      ];
    }
    const split1 = Math.ceil(steps.length / 3);
    const split2 = Math.ceil((steps.length * 2) / 3);
    return [
      {
        title: `Phase 1 · Foundations (Steps 1–${split1})`,
        desc: "Start here to build every prerequisite needed downstream",
        steps: steps.slice(0, split1),
      },
      {
        title: `Phase 2 · Core Machinery (Steps ${split1 + 1}–${split2})`,
        desc: "Formal definitions, theorems, and methods supporting the goal",
        steps: steps.slice(split1, split2),
      },
      {
        title: `Phase 3 · Final Approach (Steps ${split2 + 1}–${steps.length})`,
        desc: "Direct prerequisites converging on your target topic",
        steps: steps.slice(split2),
      },
    ].filter((st) => st.steps.length > 0);
  }, [learningPath]);

  // If no target chosen yet, show clean Goal Selector
  if (!targetNode || !learningPath) {
    return (
      <div className="flex-1 overflow-y-auto bg-white">
        <div className="mx-auto max-w-5xl px-6 py-8 sm:px-10 pb-20">
          <div className="border-b border-neutral-300 pb-4">
            <div className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-[#0645ad]">
              <Route className="h-3.5 w-3.5" /> Educational Path Studio
            </div>
            <h1 className="mt-1.5 font-wiki-serif text-3xl font-normal text-neutral-950">
              Choose a destination concept
            </h1>
            <p className="mt-1 text-sm text-neutral-600">
              Pick any paper concept, theorem, or algorithm to generate a personalized,
              step-by-step curriculum from your current knowledge frontier.
            </p>

            <div className="relative mt-4 max-w-lg">
              <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-neutral-500" />
              <input
                type="text"
                value={pickerQuery}
                onChange={(e) => setPickerQuery(e.target.value)}
                placeholder="Filter goals by topic, theorem, or domain..."
                className="w-full rounded border border-neutral-400 bg-[#f8f9fa] py-2 pl-9 pr-3 text-sm text-neutral-900 focus:border-neutral-900 focus:bg-white focus:outline-none"
              />
            </div>
          </div>

          <div className="mt-6 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {pickerResults.map((n) => (
              <button
                key={n.id}
                onClick={() => onSelectTarget(n.id)}
                className="group flex flex-col justify-between rounded-[4px] border border-neutral-300 bg-white p-4 text-left transition hover:border-neutral-900 hover:bg-[#f8f9fa]"
              >
                <div>
                  <div className="flex items-center justify-between text-[10px] font-semibold uppercase tracking-wider text-neutral-500">
                    <span>{n.domain}</span>
                    <span>Lv.{n.difficulty}</span>
                  </div>
                  <div className="mt-1 font-wiki-serif text-base font-bold text-neutral-950 group-hover:text-[#0645ad]">
                    {n.title}
                  </div>
                  <p className="mt-1 line-clamp-2 text-xs text-neutral-600">
                    <FormattedNotation text={n.summary} />
                  </p>
                </div>
                <div className="mt-3 inline-flex items-center gap-1 text-xs font-medium text-[#0645ad]">
                  Build study path <ArrowRight className="h-3.5 w-3.5" />
                </div>
              </button>
            ))}
          </div>
        </div>
      </div>
    );
  }

  const firstStep = learningPath.steps[0];

  return (
    <div className="flex flex-1 flex-col overflow-hidden bg-white">
      {/* Top Path Header */}
      <div className="shrink-0 border-b border-neutral-300 bg-[#f8f9fa] px-6 py-4">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4">
          <div className="min-w-0">
            <div className="flex items-center gap-2 text-[11px] font-semibold uppercase tracking-wider text-neutral-500">
              <Target className="h-3.5 w-3.5 text-neutral-900" />
              <span>Personalized Study Curriculum</span>
              <span>·</span>
              <button
                onClick={() => onSelectTarget("")}
                className="text-[#0645ad] normal-case hover:underline"
              >
                Change goal
              </button>
            </div>
            <h1 className="mt-0.5 font-wiki-serif text-2xl font-bold text-neutral-950">
              Path to {targetNode.title}
            </h1>
            <div className="mt-1.5 flex flex-wrap items-center gap-3 text-xs text-neutral-700">
              <span className="font-bold text-emerald-800">
                {learningPath.already_known_ids.length} / {learningPath.total_nodes_in_cone} known ({learningPath.completion_percent}%)
              </span>
              <span className="text-neutral-300">·</span>
              <span className="font-semibold text-[#0645ad]">
                {learningPath.remaining_nodes} lessons remaining
              </span>
              <span className="text-neutral-300">·</span>
              <span className="inline-flex items-center gap-1 text-neutral-600">
                <Clock className="h-3.5 w-3.5" /> ~{learningPath.estimated_hours_remaining}h estimated
              </span>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {firstStep && (
              <button
                onClick={() => onStartGuidedStudy(firstStep.node.id, targetNode.id)}
                className="inline-flex items-center gap-1.5 rounded border border-neutral-950 bg-neutral-950 px-4 py-2 text-xs font-semibold text-white hover:bg-neutral-800"
              >
                <Play className="h-3.5 w-3.5" />
                Start Guided Study (Step 1: {firstStep.node.title})
              </button>
            )}
            <button
              onClick={() => onOpenArticle(targetNode.id, targetNode.id)}
              className="inline-flex items-center gap-1.5 rounded border border-neutral-300 bg-white px-3 py-2 text-xs font-medium text-neutral-900 hover:border-neutral-800"
            >
              <BookOpen className="h-3.5 w-3.5" /> Target Article
            </button>
            <button
              onClick={() => setShowDagPane((prev) => !prev)}
              className="inline-flex items-center gap-1.5 rounded border border-neutral-300 bg-white px-3 py-2 text-xs font-medium text-neutral-800 hover:bg-neutral-100"
            >
              <Network className="h-3.5 w-3.5" />
              {showDagPane ? "Hide DAG" : "Show DAG"}
            </button>
          </div>
        </div>
      </div>

      {/* Main Split: Milestone Curriculum + Projected Ancestor DAG */}
      <div className="flex flex-1 overflow-hidden">
        <div
          className={`overflow-y-auto px-6 py-6 ${
            showDagPane ? "w-full lg:w-[54%] border-r border-neutral-200" : "w-full max-w-4xl mx-auto"
          }`}
        >
          {learningPath.steps.length === 0 ? (
            <div className="rounded border border-emerald-200 bg-emerald-50 p-8 text-center">
              <CheckCircle2 className="mx-auto h-8 w-8 text-emerald-700" />
              <h2 className="mt-2 font-wiki-serif text-xl font-bold text-neutral-950">
                Goal Mastered
              </h2>
              <p className="mt-1 text-sm text-neutral-700">
                Every concept in the prerequisite cone of {targetNode.title} is marked Known.
              </p>
              <button
                onClick={() => onOpenArticle(targetNode.id, targetNode.id)}
                className="mt-4 inline-flex items-center gap-1.5 rounded border border-neutral-900 bg-neutral-900 px-4 py-2 text-xs font-medium text-white hover:bg-neutral-700"
              >
                Re-read {targetNode.title}
              </button>
            </div>
          ) : (
            <div className="space-y-8 pb-16">
              {groupedStages.map((stage) => (
                <section key={stage.title}>
                  <div className="border-b border-neutral-300 pb-1.5">
                    <h2 className="font-wiki-serif text-lg font-bold text-neutral-950">
                      {stage.title}
                    </h2>
                    <p className="text-xs text-neutral-500">{stage.desc}</p>
                  </div>

                  <div className="mt-3 space-y-2.5">
                    {stage.steps.map((step) => (
                      <div
                        key={step.node.id}
                        className={`rounded-[4px] border p-3.5 transition ${
                          step.is_frontier_entry
                            ? "border-[#0645ad] bg-blue-50/25"
                            : step.is_target
                            ? "border-2 border-neutral-950 bg-white"
                            : "border-neutral-300 bg-white"
                        }`}
                      >
                        <div className="flex items-start justify-between gap-3">
                          <div className="flex items-start gap-2.5 min-w-0">
                            <span
                              className={`mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-[2px] text-xs font-bold ${
                                step.is_target
                                  ? "bg-neutral-950 text-white"
                                  : step.is_frontier_entry
                                  ? "bg-[#0645ad] text-white"
                                  : "border border-neutral-300 bg-[#f8f9fa] text-neutral-700"
                              }`}
                            >
                              {step.order}
                            </span>
                            <div className="min-w-0">
                              <button
                                onClick={() => onOpenArticle(step.node.id, targetNode.id)}
                                className="text-left font-wiki-serif text-base font-bold text-[#0645ad] hover:underline"
                              >
                                {step.node.title}
                              </button>
                              <p className="mt-0.5 text-xs leading-relaxed text-neutral-600">
                                <FormattedNotation text={step.node.summary} />
                              </p>
                              <div className="mt-1.5 flex flex-wrap items-center gap-2 text-[11px] text-neutral-500">
                                <span>{step.node.domain}</span>
                                <span>·</span>
                                <span>Lv.{step.node.difficulty}</span>
                                <span>·</span>
                                <span>~{step.effective_hours}h</span>
                                {step.is_frontier_entry && (
                                  <span className="rounded bg-[#0645ad] px-1.5 py-0 text-[10px] font-semibold text-white">
                                    Start here
                                  </span>
                                )}
                                {step.is_target && (
                                  <span className="rounded bg-neutral-900 px-1.5 py-0 text-[10px] font-semibold text-white">
                                    Target Goal
                                  </span>
                                )}
                              </div>
                            </div>
                          </div>

                          <button
                            onClick={() => onOpenArticle(step.node.id, targetNode.id)}
                            className="shrink-0 inline-flex items-center gap-1 rounded border border-neutral-900 bg-neutral-900 px-2.5 py-1.5 text-xs font-medium text-white hover:bg-neutral-700"
                          >
                            Read <ArrowRight className="h-3 w-3" />
                          </button>
                        </div>

                        {/* Quick Mastery Calibration */}
                        <div className="mt-3 flex items-center gap-1.5 pl-8">
                          <span className="mr-1 text-[10px] font-semibold uppercase tracking-wider text-neutral-400">
                            Mark:
                          </span>
                          {(["known", "familiar", "unknown"] as MasteryStatus[]).map(
                            (st) => {
                              const active = step.mastery === st;
                              const cls =
                                st === "known"
                                  ? active
                                    ? "border-emerald-700 bg-emerald-700 text-white"
                                    : "border-neutral-300 bg-white text-neutral-600 hover:border-emerald-700"
                                  : st === "familiar"
                                  ? active
                                    ? "border-amber-600 bg-amber-600 text-white"
                                    : "border-neutral-300 bg-white text-neutral-600 hover:border-amber-600"
                                  : active
                                  ? "border-neutral-800 bg-neutral-200 text-neutral-900 font-semibold"
                                  : "border-neutral-300 bg-white text-neutral-600 hover:border-neutral-600";
                              return (
                                <button
                                  key={st}
                                  onClick={() =>
                                    void onUpdateMastery(step.node.id, st, st === "known")
                                  }
                                  className={`rounded-[2px] border px-2.5 py-0.5 text-[11px] capitalize transition ${cls}`}
                                >
                                  {st}
                                </button>
                              );
                            }
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </section>
              ))}
            </div>
          )}
        </div>

        {/* Right: Projected Ancestor DAG Visualization */}
        {showDagPane && (
          <div className="hidden lg:block flex-1 relative bg-[#f8f9fa]">
            <KnowledgeGraph
              concepts={coneNodes}
              edges={coneEdges}
              domains={domains}
              activeDomain={null}
              onSelectDomain={() => undefined}
              mastery={mastery}
              frontierIds={frontierIds}
              selectedNodeId={targetNode.id}
              onSelectNode={(nid) => onOpenArticle(nid, targetNode.id)}
              onUnselect={() => undefined}
              onOpenConceptPage={(nid) => onOpenArticle(nid, targetNode.id)}
              onSwitchToAreas={onOpenFullGraph}
              learningPath={learningPath}
            />
          </div>
        )}
      </div>
    </div>
  );
}
