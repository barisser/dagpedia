"""
Programmatic enforcement & auditing of LearnGraph's 5 DAG & Wiki Page Quality Rules:
1. Atomic Single-Topic Granularity (no overloaded multi-topic nodes)
2. Strict Edge Correctness & Acyclicity
3. Single-Step Pedagogical Continuity (no implausible difficulty jumps > 1)
4. Deep Recursive Grounding to Existing DAG Anchors
5. Substantive Academic Wiki Page Learning Material & Inline Hyperlinks
"""

import re
from typing import Any

import networkx as nx


DAG_RULES_PROMPT_BLOCK = """MANDATORY LEARNGRAPH DAG & WIKI PAGE RULES (STRICTLY ENFORCED BY VALIDATOR):
1. ATOMIC GRANULARITY (1 TOPIC PER NODE): Every node MUST be ONE single atomic concept (like a single Wikipedia article title). NEVER bundle 2-3+ topics with commas, slashes, or 'and' into one node. Many fine-grained nodes is expected and encouraged.
2. STRICT EDGE CORRECTNESS: Every edge `source_id -> target_id` must be a genuine, direct prerequisite used to define, derive, or implement `target_id`. Zero cycles. Never add vague or redundant shortcut edges.
3. FEASIBLE 1-STEP LEARNING LEAPS (NO INSURMOUNTABLE JUMPS): Every single edge `source_id -> target_id` MUST be a feasible single learning step! NEVER connect a Level 5 frontier concept directly to a Level 1-2 foundational concept (e.g. `matrices` or `derivatives`). Strictly enforce `difficulty(target) - difficulty(source) <= 1` — if no existing DAG node is within 1 step, create an atomic intermediate prerequisite node (which will itself be resolved in the next cleanup pass).
4. COMPLETE PREREQUISITE COVERAGE (DIRECT OR TRANSITIVE): Ask yourself: "If a student has ONLY mastered the listed prerequisites and their transitive ancestors, could they fully understand, derive, and apply this concept with ZERO unexplained gaps?" Include ALL necessary immediate prerequisites across math, algorithms, and domain theory (typically 2-5 direct edges for advanced concepts).
5. USEFUL WIKI PAGE LEARNING MATERIAL: Every node's `learning_material` MUST be a substantive, graduate/textbook-grade explanation (200-450 words, assuming mastery of its direct prerequisites) containing:
   - `### Motivation & Problem Statement` (what exact bottleneck in prerequisites motivates this)
   - `### Formal Definition & Core Mechanics` (exact equations in LaTeX `$...$` / `$$...$$`, algorithm/derivation steps)
   - `### Concrete Example & Intuition` (a worked numerical, geometric, or architectural walkthrough)
   - `### Pitfalls, Assumptions & Edge Cases` (what breaks when assumptions fail)
   Use inline wiki hyperlinks `[[concept-id|Concept Name]]` whenever referencing prerequisite or earlier DAG concepts in prose!"""


def check_atomic_title(title: str) -> str | None:
    """Flag titles that appear to overload multiple distinct topics into one node."""
    t = title.strip()
    if len(t) > 95:
        return f"Title too long ({len(t)} chars) — likely overloaded"
    if t.count(",") >= 2:
        return "Title contains multiple commas — split into atomic 1-topic nodes"
    if t.count("/") >= 2:
        return "Title bundles multiple slash-separated topics — split into atomic nodes"
    if re.search(r",\s+and\s+", t, re.IGNORECASE) and len(t.split()) >= 7:
        return "Title lists 3+ bundled topics — split into separate atomic nodes"
    return None


def check_learning_material_depth(material: str, min_words: int = 45) -> str | None:
    """Flag overly thin stub lessons that don't meet wiki page usefulness standards."""
    words = len(re.findall(r"\b\w+\b", material or ""))
    if words < min_words:
        return f"Learning material too brief ({words} words; recommend 150+ words with formal mechanics & example)"
    return None


def audit_pedagogical_rules(
    existing_nodes: dict[str, Any],
    new_nodes: list[dict],
    new_edges: list[dict],
    max_difficulty_jump: int = 1,
) -> dict[str, Any]:
    """
    Audit a candidate batch of nodes and edges against LearnGraph's 5 rules.
    """
    diff_map: dict[str, int] = {
        nid: int(getattr(n, "difficulty", 3)) for nid, n in existing_nodes.items()
    }
    title_map: dict[str, str] = {
        nid: str(getattr(n, "title", nid)) for nid, n in existing_nodes.items()
    }
    for n in new_nodes:
        diff_map[n["id"]] = int(n.get("difficulty", 3))
        title_map[n["id"]] = str(n.get("title", n["id"]))

    overloaded_nodes: list[dict[str, str]] = []
    thin_material_nodes: list[dict[str, str]] = []
    for n in new_nodes:
        warn = check_atomic_title(str(n.get("title", "")))
        if warn:
            overloaded_nodes.append({"id": n["id"], "title": n["title"], "reason": warn})
        mat_warn = check_learning_material_depth(str(n.get("learning_material", "")))
        if mat_warn:
            thin_material_nodes.append({"id": n["id"], "title": n["title"], "reason": mat_warn})

    implausible_jumps: list[dict[str, Any]] = []
    for e in new_edges:
        src = e["source_id"]
        tgt = e["target_id"]
        if src in diff_map and tgt in diff_map:
            gap = diff_map[tgt] - diff_map[src]
            if gap > max_difficulty_jump:
                implausible_jumps.append(
                    {
                        "source_id": src,
                        "source_title": title_map.get(src, src),
                        "source_difficulty": diff_map[src],
                        "target_id": tgt,
                        "target_title": title_map.get(tgt, tgt),
                        "target_difficulty": diff_map[tgt],
                        "difficulty_gap": gap,
                    }
                )

    sub = nx.DiGraph()
    for e in new_edges:
        sub.add_edge(e["source_id"], e["target_id"])
    redundant_shortcuts: list[dict[str, str]] = []
    if nx.is_directed_acyclic_graph(sub):
        reduced = nx.transitive_reduction(sub)
        for u, v in sub.edges():
            if not reduced.has_edge(u, v):
                redundant_shortcuts.append({"source_id": u, "target_id": v})

    connected_anchors = sorted(
        {e["source_id"] for e in new_edges if e["source_id"] in existing_nodes}
    )

    return {
        "rules_passed": len(overloaded_nodes) == 0 and len(implausible_jumps) == 0,
        "overloaded_nodes": overloaded_nodes,
        "thin_material_nodes": thin_material_nodes,
        "implausible_jumps": implausible_jumps,
        "redundant_shortcuts": redundant_shortcuts,
        "connected_anchors": connected_anchors,
        "max_difficulty_jump_observed": max(
            (
                max(0, diff_map.get(e["target_id"], 3) - diff_map.get(e["source_id"], 3))
                for e in new_edges
            ),
            default=0,
        ),
    }


def prune_redundant_shortcuts(edges: list[dict]) -> list[dict]:
    """Remove direct edges (u -> v) when a longer directed path u -> ... -> v already exists in the batch."""
    g = nx.DiGraph()
    for e in edges:
        g.add_edge(e["source_id"], e["target_id"])
    if not nx.is_directed_acyclic_graph(g):
        return edges
    reduced = nx.transitive_reduction(g)
    return [e for e in edges if reduced.has_edge(e["source_id"], e["target_id"])]
