import { useCallback, useEffect, useMemo, useState } from "react";
import { BookOpen, Loader2, X } from "lucide-react";
import { api } from "./api/client";
import { useLearner } from "./hooks/useLearner";
import { trackEvent, trackPageView } from "./lib/analytics";
import { TopNav, type AppSection } from "./components/TopNav";
import { HomeView } from "./components/HomeView";
import { ConceptPage } from "./components/ConceptPage";
import { PathStudioView } from "./components/PathStudioView";
import { PipelineView } from "./components/PipelineView";
import { ClusteredGraph } from "./components/ClusteredGraph";
import { KnowledgeGraph } from "./components/KnowledgeGraph";
import { LearningPathPanel } from "./components/LearningPathPanel";
import { NodeInspector } from "./components/NodeInspector";
import { BacktrackModal } from "./components/BacktrackModal";
import { ManuscriptModal } from "./components/ManuscriptModal";
import { ResolverModal } from "./components/ResolverModal";
import { DiagnosticModal } from "./components/DiagnosticModal";
import { IngestionModal } from "./components/IngestionModal";
import { AuthModal } from "./components/AuthModal";
import type {
  ConceptNode,
  GraphPayload,
  LearningPath,
  MasteryStatus,
} from "./types/graph";

interface ParsedRoute {
  section: AppSection;
  conceptId: string | null;
  pathTargetId: string | null;
}

function parseRouteFromUrl(): ParsedRoute {
  const pathname = window.location.pathname;
  const conceptMatch = pathname.match(/^\/concept\/([^/]+)$/);
  if (conceptMatch) {
    return {
      section: "article",
      conceptId: decodeURIComponent(conceptMatch[1]),
      pathTargetId: null,
    };
  }
  const pathMatch = pathname.match(/^\/path\/([^/]+)$/);
  if (pathMatch) {
    return {
      section: "paths",
      conceptId: null,
      pathTargetId: decodeURIComponent(pathMatch[1]),
    };
  }
  if (pathname === "/paths") {
    return { section: "paths", conceptId: null, pathTargetId: null };
  }
  if (pathname === "/graph") {
    return { section: "graph", conceptId: null, pathTargetId: null };
  }
  if (pathname === "/pipeline") {
    return { section: "pipeline", conceptId: null, pathTargetId: null };
  }
  return { section: "explore", conceptId: null, pathTargetId: null };
}

export default function App() {
  const {
    profile,
    user,
    authConfig,
    loading: learnerLoading,
    setMastery,
    refreshProfile,
    loginWithGoogle,
    logout,
    shareUrl,
  } = useLearner();

  const initialRoute = useMemo(() => parseRouteFromUrl(), []);

  const [graph, setGraph] = useState<GraphPayload | null>(null);
  const [section, setSection] = useState<AppSection>(initialRoute.section);
  const [pageConceptId, setPageConceptId] = useState<string | null>(
    initialRoute.conceptId
  );
  // Active study goal pinned across article navigation & Path Studio
  const [goalId, setGoalId] = useState<string | null>(
    initialRoute.pathTargetId || initialRoute.conceptId
  );

  // Graph view local state
  const [graphViewMode, setGraphViewMode] = useState<"areas" | "full">("areas");
  const [activeDomain, setActiveDomain] = useState<string | null>(null);
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);

  const [learningPath, setLearningPath] = useState<LearningPath | null>(null);

  const [showDiagnostic, setShowDiagnostic] = useState(false);
  const [showIngestion, setShowIngestion] = useState(false);
  const [showManuscript, setShowManuscript] = useState(false);
  const [showResolver, setShowResolver] = useState(false);
  const [showAuth, setShowAuth] = useState(false);
  const [authNotice, setAuthNotice] = useState<string | null>(null);
  const [backtrackKeyword, setBacktrackKeyword] = useState<string | null>(null);

  const pushUrl = useCallback((nextPath: string) => {
    const search = window.location.search;
    if (window.location.pathname !== nextPath) {
      window.history.pushState(null, "", `${nextPath}${search}`);
    }
    trackPageView(nextPath);
  }, []);

  // Sync browser back/forward navigation
  useEffect(() => {
    const onPopState = () => {
      const parsed = parseRouteFromUrl();
      setSection(parsed.section);
      setPageConceptId(parsed.conceptId);
      if (parsed.pathTargetId) {
        setGoalId(parsed.pathTargetId);
      } else if (parsed.conceptId) {
        setGoalId((prev) => prev || parsed.conceptId);
      }
    };
    window.addEventListener("popstate", onPopState);
    return () => window.removeEventListener("popstate", onPopState);
  }, []);

  const loadGraph = useCallback(async (domain?: string | null) => {
    const data = await api.getGraph(domain || undefined);
    setGraph(data);
  }, []);

  useEffect(() => {
    void loadGraph(section === "graph" ? activeDomain : null);
  }, [activeDomain, section, loadGraph]);

  // Recompute learning path whenever goalId or learner mastery changes
  useEffect(() => {
    if (!profile || !goalId) {
      setLearningPath(null);
      return;
    }
    let cancelled = false;
    api
      .computePath(profile.share_token, [goalId], true)
      .then((res) => {
        if (!cancelled) setLearningPath(res);
      })
      .catch(() => {
        if (!cancelled) setLearningPath(null);
      });
    return () => {
      cancelled = true;
    };
  }, [profile, goalId]);

  const navigateSection = useCallback(
    (next: Exclude<AppSection, "article">) => {
      setSection(next);
      setPageConceptId(null);
      if (next === "explore") {
        pushUrl("/");
      } else if (next === "paths") {
        pushUrl(goalId ? `/path/${encodeURIComponent(goalId)}` : "/paths");
      } else if (next === "graph") {
        pushUrl("/graph");
      } else if (next === "pipeline") {
        pushUrl("/pipeline");
      }
    },
    [goalId, pushUrl]
  );

  const openConceptPage = useCallback(
    (nodeId: string, nextGoalId?: string | null) => {
      setPageConceptId(nodeId);
      setSelectedNodeId(nodeId);
      setSection("article");
      if (nextGoalId !== undefined) {
        setGoalId(nextGoalId);
      } else {
        setGoalId(nodeId);
      }
      pushUrl(`/concept/${encodeURIComponent(nodeId)}`);
      trackEvent("view_concept", { concept_id: nodeId });
    },
    [pushUrl]
  );

  const openPathStudio = useCallback(
    (targetId: string) => {
      setPageConceptId(null);
      setSection("paths");
      if (targetId) {
        setGoalId(targetId);
        setSelectedNodeId(targetId);
        pushUrl(`/path/${encodeURIComponent(targetId)}`);
        trackEvent("trace_learning_path", { concept_id: targetId });
      } else {
        setGoalId(null);
        pushUrl("/paths");
      }
    },
    [pushUrl]
  );

  const openInGraph = useCallback(
    (targetId?: string) => {
      setPageConceptId(null);
      setSection("graph");
      if (targetId) {
        setGoalId(targetId);
        setSelectedNodeId(targetId);
      }
      pushUrl("/graph");
    },
    [pushUrl]
  );

  const handleSelectDagNode = useCallback((nodeId: string) => {
    setSelectedNodeId(nodeId);
    setGoalId(nodeId);
    trackEvent("select_dag_node", { concept_id: nodeId });
  }, []);

  const handleUnselectGraph = useCallback(() => {
    setSelectedNodeId(null);
    setGoalId(null);
    setLearningPath(null);
  }, []);

  const handleUpdateMastery = useCallback(
    async (
      conceptId: string,
      status: MasteryStatus,
      cascadePrerequisites = false
    ) => {
      trackEvent("update_mastery", {
        concept_id: conceptId,
        status,
        cascade_prerequisites: cascadePrerequisites,
      });
      await setMastery(conceptId, status, { cascadePrerequisites });
    },
    [setMastery]
  );

  const handleGraphMutated = useCallback(async () => {
    await loadGraph(section === "graph" ? activeDomain : null);
    await refreshProfile();
  }, [loadGraph, section, activeDomain, refreshProfile]);

  const nodeMap = useMemo(() => {
    const m: Record<string, ConceptNode> = {};
    graph?.nodes.forEach((n) => {
      m[n.id] = n;
    });
    return m;
  }, [graph]);

  // Project Graph tab to ONLY the exact ancestor cone when a goal path is active
  const { visibleNodes, visibleEdges } = useMemo(() => {
    if (!graph) return { visibleNodes: [], visibleEdges: [] };
    if (!learningPath || section !== "graph") {
      return { visibleNodes: graph.nodes, visibleEdges: graph.edges };
    }
    const coneIds = new Set<string>([
      ...learningPath.steps.map((s) => s.node.id),
      ...learningPath.already_known_ids,
    ]);
    return {
      visibleNodes: graph.nodes.filter((n) => coneIds.has(n.id)),
      visibleEdges: graph.edges.filter(
        (e) => coneIds.has(e.source_id) && coneIds.has(e.target_id)
      ),
    };
  }, [graph, learningPath, section]);

  const selectedNode = selectedNodeId ? nodeMap[selectedNodeId] ?? null : null;

  if (!graph || learnerLoading) {
    return (
      <div className="flex h-screen w-screen flex-col items-center justify-center bg-white text-neutral-800">
        <Loader2 className="h-6 w-6 animate-spin text-neutral-800" />
        <p className="mt-3 font-wiki-serif text-base text-neutral-700">
          Loading DAGpedia...
        </p>
      </div>
    );
  }

  return (
    <div className="flex h-screen w-screen flex-col overflow-hidden bg-white text-neutral-900">
      <TopNav
        activeSection={section}
        profile={profile}
        user={user}
        unsatisfiedCount={graph.stats.unsatisfied_nodes ?? 0}
        shareUrl={shareUrl}
        onNavigateSection={navigateSection}
        onSelectSearchTarget={openPathStudio}
        onOpenConceptPage={(id) => openConceptPage(id, id)}
        onOpenBacktrack={(kw) => setBacktrackKeyword(kw ?? "")}
        onOpenManuscript={() => setShowManuscript(true)}
        onOpenResolver={() => setShowResolver(true)}
        onOpenDiagnostic={() => setShowDiagnostic(true)}
        onOpenIngestion={() => setShowIngestion(true)}
        onOpenAuth={() => setShowAuth(true)}
        onLogout={logout}
      />

      {authNotice && (
        <div className="z-20 flex items-center justify-between gap-3 border-b border-emerald-200 bg-emerald-50 px-4 py-1.5 text-xs text-emerald-950">
          <span>{authNotice}</span>
          <button
            onClick={() => setAuthNotice(null)}
            className="rounded p-0.5 text-emerald-800 hover:bg-emerald-100"
            aria-label="Dismiss notification"
          >
            <X className="h-3.5 w-3.5" />
          </button>
        </div>
      )}

      {/* VIEW 1: Topic-First & Path-First Editorial Home */}
      {section === "explore" && (
        <HomeView
          nodes={graph.nodes}
          edges={graph.edges}
          domains={graph.domains}
          profile={profile}
          onOpenArticle={(id, nextGoal) => openConceptPage(id, nextGoal ?? id)}
          onStartGuidedPath={openPathStudio}
          onOpenGraph={() => navigateSection("graph")}
          onOpenPipeline={() => navigateSection("pipeline")}
          onOpenDiagnostic={() => setShowDiagnostic(true)}
          onOpenBacktrack={(kw) => setBacktrackKeyword(kw ?? "")}
        />
      )}

      {/* VIEW 2: High-Quality Topic Monograph + Pinned Educational Path Rail */}
      {section === "article" && pageConceptId && (
        <ConceptPage
          nodeId={pageConceptId}
          goalId={goalId || pageConceptId}
          goalPath={learningPath}
          allNodes={graph.nodes}
          mastery={profile?.mastery ?? {}}
          onBackHome={() => navigateSection("explore")}
          onNavigateConcept={(nextId, keepGoal) =>
            openConceptPage(nextId, keepGoal ? goalId || pageConceptId : nextId)
          }
          onSetGoal={(newGoal) => setGoalId(newGoal)}
          onOpenPathStudio={openPathStudio}
          onOpenInGraph={openInGraph}
          onUpdateMastery={handleUpdateMastery}
        />
      )}

      {/* VIEW 3: Dedicated Educational Path Studio */}
      {section === "paths" && (
        <PathStudioView
          nodes={graph.nodes}
          edges={graph.edges}
          domains={graph.domains}
          targetId={goalId}
          learningPath={learningPath}
          mastery={profile?.mastery ?? {}}
          frontierIds={profile?.frontier_ids ?? []}
          onSelectTarget={openPathStudio}
          onStartGuidedStudy={(firstStepId, target) =>
            openConceptPage(firstStepId, target)
          }
          onOpenArticle={(id, target) => openConceptPage(id, target ?? id)}
          onUpdateMastery={handleUpdateMastery}
          onOpenFullGraph={() => navigateSection("graph")}
        />
      )}

      {/* VIEW 4: Ongoing Knowledge Pipeline Console */}
      {section === "pipeline" && (
        <PipelineView onGraphMutated={handleGraphMutated} />
      )}

      {/* VIEW 5: Interactive Strict-DAG Areas & Full Graph Explorer */}
      {section === "graph" && (
        <div className="flex flex-1 flex-col overflow-hidden">
          {learningPath && goalId && nodeMap[goalId] && (
            <div className="z-20 flex flex-wrap items-center justify-between gap-3 border-b border-neutral-300 bg-[#f8f9fa] px-4 py-2 text-xs">
              <div className="flex flex-wrap items-center gap-3 min-w-0">
                <div className="flex items-center gap-2 min-w-0">
                  <span className="text-neutral-500">Path to:</span>
                  <span className="truncate font-wiki-serif text-sm font-bold text-neutral-950">
                    {nodeMap[goalId].title}
                  </span>
                </div>

                <div className="flex items-center gap-2.5 rounded border border-neutral-300 bg-white px-2.5 py-1">
                  <span className="font-bold text-neutral-950">
                    {learningPath.already_known_ids.length} / {learningPath.total_nodes_in_cone}
                  </span>
                  <div className="h-1.5 w-24 overflow-hidden rounded-full bg-neutral-200">
                    <div
                      className="h-full bg-neutral-900 transition-all duration-300"
                      style={{
                        width: `${Math.min(100, learningPath.completion_percent)}%`,
                      }}
                    />
                  </div>
                  <span className="font-semibold text-emerald-800">
                    {learningPath.already_known_ids.length} known
                  </span>
                  <span className="text-neutral-300">·</span>
                  <span className="font-semibold text-[#0645ad]">
                    {learningPath.remaining_nodes} remaining
                  </span>
                  <span className="hidden sm:inline text-neutral-500">
                    (~{learningPath.estimated_hours_remaining}h)
                  </span>
                </div>
              </div>

              <div className="flex items-center gap-2 shrink-0">
                <button
                  onClick={() => openConceptPage(goalId, goalId)}
                  className="inline-flex items-center gap-1 rounded border border-neutral-300 bg-white px-2.5 py-1 text-xs font-medium text-neutral-800 hover:bg-neutral-100"
                >
                  <BookOpen className="h-3.5 w-3.5" /> Read Article
                </button>
                <button
                  onClick={handleUnselectGraph}
                  className="inline-flex items-center gap-1 rounded border border-neutral-800 bg-white px-2.5 py-1 text-xs font-medium text-neutral-900 hover:bg-neutral-900 hover:text-white"
                >
                  <X className="h-3.5 w-3.5" /> Unselect
                </button>
              </div>
            </div>
          )}

          <main className="relative flex flex-1 overflow-hidden">
            {learningPath && (
              <LearningPathPanel
                path={learningPath}
                selectedNodeId={selectedNodeId}
                onSelectNode={setSelectedNodeId}
                onOpenConceptPage={(id) => openConceptPage(id, goalId || id)}
                onUpdateMastery={(cid, st) =>
                  void handleUpdateMastery(cid, st, st === "known")
                }
                onClearPath={handleUnselectGraph}
              />
            )}

            <div className="relative flex-1 overflow-hidden">
              {graphViewMode === "areas" && !learningPath && !activeDomain ? (
                <ClusteredGraph
                  totalNodes={graph.stats.total_nodes}
                  mastery={profile?.mastery ?? {}}
                  frontierIds={profile?.frontier_ids ?? []}
                  selectedNodeId={selectedNodeId}
                  onSelectConcept={handleSelectDagNode}
                  onOpenConceptPage={(id) => openConceptPage(id, id)}
                  onSwitchToFullDag={() => setGraphViewMode("full")}
                />
              ) : (
                <KnowledgeGraph
                  concepts={visibleNodes}
                  edges={visibleEdges}
                  domains={graph.domains}
                  activeDomain={activeDomain}
                  onSelectDomain={setActiveDomain}
                  mastery={profile?.mastery ?? {}}
                  frontierIds={profile?.frontier_ids ?? []}
                  selectedNodeId={selectedNodeId}
                  onSelectNode={handleSelectDagNode}
                  onUnselect={handleUnselectGraph}
                  onOpenConceptPage={(id) => openConceptPage(id, goalId || id)}
                  onSwitchToAreas={() => {
                    setActiveDomain(null);
                    handleUnselectGraph();
                    setGraphViewMode("areas");
                  }}
                  learningPath={learningPath}
                />
              )}
            </div>

            {selectedNode && (
              <NodeInspector
                node={selectedNode}
                nodeMap={nodeMap}
                mastery={profile?.mastery ?? {}}
                onClose={handleUnselectGraph}
                onSelectNode={handleSelectDagNode}
                onOpenConceptPage={(id) => openConceptPage(id, goalId || id)}
                onSetTarget={openPathStudio}
                onUpdateMastery={(cid, st, cascade) =>
                  void handleUpdateMastery(cid, st, cascade)
                }
              />
            )}
          </main>
        </div>
      )}

      {showDiagnostic && profile && (
        <DiagnosticModal
          token={profile.share_token}
          targetId={goalId || undefined}
          onClose={() => setShowDiagnostic(false)}
          onAnswer={async (cid, st, cascade) => {
            await handleUpdateMastery(cid, st, cascade);
          }}
        />
      )}

      {showIngestion && (
        <IngestionModal
          onClose={() => setShowIngestion(false)}
          onGraphUpdated={handleGraphMutated}
        />
      )}

      {showManuscript && (
        <ManuscriptModal
          onClose={() => setShowManuscript(false)}
          onCommitted={async (primaryId: string) => {
            await handleGraphMutated();
            if (primaryId) openConceptPage(primaryId, primaryId);
          }}
          onOpenArticle={(id: string) => {
            setShowManuscript(false);
            openConceptPage(id, id);
          }}
          onOpenResolver={() => {
            setShowManuscript(false);
            setShowResolver(true);
          }}
        />
      )}

      {showResolver && (
        <ResolverModal
          onClose={() => setShowResolver(false)}
          onGraphUpdated={handleGraphMutated}
          onOpenArticle={(id: string) => {
            setShowResolver(false);
            openConceptPage(id, id);
          }}
        />
      )}

      {backtrackKeyword !== null && (
        <BacktrackModal
          initialKeyword={backtrackKeyword}
          onClose={() => setBacktrackKeyword(null)}
          onAddedToGraph={async (targetId: string) => {
            await handleGraphMutated();
            openConceptPage(targetId, targetId);
          }}
          onOpenArticle={(id: string) => {
            setBacktrackKeyword(null);
            openConceptPage(id, id);
          }}
        />
      )}

      {showAuth && (
        <AuthModal
          authConfig={authConfig}
          profile={profile}
          onLoginWithGoogle={loginWithGoogle}
          onClose={() => setShowAuth(false)}
          onSuccess={(res) => {
            setShowAuth(false);
            const msg =
              res.merged_count > 0
                ? `Signed in as ${res.user.name}. Merged ${res.merged_count} concept${res.merged_count === 1 ? "" : "s"} from this browser into your account.`
                : `Signed in as ${res.user.name}. Your progress is now saved to your account.`;
            setAuthNotice(msg);
          }}
        />
      )}
    </div>
  );
}
