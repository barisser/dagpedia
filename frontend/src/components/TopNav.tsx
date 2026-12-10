import { useEffect, useRef, useState } from "react";
import {
  BookOpen,
  Check,
  DatabaseZap,
  FileUp,
  GraduationCap,
  Plus,
  Search,
  Share2,
  X,
} from "lucide-react";
import { api } from "../api/client";
import type { LearnerProfile, SearchResult } from "../types/graph";

interface TopNavProps {
  profile: LearnerProfile | null;
  unsatisfiedCount: number;
  shareUrl: string;
  onClickHome: () => void;
  onSelectSearchTarget: (nodeId: string) => void;
  onOpenConceptPage: (nodeId: string) => void;
  onOpenBacktrack: (initialKeyword?: string) => void;
  onOpenManuscript: () => void;
  onOpenResolver: () => void;
  onOpenDiagnostic: () => void;
  onOpenIngestion: () => void;
}

export function TopNav({
  profile,
  unsatisfiedCount,
  shareUrl,
  onClickHome,
  onSelectSearchTarget,
  onOpenConceptPage,
  onOpenBacktrack,
  onOpenManuscript,
  onOpenResolver,
  onOpenDiagnostic,
  onOpenIngestion,
}: TopNavProps) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchResult[]>([]);
  const [open, setOpen] = useState(false);
  const [copied, setCopied] = useState(false);
  const boxRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const q = query.trim();
    if (!q) {
      setResults([]);
      return;
    }
    const timer = setTimeout(async () => {
      try {
        const res = await api.searchNodes(q);
        setResults(res);
        setOpen(true);
      } catch {
        setResults([]);
      }
    }, 150);
    return () => clearTimeout(timer);
  }, [query]);

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (boxRef.current && !boxRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  const handleCopyShare = async () => {
    if (!shareUrl) return;
    try {
      await navigator.clipboard.writeText(shareUrl);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      window.prompt("Copy your shareable knowledge profile link:", shareUrl);
    }
  };

  return (
    <header className="z-30 flex h-14 shrink-0 items-center justify-between gap-4 border-b border-neutral-300 bg-white px-4">
      {/* Academic Wordmark */}
      <button
        onClick={onClickHome}
        className="flex items-center gap-2.5 shrink-0 text-left group"
      >
        <div className="flex h-8 w-8 items-center justify-center rounded border border-neutral-800 bg-neutral-900 text-white">
          <BookOpen className="h-4 w-4" />
        </div>
        <div className="leading-tight">
          <div className="font-wiki-serif text-lg font-bold tracking-tight text-neutral-900 group-hover:underline">
            DAGpedia
          </div>
          <div className="text-[10px] uppercase tracking-widest text-neutral-500">
            Universal Academic DAG
          </div>
        </div>
      </button>

      {/* Search Bar */}
      <div ref={boxRef} className="relative flex-1 max-w-xl">
        <div className="relative flex items-center">
          <Search className="pointer-events-none absolute left-3 h-4 w-4 text-neutral-500" />
          <input
            type="text"
            value={query}
            onFocus={() => query.trim().length > 0 && setOpen(true)}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search a concept or type any new keyword to add & backtrack..."
            className="w-full rounded border border-neutral-300 bg-[#f8f9fa] py-1.5 pl-9 pr-8 text-sm text-neutral-900 placeholder:text-neutral-500 focus:border-neutral-800 focus:bg-white focus:outline-none"
          />
          {query && (
            <button
              onClick={() => {
                setQuery("");
                setResults([]);
                setOpen(false);
              }}
              className="absolute right-2 rounded p-1 text-neutral-500 hover:bg-neutral-200 hover:text-neutral-900"
            >
              <X className="h-3.5 w-3.5" />
            </button>
          )}
        </div>

        {open && query.trim().length >= 2 && (
          <div className="absolute left-0 right-0 top-10 z-50 max-h-96 overflow-y-auto rounded border border-neutral-300 bg-white shadow-lg divide-y divide-neutral-200">
            {results.length > 0 && (
              <div className="bg-[#f8f9fa] px-3 py-1.5 text-[11px] font-medium text-neutral-600">
                Existing concepts in the DAG
              </div>
            )}
            {results.map((r) => (
              <div
                key={r.node.id}
                className="flex items-start justify-between gap-3 px-3 py-2 hover:bg-[#f8f9fa]"
              >
                <button
                  onClick={() => {
                    onSelectSearchTarget(r.node.id);
                    setOpen(false);
                    setQuery("");
                  }}
                  className="min-w-0 flex-1 text-left"
                >
                  <div className="font-wiki-serif text-sm font-bold text-[#0645ad] hover:underline">
                    {r.node.title}
                  </div>
                  <div className="mt-0.5 line-clamp-1 text-xs text-neutral-600">
                    {r.node.summary}
                  </div>
                  <div className="mt-0.5 text-[11px] text-neutral-500">
                    {r.node.domain} · Lv.{r.node.difficulty} · {r.match_reason}
                  </div>
                </button>
                <div className="flex shrink-0 items-center gap-1.5 pt-0.5">
                  <button
                    onClick={() => {
                      onOpenConceptPage(r.node.id);
                      setOpen(false);
                      setQuery("");
                    }}
                    className="rounded border border-neutral-300 bg-white px-2 py-1 text-[11px] font-medium text-neutral-800 hover:bg-neutral-100"
                  >
                    Article
                  </button>
                  <button
                    onClick={() => {
                      onSelectSearchTarget(r.node.id);
                      setOpen(false);
                      setQuery("");
                    }}
                    className="rounded border border-neutral-900 bg-neutral-900 px-2 py-1 text-[11px] font-medium text-white hover:bg-neutral-700"
                  >
                    Trace Path
                  </button>
                </div>
              </div>
            ))}
            <button
              onClick={() => {
                const kw = query.trim();
                setOpen(false);
                setQuery("");
                onOpenBacktrack(kw);
              }}
              className="flex w-full items-center justify-between gap-2 bg-[#f8f9fa] px-3 py-2.5 text-left text-xs font-medium text-neutral-900 hover:bg-blue-50/70"
            >
              <span className="flex min-w-0 items-center gap-1.5">
                <Plus className="h-3.5 w-3.5 shrink-0 text-[#0645ad]" />
                <span className="truncate">
                  Add <strong className="font-wiki-serif">&ldquo;{query.trim()}&rdquo;</strong> &amp; backtrack prerequisites
                </span>
              </span>
              <span className="shrink-0 text-[11px] font-semibold text-[#0645ad]">
                AI Backtrack →
              </span>
            </button>
          </div>
        )}
      </div>

      {/* Right Actions */}
      <div className="flex items-center gap-2 shrink-0">
        {profile && (
          <div className="hidden lg:flex items-center gap-2 rounded border border-neutral-300 bg-[#f8f9fa] px-2.5 py-1 text-xs text-neutral-700">
            <span className="font-semibold text-emerald-800">
              {profile.stats.known} known
            </span>
            <span className="text-neutral-300">|</span>
            <span className="font-semibold text-amber-800">
              {profile.stats.familiar} familiar
            </span>
            <span className="text-neutral-300">|</span>
            <span className="font-semibold text-neutral-700">
              {profile.stats.unknown} unknown
            </span>
            <span className="text-neutral-300">|</span>
            <span className="font-semibold text-[#0645ad]">
              {profile.stats.frontier_count} frontier
            </span>
          </div>
        )}

        <button
          onClick={() => onOpenBacktrack("")}
          className="inline-flex items-center gap-1.5 rounded border border-neutral-900 bg-neutral-900 px-2.5 py-1.5 text-xs font-medium text-white transition hover:bg-neutral-700"
        >
          <Plus className="h-3.5 w-3.5" />
          <span className="hidden sm:inline">Add Concept</span>
        </button>

        <button
          onClick={onOpenManuscript}
          className="inline-flex items-center gap-1.5 rounded border border-neutral-800 bg-white px-2.5 py-1.5 text-xs font-medium text-neutral-900 transition hover:bg-[#f8f9fa]"
        >
          <FileUp className="h-3.5 w-3.5" />
          <span className="hidden sm:inline">Ingest PDF</span>
        </button>

        <button
          onClick={onOpenResolver}
          title="Run Dependency Cleanup Job on unsatisfied nodes"
          className={`inline-flex items-center gap-1.5 rounded border px-2.5 py-1.5 text-xs font-medium transition ${
            unsatisfiedCount > 0
              ? "border-amber-700 bg-amber-50 text-amber-950 hover:bg-amber-100"
              : "border-neutral-300 bg-white text-neutral-700 hover:bg-[#f8f9fa]"
          }`}
        >
          <span>Cleanup ({unsatisfiedCount})</span>
        </button>

        <button
          onClick={onOpenDiagnostic}
          className="inline-flex items-center gap-1.5 rounded border border-neutral-300 bg-white px-2.5 py-1.5 text-xs font-medium text-neutral-800 transition hover:bg-[#f8f9fa]"
        >
          <GraduationCap className="h-3.5 w-3.5" />
          <span className="hidden md:inline">Assess</span>
        </button>

        <button
          onClick={onOpenIngestion}
          className="inline-flex items-center gap-1.5 rounded border border-neutral-300 bg-white px-2.5 py-1.5 text-xs font-medium text-neutral-800 transition hover:bg-[#f8f9fa]"
        >
          <DatabaseZap className="h-3.5 w-3.5" />
          <span className="hidden xl:inline">Bulk JSON</span>
        </button>

        <button
          onClick={handleCopyShare}
          title="Copy shareable link to your knowledge state"
          className="inline-flex items-center gap-1 rounded border border-neutral-300 bg-white px-2 py-1.5 text-xs font-medium text-neutral-700 transition hover:bg-[#f8f9fa]"
        >
          {copied ? (
            <Check className="h-3.5 w-3.5 text-emerald-700" />
          ) : (
            <Share2 className="h-3.5 w-3.5" />
          )}
          <span className="hidden xl:inline">{copied ? "Copied" : "Share"}</span>
        </button>
      </div>
    </header>
  );
}
