"""
Mined atomic technical concepts (mechanisms, estimators, loss terms, theorems,
architectural blocks, and algorithms) extracted from the 10 landmark papers.
"""

MINED_LANDMARK_NODES: list[dict] = [
    # --- 1. LoRA & QLoRA ---
    {
        "id": "intrinsic-dimensionality-fine-tuning",
        "title": "Intrinsic Dimensionality of Fine-Tuning",
        "domain": "Machine Learning",
        "subdomain": "Optimization Geometry",
        "summary": "Empirical finding that fine-tuning large pretrained models takes place in a tiny low-dimensional random subspace whose dimension shrinks as pretraining scale grows.",
        "difficulty": 3,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["intrinsic dimension", "Aghajanyan", "subspace", "fine-tuning"],
        "resources": [
            {"title": "Intrinsic Dimensionality Explains the Effectiveness of Language Model Fine-Tuning (Aghajanyan et al., 2020)", "url": "https://arxiv.org/abs/2012.13255", "kind": "paper"},
            {"title": "LoRA (Hu et al., 2021, arXiv:2106.09685)", "url": "https://arxiv.org/abs/2106.09685", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Why can a model with billions of parameters be adapted to a downstream task by updating less than 0.1% of its weights? Measuring optimization in random subspaces reveals that pretraining drastically lowers the **intrinsic dimensionality** of task adaptation, motivating [[low-rank-matrix-factorization|low-rank parameterizations]].

### Formal Definition & Core Mechanics
Using a random projection $P \\in \\mathbb{R}^{D \\times d}$ (via Fastfood transform) from a tiny subspace $\\theta^{(d)} \\in \\mathbb{R}^d$ to full parameter space $\\theta^{(D)} = \\theta_0 + P\\theta^{(d)}$, the **intrinsic dimension** $d_{90}$ is the smallest $d$ achieving 90% of full fine-tuning accuracy. Empirically, $d_{90}$ decreases as pretraining data and model size increase.

### Concrete Example & Intuition
RoBERTa-Large ($355\\text{M}$ parameters) reaches 90% of full-finetuning performance on MRPC inside a random subspace of dimension **$d_{90} \\approx 200$** — over a million times smaller than $D$.

### Pitfalls, Assumptions & Edge Cases
- Random Fastfood projections are expensive in wall-clock time; structured low-rank factors $BA$ achieve the same subspace compression with hardware-friendly GEMMs.""",
        "diagnostic_question": "How is the intrinsic dimension d_90 of fine-tuning measured, and how does pretraining scale affect it?",
    },
    {
        "id": "blockwise-absmax-quantization",
        "title": "Blockwise Absmax Quantization",
        "domain": "Machine Learning",
        "subdomain": "Model Compression",
        "summary": "Partitioning weight tensors into small contiguous blocks and normalizing each block by its maximum absolute value to contain outlier distortion.",
        "difficulty": 3,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["absmax", "blockwise quantization", "outliers", "int8", "LLM compression"],
        "resources": [
            {"title": "8-bit Optimizers via Block-wise Quantization (Dettmers et al., 2021, arXiv:2110.02861)", "url": "https://arxiv.org/abs/2110.02861", "kind": "paper"},
            {"title": "Wikipedia: Quantization (signal processing)", "url": "https://en.wikipedia.org/wiki/Quantization_(signal_processing)", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Naively quantizing an entire [[matrices|weight matrix]] with a single global scale factor fails when even one outlier entry is 100× larger than typical weights, crushing all normal values into zero. **Blockwise absmax quantization** isolates outliers to tiny local blocks.

### Formal Definition & Core Mechanics
Split tensor $W$ into blocks $W_b$ of size $B$ (e.g. $B = 64$). Each block stores one `FP32` scale $c_b = \\max_{i \\in b} |W_i|$ and maps values to normalized range $[-1, 1]$ before rounding to $k$-bit bins:
$$W_b^{\\text{quant}} = \\operatorname{round}\\!\\left(\\frac{2^{k-1}-1}{c_b} W_b\\right), \\qquad \\widehat{W}_b = \\frac{c_b}{2^{k-1}-1} W_b^{\\text{quant}}$$

### Concrete Example & Intuition
If one weight in a 4096-element row is $12.0$ while all others are in $[-0.3, 0.3]$, a global scale wastes 97% of quantization bins. With $B = 64$, only 1 of 64 blocks sees the outlier; the other 63 blocks retain full precision.

### Pitfalls, Assumptions & Edge Cases
- Smaller block sizes $B$ improve accuracy but increase metadata overhead from storing $c_b$ per block (motivating double quantization).""",
        "diagnostic_question": "Why does blockwise absmax quantization prevent single outlier weights from degrading the precision of the entire tensor?",
    },
    {
        "id": "normalfloat-nf4-quantization",
        "title": "4-Bit NormalFloat (NF4) Quantization",
        "domain": "Machine Learning",
        "subdomain": "Model Compression",
        "summary": "Information-theoretically optimal 4-bit quantile quantization tailored to zero-mean normally distributed pretrained neural network weights.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["NF4", "NormalFloat", "quantile quantization", "QLoRA"],
        "resources": [
            {"title": "QLoRA: Efficient Finetuning of Quantized LLMs (Dettmers et al., 2023, arXiv:2305.14314)", "url": "https://arxiv.org/abs/2305.14314", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Uniform 4-bit integers (`INT4`) space their 16 levels equally across $[-1, 1]$, wasting bins in the sparse tails of [[gaussian-distribution|Gaussian]] weights while under-resolving the dense region near zero. **NF4** places quantization levels at equal-probability quantiles of $\\mathcal{N}(0, 1)$.

### Formal Definition & Core Mechanics
Using [[blockwise-absmax-quantization|blockwise absmax scaling]] into $[-1, 1]$, NF4 defines 16 asymmetric bins (with an exact zero) from the standard normal CDF $\\Phi^{-1}$:
$$q_i = \\frac{1}{2}\\left(Q_X\\!\\left(\\frac{i}{2^k + 1}\\right) + Q_X\\!\\left(\\frac{i+1}{2^k + 1}\\right)\\right)$$
where $Q_X$ is the quantile function of $\\mathcal{N}(0, 1)$, ensuring every 4-bit code receives an equal expected fraction of weights.

### Concrete Example & Intuition
In a standard normal distribution, 68% of weights fall within $[-1\\sigma, +1\\sigma]$. NF4 packs most of its 16 levels near zero and spaces outer levels wider, cutting quantization MSE vs. `INT4` and `FP4` without extra runtime cost.

### Pitfalls, Assumptions & Edge Cases
- NF4 relies on pretrained weights being approximately zero-mean normal within each block; activation tensors with heavy skewed outliers do not fit NF4.""",
        "diagnostic_question": "Why does NF4 outperform uniform INT4 for pretrained neural network weights, and how does it ensure an exact representation of zero?",
    },
    {
        "id": "double-quantization",
        "title": "Double Quantization of Scaling Constants",
        "domain": "Machine Learning",
        "subdomain": "Model Compression",
        "summary": "Quantizing the FP32 blockwise quantization scale factors themselves into FP8 with a second-level scale, cutting metadata from 0.50 to 0.127 bits/param.",
        "difficulty": 4,
        "estimated_hours": 1.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["double quantization", "FP8 scales", "QLoRA", "memory overhead"],
        "resources": [
            {"title": "QLoRA: Efficient Finetuning of Quantized LLMs (Dettmers et al., 2023, arXiv:2305.14314)", "url": "https://arxiv.org/abs/2305.14314", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Small blocks (size $B = 64$) in [[blockwise-absmax-quantization|blockwise quantization]] require one 32-bit float scale per 64 weights — adding $32/64 = 0.5$ bits per parameter of pure metadata overhead! **Double quantization** compresses the scale factors themselves.

### Formal Definition & Core Mechanics
First-level `FP32` absmax constants $c_2^{\\text{FP32}}$ are grouped into super-blocks of size $B_2 = 256$ and quantized to `FP8` with a second-level `FP32` scale $c_1^{\\text{FP32}}$:
$$\\text{Bits per param} = \\frac{8}{64} + \\frac{32}{64 \\times 256} \\approx 0.127\\text{ bits/param}$$
saving $0.373$ bits per parameter with negligible accuracy impact.

### Concrete Example & Intuition
On a 65B-parameter model, double quantization alone saves $\\approx 3\\text{GB}$ of VRAM without touching the 4-bit weight values.

### Pitfalls, Assumptions & Edge Cases
- Because $c_2$ is strictly positive, subtracting the mean of $c_2$ before `FP8` quantization centers the distribution and improves dynamic range.""",
        "diagnostic_question": "How much memory overhead per parameter does double quantization save when using block size 64 and super-block size 256?",
    },
    {
        "id": "unified-memory-paged-optimizers",
        "title": "Unified-Memory Paged Optimizers",
        "domain": "Computer Science",
        "subdomain": "GPU Memory Systems",
        "summary": "Using CUDA Unified Memory to automatically page Adam optimizer states between GPU HBM and CPU RAM during transient activation memory spikes.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["paged optimizers", "CUDA unified memory", "Adam", "OOM prevention"],
        "resources": [
            {"title": "QLoRA: Efficient Finetuning of Quantized LLMs (Dettmers et al., 2023, arXiv:2305.14314)", "url": "https://arxiv.org/abs/2305.14314", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Training on long sequences causes sudden activation memory spikes during gradient checkpointing, triggering out-of-memory crashes even though [[adam-optimizer|Adam]] first/second moment buffers sit idle until `optimizer.step()`. **Paged optimizers** borrow virtual memory paging for optimizer states.

### Formal Definition & Core Mechanics
Optimizer momentum $m_t$ and variance $v_t$ tensors are allocated in **CUDA Unified Memory**. When GPU VRAM fills up during forward/backward activation spikes, the driver evicts optimizer pages to CPU host RAM and pages them back to GPU HBM only when `optimizer.step()` updates parameters.

### Concrete Example & Intuition
On a 48GB GPU fine-tuning a 65B model with sequence length 2048, rare long batches spike past 48GB; paged optimizers absorb the spike seamlessly via PCIe paging with near-zero overhead on normal batches.

### Pitfalls, Assumptions & Edge Cases
- If every batch exceeds GPU VRAM, constant PCIe thrashing slows training dramatically; paging is meant for spikes, not steady-state oversubscription.""",
        "diagnostic_question": "When do paged optimizers move Adam state tensors between GPU and CPU memory, and why does this avoid out-of-memory crashes?",
    },

    # --- 2. GCN / Spectral Graph Convolutions ---
    {
        "id": "chebyshev-polynomials-graph-filters",
        "title": "Chebyshev Polynomial Spectral Graph Filters",
        "domain": "Mathematics",
        "subdomain": "Spectral Graph Theory",
        "summary": "Approximating spectral graph filters g_theta(L) using K-th order Chebyshev polynomials T_k(L_tilde) to achieve O(K|E|) K-hop localized filtering.",
        "difficulty": 4,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["Chebyshev polynomials", "ChebNet", "spectral filter", "K-hop localized"],
        "resources": [
            {"title": "Convolutional Neural Networks on Graphs with Fast Localized Spectral Filtering (Defferrard et al., 2016, arXiv:1606.09375)", "url": "https://arxiv.org/abs/1606.09375", "kind": "paper"},
            {"title": "Wikipedia: Chebyshev polynomials", "url": "https://en.wikipedia.org/wiki/Chebyshev_polynomials", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Evaluating an exact spectral filter $U g_\\theta(\\Lambda) U^\\top x$ on the [[graph-laplacian-spectral-theory|Graph Laplacian]] requires $O(N^3)$ eigendecomposition and dense $O(N^2)$ matrix multiplies. Expanding $g_\\theta$ in **Chebyshev polynomials** avoids eigendecomposition entirely.

### Formal Definition & Core Mechanics
Rescale the normalized Laplacian eigenvalues from $[0, \\lambda_{\\max}]$ to $[-1, 1]$ via $\\tilde{L} = \\frac{2}{\\lambda_{\\max}} L_{\\text{sym}} - I_N$. Using the recurrence $T_0(x)=1, T_1(x)=x, T_k(x) = 2xT_{k-1}(x) - T_{k-2}(x)$:
$$g_\\theta * x \\approx \\sum_{k=0}^K \\theta_k T_k(\\tilde{L}) x$$
Because $(\\tilde{L})^k$ only mixes nodes within distance $k$, the filter is **strictly $K$-localized** and runs in $O(K|E|)$ sparse operations.

### Concrete Example & Intuition
Setting $K = 3$ lets each node aggregate information from its 1-, 2-, and 3-hop neighbors with separate learned weights $\\theta_0, \\theta_1, \\theta_2, \\theta_3$, without ever computing eigenvectors $U$.

### Pitfalls, Assumptions & Edge Cases
- Requires estimating $\\lambda_{\\max}$ (typically approximated as $2$ for $L_{\\text{sym}}$) so $\\tilde{L}$ stays inside $[-1, 1]$ where Chebyshev polynomials are bounded.""",
        "diagnostic_question": "Why does truncating a Chebyshev polynomial expansion of g_theta(L_tilde) at order K guarantee a K-hop localized filter in O(K|E|) time?",
    },
    {
        "id": "renormalization-trick-self-loops",
        "title": "GCN Renormalization Trick & Self-Loops",
        "domain": "Machine Learning",
        "subdomain": "Geometric Deep Learning",
        "summary": "Replacing I + D^-1/2 A D^-1/2 with D_tilde^-1/2 A_tilde D_tilde^-1/2 where A_tilde = A + I_N to prevent exploding activations in deep GCNs.",
        "difficulty": 4,
        "estimated_hours": 1.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["renormalization trick", "self-loops", "Kipf Welling", "spectral radius"],
        "resources": [
            {"title": "Semi-Supervised Classification with Graph Convolutional Networks (Kipf & Welling, 2016, arXiv:1609.02907)", "url": "https://arxiv.org/abs/1609.02907", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Taking $K = 1$ in [[chebyshev-polynomials-graph-filters|Chebyshev graph filters]] with $\\lambda_{\\max} \\approx 2$ and tying $\\theta = \\theta_0 = -\\theta_1$ produces the operator $I_N + D^{-1/2} A D^{-1/2}$, whose eigenvalues lie in $[0, 2]$. Repeatedly applying this operator across layers causes activations to **explode**.

### Formal Definition & Core Mechanics
Kipf & Welling (2016) introduced the **renormalization trick**: add self-loops $\\tilde{A} = A + I_N$ and recompute degree $\\tilde{D}_{ii} = \\sum_j \\tilde{A}_{ij}$, replacing $I_N + D^{-1/2} A D^{-1/2}$ with:
$$\\hat{A} = \\tilde{D}^{-1/2} \\tilde{A} \\tilde{D}^{-1/2}$$
Its eigenvalues lie strictly in $(-1, 1]$ (spectral radius $1$), keeping forward activations and backward gradients bounded across layers.

### Concrete Example & Intuition
Adding $I_N$ means every node includes its own previous feature vector in the degree-weighted average alongside its neighbors, preventing isolated or low-degree nodes from losing self-identity.

### Pitfalls, Assumptions & Edge Cases
- While $\\hat{A}$ prevents norm explosion, repeated multiplication still shrinks high-frequency components, leading to over-smoothing at high depth.""",
        "diagnostic_question": "Why would stacking layers of (I + D^-1/2 A D^-1/2) cause numerical instability, and how does the renormalization trick fix its eigenvalue range?",
    },
    {
        "id": "gnn-over-smoothing",
        "title": "GNN Over-Smoothing Phenomenon",
        "domain": "Machine Learning",
        "subdomain": "Geometric Deep Learning",
        "summary": "Exponential convergence of node embeddings toward a low-rank stationary subspace as GCN/message-passing depth increases.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["over-smoothing", "Dirichlet energy", "deep GNN", "spectral gap"],
        "resources": [
            {"title": "Deeper Insights into Graph Convolutional Networks for Semi-Supervised Learning (Li et al., 2018, arXiv:1801.07606)", "url": "https://arxiv.org/abs/1801.07606", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Unlike CNNs or Transformers that benefit from 50–100+ layers, [[spectral-graph-convolutions|GCNs]] and [[message-passing-gnns|Message-Passing GNNs]] degrade sharply beyond 4–6 layers due to **over-smoothing**.

### Formal Definition & Core Mechanics
Each normalized aggregation $\\hat{A} = \\tilde{D}^{-1/2}\\tilde{A}\\tilde{D}^{-1/2}$ acts as a low-pass Laplacian smoother. Ignoring nonlinearities, $\\hat{A}^L H^{(0)}$ decays all non-stationary eigenmodes by $|\\lambda_i|^L \\to 0$, collapsing **Dirichlet energy** $\\sum_{(i,j)\\in E} \\|h_i/\\sqrt{\\tilde{d}_i} - h_j/\\sqrt{\\tilde{d}_j}\\|_2^2 \\to 0$ so nodes become indistinguishable.

### Concrete Example & Intuition
On Cora, a 2-layer GCN scores ~81.5%, whereas an 8-layer vanilla GCN drops below 50% because every paper's embedding converges toward the global degree-weighted average.

### Pitfalls, Assumptions & Edge Cases
- Mitigated by initial residual connections (APPNP / GCNII), PairNorm, or jumping-knowledge skip connections.""",
        "diagnostic_question": "Why does stacking many GCN layers cause Dirichlet energy to decay toward zero, and how does this hurt node classification?",
    },

    # --- 3. Neural ODEs ---
    {
        "id": "runge-kutta-adaptive-solvers",
        "title": "Adaptive Runge–Kutta ODE Solvers (Dormand–Prince)",
        "domain": "Mathematics",
        "subdomain": "Numerical Analysis",
        "summary": "Embedded explicit Runge-Kutta pairs (RK45) that estimate local truncation error per step and adapt step size h to meet error tolerances.",
        "difficulty": 3,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["Runge-Kutta", "Dormand-Prince", "RK45", "adaptive step size", "numerical ODE"],
        "resources": [
            {"title": "Wikipedia: Dormand–Prince method", "url": "https://en.wikipedia.org/wiki/Dormand%E2%80%93Prince_method", "kind": "wiki"},
            {"title": "Wikipedia: Runge–Kutta methods", "url": "https://en.wikipedia.org/wiki/Runge%E2%80%93Kutta_methods", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Forward Euler integration of [[odes|ODEs]] accumulates $O(h)$ global error and becomes unstable unless step size $h$ is tiny everywhere. **Adaptive Runge–Kutta solvers** (like Dormand–Prince `dopri5`) use higher-order [[taylor-series|Taylor]] matching and dynamically shrink or grow $h$.

### Formal Definition & Core Mechanics
An embedded RK pair computes both a 5th-order update $y_{n+1}$ and a 4th-order estimate $\\hat{y}_{n+1}$ using the **same** 6–7 stage evaluations $k_i = f(t_n + c_i h, y_n + h\\sum_j a_{ij} k_j)$. Their difference $e_{n+1} = \\|y_{n+1} - \\hat{y}_{n+1}\\|$ estimates the local truncation error, updating step size via:
$$h_{\\text{new}} = 0.9\\, h \\left(\\frac{\\text{tol}}{e_{n+1}}\\right)^{1/5}$$

### Concrete Example & Intuition
When a trajectory is nearly linear, `dopri5` takes huge steps; when it enters a sharp curve, it automatically shrinks $h$ to maintain `rtol=1e-5` accuracy.

### Pitfalls, Assumptions & Edge Cases
- Explicit RK solvers struggle on **stiff** ODEs with vastly separated timescales, requiring implicit solvers (e.g. Radau or BDF).""",
        "diagnostic_question": "How does an embedded Runge-Kutta pair like Dormand-Prince estimate local truncation error without doubling the number of function evaluations?",
    },
    {
        "id": "hutchinson-trace-estimator",
        "title": "Hutchinson Stochastic Trace Estimator",
        "domain": "Mathematics",
        "subdomain": "Randomized Numerical Linear Algebra",
        "summary": "Estimating the trace of an implicit n x n matrix or Jacobian J in O(1) matrix-vector products via E[v^T J v] = tr(J) for zero-mean isotropic probes v.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["Hutchinson estimator", "trace estimation", "Rademacher", "FFJORD"],
        "resources": [
            {"title": "Wikipedia: Hutchinson's trace estimator", "url": "https://en.wikipedia.org/wiki/Trace_of_a_matrix", "kind": "wiki"},
            {"title": "FFJORD: Free-Form Continuous Dynamics for Scalable Reversible Generative Models (Grathwohl et al., 2018)", "url": "https://arxiv.org/abs/1810.01367", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Computing the exact divergence $\\operatorname{tr}(\\partial f / \\partial z)$ of a $D$-dimensional neural network requires $D$ separate backward passes through the [[jacobian-matrix|Jacobian]]. **Hutchinson's estimator** gives an unbiased estimate using a **single** vector-Jacobian product!

### Formal Definition & Core Mechanics
For any random probe vector $v \\in \\mathbb{R}^D$ with $\\mathbb{E}[v] = 0$ and $\\mathbb{E}[v v^\\top] = I_D$ (such as Rademacher $\\pm 1$ or $\\mathcal{N}(0, I_D)$):
$$\\mathbb{E}[v^\\top J v] = \\mathbb{E}[\\operatorname{tr}(J v v^\\top)] = \\operatorname{tr}(J \\mathbb{E}[v v^\\top]) = \\operatorname{tr}(J)$$
Sample variance is governed by [[central-limit-theorem|Monte Carlo averaging]], and Rademacher probes minimize variance among isotropic distributions.

### Concrete Example & Intuition
In a $D = 3072$ image latent space (FFJORD), exact trace computation costs $3072$ backward passes per ODE step, whereas Hutchinson's estimator costs **1** pass ($v^\\top (\\partial f/\\partial z) v$) — a 3000× speedup.

### Pitfalls, Assumptions & Edge Cases
- High variance during training can destabilize log-likelihood gradients if step tolerances or probe counts are too small.""",
        "diagnostic_question": "Prove that E[v^T J v] = tr(J) when E[v v^T] = I, and explain why Rademacher (+/- 1) probes have lower variance than Gaussian probes.",
    },
    {
        "id": "continuous-normalizing-flows",
        "title": "Continuous Normalizing Flows (CNFs)",
        "domain": "Frontier Research",
        "subdomain": "Generative Modeling",
        "summary": "Invertible generative density models that evolve log-probability along Neural ODE trajectories via the instantaneous trace divergence formula.",
        "difficulty": 5,
        "estimated_hours": 2.5,
        "is_frontier": True,
        "satisfaction_status": "satisfied",
        "keywords": ["CNF", "FFJORD", "instantaneous change of variables", "normalizing flow"],
        "resources": [
            {"title": "Neural Ordinary Differential Equations (Chen et al., 2018, arXiv:1806.07366)", "url": "https://arxiv.org/abs/1806.07366", "kind": "paper"},
            {"title": "FFJORD (Grathwohl et al., 2018, arXiv:1810.01367)", "url": "https://arxiv.org/abs/1810.01367", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Discrete normalizing flows must restrict layers to triangular Jacobians (like coupling layers) so $\\log|\\det J|$ is cheap to compute. **Continuous Normalizing Flows (CNFs)** built on [[neural-odes|Neural ODEs]] replace the $O(D^3)$ log-determinant with a linear-cost trace!

### Formal Definition & Core Mechanics
For $z(t)$ evolving under $dz/dt = f_\\theta(z(t), t)$, the **instantaneous change-of-variables theorem** states:
$$\\frac{\\partial \\log p(z(t))}{\\partial t} = -\\operatorname{tr}\\!\\left(\\frac{\\partial f_\\theta(z(t), t)}{\\partial z(t)}\\right)$$
Integrating from $t_0$ to $t_1$ computes exact log-likelihood $\\log p(z(t_1)) = \\log p(z(t_0)) - \\int_{t_0}^{t_1} \\operatorname{tr}(\\partial f_\\theta/\\partial z)\\,dt$ using [[hutchinson-trace-estimator|Hutchinson's trace estimator]] in $O(D)$ per step.

### Concrete Example & Intuition
Because any smooth ODE is automatically invertible by integrating backward in time ($t_1 \\to t_0$), $f_\\theta$ can be an unconstrained MLP or Transformer without specialized coupling masks.

### Pitfalls, Assumptions & Edge Cases
- Training CNFs by maximum likelihood alone requires many ODE solver evaluations per step, which later motivated simulation-free [[flow-matching|Flow Matching]].""",
        "diagnostic_question": "Why does replacing discrete layers with a continuous ODE replace log|det J| with a trace integral, and why does this remove architectural constraints on f_theta?",
    },
    {
        "id": "augmented-neural-odes",
        "title": "Augmented Neural ODEs (ANODE)",
        "domain": "Frontier Research",
        "subdomain": "Continuous-Depth Deep Learning",
        "summary": "Lifting ODE states into extra auxiliary dimensions R^(d+p) so trajectories can bypass each other and represent non-homeomorphic functions.",
        "difficulty": 5,
        "estimated_hours": 2.0,
        "is_frontier": True,
        "satisfaction_status": "satisfied",
        "keywords": ["ANODE", "augmented neural ODE", "homeomorphism", "topology"],
        "resources": [
            {"title": "Augmented Neural ODEs (Dupont et al., 2019, arXiv:1904.01681)", "url": "https://arxiv.org/abs/1904.01681", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
By Picard–Lindelöf uniqueness, trajectories of a [[neural-odes|Neural ODE]] in $\\mathbb{R}^d$ cannot intersect, forcing the learned map $x \\mapsto z(t_1)$ to be a **homeomorphism** (topology-preserving). Thus a 1D Neural ODE cannot even represent $f(x) = -x$ or separate concentric rings!

### Formal Definition & Core Mechanics
**Augmented Neural ODEs** append $p$ zero-initialized auxiliary dimensions $a(t) \\in \\mathbb{R}^p$ to form $z(t) = [h(t), a(t)] \\in \\mathbb{R}^{d+p}$:
$$\\frac{d}{dt}\\begin{bmatrix}h(t)\\\\ a(t)\\end{bmatrix} = f_\\theta\\!\\left(\\begin{bmatrix}h(t)\\\\ a(t)\\end{bmatrix}, t\\right), \\qquad \\begin{bmatrix}h(0)\\\\ a(0)\\end{bmatrix} = \\begin{bmatrix}x\\\\ 0\\end{bmatrix}$$
Trajectories that would collide in $\\mathbb{R}^d$ now curve through the extra $p$ dimensions without intersecting, untangling knotted manifolds.

### Concrete Example & Intuition
To swap $x_1 = -1$ and $x_2 = +1$ on the real line without crossing at $0$, trajectories step out into the 2nd dimension $a(t)$ — one looping above, one looping below — and return to $h(1) = \\pm 1$.

### Pitfalls, Assumptions & Edge Cases
- Adding extra dimensions breaks exact $d \\to d$ invertibility needed for density estimation unless handled carefully.""",
        "diagnostic_question": "Why can't a vanilla Neural ODE in R^d separate concentric spheres, and how does augmenting with zero-initialized dimensions resolve this?",
    },

    # --- 4. GANs ---
    {
        "id": "jensen-shannon-divergence",
        "title": "Jensen–Shannon Divergence",
        "domain": "Mathematics",
        "subdomain": "Information Theory",
        "summary": "A symmetric, finite, smoothed version of KL divergence D_JS(P||Q) = 0.5 D_KL(P||M) + 0.5 D_KL(Q||M) where M = (P + Q)/2.",
        "difficulty": 3,
        "estimated_hours": 1.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["Jensen-Shannon", "JSD", "symmetric divergence", "mixture"],
        "resources": [
            {"title": "Wikipedia: Jensen–Shannon divergence", "url": "https://en.wikipedia.org/wiki/Jensen%E2%80%93Shannon_divergence", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
[[kl-divergence|Kullback–Leibler divergence]] $D_{\\text{KL}}(P \\| Q)$ is asymmetric and blows up to $+\\infty$ whenever $Q(x) = 0$ where $P(x) > 0$. **Jensen–Shannon divergence** symmetrizes and bounds KL by comparing both $P$ and $Q$ to their midpoint mixture $M$.

### Formal Definition & Core Mechanics
Given $M = \\frac{1}{2}(P + Q)$:
$$D_{\\text{JS}}(P \\| Q) = \\frac{1}{2} D_{\\text{KL}}(P \\| M) + \\frac{1}{2} D_{\\text{KL}}(Q \\| M)$$
$D_{\\text{JS}}$ satisfies $0 \\le D_{\\text{JS}}(P \\| Q) \\le \\ln 2$ (in nats), is symmetric, and $\\sqrt{D_{\\text{JS}}(P \\| Q)}$ is a true metric on probability distributions.

### Concrete Example & Intuition
If $P$ and $Q$ have completely disjoint supports, $D_{\\text{KL}}(P \\| Q) = \\infty$, whereas $D_{\\text{JS}}(P \\| Q) = \\ln 2$ everywhere — explaining both why GANs have a finite objective and why JSD saturates with zero gradient on disjoint manifolds.

### Pitfalls, Assumptions & Edge Cases
- Because $D_{\\text{JS}}$ saturates at $\\ln 2$ for non-overlapping supports, its gradient vanishes when $P$ and $Q$ are far apart.""",
        "diagnostic_question": "Why is Jensen-Shannon divergence always bounded by ln(2) even when P and Q have disjoint supports?",
    },
    {
        "id": "non-saturating-gan-loss",
        "title": "Non-Saturating GAN Heuristic Loss",
        "domain": "Machine Learning",
        "subdomain": "Generative Modeling",
        "summary": "Replacing min_G log(1 - D(G(z))) with max_G log D(G(z)) so the generator receives strong gradients early in training when D easily rejects fake samples.",
        "difficulty": 4,
        "estimated_hours": 1.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["non-saturating loss", "vanishing gradients", "GAN training", "Goodfellow"],
        "resources": [
            {"title": "Generative Adversarial Nets (Goodfellow et al., 2014, arXiv:1406.2661)", "url": "https://arxiv.org/abs/1406.2661", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
In the original minimax formulation of [[generative-adversarial-networks|GANs]], early in training $G(z)$ produces obvious noise, so $D(G(z)) \\approx 0$. Near $D = 0$, the curve $\\log(1 - D)$ is almost flat, starving $G$ of gradients!

### Formal Definition & Core Mechanics
Instead of minimizing $\\mathbb{E}_z[\\log(1 - D(G(z)))]$, Goodfellow et al. (2014) proposed maximizing $\\mathbb{E}_z[\\log D(G(z))]$ (equivalently minimizing $-\\log D(G(z))$). This has the **same fixed point** $p_g = p_{\\text{data}}$, but steep slope as $D(G(z)) \\to 0$.

### Concrete Example & Intuition
At $D(G(z)) = 0.01$, $\\frac{d}{dD}\\log(1-D) = -1.01$, whereas $\\frac{d}{dD}(-\\log D) = -100$ — giving $G$ a 100× stronger learning signal when its samples are poor.

### Pitfalls, Assumptions & Edge Cases
- With an optimal $D^*$, the non-saturating loss optimizes $D_{\\text{KL}}(p_g \\| p_{\\text{data}}) - 2 D_{\\text{JS}}(p_{\\text{data}} \\| p_g)$, which can increase variance and encourage mode dropping.""",
        "diagnostic_question": "Why does min_G log(1 - D(G(z))) suffer from vanishing gradients early in GAN training, and how does max_G log D(G(z)) fix it?",
    },
    {
        "id": "wasserstein-gan-gradient-penalty",
        "title": "Wasserstein GAN & Gradient Penalty (WGAN-GP)",
        "domain": "Frontier Research",
        "subdomain": "Generative Modeling",
        "summary": "Training a 1-Lipschitz critic under Kantorovich-Rubinstein duality with an interpolated gradient-norm penalty (||grad D(x_hat)||_2 - 1)^2.",
        "difficulty": 5,
        "estimated_hours": 2.5,
        "is_frontier": True,
        "satisfaction_status": "satisfied",
        "keywords": ["WGAN", "WGAN-GP", "Lipschitz", "gradient penalty", "Wasserstein"],
        "resources": [
            {"title": "Wasserstein GAN (Arjovsky et al., 2017, arXiv:1701.07875)", "url": "https://arxiv.org/abs/1701.07875", "kind": "paper"},
            {"title": "Improved Training of Wasserstein GANs (Gulrajani et al., 2017, arXiv:1704.00028)", "url": "https://arxiv.org/abs/1704.00028", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Even with the [[non-saturating-gan-loss|non-saturating heuristic]], [[generative-adversarial-networks|GANs]] suffer from unstable training when $p_{\\text{data}}$ and $p_g$ lie on disjoint low-dimensional manifolds. Replacing Jensen–Shannon with [[kantorovich-optimal-transport|Wasserstein-1 distance]] yields smooth gradients everywhere.

### Formal Definition & Core Mechanics
By [[kantorovich-rubinstein-duality|Kantorovich–Rubinstein duality]], $W_1(p_{\\text{data}}, p_g) = \\sup_{\\|f\\|_L \\le 1} \\mathbb{E}_{p_{\\text{data}}}[f(x)] - \\mathbb{E}_{p_g}[f(x)]$. **WGAN-GP** enforces the 1-Lipschitz constraint on critic $D$ by penalizing gradients along straight-line interpolations $\\hat{x} = \\epsilon x + (1-\\epsilon)\\tilde{x}$:
$$\\mathcal{L}_{\\text{WGAN-GP}} = \\mathbb{E}_{\\tilde{x}}[D(\\tilde{x})] - \\mathbb{E}_{x}[D(x)] + \\lambda\\,\\mathbb{E}_{\\hat{x}}\\left[\\left(\\|\\nabla_{\\hat{x}} D(\\hat{x})\\|_2 - 1\\right)^2\\right]$$

### Concrete Example & Intuition
Unlike JS-GANs where discriminator loss saturates near 0, WGAN-GP critic loss correlates directly with visual sample quality and prevents mode collapse across diverse architectures.

### Pitfalls, Assumptions & Edge Cases
- Batch Normalization in the critic breaks the per-sample gradient penalty $\\nabla_{\\hat{x}} D(\\hat{x})$ by coupling batch elements; LayerNorm or Spectral Normalization is used instead.""",
        "diagnostic_question": "Why does WGAN-GP penalize ||grad D(x_hat)||_2 toward 1 on interpolated points, and why is BatchNorm incompatible with the WGAN-GP critic?",
    },

    # --- 5. Sinkhorn Optimal Transport ---
    {
        "id": "kantorovich-rubinstein-duality",
        "title": "Kantorovich–Rubinstein Duality",
        "domain": "Mathematics",
        "subdomain": "Optimal Transport",
        "summary": "Dual theorem equating the Wasserstein-1 earth-mover cost to the supremum of E_mu[f] - E_nu[f] over all 1-Lipschitz potential functions f.",
        "difficulty": 4,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["Kantorovich-Rubinstein", "Lipschitz potential", "Wasserstein dual", "c-transform"],
        "resources": [
            {"title": "Wikipedia: Wasserstein metric", "url": "https://en.wikipedia.org/wiki/Wasserstein_metric", "kind": "wiki"},
            {"title": "Optimal Transport: Old and New (Villani, 2009)", "url": "https://link.springer.com/book/10.1007/978-3-540-71050-9", "kind": "textbook"},
        ],
        "learning_material": """### Motivation & Problem Statement
Solving the primal [[kantorovich-optimal-transport|Kantorovich Optimal Transport]] problem directly requires optimizing over an $n \\times n$ coupling matrix $\\pi(x, y)$, which is intractable in continuous high-dimensional spaces. **Kantorovich–Rubinstein duality** reduces the $2d$-dimensional coupling to a single $d$-dimensional potential function $f$.

### Formal Definition & Core Mechanics
For $p = 1$ with metric cost $c(x, y) = d(x, y)$, strong linear-programming duality gives:
$$W_1(\\mu, \\nu) = \\inf_{\\pi \\in \\Pi(\\mu, \\nu)} \\mathbb{E}_{(x,y)\\sim\\pi}[d(x,y)] = \\sup_{\\|f\\|_L \\le 1} \\left( \\mathbb{E}_{x\\sim\\mu}[f(x)] - \\mathbb{E}_{y\\sim\\nu}[f(y)] \\right)$$
where $\\|f\\|_L \\le 1$ means $|f(x) - f(y)| \\le d(x, y)$ for all $x, y$.

### Concrete Example & Intuition
Think of $f(x)$ as a pricing schedule for dirt at location $x$: no mover will transport dirt from $x$ to $y$ if the price gap $f(y) - f(x)$ exceeds the transport cost $d(x, y)$.

### Pitfalls, Assumptions & Edge Cases
- The 1-Lipschitz form holds specifically for $p=1$ metric costs; general costs $c(x, y)$ require the $c$-concave dual $\\phi(x) + \\psi(y) \\le c(x, y)$.""",
        "diagnostic_question": "How does Kantorovich-Rubinstein duality reduce the Wasserstein-1 problem from a coupling over X x X to a single function over X?",
    },
    {
        "id": "gibbs-kernel-matrix-scaling",
        "title": "Gibbs Kernel & Bregman Matrix Scaling",
        "domain": "Mathematics",
        "subdomain": "Convex Optimization & Linear Algebra",
        "summary": "Projecting a positive Gibbs kernel K = exp(-C/epsilon) onto row/column marginal constraints via alternating diagonal scalings.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["matrix scaling", "Bregman projections", "Gibbs kernel", "Sinkhorn-Knopp"],
        "resources": [
            {"title": "Iterative Bregman Projections for Regularized Transportation Problems (Benamou et al., 2015)", "url": "https://arxiv.org/abs/1412.5154", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Solving entropic [[kantorovich-optimal-transport|Optimal Transport]] means finding a matrix $P \\ge 0$ with prescribed row sums $a$ and column sums $b$ that minimizes KL divergence to the **Gibbs kernel** $K_{ij} = e^{-C_{ij}/\\varepsilon}$. **Bregman matrix scaling** solves this with alternating row/column normalizations.

### Formal Definition & Core Mechanics
Since $\\langle C, P \\rangle - \\varepsilon H(P) = \\varepsilon\\, D_{\\text{KL}}(P \\| K) + \\text{const}$, the solution is the KL-projection of $K$ onto $\\Pi(a, b) = \\mathcal{C}_1 \\cap \\mathcal{C}_2$ (row-sum and column-sum affine subspaces). Alternating KL projections yield $P^{(k)} = \\operatorname{diag}(u^{(k)}) K \\operatorname{diag}(v^{(k)})$:
$$u^{(k+1)} = \\frac{a}{K v^{(k)}}, \\qquad v^{(k+1)} = \\frac{b}{K^\\top u^{(k+1)}}$$

### Concrete Example & Intuition
Alternating row and column rescaling converges linearly in the Hilbert projective metric, turning a constrained convex program into a tight loop of vector divisions and matrix-vector products.

### Pitfalls, Assumptions & Edge Cases
- When entries of $C_{ij}/\\varepsilon$ exceed $\\sim 80$, $K_{ij}$ underflows to $0$ in `FP32`, requiring log-domain stabilization.""",
        "diagnostic_question": "Why are Sinkhorn iterations equivalent to alternating Bregman (KL) projections onto row and column marginal constraints?",
    },

    # --- 6. Compressed Sensing ---
    {
        "id": "mutual-coherence-incoherence",
        "title": "Mutual Coherence & Basis Incoherence",
        "domain": "Mathematics",
        "subdomain": "Signal Processing",
        "summary": "Measuring the maximum correlation between sensing waveforms and sparsity basis atoms, governing how few measurements suffice for sparse recovery.",
        "difficulty": 3,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["mutual coherence", "incoherence", "Welch bound", "Fourier-spike"],
        "resources": [
            {"title": "Wikipedia: Mutual coherence (linear algebra)", "url": "https://en.wikipedia.org/wiki/Mutual_coherence_(linear_algebra)", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
If a sensing matrix $\\Phi$ aligns closely with the basis $\\Psi$ in which a signal is sparse, random undersampling misses spikes completely. **Mutual coherence** quantifies how spread out sensing waveforms are in the sparsity basis using [[orthogonal-projection|inner products]].

### Formal Definition & Core Mechanics
For orthonormal $n \\times n$ bases $\\Phi$ (sensing) and $\\Psi$ (sparsity), the **mutual coherence** is:
$$\\mu(\\Phi, \\Psi) = \\sqrt{n}\\, \\max_{1 \\le i, j \\le n} |\\langle \\phi_i, \\psi_j \\rangle| \\in [1, \\sqrt{n}]$$
Maximum incoherence occurs at $\\mu = 1$ (e.g. Fourier waves vs. Dirac spikes), while identical bases have $\\mu = \\sqrt{n}$.

### Concrete Example & Intuition
A Dirac spike in time has a completely flat Fourier spectrum ($|e^{-i\\omega t}| = 1$), so any $m$ random frequency measurements capture energy from *every* time point equally ($\\mu = 1$), enabling MRI acceleration.

### Pitfalls, Assumptions & Edge Cases
- Coherence-based recovery bounds ($k < \\frac{1}{2}(1 + 1/\\mu)$) are quadratic ($m = O(k^2)$), whereas probabilistic RIP improves this to $m = O(k\\log(n/k))$.""",
        "diagnostic_question": "Why are the time (Dirac spike) and frequency (Fourier) bases maximally incoherent with mu = 1?",
    },
    {
        "id": "null-space-property-l1",
        "title": "Null Space Property (NSP) for L1 Recovery",
        "domain": "Mathematics",
        "subdomain": "High-Dimensional Geometry",
        "summary": "Necessary and sufficient condition on ker(Phi) guaranteeing that L1 minimization uniquely recovers every k-sparse vector.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["Null Space Property", "NSP", "L1 recovery", "Basis Pursuit"],
        "resources": [
            {"title": "A Mathematical Introduction to Compressive Sensing (Foucart & Rauhut, 2013)", "url": "https://link.springer.com/book/10.1007/978-0-8176-4948-7", "kind": "textbook"},
        ],
        "learning_material": """### Motivation & Problem Statement
While the [[restricted-isometry-property|Restricted Isometry Property (RIP)]] is sufficient for sparse recovery, it is not necessary. The **Null Space Property (NSP)** characterizes *exactly* when $\\ell_1$ minimization succeeds on all $k$-sparse vectors.

### Formal Definition & Core Mechanics
A matrix $\\Phi \\in \\mathbb{R}^{m \\times n}$ satisfies the **Null Space Property of order $k$** if for every non-zero $v \\in \\ker(\\Phi) \\setminus \\{0\\}$ and every index set $S$ with $|S| \\le k$:
$$\\|v_S\\|_1 < \\|v_{S^c}\\|_1$$
Intuitively, no null-space perturbation $v$ can concentrate more $\\ell_1$ mass on $k$ coordinates than on the remaining $n - k$ coordinates, so adding $v$ to a $k$-sparse $x^*$ strictly increases $\\|x^* + v\\|_1$.

### Concrete Example & Intuition
Suppose $x^*$ is supported on $S$. Any other solution to $\\Phi x = \\Phi x^*$ has the form $x^* + v$ with $v \\in \\ker(\\Phi)$, and by triangle inequality $\\|x^* + v\\|_1 \\ge \\|x^*\\|_1 - \\|v_S\\|_1 + \\|v_{S^c}\\|_1 > \\|x^*\\|_1$.

### Pitfalls, Assumptions & Edge Cases
- Like RIP, verifying NSP directly for a given matrix is co-NP-hard.""",
        "diagnostic_question": "Prove in two lines why ||v_S||_1 < ||v_{S^c}||_1 for all v in ker(Phi) implies x* is the unique L1 minimizer.",
    },

    # --- 7. PageRank ---
    {
        "id": "power-iteration-spectral-gap",
        "title": "Power Iteration & Spectral Gap Convergence",
        "domain": "Mathematics",
        "subdomain": "Numerical Linear Algebra",
        "summary": "Computing the dominant eigenvector of a matrix via repeated multiplication v^(k+1) = A v^(k) / ||A v^(k)||, converging at rate O(|lambda_2 / lambda_1|^k).",
        "difficulty": 3,
        "estimated_hours": 1.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["power iteration", "spectral gap", "dominant eigenvector", "sparse matrix"],
        "resources": [
            {"title": "Wikipedia: Power iteration", "url": "https://en.wikipedia.org/wiki/Power_iteration", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
For billion-node matrices like the web graph, $O(N^3)$ [[eigenvalues|eigendecomposition]] is impossible. **Power iteration** extracts the leading eigenvector using only sparse matrix-vector products in $O(\\text{nnz}(A))$ per step.

### Formal Definition & Core Mechanics
Expanding initial vector $v^{(0)} = \\sum_{i=1}^N c_i u_i$ in eigenbasis $u_i$ with $|\\lambda_1| > |\\lambda_2| \\ge \\dots$:
$$A^k v^{(0)} = \\lambda_1^k \\left( c_1 u_1 + \\sum_{i=2}^N c_i \\left(\\frac{\\lambda_i}{\\lambda_1}\\right)^k u_i \\right)$$
Normalizing at each step converges to $u_1$ geometrically with error $O(|\\lambda_2 / \\lambda_1|^k)$, governed by the **spectral gap** $1 - |\\lambda_2 / \\lambda_1|$.

### Concrete Example & Intuition
If $|\\lambda_2 / \\lambda_1| = 0.85$ (as in PageRank), $0.85^{50} \\approx 3 \\times 10^{-4}$, so 50 sparse multiplies give 3–4 digits of accuracy even on a 10-billion-node graph.

### Pitfalls, Assumptions & Edge Cases
- Fails if $c_1 = 0$ (orthogonal to $u_1$) or if $|\\lambda_1| = |\\lambda_2|$ (non-unique dominant magnitude).""",
        "diagnostic_question": "What determines the exponential convergence rate of power iteration, and why is it ideal for huge sparse graphs?",
    },
    {
        "id": "dangling-nodes-teleportation-damping",
        "title": "Dangling Nodes & Teleportation Damping",
        "domain": "Computer Science",
        "subdomain": "Graph Algorithms & Web Search",
        "summary": "Resolving zero-outdegree sink nodes and disconnected components in directed web graphs by mixing in uniform random teleportation with weight 1 - alpha.",
        "difficulty": 4,
        "estimated_hours": 1.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["dangling nodes", "spider traps", "teleportation", "damping factor"],
        "resources": [
            {"title": "The Anatomy of a Large-Scale Hypertextual Web Search Engine (Brin & Page, 1998)", "url": "http://infolab.stanford.edu/pub/papers/google.pdf", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Real web graphs violate the irreducibility and aperiodicity assumptions of [[perron-frobenius-markov-chains|Perron–Frobenius]] in two ways: **dangling nodes** (pages with zero out-links, like PDFs) leak probability mass, and **spider traps** (closed cycles) hoard all rank.

### Formal Definition & Core Mechanics
1. **Dangling fix:** Replace every zero row in $P$ with $\\frac{1}{N}\\mathbf{1}^\\top$ (forming stochastic matrix $\\bar{P} = P + d \\cdot \\frac{1}{N}\\mathbf{1}^\\top$ where $d_i \\in \\{0, 1\\}$ flags dangling nodes).
2. **Teleportation:** Mix $\\bar{P}$ with uniform jumps: $G = \\alpha \\bar{P} + (1 - \\alpha)\\frac{1}{N}\\mathbf{1}\\mathbf{1}^\\top$.
Because $G_{ij} > 0$, the chain is irreducible and primitive, with spectral gap $\\ge 1 - \\alpha$.

### Concrete Example & Intuition
With $\\alpha = 0.85$, roughly 1 in every 6.7 clicks the random surfer opens a random page instead of following an out-link, escaping any dead end or rank-hoarding cycle.

### Pitfalls, Assumptions & Edge Cases
- Never materialize the dense $N \\times N$ rank-1 matrix $\\frac{1}{N}\\mathbf{1}\\mathbf{1}^\\top$; compute $\\pi^{(t+1)} = \\alpha \\pi^{(t)} P + \\left(\\alpha (\\pi^{(t)} \\cdot d) + (1 - \\alpha)\\right)\\frac{1}{N}\\mathbf{1}^\\top$ in $O(|E|)$ time.""",
        "diagnostic_question": "How do you compute a Google matrix multiplication pi * G in O(|E|) sparse time without materializing the dense N x N teleportation matrix?",
    },

    # --- 8. CLIP ---
    {
        "id": "cosine-similarity-temperature-scaling",
        "title": "Cosine Similarity & Learnable Temperature Scaling",
        "domain": "Machine Learning",
        "subdomain": "Representation Learning",
        "summary": "Restricting embeddings to the unit hypersphere via L2 normalization and scaling dot-product logits by a learnable inverse temperature exp(t).",
        "difficulty": 3,
        "estimated_hours": 1.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["cosine similarity", "L2 normalization", "temperature scaling", "hypersphere"],
        "resources": [
            {"title": "Wikipedia: Cosine similarity", "url": "https://en.wikipedia.org/wiki/Cosine_similarity", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Unnormalized [[dot-product|dot products]] $u^\\top v$ can inflate logits trivially by growing vector norms $\\|u\\|, \\|v\\| \\to \\infty$, causing softmax saturation. **L2-normalized cosine similarity** paired with **temperature scaling** decouples angular alignment from logit sharpness.

### Formal Definition & Core Mechanics
Project embeddings onto the unit hypersphere $\\hat{u} = u / \\|u\\|_2, \\hat{v} = v / \\|v\\|_2$, and compute scaled logits:
$$s(u, v) = \\frac{\\hat{u}^\\top \\hat{v}}{\\tau} = \\exp(t)\\, (\\hat{u}^\\top \\hat{v})$$
where $t = \\log(1/\\tau)$ is learned directly via [[gradient|gradient]] updates (clamped in CLIP to $\\exp(t) \\le 100$ for stability).

### Concrete Example & Intuition
Since $\\hat{u}^\\top \\hat{v} \\in [-1, 1]$, without temperature ($\\tau = 1$), a batch cross-entropy cannot reach near-zero loss even on perfect alignments ($e^1 / (e^1 + 1000 e^0) \\ll 1$). Scaling by $1/\\tau \\approx 14\\text{–}100$ sharpens the softmax cleanly.

### Pitfalls, Assumptions & Edge Cases
- Unclamped learnable temperature can diverge to $\\tau \\to 0$, causing `FP16` overflow and spiky gradients.""",
        "diagnostic_question": "Why does contrastive learning need a small temperature tau < 1 when using L2-normalized cosine similarities?",
    },
    {
        "id": "vision-transformer-patch-embeddings",
        "title": "Vision Transformer (ViT) Patch Embeddings",
        "domain": "Machine Learning",
        "subdomain": "Computer Vision & Transformers",
        "summary": "Tokenizing 2D images into a sequence of flattened P x P linear patch projections with learnable positional embeddings for standard Transformer encoders.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["ViT", "Vision Transformer", "patch embedding", "Dosovitskiy"],
        "resources": [
            {"title": "An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale (Dosovitskiy et al., 2020, arXiv:2010.11929)", "url": "https://arxiv.org/abs/2010.11929", "kind": "paper"},
            {"title": "Wikipedia: Vision transformer", "url": "https://en.wikipedia.org/wiki/Vision_transformer", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Applying [[transformer-architecture|Transformer]] self-attention directly to every pixel of a $224 \\times 224$ image ($N = 50{,}176$ tokens) is quadratic and prohibitive. **Vision Transformers (ViT)** group pixels into non-overlapping $P \\times P$ patches as visual "words."

### Formal Definition & Core Mechanics
Reshape image $x \\in \\mathbb{R}^{H \\times W \\times C}$ into $N = HW/P^2$ flattened patches $x_p \\in \\mathbb{R}^{P^2 C}$, project each linearly into $D$ dimensions with a `[CLS]` token and learned 1D positional embeddings $E_{\\text{pos}}$:
$$z_0 = [x_{\\text{class}};\\, x_p^1 E;\\, x_p^2 E;\\, \\dots;\\, x_p^N E] + E_{\\text{pos}}$$

### Concrete Example & Intuition
For a $224 \\times 224$ image with patch size $P = 16$, there are only $14 \\times 14 = 196$ patch tokens — well within standard LLM sequence lengths, allowing identical Transformer codebases for vision and text (as in CLIP).

### Pitfalls, Assumptions & Edge Cases
- ViT lacks the translation equivariance and locality inductive bias of CNNs, so it underperforms ResNets on small datasets unless pre-trained at scale or strongly regularized.""",
        "diagnostic_question": "How does ViT reduce the quadratic attention cost of 224x224 images to a 196-token sequence, and why does it need more data than CNNs?",
    },

    # --- 9. AlphaZero ---
    {
        "id": "ucb1-multi-armed-bandits",
        "title": "UCB1 & Multi-Armed Bandits",
        "domain": "Machine Learning",
        "subdomain": "Reinforcement Learning",
        "summary": "Upper Confidence Bound algorithm balancing exploitation of empirical mean rewards with optimistic sqrt(2 ln N / n_a) exploration bonuses.",
        "difficulty": 3,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["UCB1", "multi-armed bandit", "regret", "exploration-exploitation"],
        "resources": [
            {"title": "Finite-time Analysis of the Multiarmed Bandit Problem (Auer et al., 2002)", "url": "https://link.springer.com/article/10.1023/A:1013689704352", "kind": "paper"},
            {"title": "Wikipedia: Multi-armed bandit", "url": "https://en.wikipedia.org/wiki/Multi-armed_bandit", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Choosing between actions with unknown stochastic rewards requires balancing **exploitation** (picking the best-known arm) and **exploration** (testing under-sampled arms). Using [[expectation-variance|concentration bounds]], **UCB1** achieves logarithmic regret $O(\\log T)$.

### Formal Definition & Core Mechanics
At round $t$, pull the arm maximizing its empirical mean $\\bar{X}_a$ plus an upper confidence radius derived from Hoeffding's inequality:
$$a_t = \\arg\\max_a \\left( \\bar{X}_a + c \\sqrt{\\frac{\\ln t}{n_a}} \\right)$$
Under-visited arms ($n_a$ small) have wide confidence intervals and get explored optimistically; bad arms stop being pulled once their upper bound falls below the optimal arm's mean.

### Concrete Example & Intuition
In **UCT / MCTS**, each tree node is treated as a multi-armed bandit whose arms are legal child moves, forming the direct foundation for [[tree-search-mcts|Monte Carlo Tree Search]].

### Pitfalls, Assumptions & Edge Cases
- Standard UCB1 assumes stationary reward distributions; in tree search, child value estimates drift as deeper subtrees are explored.""",
        "diagnostic_question": "What does the sqrt(ln t / n_a) term in UCB1 represent statistically, and how does it guarantee sublinear O(log T) regret?",
    },
    {
        "id": "dirichlet-root-exploration-noise",
        "title": "Dirichlet Root Noise in Self-Play MCTS",
        "domain": "Machine Learning",
        "subdomain": "Reinforcement Learning & Search",
        "summary": "Mixing symmetric Dirichlet(alpha) noise into root prior probabilities P(s_0, a) during self-play to ensure diverse openings and prevent policy collapse.",
        "difficulty": 4,
        "estimated_hours": 1.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["Dirichlet noise", "self-play", "AlphaZero", "root exploration"],
        "resources": [
            {"title": "Mastering the Game of Go without Human Knowledge (Silver et al., 2017, Nature)", "url": "https://www.nature.com/articles/nature24270", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
In [[puct-policy-value-search|PUCT search]], exploration is scaled by the neural prior $P(s, a)$. During pure self-play, if $P(s_0, a)$ assigns near-zero probability to a strong move early in training, PUCT will never visit it and the policy collapses onto a narrow loop.

### Formal Definition & Core Mechanics
At the root state $s_0$ of each self-play search, AlphaZero mixes the network prior $p_a$ with a sample $\\eta \\sim \\operatorname{Dir}(\\alpha)$:
$$P(s_0, a) = (1 - \\varepsilon)\\, p_a + \\varepsilon\\, \\eta_a, \\qquad \\varepsilon = 0.25$$
The concentration $\\alpha$ is scaled inversely with average legal moves ($\alpha = 0.03$ for Go, $0.3$ for Chess) so occasional spikes promote rare moves.

### Concrete Example & Intuition
If a move starts with $p_a = 0.001$, adding $0.25 \\eta_a$ can bump its root prior to $0.15$ for that game, letting MCTS discover if it is actually a winning gambit.

### Pitfalls, Assumptions & Edge Cases
- Dirichlet noise is only added during **training self-play**; it is disabled during evaluation/tournament play.""",
        "diagnostic_question": "Why is Dirichlet noise injected only at the root node during AlphaZero self-play, and how is alpha scaled across games like Chess vs. Go?",
    },

    # --- 10. Hawking Radiation & Black Hole Thermodynamics ---
    {
        "id": "kruskal-szekeres-causal-structure",
        "title": "Kruskal–Szekeres Coordinates & Penrose Causal Diagrams",
        "domain": "Astrophysics & Cosmology",
        "subdomain": "General Relativity",
        "summary": "Maximal analytic extension of Schwarzschild spacetime that removes the coordinate singularity at r = r_s and reveals the global causal horizon structure.",
        "difficulty": 4,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["Kruskal-Szekeres", "Penrose diagram", "causal structure", "event horizon"],
        "resources": [
            {"title": "Wikipedia: Kruskal–Szekeres coordinates", "url": "https://en.wikipedia.org/wiki/Kruskal%E2%80%93Szekeres_coordinates", "kind": "wiki"},
            {"title": "Wikipedia: Penrose diagram", "url": "https://en.wikipedia.org/wiki/Penrose_diagram", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
In [[schwarzschild-event-horizons|Schwarzschild coordinates]], $g_{rr} = (1 - r_s/r)^{-1}$ blows up at $r = r_s$, making it look like spacetime breaks there and hiding what happens inside the horizon. **Kruskal–Szekeres coordinates** analytically continue spacetime smoothly across $r = r_s$.

### Formal Definition & Core Mechanics
Transforming $(t, r)$ via tortoise coordinate $r_* = r + r_s \\ln|r/r_s - 1|$ into null-aligned $(U, V)$ makes the metric regular everywhere except $r = 0$:
$$ds^2 = \\frac{4 r_s^3}{r} e^{-r/r_s} (-dT^2 + dX^2) + r^2\\,d\\Omega^2$$
Radial light rays travel at $45^\\circ$ everywhere, and the event horizon $r = r_s$ is simply the null diagonal $T = \\pm X$. Conformal compactification yields **Penrose diagrams** showing $\\mathscr{I}^-$ and $\\mathscr{I}^+$.

### Concrete Example & Intuition
On a Kruskal/Penrose diagram, it is immediately visual that once a worldline crosses $T = X$ into region II ($r < r_s$), every future light cone tilts toward $r = 0$ — escaping to infinity would require moving faster than $45^\\circ$ (faster than light).

### Pitfalls, Assumptions & Edge Cases
- The maximal vacuum extension includes a mathematical "white hole" and second universe that do not exist in a real star collapsing into a black hole.""",
        "diagnostic_question": "How do Kruskal-Szekeres coordinates prove that r = r_s is a regular null surface rather than a physical singularity?",
    },
    {
        "id": "bogoliubov-transformations-qft",
        "title": "Bogoliubov Transformations in Curved Spacetime QFT",
        "domain": "Physics",
        "subdomain": "Quantum Field Theory",
        "summary": "Linear mixing of creation and annihilation operators between two different vacuum mode decompositions, causing particle creation in curved or accelerating frames.",
        "difficulty": 4,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["Bogoliubov transformation", "particle creation", "QFT in curved spacetime", "vacuum"],
        "resources": [
            {"title": "Wikipedia: Bogoliubov transformation", "url": "https://en.wikipedia.org/wiki/Bogoliubov_transformation", "kind": "wiki"},
            {"title": "Particle Creation by Black Holes (Hawking, 1975)", "url": "https://link.springer.com/article/10.1007/BF02345020", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
In flat Minkowski spacetime, Poincaré symmetry picks out a unique vacuum state $|0\\rangle$ with zero particles. In curved or dynamic spacetimes (evolving via [[quantum-propagators-action|quantum field propagators]]), there is no unique time coordinate, so an "in" vacuum contains particles according to an "out" observer!

### Formal Definition & Core Mechanics
Expanding a quantum field in two complete orthonormal mode bases $\\{u_i\\}$ (past) and $\\{v_j\\}$ (future) relates their annihilation operators by a **Bogoliubov transformation**:
$$b_j = \\sum_i \\left( \\alpha_{ji}^* a_i - \\beta_{ji}^* a_i^\\dagger \\right), \\qquad |\\alpha|^2 - |\\beta|^2 = 1$$
When $\\beta_{ji} \\ne 0$ (positive frequencies mix with negative frequencies), the past vacuum $|0_{\\text{in}}\\rangle$ has non-zero expected future particle number:
$$\\langle 0_{\\text{in}} | b_j^\\dagger b_j | 0_{\\text{in}} \\rangle = \\sum_i |\\beta_{ji}|^2 > 0$$

### Concrete Example & Intuition
As collapsing matter forms a horizon, outgoing modes experience exponential gravitational redshift ($\\omega_{\\text{in}} \\gg \\omega_{\\text{out}}$), producing $|\\beta_{\\omega\\omega'}|^2 \\propto (e^{2\\pi\\omega/\\kappa} - 1)^{-1}$ — an exact Planck thermal spectrum!

### Pitfalls, Assumptions & Edge Cases
- Particle number is observer-dependent in curved spacetime; only local stress-energy expectation values $\\langle T_{\\mu\\nu} \\rangle$ are coordinate-invariant.""",
        "diagnostic_question": "Why does a non-zero Bogoliubov coefficient beta_{ji} imply that the 'in' vacuum state contains particles for an 'out' observer?",
    },
    {
        "id": "black-hole-information-paradox",
        "title": "Black Hole Information Paradox & Page Curve",
        "domain": "Frontier Research",
        "subdomain": "Quantum Gravity",
        "summary": "Apparent conflict between unitary quantum mechanics and pure thermal Hawking evaporation, and the Page curve of entanglement entropy.",
        "difficulty": 5,
        "estimated_hours": 3.0,
        "is_frontier": True,
        "satisfaction_status": "satisfied",
        "keywords": ["information paradox", "Page curve", "unitarity", "quantum extremal surfaces"],
        "resources": [
            {"title": "Wikipedia: Black hole information paradox", "url": "https://en.wikipedia.org/wiki/Black_hole_information_paradox", "kind": "wiki"},
            {"title": "Information in Black Hole Radiation (Page, 1993, arXiv:hep-th/9306083)", "url": "https://arxiv.org/abs/hep-th/9306083", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
If a pure quantum state collapses into a black hole and evaporates completely into featureless thermal [[hawking-radiation-bekenstein-entropy|Hawking radiation]], a pure state evolves into a mixed thermal state — violating **unitarity** of quantum mechanics!

### Formal Definition & Core Mechanics
Don Page (1993) showed that if evaporation is unitary, the entanglement entropy $S(R)$ of the outgoing radiation $R$ must follow the **Page curve**: rising with Bekenstein–Hawking entropy until the **Page time** (halfway through evaporation), then turning over and dropping back to $0$ as final radiation purifies early radiation.

### Concrete Example & Intuition
Hawking's semiclassical calculation gives $S(R)$ rising monotonically forever because it misses subtle non-perturbative correlations (recently recovered in toy AdS/CFT models via **quantum extremal islands**).

### Pitfalls, Assumptions & Edge Cases
- No local semiclassical experiment outside the horizon can detect unitarity until after the Page time, when more than half the black hole's entropy has been radiated.""",
        "diagnostic_question": "What does the Page curve predict for the entanglement entropy of Hawking radiation over a black hole's lifetime, and why does Hawking's semiclassical calculation disagree?",
    },
]

MINED_LANDMARK_EDGES: list[tuple[str, str, str, str]] = [
    # 1. LoRA & QLoRA
    ("regularization", "intrinsic-dimensionality-fine-tuning", "required", "Subspace constraints act as implicit regularization during pretrained model adaptation"),
    ("intrinsic-dimensionality-fine-tuning", "lora-low-rank-adaptation", "required", "Low intrinsic fine-tuning dimension motivates parameterizing Delta W as rank-r B A"),
    ("regularization", "blockwise-absmax-quantization", "required", "Weight magnitude distributions determine outlier clipping and block size"),
    ("blockwise-absmax-quantization", "normalfloat-nf4-quantization", "required", "NF4 applies quantile bins inside blockwise absmax-normalized intervals"),
    ("blockwise-absmax-quantization", "double-quantization", "required", "Double quantization compresses the FP32 blockwise scaling constants into FP8"),
    ("normalfloat-nf4-quantization", "qlora-quantized-adaptation", "required", "QLoRA stores frozen Transformer weights in 4-bit NormalFloat"),
    ("double-quantization", "qlora-quantized-adaptation", "required", "QLoRA uses double quantization to cut scale metadata to 0.127 bits/param"),
    ("adam-optimizer", "unified-memory-paged-optimizers", "required", "Paged optimizers allocate Adam momentum and variance states in unified memory"),
    ("unified-memory-paged-optimizers", "qlora-quantized-adaptation", "required", "QLoRA prevents OOM spikes by paging Adam states between GPU HBM and CPU RAM"),

    # 2. GCN / Spectral Graph Convolutions
    ("graph-laplacian-spectral-theory", "chebyshev-polynomials-graph-filters", "required", "Chebyshev filters expand spectral functions of the rescaled Graph Laplacian"),
    ("chebyshev-polynomials-graph-filters", "renormalization-trick-self-loops", "required", "Truncating Chebyshev filters at K=1 motivates stabilizing eigenvalues via self-loops"),
    ("renormalization-trick-self-loops", "spectral-graph-convolutions", "required", "GCN uses the renormalized self-loop operator D_tilde^-1/2 A_tilde D_tilde^-1/2"),
    ("spectral-graph-convolutions", "gnn-over-smoothing", "required", "Stacking GCN layers repeatedly smooths node features toward the stationary subspace"),
    ("message-passing-gnns", "gnn-over-smoothing", "required", "Deep neighborhood aggregation collapses Dirichlet energy across connected components"),

    # 3. Neural ODEs
    ("odes", "runge-kutta-adaptive-solvers", "required", "Dormand-Prince RK45 numerically integrates initial-value ODEs with adaptive step sizes"),
    ("runge-kutta-adaptive-solvers", "adjoint-sensitivity-method", "required", "Adjoint sensitivity runs adaptive ODE solvers backward to accumulate parameter gradients"),
    ("jacobian-matrix", "hutchinson-trace-estimator", "required", "Hutchinson probes estimate Jacobian traces via O(1) vector-Jacobian products"),
    ("central-limit-theorem", "hutchinson-trace-estimator", "recommended", "Monte Carlo averaging over Rademacher probes reduces trace variance"),
    ("neural-odes", "continuous-normalizing-flows", "required", "CNFs evolve probability densities along Neural ODE trajectories"),
    ("hutchinson-trace-estimator", "continuous-normalizing-flows", "required", "FFJORD/CNFs estimate instantaneous log-density divergence in O(D) via Hutchinson"),
    ("neural-odes", "augmented-neural-odes", "required", "ANODEs lift Neural ODE states into extra dimensions to overcome homeomorphism limits"),

    # 4. GANs
    ("kl-divergence", "jensen-shannon-divergence", "required", "JSD averages forward and reverse KL divergences to the midpoint mixture M"),
    ("jensen-shannon-divergence", "generative-adversarial-networks", "required", "Optimal GAN discriminators minimize Jensen-Shannon divergence"),
    ("generative-adversarial-networks", "non-saturating-gan-loss", "required", "Non-saturating loss replaces log(1 - D) with -log D to fix vanishing generator gradients"),
    ("non-saturating-gan-loss", "wasserstein-gan-gradient-penalty", "recommended", "WGAN-GP resolves vanishing gradients on disjoint manifolds left by JS-GANs"),
    ("kantorovich-rubinstein-duality", "wasserstein-gan-gradient-penalty", "required", "WGAN-GP optimizes the 1-Lipschitz dual Wasserstein-1 critic"),

    # 5. Sinkhorn Optimal Transport
    ("kantorovich-optimal-transport", "kantorovich-rubinstein-duality", "required", "Kantorovich-Rubinstein duality transforms primal W_1 couplings into 1-Lipschitz potentials"),
    ("kantorovich-optimal-transport", "gibbs-kernel-matrix-scaling", "required", "Entropic OT reduces to KL projection of the Gibbs kernel exp(-C/epsilon)"),
    ("gibbs-kernel-matrix-scaling", "sinkhorn-entropic-optimal-transport", "required", "Sinkhorn distances compute entropic OT via alternating row/column matrix scaling"),

    # 6. Compressed Sensing
    ("orthogonal-projection", "mutual-coherence-incoherence", "required", "Mutual coherence measures maximum inner product between sensing and sparsity bases"),
    ("mutual-coherence-incoherence", "restricted-isometry-property", "required", "Incoherent sensing ensembles satisfy RIP with high probability"),
    ("restricted-isometry-property", "null-space-property-l1", "required", "RIP implies the Null Space Property needed for exact L1 recovery"),
    ("null-space-property-l1", "compressed-sensing-l1-recovery", "required", "NSP is necessary and sufficient for Basis Pursuit L1 sparse recovery"),

    # 7. PageRank
    ("eigenvalues", "power-iteration-spectral-gap", "required", "Power iteration extracts the dominant eigenvector at rate |lambda_2/lambda_1|^k"),
    ("power-iteration-spectral-gap", "pagerank-spectral-centrality", "required", "PageRank solves pi = pi G on billion-node web graphs via sparse power iteration"),
    ("perron-frobenius-markov-chains", "dangling-nodes-teleportation-damping", "required", "Teleportation and sink redistribution restore Perron-Frobenius ergodicity"),
    ("dangling-nodes-teleportation-damping", "pagerank-spectral-centrality", "required", "Google matrix G combines dangling-node handling with alpha=0.85 teleportation"),

    # 8. CLIP
    ("gradient", "cosine-similarity-temperature-scaling", "required", "Learnable log-temperature scales cosine similarity logit sharpness during gradient descent"),
    ("cosine-similarity-temperature-scaling", "infonce-contrastive-learning", "required", "InfoNCE computes temperature-scaled cross-entropy over cosine similarities"),
    ("transformer-architecture", "vision-transformer-patch-embeddings", "required", "ViT applies standard Transformer encoders to sequences of linear image patches"),
    ("vision-transformer-patch-embeddings", "clip-contrastive-multimodal", "required", "CLIP pairs a ViT image encoder with a Transformer text encoder"),

    # 9. AlphaZero
    ("expectation-variance", "ucb1-multi-armed-bandits", "required", "UCB1 bounds arm reward uncertainty using Hoeffding concentration"),
    ("ucb1-multi-armed-bandits", "tree-search-mcts", "required", "MCTS UCT applies UCB1 selection recursively at each tree node"),
    ("puct-policy-value-search", "dirichlet-root-exploration-noise", "required", "Self-play MCTS injects Dirichlet noise into root PUCT priors"),
    ("dirichlet-root-exploration-noise", "alphazero-self-play-rl", "required", "Root Dirichlet noise ensures opening diversity during AlphaZero self-play"),

    # 10. Hawking Radiation & Black Hole Thermodynamics
    ("schwarzschild-event-horizons", "kruskal-szekeres-causal-structure", "required", "Kruskal-Szekeres coordinates analytically extend Schwarzschild spacetime across r = r_s"),
    ("kruskal-szekeres-causal-structure", "hawking-radiation-bekenstein-entropy", "required", "Penrose/Kruskal causal structure defines past/future null infinity for Hawking modes"),
    ("quantum-propagators-action", "bogoliubov-transformations-qft", "required", "Curved-space quantum field expansions mix creation/annihilation modes via Bogoliubov matrices"),
    ("bogoliubov-transformations-qft", "hawking-radiation-bekenstein-entropy", "required", "Horizon redshift yields thermal Bogoliubov coefficients |beta|^2 for Hawking radiation"),
    ("hawking-radiation-bekenstein-entropy", "black-hole-information-paradox", "required", "Thermal Hawking evaporation raises the unitarity conflict resolved by the Page curve"),
]
