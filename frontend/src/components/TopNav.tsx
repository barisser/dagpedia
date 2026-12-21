import { useEffect, useRef, useState } from "react";
import {
  Activity,
  BookOpen,
  Check,
  ChevronDown,
  Compass,
  DatabaseZap,
  FileUp,
  GraduationCap,
  LogIn,
  LogOut,
  Network,
  Plus,
  Route,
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
    icon: typeof Compass;
    badge?: number;
  }> = [
    { id: "explore", label: "Explore", icon: Compass },
    { id: "paths", label: "Paths", icon: Route },
    { id: "graph", label: "Graph", icon: Network },
    {
      id: "pipeline",
      label: "Pipeline",
      icon: Activity,
      badge: unsatisfiedCount > 0 ? unsatisfiedCount : undefined,
    },
  ];

  return (
    <header className="z-30 flex h-14 shrink-0 items-center justify-between gap-3 border-b border-neutral-300 bg-white px-4">
      {/* Left: Academic Wordmark + Clean Primary Tabs */}
      <div className="flex items-center gap-4 shrink-0">
        <button
          onClick={() => onNavigateSection("explore")}
          className="flex items-center gap-2.5 text-left group"
        >
          <div className="flex h-8 w-8 items-center justify-center rounded border border-neutral-900 bg-neutral-900 text-white">
            <BookOpen className="h-4 w-4" />
          </div>
          <div className="leading-tight">
            <div className="font-wiki-serif text-lg font-bold tracking-tight text-neutral-950 group-hover:underline">
              DAGpedia
            </div>
            <div className="hidden sm:block text-[10px] uppercase tracking-widest text-neutral-500">
              Encyclopedia &amp; Study DAG
            </div>
          </div>
        </button>

        <nav className="hidden md:flex items-center gap-0.5 rounded border border-neutral-200 bg-[#f8f9fa] p-0.5">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active =
              activeSection === item.id ||
              (activeSection === "article" && item.id === "explore");
            return (
              <button
                key={item.id}
                onClick={() => onNavigateSection(item.id)}
                className={`inline-flex items-center gap-1.5 rounded-[3px] px-2.5 py-1 text-xs font-medium transition ${
                  active
                    ? "bg-neutral-900 text-white shadow-2xs"
                    : "text-neutral-700 hover:bg-neutral-200/70 hover:text-neutral-950"
                }`}
              >
                <Icon className="h-3.5 w-3.5" />
                <span>{item.label}</span>
                {item.badge !== undefined && (
                  <span
                    className={`ml-0.5 rounded-full px-1.5 py-0 text-[10px] font-bold ${
                      active
                        ? "bg-amber-400 text-neutral-950"
                        : "bg-amber-100 text-amber-900"
                    }`}
                  >
                    {item.badge}
                  </span>
                )}
              </button>
            );
          })}
        </nav>
      </div>

      {/* Center: Universal Search */}
      <div ref={boxRef} className="relative flex-1 max-w-lg">
        <div className="relative flex items-center">
          <Search className="pointer-events-none absolute left-3 h-4 w-4 text-neutral-500" />
          <input
            type="text"
            value={query}
            onFocus={() => query.trim().length > 0 && setOpen(true)}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search topics or papers..."
            className="w-full rounded border border-neutral-300 bg-[#f8f9fa] py-1.5 pl-9 pr-8 text-sm text-neutral-900 placeholder:text-neutral-500 focus:border-neutral-900 focus:bg-white focus:outline-none"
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
                Topics in DAGpedia
              </div>
            )}
            {results.map((r) => (
              <div
                key={r.node.id}
                className="flex items-start justify-between gap-3 px-3 py-2 hover:bg-[#f8f9fa]"
              >
                <button
                  onClick={() => {
                    onOpenConceptPage(r.node.id);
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
                    {r.node.domain} · Lv.{r.node.difficulty} · ~{r.node.estimated_hours}h
                  </div>
                </button>
                <div className="flex shrink-0 items-center gap-1.5 pt-0.5">
                  <button
                    onClick={() => {
                      onOpenConceptPage(r.node.id);
                      setOpen(false);
                      setQuery("");
                    }}
                    className="rounded border border-neutral-900 bg-neutral-900 px-2 py-1 text-[11px] font-medium text-white hover:bg-neutral-700"
                  >
                    Read
                  </button>
                  <button
                    onClick={() => {
                      onSelectSearchTarget(r.node.id);
                      setOpen(false);
                      setQuery("");
                    }}
                    className="rounded border border-neutral-300 bg-white px-2 py-1 text-[11px] font-medium text-neutral-800 hover:bg-neutral-100"
                  >
                    Study Path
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

      {/* Right: Compact Mastery Summary, Assess, Contribute Dropdown & Account */}
      <div className="flex items-center gap-2 shrink-0">
        {profile && (
          <div
            title={`${profile.stats.known} known, ${profile.stats.familiar} familiar, ${profile.stats.unknown} unknown, ${profile.stats.frontier_count} ready on your frontier`}
            className="hidden xl:flex items-center gap-2 rounded border border-neutral-200 bg-[#f8f9fa] px-2.5 py-1 text-xs text-neutral-700"
          >
            <span className="font-semibold text-emerald-800">
              {profile.stats.known} known
            </span>
            <span className="text-neutral-300">·</span>
            <span className="font-semibold text-[#0645ad]">
              {profile.stats.frontier_count} frontier
            </span>
          </div>
        )}

        <button
          onClick={onOpenDiagnostic}
          className="inline-flex items-center gap-1.5 rounded border border-neutral-300 bg-white px-2.5 py-1.5 text-xs font-medium text-neutral-800 transition hover:border-neutral-800 hover:bg-[#f8f9fa]"
        >
          <GraduationCap className="h-3.5 w-3.5" />
          <span className="hidden sm:inline">Assess</span>
        </button>

        {/* Contribute & Tools Dropdown */}
        <div ref={contributeRef} className="relative">
          <button
            onClick={() => setContributeOpen((prev) => !prev)}
            className="inline-flex items-center gap-1 rounded border border-neutral-900 bg-neutral-900 px-2.5 py-1.5 text-xs font-medium text-white transition hover:bg-neutral-700"
          >
            <Plus className="h-3.5 w-3.5" />
            <span className="hidden sm:inline">Contribute</span>
            <ChevronDown className="h-3 w-3 opacity-80" />
          </button>

          {contributeOpen && (
            <div className="absolute right-0 top-10 z-50 w-60 rounded border border-neutral-300 bg-white py-1 shadow-lg">
              <button
                onClick={() => {
                  setContributeOpen(false);
                  onOpenBacktrack("");
                }}
                className="flex w-full items-center gap-2.5 px-3 py-2 text-left text-xs text-neutral-800 hover:bg-[#f8f9fa]"
              >
                <Plus className="h-3.5 w-3.5 text-[#0645ad]" />
                <div>
                  <div className="font-semibold text-neutral-900">Add Concept</div>
                  <div className="text-[11px] text-neutral-500">Extract &amp; backtrack prerequisites</div>
                </div>
              </button>
              <button
                onClick={() => {
                  setContributeOpen(false);
                  onOpenManuscript();
                }}
                className="flex w-full items-center gap-2.5 px-3 py-2 text-left text-xs text-neutral-800 hover:bg-[#f8f9fa]"
              >
                <FileUp className="h-3.5 w-3.5 text-[#0645ad]" />
                <div>
                  <div className="font-semibold text-neutral-900">Ingest Paper PDF</div>
                  <div className="text-[11px] text-neutral-500">Decompose arXiv PDF into concepts</div>
                </div>
              </button>
              <button
                onClick={() => {
                  setContributeOpen(false);
                  onOpenResolver();
                }}
                className="flex w-full items-center gap-2.5 px-3 py-2 text-left text-xs text-neutral-800 hover:bg-[#f8f9fa]"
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
                className="flex w-full items-center gap-2.5 px-3 py-2 text-left text-xs text-neutral-800 hover:bg-[#f8f9fa]"
              >
                <DatabaseZap className="h-3.5 w-3.5 text-neutral-700" />
                <div>
                  <div className="font-semibold text-neutral-900">Bulk JSON Import</div>
                  <div className="text-[11px] text-neutral-500">Batch import nodes and edges</div>
                </div>
              </button>
              <div className="my-1 border-t border-neutral-200" />
              <button
                onClick={() => {
                  void handleCopyShare();
                }}
                className="flex w-full items-center gap-2.5 px-3 py-2 text-left text-xs text-neutral-800 hover:bg-[#f8f9fa]"
              >
                {copied ? (
                  <Check className="h-3.5 w-3.5 text-emerald-700" />
                ) : (
                  <Share2 className="h-3.5 w-3.5 text-neutral-600" />
                )}
                <span className="font-medium">
                  {copied ? "Profile link copied!" : "Copy shareable progress link"}
                </span>
              </button>
            </div>
          )}
        </div>

        {/* Auth: Sign in / Account Menu */}
        {user ? (
          <div ref={userMenuRef} className="relative">
            <button
              onClick={() => setUserMenuOpen((prev) => !prev)}
              title={`Signed in as ${user.email}`}
              className="inline-flex items-center gap-1.5 rounded border border-neutral-300 bg-white px-2 py-1 text-xs font-medium text-neutral-800 transition hover:bg-[#f8f9fa]"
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
              <span className="hidden lg:inline max-w-[100px] truncate">{user.name}</span>
            </button>

            {userMenuOpen && (
              <div className="absolute right-0 top-10 z-50 w-60 rounded border border-neutral-300 bg-white shadow-lg">
                <div className="border-b border-neutral-200 px-3 py-2.5">
                  <div className="truncate text-xs font-semibold text-neutral-900">
                    {user.name}
                  </div>
                  <div className="truncate text-[11px] text-neutral-500">{user.email}</div>
                  <div className="mt-1 inline-flex items-center gap-1 rounded bg-emerald-50 px-1.5 py-0.5 text-[10px] font-medium text-emerald-800">
                    <Check className="h-3 w-3" />
                    Progress saved to account
                  </div>
                </div>
                <div className="p-1">
                  <button
                    onClick={() => {
                      setUserMenuOpen(false);
                      void onLogout();
                    }}
                    className="flex w-full items-center gap-2 rounded px-2.5 py-1.5 text-left text-xs font-medium text-neutral-700 hover:bg-neutral-100 hover:text-neutral-950"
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
            className="inline-flex items-center gap-1.5 rounded border border-[#0645ad] bg-white px-2.5 py-1.5 text-xs font-medium text-[#0645ad] transition hover:bg-blue-50"
          >
            <LogIn className="h-3.5 w-3.5" />
            <span>Sign in</span>
          </button>
        )}
      </div>
    </header>
  );
}
