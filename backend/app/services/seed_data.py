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
from app.services.seed_nodes_foundations import FOUNDATION_NODES
from app.services.seed_nodes_optimization import (
    OPTIMIZATION_PAPER_EDGES,
    OPTIMIZATION_PAPER_NODES,
)

SEED_NODES: list[dict] = (
    FOUNDATION_NODES + ADVANCED_NODES + OPTIMIZATION_PAPER_NODES + ARXIV_FRONTIER_NODES
)

# Prerequisite edges: (source_id, target_id, strength, rationale)
SEED_EDGES: list[tuple[str, str, str, str]] = [
    # --- High School Math ---
    ("fractions-ratios", "linear-equations", "required", "Solving equations uses inverse arithmetic and rational coefficients"),
    ("fractions-ratios", "pythagorean-theorem", "recommended", "Similarity and geometric scaling rely on ratios"),
    ("fractions-ratios", "combinatorics", "required", "Factorial ratios define binomial coefficients"),
    ("fractions-ratios", "basic-probability", "required", "Event probabilities are ratios of favorable to total outcomes"),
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
    ("functions", "limits", "required", "Limits analyze local function behavior near a point"),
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
    ("matrices", "eigenvalues", "required", "Eigenvectors are invariant directions of square matrices"),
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
    ("logarithms", "shannon-entropy", "required", "Surprisal is measured logarithmically in bits or nats"),
    ("expectation-variance", "shannon-entropy", "required", "Entropy is the expected surprisal of a distribution"),
    ("shannon-entropy", "kl-divergence", "required", "KL divergence equals cross-entropy minus entropy"),
    ("hessian-matrix", "convexity", "required", "Positive semi-definite Hessians certify convexity"),
    ("expectation-variance", "convexity", "recommended", "Jensen's inequality relates convex functions and expectation"),
    ("gradient", "lagrange-multipliers", "required", "Constrained optima align objective and constraint gradients"),
    ("convexity", "lagrange-multipliers", "recommended", "Strong duality holds for convex optimization problems"),
    ("gradient", "gradient-descent", "required", "Gradient descent steps along -grad L"),
    ("hessian-matrix", "gradient-descent", "recommended", "Hessian curvature bounds stable step sizes"),
    ("central-limit-theorem", "gradient-descent", "recommended", "Mini-batch SGD gradient noise shrinks as 1/sqrt(B)"),
    ("gradient-descent", "adam-optimizer", "required", "Adam preconditions stochastic gradient descent with moments"),
    ("definite-integrals", "odes", "required", "Solving ODEs integrates continuous rate equations"),
    ("taylor-series", "odes", "recommended", "Matrix exponentials e^(At) are defined by power series"),
    ("eigenvalues", "odes", "required", "Linear ODE stability is determined by eigenvalues"),
    ("odes", "sdes", "required", "SDEs add Brownian diffusion terms to ODE drift"),
    ("gaussian-distribution", "sdes", "required", "Brownian increments follow Gaussian distributions"),

    # --- CS & Systems ---
    ("propositional-logic-proofs", "recursion", "recommended", "Recursion mirrors mathematical induction"),
    ("recursion", "dags-graph-algorithms", "required", "DFS and graph traversals use recursion and stacks"),
    ("limits", "dags-graph-algorithms", "recommended", "Big-O complexity uses asymptotic growth rates"),
    ("dags-graph-algorithms", "automatic-differentiation", "required", "Reverse-mode AD traverses computational DAGs topologically"),
    ("jacobian-matrix", "automatic-differentiation", "required", "Reverse-mode AD chains Vector-Jacobian Products"),
    ("recursion", "roofline-model", "recommended", "Systems intuition builds on programming fundamentals"),
    ("roofline-model", "gpu-shared-memory-tiling", "required", "SRAM tiling overcomes HBM memory-bandwidth bottlenecks"),
    ("dags-graph-algorithms", "ring-all-reduce", "required", "Collectives are graph communication schedules"),
    ("roofline-model", "ring-all-reduce", "recommended", "Scaling training balances compute against interconnect bandwidth"),
    ("quadratic-equations", "finite-fields", "required", "Polynomial rings over GF(p) generalize real polynomials"),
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
    ("expectation-variance", "layer-normalization", "required", "Normalization standardizes per-token activation variance"),
    ("backpropagation", "bpe-tokenization", "required", "Token embeddings are learned end-to-end via backprop"),
    ("shannon-entropy", "bpe-tokenization", "required", "Autoregressive language modeling minimizes cross-entropy"),
    ("bpe-tokenization", "scaled-dot-product-attention", "required", "Attention routes information across token embeddings"),
    ("dot-product", "scaled-dot-product-attention", "required", "Attention logits are dot products between queries and keys"),
    ("expectation-variance", "scaled-dot-product-attention", "required", "1/sqrt(d_k) keeps dot-product variance at O(1)"),
    ("scaled-dot-product-attention", "multi-head-attention", "required", "Multi-head attention runs parallel scaled dot-product heads"),
    ("multi-head-attention", "rope", "required", "RoPE rotates queries and keys inside each attention head"),
    ("complex-numbers", "rope", "required", "RoPE applies 2D complex rotations e^(i*m*theta)"),
    ("multi-head-attention", "kv-caching", "required", "KV caching stores past attention keys and values"),
    ("layer-normalization", "kv-caching", "recommended", "Modern Transformer inference stacks Pre-Norm blocks with KV caches"),
    ("rope", "kv-caching", "recommended", "Cached keys store RoPE-rotated positions"),
    ("expectation-variance", "markov-decision-processes", "required", "MDPs maximize expected cumulative reward"),
    ("geometric-series", "markov-decision-processes", "required", "Discounted returns are geometric series"),
    ("markov-decision-processes", "bellman-equation", "required", "Bellman equations decompose MDP value recursively"),
    ("bellman-equation", "policy-gradient-theorem", "required", "Advantage functions are defined via Bellman value functions"),
    ("backpropagation", "policy-gradient-theorem", "required", "Deep RL parameterizes policies with neural networks"),
    ("policy-gradient-theorem", "ppo", "required", "PPO stabilizes policy gradients with clipped importance ratios"),
    ("bayes-theorem", "elbo", "required", "ELBO lower-bounds intractable Bayesian log-evidence"),
    ("convexity", "elbo", "required", "Jensen's inequality derives the ELBO"),
    ("kl-divergence", "elbo", "required", "ELBO gap equals KL(q || posterior)"),
    ("elbo", "vae", "required", "VAEs maximize the ELBO with neural encoders/decoders"),
    ("gaussian-distribution", "vae", "required", "Reparameterization samples Gaussian latents differentiably"),
    ("backpropagation", "vae", "required", "VAEs train end-to-end via backpropagation"),
    ("dags-graph-algorithms", "message-passing-gnns", "required", "GNNs aggregate features over graph neighborhoods"),
    ("backpropagation", "message-passing-gnns", "required", "Message and update layers are trained via backprop"),
    ("gradient", "score-matching", "required", "The Stein score is grad_x log p(x)"),
    ("sdes", "score-matching", "required", "Reversing a diffusion SDE requires the score function"),
    ("vae", "ddpm", "required", "DDPM is a hierarchical variational bound"),
    ("score-matching", "ddpm", "required", "DDPM noise prediction is denoising score matching"),

    # --- Physics & Quantum ---
    ("jacobian-matrix", "lagrangian-mechanics", "required", "Euler-Lagrange equations use multivariable partial derivatives"),
    ("odes", "lagrangian-mechanics", "required", "Equations of motion are coupled ODEs"),
    ("lagrangian-mechanics", "schrodinger-equation", "recommended", "Hamiltonians generate quantum time evolution"),
    ("unitary-operators", "schrodinger-equation", "required", "Time evolution e^(-iHt/hbar) is unitary"),
    ("schrodinger-equation", "quantum-entanglement", "required", "Multi-particle quantum states evolve in tensor product spaces"),
    ("quantum-entanglement", "quantum-fourier-transform", "required", "QFT entangles qubits via controlled phase gates"),
    ("quantum-fourier-transform", "shors-algorithm", "required", "Shor's algorithm uses inverse QFT for phase estimation"),
    ("finite-fields", "shors-algorithm", "required", "Factoring reduces to modular order finding"),
    ("lagrangian-mechanics", "path-integrals", "required", "Path integrals weight trajectories by classical action S[q]"),
    ("schrodinger-equation", "path-integrals", "required", "Path integrals reformulate quantum transition amplitudes"),
    ("quantum-entanglement", "stabilizer-codes", "required", "Stabilizer codes encode logical qubits in entangled subspaces"),
    ("stabilizer-codes", "surface-codes", "required", "Surface codes arrange weight-4 stabilizers on a 2D grid"),

    # --- Deep Frontier Research ---
    ("scaled-dot-product-attention", "flash-attention", "required", "FlashAttention accelerates exact scaled dot-product attention"),
    ("gpu-shared-memory-tiling", "flash-attention", "required", "Online softmax tiling runs fused inside GPU SRAM"),
    ("flash-attention", "flash-attention-3", "required", "FA-3 adds Hopper warp specialization and FP8 Hadamard tiling"),
    ("kv-caching", "paged-attention", "required", "PagedAttention virtualizes KV-cache memory into blocks"),
    ("kv-caching", "speculative-decoding", "required", "Speculative decoding verifies drafted tokens in parallel"),
    ("roofline-model", "speculative-decoding", "required", "Roofline analysis explains why parallel verification is nearly free"),
    ("kv-caching", "rlhf", "required", "RLHF rolls out autoregressive Transformer completions"),
    ("ppo", "rlhf", "required", "RLHF optimizes policies with KL-regularized PPO"),
    ("kl-divergence", "rlhf", "required", "KL penalty prevents reward hacking away from the base model"),
    ("rlhf", "dpo", "required", "DPO reparameterizes the KL-constrained RLHF objective"),
    ("lagrange-multipliers", "dpo", "required", "Lagrange duality yields the closed-form optimal RLHF policy"),
    ("rlhf", "grpo", "required", "GRPO replaces PPO's critic with group-normalized advantages"),
    ("grpo", "process-reward-models", "required", "Verifiable RL and step-level PRMs scale test-time reasoning"),
    ("dags-graph-algorithms", "process-reward-models", "recommended", "Beam and tree search explore reasoning step graphs"),
    ("lagrange-multipliers", "chinchilla-scaling-laws", "required", "Compute-optimal N, D allocation solves a constrained minimization"),
    ("ring-all-reduce", "chinchilla-scaling-laws", "recommended", "Large-scale pretraining runs across distributed GPU clusters"),
    ("chinchilla-scaling-laws", "mixture-of-experts", "required", "MoE shifts scaling frontiers by decoupling capacity from FLOPs"),
    ("ring-all-reduce", "mixture-of-experts", "recommended", "Expert parallelism routes tokens via All-to-All collectives"),
    ("orthogonal-projection", "superposition-hypothesis", "required", "Superposition exploits almost-orthogonal high-D geometry"),
    ("residual-connections", "superposition-hypothesis", "required", "Superposition occurs in the Transformer residual stream"),
    ("multi-head-attention", "induction-heads", "required", "Induction circuits compose two attention heads across layers"),
    ("residual-connections", "induction-heads", "required", "Heads communicate by reading and writing the residual stream"),
    ("superposition-hypothesis", "sparse-autoencoders", "required", "SAEs untangle superposed features into monosemantic directions"),
    ("regularization", "sparse-autoencoders", "required", "L1 / TopK sparsity recovers sparse dictionary codes"),
    ("sparse-autoencoders", "transcoders-attribution-graphs", "required", "Transcoders extend SAEs to trace cross-layer MLP circuits"),
    ("induction-heads", "transcoders-attribution-graphs", "recommended", "Attribution graphs generalize hand-discovered circuits"),
    ("ddpm", "flow-matching", "required", "Flow matching straightens diffusion trajectories"),
    ("odes", "flow-matching", "required", "Flow matching samples by integrating a learned velocity ODE"),
    ("flow-matching", "diffusion-transformers", "required", "Modern DiTs train with flow matching over latent patches"),
    ("vae", "diffusion-transformers", "required", "DiT operates on compressed VAE latent patches"),
    ("rope", "diffusion-transformers", "recommended", "DiT uses 2D/3D RoPE for spatial and temporal patch positions"),
    ("odes", "mamba-ssm", "required", "Mamba discretizes continuous-time linear state space ODEs"),
    ("gpu-shared-memory-tiling", "mamba-ssm", "required", "Mamba's selective scan runs fused in on-chip SRAM"),
    ("mamba-ssm", "test-time-training", "required", "TTT generalizes SSM hidden states into fast-weight neural nets"),
    ("gradient-descent", "test-time-training", "required", "TTT updates hidden-state weights via inner gradient descent"),
    ("surface-codes", "qldpc-codes", "required", "qLDPC escapes the surface code's O(1/d^2) rate limit"),
    ("surface-codes", "magic-state-distillation", "required", "Distillation supplies non-Clifford T gates to QEC codes"),
    ("shors-algorithm", "magic-state-distillation", "recommended", "Fault-tolerant Shor circuits are dominated by T-gate distillation"),
    ("finite-fields", "zk-snarks", "required", "ZK proofs arithmetize computations into polynomials over GF(p)"),
    ("dags-graph-algorithms", "zk-snarks", "recommended", "Arithmetic circuits and Merkle trees structure ZK proofs"),
    ("propositional-logic-proofs", "lean4-autoformalization", "required", "Dependent type theory formalizes mathematical logic"),
    ("process-reward-models", "lean4-autoformalization", "recommended", "Reasoning search pairs with Lean 4 for automated theorem proving"),
] + OPTIMIZATION_PAPER_EDGES + ARXIV_FRONTIER_EDGES


def seed_initial_graph(db: Session) -> None:
    """Idempotently seed the starter knowledge DAG if the database is empty."""
    existing_count = db.query(ConceptNode).count()
    if existing_count > 0:
        return

    for item in SEED_NODES:
        db.add(ConceptNode(**item))
    db.flush()

    valid_ids = {item["id"] for item in SEED_NODES}
    for src, tgt, strength, rationale in SEED_EDGES:
        if src in valid_ids and tgt in valid_ids and src != tgt:
            db.add(
                ConceptEdge(
                    source_id=src,
                    target_id=tgt,
                    strength=strength,
                    rationale=rationale,
                )
            )
    db.commit()
