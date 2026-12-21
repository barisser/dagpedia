import React from "react";

/**
 * Lightweight inline mathematical notation renderer for short card summaries.
 * Converts common ASCII math (`H_X`, `H_Z`, `R_xy`, `P_{B2}`, `w_0`, `a^2`, `B^T`,
 * Greek letters, comparison operators) into crisp HTML <sub>/<sup> + Unicode
 * with zero KaTeX layout overhead inside compact cards.
 */

function replaceSymbols(text: string): string {
  return text
    .replace(/\[\[[^\]|]+\|([^\]]+)\]\]/g, "$1")
    .replace(/\[\[([^\]]+)\]\]/g, "$1")
    .replace(/<=/g, "≤")
    .replace(/>=/g, "≥")
    .replace(/!=/g, "≠")
    .replace(/->/g, "→")
    .replace(/\bpi\b/g, "π")
    .replace(/\btheta\b/g, "θ")
    .replace(/\balpha\b/g, "α")
    .replace(/\bbeta\b/g, "β")
    .replace(/\bgamma\b/g, "γ")
    .replace(/\bkappa\b/g, "κ")
    .replace(/\blambda\b/g, "λ")
    .replace(/\bLambda\b/g, "Λ")
    .replace(/\bOmega\b/g, "Ω")
    .replace(/\bsigma\b/g, "σ")
    .replace(/\bmu\b/g, "μ")
    .replace(/\bnu\b/g, "ν")
    .replace(/\bepsilon\b/g, "ε")
    .replace(/\bhbar\b/g, "ℏ")
    .replace(/\bpsi\b/g, "ψ")
    .replace(/\bphi\b/g, "φ")
    .replace(/\bdelta\b/g, "δ")
    .replace(/\bDelta\b/g, "Δ")
    .replace(/\|([A-Za-zψφ0-9]+)\>/g, "|$1⟩")
    .replace(/i\*ℏ/g, "iℏ");
}

// Matches base_{sub}, base_sub (1-2 chars), base^{sup}, or base^sup (1 char)
const SCRIPT_RE =
  /([A-Za-z0-9\)\]])(?:_\{([^}]+)\}|_([A-Za-z0-9]{1,2})\b|\^\{([^}]+)\}|\^([A-Za-z0-9+\-]+))/g;

export function FormattedNotation({ text }: { text: string }) {
  if (!text) return null;
  const cleaned = replaceSymbols(text);
  const parts: React.ReactNode[] = [];
  let lastIndex = 0;
  let match: RegExpExecArray | null;
  SCRIPT_RE.lastIndex = 0;

  while ((match = SCRIPT_RE.exec(cleaned)) !== null) {
    const start = match.index;
    if (start > lastIndex) {
      parts.push(cleaned.slice(lastIndex, start));
    }
    const base = match[1];
    const sub = match[2] ?? match[3];
    const sup = match[4] ?? match[5];

    if (sub !== undefined) {
      parts.push(
        <span key={`sub-${start}`}>
          {base}
          <sub className="text-[0.76em] leading-none">{sub}</sub>
        </span>
      );
    } else if (sup !== undefined) {
      parts.push(
        <span key={`sup-${start}`}>
          {base}
          <sup className="text-[0.76em] leading-none">{sup}</sup>
        </span>
      );
    }
    lastIndex = SCRIPT_RE.lastIndex;
  }

  if (lastIndex < cleaned.length) {
    parts.push(cleaned.slice(lastIndex));
  }

  return <>{parts}</>;
}
