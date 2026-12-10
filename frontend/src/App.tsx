import { useCallback, useEffect, useMemo, useState } from "react";
import { BookOpen, Loader2, X } from "lucide-react";
import { api } from "./api/client";
import { useLearner } from "./hooks/useLearner";
import { trackEvent, trackPageView } from "./lib/analytics";
import { TopNav } from "./components/TopNav";
import { ClusteredGraph } from "./components/ClusteredGraph";
import { KnowledgeGraph } from "./components/KnowledgeGraph";
import { LearningPathPanel } from "./components/LearningPathPanel";
import { NodeInspector } from "./components/NodeInspector";
import { ConceptPage } from "./components/ConceptPage";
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

function parseConceptIdFromUrl(): string | null {
  const match = window.location.pathname.match(/^\/concept\/([^/]+)$/);
  return match ? decodeURIComponent(match[1]) : null;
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

  const [graph, setGraph] = useState<GraphPayload | null>(null);
  const [viewMode, setViewMode] = useState<"areas" | "full">("areas");
  const [activeDomain, setActiveDomain] = useState<string | null>(null);
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const [pageConceptId, setPageConceptId] = useState<string | null>(() =>
    parseConceptIdFromUrl()
  );
  const [targetIds, setTargetIds] = useState<string[]>([]);
  const [learningPath, setLearningPath] = useState<LearningPath | null>(null);

  const [showDiagnostic, setShowDiagnostic] = useState(false);
  const [showIngestion, setShowIngestion] = useState(false);
  const [showManuscript, setShowManuscript] = useState(false);
  const [showResolver, setShowResolver] = useState(false);
  const [showAuth, setShowAuth] = useState(false);
  const [authNotice, setAuthNotice] = useState<string | null>(null);
  const [backtrackKeyword, setBacktrackKeyword] = useState<string | null>(null);

  // Sync browser back/forward navigation with /concept/:id
  useEffect(() => {
    const onPopState = () => {
      setPageConceptId(parseConceptIdFromUrl());
    };
    window.addEventListener("popstate", onPopState);
    return () => window.removeEventListener("popstate", onPopState);
  }, []);

  const openConceptPage = useCallback((nodeId: string) => {
    setPageConceptId(nodeId);
    setSelectedNodeId(nodeId);
    const search = window.location.search;
    const nextPath = `/concept/${encodeURIComponent(nodeId)}`;
    window.history.pushState(null, "", `${nextPath}${search}`);
    trackPageView(nextPath);
    trackEvent("view_concept", { concept_id: nodeId });
  }, []);

  const closeConceptPage = useCallback(() => {
    setPageConceptId(null);
    const search = window.location.search;
    window.history.pushState(null, "", `/${search}`);
    trackPageView("/");
  }, []);

  const loadGraph = useCallback(async (domain?: string | null) => {
    const data = await api.getGraph(domain || undefined);
    setGraph(data);
  }, []);

  useEffect(() => {
    void loadGraph(activeDomain);
  }, [activeDomain, loadGraph]);

  // Recompute learning path whenever targetIds or learner mastery changes
  useEffect(() => {
    if (!profile || targetIds.length === 0) {
      setLearningPath(null);
      return;
    }
    let cancelled = false;
    api
      .computePath(profile.share_token, targetIds, true)
      .then((res) => {
        if (!cancelled) setLearningPath(res);
      })
      .catch(() => {
        if (!cancelled) setLearningPath(null);
      });
    return () => {
      cancelled = true;
    };
  }, [profile, targetIds]);

  const nodeMap = useMemo(() => {
    const m: Record<string, ConceptNode> = {};
    graph?.nodes.forEach((n) => {
      m[n.id] = n;
    });
    return m;
  }, [graph]);

  // Project to ONLY the exact ancestor cone when a learning path is active (scales to 100k+ nodes!)
  const { visibleNodes, visibleEdges } = useMemo(() => {
    if (!graph) return { visibleNodes: [], visibleEdges: [] };
    if (!learningPath) {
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
  }, [graph, learningPath]);

  const selectedNode = selectedNodeId ? nodeMap[selectedNodeId] ?? null : null;

  const handleSelectTarget = useCallback(
    (nodeId: string) => {
      if (pageConceptId) {
        closeConceptPage();
      }
      setActiveDomain(null); // Show full DAG so all cross-domain prerequisites appear
      setTargetIds([nodeId]);
      setSelectedNodeId(nodeId);
      trackEvent("trace_learning_path", { target_concept_id: nodeId });
    },
    [pageConceptId, closeConceptPage]
  );

  const handleSelectDagNode = useCallback((nodeId: string) => {
    setTargetIds([nodeId]);
    setSelectedNodeId(nodeId);
  }, []);

  const handleUnselect = useCallback(() => {
    setSelectedNodeId(null);
    setTargetIds([]);
  }, []);

  // Allow Escape key to unselect active node & path
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (
        e.key === "Escape" &&
        !showDiagnostic &&
        !showIngestion &&
        !showManuscript &&
        backtrackKeyword === null &&
        !pageConceptId
      ) {
        handleUnselect();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [
    showDiagnostic,
    showIngestion,
    showManuscript,
    backtrackKeyword,
    pageConceptId,
    handleUnselect,
  ]);

  const handleUpdateMastery = useCallback(
    async (
      conceptId: string,
      status: MasteryStatus,
      cascadePrerequisites = false
    ) => {
      await setMastery(conceptId, status, { cascadePrerequisites });
      trackEvent("update_mastery", {
        concept_id: conceptId,
        status,
        cascade_prerequisites: cascadePrerequisites,
      });
    },
    [setMastery]
  );

  const handleGraphUpdated = useCallback(async () => {
    await loadGraph(activeDomain);
    await refreshProfile();
  }, [activeDomain, loadGraph, refreshProfile]);

  if (!graph || learnerLoading) {
    return (
      <div className="flex h-screen w-screen flex-col items-center justify-center bg-white text-neutral-700">
        <Loader2 className="h-7 w-7 animate-spin text-neutral-800" />
        <p className="mt-2 font-wiki-serif text-sm">Loading DAGpedia...</p>
      </div>
    );
  }

  return (
    <div className="flex h-screen w-screen flex-col overflow-hidden bg-white text-neutral-900">
      <TopNav
        profile={profile}
        user={user}
        unsatisfiedCount={graph.stats.unsatisfied_nodes ?? 0}
        shareUrl={shareUrl}
        onClickHome={closeConceptPage}
        onSelectSearchTarget={handleSelectTarget}
        onOpenConceptPage={openConceptPage}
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

      {pageConceptId ? (
        <ConceptPage
          nodeId={pageConceptId}
          allNodes={graph.nodes}
          mastery={profile?.mastery ?? {}}
          onBackToGraph={closeConceptPage}
          onNavigateConcept={openConceptPage}
          onTracePathToNode={handleSelectTarget}
          onUpdateMastery={handleUpdateMastery}
        />
      ) : (
        <div className="flex flex-1 flex-col overflow-hidden">
          {/* Active Path Progress Banner at Top */}
          {learningPath && targetIds[0] && nodeMap[targetIds[0]] && (
            <div className="z-20 flex flex-wrap items-center justify-between gap-3 border-b border-neutral-300 bg-[#f8f9fa] px-4 py-2 text-xs">
              <div className="flex flex-wrap items-center gap-3 min-w-0">
                <div className="flex items-center gap-2 min-w-0">
                  <span className="text-neutral-500">Path to:</span>
                  <span className="truncate font-wiki-serif text-sm font-bold text-neutral-950">
                    {nodeMap[targetIds[0]].title}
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
                  onClick={() => openConceptPage(targetIds[0])}
                  className="inline-flex items-center gap-1 rounded border border-neutral-300 bg-white px-2.5 py-1 text-xs font-medium text-neutral-800 hover:bg-neutral-100"
                >
                  <BookOpen className="h-3.5 w-3.5" /> Open Article
                </button>
                <button
                  onClick={handleUnselect}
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
                onOpenConceptPage={openConceptPage}
                onUpdateMastery={(cid, st) =>
                  void handleUpdateMastery(cid, st, st === "known")
                }
                onClearPath={handleUnselect}
              />
            )}

            <div className="relative flex-1 overflow-hidden">
              {viewMode === "areas" && !learningPath && !activeDomain ? (
                <ClusteredGraph
                  totalNodes={graph.stats.total_nodes}
                  mastery={profile?.mastery ?? {}}
                  frontierIds={profile?.frontier_ids ?? []}
                  selectedNodeId={selectedNodeId}
                  onSelectConcept={handleSelectDagNode}
                  onOpenConceptPage={openConceptPage}
                  onSwitchToFullDag={() => setViewMode("full")}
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
                  onUnselect={handleUnselect}
                  onOpenConceptPage={openConceptPage}
                  onSwitchToAreas={() => {
                    setActiveDomain(null);
                    handleUnselect();
                    setViewMode("areas");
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
                onClose={handleUnselect}
                onSelectNode={handleSelectDagNode}
                onOpenConceptPage={openConceptPage}
                onSetTarget={handleSelectTarget}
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
          targetId={targetIds[0]}
          onClose={() => setShowDiagnostic(false)}
          onAnswer={async (cid, st, cascade) => {
            await setMastery(cid, st, {
              cascadePrerequisites: cascade,
              source: "diagnostic",
            });
          }}
        />
      )}

      {showIngestion && (
        <IngestionModal
          onClose={() => setShowIngestion(false)}
          onGraphUpdated={handleGraphUpdated}
        />
      )}

      {backtrackKeyword !== null && (
        <BacktrackModal
          initialKeyword={backtrackKeyword}
          onClose={() => setBacktrackKeyword(null)}
          onAddedToGraph={async (targetNodeId) => {
            await handleGraphUpdated();
            handleSelectTarget(targetNodeId);
          }}
          onOpenArticle={(nodeId) => openConceptPage(nodeId)}
        />
      )}

      {showManuscript && (
        <ManuscriptModal
          onClose={() => setShowManuscript(false)}
          onCommitted={async (primaryId) => {
            await handleGraphUpdated();
            handleSelectTarget(primaryId);
          }}
          onOpenArticle={(nodeId) => openConceptPage(nodeId)}
          onOpenResolver={() => setShowResolver(true)}
        />
      )}

      {showResolver && (
        <ResolverModal
          onClose={() => setShowResolver(false)}
          onGraphUpdated={handleGraphUpdated}
          onOpenArticle={(nodeId) => openConceptPage(nodeId)}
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
            trackEvent("login", { method: "google", merged_count: res.merged_count });
            setAuthNotice(
              res.merged_count > 0
                ? `Signed in as ${res.user.name}. Saved ${res.merged_count} guest concept(s) to your account.`
                : `Signed in as ${res.user.name}. Your learning progress is now synced to your account.`
            );
          }}
        />
      )}
    </div>
  );
}
