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
  ArrowRight,
  ChevronRight,
  Eye,
  EyeOff,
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
  ExternalContextNode,
  MasteryStatus,
} from "../types/graph";

const CLUSTER_WIDTH = 286;
const CLUSTER_HEIGHT = 136;
const LEAF_WIDTH = 236;
const LEAF_HEIGHT = 82;
const PORTAL_WIDTH = 212;
const PORTAL_HEIGHT = 58;

interface ClusterCardData extends Record<string, unknown> {
  cluster: ClusterNode;
  knownCount: number;
  familiarCount: number;
  frontierCount: number;
  onExpand: (cluster: ClusterNode) => void;
}

function ClusterCardNode({ data }: NodeProps<Node<ClusterCardData>>) {
  const { cluster, knownCount, familiarCount, frontierCount, onExpand } = data;

  const pct =
    cluster.node_count > 0
      ? Math.round((knownCount / cluster.node_count) * 100)
      : 0;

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
          Area · Lv.{cluster.min_difficulty}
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
          Explore {cluster.node_count} concepts →
        </span>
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
  isHighlighted: boolean;
  dimmed: boolean;
}

function LeafConceptNode({ data }: NodeProps<Node<LeafCardData>>) {
  const {
    concept,
    mastery,
    isKnowledgeFrontier,
    isSelected,
    isHighlighted,
    dimmed,
  } = data;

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

  if (isHighlighted && !isSelected) {
    borderClass =
      "border-2 border-[#0645ad] bg-blue-50/50 shadow-[0_1px_4px_rgba(6,69,173,0.2)]";
    leftStripe = "border-l-[6px] border-l-[#0645ad]";
  }

  if (isSelected) {
    borderClass += " ring-2 ring-neutral-950 ring-offset-1";
  }

  const prereqCount = concept.prerequisite_ids.length;
  const unlockCount = concept.unlock_ids.length;

  return (
    <div
      className={`relative w-[236px] cursor-pointer rounded-[3px] px-2.5 py-2 transition-opacity duration-150 ${borderClass} ${leftStripe} ${
        dimmed ? "opacity-25 hover:opacity-85" : "opacity-100"
      }`}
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
        <span className="shrink-0 text-[9px] text-neutral-400">
          {prereqCount} in · {unlockCount} out
        </span>
      </div>
      <div className="mt-0.5 truncate font-wiki-serif text-[13px] font-bold leading-snug text-neutral-900">
        {concept.title}
      </div>
      <div className="mt-1 flex items-center justify-between text-[10px] text-neutral-500">
        <span>
          Lv.{concept.difficulty} · {concept.estimated_hours}h
        </span>
        <span
          className={`capitalize font-medium ${
            mastery === "known"
              ? "text-emerald-800"
              : mastery === "familiar"
              ? "text-amber-800"
              : "text-neutral-500"
          }`}
        >
          {mastery}
        </span>
      </div>
      <Handle
        type="source"
        position={Position.Right}
        className="!h-1.5 !w-1.5 !border-neutral-500 !bg-white"
      />
    </div>
  );
}

interface PortalCardData extends Record<string, unknown> {
  ext: ExternalContextNode;
  direction: "prereq" | "unlock";
  mastery: MasteryStatus;
  isHighlighted: boolean;
  dimmed: boolean;
  onJumpToArea: (areaId: string | null, conceptId: string) => void;
}

function ExternalPortalNode({ data }: NodeProps<Node<PortalCardData>>) {
  const { ext, direction, mastery, isHighlighted, dimmed, onJumpToArea } = data;
  const isPrereq = direction === "prereq";

  const dotColor =
    mastery === "known"
      ? "bg-emerald-700"
      : mastery === "familiar"
      ? "bg-amber-600"
      : "bg-neutral-400";

  return (
    <div
      onClick={(e) => {
        e.stopPropagation();
        onJumpToArea(ext.area_id, ext.node.id);
      }}
      title={`Jump to ${ext.area_title || "area"}: ${ext.node.title}`}
      className={`group relative w-[212px] cursor-pointer rounded-[3px] border border-dashed px-2.5 py-1.5 transition-all duration-150 ${
        isHighlighted
          ? "border-[#0645ad] bg-blue-50/70 shadow-xs"
          : "border-neutral-400 bg-neutral-50/95 hover:border-[#0645ad] hover:bg-white"
      } ${dimmed ? "opacity-25 hover:opacity-85" : "opacity-95"}`}
    >
      {!isPrereq && (
        <Handle
          type="target"
          position={Position.Left}
          className="!h-1.5 !w-1.5 !border-neutral-400 !bg-white"
        />
      )}

      <div className="flex items-center justify-between gap-1 text-[9px] font-semibold uppercase tracking-wider text-neutral-500">
        <span className="flex min-w-0 items-center gap-1 truncate">
          {isPrereq ? (
            <ArrowLeft className="h-2.5 w-2.5 shrink-0 text-[#0645ad]" />
          ) : (
            <ArrowRight className="h-2.5 w-2.5 shrink-0 text-emerald-700" />
          )}
          <span className="truncate">
            {isPrereq ? "From" : "Unlocks"}: {ext.area_title || ext.node.domain}
          </span>
        </span>
        <span className={`h-2 w-2 shrink-0 rounded-full ${dotColor}`} />
      </div>

      <div className="mt-0.5 truncate font-wiki-serif text-[12px] font-semibold text-neutral-800 group-hover:text-[#0645ad]">
        {ext.node.title}
      </div>

      {isPrereq && (
        <Handle
          type="source"
          position={Position.Right}
          className="!h-1.5 !w-1.5 !border-neutral-400 !bg-white"
        />
      )}
    </div>
  );
}

const nodeTypes = {
  clusterCard: ClusterCardNode,
  leafCard: LeafConceptNode,
  portalCard: ExternalPortalNode,
};

function layoutClustersByDepth(
  clusters: ClusterNode[],
  edges: ClusterEdge[]
): Record<string, { x: number; y: number }> {
  const g = new dagre.graphlib.Graph();
  g.setDefaultEdgeLabel(() => ({}));
  g.setGraph({
    rankdir: "LR",
    ranker: "network-simplex",
    nodesep: 38,
    ranksep: 110,
    marginx: 48,
    marginy: 48,
  });

  clusters.forEach((c) => {
    g.setNode(c.id, { width: CLUSTER_WIDTH, height: CLUSTER_HEIGHT });
  });
  edges.forEach((e) => {
    if (g.hasNode(e.source_id) && g.hasNode(e.target_id)) {
      g.setEdge(e.source_id, e.target_id);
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

function layoutAreaWithPortals(
  concepts: ConceptNode[],
  prereqPortals: ExternalContextNode[],
  unlockPortals: ExternalContextNode[],
  allEdges: ConceptEdge[]
): Record<string, { x: number; y: number }> {
  const g = new dagre.graphlib.Graph();
  g.setDefaultEdgeLabel(() => ({}));
  g.setGraph({
    rankdir: "LR",
    ranker: "network-simplex",
    nodesep: 28,
    ranksep: 96,
    edgesep: 18,
    marginx: 48,
    marginy: 48,
  });

  const dims: Record<string, { w: number; h: number }> = {};
  prereqPortals.forEach((p) => {
    g.setNode(p.node.id, { width: PORTAL_WIDTH, height: PORTAL_HEIGHT });
    dims[p.node.id] = { w: PORTAL_WIDTH, h: PORTAL_HEIGHT };
  });
  concepts.forEach((c) => {
    g.setNode(c.id, { width: LEAF_WIDTH, height: LEAF_HEIGHT });
    dims[c.id] = { w: LEAF_WIDTH, h: LEAF_HEIGHT };
  });
  unlockPortals.forEach((u) => {
    g.setNode(u.node.id, { width: PORTAL_WIDTH, height: PORTAL_HEIGHT });
    dims[u.node.id] = { w: PORTAL_WIDTH, h: PORTAL_HEIGHT };
  });

  allEdges.forEach((e) => {
    if (g.hasNode(e.source_id) && g.hasNode(e.target_id)) {
      g.setEdge(e.source_id, e.target_id);
    }
  });

  dagre.layout(g);
  const pos: Record<string, { x: number; y: number }> = {};
  Object.keys(dims).forEach((id) => {
    const p = g.node(id);
    const d = dims[id];
    pos[id] = {
      x: (p?.x ?? 0) - d.w / 2,
      y: (p?.y ?? 0) - d.h / 2,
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
  const [expandedArea, setExpandedArea] = useState<ClusterExpandPayload | null>(
    null
  );
  const [showPortals, setShowPortals] = useState(true);
  const [localFocusId, setLocalFocusId] = useState<string | null>(null);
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

  const handleOpenArea = useCallback(async (clusterId: string, focusConceptId?: string) => {
    setLoading(true);
    try {
      // Jump straight to the area's full concept DAG + external prerequisite/unlock portals
      const exp = await api.expandCluster(clusterId, true);
      setExpandedArea(exp);
      setLocalFocusId(focusConceptId ?? null);
    } finally {
      setLoading(false);
    }
  }, []);

  const handleJumpToArea = useCallback(
    (areaId: string | null, conceptId: string) => {
      onSelectConcept(conceptId);
      if (areaId) {
        void handleOpenArea(areaId, conceptId);
      }
    },
    [handleOpenArea, onSelectConcept]
  );

  const handleBackToAreas = useCallback(() => {
    setExpandedArea(null);
    setLocalFocusId(null);
  }, []);

  const handleRenameWithAI = useCallback(async () => {
    setRenaming(true);
    try {
      const updated = await api.rebuildClusters({ use_llm: true });
      setMacroPayload(updated);
      setExpandedArea(null);
      setLocalFocusId(null);
    } finally {
      setRenaming(false);
    }
  }, []);

  const activeFocusId = localFocusId || selectedNodeId;

  const { flowNodes, flowEdges, portalCount } = useMemo(() => {
    if (expandedArea) {
      const prereqPortals = showPortals
        ? expandedArea.external_prereq_nodes ?? []
        : [];
      const unlockPortals = showPortals
        ? expandedArea.external_unlock_nodes ?? []
        : [];
      const extEdges = showPortals ? expandedArea.external_edges ?? [] : [];
      const allEdges = [...expandedArea.edges, ...extEdges];

      // Compute visible ancestor + descendant highlight set when a concept is focused
      const focusedSet = new Set<string>();
      const focusedEdgeKeys = new Set<string>();
      const visibleIds = new Set<string>([
        ...expandedArea.nodes.map((n) => n.id),
        ...prereqPortals.map((p) => p.node.id),
        ...unlockPortals.map((u) => u.node.id),
      ]);

      if (activeFocusId && visibleIds.has(activeFocusId)) {
        focusedSet.add(activeFocusId);
        // Walk upstream (prerequisites)
        const upQueue = [activeFocusId];
        while (upQueue.length > 0) {
          const curr = upQueue.shift()!;
          for (const e of allEdges) {
            if (e.target_id === curr) {
              focusedEdgeKeys.add(`${e.source_id}->${e.target_id}`);
              if (!focusedSet.has(e.source_id)) {
                focusedSet.add(e.source_id);
                upQueue.push(e.source_id);
              }
            }
          }
        }
        // Walk downstream (unlocks)
        const downQueue = [activeFocusId];
        while (downQueue.length > 0) {
          const curr = downQueue.shift()!;
          for (const e of allEdges) {
            if (e.source_id === curr) {
              focusedEdgeKeys.add(`${e.source_id}->${e.target_id}`);
              if (!focusedSet.has(e.target_id)) {
                focusedSet.add(e.target_id);
                downQueue.push(e.target_id);
              }
            }
          }
        }
      }

      const hasFocus = focusedSet.size > 0;
      const pos = layoutAreaWithPortals(
        expandedArea.nodes,
        prereqPortals,
        unlockPortals,
        allEdges
      );

      const leafNodes: Node[] = expandedArea.nodes.map((c) => {
        const inFocus = focusedSet.has(c.id);
        return {
          id: c.id,
          type: "leafCard",
          position: pos[c.id] || { x: 0, y: 0 },
          data: {
            concept: c,
            mastery: mastery[c.id] || "unknown",
            isKnowledgeFrontier: frontierSet.has(c.id),
            isSelected: activeFocusId === c.id,
            isHighlighted: hasFocus && inFocus,
            dimmed: hasFocus && !inFocus,
          },
        };
      });

      const prereqPortalNodes: Node[] = prereqPortals.map((ext) => {
        const inFocus = focusedSet.has(ext.node.id);
        return {
          id: ext.node.id,
          type: "portalCard",
          position: pos[ext.node.id] || { x: 0, y: 0 },
          data: {
            ext,
            direction: "prereq" as const,
            mastery: mastery[ext.node.id] || "unknown",
            isHighlighted: hasFocus && inFocus,
            dimmed: hasFocus && !inFocus,
            onJumpToArea: handleJumpToArea,
          },
        };
      });

      const unlockPortalNodes: Node[] = unlockPortals.map((ext) => {
        const inFocus = focusedSet.has(ext.node.id);
        return {
          id: ext.node.id,
          type: "portalCard",
          position: pos[ext.node.id] || { x: 0, y: 0 },
          data: {
            ext,
            direction: "unlock" as const,
            mastery: mastery[ext.node.id] || "unknown",
            isHighlighted: hasFocus && inFocus,
            dimmed: hasFocus && !inFocus,
            onJumpToArea: handleJumpToArea,
          },
        };
      });

      const internalIds = new Set(expandedArea.nodes.map((n) => n.id));
      const renderedEdges: Edge[] = allEdges
        .filter((e) => visibleIds.has(e.source_id) && visibleIds.has(e.target_id))
        .map((e) => {
          const isExternal =
            !internalIds.has(e.source_id) || !internalIds.has(e.target_id);
          const edgeKey = `${e.source_id}->${e.target_id}`;
          const isFocusedEdge = focusedEdgeKeys.has(edgeKey);

          let stroke = isExternal ? "#94a3b8" : "#4b5563";
          let strokeWidth = isExternal ? 1.3 : e.strength === "required" ? 1.7 : 1.2;
          let opacity = hasFocus ? (isFocusedEdge ? 1 : 0.14) : isExternal ? 0.72 : 0.85;

          if (isFocusedEdge) {
            stroke = isExternal ? "#047857" : "#0645ad";
            strokeWidth = 2.3;
          }

          return {
            id: `area-e-${e.source_id}-${e.target_id}`,
            source: e.source_id,
            target: e.target_id,
            type: "default",
            animated: isFocusedEdge,
            style: {
              stroke,
              strokeWidth,
              opacity,
              strokeDasharray:
                isExternal || e.strength === "recommended" ? "5 4" : undefined,
            },
            markerEnd: {
              type: MarkerType.ArrowClosed,
              color: stroke,
              width: 13,
              height: 13,
            },
          };
        });

      const totalPortals =
        (expandedArea.external_prereq_nodes?.length ?? 0) +
        (expandedArea.external_unlock_nodes?.length ?? 0);

      return {
        flowNodes: [...prereqPortalNodes, ...leafNodes, ...unlockPortalNodes],
        flowEdges: renderedEdges,
        portalCount: totalPortals,
      };
    }

    const clusters = macroPayload?.clusters ?? [];
    const edges = macroPayload?.edges ?? [];
    const pos = layoutClustersByDepth(clusters, edges);
    const nodes: Node[] = clusters.map((c) => {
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
          onExpand: (cl: ClusterNode) => void handleOpenArea(cl.id),
        },
      };
    });

    const renderedEdges: Edge[] = edges.map((e) => {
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

    return { flowNodes: nodes, flowEdges: renderedEdges, portalCount: 0 };
  }, [
    expandedArea,
    showPortals,
    activeFocusId,
    macroPayload,
    mastery,
    frontierSet,
    handleOpenArea,
    handleJumpToArea,
  ]);

  useEffect(() => {
    const timer = setTimeout(() => {
      fitView({ padding: 0.16, duration: 300 });
    }, 60);
    return () => clearTimeout(timer);
  }, [expandedArea?.cluster.id, showPortals, macroPayload, fitView]);

  const needsLlmNaming =
    macroPayload !== null &&
    macroPayload.llm_named_count < macroPayload.clusters.length;

  return (
    <div className="relative h-full w-full bg-[#f8f9fa]">
      {/* Top Navigation & View Mode Bar */}
      <div className="pointer-events-none absolute top-3 left-3 right-3 z-10 flex flex-wrap items-center justify-between gap-2">
        <div className="pointer-events-auto flex flex-wrap items-center gap-1.5 rounded border border-neutral-300 bg-white px-2 py-1.5 shadow-xs">
          {/* View Mode Switcher */}
          <div className="flex items-center rounded border border-neutral-300 bg-[#f8f9fa] p-0.5 text-xs">
            <button
              type="button"
              onClick={handleBackToAreas}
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
              onClick={handleBackToAreas}
              className={`rounded px-1.5 py-0.5 font-medium ${
                !expandedArea
                  ? "bg-neutral-100 font-bold text-neutral-950"
                  : "text-[#0645ad] hover:underline"
              }`}
            >
              All Knowledge ({macroPayload?.total_concepts ?? totalNodes})
            </button>
            {expandedArea && (
              <span className="flex items-center gap-1">
                <ChevronRight className="h-3.5 w-3.5 text-neutral-400" />
                <span className="rounded bg-neutral-100 px-1.5 py-0.5 font-bold text-neutral-950">
                  {expandedArea.cluster.title} ({expandedArea.cluster.node_count})
                </span>
              </span>
            )}
          </nav>

          {expandedArea && (
            <>
              <button
                type="button"
                onClick={handleBackToAreas}
                className="ml-1 inline-flex items-center gap-1 rounded border border-neutral-300 bg-white px-2 py-0.5 text-xs font-medium text-neutral-800 hover:bg-neutral-100"
              >
                <ArrowLeft className="h-3 w-3" /> Back
              </button>

              {portalCount > 0 && (
                <button
                  type="button"
                  onClick={() => setShowPortals((prev) => !prev)}
                  title="Show or hide cross-area prerequisite and unlock portal nodes"
                  className={`inline-flex items-center gap-1 rounded border px-2 py-0.5 text-xs font-medium transition ${
                    showPortals
                      ? "border-[#0645ad]/40 bg-blue-50/70 text-[#0645ad]"
                      : "border-neutral-300 bg-white text-neutral-600 hover:bg-neutral-100"
                  }`}
                >
                  {showPortals ? (
                    <Eye className="h-3 w-3" />
                  ) : (
                    <EyeOff className="h-3 w-3" />
                  )}
                  Cross-area deps ({portalCount})
                </button>
              )}
            </>
          )}
        </div>

        <div className="pointer-events-auto flex items-center gap-2">
          {!expandedArea && needsLlmNaming && (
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
            {expandedArea ? (
              <span>
                Click any concept to trace dependencies · Dashed cards link to neighboring areas · Double-click for article
              </span>
            ) : (
              <span>
                Strict-DAG Leiden Areas · Click any area to explore its concept graph
              </span>
            )}
          </div>
        </div>
      </div>

      {loading && (
        <div className="pointer-events-none absolute inset-0 z-20 flex items-center justify-center bg-white/40">
          <div className="flex items-center gap-2 rounded border border-neutral-300 bg-white px-3 py-1.5 text-xs font-medium text-neutral-800 shadow-xs">
            <Loader2 className="h-3.5 w-3.5 animate-spin" /> Loading area…
          </div>
        </div>
      )}

      <ReactFlow
        nodes={flowNodes}
        edges={flowEdges}
        nodeTypes={nodeTypes}
        onNodeClick={(_, node) => {
          if (expandedArea && node.type === "leafCard") {
            setLocalFocusId(node.id);
            onSelectConcept(node.id);
          }
        }}
        onNodeDoubleClick={(_, node) => {
          if (expandedArea && node.type === "leafCard") {
            onOpenConceptPage(node.id);
          }
        }}
        onPaneClick={() => {
          if (expandedArea) {
            setLocalFocusId(null);
          }
        }}
        minZoom={0.18}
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
          nodeColor={(n) => {
            if (n.type === "portalCard") return "#94a3b8";
            if (n.type === "leafCard") {
              const d = n.data as LeafCardData;
              if (d.isSelected) return "#171717";
              if (d.mastery === "known") return "#047857";
              if (d.mastery === "familiar") return "#d97706";
              if (d.isKnowledgeFrontier) return "#0645ad";
              return "#52525b";
            }
            return "#171717";
          }}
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
