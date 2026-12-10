import { useMemo } from "react";
import katex from "katex";
import type { ConceptNode, MasteryStatus } from "../types/graph";

interface RichMathMarkdownProps {
  content: string;
  currentNodeId?: string;
  allNodes?: ConceptNode[];
  mastery?: Record<string, MasteryStatus>;
  onNavigateConcept?: (nodeId: string) => void;
}

function renderMathHtml(expr: string, displayMode: boolean): string {
  try {
    return katex.renderToString(expr.trim(), {
      displayMode,
      throwOnError: false,
      strict: false,
    });
  } catch {
    return expr;
  }
}

function escapeRegExp(s: string): string {
  return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

interface LinkIndex {
  regex: RegExp | null;
  termToNode: Map<string, ConceptNode>;
  idToNode: Map<string, ConceptNode>;
}

function buildLinkIndex(
  allNodes: ConceptNode[],
  currentNodeId?: string
): LinkIndex {
  const idToNode = new Map<string, ConceptNode>();
  const termToNode = new Map<string, ConceptNode>();
  const terms: string[] = [];

  for (const n of allNodes) {
    idToNode.set(n.id, n);
    if (n.id === currentNodeId) continue;

    const candidates = new Set<string>();
    candidates.add(n.title.trim());

    // Also add short title before parentheses, e.g. "Singular Value Decomposition (SVD)" -> "Singular Value Decomposition", "SVD"
    const parenMatch = n.title.match(/^(.+?)\s*\(([^)]+)\)$/);
    if (parenMatch) {
      const base = parenMatch[1].trim();
      const abbr = parenMatch[2].trim();
      if (base.length >= 4) candidates.add(base);
      if (abbr.length >= 3) candidates.add(abbr);
    }

    for (const term of candidates) {
      if (term.length < 4 && !/^[A-Z0-9]{3,}$/.test(term)) continue;
      const key = term.toLowerCase();
      if (!termToNode.has(key)) {
        termToNode.set(key, n);
        terms.push(term);
      }
    }
  }

  if (terms.length === 0) {
    return { regex: null, termToNode, idToNode };
  }

  // Sort longest terms first so "FlashAttention-3" matches before "FlashAttention"
  // Use hyphen-aware boundaries so "FlashAttention" does not match inside "FlashAttention-2"
  terms.sort((a, b) => b.length - a.length);
  const pattern = `(?<![A-Za-z0-9\\-])(${terms.map(escapeRegExp).join("|")})(?![A-Za-z0-9\\-])`;
  return { regex: new RegExp(pattern, "gi"), termToNode, idToNode };
}

function linkPlainText(
  text: string,
  index: LinkIndex,
  mastery: Record<string, MasteryStatus>,
  onNavigateConcept?: (nodeId: string) => void,
  keyPrefix = ""
): React.ReactNode {
  if (!index.regex || !onNavigateConcept) {
    return text;
  }

  const out: React.ReactNode[] = [];
  let lastIdx = 0;
  let match: RegExpExecArray | null;
  index.regex.lastIndex = 0;

  while ((match = index.regex.exec(text)) !== null) {
    const start = match.index;
    const matchedText = match[0];
    const target = index.termToNode.get(matchedText.toLowerCase());
    if (!target) continue;

    if (start > lastIdx) {
      out.push(
        <span key={`${keyPrefix}-t-${lastIdx}`}>
          {text.slice(lastIdx, start)}
        </span>
      );
    }

    const st = mastery[target.id] || "unknown";
    out.push(
      <button
        key={`${keyPrefix}-l-${start}`}
        type="button"
        onClick={() => onNavigateConcept(target.id)}
        title={`${target.title} (${target.domain} · Lv.${target.difficulty} · ${st})`}
        className="inline cursor-pointer font-normal text-[#0645ad] underline decoration-[#0645ad]/35 underline-offset-2 hover:text-[#0b0080] hover:decoration-[#0b0080]"
      >
        {matchedText}
      </button>
    );
    lastIdx = start + matchedText.length;
  }

  if (lastIdx === 0) return text;
  if (lastIdx < text.length) {
    out.push(<span key={`${keyPrefix}-end`}>{text.slice(lastIdx)}</span>);
  }
  return out;
}

function renderInlineSegments(
  text: string,
  index: LinkIndex,
  mastery: Record<string, MasteryStatus>,
  onNavigateConcept?: (nodeId: string) => void,
  keyPrefix = ""
): React.ReactNode[] {
  // Split on explicit wiki links [[id|label]], inline math $...$, bold **...**, italic *...*, inline code `...`
  const tokenRegex =
    /(\[\[[^\]]+\]\]|\$[^$\n]+\$|\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g;
  const parts = text.split(tokenRegex);

  return parts.map((part, idx) => {
    const k = `${keyPrefix}-${idx}`;

    // Explicit [[concept-id|Optional Label]] wiki hyperlink
    if (part.startsWith("[[") && part.endsWith("]]") && part.length > 4) {
      const inner = part.slice(2, -2);
      const [rawId, rawLabel] = inner.split("|");
      const cid = rawId.trim();
      const target = index.idToNode.get(cid);
      const label = (rawLabel || target?.title || cid).trim();
      if (target && onNavigateConcept) {
        const st = mastery[target.id] || "unknown";
        return (
          <button
            key={k}
            type="button"
            onClick={() => onNavigateConcept(target.id)}
            title={`${target.title} (${target.domain} · Lv.${target.difficulty} · ${st})`}
            className="inline cursor-pointer text-[#0645ad] underline decoration-[#0645ad]/40 underline-offset-2 hover:text-[#0b0080] hover:decoration-[#0b0080]"
          >
            {label}
          </button>
        );
      }
      return <span key={k}>{label}</span>;
    }

    if (part.startsWith("$") && part.endsWith("$") && part.length > 2) {
      const html = renderMathHtml(part.slice(1, -1), false);
      return (
        <span
          key={k}
          className="inline-block align-baseline text-neutral-900"
          dangerouslySetInnerHTML={{ __html: html }}
        />
      );
    }

    if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
      return (
        <strong key={k} className="font-semibold text-neutral-950">
          {linkPlainText(part.slice(2, -2), index, mastery, onNavigateConcept, k)}
        </strong>
      );
    }

    if (part.startsWith("*") && part.endsWith("*") && part.length > 2) {
      return (
        <em key={k} className="italic text-neutral-800">
          {linkPlainText(part.slice(1, -1), index, mastery, onNavigateConcept, k)}
        </em>
      );
    }

    if (part.startsWith("`") && part.endsWith("`") && part.length > 2) {
      return (
        <code
          key={k}
          className="rounded border border-neutral-200 bg-[#f8f9fa] px-1 py-0.5 font-mono text-[0.86em] text-neutral-900"
        >
          {part.slice(1, -1)}
        </code>
      );
    }

    return (
      <span key={k}>
        {linkPlainText(part, index, mastery, onNavigateConcept, k)}
      </span>
    );
  });
}

export function RichMathMarkdown({
  content,
  currentNodeId,
  allNodes = [],
  mastery = {},
  onNavigateConcept,
}: RichMathMarkdownProps) {
  const linkIndex = useMemo(
    () => buildLinkIndex(allNodes, currentNodeId),
    [allNodes, currentNodeId]
  );

  if (!content.trim()) {
    return (
      <p className="text-sm text-neutral-600">
        Detailed learning material has not been authored for this concept yet.
      </p>
    );
  }

  const blocks = content.split(/(\$\$[\s\S]*?\$\$)/g);

  return (
    <div className="space-y-4 text-[15px] leading-[1.75] text-[#202122]">
      {blocks.map((block, bIdx) => {
        const trimmed = block.trim();
        if (!trimmed) return null;

        if (trimmed.startsWith("$$") && trimmed.endsWith("$$")) {
          const html = renderMathHtml(trimmed.slice(2, -2), true);
          return (
            <div
              key={bIdx}
              className="my-4 overflow-x-auto border-y border-neutral-200 bg-[#f8f9fa] px-4 py-3 text-center text-neutral-950"
              dangerouslySetInnerHTML={{ __html: html }}
            />
          );
        }

        const lines = trimmed.split("\n");
        const elements: React.ReactNode[] = [];
        let listBuffer: string[] = [];

        const flushList = (keyPrefix: string) => {
          if (listBuffer.length === 0) return;
          elements.push(
            <ul
              key={`${keyPrefix}-ul`}
              className="list-disc space-y-1.5 pl-6 text-[#202122]"
            >
              {listBuffer.map((item, i) => (
                <li key={i}>
                  {renderInlineSegments(
                    item,
                    linkIndex,
                    mastery,
                    onNavigateConcept,
                    `${keyPrefix}-li-${i}`
                  )}
                </li>
              ))}
            </ul>
          );
          listBuffer = [];
        };

        lines.forEach((rawLine, lIdx) => {
          const line = rawLine.trim();
          if (!line) {
            flushList(`${bIdx}-${lIdx}`);
            return;
          }
          if (line.startsWith("### ")) {
            flushList(`${bIdx}-${lIdx}`);
            elements.push(
              <h3
                key={`${bIdx}-${lIdx}`}
                className="pt-2 font-wiki-serif text-lg font-bold text-neutral-900"
              >
                {line.slice(4)}
              </h3>
            );
            return;
          }
          if (line.startsWith("## ")) {
            flushList(`${bIdx}-${lIdx}`);
            elements.push(
              <h2
                key={`${bIdx}-${lIdx}`}
                className="border-b border-neutral-300 pb-1 pt-2 font-wiki-serif text-xl font-bold text-neutral-900"
              >
                {line.slice(3)}
              </h2>
            );
            return;
          }
          if (/^[-*•]\s+/.test(line) || /^\d+\.\s+/.test(line)) {
            listBuffer.push(line.replace(/^(?:[-*•]|\d+\.)\s+/, ""));
            return;
          }
          flushList(`${bIdx}-${lIdx}`);
          elements.push(
            <p key={`${bIdx}-${lIdx}`}>
              {renderInlineSegments(
                line,
                linkIndex,
                mastery,
                onNavigateConcept,
                `${bIdx}-${lIdx}`
              )}
            </p>
          );
        });
        flushList(`${bIdx}-end`);

        return (
          <div key={bIdx} className="space-y-3">
            {elements}
          </div>
        );
      })}
    </div>
  );
}
