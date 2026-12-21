"""
Atomic single-concept nodes extracted from 5 landmark recent arXiv papers
across 5 distinct academic domains:

1. AI & Machine Learning Reasoning:
   DeepSeek-AI (2025), "DeepSeek-R1: Incentivizing Reasoning Capability in LLMs
   via Reinforcement Learning", arXiv:2501.12948.
2. Quantum Error Correction:
   Bravyi, Cross, Gambetta, Maslov, Rall, Yoder (2024), "High-threshold and
   low-overhead fault-tolerant quantum memory", Nature 627 / arXiv:2308.07915.
3. Computational & Structural Biology:
   Jing, Berger, Jaakkola (2024), "AlphaFold Meets Flow Matching for Generating
   Protein Ensembles", ICML 2024 / arXiv:2402.04845.
4. Condensed Matter Physics:
   Lu et al. (2024), "Fractional quantum anomalous Hall effect in multilayer
   graphene", Nature 626 / arXiv:2309.17436.
5. Astrophysics & Cosmology:
   DESI Collaboration (2024), "DESI 2024 VI: Cosmological Constraints from the
   Measurements of Baryon Acoustic Oscillations", arXiv:2404.03002.

Every node represents ONE atomic concept (never 1 paper = 1 node), with full
prerequisite chains (Delta difficulty <= 1), zero transitive shortcuts, inline
[[concept-id|Label]] wiki links, and rich citations/learning resources.
"""

ARXIV_FRONTIER_NODES: list[dict] = [
    # =========================================================================
    # DOMAIN 1: AI & REASONING (DeepSeek-R1, arXiv:2501.12948)
    # =========================================================================
    {
        "id": "verifiable-rule-based-rewards",
        "title": "Rule-Based Verifiable Rewards (RLVR)",
        "domain": "Machine Learning",
        "subdomain": "Reinforcement Learning",
        "summary": "Deterministic outcome rewards (exact math checkers, unit-test suites, format tags) that replace learned neural reward models to prevent reward hacking.",
        "difficulty": 4,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["rlvr", "verifiable rewards", "rule-based reward", "reward hacking", "accuracy reward"],
        "resources": [
            {"title": "DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via RL (arXiv:2501.12948)", "url": "https://arxiv.org/abs/2501.12948", "kind": "paper"},
            {"title": "Tülu 3: Pushing Frontiers in Open Language Model Post-Training (Lambert et al., 2024)", "url": "https://arxiv.org/abs/2411.15124", "kind": "paper"},
            {"title": "Wikipedia: Reward Hacking / Specification Gaming", "url": "https://en.wikipedia.org/wiki/Specification_gaming", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
In standard [[rlhf|RLHF]] and [[process-reward-models|Process Reward Models]], a learned neural reward model scores model outputs. During large-scale reinforcement learning, the policy inevitably exploits flaws in the neural reward model (**reward hacking**). **Rule-Based Verifiable Rewards (RLVR)** eliminate the learned reward model whenever ground-truth verification is programmatically checkable.

### Formal Definition & Core Mechanics
Given a prompt $q$ with verifiable ground truth (a canonical mathematical expression, a formal proof goal, or a suite of code unit tests) and a sampled trajectory $y \\sim \\pi_\\theta(\\cdot \\mid q)$, the reward $R(q, y)$ is a deterministic function:
$$R(q, y) = R_{\\text{acc}}(q, y) + \\lambda R_{\\text{fmt}}(y)$$
where $R_{\\text{acc}} \\in \\{0, 1\\}$ checks symbolic equivalence or unit-test pass rate, and $R_{\\text{fmt}} \\in \\{0, 1\\}$ enforces structured delimiters (e.g. `<think>...</think>`). This sparse scalar reward plugs directly into [[policy-gradient-theorem|Policy Gradient]] methods such as [[grpo|GRPO]].

### Concrete Example & Intuition
For a competition algebra problem, an LLM generates a 4,000-token reasoning trace ending in `\\boxed{42}`. A symbolic algebra verifier (such as SymPy) parses the final boxed answer and awards $R_{\\text{acc}} = 1$ iff it matches the reference solution—giving an unhackable gradient signal without annotating intermediate steps.

### Pitfalls, Assumptions & Edge Cases
- RLVR requires domains with cheap, exact automated verifiers (math, code, formal proofs, logic puzzles); open-ended creative or subjective tasks still require learned preference models or [[dpo|DPO]].""",
        "diagnostic_question": "Why do deterministic rule-based rewards resist reward hacking far better than learned neural reward models during long RL runs?",
    },
    {
        "id": "rejection-sampling-sft",
        "title": "Rejection Sampling Fine-Tuning (RFT)",
        "domain": "Machine Learning",
        "subdomain": "LLM Post-Training",
        "summary": "Generating many candidate trajectories per prompt, filtering strictly by a verifier or reward criterion, and training via supervised maximum likelihood on winners.",
        "difficulty": 4,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["rejection sampling", "rft", "best-of-n", "star", "self-taught reasoner", "sft"],
        "resources": [
            {"title": "STaR: Bootstrapping Reasoning With Reasoning (Zelikman et al., 2022)", "url": "https://arxiv.org/abs/2203.14465", "kind": "paper"},
            {"title": "Scaling Relationship on Learning Mathematical Reasoning with LLMs (Yuan et al., 2023)", "url": "https://arxiv.org/abs/2308.01825", "kind": "paper"},
            {"title": "DeepSeek-R1 (arXiv:2501.12948)", "url": "https://arxiv.org/abs/2501.12948", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Online reinforcement learning ([[ppo|PPO]], [[grpo|GRPO]]) can destabilize formatting, language consistency, and general conversational skills. **Rejection Sampling Fine-Tuning (RFT)** converts an RL checkpoint into a clean, curated dataset for stable supervised fine-tuning (SFT).

### Formal Definition & Core Mechanics
For each prompt $q_i$ in a broad task mixture, sample $K$ candidate completions $\\{y_{i,1}, \\dots, y_{i,K}\\} \\sim \\pi_{\\text{RL}}(\\cdot \\mid q_i)$, retain only trajectories passing [[verifiable-rule-based-rewards|Verifiable Reward]] and readability filters ($\\mathcal{D}^+ = \\{(q_i, y_{i,k}) : R(q_i, y_{i,k}) = 1\\}$), and minimize the standard cross-entropy loss (minimizing forward [[kl-divergence|KL Divergence]] to the filtered distribution):
$$\\mathcal{L}_{\\text{RFT}}(\\theta) = -\\mathbb{E}_{(q, y) \\sim \\mathcal{D}^+}[\\log \\pi_\\theta(y \\mid q)]$$

### Concrete Example & Intuition
In the DeepSeek-R1 pipeline (`arXiv:2501.12948`), an RL checkpoint generates ~600k verified reasoning traces (filtered to remove language mixing and garbled code blocks), combined with ~200k general non-reasoning examples, then used to SFT the base model from scratch—producing clean, readable reasoning without sacrificing accuracy.

### Pitfalls, Assumptions & Edge Cases
- RFT only learns from **positive** (accepted) traces; without a subsequent online RL stage, it cannot explicitly penalize subtle failure modes present in rejected samples.""",
        "diagnostic_question": "What is the key limitation of pure Rejection Sampling Fine-Tuning compared to online RL like GRPO when learning from hard problems where almost all sampled trajectories fail?",
    },
    {
        "id": "emergent-chain-of-thought-self-verification",
        "title": "Emergent Chain-of-Thought Self-Verification",
        "domain": "Frontier Research",
        "subdomain": "AI Reasoning",
        "summary": "Spontaneous emergence of test-time compute scaling, backtracking, and self-correction when training a base LLM with pure outcome-level RL.",
        "difficulty": 5,
        "estimated_hours": 3.0,
        "is_frontier": True,
        "keywords": ["emergent reasoning", "aha moment", "self-verification", "test-time compute", "deepseek-r1-zero"],
        "resources": [
            {"title": "DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via RL (arXiv:2501.12948)", "url": "https://arxiv.org/abs/2501.12948", "kind": "paper"},
            {"title": "Scaling LLM Test-Time Compute Optimally (Snell et al., 2024)", "url": "https://arxiv.org/abs/2408.03314", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Can complex cognitive behaviors—such as decomposing problems, checking intermediate algebra, and backtracking from dead ends—emerge **without** any human-written reasoning demonstrations? Applying [[grpo|GRPO]] with [[verifiable-rule-based-rewards|RLVR]] directly to a pretrained base model (DeepSeek-R1-Zero, `arXiv:2501.12948`) proved that pure outcome RL suffices.

### Formal Definition & Core Mechanics
Optimizing expected terminal accuracy $\\mathbb{E}_{y \\sim \\pi_\\theta(\\cdot \\mid q)}[R_{\\text{acc}}(q, y)]$ over unconstrained token budgets creates an implicit incentive to allocate more **test-time compute** (longer token trajectories $T$) to harder prompts. Because checking a candidate answer is often computationally easier than guessing it in one shot, the policy learns an internal search loop: propose $\\to$ verify $\\to$ backtrack $\\to$ conclude.

### Concrete Example & Intuition
During pure RL training on AIME math problems, average response length organically grew from hundreds to thousands of tokens while accuracy jumped from $15.6\\%$ to $71.0\\%$ (and $86.7\\%$ with majority voting), exhibiting explicit "aha moments" where the model pauses mid-derivation to re-evaluate an earlier step.

### Pitfalls, Assumptions & Edge Cases
- Pure outcome RL without cold-start SFT or language-consistency rewards often produces poor readability and spontaneous mid-sentence language switching.""",
        "diagnostic_question": "Why does optimizing a purely outcome-level accuracy reward cause an LLM to spontaneously lengthen its chain of thought and develop self-verification?",
    },
    {
        "id": "reasoning-distillation",
        "title": "Cross-Scale Reasoning Distillation",
        "domain": "Frontier Research",
        "subdomain": "AI Reasoning",
        "summary": "Transferring emergent long-horizon reasoning patterns from a frontier RL teacher into much smaller dense student models via verified trajectory SFT.",
        "difficulty": 5,
        "estimated_hours": 3.0,
        "is_frontier": True,
        "keywords": ["reasoning distillation", "knowledge distillation", "small reasoning models", "teacher-student"],
        "resources": [
            {"title": "DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via RL (arXiv:2501.12948)", "url": "https://arxiv.org/abs/2501.12948", "kind": "paper"},
            {"title": "Distilling the Knowledge in a Neural Network (Hinton, Vinyals, Dean, 2015)", "url": "https://arxiv.org/abs/1503.02531", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Running large-scale RL from scratch on small models (1.5B–32B parameters) often hits a ceiling because the base model rarely stumbles upon valid multi-step proofs during exploration. **Cross-Scale Reasoning Distillation** bypasses this exploration bottleneck by teaching smaller models directly from the verified trajectories of a frontier RL teacher.

### Formal Definition & Core Mechanics
Using [[rejection-sampling-sft|Rejection Sampling Fine-Tuning]] over a large RL teacher exhibiting [[emergent-chain-of-thought-self-verification|Emergent Self-Verification]], one collects verified long-CoT corpora $\\mathcal{D}_{\\text{teacher}}$ and trains a smaller student $\\pi_\\phi$ via sequence-level maximum likelihood:
$$\\min_\\phi \\; -\\mathbb{E}_{(q, y) \\sim \\mathcal{D}_{\\text{teacher}}}[\\log \\pi_\\phi(y \\mid q)]$$

### Concrete Example & Intuition
In `arXiv:2501.12948`, distilling 800k verified DeepSeek-R1 traces into Qwen-32B achieved $72.6\\%$ pass@1 on AIME 2024—dramatically outperforming running pure RL directly on Qwen-32B ($47.0\\%$) at a tiny fraction of the compute cost.

### Pitfalls, Assumptions & Edge Cases
- Distillation is fundamentally bounded by the teacher's ceiling; pushing *beyond* the teacher's intelligence still requires large-scale RL on stronger base models.""",
        "diagnostic_question": "Why does distilling verified reasoning traces from a 671B RL teacher into a 32B dense model dramatically outperform running RL directly on the 32B base model?",
    },

    # =========================================================================
    # DOMAIN 2: QUANTUM ERROR CORRECTION (Bravyi et al., arXiv:2308.07915)
    # =========================================================================
    {
        "id": "classical-linear-codes",
        "title": "Classical Linear Codes and Tanner Graphs",
        "domain": "Computer Science",
        "subdomain": "Coding Theory",
        "summary": "Linear subspaces of F_2^n specified by a parity-check matrix H and represented as a bipartite Tanner graph of bit and check nodes.",
        "difficulty": 3,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["linear codes", "parity check matrix", "tanner graph", "ldpc", "hamming distance"],
        "resources": [
            {"title": "Wikipedia: Linear Code", "url": "https://en.wikipedia.org/wiki/Linear_code", "kind": "wiki"},
            {"title": "Wikipedia: Low-Density Parity-Check Code", "url": "https://en.wikipedia.org/wiki/Low-density_parity-check_code", "kind": "wiki"},
            {"title": "Modern Coding Theory (Richardson & Urbanke, Cambridge Univ. Press)", "url": "https://www.cambridge.org/core/books/modern-coding-theory/63B745F89B2D99043767704B7C284794", "kind": "book"},
        ],
        "learning_material": """### Motivation & Problem Statement
Transmitting or storing bits over noisy hardware requires structured redundancy so errors can be detected and corrected without reading the raw data. **Classical linear codes** over [[finite-fields|Finite Fields]] $\\mathbb{F}_2$ turn error correction into sparse linear algebra on [[dags-graph-algorithms|graphs]].

### Formal Definition & Core Mechanics
An $[n, k, d]$ binary linear code is the kernel $\\mathcal{C} = \\{x \\in \\mathbb{F}_2^n : Hx = 0\\}$ of an $m \\times n$ **parity-check matrix** $H$ over $\\mathbb{F}_2$, encoding $k = n - \\operatorname{rank}(H)$ logical bits with minimum Hamming distance $d = \\min_{x \\in \\mathcal{C} \\setminus \\{0\\}} |x|$. Its **Tanner graph** is the bipartite graph linking $n$ variable nodes to $m$ check nodes whenever $H_{ij} = 1$. If every row and column of $H$ has constant weight $O(1)$, $\\mathcal{C}$ is an **LDPC** (Low-Density Parity-Check) code.

### Concrete Example & Intuition
Given a corrupted vector $y = x + e$, the receiver computes the **syndrome** $s = Hy = He$ (independent of the message $x$!). For the $[7, 4, 3]$ Hamming code, the 3-bit syndrome directly gives the binary index of any single flipped bit.

### Pitfalls, Assumptions & Edge Cases
- High-distance dense codes are hard to decode; sparse LDPC codes enable near-linear-time iterative decoding via message passing on the Tanner graph.""",
        "diagnostic_question": "Why does the syndrome s = H(x + e) depend only on the error e and reveal nothing about the encoded codeword x?",
    },
    {
        "id": "css-quantum-codes",
        "title": "Calderbank–Shor–Steane (CSS) Quantum Codes",
        "domain": "Physics",
        "subdomain": "Quantum Error Correction",
        "summary": "Constructing quantum error-correcting codes from two classical binary parity-check matrices H_X, H_Z satisfying the orthogonality condition H_X H_Z^T = 0 (mod 2).",
        "difficulty": 4,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["css codes", "quantum error correction", "orthogonality", "bit flip", "phase flip"],
        "resources": [
            {"title": "Wikipedia: CSS Code", "url": "https://en.wikipedia.org/wiki/CSS_code", "kind": "wiki"},
            {"title": "Good Quantum Error-Correcting Codes Exist (Calderbank & Shor, 1996)", "url": "https://arxiv.org/abs/quant-ph/9512032", "kind": "paper"},
            {"title": "High-threshold and low-overhead fault-tolerant quantum memory (Bravyi et al., arXiv:2308.07915)", "url": "https://arxiv.org/abs/2308.07915", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Quantum states suffer from *both* bit-flip ($X$) and phase-flip ($Z$) errors, and measuring a qubit directly collapses [[quantum-entanglement|entanglement]]. **CSS codes** bridge [[classical-linear-codes|Classical Linear Codes]] and quantum fault tolerance by separating $X$-type and $Z$-type parity checks into commuting operators.

### Formal Definition & Core Mechanics
Choose two binary parity-check matrices $H_X \\in \\mathbb{F}_2^{m_X \\times n}$ and $H_Z \\in \\mathbb{F}_2^{m_Z \\times n}$ satisfying the **commutativity condition**:
$$H_X H_Z^T = 0 \\pmod 2$$
Each row of $H_X$ defines a tensor product of Pauli-$X$ operators (detecting $Z$ errors) and each row of $H_Z$ defines Pauli-$Z$ operators (detecting $X$ errors). The condition $H_X H_Z^T = 0$ ensures every $X$-check overlaps every $Z$-check on an even number of qubits, so all checks commute simultaneously. The code encodes $k = n - \\operatorname{rank}(H_X) - \\operatorname{rank}(H_Z)$ logical qubits.

### Concrete Example & Intuition
The famous $[[7, 1, 3]]$ Steane code sets $H_X = H_Z = H_{\\text{Hamming}}$, since the classical $[7, 4, 3]$ Hamming code is self-orthogonal ($H H^T = 0 \\pmod 2$). Modern [[qldpc-codes|qLDPC Codes]] construct sparse $(H_X, H_Z)$ pairs with constant row/column weight and high $k/n$ rate.

### Pitfalls, Assumptions & Edge Cases
- A quantum CSS code's distance is $d = \\min(d_X, d_Z)$ where $d_X$ is the minimum weight of a vector in $\\ker(H_Z) \\setminus \\operatorname{rowspace}(H_X)$ — degenerate errors in $\\operatorname{rowspace}(H_X)$ act trivially on the logical state!""",
        "diagnostic_question": "Why must the classical parity-check matrices H_X and H_Z of a CSS code satisfy H_X H_Z^T = 0 (mod 2)?",
    },
    {
        "id": "tanner-graph-thickness",
        "title": "Graph Thickness and Biplanar Quantum Layouts",
        "domain": "Computer Science",
        "subdomain": "Graph Theory & Quantum Architecture",
        "summary": "Decomposing a sparse parity-check Tanner graph into the minimum number of planar edge layers (thickness <= 2) for 2D superconducting qubit hardware.",
        "difficulty": 4,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["graph thickness", "biplanar", "tanner graph", "qubit connectivity", "bravyi-poulin-terhal"],
        "resources": [
            {"title": "Wikipedia: Thickness (Graph Theory)", "url": "https://en.wikipedia.org/wiki/Thickness_(graph_theory)", "kind": "wiki"},
            {"title": "High-threshold and low-overhead fault-tolerant quantum memory (Bravyi et al., arXiv:2308.07915)", "url": "https://arxiv.org/abs/2308.07915", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
By the Bravyi–Poulin–Terhal bound, strictly 2D nearest-neighbor planar codes (like [[surface-codes|Surface Codes]]) obey $kd^2 = O(n)$, forcing huge physical qubit overhead. To escape this bound while remaining physically buildable on 2D superconducting chips, we measure a code's **Tanner graph thickness**.

### Formal Definition & Core Mechanics
The **thickness** $\\theta(G)$ of a graph $G = (V, E)$ is the minimum integer $t$ such that $E = E_1 \\cup \\dots \\cup E_t$ where each subgraph $(V, E_i)$ is **planar** (can be drawn in the plane without edge crossings). A graph with $\\theta(G) = 2$ is called **biplanar**. Applying this to the [[classical-linear-codes|Tanner graph]] of a [[css-quantum-codes|CSS code]] tells us how many non-crossing coupler layers are needed to wire data and ancilla qubits.

### Concrete Example & Intuition
In Bravyi et al. (`arXiv:2308.07915`), the Tanner graph of every degree-6 [[bivariate-bicycle-codes|Bivariate Bicycle Code]] (including the $[[144, 12, 12]]$ gross code) decomposes cleanly into **exactly two planar layers** ($\\theta = 2$), meaning it can be fabricated on a 2D chip using just two layers of non-crossing long-range couplers!

### Pitfalls, Assumptions & Edge Cases
- Low thickness guarantees few routing layers, but physical couplers still have finite length and crosstalk; minimizing maximum coupler length alongside $\\theta(G)$ is essential in real hardware.""",
        "diagnostic_question": "Why is a biplanar Tanner graph (thickness 2) a major hardware advantage over an arbitrary expander-graph qLDPC code?",
    },
    {
        "id": "belief-propagation-osd-decoding",
        "title": "Belief Propagation + Ordered Statistics Decoding (BP-OSD)",
        "domain": "Computer Science",
        "subdomain": "Quantum Decoding Algorithms",
        "summary": "Two-stage decoder pairing iterative Tanner-graph message passing (BP) with reliability-ordered Gaussian elimination (OSD) to resolve quantum degeneracy.",
        "difficulty": 4,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["bp-osd", "belief propagation", "ordered statistics decoding", "quantum decoding", "degeneracy"],
        "resources": [
            {"title": "Decoding Across the Quantum Low-Density Parity-Check Code Landscape (Roffe et al., 2020)", "url": "https://arxiv.org/abs/2005.07016", "kind": "paper"},
            {"title": "High-threshold and low-overhead fault-tolerant quantum memory (Bravyi et al., arXiv:2308.07915)", "url": "https://arxiv.org/abs/2308.07915", "kind": "paper"},
            {"title": "Wikipedia: Belief Propagation", "url": "https://en.wikipedia.org/wiki/Belief_propagation", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Classical LDPC codes are decoded almost effortlessly by **Belief Propagation (BP)** on their [[classical-linear-codes|Tanner graph]]. On quantum codes, however, short cycles and **quantum degeneracy** (multiple distinct low-weight errors producing the exact same syndrome) cause plain BP to oscillate and fail to converge.

### Formal Definition & Core Mechanics
**BP-OSD** (Panteleev & Kalachev; Roffe et al., 2020) fixes non-convergence in two stages:
1. **Belief Propagation:** Run sum-product / min-sum message passing on the Tanner graph to estimate posterior error probabilities $p_j = P(e_j = 1 \\mid s)$ for every qubit/fault mechanism.
2. **Ordered Statistics Decoding (OSD):** If the hard-decision vector $\\hat{e}$ fails $H\\hat{e} = s$, sort the columns of $H$ in decreasing order of soft error probability $p_j$, select the first $\\operatorname{rank}(H)$ linearly independent columns $H_{[S]}$, and solve $H_{[S]} e_{[S]} = s$ exactly over $\\mathbb{F}_2$ (optionally searching low-weight flips on the remaining columns in OSD-$w$).

### Concrete Example & Intuition
In `arXiv:2308.07915`, BP-OSD decodes circuit-level depolarizing noise on the $[[144, 12, 12]]$ [[bivariate-bicycle-codes|Bivariate Bicycle Code]] with a ~0.7%–0.8% fault-tolerant threshold—matching the surface code while using **10x fewer physical qubits**.

### Pitfalls, Assumptions & Edge Cases
- OSD requires $O(n^3)$ Gaussian elimination in the worst case when BP fails, so real-time superconducting decoding motivates faster localized or neural decoders.""",
        "diagnostic_question": "Why does standard Belief Propagation frequently fail to converge on quantum LDPC codes even when it succeeds on classical LDPC codes?",
    },
    {
        "id": "bivariate-bicycle-codes",
        "title": "Bivariate Bicycle (BB) Quantum LDPC Codes",
        "domain": "Frontier Research",
        "subdomain": "Quantum Error Correction",
        "summary": "Abelian two-variable polynomial CSS codes (H_X = [A | B], H_Z = [B^T | A^T]) achieving ~0.8% circuit-level threshold and 10x lower qubit overhead than surface codes.",
        "difficulty": 5,
        "estimated_hours": 4.0,
        "is_frontier": True,
        "keywords": ["bivariate bicycle", "gross code", "[[144,12,12]]", "qldpc", "fault-tolerant memory"],
        "resources": [
            {"title": "High-threshold and low-overhead fault-tolerant quantum memory (Bravyi et al., Nature 2024, arXiv:2308.07915)", "url": "https://arxiv.org/abs/2308.07915", "kind": "paper"},
            {"title": "Degenerate Quantum LDPC Codes With Good Finite Length Performance (Panteleev & Kalachev, 2021)", "url": "https://arxiv.org/abs/1904.02703", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Although asymptotic [[qldpc-codes|qLDPC Codes]] achieve constant rate and linear distance, most constructions have high check weights or non-planar wiring that ruin circuit-level thresholds. **Bivariate Bicycle (BB) codes** (Bravyi et al., *Nature* 2024, `arXiv:2308.07915`) deliver a practical finite-length sweet spot: weight-6 checks, biplanar layout, and surface-code-level error thresholds at $10\\times$ lower qubit overhead.

### Formal Definition & Core Mechanics
Let $x = S_\\ell \\otimes I_m$ and $y = I_\\ell \\otimes S_m$ be commuting cyclic shift matrices of size $\\ell m \\times \\ell m$. Choose two weight-3 polynomials $A = A_1 + A_2 + A_3$ and $B = B_1 + B_2 + B_3$ in $\\mathbb{F}_2[x, y]$. Defining:
$$H_X = [A \\mid B], \\qquad H_Z = [B^T \\mid A^T]$$
automatically satisfies the [[css-quantum-codes|CSS]] commutativity condition $H_X H_Z^T = AB + BA = 0 \\pmod 2$ because $A$ and $B$ commute! Every check has weight $6$, and the Tanner graph has [[tanner-graph-thickness|thickness 2]].

### Concrete Example & Intuition
With $\\ell = 12, m = 6$, $A = x^3 + y + y^2$, and $B = y^3 + x + x^2$, this produces the celebrated **$[[144, 12, 12]]$ "gross" code**: 144 data qubits + 144 check qubits store **12 logical qubits** at distance 12 (a surface code needs ~3,456 qubits for comparable logical protection!), decoded via [[belief-propagation-osd-decoding|BP-OSD]] with an ~0.8% circuit-level threshold.

### Pitfalls, Assumptions & Edge Cases
- BB codes excel as fault-tolerant quantum *memory*; executing universal fault-tolerant logical gates across encoded blocks requires additional lattice-surgery or automorphism gadgets.""",
        "diagnostic_question": "Why does H_X = [A | B] and H_Z = [B^T | A^T] automatically satisfy the CSS orthogonality condition H_X H_Z^T = 0 (mod 2) for any two polynomials A, B in F_2[x, y]?",
    },

    # =========================================================================
    # DOMAIN 3: COMPUTATIONAL BIOLOGY (AlphaFlow, arXiv:2402.04845)
    # =========================================================================
    {
        "id": "protein-backbone-geometry",
        "title": "Protein Backbone Geometry and Rigid Residue Frames",
        "domain": "Computational Biology",
        "subdomain": "Structural Biology",
        "summary": "Representing a protein's 3D backbone as a chain of rigid N–C_alpha–C local coordinate frames (rotations and translations) and dihedral torsion angles.",
        "difficulty": 2,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["protein backbone", "ramachandran", "residue frames", "torsion angles", "c-alpha"],
        "resources": [
            {"title": "Wikipedia: Protein Structure", "url": "https://en.wikipedia.org/wiki/Protein_structure", "kind": "wiki"},
            {"title": "Wikipedia: Ramachandran Plot", "url": "https://en.wikipedia.org/wiki/Ramachandran_plot", "kind": "wiki"},
            {"title": "Highly accurate protein structure prediction with AlphaFold (Jumper et al., Nature 2021)", "url": "https://www.nature.com/articles/s41586-021-03819-2", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
A protein of $L$ amino acids contains thousands of atoms, yet covalent bond lengths and bond angles are nearly rigid. Parameterizing the backbone via **local rigid frames** and dihedral angles reduces 3D molecular structure to clean [[vectors|3D vector geometry]] and [[trigonometry-unit-circle|rotations]].

### Formal Definition & Core Mechanics
Each residue $i \\in \\{1, \\dots, L\\}$ has three backbone atoms $(N_i, C_{\\alpha,i}, C_i)$ forming a nearly rigid triangle. Using Gram–Schmidt orthogonalization on the bond vectors $C_i - C_{\\alpha,i}$ and $N_i - C_{\\alpha,i}$ assigns residue $i$ a local rigid frame $T_i = (R_i, t_i) \\in \\text{SO}(3) \\times \\mathbb{R}^3$, where $t_i$ is the $C_\\alpha$ position and $R_i$ is a $3 \\times 3$ rotation matrix. Consecutive frames are linked by backbone torsion angles $(\\phi_i, \\psi_i, \\omega_i)$.

### Concrete Example & Intuition
In an $\\alpha$-helix, consecutive torsion angles cluster tightly near $(\\phi, \\psi) \\approx (-60^\\circ, -45^\\circ)$, whereas $\\beta$-sheets cluster near $(-135^\\circ, +135^\\circ)$—the two dominant islands on a Ramachandran plot.

### Pitfalls, Assumptions & Edge Cases
- Peptide bonds ($\\omega$) are almost always *trans* ($180^\\circ$), but proline residues occasionally adopt *cis* ($0^\\circ$) conformations that dramatically alter local folding.""",
        "diagnostic_question": "Why can each amino acid's N–C_alpha–C backbone triangle be represented compactly as a single rigid frame (R_i, t_i) in SO(3) x R^3?",
    },
    {
        "id": "boltzmann-conformational-ensembles",
        "title": "Boltzmann Distribution and Protein Conformational Ensembles",
        "domain": "Computational Biology",
        "subdomain": "Statistical Biophysics",
        "summary": "Proteins exist not as a single static crystal structure but as a thermodynamic equilibrium distribution p(x) proportional to exp(-E(x) / k_B T) over conformations.",
        "difficulty": 3,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["boltzmann distribution", "conformational ensemble", "free energy", "molecular dynamics"],
        "resources": [
            {"title": "Wikipedia: Boltzmann Distribution", "url": "https://en.wikipedia.org/wiki/Boltzmann_distribution", "kind": "wiki"},
            {"title": "AlphaFold Meets Flow Matching for Generating Protein Ensembles (Jing, Berger, Jaakkola, arXiv:2402.04845)", "url": "https://arxiv.org/abs/2402.04845", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Biological function—enzyme catalysis, allosteric signaling, and cryptic drug-binding pockets—depends on a protein flexing between multiple conformations. Predicting only one static minimum-energy structure misses the underlying **Boltzmann conformational ensemble**.

### Formal Definition & Core Mechanics
At temperature $T$, the equilibrium probability density of a 3D [[protein-backbone-geometry|protein conformation]] $x$ with potential energy $E(x)$ is the **Boltzmann distribution**:
$$p(x) = \\frac{1}{Z} \\exp\\!\\left(-\\frac{E(x)}{k_B T}\\right), \\qquad Z = \\int \\exp\\!\\left(-\\frac{E(x)}{k_B T}\\right) dx$$
Minimizing the Helmholtz free energy $F = \\mathbb{E}_p[E(x)] - T S(p)$ balances low potential energy against high [[shannon-entropy|conformational entropy]].

### Concrete Example & Intuition
Molecular Dynamics (MD) simulates Newton's equations with a thermostat to sample $p(x)$, but crossing an energy barrier of just $10\\,k_B T$ can require milliseconds of simulated time—taking weeks on specialized supercomputers. Generative samplers like [[protein-ensemble-flow-matching|AlphaFlow]] learn to draw independent samples from $p(x)$ in seconds.

### Pitfalls, Assumptions & Edge Cases
- X-ray crystal structures in the Protein Data Bank (PDB) often freeze a protein into a single crystal-packing state, under-representing disordered loops and alternative functional states.""",
        "diagnostic_question": "Why does a protein's most populated biological state minimize free energy (E - T S) rather than potential energy E alone?",
    },
    {
        "id": "se3-equivariance",
        "title": "SE(3) Rigid-Body Group and Equivariant Networks",
        "domain": "Mathematics",
        "subdomain": "Geometric Deep Learning",
        "summary": "Neural architectures whose predictions transform consistently under 3D rotations and translations g = (R, t) in SE(3).",
        "difficulty": 3,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["se(3)", "equivariance", "invariance", "rigid motion", "geometric deep learning"],
        "resources": [
            {"title": "Wikipedia: Euclidean Group", "url": "https://en.wikipedia.org/wiki/Euclidean_group", "kind": "wiki"},
            {"title": "Geometric Deep Learning: Grids, Groups, Graphs, Geodesics, and Gauges (Bronstein et al., 2021)", "url": "https://arxiv.org/abs/2104.13478", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Rotating or translating a molecule in 3D space does not change its physics: its energy is **invariant**, while its atomic forces and predicted 3D coordinates must rotate and translate identically (**equivariant**). Baking $\\text{SE}(3)$ symmetry into neural networks yields huge data efficiency and physical consistency.

### Formal Definition & Core Mechanics
The special Euclidean group $\\text{SE}(3) = \\text{SO}(3) \\ltimes \\mathbb{R}^3$ consists of orientation-preserving rigid motions $g(x) = Rx + t$ where $R^T R = I$ ([[orthogonal-projection|orthogonal matrix]]) and $\\det(R) = +1$. A network $f$ is **$\\text{SE}(3)$-equivariant** if for every rigid transformation $g \\in \\text{SE}(3)$:
$$f(g \\cdot x) = g \\cdot f(x)$$
and **invariant** if $f(g \\cdot x) = f(x)$. Working in local [[protein-backbone-geometry|rigid residue frames]] $(R_i, t_i)$ automatically turns global coordinates into invariant local quantities $R_i^T(x_j - t_i)$.

### Concrete Example & Intuition
If you rotate a protein $90^\\circ$ around the $z$-axis before passing it into an $\\text{SE}(3)$-equivariant structure predictor, the predicted 3D coordinates come out rotated by the exact same $90^\\circ$—never hallucinating different folds for different orientations!

### Pitfalls, Assumptions & Edge Cases
- Distinguish $\\text{SE}(3)$ (proper rotations, $\\det R = +1$) from $\\text{E}(3)$ (which includes reflections, $\\det R = -1$): biological amino acids are **chiral** (L-amino acids), so a mirror reflection produces a physically distinct molecule!""",
        "diagnostic_question": "Why must protein structure networks be equivariant to SE(3) rather than the full Euclidean group E(3) including mirror reflections?",
    },
    {
        "id": "multiple-sequence-alignment",
        "title": "Multiple Sequence Alignment (MSA) and Co-Evolution",
        "domain": "Computational Biology",
        "subdomain": "Bioinformatics",
        "summary": "Aligning homologous protein sequences across species to detect correlated mutations that reveal 3D spatial contacts.",
        "difficulty": 3,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["msa", "co-evolution", "homologs", "direct coupling analysis", "sequence alignment"],
        "resources": [
            {"title": "Wikipedia: Multiple Sequence Alignment", "url": "https://en.wikipedia.org/wiki/Multiple_sequence_alignment", "kind": "wiki"},
            {"title": "Highly accurate protein structure prediction with AlphaFold (Jumper et al., Nature 2021)", "url": "https://www.nature.com/articles/s41586-021-03819-2", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Evolution preserves a protein's 3D fold even as individual amino acids mutate over millions of years. If residue 18 and residue 94 touch in 3D space, a bulky mutation at position 18 is often compensated by a smaller mutation at position 94—leaving a statistical fingerprint in a **Multiple Sequence Alignment (MSA)**.

### Formal Definition & Core Mechanics
An MSA stacks $M$ evolutionary homologs of a length-$L$ query sequence into an $M \\times L$ character matrix. Measuring column-wise [[shannon-entropy|Shannon Entropy]] identifies conserved active sites, while pairwise mutual information and Potts-model couplings between columns $(i, j)$ predict spatial proximity in the 3D [[protein-backbone-geometry|folded backbone]].

### Concrete Example & Intuition
AlphaFold2's Evoformer applies alternating row-wise and column-wise attention across the MSA, passing co-evolutionary signals into a pairwise $L \\times L$ distance representation. Subsampling the MSA can sometimes elicit alternative conformations, though far less reliably than generative [[protein-ensemble-flow-matching|flow matching]] (`arXiv:2402.04845`).

### Pitfalls, Assumptions & Edge Cases
- "Orphan" or *de novo* designed proteins have shallow MSAs (few natural homologs), causing MSA-dependent predictors to lose accuracy compared to protein language models like ESMFold.""",
        "diagnostic_question": "How do correlated mutations between two distant positions in a 1D amino acid sequence indicate that those residues are close in 3D space?",
    },
    {
        "id": "invariant-point-attention",
        "title": "Invariant Point Attention (IPA)",
        "domain": "Computational Biology",
        "subdomain": "Geometric Deep Learning",
        "summary": "SE(3)-invariant attention over 3D residue frames that combines scalar token affinities, pairwise biases, and Euclidean distances between local 3D query/key points.",
        "difficulty": 4,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["invariant point attention", "ipa", "alphafold2", "structure module", "3d attention"],
        "resources": [
            {"title": "Highly accurate protein structure prediction with AlphaFold (Jumper et al., Nature 2021)", "url": "https://www.nature.com/articles/s41586-021-03819-2", "kind": "paper"},
            {"title": "AlphaFold Meets Flow Matching (Jing, Berger, Jaakkola, arXiv:2402.04845)", "url": "https://arxiv.org/abs/2402.04845", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Standard [[multi-head-attention|Multi-Head Attention]] operates only on abstract feature vectors and is blind to 3D Euclidean geometry. **Invariant Point Attention (IPA)** extends attention to jointly reason over sequence features, [[multiple-sequence-alignment|MSA-derived]] pair representations, and live 3D rigid frames with exact [[se3-equivariance|SE(3) Equivariance]].

### Formal Definition & Core Mechanics
Each residue $i$ with rigid frame $T_i = (R_i, t_i)$ predicts local 3D query/key/value points $(q_i^p, k_i^p, v_i^p)$ in its own frame, maps them into global coordinates via $T_i(q_i^p) = R_i q_i^p + t_i$, and computes attention logits:
$$a_{ij} = \\operatorname{softmax}_j\\!\\left(w_L\\left(\\frac{q_i^T k_j}{\\sqrt{c}} + b_{ij} - \\frac{\\gamma}{2}\\sum_p \\|T_i(q_i^p) - T_j(k_j^p)\\|^2\\right)\\right)$$
Because Euclidean distance $\\|g(u) - g(v)\\| = \\|u - v\\|$ is strictly invariant to any global rigid motion $g \\in \\text{SE}(3)$, the attention weights $a_{ij}$ are $\\text{SE}(3)$-invariant, and transforming aggregated global value points back via $T_i^{-1}$ keeps all updated features invariant while iteratively refining frames $T_i$.

### Concrete Example & Intuition
In AlphaFold2 and [[protein-ensemble-flow-matching|AlphaFlow]], IPA allows residue 42 to attend strongly to residue 115 simply because their local 3D query/key points land near each other in 3D space—even before explicit pairwise distance features converge.

### Pitfalls, Assumptions & Edge Cases
- Because IPA computes pairwise attention over all $L \\times L$ residue pairs, memory scales as $O(L^2)$, requiring spatial cropping for very large multi-chain complexes.""",
        "diagnostic_question": "Why are the attention weights a_{ij} in Invariant Point Attention completely invariant to global 3D rotations and translations of the protein?",
    },
    {
        "id": "harmonic-polymer-prior",
        "title": "Harmonic Polymer Prior for Molecular Diffusion",
        "domain": "Computational Biology",
        "subdomain": "Generative Modeling",
        "summary": "Correlated Gaussian prior p(x) proportional to exp(-sum ||x_{i+1} - x_i||^2 / 2sigma^2) enforcing chain-connectivity geometry in protein flow matching.",
        "difficulty": 4,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["harmonic prior", "polymer prior", "correlated gaussian", "protein diffusion"],
        "resources": [
            {"title": "AlphaFold Meets Flow Matching for Generating Protein Ensembles (Jing, Berger, Jaakkola, arXiv:2402.04845)", "url": "https://arxiv.org/abs/2402.04845", "kind": "paper"},
            {"title": "EigenFold: Generative Structure Prediction with Diffusion Models (Jing et al., 2023)", "url": "https://arxiv.org/abs/2304.02198", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Independent isotropic Gaussian noise ($x_i \\sim \\mathcal{N}(0, I)$) scatters consecutive $C_\\alpha$ atoms far apart across space, destroying chain connectivity and forcing a generative model to waste capacity re-assembling a covalent polymer chain from a disconnected cloud. The **Harmonic Polymer Prior** fixes this with a physically grounded correlated Gaussian.

### Formal Definition & Core Mechanics
Connect consecutive $C_\\alpha$ coordinates along the backbone with ideal harmonic springs, defining the precision matrix $H$ (a 1D graph Laplacian, which is [[positive-semidefinite-matrices|positive semidefinite]]):
$$p_0(x) \\propto \\exp\\!\\left(-\\frac{1}{2\\sigma^2}\\sum_{i=1}^{L-1} \\|x_{i+1} - x_i\\|^2\\right) = \\exp\\!\\left(-\\frac{1}{2\\sigma^2} x^T H x\\right)$$
In the eigenbasis of $H$, low-frequency modes correspond to global domain motions and high-frequency modes to local bond vibrations—connecting naturally to [[boltzmann-conformational-ensembles|polymer statistical mechanics]] and [[score-matching|Score Matching]].

### Concrete Example & Intuition
Sampling from $p_0(x)$ is just a 3D random walk (cumulative sum of i.i.d. Gaussian steps with $\\sigma \\approx 3.8\\,\\text{\\AA}$)! In `arXiv:2402.04845`, interpolating linearly from this harmonic prior to PDB/MD structures allows AlphaFold's existing structure templates to denoise intermediate states smoothly.

### Pitfalls, Assumptions & Edge Cases
- Because $H$ has a zero eigenvalue corresponding to global translation ($H\\mathbf{1} = 0$), the prior is defined on the zero-center-of-mass subspace ($\\sum_i x_i = 0$).""",
        "diagnostic_question": "Why does sampling a 3D random walk (harmonic polymer prior) outperform independent isotropic Gaussian noise as the base distribution for protein flow matching?",
    },
    {
        "id": "protein-ensemble-flow-matching",
        "title": "Sequence-Conditioned Protein Ensemble Flow Matching",
        "domain": "Frontier Research",
        "subdomain": "Computational Biology",
        "summary": "Repurposing static structure predictors (AlphaFold/ESMFold) into generative flow-matching samplers (AlphaFlow/ESMFlow) to sample dynamic conformational ensembles.",
        "difficulty": 5,
        "estimated_hours": 4.0,
        "is_frontier": True,
        "keywords": ["alphaflow", "esmflow", "protein ensembles", "flow matching", "conformational dynamics"],
        "resources": [
            {"title": "AlphaFold Meets Flow Matching for Generating Protein Ensembles (Jing, Berger, Jaakkola, ICML 2024, arXiv:2402.04845)", "url": "https://arxiv.org/abs/2402.04845", "kind": "paper"},
            {"title": "Flow Matching for Generative Modeling (Lipman et al., ICLR 2023)", "url": "https://arxiv.org/abs/2210.02747", "kind": "paper"},
            {"title": "AlphaFlow Official Code & Weights (GitHub)", "url": "https://github.com/bjing2016/alphaflow", "kind": "code"},
        ],
        "learning_material": """### Motivation & Problem Statement
Static predictors like AlphaFold2 excel at predicting a single folded state but cannot sample the full [[boltzmann-conformational-ensembles|Boltzmann Conformational Ensemble]] of flexible proteins. **AlphaFlow / ESMFlow** (`arXiv:2402.04845`) convert pretrained single-state predictors into fast generative samplers by embedding them inside [[flow-matching|Flow Matching]].

### Formal Definition & Core Mechanics
Given a clean structure $x_1$ and a sample $x_0$ from the [[harmonic-polymer-prior|Harmonic Polymer Prior]] (Kabsch-aligned to $x_1$), form the noisy interpolated structure $x_t = (1-t)x_0 + t x_1$ and pass $x_t$ as a structural input template (together with time embedding $t$) into AlphaFold2's Evoformer and [[invariant-point-attention|IPA]] Structure Module. The network predicts the clean endpoint $\\hat{x}_1(x_t, t)$, which induces the conditional velocity field:
$$v_\\theta(x_t, t) = \\frac{\\hat{x}_1(x_t, t) - x_t}{1 - t}$$
Integrating $\\frac{dx}{dt} = v_\\theta(x, t)$ from $t = 0$ to $t = 1$ in ~10 Euler steps generates diverse, physically realistic conformations.

### Concrete Example & Intuition
Fine-tuned on all-atom Molecular Dynamics trajectories (ATLAS dataset), AlphaFlow generates conformational ensembles for unseen test proteins that match MD root-mean-square fluctuations (RMSF), solvent exposure, and transient cryptic pockets—orders of magnitude faster than running microsecond MD simulations.

### Pitfalls, Assumptions & Edge Cases
- Predicting $\\hat{x}_1$ directly (rather than unconstrained velocity $v_\\theta$) preserves AlphaFold's exact FAPE (Frame Aligned Point Error) loss and avoids exploding gradients near $t \\to 1$.""",
        "diagnostic_question": "Why does AlphaFlow parameterize the flow-matching network to predict the clean structure x_1 rather than directly predicting the velocity field v_t?",
    },

    # =========================================================================
    # DOMAIN 4: CONDENSED MATTER PHYSICS (FQAHE in Graphene, arXiv:2309.17436)
    # =========================================================================
    {
        "id": "bloch-theorem-band-structure",
        "title": "Bloch's Theorem and Electronic Band Structure",
        "domain": "Physics",
        "subdomain": "Condensed Matter Physics",
        "summary": "Energy eigenstates of electrons in a periodic crystal potential take the form psi_{n,k}(r) = e^{i k.r} u_{n,k}(r), organizing allowed energies into bands E_n(k).",
        "difficulty": 3,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["bloch theorem", "band structure", "brillouin zone", "crystal momentum", "flat bands"],
        "resources": [
            {"title": "Wikipedia: Bloch's Theorem", "url": "https://en.wikipedia.org/wiki/Bloch%27s_theorem", "kind": "wiki"},
            {"title": "Wikipedia: Electronic Band Structure", "url": "https://en.wikipedia.org/wiki/Electronic_band_structure", "kind": "wiki"},
            {"title": "Solid State Physics (Ashcroft & Mermin)", "url": "https://en.wikipedia.org/wiki/Solid_State_Physics_(book)", "kind": "book"},
        ],
        "learning_material": """### Motivation & Problem Statement
Solving the [[schrodinger-equation|Schrödinger Equation]] for $10^{23}$ interacting nuclei in a solid looks hopeless until you exploit discrete translational symmetry $V(\\mathbf{r} + \\mathbf{R}) = V(\\mathbf{r})$. **Bloch's Theorem** reduces the entire crystal to a single unit cell parameterized by crystal momentum $\\mathbf{k}$.

### Formal Definition & Core Mechanics
Because the lattice translation operator $T_{\\mathbf{R}}$ commutes with the crystal Hamiltonian $H$ on the [[hilbert-spaces|Hilbert space]], simultaneous eigenstates take the Bloch form:
$$\\psi_{n,\\mathbf{k}}(\\mathbf{r}) = e^{i\\mathbf{k} \\cdot \\mathbf{r}} u_{n,\\mathbf{k}}(\\mathbf{r}), \\qquad u_{n,\\mathbf{k}}(\\mathbf{r} + \\mathbf{R}) = u_{n,\\mathbf{k}}(\\mathbf{r})$$
where $\\mathbf{k}$ lives in the periodic **Brillouin zone** (a torus $T^d$) and $n$ indexes discrete **energy bands** $E_n(\\mathbf{k})$.

### Concrete Example & Intuition
In graphene, the valence and conduction bands meet linearly at Dirac cones ($E(\\mathbf{k}) \\approx \\pm \\hbar v_F |\\mathbf{k}|$). When bands become nearly dispersionless ($E_n(\\mathbf{k}) \\approx \\text{const}$, **flat bands**), kinetic energy quenches and electron–electron Coulomb repulsion dominates!

### Pitfalls, Assumptions & Edge Cases
- Bloch's theorem describes non-interacting electrons; in flat bands, strong Coulomb interactions invalidate single-particle band theory and drive correlated phases like [[fractional-chern-insulator|Fractional Chern Insulators]].""",
        "diagnostic_question": "Why does a nearly flat electronic band E_n(k) ≈ const cause electron–electron interactions to dominate over kinetic energy?",
    },
    {
        "id": "berry-phase-chern-number",
        "title": "Berry Curvature and Topological Chern Numbers",
        "domain": "Physics",
        "subdomain": "Topological Condensed Matter",
        "summary": "Geometric phase acquired by Bloch states across the Brillouin zone whose integral C = (1/2pi) int Omega(k) d^2k is an integer topological invariant.",
        "difficulty": 4,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["berry curvature", "berry phase", "chern number", "tkkn", "topological insulator"],
        "resources": [
            {"title": "Wikipedia: Berry Connection and Curvature", "url": "https://en.wikipedia.org/wiki/Berry_connection_and_curvature", "kind": "wiki"},
            {"title": "Quantized Hall Conductance in a Two-Dimensional Periodic Potential (Thouless et al., 1982)", "url": "https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.49.405", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Two insulating crystals can have identical band gaps yet completely different physical edge currents. **Berry curvature** and the **Chern number** reveal the hidden global topology of the periodic [[bloch-theorem-band-structure|Bloch wavefunctions]] $|u_{n,\\mathbf{k}}\\rangle$ over the Brillouin zone torus.

### Formal Definition & Core Mechanics
Given smooth cell-periodic Bloch states $|u_{n,\\mathbf{k}}\\rangle$ normalized under [[unitary-operators|unitary]] phase freedom, define the **Berry connection** $\\mathbf{A}_n(\\mathbf{k}) = i\\langle u_{n,\\mathbf{k}} | \\nabla_{\\mathbf{k}} u_{n,\\mathbf{k}}\\rangle$ and the gauge-invariant **Berry curvature** $\\Omega_n(\\mathbf{k}) = (\\nabla_{\\mathbf{k}} \\times \\mathbf{A}_n(\\mathbf{k}))_z$. Integrating over the 2D Brillouin zone yields an exact integer—the **Chern number**:
$$C_n = \\frac{1}{2\\pi} \\int_{\\text{BZ}} \\Omega_n(\\mathbf{k}) \\, d^2\\mathbf{k} \\in \\mathbb{Z}$$
By the TKNN theorem, a filled band with Chern number $C$ exhibits exact quantized Hall conductance $\\sigma_{xy} = C \\frac{e^2}{h}$ with zero longitudinal resistance!

### Concrete Example & Intuition
Berry curvature acts like an *effective magnetic field in momentum space*. When time-reversal symmetry is broken (even with zero external magnetic field $B = 0$), a band with $C = 1$ hosts a dissipationless chiral edge mode—an **integer quantum anomalous Hall** (Chern) insulator.

### Pitfalls, Assumptions & Edge Cases
- Time-reversal symmetry forces $\\Omega_n(-\\mathbf{k}) = -\\Omega_n(\\mathbf{k})$, making $C_n = 0$ identically; a non-zero Chern number strictly requires breaking time-reversal symmetry (either by an external $B$ field or spontaneous spin/valley polarization).""",
        "diagnostic_question": "Why must time-reversal symmetry be broken (externally or spontaneously) for a 2D electronic band to have a non-zero Chern number?",
    },
    {
        "id": "moire-superlattices",
        "title": "Moiré Superlattices and Topological Flat Bands",
        "domain": "Physics",
        "subdomain": "Condensed Matter Physics",
        "summary": "Stacking 2D crystals with a slight twist angle or lattice mismatch creates a nanometer-scale superlattice that folds bands into isolated topological flat bands.",
        "difficulty": 4,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["moire superlattice", "twistronics", "rhombohedral graphene", "flat bands", "hbn"],
        "resources": [
            {"title": "Wikipedia: Moiré Pattern / Twistronics", "url": "https://en.wikipedia.org/wiki/Twistronics", "kind": "wiki"},
            {"title": "Fractional quantum anomalous Hall effect in multilayer graphene (Lu et al., Nature 2024, arXiv:2309.17436)", "url": "https://arxiv.org/abs/2309.17436", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Natural crystals have atomic lattice constants of a few angstroms, requiring unachievably huge magnetic fields or doping to reach one electron per unit cell. **Moiré superlattices** engineer artificial crystals with $10\\text{–}15\\,\\text{nm}$ periods, allowing electrostatic gates to tune band filling $\\nu$ continuously across isolated [[bloch-theorem-band-structure|flat bands]].

### Formal Definition & Core Mechanics
Overlaying two 2D lattices with small twist angle $\\theta$ or lattice mismatch $\\delta$ generates a long-wavelength periodic interference potential with moiré period $a_M \\approx a / \\sqrt{\\theta^2 + \\delta^2}$. The mini-Brillouin zone shrinks by $(a/a_M)^2$, folding the electronic dispersion into ultra-narrow bands whose bandwidth $W$ can be tuned below the Coulomb interaction scale $U \\sim e^2 / (\\varepsilon a_M)$ using a vertical displacement field $D$.

### Concrete Example & Intuition
In Lu et al. (`arXiv:2309.17436`), aligning **rhombohedral pentalayer graphene** (five ABCAB-stacked graphene layers) on hexagonal boron nitride (hBN) produces an ultra-clean, gate-tunable topological flat band with Chern number $C = 1$ and almost uniform Berry curvature—ideal for realizing zero-field [[fractional-chern-insulator|Fractional Chern Insulators]].

### Pitfalls, Assumptions & Edge Cases
- Twist-angle disorder and strain can vary $a_M$ across a sample; rhombohedral multilayer graphene aligned with hBN achieves significantly higher electron mobility than twisted transition-metal dichalcogenides.""",
        "diagnostic_question": "Why does a 10–15 nm moiré superlattice allow electrostatic gates to tune fractional band fillings that are impossible in ordinary atomic crystals?",
    },
    {
        "id": "integer-fractional-quantum-hall",
        "title": "Landau Levels and the Fractional Quantum Hall Effect",
        "domain": "Physics",
        "subdomain": "Condensed Matter Physics",
        "summary": "Quantized Hall plateaus R_xy = h/(nu e^2) at integer and fractional fillings of flat Landau levels, hosting fractionally charged anyonic quasiparticles.",
        "difficulty": 4,
        "estimated_hours": 4.0,
        "is_frontier": False,
        "keywords": ["quantum hall effect", "fqhe", "landau levels", "laughlin state", "anyons"],
        "resources": [
            {"title": "Wikipedia: Fractional Quantum Hall Effect", "url": "https://en.wikipedia.org/wiki/Fractional_quantum_hall_effect", "kind": "wiki"},
            {"title": "Anomalous Quantum Hall Effect: An Incompressible Quantum Fluid with Fractionally Charged Excitations (Laughlin, 1983)", "url": "https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.50.1395", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
When a 2D electron gas is subjected to a strong perpendicular magnetic field $B$, its kinetic energy collapses into completely flat, degenerate **Landau levels** (each with [[berry-phase-chern-number|Chern number]] $C = 1$). At fractional filling $\\nu = p/q$, strong Coulomb repulsion reorganizes electrons into highly [[quantum-entanglement|entangled]] topological fluids.

### Formal Definition & Core Mechanics
The Hall resistance locks onto universal quantized plateaus while longitudinal resistance vanishes ($R_{xx} \\to 0$):
$$R_{xy} = \\frac{h}{\\nu e^2}, \\qquad \\nu = \\frac{n h}{e B}$$
At $\\nu = 1/3$, Laughlin's correlated wavefunction $\\Psi_{1/3}(z_1,\\dots,z_N) = \\prod_{i<j}(z_i - z_j)^3 e^{-\\sum |z_k|^2/4\\ell_B^2}$ creates an incompressible energy gap whose excitations carry **fractional electric charge** $e^* = e/3$ and obey **anyonic** braiding statistics!

### Concrete Example & Intuition
Traditional FQHE experiments require massive superconducting magnets ($B \\sim 10\\text{–}30\\,\\text{T}$) to create Landau levels. Replacing Landau levels with a topological flat band in a [[moire-superlattices|moiré superlattice]] achieves the exact same physics at **$B = 0$**.

### Pitfalls, Assumptions & Edge Cases
- The integer QHE can be understood from non-interacting electrons + disorder localization, whereas the fractional QHE is *strictly* a many-body strongly correlated phenomenon.""",
        "diagnostic_question": "What is the fundamental physical difference between the origin of the Integer Quantum Hall Effect and the Fractional Quantum Hall Effect?",
    },
    {
        "id": "composite-fermi-liquid",
        "title": "Composite Fermions and the Half-Filled Composite Fermi Liquid",
        "domain": "Frontier Research",
        "subdomain": "Condensed Matter Physics",
        "summary": "Binding two magnetic flux quanta to each electron maps fractional fillings nu = p/(2p+1) to integer QHE and turns half-filling (nu = 1/2) into a gapless Fermi sea.",
        "difficulty": 5,
        "estimated_hours": 3.5,
        "is_frontier": True,
        "keywords": ["composite fermions", "composite fermi liquid", "jain sequence", "half filling"],
        "resources": [
            {"title": "Wikipedia: Composite Fermion", "url": "https://en.wikipedia.org/wiki/Composite_fermion", "kind": "wiki"},
            {"title": "Composite-fermion approach for the fractional quantum Hall effect (Jain, 1989)", "url": "https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.63.199", "kind": "paper"},
            {"title": "Fractional quantum anomalous Hall effect in multilayer graphene (Lu et al., arXiv:2309.17436)", "url": "https://arxiv.org/abs/2309.17436", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
How do we explain the entire Jain hierarchy of [[integer-fractional-quantum-hall|Fractional Quantum Hall]] states ($\\nu = 2/3, 3/5, 4/7, 2/5, 3/7, 4/9$) and the strange metallic behavior observed right at half-filling $\\nu = 1/2$? **Composite fermion theory** unifies all of them into a single emergent quasiparticle picture.

### Formal Definition & Core Mechanics
Attaching $2m$ magnetic flux quanta to each electron forms a **composite fermion (CF)** that experiences a reduced effective magnetic field $B_{\\text{eff}} = B - 2m\\Phi_0 n$. At exact half-filling ($\\nu = 1/2, m = 1$), $B_{\\text{eff}} = 0$! Instead of forming a gapped Hall plateau, the composite fermions form a gapless metallic **Composite Fermi Liquid (CFL)** with $R_{xy} = \\frac{2h}{e^2}$ varying smoothly with density. Moving slightly away from $\\nu = 1/2$ restores non-zero $B_{\\text{eff}}$, generating integer Landau levels of CFs at electron fillings:
$$\\nu = \\frac{p}{2p \\pm 1} \\quad (p = 1, 2, 3, \\dots)$$

### Concrete Example & Intuition
In Lu et al. (`arXiv:2309.17436`), rhombohedral pentalayer graphene at **$B = 0$** displays a textbook metallic $R_{xy} = 2h/e^2$ state at moiré filling $\\nu = 1/2$ flanked symmetrically by the Jain sequence $2/3, 3/5, 4/7$ and $2/5, 3/7, 4/9$—proving an emergent zero-field Composite Fermi Liquid!

### Pitfalls, Assumptions & Edge Cases
- Pairing instability of a $\\nu = 1/2$ Composite Fermi Liquid (analogous to BCS superconductivity) can open a gap into a Moore–Read Pfaffian state hosting **non-Abelian** anyons.""",
        "diagnostic_question": "Why does attaching two flux quanta to each electron at filling nu = 1/2 result in zero effective magnetic field and a metallic Composite Fermi Liquid?",
    },
    {
        "id": "fractional-chern-insulator",
        "title": "Fractional Quantum Anomalous Hall Effect (Fractional Chern Insulator)",
        "domain": "Frontier Research",
        "subdomain": "Condensed Matter Physics",
        "summary": "Zero-magnetic-field fractional quantized Hall plateaus R_xy = h/(nu e^2) emerging in correlated topological flat bands of moiré superlattices.",
        "difficulty": 5,
        "estimated_hours": 4.0,
        "is_frontier": True,
        "keywords": ["fqahe", "fractional chern insulator", "zero field", "pentalayer graphene", "topological order"],
        "resources": [
            {"title": "Fractional quantum anomalous Hall effect in multilayer graphene (Lu et al., Nature 2024, arXiv:2309.17436)", "url": "https://arxiv.org/abs/2309.17436", "kind": "paper"},
            {"title": "Signatures of fractional quantum anomalous Hall states in twisted MoTe2 (Cai et al., Nature 2023)", "url": "https://arxiv.org/abs/2304.08470", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
For forty years, observing fractionalized anyonic excitations required huge external magnetic fields ($>10\\,\\text{T}$), incompatible with superconducting circuits needed for topological quantum computing. The **Fractional Quantum Anomalous Hall Effect (FQAHE)**—realizing a **Fractional Chern Insulator (FCI)** at $B = 0$—removes the magnetic field altogether.

### Formal Definition & Core Mechanics
In a spin- and valley-polarized topological flat band ([[moire-superlattices|moiré superlattice]]) with non-zero Chern number $C = 1$ and nearly uniform quantum geometry (Berry curvature $\\Omega(\\mathbf{k})$ closely mimicking a Landau level), Coulomb repulsion at fractional fillings $\\nu = p/q$ stabilizes incompressible topologically ordered states with quantized Hall resistance $R_{xy} = \\frac{h}{\\nu e^2}$ and vanishing $R_{xx}$ at **zero external magnetic field**, flanking a zero-field [[composite-fermi-liquid|Composite Fermi Liquid]] at $\\nu = 1/2$.

### Concrete Example & Intuition
Lu et al. (*Nature* 2024, `arXiv:2309.17436`) measured crisp zero-field quantized plateaus at $\\nu = 1, 2/3, 3/5, 4/7, 4/9, 3/7, 2/5$ in rhombohedral pentalayer graphene aligned with hBN, tuned purely by electrostatic gates and displacement field $D$.

### Pitfalls, Assumptions & Edge Cases
- Fractional Chern insulators compete closely with topologically trivial **Charge Density Waves (CDWs)** / Wigner crystals; tuning displacement field $D$ drives sharp quantum phase transitions between FCI and CDW orders.""",
        "diagnostic_question": "Why is realizing the Fractional Quantum Anomalous Hall Effect at zero magnetic field a major breakthrough for topological quantum computation compared to traditional FQHE?",
    },

    # =========================================================================
    # DOMAIN 5: ASTROPHYSICS & COSMOLOGY (DESI 2024 VI, arXiv:2404.03002)
    # =========================================================================
    {
        "id": "flrw-metric-friedmann-equations",
        "title": "FLRW Metric and the Friedmann Equations",
        "domain": "Astrophysics & Cosmology",
        "subdomain": "Cosmology",
        "summary": "Homogeneous, isotropic expanding spacetime metric ds^2 = -c^2 dt^2 + a(t)^2 dSigma^2 and the ODEs governing the cosmic scale factor a(t).",
        "difficulty": 4,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["friedmann equations", "flrw metric", "scale factor", "hubble parameter", "cosmic expansion"],
        "resources": [
            {"title": "Wikipedia: Friedmann Equations", "url": "https://en.wikipedia.org/wiki/Friedmann_equations", "kind": "wiki"},
            {"title": "Wikipedia: Friedmann–Lemaître–Robertson–Walker Metric", "url": "https://en.wikipedia.org/wiki/Friedmann%E2%80%93Lema%C3%AEtre%E2%80%93Robertson%E2%80%93Walker_metric", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
On scales above ~100 Mpc, the universe is remarkably homogeneous and isotropic. Substituting this symmetry into General Relativity (via the Einstein–Hilbert [[lagrangian-mechanics|action]]) reduces Einstein's ten coupled PDEs to two [[odes|ordinary differential equations]] for a single cosmic scale factor $a(t)$.

### Formal Definition & Core Mechanics
The **FLRW metric** describes expanding space with spatial curvature $k \\in \\{-1, 0, +1\\}$:
$$ds^2 = -c^2 dt^2 + a(t)^2\\left[\\frac{dr^2}{1 - kr^2} + r^2(d\\theta^2 + \\sin^2\\theta\\,d\\phi^2)\\right]$$
Its dynamics obey the **Friedmann equations** for the Hubble expansion rate $H(t) := \\dot{a}/a$:
$$H^2 = \\left(\\frac{\\dot{a}}{a}\\right)^2 = \\frac{8\\pi G}{3}\\rho - \\frac{k c^2}{a^2} + \\frac{\\Lambda c^2}{3}, \\qquad \\frac{\\ddot{a}}{a} = -\\frac{4\\pi G}{3}\\left(\\rho + \\frac{3P}{c^2}\\right) + \\frac{\\Lambda c^2}{3}$$

### Concrete Example & Intuition
A fluid with equation of state $P = w\\rho c^2$ dilutes as $\\rho \\propto a^{-3(1+w)}$: ordinary/dark matter ($w = 0$) scales as $a^{-3}$, radiation ($w = 1/3$) as $a^{-4}$, and a cosmological constant ($w = -1$) stays constant—causing **accelerated expansion** ($\\ddot{a} > 0$) whenever $w < -1/3$!

### Pitfalls, Assumptions & Edge Cases
- The FLRW metric is an exact background average; small density perturbations $\\delta\\rho/\\rho \\sim 10^{-5}$ grow gravitationally on top of it to form galaxies and [[baryon-acoustic-oscillations|BAO]].""",
        "diagnostic_question": "From the second Friedmann equation, why does an energy component with equation-of-state parameter w < -1/3 cause the expansion of the universe to accelerate?",
    },
    {
        "id": "cosmological-redshift-distances",
        "title": "Cosmological Redshift and Comoving Distance Measures",
        "domain": "Astrophysics & Cosmology",
        "subdomain": "Observational Cosmology",
        "summary": "Relating observed spectral wavelength stretching 1 + z = 1/a(t) to radial and transverse comoving distances D_M(z) and D_H(z) = c / H(z).",
        "difficulty": 4,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["redshift", "comoving distance", "hubble distance", "angular diameter distance"],
        "resources": [
            {"title": "Wikipedia: Distance Measures (Cosmology)", "url": "https://en.wikipedia.org/wiki/Distance_measures_(cosmology)", "kind": "wiki"},
            {"title": "Distance measures in cosmology (Hogg, 1999, arXiv:astro-ph/9905116)", "url": "https://arxiv.org/abs/astro-ph/9905116", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
In an expanding [[flrw-metric-friedmann-equations|FLRW universe]], there is no single unique notion of distance to a distant galaxy. Spectroscopic surveys measure a galaxy's **redshift** $z$ and sky angle $\\Delta\\theta$, which map directly to the expansion history $H(z)$ via [[definite-integrals|definite integrals]].

### Formal Definition & Core Mechanics
As space expands from emission scale factor $a$ to $a_0 = 1$, photon wavelengths stretch by $1 + z = \\lambda_{\\text{obs}}/\\lambda_{\\text{emit}} = 1/a$. In a flat universe ($k = 0$), the **transverse comoving distance** $D_M(z)$ and **Hubble distance** $D_H(z)$ are:
$$D_H(z) = \\frac{c}{H(z)}, \\qquad D_M(z) = \\int_0^z \\frac{c\\,dz'}{H(z')}$$
Measuring an object of known physical comoving size $r_d$ across the sky gives $D_M(z)/r_d$, while measuring it along the line of sight gives $D_H(z)/r_d$!

### Concrete Example & Intuition
In DESI 2024 (`arXiv:2404.03002`), over 6 million galaxies, quasars, and Lyman-$\\alpha$ forest sightlines spanning $0.1 < z < 4.2$ measure $D_M(z)/r_d$ and $D_H(z)/r_d$ across 7 redshift bins—directly mapping $H(z)$ over the past 11 billion years.

### Pitfalls, Assumptions & Edge Cases
- Local peculiar velocities of galaxies add Doppler shifts (**redshift-space distortions**) on top of Hubble expansion, which must be modeled carefully in 3D clustering analyses.""",
        "diagnostic_question": "Why does measuring a known physical ruler both transversely across the sky and radially along the line of sight separately determine D_M(z) and H(z)?",
    },
    {
        "id": "baryon-acoustic-oscillations",
        "title": "Baryon Acoustic Oscillations (BAO) Standard Ruler",
        "domain": "Astrophysics & Cosmology",
        "subdomain": "Observational Cosmology",
        "summary": "Sound waves frozen in the primordial photon-baryon plasma at recombination imprint a ~147 Mpc comoving correlation peak in galaxy clustering.",
        "difficulty": 4,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["bao", "baryon acoustic oscillations", "sound horizon", "standard ruler", "correlation function"],
        "resources": [
            {"title": "Wikipedia: Baryon Acoustic Oscillations", "url": "https://en.wikipedia.org/wiki/Baryon_acoustic_oscillations", "kind": "wiki"},
            {"title": "DESI 2024 VI: Cosmological Constraints from BAO (arXiv:2404.03002)", "url": "https://arxiv.org/abs/2404.03002", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
To measure the expansion history $H(z)$ via [[cosmological-redshift-distances|cosmological distances]], astronomers need a **standard ruler** of known physical length visible across billions of light-years. **Baryon Acoustic Oscillations (BAO)** provide a geometric ruler calibrated by early-universe physics.

### Formal Definition & Core Mechanics
Before recombination ($z_* \\approx 1100$), photons and baryons were tightly coupled into a hot plasma where overdensities launched spherical acoustic waves at sound speed $c_s \\approx c/\\sqrt{3}$. When neutral hydrogen formed ($z_d \\approx 1060$, the drag epoch), photons decoupled and the sound waves froze at the comoving **sound horizon**:
$$r_d = \\int_{z_d}^{\\infty} \\frac{c_s(z)}{H(z)}\\,dz \\approx 147\\,\\text{Mpc}$$
This leaves a slight excess probability of finding pairs of galaxies separated by $r_d$ in the 3D two-point correlation function $\\xi(r)$—measurable with sub-percent statistical precision using millions of galaxies ([[central-limit-theorem|sample variance scaling]]).

### Concrete Example & Intuition
Because BAO is purely a **geometric** feature of linear-scale clustering (~150 Mpc), it is far less susceptible to astrophysical systematics than supernova brightness calibration—making DESI's Year 1 BAO measurements (`arXiv:2404.03002`) a gold-standard probe of cosmic expansion.

### Pitfalls, Assumptions & Edge Cases
- BAO alone measures only the dimensionless ratios $D_M(z)/r_d$ and $D_H(z)/r_d$; breaking the degeneracy between $H_0$ and $r_d$ requires an external calibration of $r_d$ (from CMB or Big Bang Nucleosynthesis).""",
        "diagnostic_question": "Why do BAO measurements alone constrain the product H_0 * r_d rather than H_0 independently?",
    },
    {
        "id": "lambda-cdm-model",
        "title": "The ΛCDM Concordance Cosmological Model",
        "domain": "Astrophysics & Cosmology",
        "subdomain": "Cosmology",
        "summary": "Six-parameter standard model of cosmology combining cold dark matter (Omega_m ~ 0.31), baryons, and a static cosmological constant Lambda (w = -1).",
        "difficulty": 4,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["lambda-cdm", "cosmological constant", "dark matter", "dark energy", "concordance model"],
        "resources": [
            {"title": "Wikipedia: Lambda-CDM Model", "url": "https://en.wikipedia.org/wiki/Lambda-CDM_model", "kind": "wiki"},
            {"title": "Planck 2018 Results VI: Cosmological Parameters (arXiv:1807.06209)", "url": "https://arxiv.org/abs/1807.06209", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Combining Cosmic Microwave Background (CMB) anisotropies, [[baryon-acoustic-oscillations|BAO]], and Type Ia supernovae established a remarkably economical 6-parameter standard model of the universe: **flat $\\Lambda\\text{CDM}$**.

### Formal Definition & Core Mechanics
In flat $\\Lambda\\text{CDM}$, the [[flrw-metric-friedmann-equations|Friedmann equation]] simplifies to:
$$H^2(z) = H_0^2\\left[\\Omega_m(1+z)^3 + \\Omega_r(1+z)^4 + \\Omega_\\Lambda\\right], \\qquad \\Omega_m + \\Omega_r + \\Omega_\\Lambda = 1$$
where dark energy is strictly a **static cosmological constant** $\\Lambda$ with constant vacuum energy density ($w \\equiv -1$), accounting for $\\Omega_\\Lambda \\approx 0.69$ of today's energy budget alongside cold dark matter + baryons ($\\Omega_m \\approx 0.31$).

### Concrete Example & Intuition
DESI 2024 BAO data alone are fully consistent with flat $\\Lambda\\text{CDM}$ ($\\Omega_m = 0.295 \\pm 0.015$), and combined with Planck+ACT CMB give $H_0 = 67.97 \\pm 0.38\\,\\text{km s}^{-1}\\,\\text{Mpc}^{-1}$ and a tight upper bound on total neutrino mass $\\sum m_\\nu < 0.072\\,\\text{eV}$ (`arXiv:2404.03002`).

### Pitfalls, Assumptions & Edge Cases
- Two persistent anomalies challenge pure $\\Lambda\\text{CDM}$: the $H_0$ tension between local distance-ladder measurements and CMB+BAO, and recent hints of evolving dark energy when testing beyond $w = -1$.""",
        "diagnostic_question": "In flat Lambda-CDM, why does dark energy dominate at late times (z near 0) while matter dominated at earlier epochs (z >> 1)?",
    },
    {
        "id": "cpl-dark-energy-parameterization",
        "title": "CPL (w₀–wₐ) Dark Energy Equation of State",
        "domain": "Astrophysics & Cosmology",
        "subdomain": "Cosmology",
        "summary": "Two-parameter expansion w(a) = w_0 + w_a(1 - a) testing whether dark energy density evolves with cosmic time rather than remaining a static constant.",
        "difficulty": 4,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["cpl parameterization", "w0 wa", "equation of state", "quintessence", "phantom crossing"],
        "resources": [
            {"title": "Accelerating Universes with Scaling Dark Matter (Chevallier & Polarski, 2001)", "url": "https://arxiv.org/abs/gr-qc/0009008", "kind": "paper"},
            {"title": "Exploring the Expansion History of the Universe (Linder, 2003)", "url": "https://arxiv.org/abs/astro-ph/0208512", "kind": "paper"},
            {"title": "DESI 2024 VI (arXiv:2404.03002)", "url": "https://arxiv.org/abs/2404.03002", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
In [[lambda-cdm-model|$\\Lambda\\text{CDM}$]], dark energy is assumed to have fixed equation of state $w = P/(\\rho c^2) \\equiv -1$. To test whether dark energy is actually a dynamical scalar field (like quintessence) whose density changes over time, cosmologists use the **Chevallier–Polarski–Linder (CPL)** parameterization.

### Formal Definition & Core Mechanics
Expanding $w$ linearly in the scale factor $a = 1/(1+z)$ around today ($a = 1$):
$$w(a) = w_0 + w_a(1 - a) = w_0 + w_a\\frac{z}{1 + z}$$
Integrating the fluid conservation equation $\\dot{\\rho} + 3H(1+w)\\rho = 0$ yields the evolving dark energy density:
$$\\rho_{\\text{DE}}(a) = \\rho_{\\text{DE},0} \\, a^{-3(1 + w_0 + w_a)} \\exp\\!\\left(-3 w_a(1 - a)\\right)$$
Static $\\Lambda\\text{CDM}$ corresponds to the exact point $(w_0, w_a) = (-1, 0)$.

### Concrete Example & Intuition
If $w_0 > -1$ and $w_a < 0$, then dark energy was *more* negative ($w < -1$, "phantom-like") at higher redshift and is weakening today ($w > -1$)—a signature that cannot be produced by a single minimally coupled canonical quintessence field without crossing the phantom divide!

### Pitfalls, Assumptions & Edge Cases
- CPL is a phenomenological 2-parameter Taylor expansion in $a$; strong preferences in $(w_0, w_a)$ must be cross-checked against non-parametric reconstructions of $H(z)$.""",
        "diagnostic_question": "What physical behavior of dark energy over cosmic time is implied by the quadrant w_0 > -1 and w_a < 0 in the CPL parameterization?",
    },
    {
        "id": "dynamical-dark-energy-bao-constraints",
        "title": "Joint BAO–CMB–Supernova Constraints on Dynamical Dark Energy",
        "domain": "Frontier Research",
        "subdomain": "Observational Cosmology",
        "summary": "Combining DESI Year 1 BAO, Planck/ACT CMB, and Type Ia supernovae reveals a 2.5σ–3.9σ preference for evolving dark energy (w_0 > -1, w_a < 0) over ΛCDM.",
        "difficulty": 5,
        "estimated_hours": 3.5,
        "is_frontier": True,
        "keywords": ["desi 2024", "dynamical dark energy", "neutrino mass bound", "pantheon+", "des-sn5yr"],
        "resources": [
            {"title": "DESI 2024 VI: Cosmological Constraints from BAO (DESI Collaboration, arXiv:2404.03002)", "url": "https://arxiv.org/abs/2404.03002", "kind": "paper"},
            {"title": "DESI Data Release & Science Portal", "url": "https://data.desi.lbl.gov/", "kind": "docs"},
        ],
        "learning_material": """### Motivation & Problem Statement
Individual cosmological probes suffer from geometric parameter degeneracies (e.g., $w_0$ vs. $w_a$ vs. $\\Omega_m$). Combining high-redshift CMB sound-horizon anchors, intermediate-redshift DESI [[baryon-acoustic-oscillations|BAO]] ($0.1 < z < 4.2$), and low-redshift Type Ia supernovae breaks these degeneracies to stress-test [[lambda-cdm-model|$\\Lambda\\text{CDM}$]] in the [[cpl-dark-energy-parameterization|$w_0$–$w_a$ plane]].

### Formal Definition & Core Mechanics
Using a strict **blinded analysis** pipeline over 6 million spectra, DESI 2024 VI (`arXiv:2404.03002`) computes the joint posterior over $(\\Omega_m, H_0, w_0, w_a, \\sum m_\\nu)$:
- **DESI + CMB:** prefers $w_0 > -1, w_a < 0$ over $(-1, 0)$ at $2.6\\sigma$.
- **DESI + CMB + Pantheon+ / Union3 / DES-SN5YR:** preference strengthens to **$2.5\\sigma$, $3.5\\sigma$, and $3.9\\sigma$**, respectively.
- Allowing $(w_0, w_a)$ to vary also relaxes the $\\Lambda\\text{CDM}$ neutrino-mass ceiling from $\\sum m_\\nu < 0.072\\,\\text{eV}$ to $< 0.195\\,\\text{eV}$ (95% CL), easing tension with the inverted neutrino mass hierarchy ($\\ge 0.10\\,\\text{eV}$).

### Concrete Example & Intuition
Because BAO measures $D_M(z)/r_d$ and $D_H(z)/r_d$ at $z \\in [0.3, 2.3]$ while supernovae tightly anchor luminosity distance slopes at $z < 1$, their contours intersect at steep angles in $(w_0, w_a)$ space—pinning down whether dark energy is truly constant or slowly decaying!

### Pitfalls, Assumptions & Edge Cases
- A $2.5\\sigma\\text{–}3.9\\sigma$ preference is intriguing evidence, not yet a $5\\sigma$ discovery; DESI's full 5-year survey (40+ million spectra) and Euclid will decisively confirm or refute dynamical dark energy.""",
        "diagnostic_question": "Why does combining DESI BAO with CMB and Type Ia supernovae dramatically tighten constraints in the (w_0, w_a) plane compared to any single dataset alone?",
    },
]

# Strictly 1-step-feasible (Delta difficulty <= 1), transitively-reduced prerequisite edges
ARXIV_FRONTIER_EDGES: list[tuple[str, str, str, str]] = [
    # Domain 1: AI & Reasoning (DeepSeek-R1)
    ("policy-gradient-theorem", "verifiable-rule-based-rewards", "required", "RLVR supplies deterministic terminal rewards to policy-gradient updates"),
    ("verifiable-rule-based-rewards", "rejection-sampling-sft", "required", "RFT filters sampled trajectories using deterministic verifiable rewards"),
    ("kl-divergence", "rejection-sampling-sft", "recommended", "Supervised cross-entropy on accepted traces minimizes forward KL to the filtered policy"),
    ("grpo", "emergent-chain-of-thought-self-verification", "required", "Pure outcome RL via GRPO induces spontaneous test-time scaling and self-verification"),
    ("verifiable-rule-based-rewards", "emergent-chain-of-thought-self-verification", "required", "Unhackable accuracy and format rewards drive long-horizon reasoning emergence"),
    ("emergent-chain-of-thought-self-verification", "reasoning-distillation", "required", "Frontier RL teachers generate the verified long-CoT reasoning patterns to distill"),
    ("rejection-sampling-sft", "reasoning-distillation", "required", "Distillation trains smaller dense students via SFT on rejection-sampled teacher traces"),

    # Domain 2: Quantum Error Correction (Bivariate Bicycle Codes)
    ("finite-fields", "classical-linear-codes", "required", "Binary linear codes are vector subspaces over F_2"),
    ("dags-graph-algorithms", "classical-linear-codes", "recommended", "Tanner graphs represent sparse parity-check matrices as bipartite graphs"),
    ("classical-linear-codes", "css-quantum-codes", "required", "CSS codes pair two classical binary parity-check matrices with H_X H_Z^T = 0"),
    ("quantum-entanglement", "css-quantum-codes", "required", "Quantum codewords protect entangled logical states against X and Z errors"),
    ("classical-linear-codes", "tanner-graph-thickness", "required", "Thickness decomposes a code's Tanner graph into planar hardware routing layers"),
    ("classical-linear-codes", "belief-propagation-osd-decoding", "required", "BP-OSD decodes sparse parity-check equations over F_2 on the Tanner graph"),
    ("shannon-entropy", "belief-propagation-osd-decoding", "recommended", "Soft log-likelihood ratios propagate marginal uncertainty across check nodes"),
    ("qldpc-codes", "bivariate-bicycle-codes", "required", "Bivariate bicycle codes are a high-threshold finite-length family of qLDPC codes"),
    ("tanner-graph-thickness", "bivariate-bicycle-codes", "required", "Degree-6 BB codes admit biplanar (thickness-2) superconducting chip layouts"),
    ("belief-propagation-osd-decoding", "bivariate-bicycle-codes", "required", "BP-OSD achieves ~0.8% circuit-level threshold on the [[144,12,12]] gross code"),

    # Domain 3: Computational Biology (AlphaFlow)
    ("vectors", "protein-backbone-geometry", "required", "3D bond vectors define each residue's local N-C_alpha-C coordinate frame"),
    ("trigonometry-unit-circle", "protein-backbone-geometry", "required", "Backbone dihedral torsion angles (phi, psi, omega) describe chain folding"),
    ("protein-backbone-geometry", "boltzmann-conformational-ensembles", "required", "Conformational ensembles distribute probability over 3D backbone states"),
    ("statistical-mechanics-partition-function", "boltzmann-conformational-ensembles", "required", "Equilibrium conformational probabilities follow the canonical Boltzmann partition function"),
    ("orthogonal-projection", "se3-equivariance", "required", "3D rotations SO(3) are orthogonal matrices with det(R) = +1"),
    ("protein-backbone-geometry", "se3-equivariance", "required", "Local rigid residue frames realize SE(3)-equivariant molecular coordinates"),
    ("protein-backbone-geometry", "multiple-sequence-alignment", "required", "Evolutionary co-mutation in MSAs reflects 3D spatial contacts in folded backbones"),
    ("shannon-entropy", "multiple-sequence-alignment", "required", "Column entropy and mutual information quantify sequence conservation and co-evolution"),
    ("se3-equivariance", "invariant-point-attention", "required", "IPA computes SE(3)-invariant attention over 3D local residue frames"),
    ("multi-head-attention", "invariant-point-attention", "required", "IPA augments multi-head attention with 3D Euclidean query-key point distances"),
    ("multiple-sequence-alignment", "invariant-point-attention", "required", "MSA-derived single and pair representations condition the IPA structure module"),
    ("boltzmann-conformational-ensembles", "harmonic-polymer-prior", "required", "Harmonic polymer springs model baseline chain connectivity in statistical biophysics"),
    ("positive-semidefinite-matrices", "harmonic-polymer-prior", "required", "The 1D chain Laplacian precision matrix H is symmetric positive semidefinite"),
    ("score-matching", "harmonic-polymer-prior", "required", "Correlated Gaussian priors define tractable score/flow noising paths for polymers"),
    ("flow-matching", "protein-ensemble-flow-matching", "required", "AlphaFlow trains conditional flow matching ODEs to sample conformational ensembles"),
    ("invariant-point-attention", "protein-ensemble-flow-matching", "required", "AlphaFlow repurposes AlphaFold's IPA structure module as its denoiser"),
    ("harmonic-polymer-prior", "protein-ensemble-flow-matching", "required", "Flow trajectories interpolate from the harmonic polymer prior to PDB/MD conformations"),

    # Domain 4: Condensed Matter Physics (FQAHE in Multilayer Graphene)
    ("schrodinger-equation", "bloch-theorem-band-structure", "required", "Bloch states solve the Schrödinger equation in a periodic crystal potential"),
    ("fourier-analysis", "bloch-theorem-band-structure", "required", "Crystal periodicity defines the reciprocal lattice and Brillouin zone via Fourier series"),
    ("bloch-theorem-band-structure", "berry-phase-chern-number", "required", "Berry curvature measures the geometry of Bloch wavefunctions across the Brillouin zone"),
    ("vector-calculus-stokes", "berry-phase-chern-number", "required", "Stokes' theorem converts Berry-phase loop integrals into Brillouin-zone curvature flux"),
    ("bloch-theorem-band-structure", "moire-superlattices", "required", "Moiré superlattice potentials fold crystal bands into narrow flat minibands"),
    ("berry-phase-chern-number", "integer-fractional-quantum-hall", "required", "Quantized Hall conductance sigma_xy = C e^2/h is protected by Chern topology"),
    ("maxwell-electromagnetism", "integer-fractional-quantum-hall", "required", "Strong perpendicular magnetic fields B collapse 2D electrons into flat Landau levels"),
    ("quantum-entanglement", "integer-fractional-quantum-hall", "required", "Fractional quantum Hall fluids exhibit long-range topological entanglement"),
    ("integer-fractional-quantum-hall", "composite-fermi-liquid", "required", "Flux attachment maps the Jain FQHE hierarchy and half-filling to composite fermions"),
    ("moire-superlattices", "fractional-chern-insulator", "required", "Moiré flat bands in rhombohedral pentalayer graphene realize zero-field FCI"),
    ("composite-fermi-liquid", "fractional-chern-insulator", "required", "Zero-field FQAHE plateaus flank an emergent nu = 1/2 composite Fermi liquid"),

    # Domain 5: Astrophysics & Cosmology (DESI 2024 VI)
    ("einstein-field-equations", "flrw-metric-friedmann-equations", "required", "Applying Einstein's equations to a homogeneous isotropic fluid yields the Friedmann equations"),
    ("statistical-mechanics-partition-function", "flrw-metric-friedmann-equations", "required", "Perfect-fluid equation of state p = w*rho and thermodynamic scaling govern radiation, matter, and vacuum energy in the Friedmann equations"),
    ("flrw-metric-friedmann-equations", "cosmological-redshift-distances", "required", "Comoving distance integrals depend directly on the Friedmann expansion rate H(z)"),
    ("maxwell-electromagnetism", "cosmological-redshift-distances", "recommended", "Null electromagnetic wave geodesics in expanding spacetime stretch photon wavelength as 1+z = a0/a"),
    ("cosmological-redshift-distances", "baryon-acoustic-oscillations", "required", "BAO measures D_M(z)/r_d and D_H(z)/r_d across spectroscopic redshift bins"),
    ("cosmic-microwave-background", "baryon-acoustic-oscillations", "required", "Recombination freezes primordial acoustic waves at the CMB-calibrated sound horizon r_d"),
    ("fourier-analysis", "baryon-acoustic-oscillations", "recommended", "BAO wiggles appear as oscillatory peaks in the 3D galaxy power spectrum P(k)"),
    ("central-limit-theorem", "baryon-acoustic-oscillations", "recommended", "Sub-percent BAO peak precision comes from averaging millions of galaxy pairs"),
    ("baryon-acoustic-oscillations", "lambda-cdm-model", "required", "BAO standard-ruler distances tightly constrain Omega_m and H_0 in flat Lambda-CDM"),
    ("type-ia-supernovae-standard-candles", "lambda-cdm-model", "required", "Type Ia supernovae independently establish late-time cosmic acceleration (Omega_Lambda ~ 0.69)"),
    ("lambda-cdm-model", "cpl-dark-energy-parameterization", "required", "CPL generalizes static Lambda (w = -1) to evolving w(a) = w_0 + w_a(1 - a)"),
    ("cpl-dark-energy-parameterization", "dynamical-dark-energy-bao-constraints", "required", "DESI + CMB + SNe test dynamical dark energy in the (w_0, w_a) plane"),
]
