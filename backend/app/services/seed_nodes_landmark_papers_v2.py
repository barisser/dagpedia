"""
Batch 2 of 10 Landmark Scientific & AI Papers — deeply mined into 41 atomic concepts.

Strictly obeys all 5 DAGpedia canonical rules:
1. Atomic single-topic granularity (one concept per node, no overloaded titles).
2. Strict acyclicity and zero redundant transitive shortcut edges.
3. Single-step pedagogical continuity (difficulty(target) - difficulty(source) <= 1).
4. Deep prerequisite grounding into existing foundational & intermediate nodes.
5. Substantive 4-section academic wiki material with LaTeX and [[id|Label]] links.

Papers mined:
1. NeRF: Neural Radiance Fields (Mildenhall et al., 2020)
2. 3D Gaussian Splatting (Kerbl et al., 2023)
3. Bell's Theorem & CHSH Inequality (Bell, 1964; CHSH, 1969)
4. A Mathematical Theory of Communication (Shannon, 1948)
5. Byzantine Fault Tolerance & PBFT (Lamport et al., 1982; Castro & Liskov, 1999)
6. Black-Scholes-Merton Option Pricing (Black & Scholes, 1973; Merton, 1973)
7. CRISPR-Cas9 Programmable Genome Editing (Jinek, Charpentier, Doudna et al., 2012)
8. Dropout & Batch Normalization (Srivastava et al., 2014; Ioffe & Szegedy, 2015)
9. MapReduce Distributed Dataflow (Dean & Ghemawat, 2004)
10. Causal Inference & Pearl's Do-Calculus (Pearl, 1995 / 2009)
"""

LANDMARK_PAPERS_V2_NODES: list[dict] = [
    # =========================================================================
    # 1. NeRF (Mildenhall et al., 2020)
    # =========================================================================
    {
        "id": "fourier-positional-encoding",
        "title": "Fourier Feature Positional Encoding",
        "domain": "Machine Learning",
        "subdomain": "Implicit Neural Representations",
        "summary": "Lifting low-dimensional coordinates p into high-frequency sinusoids gamma(p) = [sin(2^k pi p), cos(2^k pi p)] to overcome MLP spectral bias.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["Fourier features", "positional encoding", "spectral bias", "NeRF", "NTK"],
        "resources": [
            {"title": "Fourier Features Let Networks Learn High Frequency Functions in Low Dimensional Domains (Tancik et al., 2020, arXiv:2006.10739)", "url": "https://arxiv.org/abs/2006.10739", "kind": "paper"},
            {"title": "NeRF (Mildenhall et al., 2020, arXiv:2003.08934)", "url": "https://arxiv.org/abs/2003.08934", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Standard ReLU MLPs trained via [[backpropagation|backpropagation]] exhibit **spectral bias**: they learn smooth low-frequency functions rapidly but blur out sharp geometric edges and textures when given raw $(x, y, z)$ coordinates. Borrowing from [[fourier-analysis|Fourier analysis]], **Fourier positional encoding** unlocks high-frequency detail.

### Formal Definition & Core Mechanics
Map each scalar coordinate $p \\in [-1, 1]$ to a $2L$-dimensional multi-scale sinusoidal vector:
$$\\gamma(p) = \\left(\\sin(2^0\\pi p),\\,\\cos(2^0\\pi p),\\,\\dots,\\,\\sin(2^{L-1}\\pi p),\\,\\cos(2^{L-1}\\pi p)\\right)$$
In Neural Tangent Kernel (NTK) theory, this maps the input kernel to a stationary, tunable-bandwidth kernel whose eigenvalues decay far more slowly at high spatial frequencies.

### Concrete Example & Intuition
In NeRF, encoding 3D position with $L = 10$ bands ($60$ dims) and viewing direction with $L = 4$ bands turns blurry clouds into razor-sharp specular reflections and fine foliage.

### Pitfalls, Assumptions & Edge Cases
- Setting $L$ too high introduces aliasing and high-frequency floater artifacts when training views are sparse (addressed by mip-NeRF's integrated positional encoding).""",
        "diagnostic_question": "Why do standard MLPs fail to fit high-frequency 3D scenes from raw (x, y, z) inputs, and how does gamma(p) fix spectral bias?",
    },
    {
        "id": "volumetric-ray-marching",
        "title": "Differentiable Volumetric Ray Marching",
        "domain": "Computer Science",
        "subdomain": "Computer Graphics & Rendering",
        "summary": "Accumulating color C(r) along a camera ray r(t) = o + td via optical transmittance T(t) = exp(-integral sigma ds) and quadrature.",
        "difficulty": 4,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["volume rendering", "ray marching", "transmittance", "alpha compositing", "NeRF"],
        "resources": [
            {"title": "Optical Models for Direct Volume Rendering (Max, 1995)", "url": "https://ieeexplore.ieee.org/document/468400", "kind": "paper"},
            {"title": "Wikipedia: Volume rendering", "url": "https://en.wikipedia.org/wiki/Volume_rendering", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Hard polygon meshes have discontinuous visibility boundaries that break gradient flow. **Differentiable volume rendering** models scenes as continuous density $\\sigma(x)$ and emitted radiance $c(x, d)$, integrating light along camera rays using [[runge-kutta-adaptive-solvers|numerical quadrature]] over [[vector-calculus-stokes|3D vector fields]].

### Formal Definition & Core Mechanics
Along camera ray $r(t) = o + t d$ from near $t_n$ to far $t_f$, the expected pixel color is:
$$C(r) = \\int_{t_n}^{t_f} T(t)\\,\\sigma(r(t))\\,c(r(t), d)\\,dt, \\qquad T(t) = \\exp\\!\\left(-\\int_{t_n}^{t} \\sigma(r(s))\\,ds\\right)$$
Discretizing into $N$ intervals $\\delta_i = t_{i+1} - t_i$ yields differentiable alpha-compositing: $\\hat{C}(r) = \\sum_{i=1}^N T_i \\alpha_i c_i$ with $\\alpha_i = 1 - \\exp(-\\sigma_i \\delta_i)$ and $T_i = \\prod_{j<i}(1 - \\alpha_j)$.

### Concrete Example & Intuition
When a ray passes through empty air ($\\sigma_i \\approx 0$), $\\alpha_i \\approx 0$ and transmittance $T_i$ stays near $1$; upon hitting a solid surface ($\\sigma_i \\gg 1$), $\\alpha_i \\to 1$, contributing its color and blocking everything behind it.

### Pitfalls, Assumptions & Edge Cases
- Evaluating a neural network at $N = 192$ samples per ray for $10^6$ pixels requires $\\sim 200\\text{M}$ forward passes per rendered image.""",
        "diagnostic_question": "What does transmittance T(t) represent physically in the volume rendering equation, and how does discretization turn it into alpha compositing?",
    },
    {
        "id": "hierarchical-importance-sampling",
        "title": "Coarse-to-Fine Hierarchical Ray Sampling",
        "domain": "Machine Learning",
        "subdomain": "Monte Carlo Rendering",
        "summary": "Allocating fine ray samples proportionally to the piecewise-constant PDF induced by a coarse volume rendering pass via inverse transform sampling.",
        "difficulty": 4,
        "estimated_hours": 1.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["importance sampling", "coarse-to-fine", "inverse CDF", "NeRF"],
        "resources": [
            {"title": "NeRF: Representing Scenes as Neural Radiance Fields (Mildenhall et al., 2020, arXiv:2003.08934)", "url": "https://arxiv.org/abs/2003.08934", "kind": "paper"},
            {"title": "Wikipedia: Importance sampling", "url": "https://en.wikipedia.org/wiki/Importance_sampling", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Most 3D space along a ray in [[volumetric-ray-marching|volumetric ray marching]] is empty air or occluded interior. Uniform stratified sampling wastes 95% of network evaluations on empty intervals; **hierarchical importance sampling** concentrates samples near surfaces using [[central-limit-theorem|Monte Carlo variance reduction]].

### Formal Definition & Core Mechanics
Given coarse weights $w_i = T_i (1 - e^{-\\sigma_i \\delta_i})$, normalize them into a piecewise-constant PDF $\\hat{w}_i = w_i / \\sum_j w_j$. Draw $N_f$ fine samples along the ray via **inverse transform sampling** of the empirical CDF, then evaluate the fine network on the union of coarse and fine samples.

### Concrete Example & Intuition
With $N_c = 64$ coarse samples and $N_f = 128$ fine samples, nearly all 128 fine samples cluster tightly around the thin opaque surface boundary, sharpening silhouettes without paying for dense uniform grids.

### Pitfalls, Assumptions & Edge Cases
- If a very thin object falls entirely between two coarse samples, the coarse PDF assigns zero weight there and the fine pass will miss it.""",
        "diagnostic_question": "How does NeRF convert coarse ray weights w_i into fine sample locations along a ray?",
    },
    {
        "id": "neural-radiance-fields-nerf",
        "title": "Neural Radiance Fields (NeRF)",
        "domain": "Frontier Research",
        "subdomain": "3D Vision & Neural Rendering",
        "summary": "Optimizing a continuous 5D MLP F_theta(x, d) -> (c, sigma) from posed 2D images via differentiable volume rendering for photorealistic novel view synthesis.",
        "difficulty": 5,
        "estimated_hours": 3.0,
        "is_frontier": True,
        "satisfaction_status": "satisfied",
        "keywords": ["NeRF", "novel view synthesis", "radiance field", "Mildenhall"],
        "resources": [
            {"title": "NeRF: Representing Scenes as Neural Radiance Fields for View Synthesis (Mildenhall et al., 2020, arXiv:2003.08934)", "url": "https://arxiv.org/abs/2003.08934", "kind": "paper"},
            {"title": "Wikipedia: Neural radiance field", "url": "https://en.wikipedia.org/wiki/Neural_radiance_field", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Classical 3D reconstruction pipelines produce brittle meshes or massive voxel grids that struggle with translucency and view-dependent reflections. **NeRF** stores an entire 3D scene continuously inside the weights of a compact MLP trained solely from 2D photographs.

### Formal Definition & Core Mechanics
NeRF maps 3D position $x$ (via [[fourier-positional-encoding|Fourier encoding]]) to volume density $\\sigma$ (view-independent for multiview consistency) and combines internal features with viewing direction $d$ to predict view-dependent RGB radiance $c$. Training minimizes photometric MSE across batches of camera rays $\\mathcal{R}$ for both coarse and [[hierarchical-importance-sampling|fine]] passes:
$$\\mathcal{L} = \\sum_{r \\in \\mathcal{R}} \\left[ \\|\\hat{C}_c(r) - C(r)\\|_2^2 + \\|\\hat{C}_f(r) - C(r)\\|_2^2 \\right]$$

### Concrete Example & Intuition
Using just ~50 posed smartphone photos of a room or object, NeRF synthesizes photorealistic unseen viewpoints with accurate parallax, reflections, and refraction inside a 5MB weight file.

### Pitfalls, Assumptions & Edge Cases
- Original NeRF takes hours to train and ~30 seconds per frame to render, motivating hash grids (Instant-NGP) and 3D Gaussian Splatting.""",
        "diagnostic_question": "Why does NeRF predict volume density sigma solely from 3D position x while conditioning RGB color c on both position x and viewing direction d?",
    },

    # =========================================================================
    # 2. 3D Gaussian Splatting (Kerbl et al., 2023)
    # =========================================================================
    {
        "id": "anisotropic-3d-gaussian-covariance",
        "title": "Anisotropic 3D Gaussian Covariance Parameterization",
        "domain": "Mathematics",
        "subdomain": "3D Geometry & Linear Algebra",
        "summary": "Factorizing a 3D ellipsoid covariance matrix Sigma = R S S^T R^T via unit quaternion rotation R and positive scale S to guarantee PSD validity under SGD.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["3D Gaussian", "covariance factorization", "quaternion", "PSD", "ellipsoid"],
        "resources": [
            {"title": "3D Gaussian Splatting for Real-Time Radiance Field Rendering (Kerbl et al., 2023, arXiv:2308.04079)", "url": "https://arxiv.org/abs/2308.04079", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Directly optimizing the 6 entries of a $3 \\times 3$ covariance matrix $\\Sigma$ via gradient descent easily breaks symmetry or produces negative eigenvalues, violating [[positive-semidefinite-matrices|positive semi-definiteness]]. Factoring $\\Sigma$ geometrically guarantees valid 3D ellipsoids at every step.

### Formal Definition & Core Mechanics
Motivated by [[svd|SVD / spectral decomposition]], parameterize each 3D Gaussian primitive by a 3D scale vector $s \\in \\mathbb{R}^3$ ($S = \\operatorname{diag}(\\exp(s))$) and a normalized quaternion $q \\in \\mathbb{H}$ converting to rotation matrix $R \\in SO(3)$:
$$\\Sigma = R S S^\\top R^\\top$$
Since $S S^\\top$ has strictly positive diagonal entries and $R$ is orthogonal, $\\Sigma$ is guaranteed symmetric positive definite for any unconstrained gradient update on $(s, q)$.

### Concrete Example & Intuition
An anisotropic Gaussian can stretch into a razor-thin flat disk to represent a wall surface, or a long needle for a thin wire — far more compact than isotropic spheres.

### Pitfalls, Assumptions & Edge Cases
- Unnormalized quaternions distort scale; $q$ must be normalized to unit length before constructing $R$.""",
        "diagnostic_question": "Why does 3D Gaussian Splatting parameterize covariance as Sigma = R S S^T R^T instead of optimizing the 6 unique entries of Sigma directly?",
    },
    {
        "id": "ewa-splatting-jacobian-projection",
        "title": "EWA Splatting & Perspective Jacobian Projection",
        "domain": "Computer Science",
        "subdomain": "Computer Graphics",
        "summary": "Locally linearizing perspective camera projection via its Jacobian J so a 3D Gaussian projects analytically to a 2D screen-space Gaussian Sigma' = J W Sigma W^T J^T.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["EWA splatting", "perspective projection", "Jacobian", "3DGS"],
        "resources": [
            {"title": "EWA Splatting (Zwicker et al., 2002)", "url": "https://ieeexplore.ieee.org/document/1021576", "kind": "paper"},
            {"title": "3D Gaussian Splatting (Kerbl et al., 2023, arXiv:2308.04079)", "url": "https://arxiv.org/abs/2308.04079", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Perspective division $(x/z, y/z)$ is nonlinear, so the exact 2D image of an [[anisotropic-3d-gaussian-covariance|anisotropic 3D Gaussian]] is not strictly Gaussian. **EWA splatting** uses a first-order [[jacobian-matrix|Jacobian]] approximation to project 3D Gaussians to 2D screen ellipses in closed form.

### Formal Definition & Core Mechanics
Given world-to-camera viewing transform $W$ and the Jacobian $J$ of the perspective projection at the Gaussian's camera-space center $t = (t_x, t_y, t_z)$:
$$\\Sigma' = J W \\Sigma W^\\top J^\\top$$
Dropping the third row and column of $\\Sigma'$ yields the exact $2 \\times 2$ screen-space covariance matrix for fast rasterization.

### Concrete Example & Intuition
Instead of marching 192 rays through an MLP, every 3D Gaussian simply projects to a 2D ellipse on screen whose exact pixel falloff is evaluated analytically.

### Pitfalls, Assumptions & Edge Cases
- Near the edges of wide-angle lenses or very close to the camera plane ($t_z \\to 0$), the affine Jacobian approximation degrades, causing elongated edge artifacts unless clamped.""",
        "diagnostic_question": "Why is the Jacobian J needed when projecting a 3D Gaussian through a perspective camera, and what does the resulting 2x2 matrix Sigma' represent?",
    },
    {
        "id": "spherical-harmonics-view-radiance",
        "title": "Spherical Harmonics for View-Dependent Radiance",
        "domain": "Mathematics",
        "subdomain": "Harmonic Analysis & Graphics",
        "summary": "Orthonormal basis functions Y_l^m(theta, phi) on the unit sphere S^2 that compactly encode view-dependent specular lighting without a neural MLP.",
        "difficulty": 4,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["spherical harmonics", "S^2 basis", "view-dependent color", "radiance"],
        "resources": [
            {"title": "Wikipedia: Spherical harmonics", "url": "https://en.wikipedia.org/wiki/Spherical_harmonics", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Real surfaces change brightness and color with viewing angle (specular highlights). Extending [[fourier-analysis|Fourier analysis]] to the unit sphere $S^2$ inside [[hilbert-spaces|$L^2(S^2)$]], **spherical harmonics** represent directional radiance as a short vector of coefficients per 3D primitive.

### Formal Definition & Core Mechanics
Any square-integrable directional color function $c(d)$ on $S^2$ expands in orthonormal spherical harmonics $Y_\\ell^m(d)$:
$$c(d) = \\sum_{\\ell=0}^{L} \\sum_{m=-\\ell}^{\\ell} k_\\ell^m\\, Y_\\ell^m(d)$$
Degree $L = 3$ uses $(L+1)^2 = 16$ coefficients per RGB channel ($48$ floats total), evaluating in a handful of multiply-adds with zero neural network calls.

### Concrete Example & Intuition
The $\\ell = 0$ band stores diffuse base color, $\\ell = 1$ captures broad directional shading, and $\\ell = 2, 3$ add glossy highlights on glass and metal.

### Pitfalls, Assumptions & Edge Cases
- Low-degree SH ($L \\le 3$) cannot represent mirror-sharp reflections; those require higher bands or explicit environment maps.""",
        "diagnostic_question": "How many spherical harmonic coefficients per color channel are needed up to degree L = 3, and why do they replace an MLP for view-dependent color?",
    },
    {
        "id": "tile-based-differentiable-rasterization",
        "title": "3D Gaussian Splatting & Tile-Based Rasterization",
        "domain": "Frontier Research",
        "subdomain": "Real-Time Neural Rendering",
        "summary": "Sorting projected 2D Gaussians per 16x16 GPU tile via radix sort and alpha-blending front-to-back in shared SRAM for 100+ FPS differentiable rendering.",
        "difficulty": 5,
        "estimated_hours": 3.0,
        "is_frontier": True,
        "satisfaction_status": "satisfied",
        "keywords": ["3D Gaussian Splatting", "3DGS", "tile rasterizer", "adaptive density control"],
        "resources": [
            {"title": "3D Gaussian Splatting for Real-Time Radiance Field Rendering (Kerbl et al., 2023, arXiv:2308.04079)", "url": "https://arxiv.org/abs/2308.04079", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
While [[neural-radiance-fields-nerf|NeRF]] achieves photorealism, ray marching through MLPs runs at <1 FPS. **3D Gaussian Splatting** combines [[ewa-splatting-jacobian-projection|EWA projection]], [[spherical-harmonics-view-radiance|spherical harmonics]], and [[gpu-shared-memory-tiling|GPU shared-memory tiling]] to render photorealistic scenes at **100+ FPS**.

### Formal Definition & Core Mechanics
1. Project Gaussians to 2D ellipses and duplicate keys `(tile_id, depth)` for every $16 \\times 16$ screen tile touched.
2. Run a single GPU radix sort on `(tile_id, depth)` to order splats front-to-back per tile.
3. Each thread block cooperatively loads splat batches into on-chip SRAM and evaluates front-to-back $\\alpha$-blending $C = \\sum_i c_i \\alpha_i \\prod_{j<i}(1 - \\alpha_j)$ with early termination when transmittance $T < 10^{-4}$.
4. **Adaptive Density Control** clones small under-reconstructed Gaussians, splits oversized Gaussians with high positional gradient, and prunes near-transparent ones.

### Concrete Example & Intuition
By replacing stochastic ray sampling with hardware-friendly tile rasterization, 3DGS trains in ~10 minutes and renders 1080p interactive 3D scenes at over 120 FPS.

### Pitfalls, Assumptions & Edge Cases
- Millions of Gaussians with 48 SH coefficients each consume hundreds of megabytes of VRAM; large scenes require pruning or vector quantization.""",
        "diagnostic_question": "Why does 3D Gaussian Splatting sort splats by (tile_id, depth) and use adaptive density control (cloning/splitting/pruning) during training?",
    },

    # =========================================================================
    # 3. Bell's Theorem & CHSH Inequality (Bell, 1964; CHSH, 1969)
    # =========================================================================
    {
        "id": "epr-paradox-local-realism",
        "title": "EPR Paradox & Local Hidden-Variable Models",
        "domain": "Physics",
        "subdomain": "Quantum Foundations",
        "summary": "Formalizing Einstein-Podolsky-Rosen locality and realism as factorizable joint probabilities P(a,b|x,y) = integral P(a|x,lambda) P(b|y,lambda) rho(lambda) d lambda.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["EPR paradox", "local realism", "hidden variables", "Bell locality"],
        "resources": [
            {"title": "Can Quantum-Mechanical Description of Physical Reality Be Considered Complete? (Einstein, Podolsky, Rosen, 1935)", "url": "https://journals.aps.org/pr/abstract/10.1103/PhysRev.47.777", "kind": "paper"},
            {"title": "Wikipedia: EPR paradox", "url": "https://en.wikipedia.org/wiki/EPR_paradox", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
In a singlet pair exhibiting [[quantum-entanglement|quantum entanglement]], measuring Alice's spin instantaneously determines Bob's distant spin. Einstein, Podolsky, and Rosen (1935) argued this meant quantum mechanics is incomplete and must be underpinned by **local hidden variables** $\\lambda$.

### Formal Definition & Core Mechanics
A **local hidden-variable (LHV)** model assumes measurement outcomes $a, b$ for settings $x, y$ are conditionally independent given pre-shared hidden state $\\lambda$ (with $\\rho(\\lambda)$ independent of $x, y$ — *measurement independence*):
$$P(a, b \\mid x, y) = \\int P(a \\mid x, \\lambda)\\, P(b \\mid y, \\lambda)\\, \\rho(\\lambda)\\, d\\lambda$$

### Concrete Example & Intuition
If Alice and Bob carry matching gloves in sealed boxes, opening Alice's box reveals Bob's glove instantaneously without superluminal signaling — $\\lambda$ is simply which box got which glove.

### Pitfalls, Assumptions & Edge Cases
- LHV models easily explain perfectly anti-correlated measurements along the *same* axis; the conflict with quantum mechanics only appears when measuring along *tilted* axes.""",
        "diagnostic_question": "Write the factorizability condition of a local hidden-variable model and explain what physical assumptions (locality, measurement independence) it encodes.",
    },
    {
        "id": "chsh-bell-inequality",
        "title": "Bell's Theorem & the CHSH Inequality",
        "domain": "Physics",
        "subdomain": "Quantum Foundations",
        "summary": "Proving that any local hidden-variable model must satisfy |E(a,b) - E(a,b') + E(a',b) + E(a',b')| <= 2, testable in loophole-free experiments.",
        "difficulty": 4,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["Bell's theorem", "CHSH inequality", "nonlocality", "Bell test"],
        "resources": [
            {"title": "On the Einstein Podolsky Rosen Paradox (Bell, 1964)", "url": "https://journals.aps.org/ppf/abstract/10.1103/PhysicsPhysiqueFizika.1.195", "kind": "paper"},
            {"title": "Wikipedia: CHSH inequality", "url": "https://en.wikipedia.org/wiki/CHSH_inequality", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
For 30 years the [[epr-paradox-local-realism|EPR debate]] seemed purely philosophical. John Bell (1964) and CHSH (1969) turned local realism into a sharp **experimentally falsifiable inequality**.

### Formal Definition & Core Mechanics
Suppose Alice chooses settings $A_0, A_1 \\in \\{-1, +1\\}$ and Bob chooses $B_0, B_1 \\in \\{-1, +1\\}$. For any deterministic hidden state $\\lambda$:
$$A_0(B_0 + B_1) + A_1(B_0 - B_1) = \\pm 2$$
because either $B_0 + B_1 = \\pm 2$ and $B_0 - B_1 = 0$, or vice versa. Averaging over $\\rho(\\lambda)$ gives the **CHSH inequality**:
$$|S| = \\left|E(A_0, B_0) + E(A_0, B_1) + E(A_1, B_0) - E(A_1, B_1)\\right| \\le 2$$

### Concrete Example & Intuition
In the **CHSH game**, Alice and Bob receive random bits $x, y$ and must output $a, b$ satisfying $a \\oplus b = x \\cdot y$ without communicating. Classical strategies win at most **75%** ($|S| \\le 2$); quantum entanglement wins **85.4%**!

### Pitfalls, Assumptions & Edge Cases
- Closing both the **locality loophole** (spacelike-separated setting choices) and **detection loophole** (high detector efficiency) took until 2015 (Hensen et al., 2022 Nobel Prize).""",
        "diagnostic_question": "Why must A_0(B_0 + B_1) + A_1(B_0 - B_1) always equal +/- 2 for classical +/- 1 variables, and what does this imply for the CHSH score S?",
    },
    {
        "id": "tsirelson-quantum-bound",
        "title": "Tsirelson's Bound (2 sqrt(2))",
        "domain": "Frontier Research",
        "subdomain": "Quantum Information Theory",
        "summary": "Proving that quantum mechanics violates the CHSH inequality up to S = 2*sqrt(2) and never beyond, via the square of the Bell-CHSH operator.",
        "difficulty": 5,
        "estimated_hours": 2.0,
        "is_frontier": True,
        "satisfaction_status": "satisfied",
        "keywords": ["Tsirelson bound", "CHSH operator", "quantum correlations", "non-signaling"],
        "resources": [
            {"title": "Wikipedia: Tsirelson's bound", "url": "https://en.wikipedia.org/wiki/Tsirelson%27s_bound", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Quantum mechanics violates the [[chsh-bell-inequality|CHSH bound]] of $2$ using entangled spins and [[pauli-clifford-group|Pauli observables]] at $45^\\circ$ angles, reaching $2\\sqrt{2} \\approx 2.828$. Yet non-signaling "PR boxes" could algebraically reach $4$. Why does quantum mechanics stop at **$2\\sqrt{2}$**?

### Formal Definition & Core Mechanics
Let $A_i, B_j$ be Hermitian observables with $A_i^2 = B_j^2 = I$ and $[A_i, B_j] = 0$. Squaring the Bell operator $\\mathcal{B} = A_0(B_0 + B_1) + A_1(B_0 - B_1)$ gives the identity:
$$\\mathcal{B}^2 = 4I - [A_0, A_1][B_0, B_1]$$
Since $\\|[A_0, A_1]\\| \\le 2$ and $\\|[B_0, B_1]\\| \\le 2$, we obtain $\\|\\mathcal{B}^2\\| \\le 4 + 4 = 8$, hence **Tsirelson's bound**:
$$|\\langle \\mathcal{B} \\rangle| \\le 2\\sqrt{2}$$

### Concrete Example & Intuition
Setting $A_0 = Z, A_1 = X$ and $B_0 = (Z+X)/\\sqrt{2}, B_1 = (Z-X)/\\sqrt{2}$ on the Bell state $|\\Phi^+\\rangle$ saturates $2\\sqrt{2}$ tightly because $[Z, X] = 2iY$ maximizes non-commutativity.

### Pitfalls, Assumptions & Edge Cases
- Saturating $2\\sqrt{2}$ **self-tests** the state: up to local isometries, the system *must* be a maximally entangled Bell pair, enabling device-independent cryptography.""",
        "diagnostic_question": "Using the operator identity B^2 = 4I - [A_0, A_1][B_0, B_1], why can't quantum mechanics exceed Tsirelson's bound of 2*sqrt(2)?",
    },
    {
        "id": "device-independent-qkd",
        "title": "Device-Independent Quantum Key Distribution (DI-QKD)",
        "domain": "Frontier Research",
        "subdomain": "Quantum Cryptography",
        "summary": "Certifying cryptographic key secrecy purely from observed Bell/CHSH violations without trusting the internal physics of quantum hardware.",
        "difficulty": 5,
        "estimated_hours": 2.5,
        "is_frontier": True,
        "satisfaction_status": "satisfied",
        "keywords": ["DI-QKD", "Ekert E91", "self-testing", "monogamy of entanglement"],
        "resources": [
            {"title": "Quantum Cryptography Based on Bell's Theorem (Ekert, 1991, PRL)", "url": "https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.67.661", "kind": "paper"},
            {"title": "Wikipedia: Quantum key distribution", "url": "https://en.wikipedia.org/wiki/Quantum_key_distribution", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Standard quantum cryptography (BB84) can be hacked if an adversary tampers with detector efficiencies or laser side-channels. **Device-Independent QKD** treats quantum devices as untrusted black boxes and certifies secrecy solely from [[tsirelson-quantum-bound|Bell violation]].

### Formal Definition & Core Mechanics
By **monogamy of entanglement**, the closer Alice and Bob's observed CHSH score $S > 2$ approaches $2\\sqrt{2}$, the strictly less information any eavesdropper Eve can hold about their outcomes (bounded via Holevo information $\\chi(B:E) \\le h\\!\\left(\\frac{1 + \\sqrt{(S/2)^2 - 1}}{2}\\right)$). Positive secret key rate is guaranteed whenever $S$ exceeds the threshold above noise.

### Concrete Example & Intuition
Even if an adversary manufactured Alice and Bob's measurement boxes, observing $S = 2.65$ across spacelike-separated trials mathematically guarantees no hidden classical copy of the key exists.

### Pitfalls, Assumptions & Edge Cases
- Requires closing the detection loophole (>80% end-to-end photonic efficiency), making long-distance fiber DI-QKD experimentally demanding.""",
        "diagnostic_question": "How does observing a CHSH violation S > 2 bound an eavesdropper's knowledge even when the measurement hardware itself is untrusted?",
    },

    # =========================================================================
    # 4. Shannon's Mathematical Theory of Communication (Shannon, 1948)
    # =========================================================================
    {
        "id": "mutual-information-channel-capacity",
        "title": "Mutual Information & Channel Capacity",
        "domain": "Mathematics",
        "subdomain": "Information Theory",
        "summary": "Quantifying shared information I(X;Y) = D_KL(P_XY || P_X P_Y) and defining the maximum reliable communication rate C = max_p(x) I(X;Y).",
        "difficulty": 3,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["mutual information", "channel capacity", "Shannon 1948", "BSC"],
        "resources": [
            {"title": "A Mathematical Theory of Communication (Shannon, 1948)", "url": "https://people.math.harvard.edu/~ctm/home/text/others/shannon/entropy/entropy.pdf", "kind": "paper"},
            {"title": "Wikipedia: Channel capacity", "url": "https://en.wikipedia.org/wiki/Channel_capacity", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
How much information does a noisy channel output $Y$ reveal about transmitted input $X$? Combining [[shannon-entropy|Shannon entropy]] and [[kl-divergence|KL divergence]], **mutual information** measures statistical dependence and defines **channel capacity**.

### Formal Definition & Core Mechanics
$$I(X; Y) = H(X) - H(X \\mid Y) = D_{\\text{KL}}(P_{X,Y} \\| P_X \\otimes P_Y) \\ge 0$$
For a memoryless channel $p(y \\mid x)$, its **information capacity** maximizes mutual information over all input distributions:
$$C = \\max_{p(x)} I(X; Y)$$

### Concrete Example & Intuition
For a Binary Symmetric Channel flipping bits with probability $p$, $C = 1 - H_2(p)$ bits/use. If $p = 0.11$, $H_2(0.11) \\approx 0.50$, so at most half a bit of reliable data can cross per channel use.

### Pitfalls, Assumptions & Edge Cases
- Mutual information is symmetric ($I(X;Y) = I(Y;X)$) and invariant to invertible reparameterizations, unlike covariance.""",
        "diagnostic_question": "What is the channel capacity of a Binary Symmetric Channel with bit-flip probability p = 0.5, and why?",
    },
    {
        "id": "asymptotic-equipartition-property",
        "title": "Asymptotic Equipartition Property (AEP) & Typical Sets",
        "domain": "Mathematics",
        "subdomain": "Information Theory",
        "summary": "Law-of-large-numbers phenomenon showing almost all probability mass of n i.i.d. draws concentrates in a tiny typical set of size ~2^(n H(X)).",
        "difficulty": 3,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["AEP", "typical set", "Shannon-McMillan-Breiman", "high-dimensional concentration"],
        "resources": [
            {"title": "Wikipedia: Asymptotic equipartition property", "url": "https://en.wikipedia.org/wiki/Asymptotic_equipartition_property", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Why is [[shannon-entropy|entropy]] $H(X)$ the exact operational limit of compression? Applying [[central-limit-theorem|laws of large numbers]] to log-probabilities reveals that almost every long sequence looks nearly uniform inside a small **typical set**.

### Formal Definition & Core Mechanics
For i.i.d. $X_1, \\dots, X_n \\sim p(x)$, the **AEP** states:
$$-\\frac{1}{n} \\log_2 p(X_1, \\dots, X_n) \\xrightarrow{P} H(X)$$
The $\\varepsilon$-**typical set** $A_\\varepsilon^{(n)} = \\{x^n : 2^{-n(H+\\varepsilon)} \\le p(x^n) \\le 2^{-n(H-\\varepsilon)}\\}$ satisfies $\\Pr(A_\\varepsilon^{(n)}) > 1 - \\varepsilon$ and has size $|A_\\varepsilon^{(n)}| \\approx 2^{n H(X)}$ (vastly smaller than $|\\mathcal{X}|^n$ whenever $H(X) < \\log_2|\\mathcal{X}|$).

### Concrete Example & Intuition
Flipping a biased coin ($p = 0.9$, $H \\approx 0.469$) 1,000 times has $2^{1000}$ possible outcomes, yet >99.9% of probability lives in just $2^{469}$ typical sequences (even though the single most likely sequence, all-heads, is *not* typical!).

### Pitfalls, Assumptions & Edge Cases
- The highest-probability sequence is almost never in the typical set — a classic high-dimensional paradox.""",
        "diagnostic_question": "Why does the typical set of n i.i.d. draws have size roughly 2^(n H(X)), and why is the single most probable sequence usually not typical?",
    },
    {
        "id": "shannon-source-coding-theorem",
        "title": "Shannon's Source Coding Theorem",
        "domain": "Computer Science",
        "subdomain": "Data Compression & Information Theory",
        "summary": "Proving that an i.i.d. source X can be losslessly compressed to H(X) bits per symbol, and no scheme can beat H(X) without losing information.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["source coding", "lossless compression", "Huffman coding", "arithmetic coding"],
        "resources": [
            {"title": "Wikipedia: Shannon's source coding theorem", "url": "https://en.wikipedia.org/wiki/Shannon%27s_source_coding_theorem", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
How many bits per character are fundamentally required to compress English text or neural network weights without losing a single bit? Using the [[asymptotic-equipartition-property|AEP typical set]], Shannon proved **entropy $H(X)$ is the exact brick wall**.

### Formal Definition & Core Mechanics
Indexing the $\\le 2^{n(H(X)+\\varepsilon)}$ sequences in $A_\\varepsilon^{(n)}$ requires $n(H(X) + \\varepsilon)$ bits, while atypical sequences occur with probability $< \\varepsilon$. For prefix-free symbol codes obeying Kraft's inequality $\\sum 2^{-\\ell_i} \\le 1$, average code length $L$ satisfies:
$$H(X) \\le L < H(X) + 1$$
Block coding (or arithmetic / ANS coding) drives the $+1$ overhead to $0$, matching $H(X)$ arbitrarily closely.

### Concrete Example & Intuition
Modern LLM compressors (and `gzip`/Zstd) are direct descendants: better probabilistic next-token prediction lowers cross-entropy, which translates bit-for-bit into tighter compression.

### Pitfalls, Assumptions & Edge Cases
- Mismatched model $q$ instead of true distribution $p$ incurs exact extra bitrate penalty $D_{\\text{KL}}(p \\| q)$ bits/symbol.""",
        "diagnostic_question": "What is the exact bit-per-symbol penalty if you compress a source p using a code optimized for a mismatched distribution q?",
    },
    {
        "id": "shannon-noisy-channel-coding-theorem",
        "title": "Shannon's Noisy-Channel Coding Theorem",
        "domain": "Computer Science",
        "subdomain": "Information Theory & Coding",
        "summary": "Random coding proof that arbitrarily low error probability is achievable over a noisy channel if and only if transmission rate R < C.",
        "difficulty": 4,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["noisy-channel coding", "random coding", "joint typicality", "Shannon limit"],
        "resources": [
            {"title": "Wikipedia: Noisy-channel coding theorem", "url": "https://en.wikipedia.org/wiki/Noisy-channel_coding_theorem", "kind": "wiki"},
            {"title": "A Mathematical Theory of Communication (Shannon, 1948)", "url": "https://people.math.harvard.edu/~ctm/home/text/others/shannon/entropy/entropy.pdf", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Before 1948, engineers believed reducing error probability on a noisy channel required slowing transmission rate toward zero. Shannon shocked the world by combining [[mutual-information-channel-capacity|channel capacity]] and [[asymptotic-equipartition-property|joint typicality]] to prove **error-free communication at positive rate $R < C$**.

### Formal Definition & Core Mechanics
Generate a random codebook of $2^{nR}$ codewords i.i.d. from the capacity-achieving input $p^*(x)$. Upon receiving $y^n$, decode to the unique codeword jointly typical with $y^n$. Since each codeword creates a typical noise cloud of volume $2^{n H(Y|X)}$ inside total output volume $2^{n H(Y)}$, at most $2^{n(H(Y) - H(Y|X))} = 2^{n I(X;Y)}$ clouds pack without overlap — giving $P_e \\to 0$ iff $R < C$.

### Concrete Example & Intuition
For an AWGN channel with power $P$ and noise $N$, this yields the celebrated **Shannon–Hartley limit** $C = \\frac{1}{2}\\log_2(1 + P/N)$ bits per channel use, approached today by LDPC, Turbo, and Polar codes.

### Pitfalls, Assumptions & Edge Cases
- Random coding is non-constructive and exponential to decode; practical capacity-approaching codes (LDPC, Polar) exploit sparse graph structure.""",
        "diagnostic_question": "In Shannon's sphere-packing / joint-typicality argument, why can at most ~2^(n I(X;Y)) codewords be reliably distinguished at the receiver?",
    },

    # =========================================================================
    # 5. Byzantine Fault Tolerance & PBFT (Lamport 1982; Castro & Liskov 1999)
    # =========================================================================
    {
        "id": "distributed-consensus-flp-impossibility",
        "title": "Distributed Consensus & FLP Impossibility",
        "domain": "Computer Science",
        "subdomain": "Distributed Systems",
        "summary": "Proving that no deterministic protocol can guarantee both safety and liveness for asynchronous consensus even with a single unannounced crash fault.",
        "difficulty": 3,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["FLP impossibility", "distributed consensus", "safety", "liveness", "asynchrony"],
        "resources": [
            {"title": "Impossibility of Distributed Consensus with One Faulty Process (Fischer, Lynch, Paterson, 1985)", "url": "https://groups.csail.mit.edu/tds/papers/Lynch/jacm85.pdf", "kind": "paper"},
            {"title": "Wikipedia: Consensus (computer science)", "url": "https://en.wikipedia.org/wiki/Consensus_(computer_science)", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Distributed databases and state machines need replicas communicating over a [[dags-graph-algorithms|network graph]] to agree on a single value. Using [[propositional-logic-proofs|adversarial induction]], **FLP impossibility** establishes the fundamental boundary of asynchronous consensus.

### Formal Definition & Core Mechanics
A consensus protocol must satisfy **Agreement** (all honest nodes decide the same value), **Validity** (the decided value was proposed), and **Termination** (every honest node eventually decides). Fischer, Lynch, and Paterson (1985) proved that in an **asynchronous** network (arbitrary message delays), an adversarial scheduler can keep the system in a **bivalent** (undecided) configuration forever if even 1 process may crash.

### Concrete Example & Intuition
Because you cannot distinguish a crashed node from a very slow network link, any deterministic protocol must either risk waiting forever (losing liveness) or risk split-brain disagreement (losing safety).

### Pitfalls, Assumptions & Edge Cases
- Real protocols (Paxos, Raft, PBFT) circumvent FLP by assuming **partial synchrony** (eventual bounded message delay for liveness) or **randomization** (Ben-Or / HoneyBadgerBFT).""",
        "diagnostic_question": "Why does FLP impossibility arise in purely asynchronous networks, and what assumption do Raft and PBFT add to guarantee both safety and liveness?",
    },
    {
        "id": "byzantine-generals-3f-plus-1-bound",
        "title": "Byzantine Generals Problem & the 3f + 1 Bound",
        "domain": "Computer Science",
        "subdomain": "Distributed Systems",
        "summary": "Proving that tolerating f arbitrary adversarial (Byzantine) replicas in an asynchronous or partially synchronous network requires N >= 3f + 1 nodes.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["Byzantine Generals", "3f+1", "Lamport", "adversarial faults"],
        "resources": [
            {"title": "The Byzantine Generals Problem (Lamport, Shostak, Pease, 1982)", "url": "https://lamport.azurewebsites.net/pubs/byz.pdf", "kind": "paper"},
            {"title": "Wikipedia: Byzantine fault", "url": "https://en.wikipedia.org/wiki/Byzantine_fault", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Crash-fault protocols (like Raft) assume failed nodes simply stop. What if $f$ nodes are hacked or malicious — sending conflicting lies to different peers? Extending [[distributed-consensus-flp-impossibility|distributed consensus]], Lamport et al. (1982) established the exact **Byzantine threshold**.

### Formal Definition & Core Mechanics
With $N = 3f$ nodes split into three equal groups $A, B, C$ (where $C$ is Byzantine), an asynchronous adversary can delay messages between $A$ and $B$ while $C$ acts honestly toward $A$ (saying "0") and honestly toward $B$ (saying "1"). Neither $A$ nor $B$ can wait for the other (which might be the $f$ crashed nodes!), forcing a safety split. Therefore **$N \\ge 3f + 1$** is strictly necessary.

### Concrete Example & Intuition
With $f = 1$ traitor, $N = 3$ generals cannot reach consensus without unforgeable signatures/synchrony; $N = 4$ is the minimum network size to survive 1 Byzantine fault.

### Pitfalls, Assumptions & Edge Cases
- Under strict synchrony + cryptographic signatures, Lamport's signed-messages protocol works for any $f < N$, but partial synchrony (real internet) still strictly requires $N \\ge 3f + 1$.""",
        "diagnostic_question": "Why do 3 nodes fail to reach consensus with 1 Byzantine fault under partial synchrony, making N >= 3f + 1 necessary?",
    },
    {
        "id": "quorum-intersection-safety",
        "title": "Byzantine Quorum Intersection",
        "domain": "Computer Science",
        "subdomain": "Distributed Systems",
        "summary": "Any two quorums of size 2f + 1 among 3f + 1 replicas intersect in at least f + 1 nodes, guaranteeing at least one honest witness.",
        "difficulty": 4,
        "estimated_hours": 1.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["quorum intersection", "2f+1", "safety proof", "pigeonhole principle"],
        "resources": [
            {"title": "Practical Byzantine Fault Tolerance (Castro & Liskov, 1999, OSDI)", "url": "https://pmg.csail.mit.edu/papers/osdi99.pdf", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
How do $N = 3f + 1$ replicas from the [[byzantine-generals-3f-plus-1-bound|3f + 1 bound]] ensure two honest nodes never commit conflicting blocks even while $f$ nodes are offline *and* $f$ nodes are lying? Through **quorum intersection**.

### Formal Definition & Core Mechanics
Define a quorum size $Q = 2f + 1$ (small enough to make progress when $f$ nodes are silent, since $N - f = 2f + 1$). By the pigeonhole principle, any two quorums $Q_1, Q_2$ overlap in at least:
$$|Q_1 \\cap Q_2| \\ge 2(2f + 1) - (3f + 1) = f + 1$$
Since at most $f$ nodes are Byzantine, **$Q_1 \\cap Q_2$ contains at least one honest node** who refuses to sign two conflicting values at the same sequence number.

### Concrete Example & Intuition
With $N = 4$ ($f = 1$), every quorum has size $3$. Any two groups of 3 out of 4 share at least 2 nodes — so at least 1 of those 2 is guaranteed honest!

### Pitfalls, Assumptions & Edge Cases
- Quorum intersection alone guarantees safety within one view; surviving a Byzantine leader requires a second round of quorum voting (locking before committing).""",
        "diagnostic_question": "Why must a Byzantine quorum have size 2f + 1 out of 3f + 1, and how many honest nodes are guaranteed in the intersection of any two quorums?",
    },
    {
        "id": "pbft-three-phase-commit",
        "title": "PBFT (Three-Phase Commit & View Change)",
        "domain": "Frontier Research",
        "subdomain": "Byzantine Fault-Tolerant Consensus",
        "summary": "Pre-Prepare, Prepare, and Commit all-to-all voting rounds plus leader View Change achieving asynchronous safety and partially synchronous liveness.",
        "difficulty": 5,
        "estimated_hours": 3.0,
        "is_frontier": True,
        "satisfaction_status": "satisfied",
        "keywords": ["PBFT", "Castro Liskov", "view change", "state machine replication", "Tendermint"],
        "resources": [
            {"title": "Practical Byzantine Fault Tolerance (Castro & Liskov, 1999, OSDI)", "url": "https://pmg.csail.mit.edu/papers/osdi99.pdf", "kind": "paper"},
            {"title": "Wikipedia: Byzantine fault", "url": "https://en.wikipedia.org/wiki/Byzantine_fault", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Early Byzantine protocols were too slow for real systems. Castro & Liskov (1999) introduced **PBFT**, turning [[quorum-intersection-safety|quorum intersection]] into a practical replicated state machine powering modern blockchains (Tendermint, HotStuff).

### Formal Definition & Core Mechanics
For each sequence number $n$ in view $v$ led by primary $p = v \\bmod N$:
1. **Pre-Prepare:** Primary proposes digest $d$ for $(v, n)$.
2. **Prepare ($O(N^2)$):** Replicas broadcast `PREPARE(v, n, d)`; collecting $2f + 1$ forms a *prepared certificate* locking $d$ within view $v$.
3. **Commit ($O(N^2)$):** Replicas broadcast `COMMIT(v, n, d)`; collecting $2f + 1$ guarantees that *every* future **View Change** quorum of $2f + 1$ intersects an honest node holding the prepared certificate, preserving $d$ across leader failures.

### Concrete Example & Intuition
The *Prepare* round proves no two honest nodes accept different proposals in the *same* view; the *Commit* round proves enough honest nodes locked the proposal that even a malicious leader replacement cannot undo it.

### Pitfalls, Assumptions & Edge Cases
- All-to-all Prepare/Commit costs $O(N^2)$ messages per block; HotStuff reduces normal-case complexity to $O(N)$ using threshold signatures routed through the leader.""",
        "diagnostic_question": "Why does PBFT need BOTH a Prepare phase and a Commit phase instead of committing immediately after 2f + 1 Prepare messages?",
    },

    # =========================================================================
    # 6. Black-Scholes-Merton Option Pricing (1973)
    # =========================================================================
    {
        "id": "geometric-brownian-motion",
        "title": "Geometric Brownian Motion (GBM)",
        "domain": "Mathematics",
        "subdomain": "Stochastic Calculus & Finance",
        "summary": "Multiplicative SDE dS_t = mu S_t dt + sigma S_t dW_t yielding log-normal positive asset prices via Itô's lemma.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["Geometric Brownian Motion", "GBM", "Itô correction", "log-normal"],
        "resources": [
            {"title": "Wikipedia: Geometric Brownian motion", "url": "https://en.wikipedia.org/wiki/Geometric_Brownian_motion", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Additive Brownian motion can go negative, which is impossible for limited-liability stock prices. Modeling percentage returns $dS_t / S_t$ via [[sdes|Itô SDEs]] produces **Geometric Brownian Motion**.

### Formal Definition & Core Mechanics
Given drift $\\mu$ and volatility $\\sigma > 0$, $dS_t = \\mu S_t\\,dt + \\sigma S_t\\,dW_t$. Applying Itô's lemma to $f(S) = \\ln S$ (where $f''(S) = -1/S^2$) introduces the **Itô convexity drag** $-\\frac{1}{2}\\sigma^2$:
$$S_t = S_0 \\exp\\!\\left(\\left(\\mu - \\frac{1}{2}\\sigma^2\\right)t + \\sigma W_t\\right)$$
Thus $\\ln(S_t / S_0) \\sim \\mathcal{N}((\\mu - \\frac{1}{2}\\sigma^2)t, \\sigma^2 t)$, keeping $S_t > 0$ almost surely.

### Concrete Example & Intuition
An asset with $\\mu = 0$ and volatility $\\sigma = 40\\%$ has expected value $\\mathbb{E}[S_t] = S_0$, yet its *median* path decays as $S_0 e^{-0.08 t}$ because percentage losses require larger percentage gains to recover!

### Pitfalls, Assumptions & Edge Cases
- Real financial returns exhibit fat tails (jumps) and stochastic volatility clustering, violating GBM's constant-$\\sigma$ assumption.""",
        "diagnostic_question": "Where does the -1/2 sigma^2 term in the closed-form solution of Geometric Brownian Motion come from?",
    },
    {
        "id": "delta-hedging-no-arbitrage",
        "title": "Dynamic Delta Hedging & No-Arbitrage Replication",
        "domain": "Mathematics",
        "subdomain": "Mathematical Finance",
        "summary": "Continuously holding Delta = dV/dS shares against an option position to cancel stochastic dW_t risk and enforce the risk-free return rate r.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["delta hedging", "no-arbitrage", "replicating portfolio", "Black-Scholes"],
        "resources": [
            {"title": "The Pricing of Options and Corporate Liabilities (Black & Scholes, 1973, JPE)", "url": "https://www.journals.uchicago.edu/doi/10.1086/260062", "kind": "paper"},
            {"title": "Wikipedia: Delta neutral", "url": "https://en.wikipedia.org/wiki/Delta_neutral", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
How can you price a call option without knowing investors' risk preferences or the stock's expected return $\\mu$? Black, Scholes, and Merton showed that under [[geometric-brownian-motion|GBM]], an option can be **dynamically replicated**, eliminating all randomness!

### Formal Definition & Core Mechanics
Form a portfolio holding one option $V(S, t)$ and short $\\Delta = \\frac{\\partial V}{\\partial S}$ shares of stock: $\\Pi = V - \\frac{\\partial V}{\\partial S} S$. By Itô's lemma, the stochastic $dW_t$ terms cancel identically:
$$d\\Pi = \\left(\\frac{\\partial V}{\\partial t} + \\frac{1}{2}\\sigma^2 S^2 \\frac{\\partial^2 V}{\\partial S^2}\\right)dt$$
Because $d\\Pi$ is instantaneously riskless, **no-arbitrage** forces $d\\Pi = r\\Pi\\,dt$ — and the stock's true drift $\\mu$ **vanishes completely**!

### Concrete Example & Intuition
If a call option has $\\Delta = 0.6$, selling 1 call and buying 0.6 shares leaves the dealer neutral to tiny stock ticks, rebalancing continuously as $\\Delta$ shifts (gamma exposure).

### Pitfalls, Assumptions & Edge Cases
- Discrete rebalancing, transaction costs, and sudden price gaps break exact replication, exposing dealers to jump/gamma risk.""",
        "diagnostic_question": "Why does the stock's true expected return mu disappear completely from the Black-Scholes option price?",
    },
    {
        "id": "risk-neutral-girsanov-measure",
        "title": "Risk-Neutral Pricing & Girsanov's Theorem",
        "domain": "Frontier Research",
        "subdomain": "Stochastic Finance",
        "summary": "Changing probability measure from P to Q via Girsanov's theorem so discounted asset prices are martingales and derivatives price as E^Q[e^(-rT) payoff].",
        "difficulty": 5,
        "estimated_hours": 2.5,
        "is_frontier": True,
        "satisfaction_status": "satisfied",
        "keywords": ["Girsanov theorem", "risk-neutral measure", "martingale", "fundamental theorem of asset pricing"],
        "resources": [
            {"title": "Wikipedia: Risk-neutral measure", "url": "https://en.wikipedia.org/wiki/Risk-neutral_measure", "kind": "wiki"},
            {"title": "Wikipedia: Girsanov theorem", "url": "https://en.wikipedia.org/wiki/Girsanov_theorem", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
[[delta-hedging-no-arbitrage|No-arbitrage replication]] implies option prices behave as if every investor were risk-neutral. **Girsanov's theorem** makes this rigorous via an equivalent change of probability measure $\\mathbb{P} \\to \\mathbb{Q}$.

### Formal Definition & Core Mechanics
Define market price of risk $\\theta = (\\mu - r)/\\sigma$ and Radon–Nikodym derivative $\\frac{d\\mathbb{Q}}{d\\mathbb{P}} = \\exp(-\\theta W_T - \\frac{1}{2}\\theta^2 T)$. By **Girsanov's theorem**, $\\tilde{W}_t = W_t + \\theta t$ is a standard Brownian motion under $\\mathbb{Q}$, turning $dS_t = r S_t\\,dt + \\sigma S_t\\,d\\tilde{W}_t$ so every derivative satisfies:
$$V_0 = e^{-rT}\\,\\mathbb{E}^{\\mathbb{Q}}[\\Phi(S_T)]$$

### Concrete Example & Intuition
Instead of solving a 5D PDE for a basket option, quants simply simulate paths with drift $r$ under $\\mathbb{Q}$ and average discounted payoffs via Monte Carlo.

### Pitfalls, Assumptions & Edge Cases
- In **incomplete markets** (jumps or unhedgeable stochastic volatility), $\\mathbb{Q}$ is not unique; market option prices must be calibrated to pick the pricing measure.""",
        "diagnostic_question": "What does Girsanov's theorem change about a Brownian motion's SDE, and why does this turn discounted stock prices into martingales?",
    },
    {
        "id": "black-scholes-pde-formula",
        "title": "Black–Scholes PDE & Closed-Form Option Formula",
        "domain": "Frontier Research",
        "subdomain": "Mathematical Finance",
        "summary": "Solving the Black-Scholes backward parabolic PDE (or risk-neutral log-normal expectation) to obtain the exact European call price C = S N(d_1) - K e^(-rT) N(d_2).",
        "difficulty": 5,
        "estimated_hours": 2.5,
        "is_frontier": True,
        "satisfaction_status": "satisfied",
        "keywords": ["Black-Scholes formula", "implied volatility", "heat equation", "Feynman-Kac"],
        "resources": [
            {"title": "The Pricing of Options and Corporate Liabilities (Black & Scholes, 1973)", "url": "https://www.journals.uchicago.edu/doi/10.1086/260062", "kind": "paper"},
            {"title": "Wikipedia: Black–Scholes model", "url": "https://en.wikipedia.org/wiki/Black%E2%80%93Scholes_model", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Evaluating the [[risk-neutral-girsanov-measure|risk-neutral expectation]] $e^{-rT}\\mathbb{E}^{\\mathbb{Q}}[\\max(S_T - K, 0)]$ — or equivalently transforming the no-arbitrage PDE into the classical 1D **heat equation** — yields the famous closed-form **Black–Scholes formula**.

### Formal Definition & Core Mechanics
The option price $V(S, t)$ satisfies the backward parabolic PDE:
$$\\frac{\\partial V}{\\partial t} + \\frac{1}{2}\\sigma^2 S^2 \\frac{\\partial^2 V}{\\partial S^2} + r S \\frac{\\partial V}{\\partial S} - r V = 0$$
For a European call with strike $K$ and time to maturity $T$:
$$C(S, 0) = S\\,\\Phi(d_1) - K e^{-rT}\\Phi(d_2), \\qquad d_{1,2} = \\frac{\\ln(S/K) + (r \\pm \\frac{1}{2}\\sigma^2)T}{\\sigma\\sqrt{T}}$$
where $\\Phi(d_2)$ is the risk-neutral probability of expiring in-the-money and $\\Phi(d_1)$ is the hedge ratio $\\Delta$.

### Concrete Example & Intuition
Even though real markets violate constant volatility, traders invert Black–Scholes to quote option prices universally in terms of **implied volatility** $\\sigma_{\\text{imp}}$ (creating the famous "volatility smile").

### Pitfalls, Assumptions & Edge Cases
- American put options allow early exercise, turning the PDE into a free-boundary obstacle problem with no closed-form solution.""",
        "diagnostic_question": "In the Black-Scholes call formula S N(d_1) - K e^(-rT) N(d_2), what are the financial interpretations of N(d_1) and N(d_2)?",
    },

    # =========================================================================
    # 7. CRISPR-Cas9 Genome Editing (Jinek, Charpentier, Doudna et al., 2012)
    # =========================================================================
    {
        "id": "dna-base-pairing-double-helix",
        "title": "Watson–Crick DNA Base Pairing & Double Helix",
        "domain": "Computational Biology",
        "subdomain": "Molecular Biology",
        "summary": "Antiparallel complementary nucleotide pairing (A-T, G-C) encoding genetic information and enabling sequence-specific nucleic acid hybridization.",
        "difficulty": 2,
        "estimated_hours": 1.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["DNA", "base pairing", "Watson-Crick", "hybridization", "complementarity"],
        "resources": [
            {"title": "Molecular Structure of Nucleic Acids (Watson & Crick, 1953, Nature)", "url": "https://www.nature.com/articles/171737a0", "kind": "paper"},
            {"title": "Wikipedia: Base pair", "url": "https://en.wikipedia.org/wiki/Base_pair", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Genetic sequences are quaternary strings over $\\{\\text{A}, \\text{T}, \\text{G}, \\text{C}\\}$ whose [[combinatorics|combinatorial]] specificity ($4^{20} \\approx 10^{12}$ distinct 20-mers) lets molecular machines address a single locus inside a 3-billion-base-pair human genome.

### Formal Definition & Core Mechanics
DNA consists of two antiparallel sugar-phosphate backbones ($5'\\to 3'$ vs. $3'\\to 5'$) stabilized by specific hydrogen bonds: **A pairs with T** (2 H-bonds; U in RNA) and **G pairs with C** (3 H-bonds). A single-stranded RNA guide binds its complementary DNA target via predictable thermodynamic hybridization.

### Concrete Example & Intuition
A 20-nucleotide guide sequence has $4^{20} \\approx 1.1 \\times 10^{12}$ possibilities — over 300× larger than the human genome ($3 \\times 10^9$ bp) — making a chosen 20-nt address statistically unique.

### Pitfalls, Assumptions & Edge Cases
- Imperfect matches (1–3 mismatches) can still hybridize weakly, causing off-target binding in genome editing.""",
        "diagnostic_question": "Why is a 20-nucleotide sequence long enough to address a statistically unique locus in the 3-billion-base-pair human genome?",
    },
    {
        "id": "crispr-pam-target-recognition",
        "title": "CRISPR PAM Recognition & R-Loop Hybridization",
        "domain": "Computational Biology",
        "subdomain": "Genome Engineering",
        "summary": "Cas9 searches genomes by first binding a short Protospacer Adjacent Motif (5'-NGG-3') before unwinding duplex DNA to test 20-nt sgRNA complementarity.",
        "difficulty": 3,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["PAM", "sgRNA", "R-loop", "CRISPR", "target search"],
        "resources": [
            {"title": "A Programmable Dual-RNA-Guided DNA Endonuclease in Adaptive Bacterial Immunity (Jinek et al., 2012, Science)", "url": "https://www.science.org/doi/10.1126/science.1225829", "kind": "paper"},
            {"title": "Wikipedia: CRISPR gene editing", "url": "https://en.wikipedia.org/wiki/CRISPR_gene_editing", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Unwinding every base pair of a genome to test [[dna-base-pairing-double-helix|RNA–DNA complementarity]] would be far too slow, and bacteria must avoid cutting their own CRISPR spacer array (identified via [[multiple-sequence-alignment|sequence homology]]). **PAM gating** solves both problems simultaneously.

### Formal Definition & Core Mechanics
*Streptococcus pyogenes* Cas9 loaded with a single-guide RNA (`sgRNA`, fusing `crRNA` + `tracrRNA`) scans DNA exclusively for the 3-nt **Protospacer Adjacent Motif (`5'-NGG-3'`)**. Upon PAM binding, Cas9 melts the adjacent duplex and zips a 20-nt **R-loop** from the PAM-proximal **seed region** (bases 1–8) outward; any mismatch in the seed rapidly aborts binding.

### Concrete Example & Intuition
Because the bacterium's own CRISPR storage locus lacks the `NGG` PAM next to its spacers, Cas9 distinguishes self DNA from invading viral DNA with zero false autoimmune cuts.

### Pitfalls, Assumptions & Edge Cases
- Mismatches in the PAM-distal region (positions 13–20) are more tolerated than seed mismatches, driving most CRISPR off-target effects.""",
        "diagnostic_question": "What two biological problems does the Protospacer Adjacent Motif (PAM) solve for bacterial Cas9?",
    },
    {
        "id": "cas9-hnh-ruvc-double-strand-cleavage",
        "title": "Cas9 HNH & RuvC Dual-Domain DNA Cleavage",
        "domain": "Computational Biology",
        "subdomain": "Structural Molecular Biology",
        "summary": "Allosteric conformational gating of Cas9's HNH and RuvC nuclease domains to generate a blunt double-strand break 3 bp upstream of the PAM.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["Cas9", "HNH domain", "RuvC domain", "double-strand break", "nickase"],
        "resources": [
            {"title": "A Programmable Dual-RNA-Guided DNA Endonuclease (Jinek et al., 2012, Science)", "url": "https://www.science.org/doi/10.1126/science.1225829", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Once [[crispr-pam-target-recognition|R-loop hybridization]] completes, Cas9 undergoes a large [[boltzmann-conformational-ensembles|conformational transition]] that docks its catalytic domains onto both DNA strands, acting as a programmable molecular scissor.

### Formal Definition & Core Mechanics
Cas9 contains two independent endonuclease domains:
- **HNH domain** cleaves the **target strand** (hybridized to the sgRNA), 3 base pairs upstream of the PAM.
- **RuvC domain** cleaves the displaced **non-target strand** at the same position, producing a blunt **double-strand break (DSB)**.
Mutating one domain (e.g. `D10A` in RuvC) creates a single-strand **Cas9 nickase (`nCas9`)**; mutating both (`D10A` + `H840A`) yields catalytically dead **`dCas9`** for transcriptional control (`CRISPRi`/`CRISPRa`).

### Concrete Example & Intuition
Jinek et al. (2012) proved that simply swapping the 20-nt spacer on the `sgRNA` retargets HNH/RuvC cleavage to *any* DNA site next to an `NGG` PAM — eliminating months of custom zinc-finger/TALEN protein engineering.

### Pitfalls, Assumptions & Edge Cases
- Double-strand breaks trigger p53 DNA-damage responses and occasional large deletions or chromosomal translocations.""",
        "diagnostic_question": "Which DNA strand does each Cas9 domain (HNH vs. RuvC) cut, and what do you get when you mutate one vs. both domains?",
    },
    {
        "id": "nhej-hdr-dna-repair-editing",
        "title": "NHEJ & HDR Cellular DNA Repair Pathways",
        "domain": "Computational Biology",
        "subdomain": "Genome Engineering",
        "summary": "Exploiting cell-intrinsic Non-Homologous End Joining for gene knockouts and Homology-Directed Repair with donor templates for precise sequence edits.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["NHEJ", "HDR", "indels", "gene knockout", "DNA repair"],
        "resources": [
            {"title": "Wikipedia: Non-homologous end joining", "url": "https://en.wikipedia.org/wiki/Non-homologous_end_joining", "kind": "wiki"},
            {"title": "Wikipedia: Homology directed repair", "url": "https://en.wikipedia.org/wiki/Homology_directed_repair", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
[[cas9-hnh-ruvc-double-strand-cleavage|Cas9 cleavage]] only cuts DNA — the actual **genetic edit** is written by the host cell's emergency DNA repair machinery choosing between two competing pathways.

### Formal Definition & Core Mechanics
1. **NHEJ (Non-Homologous End Joining):** Fast, error-prone direct ligation active throughout the cell cycle; introduces small insertions/deletions (**indels**) that cause frameshift **gene knockouts**.
2. **HDR (Homology-Directed Repair):** High-fidelity recombination restricted to S/G2 phases that copies a supplied synthetic DNA **donor template** flanked by homology arms into the cut site for precise knock-ins.

### Concrete Example & Intuition
In Casgevy (the first FDA-approved CRISPR therapy for sickle cell disease), NHEJ disrupts the `BCL11A` erythroid enhancer to reactivate protective fetal hemoglobin without needing a donor template.

### Pitfalls, Assumptions & Edge Cases
- In non-dividing cells (neurons, cardiomyocytes), HDR is almost inactive while NHEJ dominates, motivating double-strand-break-free base and prime editing.""",
        "diagnostic_question": "Why is NHEJ used for gene knockouts while HDR is required for precise knock-ins, and why does HDR fail in non-dividing cells?",
    },
    {
        "id": "prime-editing-base-editing",
        "title": "Base Editing & Prime Editing",
        "domain": "Frontier Research",
        "subdomain": "Precision Genome Engineering",
        "summary": "Fusing Cas9 nickase to deaminases (base editing) or reverse transcriptase with a pegRNA (prime editing) to install exact edits without double-strand breaks.",
        "difficulty": 5,
        "estimated_hours": 2.5,
        "is_frontier": True,
        "satisfaction_status": "satisfied",
        "keywords": ["prime editing", "base editing", "pegRNA", "reverse transcriptase", "David Liu"],
        "resources": [
            {"title": "Search-and-replace genome editing without double-strand breaks or donor DNA (Anzalone et al., 2019, Nature)", "url": "https://www.nature.com/articles/s41586-019-1711-4", "kind": "paper"},
            {"title": "Wikipedia: Prime editing", "url": "https://en.wikipedia.org/wiki/Prime_editing", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Double-strand breaks in [[nhej-hdr-dna-repair-editing|NHEJ/HDR]] produce unwanted indel byproducts and cannot reliably make precise edits in post-mitotic tissues. **Base editing** and **prime editing** rewrite DNA directly via single-strand nicks.

### Formal Definition & Core Mechanics
- **Base Editors:** Fuse `nCas9` to a cytidine (`C·G → T·A`) or adenosine (`A·T → G·C`) deaminase to chemically convert single bases inside the R-loop editing window.
- **Prime Editors:** Fuse `nCas9` to an engineered **reverse transcriptase** guided by a **pegRNA** (encoding both target address and an RNA template of the desired edit). After nicking one strand, the reverse transcriptase writes the edited DNA flap directly onto the genome.

### Concrete Example & Intuition
Prime editing works like a molecular "search-and-replace" capable of all 12 base-to-base conversions plus targeted small insertions/deletions — theoretically addressing ~89% of known pathogenic human genetic variants.

### Pitfalls, Assumptions & Edge Cases
- Base editors can cause **bystander edits** when multiple identical bases sit inside the ~5-nt editing window; prime editors have lower raw efficiency and larger delivery payload size.""",
        "diagnostic_question": "How does prime editing achieve 'search-and-replace' genome editing without creating a double-strand break or requiring a separate DNA donor template?",
    },

    # =========================================================================
    # 8. Dropout & Batch Normalization (Srivastava 2014; Ioffe & Szegedy 2015)
    # =========================================================================
    {
        "id": "dropout-stochastic-subnetworks",
        "title": "Dropout & Stochastic Subnetwork Ensembling",
        "domain": "Machine Learning",
        "subdomain": "Regularization & Deep Learning",
        "summary": "Independently zeroing hidden activations with Bernoulli(1 - p) masks during training to prevent neuron co-adaptation and approximate exponential model averaging.",
        "difficulty": 3,
        "estimated_hours": 1.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["dropout", "Srivastava", "co-adaptation", "ensemble", "regularization"],
        "resources": [
            {"title": "Dropout: A Simple Way to Prevent Neural Networks from Overfitting (Srivastava et al., 2014, JMLR)", "url": "https://jmlr.org/papers/v15/srivastava14a.html", "kind": "paper"},
            {"title": "Wikipedia: Dilution (neural networks)", "url": "https://en.wikipedia.org/wiki/Dilution_(neural_networks)", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Deep neural networks trained via [[backpropagation|backpropagation]] can memorize training sets by forming brittle **co-adaptations** where neurons only work in concert with specific other neurons. **Dropout** adds multiplicative noise as a powerful [[regularization|regularizer]].

### Formal Definition & Core Mechanics
At each training step, sample an independent mask $m_i \\sim \\operatorname{Bernoulli}(1 - p)$ and compute $\\tilde{h} = \\frac{1}{1 - p}(m \\odot h)$ (**inverted dropout**, preserving $\\mathbb{E}[\\tilde{h}] = h$ so test-time inference requires zero rescaling). A network with $n$ hidden units implicitly trains an ensemble of $2^n$ weight-sharing subnetworks.

### Concrete Example & Intuition
With $p = 0.5$, every neuron must learn features that remain useful regardless of which random half of its peers is present, dramatically reducing overfitting on small-to-medium datasets.

### Pitfalls, Assumptions & Edge Cases
- In modern 1-epoch web-scale LLM pretraining (trillions of tokens), overfitting is rare, so dropout is often set to `0.0`.""",
        "diagnostic_question": "Why does inverted dropout divide surviving activations by (1 - p) during training, and what ensemble interpretation does dropout have?",
    },
    {
        "id": "inverted-dropout-mc-uncertainty",
        "title": "Monte Carlo Dropout & Epistemic Uncertainty",
        "domain": "Machine Learning",
        "subdomain": "Bayesian Deep Learning",
        "summary": "Keeping dropout active across T stochastic forward passes at test time to approximate Bayesian posterior predictive mean and epistemic uncertainty.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["MC Dropout", "epistemic uncertainty", "Gal Ghahramani", "Bayesian neural network"],
        "resources": [
            {"title": "Dropout as a Bayesian Approximation: Representing Model Uncertainty in Deep Learning (Gal & Ghahramani, 2016, arXiv:1506.02142)", "url": "https://arxiv.org/abs/1506.02142", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Standard neural networks output overconfident predictions on out-of-distribution inputs. Gal & Ghahramani (2016) proved that [[dropout-stochastic-subnetworks|dropout]] + $L_2$ weight decay is mathematically equivalent to variational inference (like [[vae|VAEs]]) over a deep Gaussian process!

### Formal Definition & Core Mechanics
Running $T$ stochastic forward passes with fresh dropout masks $m^{(t)}$ at test time yields approximate posterior predictive mean and **epistemic variance**:
$$\\hat{\\mu}(x) = \\frac{1}{T}\\sum_{t=1}^T f_{m^{(t)}}(x), \\qquad \\hat{\\sigma}^2_{\\text{epistemic}}(x) = \\frac{1}{T}\\sum_{t=1}^T \\left(f_{m^{(t)}}(x) - \\hat{\\mu}(x)\\right)^2$$

### Concrete Example & Intuition
On an in-distribution medical scan, all $T = 20$ masked subnetworks agree closely (low variance); on an anomalous scan far from training data, subnetworks disagree wildly, flagging the case for a human doctor.

### Pitfalls, Assumptions & Edge Cases
- MC Dropout tends to underestimate uncertainty compared to full Deep Ensembles, and multiplies inference latency by $T$.""",
        "diagnostic_question": "How does MC Dropout estimate epistemic uncertainty at test time without changing the training procedure?",
    },
    {
        "id": "batch-normalization-smoothing",
        "title": "Batch Normalization & Loss Landscape Smoothing",
        "domain": "Machine Learning",
        "subdomain": "Deep Optimization",
        "summary": "Normalizing activations across the mini-batch with learnable affine scale/shift (gamma, beta), dramatically improving loss smoothness and safe learning rates.",
        "difficulty": 4,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["BatchNorm", "Ioffe Szegedy", "Lipschitz smoothness", "Santurkar"],
        "resources": [
            {"title": "Batch Normalization: Accelerating Deep Network Training (Ioffe & Szegedy, 2015, arXiv:1502.03167)", "url": "https://arxiv.org/abs/1502.03167", "kind": "paper"},
            {"title": "How Does Batch Normalization Help Optimization? (Santurkar et al., 2018, arXiv:1805.11604)", "url": "https://arxiv.org/abs/1805.11604", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Deep CNNs trained with large learning rates frequently diverge due to sharp curvature. Complementing [[layer-normalization|LayerNorm]], **Batch Normalization** normalizes each channel across the mini-batch, drastically improving the effective [[l-smoothness|$L$-smoothness]] of the optimization landscape.

### Formal Definition & Core Mechanics
For a mini-batch $\\mathcal{B} = \\{x_1, \\dots, x_m\\}$ of channel activations, compute batch mean $\\mu_{\\mathcal{B}}$ and variance $\\sigma^2_{\\mathcal{B}}$:
$$\\hat{x}_i = \\frac{x_i - \\mu_{\\mathcal{B}}}{\\sqrt{\\sigma_{\\mathcal{B}}^2 + \\varepsilon}}, \\qquad y_i = \\gamma \\hat{x}_i + \\beta$$
At inference, fixed exponential moving averages $(\\mu_{\\text{pop}}, \\sigma^2_{\\text{pop}})$ are used. Santurkar et al. (2018) proved BatchNorm's primary benefit is **smoothing the loss and gradient Lipschitzness**, not reducing "internal covariate shift."

### Concrete Example & Intuition
With BatchNorm, ResNets tolerate 10× larger learning rates and converge in a fraction of the epochs while being far less sensitive to weight initialization scale.

### Pitfalls, Assumptions & Edge Cases
- Breaks down at tiny batch sizes ($m \\le 4$) where $\\mu_{\\mathcal{B}}, \\sigma^2_{\\mathcal{B}}$ are noisy, and couples examples across a batch — which is why Transformers use LayerNorm / RMSNorm instead.""",
        "diagnostic_question": "What did Santurkar et al. (2018) show is the true optimization mechanism behind BatchNorm's speedup, and why do Transformers prefer LayerNorm over BatchNorm?",
    },

    # =========================================================================
    # 9. MapReduce Distributed Dataflow (Dean & Ghemawat, 2004)
    # =========================================================================
    {
        "id": "partitioned-map-shuffle-reduce",
        "title": "MapReduce Dataflow (Map, Shuffle & Reduce)",
        "domain": "Computer Science",
        "subdomain": "Distributed Systems",
        "summary": "Functional parallel programming model splitting terabyte datasets into independent Map tasks, hash-partitioned Shuffle/Sort, and keyed Reduce aggregations.",
        "difficulty": 3,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["MapReduce", "shuffle", "hash partitioning", "distributed dataflow"],
        "resources": [
            {"title": "MapReduce: Simplified Data Processing on Large Clusters (Dean & Ghemawat, 2004, OSDI)", "url": "https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/", "kind": "paper"},
            {"title": "Wikipedia: MapReduce", "url": "https://en.wikipedia.org/wiki/MapReduce", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Processing petabytes of web crawl logs across thousands of commodity machines requires hiding parallelization, data locality (respecting [[computer-memory-hierarchy|storage/network hierarchies]]), and machine failures behind a simple [[dags-graph-algorithms|dataflow DAG]].

### Formal Definition & Core Mechanics
Users specify two pure functions:
- `Map(k1, v1) -> list(k2, v2)` applied in parallel to local input splits.
- **Shuffle & Sort:** Hash-partition intermediate keys via `hash(k2) mod R`, transfer partitions across the network, and sort by `k2`.
- `Reduce(k2, list(v2)) -> list(v3)` aggregates all values sharing the same key `k2`.

### Concrete Example & Intuition
Building a web inverted index maps each document to `(word, doc_id)` pairs, shuffles all occurrences of each word to the same reducer, and outputs sorted posting lists across 1,000+ machines.

### Pitfalls, Assumptions & Edge Cases
- **Key skew** (e.g. the word `"the"`) can overload a single reducer; iterative ML algorithms suffer from disk materialization between MapReduce stages (solved by Spark's in-memory RDDs).""",
        "diagnostic_question": "What happens during the Shuffle & Sort phase between Map and Reduce, and why can skewed keys create a bottleneck?",
    },
    {
        "id": "combiner-local-pre-aggregation",
        "title": "Map-Side Combiner Pre-Aggregation",
        "domain": "Computer Science",
        "subdomain": "Distributed Systems",
        "summary": "Running an associative, commutative partial reduction locally on each Mapper before network shuffle to slash cross-rack bandwidth.",
        "difficulty": 3,
        "estimated_hours": 1.0,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["combiner", "map-side aggregation", "monoid", "network shuffle"],
        "resources": [
            {"title": "MapReduce (Dean & Ghemawat, 2004, OSDI)", "url": "https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
In [[partitioned-map-shuffle-reduce|MapReduce]], network bisection bandwidth during the Shuffle phase is the dominant bottleneck. A **Combiner** pre-aggregates repeated keys locally on each mapper before a single byte hits the network.

### Formal Definition & Core Mechanics
When the Reduce operation is **associative and commutative** (a commutative semigroup/monoid, e.g. `sum`, `max`, `min`), the Combiner applies `Reduce` locally to each mapper's in-memory spill buffer, collapsing $k$ duplicate `(key, val)` pairs into one `(key, partial_agg)`.

### Concrete Example & Intuition
In WordCount, a mapper reading 100MB of English emits `("the", 1)` half a million times. A Combiner collapses that locally into a single `("the", 500000)` record, cutting network traffic by >100×!

### Pitfalls, Assumptions & Edge Cases
- **Non-associative ops break combiners!** Averaging partial averages (`mean([mean(A), mean(B)])`) gives the wrong answer unless you pass `(sum, count)` pairs.""",
        "diagnostic_question": "Why is it invalid to use a raw mean() function directly as a MapReduce Combiner, and how do you fix it?",
    },
    {
        "id": "straggler-mitigation-backup-tasks",
        "title": "Speculative Execution & Straggler Mitigation",
        "domain": "Computer Science",
        "subdomain": "Distributed Systems",
        "summary": "Launching duplicate backup tasks for slow tail workers and using immutable input splits for deterministic fault recovery across commodity clusters.",
        "difficulty": 4,
        "estimated_hours": 1.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["stragglers", "speculative execution", "backup tasks", "tail latency"],
        "resources": [
            {"title": "MapReduce (Dean & Ghemawat, 2004, OSDI)", "url": "https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
In a 1,000-machine job (like [[combiner-local-pre-aggregation|MapReduce]] or [[ring-all-reduce|distributed training]]), a single machine with a failing disk or CPU throttling — a **straggler** — can hold up the entire barrier by 5×. **Backup tasks** cut tail latency without special hardware.

### Formal Definition & Core Mechanics
Because Map and Reduce tasks are **pure, deterministic functions** reading immutable distributed filesystem splits and committing outputs via atomic file renames, the coordinator schedules duplicate **backup executions** for the last few slow tasks when a job nears completion. Whichever copy finishes first wins atomically.

### Concrete Example & Intuition
In Dean & Ghemawat's 1TB distributed sort benchmark, turning off backup tasks increased total job time by **44%** solely due to a handful of straggler disks.

### Pitfalls, Assumptions & Edge Cases
- Speculative execution does not help if a task is slow due to deterministic **data skew** (the backup copy will be equally slow, wasting cluster resources).""",
        "diagnostic_question": "Why does atomic output commit + deterministic pure tasks allow MapReduce to safely run duplicate backup tasks for stragglers?",
    },

    # =========================================================================
    # 10. Causal Inference: Pearl's Do-Calculus (Pearl, 1995 / 2009)
    # =========================================================================
    {
        "id": "structural-causal-models-d-separation",
        "title": "Structural Causal Models & d-Separation",
        "domain": "Mathematics",
        "subdomain": "Causal Inference",
        "summary": "Encoding causal mechanisms as functional assignments on a DAG and reading off all conditional independences via the graphical d-separation criterion.",
        "difficulty": 3,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["SCM", "d-separation", "collider", "confounder", "Pearl"],
        "resources": [
            {"title": "Causal Diagrams for Empirical Research (Pearl, 1995, Biometrika)", "url": "https://academic.oup.com/biomet/article/82/4/669/251647", "kind": "paper"},
            {"title": "Wikipedia: d-separation", "url": "https://en.wikipedia.org/wiki/Bayesian_network#d-separation", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Standard [[bayes-theorem|probability theory]] can only express passive correlation $P(Y \\mid X)$, never intervention. Judea Pearl's **Structural Causal Models (SCMs)** pair a [[dags-graph-algorithms|directed acyclic graph]] with structural equations $V_i = f_i(\\text{Pa}_i, U_i)$.

### Formal Definition & Core Mechanics
A path between $X$ and $Y$ is **blocked (d-separated)** by conditioning set $Z$ if it contains:
1. A **chain** ($A \\to B \\to C$) or **fork** ($A \\leftarrow B \\to C$) whose middle node $B \\in Z$, **OR**
2. A **collider** ($A \\to B \\leftarrow C$) such that neither $B$ nor any descendant of $B$ is in $Z$.
If every path between $X$ and $Y$ is blocked by $Z$, then $X \\perp\\!\\!\\perp Y \\mid Z$ in every distribution compatible with the DAG!

### Concrete Example & Intuition
**Collider bias (Berkson's paradox):** Talent ($A$) and Luck ($C$) are independent causes of Fame ($B$), so $A \\to B \\leftarrow C$. Conditioning on famous people ($B$) induces a spurious *negative* correlation between talent and luck!

### Pitfalls, Assumptions & Edge Cases
- Blindly conditioning on "all available covariates" can *open* a collider path and introduce bias where none existed.""",
        "diagnostic_question": "Why does conditioning on a middle node block a fork (A <- B -> C) but OPEN a collider (A -> B <- C)?",
    },
    {
        "id": "backdoor-frontdoor-adjustment",
        "title": "Backdoor & Frontdoor Adjustment Criteria",
        "domain": "Mathematics",
        "subdomain": "Causal Inference",
        "summary": "Graphical criteria identifying interventional effects P(Y | do(X)) from observational data by blocking confounding paths or mediating through an unconfounded mechanism.",
        "difficulty": 4,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "satisfaction_status": "satisfied",
        "keywords": ["backdoor criterion", "frontdoor criterion", "confounding", "do-operator"],
        "resources": [
            {"title": "Causal Diagrams for Empirical Research (Pearl, 1995)", "url": "https://academic.oup.com/biomet/article/82/4/669/251647", "kind": "paper"},
            {"title": "Wikipedia: Confounding", "url": "https://en.wikipedia.org/wiki/Confounding", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
When randomized controlled trials are unethical or impossible, how can we compute the causal effect $P(Y \\mid \\operatorname{do}(X = x))$ from observational data alone? Using [[structural-causal-models-d-separation|d-separation]], Pearl's **backdoor** and **frontdoor** criteria give exact adjustment formulas.

### Formal Definition & Core Mechanics
- **Backdoor Criterion:** If $Z$ contains no descendant of $X$ and blocks every path into $X$ (paths starting with $X \\leftarrow \\dots$), then:
$$P(Y \\mid \\operatorname{do}(x)) = \\sum_z P(Y \\mid x, z)\\, P(z)$$
- **Frontdoor Criterion:** Even with an *unobserved* confounder $U$ between $X$ and $Y$, if an observed mediator $M$ intercepts all directed paths $X \\to M \\to Y$ with no unblocked backdoor $X \\leftrightarrow M$ or $M \\leftrightarrow Y$ given $X$, then:
$$P(Y \\mid \\operatorname{do}(x)) = \\sum_m P(m \\mid x) \\sum_{x'} P(Y \\mid x', m)\\, P(x')$$

### Concrete Example & Intuition
Classic Smoking ($X$) $\\to$ Tar ($M$) $\\to$ Cancer ($Y$) with unobserved Genotype ($U$) confounding $X$ and $Y$: even without measuring $U$, frontdoor adjustment identifies the exact causal effect of smoking via tar deposits!

### Pitfalls, Assumptions & Edge Cases
- Adjusting for a **descendant** of $X$ (a mediator) removes part of the causal effect you are trying to measure.""",
        "diagnostic_question": "How does the frontdoor adjustment formula recover P(Y | do(x)) even when an unobserved confounder U affects both X and Y?",
    },
    {
        "id": "pearl-do-calculus-identifiability",
        "title": "Pearl's Do-Calculus & Causal Identifiability",
        "domain": "Frontier Research",
        "subdomain": "Causal Inference",
        "summary": "A sound and complete three-rule symbolic calculus transforming interventional queries P(Y | do(X)) into purely observational distributions on mutilated DAGs.",
        "difficulty": 5,
        "estimated_hours": 3.0,
        "is_frontier": True,
        "satisfaction_status": "satisfied",
        "keywords": ["do-calculus", "causal identifiability", "mutilated graph", "Pearl"],
        "resources": [
            {"title": "Causal Diagrams for Empirical Research (Pearl, 1995, Biometrika)", "url": "https://academic.oup.com/biomet/article/82/4/669/251647", "kind": "paper"},
            {"title": "Wikipedia: Causal inference", "url": "https://en.wikipedia.org/wiki/Causal_inference", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Many real causal graphs with hidden confounders satisfy neither the [[backdoor-frontdoor-adjustment|backdoor nor frontdoor]] criteria directly. Pearl's **do-calculus** generalizes both into a **complete** symbolic algebra for causal identifiability.

### Formal Definition & Core Mechanics
Writing $G_{\\overline{X}}$ (incoming edges to $X$ deleted) and $G_{\\underline{X}}$ (outgoing edges from $X$ deleted), three graphical d-separation rules manipulate `do()` expressions:
1. **Insertion/deletion of observations:** $P(y \\mid \\operatorname{do}(x), z, w) = P(y \\mid \\operatorname{do}(x), w)$ if $(Y \\perp\\!\\!\\perp Z \\mid X, W)_{G_{\\overline{X}}}$.
2. **Action/observation exchange:** $P(y \\mid \\operatorname{do}(x), \\operatorname{do}(z), w) = P(y \\mid \\operatorname{do}(x), z, w)$ if $(Y \\perp\\!\\!\\perp Z \\mid X, W)_{G_{\\overline{X}\\underline{Z}}}$.
3. **Insertion/deletion of actions:** $P(y \\mid \\operatorname{do}(x), \\operatorname{do}(z), w) = P(y \\mid \\operatorname{do}(x), w)$ if $(Y \\perp\\!\\!\\perp Z \\mid X, W)_{G_{\\overline{X}\\overline{Z(W)}}}$.

Huang & Valtorta (2006) and Shpitser & Pearl (2006) proved these 3 rules are **complete**: a causal effect is identifiable from observational data *if and only if* a sequence of Rules 1–3 eliminates all `do()` operators!

### Concrete Example & Intuition
Both the Backdoor formula (one application of Rule 2) and Frontdoor formula (a 4-step chain of Rules 2 and 3) are immediate corollaries of do-calculus.

### Pitfalls, Assumptions & Edge Cases
- Identifiability is nonparametric (holds for arbitrary nonlinear $f_i$), but assumes the causal graph structure itself is correctly specified.""",
        "diagnostic_question": "What does it mean that Pearl's three rules of do-calculus are sound and complete for nonparametric causal identifiability?",
    },
    {
        "id": "counterfactual-abduction-action-prediction",
        "title": "Structural Counterfactuals (Abduction–Action–Prediction)",
        "domain": "Frontier Research",
        "subdomain": "Causal Inference",
        "summary": "Answering individual-level 'what if' queries P(Y_x | X=x', Y=y') at Rung 3 of Pearl's Ladder of Causation via Abduction, Action, and Prediction.",
        "difficulty": 5,
        "estimated_hours": 2.5,
        "is_frontier": True,
        "satisfaction_status": "satisfied",
        "keywords": ["counterfactuals", "Ladder of Causation", "abduction", "potential outcomes"],
        "resources": [
            {"title": "Causality: Models, Reasoning, and Inference (Pearl, 2009)", "url": "https://bayes.cs.ucla.edu/BOOK-2K/", "kind": "textbook"},
            {"title": "Wikipedia: Counterfactual conditional", "url": "https://en.wikipedia.org/wiki/Counterfactual_conditional", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Even [[pearl-do-calculus-identifiability|do-calculus]] (Rung 2: population interventions) cannot answer unit-level retrospective questions like *"Joe took the drug and died; would Joe have lived had he not taken it?"* That requires **Rung 3: Structural Counterfactuals**.

### Formal Definition & Core Mechanics
Given an SCM $\\mathcal{M} = \\langle U, V, F, P(U) \\rangle$ and observed evidence $e = (X=x', Y=y')$, compute counterfactual $P(Y_x = y \\mid e)$ in three steps:
1. **Abduction:** Update exogenous noise prior $P(U)$ to posterior $P(U \\mid e)$ given what actually happened.
2. **Action:** Replace the structural equation for $X$ with constant $X := x$ (yielding mutilated model $\\mathcal{M}_x$).
3. **Prediction:** Propagate $P(U \\mid e)$ forward through $\\mathcal{M}_x$ to compute the distribution of $Y$.

### Concrete Example & Intuition
Counterfactuals unify Pearl's SCMs with Rubin's Potential Outcomes ($Y_1, Y_0$) and underpin legal **probability of necessity**, algorithmic fairness, and off-policy RL credit assignment.

### Pitfalls, Assumptions & Edge Cases
- Unlike Rung 2 interventions, Rung 3 counterfactuals generally depend on the exact functional form of $f_i$ and noise $U$, so two SCMs with identical interventional distributions can disagree on counterfactuals.""",
        "diagnostic_question": "What are the three steps (Abduction, Action, Prediction) of computing a structural counterfactual, and why can't Rung-2 interventions alone determine it?",
    },
]

LANDMARK_PAPERS_V2_EDGES: list[tuple[str, str, str, str]] = [
    # 1. NeRF
    ("fourier-analysis", "fourier-positional-encoding", "required", "Sinusoidal positional encoding lifts coordinates into multi-scale Fourier frequency bands"),
    ("backpropagation", "fourier-positional-encoding", "required", "Fourier features counter the low-frequency spectral bias of gradient-trained MLPs"),
    ("runge-kutta-adaptive-solvers", "volumetric-ray-marching", "recommended", "Discrete ray quadrature approximates continuous optical transmittance integrals"),
    ("vector-calculus-stokes", "volumetric-ray-marching", "required", "Volume rendering integrates density and radiance along 3D camera rays r(t) = o + td"),
    ("volumetric-ray-marching", "hierarchical-importance-sampling", "required", "Coarse ray weights w_i = T_i alpha_i define the piecewise-constant PDF for fine sampling"),
    ("central-limit-theorem", "hierarchical-importance-sampling", "recommended", "Importance sampling concentrates Monte Carlo ray samples where variance is highest"),
    ("fourier-positional-encoding", "neural-radiance-fields-nerf", "required", "NeRF encodes 5D (x, d) inputs with Fourier features to capture sharp scene geometry"),
    ("hierarchical-importance-sampling", "neural-radiance-fields-nerf", "required", "NeRF jointly trains coarse and importance-sampled fine radiance networks"),

    # 2. 3D Gaussian Splatting
    ("positive-semidefinite-matrices", "anisotropic-3d-gaussian-covariance", "required", "Factoring Sigma = R S S^T R^T guarantees positive semi-definiteness under SGD"),
    ("svd", "anisotropic-3d-gaussian-covariance", "recommended", "Ellipsoid rotation and principal axis scaling mirror orthogonal spectral decomposition"),
    ("anisotropic-3d-gaussian-covariance", "ewa-splatting-jacobian-projection", "required", "EWA splatting projects 3D anisotropic Gaussian covariances onto the 2D image plane"),
    ("jacobian-matrix", "ewa-splatting-jacobian-projection", "required", "Local affine linearization uses the Jacobian J of perspective projection"),
    ("fourier-analysis", "spherical-harmonics-view-radiance", "required", "Spherical harmonics generalize Fourier frequency bases to the unit sphere S^2"),
    ("hilbert-spaces", "spherical-harmonics-view-radiance", "required", "Spherical harmonics form a complete orthonormal basis for L^2(S^2)"),
    ("ewa-splatting-jacobian-projection", "tile-based-differentiable-rasterization", "required", "3DGS rasterizes 2D projected Gaussian ellipses per 16x16 screen tile"),
    ("spherical-harmonics-view-radiance", "tile-based-differentiable-rasterization", "required", "Each 3D Gaussian stores SH coefficients for fast view-dependent RGB evaluation"),
    ("gpu-shared-memory-tiling", "tile-based-differentiable-rasterization", "required", "Tile-based rasterization caches depth-sorted splats in GPU shared SRAM for 100+ FPS"),

    # 3. Bell's Theorem & CHSH
    ("quantum-entanglement", "epr-paradox-local-realism", "required", "EPR arises from perfect correlations in spatially separated entangled singlet pairs"),
    ("epr-paradox-local-realism", "chsh-bell-inequality", "required", "CHSH converts local hidden-variable factorizability into the testable bound |S| <= 2"),
    ("chsh-bell-inequality", "tsirelson-quantum-bound", "required", "Tsirelson proves the exact maximal quantum violation 2*sqrt(2) of the CHSH inequality"),
    ("pauli-clifford-group", "tsirelson-quantum-bound", "required", "Non-commuting Pauli observables (X, Z) saturate the 2*sqrt(2) CHSH operator norm"),
    ("tsirelson-quantum-bound", "device-independent-qkd", "required", "Approaching Tsirelson's bound self-tests entanglement and bounds eavesdropper information"),

    # 4. Shannon 1948
    ("kl-divergence", "mutual-information-channel-capacity", "required", "Mutual information is the KL divergence between joint P(X,Y) and product P(X)P(Y)"),
    ("shannon-entropy", "asymptotic-equipartition-property", "required", "The AEP concentrates probability mass on ~2^(n H(X)) typical sequences"),
    ("central-limit-theorem", "asymptotic-equipartition-property", "required", "Law-of-large-numbers concentration drives -1/n log p(X^n) -> H(X)"),
    ("asymptotic-equipartition-property", "shannon-source-coding-theorem", "required", "Indexing the typical set achieves lossless compression at H(X) bits/symbol"),
    ("mutual-information-channel-capacity", "shannon-noisy-channel-coding-theorem", "required", "Channel capacity C = max I(X;Y) sets the exact reliable transmission threshold"),
    ("asymptotic-equipartition-property", "shannon-noisy-channel-coding-theorem", "required", "Joint typicality decoding proves error probability vanishes for any rate R < C"),

    # 5. Byzantine Fault Tolerance & PBFT
    ("dags-graph-algorithms", "distributed-consensus-flp-impossibility", "required", "Distributed consensus coordinates message-passing replicas across a network graph"),
    ("distributed-consensus-flp-impossibility", "byzantine-generals-3f-plus-1-bound", "required", "Byzantine consensus extends crash-fault impossibility to adversarial f < N/3 bounds"),
    ("byzantine-generals-3f-plus-1-bound", "quorum-intersection-safety", "required", "With N = 3f + 1, any two 2f + 1 quorums intersect in at least one honest replica"),
    ("quorum-intersection-safety", "pbft-three-phase-commit", "required", "PBFT layers Prepare and Commit quorum intersections to preserve safety across View Changes"),

    # 6. Black-Scholes-Merton
    ("sdes", "geometric-brownian-motion", "required", "GBM applies Itô's lemma to the multiplicative asset SDE dS = mu S dt + sigma S dW"),
    ("geometric-brownian-motion", "delta-hedging-no-arbitrage", "required", "Dynamic delta hedging cancels the GBM dW_t term to form a locally riskless portfolio"),
    ("delta-hedging-no-arbitrage", "risk-neutral-girsanov-measure", "required", "No-arbitrage replication induces the equivalent risk-neutral martingale measure Q"),
    ("risk-neutral-girsanov-measure", "black-scholes-pde-formula", "required", "Evaluating discounted payoffs under Q (or the Feynman-Kac PDE) yields the Black-Scholes formula"),

    # 7. CRISPR-Cas9
    ("combinatorics", "dna-base-pairing-double-helix", "recommended", "4^20 quaternary sequence combinations give 20-nt guides genome-wide addressing specificity"),
    ("dna-base-pairing-double-helix", "crispr-pam-target-recognition", "required", "Cas9 tests 20-nt Watson-Crick RNA-DNA complementarity inside the R-loop after PAM binding"),
    ("multiple-sequence-alignment", "crispr-pam-target-recognition", "recommended", "Sequence homology alignment identifies conserved PAM motifs and off-target loci"),
    ("crispr-pam-target-recognition", "cas9-hnh-ruvc-double-strand-cleavage", "required", "Full R-loop zipping triggers allosteric docking of the HNH and RuvC nuclease domains"),
    ("boltzmann-conformational-ensembles", "cas9-hnh-ruvc-double-strand-cleavage", "recommended", "Conformational gating ensures HNH/RuvC only enter the active state upon seed matching"),
    ("cas9-hnh-ruvc-double-strand-cleavage", "nhej-hdr-dna-repair-editing", "required", "Cas9 double-strand breaks trigger cellular NHEJ knockouts or HDR template-guided edits"),
    ("nhej-hdr-dna-repair-editing", "prime-editing-base-editing", "required", "Base and prime editing bypass DSB-induced NHEJ indels using Cas9 nickase fusions"),

    # 8. Dropout & BatchNorm
    ("backpropagation", "dropout-stochastic-subnetworks", "required", "Dropout masks forward activations and backward gradients through random subnetworks"),
    ("regularization", "dropout-stochastic-subnetworks", "required", "Stochastic neuron masking regularizes deep networks against feature co-adaptation"),
    ("dropout-stochastic-subnetworks", "inverted-dropout-mc-uncertainty", "required", "MC Dropout keeps inverted dropout masks active at test time to sample subnetworks"),
    ("vae", "inverted-dropout-mc-uncertainty", "recommended", "Gal & Ghahramani interpret MC Dropout as approximate variational Bayesian inference"),
    ("layer-normalization", "batch-normalization-smoothing", "recommended", "BatchNorm normalizes across the mini-batch dimension rather than per-sample features"),
    ("l-smoothness", "batch-normalization-smoothing", "required", "BatchNorm accelerates deep training by tightening the effective Lipschitz smoothness of the loss"),

    # 9. MapReduce
    ("dags-graph-algorithms", "partitioned-map-shuffle-reduce", "required", "MapReduce executes parallel jobs as a two-stage Map -> Shuffle -> Reduce dataflow DAG"),
    ("computer-memory-hierarchy", "partitioned-map-shuffle-reduce", "required", "Data-local map tasks minimize disk and cross-rack network bandwidth bottlenecks"),
    ("partitioned-map-shuffle-reduce", "combiner-local-pre-aggregation", "required", "Combiners run associative partial reductions locally before the network Shuffle"),
    ("combiner-local-pre-aggregation", "straggler-mitigation-backup-tasks", "required", "MapReduce schedules speculative backup tasks to overcome slow tail workers"),
    ("ring-all-reduce", "straggler-mitigation-backup-tasks", "recommended", "Straggler mitigation addresses tail-latency synchronization barriers in distributed clusters"),

    # 10. Pearl's Causal Inference & Do-Calculus
    ("dags-graph-algorithms", "structural-causal-models-d-separation", "required", "SCMs represent causal mechanisms as directed acyclic graphs and test path blocking via d-separation"),
    ("bayes-theorem", "structural-causal-models-d-separation", "required", "Causal DAGs factorize joint probability distributions and conditional independences"),
    ("structural-causal-models-d-separation", "backdoor-frontdoor-adjustment", "required", "Backdoor and frontdoor criteria use d-separation to identify causal effects from observational data"),
    ("backdoor-frontdoor-adjustment", "pearl-do-calculus-identifiability", "required", "Do-calculus generalizes backdoor and frontdoor adjustment into a complete 3-rule algebra"),
    ("pearl-do-calculus-identifiability", "counterfactual-abduction-action-prediction", "required", "Structural counterfactuals ascend from Rung-2 do() interventions to Rung-3 unit-level queries"),
]
