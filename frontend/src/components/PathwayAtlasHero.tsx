import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  Clock,
  Compass,
  GitBranch,
  Loader2,
  Route,
  Shuffle,
  Sparkles,
} from "lucide-react";
import { api } from "../api/client";
import { FormattedNotation } from "../lib/formatNotation";
import type {
  MasteryStatus,
  PathwayNodeSummary,
  PathwayWindow,
} from "../types/graph";

interface PathwayAtlasHeroProps {
  domains: string[];
  mastery: Record<string, MasteryStatus>;
  frontierIds: string[];
  onOpenArticle: (nodeId: string, goalId?: string) => void;
  onStartGuidedPath: (targetId: string) => void;
  onOpenBacktrack: (keyword?: string) => void;
}

interface PositionedNode {
  node: PathwayNodeSummary;
  role: "spine" | "side" | "focus" | "unlock";
  x: number;
  y: number;
  w: number;
  h: number;
}

interface PositionedEdge {
  id: string;
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  sourceId: string;
  targetId: string;
  kind: "spine" | "side" | "unlock";
  rationale?: string | null;
}

const SPINE_W = 158;
const SPINE_H = 82;
const SIDE_W = 162;
const SIDE_H = 66;
const FOCUS_W = 286;
const FOCUS_H = 216;
const UNLOCK_W = 188;
const UNLOCK_H = 84;
const STAGE_H = 380;
const CENTER_Y = STAGE_H / 2;

function masteryDotColor(status: MasteryStatus, isFrontier: boolean): string {
  if (status === "known") return "bg-emerald-600";
  if (status === "familiar") return "bg-amber-500";
  if (isFrontier) return "bg-[#0645ad]";
  return "bg-neutral-300";
}

function bezierPath(x1: number, y1: number, x2: number, y2: number): string {
  const dx = Math.max(28, (x2 - x1) * 0.52);
  return `M ${x1} ${y1} C ${x1 + dx} ${y1}, ${x2 - dx} ${y2}, ${x2} ${y2}`;
}

export function PathwayAtlasHero({
  domains,
  mastery,
  frontierIds,
  onOpenArticle,
  onStartGuidedPath,
  onOpenBacktrack,
}: PathwayAtlasHeroProps) {
  const [windowData, setWindowData] = useState<PathwayWindow | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeDomain, setActiveDomain] = useState<string>("");
  const [trail, setTrail] = useState<Array<{ id: string; title: string }>>([]);
  const [hoveredId, setHoveredId] = useState<string | null>(null);
  const [hoveredRationale, setHoveredRationale] = useState<string | null>(null);
  const [openBranchFor, setOpenBranchFor] = useState<string | null>(null);
  const seenSpotlightIdsRef = useRef<string[]>([]);
  const scrollContainerRef = useRef<HTMLDivElement>(null);

  const frontierSet = useMemo(() => new Set(frontierIds), [frontierIds]);

  const loadRandomSpotlight = useCallback(
    async (domainFilter?: string) => {
      setLoading(true);
      setOpenBranchFor(null);
      try {
        const chosenDomain = domainFilter !== undefined ? domainFilter : activeDomain;
        const data = await api.getRandomSpotlight({
          domain: chosenDomain || undefined,
          minDifficulty: chosenDomain === "High School Math" ? 1 : 3,
          exclude: seenSpotlightIdsRef.current.slice(-12),
          spineLen: 2,
        });
        seenSpotlightIdsRef.current.push(data.focus.id);
        setWindowData(data);
        setTrail([{ id: data.focus.id, title: data.focus.title }]);
      } catch {
        // Fallback retry without exclude filter
        try {
          const data = await api.getRandomSpotlight({ spineLen: 2 });
          setWindowData(data);
          setTrail([{ id: data.focus.id, title: data.focus.title }]);
        } catch {
          setWindowData(null);
        }
      } finally {
        setLoading(false);
      }
    },
    [activeDomain]
  );

  const pivotToNode = useCallback(async (nodeId: string, pushTrail = true) => {
    setLoading(true);
    setOpenBranchFor(null);
    setHoveredId(null);
    setHoveredRationale(null);
    try {
      const data = await api.getNodePathway(nodeId, 2);
      setWindowData(data);
      if (pushTrail) {
        setTrail((prev) => {
          const existingIdx = prev.findIndex((t) => t.id === data.focus.id);
          if (existingIdx >= 0) return prev.slice(0, existingIdx + 1);
          return [...prev.slice(-6), { id: data.focus.id, title: data.focus.title }];
        });
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadRandomSpotlight("");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Deterministic architectural layout for the bounded O(depth) pathway window
  const { positionedNodes, positionedEdges, stageWidth, focusCenterX } = useMemo(() => {
    if (!windowData) {
      return {
        positionedNodes: [] as PositionedNode[],
        positionedEdges: [] as PositionedEdge[],
        stageWidth: 1080,
        focusCenterX: 540,
      };
    }

    const nodes: PositionedNode[] = [];
    const edges: PositionedEdge[] = [];

    const spineList = windowData.spine.slice(-2); // Fits 100% inside 1060px desktop stage with zero clipping
    const sideList = windowData.side_prereqs.slice(0, 2); // Up to 2 converging side branches
    const unlockList = windowData.unlocks.slice(0, 3); // Up to 3 forward frontier branches

    const leftPad = windowData.hidden_earlier_steps > 0 ? 112 : 28;
    const spineGap = 30;

    // 1. Place spine nodes horizontally along center line
    let cursorX = leftPad;
    const spinePositions: PositionedNode[] = [];
    spineList.forEach((sn) => {
      const pn: PositionedNode = {
        node: sn,
        role: "spine",
        x: cursorX,
        y: CENTER_Y - SPINE_H / 2,
        w: SPINE_W,
        h: SPINE_H,
      };
      nodes.push(pn);
      spinePositions.push(pn);
      cursorX += SPINE_W + spineGap;
    });

    // Connect consecutive spine nodes
    for (let i = 0; i < spinePositions.length - 1; i++) {
      const a = spinePositions[i];
      const b = spinePositions[i + 1];
      edges.push({
        id: `sp-${a.node.id}-${b.node.id}`,
        x1: a.x + a.w,
        y1: a.y + a.h / 2,
        x2: b.x,
        y2: b.y + b.h / 2,
        sourceId: a.node.id,
        targetId: b.node.id,
        kind: "spine",
        rationale: a.node.rationale,
      });
    }

    // 2. Place converging side prerequisites above/below the immediate spine parent
    const sideAnchorX =
      spinePositions.length > 0
        ? spinePositions[spinePositions.length - 1].x - 4
        : leftPad;
    const sideYSlots = sideList.length === 1 ? [36] : [30, STAGE_H - SIDE_H - 30];

    const sidePositions: PositionedNode[] = [];
    sideList.forEach((sideNode, idx) => {
      const pn: PositionedNode = {
        node: sideNode,
        role: "side",
        x: sideAnchorX,
        y: sideYSlots[idx] ?? 30,
        w: SIDE_W,
        h: SIDE_H,
      };
      nodes.push(pn);
      sidePositions.push(pn);
    });

    // 3. Place Spotlight Focus Card
    const focusX =
      spinePositions.length > 0
        ? cursorX + 12
        : sidePositions.length > 0
        ? sideAnchorX + SIDE_W + 52
        : 90;
    const focusNodePos: PositionedNode = {
      node: windowData.focus,
      role: "focus",
      x: focusX,
      y: CENTER_Y - FOCUS_H / 2,
      w: FOCUS_W,
      h: FOCUS_H,
    };
    nodes.push(focusNodePos);

    // Connect last spine node -> Focus
    if (spinePositions.length > 0) {
      const lastSpine = spinePositions[spinePositions.length - 1];
      edges.push({
        id: `sp-focus-${lastSpine.node.id}`,
        x1: lastSpine.x + lastSpine.w,
        y1: lastSpine.y + lastSpine.h / 2,
        x2: focusNodePos.x,
        y2: focusNodePos.y + focusNodePos.h / 2,
        sourceId: lastSpine.node.id,
        targetId: focusNodePos.node.id,
        kind: "spine",
        rationale: lastSpine.node.rationale,
      });
    }

    // Connect side prerequisites -> Focus (curved converging Bézier arcs!)
    sidePositions.forEach((sp, idx) => {
      const targetAnchorY =
        idx === 0
          ? focusNodePos.y + focusNodePos.h * 0.28
          : focusNodePos.y + focusNodePos.h * 0.72;
      edges.push({
        id: `side-focus-${sp.node.id}`,
        x1: sp.x + sp.w,
        y1: sp.y + sp.h / 2,
        x2: focusNodePos.x,
        y2: targetAnchorY,
        sourceId: sp.node.id,
        targetId: focusNodePos.node.id,
        kind: "side",
        rationale: sp.node.rationale,
      });
    });

    // 4. Place Unlocked Frontier Nodes branching rightward from Focus
    const unlockX = focusNodePos.x + focusNodePos.w + 46;
    const unlockSpacing = 22;
    const totalUnlocksH =
      unlockList.length * UNLOCK_H +
      Math.max(0, unlockList.length - 1) * unlockSpacing;
    const unlockStartY = CENTER_Y - totalUnlocksH / 2;

    unlockList.forEach((uNode, idx) => {
      const uy = unlockStartY + idx * (UNLOCK_H + unlockSpacing);
      const pn: PositionedNode = {
        node: uNode,
        role: "unlock",
        x: unlockX,
        y: uy,
        w: UNLOCK_W,
        h: UNLOCK_H,
      };
      nodes.push(pn);

      const srcAnchorY =
        unlockList.length === 1
          ? focusNodePos.y + focusNodePos.h / 2
          : focusNodePos.y +
            focusNodePos.h * (0.28 + (idx / (unlockList.length - 1)) * 0.44);

      edges.push({
        id: `unlock-${uNode.id}`,
        x1: focusNodePos.x + focusNodePos.w,
        y1: srcAnchorY,
        x2: pn.x,
        y2: pn.y + pn.h / 2,
        sourceId: focusNodePos.node.id,
        targetId: pn.node.id,
        kind: "unlock",
        rationale: uNode.rationale,
      });
    });

    const rightEdge =
      unlockList.length > 0
        ? unlockX + UNLOCK_W + 24
        : focusNodePos.x + focusNodePos.w + 210;

    return {
      positionedNodes: nodes,
      positionedEdges: edges,
      stageWidth: Math.max(960, rightEdge),
      focusCenterX: focusNodePos.x + focusNodePos.w / 2,
    };
  }, [windowData]);

  // Smoothly keep the spotlight card comfortably centered in the scrollable stage
  useEffect(() => {
    const el = scrollContainerRef.current;
    if (!el || !windowData) return;
    const targetScroll = Math.max(0, focusCenterX - el.clientWidth * 0.54);
    el.scrollTo({ left: targetScroll, behavior: "smooth" });
  }, [focusCenterX, windowData]);

  const filterDomains = useMemo(() => {
    const preferred = [
      "Frontier Research",
      "Machine Learning",
      "Mathematics",
      "Physics",
      "Computer Science",
      "Computational Biology",
      "Astrophysics & Cosmology",
    ];
    return preferred.filter((d) => domains.includes(d));
  }, [domains]);

  const focusNode = windowData?.focus;

  return (
    <div className="rounded-[6px] border border-neutral-300 bg-white shadow-[0_2px_14px_rgba(15,23,42,0.05)] overflow-hidden">
      {/* Atlas Control Ribbon (strictly single-row on desktop) */}
      <div className="flex flex-wrap lg:flex-nowrap items-center justify-between gap-2 border-b border-neutral-200 bg-white px-4 py-2">
        <div className="flex items-center gap-1 overflow-x-auto min-w-0">
          <span className="mr-1 shrink-0 inline-flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-neutral-800">
            <Compass className="h-3.5 w-3.5 text-[#0645ad]" />
            Pathway Atlas
          </span>
          <button
            onClick={() => {
              setActiveDomain("");
              void loadRandomSpotlight("");
            }}
            className={`shrink-0 rounded-full px-2 py-0.5 text-[11px] font-medium transition ${
              activeDomain === ""
                ? "bg-neutral-900 text-white"
                : "bg-neutral-100 text-neutral-600 hover:bg-neutral-200 hover:text-neutral-950"
            }`}
          >
            All
          </button>
          {filterDomains.map((d) => (
            <button
              key={d}
              onClick={() => {
                setActiveDomain(d);
                void loadRandomSpotlight(d);
              }}
              className={`hidden sm:inline-block shrink-0 rounded-full px-2 py-0.5 text-[11px] font-medium transition ${
                activeDomain === d
                  ? "bg-neutral-900 text-white"
                  : "bg-neutral-100 text-neutral-600 hover:bg-neutral-200 hover:text-neutral-950"
              }`}
            >
              {d === "Frontier Research"
                ? "Frontier"
                : d === "Machine Learning"
                ? "ML"
                : d === "Computer Science"
                ? "CS"
                : d === "Mathematics"
                ? "Math"
                : d === "Astrophysics & Cosmology"
                ? "Cosmology"
                : d === "Computational Biology"
                ? "Bio"
                : d}
            </button>
          ))}
        </div>

        <div className="flex shrink-0 items-center gap-1.5">
          {trail.length > 1 && (
            <button
              onClick={() => {
                const prev = trail[trail.length - 2];
                setTrail((t) => t.slice(0, -1));
                void pivotToNode(prev.id, false);
              }}
              className="inline-flex items-center gap-1 whitespace-nowrap rounded border border-neutral-300 bg-white px-2.5 py-1 text-xs font-medium text-neutral-800 hover:border-neutral-900"
            >
              <ArrowLeft className="h-3.5 w-3.5" /> Step Back
            </button>
          )}
          <button
            onClick={() => void loadRandomSpotlight()}
            disabled={loading}
            className="inline-flex items-center gap-1.5 whitespace-nowrap rounded border border-neutral-900 bg-neutral-900 px-3 py-1 text-xs font-medium text-white transition hover:bg-neutral-700 disabled:opacity-60"
          >
            {loading ? (
              <Loader2 className="h-3.5 w-3.5 animate-spin" />
            ) : (
              <Shuffle className="h-3.5 w-3.5" />
            )}
            Shuffle Topic
          </button>
        </div>
      </div>

      {/* Stylized Architectural Dot-Grid Pathway Canvas */}
      <div className="relative atlas-grid-bg">
        {/* Left/Right soft edge vignettes hinting at infinite continuation */}
        <div className="pointer-events-none absolute inset-y-0 left-0 z-10 w-8 atlas-fade-left" />
        <div className="pointer-events-none absolute inset-y-0 right-0 z-10 w-8 atlas-fade-right" />

        <div
          ref={scrollContainerRef}
          className="relative overflow-x-auto overflow-y-hidden"
          style={{ height: `${STAGE_H}px` }}
        >
          {!windowData ? (
            <div className="flex h-full items-center justify-center text-xs text-neutral-500">
              <Loader2 className="mr-2 h-4 w-4 animate-spin" /> Charting pathway...
            </div>
          ) : (
            <div
              className="relative h-full"
              style={{ width: `${stageWidth}px` }}
            >
              {/* Crisp SVG Cubic Bézier Layer */}
              <svg
                width={stageWidth}
                height={STAGE_H}
                className="pointer-events-none absolute inset-0"
              >
                <defs>
                  <marker
                    id="atlas-arrow-spine"
                    viewBox="0 0 10 10"
                    refX="8.5"
                    refY="5"
                    markerWidth="6"
                    markerHeight="6"
                    orient="auto-start-reverse"
                  >
                    <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#171717" />
                  </marker>
                  <marker
                    id="atlas-arrow-accent"
                    viewBox="0 0 10 10"
                    refX="8.5"
                    refY="5"
                    markerWidth="6"
                    markerHeight="6"
                    orient="auto-start-reverse"
                  >
                    <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#0645ad" />
                  </marker>
                  <marker
                    id="atlas-arrow-muted"
                    viewBox="0 0 10 10"
                    refX="8.5"
                    refY="5"
                    markerWidth="6"
                    markerHeight="6"
                    orient="auto-start-reverse"
                  >
                    <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#737373" />
                  </marker>
                </defs>

                {/* Left infinite-horizon dashed lead-in line when deeper ancestors exist */}
                {windowData.hidden_earlier_steps > 0 && windowData.spine.length > 0 && (
                  <line
                    x1={16}
                    y1={CENTER_Y}
                    x2={110}
                    y2={CENTER_Y}
                    stroke="#a3a3a3"
                    strokeWidth={1.6}
                    strokeDasharray="4 4"
                  />
                )}

                {positionedEdges.map((edge) => {
                  const isHighlighted =
                    hoveredId !== null &&
                    (edge.sourceId === hoveredId || edge.targetId === hoveredId);
                  const stroke = isHighlighted
                    ? "#0645ad"
                    : edge.kind === "spine"
                    ? "#262626"
                    : edge.kind === "unlock"
                    ? "#525252"
                    : "#737373";
                  const marker = isHighlighted
                    ? "url(#atlas-arrow-accent)"
                    : edge.kind === "spine"
                    ? "url(#atlas-arrow-spine)"
                    : "url(#atlas-arrow-muted)";
                  return (
                    <path
                      key={edge.id}
                      d={bezierPath(edge.x1, edge.y1, edge.x2, edge.y2)}
                      fill="none"
                      stroke={stroke}
                      strokeWidth={
                        isHighlighted ? 2.4 : edge.kind === "spine" ? 2.0 : 1.35
                      }
                      strokeDasharray={edge.kind === "side" ? "4 3" : undefined}
                      markerEnd={marker}
                      className="transition-all duration-150"
                    />
                  );
                })}
              </svg>

              {/* Left Infinite Horizon Pill */}
              {windowData.hidden_earlier_steps > 0 && windowData.spine.length > 0 && (
                <button
                  onClick={() => void pivotToNode(windowData.spine[0].id)}
                  title={`Walk backward into ${windowData.hidden_earlier_steps} earlier foundational concepts`}
                  style={{
                    left: 14,
                    top: CENTER_Y - 18,
                  }}
                  className="absolute z-10 inline-flex items-center gap-1 rounded-full border border-neutral-300 bg-white/95 px-2.5 py-1 text-[10px] font-semibold text-neutral-600 shadow-2xs transition hover:border-neutral-900 hover:text-neutral-950"
                >
                  ← +{windowData.hidden_earlier_steps} deeper
                </button>
              )}

              {/* Positioned Cards */}
              {positionedNodes.map((pn) => {
                const n = pn.node;
                const st = mastery[n.id] || "unknown";
                const isFr = frontierSet.has(n.id);

                if (pn.role === "focus") {
                  return (
                    <div
                      key={n.id}
                      style={{
                        left: pn.x,
                        top: pn.y,
                        width: pn.w,
                        minHeight: pn.h,
                      }}
                      onMouseEnter={() => {
                        setHoveredId(n.id);
                        setHoveredRationale(
                          `Spotlight concept · ${windowData.total_ancestors} total prerequisites · ${windowData.total_descendants} downstream topics`
                        );
                      }}
                      onMouseLeave={() => {
                        setHoveredId(null);
                        setHoveredRationale(null);
                      }}
                      className="absolute z-20 flex flex-col justify-between rounded-[5px] border-2 border-neutral-950 bg-white p-4 shadow-[5px_5px_0px_rgba(23,23,23,0.12)]"
                    >
                      <div>
                        <div className="flex items-center justify-between gap-2 text-[10px] font-bold uppercase tracking-wider text-neutral-500">
                          <span className="truncate text-[#0645ad]">
                            {n.subdomain || n.domain}
                          </span>
                          <span className="shrink-0 rounded bg-neutral-950 px-1.5 py-0.5 text-[9px] text-white">
                            Lv.{n.difficulty}/5
                          </span>
                        </div>

                        <h2 className="mt-1.5 font-wiki-serif text-[19px] font-bold leading-snug text-neutral-950">
                          {n.title}
                        </h2>

                        <p className="mt-1.5 line-clamp-3 text-xs leading-relaxed text-neutral-600">
                          <FormattedNotation text={n.summary} />
                        </p>
                      </div>

                      <div className="mt-3 border-t border-neutral-200 pt-2.5">
                        <div className="flex items-center justify-between text-[11px] text-neutral-600">
                          <span>
                            <strong className="text-neutral-950">
                              {windowData.total_ancestors + 1}
                            </strong>{" "}
                            topics in path
                          </span>
                          <span className="inline-flex items-center gap-1">
                            <Clock className="h-3 w-3" /> ~
                            {Math.round(windowData.estimated_cone_hours)}h full cone
                          </span>
                        </div>

                        <div className="mt-2.5 flex gap-2">
                          <button
                            onClick={() => onOpenArticle(n.id, n.id)}
                            className="inline-flex flex-1 items-center justify-center gap-1.5 rounded border border-neutral-950 bg-neutral-950 px-2.5 py-1.5 text-xs font-semibold text-white transition hover:bg-neutral-800"
                          >
                            <BookOpen className="h-3.5 w-3.5" /> Read Article
                          </button>
                          <button
                            onClick={() => onStartGuidedPath(n.id)}
                            className="inline-flex flex-1 items-center justify-center gap-1 rounded border border-neutral-300 bg-[#f8f9fa] px-2.5 py-1.5 text-xs font-semibold text-neutral-900 transition hover:border-neutral-900 hover:bg-white"
                          >
                            <Route className="h-3.5 w-3.5" /> Study Path
                          </button>
                        </div>
                      </div>
                    </div>
                  );
                }

                if (pn.role === "spine") {
                  const alts = windowData.alternate_branches[n.id] || [];
                  const isBranchOpen = openBranchFor === n.id;

                  return (
                    <div
                      key={n.id}
                      style={{
                        left: pn.x,
                        top: pn.y,
                        width: pn.w,
                      }}
                      className="absolute z-10"
                    >
                      <button
                        onClick={() => void pivotToNode(n.id)}
                        onMouseEnter={() => {
                          setHoveredId(n.id);
                          setHoveredRationale(
                            n.rationale
                              ? `${n.title} → ${n.rationale}`
                              : `Click to pivot pathway onto ${n.title}`
                          );
                        }}
                        onMouseLeave={() => {
                          setHoveredId(null);
                          setHoveredRationale(null);
                        }}
                        style={{ minHeight: pn.h }}
                        className="group flex w-full flex-col justify-between rounded-[4px] border border-neutral-400 bg-white px-3 py-2 text-left shadow-[2px_2px_0px_rgba(23,23,23,0.06)] transition hover:-translate-y-0.5 hover:border-neutral-950 hover:shadow-[3px_3px_0px_rgba(6,69,173,0.14)]"
                      >
                        <div className="flex items-center justify-between gap-1 text-[10px] text-neutral-500">
                          <span className="font-semibold">Lv.{n.difficulty}</span>
                          <span
                            className={`h-2 w-2 rounded-full ${masteryDotColor(st, isFr)}`}
                            title={`Status: ${st}`}
                          />
                        </div>
                        <div className="mt-0.5 line-clamp-2 font-wiki-serif text-[12.5px] font-bold leading-snug text-neutral-900 group-hover:text-[#0645ad]">
                          {n.title}
                        </div>
                        <div className="mt-1 flex items-center justify-between text-[10px] text-neutral-400">
                          <span>{n.prereq_count} in</span>
                          <span>{n.unlock_count} out</span>
                        </div>
                      </button>

                      {alts.length > 0 && (
                        <div className="relative mt-1 flex justify-center">
                          <button
                            type="button"
                            onClick={(e) => {
                              e.stopPropagation();
                              setOpenBranchFor(isBranchOpen ? null : n.id);
                            }}
                            className="inline-flex items-center gap-1 rounded-full border border-neutral-300 bg-white px-2 py-0.5 text-[10px] font-medium text-neutral-600 hover:border-[#0645ad] hover:text-[#0645ad]"
                          >
                            <GitBranch className="h-2.5 w-2.5" />+{alts.length} parallel
                          </button>

                          {isBranchOpen && (
                            <div className="absolute left-0 top-6 z-30 w-56 rounded border border-neutral-300 bg-white p-1.5 shadow-xl">
                              <div className="px-2 py-1 text-[10px] font-bold uppercase tracking-wider text-neutral-500">
                                Parallel prerequisites
                              </div>
                              {alts.map((alt) => (
                                <button
                                  key={alt.id}
                                  onClick={() => void pivotToNode(alt.id)}
                                  className="flex w-full items-center justify-between gap-2 rounded px-2 py-1.5 text-left text-xs text-neutral-800 hover:bg-[#f8f9fa] hover:text-[#0645ad]"
                                >
                                  <span className="truncate font-medium">
                                    {alt.title}
                                  </span>
                                  <span className="shrink-0 text-[10px] text-neutral-400">
                                    Lv.{alt.difficulty}
                                  </span>
                                </button>
                              ))}
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  );
                }

                if (pn.role === "side") {
                  return (
                    <button
                      key={n.id}
                      onClick={() => void pivotToNode(n.id)}
                      onMouseEnter={() => {
                        setHoveredId(n.id);
                        setHoveredRationale(
                          n.rationale
                            ? `${n.title} → ${n.rationale}`
                            : `Parallel prerequisite: ${n.title}`
                        );
                      }}
                      onMouseLeave={() => {
                        setHoveredId(null);
                        setHoveredRationale(null);
                      }}
                      style={{
                        left: pn.x,
                        top: pn.y,
                        width: pn.w,
                        minHeight: pn.h,
                      }}
                      className="group absolute z-10 flex flex-col justify-between rounded-[4px] border border-dashed border-neutral-400 bg-white/95 px-2.5 py-2 text-left transition hover:-translate-y-0.5 hover:border-solid hover:border-[#0645ad]"
                    >
                      <div className="flex items-center justify-between text-[10px] text-neutral-500">
                        <span className="uppercase tracking-wider">Also needs</span>
                        <span
                          className={`h-2 w-2 rounded-full ${masteryDotColor(st, isFr)}`}
                        />
                      </div>
                      <div className="mt-0.5 line-clamp-2 font-wiki-serif text-[12px] font-bold leading-snug text-neutral-800 group-hover:text-[#0645ad]">
                        {n.title}
                      </div>
                    </button>
                  );
                }

                // role === "unlock"
                return (
                  <button
                    key={n.id}
                    onClick={() => void pivotToNode(n.id)}
                    onMouseEnter={() => {
                      setHoveredId(n.id);
                      setHoveredRationale(
                        n.rationale
                          ? `Unlocks ${n.title}: ${n.rationale}`
                          : `Click to walk forward to ${n.title}`
                      );
                    }}
                    onMouseLeave={() => {
                      setHoveredId(null);
                      setHoveredRationale(null);
                    }}
                    style={{
                      left: pn.x,
                      top: pn.y,
                      width: pn.w,
                      minHeight: pn.h,
                    }}
                    className="group absolute z-10 flex flex-col justify-between rounded-[4px] border border-neutral-300 border-l-[3px] border-l-[#0645ad] bg-white px-3 py-2 text-left shadow-[2px_2px_0px_rgba(6,69,173,0.06)] transition hover:translate-x-0.5 hover:border-neutral-950"
                  >
                    <div className="flex items-center justify-between text-[10px] text-neutral-500">
                      <span className="font-semibold text-[#0645ad]">
                        Unlocks · Lv.{n.difficulty}
                      </span>
                      <ArrowRight className="h-3 w-3 text-neutral-400 transition group-hover:translate-x-0.5 group-hover:text-neutral-900" />
                    </div>
                    <div className="mt-0.5 line-clamp-2 font-wiki-serif text-[12.5px] font-bold leading-snug text-neutral-950 group-hover:text-[#0645ad]">
                      {n.title}
                    </div>
                    <div className="mt-1 text-[10px] text-neutral-500">
                      {n.unlock_count > 0
                        ? `Leads to ${n.unlock_count} deeper →`
                        : "Frontier research leaf"}
                    </div>
                  </button>
                );
              })}

              {/* Right Frontier Horizon Card when Spotlight is a true frontier leaf */}
              {windowData.unlocks.length === 0 && focusNode && (
                <div
                  style={{
                    left: focusCenterX + FOCUS_W / 2 + 36,
                    top: CENTER_Y - 54,
                    width: 170,
                  }}
                  className="absolute z-10 rounded-[4px] border border-dashed border-neutral-300 bg-white/90 p-3 text-center"
                >
                  <Sparkles className="mx-auto h-4 w-4 text-[#0645ad]" />
                  <div className="mt-1 text-[11px] font-bold text-neutral-800">
                    Frontier Horizon
                  </div>
                  <p className="mt-0.5 text-[10px] leading-snug text-neutral-500">
                    Current edge of the DAG.
                  </p>
                  <button
                    onClick={() => onOpenBacktrack("")}
                    className="mt-2 rounded border border-neutral-300 bg-white px-2 py-0.5 text-[10px] font-semibold text-[#0645ad] hover:border-[#0645ad]"
                  >
                    + Extend Frontier
                  </button>
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Bottom Caption & Exploration Trail Bar */}
      <div className="flex flex-wrap items-center justify-between gap-2 border-t border-neutral-200 bg-[#f8f9fa] px-4 py-2 text-[11px]">
        <div className="flex min-w-0 flex-1 items-center gap-1.5 overflow-x-auto text-neutral-600">
          {hoveredRationale ? (
            <span className="truncate font-medium text-neutral-900">
              {hoveredRationale}
            </span>
          ) : (
            <>
              <span className="shrink-0 font-semibold uppercase tracking-wider text-neutral-500">
                Trail:
              </span>
              {trail.map((item, idx) => (
                <span key={`${item.id}-${idx}`} className="inline-flex shrink-0 items-center gap-1">
                  {idx > 0 && <span className="text-neutral-400">→</span>}
                  <button
                    onClick={() => void pivotToNode(item.id, false)}
                    className={
                      idx === trail.length - 1
                        ? "font-bold text-neutral-950"
                        : "text-[#0645ad] hover:underline"
                    }
                  >
                    {item.title}
                  </button>
                </span>
              ))}
            </>
          )}
        </div>
        <div className="shrink-0 text-[10px] text-neutral-500">
          Click any prerequisite or unlock card to walk infinitely across the DAG
        </div>
      </div>
    </div>
  );
}
