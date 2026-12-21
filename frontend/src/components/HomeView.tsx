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

  // Featured frontier paths with live readiness computed locally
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

  // User's immediate Knowledge Frontier ("Ready to Study Now")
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

  // Live instant filter results for the Hero search input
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

  // Browse directory by domain (quick encyclopedia table)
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
  const overallPct =
    totalConcepts > 0 ? Math.round((totalKnown / totalConcepts) * 100) : 0;

  return (
    <div className="flex-1 overflow-y-auto bg-white">
      {/* Masthead / Editorial Hero */}
      <section className="border-b border-neutral-200 bg-[#f8f9fa]">
        <div className="mx-auto max-w-6xl px-6 py-10 sm:px-10">
          <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
            <div className="max-w-2xl">
              <div className="inline-flex items-center gap-1.5 rounded-full border border-neutral-300 bg-white px-2.5 py-0.5 text-[11px] font-semibold uppercase tracking-wider text-neutral-700">
                <BookOpen className="h-3 w-3 text-[#0645ad]" />
                {totalConcepts} Atomic Articles · {edges.length} Prerequisite Links
              </div>
              <h1 className="mt-3 font-wiki-serif text-3xl font-normal tracking-tight text-neutral-950 sm:text-4xl">
                Read any frontier topic with the exact path to understand it.
              </h1>
              <p className="mt-2.5 text-[15px] leading-relaxed text-neutral-600">
                Every article on DAGpedia assumes only its immediate prerequisites.
                Pick a research concept, calibrate what you know, and study step-by-step
                from your personal knowledge frontier.
              </p>

              {/* Hero Goal Search */}
              <div className="relative mt-5 max-w-xl">
                <div className="relative flex items-center">
                  <Search className="pointer-events-none absolute left-3.5 h-4 w-4 text-neutral-500" />
                  <input
                    type="text"
                    value={heroQuery}
                    onChange={(e) => setHeroQuery(e.target.value)}
                    placeholder="What do you want to understand? (e.g., Bivariate Bicycle Codes, FLRW, GRPO...)"
                    className="w-full rounded border-2 border-neutral-900 bg-white py-2.5 pl-10 pr-4 text-sm text-neutral-950 placeholder:text-neutral-500 shadow-[2px_2px_0px_rgba(23,23,23,0.1)] focus:outline-none"
                  />
                </div>

                {heroQuery.trim().length >= 2 && (
                  <div className="absolute left-0 right-0 top-12 z-30 rounded border border-neutral-300 bg-white shadow-xl divide-y divide-neutral-200">
                    {heroMatches.map((m) => (
                      <div
                        key={m.id}
                        className="flex items-center justify-between gap-3 px-3.5 py-2.5 hover:bg-[#f8f9fa]"
                      >
                        <button
                          onClick={() => onOpenArticle(m.id, m.id)}
                          className="min-w-0 flex-1 text-left"
                        >
                          <div className="font-wiki-serif text-sm font-bold text-[#0645ad] hover:underline">
                            {m.title}
                          </div>
                          <div className="line-clamp-1 text-xs text-neutral-600">
                            {m.summary}
                          </div>
                        </button>
                        <div className="flex shrink-0 items-center gap-1.5">
                          <button
                            onClick={() => onOpenArticle(m.id, m.id)}
                            className="rounded border border-neutral-900 bg-neutral-900 px-2.5 py-1 text-xs font-medium text-white hover:bg-neutral-700"
                          >
                            Read Article
                          </button>
                          <button
                            onClick={() => onStartGuidedPath(m.id)}
                            className="rounded border border-neutral-300 bg-white px-2.5 py-1 text-xs font-medium text-neutral-800 hover:bg-neutral-100"
                          >
                            Study Path
                          </button>
                        </div>
                      </div>
                    ))}
                    <button
                      onClick={() => onOpenBacktrack(heroQuery.trim())}
                      className="flex w-full items-center justify-between bg-[#f8f9fa] px-3.5 py-2.5 text-left text-xs font-medium text-[#0645ad] hover:bg-blue-50"
                    >
                      <span>
                        Not in DAGpedia yet? Add &ldquo;{heroQuery.trim()}&rdquo; and backtrack prerequisites
                      </span>
                      <ArrowRight className="h-3.5 w-3.5 shrink-0" />
                    </button>
                  </div>
                )}
              </div>
            </div>

            {/* Right: Personal Knowledge Snapshot Card */}
            <div className="w-full lg:w-72 shrink-0 rounded border border-neutral-300 bg-white p-4">
              <div className="flex items-center justify-between text-xs">
                <span className="font-bold uppercase tracking-wider text-neutral-600">
                  Your Knowledge Frontier
                </span>
                <span className="font-bold text-neutral-950">{overallPct}%</span>
              </div>
              <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-neutral-200">
                <div
                  className="h-full bg-emerald-700 transition-all duration-300"
                  style={{ width: `${overallPct}%` }}
                />
              </div>
              <div className="mt-2.5 grid grid-cols-3 gap-2 text-center text-xs">
                <div className="rounded border border-neutral-200 bg-[#f8f9fa] py-1.5">
                  <div className="font-bold text-emerald-800">{totalKnown}</div>
                  <div className="text-[10px] text-neutral-500">Known</div>
                </div>
                <div className="rounded border border-neutral-200 bg-[#f8f9fa] py-1.5">
                  <div className="font-bold text-amber-800">
                    {profile?.stats.familiar ?? 0}
                  </div>
                  <div className="text-[10px] text-neutral-500">Familiar</div>
                </div>
                <div className="rounded border border-neutral-200 bg-[#f8f9fa] py-1.5">
                  <div className="font-bold text-[#0645ad]">
                    {profile?.stats.frontier_count ?? 0}
                  </div>
                  <div className="text-[10px] text-neutral-500">Ready Next</div>
                </div>
              </div>
              <div className="mt-3 flex gap-2">
                <button
                  onClick={onOpenDiagnostic}
                  className="flex flex-1 items-center justify-center gap-1.5 rounded border border-neutral-900 bg-neutral-900 py-1.5 text-xs font-medium text-white hover:bg-neutral-700"
                >
                  <GraduationCap className="h-3.5 w-3.5" /> Calibrate
                </button>
                <button
                  onClick={onOpenGraph}
                  className="flex flex-1 items-center justify-center gap-1.5 rounded border border-neutral-300 bg-white py-1.5 text-xs font-medium text-neutral-800 hover:bg-neutral-100"
                >
                  <Network className="h-3.5 w-3.5" /> View DAG
                </button>
              </div>
            </div>
          </div>
        </div>
      </section>

      <div className="mx-auto max-w-6xl space-y-12 px-6 py-8 sm:px-10 pb-20">
        {/* Section 1: Featured Frontier Learning Paths */}
        <section>
          <div className="flex flex-wrap items-end justify-between gap-2 border-b border-neutral-300 pb-2">
            <div>
              <h2 className="font-wiki-serif text-2xl font-normal text-neutral-950">
                Guided Frontier Curricula
              </h2>
              <p className="text-xs text-neutral-600">
                Complete prerequisite-verified learning paths to landmark papers and modern theorems
              </p>
            </div>
            <button
              onClick={() => onStartGuidedPath(featuredPaths[0]?.node.id || nodes[0]?.id)}
              className="inline-flex items-center gap-1 text-xs font-medium text-[#0645ad] hover:underline"
            >
              Open Path Studio <ArrowRight className="h-3.5 w-3.5" />
            </button>
          </div>

          <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
            {featuredPaths.map((fp) => (
              <div
                key={fp.node.id}
                className="flex flex-col justify-between rounded-[4px] border border-neutral-300 bg-white p-4 transition hover:border-neutral-900 hover:shadow-sm"
              >
                <div>
                  <div className="flex items-center justify-between gap-2 text-[11px] text-neutral-500">
                    <span className="font-medium text-neutral-700">
                      {fp.node.subdomain || fp.node.domain}
                    </span>
                    <span className="rounded bg-neutral-100 px-1.5 py-0.5 font-semibold text-neutral-800">
                      {fp.totalSteps} topics
                    </span>
                  </div>
                  <button
                    onClick={() => onOpenArticle(fp.node.id, fp.node.id)}
                    className="mt-1.5 text-left font-wiki-serif text-lg font-bold leading-snug text-neutral-950 hover:text-[#0645ad] hover:underline"
                  >
                    {fp.node.title}
                  </button>
                  <p className="mt-1.5 line-clamp-2 text-xs leading-relaxed text-neutral-600">
                    {fp.node.summary}
                  </p>
                </div>

                <div className="mt-4 pt-3 border-t border-neutral-200">
                  <div className="flex items-center justify-between text-[11px] text-neutral-600">
                    <span>
                      <strong className="text-emerald-800">{fp.knownCount}</strong> / {fp.totalSteps} known
                    </span>
                    <span className="inline-flex items-center gap-1">
                      <Clock className="h-3 w-3" /> ~{fp.hoursRemaining}h left
                    </span>
                  </div>
                  <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-neutral-200">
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
                      className="inline-flex items-center justify-center rounded border border-neutral-300 bg-white px-3 py-1.5 text-xs font-medium text-neutral-800 hover:bg-neutral-100"
                    >
                      Article
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Section 2: Ready on Your Frontier (Next High-Quality Lessons) */}
        <section>
          <div className="flex flex-wrap items-end justify-between gap-2 border-b border-neutral-300 pb-2">
            <div>
              <h2 className="font-wiki-serif text-2xl font-normal text-neutral-950">
                Recommended Next Lessons
              </h2>
              <p className="text-xs text-neutral-600">
                Articles at your exact knowledge frontier where every prerequisite is already satisfied
              </p>
            </div>
            <button
              onClick={onOpenDiagnostic}
              className="inline-flex items-center gap-1 text-xs font-medium text-[#0645ad] hover:underline"
            >
              Update what you know <ArrowRight className="h-3.5 w-3.5" />
            </button>
          </div>

          <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {frontierNodes.map((n) => (
              <button
                key={n.id}
                onClick={() => onOpenArticle(n.id, n.id)}
                className="group flex flex-col justify-between rounded-[4px] border border-neutral-300 border-l-4 border-l-[#0645ad] bg-white p-3.5 text-left transition hover:border-neutral-900 hover:bg-[#f8f9fa]"
              >
                <div>
                  <div className="flex items-center justify-between text-[10px] font-semibold uppercase tracking-wider text-neutral-500">
                    <span className="truncate">{n.domain}</span>
                    <span>Lv.{n.difficulty}</span>
                  </div>
                  <div className="mt-1 font-wiki-serif text-sm font-bold leading-snug text-neutral-950 group-hover:text-[#0645ad]">
                    {n.title}
                  </div>
                  <p className="mt-1 line-clamp-2 text-[11px] leading-relaxed text-neutral-600">
                    {n.summary}
                  </p>
                </div>
                <div className="mt-3 flex items-center justify-between text-[11px] font-medium text-[#0645ad]">
                  <span>Read lesson (~{n.estimated_hours}h)</span>
                  <ArrowRight className="h-3 w-3 transition group-hover:translate-x-0.5" />
                </div>
              </button>
            ))}
          </div>
        </section>

        {/* Section 3: Organic Knowledge Areas (Strict-DAG Leiden Index) */}
        {clustersPayload && clustersPayload.clusters.length > 0 && (
          <section>
            <div className="flex flex-wrap items-end justify-between gap-2 border-b border-neutral-300 pb-2">
              <div>
                <h2 className="font-wiki-serif text-2xl font-normal text-neutral-950">
                  Knowledge Areas
                </h2>
                <p className="text-xs text-neutral-600">
                  Organically discovered from prerequisite connections via Strict-DAG Leiden clustering (Foundations to Frontier)
                </p>
              </div>
              <button
                onClick={onOpenGraph}
                className="inline-flex items-center gap-1 text-xs font-medium text-[#0645ad] hover:underline"
              >
                <Layers className="h-3.5 w-3.5" /> Open Interactive Area Map
              </button>
            </div>

            <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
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
                    className="flex flex-col justify-between rounded-[4px] border border-neutral-300 bg-white p-4"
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

                      {/* Mastery bar */}
                      <div className="mt-2.5 flex items-center gap-2 text-[11px] text-neutral-600">
                        <div className="h-1 flex-1 overflow-hidden rounded-full bg-neutral-200">
                          <div
                            className="h-full bg-emerald-700"
                            style={{ width: `${pct}%` }}
                          />
                        </div>
                        <span>
                          {knownInArea}/{area.node_count}
                        </span>
                      </div>

                      {/* Direct Article Links */}
                      <ul className="mt-3 space-y-1 border-t border-neutral-100 pt-2.5 text-xs">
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
                          : `Show all ${previewMembers.length} articles in this area →`}
                      </button>
                    )}
                  </div>
                );
              })}
            </div>
          </section>
        )}

        {/* Section 4: Encyclopedia Index by Subject + Ongoing Pipeline Callout */}
        <section className="grid grid-cols-1 gap-6 lg:grid-cols-3">
          <div className="lg:col-span-2">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-neutral-300 pb-2">
              <h2 className="font-wiki-serif text-xl font-normal text-neutral-950">
                Browse Articles by Subject
              </h2>
              <div className="flex flex-wrap gap-1">
                {["All", ...domains].map((d) => (
                  <button
                    key={d}
                    onClick={() => setSelectedDomain(d)}
                    className={`rounded px-2 py-0.5 text-[11px] font-medium transition ${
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

            <div className="mt-3 grid grid-cols-1 gap-x-6 gap-y-2 sm:grid-cols-2">
              {directoryNodes.map((n) => (
                <button
                  key={n.id}
                  onClick={() => onOpenArticle(n.id, n.id)}
                  className="flex items-baseline justify-between gap-2 border-b border-neutral-100 py-1.5 text-left text-xs hover:bg-[#f8f9fa]"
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

          {/* Ongoing Knowledge Pipeline Card */}
          <div className="flex flex-col justify-between rounded-[4px] border border-neutral-300 bg-[#f8f9fa] p-5">
            <div>
              <div className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-neutral-700">
                <Activity className="h-3.5 w-3.5 text-[#0645ad]" />
                Living Knowledge Graph
              </div>
              <h3 className="mt-2 font-wiki-serif text-lg font-bold text-neutral-950">
                Ongoing Updates &amp; Paper Import
              </h3>
              <p className="mt-1.5 text-xs leading-relaxed text-neutral-600">
                DAGpedia runs recurring processes to poll arXiv feeds, decompose new
                papers into atomic topics, discover missing 1-step connections, resolve
                unsatisfied dependencies, and enrich thin articles.
              </p>
              <ul className="mt-3 space-y-1.5 text-xs text-neutral-700">
                <li className="flex items-center gap-2">
                  <Sparkles className="h-3.5 w-3.5 text-[#0645ad]" />
                  Live arXiv category feeds (ML, Optimization, Quantum, Bio, Physics)
                </li>
                <li className="flex items-center gap-2">
                  <Compass className="h-3.5 w-3.5 text-[#0645ad]" />
                  Strict DAG connection discovery (zero cycles, zero leaps &gt; 1)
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
