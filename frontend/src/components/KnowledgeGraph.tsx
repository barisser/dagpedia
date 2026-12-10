import { useEffect, useMemo } from "react";
import { Layers } from "lucide-react";
import {
  Background,
  BackgroundVariant,
  Controls,
  Handle,
  MarkerType,
  MiniMap,
  Position,
  ReactFlow,
  useReactFlow,
  ReactFlowProvider,
  type Edge,
  type Node,
  type NodeProps,
} from "@xyflow/react";
import dagre from "@dagrejs/dagre";
import type {
  ConceptEdge,
  ConceptNode,
  LearningPath,
  MasteryStatus,
} from "../types/graph";

const NODE_WIDTH = 228;
const NODE_HEIGHT = 76;

interface ConceptCardData extends Record<string, unknown> {
  concept: ConceptNode;
  mastery: MasteryStatus;
  isKnowledgeFrontier: boolean;
  isSelected: boolean;
  isTarget: boolean;
  pathOrder?: number;
  dimmed: boolean;
}

function ConceptCardNode({ data }: NodeProps<Node<ConceptCardData>>) {
  const {
    concept,
    mastery,
    isKnowledgeFrontier,
    isSelected,
    isTarget,
    pathOrder,
    dimmed,
  } = data;

  let borderClass = "border-2 border-neutral-800 bg-white shadow-[0_1px_3px_rgba(0,0,0,0.12)]";
  let leftStripe = "border-l-[6px] border-l-neutral-700";

  if (mastery === "known") {
    borderClass = "border-2 border-emerald-800 bg-emerald-50/70 shadow-[0_1px_3px_rgba(0,0,0,0.12)]";
    leftStripe = "border-l-[6px] border-l-emerald-700";
  } else if (mastery === "familiar") {
    borderClass = "border-2 border-amber-700 bg-amber-50/70 shadow-[0_1px_3px_rgba(0,0,0,0.12)]";
    leftStripe = "border-l-[6px] border-l-amber-600";
  } else if (isKnowledgeFrontier) {
    borderClass = "border-2 border-[#0645ad] bg-white shadow-[0_1px_4px_rgba(6,69,173,0.18)]";
    leftStripe = "border-l-[6px] border-l-[#0645ad]";
  }

  if (isTarget) {
    borderClass = "border-[2.5px] border-neutral-950 bg-white shadow-md";
    leftStripe = "border-l-[6px] border-l-neutral-950";
  } else if (pathOrder !== undefined) {
    borderClass = "border-2 border-[#0645ad] bg-blue-50/50 shadow-[0_1px_4px_rgba(6,69,173,0.18)]";
    leftStripe = "border-l-[6px] border-l-[#0645ad]";
  }

  if (isSelected) {
    borderClass += " ring-2 ring-neutral-950 ring-offset-1";
  }

  return (
    <div
      className={`relative w-[228px] rounded-[3px] px-2.5 py-2 transition-opacity duration-150 cursor-pointer ${borderClass} ${leftStripe} ${
        dimmed ? "opacity-25 hover:opacity-85" : "opacity-100"
      }`}
    >
      <Handle
        type="target"
        position={Position.Left}
        className="!h-1.5 !w-1.5 !border-neutral-500 !bg-white"
      />

      {pathOrder !== undefined && (
        <div
          className={`absolute -top-2.5 -right-1.5 rounded-[2px] px-1.5 py-0.5 text-[9px] font-bold tracking-wider uppercase ${
            isTarget
              ? "bg-neutral-900 text-white"
              : "bg-[#0645ad] text-white"
          }`}
        >
          {isTarget ? `Goal #${pathOrder}` : `Step ${pathOrder}`}
        </div>
      )}

      {pathOrder === undefined && concept.satisfaction_status === "unsatisfied" && (
        <div className="absolute -top-2.5 right-1.5 rounded-[2px] border border-amber-700 bg-amber-50 px-1.5 py-0.2 text-[9px] font-bold uppercase tracking-wider text-amber-900">
          Unsatisfied
        </div>
      )}

      {pathOrder === undefined &&
        concept.satisfaction_status !== "unsatisfied" &&
        isKnowledgeFrontier &&
        mastery !== "known" && (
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

      <div className="mt-0.5 truncate font-wiki-serif text-[13px] font-bold text-neutral-900 leading-snug">
        {concept.title}
      </div>

      <div className="mt-1 flex items-center justify-between text-[10px] text-neutral-500">
        <span>Lv.{concept.difficulty} · {concept.estimated_hours}h</span>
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

const nodeTypes = { conceptCard: ConceptCardNode };

function layoutDag(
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

  concepts.forEach((c) => {
    g.setNode(c.id, { width: NODE_WIDTH, height: NODE_HEIGHT });
  });
  edges.forEach((e) => {
    if (g.hasNode(e.source_id) && g.hasNode(e.target_id)) {
      g.setEdge(e.source_id, e.target_id);
    }
  });

  dagre.layout(g);

  const positions: Record<string, { x: number; y: number }> = {};
  concepts.forEach((c) => {
    const pos = g.node(c.id);
    positions[c.id] = {
      x: (pos?.x ?? 0) - NODE_WIDTH / 2,
      y: (pos?.y ?? 0) - NODE_HEIGHT / 2,
    };
  });
  return positions;
}

interface KnowledgeGraphProps {
  concepts: ConceptNode[];
  edges: ConceptEdge[];
  domains: string[];
  activeDomain: string | null;
  onSelectDomain: (domain: string | null) => void;
  mastery: Record<string, MasteryStatus>;
  frontierIds: string[];
  selectedNodeId: string | null;
  onSelectNode: (nodeId: string) => void;
  onUnselect: () => void;
  onOpenConceptPage: (nodeId: string) => void;
  onSwitchToAreas?: () => void;
  learningPath: LearningPath | null;
}

function KnowledgeGraphInner({
  concepts,
  edges,
  domains,
  activeDomain,
  onSelectDomain,
  mastery,
  frontierIds,
  selectedNodeId,
  onSelectNode,
  onUnselect,
  onOpenConceptPage,
  onSwitchToAreas,
  learningPath,
}: KnowledgeGraphProps) {
  const { fitView } = useReactFlow();

  const frontierSet = useMemo(() => new Set(frontierIds), [frontierIds]);

  const pathStepMap = useMemo(() => {
    const m = new Map<string, number>();
    learningPath?.steps.forEach((s) => m.set(s.node.id, s.order));
    return m;
  }, [learningPath]);

  const pathKnownSet = useMemo(
    () => new Set(learningPath?.already_known_ids ?? []),
    [learningPath]
  );

  const targetSet = useMemo(
    () => new Set(learningPath?.target_ids ?? []),
    [learningPath]
  );

  const positions = useMemo(() => layoutDag(concepts, edges), [concepts, edges]);
  const hasActivePath = Boolean(learningPath && learningPath.target_ids.length > 0);

  const flowNodes: Node<ConceptCardData>[] = useMemo(() => {
    return concepts.map((c) => {
      const order = pathStepMap.get(c.id);
      const inCone = order !== undefined || pathKnownSet.has(c.id);
      return {
        id: c.id,
        type: "conceptCard",
        position: positions[c.id] || { x: 0, y: 0 },
        data: {
          concept: c,
          mastery: mastery[c.id] || "unknown",
          isKnowledgeFrontier: frontierSet.has(c.id),
          isSelected: selectedNodeId === c.id,
          isTarget: targetSet.has(c.id),
          pathOrder: order,
          dimmed: hasActivePath && !inCone,
        },
      };
    });
  }, [
    concepts,
    positions,
    mastery,
    frontierSet,
    selectedNodeId,
    targetSet,
    pathStepMap,
    pathKnownSet,
    hasActivePath,
  ]);

  const flowEdges: Edge[] = useMemo(() => {
    return edges.map((e) => {
      const srcInPath = pathStepMap.has(e.source_id);
      const tgtInPath = pathStepMap.has(e.target_id);
      const isPathEdge = srcInPath && tgtInPath;
      const isFrontierBridge = pathKnownSet.has(e.source_id) && tgtInPath;

      let stroke = "#6b7280";
      let strokeWidth = e.strength === "required" ? 1.5 : 1.1;
      let opacity = hasActivePath ? 0.14 : 0.78;
      let animated = false;

      if (isPathEdge) {
        stroke = "#0645ad";
        strokeWidth = 2.4;
        opacity = 1;
        animated = true;
      } else if (isFrontierBridge) {
        stroke = "#047857";
        strokeWidth = 2.0;
        opacity = 0.92;
      }

      return {
        id: `e-${e.source_id}-${e.target_id}`,
        source: e.source_id,
        target: e.target_id,
        animated,
        style: {
          stroke,
          strokeWidth,
          opacity,
          strokeDasharray:
            e.strength === "recommended" && !isPathEdge ? "4 3" : undefined,
        },
        markerEnd: {
          type: MarkerType.ArrowClosed,
          color: stroke,
          width: 13,
          height: 13,
        },
      };
    });
  }, [edges, pathStepMap, pathKnownSet, hasActivePath]);

  useEffect(() => {
    const timer = setTimeout(() => {
      if (learningPath && learningPath.steps.length > 0) {
        const ids = learningPath.steps.map((s) => ({ id: s.node.id }));
        fitView({ nodes: ids, padding: 0.28, duration: 400 });
      } else {
        fitView({ padding: 0.14, duration: 300 });
      }
    }, 60);
    return () => clearTimeout(timer);
  }, [learningPath?.target_ids.join(","), activeDomain, concepts.length, fitView]);

  return (
    <div className="relative h-full w-full bg-[#f8f9fa]">
      {/* Domain Filter Bar */}
      <div className="pointer-events-none absolute top-3 left-3 right-3 z-10 flex flex-wrap items-center justify-between gap-2">
        <div className="pointer-events-auto flex flex-wrap items-center gap-1 rounded border border-neutral-300 bg-white p-1 shadow-xs">
          {onSwitchToAreas && (
            <>
              <button
                onClick={onSwitchToAreas}
                className="inline-flex items-center gap-1 rounded-[3px] border border-neutral-300 bg-[#f8f9fa] px-2.5 py-1 text-xs font-medium text-neutral-800 hover:bg-neutral-900 hover:text-white transition"
              >
                <Layers className="h-3.5 w-3.5" /> Areas
              </button>
              <span className="mx-0.5 text-neutral-300">|</span>
            </>
          )}
          <button
            onClick={() => onSelectDomain(null)}
            className={`rounded-[3px] px-2.5 py-1 text-xs font-medium transition ${
              activeDomain === null
                ? "bg-neutral-900 text-white"
                : "text-neutral-700 hover:bg-neutral-100"
            }`}
          >
            All ({concepts.length})
          </button>
          {domains.map((d) => (
            <button
              key={d}
              onClick={() => onSelectDomain(activeDomain === d ? null : d)}
              className={`rounded-[3px] px-2.5 py-1 text-xs font-medium transition ${
                activeDomain === d
                  ? "bg-neutral-900 text-white"
                  : "text-neutral-700 hover:bg-neutral-100"
              }`}
            >
              {d}
            </button>
          ))}
        </div>

        {/* Academic Legend */}
        <div className="pointer-events-auto hidden xl:flex items-center gap-3 rounded border border-neutral-300 bg-white px-3 py-1.5 text-[11px] text-neutral-700 shadow-xs">
          <span className="flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-[1px] bg-emerald-700" /> Known
          </span>
          <span className="flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-[1px] bg-amber-600" /> Familiar
          </span>
          <span className="flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-[1px] bg-[#0645ad]" /> Frontier / Path
          </span>
          <span className="text-neutral-400">· Double-click any node for its article</span>
        </div>
      </div>

      <ReactFlow
        nodes={flowNodes}
        edges={flowEdges}
        nodeTypes={nodeTypes}
        onNodeClick={(_, node) => onSelectNode(node.id)}
        onNodeDoubleClick={(_, node) => onOpenConceptPage(node.id)}
        onPaneClick={onUnselect}
        minZoom={0.12}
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
            const d = n.data as ConceptCardData;
            if (d.isTarget) return "#171717";
            if (d.pathOrder !== undefined) return "#0645ad";
            if (d.mastery === "known") return "#047857";
            if (d.mastery === "familiar") return "#d97706";
            if (d.isKnowledgeFrontier) return "#2563eb";
            return "#cbd5e1";
          }}
          maskColor="rgba(248, 249, 250, 0.72)"
        />
      </ReactFlow>
    </div>
  );
}

export function KnowledgeGraph(props: KnowledgeGraphProps) {
  return (
    <ReactFlowProvider>
      <KnowledgeGraphInner {...props} />
    </ReactFlowProvider>
  );
}
