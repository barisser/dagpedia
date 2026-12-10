# DAGpedia Knowledge DAG — Canonical Rules & Invariants

Every concept node, prerequisite edge, and wiki topic page in DAGpedia MUST satisfy these five invariants:

## 1. Atomic Single-Topic Granularity (Wiki-Page Scope)
- **One concept per node.** Each node corresponds to a single, self-contained academic concept (comparable to a single Wikipedia article title, e.g., `FlashAttention`, `Chain Rule`, `Kalman Gain`, `Stabilizer Formalism`).
- **Never overload nodes** by bundling 3+ distinct topics into one card.
- A large, fine-grained graph with many nodes is expected and desirable — complex manuscripts should yield 10–30+ atomic nodes across their main mechanisms and backtracked prerequisites.

## 2. Strict Edge Correctness & Acyclicity
- Every directed edge `A -> B` means **`A` is a direct, genuine prerequisite for `B`** (`A` is directly used to define, derive, prove, or implement `B`).
- Zero cycles, zero self-loops, and no redundant transitive shortcut edges when a finer chain already exists.

## 3. Single-Step Pedagogical Continuity (No Insurmountable Jumps)
- Every edge `A -> B` must represent a **feasible, realistic single learning leap** (`B` is only **1 conceptual step** removed from `A`).
- **Hard difficulty-jump invariant**: `difficulty(B) - difficulty(A) <= 1`. A Level 5 frontier paper concept must NEVER connect directly to a Level 1–2 foundational concept (such as `Matrices` or `Derivatives`).
- During Dependency Cleanup, any proposed edge with `difficulty_gap > 1` is **automatically intercepted** and replaced with an intermediate 1-step `unsatisfied` node so the next cleanup pass steps down cleanly one level at a time.

## 4. Complete Prerequisite Coverage (Direct or Transitive)
- For every non-root concept `B`, its incoming edges (together with their transitive ancestors) MUST **fully capture every prerequisite needed** to understand, derive, and apply `B` — leaving zero unexplained mathematical, algorithmic, or domain gaps.
- A concept with `difficulty >= 2` can ONLY transition from `unsatisfied` to `satisfied` once its immediate prerequisites are present in the DAG (never silently marked `satisfied` with 0 prerequisites).
- Dependencies of dependencies are resolved in subsequent cleanup passes without duplicates until every branch grounds at existing DAG anchors.

## 5. Useful Academic Wiki Topic Pages & Inline Hyperlinks
Every concept page must be genuinely self-sufficient for a learner who understands its direct prerequisites:
- **Inline Wiki Hyperlinks**: Link directly to prerequisite and earlier concepts in prose (`[[concept-id|Display Text]]` or canonical concept titles) wherever referenced.
- **Substantive Learning Material (5 Required Sections)**:
  1. **Motivation & Problem Statement**: What specific bottleneck or limitation in the prerequisites motivates this concept?
  2. **Formal Definition & Core Mechanics**: Exact mathematical definitions, key equations in LaTeX (`$...$` / `$$...$$`), and step-by-step derivation or algorithm assuming mastery of prerequisites.
  3. **Concrete Worked Example / Intuition**: A concrete numerical, geometric, or algorithmic example showing how it works in practice.
  4. **Connections & Downstream Role**: How it builds on linked prerequisites and what downstream concepts it unlocks.
  5. **Pitfalls, Assumptions & Edge Cases**: Failure modes, hidden assumptions, and common misconceptions.
- **Minimum Depth**: Learning material should be substantive (at least ~120+ words with structured headings and equations where applicable), not a 2-sentence stub.
