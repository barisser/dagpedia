import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Background,
  BackgroundVariant,
  Controls,
  Handle,
  MarkerType,
  MiniMap,
  Position,
  ReactFlow,
  ReactFlowProvider,
  useReactFlow,
  type Edge,
  type Node,
  type NodeProps,
} from "@xyflow/react";
import dagre from "@dagrejs/dagre";
import {
  ArrowLeft,
  ChevronRight,
  Layers,
  Loader2,
  Network,
  Sparkles,
} from "lucide-react";
import { api } from "../api/client";
import type {
  ClusterEdge,
  ClusterExpandPayload,
  ClusterGraphPayload,
  ClusterNode,
  ConceptEdge,
  ConceptNode,
  MasteryStatus,
} from "../types/graph";

const CLUSTER_WIDTH = 286;
const CLUSTER_HEIGHT = 136;
const LEAF_WIDTH = 228;
const LEAF_HEIGHT = 76;

interface ClusterCardData extends Record<string, unknown> {
  cluster: ClusterNode;
  knownCount: number;
  familiarCount: number;
  frontierCount: number;
  onExpand: (cluster: ClusterNode) => void;
  onExpandLeaves: (cluster: ClusterNode) => void;
}

function ClusterCardNode({ data }: NodeProps<Node<ClusterCardData>>) {
  const {
    cluster,
    knownCount,
    familiarCount,
    frontierCount,
    onExpand,
    onExpandLeaves,
  } = data;

  const pct =
    cluster.node_count > 0
      ? Math.round((knownCount / cluster.node_count) * 100)
      : 0;
  const hasSubs = cluster.child_cluster_ids.length > 0;

  return (
    <div
      onClick={() => onExpand(cluster)}
      className="group relative w-[286px] cursor-pointer rounded-[4px] border-2 border-neutral-900 bg-white px-3.5 py-2.5 shadow-[3px_3px_0px_rgba(23,23,23,0.14)] transition hover:border-[#0645ad] hover:shadow-[4px_4px_0px_rgba(6,69,173,0.18)]"
    >
      <Handle
        type="target"
        position={Position.Left}
        className="!h-2 !w-2 !border-neutral-700 !bg-white"
      />

      <div className="flex items-center justify-between gap-2 text-[10px] font-semibold uppercase tracking-wider text-neutral-500">
        <span>
          {cluster.level === 0 ? "Area" : "Sub-Area"} · Lv.{cluster.min_difficulty}
          {cluster.max_difficulty > cluster.min_difficulty
            ? `–${cluster.max_difficulty}`
            : ""}
        </span>
        <span className="rounded-[2px] border border-neutral-300 bg-[#f8f9fa] px-1.5 py-0.5 text-[10px] font-bold text-neutral-800">
          {cluster.node_count} concepts
        </span>
      </div>

      <div className="mt-1 font-wiki-serif text-[15px] font-bold leading-snug text-neutral-950 group-hover:text-[#0645ad]">
        {cluster.title}
      </div>

      <p className="mt-1 line-clamp-2 text-[11px] leading-relaxed text-neutral-600">
        {cluster.summary}
      </p>

      {/* Learner Mastery Bar */}
      <div className="mt-2">
        <div className="h-1.5 w-full overflow-hidden rounded-full bg-neutral-200">
          <div
            className="h-full bg-emerald-700 transition-all duration-300"
            style={{ width: `${pct}%` }}
          />
        </div>
        <div className="mt-1 flex items-center justify-between text-[10px] text-neutral-600">
          <span>
            <strong className="text-emerald-800">{knownCount}</strong>/{cluster.node_count} known
            {familiarCount > 0 && (
              <span className="text-amber-700"> · {familiarCount} familiar</span>
            )}
          </span>
          {frontierCount > 0 && (
            <span className="font-semibold text-[#0645ad]">
              {frontierCount} frontier
            </span>
          )}
        </div>
      </div>

      <div className="mt-2 flex items-center justify-between border-t border-neutral-200 pt-1.5 text-[10px] font-medium">
        <span className="text-[#0645ad] group-hover:underline">
          {hasSubs
            ? `Zoom into ${cluster.child_cluster_ids.length} sub-areas →`
            : `Open ${cluster.node_count} concepts →`}
        </span>
        {hasSubs && (
          <button
            type="button"
            onClick={(e) => {
              e.stopPropagation();
              onExpandLeaves(cluster);
            }}
            className="rounded px-1.5 py-0.5 text-neutral-600 hover:bg-neutral-100 hover:text-neutral-950"
          >
            All cards
          </button>
        )}
      </div>

      <Handle
        type="source"
        position={Position.Right}
        className="!h-2 !w-2 !border-neutral-700 !bg-white"
      />
    </div>
  );
}

interface LeafCardData extends Record<string, unknown> {
  concept: ConceptNode;
  mastery: MasteryStatus;
  isKnowledgeFrontier: boolean;
  isSelected: boolean;
}

function LeafConceptNode({ data }: NodeProps<Node<LeafCardData>>) {
  const { concept, mastery, isKnowledgeFrontier, isSelected } = data;

  let borderClass =
    "border-2 border-neutral-800 bg-white shadow-[0_1px_3px_rgba(0,0,0,0.12)]";
  let leftStripe = "border-l-[6px] border-l-neutral-700";

  if (mastery === "known") {
    borderClass =
      "border-2 border-emerald-800 bg-emerald-50/70 shadow-[0_1px_3px_rgba(0,0,0,0.12)]";
    leftStripe = "border-l-[6px] border-l-emerald-700";
  } else if (mastery === "familiar") {
    borderClass =
      "border-2 border-amber-700 bg-amber-50/70 shadow-[0_1px_3px_rgba(0,0,0,0.12)]";
    leftStripe = "border-l-[6px] border-l-amber-600";
  } else if (isKnowledgeFrontier) {
    borderClass =
      "border-2 border-[#0645ad] bg-white shadow-[0_1px_4px_rgba(6,69,173,0.18)]";
    leftStripe = "border-l-[6px] border-l-[#0645ad]";
  }

  if (isSelected) {
    borderClass += " ring-2 ring-neutral-950 ring-offset-1";
  }

  return (
    <div
      className={`relative w-[228px] cursor-pointer rounded-[3px] px-2.5 py-2 ${borderClass} ${leftStripe}`}
    >
      <Handle
        type="target"
        position={Position.Left}
        className="!h-1.5 !w-1.5 !border-neutral-500 !bg-white"
      />
      {isKnowledgeFrontier && mastery !== "known" && (
        <div className="absolute -top-2.5 right-1.5 rounded-[2px] border border-[#0645ad]/40 bg-white px-1.5 py-0.2 text-[9px] font-semibold uppercase tracking-wider text-[#0645ad]">
          Frontier
        </div>
      )}
      <div className="flex items-center justify-between gap-1 text-[10px] text-neutral-500">
        <span className="truncate font-medium">{concept.domain}</span>
        {concept.is_frontier && (
          <span className="shrink-0 font-semibold text-neutral-800">
            [Frontier]
          </span>
        )}
      </div>
      <div className="mt-0.5 truncate font-wiki-serif text-[13px] font-bold leading-snug text-neutral-900">
        {concept.title}
      </div>
      <div className="mt-1 flex items-center justify-between text-[10px] text-neutral-500">
        <span>
          Lv.{concept.difficulty} · {concept.estimated_hours}h
        </span>
        <span className="capitalize font-medium">{mastery}</span>
      </div>
      <Handle
        type="source"
        position={Position.Right}
        className="!h-1.5 !w-1.5 !border-neutral-500 !bg-white"
      />
    </div>
  );
}

const nodeTypes = {
  clusterCard: ClusterCardNode,
  leafCard: LeafConceptNode,
};

function layoutClustersByDepth(
  clusters: ClusterNode[],
  edges: ClusterEdge[]
): Record<string, { x: number; y: number }> {
  // Use Dagre on forward-depth edges (mean_depth(src) <= mean_depth(tgt)) to avoid quotient cycles
  const depthById: Record<string, number> = {};
  clusters.forEach((c) => {
    depthById[c.id] = c.mean_depth;
  });

  const g = new dagre.graphlib.Graph();
  g.setDefaultEdgeLabel(() => ({}));
  g.setGraph({
    rankdir: "LR",
    nodesep: 42,
    ranksep: 115,
    marginx: 48,
    marginy: 48,
  });

  clusters.forEach((c) => {
    g.setNode(c.id, { width: CLUSTER_WIDTH, height: CLUSTER_HEIGHT });
  });
  edges.forEach((e) => {
    if (!g.hasNode(e.source_id) || !g.hasNode(e.target_id)) return;
    // Keep edges oriented monotonically by mean topological depth for clean LR progression
    if ((depthById[e.source_id] ?? 0) <= (depthById[e.target_id] ?? 0)) {
      g.setEdge(e.source_id, e.target_id);
    } else {
      g.setEdge(e.target_id, e.source_id);
    }
  });

  dagre.layout(g);
  const pos: Record<string, { x: number; y: number }> = {};
  clusters.forEach((c) => {
    const p = g.node(c.id);
    pos[c.id] = {
      x: (p?.x ?? 0) - CLUSTER_WIDTH / 2,
      y: (p?.y ?? 0) - CLUSTER_HEIGHT / 2,
    };
  });
  return pos;
}

function layoutLeaves(
  concepts: ConceptNode[],
  edges: ConceptEdge[]
): Record<string, { x: number; y: number }> {
  const g = new dagre.graphlib.Graph();
  g.setDefaultEdgeLabel(() => ({}));
  g.setGraph({
    rankdir: "LR",
    nodesep: 30,
    ranksep: 85,
    marginx: 40,
    marginy: 40,
  });
  concepts.forEach((c) => g.setNode(c.id, { width: LEAF_WIDTH, height: LEAF_HEIGHT }));
  edges.forEach((e) => {
    if (g.hasNode(e.source_id) && g.hasNode(e.target_id)) {
      g.setEdge(e.source_id, e.target_id);
    }
  });
  dagre.layout(g);
  const pos: Record<string, { x: number; y: number }> = {};
  concepts.forEach((c) => {
    const p = g.node(c.id);
    pos[c.id] = {
      x: (p?.x ?? 0) - LEAF_WIDTH / 2,
      y: (p?.y ?? 0) - LEAF_HEIGHT / 2,
    };
  });
  return pos;
}

interface ClusteredGraphProps {
  totalNodes: number;
  mastery: Record<string, MasteryStatus>;
  frontierIds: string[];
  selectedNodeId: string | null;
  onSelectConcept: (nodeId: string) => void;
  onOpenConceptPage: (nodeId: string) => void;
  onSwitchToFullDag: () => void;
}

function ClusteredGraphInner({
  totalNodes,
  mastery,
  frontierIds,
  selectedNodeId,
  onSelectConcept,
  onOpenConceptPage,
  onSwitchToFullDag,
}: ClusteredGraphProps) {
  const { fitView } = useReactFlow();
  const [macroPayload, setMacroPayload] = useState<ClusterGraphPayload | null>(
    null
  );
  const [stack, setStack] = useState<ClusterExpandPayload[]>([]);
  const [loading, setLoading] = useState(true);
  const [renaming, setRenaming] = useState(false);

  const frontierSet = useMemo(() => new Set(frontierIds), [frontierIds]);

  const loadMacro = useCallback(async () => {
    setLoading(true);
    try {
      const data = await api.getClusters(0);
      setMacroPayload(data);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadMacro();
  }, [loadMacro, totalNodes]);

  const handleExpandCluster = useCallback(
    async (cluster: ClusterNode, leaf = false) => {
      setLoading(true);
      try {
        const exp = await api.expandCluster(cluster.id, leaf);
        setStack((prev) => [...prev, exp]);
      } finally {
        setLoading(false);
      }
    },
    []
  );

  const handleStepUp = useCallback(() => {
    setStack((prev) => prev.slice(0, -1));
  }, []);

  const handleJumpBreadcrumb = useCallback((index: number) => {
    if (index < 0) {
      setStack([]);
    } else {
      setStack((prev) => prev.slice(0, index + 1));
    }
  }, []);

  const handleRenameWithAI = useCallback(async () => {
    setRenaming(true);
    try {
      const updated = await api.rebuildClusters({ use_llm: true });
      setMacroPayload(updated);
      setStack([]);
    } finally {
      setRenaming(false);
    }
  }, []);

  const currentExpanded = stack.length > 0 ? stack[stack.length - 1] : null;
  const showingLeaves =
    currentExpanded !== null && currentExpanded.nodes.length > 0;

  const activeClusters = useMemo(() => {
    if (currentExpanded && !showingLeaves) {
      return currentExpanded.child_clusters;
    }
    return macroPayload?.clusters ?? [];
  }, [currentExpanded, showingLeaves, macroPayload]);

  const activeClusterEdges = useMemo(() => {
    if (currentExpanded && !showingLeaves) {
      return currentExpanded.child_cluster_edges;
    }
    return macroPayload?.edges ?? [];
  }, [currentExpanded, showingLeaves, macroPayload]);

  const { flowNodes, flowEdges } = useMemo(() => {
    if (showingLeaves && currentExpanded) {
      const pos = layoutLeaves(currentExpanded.nodes, currentExpanded.edges);
      const nodes: Node[] = currentExpanded.nodes.map((c) => ({
        id: c.id,
        type: "leafCard",
        position: pos[c.id] || { x: 0, y: 0 },
        data: {
          concept: c,
          mastery: mastery[c.id] || "unknown",
          isKnowledgeFrontier: frontierSet.has(c.id),
          isSelected: selectedNodeId === c.id,
        },
      }));
      const edges: Edge[] = currentExpanded.edges.map((e) => ({
        id: `leaf-e-${e.source_id}-${e.target_id}`,
        source: e.source_id,
        target: e.target_id,
        style: {
          stroke: "#4b5563",
          strokeWidth: e.strength === "required" ? 1.6 : 1.1,
          strokeDasharray: e.strength === "recommended" ? "4 3" : undefined,
        },
        markerEnd: {
          type: MarkerType.ArrowClosed,
          color: "#4b5563",
          width: 13,
          height: 13,
        },
      }));
      return { flowNodes: nodes, flowEdges: edges };
    }

    const pos = layoutClustersByDepth(activeClusters, activeClusterEdges);
    const nodes: Node[] = activeClusters.map((c) => {
      let knownCount = 0;
      let familiarCount = 0;
      let frontierCount = 0;
      for (const nid of c.member_ids) {
        const m = mastery[nid] || "unknown";
        if (m === "known") knownCount += 1;
        else if (m === "familiar") familiarCount += 1;
        if (frontierSet.has(nid) && m !== "known") frontierCount += 1;
      }
      return {
        id: c.id,
        type: "clusterCard",
        position: pos[c.id] || { x: 0, y: 0 },
        data: {
          cluster: c,
          knownCount,
          familiarCount,
          frontierCount,
          onExpand: (cl: ClusterNode) => void handleExpandCluster(cl, false),
          onExpandLeaves: (cl: ClusterNode) => void handleExpandCluster(cl, true),
        },
      };
    });

    const edges: Edge[] = activeClusterEdges.map((e) => {
      const width = Math.min(4.2, 1.3 + Math.log2(e.edge_count + 1) * 0.85);
      const label =
        e.reverse_edge_count > 0
          ? `${e.edge_count}→ / ${e.reverse_edge_count}←`
          : `${e.edge_count}`;
      return {
        id: e.id,
        source: e.source_id,
        target: e.target_id,
        label,
        labelStyle: {
          fontSize: 10,
          fontWeight: 600,
          fill: "#374151",
        },
        labelBgStyle: {
          fill: "#ffffff",
          fillOpacity: 0.92,
          stroke: "#d1d5db",
          strokeWidth: 1,
        },
        labelBgPadding: [4, 2] as [number, number],
        labelBgBorderRadius: 2,
        style: {
          stroke: "#52525b",
          strokeWidth: width,
          opacity: 0.82,
        },
        markerEnd: {
          type: MarkerType.ArrowClosed,
          color: "#52525b",
          width: 14,
          height: 14,
        },
      };
    });

    return { flowNodes: nodes, flowEdges: edges };
  }, [
    showingLeaves,
    currentExpanded,
    activeClusters,
    activeClusterEdges,
    mastery,
    frontierSet,
    selectedNodeId,
    handleExpandCluster,
  ]);

  useEffect(() => {
    const timer = setTimeout(() => {
      fitView({ padding: 0.18, duration: 320 });
    }, 60);
    return () => clearTimeout(timer);
  }, [stack.length, currentExpanded?.cluster.id, showingLeaves, macroPayload, fitView]);

  const needsLlmNaming =
    macroPayload !== null &&
    macroPayload.llm_named_count < macroPayload.clusters.length;

  return (
    <div className="relative h-full w-full bg-[#f8f9fa]">
      {/* Top Hierarchical Navigation & View Mode Bar */}
      <div className="pointer-events-none absolute top-3 left-3 right-3 z-10 flex flex-wrap items-center justify-between gap-2">
        <div className="pointer-events-auto flex flex-wrap items-center gap-1.5 rounded border border-neutral-300 bg-white px-2 py-1.5 shadow-xs">
          {/* View Mode Switcher */}
          <div className="flex items-center rounded border border-neutral-300 bg-[#f8f9fa] p-0.5 text-xs">
            <button
              type="button"
              className="inline-flex items-center gap-1 rounded-[2px] bg-neutral-900 px-2 py-0.5 font-medium text-white"
            >
              <Layers className="h-3.5 w-3.5" /> Areas
            </button>
            <button
              type="button"
              onClick={onSwitchToFullDag}
              className="inline-flex items-center gap-1 rounded-[2px] px-2 py-0.5 font-medium text-neutral-700 hover:bg-neutral-200"
            >
              <Network className="h-3.5 w-3.5" /> Full DAG ({totalNodes})
            </button>
          </div>

          <span className="mx-1 text-neutral-300">|</span>

          {/* Breadcrumb Trail */}
          <nav className="flex flex-wrap items-center gap-1 text-xs">
            <button
              type="button"
              onClick={() => handleJumpBreadcrumb(-1)}
              className={`rounded px-1.5 py-0.5 font-medium ${
                stack.length === 0
                  ? "bg-neutral-100 font-bold text-neutral-950"
                  : "text-[#0645ad] hover:underline"
              }`}
            >
              All Knowledge ({macroPayload?.total_concepts ?? totalNodes})
            </button>
            {stack.map((item, idx) => (
              <span key={item.cluster.id} className="flex items-center gap-1">
                <ChevronRight className="h-3.5 w-3.5 text-neutral-400" />
                <button
                  type="button"
                  onClick={() => handleJumpBreadcrumb(idx)}
                  className={`rounded px-1.5 py-0.5 font-medium ${
                    idx === stack.length - 1
                      ? "bg-neutral-100 font-bold text-neutral-950"
                      : "text-[#0645ad] hover:underline"
                  }`}
                >
                  {item.cluster.title} ({item.cluster.node_count})
                </button>
              </span>
            ))}
          </nav>

          {stack.length > 0 && (
            <button
              type="button"
              onClick={handleStepUp}
              className="ml-1 inline-flex items-center gap-1 rounded border border-neutral-300 bg-white px-2 py-0.5 text-xs font-medium text-neutral-800 hover:bg-neutral-100"
            >
              <ArrowLeft className="h-3 w-3" /> Back
            </button>
          )}
        </div>

        <div className="pointer-events-auto flex items-center gap-2">
          {needsLlmNaming && (
            <button
              type="button"
              disabled={renaming}
              onClick={() => void handleRenameWithAI()}
              className="inline-flex items-center gap-1 rounded border border-[#0645ad] bg-white px-2.5 py-1 text-xs font-medium text-[#0645ad] hover:bg-blue-50 disabled:opacity-50"
            >
              {renaming ? (
                <Loader2 className="h-3.5 w-3.5 animate-spin" />
              ) : (
                <Sparkles className="h-3.5 w-3.5" />
              )}
              Name Areas with AI
            </button>
          )}
          <div className="hidden xl:flex items-center gap-2 rounded border border-neutral-300 bg-white px-3 py-1.5 text-[11px] text-neutral-600 shadow-xs">
            <span>
              Organic Leiden hierarchy · ordered by topological depth (Foundations → Frontier)
            </span>
          </div>
        </div>
      </div>

      {loading && (
        <div className="pointer-events-none absolute inset-0 z-20 flex items-center justify-center bg-white/40">
          <div className="flex items-center gap-2 rounded border border-neutral-300 bg-white px-3 py-1.5 text-xs font-medium text-neutral-800 shadow-xs">
            <Loader2 className="h-3.5 w-3.5 animate-spin" /> Loading hierarchy…
          </div>
        </div>
      )}

      <ReactFlow
        nodes={flowNodes}
        edges={flowEdges}
        nodeTypes={nodeTypes}
        onNodeClick={(_, node) => {
          if (showingLeaves) {
            onSelectConcept(node.id);
          }
        }}
        onNodeDoubleClick={(_, node) => {
          if (showingLeaves) {
            onOpenConceptPage(node.id);
          }
        }}
        minZoom={0.2}
        maxZoom={1.7}
        fitView
        proOptions={{ hideAttribution: true }}
      >
        <Background
          variant={BackgroundVariant.Dots}
          gap={20}
          size={1}
          color="#d1d5db"
        />
        <Controls position="bottom-right" />
        <MiniMap
          position="bottom-left"
          nodeColor={() => "#171717"}
          maskColor="rgba(248, 249, 250, 0.72)"
        />
      </ReactFlow>
    </div>
  );
}

export function ClusteredGraph(props: ClusteredGraphProps) {
  return (
    <ReactFlowProvider>
      <ClusteredGraphInner {...props} />
    </ReactFlowProvider>
  );
}
