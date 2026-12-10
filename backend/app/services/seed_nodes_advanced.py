"""
Atomic single-concept nodes: Machine Learning, Deep Learning, Physics,
Quantum Computing, and Deep Frontier Research.
Strict rule: ONE concept per node.
"""

ADVANCED_NODES: list[dict] = [
    # ===================== MACHINE LEARNING & DEEP LEARNING =====================
    {
        "id": "linear-regression",
        "title": "Linear Regression",
        "domain": "Machine Learning",
        "subdomain": "Statistical ML",
        "summary": "Ordinary least squares, normal equations, and equivalence to Gaussian Maximum Likelihood Estimation.",
        "difficulty": 2,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["linear regression", "ols", "mle", "least squares"],
        "resources": [
            {"title": "Wikipedia: Linear Regression", "url": "https://en.wikipedia.org/wiki/Linear_regression", "kind": "wiki"},
            {"title": "An Introduction to Statistical Learning", "url": "https://www.statlearning.com/", "kind": "textbook"},
        ],
        "learning_material": """### Building on Orthogonal Projection and Gaussian Distributions
Predicting $\\hat{y} = Xw$ by minimizing $\\|Xw - y\\|_2^2$ projects $y$ orthogonally onto $\\text{col}(X)$, yielding $\\hat{w} = (X^T X)^{-1} X^T y$.

### Probabilistic Interpretation
Assuming Gaussian noise $y = Xw + \\epsilon$ with $\\epsilon \\sim \\mathcal{N}(0, \\sigma^2 I)$, maximizing the log-likelihood $\\log p(y|X, w)$ is algebraically identical to minimizing squared error.""",
        "diagnostic_question": "Why is minimizing Mean Squared Error equivalent to Maximum Likelihood Estimation under Gaussian noise?",
    },
    {
        "id": "logistic-regression",
        "title": "Logistic Regression",
        "domain": "Machine Learning",
        "subdomain": "Statistical ML",
        "summary": "Sigmoid/softmax link functions, linear decision boundaries, and binary/multiclass cross-entropy minimization.",
        "difficulty": 2,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["logistic regression", "sigmoid", "softmax", "classification"],
        "resources": [
            {"title": "Wikipedia: Logistic Regression", "url": "https://en.wikipedia.org/wiki/Logistic_regression", "kind": "wiki"},
            {"title": "ISLR Ch. 4: Classification", "url": "https://www.statlearning.com/", "kind": "textbook"},
        ],
        "learning_material": """### Building on Linear Regression and Shannon Entropy
Mapping a linear score $z = w^T x$ through the sigmoid $\\sigma(z) = \\frac{1}{1 + e^{-z}}$ outputs a valid Bernoulli probability. Minimizing negative log-likelihood equals binary cross-entropy, which is strictly convex in $w$.""",
        "diagnostic_question": "What is the gradient of binary cross-entropy loss with respect to the pre-sigmoid logit z?",
    },
    {
        "id": "regularization",
        "title": "Regularization (L1 / L2 and MAP)",
        "domain": "Machine Learning",
        "subdomain": "Statistical ML",
        "summary": "Bias-variance tradeoff, Ridge (L2) and Lasso (L1) penalties, and Bayesian MAP equivalence.",
        "difficulty": 2,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["regularization", "ridge", "lasso", "map", "overfitting"],
        "resources": [
            {"title": "Wikipedia: Regularization (Mathematics)", "url": "https://en.wikipedia.org/wiki/Regularization_(mathematics)", "kind": "wiki"},
            {"title": "Elements of Statistical Learning Ch. 3", "url": "https://hastie.su.domains/ElemStatLearn/", "kind": "textbook"},
        ],
        "learning_material": """### Building on Linear Regression and Bayes' Theorem
Adding a prior $p(w)$ turns MLE into Maximum A Posteriori (MAP) estimation: $\\max_w \\log p(D|w) + \\log p(w)$.
- Zero-mean **Gaussian prior** $\\implies$ L2 penalty $\\lambda \\|w\\|_2^2$ (shrinks weights smoothly).
- **Laplace prior** $\\implies$ L1 penalty $\\lambda \\|w\\|_1$ (induces exact sparsity).""",
        "diagnostic_question": "Why does L1 regularization produce exact zero weights while L2 shrinks weights toward zero without zeroing them?",
    },
    {
        "id": "backpropagation",
        "title": "Backpropagation",
        "domain": "Machine Learning",
        "subdomain": "Deep Learning",
        "summary": "Training multilayer perceptrons via reverse-mode autodiff, activation functions, and variance-preserving initialization.",
        "difficulty": 3,
        "estimated_hours": 4.0,
        "is_frontier": False,
        "keywords": ["backpropagation", "mlp", "relu", "gelu", "neural networks"],
        "resources": [
            {"title": "Wikipedia: Backpropagation", "url": "https://en.wikipedia.org/wiki/Backpropagation", "kind": "wiki"},
            {"title": "Deep Learning Book Ch. 6 (Goodfellow)", "url": "https://www.deeplearningbook.org/", "kind": "textbook"},
            {"title": "Learning Representations by Back-Propagating Errors (Rumelhart et al., 1986)", "url": "https://www.nature.com/articles/323533a0", "kind": "paper"},
        ],
        "learning_material": """### Building on Automatic Differentiation and Adam
A multilayer perceptron composes affine layers and nonlinearities $h_{l+1} = \\phi(W_l h_l + b_l)$. Backpropagation propagates error signals $\\delta_l = (W_l^T \\delta_{l+1}) \\odot \\phi'(z_l)$ backward from the loss.

### Initialization
Without variance-preserving initialization (He/Xavier), signal variance grows or vanishes exponentially with depth.""",
        "diagnostic_question": "Why does initializing all weights of a neural network to zero prevent it from learning?",
    },
    {
        "id": "residual-connections",
        "title": "Residual Connections",
        "domain": "Machine Learning",
        "subdomain": "Deep Learning",
        "summary": "Skip connections x_{l+1} = x_l + F_l(x_l), unimpeded gradient highways, and the residual stream view.",
        "difficulty": 3,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "keywords": ["residual", "resnet", "skip connection", "residual stream"],
        "resources": [
            {"title": "Wikipedia: Residual Neural Network", "url": "https://en.wikipedia.org/wiki/Residual_neural_network", "kind": "wiki"},
            {"title": "Deep Residual Learning for Image Recognition (He et al., 2015)", "url": "https://arxiv.org/abs/1512.03385", "kind": "paper"},
        ],
        "learning_material": """### Building on Backpropagation
Writing $x_{l+1} = x_l + F_l(x_l)$ yields Jacobian $\\frac{\\partial x_{l+1}}{\\partial x_l} = I + \\frac{\\partial F_l}{\\partial x_l}$.

### Gradient Highway
The identity term $I$ ensures gradients flow directly from the final loss to early layers without vanishing, and makes every Transformer layer an additive read/write operation on a shared **residual stream**.""",
        "diagnostic_question": "How does the identity term in d(x + F(x))/dx = I + dF/dx solve the vanishing gradient problem?",
    },
    {
        "id": "layer-normalization",
        "title": "Layer Normalization and RMSNorm",
        "domain": "Machine Learning",
        "subdomain": "Deep Learning",
        "summary": "Per-token activation normalization, Pre-Norm vs. Post-Norm stability, and mean-free RMSNorm.",
        "difficulty": 3,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "keywords": ["layernorm", "rmsnorm", "normalization", "pre-norm"],
        "resources": [
            {"title": "Wikipedia: Layer Normalization", "url": "https://en.wikipedia.org/wiki/Batch_normalization#Layer_normalization", "kind": "wiki"},
            {"title": "Root Mean Square Layer Normalization (Zhang & Sennrich, 2019)", "url": "https://arxiv.org/abs/1910.07467", "kind": "paper"},
        ],
        "learning_material": """### Building on Residual Connections and Variance
Unlike BatchNorm, **LayerNorm** normalizes across the hidden dimension of each token independently, making it invariant to batch size and sequence length. **RMSNorm** drops mean-centering ($\\frac{x}{\\text{RMS}(x)} \\odot \\gamma$), matching LayerNorm quality with less memory bandwidth.""",
        "diagnostic_question": "Why is LayerNorm/RMSNorm preferred over BatchNorm in autoregressive sequence models?",
    },
    {
        "id": "bpe-tokenization",
        "title": "Byte-Pair Encoding (BPE) and Embeddings",
        "domain": "Machine Learning",
        "subdomain": "NLP",
        "summary": "Subword vocabulary construction via iterative byte-pair merges, embedding tables, and autoregressive NLL.",
        "difficulty": 3,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["bpe", "tokenization", "embeddings", "perplexity"],
        "resources": [
            {"title": "Wikipedia: Byte-Pair Encoding", "url": "https://en.wikipedia.org/wiki/Byte_pair_encoding", "kind": "wiki"},
            {"title": "Neural Machine Translation of Rare Words with Subword Units (Sennrich et al.)", "url": "https://arxiv.org/abs/1508.07909", "kind": "paper"},
        ],
        "learning_material": """### Building on Backpropagation and Shannon Entropy
BPE starts from raw UTF-8 bytes and greedily merges the most frequent adjacent pair until reaching vocabulary size $|V|$ (typically 32k–128k). Each token ID indexes a learned vector in $E \\in \\mathbb{R}^{|V| \\times d}$, and autoregressive LMs factor $p(x_{1:T}) = \\prod_t p(x_t | x_{<t})$.""",
        "diagnostic_question": "Why can byte-level BPE represent any arbitrary Unicode string without out-of-vocabulary <UNK> tokens?",
    },
    {
        "id": "scaled-dot-product-attention",
        "title": "Scaled Dot-Product Attention",
        "domain": "Machine Learning",
        "subdomain": "Architectures",
        "summary": "Query-Key-Value routing, 1/sqrt(d_k) variance scaling, causal masking, and O(N^2) attention scores.",
        "difficulty": 3,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["attention", "qkv", "softmax", "causal mask"],
        "resources": [
            {"title": "Wikipedia: Attention (Machine Learning)", "url": "https://en.wikipedia.org/wiki/Attention_(machine_learning)", "kind": "wiki"},
            {"title": "The Illustrated Transformer", "url": "https://jalammar.github.io/illustrated-transformer/", "kind": "interactive"},
            {"title": "Attention Is All You Need (Vaswani et al., 2017)", "url": "https://arxiv.org/abs/1706.03762", "kind": "paper"},
        ],
        "learning_material": """### Building on Dot Products, Variance, and Embeddings
$$\\text{Attention}(Q, K, V) = \\text{softmax}\\left(\\frac{QK^T}{\\sqrt{d_k}} + M\\right)V$$

### Why $\\frac{1}{\\sqrt{d_k}}$ Matters
When entries of $q, k \\in \\mathbb{R}^{d_k}$ have unit variance, $q \\cdot k$ has variance $d_k$. Dividing by $\\sqrt{d_k}$ restores unit variance so softmax does not saturate into near-zero gradients.""",
        "diagnostic_question": "What happens to softmax gradients if you omit the 1/sqrt(d_k) scaling factor for large d_k?",
    },
    {
        "id": "multi-head-attention",
        "title": "Multi-Head Attention",
        "domain": "Machine Learning",
        "subdomain": "Architectures",
        "summary": "Parallel low-rank attention subspaces, output projection W_O, and Grouped-Query Attention (GQA).",
        "difficulty": 3,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["multi-head attention", "gqa", "subspaces"],
        "resources": [
            {"title": "Wikipedia: Transformer (Multi-Head Attention)", "url": "https://en.wikipedia.org/wiki/Transformer_(deep_learning_architecture)#Multi-head_attention", "kind": "wiki"},
            {"title": "GQA: Training Generalized Multi-Query Transformer Models", "url": "https://arxiv.org/abs/2305.13245", "kind": "paper"},
        ],
        "learning_material": """### Building on Scaled Dot-Product Attention
Splitting $d_{\\text{model}}$ into $h$ independent heads of dimension $d_k = d_{\\text{model}}/h$ allows simultaneous attention to different positions and linguistic/semantic relations at the same FLOP cost as a single full-width head.""",
        "diagnostic_question": "How does Grouped-Query Attention (GQA) shrink KV-cache size compared to standard Multi-Head Attention?",
    },
    {
        "id": "rope",
        "title": "Rotary Position Embedding (RoPE)",
        "domain": "Machine Learning",
        "subdomain": "Architectures",
        "summary": "Encoding relative token distances by rotating 2D query/key pairs by position-dependent angles.",
        "difficulty": 4,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["rope", "positional encoding", "rotations", "long context"],
        "resources": [
            {"title": "Wikipedia: Rotary Position Embedding", "url": "https://en.wikipedia.org/wiki/Rotary_position_embedding", "kind": "wiki"},
            {"title": "RoFormer: Enhanced Transformer with Rotary Position Embedding (Su et al., 2021)", "url": "https://arxiv.org/abs/2104.09864", "kind": "paper"},
        ],
        "learning_material": """### Building on Complex Numbers and Multi-Head Attention
RoPE pairs adjacent dimensions of $q_m$ and $k_n$ as complex numbers and rotates them by $e^{i m \\theta_j}$ and $e^{i n \\theta_j}$.

### Relative Distance Invariance
Because $(R_m q)^T (R_n k) = q^T R_{n-m} k$, attention logits depend strictly on relative offset $(n - m)$ while preserving vector norms.""",
        "diagnostic_question": "Why does rotating Q at position m and K at position n make their dot product depend only on (m - n)?",
    },
    {
        "id": "kv-caching",
        "title": "KV Caching",
        "domain": "Machine Learning",
        "subdomain": "Architectures",
        "summary": "Caching past key/value tensors across autoregressive decoding steps to reduce per-token compute from O(N^2) to O(N).",
        "difficulty": 4,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["kv cache", "autoregressive decoding", "prefill", "decode"],
        "resources": [
            {"title": "Wikipedia: Transformer (Inference & KV Cache)", "url": "https://en.wikipedia.org/wiki/Transformer_(deep_learning_architecture)", "kind": "wiki"},
            {"title": "Transformer Inference Arithmetic (Kipply)", "url": "https://kipp.ly/transformer-inference-arithmetic/", "kind": "reference"},
        ],
        "learning_material": """### Building on Multi-Head Attention, Residual Connections, LayerNorm, and RoPE
In causal attention, keys and values for past tokens never change when a new token is appended. Caching $(K_{1:t-1}, V_{1:t-1})$ turns generation into two distinct phases:
1. **Prefill** (prompt processing): parallel, compute-bound.
2. **Decode** (token-by-token): memory-bandwidth-bound by reading the entire KV cache and model weights from HBM.""",
        "diagnostic_question": "Why is the prefill phase of LLM inference compute-bound while the decode phase is memory-bandwidth-bound?",
    },
    {
        "id": "markov-decision-processes",
        "title": "Markov Decision Processes (MDPs)",
        "domain": "Machine Learning",
        "subdomain": "Reinforcement Learning",
        "summary": "Sequential decision tuples (S, A, P, R, gamma), Markov property, policies, and discounted return.",
        "difficulty": 3,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["mdp", "markov", "reinforcement learning", "discounted return"],
        "resources": [
            {"title": "Wikipedia: Markov Decision Process", "url": "https://en.wikipedia.org/wiki/Markov_decision_process", "kind": "wiki"},
            {"title": "Reinforcement Learning: An Introduction (Sutton & Barto)", "url": "http://incompleteideas.net/book/the-book-2nd.html", "kind": "textbook"},
        ],
        "learning_material": """### Building on Expectation and Geometric Series
An MDP assumes transitions depend only on the current state and action: $P(s_{t+1} | s_t, a_t)$. With discount $\\gamma \\in [0, 1)$, bounded rewards guarantee finite return $|G_t| \\le \\frac{R_{\\max}}{1 - \\gamma}$ via the geometric series.""",
        "diagnostic_question": "How does the discount factor gamma bound infinite-horizon returns when per-step rewards are bounded?",
    },
    {
        "id": "bellman-equation",
        "title": "Bellman Equation",
        "domain": "Machine Learning",
        "subdomain": "Reinforcement Learning",
        "summary": "Recursive decomposition of value functions V(s) and Q(s,a), contraction mappings, and dynamic programming.",
        "difficulty": 3,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["bellman equation", "value function", "q-function", "td learning"],
        "resources": [
            {"title": "Wikipedia: Bellman Equation", "url": "https://en.wikipedia.org/wiki/Bellman_equation", "kind": "wiki"},
            {"title": "Sutton & Barto Ch. 3", "url": "http://incompleteideas.net/book/the-book-2nd.html", "kind": "textbook"},
        ],
        "learning_material": """### Building on MDPs
The Bellman expectation equation splits total return into immediate reward plus discounted future value:
$$V^\\pi(s) = \\mathbb{E}_{a \\sim \\pi, s' \\sim P}[R(s, a) + \\gamma V^\\pi(s')]$$
Because the Bellman optimality operator is a $\\gamma$-contraction in $L_\\infty$, value iteration converges to a unique fixed point $V^*$.""",
        "diagnostic_question": "Why does the Bellman optimality operator have a unique fixed point when gamma < 1?",
    },
    {
        "id": "policy-gradient-theorem",
        "title": "Policy Gradient Theorem",
        "domain": "Machine Learning",
        "subdomain": "Reinforcement Learning",
        "summary": "The log-derivative trick (REINFORCE), unbiased state baselines, and advantage estimation.",
        "difficulty": 4,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["policy gradient", "reinforce", "advantage", "baseline"],
        "resources": [
            {"title": "Wikipedia: Policy Gradient Method", "url": "https://en.wikipedia.org/wiki/Policy_gradient_method", "kind": "wiki"},
            {"title": "OpenAI Spinning Up: Policy Gradients", "url": "https://spinningup.openai.com/en/latest/spinningup/rl_intro3.html", "kind": "textbook"},
        ],
        "learning_material": """### Building on Bellman Equations and Backpropagation
Using $\\nabla_\\theta \\pi_\\theta = \\pi_\\theta \\nabla_\\theta \\log \\pi_\\theta$, we differentiate expected return without differentiating through environment dynamics:
$$\\nabla_\\theta J(\\theta) = \\mathbb{E}_{\\tau \\sim \\pi_\\theta}\\left[\\sum_t \\nabla_\\theta \\log \\pi_\\theta(a_t | s_t) A^\\pi(s_t, a_t)\\right]$$""",
        "diagnostic_question": "Why does subtracting a state-only baseline b(s) from the return leave the expected policy gradient unchanged?",
    },
    {
        "id": "ppo",
        "title": "Proximal Policy Optimization (PPO)",
        "domain": "Machine Learning",
        "subdomain": "Reinforcement Learning",
        "summary": "Importance-sampled policy ratios, clipped surrogate objective, and trust-region stability.",
        "difficulty": 4,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["ppo", "clipped surrogate", "actor-critic", "trust region"],
        "resources": [
            {"title": "Wikipedia: Proximal Policy Optimization", "url": "https://en.wikipedia.org/wiki/Proximal_policy_optimization", "kind": "wiki"},
            {"title": "Proximal Policy Optimization Algorithms (Schulman et al., 2017)", "url": "https://arxiv.org/abs/1707.06347", "kind": "paper"},
        ],
        "learning_material": """### Building on Policy Gradient Theorem
PPO reuses rollout data for multiple epochs safely by clipping the probability ratio $r_t(\\theta) = \\frac{\\pi_\\theta(a_t|s_t)}{\\pi_{\\text{old}}(a_t|s_t)}$:
$$L^{\\text{CLIP}}(\\theta) = \\mathbb{E}\\left[\\min\\left(r_t \\hat{A}_t,\\; \\text{clip}(r_t, 1-\\epsilon, 1+\\epsilon)\\hat{A}_t\\right)\\right]$$""",
        "diagnostic_question": "Why does PPO take the minimum of the unclipped and clipped surrogate objectives?",
    },
    {
        "id": "elbo",
        "title": "Evidence Lower Bound (ELBO)",
        "domain": "Machine Learning",
        "subdomain": "Variational Inference",
        "summary": "Bounding intractable log-evidence via Jensen's inequality into reconstruction likelihood minus KL divergence.",
        "difficulty": 4,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["elbo", "variational inference", "evidence lower bound"],
        "resources": [
            {"title": "Wikipedia: Evidence Lower Bound", "url": "https://en.wikipedia.org/wiki/Evidence_lower_bound", "kind": "wiki"},
            {"title": "Variational Inference: A Review for Statisticians (Blei et al., 2017)", "url": "https://arxiv.org/abs/1601.00670", "kind": "paper"},
        ],
        "learning_material": """### Building on Bayes' Theorem, Convexity, and KL Divergence
For any variational distribution $q(z)$:
$$\\log p(x) = \\underbrace{\\mathbb{E}_{q(z)}[\\log p(x|z)] - D_{\\text{KL}}(q(z) \\| p(z))}_{\\text{ELBO}(q)} + D_{\\text{KL}}(q(z) \\| p(z|x))$$
Since $D_{\\text{KL}} \\ge 0$, maximizing the ELBO simultaneously tightens the lower bound and pulls $q(z)$ toward the true posterior $p(z|x)$.""",
        "diagnostic_question": "When is the ELBO bound exactly tight (ELBO = log p(x))?",
    },
    {
        "id": "vae",
        "title": "Variational Autoencoders (VAEs)",
        "domain": "Machine Learning",
        "subdomain": "Generative Models",
        "summary": "Amortized encoder/decoder networks, the reparameterization trick, and continuous latent compression.",
        "difficulty": 4,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["vae", "reparameterization trick", "latent space"],
        "resources": [
            {"title": "Wikipedia: Variational Autoencoder", "url": "https://en.wikipedia.org/wiki/Variational_autoencoder", "kind": "wiki"},
            {"title": "Auto-Encoding Variational Bayes (Kingma & Welling, 2013)", "url": "https://arxiv.org/abs/1312.6114", "kind": "paper"},
        ],
        "learning_material": """### Building on ELBO, Gaussian Distributions, and Backpropagation
A VAE parameterizes $q_\\phi(z|x) = \\mathcal{N}(\\mu_\\phi(x), \\sigma_\\phi^2(x)I)$ with an encoder network and samples $z = \\mu_\\phi(x) + \\sigma_\\phi(x) \\odot \\epsilon$ ($\\epsilon \\sim \\mathcal{N}(0, I)$) so gradients backpropagate cleanly through $\\mu_\\phi, \\sigma_\\phi$.""",
        "diagnostic_question": "Why can't we backpropagate directly through z ~ N(mu, sigma^2) without the reparameterization trick?",
    },
    {
        "id": "message-passing-gnns",
        "title": "Graph Neural Networks (Message Passing)",
        "domain": "Machine Learning",
        "subdomain": "Geometric Deep Learning",
        "summary": "Permutation-equivariant neighborhood aggregation over graph-structured data.",
        "difficulty": 4,
        "estimated_hours": 4.0,
        "is_frontier": False,
        "keywords": ["gnn", "message passing", "permutation equivariance"],
        "resources": [
            {"title": "Wikipedia: Graph Neural Network", "url": "https://en.wikipedia.org/wiki/Graph_neural_network", "kind": "wiki"},
            {"title": "Neural Message Passing for Quantum Chemistry (Gilmer et al.)", "url": "https://arxiv.org/abs/1704.01212", "kind": "paper"},
        ],
        "learning_material": """### Building on DAGs and Backpropagation
Each GNN layer updates node $v$'s representation by applying a permutation-invariant aggregator (sum, mean, attention) over its graph neighbors $\\mathcal{N}(v)$. Self-attention is the special case of a GNN on a complete graph.""",
        "diagnostic_question": "Why must the neighbor aggregation operator in a GNN be permutation-invariant?",
    },
    {
        "id": "score-matching",
        "title": "Score Matching",
        "domain": "Machine Learning",
        "subdomain": "Generative Models",
        "summary": "Estimating the Stein score grad_x log p(x) without computing the normalizing partition function Z.",
        "difficulty": 4,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["score matching", "stein score", "denoising score matching"],
        "resources": [
            {"title": "Wikipedia: Score Matching", "url": "https://en.wikipedia.org/wiki/Score_(statistics)", "kind": "wiki"},
            {"title": "Generative Modeling by Estimating Gradients of the Data Distribution (Song & Ermon, 2019)", "url": "https://arxiv.org/abs/1907.05600", "kind": "paper"},
        ],
        "learning_material": """### Building on Gradients and SDEs
For $p(x) = \\tilde{p}(x)/Z$, taking $\\nabla_x \\log p(x) = \\nabla_x \\log \\tilde{p}(x)$ eliminates the intractable constant $Z$. Denoising score matching trains $s_\\theta(\\tilde{x}) \\approx \\nabla_{\\tilde{x}} \\log q(\\tilde{x} | x)$ on Gaussian-perturbed data.""",
        "diagnostic_question": "Why does taking the gradient with respect to x of log p(x) eliminate the normalizing partition function Z?",
    },
    {
        "id": "ddpm",
        "title": "Denoising Diffusion Models (DDPM)",
        "domain": "Machine Learning",
        "subdomain": "Generative Models",
        "summary": "Iterative Gaussian noising schedules, noise-prediction objective, and classifier-free guidance.",
        "difficulty": 4,
        "estimated_hours": 4.5,
        "is_frontier": False,
        "keywords": ["ddpm", "diffusion", "classifier-free guidance"],
        "resources": [
            {"title": "Wikipedia: Diffusion Model", "url": "https://en.wikipedia.org/wiki/Diffusion_model", "kind": "wiki"},
            {"title": "Denoising Diffusion Probabilistic Models (Ho et al., 2020)", "url": "https://arxiv.org/abs/2006.11239", "kind": "paper"},
        ],
        "learning_material": """### Building on VAEs and Score Matching
DDPM corrupts $x_0$ via $x_t = \\sqrt{\\bar{\\alpha}_t}x_0 + \\sqrt{1-\\bar{\\alpha}_t}\\epsilon$ and trains $\\epsilon_\\theta(x_t, t)$ with MSE loss $\\|\\epsilon - \\epsilon_\\theta(x_t, t)\\|^2$, which is proportional to denoising score matching across noise scales.""",
        "diagnostic_question": "How is predicting epsilon in DDPM algebraically related to predicting the score grad_x log p_t(x)?",
    },

    # ===================== PHYSICS & QUANTUM COMPUTING =====================
    {
        "id": "lagrangian-mechanics",
        "title": "Lagrangian Mechanics",
        "domain": "Physics",
        "subdomain": "Theoretical Physics",
        "summary": "Principle of stationary action, Euler-Lagrange equations, and Noether's symmetry-conservation theorem.",
        "difficulty": 3,
        "estimated_hours": 5.0,
        "is_frontier": False,
        "keywords": ["lagrangian", "action", "noether", "euler-lagrange"],
        "resources": [
            {"title": "Wikipedia: Lagrangian Mechanics", "url": "https://en.wikipedia.org/wiki/Lagrangian_mechanics", "kind": "wiki"},
            {"title": "The Theoretical Minimum (Susskind)", "url": "https://theoreticalminimum.com/", "kind": "lecture"},
        ],
        "learning_material": """### Building on Jacobians and ODEs
Setting the first variation of action $S[q] = \\int (T - V)\\,dt$ to zero yields the Euler-Lagrange equations $\\frac{d}{dt}\\frac{\\partial L}{\\partial \\dot{q}} - \\frac{\\partial L}{\\partial q} = 0$. By Noether's theorem, every continuous symmetry yields a conserved quantity.""",
        "diagnostic_question": "What conserved quantities correspond to time-translation and spatial-translation symmetry under Noether's theorem?",
    },
    {
        "id": "schrodinger-equation",
        "title": "Schrödinger Equation",
        "domain": "Physics",
        "subdomain": "Quantum Mechanics",
        "summary": "Unitary time evolution i*hbar d|psi>/dt = H|psi>, stationary states, and the Born measurement rule.",
        "difficulty": 3,
        "estimated_hours": 5.0,
        "is_frontier": False,
        "keywords": ["schrodinger", "wavefunction", "born rule", "quantum mechanics"],
        "resources": [
            {"title": "Wikipedia: Schrödinger Equation", "url": "https://en.wikipedia.org/wiki/Schr%C3%B6dinger_equation", "kind": "wiki"},
            {"title": "MIT 8.04 Quantum Physics I", "url": "https://ocw.mit.edu/courses/8-04-quantum-physics-i-spring-2016/", "kind": "lecture"},
        ],
        "learning_material": """### Building on Unitary Operators and Lagrangian Mechanics
State vectors $|\\psi(t)\\rangle$ in Hilbert space evolve under $i\\hbar \\frac{d}{dt}|\\psi\\rangle = H|\\psi\\rangle$, with solution $|\\psi(t)\\rangle = e^{-iHt/\\hbar}|\\psi(0)\\rangle$. Measurement probabilities follow the Born rule $p_k = |\\langle \\phi_k | \\psi \\rangle|^2$.""",
        "diagnostic_question": "Why does Hermiticity of the Hamiltonian H guarantee that time evolution e^(-iHt/hbar) is unitary?",
    },
    {
        "id": "quantum-entanglement",
        "title": "Quantum Entanglement",
        "domain": "Physics",
        "subdomain": "Quantum Mechanics",
        "summary": "Non-separable multi-qubit states, Bell pairs, reduced density matrices, and CHSH inequality violations.",
        "difficulty": 4,
        "estimated_hours": 4.0,
        "is_frontier": False,
        "keywords": ["entanglement", "bell states", "chsh", "density matrix"],
        "resources": [
            {"title": "Wikipedia: Quantum Entanglement", "url": "https://en.wikipedia.org/wiki/Quantum_entanglement", "kind": "wiki"},
            {"title": "Nielsen & Chuang Ch. 2.4", "url": "https://michaelnielsen.org/qcqi/", "kind": "textbook"},
        ],
        "learning_material": """### Building on the Schrödinger Equation and Complex Hilbert Spaces
A composite state $|\\psi\\rangle \\in \\mathcal{H}_A \\otimes \\mathcal{H}_B$ is entangled if it cannot be written as $|a\\rangle \\otimes |b\\rangle$ (e.g., Bell state $\\frac{|00\\rangle + |11\\rangle}{\\sqrt{2}}$). Tracing out one qubit leaves the other in a maximally mixed state $\\rho_A = \\frac{1}{2}I$.""",
        "diagnostic_question": "Why can't entanglement be used to transmit classical information faster than light?",
    },
    {
        "id": "quantum-fourier-transform",
        "title": "Quantum Fourier Transform (QFT)",
        "domain": "Physics",
        "subdomain": "Quantum Computing",
        "summary": "Unitary discrete Fourier transform on n qubits in O(n^2) gates and Quantum Phase Estimation.",
        "difficulty": 4,
        "estimated_hours": 4.0,
        "is_frontier": False,
        "keywords": ["qft", "phase estimation", "quantum circuits"],
        "resources": [
            {"title": "Wikipedia: Quantum Fourier Transform", "url": "https://en.wikipedia.org/wiki/Quantum_Fourier_transform", "kind": "wiki"},
            {"title": "Nielsen & Chuang Ch. 5", "url": "https://michaelnielsen.org/qcqi/", "kind": "textbook"},
        ],
        "learning_material": """### Building on Quantum Entanglement and Unitary Operators
The QFT maps computational basis state $|x\\rangle$ to $\\frac{1}{\\sqrt{2^n}}\\sum_k e^{2\\pi i x k / 2^n}|k\\rangle$ using only $O(n^2)$ Hadamard and controlled-phase gates—exponentially fewer gates than the classical FFT on $2^n$ amplitudes.""",
        "diagnostic_question": "Why doesn't the O(n^2) QFT circuit let you read out all 2^n classical Fourier coefficients in polynomial time?",
    },
    {
        "id": "shors-algorithm",
        "title": "Shor's Algorithm",
        "domain": "Physics",
        "subdomain": "Quantum Computing",
        "summary": "Polynomial-time integer factorization via quantum order-finding and modular exponentiation.",
        "difficulty": 4,
        "estimated_hours": 4.5,
        "is_frontier": False,
        "keywords": ["shor", "factoring", "order finding", "rsa"],
        "resources": [
            {"title": "Wikipedia: Shor's Algorithm", "url": "https://en.wikipedia.org/wiki/Shor%27s_algorithm", "kind": "wiki"},
            {"title": "Polynomial-Time Algorithms for Prime Factorization (Shor, 1994)", "url": "https://arxiv.org/abs/quant-ph/9508027", "kind": "paper"},
        ],
        "learning_material": """### Building on QFT and Finite Fields
Factoring $N$ reduces classically to finding the multiplicative order $r$ of $a^x \\bmod N$. Shor's algorithm applies Quantum Phase Estimation (inverse QFT) to modular multiplication to extract $r$ in $O((\\log N)^3)$ gates.""",
        "diagnostic_question": "Which step of Shor's algorithm is quantum and which steps are purely classical?",
    },
    {
        "id": "path-integrals",
        "title": "Feynman Path Integrals",
        "domain": "Physics",
        "subdomain": "Quantum Field Theory",
        "summary": "Sum-over-histories quantization weighted by exp(iS/hbar), propagators, and perturbative QFT.",
        "difficulty": 5,
        "estimated_hours": 8.0,
        "is_frontier": True,
        "keywords": ["path integral", "qft", "feynman", "renormalization"],
        "resources": [
            {"title": "Wikipedia: Path Integral Formulation", "url": "https://en.wikipedia.org/wiki/Path_integral_formulation", "kind": "wiki"},
            {"title": "David Tong: Quantum Field Theory", "url": "https://www.damtp.cam.ac.uk/user/tong/qft.html", "kind": "lecture"},
        ],
        "learning_material": """### Building on Lagrangian Mechanics and the Schrödinger Equation
Transition amplitudes integrate $e^{iS[q]/\\hbar}$ over all paths between endpoints. As $\\hbar \\to 0$, rapid phase oscillations cancel everywhere except near stationary action ($\\delta S = 0$), recovering classical mechanics.""",
        "diagnostic_question": "How does stationary-phase cancellation recover the Euler-Lagrange equations as hbar -> 0?",
    },
    {
        "id": "stabilizer-codes",
        "title": "Stabilizer Formalism",
        "domain": "Physics",
        "subdomain": "Quantum Error Correction",
        "summary": "Abelian subgroups of the n-qubit Pauli group defining protected logical codespaces and parity syndromes.",
        "difficulty": 5,
        "estimated_hours": 4.5,
        "is_frontier": False,
        "keywords": ["stabilizer", "pauli group", "syndrome", "qec"],
        "resources": [
            {"title": "Wikipedia: Stabilizer Code", "url": "https://en.wikipedia.org/wiki/Stabilizer_code", "kind": "wiki"},
            {"title": "Stabilizer Codes and Quantum Error Correction (Gottesman, 1997)", "url": "https://arxiv.org/abs/quant-ph/9705052", "kind": "paper"},
        ],
        "learning_material": """### Building on Quantum Entanglement
A stabilizer code defines the logical subspace as the simultaneous $+1$ eigenspace of commuting Pauli operators $S_i$. Measuring $S_i$ projects continuous errors into discrete Pauli faults and reveals a classical syndrome without collapsing the logical state.""",
        "diagnostic_question": "Why must all stabilizer generators S_i commute with one another?",
    },
    {
        "id": "surface-codes",
        "title": "Surface Codes",
        "domain": "Physics",
        "subdomain": "Quantum Error Correction",
        "summary": "2D nearest-neighbor topological stabilizer grids, MWPM decoding, and the ~1% error threshold.",
        "difficulty": 5,
        "estimated_hours": 5.0,
        "is_frontier": True,
        "keywords": ["surface code", "topological qec", "mwpm", "threshold"],
        "resources": [
            {"title": "Wikipedia: Toric Code / Surface Code", "url": "https://en.wikipedia.org/wiki/Toric_code", "kind": "wiki"},
            {"title": "Surface Codes: Towards Practical Large-Scale QC (Fowler et al., 2012)", "url": "https://arxiv.org/abs/1208.0928", "kind": "paper"},
        ],
        "learning_material": """### Building on Stabilizer Formalism
Surface codes tile a 2D planar lattice with weight-4 $X$-star and $Z$-plaquette stabilizers requiring only nearest-neighbor hardware couplers. Errors appear as syndrome pairs matched by Minimum-Weight Perfect Matching (MWPM).""",
        "diagnostic_question": "Why are surface codes the leading architecture for superconducting qubit processors despite their O(1/d^2) encoding rate?",
    },

    # ===================== DEEP FRONTIER RESEARCH =====================
    {
        "id": "flash-attention",
        "title": "FlashAttention",
        "domain": "Frontier Research",
        "subdomain": "AI Systems",
        "summary": "IO-aware SRAM tiling with online safe-softmax rescaling to compute exact attention in O(N) HBM memory.",
        "difficulty": 5,
        "estimated_hours": 4.0,
        "is_frontier": True,
        "keywords": ["flashattention", "online softmax", "io-aware"],
        "resources": [
            {"title": "Wikipedia: FlashAttention", "url": "https://en.wikipedia.org/wiki/Transformer_(deep_learning_architecture)#FlashAttention", "kind": "wiki"},
            {"title": "FlashAttention (Dao et al., 2022)", "url": "https://arxiv.org/abs/2205.14135", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Standard [[scaled-dot-product-attention|Scaled Dot-Product Attention]] materializes the full $N \\times N$ score matrix $S = QK^T / \\sqrt{d_k}$ and probability matrix $P = \\text{softmax}(S)$ in slow off-chip HBM. According to the [[roofline-model|Roofline Model]], reading and writing $O(N^2)$ bytes makes attention completely memory-bandwidth-bound and caps context length due to HBM capacity.

### Formal Definition & Core Mechanics
Using [[gpu-shared-memory-tiling|GPU Shared-Memory Tiling]], FlashAttention partitions $Q, K, V$ into blocks that fit inside fast on-chip SRAM and computes exact softmax in a single pass via **online safe-softmax rescaling**. For each query block $Q_i$, we maintain running row statistics $(m_i, \\ell_i)$ and output accumulator $O_i$. When streaming key/value block $(K_j, V_j)$ with local block max $\\tilde{m}_{ij}$ and local sum $\\tilde{\\ell}_{ij}$:
$$m_i^{\\text{new}} = \\max(m_i, \\tilde{m}_{ij}), \\quad \\ell_i^{\\text{new}} = e^{m_i - m_i^{\\text{new}}}\\ell_i + e^{\\tilde{m}_{ij} - m_i^{\\text{new}}}\\tilde{\\ell}_{ij}$$
$$O_i^{\\text{new}} = \\frac{\\ell_i e^{m_i - m_i^{\\text{new}}} O_i + e^{\\tilde{m}_{ij} - m_i^{\\text{new}}} \\tilde{P}_{ij} V_j}{\\ell_i^{\\text{new}}}$$
Because the denominator cancels out incrementally, the final $O_i$ is **bit-for-bit mathematically identical** to standard attention while requiring only $O(N)$ HBM memory.

### Concrete Example & Intuition
Consider $N = 16384, d = 128$ in FP16. Standard attention writes $16384^2 \\times 2 \\text{ bytes} = 512\\text{ MB}$ per head to HBM just for $S$ and $P$. FlashAttention keeps $128 \\times 128$ tiles in ~100 KB of SRAM and writes only the final $16384 \\times 128$ output ($4\\text{ MB}$)—a $100\\times$ reduction in HBM traffic. In the backward pass, storing only $(O, m, \\ell)$ and recomputing $P$ in SRAM is *faster* than reloading $P$ from HBM.

### Pitfalls, Assumptions & Edge Cases
- **Causal masking**: Blocks strictly above the diagonal can be skipped entirely, cutting FLOPs by ~50%.
- **SRAM capacity**: Very large head dimensions ($d > 256$) shrink tile sizes and reduce SRAM reuse, lowering Tensor Core utilization—which motivates [[flash-attention-3|FlashAttention-3]].""",
        "diagnostic_question": "Why is recomputing attention weights in SRAM during the backward pass faster than saving and reading them from HBM?",
    },
    {
        "id": "flash-attention-3",
        "title": "FlashAttention-3",
        "domain": "Frontier Research",
        "subdomain": "AI Systems",
        "summary": "Hopper WGMMA asynchronous execution, producer-consumer warp specialization, and Hadamard FP8 incoherent processing.",
        "difficulty": 5,
        "estimated_hours": 5.0,
        "is_frontier": True,
        "keywords": ["flashattention-3", "fp8", "wgmma", "tma", "warp specialization"],
        "resources": [
            {"title": "FlashAttention-3 (Shah et al., 2024)", "url": "https://arxiv.org/abs/2407.08608", "kind": "paper"},
            {"title": "NVIDIA Hopper Architecture In-Depth", "url": "https://developer.nvidia.com/blog/nvidia-hopper-architecture-in-depth/", "kind": "reference"},
        ],
        "learning_material": """### Motivation & Problem Statement
Although [[flash-attention|FlashAttention]] and FlashAttention-2 eliminated the $O(N^2)$ HBM bottleneck, they achieved only ~35% of peak FP16 FLOPs on NVIDIA Hopper (H100) GPUs. Two hardware mismatches caused stalls: synchronous thread-block loops serialized matrix multiplies (`GEMM`) with exponential softmax (`SFU`), and naive FP8 quantization suffered severe accuracy loss from activation outliers.

### Formal Definition & Core Mechanics
FlashAttention-3 introduces three co-designed hardware and mathematical techniques:
1. **Producer-Consumer Warp Specialization**: Splits warps inside each thread block into dedicated *producers* (issuing asynchronous TMA bulk copies from HBM to circular SRAM buffers) and *consumers* (running asynchronous `WGMMA` Tensor Core ops).
2. **Inter-Warp Ping-Pong Scheduling**: Overlaps the slow exponential softmax of tile $j$ on consumer warp group 1 with the high-throughput `WGMMA` of tile $j+1$ on consumer warp group 2.
3. **Incoherent FP8 Processing**: Before quantizing $Q, K$ to FP8 (`E4M3`), both are multiplied by a random block-diagonal orthogonal Hadamard matrix $H$ ($H^T H = I$):
$$(QH)(KH)^T = Q(HH^T)K^T = QK^T$$
Because $H$ is orthogonal (see [[orthogonal-projection|Orthogonality and Projections]]), exact dot products are unchanged, while outlier channels are spread evenly across all coordinates.

### Concrete Example & Intuition
Suppose one channel of $q$ has magnitude $40.0$ while the other 127 channels are near $0.5$. In FP8, the block scale factor must accommodate $40.0$, crushing the other 127 channels into coarse quantization buckets. Multiplying by a fast Walsh-Hadamard transform spreads that energy to $\\approx 40 / \\sqrt{128} \\approx 3.5$ per coordinate, reducing FP8 RMSE by $2.6\\times$ at $O(d \\log d)$ cost.

### Pitfalls, Assumptions & Edge Cases
- Requires Hopper-class asynchronous hardware (`TMA` + `WGMMA`); on Ampere GPUs, FlashAttention-2 remains optimal.
- Per-block scaling factors must be tracked accurately during online softmax rescaling to avoid FP8 underflow.""",
        "diagnostic_question": "Why does multiplying both Q and K by an orthogonal Hadamard matrix leave exact attention scores unchanged while improving FP8 accuracy?",
    },
    {
        "id": "paged-attention",
        "title": "PagedAttention (vLLM)",
        "domain": "Frontier Research",
        "subdomain": "AI Systems",
        "summary": "Virtual-memory block paging for KV caches, eliminating fragmentation and enabling prefix sharing.",
        "difficulty": 5,
        "estimated_hours": 3.5,
        "is_frontier": True,
        "keywords": ["pagedattention", "vllm", "kv cache", "serving"],
        "resources": [
            {"title": "Efficient Memory Management for LLM Serving with PagedAttention (Kwon et al., 2023)", "url": "https://arxiv.org/abs/2309.06180", "kind": "paper"},
        ],
        "learning_material": """### Building on KV Caching
Pre-allocating contiguous KV-cache buffers for max sequence length wastes 60–80% of GPU HBM. PagedAttention splits each sequence's KV cache into fixed-size non-contiguous physical blocks mapped by a block table—mirroring OS virtual memory paging.""",
        "diagnostic_question": "How does PagedAttention enable zero-copy prompt prefix sharing across concurrent requests?",
    },
    {
        "id": "speculative-decoding",
        "title": "Speculative Decoding",
        "domain": "Frontier Research",
        "subdomain": "AI Systems",
        "summary": "Drafting K candidate tokens cheaply and verifying them in one parallel target forward pass via rejection sampling.",
        "difficulty": 5,
        "estimated_hours": 3.5,
        "is_frontier": True,
        "keywords": ["speculative decoding", "draft model", "rejection sampling"],
        "resources": [
            {"title": "Fast Inference from Transformers via Speculative Decoding (Leviathan et al., 2023)", "url": "https://arxiv.org/abs/2211.17192", "kind": "paper"},
        ],
        "learning_material": """### Building on KV Caching and the Roofline Model
Because single-token decoding is memory-bandwidth-bound, verifying $K$ drafted tokens in one parallel forward pass takes almost the same latency as 1 token. Modified rejection sampling guarantees outputs follow the *exact* target model distribution.""",
        "diagnostic_question": "Why does speculative decoding preserve the exact output distribution of the target model?",
    },
    {
        "id": "rlhf",
        "title": "RLHF",
        "domain": "Frontier Research",
        "subdomain": "Alignment",
        "summary": "Bradley-Terry preference reward modeling and KL-regularized PPO policy optimization for LLMs.",
        "difficulty": 5,
        "estimated_hours": 4.0,
        "is_frontier": True,
        "keywords": ["rlhf", "reward model", "alignment", "bradley-terry"],
        "resources": [
            {"title": "Wikipedia: RLHF", "url": "https://en.wikipedia.org/wiki/Reinforcement_learning_from_human_feedback", "kind": "wiki"},
            {"title": "Training Language Models to Follow Instructions (Ouyang et al., 2022)", "url": "https://arxiv.org/abs/2203.02155", "kind": "paper"},
        ],
        "learning_material": """### Building on PPO, KL Divergence, and KV Caching
RLHF fits a reward model $r_\\phi(x, y)$ to human pairwise comparisons and optimizes $\\max_\\theta \\mathbb{E}[r_\\phi(x, y)] - \\beta D_{\\text{KL}}(\\pi_\\theta \\| \\pi_{\\text{ref}})$ using PPO, where the KL penalty prevents reward hacking.""",
        "diagnostic_question": "What happens during RLHF training if the KL penalty coefficient beta is set to 0?",
    },
    {
        "id": "dpo",
        "title": "Direct Preference Optimization (DPO)",
        "domain": "Frontier Research",
        "subdomain": "Alignment",
        "summary": "Closed-form reparameterization of the KL-constrained RLHF objective into a supervised preference loss.",
        "difficulty": 5,
        "estimated_hours": 3.5,
        "is_frontier": True,
        "keywords": ["dpo", "preference optimization", "alignment"],
        "resources": [
            {"title": "Direct Preference Optimization (Rafailov et al., 2023)", "url": "https://arxiv.org/abs/2305.18290", "kind": "paper"},
        ],
        "learning_material": """### Building on RLHF and Lagrange Multipliers
Solving the KL-regularized RLHF objective in closed form gives $r(x,y) = \\beta \\log \\frac{\\pi^*(y|x)}{\\pi_{\\text{ref}}(y|x)} + \\beta \\log Z(x)$. Plugging this into the Bradley-Terry preference model cancels $Z(x)$, eliminating both the explicit reward model and online RL loop.""",
        "diagnostic_question": "Why does the intractable partition function Z(x) cancel out in the DPO objective?",
    },
    {
        "id": "grpo",
        "title": "Group Relative Policy Optimization (GRPO)",
        "domain": "Frontier Research",
        "subdomain": "Reasoning & RL",
        "summary": "Critic-free policy optimization estimating advantages from normalized reward groups per prompt.",
        "difficulty": 5,
        "estimated_hours": 3.5,
        "is_frontier": True,
        "keywords": ["grpo", "rlvr", "critic-free", "deepseek"],
        "resources": [
            {"title": "DeepSeekMath: Pushing the Limits of Mathematical Reasoning (Shao et al., 2024)", "url": "https://arxiv.org/abs/2402.03300", "kind": "paper"},
            {"title": "DeepSeek-R1 (2025)", "url": "https://arxiv.org/abs/2501.12948", "kind": "paper"},
        ],
        "learning_material": """### Building on RLHF and PPO
PPO requires a separate value/critic model as large as the policy LLM. **GRPO** removes the critic completely by sampling a group of $G$ rollouts $\\{o_1, \\dots, o_G\\}$ per prompt and defining group-normalized advantage $\\hat{A}_i = \\frac{r_i - \\text{mean}(r)}{\\text{std}(r)}$.""",
        "diagnostic_question": "What memory and stability advantages does GRPO gain by removing PPO's critic network?",
    },
    {
        "id": "process-reward-models",
        "title": "Process Reward Models & Test-Time Compute",
        "domain": "Frontier Research",
        "subdomain": "Reasoning & Agents",
        "summary": "Step-level verification models (PRMs), Best-of-N / beam search, and inference-time compute scaling laws.",
        "difficulty": 5,
        "estimated_hours": 4.5,
        "is_frontier": True,
        "keywords": ["prm", "test-time compute", "beam search", "reasoning"],
        "resources": [
            {"title": "Let's Verify Step by Step (Lightman et al., 2023)", "url": "https://arxiv.org/abs/2305.20050", "kind": "paper"},
            {"title": "Scaling LLM Test-Time Compute Optimally (Snell et al., 2024)", "url": "https://arxiv.org/abs/2408.03314", "kind": "paper"},
        ],
        "learning_material": """### Building on GRPO and DAGs
While Outcome Reward Models only grade the final answer, **Process Reward Models (PRMs)** score each intermediate reasoning step. Combining a generator with PRM-guided beam/tree search lets smaller models match far larger models on hard reasoning tasks by scaling test-time compute.""",
        "diagnostic_question": "When is scaling test-time search compute more efficient than scaling pretraining model parameters?",
    },
    {
        "id": "chinchilla-scaling-laws",
        "title": "Neural Scaling Laws (Chinchilla)",
        "domain": "Frontier Research",
        "subdomain": "Foundation Models",
        "summary": "Power-law loss scaling L(N, D) in parameters and tokens, and compute-optimal vs. inference-optimal training.",
        "difficulty": 5,
        "estimated_hours": 3.5,
        "is_frontier": True,
        "keywords": ["chinchilla", "scaling laws", "compute optimal"],
        "resources": [
            {"title": "Wikipedia: Neural Scaling Law", "url": "https://en.wikipedia.org/wiki/Neural_scaling_law", "kind": "wiki"},
            {"title": "Training Compute-Optimal Large Language Models (Hoffmann et al., 2022)", "url": "https://arxiv.org/abs/2203.15556", "kind": "paper"},
        ],
        "learning_material": """### Building on Lagrange Multipliers and Ring All-Reduce
Pretraining loss obeys $L(N, D) = E + A N^{-\\alpha} + B D^{-\\beta}$ subject to compute budget $C \\approx 6ND$. Solving with Lagrange multipliers yields roughly equal scaling of parameters $N$ and tokens $D$ (~20 tokens/param for training optimality; far higher ratios for inference-optimal small models).""",
        "diagnostic_question": "Why do modern open models train on 100x+ more tokens per parameter than the Chinchilla 20:1 ratio?",
    },
    {
        "id": "mixture-of-experts",
        "title": "Mixture of Experts (MoE)",
        "domain": "Frontier Research",
        "subdomain": "Foundation Models",
        "summary": "Sparse top-k token routing across expert FFNs, decoupling total parameter capacity from active FLOPs per token.",
        "difficulty": 5,
        "estimated_hours": 4.0,
        "is_frontier": True,
        "keywords": ["moe", "sparse routing", "expert parallelism"],
        "resources": [
            {"title": "Wikipedia: Mixture of Experts", "url": "https://en.wikipedia.org/wiki/Mixture_of_experts", "kind": "wiki"},
            {"title": "Switch Transformers (Fedus et al., 2021)", "url": "https://arxiv.org/abs/2101.03961", "kind": "paper"},
        ],
        "learning_material": """### Building on Chinchilla Scaling Laws and Ring All-Reduce
An MoE layer replaces the dense FFN with $E$ expert FFNs and a lightweight router selecting the top-$k$ experts per token. This scales total knowledge capacity while keeping active FLOPs/token small, executed across GPUs via `All-to-All` expert parallelism.""",
        "diagnostic_question": "Why do MoE routers need load-balancing mechanisms during training?",
    },
    {
        "id": "superposition-hypothesis",
        "title": "Superposition Hypothesis",
        "domain": "Frontier Research",
        "subdomain": "Mechanistic Interpretability",
        "summary": "Packing more sparse features than dimensions via almost-orthogonal vectors, causing polysemantic neurons.",
        "difficulty": 5,
        "estimated_hours": 4.0,
        "is_frontier": True,
        "keywords": ["superposition", "polysemanticity", "interpretability"],
        "resources": [
            {"title": "Toy Models of Superposition (Elhage et al., 2022)", "url": "https://transformer-circuits.pub/2022/toy_model/index.html", "kind": "paper"},
        ],
        "learning_material": """### Building on Orthogonality and Residual Connections
By the Johnson-Lindenstrauss lemma, $\\mathbb{R}^d$ accommodates $\\exp(O(d))$ nearly orthogonal unit vectors. When features are sparse (rarely co-occurring), neural networks pack far more features than neurons, trading tiny interference for huge representational capacity.""",
        "diagnostic_question": "Why does feature sparsity make superposition viable despite non-zero dot products between feature directions?",
    },
    {
        "id": "induction-heads",
        "title": "Induction Heads",
        "domain": "Frontier Research",
        "subdomain": "Mechanistic Interpretability",
        "summary": "Two-layer attention circuits implementing [A][B]...[A] -> [B] copying and driving in-context learning.",
        "difficulty": 5,
        "estimated_hours": 3.5,
        "is_frontier": True,
        "keywords": ["induction heads", "circuits", "in-context learning"],
        "resources": [
            {"title": "In-Context Learning and Induction Heads (Olsson et al., 2022)", "url": "https://transformer-circuits.pub/2022/in-context-learning-and-induction-heads/index.html", "kind": "paper"},
        ],
        "learning_material": """### Building on Multi-Head Attention and Residual Connections
An induction circuit composes two attention heads across layers: a **previous-token head** copies token `[A]`'s identity into `[B]`'s residual stream, and a downstream **induction head** matches the current `[A]` to `[B]`'s key and copies `[B]` forward.""",
        "diagnostic_question": "Why does an induction head circuit require at least two Transformer layers?",
    },
    {
        "id": "sparse-autoencoders",
        "title": "Sparse Autoencoders (SAEs)",
        "domain": "Frontier Research",
        "subdomain": "Mechanistic Interpretability",
        "summary": "Overcomplete dictionary learning (TopK / JumpReLU) to decompose polysemantic activations into monosemantic features.",
        "difficulty": 5,
        "estimated_hours": 4.0,
        "is_frontier": True,
        "keywords": ["sae", "dictionary learning", "monosemantic", "steering"],
        "resources": [
            {"title": "Towards Monosemanticity (Anthropic, 2023)", "url": "https://transformer-circuits.pub/2023/monosemantic-features/index.html", "kind": "paper"},
        ],
        "learning_material": """### Building on Superposition Hypothesis and Regularization
An SAE maps activation $x \\in \\mathbb{R}^d$ into a sparse overcomplete code $f \\in \\mathbb{R}^M$ ($M \\gg d$) minimizing $\\|x - W_{\\text{dec}} f\\|_2^2 + \\lambda \\|f\\|_1$ (or TopK sparsity), recovering human-interpretable, causally steerable concept directions.""",
        "diagnostic_question": "Why must an SAE's hidden dictionary dimension M be significantly larger than the model's residual stream dimension d?",
    },
    {
        "id": "transcoders-attribution-graphs",
        "title": "Transcoders and Circuit Attribution Graphs",
        "domain": "Frontier Research",
        "subdomain": "Mechanistic Interpretability",
        "summary": "Sparse feature-to-feature approximations of MLP layers enabling end-to-end linear circuit tracing.",
        "difficulty": 5,
        "estimated_hours": 4.5,
        "is_frontier": True,
        "keywords": ["transcoders", "attribution graphs", "circuit tracing"],
        "resources": [
            {"title": "Circuit Tracing: Attribution Graphs (Anthropic, 2025)", "url": "https://transformer-circuits.pub/2025/attribution-graphs/methods.html", "kind": "paper"},
        ],
        "learning_material": """### Building on Sparse Autoencoders and Induction Heads
Unlike SAEs (which reconstruct one layer's activations), **Cross-Layer Transcoders** approximate nonlinear MLP computations directly between sparse feature dictionaries, yielding sparse linear **attribution graphs** that trace multi-step reasoning and planning inside LLMs.""",
        "diagnostic_question": "How do transcoders differ from standard SAEs when tracing multi-layer causal paths?",
    },
    {
        "id": "flow-matching",
        "title": "Flow Matching (Rectified Flow)",
        "domain": "Frontier Research",
        "subdomain": "Generative Modeling",
        "summary": "Regressing continuous velocity fields along straight-line interpolants between noise and data.",
        "difficulty": 5,
        "estimated_hours": 4.5,
        "is_frontier": True,
        "keywords": ["flow matching", "rectified flow", "ode", "velocity field"],
        "resources": [
            {"title": "Flow Matching for Generative Modeling (Lipman et al., 2022)", "url": "https://arxiv.org/abs/2210.02747", "kind": "paper"},
            {"title": "Flow Straight and Fast: Rectified Flow (Liu et al., 2022)", "url": "https://arxiv.org/abs/2209.03003", "kind": "paper"},
        ],
        "learning_material": """### Building on DDPM and ODEs
Flow matching defines straight paths $x_t = (1 - t)x_0 + t x_1$ between noise $x_0$ and data $x_1$, training $v_\\theta(x_t, t)$ to regress velocity $x_1 - x_0$. Straight trajectories allow accurate ODE sampling in far fewer steps than curved diffusion SDEs.""",
        "diagnostic_question": "Why do straight-line rectified flow paths drastically reduce the number of ODE integration steps at inference time?",
    },
    {
        "id": "diffusion-transformers",
        "title": "Diffusion Transformers (DiT)",
        "domain": "Frontier Research",
        "subdomain": "Generative Modeling",
        "summary": "Replacing U-Nets with scalable Transformer blocks over latent VAE spatiotemporal patches for image and video generation.",
        "difficulty": 5,
        "estimated_hours": 4.5,
        "is_frontier": True,
        "keywords": ["dit", "video generation", "world models", "latent diffusion"],
        "resources": [
            {"title": "Scalable Diffusion Models with Transformers (Peebles & Xie, 2022)", "url": "https://arxiv.org/abs/2212.09748", "kind": "paper"},
        ],
        "learning_material": """### Building on Flow Matching, VAEs, and RoPE
DiT patchifies VAE latents into tokens, injects timestep/prompt conditioning via adaptive LayerNorm (`adaLN-Zero`), and processes them with standard Transformer blocks—inheriting smooth compute scaling for high-resolution image, video, and world models.""",
        "diagnostic_question": "Why does DiT operate on VAE latent patches instead of raw pixels?",
    },
    {
        "id": "mamba-ssm",
        "title": "Mamba (Selective State Space Models)",
        "domain": "Frontier Research",
        "subdomain": "Architectures",
        "summary": "Input-dependent continuous-to-discrete state spaces, hardware-aware parallel scan, and linear-time sequence modeling.",
        "difficulty": 5,
        "estimated_hours": 4.5,
        "is_frontier": True,
        "keywords": ["mamba", "ssm", "parallel scan", "state space"],
        "resources": [
            {"title": "Mamba: Linear-Time Sequence Modeling with Selective State Spaces (Gu & Dao, 2023)", "url": "https://arxiv.org/abs/2312.00752", "kind": "paper"},
            {"title": "Transformers are SSMs (Mamba-2, Dao & Gu, 2024)", "url": "https://arxiv.org/abs/2405.21060", "kind": "paper"},
        ],
        "learning_material": """### Building on ODEs and GPU Shared-Memory Tiling
Discretizing $\\dot{h} = Ah + Bx$ with input-dependent $(\\Delta_t, B_t, C_t)$ lets Mamba selectively remember or forget tokens in $O(N)$ time and $O(1)$ inference state, computed in parallel on GPUs via an associative prefix scan in SRAM.""",
        "diagnostic_question": "What key limitation of fixed-size recurrent state motivates hybrid Mamba-Attention models?",
    },
    {
        "id": "test-time-training",
        "title": "Test-Time Training (TTT)",
        "domain": "Frontier Research",
        "subdomain": "Continual Learning",
        "summary": "Replacing fixed recurrent hidden states with fast-weight neural networks updated by inner-loop gradient descent at inference.",
        "difficulty": 5,
        "estimated_hours": 5.0,
        "is_frontier": True,
        "keywords": ["ttt", "fast weights", "titans", "continual learning"],
        "resources": [
            {"title": "Learning to (Learn at Test Time): RNNs with Expressive Hidden States (Sun et al., 2024)", "url": "https://arxiv.org/abs/2407.04620", "kind": "paper"},
            {"title": "Titans: Learning to Memorize at Test Time (Behrouz et al., 2024)", "url": "https://arxiv.org/abs/2501.00663", "kind": "paper"},
        ],
        "learning_material": """### Building on Mamba and Gradient Descent
In TTT, the hidden state at token $t$ is the weight matrix $W_t$ of an inner neural network updated via self-supervised gradient descent: $W_t = W_{t-1} - \\eta \\nabla \\ell(W_{t-1}; x_t)$, unifying linear-time sequence modeling with online neural memory.""",
        "diagnostic_question": "In what sense is a linear-attention hidden state a special case of TTT with a linear inner model?",
    },
    {
        "id": "qldpc-codes",
        "title": "Quantum LDPC Codes",
        "domain": "Frontier Research",
        "subdomain": "Quantum Computing",
        "summary": "High-rate bounded-degree stabilizer codes (e.g. Bivariate Bicycle codes) achieving ~10x lower qubit overhead than surface codes.",
        "difficulty": 5,
        "estimated_hours": 5.5,
        "is_frontier": True,
        "keywords": ["qldpc", "bivariate bicycle", "quantum error correction"],
        "resources": [
            {"title": "High-Threshold and Low-Overhead Fault-Tolerant Quantum Memory (Bravyi et al., 2024)", "url": "https://arxiv.org/abs/2308.07915", "kind": "paper"},
        ],
        "learning_material": """### Building on Surface Codes
By relaxing strict 2D nearest-neighbor geometry to bounded-degree long-range couplers, **qLDPC codes** encode $k = \\Theta(n)$ logical qubits with high distance $d$, dramatically reducing physical-to-logical qubit ratios.""",
        "diagnostic_question": "What hardware constraint must be relaxed to move from 2D surface codes to high-rate qLDPC codes?",
    },
    {
        "id": "magic-state-distillation",
        "title": "Magic State Distillation",
        "domain": "Frontier Research",
        "subdomain": "Quantum Computing",
        "summary": "Purifying noisy non-Clifford resource states to inject fault-tolerant logical T gates past the Eastin-Knill barrier.",
        "difficulty": 5,
        "estimated_hours": 5.0,
        "is_frontier": True,
        "keywords": ["magic states", "eastin-knill", "t gate", "fault tolerant"],
        "resources": [
            {"title": "Wikipedia: Magic State Distillation", "url": "https://en.wikipedia.org/wiki/Magic_state_distillation", "kind": "wiki"},
            {"title": "Universal Quantum Computation with Ideal Clifford Gates and Noisy Ancillas (Bravyi & Kitaev, 2005)", "url": "https://arxiv.org/abs/quant-ph/0403025", "kind": "paper"},
        ],
        "learning_material": """### Building on Surface Codes and Shor's Algorithm
The Eastin-Knill theorem proves no QEC code can implement a universal gate set transversally. Magic state factories distill high-fidelity $|T\\rangle$ ancillas and consume them via gate teleportation to execute fault-tolerant logical $T$ gates.""",
        "diagnostic_question": "Why are Clifford gates alone insufficient for universal quantum computation?",
    },
    {
        "id": "zk-snarks",
        "title": "zk-SNARKs and Polynomial Arithmetization",
        "domain": "Frontier Research",
        "subdomain": "Cryptography",
        "summary": "Compiling computations into polynomial constraints over finite fields with succinct zero-knowledge commitments (KZG / FRI).",
        "difficulty": 5,
        "estimated_hours": 6.0,
        "is_frontier": True,
        "keywords": ["zk-snarks", "starks", "plonk", "kzg", "fri"],
        "resources": [
            {"title": "Wikipedia: Non-Interactive Zero-Knowledge Proof", "url": "https://en.wikipedia.org/wiki/Non-interactive_zero-knowledge_proof", "kind": "wiki"},
            {"title": "Proofs, Arguments, and Zero-Knowledge (Justin Thaler)", "url": "https://people.cs.georgetown.edu/jthaler/ProofsArgsAndZK.html", "kind": "textbook"},
        ],
        "learning_material": """### Building on Finite Fields and DAGs
A zk-SNARK arithmetizes an execution trace into polynomial constraints over $\\mathbb{F}_p$, commits to the polynomials (e.g., via KZG or FRI), and proves satisfiability at a random Fiat-Shamir challenge point—verifiable exponentially faster than re-running the computation.""",
        "diagnostic_question": "What is the main tradeoff between pairing-based SNARKs (KZG) and hash-based STARKs (FRI)?",
    },
    {
        "id": "lean4-autoformalization",
        "title": "Lean 4 and AI Autoformalization",
        "domain": "Frontier Research",
        "subdomain": "Formal Methods & AI",
        "summary": "Dependent type theory (Curry-Howard), machine-checked proofs in Lean 4, and neuro-symbolic theorem proving.",
        "difficulty": 5,
        "estimated_hours": 5.5,
        "is_frontier": True,
        "keywords": ["lean 4", "curry-howard", "type theory", "autoformalization"],
        "resources": [
            {"title": "Wikipedia: Curry-Howard Correspondence", "url": "https://en.wikipedia.org/wiki/Curry%E2%80%93Howard_correspondence", "kind": "wiki"},
            {"title": "Theorem Proving in Lean 4", "url": "https://lean-lang.org/theorem_proving_in_lean4/", "kind": "textbook"},
        ],
        "learning_material": """### Building on Logic and Process Reward Models
Under the Curry-Howard correspondence, propositions are types and proofs are programs checked by a tiny trusted kernel. Pairing reasoning models with the Lean 4 compiler provides a zero-hallucination RL verifier for formalizing and proving research mathematics.""",
        "diagnostic_question": "Under Curry-Howard, what does it mean for a mathematical proposition to be proven?",
    },
]
