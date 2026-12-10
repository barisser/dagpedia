"""
Atomic single-concept nodes for Smooth & Strongly Convex Optimization,
Performance Estimation Problems (PEP), Silver Stepsizes, and the paper:
"Certified Constant-Factor Improvements over Silver Gradient Schedules
Using Time-Varying Heavy-Ball" (Andrew Barisser, December 2026).

Strictly complies with all 5 rules in GRAPH_RULES.md:
1. One atomic concept per node (wiki-page scope)
2. Strict edge correctness & acyclicity
3. Feasible 1-step leaps only (difficulty(target) - difficulty(source) <= 1)
4. Complete prerequisite coverage (direct or transitive)
5. Substantive 4-section Learning Material with LaTeX & inline [[concept-id|Label]] links
"""

OPTIMIZATION_PAPER_NODES: list[dict] = [
    # ===================== LEVEL 3: BRIDGING FOUNDATIONS =====================
    {
        "id": "l-smoothness",
        "title": "L-Smoothness and the Descent Lemma",
        "domain": "Mathematics",
        "subdomain": "Convex Optimization",
        "summary": "Lipschitz-continuous gradients ||grad f(x) - grad f(y)|| <= L||x - y|| and the global quadratic upper bound.",
        "difficulty": 3,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["l-smoothness", "lipschitz gradient", "descent lemma", "smoothness"],
        "resources": [
            {"title": "Wikipedia: Lipschitz Continuity", "url": "https://en.wikipedia.org/wiki/Lipschitz_continuity", "kind": "wiki"},
            {"title": "Lectures on Convex Optimization (Nesterov)", "url": "https://link.springer.com/book/10.1007/978-3-319-91578-4", "kind": "textbook"},
        ],
        "learning_material": """### Motivation & Problem Statement
Knowing only that a function is differentiable (see [[gradient|Partial Derivatives and the Gradient]]) gives no global control over how fast the gradient can swing, so [[gradient-descent|Gradient Descent]] could overshoot arbitrarily. **L-smoothness** bounds curvature from above so step sizes can be chosen with worst-case guarantees.

### Formal Definition & Core Mechanics
A differentiable function $f: E \\to \\mathbb{R}$ on an inner product space is **$L$-smooth** if $\\|\\nabla f(x) - \\nabla f(y)\\| \\le L\\|x - y\\|$ for all $x, y \\in E$ (for twice-differentiable functions, $\\nabla^2 f(x) \\preceq L I$ in terms of the [[hessian-matrix|Hessian Matrix]]). Integrating along the segment from $x$ to $y$ yields the **Descent Lemma**:
$$f(y) \\le f(x) + \\langle \\nabla f(x), y - x \\rangle + \\frac{L}{2}\\|y - x\\|^2$$
Rescaling $f$ by $1/L$ normalizes any $L$-smooth problem to the $1$-smooth class $\\mathcal{F}_{0,1}$.

### Concrete Example & Intuition
For $f(x) = \\frac{1}{2}x^T Q x$, $L = \\lambda_{\\max}(Q)$. Plugging a gradient step $y = x - \\frac{1}{L}\\nabla f(x)$ into the Descent Lemma guarantees $f(y) \\le f(x) - \\frac{1}{2L}\\|\\nabla f(x)\\|^2$, proving strict descent for any step size $\\gamma \\in (0, 2/L)$.

### Pitfalls, Assumptions & Edge Cases
- $L$-smoothness does not require [[convexity|Convexity]], but combining both yields the much stronger [[baillon-haddad-cocoercivity|Baillon–Haddad Cocoercivity Theorem]].
- The Descent Lemma alone is too loose to capture accelerated or long-stepsize schedules like [[silver-stepsize-schedule|Silver Stepsizes]].""",
        "diagnostic_question": "Using the Descent Lemma, show why a gradient step x - (1/L) grad f(x) decreases f(x) by at least ||grad f(x)||^2 / (2L).",
    },
    {
        "id": "strong-convexity",
        "title": "Strong Convexity and Condition Number",
        "domain": "Mathematics",
        "subdomain": "Convex Optimization",
        "summary": "Global quadratic lower bound with curvature mu > 0, unique minimizers, and condition number kappa = L/mu.",
        "difficulty": 3,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["strong convexity", "condition number", "kappa", "quadratic lower bound"],
        "resources": [
            {"title": "Wikipedia: Convex Function (Strongly Convex)", "url": "https://en.wikipedia.org/wiki/Convex_function#Strongly_convex_functions", "kind": "wiki"},
            {"title": "Convex Optimization (Boyd & Vandenberghe)", "url": "https://web.stanford.edu/~boyd/cvxbook/", "kind": "textbook"},
        ],
        "learning_material": """### Motivation & Problem Statement
Plain [[convexity|Convexity]] allows arbitrarily flat valleys where distance $\\|x_k - x_\\star\\|$ decays slowly or minimizers are non-unique. **$\\mu$-strong convexity** imposes a uniform quadratic bowl from below, enabling linear (geometric) convergence rates.

### Formal Definition & Core Mechanics
A differentiable function $f$ is **$\\mu$-strongly convex** ($\\mu > 0$) iff for all $x, y \\in E$:
$$f(y) \\ge f(x) + \\langle \\nabla f(x), y - x \\rangle + \\frac{\\mu}{2}\\|y - x\\|^2$$
Equivalently, $\\nabla^2 f(x) \\succeq \\mu I$ (all [[eigenvalues|Eigenvalues]] of the [[hessian-matrix|Hessian Matrix]] are at least $\\mu$). When $f$ is also $L$-smooth ($f \\in \\mathcal{F}_{\\mu,L}$), its **condition number** is $\\kappa := L/\\mu \\ge 1$ and inverse condition number is $q := \\mu/L = 1/\\kappa \\in (0, 1)$.

### Concrete Example & Intuition
For $f(x, y) = \\frac{1}{2}(x^2 + 1000 y^2)$, $\\mu = 1$, $L = 1000$, and $\\kappa = 1000$. Standard constant-step [[gradient-descent|Gradient Descent]] contracts distance by $\\frac{\\kappa - 1}{\\kappa + 1} \\approx 1 - \\frac{2}{\\kappa}$, requiring $\\Theta(\\kappa \\log(1/\\varepsilon))$ iterations.

### Pitfalls, Assumptions & Edge Cases
- Rescaling $f$ by $1/L$ maps $\\mathcal{F}_{\\mu, L}$ without loss of generality to $\\mathcal{F}_{q, 1}$, where $q = 1/\\kappa$.
- Setting $q \\to 0^+$ recovers the smooth convex class $\\mathcal{F}_{0, 1}$ as a degenerate limit.""",
        "diagnostic_question": "Why does mu-strong convexity guarantee that the global minimizer x_star is unique?",
    },
    {
        "id": "positive-semidefinite-matrices",
        "title": "Positive Semidefinite and Gram Matrices",
        "domain": "Mathematics",
        "subdomain": "Linear Algebra",
        "summary": "Symmetric matrices with non-negative quadratic forms v^T M v >= 0, PSD cone S_+^n, and Gram representations G_ij = <v_i, v_j>.",
        "difficulty": 3,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["psd", "gram matrix", "positive semidefinite", "quadratic form"],
        "resources": [
            {"title": "Wikipedia: Gram Matrix", "url": "https://en.wikipedia.org/wiki/Gram_matrix", "kind": "wiki"},
            {"title": "Wikipedia: Definite Matrix", "url": "https://en.wikipedia.org/wiki/Definite_matrix", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Certifying non-negativity of a quadratic expression across an arbitrary (even infinite-dimensional) Hilbert space reduces directly to certifying that a finite symmetric **Gram matrix** is positive semidefinite (PSD).

### Formal Definition & Core Mechanics
A real symmetric matrix $M \\in \\mathbb{S}^n$ is **positive semidefinite** ($M \\succeq 0$) iff $v^T M v \\ge 0$ for all $v \\in \\mathbb{R}^n$, equivalently all [[eigenvalues|Eigenvalues]] of $M$ are $\\ge 0$, equivalently $M = B^T B$ is a **Gram matrix** with entries $M_{ij} = \\langle b_i, b_j \\rangle$.

### Concrete Example & Intuition
Given iterates and gradients $(x_0 - z, g_0, \\dots, g_m)$ in any real inner product space, every inner-product combination $\\sum_{a,b} S_{ab} \\langle u_a, u_b \\rangle$ is identically $\\ge 0$ if $S \\succeq 0$, because factoring $S = R^T R$ rewrites it as a sum of squared norms $\\sum_j \\|\\sum_a R_{ja} u_a\\|^2 \\ge 0$.

### Pitfalls, Assumptions & Edge Cases
- Checking only diagonal entries $M_{ii} \\ge 0$ is insufficient; Sylvester's criterion requires non-negativity of principal minors (or an exact [[cholesky-ldl-factorization|LDLᵀ Factorization]]).""",
        "diagnostic_question": "Why does factoring a symmetric matrix S = R^T R prove that sum_{a,b} S_{ab} <u_a, u_b> >= 0 in any real Hilbert space?",
    },
    {
        "id": "cholesky-ldl-factorization",
        "title": "Cholesky and LDLᵀ Factorization",
        "domain": "Mathematics",
        "subdomain": "Numerical Linear Algebra",
        "summary": "Triangular factorization S = R^T R and square-root-free S = L D L^T certifying strict positive definiteness over Q.",
        "difficulty": 3,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["cholesky", "ldl", "positive definite", "triangular factorization"],
        "resources": [
            {"title": "Wikipedia: Cholesky Decomposition", "url": "https://en.wikipedia.org/wiki/Cholesky_decomposition", "kind": "wiki"},
            {"title": "Numerical Linear Algebra (Trefethen & Bau)", "url": "https://people.maths.ox.ac.uk/trefethen/text.html", "kind": "textbook"},
        ],
        "learning_material": """### Motivation & Problem Statement
Computing [[eigenvalues|Eigenvalues]] numerically introduces floating-point rounding errors and cannot produce exact rational proofs. **LDLᵀ factorization** certifies strict positive definiteness ($S \\succ 0$) using purely rational arithmetic with zero square roots.

### Formal Definition & Core Mechanics
Every symmetric positive definite matrix $S \\in \\mathbb{S}^m_{++}$ factors uniquely as $S = L D L^T$, where $L$ is unit lower-triangular and $D = \\text{diag}(d_1, \\dots, d_m)$ has strictly positive pivots $d_j > 0$. Taking $R = D^{1/2} L^T$ gives the Cholesky factor $S = R^T R$.

### Concrete Example & Intuition
If $S \\in \\mathbb{Q}^{m \\times m}$ has exact rational entries, verifying $d_1, \\dots, d_m > 0$ via exact `Fraction` arithmetic proves $S \\succ 0$ with zero floating-point error.

### Pitfalls, Assumptions & Edge Cases
- **Denominator blowup**: On large rational Gram matrices (e.g., $16 \\times 16$ with 800-digit common denominators), exact $LDL^T$ produces intermediate numerators exceeding 4,000 digits—which motivates [[shifted-dyadic-cholesky-sdd|Shifted Dyadic-Cholesky / SDD Certification]].""",
        "diagnostic_question": "Why is LDL^T preferred over standard Cholesky R^T R when verifying positive definiteness in exact rational arithmetic?",
    },
    {
        "id": "diagonally-dominant-matrices",
        "title": "Strictly Diagonally Dominant Matrices",
        "domain": "Mathematics",
        "subdomain": "Linear Algebra",
        "summary": "Symmetric matrices with Delta_ii > sum_{j!=i} |Delta_ij|, Gershgorin positivity, and explicit pairwise-square SOS decomposition.",
        "difficulty": 3,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "keywords": ["diagonally dominant", "sdd", "gershgorin", "pairwise squares"],
        "resources": [
            {"title": "Wikipedia: Diagonally Dominant Matrix", "url": "https://en.wikipedia.org/wiki/Diagonally_dominant_matrix", "kind": "wiki"},
            {"title": "Wikipedia: Gershgorin Circle Theorem", "url": "https://en.wikipedia.org/wiki/Gershgorin_circle_theorem", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Verifying $M \\succ 0$ via exact [[cholesky-ldl-factorization|LDLᵀ Factorization]] requires rational divisions that can cause massive digit blowup. **Strictly diagonally dominant (SDD)** matrices certify positive definiteness using only additions and comparisons, with zero rational inversions.

### Formal Definition & Core Mechanics
A symmetric matrix $\\Delta \\in \\mathbb{S}^m$ is **strictly diagonally dominant** if $\\Delta_{ii} > \\sum_{j \\neq i} |\\Delta_{ij}|$ for every $i$. Every symmetric SDD matrix admits an explicit **pairwise sum-of-squares decomposition**:
$$\\sum_{i,j} \\Delta_{ij} \\langle u_i, u_j \\rangle = \\sum_{i < j} |\\Delta_{ij}| \\|u_i + \\text{sgn}(\\Delta_{ij}) u_j\\|^2 + \\sum_i \\left(\\Delta_{ii} - \\sum_{j \\neq i}|\\Delta_{ij}|\\right)\\|u_i\\|^2 > 0$$

### Concrete Example & Intuition
For a $2 \\times 2$ matrix with diagonal entries $5488, 10033$ and off-diagonal $2827$, both $5488 > 2827$ and $10033 > 2827$ hold immediately, certifying strict positive definiteness by inspection.

### Pitfalls, Assumptions & Edge Cases
- SDD is a *sufficient* condition for [[positive-semidefinite-matrices|PSD]], not necessary; combining an approximate dyadic Cholesky factor with an SDD residual ($\\tilde{S} = R_{\\mathbb{Q}}^T R_{\\mathbb{Q}} + \\Delta_{\\text{SDD}}$) captures general strictly positive definite matrices.""",
        "diagnostic_question": "Write down the explicit sum-of-squares decomposition for a symmetric 2x2 matrix with diagonal entries a, b > |c| and off-diagonal entry c.",
    },
    {
        "id": "polynomial-roots",
        "title": "Polynomial Roots and the Factor Theorem",
        "domain": "Mathematics",
        "subdomain": "Algebra",
        "summary": "Factoring degree-n polynomials over R and C via linear roots, multiplicity, and the Rational Root Theorem.",
        "difficulty": 2,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "keywords": ["polynomial roots", "factor theorem", "remainder theorem", "multiplicity", "polynomials"],
        "resources": [
            {"title": "Wikipedia: Factor Theorem", "url": "https://en.wikipedia.org/wiki/Factor_theorem", "kind": "wiki"},
            {"title": "Wikipedia: Root of a Polynomial", "url": "https://en.wikipedia.org/wiki/Zero_of_a_function#Polynomial_roots", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
[[quadratic-equations|Quadratic Equations]] have a closed-form formula, but polynomials of degree $n \\ge 5$ generally cannot be solved by radicals. To analyze, bound, and certify roots of higher-degree polynomials, we first need the algebraic link between roots and linear factors.

### Formal Definition & Core Mechanics
For a polynomial $P(x) = \\sum_{k=0}^n c_k x^k$ with $c_n \\neq 0$, a scalar $r$ is a **root** ($P(r) = 0$) if and only if $(x - r)$ divides $P(x)$ (**Factor Theorem**). The largest integer $m \\ge 1$ such that $(x - r)^m \\mid P(x)$ is the **multiplicity** of $r$. By the Fundamental Theorem of Algebra, $P$ has exactly $n$ roots in $\\mathbb{C}$ counted with multiplicity, and for real coefficients non-real roots occur in conjugate pairs.

### Concrete Example & Intuition
Consider $P(x) = x^3 - 4x^2 + 5x - 2$. Checking $P(1) = 0$ reveals the factor $(x - 1)$; polynomial division gives $P(x) = (x - 1)(x^2 - 3x + 2) = (x - 1)^2(x - 2)$, showing $r = 1$ has multiplicity $2$ and $r = 2$ is a simple root. For high-degree implicit curves (like quintics), [[descartes-rule-of-signs|Descartes' Rule of Signs]] and the [[sylvester-resultant|Sylvester Resultant]] let us isolate and certify roots without factoring them explicitly.

### Pitfalls, Assumptions & Edge Cases
- A root of even multiplicity touches the $x$-axis without changing sign, so sign-change checks alone ($P(a)P(b) < 0$) can miss double roots unless multiplicity is ruled out.""",
        "diagnostic_question": "Why does the Intermediate Value Theorem detect simple roots on an interval [a, b], whereas a root of multiplicity 2 can leave P(x) with the same sign on both sides?",
    },
    {
        "id": "descartes-rule-of-signs",
        "title": "Descartes' Rule of Signs",
        "domain": "Mathematics",
        "subdomain": "Algebra",
        "summary": "Bounding and isolating positive real roots of a polynomial by counting sign changes in its ordered coefficients.",
        "difficulty": 3,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "keywords": ["descartes rule of signs", "polynomial roots", "root isolation"],
        "resources": [
            {"title": "Wikipedia: Descartes' Rule of Signs", "url": "https://en.wikipedia.org/wiki/Descartes%27_rule_of_signs", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
When a certified optimization schedule is defined implicitly as a root of a high-degree polynomial (such as a quintic curve $P(q, t) = 0$ with no closed-form radical solution), we need an exact algebraic proof that a **unique** root exists in the target interval $(a, 1)$.

### Formal Definition & Core Mechanics
For a real polynomial $P(y) = \\sum_{k=0}^n c_k y^k$, the number of positive real roots (counted with multiplicity) is at most the number of sign changes $V(P)$ in the sequence of non-zero coefficients, and differs from $V(P)$ by an even integer.

### Concrete Example & Intuition
If a shifted polynomial $P(a + y)$ has descending coefficient signs $+, +, +, ?, -, -$, there is **exactly one sign change** regardless of the sign of `?`! Hence $P(t)$ has at most one root $t > a$; pairing this with $P(a) < 0 < P(1)$ proves existence and uniqueness of $t^* \\in (a, 1)$.

### Pitfalls, Assumptions & Edge Cases
- Descartes' rule counts roots on $(0, \\infty)$; to isolate roots on $(a, \\infty)$, always shift via $y = t - a$ first.""",
        "diagnostic_question": "Why does a coefficient sign pattern of (+, +, +, ?, -, -) guarantee exactly one sign change regardless of whether ? is positive, zero, or negative?",
    },
    {
        "id": "sylvester-resultant",
        "title": "Sylvester Matrix and Polynomial Resultant",
        "domain": "Mathematics",
        "subdomain": "Algebra",
        "summary": "Eliminating a variable between two polynomials via the determinant of the Sylvester matrix to certify non-vanishing signs.",
        "difficulty": 3,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["sylvester resultant", "resultant", "variable elimination", "polynomials"],
        "resources": [
            {"title": "Wikipedia: Resultant", "url": "https://en.wikipedia.org/wiki/Resultant", "kind": "wiki"},
            {"title": "Wikipedia: Sylvester Matrix", "url": "https://en.wikipedia.org/wiki/Sylvester_matrix", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
To prove that an algebraic expression $P(q, d(q)) < 0$ holds for **every** $q \\in (0, 1)$ when $d(q)$ is defined implicitly by another polynomial $R(q, c) = 0$, floating-point sampling can never give a proof. The **Sylvester resultant** eliminates the algebraic variable $c$ completely over $\\mathbb{Z}[u]$.

### Formal Definition & Core Mechanics
Given two polynomials $R(c)$ of degree $m$ and $M(c)$ of degree $n$, their **Sylvester matrix** is an $(m+n) \\times (m+n)$ matrix formed from shifted rows of their coefficients. Its determinant $\\text{Res}_c(R, M)$ vanishes if and only if $R$ and $M$ share a common root over $\\mathbb{C}$.

### Concrete Example & Intuition
If $\\text{Res}_c(R(u, c), M(u, c))$ factors into a polynomial $F(u)$ with strictly positive coefficients on an interval (verified via a Möbius shift $u = \\frac{2+y}{5+y}$), then $M(u, c)$ can *never* cross zero on that interval—so checking a single rational test point $q = 1/4$ certifies the sign for *all* $q \\in (0, 1)$.

### Pitfalls, Assumptions & Edge Cases
- Watch out for leading-coefficient vanishing (spurious factors at infinity) when clearing denominators before taking the resultant.""",
        "diagnostic_question": "If Res_c(R(u, c), M(u, c)) is strictly non-zero for all u in (a, b), how does checking a single point u_0 in (a, b) prove M(u, c(u)) < 0 on the entire interval?",
    },
    {
        "id": "huber-function",
        "title": "Huber Loss Function",
        "domain": "Mathematics",
        "subdomain": "Convex Optimization",
        "summary": "1-smooth convex function quadratic near zero (x^2/2) and linear outside (rho|x| - rho^2/2), extremal for first-order methods.",
        "difficulty": 3,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "keywords": ["huber function", "huber loss", "worst-case function", "extremal"],
        "resources": [
            {"title": "Wikipedia: Huber Loss", "url": "https://en.wikipedia.org/wiki/Huber_loss", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
Quadratics $f(x) = \\frac{L}{2}x^2$ only test how an optimization algorithm handles large curvature, whereas linear slopes test how fast it travels across flat regions. The **Huber function** interpolates both smoothly and is the exact worst-case adversarial function for smooth convex gradient methods.

### Formal Definition & Core Mechanics
For threshold $\\rho > 0$, the $1$-smooth convex Huber function $H_\\rho: \\mathbb{R} \\to \\mathbb{R}$ is:
$$H_\\rho(x) = \\begin{cases} \\frac{1}{2}x^2 & |x| \\le \\rho, \\\\ \\rho|x| - \\frac{1}{2}\\rho^2 & |x| > \\rho. \\end{cases}$$
Its gradient is clipped to $[-\\rho, \\rho]$, so it belongs to $\\mathcal{F}_{0,1}$ (satisfying [[l-smoothness|L-Smoothness]] with $L = 1$ and [[convexity|Convexity]]).

### Concrete Example & Intuition
If a schedule has total unit-gradient displacement $S = \\sum_k \\text{step}_k$, starting at $x_0 = 1$ on $H_\\delta$ with $\\delta = \\frac{1}{1+2S}$ keeps every iterate in the linear region ($1 - S\\delta \\ge \\delta$), yielding final objective gap $H_\\delta(x_N) = \\frac{\\delta}{2}$—providing sharp lower bounds and counterexamples (like $N = 3$ for balanced trees vs. OBS-F).

### Pitfalls, Assumptions & Edge Cases
- A method that only excels on quadratics (like constant-parameter [[polyak-heavy-ball|Polyak Heavy-Ball]]) can fail dramatically on Huber-like non-quadratic functions.""",
        "diagnostic_question": "Why does the Huber function H_delta(x) have Lipschitz gradient with L = 1 even though its second derivative is 0 for |x| > delta?",
    },

    # ===================== LEVEL 4: CLASSICAL FIRST-ORDER & PEP FOUNDATIONS =====================
    {
        "id": "baillon-haddad-cocoercivity",
        "title": "Baillon–Haddad Cocoercivity Theorem",
        "domain": "Mathematics",
        "subdomain": "Convex Analysis",
        "summary": "Exact characterization of 1-smooth convex functions via f(y) - f(x) - <g(x), y-x> - (1/2)||g(x)-g(y)||^2 >= 0.",
        "difficulty": 4,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["baillon-haddad", "cocoercivity", "interpolation", "f01"],
        "resources": [
            {"title": "Wikipedia: Convex Conjugate / Baillon-Haddad", "url": "https://en.wikipedia.org/wiki/Baillon%E2%80%93Haddad_theorem", "kind": "wiki"},
            {"title": "Smooth Strongly Convex Interpolation (Taylor, Hendrickx, Glineur, 2017)", "url": "https://arxiv.org/abs/1502.05666", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
The Descent Lemma of [[l-smoothness|L-Smoothness]] and the supporting hyperplane inequality of [[convexity|Convexity]] are weaker separately than together. **Baillon–Haddad cocoercivity** fuses both into a single tight pairwise inequality that *globally characterizes* the class $\\mathcal{F}_{0,1}$ on any [[hilbert-spaces|Hilbert Space]].

### Formal Definition & Core Mechanics
A differentiable function $f: E \\to \\mathbb{R}$ belongs to $\\mathcal{F}_{0,1}$ (convex and $1$-smooth) if and only if for all $x, y \\in E$:
$$I(x, y) := f(y) - f(x) - \\langle g(x), y - x \\rangle - \\frac{1}{2}\\|g(x) - g(y)\\|^2 \\ge 0$$
Adding $I(x, y) + I(y, x) \\ge 0$ immediately gives gradient cocoercivity $\\langle g(x) - g(y), x - y \\rangle \\ge \\|g(x) - g(y)\\|^2$.

### Concrete Example & Intuition
In [[performance-estimation-problem|PEP]] and Lean 4 formalization, $I(x, y) \\ge 0$ is the *only* assumption needed on $(f, g)$: every worst-case convergence theorem on $\\mathcal{F}_{0,1}$ is a non-negative conic combination of $I(x_i, x_j)$ terms plus a [[sum-of-squares-certificates|Sum-of-Squares Certificate]].

### Pitfalls, Assumptions & Edge Cases
- Notice $I(x, y)$ is **asymmetric** ($I(x, y) \\neq I(y, x)$): keeping both directions separate in PEP yields strictly tighter bounds than using only symmetric cocoercivity.""",
        "diagnostic_question": "How does summing I(x, y) + I(y, x) >= 0 immediately yield the cocoercivity inequality <g(x) - g(y), x - y> >= ||g(x) - g(y)||^2?",
    },
    {
        "id": "smooth-strongly-convex-interpolation",
        "title": "Smooth Strongly Convex Interpolation Conditions",
        "domain": "Mathematics",
        "subdomain": "Convex Analysis",
        "summary": "Exact necessary and sufficient pairwise inequality I_{q,1}(x, y) >= 0 characterizing F_{q,1} on real Hilbert spaces.",
        "difficulty": 4,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["interpolation", "taylor hendrickx glineur", "fq1", "strongly convex"],
        "resources": [
            {"title": "Smooth Strongly Convex Interpolation and Exact Worst-Case Performance (Taylor, Hendrickx, Glineur, 2017)", "url": "https://arxiv.org/abs/1502.05666", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
To formulate exact worst-case analysis on $\\mathcal{F}_{\\mu, L}$ (combining [[l-smoothness|L-Smoothness]] and [[strong-convexity|Strong Convexity]]), one needs necessary *and sufficient* conditions for a finite set of triples $\\{(x_i, g_i, f_i)\\}$ to be interpolated by some $f \\in \\mathcal{F}_{q, 1}$ ($q = \\mu/L \\in [0, 1)$).

### Formal Definition & Core Mechanics
Taylor, Hendrickx, and Glineur (2017) proved that $\\{(x_i, g_i, f_i)\\}$ is $\\mathcal{F}_{q, 1}$-interpolable iff for every pair $(i, j)$:
$$I_{q,1}(x, y) := f(y) - f(x) - \\langle g(x), y - x \\rangle - \\frac{\\|g(x) - g(y)\\|^2 + q\\|x - y\\|^2 - 2q\\langle g(x) - g(y), x - y \\rangle}{2(1 - q)} \\ge 0$$
At $q = 0$, this reduces identically to [[baillon-haddad-cocoercivity|Baillon–Haddad Cocoercivity]].

### Concrete Example & Intuition
Because these pairwise inequalities are *both necessary and sufficient*, the dual of the resulting [[performance-estimation-problem|PEP]] gives **exact** worst-case convergence rates (tight to the last decimal place) for any linear first-order method!

### Pitfalls, Assumptions & Edge Cases
- The denominator $2(1 - q)$ requires $q < 1$ (since $q = 1$ forces $f(x) = \\frac{1}{2}\\|x - x_\\star\\|^2 + c$ identically).""",
        "diagnostic_question": "Verify that setting q = 0 in I_{q,1}(x, y) recovers the Baillon-Haddad inequality I(x, y) >= 0.",
    },
    {
        "id": "semidefinite-programming",
        "title": "Semidefinite Programming (SDP)",
        "domain": "Mathematics",
        "subdomain": "Optimization",
        "summary": "Convex optimization over the cone of positive semidefinite matrices with linear objectives and LMI constraints.",
        "difficulty": 4,
        "estimated_hours": 4.0,
        "is_frontier": False,
        "keywords": ["sdp", "semidefinite programming", "lmi", "convex optimization"],
        "resources": [
            {"title": "Wikipedia: Semidefinite Programming", "url": "https://en.wikipedia.org/wiki/Semidefinite_programming", "kind": "wiki"},
            {"title": "Convex Optimization Ch. 4.6 (Boyd & Vandenberghe)", "url": "https://web.stanford.edu/~boyd/cvxbook/", "kind": "textbook"},
        ],
        "learning_material": """### Motivation & Problem Statement
Linear programming optimizes over non-negative vectors $x \\ge 0$. **Semidefinite Programming (SDP)** generalizes this to optimizing a linear function over [[positive-semidefinite-matrices|Positive Semidefinite Matrices]] $X \\succeq 0$, enabling tractable worst-case algorithm analysis and polynomial optimization.

### Formal Definition & Core Mechanics
A primal SDP minimizes $\\langle C, X \\rangle = \\text{tr}(CX)$ subject to linear equalities $\\text{tr}(A_i X) = b_i$ and $X \\succeq 0$. Via [[lagrange-multipliers|Lagrange Multipliers and Duality]], its dual maximizes $b^T y$ subject to the Linear Matrix Inequality (LMI) $C - \\sum_i y_i A_i \\succeq 0$.

### Concrete Example & Intuition
In [[performance-estimation-problem|PEP]], the primal SDP searches over Gram matrices $G \\succeq 0$ of worst-case iterates and gradients, while the **dual SDP** automatically synthesizes a human- and machine-verifiable convergence proof!

### Pitfalls, Assumptions & Edge Cases
- Interior-point SDP solvers return floating-point duals (accurate to $\\sim 10^{-8}$); turning them into formal proofs requires exact rational lifting (see [[sum-of-squares-certificates|Sum-of-Squares Certificates]]).""",
        "diagnostic_question": "In Performance Estimation Problems, what do the primal SDP solution and the dual SDP solution each represent?",
    },
    {
        "id": "sum-of-squares-certificates",
        "title": "Sum-of-Squares (SOS) Certificates",
        "domain": "Mathematics",
        "subdomain": "Optimization & Algebra",
        "summary": "Certifying global non-negativity of polynomials or quadratic forms via PSD Gram matrices S = R^T R.",
        "difficulty": 4,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["sos", "sum of squares", "certificates", "gram matrix"],
        "resources": [
            {"title": "Wikipedia: Sum-of-Squares Optimization", "url": "https://en.wikipedia.org/wiki/Sum-of-squares_optimization", "kind": "wiki"},
            {"title": "Semidefinite Optimization and Convex Algebraic Geometry (Blekherman, Parrilo, Thomas)", "url": "https://epubs.siam.org/doi/book/10.1137/1.9781611972290", "kind": "textbook"},
        ],
        "learning_material": """### Motivation & Problem Statement
Proving that a multivariate polynomial or Hilbert-space quadratic expression is globally $\\ge 0$ is NP-hard in general. Writing it as a **Sum of Squares (SOS)** provides an immediately checkable algebraic proof certificate found via [[semidefinite-programming|Semidefinite Programming]].

### Formal Definition & Core Mechanics
An expression $v^T S v$ is a sum of squares iff $S \\succeq 0$. Factoring $S = R^T R$ (via [[cholesky-ldl-factorization|Cholesky / LDLᵀ Factorization]]) yields $v^T S v = \\|Rv\\|^2 = \\sum_j (r_j^T v)^2 \\ge 0$ identically.

### Concrete Example & Intuition
To certify an $m$-step optimization bound in Lean 4 without trusting any numerical solver, one exhibits exact non-negative multipliers $\\lambda_{ij} \\ge 0$ on interpolation inequalities plus an exact rational SOS decomposition of the remaining Gram matrix $S_{\\text{grad}}$.

### Pitfalls, Assumptions & Edge Cases
- Naive exact rational $LDL^T$ can suffer severe bit-length explosion on large matrices, motivating [[shifted-dyadic-cholesky-sdd|Shifted Dyadic-Cholesky / SDD Certification]].""",
        "diagnostic_question": "Why does an exact rational SOS certificate eliminate the need to trust the numerical SDP solver that discovered it?",
    },
    {
        "id": "exact-polynomial-root-certification",
        "title": "Exact Algebraic Root Isolation and Sign Certification",
        "domain": "Mathematics",
        "subdomain": "Computer Algebra",
        "summary": "Certifying existence, uniqueness, and strict sign inequalities of implicit algebraic roots over Q using Descartes' rule and resultants.",
        "difficulty": 4,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["root isolation", "algebraic curves", "zero-float", "descartes", "resultant"],
        "resources": [
            {"title": "Wikipedia: Real-Root Isolation", "url": "https://en.wikipedia.org/wiki/Real-root_isolation", "kind": "wiki"},
        ],
        "learning_material": """### Motivation & Problem Statement
By Abel–Ruffini, roots of degree $\\ge 5$ polynomials generally have no closed-form radical formulas. Yet frontier optimization blocks (like [[quintic-heavy-ball-block-b2|Quintic Heavy-Ball Block B₂(q)]]) live on degree-5 algebraic curves $P(q, t) = 0$ and must be certified across all $q \\in (0, 1)$ with **zero floating-point arithmetic**.

### Formal Definition & Core Mechanics
Combining [[descartes-rule-of-signs|Descartes' Rule of Signs]] (on a shifted polynomial $P(a + y)$ to prove uniqueness) with the [[sylvester-resultant|Sylvester Resultant]] (to eliminate algebraic sub-expressions and certify non-vanishing on $(a, 1)$) produces machine-checkable proofs of strict sign inequalities for all parameters simultaneously.

### Concrete Example & Intuition
Using a rational Weierstrass substitution $u = \\sqrt{1 + (1-q)^2} - (1-q)$ eliminates square roots in $q$ and turns algebraic inequalities into pure polynomial positivity over $\\mathbb{Z}[u]$.

### Pitfalls, Assumptions & Edge Cases
- Always verify endpoint signs and check for denominator zeros introduced during variable substitutions.""",
        "diagnostic_question": "How do Descartes' rule of signs and the Sylvester resultant work together to certify a root on a quintic curve for all q in (0, 1)?",
    },
    {
        "id": "polyak-heavy-ball",
        "title": "Polyak Heavy-Ball Method",
        "domain": "Mathematics",
        "subdomain": "First-Order Optimization",
        "summary": "Momentum iteration x_{k+1} = x_k - gamma_k g(x_k) + beta_k(x_k - x_{k-1}) evaluating gradients strictly at primary iterates x_k.",
        "difficulty": 4,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["heavy-ball", "polyak momentum", "momentum", "first-order methods"],
        "resources": [
            {"title": "Wikipedia: Stochastic Gradient Descent (Momentum)", "url": "https://en.wikipedia.org/wiki/Stochastic_gradient_descent#Momentum", "kind": "wiki"},
            {"title": "Some Methods of Speeding Up the Convergence of Iteration Methods (Polyak, 1964)", "url": "https://doi.org/10.1016/0041-5553(64)90137-5", "kind": "paper"},
            {"title": "Analysis and Design of Optimization Algorithms via IQCs (Lessard, Recht, Packard, 2016)", "url": "https://arxiv.org/abs/1408.3595", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Standard [[gradient-descent|Gradient Descent]] zig-zags across ill-conditioned ravines. Boris Polyak (1964) added an inertial velocity term $\\beta_k(x_k - x_{k-1})$ that achieves the optimal $O(\\sqrt{\\kappa}\\log(1/\\varepsilon))$ rate on strongly convex quadratics.

### Formal Definition & Core Mechanics
Starting from $x_{-1} = x_0$ with $\\beta_0 = 0$:
$$x_{k+1} = x_k - \\gamma_k \\nabla f(x_k) + \\beta_k(x_k - x_{k-1})$$
Crucially, unlike [[nesterov-accelerated-gradient|Nesterov's AGD]], Heavy-Ball evaluates $\\nabla f$ **strictly at the primary iterate $x_k$** rather than an extrapolated point $y_k \\neq x_k$.

### Concrete Example & Intuition
Beyond quadratics, *constant-parameter* Heavy-Ball loses its $\\sqrt{\\kappa}$ acceleration: aggressive constant momentum can even diverge on non-quadratic smooth convex functions (Lessard–Recht–Packard, 2016), and Hernanz (2026) pinned its worst-case constant-parameter contraction on $\\mathcal{F}_{\\mu, L}$ to $\\Omega(\\kappa \\log(1/\\varepsilon))$. Permitting **time-varying** $(\\gamma_k, \\beta_k)$ breaks this barrier!

### Pitfalls, Assumptions & Edge Cases
- On $\\mathcal{F}_{0, L}$, constant Heavy-Ball only achieves $O(1/N)$ on the Cesàro average; escaping $O(1/N)$ requires multi-step non-monotone schedules (see [[one-step-heavy-ball-lyapunov-obstruction|One-Step Lyapunov Obstruction]]).""",
        "diagnostic_question": "What structural difference separates Polyak Heavy-Ball from Nesterov's Accelerated Gradient, and why does constant Heavy-Ball fail to achieve O(sqrt(kappa) log(1/eps)) globally on F_{mu,L}?",
    },
    {
        "id": "nesterov-accelerated-gradient",
        "title": "Nesterov's Accelerated Gradient (AGD)",
        "domain": "Mathematics",
        "subdomain": "First-Order Optimization",
        "summary": "Extrapolated momentum method evaluating gradients at auxiliary points y_k != x_k to achieve optimal O(1/N^2) and O(sqrt(kappa) log(1/eps)) rates.",
        "difficulty": 4,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["nesterov", "agd", "accelerated gradient", "extrapolation"],
        "resources": [
            {"title": "Wikipedia: Gradient Descent (Nesterov)", "url": "https://en.wikipedia.org/wiki/Gradient_descent", "kind": "wiki"},
            {"title": "A Method for Solving the Convex Programming Problem with Convergence Rate O(1/k^2) (Nesterov, 1983)", "url": "https://www.mathnet.ru/eng/dan46009", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
On [[l-smoothness|L-smooth]] [[convexity|convex]] functions, plain [[gradient-descent|Gradient Descent]] converges at $O(1/N)$, far from the oracle lower bound $\\Omega(1/N^2)$. Nesterov (1983) closed this gap by evaluating the gradient at an **extrapolated look-ahead point** $y_k$.

### Formal Definition & Core Mechanics
$$y_k = x_k + \\beta_k(x_k - x_{k-1}), \\qquad x_{k+1} = y_k - \\frac{1}{L}\\nabla f(y_k)$$
This attains $O(1/N^2)$ on $\\mathcal{F}_{0, L}$ and $O(\\sqrt{\\kappa}\\log(1/\\varepsilon))$ on $\\mathcal{F}_{\\mu, L}$ ([[strong-convexity|Strong Convexity]]), serving as the theoretical benchmark above un-extrapolated methods like [[polyak-heavy-ball|Polyak Heavy-Ball]] and [[silver-stepsize-schedule|Silver Stepsizes]].

### Concrete Example & Intuition
Evaluating $\\nabla f$ at $y_k$ applies a "look-ahead brake" before overshooting, stabilizing oscillations that cause constant Heavy-Ball to diverge on non-quadratic functions.

### Pitfalls, Assumptions & Edge Cases
- AGD is optimal in asymptotic rate, but its constant factor can still be sharpened by $2\\times$ via [[optimized-gradient-method|OGM]] ($\\mu = 0$) and [[information-theoretic-exact-method|ITEM]] ($\\mu > 0$).""",
        "diagnostic_question": "Why does evaluating the gradient at the extrapolated point y_k = x_k + beta_k(x_k - x_{k-1}) stabilize Nesterov AGD compared to Polyak Heavy-Ball?",
    },
    {
        "id": "lyapunov-potential-analysis",
        "title": "Lyapunov Potential Analysis for First-Order Methods",
        "domain": "Mathematics",
        "subdomain": "Optimization Theory",
        "summary": "Proving convergence rates via non-increasing energy functionals V_{k+1} <= V_k combining objective gap and squared distance.",
        "difficulty": 4,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["lyapunov", "potential function", "energy functional", "convergence proof"],
        "resources": [
            {"title": "Wikipedia: Lyapunov Function", "url": "https://en.wikipedia.org/wiki/Lyapunov_function", "kind": "wiki"},
            {"title": "Understanding Accelerated Optimization via Lyapunov Functions (Bansal & Gupta, 2019)", "url": "https://arxiv.org/abs/1712.06127", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
To prove a convergence rate $f(x_N) - f(x_\\star) \\le O(1/A_N)$ for an iterative method, one constructs a non-negative **Lyapunov potential** $V_k$ such that $V_{k+1} \\le V_k$ at every step, telescoping $V_N \\le V_0$.

### Formal Definition & Core Mechanics
A typical one-step rank-1 state-only quadratic potential has the form:
$$V_k := A_k (f(x_k) - f(x_\\star)) + \\frac{1}{2}\\|a_k(x_k - x_\\star) + b_k(x_k - x_{k-1})\\|^2$$
Proving $V_{k+1} \\le V_k$ via [[baillon-haddad-cocoercivity|Baillon–Haddad Cocoercivity]] checks that $V_k - V_{k+1} - \\sum \\lambda_{ij} I(x_i, x_j)$ is a PSD quadratic form.

### Concrete Example & Intuition
While one-step Lyapunov potentials easily prove $O(1/N^2)$ for [[nesterov-accelerated-gradient|Nesterov AGD]], they hit a fundamental algebraic wall for deterministic [[polyak-heavy-ball|Heavy-Ball]] (see [[one-step-heavy-ball-lyapunov-obstruction|One-Step Lyapunov Obstruction]]), requiring multi-step non-monotone gluing!

### Pitfalls, Assumptions & Edge Cases
- A method can oscillate non-monotonically inside a multi-step block while still achieving strong net contraction at block boundaries.""",
        "diagnostic_question": "Why does V_{k+1} <= V_k with V_k = A_k(f(x_k) - f(x_star)) + (1/2)||z_k||^2 immediately imply f(x_N) - f(x_star) <= V_0 / A_N?",
    },
    {
        "id": "performance-estimation-problem",
        "title": "Performance Estimation Problem (PEP)",
        "domain": "Mathematics",
        "subdomain": "Optimization Theory",
        "summary": "Drori–Teboulle SDP framework computing exact worst-case convergence bounds of first-order methods over interpolation constraints.",
        "difficulty": 4,
        "estimated_hours": 4.0,
        "is_frontier": False,
        "keywords": ["pep", "performance estimation problem", "drori teboulle", "worst-case analysis"],
        "resources": [
            {"title": "Performance of First-Order Methods for Smooth Convex Minimization (Drori & Teboulle, 2014)", "url": "https://arxiv.org/abs/1206.3209", "kind": "paper"},
            {"title": "Smooth Strongly Convex Interpolation and Exact Worst-Case Performance (Taylor, Hendrickx, Glineur, 2017)", "url": "https://arxiv.org/abs/1502.05666", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Classical hand-crafted convergence proofs often leave loose constant factors and miss unexpected acceleration phenomena (like long-stepsize hedging). **Performance Estimation Problems (PEP)** cast finding the exact worst-case function for a fixed algorithm as a tractable [[semidefinite-programming|Semidefinite Program]].

### Formal Definition & Core Mechanics
For an $N$-step linear first-order method on $\\mathcal{F}_{q,1}$, maximizing $f(x_N) - f(x_\\star)$ (or $\\|x_N - x_\\star\\|^2$) subject to $\\|x_0 - x_\\star\\|^2 \\le 1$ and the exact pairwise [[smooth-strongly-convex-interpolation|Interpolation Conditions]] $I_{q,1}(x_i, x_j) \\ge 0$ lifts into an exact convex SDP over the Gram matrix $G \\succeq 0$ of $(x_0 - x_\\star, g_0, \\dots, g_N)$.

### Concrete Example & Intuition
Every feasible dual solution $(\\lambda_{ij} \\ge 0, S \\succeq 0)$ of the PEP SDP is simultaneously a **dimension-independent Hilbert-space convergence proof**! PEP led directly to [[optimized-gradient-method|OGM]], [[information-theoretic-exact-method|ITEM]], and [[silver-stepsize-schedule|Silver Stepsizes]].

### Pitfalls, Assumptions & Edge Cases
- Optimizing *over* the algorithm parameters $(\\gamma_k, \\beta_k)$ makes the outer problem non-convex, though for any fixed schedule the inner PEP evaluation is a convex SDP.""",
        "diagnostic_question": "Why does the PEP SDP hold identically in any Hilbert space dimension d >= N + 1?",
    },

    # ===================== LEVEL 5: FRONTIER FIRST-ORDER METHODS =====================
    {
        "id": "optimized-gradient-method",
        "title": "Optimized Gradient Method (OGM)",
        "domain": "Frontier Research",
        "subdomain": "Convex Optimization",
        "summary": "Kim–Fessler optimal 3-point first-order method on F_{0,L}, improving Nesterov AGD's worst-case constant by 2x via PEP.",
        "difficulty": 5,
        "estimated_hours": 3.5,
        "is_frontier": True,
        "keywords": ["ogm", "kim fessler", "optimal first-order method"],
        "resources": [
            {"title": "Optimized First-Order Methods for Smooth Convex Minimization (Kim & Fessler, 2016)", "url": "https://arxiv.org/abs/1406.5468", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Discovered via the [[performance-estimation-problem|Performance Estimation Problem]], **Kim–Fessler OGM** achieves the exact minimax-optimal worst-case objective bound among all $N$-step first-order methods on $\\mathcal{F}_{0,L}$, cutting [[nesterov-accelerated-gradient|Nesterov AGD]]'s constant in half.

### Formal Definition & Core Mechanics
Using the sequence $\\theta_0 = 1$, $\\theta_{k+1} = \\frac{1 + \\sqrt{1 + 4\\theta_k^2}}{2}$ (with a terminal factor $\\theta_N = \\frac{1 + \\sqrt{1 + 8\\theta_{N-1}^2}}{2}$), OGM guarantees:
$$f(x_N) - f(x_\\star) \\le \\frac{L\\|x_0 - x_\\star\\|^2}{2\\theta_N^2} \\approx \\frac{L\\|x_0 - x_\\star\\|^2}{2(N+1)^2}$$

### Concrete Example & Intuition
At $N = 2$ starting from rest, any 2-query first-order method fits [[polyak-heavy-ball|Polyak Heavy-Ball]]—which is why 2-step certified Heavy-Ball matches OGM's $0.061894$ bound to within $0.05\\%$, whereas for $N \\ge 3$ Heavy-Ball is strictly constrained to a lower-dimensional manifold.

### Pitfalls, Assumptions & Edge Cases
- OGM requires evaluating gradients at extrapolated points $y_k \\neq x_k$ and is tailored to $\\mu = 0$; its strongly convex counterpart is [[information-theoretic-exact-method|ITEM]].""",
        "diagnostic_question": "Why can 2-step Heavy-Ball starting from rest match 2-step OGM, whereas for N >= 3 Heavy-Ball cannot represent OGM?",
    },
    {
        "id": "information-theoretic-exact-method",
        "title": "Information-Theoretic Exact Method (ITEM)",
        "domain": "Frontier Research",
        "subdomain": "Convex Optimization",
        "summary": "Taylor–Drori optimal first-order method for worst-case distance contraction on F_{mu,L} matching the information-theoretic lower bound.",
        "difficulty": 5,
        "estimated_hours": 4.0,
        "is_frontier": True,
        "keywords": ["item", "taylor drori", "strongly convex optimal"],
        "resources": [
            {"title": "An Optimal Gradient Method for Smooth Strongly Convex Minimization (Taylor & Drori, 2023)", "url": "https://arxiv.org/abs/2101.09741", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Just as [[optimized-gradient-method|OGM]] is exact-optimal for smooth convex objective minimization, **ITEM** (Taylor & Drori, 2023) achieves the exact information-theoretic optimal squared-distance contraction $\\|x_N - x_\\star\\|^2 \\le \\frac{1}{1 + q A_N}\\|x_0 - x_\\star\\|^2$ on $\\mathcal{F}_{q, 1}$ ([[smooth-strongly-convex-interpolation|Smooth Strongly Convex Interpolation]]).

### Formal Definition & Core Mechanics
ITEM updates three intertwined sequences $(x_k, y_k, z_k)$ with exact PEP-derived coefficients, attaining $O(\\sqrt{\\kappa}\\log(1/\\varepsilon))$ with the sharp optimal constant at every finite $N$.

### Concrete Example & Intuition
At $N = 2$ starting from rest, specializing the [[unified-two-step-heavy-ball-closing|Unified 2-Step Closing C₂(q, t)]] to $t = q$ recovers the exact 2-query ITEM schedule as a standalone 2-step Heavy-Ball method with $\\beta_1 \\in (0, \\sqrt{5} - 2)$, strictly beating optimal 2-step GD for every $\\kappa > 1$!

### Pitfalls, Assumptions & Edge Cases
- For $N \\ge 3$, ITEM requires extrapolated queries $y_k \\neq x_k$ outside the Heavy-Ball class.""",
        "diagnostic_question": "What does ITEM optimize (objective gap vs. distance to x_star), and how does it relate to 2-step Heavy-Ball at N = 2?",
    },
    {
        "id": "silver-stepsize-schedule",
        "title": "Silver Stepsize Schedule",
        "domain": "Frontier Research",
        "subdomain": "Convex Optimization",
        "summary": "Altschuler–Parrilo recursive long-stepsize plain GD schedule achieving O(N^(-p_S)) (p_S = log_2(1+sqrt(2)) ~ 1.2716) without momentum.",
        "difficulty": 5,
        "estimated_hours": 4.5,
        "is_frontier": True,
        "keywords": ["silver stepsize", "altschuler parrilo", "stepsize hedging", "silver ratio"],
        "resources": [
            {"title": "Acceleration by Stepsize Hedging I (Altschuler & Parrilo, 2025)", "url": "https://arxiv.org/abs/2309.07879", "kind": "paper"},
            {"title": "Acceleration by Stepsize Hedging II: Smooth Convex (Altschuler & Parrilo, 2025)", "url": "https://arxiv.org/abs/2309.16530", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
For decades it was assumed plain gradient descent ($\\beta_k \\equiv 0$) could not beat $O(1/N)$ on $\\mathcal{F}_{0,L}$ or $O(\\kappa \\log(1/\\varepsilon))$ on $\\mathcal{F}_{\\mu, L}$. Using [[performance-estimation-problem|PEP]], Altschuler and Parrilo discovered that fractal **time-varying long stepsizes** ($\\gamma_k > 2/L$ that temporarily overshoot!) hedge between steep and flat curvatures to accelerate plain GD.

### Formal Definition & Core Mechanics
Recursively gluing two identical dyadic schedules across a long bridge step yields the **Silver ratio** $\\rho_S := 1 + \\sqrt{2}$ and convergence exponents:
$$p_S := \\log_2(1 + \\sqrt{2}) \\approx 1.27155, \\qquad \\log_{\\rho_S} 2 = \\frac{1}{p_S} \\approx 0.78644$$
achieving $O(N^{-p_S})$ on $\\mathcal{F}_{0,L}$ ([[baillon-haddad-cocoercivity|Baillon–Haddad]]) and $O(\\kappa^{\\log_{\\rho_S} 2} \\log(1/\\varepsilon))$ on $\\mathcal{F}_{\\mu, L}$—now proven sharp for all plain time-varying GD schedules!

### Concrete Example & Intuition
Instead of taking safe steps $\\gamma_k = 1$, Silver schedules alternate short stabilizing steps with huge fractal spikes ($\\gamma_k \\gg 2$): flat functions make massive progress on the spikes, while steep quadratics cancel overshoots across the symmetric fractal pattern.

### Pitfalls, Assumptions & Edge Cases
- Dyadic Silver only directly defines horizons $N = 2^k - 1$; arbitrary integer horizons are handled by [[optimized-basic-schedules|OBS-S / OBS-F]] and [[zhang-jiang-concatenation-dp|Zhang–Jiang Concatenation DP]].""",
        "diagnostic_question": "Why do Silver stepsizes exceed the classical 2/L stability limit without causing worst-case divergence?",
    },
    {
        "id": "optimized-basic-schedules",
        "title": "Optimized Basic Schedules (OBS-S and OBS-F)",
        "domain": "Frontier Research",
        "subdomain": "Convex Optimization",
        "summary": "Grimmer–Shu–Wang recursive asymmetric composition hierarchy (OBS-S and objective-specific OBS-F) generalizing Silver GD to all horizons N.",
        "difficulty": 5,
        "estimated_hours": 4.0,
        "is_frontier": True,
        "keywords": ["obs-s", "obs-f", "grimmer shu wang", "asymmetric s-join"],
        "resources": [
            {"title": "Composing Optimized Stepsize Schedules for Gradient Descent (Grimmer, Shu, Wang, 2025)", "url": "https://arxiv.org/abs/2410.16249", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Dyadic [[silver-stepsize-schedule|Silver Stepsizes]] only cover power-of-two horizons $N = 2^k - 1$. Grimmer, Shu, and Wang (2025) introduced asymmetric composition rules (**OBS-S** for $s$-composable sub-schedules and **OBS-F** for final-iterate objective minimization) covering every integer horizon $N \\ge 1$.

### Formal Definition & Core Mechanics
Combining two sub-schedules of rates $\\alpha, \\beta > 0$ across a bridge step gives combined rate $r(\\alpha, \\beta)$ solving $r^2 + (\\alpha + \\beta)r = \\alpha\\beta$. Liu et al. (2026) proved that **balanced splitting** ($a = \\lfloor(N-1)/2\\rfloor$) is optimal across the entire OBS-S family, whereas OBS-F uses asymmetric objective-specific splits to sharpen the final objective constant.

### Concrete Example & Intuition
On $\\mathcal{F}_{0, 1}$, OBS-S maintains normalized Silver constant $C_{\\text{GSW}}(m) = \\eta(m)(m+1)^{p_S} \\approx 1.005$. Replacing plain GD leaf nodes with [[certified-time-varying-heavy-ball-blocks|Certified Heavy-Ball Base Blocks]] strictly beats both OBS-S and full-DP OBS-F at *every* integer horizon $N \\ge 2$!

### Pitfalls, Assumptions & Edge Cases
- Because OBS-S/OBS-F are plain GD ($\\beta_k \\equiv 0$), they remain bounded by the plain-GD lower bound $\\Omega(N^{-p_S})$.""",
        "diagnostic_question": "What is the difference between OBS-S and OBS-F, and why can an OBS-S balanced tree lose to OBS-F at N = 3?",
    },
    {
        "id": "zhang-jiang-concatenation-dp",
        "title": "Strongly Convex Stepsize Concatenation DP",
        "domain": "Frontier Research",
        "subdomain": "Convex Optimization",
        "summary": "Zhang–Jiang curvature-dependent dynamic program generalizing strongly convex Silver GD to arbitrary horizons N and condition numbers kappa.",
        "difficulty": 5,
        "estimated_hours": 4.0,
        "is_frontier": True,
        "keywords": ["zhang jiang", "concatenation dp", "strongly convex silver"],
        "resources": [
            {"title": "Accelerated Concatenation of Stepsize Schedules for Smooth Strongly Convex GD (Zhang & Jiang, 2026)", "url": "https://arxiv.org/abs/2611.05242", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
On $\\mathcal{F}_{q, 1}$ ([[smooth-strongly-convex-interpolation|Smooth Strongly Convex Interpolation]]), dyadic [[silver-stepsize-schedule|Silver Stepsizes]] only cover budgets $N = 2^k$. Zhang and Jiang (2026) developed a curvature-dependent concatenation dynamic program optimizing split trees over arbitrary budgets $N \\ge 1$.

### Formal Definition & Core Mechanics
Using the Möbius transformation $t = \\frac{q(1+\\sigma)}{1 + q\\sigma}$, concatenating two open schedules of parameters $t_1, t_2 \\in (q, 1)$ yields $s = t_1 \\oplus t_2$ solving:
$$s^2 - (t_1 + t_2 - 2t_1 t_2)s - t_1 t_2 = 0$$
Appending the 1-step closing step $b(q, t) = \\frac{q+t}{q(1+t)}$ certifies distance contraction $\\left(\\frac{1-t}{1+t}\\right)^2$.

### Concrete Example & Intuition
At $q = 1/4, N = 6$, an unbalanced $(1, 3)$ split outperforms the symmetric $(2, 2)$ dyadic tree—yet seeding the same DP with [[quintic-heavy-ball-block-b2|Quintic Heavy-Ball Block B₂(q)]] via [[pole-free-strongly-convex-s-join|Pole-Free Strongly Convex s-Join]] strictly beats Zhang–Jiang's optimal GD DP for *every* $\\kappa > 1$ and *every* $N \\ge 2$!

### Pitfalls, Assumptions & Edge Cases
- Handling an identity child ($t_1 = q$) in the unscaled functional $U_{q,t}$ creates a removable $1/(t-q)$ pole, resolved cleanly by the pole-free scaling $V_t = (t-q)U_{q,t}$.""",
        "diagnostic_question": "How does the recurrence s^2 - (t_1 + t_2 - 2 t_1 t_2)s - t_1 t_2 = 0 specialize when t_1 = t_2 = t?",
    },

    # ===================== LEVEL 5: CORE CONTRIBUTIONS OF THE PAPER =====================
    {
        "id": "one-step-heavy-ball-lyapunov-obstruction",
        "title": "One-Step Rank-1 Heavy-Ball Lyapunov Obstruction",
        "domain": "Frontier Research",
        "subdomain": "Convex Optimization",
        "summary": "Algebraic proof that every one-step rank-1 state-only quadratic Lyapunov PEP certificate for deterministic Heavy-Ball on F_{0,1} is capped at O(1/N).",
        "difficulty": 5,
        "estimated_hours": 3.5,
        "is_frontier": True,
        "keywords": ["lyapunov obstruction", "heavy-ball", "rank-1 potential", "o(1/n) barrier"],
        "resources": [
            {"title": "Certified Constant-Factor Improvements over Silver Gradient Schedules Using Time-Varying Heavy-Ball (Barisser, 2026)", "url": "https://qedcore.com/papers/heavy-ball-acceleration/", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Before resorting to multi-step non-monotone gluing for time-varying [[polyak-heavy-ball|Polyak Heavy-Ball]] on $\\mathcal{F}_{0,1}$, one naturally asks whether a standard one-step [[lyapunov-potential-analysis|Lyapunov Potential]] $V_{k+1} \\le V_k$ can certify a super-$O(1/N)$ rate. Proposition 2.1 of Barisser (2026) proves this is **algebraically impossible** for all rank-1 state-only quadratic potentials.

### Formal Definition & Core Mechanics
In the $4 \\times 4$ one-step [[performance-estimation-problem|PEP]] Gram matrix $M^{(k)} \\succeq 0$ for $V_k = A_k(f(x_k) - f(x_\\star)) + \\frac{1}{2}\\|a_k(x_k - x_\\star) + b_k(x_k - x_{k-1})\\|^2$ ($a_k > 0, b_k \\ge 0, \\gamma_k > 0, \\beta_k \\ge 0$):
1. The $2 \\times 2$ minor $\\det M^{(k)}_{\\{0,1\\}} = -\\frac{1}{4}(a_k c_k - a_{k+1}b_k)^2 \\le 0$ forces an exact nullspace vector $u_k = (b_k, -a_k, 0, 0)^T \\in \\ker(M^{(k)})$.
2. On any momentum step ($\\beta_k > 0$), $M^{(k)} u_k = 0$ kills $\\lambda_{0\\star} = \\lambda_{01} = 0$, and the $(0, 3)$ minor forces $\\max(A_{k+1} - A_k, 0) \\le 2\\delta_k + \\sqrt{\\delta_k A_{k+1}}$ where $\\delta_k = a_k^2 - a_{k+1}^2$.
3. Summing via Cauchy–Schwarz proves $A_N \\le C(A_0 + a_0^2 N)$ for all $N \\ge 1$, capping the implied objective bound at $\\Omega(1/N)$.

### Concrete Example & Intuition
Even deceptive power-law schedules that *appear* to decay like $N^{-1.339}$ up to $N = 4096$ numerically eventually collapse back to $O(1/N)$ under this theorem—motivating multi-step [[universal-s-composability|Universal s-Composability]].

### Pitfalls, Assumptions & Edge Cases
- The obstruction applies specifically to rank-1 state-only potentials with $a_k > 0, b_k \\ge 0, \\beta_k \\ge 0$; rank-2 state potentials or multi-step non-monotone blocks lie outside its hypotheses.""",
        "diagnostic_question": "How does the 2x2 principal minor det(M_{0,1}) <= 0 force an exact nullspace vector that caps A_N at O(N) for one-step Heavy-Ball Lyapunov certificates?",
    },
    {
        "id": "universal-s-composability",
        "title": "Universal Reference-Point s-Composability",
        "domain": "Frontier Research",
        "subdomain": "Convex Optimization",
        "summary": "Shift-covariant Hilbert-space functional U_eta(x_s, x_e; z) >= 0 lifting s-composability to arbitrary multi-step black-box operators with sharp conversion tau(eta) = eta/(2(2-eta)).",
        "difficulty": 5,
        "estimated_hours": 3.5,
        "is_frontier": True,
        "keywords": ["s-composability", "universal functional", "shift-covariant", "sharp objective conversion"],
        "resources": [
            {"title": "Certified Constant-Factor Improvements over Silver Gradient Schedules (Barisser, 2026)", "url": "https://qedcore.com/papers/heavy-ball-acceleration/", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
To compose arbitrary multi-step [[polyak-heavy-ball|Heavy-Ball]] blocks recursively without re-solving giant SDPs at every horizon $N$, we need a black-box operator invariant that holds simultaneously for **every** reference point $z \\in E$ (not just $x_\\star$).

### Formal Definition & Core Mechanics
An operator $T: E \\to E$ is **universally $s$-composable** at rate $\\eta \\in (0, 1]$ if for all $x, z \\in E$:
$$U_\\eta(x, T(x); z) := \\frac{\\eta^2}{2}\\|x - z\\|^2 - \\frac{\\eta^2}{2}\\|T(x) - z\\|^2 - \\frac{1-\\eta}{2}\\|g(T(x))\\|^2 - (\\eta - \\eta^2)(f(T(x)) - f(z)) + \\eta^2\\langle x - T(x), g(z)\\rangle - \\frac{\\eta(1-\\eta)}{2}\\|g(z)\\|^2 \\ge 0$$
Specializing to $z = x_\\star$ and adding $\\eta I(T(x_0), x_\\star) \\ge 0$ ([[baillon-haddad-cocoercivity|Baillon–Haddad]]) gives the **sharp last-iterate objective conversion**:
$$f(T(x_0)) - f(x_\\star) \\le \\tau(\\eta)\\|x_0 - x_\\star\\|^2, \\qquad \\tau(\\eta) := \\frac{\\eta}{2(2 - \\eta)}$$

### Concrete Example & Intuition
Omitting the $\\eta I(T(x_0), x_\\star)$ term yields $\\frac{\\eta}{2(1-\\eta)}$, which is $\\approx 2\\times$ looser for small $\\eta$. Meanwhile, the identity operator trivially satisfies $U_1(x, x; z) \\equiv 0$, grounding plain GD at $m = 0$.

### Pitfalls, Assumptions & Edge Cases
- Substituting $f(x) = x$ forces any universally $s$-composable operator with positive steps to have total unit-gradient displacement $S = \\frac{1}{\\eta} - 1$, making $\\tau(\\eta)$ exact on the [[huber-function|Huber Function]] $H_\\delta$.""",
        "diagnostic_question": "Why does adding eta * I(T(x_0), x_star) >= 0 sharpen the last-iterate objective bound from eta/(2(1-eta)) to eta/(2(2-eta))?",
    },
    {
        "id": "asymmetric-hilbert-s-join",
        "title": "Asymmetric Zero-Remainder Hilbert-Space s-Join",
        "domain": "Frontier Research",
        "subdomain": "Convex Optimization",
        "summary": "Exact 7-weight rational Hilbert-space identity composing any two universally s-composable operators of rates alpha, beta into rate r(alpha, beta).",
        "difficulty": 5,
        "estimated_hours": 3.5,
        "is_frontier": True,
        "keywords": ["s-join", "asymmetric join", "zero-remainder identity", "operator composition"],
        "resources": [
            {"title": "Certified Constant-Factor Improvements over Silver Gradient Schedules (Barisser, 2026)", "url": "https://qedcore.com/papers/heavy-ball-acceleration/", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Symmetric doubling only reaches dyadic horizons $(m+1)2^k - 1$. Lifting Grimmer–Shu–Wang's [[optimized-basic-schedules|OBS-S]] asymmetric join to arbitrary black-box operators requires an exact Hilbert-space proof combining unequal rates $\\alpha, \\beta > 0$.

### Formal Definition & Core Mechanics
Given $T_1, T_2$ satisfying [[universal-s-composability|Universal s-Composability]] at rates $\\alpha, \\beta > 0$, let $r = r(\\alpha, \\beta)$ be the positive root of $r^2 + (\\alpha + \\beta)r = \\alpha\\beta$ and bridge step $\\mu_s(\\alpha, \\beta) = 1 + \\frac{r}{\\alpha\\beta}$. Defining $y_0 = x_a - \\mu_s g(x_a)$, Theorem 3.2 establishes an **exact 7-weight zero-remainder identity**:
$$U_r(x_0, x_e; z) = w_1 U_\\alpha(x_0, x_a; z) + w_2 U_\\beta(y_0, x_e; z) + w_3 U_\\beta(y_0, x_e; x_a) + w_4 U_\\beta(y_0, x_e; x_e) + w_5 I(x_a, z) + w_6 I(x_a, x_e) + w_7 I(x_e, x_a)$$
with all seven weights strictly positive (and partition of unity $w_2 + w_3 + w_4 \\equiv 1$).

### Concrete Example & Intuition
Using the rational substitution $\\beta = \\frac{r(\\alpha + r)}{\\alpha - r}$ eliminates all square roots completely, reducing the entire Hilbert-space theorem to an exact polynomial identity verified directly in Lean 4!

### Pitfalls, Assumptions & Edge Cases
- The bridge step resets momentum ($\\beta = 0$), which preserves the Silver exponent $p_S = \\log_2(1 + \\sqrt{2})$ while propagating any base-block constant-factor gain across *every* integer horizon $N \\ge 2$.""",
        "diagnostic_question": "How does substituting beta = r(alpha + r)/(alpha - r) eliminate square roots in the Lean 4 proof of the 7-weight s-Join identity?",
    },
    {
        "id": "golden-ratio-f-join",
        "title": "Golden-Ratio Two-Square f-Join Closing",
        "domain": "Frontier Research",
        "subdomain": "Convex Optimization",
        "summary": "Optimal final-iterate objective closing across bridge step mu_f(eta) sharpening asymptotic denominator by (3+sqrt(5))/4 ~ 1.309x.",
        "difficulty": 5,
        "estimated_hours": 3.0,
        "is_frontier": True,
        "keywords": ["f-join", "golden ratio", "final iterate closing"],
        "resources": [
            {"title": "Certified Constant-Factor Improvements over Silver Gradient Schedules (Barisser, 2026)", "url": "https://qedcore.com/papers/heavy-ball-acceleration/", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
When a schedule does not need to be composed further, replacing the last $s$-Join bridge step with an objective-specific **closing bridge step** $\\mu_f(\\eta)$ sharpens the final-iterate objective bound on odd horizons $2k+1$.

### Formal Definition & Core Mechanics
Joining two equal-rate [[universal-s-composability|universally s-composable]] subtrees $T_1, T_2$ of rate $\\eta \\in (0, 1]$ across:
$$\\mu_f(\\eta) := \\frac{5\\eta - 2 + \\sqrt{\\eta^2 - 12\\eta + 20}}{4\\eta} \\ge 1$$
certifies via three $U_\\eta$ terms, three [[baillon-haddad-cocoercivity|Baillon–Haddad]] defects, and two norm squares:
$$f(x_{\\text{end}}) - f(x_\\star) \\le \\frac{\\|x_0 - x_\\star\\|^2}{2(4/\\eta - 3 + 2\\mu_f(\\eta))}$$

### Concrete Example & Intuition
At $m = 0$ ($T_1 = T_2 = \\text{id}, \\eta = 1$), $\\mu_f(1) = \\frac{3}{2}$ recovers the exact minimax-optimal 1-step gradient descent bound $\\frac{1}{8}\\|x_0 - x_\\star\\|^2$. Asymptotically as $\\eta \\to 0$, the denominator scales as $2(3 + \\sqrt{5})/\\eta$, a $1.309\\times$ gain over a unit bridge step.

### Pitfalls, Assumptions & Edge Cases
- Symmetric $f$-Join only applies to equal-rate children; asymmetric final-iterate composition uses the [[recursive-objective-witness-f-join|Recursive Objective Witness F_D]].""",
        "diagnostic_question": "What famous 1-step gradient descent stepsize and bound are recovered by setting eta = 1 in the Golden-Ratio f-Join formula?",
    },
    {
        "id": "recursive-objective-witness-f-join",
        "title": "Recursive Objective Witness (F_D) f-Join",
        "domain": "Frontier Research",
        "subdomain": "Convex Optimization",
        "summary": "4-term zero-remainder asymmetric objective-witness identity lifting full-DP OBS-F to arbitrary universally s-composable operators.",
        "difficulty": 5,
        "estimated_hours": 3.5,
        "is_frontier": True,
        "keywords": ["objective witness", "f-join", "obs-f", "recursive dp"],
        "resources": [
            {"title": "Certified Constant-Factor Improvements over Silver Gradient Schedules (Barisser, 2026)", "url": "https://qedcore.com/papers/heavy-ball-acceleration/", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Although the balanced tree $\\mathcal{T}_N$ built with [[asymmetric-hilbert-s-join|Asymmetric s-Join]] beats [[optimized-basic-schedules|OBS-S]] at every $N \\ge 2$, a sharp Huber counterexample shows $\\mathcal{T}_3$ loses to asymmetric OBS-F at $N = 3$ ($0.046551 > 0.042893$). The **recursive objective witness $F_D$** closes this gap at *every* $N \\ge 2$.

### Formal Definition & Core Mechanics
With $z^+ := z - g(z)$ and witness vector $w \\in E$ independent of $z$, define:
$$F_D(y, e, w; z) := \\frac{\\|y - z^+\\|^2 - \\|w - z^+\\|^2}{2} - D\\left(f(e) - f(z) + \\frac{1}{2}\\|g(z)\\|^2\\right)$$
Given a prefix $T_1$ of rate $1/A$ and a suffix satisfying $F_D \\ge 0$, setting $r = \\frac{1 + \\sqrt{1 + 8A/D}}{2}$ yields the exact 4-term identity:
$$F_{r^2 D}(x, e, v; z) = A^2 U_{1/A}(x, a; z) + (A + 1)I(a, z) + r F_D(y, e, w; z) + (r^2 - r)F_D(y, e, w; a)$$

### Concrete Example & Intuition
At $z = x_\\star$, $F_D \\ge 0$ directly implies $f(e) - f(x_\\star) \\le \\frac{1}{2D}\\|y - x_\\star\\|^2$. Seeding this DP with the certified 2-step Heavy-Ball block beats full-DP OBS-F strictly at **every** integer horizon $N \\ge 2$!

### Pitfalls, Assumptions & Edge Cases
- Note that $w$ must be independent of $z$ so the witness holds universally for every reference point $z \\in E$.""",
        "diagnostic_question": "Why does the recursive objective witness F_D need to hold for all reference points z in E rather than only at z = x_star?",
    },
    {
        "id": "shifted-dyadic-cholesky-sdd",
        "title": "Shifted Dyadic-Cholesky / SDD Rational Certification",
        "domain": "Frontier Research",
        "subdomain": "Formal Verification & Optimization",
        "summary": "Eliminating Cholesky denominator blowup in large rational SDP certificates by factoring S_tilde = R_Q^T R_Q + Delta_SDD with zero rational inversions.",
        "difficulty": 5,
        "estimated_hours": 3.5,
        "is_frontier": True,
        "keywords": ["dyadic cholesky", "sdd", "rational sdp", "formal verification"],
        "resources": [
            {"title": "Certified Constant-Factor Improvements over Silver Gradient Schedules (Barisser, 2026)", "url": "https://qedcore.com/papers/heavy-ball-acceleration/", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
When machine-checking a $16 \\times 16$ exact rational [[sum-of-squares-certificates|SOS Certificate]] inside the Lean 4 kernel, exact rational $LDL^T$ factorization of a Gram matrix with an 805-digit common denominator produces intermediate numerators exceeding **4,300 digits**—causing massive kernel blowup.

### Formal Definition & Core Mechanics
Instead of exact $LDL^T$, compute a **dyadic rational** upper-triangular matrix $R_{\\mathbb{Q}}$ (denominators dividing $2^{24}$) approximating $\\tilde{S}^{1/2}$, and check that the residual:
$$\\Delta_{\\text{SDD}} := \\tilde{S} - R_{\\mathbb{Q}}^T R_{\\mathbb{Q}}$$
is strictly diagonally dominant ($\\Delta_{ii} > \\sum_{j \\neq i}|\\Delta_{ij}|$). Expanding $R_{\\mathbb{Q}}^T R_{\\mathbb{Q}} + \\Delta_{\\text{SDD}}$ into explicit rational squares certifies $\\tilde{S} \\succ 0$ over $\\mathbb{Q}$ with **zero rational inversions**.

### Concrete Example & Intuition
For the 16-step Heavy-Ball base block $B_{16}$, this reduces the certificate to 152 compact rational squares verified natively inside Lean 4 (`decide` + kernel) with zero `sorry` and zero `native_decide`.

### Pitfalls, Assumptions & Edge Cases
- Requires the reduced $m \\times m$ submatrix $\\tilde{S}$ (after removing the Huber shift-invariance nullspace $S_{\\text{grad}}\\mathbf{1} = 0$) to be strictly positive definite so a non-zero SDD margin exists.""",
        "diagnostic_question": "Why does decomposing S_tilde = R_Q^T R_Q + Delta_SDD avoid the 4,300-digit denominator blowup of exact rational LDL^T?",
    },
    {
        "id": "pole-free-strongly-convex-s-join",
        "title": "Pole-Free Scaled Strongly Convex s-Join",
        "domain": "Frontier Research",
        "subdomain": "Convex Optimization",
        "summary": "Lifting Zhang–Jiang's strongly convex concatenation to universal black-box operators via V_t = (t - q) U_{q,t}, eliminating the t = q identity pole.",
        "difficulty": 5,
        "estimated_hours": 4.0,
        "is_frontier": True,
        "keywords": ["strongly convex s-join", "pole-free scaling", "v_t functional"],
        "resources": [
            {"title": "Certified Constant-Factor Improvements over Silver Gradient Schedules (Barisser, 2026)", "url": "https://qedcore.com/papers/heavy-ball-acceleration/", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
The strongly convex universal functional $U_{q, t}(x_s, x_e; z)$ (generalizing [[universal-s-composability|Universal s-Composability]] to $\\mathcal{F}_{q, 1}$) has a $1/(t - q)$ pole at the identity endpoint $t = q$, preventing clean recursive gluing with identity children ($T_1 = \\text{id}$) needed for [[zhang-jiang-concatenation-dp|Zhang–Jiang's arbitrary-horizon DP]].

### Formal Definition & Core Mechanics
Multiplying by the removable factor $(t - q)$ defines the **pole-free scaled functional**:
$$V_t(x_s, x_e; z) := (t - q)U_{q, t}(x_s, x_e; z)$$
which satisfies $V_q(x, x; z) \\equiv 0$ identically on $\\text{id}$ and unifies with $U_\\eta$ in the limit $q \\to 0^+$ under $t = q/\\eta$. Multiplying the 7-weight asymmetric strongly convex $s$-Join identity by $(s - q)$ cancels every $(t_1 - q)$ and $(t_2 - q)$ denominator, yielding four regular non-negative weights on $V$ and three regular weights on [[smooth-strongly-convex-interpolation|I_{q,1}]].

### Concrete Example & Intuition
With $V_t$ regular at $t = q$, setting $T_1 = \\text{id}$ and $T_2 = B_2(q)$ immediately certifies the 3-step open operator $q \\oplus t^*(q)$ inside Lean 4 without any division-by-zero side conditions.

### Pitfalls, Assumptions & Edge Cases
- Larger $t \\in (q, 1)$ corresponds to stronger contraction (opposite of $\\eta \\in (0, 1]$ in the $\\mu = 0$ case where smaller $\\eta$ is better).""",
        "diagnostic_question": "Why does scaling U_{q,t} by (t - q) make identity children (t = q) regular in the asymmetric strongly convex s-Join?",
    },
    {
        "id": "unified-two-step-heavy-ball-closing",
        "title": "Unified 2-Step Over-Momentum Closing C₂(q, t)",
        "domain": "Frontier Research",
        "subdomain": "Convex Optimization",
        "summary": "5-weight zero-remainder strongly convex terminal closing appending 2 Heavy-Ball steps (recovering 2-step ITEM at t = q and exhibiting certified beta_1 > 1 for t >> q).",
        "difficulty": 5,
        "estimated_hours": 4.0,
        "is_frontier": True,
        "keywords": ["two-step closing", "over-momentum", "item matching", "c2 closing"],
        "resources": [
            {"title": "Certified Constant-Factor Improvements over Silver Gradient Schedules (Barisser, 2026)", "url": "https://qedcore.com/papers/heavy-ball-acceleration/", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Closing an open strongly convex operator $T$ of rate $t \\in (q, 1)$ with a single gradient step yields contraction $\\left(\\frac{1-t}{1+t}\\right)^2$. Appending **two Heavy-Ball steps** via $C_2(q, t)$ strictly tightens terminal distance contraction and unifies strongly convex closing with 2-step [[information-theoretic-exact-method|ITEM]].

### Formal Definition & Core Mechanics
Given $T$ certified by [[pole-free-strongly-convex-s-join|SCUnivComposable]] at rate $t \\in (q, 1)$, set $s := \\sqrt{(1 - t)^2 + 4t/q}$ and $D := s(1+t) + 2t - t^2 - 1$. Appending two [[polyak-heavy-ball|Heavy-Ball]] steps with $\\gamma_0 = \\frac{s-t+1}{2}$, $\\gamma_1 = \\frac{(s-t+1)(s+t-1)}{D}$, and $\\beta_1 = \\frac{(s-t-1)^3}{2(s-t+1)D}$ certifies via an exact 5-weight zero-remainder identity:
$$\\|x_3 - x_\\star\\|^2 \\le \\left(\\frac{(1 - t)(s - t - 1)}{D}\\right)^2 \\|x_0 - x_\\star\\|^2$$

### Concrete Example & Intuition
- At $t = q$, $C_2(q, q)$ recovers 2-step ITEM identically with $\\beta_1 \\in (0, \\sqrt{5} - 2)$, strictly beating optimal 2-step GD for every $\\kappa > 1$.
- Whenever $t/q \\gg 1$, $\\beta_1 \\sim \\Theta(\\sqrt{t/q}) > 1$ — providing a machine-checked demonstration of **certified over-momentum** ($\\beta > 1$) for terminal distance closing!

### Pitfalls, Assumptions & Edge Cases
- Parameterizing root-free by $q = 4t/(s^2 - (1-t)^2)$ allows direct polynomial verification in Lean 4.""",
        "diagnostic_question": "What happens to the C_2(q, t) terminal closing in the two regimes t = q and t >> q?",
    },
    {
        "id": "quintic-heavy-ball-block-b2",
        "title": "Algebraically Specified Quintic Heavy-Ball Block B₂(q)",
        "domain": "Frontier Research",
        "subdomain": "Convex Optimization",
        "summary": "2-step symmetric strongly convex Heavy-Ball base block on a quintic curve P_{B2}(q, t) = 0 strictly dominating Zhang–Jiang optimal GD DP for every kappa > 1 and N >= 2.",
        "difficulty": 5,
        "estimated_hours": 4.5,
        "is_frontier": True,
        "keywords": ["quintic block", "b2(q)", "all-kappa dominance", "heavy-ball"],
        "resources": [
            {"title": "Certified Constant-Factor Improvements over Silver Gradient Schedules (Barisser, 2026)", "url": "https://qedcore.com/papers/heavy-ball-acceleration/", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Numeric SDP certificates only prove dominance at finitely many tested condition numbers $\\kappa$. To prove strict worst-case distance dominance over [[zhang-jiang-concatenation-dp|Zhang–Jiang's optimal GD DP]] for **every** $\\kappa > 1$ and **every** budget $N \\ge 2$, we need an algebraically specified parametric block $B_2(q)$ for all $q \\in (0, 1)$.

### Formal Definition & Core Mechanics
$B_2(q)$ is a symmetric 2-step [[polyak-heavy-ball|Heavy-Ball]] block ($\\gamma_0 = \\gamma_1 = g^*(q, t)$, $\\beta_1 = \\beta_1^*(q, t) \\in (0, 1)$) defined on the unique root $t^*(q) \\in (a, 1)$ of the quintic polynomial $P_{B_2}(q, t) = 0$. Using [[exact-polynomial-root-certification|Exact Root Isolation & Resultants]]:
1. Descartes' rule on $P_{B_2}(q, a + y)$ (sign pattern $+, +, +, ?, -, -$) proves uniqueness of $t^*(q)$.
2. $P_{B_2}(q, b) < 0$ (Lean 4) and $P_{B_2}(q, d) < 0$ (exact Sylvester resultant $\\text{Res}_c(R, M)$ over $\\mathbb{Z}[u]$) prove $t^*(q) > \\max(b, d)$, strictly beating *both* 2-step and 3-step GD trees.
3. Induction via [[pole-free-strongly-convex-s-join|Pole-Free Strongly Convex s-Join]] propagates strict dominance to every $N \\ge 2$ and every $\\kappa > 1$!

### Concrete Example & Intuition
Even at $\\kappa = 10^6$, $B_2(q)$ alone improves the restarted effective log-rate over dyadic Silver GD by $+2.33\\%$ ($29.336$ vs. $28.669$), while higher-order exact-rational blocks $B_4, B_8$ reach $+15.68\\%$ at $\\kappa = 10^3$.

### Pitfalls, Assumptions & Edge Cases
- Checking $t^*(q) > b$ alone is not enough to beat unbalanced 3-step GD splits like $c = a \\oplus a$; the extra resultant inequality $P_{B_2}(q, d) < 0$ is what closes the full-DP induction.""",
        "diagnostic_question": "Why is proving P_{B2}(q, d) < 0 (in addition to P_{B2}(q, b) < 0) necessary to prove strict dominance over Zhang and Jiang's full unbalanced GD dynamic program?",
    },
    {
        "id": "certified-time-varying-heavy-ball-blocks",
        "title": "Certified Time-Varying Heavy-Ball Base Blocks (B₂–B₁₆)",
        "domain": "Frontier Research",
        "subdomain": "Convex Optimization",
        "summary": "Lean 4 machine-checked rational Heavy-Ball blocks (m = 2, 4, 8, 12, 16) with tent-shaped momentum waves cutting the normalized Silver constant by 25.41%.",
        "difficulty": 5,
        "estimated_hours": 4.5,
        "is_frontier": True,
        "keywords": ["heavy-ball blocks", "tent wave", "lean 4 certification", "silver improvement"],
        "resources": [
            {"title": "Certified Constant-Factor Improvements over Silver Gradient Schedules (Barisser, 2026)", "url": "https://qedcore.com/papers/heavy-ball-acceleration/", "kind": "paper"},
        ],
        "learning_material": """### Motivation & Problem Statement
Combining [[asymmetric-hilbert-s-join|Asymmetric s-Join]], [[recursive-objective-witness-f-join|Recursive Objective Witness F_D]], [[shifted-dyadic-cholesky-sdd|Shifted Dyadic-Cholesky / SDD Certification]], and [[lean4-autoformalization|Lean 4 Formal Verification]], Barisser (2026) constructs six exact rational $\\mu = 0$ certificates ($N = 2$ full PEP and base blocks $B_2, B_4, B_8, B_{12}, B_{16}$) verified natively in the Lean 4 kernel with zero `sorry` and zero `native_decide`.

### Formal Definition & Core Mechanics
Each base block $B_m$ ($0 < \\gamma_k$, $0 \\le \\beta_k < 1$) exhibits a smooth **tent-shaped momentum wave** (in $B_{16}$, $\\beta_k$ ramps from $0$ to $\\beta_9 \\approx 0.583$ and tapers to $\\beta_{15} \\approx 0.056$ before the bridge reset $\\beta = 0$) paired with sustained long stepsizes $\\gamma_k \\in [1.50, 2.21]$. $B_{16}$ certifies:
$$\\eta_{B_{16}} < \\frac{509}{25000} = 0.02036, \\qquad C_{\\text{HB}}(16) = \\eta_{B_{16}} \\cdot 17^{p_S} \\approx 0.74586 < 1 = C_{\\text{Silver}}$$

### Concrete Example & Intuition
This yields a **$25.41\\%$ reduction** in the normalized Silver coefficient along $17 \\cdot 2^k - 1$ ($\\approx 20.6\\%$ fewer idealized continuous evaluations), and strict final-objective dominance over both OBS-S and full-DP OBS-F at **every** integer horizon $N \\ge 2$.

### Pitfalls, Assumptions & Edge Cases
- Because bridge steps reset momentum ($\\beta = 0$), any finite library $\\{B_0, \\dots, B_M\\}$ retains the Silver exponent $p_S \\approx 1.27155$. Whether growing coherent tent-wave blocks ($m \\to \\infty$) achieve an exponent strictly larger than $p_S$ remains an open problem!""",
        "diagnostic_question": "Why do finite-block recursive trees preserve the Silver exponent p_S while strictly improving the constant factor at every horizon N >= 2?",
    },
]

# Strictly 1-step-feasible prerequisite edges (difficulty(target) - difficulty(source) <= 1)
OPTIMIZATION_PAPER_EDGES: list[tuple[str, str, str, str]] = [
    # Level 1 -> Level 2 polynomial algebra bridge
    ("quadratic-equations", "polynomial-roots", "required", "Factor theorem generalizes quadratic roots to arbitrary degree-n polynomials"),

    # Level 2/3 existing -> Level 3 bridging foundations (strictly transitively reduced)
    ("hessian-matrix", "l-smoothness", "required", "L-smoothness bounds gradient Lipschitz variation (equivalent to Hessian <= LI for C^2)"),
    ("convexity", "strong-convexity", "required", "Strong convexity strengthens convexity with a positive quadratic lower bound mu/2 ||x-y||^2"),
    ("eigenvalues", "positive-semidefinite-matrices", "required", "A symmetric matrix is PSD iff all its eigenvalues are non-negative"),
    ("positive-semidefinite-matrices", "cholesky-ldl-factorization", "required", "Cholesky and LDL^T certify PSD/PD matrices via triangular pivots"),
    ("positive-semidefinite-matrices", "diagonally-dominant-matrices", "required", "Symmetric SDD matrices form a tractable inner cone of PSD matrices"),
    ("polynomial-roots", "descartes-rule-of-signs", "required", "Descartes' rule bounds positive real roots of higher-degree polynomials"),
    ("derivatives", "descartes-rule-of-signs", "recommended", "Rolle's theorem proves Descartes' sign-change root bound inductively"),
    ("polynomial-roots", "sylvester-resultant", "required", "Resultants detect common roots and eliminate variables between polynomials"),
    ("matrices", "sylvester-resultant", "required", "The resultant is the determinant of the Sylvester matrix"),
    ("convexity", "huber-function", "required", "The Huber function is a piecewise-defined convex function"),
    ("l-smoothness", "huber-function", "required", "The Huber function is 1-smooth and extremal on F_{0,1}"),

    # Level 3 -> Level 4 classical optimization & PEP foundations
    ("l-smoothness", "baillon-haddad-cocoercivity", "required", "Baillon-Haddad characterizes L-smooth convex functions globally"),
    ("convexity", "baillon-haddad-cocoercivity", "required", "Cocoercivity requires both convexity and L-smoothness"),
    ("hilbert-spaces", "baillon-haddad-cocoercivity", "recommended", "The interpolation inequality holds on arbitrary real inner product spaces"),
    ("baillon-haddad-cocoercivity", "smooth-strongly-convex-interpolation", "required", "I_{q,1} generalizes Baillon-Haddad I_{0,1} to positive curvature q > 0"),
    ("strong-convexity", "smooth-strongly-convex-interpolation", "required", "I_{q,1} encodes the q-strongly convex quadratic lower bound"),
    ("lagrange-multipliers", "semidefinite-programming", "required", "Lagrangian duality pairs primal Gram SDPs with dual LMI proofs"),
    ("positive-semidefinite-matrices", "semidefinite-programming", "required", "SDP constraints restrict matrix variables to the PSD cone"),
    ("semidefinite-programming", "sum-of-squares-certificates", "required", "SDP solvers discover PSD Gram matrices for SOS certificates"),
    ("cholesky-ldl-factorization", "sum-of-squares-certificates", "required", "Factoring S = R^T R converts a PSD matrix into explicit squares"),
    ("diagonally-dominant-matrices", "sum-of-squares-certificates", "recommended", "SDD matrices decompose directly into pairwise squares without inversions"),
    ("descartes-rule-of-signs", "exact-polynomial-root-certification", "required", "Descartes' rule isolates unique roots on shifted intervals"),
    ("sylvester-resultant", "exact-polynomial-root-certification", "required", "Sylvester resultants certify non-vanishing across all parameter values"),
    ("gradient-descent", "polyak-heavy-ball", "required", "Heavy-Ball adds inertial momentum to gradient descent iterates"),
    ("l-smoothness", "polyak-heavy-ball", "required", "Smoothness governs step-size stability of Heavy-Ball"),
    ("strong-convexity", "polyak-heavy-ball", "required", "Polyak's classical analysis targets strongly convex quadratics"),
    ("gradient-descent", "nesterov-accelerated-gradient", "required", "AGD accelerates gradient descent via extrapolated look-ahead queries"),
    ("l-smoothness", "nesterov-accelerated-gradient", "required", "Nesterov AGD achieves O(1/N^2) on L-smooth convex functions"),
    ("strong-convexity", "nesterov-accelerated-gradient", "required", "Strongly convex AGD attains O(sqrt(kappa) log(1/eps))"),
    ("gradient-descent", "lyapunov-potential-analysis", "required", "Lyapunov potentials prove convergence rates of iterative descent methods"),
    ("baillon-haddad-cocoercivity", "lyapunov-potential-analysis", "required", "One-step potential decreases are certified via conic combinations of I(x_i, x_j)"),
    ("smooth-strongly-convex-interpolation", "performance-estimation-problem", "required", "PEP uses exact pairwise interpolation inequalities as constraints"),
    ("semidefinite-programming", "performance-estimation-problem", "required", "PEP lifts worst-case performance into an exact Gram-matrix SDP"),
    ("huber-function", "performance-estimation-problem", "recommended", "Huber functions realize worst-case lower bounds matching PEP upper bounds"),

    # Level 4 -> Level 5 frontier first-order schedules
    ("nesterov-accelerated-gradient", "optimized-gradient-method", "required", "OGM sharpens Nesterov AGD's worst-case constant by 2x"),
    ("performance-estimation-problem", "optimized-gradient-method", "required", "OGM was discovered and proved exact-optimal via PEP"),
    ("optimized-gradient-method", "information-theoretic-exact-method", "required", "ITEM extends OGM's exact optimality to strongly convex distance contraction"),
    ("performance-estimation-problem", "silver-stepsize-schedule", "required", "Silver stepsizes were discovered and certified via PEP"),
    ("silver-stepsize-schedule", "optimized-basic-schedules", "required", "OBS-S and OBS-F generalize dyadic Silver schedules to all horizons N"),
    ("silver-stepsize-schedule", "zhang-jiang-concatenation-dp", "required", "Zhang-Jiang generalizes strongly convex dyadic Silver to arbitrary horizons"),

    # Level 4/5 -> Level 5 paper core contributions (strictly <= 1 difficulty jump, transitively reduced)
    ("polyak-heavy-ball", "one-step-heavy-ball-lyapunov-obstruction", "required", "Analyzes deterministic time-varying Heavy-Ball updates"),
    ("lyapunov-potential-analysis", "one-step-heavy-ball-lyapunov-obstruction", "required", "Studies rank-1 state-only quadratic Lyapunov potentials V_k"),
    ("performance-estimation-problem", "one-step-heavy-ball-lyapunov-obstruction", "required", "Proves the O(1/N) cap via 4x4 one-step PEP Gram matrix minors"),
    ("optimized-basic-schedules", "universal-s-composability", "required", "Lifts OBS s-composability from plain GD to arbitrary Hilbert-space operators"),
    ("universal-s-composability", "asymmetric-hilbert-s-join", "required", "Composes any two universally s-composable operators via 7 positive weights"),
    ("universal-s-composability", "golden-ratio-f-join", "required", "Closes two equal-rate universally s-composable subtrees across mu_f(eta)"),
    ("asymmetric-hilbert-s-join", "recursive-objective-witness-f-join", "required", "Pairs s-composable prefixes with objective-witness suffixes"),
    ("golden-ratio-f-join", "recursive-objective-witness-f-join", "required", "Generalizes symmetric f-Join closing to asymmetric full-DP OBS-F"),
    ("sum-of-squares-certificates", "shifted-dyadic-cholesky-sdd", "required", "Certifies PSD Gram matrices via dyadic R_Q^T R_Q plus SDD residual"),
    ("universal-s-composability", "pole-free-strongly-convex-s-join", "required", "Unifies strongly convex V_t = (t-q)U_{q,t} with U_eta as q -> 0+"),
    ("zhang-jiang-concatenation-dp", "pole-free-strongly-convex-s-join", "required", "Lifts Zhang-Jiang's scalar recurrence t_1 (+) t_2 to universal operators"),
    ("pole-free-strongly-convex-s-join", "unified-two-step-heavy-ball-closing", "required", "Closes any SCUnivComposable operator T with two Heavy-Ball steps"),
    ("information-theoretic-exact-method", "unified-two-step-heavy-ball-closing", "required", "Specializes at t = q to recover exact 2-step ITEM"),
    ("polyak-heavy-ball", "unified-two-step-heavy-ball-closing", "required", "Appends two Heavy-Ball steps exhibiting certified over-momentum for t >> q"),
    ("pole-free-strongly-convex-s-join", "quintic-heavy-ball-block-b2", "required", "Propagates B_2(q) strict dominance to every N >= 2 via pole-free s-Join"),
    ("polyak-heavy-ball", "quintic-heavy-ball-block-b2", "required", "B_2(q) is a 2-step symmetric deterministic Heavy-Ball operator"),
    ("exact-polynomial-root-certification", "quintic-heavy-ball-block-b2", "required", "Isolates the unique quintic root t*(q) via Descartes' rule and Sylvester resultant"),
    ("recursive-objective-witness-f-join", "certified-time-varying-heavy-ball-blocks", "required", "Recursive F_D DP and balanced trees over B_2..B_16 strictly beat OBS-S and OBS-F for all N >= 2"),
    ("shifted-dyadic-cholesky-sdd", "certified-time-varying-heavy-ball-blocks", "required", "Certifies the rational 16x16 B_16 Gram matrix in 152 squares without blowup"),
    ("lean4-autoformalization", "certified-time-varying-heavy-ball-blocks", "required", "All 6 rational mu = 0 certificates and gluing theorems are proved in Lean 4"),
]
