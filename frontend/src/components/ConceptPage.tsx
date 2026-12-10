import { useEffect, useRef, useState } from "react";
import { ArrowLeft, ExternalLink, Loader2, Sparkles, Target } from "lucide-react";
import { api } from "../api/client";
import { RichMathMarkdown } from "./RichMathMarkdown";
import type { ConceptNode, MasteryStatus } from "../types/graph";

interface ConceptPageProps {
  nodeId: string;
  allNodes: ConceptNode[];
  mastery: Record<string, MasteryStatus>;
  onBackToGraph: () => void;
  onNavigateConcept: (nodeId: string) => void;
  onTracePathToNode: (nodeId: string) => void;
  onUpdateMastery: (
    conceptId: string,
    status: MasteryStatus,
    cascadePrerequisites?: boolean
  ) => Promise<void>;
}

export function ConceptPage({
  nodeId,
  allNodes,
  mastery,
  onBackToGraph,
  onNavigateConcept,
  onTracePathToNode,
  onUpdateMastery,
}: ConceptPageProps) {
  const [node, setNode] = useState<ConceptNode | null>(null);
  const [loading, setLoading] = useState(true);
  const [enriching, setEnriching] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [cascadePrereqs, setCascadePrereqs] = useState(true);
  const scrollRef = useRef<HTMLDivElement>(null);

  const handleEnrich = async () => {
    if (!node || enriching) return;
    setEnriching(true);
    try {
      const savedProv = localStorage.getItem("learngraph_ai_provider") || undefined;
      const savedKey = localStorage.getItem("learngraph_ai_key") || undefined;
      const updated = await api.enrichNode(node.id, {
        provider: savedProv,
        api_key: savedKey,
      });
      setNode(updated);
    } finally {
      setEnriching(false);
    }
  };

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: 0, behavior: "instant" });
  }, [nodeId]);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    api
      .getNode(nodeId)
      .then((data) => {
        if (!cancelled) setNode(data);
      })
      .catch((e) => {
        if (!cancelled) {
          setError(e instanceof Error ? e.message : "Failed to load concept");
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [nodeId]);

  if (loading) {
    return (
      <div className="flex flex-1 flex-col items-center justify-center bg-white text-neutral-600">
        <Loader2 className="h-6 w-6 animate-spin text-neutral-700" />
        <p className="mt-2 text-xs">Loading article...</p>
      </div>
    );
  }

  if (error || !node) {
    return (
      <div className="flex flex-1 flex-col items-center justify-center bg-white p-6 text-center">
        <p className="text-sm text-red-700">{error || "Concept not found."}</p>
        <button
          onClick={onBackToGraph}
          className="mt-4 inline-flex items-center gap-1.5 rounded border border-neutral-900 bg-neutral-900 px-3.5 py-1.5 text-xs font-medium text-white hover:bg-neutral-700"
        >
          <ArrowLeft className="h-3.5 w-3.5" /> Back to Knowledge DAG
        </button>
      </div>
    );
  }

  const currentStatus: MasteryStatus = mastery[node.id] || "unknown";
  const prereqs = node.prerequisites_detail ?? [];
  const unlocks = node.unlocks_detail ?? [];

  const wikiRefs = node.resources.filter((r) => r.kind === "wiki");
  const paperRefs = node.resources.filter((r) => r.kind === "paper");
  const externalRefs = node.resources.filter(
    (r) => r.kind !== "wiki" && r.kind !== "paper"
  );

  return (
    <div ref={scrollRef} className="flex-1 overflow-y-auto bg-white">
      <article className="mx-auto max-w-5xl px-6 py-6 sm:px-10 pb-24">
        {/* Top Back Navigation */}
        <div className="mb-4 flex items-center justify-between text-xs">
          <button
            onClick={onBackToGraph}
            className="inline-flex items-center gap-1.5 text-[#0645ad] hover:underline"
          >
            <ArrowLeft className="h-3.5 w-3.5" /> Return to Knowledge DAG
          </button>
          <span className="text-neutral-500">
            {node.domain} · {node.subdomain}
          </span>
        </div>

        {/* Wikipedia-style Article Title + Hairline Rule */}
        <header className="border-b border-[#a2a9b1] pb-2">
          <h1 className="font-wiki-serif text-3xl font-normal tracking-tight text-neutral-950">
            {node.title}
          </h1>
          <p className="mt-1 text-xs text-neutral-500">
            From DAGpedia, the universal academic knowledge DAG
          </p>
        </header>

        {node.satisfaction_status === "unsatisfied" && (
          <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border border-amber-600 bg-amber-50 px-4 py-2.5 text-xs text-amber-950">
            <span>
              <strong>Unsatisfied Node:</strong> This concept was recently extracted and its 1-step prerequisites have not been resolved yet.
            </span>
            <button
              onClick={async () => {
                const savedProv = localStorage.getItem("learngraph_ai_provider") || undefined;
                const savedKey = localStorage.getItem("learngraph_ai_key") || undefined;
                await api.resolveUnsatisfied({
                  batch_size: 1,
                  node_ids: [node.id],
                  provider: savedKey ? savedProv : undefined,
                  api_key: savedKey || undefined,
                });
                const refreshed = await api.getNode(node.id);
                setNode(refreshed);
              }}
              className="rounded border border-amber-800 bg-white px-2.5 py-1 text-[11px] font-semibold text-amber-950 hover:bg-amber-100"
            >
              Resolve Dependencies Now
            </button>
          </div>
        )}

        {/* Main 2-column Wiki Layout: Article Body + Right Infobox */}
        <div className="mt-6 flex flex-col-reverse gap-8 lg:flex-row lg:items-start">
          {/* Left Article Column */}
          <div className="min-w-0 flex-1 space-y-8">
            {/* 1. Overview */}
            <section id="section-overview">
              <div className="text-[15px] leading-[1.7] text-[#202122]">
                <RichMathMarkdown
                  content={`**${node.title}** — ${node.summary}`}
                  currentNodeId={node.id}
                  allNodes={allNodes}
                  mastery={mastery}
                  onNavigateConcept={onNavigateConcept}
                />
              </div>

              {/* Classic Wikipedia Table of Contents Box */}
              <nav
                aria-label="Contents"
                className="mt-5 inline-block min-w-[230px] border border-[#a2a9b1] bg-[#f8f9fa] px-4 py-3 text-xs"
              >
                <div className="text-center font-bold text-neutral-900">
                  Contents
                </div>
                <ol className="mt-2 space-y-1 text-[#0645ad]">
                  <li>
                    <a href="#section-overview" className="hover:underline">
                      1 Overview
                    </a>
                  </li>
                  <li>
                    <a href="#section-dependencies" className="hover:underline">
                      2 Dependencies ({prereqs.length} prerequisites, {unlocks.length} unlocks)
                    </a>
                  </li>
                  <li>
                    <a href="#section-references" className="hover:underline">
                      3 References ({node.resources.length})
                    </a>
                  </li>
                  <li>
                    <a href="#section-learning-material" className="hover:underline">
                      4 Learning Material
                    </a>
                  </li>
                </ol>
              </nav>
            </section>

            {/* 2. Dependencies */}
            <section id="section-dependencies">
              <h2 className="border-b border-[#a2a9b1] pb-1 font-wiki-serif text-2xl font-normal text-neutral-950">
                Dependencies
              </h2>

              <div className="mt-4 space-y-5">
                <div>
                  <h3 className="font-wiki-serif text-base font-bold text-neutral-900">
                    Prerequisites ({prereqs.length})
                  </h3>
                  {prereqs.length === 0 ? (
                    <p className="mt-1.5 text-sm text-neutral-600">
                      This is a foundational root concept with no prior DAG dependencies.
                    </p>
                  ) : (
                    <div className="mt-2 overflow-hidden border border-[#a2a9b1]">
                      <table className="w-full border-collapse text-left text-xs">
                        <thead className="bg-[#eaecf0] text-neutral-800">
                          <tr>
                            <th className="border-b border-[#a2a9b1] px-3 py-2 font-semibold">
                              Concept
                            </th>
                            <th className="border-b border-[#a2a9b1] px-3 py-2 font-semibold">
                              Type
                            </th>
                            <th className="border-b border-[#a2a9b1] px-3 py-2 font-semibold">
                              Why It Is Needed
                            </th>
                            <th className="border-b border-[#a2a9b1] px-3 py-2 font-semibold">
                              Status
                            </th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-neutral-200 bg-white">
                          {prereqs.map((dep) => {
                            const st = mastery[dep.node_id] || "unknown";
                            return (
                              <tr key={dep.node_id} className="hover:bg-[#f8f9fa]">
                                <td className="px-3 py-2 align-top font-medium">
                                  <button
                                    onClick={() => onNavigateConcept(dep.node_id)}
                                    className="text-left text-[#0645ad] hover:underline"
                                  >
                                    {dep.title}
                                  </button>
                                </td>
                                <td className="px-3 py-2 align-top capitalize text-neutral-600">
                                  {dep.strength}
                                </td>
                                <td className="px-3 py-2 align-top text-neutral-700">
                                  {dep.rationale || "Direct prerequisite concept"}
                                </td>
                                <td className="px-3 py-2 align-top">
                                  <span
                                    className={`capitalize font-semibold ${
                                      st === "known"
                                        ? "text-emerald-700"
                                        : st === "familiar"
                                        ? "text-amber-700"
                                        : "text-neutral-500"
                                    }`}
                                  >
                                    {st}
                                  </span>
                                </td>
                              </tr>
                            );
                          })}
                        </tbody>
                      </table>
                    </div>
                  )}
                </div>

                <div>
                  <h3 className="font-wiki-serif text-base font-bold text-neutral-900">
                    Unlocks ({unlocks.length})
                  </h3>
                  {unlocks.length === 0 ? (
                    <p className="mt-1.5 text-sm text-neutral-600">
                      Current frontier leaf node. Use AI Bulk Ingest to extend the DAG beyond this topic.
                    </p>
                  ) : (
                    <ul className="mt-2 list-disc space-y-1.5 pl-6 text-sm text-neutral-800">
                      {unlocks.map((dep) => (
                        <li key={dep.node_id}>
                          <button
                            onClick={() => onNavigateConcept(dep.node_id)}
                            className="font-medium text-[#0645ad] hover:underline"
                          >
                            {dep.title}
                          </button>
                          {dep.rationale && (
                            <span className="text-neutral-600">
                              {" "}
                              — {dep.rationale}
                            </span>
                          )}
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              </div>
            </section>

            {/* 3. References */}
            <section id="section-references">
              <h2 className="border-b border-[#a2a9b1] pb-1 font-wiki-serif text-2xl font-normal text-neutral-950">
                References
              </h2>

              <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-3">
                <div className="border border-neutral-300 bg-[#f8f9fa] p-3.5">
                  <div className="text-xs font-bold uppercase tracking-wider text-neutral-700">
                    Wikis
                  </div>
                  <ul className="mt-2 space-y-1.5 text-xs">
                    {wikiRefs.length === 0 ? (
                      <li className="text-neutral-500">None listed.</li>
                    ) : (
                      wikiRefs.map((r, i) => (
                        <li key={i}>
                          <a
                            href={r.url}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-start gap-1 text-[#0645ad] hover:underline"
                          >
                            <span>{r.title}</span>
                            <ExternalLink className="mt-0.5 h-3 w-3 shrink-0" />
                          </a>
                        </li>
                      ))
                    )}
                  </ul>
                </div>

                <div className="border border-neutral-300 bg-[#f8f9fa] p-3.5">
                  <div className="text-xs font-bold uppercase tracking-wider text-neutral-700">
                    External References
                  </div>
                  <ul className="mt-2 space-y-1.5 text-xs">
                    {externalRefs.length === 0 ? (
                      <li className="text-neutral-500">None listed.</li>
                    ) : (
                      externalRefs.map((r, i) => (
                        <li key={i}>
                          <a
                            href={r.url}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-start gap-1 text-[#0645ad] hover:underline"
                          >
                            <span>{r.title}</span>
                            <ExternalLink className="mt-0.5 h-3 w-3 shrink-0" />
                          </a>
                        </li>
                      ))
                    )}
                  </ul>
                </div>

                <div className="border border-neutral-300 bg-[#f8f9fa] p-3.5">
                  <div className="text-xs font-bold uppercase tracking-wider text-neutral-700">
                    Papers
                  </div>
                  <ul className="mt-2 space-y-1.5 text-xs">
                    {paperRefs.length === 0 ? (
                      <li className="text-neutral-500">
                        Foundational topic (see textbooks & wikis).
                      </li>
                    ) : (
                      paperRefs.map((r, i) => (
                        <li key={i}>
                          <a
                            href={r.url}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-start gap-1 text-[#0645ad] hover:underline"
                          >
                            <span>{r.title}</span>
                            <ExternalLink className="mt-0.5 h-3 w-3 shrink-0" />
                          </a>
                        </li>
                      ))
                    )}
                  </ul>
                </div>
              </div>
            </section>

            {/* 4. Learning Material */}
            <section id="section-learning-material">
              <div className="flex flex-wrap items-end justify-between gap-2 border-b border-[#a2a9b1] pb-1">
                <h2 className="font-wiki-serif text-2xl font-normal text-neutral-950">
                  Learning Material
                </h2>
                <button
                  onClick={() => void handleEnrich()}
                  disabled={enriching}
                  className="inline-flex items-center gap-1 rounded border border-neutral-300 bg-[#f8f9fa] px-2.5 py-1 text-[11px] font-medium text-neutral-800 hover:border-neutral-800 hover:bg-white disabled:opacity-60"
                >
                  {enriching ? (
                    <Loader2 className="h-3 w-3 animate-spin" />
                  ) : (
                    <Sparkles className="h-3 w-3" />
                  )}
                  {enriching ? "Expanding..." : "Expand Lesson with AI"}
                </button>
              </div>
              <p className="mt-2 text-xs italic text-neutral-600">
                {prereqs.length > 0 ? (
                  <>
                    Assumed background:{" "}
                    {prereqs.map((p, idx) => (
                      <span key={p.node_id}>
                        {idx > 0 && ", "}
                        <button
                          onClick={() => onNavigateConcept(p.node_id)}
                          className="not-italic text-[#0645ad] hover:underline"
                        >
                          {p.title}
                        </button>
                      </span>
                    ))}
                    .
                  </>
                ) : (
                  "Self-contained foundational explanation."
                )}
              </p>

              <div className="mt-4">
                <RichMathMarkdown
                  content={node.learning_material || ""}
                  currentNodeId={node.id}
                  allNodes={allNodes}
                  mastery={mastery}
                  onNavigateConcept={onNavigateConcept}
                />
              </div>

              {node.diagnostic_question && (
                <div className="mt-8 border border-[#a2a9b1] bg-[#f8f9fa] p-4">
                  <div className="text-xs font-bold uppercase tracking-wider text-neutral-700">
                    Self-Check Exercise
                  </div>
                  <p className="mt-1.5 text-sm text-neutral-900 leading-relaxed">
                    {node.diagnostic_question}
                  </p>
                  <div className="mt-3 flex flex-wrap items-center gap-2">
                    <button
                      onClick={() =>
                        void onUpdateMastery(node.id, "known", cascadePrereqs)
                      }
                      className="rounded border border-emerald-800 bg-emerald-700 px-3 py-1 text-xs font-medium text-white hover:bg-emerald-800"
                    >
                      Mark Known
                    </button>
                    <button
                      onClick={() =>
                        void onUpdateMastery(node.id, "familiar", false)
                      }
                      className="rounded border border-amber-700 bg-white px-3 py-1 text-xs font-medium text-amber-800 hover:bg-amber-50"
                    >
                      Mark Familiar
                    </button>
                  </div>
                </div>
              )}
            </section>
          </div>

          {/* Right Wikipedia Infobox */}
          <aside className="w-full lg:w-72 shrink-0 border border-[#a2a9b1] bg-[#f8f9fa] text-xs">
            <div className="border-b border-[#a2a9b1] bg-[#eaecf0] px-3 py-2 text-center font-wiki-serif text-sm font-bold text-neutral-900">
              {node.title}
            </div>

            <table className="w-full border-collapse">
              <tbody className="divide-y divide-neutral-200">
                <tr>
                  <th className="w-28 px-3 py-2 text-left font-semibold text-neutral-700">
                    Domain
                  </th>
                  <td className="px-3 py-2 text-neutral-900">{node.domain}</td>
                </tr>
                <tr>
                  <th className="px-3 py-2 text-left font-semibold text-neutral-700">
                    Subfield
                  </th>
                  <td className="px-3 py-2 text-neutral-900">{node.subdomain}</td>
                </tr>
                <tr>
                  <th className="px-3 py-2 text-left font-semibold text-neutral-700">
                    Level
                  </th>
                  <td className="px-3 py-2 text-neutral-900">
                    Lv.{node.difficulty}/5 (Depth {node.depth})
                  </td>
                </tr>
                <tr>
                  <th className="px-3 py-2 text-left font-semibold text-neutral-700">
                    Study Time
                  </th>
                  <td className="px-3 py-2 text-neutral-900">
                    ~{node.estimated_hours} hours
                  </td>
                </tr>
                {node.is_frontier && (
                  <tr>
                    <th className="px-3 py-2 text-left font-semibold text-neutral-700">
                      Status
                    </th>
                    <td className="px-3 py-2 font-semibold text-neutral-900">
                      Frontier Research
                    </td>
                  </tr>
                )}
              </tbody>
            </table>

            {/* Mastery Controls inside Infobox */}
            <div className="border-t border-[#a2a9b1] p-3 space-y-2.5 bg-white">
              <div className="text-[11px] font-bold uppercase tracking-wider text-neutral-600">
                Your Mastery
              </div>
              <div className="grid grid-cols-3 gap-1">
                {(["known", "familiar", "unknown"] as MasteryStatus[]).map(
                  (st) => {
                    const active = currentStatus === st;
                    const style =
                      st === "known"
                        ? active
                          ? "border-emerald-700 bg-emerald-700 text-white"
                          : "border-neutral-300 bg-white text-neutral-700 hover:border-emerald-700"
                        : st === "familiar"
                        ? active
                          ? "border-amber-600 bg-amber-600 text-white"
                          : "border-neutral-300 bg-white text-neutral-700 hover:border-amber-600"
                        : active
                        ? "border-neutral-900 bg-neutral-200 text-neutral-900 font-semibold"
                        : "border-neutral-300 bg-white text-neutral-700 hover:border-neutral-600";

                    return (
                      <button
                        key={st}
                        onClick={() =>
                          void onUpdateMastery(
                            node.id,
                            st,
                            st === "known" ? cascadePrereqs : false
                          )
                        }
                        className={`rounded-[3px] border py-1 text-[11px] capitalize transition ${style}`}
                      >
                        {st}
                      </button>
                    );
                  }
                )}
              </div>

              <label className="flex items-center gap-1.5 text-[11px] text-neutral-600 cursor-pointer select-none">
                <input
                  type="checkbox"
                  checked={cascadePrereqs}
                  onChange={(e) => setCascadePrereqs(e.target.checked)}
                  className="rounded border-neutral-400"
                />
                Infer prerequisites as Known
              </label>

              <button
                onClick={() => onTracePathToNode(node.id)}
                className="flex w-full items-center justify-center gap-1.5 rounded border border-neutral-900 bg-neutral-900 py-1.5 text-xs font-medium text-white hover:bg-neutral-700"
              >
                <Target className="h-3.5 w-3.5" />
                Trace Learning Path Here
              </button>
            </div>
          </aside>
        </div>
      </article>
    </div>
  );
}
