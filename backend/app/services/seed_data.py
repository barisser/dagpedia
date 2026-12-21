"""
Atomic single-concept DAG (~75 atomic nodes, ~130 strictly acyclic edges)
from High School Math through Deep Frontier Research.
"""

from sqlalchemy.orm import Session

from app.models import ConceptEdge, ConceptNode
from app.services.seed_nodes_advanced import ADVANCED_NODES
from app.services.seed_nodes_arxiv_frontier import (
    ARXIV_FRONTIER_EDGES,
    ARXIV_FRONTIER_NODES,
)
from app.services.seed_nodes_bridges import BRIDGE_EDGES, BRIDGE_NODES
from app.services.seed_nodes_foundations import FOUNDATION_NODES
from app.services.seed_nodes_landmark_papers import (
    LANDMARK_PAPER_EDGES,
    LANDMARK_PAPER_NODES,
)
from app.services.seed_nodes_landmark_mined import (
    MINED_LANDMARK_EDGES,
    MINED_LANDMARK_NODES,
)
from app.services.seed_nodes_landmark_papers_v2 import (
    LANDMARK_PAPERS_V2_EDGES,
    LANDMARK_PAPERS_V2_NODES,
)
from app.services.seed_nodes_optimization import (
    OPTIMIZATION_PAPER_EDGES,
    OPTIMIZATION_PAPER_NODES,
)

SEED_NODES: list[dict] = (
    FOUNDATION_NODES
    + ADVANCED_NODES
    + OPTIMIZATION_PAPER_NODES
    + ARXIV_FRONTIER_NODES
    + BRIDGE_NODES
    + LANDMARK_PAPER_NODES
    + MINED_LANDMARK_NODES
    + LANDMARK_PAPERS_V2_NODES
)

# Prerequisite edges: (source_id, target_id, strength, rationale)
SEED_EDGES: list[tuple[str, str, str, str]] = [
    # --- High School Math ---
    ("fractions-ratios", "linear-equations", "required", "Solving equations uses inverse arithmetic and rational coefficients"),
    ("fractions-ratios", "pythagorean-theorem", "recommended", "Similarity and geometric scaling rely on ratios"),
    ("fractions-ratios", "combinatorics", "required", "Factorial ratios define binomial coefficients"),
    ("linear-equations", "functions", "required", "Linear relations introduce domain, range, and input-output mappings"),
    ("functions", "quadratic-equations", "required", "Quadratics and polynomials are nonlinear algebraic functions"),
    ("functions", "logarithms", "required", "Logarithms are inverse functions of exponentials"),
    ("logarithms", "geometric-series", "recommended", "Geometric series sum repeated exponential powers r^k"),
    ("pythagorean-theorem", "trigonometry-unit-circle", "required", "Unit circle coordinates satisfy cos^2 + sin^2 = 1"),
    ("trigonometry-unit-circle", "complex-numbers", "required", "Polar form expresses complex numbers via cos and sin"),
    ("logarithms", "complex-numbers", "required", "Euler's formula e^(i*theta) extends exponential rules to angles"),
    ("combinatorics", "basic-probability", "required", "Discrete probability counts outcomes using combinations"),
    ("functions", "propositional-logic-proofs", "recommended", "Injective and bijective maps motivate formal proof"),

    # --- Single-Variable Calculus ---
    ("propositional-logic-proofs", "limits", "recommended", "Epsilon-delta definitions use formal quantifiers"),
    ("limits", "derivatives", "required", "Derivatives are limits of difference quotients"),
    ("trigonometry-unit-circle", "derivatives", "recommended", "Trigonometric derivatives rely on unit-circle limits"),
    ("logarithms", "derivatives", "recommended", "Differentiating e^x and ln(x) is core to calculus"),
    ("derivatives", "chain-rule", "required", "Chain rule differentiates compositions of differentiable functions"),
    ("derivatives", "definite-integrals", "required", "The Fundamental Theorem pairs integration with antiderivatives"),
    ("geometric-series", "definite-integrals", "recommended", "Riemann sums use sigma summation notation"),
    ("derivatives", "taylor-series", "required", "Taylor coefficients use higher-order derivatives f^(n)(a)/n!"),
    ("geometric-series", "taylor-series", "required", "Taylor expansions are infinite power series"),

    # --- Linear Algebra ---
    ("pythagorean-theorem", "vectors", "required", "Euclidean L2 norm generalizes Pythagorean distance to R^n"),
    ("vectors", "dot-product", "required", "Dot product operates on pairs of vectors in R^n"),
    ("trigonometry-unit-circle", "dot-product", "required", "u · v = ||u|| ||v|| cos(theta) links dot products to angles"),
    ("linear-equations", "matrices", "required", "Matrices encode n-dimensional systems of linear equations"),
    ("vectors", "matrices", "required", "Matrix-vector products are linear combinations of columns"),
    ("dot-product", "orthogonal-projection", "required", "Orthogonality is defined by zero dot product"),
    ("matrices", "orthogonal-projection", "required", "Projections map vectors onto matrix column spaces"),
    ("orthogonal-projection", "eigenvalues", "required", "Spectral theorem diagonalizes symmetric matrices orthogonally"),
    ("eigenvalues", "svd", "required", "Singular values are square roots of eigenvalues of A^T A"),
    ("complex-numbers", "hilbert-spaces", "required", "Complex inner products use complex conjugates"),
    ("eigenvalues", "hilbert-spaces", "required", "Hermitian spectral theory extends real eigendecomposition"),
    ("hilbert-spaces", "unitary-operators", "required", "Unitary maps preserve complex inner products"),

    # --- Multivariable Calculus ---
    ("derivatives", "gradient", "required", "Partial derivatives differentiate along each coordinate axis"),
    ("dot-product", "gradient", "required", "Directional derivatives equal grad f · u"),
    ("gradient", "jacobian-matrix", "required", "Jacobians stack row gradients of vector-valued functions"),
    ("matrices", "jacobian-matrix", "required", "Jacobians are linear transformation matrices"),
    ("chain-rule", "jacobian-matrix", "required", "Multivariable chain rule multiplies Jacobian matrices"),
    ("jacobian-matrix", "hessian-matrix", "required", "The Hessian is the Jacobian of the gradient"),
    ("taylor-series", "hessian-matrix", "recommended", "Second-order multivariable Taylor expansion uses the Hessian"),
    ("eigenvalues", "hessian-matrix", "required", "Hessian eigenvalues classify minima vs. saddle points"),

    # --- Probability, Info Theory, Optimization, DiffEq ---
    ("basic-probability", "bayes-theorem", "required", "Bayes' theorem inverts conditional probabilities"),
    ("definite-integrals", "bayes-theorem", "required", "Continuous evidence normalizing constants are integrals"),
    ("definite-integrals", "gaussian-distribution", "required", "Continuous densities integrate to 1"),
    ("matrices", "gaussian-distribution", "required", "Multivariate Gaussians are parameterized by covariance matrices"),
    ("definite-integrals", "expectation-variance", "required", "Continuous expectations are weighted integrals"),
    ("basic-probability", "expectation-variance", "required", "Expectation and variance summarize random variables"),
    ("gaussian-distribution", "central-limit-theorem", "required", "CLT converges to the standard Gaussian distribution"),
    ("expectation-variance", "central-limit-theorem", "required", "CLT scales sample mean variance by 1/n"),
    ("expectation-variance", "shannon-entropy", "required", "Entropy is the expected surprisal of a distribution"),
    ("shannon-entropy", "kl-divergence", "required", "KL divergence equals cross-entropy minus entropy"),
    ("hessian-matrix", "convexity", "required", "Positive semi-definite Hessians certify convexity"),
    ("expectation-variance", "convexity", "recommended", "Jensen's inequality relates convex functions and expectation"),
    ("convexity", "lagrange-multipliers", "recommended", "Strong duality holds for convex optimization problems"),
    ("hessian-matrix", "gradient-descent", "recommended", "Hessian curvature bounds stable step sizes"),
    ("central-limit-theorem", "gradient-descent", "recommended", "Mini-batch SGD gradient noise shrinks as 1/sqrt(B)"),
    ("gradient-descent", "adam-optimizer", "required", "Adam preconditions stochastic gradient descent with moments"),
    ("definite-integrals", "odes", "required", "Solving ODEs integrates continuous rate equations"),
    ("taylor-series", "odes", "recommended", "Matrix exponentials e^(At) are defined by power series"),
    ("eigenvalues", "odes", "required", "Linear ODE stability is determined by eigenvalues"),
    ("odes", "sdes", "required", "SDEs add Brownian diffusion terms to ODE drift"),
    ("brownian-motion-ito-calculus", "sdes", "required", "SDEs are driven by Brownian motion and integrated via Itô calculus"),

    # --- CS & Systems ---
    ("propositional-logic-proofs", "recursion", "recommended", "Recursion mirrors mathematical induction"),
    ("recursion", "dags-graph-algorithms", "required", "DFS and graph traversals use recursion and stacks"),
    ("limits", "dags-graph-algorithms", "recommended", "Big-O complexity uses asymptotic growth rates"),
    ("dags-graph-algorithms", "automatic-differentiation", "required", "Reverse-mode AD traverses computational DAGs topologically"),
    ("jacobian-matrix", "automatic-differentiation", "required", "Reverse-mode AD chains Vector-Jacobian Products"),
    ("computer-memory-hierarchy", "roofline-model", "required", "Roofline bounds kernel throughput by HBM bandwidth times arithmetic intensity"),
    ("roofline-model", "gpu-shared-memory-tiling", "required", "SRAM tiling overcomes HBM memory-bandwidth bottlenecks"),
    ("dags-graph-algorithms", "ring-all-reduce", "required", "Collectives are graph communication schedules"),
    ("roofline-model", "ring-all-reduce", "recommended", "Scaling training balances compute against interconnect bandwidth"),
    ("modular-arithmetic-groups", "finite-fields", "required", "Prime fields GF(p) and extension fields GF(p^k) build on modular arithmetic"),
    ("propositional-logic-proofs", "finite-fields", "required", "Number-theoretic crypto relies on formal modular proofs"),

    # --- Machine Learning & Deep Learning ---
    ("orthogonal-projection", "linear-regression", "required", "OLS projects targets orthogonally onto the feature span"),
    ("gaussian-distribution", "linear-regression", "recommended", "MSE equals MLE under Gaussian observation noise"),
    ("linear-regression", "logistic-regression", "required", "Logistic regression passes linear scores through a sigmoid"),
    ("shannon-entropy", "logistic-regression", "required", "Logistic regression minimizes binary cross-entropy"),
    ("linear-regression", "regularization", "required", "Ridge and Lasso penalize regression weight norms"),
    ("bayes-theorem", "regularization", "required", "L1/L2 penalties correspond to Laplace/Gaussian MAP priors"),
    ("logistic-regression", "backpropagation", "required", "MLPs compose parameterized classification layers"),
    ("automatic-differentiation", "backpropagation", "required", "Backprop is reverse-mode AD on neural networks"),
    ("adam-optimizer", "backpropagation", "required", "Deep networks are optimized with SGD/AdamW"),
    ("backpropagation", "residual-connections", "required", "Skip connections stabilize deep backpropagation"),
    ("residual-connections", "layer-normalization", "required", "Pre-Norm pairs RMSNorm/LayerNorm with residual streams"),
    ("backpropagation", "bpe-tokenization", "required", "Token embeddings are learned end-to-end via backprop"),
    ("bpe-tokenization", "scaled-dot-product-attention", "required", "Attention routes information across token embeddings"),
    ("scaled-dot-product-attention", "multi-head-attention", "required", "Multi-head attention runs parallel scaled dot-product heads"),
    ("multi-head-attention", "rope", "required", "RoPE rotates queries and keys inside each attention head"),
    ("fourier-analysis", "rope", "recommended", "RoPE encodes relative positions via multi-frequency sinusoidal rotations"),
    ("layer-normalization", "kv-caching", "recommended", "Modern Transformer inference stacks Pre-Norm blocks with KV caches"),
    ("rope", "kv-caching", "recommended", "Cached keys store RoPE-rotated positions"),
    ("expectation-variance", "markov-decision-processes", "required", "MDPs maximize expected cumulative reward"),
    ("markov-decision-processes", "bellman-equation", "required", "Bellman equations decompose MDP value recursively"),
    ("bellman-equation", "policy-gradient-theorem", "required", "Advantage functions are defined via Bellman value functions"),
    ("backpropagation", "policy-gradient-theorem", "required", "Deep RL parameterizes policies with neural networks"),
    ("policy-gradient-theorem", "ppo", "required", "PPO stabilizes policy gradients with clipped importance ratios"),
    ("variational-inference", "elbo", "required", "Maximizing the ELBO minimizes reverse KL to the true Bayesian posterior"),
    ("convexity", "elbo", "required", "Jensen's inequality derives the ELBO"),
    ("elbo", "vae", "required", "VAEs maximize the ELBO with neural encoders/decoders"),
    ("backpropagation", "vae", "required", "VAEs train end-to-end via backpropagation"),
    ("backpropagation", "message-passing-gnns", "required", "Message and update layers are trained via backprop"),
    ("jacobian-matrix", "score-matching", "required", "The Stein score and Hyvärinen divergence use gradients and Jacobians of log p(x)"),
    ("sdes", "score-matching", "required", "Reversing a diffusion SDE requires the score function"),
    ("vae", "ddpm", "required", "DDPM is a hierarchical variational bound"),
    ("score-matching", "ddpm", "required", "DDPM noise prediction is denoising score matching"),

    # --- Physics & Quantum ---
    ("newtonian-mechanics-gravity", "lagrangian-mechanics", "required", "Euler-Lagrange equations reformulate Newtonian mechanics via least action"),
    ("jacobian-matrix", "lagrangian-mechanics", "required", "Euler-Lagrange equations use multivariable partial derivatives"),
    ("odes", "lagrangian-mechanics", "required", "Equations of motion are coupled ODEs"),
    ("lagrangian-mechanics", "schrodinger-equation", "recommended", "Hamiltonians generate quantum time evolution"),
    ("unitary-operators", "schrodinger-equation", "required", "Time evolution e^(-iHt/hbar) is unitary"),
    ("tensor-products-composite-systems", "quantum-entanglement", "required", "Entangled states are non-separable vectors in tensor product Hilbert spaces"),
    ("quantum-entanglement", "quantum-fourier-transform", "required", "QFT entangles qubits via controlled phase gates"),
    ("fourier-analysis", "quantum-fourier-transform", "required", "QFT implements the discrete Fourier transform in O(n^2) quantum gates"),
    ("quantum-fourier-transform", "shors-algorithm", "required", "Shor's algorithm uses inverse QFT for phase estimation"),
    ("finite-fields", "shors-algorithm", "required", "Factoring reduces to modular order finding"),
    ("quantum-propagators-action", "path-integrals", "required", "Time-slicing the quantum propagator yields Feynman's path integral"),
    ("pauli-clifford-group", "stabilizer-codes", "required", "Stabilizer codes are +1 eigenspaces of Abelian Pauli subgroups"),
    ("quantum-entanglement", "stabilizer-codes", "required", "Stabilizer codes encode logical qubits in entangled subspaces"),
    ("stabilizer-codes", "surface-codes", "required", "Surface codes arrange weight-4 stabilizers on a 2D grid"),
    ("css-quantum-codes", "surface-codes", "required", "Surface codes are planar CSS stabilizer codes separating X and Z plaquettes"),

    # --- Deep Frontier Research ---
    ("transformer-architecture", "flash-attention", "required", "FlashAttention accelerates exact self-attention inside Transformer blocks"),
    ("gpu-shared-memory-tiling", "flash-attention", "required", "Online softmax tiling runs fused inside GPU SRAM"),
    ("flash-attention", "flash-attention-3", "required", "FA-3 adds Hopper warp specialization and FP8 Hadamard tiling"),
    ("autoregressive-decoding-sampling", "paged-attention", "required", "PagedAttention virtualizes KV-cache blocks for batched LLM serving"),
    ("autoregressive-decoding-sampling", "speculative-decoding", "required", "Parallel verification exploits memory-bound autoregressive decode"),
    ("autoregressive-decoding-sampling", "rlhf", "required", "RLHF rolls out autoregressive Transformer completions"),
    ("reward-modeling-bradley-terry", "rlhf", "required", "RLHF optimizes policies against a learned Bradley-Terry reward model"),
    ("rlhf", "dpo", "required", "DPO reparameterizes the KL-constrained RLHF objective"),
    ("rlhf", "grpo", "required", "GRPO replaces PPO's critic with group-normalized advantages"),
    ("grpo", "process-reward-models", "required", "Verifiable RL and step-level PRMs scale test-time reasoning"),
    ("tree-search-mcts", "process-reward-models", "required", "PRMs score intermediate branches during guided beam and tree search"),
    ("transformer-architecture", "chinchilla-scaling-laws", "required", "Chinchilla fits power-law loss scaling for autoregressive Transformers"),
    ("distributed-data-parallelism", "chinchilla-scaling-laws", "required", "Compute-optimal pretraining runs across distributed GPU clusters"),
    ("chinchilla-scaling-laws", "mixture-of-experts", "required", "MoE shifts scaling frontiers by decoupling capacity from FLOPs"),
    ("transformer-architecture", "superposition-hypothesis", "required", "Superposition occurs in the Transformer residual stream"),
    ("transformer-architecture", "induction-heads", "required", "Induction circuits compose two attention heads across Transformer layers"),
    ("superposition-hypothesis", "sparse-autoencoders", "required", "SAEs untangle superposed features into monosemantic directions"),
    ("sparse-dictionary-learning", "sparse-autoencoders", "required", "SAEs amortize overcomplete sparse dictionary learning with neural encoders"),
    ("sparse-autoencoders", "transcoders-attribution-graphs", "required", "Transcoders extend SAEs to trace cross-layer MLP circuits"),
    ("induction-heads", "transcoders-attribution-graphs", "recommended", "Attribution graphs generalize hand-discovered circuits"),
    ("ddpm", "flow-matching", "required", "Flow matching straightens diffusion trajectories via continuous velocity ODEs"),
    ("flow-matching", "diffusion-transformers", "required", "Modern DiTs train with flow matching over latent patches"),
    ("transformer-architecture", "diffusion-transformers", "required", "DiT replaces U-Net backbones with scalable Transformer blocks"),
    ("linear-state-space-models", "mamba-ssm", "required", "Mamba makes linear SSM discretization steps input-dependent (selective)"),
    ("gpu-shared-memory-tiling", "mamba-ssm", "required", "Mamba's selective scan runs fused in on-chip SRAM"),
    ("mamba-ssm", "test-time-training", "required", "TTT generalizes SSM hidden states into fast-weight neural nets"),
    ("meta-learning-fast-weights", "test-time-training", "required", "TTT updates hidden-state weights via inner self-supervised gradient descent"),
    ("surface-codes", "qldpc-codes", "required", "qLDPC escapes the surface code's O(1/d^2) rate limit"),
    ("surface-codes", "magic-state-distillation", "required", "Distillation supplies non-Clifford T gates to QEC codes"),
    ("shors-algorithm", "magic-state-distillation", "recommended", "Fault-tolerant Shor circuits are dominated by T-gate distillation"),
    ("arithmetic-circuits-r1cs", "zk-snarks", "required", "zk-SNARKs prove R1CS / QAP polynomial identities succinctly in zero knowledge"),
    ("dependent-type-theory", "lean4-autoformalization", "required", "Lean 4 checks mathematical proofs inside a dependent type theory kernel"),
    ("process-reward-models", "lean4-autoformalization", "recommended", "Reasoning search pairs with Lean 4 for automated theorem proving"),
] + OPTIMIZATION_PAPER_EDGES + ARXIV_FRONTIER_EDGES + BRIDGE_EDGES + LANDMARK_PAPER_EDGES + MINED_LANDMARK_EDGES + LANDMARK_PAPERS_V2_EDGES


def seed_initial_graph(db: Session) -> None:
    """Idempotently seed and incrementally sync any newly added starter concepts & edges."""
    existing_node_ids = {row[0] for row in db.query(ConceptNode.id).all()}
    added_nodes = 0
    for item in SEED_NODES:
        if item["id"] not in existing_node_ids:
            db.add(ConceptNode(**item))
            existing_node_ids.add(item["id"])
            added_nodes += 1
    if added_nodes:
        db.flush()

    existing_edges = {
        (row[0], row[1]) for row in db.query(ConceptEdge.source_id, ConceptEdge.target_id).all()
    }
    added_edges = 0
    for src, tgt, strength, rationale in SEED_EDGES:
        if (
            src in existing_node_ids
            and tgt in existing_node_ids
            and src != tgt
            and (src, tgt) not in existing_edges
        ):
            db.add(
                ConceptEdge(
                    source_id=src,
                    target_id=tgt,
                    strength=strength,
                    rationale=rationale,
                )
            )
            existing_edges.add((src, tgt))
            added_edges += 1

    if added_nodes or added_edges:
        db.commit()
