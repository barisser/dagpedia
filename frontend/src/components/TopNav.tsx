import { useEffect, useRef, useState } from "react";
import {
  Check,
  ChevronDown,
  DatabaseZap,
  FileUp,
  GraduationCap,
  LogOut,
  Plus,
  Search,
  Share2,
  Wrench,
  X,
} from "lucide-react";
import { api } from "../api/client";
import type { AuthUser, LearnerProfile, SearchResult } from "../types/graph";

export type AppSection = "explore" | "article" | "paths" | "graph" | "pipeline";

interface TopNavProps {
  activeSection: AppSection;
  profile: LearnerProfile | null;
  user: AuthUser | null;
  unsatisfiedCount: number;
  shareUrl: string;
  onNavigateSection: (section: Exclude<AppSection, "article">) => void;
  onSelectSearchTarget: (nodeId: string) => void;
  onOpenConceptPage: (nodeId: string) => void;
  onOpenBacktrack: (initialKeyword?: string) => void;
  onOpenManuscript: () => void;
  onOpenResolver: () => void;
  onOpenDiagnostic: () => void;
  onOpenIngestion: () => void;
  onOpenAuth: () => void;
  onLogout: () => void;
}

export function TopNav({
  activeSection,
  profile,
  user,
  unsatisfiedCount,
  shareUrl,
  onNavigateSection,
  onSelectSearchTarget,
  onOpenConceptPage,
  onOpenBacktrack,
  onOpenManuscript,
  onOpenResolver,
  onOpenDiagnostic,
  onOpenIngestion,
  onOpenAuth,
  onLogout,
}: TopNavProps) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchResult[]>([]);
  const [open, setOpen] = useState(false);
  const [copied, setCopied] = useState(false);
  const [contributeOpen, setContributeOpen] = useState(false);
  const [userMenuOpen, setUserMenuOpen] = useState(false);
  const boxRef = useRef<HTMLDivElement>(null);
  const contributeRef = useRef<HTMLDivElement>(null);
  const userMenuRef = useRef<HTMLDivElement>(null);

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
      if (contributeRef.current && !contributeRef.current.contains(e.target as Node)) {
        setContributeOpen(false);
      }
      if (userMenuRef.current && !userMenuRef.current.contains(e.target as Node)) {
        setUserMenuOpen(false);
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

  const navItems: Array<{
    id: Exclude<AppSection, "article">;
    label: string;
    badge?: number;
  }> = [
    { id: "explore", label: "Explore" },
    { id: "paths", label: "Paths" },
    { id: "graph", label: "Atlas Graph" },
    {
      id: "pipeline",
      label: "Pipeline",
      badge: unsatisfiedCount > 0 ? unsatisfiedCount : undefined,
    },
  ];

  return (
    <header className="z-30 flex h-14 shrink-0 items-center justify-between gap-4 border-b border-neutral-200/90 bg-white/95 px-5 backdrop-blur-xs">
      {/* Left: Clean Wordmark + Quiet Editorial Nav Links */}
      <div className="flex items-center gap-7 shrink-0">
        <button
          onClick={() => onNavigateSection("explore")}
          className="flex items-baseline gap-2 text-left group"
        >
          <span className="font-wiki-serif text-[21px] font-bold tracking-tight text-neutral-950">
            DAGpedia
          </span>
          <span className="hidden lg:inline text-[11px] font-medium text-neutral-400">
            Knowledge Atlas
          </span>
        </button>

        <nav className="hidden md:flex h-14 items-center gap-5">
          {navItems.map((item) => {
            const active =
              activeSection === item.id ||
              (activeSection === "article" && item.id === "explore");
            return (
              <button
                key={item.id}
                onClick={() => onNavigateSection(item.id)}
                className={`relative flex h-full items-center gap-1.5 text-[13px] font-medium transition ${
                  active
                    ? "text-neutral-950"
                    : "text-neutral-500 hover:text-neutral-900"
                }`}
              >
                <span>{item.label}</span>
                {item.badge !== undefined && (
                  <span className="rounded-full bg-amber-100 px-1.5 py-0 text-[10px] font-semibold text-amber-900">
                    {item.badge}
                  </span>
                )}
                {active && (
                  <span className="absolute bottom-0 left-0 right-0 h-[2px] bg-neutral-950" />
                )}
              </button>
            );
          })}
        </nav>
      </div>

      {/* Center: Quiet Inline Search */}
      <div ref={boxRef} className="relative flex-1 max-w-sm">
        <div className="relative flex items-center">
          <Search className="pointer-events-none absolute left-3 h-3.5 w-3.5 text-neutral-400" />
          <input
            type="text"
            value={query}
            onFocus={() => query.trim().length > 0 && setOpen(true)}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search articles..."
            className="w-full rounded-full border border-neutral-200 bg-[#f7f7f5] py-1.5 pl-8 pr-7 text-xs text-neutral-900 placeholder:text-neutral-400 transition focus:border-neutral-400 focus:bg-white focus:outline-none"
          />
          {query && (
            <button
              onClick={() => {
                setQuery("");
                setResults([]);
                setOpen(false);
              }}
              className="absolute right-2 rounded-full p-0.5 text-neutral-400 hover:bg-neutral-200 hover:text-neutral-900"
            >
              <X className="h-3 w-3" />
            </button>
          )}
        </div>

        {open && query.trim().length >= 2 && (
          <div className="absolute left-0 right-0 top-10 z-50 max-h-96 overflow-y-auto rounded-lg border border-neutral-200 bg-white shadow-xl divide-y divide-neutral-100">
            {results.map((r) => (
              <div
                key={r.node.id}
                className="flex items-start justify-between gap-3 px-3.5 py-2.5 hover:bg-[#fafaf8]"
              >
                <button
                  onClick={() => {
                    onOpenConceptPage(r.node.id);
                    setOpen(false);
                    setQuery("");
                  }}
                  className="min-w-0 flex-1 text-left"
                >
                  <div className="font-wiki-serif text-sm font-semibold text-neutral-950 hover:text-[#0645ad]">
                    {r.node.title}
                  </div>
                  <div className="mt-0.5 text-[11px] text-neutral-500">
                    {r.node.domain} · Level {r.node.difficulty}
                  </div>
                </button>
                <div className="flex shrink-0 items-center gap-1.5 pt-0.5">
                  <button
                    onClick={() => {
                      onSelectSearchTarget(r.node.id);
                      setOpen(false);
                      setQuery("");
                    }}
                    className="rounded-md px-2 py-1 text-[11px] font-medium text-[#0645ad] hover:bg-blue-50"
                  >
                    Path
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
              className="flex w-full items-center justify-between gap-2 bg-[#fafaf8] px-3.5 py-2.5 text-left text-xs font-medium text-[#0645ad] hover:bg-blue-50/60"
            >
              <span className="truncate">
                Add &ldquo;{query.trim()}&rdquo; &amp; backtrack prerequisites
              </span>
              <span className="shrink-0">→</span>
            </button>
          </div>
        )}
      </div>

      {/* Right: Quiet Utilities */}
      <div className="flex items-center gap-3 shrink-0 text-xs">
        {profile && profile.stats.known > 0 && (
          <span className="hidden xl:inline text-[12px] text-neutral-500 tabular-nums">
            <strong className="font-semibold text-emerald-700">{profile.stats.known}</strong> mastered
          </span>
        )}

        <button
          onClick={onOpenDiagnostic}
          className="hidden sm:inline-flex items-center gap-1.5 rounded-full px-2.5 py-1.5 text-xs font-medium text-neutral-600 transition hover:bg-neutral-100 hover:text-neutral-950"
        >
          <GraduationCap className="h-3.5 w-3.5" />
          <span>Calibrate</span>
        </button>

        {/* Contribute Dropdown */}
        <div ref={contributeRef} className="relative">
          <button
            onClick={() => setContributeOpen((prev) => !prev)}
            className="inline-flex items-center gap-1 rounded-full border border-neutral-200 bg-white px-3 py-1.5 text-xs font-medium text-neutral-800 transition hover:border-neutral-400 hover:bg-[#fafaf8]"
          >
            <Plus className="h-3.5 w-3.5" />
            <span className="hidden sm:inline">Add</span>
            <ChevronDown className="h-3 w-3 text-neutral-400" />
          </button>

          {contributeOpen && (
            <div className="absolute right-0 top-10 z-50 w-60 rounded-lg border border-neutral-200 bg-white py-1.5 shadow-xl">
              <button
                onClick={() => {
                  setContributeOpen(false);
                  onOpenBacktrack("");
                }}
                className="flex w-full items-center gap-2.5 px-3.5 py-2 text-left text-xs text-neutral-800 hover:bg-[#fafaf8]"
              >
                <Plus className="h-3.5 w-3.5 text-[#0645ad]" />
                <div>
                  <div className="font-semibold text-neutral-900">Add Concept</div>
                  <div className="text-[11px] text-neutral-500">Backtrack prerequisites with AI</div>
                </div>
              </button>
              <button
                onClick={() => {
                  setContributeOpen(false);
                  onOpenManuscript();
                }}
                className="flex w-full items-center gap-2.5 px-3.5 py-2 text-left text-xs text-neutral-800 hover:bg-[#fafaf8]"
              >
                <FileUp className="h-3.5 w-3.5 text-[#0645ad]" />
                <div>
                  <div className="font-semibold text-neutral-900">Import Paper PDF</div>
                  <div className="text-[11px] text-neutral-500">Extract concepts from a manuscript</div>
                </div>
              </button>
              <button
                onClick={() => {
                  setContributeOpen(false);
                  onOpenResolver();
                }}
                className="flex w-full items-center gap-2.5 px-3.5 py-2 text-left text-xs text-neutral-800 hover:bg-[#fafaf8]"
              >
                <Wrench className="h-3.5 w-3.5 text-amber-700" />
                <div>
                  <div className="font-semibold text-neutral-900">
                    Dependency Cleanup ({unsatisfiedCount})
                  </div>
                  <div className="text-[11px] text-neutral-500">Resolve unsatisfied nodes</div>
                </div>
              </button>
              <button
                onClick={() => {
                  setContributeOpen(false);
                  onOpenIngestion();
                }}
                className="flex w-full items-center gap-2.5 px-3.5 py-2 text-left text-xs text-neutral-800 hover:bg-[#fafaf8]"
              >
                <DatabaseZap className="h-3.5 w-3.5 text-neutral-600" />
                <div>
                  <div className="font-semibold text-neutral-900">Bulk JSON Import</div>
                  <div className="text-[11px] text-neutral-500">Batch import structured nodes</div>
                </div>
              </button>
              <div className="my-1 border-t border-neutral-100" />
              <button
                onClick={() => {
                  void handleCopyShare();
                }}
                className="flex w-full items-center gap-2.5 px-3.5 py-2 text-left text-xs text-neutral-700 hover:bg-[#fafaf8]"
              >
                {copied ? (
                  <Check className="h-3.5 w-3.5 text-emerald-700" />
                ) : (
                  <Share2 className="h-3.5 w-3.5 text-neutral-500" />
                )}
                <span>{copied ? "Progress link copied" : "Share progress link"}</span>
              </button>
            </div>
          )}
        </div>

        {/* Auth */}
        {user ? (
          <div ref={userMenuRef} className="relative">
            <button
              onClick={() => setUserMenuOpen((prev) => !prev)}
              title={`Signed in as ${user.email}`}
              className="inline-flex items-center gap-1.5 rounded-full border border-neutral-200 bg-white p-1 pr-2.5 text-xs font-medium text-neutral-800 transition hover:border-neutral-400"
            >
              {user.avatar_url ? (
                <img
                  src={user.avatar_url}
                  alt={user.name}
                  referrerPolicy="no-referrer"
                  className="h-5 w-5 rounded-full object-cover"
                />
              ) : (
                <span className="flex h-5 w-5 items-center justify-center rounded-full bg-neutral-900 text-[10px] font-bold text-white">
                  {user.name.charAt(0).toUpperCase()}
                </span>
              )}
              <span className="hidden lg:inline max-w-[96px] truncate">{user.name}</span>
            </button>

            {userMenuOpen && (
              <div className="absolute right-0 top-10 z-50 w-56 rounded-lg border border-neutral-200 bg-white shadow-xl">
                <div className="border-b border-neutral-100 px-3.5 py-2.5">
                  <div className="truncate text-xs font-semibold text-neutral-900">
                    {user.name}
                  </div>
                  <div className="truncate text-[11px] text-neutral-500">{user.email}</div>
                </div>
                <div className="p-1">
                  <button
                    onClick={() => {
                      setUserMenuOpen(false);
                      void onLogout();
                    }}
                    className="flex w-full items-center gap-2 rounded-md px-2.5 py-1.5 text-left text-xs font-medium text-neutral-700 hover:bg-neutral-100 hover:text-neutral-950"
                  >
                    <LogOut className="h-3.5 w-3.5" />
                    Sign out
                  </button>
                </div>
              </div>
            )}
          </div>
        ) : (
          <button
            onClick={onOpenAuth}
            className="rounded-full bg-neutral-900 px-3.5 py-1.5 text-xs font-medium text-white transition hover:bg-neutral-700"
          >
            Sign in
          </button>
        )}
      </div>
    </header>
  );
}
