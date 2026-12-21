import { useEffect, useMemo, useState } from "react";
import {
  Activity,
  ArrowRight,
  BookOpen,
  Clock,
  Compass,
  GraduationCap,
  Layers,
  Network,
  Route,
  Search,
  Sparkles,
} from "lucide-react";
import { api } from "../api/client";
import { FormattedNotation } from "../lib/formatNotation";
import { PathwayAtlasHero } from "./PathwayAtlasHero";
import type {
  ClusterGraphPayload,
  ConceptEdge,
  ConceptNode,
  LearnerProfile,
  MasteryStatus,
} from "../types/graph";

const FEATURED_TARGET_IDS = [
  "reasoning-distillation",
  "bivariate-bicycle-codes",
  "protein-ensemble-flow-matching",
  "fractional-chern-insulator",
  "dynamical-dark-energy-bao-constraints",
  "quintic-heavy-ball-block-b2",
];

interface HomeViewProps {
  nodes: ConceptNode[];
  edges: ConceptEdge[];
  domains: string[];
  profile: LearnerProfile | null;
  onOpenArticle: (nodeId: string, goalId?: string) => void;
  onStartGuidedPath: (targetId: string) => void;
  onOpenGraph: () => void;
  onOpenPipeline: () => void;
  onOpenDiagnostic: () => void;
  onOpenBacktrack: (keyword?: string) => void;
}

function computeAncestorCone(
  targetId: string,
  prereqsByNode: Map<string, string[]>
): Set<string> {
  const visited = new Set<string>();
  const stack = [targetId];
  while (stack.length > 0) {
    const curr = stack.pop()!;
    if (visited.has(curr)) continue;
    visited.add(curr);
    const ps = prereqsByNode.get(curr) || [];
    for (const p of ps) {
      if (!visited.has(p)) stack.push(p);
    }
  }
  return visited;
}

export function HomeView({
  nodes,
  edges,
  domains,
  profile,
  onOpenArticle,
  onStartGuidedPath,
  onOpenGraph,
  onOpenPipeline,
  onOpenDiagnostic,
  onOpenBacktrack,
}: HomeViewProps) {
  const [clustersPayload, setClustersPayload] = useState<ClusterGraphPayload | null>(null);
  const [heroQuery, setHeroQuery] = useState("");
  const [selectedDomain, setSelectedDomain] = useState<string>("All");
  const [expandedAreaId, setExpandedAreaId] = useState<string | null>(null);

  useEffect(() => {
    api
      .getClusters(0)
      .then(setClustersPayload)
      .catch(() => setClustersPayload(null));
  }, [nodes.length]);

  const mastery: Record<string, MasteryStatus> = profile?.mastery ?? {};

  const nodeMap = useMemo(() => {
    const m = new Map<string, ConceptNode>();
    nodes.forEach((n) => m.set(n.id, n));
    return m;
  }, [nodes]);

  const prereqsByNode = useMemo(() => {
    const m = new Map<string, string[]>();
    edges.forEach((e) => {
      const list = m.get(e.target_id) || [];
      list.push(e.source_id);
      m.set(e.target_id, list);
    });
    return m;
  }, [edges]);

  const featuredPaths = useMemo(() => {
    const chosen: ConceptNode[] = [];
    for (const id of FEATURED_TARGET_IDS) {
      const n = nodeMap.get(id);
      if (n) chosen.push(n);
    }
    if (chosen.length < 6) {
      const extras = nodes
        .filter((n) => n.is_frontier && !chosen.some((c) => c.id === n.id))
        .sort((a, b) => b.depth - a.depth);
      for (const ex of extras) {
        if (chosen.length >= 6) break;
        chosen.push(ex);
      }
    }

    return chosen.map((target) => {
      const cone = computeAncestorCone(target.id, prereqsByNode);
      let knownCount = 0;
      let hoursRemaining = 0;
      cone.forEach((cid) => {
        const st = mastery[cid] || "unknown";
        const cn = nodeMap.get(cid);
        if (st === "known") {
          knownCount += 1;
        } else if (cn) {
          hoursRemaining += st === "familiar" ? cn.estimated_hours * 0.45 : cn.estimated_hours;
        }
      });
      const total = cone.size;
      const pct = total > 0 ? Math.round((knownCount / total) * 100) : 0;
      return {
        node: target,
        totalSteps: total,
        knownCount,
        remainingCount: total - knownCount,
        hoursRemaining: Math.round(hoursRemaining),
        pct,
      };
    });
  }, [nodeMap, nodes, prereqsByNode, mastery]);

  const frontierNodes = useMemo(() => {
    const ids = profile?.frontier_ids ?? [];
    const list = ids
      .map((id) => nodeMap.get(id))
      .filter((n): n is ConceptNode => Boolean(n))
      .sort((a, b) => a.difficulty - b.difficulty || a.depth - b.depth);
    if (list.length > 0) return list.slice(0, 8);
    return nodes
      .filter((n) => n.difficulty <= 2)
      .sort((a, b) => a.depth - b.depth)
      .slice(0, 8);
  }, [profile?.frontier_ids, nodeMap, nodes]);

  const heroMatches = useMemo(() => {
    const q = heroQuery.trim().toLowerCase();
    if (q.length < 2) return [];
    return nodes
      .filter(
        (n) =>
          n.title.toLowerCase().includes(q) ||
          n.summary.toLowerCase().includes(q) ||
          n.domain.toLowerCase().includes(q) ||
          n.keywords.some((k) => k.toLowerCase().includes(q))
      )
      .slice(0, 6);
  }, [heroQuery, nodes]);

  const directoryNodes = useMemo(() => {
    const filtered =
      selectedDomain === "All"
        ? nodes
        : nodes.filter((n) => n.domain === selectedDomain);
    return [...filtered]
      .sort((a, b) => b.difficulty - a.difficulty || a.title.localeCompare(b.title))
      .slice(0, 18);
  }, [nodes, selectedDomain]);

  const totalKnown = profile?.stats.known ?? 0;
  const totalConcepts = nodes.length;

  return (
    <div className="flex-1 overflow-y-auto bg-white">
      {/* Editorial Hero + Stylized Infinite-Scale DAG Pathway Atlas */}
      <section className="border-b border-neutral-200 bg-gradient-to-b from-[#fafaf8] to-white">
        <div className="mx-auto max-w-6xl px-6 pt-8 pb-9 sm:px-10">
          {/* Clean Top Masthead Row */}
          <div className="flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
            <div className="max-w-2xl">
              <div className="inline-flex items-center gap-2 text-[11px] font-semibold uppercase tracking-[0.14em] text-neutral-500">
                <BookOpen className="h-3.5 w-3.5 text-[#0645ad]" />
                <span>
                  {totalConcepts} Atomic Articles · {edges.length} Verified Prerequisite Links
                </span>
              </div>
              <h1 className="mt-2 font-wiki-serif text-3xl font-semibold tracking-tight text-neutral-950 sm:text-[40px] sm:leading-[1.12]">
                An encyclopedia connected by prerequisite paths.
              </h1>
              <p className="mt-2.5 text-[15px] leading-relaxed text-neutral-600">
                Walk any branch of human knowledge backwards to its foundations or forward
                into frontier research. Every topic page assumes only its direct prerequisites.
              </p>
            </div>

            {/* Compact Search & Frontier Calibration Strip */}
            <div className="flex w-full flex-col gap-2.5 lg:w-[370px] shrink-0">
              <div className="relative">
                <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-neutral-400" />
                <input
                  type="text"
                  value={heroQuery}
                  onChange={(e) => setHeroQuery(e.target.value)}
                  placeholder="Jump to any topic or research goal..."
                  className="w-full rounded-[5px] border border-neutral-400 bg-white py-2 pl-9 pr-3 text-sm text-neutral-950 placeholder:text-neutral-400 shadow-2xs focus:border-neutral-950 focus:outline-none"
                />
                {heroQuery.trim().length >= 2 && (
                  <div className="absolute left-0 right-0 top-11 z-40 rounded border border-neutral-300 bg-white shadow-xl divide-y divide-neutral-200">
                    {heroMatches.map((m) => (
                      <div
                        key={m.id}
                        className="flex items-center justify-between gap-2 px-3 py-2 hover:bg-[#f8f9fa]"
                      >
                        <button
                          onClick={() => onOpenArticle(m.id, m.id)}
                          className="min-w-0 flex-1 text-left"
                        >
                          <div className="truncate font-wiki-serif text-sm font-bold text-[#0645ad] hover:underline">
                            {m.title}
                          </div>
                          <div className="truncate text-[11px] text-neutral-500">
                            {m.domain} · Lv.{m.difficulty}
                          </div>
                        </button>
                        <div className="flex shrink-0 items-center gap-1">
                          <button
                            onClick={() => onOpenArticle(m.id, m.id)}
                            className="rounded border border-neutral-900 bg-neutral-900 px-2 py-0.5 text-[11px] font-medium text-white hover:bg-neutral-700"
                          >
                            Read
                          </button>
                          <button
                            onClick={() => onStartGuidedPath(m.id)}
                            className="rounded border border-neutral-300 bg-white px-2 py-0.5 text-[11px] font-medium text-neutral-800 hover:bg-neutral-100"
                          >
                            Path
                          </button>
                        </div>
                      </div>
                    ))}
                    <button
                      onClick={() => onOpenBacktrack(heroQuery.trim())}
                      className="flex w-full items-center justify-between bg-[#f8f9fa] px-3 py-2 text-left text-xs font-medium text-[#0645ad] hover:bg-blue-50"
                    >
                      <span className="truncate">
                        Add &ldquo;{heroQuery.trim()}&rdquo; &amp; backtrack
                      </span>
                      <ArrowRight className="h-3.5 w-3.5 shrink-0" />
                    </button>
                  </div>
                )}
              </div>

              <div className="flex items-center justify-between gap-2 rounded-[5px] border border-neutral-200 bg-white px-3 py-2 text-xs">
                <div className="flex items-center gap-2 whitespace-nowrap">
                  <span className="font-semibold text-emerald-800">
                    {totalKnown}/{totalConcepts} known
                  </span>
                  <span className="text-neutral-300">·</span>
                  <span className="font-semibold text-[#0645ad]">
                    {profile?.stats.frontier_count ?? 0} ready
                  </span>
                </div>
                <div className="flex items-center gap-1.5 shrink-0">
                  <button
                    onClick={onOpenDiagnostic}
                    className="inline-flex items-center gap-1 whitespace-nowrap rounded border border-neutral-900 bg-neutral-900 px-2 py-0.5 text-[11px] font-medium text-white hover:bg-neutral-700"
                  >
                    <GraduationCap className="h-3 w-3" /> Calibrate
                  </button>
                  <button
                    onClick={onOpenGraph}
                    className="inline-flex items-center gap-1 whitespace-nowrap rounded border border-neutral-300 bg-white px-2 py-0.5 text-[11px] font-medium text-neutral-800 hover:bg-neutral-100"
                  >
                    <Network className="h-3 w-3" /> Full Map
                  </button>
                </div>
              </div>
            </div>
          </div>

          {/* Centerpiece: Stylized Navigable Infinite-DAG Pathway Atlas */}
          <div className="mt-7">
            <PathwayAtlasHero
              domains={domains}
              mastery={mastery}
              frontierIds={profile?.frontier_ids ?? []}
              onOpenArticle={onOpenArticle}
              onStartGuidedPath={onStartGuidedPath}
              onOpenBacktrack={onOpenBacktrack}
            />
          </div>
        </div>
      </section>

      <div className="mx-auto max-w-6xl space-y-14 px-6 py-10 sm:px-10 pb-24">
        {/* Section 1: Guided Frontier Curricula */}
        <section>
          <div className="flex flex-wrap items-end justify-between gap-2 border-b border-neutral-200 pb-2.5">
            <div>
              <div className="text-[10px] font-bold uppercase tracking-[0.14em] text-[#0645ad]">
                Curated Study Roadmaps
              </div>
              <h2 className="mt-0.5 font-wiki-serif text-2xl font-semibold text-neutral-950">
                Guided Frontier Curricula
              </h2>
            </div>
            <button
              onClick={() => onStartGuidedPath(featuredPaths[0]?.node.id || nodes[0]?.id)}
              className="inline-flex items-center gap-1 text-xs font-medium text-[#0645ad] hover:underline"
            >
              Open Path Studio <ArrowRight className="h-3.5 w-3.5" />
            </button>
          </div>

          <div className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
            {featuredPaths.map((fp) => (
              <div
                key={fp.node.id}
                className="flex flex-col justify-between rounded-[5px] border border-neutral-200 bg-white p-4.5 transition hover:border-neutral-900 hover:shadow-[0_4px_12px_rgba(15,23,42,0.06)]"
              >
                <div>
                  <div className="flex items-center justify-between gap-2 text-[11px] text-neutral-500">
                    <span className="truncate font-medium text-neutral-700">
                      {fp.node.subdomain || fp.node.domain}
                    </span>
                    <span className="shrink-0 rounded-full bg-neutral-100 px-2 py-0.5 text-[10px] font-semibold text-neutral-800">
                      {fp.totalSteps} topics
                    </span>
                  </div>
                  <button
                    onClick={() => onOpenArticle(fp.node.id, fp.node.id)}
                    className="mt-2 text-left font-wiki-serif text-[18px] font-bold leading-snug text-neutral-950 hover:text-[#0645ad] hover:underline"
                  >
                    {fp.node.title}
                  </button>
                  <p className="mt-1.5 line-clamp-2 text-xs leading-relaxed text-neutral-600">
                    <FormattedNotation text={fp.node.summary} />
                  </p>
                </div>

                <div className="mt-4 pt-3 border-t border-neutral-100">
                  <div className="flex items-center justify-between text-[11px] text-neutral-600">
                    <span>
                      <strong className="text-emerald-800">{fp.knownCount}</strong> / {fp.totalSteps} known
                    </span>
                    <span className="inline-flex items-center gap-1 text-neutral-500">
                      <Clock className="h-3 w-3" /> ~{fp.hoursRemaining}h left
                    </span>
                  </div>
                  <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-neutral-100">
                    <div
                      className="h-full bg-emerald-700 transition-all"
                      style={{ width: `${fp.pct}%` }}
                    />
                  </div>
                  <div className="mt-3 flex items-center gap-2">
                    <button
                      onClick={() => onStartGuidedPath(fp.node.id)}
                      className="inline-flex flex-1 items-center justify-center gap-1.5 rounded border border-neutral-900 bg-neutral-900 px-3 py-1.5 text-xs font-medium text-white hover:bg-neutral-700"
                    >
                      <Route className="h-3.5 w-3.5" /> Start Path
                    </button>
                    <button
                      onClick={() => onOpenArticle(fp.node.id, fp.node.id)}
                      className="inline-flex items-center justify-center rounded border border-neutral-300 bg-white px-3 py-1.5 text-xs font-medium text-neutral-800 hover:border-neutral-900"
                    >
                      Article
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Section 2: Ready on Your Frontier */}
        <section>
          <div className="flex flex-wrap items-end justify-between gap-2 border-b border-neutral-200 pb-2.5">
            <div>
              <div className="text-[10px] font-bold uppercase tracking-[0.14em] text-[#0645ad]">
                Personalized Next Steps
              </div>
              <h2 className="mt-0.5 font-wiki-serif text-2xl font-semibold text-neutral-950">
                Recommended Next Lessons
              </h2>
            </div>
            <button
              onClick={onOpenDiagnostic}
              className="inline-flex items-center gap-1 text-xs font-medium text-[#0645ad] hover:underline"
            >
              Calibrate what you know <ArrowRight className="h-3.5 w-3.5" />
            </button>
          </div>

          <div className="mt-5 grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-4">
            {frontierNodes.map((n) => (
              <button
                key={n.id}
                onClick={() => onOpenArticle(n.id, n.id)}
                className="group flex flex-col justify-between rounded-[5px] border border-neutral-200 border-l-[3px] border-l-[#0645ad] bg-white p-4 text-left transition hover:border-neutral-900 hover:bg-[#fafaf8]"
              >
                <div>
                  <div className="flex items-center justify-between text-[10px] font-semibold uppercase tracking-wider text-neutral-500">
                    <span className="truncate">{n.domain}</span>
                    <span>Lv.{n.difficulty}</span>
                  </div>
                  <div className="mt-1 font-wiki-serif text-[15px] font-bold leading-snug text-neutral-950 group-hover:text-[#0645ad]">
                    {n.title}
                  </div>
                  <p className="mt-1.5 line-clamp-2 text-xs leading-relaxed text-neutral-600">
                    <FormattedNotation text={n.summary} />
                  </p>
                </div>
                <div className="mt-3.5 flex items-center justify-between text-[11px] font-semibold text-[#0645ad]">
                  <span>Read lesson (~{n.estimated_hours}h)</span>
                  <ArrowRight className="h-3.5 w-3.5 transition group-hover:translate-x-0.5" />
                </div>
              </button>
            ))}
          </div>
        </section>

        {/* Section 3: Organic Knowledge Areas (Strict-DAG Leiden Index) */}
        {clustersPayload && clustersPayload.clusters.length > 0 && (
          <section>
            <div className="flex flex-wrap items-end justify-between gap-2 border-b border-neutral-200 pb-2.5">
              <div>
                <div className="text-[10px] font-bold uppercase tracking-[0.14em] text-[#0645ad]">
                  Organic Strict-DAG Clustering
                </div>
                <h2 className="mt-0.5 font-wiki-serif text-2xl font-semibold text-neutral-950">
                  Knowledge Areas ({clustersPayload.clusters.length})
                </h2>
              </div>
              <button
                onClick={onOpenGraph}
                className="inline-flex items-center gap-1 text-xs font-medium text-[#0645ad] hover:underline"
              >
                <Layers className="h-3.5 w-3.5" /> Explore Interactive Area Map
              </button>
            </div>

            <div className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
              {clustersPayload.clusters.map((area) => {
                const knownInArea = area.member_ids.filter(
                  (id) => mastery[id] === "known"
                ).length;
                const pct =
                  area.node_count > 0
                    ? Math.round((knownInArea / area.node_count) * 100)
                    : 0;
                const isExpanded = expandedAreaId === area.id;
                const previewMembers = area.member_ids
                  .map((id) => nodeMap.get(id))
                  .filter((n): n is ConceptNode => Boolean(n))
                  .sort((a, b) => b.difficulty - a.difficulty || a.title.localeCompare(b.title));
                const shownMembers = isExpanded
                  ? previewMembers
                  : previewMembers.slice(0, 4);

                return (
                  <div
                    key={area.id}
                    className="flex flex-col justify-between rounded-[5px] border border-neutral-200 bg-white p-4 transition hover:border-neutral-400"
                  >
                    <div>
                      <div className="flex items-center justify-between text-[10px] font-semibold uppercase tracking-wider text-neutral-500">
                        <span>
                          Lv.{area.min_difficulty}
                          {area.max_difficulty > area.min_difficulty
                            ? `–${area.max_difficulty}`
                            : ""}{" "}
                          · Depth {area.mean_depth}
                        </span>
                        <span>{area.node_count} articles</span>
                      </div>
                      <h3 className="mt-1 line-clamp-1 font-wiki-serif text-base font-bold text-neutral-950">
                        {area.title}
                      </h3>
                      <p className="mt-1 line-clamp-2 min-h-[2rem] text-xs leading-relaxed text-neutral-600">
                        {area.summary}
                      </p>

                      <div className="mt-2.5 flex items-center gap-2 text-[11px] text-neutral-600">
                        <div className="h-1 flex-1 overflow-hidden rounded-full bg-neutral-100">
                          <div
                            className="h-full bg-emerald-700"
                            style={{ width: `${pct}%` }}
                          />
                        </div>
                        <span className="tabular-nums">
                          {knownInArea}/{area.node_count}
                        </span>
                      </div>

                      <ul className="mt-3 space-y-1.5 border-t border-neutral-100 pt-2.5 text-xs">
                        {shownMembers.map((cn) => {
                          const st = mastery[cn.id] || "unknown";
                          return (
                            <li key={cn.id} className="flex items-center justify-between gap-2">
                              <button
                                onClick={() => onOpenArticle(cn.id, cn.id)}
                                className="truncate text-left text-[#0645ad] hover:underline"
                              >
                                {cn.title}
                              </button>
                              <span
                                className={`shrink-0 text-[10px] ${
                                  st === "known"
                                    ? "font-semibold text-emerald-700"
                                    : st === "familiar"
                                    ? "text-amber-700"
                                    : "text-neutral-400"
                                }`}
                              >
                                Lv.{cn.difficulty}
                              </span>
                            </li>
                          );
                        })}
                      </ul>
                    </div>

                    {previewMembers.length > 4 && (
                      <button
                        onClick={() =>
                          setExpandedAreaId(isExpanded ? null : area.id)
                        }
                        className="mt-3 text-left text-[11px] font-medium text-neutral-600 hover:text-neutral-950"
                      >
                        {isExpanded
                          ? "Show fewer articles"
                          : `Show all ${previewMembers.length} articles →`}
                      </button>
                    )}
                  </div>
                );
              })}
            </div>
          </section>
        )}

        {/* Section 4: Subject Index + Living Knowledge Pipeline */}
        <section className="grid grid-cols-1 gap-6 lg:grid-cols-3">
          <div className="lg:col-span-2">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-neutral-200 pb-2.5">
              <h2 className="font-wiki-serif text-xl font-semibold text-neutral-950">
                Encyclopedia Directory
              </h2>
              <div className="flex flex-wrap gap-1">
                {["All", ...domains].map((d) => (
                  <button
                    key={d}
                    onClick={() => setSelectedDomain(d)}
                    className={`rounded-full px-2.5 py-0.5 text-[11px] font-medium transition ${
                      selectedDomain === d
                        ? "bg-neutral-900 text-white"
                        : "bg-neutral-100 text-neutral-700 hover:bg-neutral-200"
                    }`}
                  >
                    {d}
                  </button>
                ))}
              </div>
            </div>

            <div className="mt-3 grid grid-cols-1 gap-x-6 gap-y-1.5 sm:grid-cols-2">
              {directoryNodes.map((n) => (
                <button
                  key={n.id}
                  onClick={() => onOpenArticle(n.id, n.id)}
                  className="flex items-baseline justify-between gap-2 border-b border-neutral-100 py-1.5 text-left text-xs hover:bg-[#fafaf8]"
                >
                  <span className="truncate font-medium text-[#0645ad] hover:underline">
                    {n.title}
                  </span>
                  <span className="shrink-0 text-[10px] text-neutral-500">
                    Lv.{n.difficulty} · {n.estimated_hours}h
                  </span>
                </button>
              ))}
            </div>
          </div>

          <div className="flex flex-col justify-between rounded-[5px] border border-neutral-200 bg-[#fafaf8] p-5">
            <div>
              <div className="inline-flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-neutral-700">
                <Activity className="h-3.5 w-3.5 text-[#0645ad]" />
                Ongoing Knowledge Pipeline
              </div>
              <h3 className="mt-2 font-wiki-serif text-lg font-bold text-neutral-950">
                Continuously Growing Atlas
              </h3>
              <p className="mt-1.5 text-xs leading-relaxed text-neutral-600">
                Automated processes poll live arXiv feeds, decompose new papers into
                atomic concepts, discover missing 1-step connections, and deepen thin
                monograph articles.
              </p>
              <ul className="mt-3.5 space-y-2 text-xs text-neutral-700">
                <li className="flex items-center gap-2">
                  <Sparkles className="h-3.5 w-3.5 text-[#0645ad]" />
                  Live arXiv category feeds across 7 domains
                </li>
                <li className="flex items-center gap-2">
                  <Compass className="h-3.5 w-3.5 text-[#0645ad]" />
                  Strict DAG connection discovery (zero cycles, leap ≤ 1)
                </li>
              </ul>
            </div>
            <button
              onClick={onOpenPipeline}
              className="mt-5 inline-flex w-full items-center justify-center gap-1.5 rounded border border-neutral-900 bg-neutral-900 py-2 text-xs font-medium text-white hover:bg-neutral-700"
            >
              Open Knowledge Pipeline <ArrowRight className="h-3.5 w-3.5" />
            </button>
          </div>
        </section>
      </div>
    </div>
  );
}
