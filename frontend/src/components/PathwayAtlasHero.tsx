import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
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

const SPINE_W = 160;
const SPINE_H = 82;
const SIDE_W = 164;
const SIDE_H = 66;
const FOCUS_W = 296;
const FOCUS_H = 210;
const UNLOCK_W = 190;
const UNLOCK_H = 82;
const STAGE_H = 368;
const CENTER_Y = STAGE_H / 2;

function masteryDotColor(status: MasteryStatus, isFrontier: boolean): string {
  if (status === "known") return "bg-emerald-500";
  if (status === "familiar") return "bg-amber-400";
  if (isFrontier) return "bg-blue-600";
  return "bg-neutral-300";
}

function bezierPath(x1: number, y1: number, x2: number, y2: number): string {
  const dx = Math.max(26, (x2 - x1) * 0.5);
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

  const { positionedNodes, positionedEdges, stageWidth, focusCenterX } = useMemo(() => {
    if (!windowData) {
      return {
        positionedNodes: [] as PositionedNode[],
        positionedEdges: [] as PositionedEdge[],
        stageWidth: 1020,
        focusCenterX: 510,
      };
    }

    const nodes: PositionedNode[] = [];
    const edges: PositionedEdge[] = [];

    const spineList = windowData.spine.slice(-2);
    const sideList = windowData.side_prereqs.slice(0, 2);
    const unlockList = windowData.unlocks.slice(0, 3);

    const leftPad = windowData.hidden_earlier_steps > 0 ? 110 : 28;
    const spineGap = 30;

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

    const sideAnchorX =
      spinePositions.length > 0
        ? spinePositions[spinePositions.length - 1].x - 2
        : leftPad;
    const sideYSlots = sideList.length === 1 ? [34] : [26, STAGE_H - SIDE_H - 26];

    const sidePositions: PositionedNode[] = [];
    sideList.forEach((sideNode, idx) => {
      const pn: PositionedNode = {
        node: sideNode,
        role: "side",
        x: sideAnchorX,
        y: sideYSlots[idx] ?? 26,
        w: SIDE_W,
        h: SIDE_H,
      };
      nodes.push(pn);
      sidePositions.push(pn);
    });

    const focusX =
      spinePositions.length > 0
        ? cursorX + 10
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

    const unlockX = focusNodePos.x + focusNodePos.w + 46;
    const unlockSpacing = 20;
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
        : focusNodePos.x + focusNodePos.w + 206;

    return {
      positionedNodes: nodes,
      positionedEdges: edges,
      stageWidth: Math.max(960, rightEdge),
      focusCenterX: focusNodePos.x + focusNodePos.w / 2,
    };
  }, [windowData]);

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
    <div className="rounded-2xl border border-neutral-200/90 bg-white shadow-[0_8px_30px_rgba(15,23,42,0.04)] overflow-hidden">
      {/* Quiet Control Strip */}
      <div className="flex items-center justify-between gap-2 border-b border-neutral-100 bg-white px-5 py-2.5">
        <div className="flex items-center gap-1.5 overflow-x-auto min-w-0">
          <span className="mr-1.5 shrink-0 text-[11px] font-semibold uppercase tracking-[0.12em] text-neutral-400">
            Explore a pathway
          </span>
          <button
            onClick={() => {
              setActiveDomain("");
              void loadRandomSpotlight("");
            }}
            className={`shrink-0 rounded-full px-2.5 py-0.5 text-[11px] font-medium transition ${
              activeDomain === ""
                ? "bg-neutral-900 text-white"
                : "text-neutral-500 hover:bg-neutral-100 hover:text-neutral-900"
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
              className={`hidden sm:inline-block shrink-0 rounded-full px-2.5 py-0.5 text-[11px] font-medium transition ${
                activeDomain === d
                  ? "bg-neutral-900 text-white"
                  : "text-neutral-500 hover:bg-neutral-100 hover:text-neutral-900"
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
                ? "Biology"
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
              className="inline-flex items-center gap-1 whitespace-nowrap rounded-full border border-neutral-200 bg-white px-2.5 py-1 text-xs font-medium text-neutral-700 transition hover:border-neutral-400 hover:text-neutral-950"
            >
              <ArrowLeft className="h-3 w-3" /> Back
            </button>
          )}
          <button
            onClick={() => void loadRandomSpotlight()}
            disabled={loading}
            className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-full border border-neutral-200 bg-[#fafaf8] px-3 py-1 text-xs font-medium text-neutral-800 transition hover:border-neutral-400 hover:bg-white disabled:opacity-60"
          >
            {loading ? (
              <Loader2 className="h-3 w-3 animate-spin" />
            ) : (
              <Shuffle className="h-3 w-3 text-[#0645ad]" />
            )}
            Shuffle
          </button>
        </div>
      </div>

      {/* Airy Warm-Paper Architectural Dot-Grid Stage */}
      <div className="relative atlas-grid-bg">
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
            <div className="relative mx-auto h-full" style={{ width: `${stageWidth}px` }}>
              {/* Delicate SVG Cubic Bézier Connectors */}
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
                    markerWidth="5.5"
                    markerHeight="5.5"
                    orient="auto-start-reverse"
                  >
                    <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#404040" />
                  </marker>
                  <marker
                    id="atlas-arrow-accent"
                    viewBox="0 0 10 10"
                    refX="8.5"
                    refY="5"
                    markerWidth="5.5"
                    markerHeight="5.5"
                    orient="auto-start-reverse"
                  >
                    <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#0645ad" />
                  </marker>
                  <marker
                    id="atlas-arrow-muted"
                    viewBox="0 0 10 10"
                    refX="8.5"
                    refY="5"
                    markerWidth="5.5"
                    markerHeight="5.5"
                    orient="auto-start-reverse"
                  >
                    <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#9ca3af" />
                  </marker>
                </defs>

                {windowData.hidden_earlier_steps > 0 && windowData.spine.length > 0 && (
                  <line
                    x1={16}
                    y1={CENTER_Y}
                    x2={108}
                    y2={CENTER_Y}
                    stroke="#cbd5e1"
                    strokeWidth={1.5}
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
                    ? "#525252"
                    : edge.kind === "unlock"
                    ? "#737373"
                    : "#a3a3a3";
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
                        isHighlighted ? 2.2 : edge.kind === "spine" ? 1.75 : 1.25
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
                  title={`Walk backward into ${windowData.hidden_earlier_steps} deeper prerequisite concepts`}
                  style={{ left: 12, top: CENTER_Y - 15 }}
                  className="absolute z-10 inline-flex items-center gap-1 rounded-full border border-neutral-200 bg-white/95 px-2.5 py-1 text-[10px] font-medium text-neutral-500 shadow-2xs transition hover:border-neutral-400 hover:text-neutral-900"
                >
                  ← +{windowData.hidden_earlier_steps} earlier
                </button>
              )}

              {/* Positioned Pathway Cards */}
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
                          `${n.title}: ${windowData.total_ancestors} prerequisite concepts · ${windowData.total_descendants} downstream topics`
                        );
                      }}
                      onMouseLeave={() => {
                        setHoveredId(null);
                        setHoveredRationale(null);
                      }}
                      className="absolute z-20 flex flex-col justify-between rounded-xl border border-neutral-900/90 bg-white p-5 shadow-[0_12px_32px_rgba(15,23,42,0.09)]"
                    >
                      <div>
                        <div className="flex items-center justify-between gap-2 text-[10px] font-semibold uppercase tracking-[0.1em] text-neutral-400">
                          <span className="truncate text-[#0645ad]">
                            {n.subdomain || n.domain}
                          </span>
                          <span className="shrink-0 text-neutral-500">
                            Level {n.difficulty}
                          </span>
                        </div>

                        <button
                          onClick={() => onOpenArticle(n.id, n.id)}
                          className="mt-1.5 text-left font-wiki-serif text-[20px] font-semibold leading-snug text-neutral-950 transition hover:text-[#0645ad]"
                        >
                          {n.title}
                        </button>

                        <p className="mt-2 line-clamp-3 text-xs leading-relaxed text-neutral-600">
                          <FormattedNotation text={n.summary} />
                        </p>
                      </div>

                      <div className="mt-4 flex items-center justify-between border-t border-neutral-100 pt-3">
                        <button
                          onClick={() => onOpenArticle(n.id, n.id)}
                          className="inline-flex items-center gap-1.5 text-xs font-semibold text-neutral-950 hover:text-[#0645ad]"
                        >
                          <BookOpen className="h-3.5 w-3.5 text-[#0645ad]" />
                          Read Article
                        </button>
                        <button
                          onClick={() => onStartGuidedPath(n.id)}
                          className="inline-flex items-center gap-1 rounded-full bg-neutral-100 px-2.5 py-1 text-[11px] font-medium text-neutral-700 transition hover:bg-neutral-900 hover:text-white"
                        >
                          <Route className="h-3 w-3" />
                          Path ({windowData.total_ancestors + 1})
                        </button>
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
                      style={{ left: pn.x, top: pn.y, width: pn.w }}
                      className="absolute z-10"
                    >
                      <button
                        onClick={() => void pivotToNode(n.id)}
                        onMouseEnter={() => {
                          setHoveredId(n.id);
                          setHoveredRationale(
                            n.rationale
                              ? `${n.title} → ${n.rationale}`
                              : `Click to pivot pathway to ${n.title}`
                          );
                        }}
                        onMouseLeave={() => {
                          setHoveredId(null);
                          setHoveredRationale(null);
                        }}
                        style={{ minHeight: pn.h }}
                        className="group flex w-full flex-col justify-between rounded-xl border border-neutral-200 bg-white px-3.5 py-2.5 text-left shadow-2xs transition hover:-translate-y-0.5 hover:border-neutral-400 hover:shadow-md"
                      >
                        <div className="flex items-center justify-between gap-1 text-[10px] text-neutral-400">
                          <span className="font-medium">Lv.{n.difficulty}</span>
                          <span
                            className={`h-2 w-2 rounded-full ${masteryDotColor(st, isFr)}`}
                            title={`Status: ${st}`}
                          />
                        </div>
                        <div className="mt-1 line-clamp-2 font-wiki-serif text-[13px] font-semibold leading-snug text-neutral-900 group-hover:text-[#0645ad]">
                          {n.title}
                        </div>
                        <div className="mt-1.5 text-[10px] text-neutral-400">
                          {n.prereq_count} {n.prereq_count === 1 ? "prereq" : "prereqs"}
                        </div>
                      </button>

                      {alts.length > 0 && (
                        <div className="relative mt-1.5 flex justify-center">
                          <button
                            type="button"
                            onClick={(e) => {
                              e.stopPropagation();
                              setOpenBranchFor(isBranchOpen ? null : n.id);
                            }}
                            className="inline-flex items-center gap-1 rounded-full border border-neutral-200 bg-white/95 px-2 py-0.5 text-[10px] font-medium text-neutral-500 transition hover:border-[#0645ad] hover:text-[#0645ad]"
                          >
                            <GitBranch className="h-2.5 w-2.5" />+{alts.length} parallel
                          </button>

                          {isBranchOpen && (
                            <div className="absolute left-0 top-6 z-30 w-56 rounded-lg border border-neutral-200 bg-white p-1.5 shadow-xl">
                              <div className="px-2 py-1 text-[10px] font-semibold uppercase tracking-wider text-neutral-400">
                                Parallel prerequisites
                              </div>
                              {alts.map((alt) => (
                                <button
                                  key={alt.id}
                                  onClick={() => void pivotToNode(alt.id)}
                                  className="flex w-full items-center justify-between gap-2 rounded-md px-2 py-1.5 text-left text-xs text-neutral-800 hover:bg-[#fafaf8] hover:text-[#0645ad]"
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
                      className="group absolute z-10 flex flex-col justify-between rounded-xl border border-dashed border-neutral-300 bg-white/90 px-3 py-2 text-left transition hover:-translate-y-0.5 hover:border-solid hover:border-[#0645ad] hover:bg-white hover:shadow-sm"
                    >
                      <div className="flex items-center justify-between text-[10px] text-neutral-400">
                        <span>Also requires</span>
                        <span
                          className={`h-2 w-2 rounded-full ${masteryDotColor(st, isFr)}`}
                        />
                      </div>
                      <div className="mt-0.5 line-clamp-2 font-wiki-serif text-[12.5px] font-semibold leading-snug text-neutral-800 group-hover:text-[#0645ad]">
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
                    className="group absolute z-10 flex flex-col justify-between rounded-xl border border-neutral-200 bg-white px-3.5 py-2.5 text-left shadow-2xs transition hover:translate-x-0.5 hover:border-[#0645ad] hover:shadow-md"
                  >
                    <div className="flex items-center justify-between text-[10px] text-neutral-400">
                      <span className="font-medium text-[#0645ad]">
                        Unlocks · Lv.{n.difficulty}
                      </span>
                      <ArrowRight className="h-3 w-3 text-neutral-300 transition group-hover:translate-x-0.5 group-hover:text-[#0645ad]" />
                    </div>
                    <div className="mt-1 line-clamp-2 font-wiki-serif text-[13px] font-semibold leading-snug text-neutral-900 group-hover:text-[#0645ad]">
                      {n.title}
                    </div>
                    <div className="mt-1 text-[10px] text-neutral-400">
                      {n.unlock_count > 0
                        ? `${n.unlock_count} deeper ${n.unlock_count === 1 ? "topic" : "topics"} →`
                        : "Frontier leaf"}
                    </div>
                  </button>
                );
              })}

              {windowData.unlocks.length === 0 && focusNode && (
                <div
                  style={{
                    left: focusCenterX + FOCUS_W / 2 + 34,
                    top: CENTER_Y - 52,
                    width: 164,
                  }}
                  className="absolute z-10 rounded-xl border border-dashed border-neutral-300 bg-white/85 p-3.5 text-center"
                >
                  <Sparkles className="mx-auto h-4 w-4 text-[#0645ad]" />
                  <div className="mt-1 text-[11px] font-semibold text-neutral-800">
                    Frontier Edge
                  </div>
                  <p className="mt-0.5 text-[10px] text-neutral-500">
                    Research horizon of the DAG.
                  </p>
                  <button
                    onClick={() => onOpenBacktrack("")}
                    className="mt-2 rounded-full border border-neutral-200 bg-white px-2.5 py-0.5 text-[10px] font-medium text-[#0645ad] hover:border-[#0645ad]"
                  >
                    + Extend frontier
                  </button>
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Subtle Trail & Rationale Footer */}
      <div className="flex items-center justify-between gap-3 border-t border-neutral-100 bg-white px-5 py-2 text-[11px] text-neutral-500">
        <div className="flex min-w-0 flex-1 items-center gap-1.5 overflow-x-auto">
          {hoveredRationale ? (
            <span className="truncate text-neutral-700">{hoveredRationale}</span>
          ) : (
            <>
              <span className="shrink-0 text-[10px] font-semibold uppercase tracking-wider text-neutral-400">
                Trail
              </span>
              {trail.map((item, idx) => (
                <span key={`${item.id}-${idx}`} className="inline-flex shrink-0 items-center gap-1.5">
                  {idx > 0 && <span className="text-neutral-300">/</span>}
                  <button
                    onClick={() => void pivotToNode(item.id, false)}
                    className={
                      idx === trail.length - 1
                        ? "font-semibold text-neutral-900"
                        : "text-neutral-500 hover:text-[#0645ad]"
                    }
                  >
                    {item.title}
                  </button>
                </span>
              ))}
            </>
          )}
        </div>
        <span className="hidden md:inline shrink-0 text-[11px] text-neutral-400">
          Click any node to walk backward or forward
        </span>
      </div>
    </div>
  );
}
