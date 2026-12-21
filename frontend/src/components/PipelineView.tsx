import { useCallback, useEffect, useState } from "react";
import {
  Activity,
  Check,
  CheckCircle2,
  Clock,
  Copy,
  FilePlus2,
  GitBranch,
  Layers,
  Loader2,
  Play,
  Plus,
  RefreshCw,
  Rss,
  Sparkles,
  Trash2,
  Wrench,
  XCircle,
} from "lucide-react";
import { api } from "../api/client";
import type {
  PipelineRun,
  PipelineSource,
  PipelineStatus,
  PipelineTaskType,
} from "../types/graph";

interface PipelineViewProps {
  onGraphMutated: () => Promise<void>;
}

const TASK_CARDS: Array<{
  type: PipelineTaskType;
  title: string;
  desc: string;
  icon: typeof Rss;
  accent?: boolean;
}> = [
  {
    type: "full_cycle",
    title: "Run Full Maintenance Cycle",
    desc: "Poll arXiv feeds, resolve unsatisfied prerequisites, discover missing connections, enrich thin articles, and rebuild Strict-DAG areas.",
    icon: RefreshCw,
    accent: true,
  },
  {
    type: "arxiv_sync",
    title: "Import Recent arXiv Topics",
    desc: "Fetch unseen papers from enabled arXiv feeds and extract atomic single-topic concepts with primary arXiv citations.",
    icon: Rss,
  },
  {
    type: "discover_connections",
    title: "Discover New Connections",
    desc: "Audit under-connected concepts and propose new valid 1-step cross-domain prerequisite links (zero cycles, zero leaps > 1).",
    icon: GitBranch,
  },
  {
    type: "resolve_dependencies",
    title: "Resolve Unsatisfied Dependencies",
    desc: "Backfill missing immediate 1-step prerequisites for recently imported unsatisfied concepts without duplicates.",
    icon: Wrench,
  },
  {
    type: "enrich_articles",
    title: "Enrich Thinnest Articles",
    desc: "Upgrade shortest concept articles to full 4-section monograph quality with formal definitions, examples, and inline wiki links.",
    icon: Sparkles,
  },
  {
    type: "rebuild_clusters",
    title: "Rebuild Strict-DAG Areas",
    desc: "Re-run organic Strict-DAG Leiden clustering from the latest graph connections, reusing cached LLM titles.",
    icon: Layers,
  },
];

export function PipelineView({ onGraphMutated }: PipelineViewProps) {
  const [status, setStatus] = useState<PipelineStatus | null>(null);
  const [sources, setSources] = useState<PipelineSource[]>([]);
  const [loading, setLoading] = useState(true);
  const [runningTask, setRunningTask] = useState<PipelineTaskType | null>(null);
  const [providerMode, setProviderMode] = useState<"auto" | "heuristic">("auto");
  const [maxItems, setMaxItems] = useState(3);
  const [banner, setBanner] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Add Source form
  const [showAddSource, setShowAddSource] = useState(false);
  const [newName, setNewName] = useState("");
  const [newQuery, setNewQuery] = useState("");
  const [newDomain, setNewDomain] = useState("Frontier Research");
  const [copiedCron, setCopiedCron] = useState(false);

  const loadAll = useCallback(async () => {
    setLoading(true);
    try {
      const [st, srcs] = await Promise.all([
        api.getPipelineStatus(),
        api.listPipelineSources(),
      ]);
      setStatus(st);
      setSources(srcs);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load pipeline status");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  const handleRunTask = async (taskType: PipelineTaskType) => {
    if (runningTask) return;
    setRunningTask(taskType);
    setError(null);
    setBanner(null);
    try {
      const savedKey = localStorage.getItem("learngraph_ai_key") || undefined;
      const savedProv = localStorage.getItem("learngraph_ai_provider") || undefined;
      const run = await api.runPipelineTask({
        task_type: taskType,
        max_items: maxItems,
        provider: providerMode === "heuristic" ? "heuristic" : savedProv || undefined,
        api_key: providerMode === "heuristic" ? undefined : savedKey,
      });
      setBanner(run.summary || `Completed ${taskType}`);
      await loadAll();
      if (run.nodes_added > 0 || run.edges_added > 0 || run.nodes_enriched > 0 || taskType === "rebuild_clusters") {
        await onGraphMutated();
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : "Pipeline task failed");
    } finally {
      setRunningTask(null);
    }
  };

  const handleToggleSource = async (src: PipelineSource) => {
    const updated = await api.updatePipelineSource(src.id, {
      enabled: !src.enabled,
    });
    setSources((prev) => prev.map((s) => (s.id === src.id ? updated : s)));
    const st = await api.getPipelineStatus();
    setStatus(st);
  };

  const handleAddSource = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newName.trim() || !newQuery.trim()) return;
    setError(null);
    try {
      await api.createPipelineSource({
        name: newName.trim(),
        query: newQuery.trim(),
        domain_hint: newDomain.trim() || "Frontier Research",
        max_papers_per_run: 1,
        enabled: true,
      });
      setNewName("");
      setNewQuery("");
      setShowAddSource(false);
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to add source");
    }
  };

  const handleDeleteSource = async (id: string) => {
    await api.deletePipelineSource(id);
    await loadAll();
  };

  const cronCmd = `gcloud scheduler jobs create http dagpedia-daily-update \\
  --project=dagpedia-prod --location=us-central1 \\
  --schedule="0 6 * * *" \\
  --uri="https://dagpedia.com/api/pipeline/tick" \\
  --http-method=POST \\
  --headers="Content-Type=application/json,X-Pipeline-Secret=YOUR_SECRET" \\
  --message-body='{"task_type":"full_cycle","max_items":3}'`;

  const handleCopyCron = async () => {
    try {
      await navigator.clipboard.writeText(cronCmd);
      setCopiedCron(true);
      setTimeout(() => setCopiedCron(false), 2000);
    } catch {
      // ignore
    }
  };

  return (
    <div className="flex-1 overflow-y-auto bg-white">
      <div className="mx-auto max-w-6xl space-y-8 px-6 py-8 sm:px-10 pb-24">
        {/* Header */}
        <header className="flex flex-wrap items-end justify-between gap-4 border-b border-neutral-300 pb-4">
          <div>
            <div className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-[#0645ad]">
              <Activity className="h-3.5 w-3.5" /> Ongoing Knowledge Pipeline
            </div>
            <h1 className="mt-1 font-wiki-serif text-3xl font-normal text-neutral-950">
              Continuous Topic Import &amp; Graph Maintenance
            </h1>
            <p className="mt-1 text-sm text-neutral-600">
              Recurring jobs that poll live arXiv feeds, discover missing 1-step prerequisite
              connections, resolve unsatisfied nodes, and deepen thin topic articles.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2 text-xs">
            <label className="flex items-center gap-1.5 rounded border border-neutral-300 bg-[#f8f9fa] px-2.5 py-1.5">
              <span className="text-neutral-600">Mode:</span>
              <select
                value={providerMode}
                onChange={(e) => setProviderMode(e.target.value as "auto" | "heuristic")}
                className="bg-transparent font-semibold text-neutral-900 focus:outline-none"
              >
                <option value="auto">AI (Configured Provider)</option>
                <option value="heuristic">Heuristic (Zero Cost)</option>
              </select>
            </label>
            <label className="flex items-center gap-1.5 rounded border border-neutral-300 bg-[#f8f9fa] px-2.5 py-1.5">
              <span className="text-neutral-600">Batch:</span>
              <select
                value={maxItems}
                onChange={(e) => setMaxItems(Number(e.target.value))}
                className="bg-transparent font-semibold text-neutral-900 focus:outline-none"
              >
                <option value={1}>1 item</option>
                <option value={3}>3 items</option>
                <option value={5}>5 items</option>
                <option value={8}>8 items</option>
              </select>
            </label>
          </div>
        </header>

        {banner && (
          <div className="flex items-center gap-2 rounded border border-emerald-300 bg-emerald-50 px-4 py-2.5 text-xs font-medium text-emerald-950">
            <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-700" />
            <span>{banner}</span>
          </div>
        )}
        {error && (
          <div className="flex items-center gap-2 rounded border border-red-300 bg-red-50 px-4 py-2.5 text-xs font-medium text-red-900">
            <XCircle className="h-4 w-4 shrink-0 text-red-700" />
            <span>{error}</span>
          </div>
        )}

        {/* Graph Health Metrics */}
        {status && (
          <section className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
            {[
              { label: "Total Topics", value: status.total_nodes, color: "text-neutral-950" },
              { label: "Connections", value: status.total_edges, color: "text-neutral-950" },
              {
                label: "Unsatisfied Queue",
                value: status.unsatisfied_nodes,
                color: status.unsatisfied_nodes > 0 ? "text-amber-700" : "text-emerald-700",
              },
              {
                label: "Under-Connected",
                value: status.underconnected_nodes_count,
                color: "text-[#0645ad]",
              },
              {
                label: "Thin Articles",
                value: status.thin_articles_count,
                color: status.thin_articles_count > 0 ? "text-amber-700" : "text-emerald-700",
              },
              {
                label: "Active Feeds",
                value: `${status.active_sources_count}/${status.total_sources_count}`,
                color: "text-neutral-950",
              },
            ].map((m) => (
              <div
                key={m.label}
                className="rounded-[4px] border border-neutral-300 bg-[#f8f9fa] px-3.5 py-3"
              >
                <div className="text-[10px] font-bold uppercase tracking-wider text-neutral-500">
                  {m.label}
                </div>
                <div className={`mt-1 font-wiki-serif text-2xl font-bold ${m.color}`}>
                  {m.value}
                </div>
              </div>
            ))}
          </section>
        )}

        {/* Task Trigger Cards */}
        <section>
          <h2 className="font-wiki-serif text-xl font-normal text-neutral-950 border-b border-neutral-300 pb-1.5">
            Run Maintenance &amp; Import Jobs
          </h2>
          <div className="mt-4 grid grid-cols-1 gap-3.5 md:grid-cols-2 lg:grid-cols-3">
            {TASK_CARDS.map((card) => {
              const Icon = card.icon;
              const isRunning = runningTask === card.type;
              return (
                <div
                  key={card.type}
                  className={`flex flex-col justify-between rounded-[4px] border p-4 ${
                    card.accent
                      ? "border-2 border-neutral-950 bg-[#f8f9fa]"
                      : "border-neutral-300 bg-white"
                  }`}
                >
                  <div>
                    <div className="flex items-center gap-2">
                      <Icon className="h-4 w-4 text-[#0645ad]" />
                      <h3 className="font-wiki-serif text-base font-bold text-neutral-950">
                        {card.title}
                      </h3>
                    </div>
                    <p className="mt-1.5 text-xs leading-relaxed text-neutral-600">
                      {card.desc}
                    </p>
                  </div>
                  <button
                    onClick={() => void handleRunTask(card.type)}
                    disabled={runningTask !== null}
                    className={`mt-4 inline-flex items-center justify-center gap-1.5 rounded border py-1.5 text-xs font-medium transition disabled:opacity-50 ${
                      card.accent
                        ? "border-neutral-950 bg-neutral-950 text-white hover:bg-neutral-800"
                        : "border-neutral-300 bg-white text-neutral-900 hover:border-neutral-900 hover:bg-[#f8f9fa]"
                    }`}
                  >
                    {isRunning ? (
                      <>
                        <Loader2 className="h-3.5 w-3.5 animate-spin" /> Running...
                      </>
                    ) : (
                      <>
                        <Play className="h-3.5 w-3.5" /> Run Now
                      </>
                    )}
                  </button>
                </div>
              );
            })}
          </div>
        </section>

        {/* Watched External Feeds */}
        <section>
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-neutral-300 pb-1.5">
            <div>
              <h2 className="font-wiki-serif text-xl font-normal text-neutral-950">
                Watched arXiv Feeds ({sources.length})
              </h2>
              <p className="text-xs text-neutral-600">
                Enabled feeds are polled on every arXiv Sync or Full Cycle run; seen paper IDs are deduplicated automatically.
              </p>
            </div>
            <button
              onClick={() => setShowAddSource((prev) => !prev)}
              className="inline-flex items-center gap-1 rounded border border-neutral-900 bg-neutral-900 px-2.5 py-1 text-xs font-medium text-white hover:bg-neutral-700"
            >
              <Plus className="h-3.5 w-3.5" /> Add Feed
            </button>
          </div>

          {showAddSource && (
            <form
              onSubmit={(e) => void handleAddSource(e)}
              className="mt-3 grid grid-cols-1 gap-3 rounded border border-neutral-300 bg-[#f8f9fa] p-4 sm:grid-cols-4"
            >
              <input
                type="text"
                required
                value={newName}
                onChange={(e) => setNewName(e.target.value)}
                placeholder="Feed Name (e.g. Formal Math)"
                className="rounded border border-neutral-300 bg-white px-2.5 py-1.5 text-xs"
              />
              <input
                type="text"
                required
                value={newQuery}
                onChange={(e) => setNewQuery(e.target.value)}
                placeholder="arXiv Query (e.g. cat:cs.LO)"
                className="rounded border border-neutral-300 bg-white px-2.5 py-1.5 text-xs font-mono"
              />
              <input
                type="text"
                value={newDomain}
                onChange={(e) => setNewDomain(e.target.value)}
                placeholder="Domain Hint"
                className="rounded border border-neutral-300 bg-white px-2.5 py-1.5 text-xs"
              />
              <button
                type="submit"
                className="inline-flex items-center justify-center gap-1 rounded border border-neutral-900 bg-neutral-900 px-3 py-1.5 text-xs font-medium text-white hover:bg-neutral-700"
              >
                <FilePlus2 className="h-3.5 w-3.5" /> Save Feed
              </button>
            </form>
          )}

          <div className="mt-3 overflow-x-auto rounded border border-neutral-300">
            <table className="w-full border-collapse text-left text-xs">
              <thead className="bg-[#f8f9fa] text-neutral-700">
                <tr>
                  <th className="border-b border-neutral-300 px-3 py-2 font-semibold">Enabled</th>
                  <th className="border-b border-neutral-300 px-3 py-2 font-semibold">Source</th>
                  <th className="border-b border-neutral-300 px-3 py-2 font-semibold">arXiv Query</th>
                  <th className="border-b border-neutral-300 px-3 py-2 font-semibold">Domain</th>
                  <th className="border-b border-neutral-300 px-3 py-2 font-semibold">Imported</th>
                  <th className="border-b border-neutral-300 px-3 py-2 font-semibold">Last Polled</th>
                  <th className="border-b border-neutral-300 px-3 py-2 font-semibold text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-neutral-200 bg-white">
                {loading && sources.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="px-3 py-4 text-center text-neutral-500">
                      Loading feeds...
                    </td>
                  </tr>
                ) : (
                  sources.map((src) => (
                    <tr key={src.id} className="hover:bg-[#f8f9fa]">
                      <td className="px-3 py-2">
                        <input
                          type="checkbox"
                          checked={src.enabled}
                          onChange={() => void handleToggleSource(src)}
                          className="h-3.5 w-3.5 cursor-pointer accent-neutral-900"
                        />
                      </td>
                      <td className="px-3 py-2 font-medium text-neutral-900">{src.name}</td>
                      <td className="px-3 py-2 font-mono text-[11px] text-neutral-700">
                        {src.query}
                      </td>
                      <td className="px-3 py-2 text-neutral-600">{src.domain_hint}</td>
                      <td className="px-3 py-2 text-neutral-700">
                        {src.total_papers_imported} papers · {src.total_concepts_added} topics
                      </td>
                      <td className="px-3 py-2 text-neutral-500">
                        {src.last_polled_at
                          ? new Date(src.last_polled_at).toLocaleString()
                          : "Never"}
                      </td>
                      <td className="px-3 py-2 text-right">
                        <button
                          onClick={() => void handleDeleteSource(src.id)}
                          title="Delete feed"
                          className="rounded p-1 text-neutral-400 hover:bg-red-50 hover:text-red-700"
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                        </button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </section>

        {/* Recent Pipeline Runs Audit Log */}
        <section>
          <h2 className="font-wiki-serif text-xl font-normal text-neutral-950 border-b border-neutral-300 pb-1.5">
            Recent Update Runs
          </h2>
          <div className="mt-3 overflow-x-auto rounded border border-neutral-300">
            <table className="w-full border-collapse text-left text-xs">
              <thead className="bg-[#f8f9fa] text-neutral-700">
                <tr>
                  <th className="border-b border-neutral-300 px-3 py-2 font-semibold">Time</th>
                  <th className="border-b border-neutral-300 px-3 py-2 font-semibold">Task</th>
                  <th className="border-b border-neutral-300 px-3 py-2 font-semibold">Trigger</th>
                  <th className="border-b border-neutral-300 px-3 py-2 font-semibold">Changes</th>
                  <th className="border-b border-neutral-300 px-3 py-2 font-semibold">Status</th>
                  <th className="border-b border-neutral-300 px-3 py-2 font-semibold">Summary</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-neutral-200 bg-white">
                {!status || status.recent_runs.length === 0 ? (
                  <tr>
                    <td colSpan={6} className="px-3 py-5 text-center text-neutral-500">
                      No pipeline runs recorded yet. Click any maintenance job above to run your first pass.
                    </td>
                  </tr>
                ) : (
                  status.recent_runs.map((run: PipelineRun) => (
                    <tr key={run.id} className="hover:bg-[#f8f9fa]">
                      <td className="px-3 py-2 whitespace-nowrap text-neutral-500">
                        <span className="inline-flex items-center gap-1">
                          <Clock className="h-3 w-3" />
                          {new Date(run.started_at).toLocaleString()}
                        </span>
                      </td>
                      <td className="px-3 py-2 font-mono text-[11px] font-semibold text-neutral-900">
                        {run.task_type}
                      </td>
                      <td className="px-3 py-2 capitalize text-neutral-600">{run.trigger}</td>
                      <td className="px-3 py-2 whitespace-nowrap text-neutral-800">
                        +{run.nodes_added} topics · +{run.edges_added} edges · {run.nodes_enriched} enriched
                      </td>
                      <td className="px-3 py-2">
                        <span
                          className={`inline-flex rounded px-1.5 py-0.5 text-[10px] font-semibold uppercase ${
                            run.status === "completed"
                              ? "bg-emerald-50 text-emerald-800"
                              : run.status === "failed"
                              ? "bg-red-50 text-red-800"
                              : "bg-amber-50 text-amber-800"
                          }`}
                        >
                          {run.status}
                        </span>
                      </td>
                      <td className="px-3 py-2 text-neutral-600">{run.summary}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </section>

        {/* Cloud Scheduler Automation Card */}
        <section className="rounded-[4px] border border-neutral-300 bg-[#f8f9fa] p-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 className="font-wiki-serif text-base font-bold text-neutral-950">
                Recurring Cloud Run Automation (Webhook Endpoint)
              </h3>
              <p className="mt-0.5 text-xs text-neutral-600">
                Schedule <code className="rounded bg-white px-1 py-0.5 font-mono">POST /api/pipeline/tick</code> via Google Cloud Scheduler (or set <code className="rounded bg-white px-1 py-0.5 font-mono">PIPELINE_AUTO_ENABLED=true</code> for an in-process timer).
              </p>
            </div>
            <button
              onClick={() => void handleCopyCron()}
              className="inline-flex items-center gap-1 rounded border border-neutral-300 bg-white px-2.5 py-1 text-xs font-medium text-neutral-800 hover:border-neutral-900"
            >
              {copiedCron ? (
                <>
                  <Check className="h-3.5 w-3.5 text-emerald-700" /> Copied
                </>
              ) : (
                <>
                  <Copy className="h-3.5 w-3.5" /> Copy gcloud command
                </>
              )}
            </button>
          </div>
          <pre className="mt-3 overflow-x-auto rounded border border-neutral-300 bg-white p-3 font-mono text-[11px] leading-relaxed text-neutral-800">
            {cronCmd}
          </pre>
        </section>
      </div>
    </div>
  );
}
