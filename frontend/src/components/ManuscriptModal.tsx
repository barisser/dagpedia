import { useEffect, useRef, useState } from "react";
import {
  AlertTriangle,
  BookOpen,
  CheckCircle2,
  FileUp,
  GitBranch,
  Loader2,
  ShieldCheck,
  Target,
  X,
} from "lucide-react";
import { api } from "../api/client";
import type { AIProviderStatus, ManuscriptIngestResult } from "../types/graph";

interface ManuscriptModalProps {
  onClose: () => void;
  onCommitted: (primaryConceptId: string) => Promise<void>;
  onOpenArticle: (nodeId: string) => void;
  onOpenResolver: () => void;
}

const SAMPLE_MANUSCRIPT = `Multi-Head Latent Attention (MLA): Low-Rank Key-Value Joint Compression for Efficient LLM Inference

Abstract
Standard Multi-Head Attention and Grouped-Query Attention remain bottlenecked by KV Cache memory bandwidth during long-context autoregressive decoding. We introduce Multi-Head Latent Attention (MLA), which projects keys and values jointly into a low-rank compressed latent vector before caching, and uses Decoupled Rotary Position Embeddings to preserve exact relative position sensitivity without preventing weight absorption.

1. Low-Rank KV Compression
Instead of storing full K and V matrices in HBM, MLA down-projects hidden states h_t into a compact latent vector c_t^KV via W^DKV and reconstructs keys and values on the fly via up-projection matrices W^UK and W^UV.

2. Matrix Absorption in Inference
During autoregressive decoding, W^UK can be absorbed directly into the query projection W^Q, and W^UV into the output projection W^O, avoiding materializing full-size K and V tensors in SRAM or HBM.

3. Decoupled Rotary Position Embedding
Because RoPE is position-dependent and non-commutative with W^UK, MLA allocates a small separate set of RoPE-carrying query and key heads concatenated with the compressed content heads.`;

export function ManuscriptModal({
  onClose,
  onCommitted,
  onOpenArticle,
  onOpenResolver,
}: ManuscriptModalProps) {
  const [inputMode, setInputMode] = useState<"pdf" | "paste">("pdf");
  const [file, setFile] = useState<File | null>(null);
  const [title, setTitle] = useState("");
  const [textContent, setTextContent] = useState("");
  const [domainHint, setDomainHint] = useState("");
  const [maxTotalNodes, setMaxTotalNodes] = useState(15);
  const [autoCommit, setAutoCommit] = useState(false);

  const [selectedProvider, setSelectedProvider] = useState<string>(
    () => localStorage.getItem("learngraph_ai_provider") || "gemini"
  );
  const [apiKey, setApiKey] = useState<string>(
    () => localStorage.getItem("learngraph_ai_key") || ""
  );

  const [providerStatus, setProviderStatus] = useState<AIProviderStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [committing, setCommitting] = useState(false);
  const [result, setResult] = useState<ManuscriptIngestResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    void api.getAIStatus().then(setProviderStatus).catch(() => {});
  }, []);

  const handleAnalyze = async (e?: React.FormEvent) => {
    e?.preventDefault();
    if (inputMode === "pdf" && !file) {
      setError("Please select a PDF manuscript file to upload.");
      return;
    }
    if (inputMode === "paste" && textContent.trim().length < 40) {
      setError("Please paste manuscript text (at least 40 characters).");
      return;
    }

    setError(null);
    setLoading(true);
    setResult(null);
    try {
      if (apiKey.trim()) {
        localStorage.setItem("learngraph_ai_provider", selectedProvider);
        localStorage.setItem("learngraph_ai_key", apiKey.trim());
      }
      const res = await api.ingestManuscript({
        file: inputMode === "pdf" ? file : null,
        title: title.trim() || undefined,
        textContent: inputMode === "paste" ? textContent : undefined,
        domainHint: domainHint || undefined,
        maxTotalNodes,
        autoCommit,
        provider: apiKey.trim() ? selectedProvider : undefined,
        apiKey: apiKey.trim() || undefined,
      });
      setResult(res);
      if (res.status === "committed") {
        await onCommitted(res.primary_concept_id);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Manuscript extraction failed");
    } finally {
      setLoading(false);
    }
  };

  const handleCommit = async () => {
    if (!result) return;
    setCommitting(true);
    setError(null);
    try {
      const updated = await api.commitIngestionJob(result.job_id);
      setResult({ ...result, status: updated.status });
      await onCommitted(result.primary_concept_id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Commit failed");
    } finally {
      setCommitting(false);
    }
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Ingest PDF Manuscript into Knowledge DAG"
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
    >
      <div className="flex max-h-[92vh] w-full max-w-5xl flex-col rounded border border-neutral-300 bg-white shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-neutral-300 bg-[#f8f9fa] px-5 py-3.5">
          <div>
            <h3 className="font-wiki-serif text-base font-bold text-neutral-900">
              Ingest Academic Manuscript (PDF / Text)
            </h3>
            <p className="text-xs text-neutral-600">
              Extracts atomic concepts from the paper and adds them as <strong>unsatisfied</strong> nodes — dependencies are resolved later by the Cleanup Job
            </p>
          </div>
          <div className="flex items-center gap-3">
            {providerStatus && (
              <span className="rounded border border-neutral-300 bg-white px-2 py-0.5 text-[11px] text-neutral-700">
                Provider:{" "}
                <strong className="uppercase">{providerStatus.active_provider}</strong>
              </span>
            )}
            <button
              onClick={onClose}
              className="rounded p-1 text-neutral-500 hover:bg-neutral-200 hover:text-neutral-900"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>

        {/* Body */}
        <div className="grid flex-1 grid-cols-1 lg:grid-cols-12 overflow-y-auto lg:overflow-hidden">
          {/* Left Input Panel */}
          <form
            onSubmit={(e) => void handleAnalyze(e)}
            className="lg:col-span-6 overflow-y-auto border-b lg:border-b-0 lg:border-r border-neutral-300 p-5 space-y-4"
          >
            {/* Mode Switch */}
            <div className="grid grid-cols-2 gap-1 rounded border border-neutral-300 bg-[#f8f9fa] p-1">
              <button
                type="button"
                onClick={() => setInputMode("pdf")}
                className={`rounded-[3px] py-1.5 text-xs font-medium transition ${
                  inputMode === "pdf"
                    ? "bg-neutral-900 text-white"
                    : "text-neutral-700 hover:bg-neutral-200"
                }`}
              >
                Upload PDF File
              </button>
              <button
                type="button"
                onClick={() => setInputMode("paste")}
                className={`rounded-[3px] py-1.5 text-xs font-medium transition ${
                  inputMode === "paste"
                    ? "bg-neutral-900 text-white"
                    : "text-neutral-700 hover:bg-neutral-200"
                }`}
              >
                Paste Manuscript / LaTeX
              </button>
            </div>

            {inputMode === "pdf" ? (
              <div>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="application/pdf,.pdf"
                  onChange={(e) => {
                    const f = e.target.files?.[0] || null;
                    setFile(f);
                    if (f && !title) {
                      setTitle(f.name.replace(/\.pdf$/i, "").replace(/[_-]+/g, " "));
                    }
                  }}
                  className="hidden"
                />
                <div
                  onClick={() => fileInputRef.current?.click()}
                  onDragOver={(e) => e.preventDefault()}
                  onDrop={(e) => {
                    e.preventDefault();
                    const f = e.dataTransfer.files?.[0];
                    if (f && f.name.toLowerCase().endsWith(".pdf")) {
                      setFile(f);
                      if (!title) {
                        setTitle(f.name.replace(/\.pdf$/i, "").replace(/[_-]+/g, " "));
                      }
                    }
                  }}
                  className="cursor-pointer rounded border-2 border-dashed border-neutral-400 bg-[#f8f9fa] p-6 text-center transition hover:border-neutral-900 hover:bg-white"
                >
                  <FileUp className="mx-auto h-7 w-7 text-neutral-600" />
                  {file ? (
                    <div className="mt-2">
                      <div className="font-wiki-serif text-sm font-bold text-neutral-900">
                        {file.name}
                      </div>
                      <div className="text-xs text-neutral-500">
                        {(file.size / 1024).toFixed(1)} KB · Click to replace
                      </div>
                    </div>
                  ) : (
                    <div className="mt-2">
                      <div className="text-xs font-semibold text-neutral-800">
                        Drop a PDF manuscript here, or click to browse
                      </div>
                      <div className="mt-0.5 text-[11px] text-neutral-500">
                        Parses up to 30 pages (arXiv papers, preprints, lecture notes)
                      </div>
                    </div>
                  )}
                </div>
              </div>
            ) : (
              <div>
                <div className="flex items-center justify-between">
                  <label className="text-[11px] font-bold uppercase tracking-wider text-neutral-600">
                    Manuscript Text / LaTeX
                  </label>
                  <button
                    type="button"
                    onClick={() => {
                      setTitle("Multi-Head Latent Attention (MLA)");
                      setTextContent(SAMPLE_MANUSCRIPT);
                    }}
                    className="text-[11px] font-medium text-[#0645ad] hover:underline"
                  >
                    Load Sample Paper (MLA)
                  </button>
                </div>
                <textarea
                  rows={8}
                  value={textContent}
                  onChange={(e) => setTextContent(e.target.value)}
                  placeholder="Paste paper title, abstract, and method sections..."
                  className="mt-1 w-full rounded border border-neutral-300 bg-[#f8f9fa] p-2.5 font-mono text-xs text-neutral-900 focus:border-neutral-900 focus:bg-white focus:outline-none"
                />
              </div>
            )}

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-[11px] font-bold uppercase tracking-wider text-neutral-600">
                  Title Override (Optional)
                </label>
                <input
                  type="text"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="Auto-detected from manuscript"
                  className="mt-1 w-full rounded border border-neutral-300 bg-white px-2.5 py-1.5 text-xs text-neutral-900 focus:border-neutral-900 focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-[11px] font-bold uppercase tracking-wider text-neutral-600">
                  Domain Hint
                </label>
                <select
                  value={domainHint}
                  onChange={(e) => setDomainHint(e.target.value)}
                  className="mt-1 w-full rounded border border-neutral-300 bg-white px-2.5 py-1.5 text-xs text-neutral-900"
                >
                  <option value="">Auto-detect</option>
                  <option value="Frontier Research">Frontier Research</option>
                  <option value="Machine Learning">Machine Learning</option>
                  <option value="Mathematics">Mathematics</option>
                  <option value="Physics">Physics</option>
                  <option value="Computer Science">Computer Science</option>
                  <option value="Biology">Biology</option>
                  <option value="Economics">Economics</option>
                </select>
              </div>
            </div>

            <div className="flex flex-wrap items-center justify-between gap-3 text-xs text-neutral-700">
              <label className="flex items-center gap-1.5">
                <span>Max total new nodes to add:</span>
                <input
                  type="number"
                  min={3}
                  max={40}
                  value={maxTotalNodes}
                  onChange={(e) => setMaxTotalNodes(Number(e.target.value) || 15)}
                  className="w-16 rounded border border-neutral-300 px-2 py-1 text-center text-xs"
                />
              </label>

              <label className="flex items-center gap-1.5 cursor-pointer select-none">
                <input
                  type="checkbox"
                  checked={autoCommit}
                  onChange={(e) => setAutoCommit(e.target.checked)}
                  className="rounded border-neutral-400"
                />
                Commit immediately without preview
              </label>
            </div>

            {/* AI Provider & Key Box (critical for deep manuscript decomposition) */}
            {providerStatus &&
              providerStatus.active_provider === "heuristic" &&
              !apiKey.trim() && (
                <div className="rounded border border-amber-400 bg-amber-50 p-3 text-[11px] text-amber-950 space-y-1">
                  <div className="font-bold">
                    Offline Heuristic Mode Active (No Server LLM Key Configured)
                  </div>
                  <p>
                    Without an LLM API key, PDF extraction uses basic regex heuristics and produces simplistic nodes. Paste a{" "}
                    <strong>Gemini, OpenAI, or Anthropic API key</strong> below (or set it in{" "}
                    <code className="font-mono">backend/.env</code>) for deep research-grade decomposition and multi-hop recursive backtracking.
                  </p>
                </div>
              )}

            <div className="grid grid-cols-12 gap-2 rounded border border-neutral-300 bg-[#f8f9fa] p-2.5">
              <div className="col-span-4">
                <label className="block text-[10px] font-bold uppercase tracking-wider text-neutral-600">
                  LLM Provider
                </label>
                <select
                  value={selectedProvider}
                  onChange={(e) => setSelectedProvider(e.target.value)}
                  className="mt-1 w-full rounded border border-neutral-300 bg-white px-2 py-1 text-xs text-neutral-900"
                >
                  <option value="gemini">Gemini</option>
                  <option value="openai">OpenAI</option>
                  <option value="anthropic">Anthropic</option>
                </select>
              </div>
              <div className="col-span-8">
                <label className="block text-[10px] font-bold uppercase tracking-wider text-neutral-600">
                  API Key (Optional if set in backend/.env)
                </label>
                <input
                  type="password"
                  value={apiKey}
                  onChange={(e) => setApiKey(e.target.value)}
                  placeholder="Paste API key for deep LLM paper extraction..."
                  className="mt-1 w-full rounded border border-neutral-300 bg-white px-2.5 py-1 text-xs text-neutral-900 focus:border-neutral-900 focus:outline-none"
                />
              </div>
            </div>

            {/* Enforced Graph Rules Box */}
            <div className="rounded border border-neutral-300 bg-[#f8f9fa] p-3 text-[11px] text-neutral-700 space-y-1">
              <div className="flex items-center gap-1.5 font-bold uppercase tracking-wider text-neutral-900">
                <ShieldCheck className="h-3.5 w-3.5 text-emerald-700" />
                Enforced DAG Quality Rules
              </div>
              <ul className="list-disc pl-4 space-y-0.5">
                <li><strong>1 Topic per Node</strong>: Wiki-page granularity; overloaded nodes are flagged.</li>
                <li><strong>Fast 1-Pass Extraction</strong>: New paper concepts enter as <strong>unsatisfied</strong> so upload never times out.</li>
                <li><strong>Deferred Cleanup Job</strong>: Use <strong>Cleanup (N)</strong> afterward to resolve 1-step prerequisites layer-by-layer without duplicates.</li>
              </ul>
            </div>

            {error && (
              <div className="flex items-center gap-2 rounded border border-red-300 bg-red-50 px-3 py-2 text-xs text-red-800">
                <AlertTriangle className="h-4 w-4 shrink-0" />
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="flex w-full items-center justify-center gap-2 rounded border border-neutral-900 bg-neutral-900 py-2 text-xs font-medium text-white hover:bg-neutral-700 disabled:opacity-60"
            >
              {loading && <Loader2 className="h-3.5 w-3.5 animate-spin" />}
              {loading
                ? "Extracting Atomic Concepts from Manuscript..."
                : "Extract Concept List (Mark Unsatisfied)"}
            </button>
          </form>

          {/* Right Audit & Preview Panel */}
          <div className="lg:col-span-6 flex flex-col overflow-hidden bg-[#f8f9fa]">
            <div className="border-b border-neutral-300 px-4 py-2.5 text-[11px] font-bold uppercase tracking-wider text-neutral-600">
              Extraction Preview &amp; Pedagogical Rule Audit
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-3.5">
              {!result ? (
                <div className="rounded border border-dashed border-neutral-300 bg-white p-8 text-center text-xs text-neutral-500">
                  Upload a PDF manuscript or paste paper text to extract atomic concepts, recursively backtrack 1-step prerequisites, and audit every edge before merging into the DAG.
                </div>
              ) : (
                <>
                  {/* Summary & Audit Status */}
                  <div className="rounded border border-neutral-300 bg-white p-3.5 space-y-2.5">
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <div className="font-wiki-serif text-sm font-bold text-neutral-900">
                          {result.manuscript_title}
                        </div>
                        <div className="text-[11px] text-neutral-500">
                          {result.pages_parsed > 0 ? `${result.pages_parsed} PDF pages · ` : ""}
                          +{result.extracted_nodes.length} atomic nodes · +{result.extracted_edges.length} edges
                        </div>
                      </div>
                      <span
                        className={`shrink-0 whitespace-nowrap rounded border px-2 py-0.5 text-[10px] font-bold uppercase ${
                          result.pedagogical_audit.rules_passed
                            ? "border-emerald-700 bg-emerald-50 text-emerald-800"
                            : "border-amber-600 bg-amber-50 text-amber-800"
                        }`}
                      >
                        {result.pedagogical_audit.rules_passed
                          ? "Rules Passed"
                          : "Audit Warnings"}
                      </span>
                    </div>

                    <div className="grid grid-cols-3 gap-2 text-center text-[11px]">
                      <div className="rounded border border-neutral-200 bg-[#f8f9fa] p-1.5">
                        <div className="font-bold text-neutral-900">
                          Δ ≤ {result.pedagogical_audit.max_difficulty_jump_observed}
                        </div>
                        <div className="text-[10px] text-neutral-500">Max Step Jump</div>
                      </div>
                      <div className="rounded border border-neutral-200 bg-[#f8f9fa] p-1.5">
                        <div className="font-bold text-amber-800">
                          {
                            result.extracted_nodes.filter(
                              (n) => n.satisfaction_status === "unsatisfied"
                            ).length
                          }
                        </div>
                        <div className="text-[10px] text-neutral-500">Queued Unsatisfied</div>
                      </div>
                      <div className="rounded border border-neutral-200 bg-[#f8f9fa] p-1.5">
                        <div className="font-bold text-neutral-900">
                          {result.connected_anchor_ids.length}
                        </div>
                        <div className="text-[10px] text-neutral-500">DAG Anchors</div>
                      </div>
                    </div>

                    {result.connected_anchor_ids.length > 0 && (
                      <div className="flex flex-wrap items-center gap-1 text-[11px]">
                        <span className="inline-flex items-center gap-1 text-neutral-600">
                          <GitBranch className="h-3 w-3" /> Grounded at:
                        </span>
                        {result.connected_anchor_ids.map((aid) => (
                          <span
                            key={aid}
                            className="rounded border border-neutral-300 bg-[#f8f9fa] px-1.5 py-0.5 font-mono text-[10px] text-neutral-800"
                          >
                            {aid}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>

                  {/* Extracted Atomic Nodes */}
                  <div className="rounded border border-neutral-300 bg-white overflow-hidden">
                    <div className="border-b border-neutral-200 bg-[#eaecf0] px-3 py-1.5 text-[11px] font-bold text-neutral-800">
                      Atomic Nodes to Add ({result.extracted_nodes.length})
                    </div>
                    <div className="max-h-44 overflow-y-auto divide-y divide-neutral-200">
                      {result.extracted_nodes.map((n, idx) => {
                        const nid = String(n.id || idx);
                        return (
                          <div
                            key={nid}
                            className="flex items-center justify-between gap-2 px-3 py-2 text-xs"
                          >
                            <div className="min-w-0">
                              <div className="flex items-center gap-1.5">
                                <span className="font-wiki-serif font-bold text-neutral-900 truncate">
                                  {String(n.title || nid)}
                                </span>
                                {nid === result.primary_concept_id && (
                                  <span className="shrink-0 rounded bg-neutral-900 px-1.5 py-0.2 text-[9px] font-bold uppercase text-white">
                                    Primary
                                  </span>
                                )}
                              </div>
                              <div className="text-[11px] text-neutral-500 truncate">
                                {String(n.domain || "")} · Lv.{String(n.difficulty ?? 4)}
                              </div>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>

                  {/* Directed 1-Step Edges */}
                  <div className="rounded border border-neutral-300 bg-white overflow-hidden">
                    <div className="border-b border-neutral-200 bg-[#eaecf0] px-3 py-1.5 text-[11px] font-bold text-neutral-800">
                      1-Step Prerequisite Edges ({result.extracted_edges.length})
                    </div>
                    <div className="max-h-36 overflow-y-auto divide-y divide-neutral-200">
                      {result.extracted_edges.map((e, idx) => (
                        <div key={idx} className="px-3 py-1.5 text-[11px]">
                          <div className="font-mono text-neutral-900">
                            {String(e.source_id)} → {String(e.target_id)}
                          </div>
                          {Boolean(e.rationale) && (
                            <div className="text-neutral-500">{String(e.rationale)}</div>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Commit / View Actions */}
                  <div className="flex flex-wrap items-center justify-end gap-2">
                    {result.status === "preview_ready" ? (
                      <button
                        onClick={() => void handleCommit()}
                        disabled={committing}
                        className="inline-flex items-center gap-1.5 rounded border border-emerald-800 bg-emerald-700 px-4 py-2 text-xs font-medium text-white hover:bg-emerald-800 disabled:opacity-60"
                      >
                        {committing ? (
                          <Loader2 className="h-3.5 w-3.5 animate-spin" />
                        ) : (
                          <CheckCircle2 className="h-3.5 w-3.5" />
                        )}
                        Commit to Live DAG
                      </button>
                    ) : (
                      <>
                        <button
                          onClick={() => {
                            onClose();
                            onOpenResolver();
                          }}
                          className="inline-flex items-center gap-1.5 rounded border border-amber-700 bg-amber-50 px-3 py-1.5 text-xs font-medium text-amber-950 hover:bg-amber-100"
                        >
                          Open Cleanup Job
                        </button>
                        <button
                          onClick={() => {
                            onOpenArticle(result.primary_concept_id);
                            onClose();
                          }}
                          className="inline-flex items-center gap-1.5 rounded border border-neutral-300 bg-white px-3 py-1.5 text-xs font-medium text-neutral-800 hover:bg-neutral-100"
                        >
                          <BookOpen className="h-3.5 w-3.5" /> Open Primary Article
                        </button>
                        <button
                          onClick={onClose}
                          className="inline-flex items-center gap-1.5 rounded border border-neutral-900 bg-neutral-900 px-3 py-1.5 text-xs font-medium text-white hover:bg-neutral-700"
                        >
                          <Target className="h-3.5 w-3.5" /> View on DAG
                        </button>
                      </>
                    )}
                  </div>
                </>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
