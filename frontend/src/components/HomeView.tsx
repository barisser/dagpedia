import { useEffect, useMemo, useState } from "react";
import {
  Activity,
  ArrowRight,
  GraduationCap,
  Layers,
  Network,
  Route,
  Search,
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

const ENTRY_RAMP_IDS = [
  { id: "fractions-ratios", badge: "Foundations" },
  { id: "eigenvalues", badge: "Undergraduate Math" },
  { id: "schrodinger-equation", badge: "Physics Core" },
  { id: "transformer-architecture", badge: "Modern AI" },
];

const QUICK_PROMPTS = [
  { id: "bivariate-bicycle-codes", label: "Bivariate Bicycle Codes" },
  { id: "fractional-chern-insulator", label: "Fractional Chern Insulators" },
  { id: "flrw-metric-friedmann-equations", label: "FLRW Metric" },
  { id: "protein-ensemble-flow-matching", label: "Protein Flow Matching" },
  { id: "grpo", label: "GRPO" },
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

/** Extract 3 representative stepping-stone ancestors along the canonical chain to targetId. */
function computeMiniSpine(
  targetId: string,
  nodeMap: Map<string, ConceptNode>,
  prereqsByNode: Map<string, string[]>
): ConceptNode[] {
  const chain: ConceptNode[] = [];
  const visited = new Set<string>([targetId]);
  let curr = targetId;
  while (chain.length < 10) {
    const preds = (prereqsByNode.get(curr) || []).filter(
      (p) => nodeMap.has(p) && !visited.has(p)
    );
    if (preds.length === 0) break;
    preds.sort((a, b) => (nodeMap.get(b)?.depth ?? 0) - (nodeMap.get(a)?.depth ?? 0));
    const chosen = preds[0];
    chain.push(nodeMap.get(chosen)!);
    visited.add(chosen);
    curr = chosen;
  }
  chain.reverse();
  if (chain.length <= 3) return chain;
  // Pick early, mid, and immediate prerequisite for a compelling miniature preview
  return [
    chain[Math.floor(chain.length * 0.25)],
    chain[Math.floor(chain.length * 0.65)],
    chain[chain.length - 1],
  ];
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

  const featuredPathways = useMemo(() => {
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
      cone.forEach((cid) => {
        if (mastery[cid] === "known") knownCount += 1;
      });
      const miniSpine = computeMiniSpine(target.id, nodeMap, prereqsByNode);
      return {
        node: target,
        totalSteps: cone.size,
        knownCount,
        miniSpine,
      };
    });
  }, [nodeMap, nodes, prereqsByNode, mastery]);

  // Balanced 4-card shelf: personalized frontier if user has >= 4 frontier nodes, otherwise 4 clean entry ramps
  const { shelfTitle, shelfSubtitle, shelfCards } = useMemo(() => {
    const ids = profile?.frontier_ids ?? [];
    const frontierList = ids
      .map((id) => nodeMap.get(id))
      .filter((n): n is ConceptNode => Boolean(n))
      .sort((a, b) => a.difficulty - b.difficulty || a.depth - b.depth);

    if (frontierList.length >= 4) {
      return {
        shelfTitle: "Ready on Your Frontier",
        shelfSubtitle: "Articles whose direct prerequisites you have already mastered",
        shelfCards: frontierList.slice(0, 4).map((n) => ({
          node: n,
          eyebrow: `${n.domain} · Lv.${n.difficulty}`,
        })),
      };
    }

    const ramps = ENTRY_RAMP_IDS.map((item) => {
      const n = nodeMap.get(item.id);
      return n ? { node: n, eyebrow: item.badge } : null;
    }).filter((x): x is { node: ConceptNode; eyebrow: string } => Boolean(x));

    return {
      shelfTitle: "Jump In at Your Level",
      shelfSubtitle: "Pick an entry point or take a quick diagnostic to map what you already know",
      shelfCards:
        ramps.length >= 4
          ? ramps
          : nodes.slice(0, 4).map((n) => ({ node: n, eyebrow: n.domain })),
    };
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

  return (
    <div className="flex-1 overflow-y-auto bg-white">
      {/* 1. Centered Editorial Masthead + Stylized Infinite Pathway Atlas */}
      <section className="border-b border-neutral-100 bg-gradient-to-b from-[#faf9f5] via-[#fcfcfa] to-white">
        <div className="mx-auto max-w-6xl px-6 pt-10 pb-10 sm:px-10">
          {/* Calm Centered Typography Header */}
          <div className="mx-auto max-w-2xl text-center">
            <h1 className="font-wiki-serif text-4xl font-semibold tracking-tight text-neutral-950 sm:text-[46px] sm:leading-[1.1]">
              Every idea, traced to first principles.
            </h1>
            <p className="mt-3 text-[15.5px] leading-relaxed text-neutral-600">
              An encyclopedia of{" "}
              <span className="font-medium text-neutral-900">{nodes.length} atomic monographs</span>{" "}
              connected by{" "}
              <span className="font-medium text-neutral-900">{edges.length} verified prerequisite links</span>.
              Walk backward to foundations or forward into frontier research.
            </p>

            {/* Centered Inviting Command Search */}
            <div className="relative mx-auto mt-6 max-w-xl text-left">
              <Search className="pointer-events-none absolute left-4 top-3 h-4 w-4 text-neutral-400" />
              <input
                type="text"
                value={heroQuery}
                onChange={(e) => setHeroQuery(e.target.value)}
                placeholder="What do you want to understand?"
                className="w-full rounded-full border border-neutral-300 bg-white py-2.5 pl-11 pr-5 text-sm text-neutral-950 placeholder:text-neutral-400 shadow-[0_2px_12px_rgba(15,23,42,0.05)] transition focus:border-neutral-900 focus:outline-none"
              />

              {heroQuery.trim().length >= 2 && (
                <div className="absolute left-0 right-0 top-12 z-40 rounded-xl border border-neutral-200 bg-white shadow-xl divide-y divide-neutral-100 overflow-hidden">
                  {heroMatches.map((m) => (
                    <div
                      key={m.id}
                      className="flex items-center justify-between gap-3 px-4 py-2.5 hover:bg-[#fafaf8]"
                    >
                      <button
                        onClick={() => onOpenArticle(m.id, m.id)}
                        className="min-w-0 flex-1 text-left"
                      >
                        <div className="truncate font-wiki-serif text-sm font-semibold text-neutral-950 hover:text-[#0645ad]">
                          {m.title}
                        </div>
                        <div className="truncate text-[11px] text-neutral-500">
                          {m.domain} · Level {m.difficulty}
                        </div>
                      </button>
                      <div className="flex shrink-0 items-center gap-2">
                        <button
                          onClick={() => onOpenArticle(m.id, m.id)}
                          className="text-xs font-medium text-[#0645ad] hover:underline"
                        >
                          Read
                        </button>
                        <span className="text-neutral-200">|</span>
                        <button
                          onClick={() => onStartGuidedPath(m.id)}
                          className="text-xs font-medium text-neutral-600 hover:text-neutral-950"
                        >
                          Trace path
                        </button>
                      </div>
                    </div>
                  ))}
                  <button
                    onClick={() => onOpenBacktrack(heroQuery.trim())}
                    className="flex w-full items-center justify-between bg-[#fafaf8] px-4 py-2.5 text-left text-xs font-medium text-[#0645ad] hover:bg-blue-50/70"
                  >
                    <span className="truncate">
                      Not here yet? Add &ldquo;{heroQuery.trim()}&rdquo; &amp; backtrack prerequisites
                    </span>
                    <ArrowRight className="h-3.5 w-3.5 shrink-0" />
                  </button>
                </div>
              )}
            </div>

            {/* Quiet Clickable Topic Prompts */}
            <div className="mt-3 flex flex-wrap items-center justify-center gap-1.5 text-[11px] text-neutral-500">
              <span>Try:</span>
              {QUICK_PROMPTS.filter((p) => nodeMap.has(p.id)).map((p) => (
                <button
                  key={p.id}
                  onClick={() => onOpenArticle(p.id, p.id)}
                  className="rounded-full border border-neutral-200/80 bg-white px-2.5 py-0.5 text-neutral-600 transition hover:border-neutral-400 hover:text-neutral-950"
                >
                  {p.label}
                </button>
              ))}
            </div>
          </div>

          {/* Centerpiece: Living Stylized Pathway Atlas */}
          <div className="mt-8">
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

      <div className="mx-auto max-w-6xl space-y-16 px-6 py-12 sm:px-10 pb-24">
        {/* 2. Featured Frontier Pathways — Editorial 2-Column Magazine Layout (ZERO Black Button Walls!) */}
        <section>
          <div className="flex flex-wrap items-baseline justify-between gap-2 pb-4 border-b border-neutral-200">
            <div>
              <h2 className="font-wiki-serif text-[26px] font-semibold tracking-tight text-neutral-950">
                Featured Pathways
              </h2>
              <p className="mt-0.5 text-sm text-neutral-500">
                Follow the chain of concepts behind recent landmark papers and theorems
              </p>
            </div>
            <button
              onClick={() => onStartGuidedPath(featuredPathways[0]?.node.id || nodes[0]?.id)}
              className="inline-flex items-center gap-1 text-xs font-medium text-[#0645ad] hover:underline"
            >
              Browse all paths <ArrowRight className="h-3.5 w-3.5" />
            </button>
          </div>

          <div className="mt-2 grid grid-cols-1 gap-x-10 lg:grid-cols-2">
            {featuredPathways.map((fp) => (
              <article
                key={fp.node.id}
                className="group flex flex-col justify-between border-b border-neutral-100 py-6"
              >
                <div>
                  <div className="flex items-center justify-between gap-2 text-[11px] font-medium text-neutral-400">
                    <span className="uppercase tracking-[0.08em] text-[#0645ad]">
                      {fp.node.subdomain || fp.node.domain}
                    </span>
                    <span className="tabular-nums">
                      {fp.knownCount > 0
                        ? `${fp.knownCount}/${fp.totalSteps} mastered`
                        : `${fp.totalSteps} linked concepts`}
                    </span>
                  </div>

                  <h3 className="mt-1.5">
                    <button
                      onClick={() => onOpenArticle(fp.node.id, fp.node.id)}
                      className="text-left font-wiki-serif text-[21px] font-semibold leading-snug text-neutral-950 transition group-hover:text-[#0645ad]"
                    >
                      {fp.node.title}
                    </button>
                  </h3>

                  <p className="mt-1.5 line-clamp-2 text-[13.5px] leading-relaxed text-neutral-600">
                    <FormattedNotation text={fp.node.summary} />
                  </p>
                </div>

                {/* Inline Miniature Conceptual Stepping-Stone Chain */}
                <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
                  <div className="flex flex-wrap items-center gap-1 text-[11px] text-neutral-500">
                    {fp.miniSpine.map((stepNode, idx) => (
                      <span key={stepNode.id} className="inline-flex items-center gap-1">
                        {idx > 0 && <span className="text-neutral-300">→</span>}
                        <button
                          onClick={() => onOpenArticle(stepNode.id, fp.node.id)}
                          className="rounded-md bg-[#f5f5f2] px-2 py-0.5 text-neutral-700 transition hover:bg-neutral-200 hover:text-neutral-950"
                        >
                          {stepNode.title.length > 20
                            ? `${stepNode.title.slice(0, 18).trim()}…`
                            : stepNode.title}
                        </button>
                      </span>
                    ))}
                    <span className="inline-flex items-center gap-1 whitespace-nowrap">
                      <span className="text-neutral-300">→</span>
                      <span className="font-semibold text-neutral-900">Goal</span>
                    </span>
                  </div>

                  <button
                    onClick={() => onStartGuidedPath(fp.node.id)}
                    className="inline-flex shrink-0 items-center gap-1 text-xs font-medium text-[#0645ad] hover:underline"
                  >
                    <Route className="h-3.5 w-3.5" />
                    Trace full path
                  </button>
                </div>
              </article>
            ))}
          </div>
        </section>

        {/* 3. Balanced 4-Column Entry / Personal Frontier Shelf */}
        <section>
          <div className="flex flex-wrap items-baseline justify-between gap-2 pb-4 border-b border-neutral-200">
            <div>
              <h2 className="font-wiki-serif text-[24px] font-semibold tracking-tight text-neutral-950">
                {shelfTitle}
              </h2>
              <p className="mt-0.5 text-sm text-neutral-500">{shelfSubtitle}</p>
            </div>
            <button
              onClick={onOpenDiagnostic}
              className="inline-flex items-center gap-1.5 rounded-full border border-neutral-200 bg-[#fafaf8] px-3 py-1 text-xs font-medium text-neutral-800 transition hover:border-neutral-400 hover:bg-white"
            >
              <GraduationCap className="h-3.5 w-3.5 text-[#0645ad]" />
              Calibrate your knowledge
            </button>
          </div>

          <div className="mt-5 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {shelfCards.map(({ node: n, eyebrow }) => (
              <button
                key={n.id}
                onClick={() => onOpenArticle(n.id, n.id)}
                className="group flex flex-col justify-between rounded-xl border border-neutral-200 bg-[#fcfcfa] p-4.5 text-left transition hover:border-neutral-400 hover:bg-white hover:shadow-sm"
              >
                <div>
                  <div className="text-[10px] font-semibold uppercase tracking-[0.1em] text-[#0645ad]">
                    {eyebrow}
                  </div>
                  <div className="mt-1.5 font-wiki-serif text-[17px] font-semibold leading-snug text-neutral-950 group-hover:text-[#0645ad]">
                    {n.title}
                  </div>
                  <p className="mt-1.5 line-clamp-2 text-xs leading-relaxed text-neutral-600">
                    <FormattedNotation text={n.summary} />
                  </p>
                </div>
                <div className="mt-4 inline-flex items-center gap-1 text-xs font-medium text-neutral-500 group-hover:text-neutral-950">
                  Read monograph
                  <ArrowRight className="h-3.5 w-3.5 transition group-hover:translate-x-0.5" />
                </div>
              </button>
            ))}
          </div>
        </section>

        {/* 4. Typography-First Organic Encyclopedia Index (No Box Walls!) */}
        {clustersPayload && clustersPayload.clusters.length > 0 && (
          <section>
            <div className="flex flex-wrap items-baseline justify-between gap-2 pb-4 border-b border-neutral-200">
              <div>
                <h2 className="font-wiki-serif text-[24px] font-semibold tracking-tight text-neutral-950">
                  Index of Knowledge Areas
                </h2>
                <p className="mt-0.5 text-sm text-neutral-500">
                  {clustersPayload.clusters.length} areas discovered organically from graph connections, ordered from foundations to frontier
                </p>
              </div>
              <button
                onClick={onOpenGraph}
                className="inline-flex items-center gap-1.5 text-xs font-medium text-[#0645ad] hover:underline"
              >
                <Layers className="h-3.5 w-3.5" /> Open interactive area graph
              </button>
            </div>

            <div className="mt-6 grid grid-cols-1 gap-x-10 gap-y-8 md:grid-cols-2 lg:grid-cols-3">
              {clustersPayload.clusters.map((area) => {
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
                    className="border-t border-neutral-200 pt-3.5"
                  >
                    <div className="flex items-baseline justify-between gap-2">
                      <h3 className="font-wiki-serif text-[16px] font-semibold text-neutral-950">
                        {area.title}
                      </h3>
                      <span className="shrink-0 text-[11px] text-neutral-400 tabular-nums">
                        {area.node_count}
                      </span>
                    </div>
                    <p className="mt-1 line-clamp-2 text-xs leading-relaxed text-neutral-500">
                      {area.summary}
                    </p>
                    <ul className="mt-2.5 space-y-1 text-xs">
                      {shownMembers.map((cn) => (
                        <li key={cn.id} className="flex items-baseline justify-between gap-2">
                          <button
                            onClick={() => onOpenArticle(cn.id, cn.id)}
                            className="truncate text-left text-[#0645ad] hover:underline"
                          >
                            {cn.title}
                          </button>
                          <span className="shrink-0 text-[10px] text-neutral-400">
                            Lv.{cn.difficulty}
                          </span>
                        </li>
                      ))}
                    </ul>
                    {previewMembers.length > 4 && (
                      <button
                        onClick={() =>
                          setExpandedAreaId(isExpanded ? null : area.id)
                        }
                        className="mt-2 text-[11px] font-medium text-neutral-400 hover:text-neutral-900"
                      >
                        {isExpanded
                          ? "Show less"
                          : `+ ${previewMembers.length - 4} more ${
                              previewMembers.length - 4 === 1 ? "article" : "articles"
                            }`}
                      </button>
                    )}
                  </div>
                );
              })}
            </div>
          </section>
        )}

        {/* 5. Quiet Editorial Footer Strip */}
        <footer className="flex flex-wrap items-center justify-between gap-4 border-t border-neutral-200 pt-6 text-xs text-neutral-500">
          <div className="flex items-center gap-2">
            <span className="font-wiki-serif font-semibold text-neutral-900">
              DAGpedia
            </span>
            <span>·</span>
            <span>
              Continuously updated via arXiv feeds, connection discovery, and monograph enrichment
            </span>
          </div>
          <div className="flex items-center gap-4">
            <button
              onClick={onOpenGraph}
              className="inline-flex items-center gap-1 hover:text-neutral-950"
            >
              <Network className="h-3.5 w-3.5" /> Full Graph
            </button>
            <button
              onClick={onOpenPipeline}
              className="inline-flex items-center gap-1 text-[#0645ad] hover:underline"
            >
              <Activity className="h-3.5 w-3.5" /> Ongoing Update Pipeline
            </button>
          </div>
        </footer>
      </div>
    </div>
  );
}
