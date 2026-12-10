"""
Atomic single-concept nodes: High School Mathematics through
Undergraduate Mathematics and Core Computer Science.
Strict rule: ONE concept per node.
"""

FOUNDATION_NODES: list[dict] = [
    # ===================== HIGH SCHOOL MATH =====================
    {
        "id": "fractions-ratios",
        "title": "Fractions and Ratios",
        "domain": "High School Math",
        "subdomain": "Pre-Algebra",
        "summary": "Rational numbers p/q, equivalence classes of ratios, common denominators, and proportional scaling.",
        "difficulty": 1,
        "estimated_hours": 1.5,
        "is_frontier": False,
        "keywords": ["fractions", "ratios", "rational numbers", "proportions"],
        "resources": [
            {"title": "Wikipedia: Fraction", "url": "https://en.wikipedia.org/wiki/Fraction", "kind": "wiki"},
            {"title": "Khan Academy: Fractions", "url": "https://www.khanacademy.org/math/arithmetic/fraction-arithmetic", "kind": "interactive"},
        ],
        "learning_material": """### Definition and Structure
A fraction $\\frac{p}{q}$ ($p, q \\in \\mathbb{Z}, q \\neq 0$) represents an element of the rational numbers $\\mathbb{Q}$. Two fractions $\\frac{a}{b}$ and $\\frac{c}{d}$ are equivalent iff $ad = bc$.

### Core Operations
- **Addition**: $\\frac{a}{b} + \\frac{c}{d} = \\frac{ad + bc}{bd}$ (requires a common denominator).
- **Multiplication**: $\\frac{a}{b} \\cdot \\frac{c}{d} = \\frac{ac}{bd}$; division multiplies by the reciprocal $\\frac{d}{c}$.

### Why It Matters Downstream
Exact ratio manipulation is required for algebraic simplification, slopes $\\frac{\\Delta y}{\\Delta x}$, discrete probabilities, and rational exponents.""",
        "diagnostic_question": "Simplify (2/3 + 1/4) / (5/6) without a calculator.",
    },
    {
        "id": "linear-equations",
        "title": "Linear Equations",
        "domain": "High School Math",
        "subdomain": "Algebra I",
        "summary": "First-degree algebraic equations ax + b = c, slope-intercept form y = mx + b, and 2x2 linear systems.",
        "difficulty": 1,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "keywords": ["linear equations", "slope", "intercept", "algebra"],
        "resources": [
            {"title": "Wikipedia: Linear Equation", "url": "https://en.wikipedia.org/wiki/Linear_equation", "kind": "wiki"},
            {"title": "Khan Academy: Linear Equations", "url": "https://www.khanacademy.org/math/algebra/x2f8bb11595b61c86:solve-equations-inequalities", "kind": "interactive"},
        ],
        "learning_material": """### Building on Fractions and Ratios
A linear equation in one variable has the form $ax + b = c$ ($a \\neq 0$), solved by applying inverse operations to isolate $x = \\frac{c - b}{a}$.

### Geometric Meaning
In the Cartesian plane, $y = mx + b$ describes a straight line with constant rate of change (slope) $m = \\frac{y_2 - y_1}{x_2 - x_1}$ and $y$-intercept $b$. Two non-parallel lines intersect at a unique solution $(x^*, y^*)$, found by substitution or elimination.""",
        "diagnostic_question": "Find the intersection of 2x + 3y = 12 and x - y = 1.",
    },
    {
        "id": "functions",
        "title": "Mathematical Functions",
        "domain": "High School Math",
        "subdomain": "Algebra II",
        "summary": "Mappings f: X -> Y, domain and range, function composition g(f(x)), and inverse functions f^(-1).",
        "difficulty": 1,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "keywords": ["functions", "domain", "range", "composition", "inverse"],
        "resources": [
            {"title": "Wikipedia: Function (Mathematics)", "url": "https://en.wikipedia.org/wiki/Function_(mathematics)", "kind": "wiki"},
            {"title": "Desmos Graphing Calculator", "url": "https://www.desmos.com/calculator", "kind": "interactive"},
        ],
        "learning_material": """### Building on Linear Equations
A function $f: X \\to Y$ assigns each input $x \\in X$ (the domain) to exactly one output $f(x) \\in Y$.

### Composition and Inverses
- **Composition**: $(g \\circ f)(x) = g(f(x))$ applies $f$ first, then $g$. Note that $g \\circ f \\neq f \\circ g$ in general.
- **Inverse**: If $f$ is one-to-one (injective), $f^{-1}$ reverses it: $f^{-1}(f(x)) = x$.

### Downstream Role
Function composition is the exact object differentiated by the chain rule and stacked across layers of a deep neural network.""",
        "diagnostic_question": "If f(x) = 2x + 1 and g(x) = x^2, compute f(g(x)) vs. g(f(x)), and find f^(-1)(x).",
    },
    {
        "id": "quadratic-equations",
        "title": "Quadratic Equations and Polynomials",
        "domain": "High School Math",
        "subdomain": "Algebra II",
        "summary": "Polynomials of degree n, factoring, completing the square, the quadratic formula, and discriminants.",
        "difficulty": 1,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["quadratics", "polynomials", "factoring", "roots", "discriminant"],
        "resources": [
            {"title": "Wikipedia: Quadratic Equation", "url": "https://en.wikipedia.org/wiki/Quadratic_equation", "kind": "wiki"},
            {"title": "Paul's Online Math Notes: Polynomials", "url": "https://tutorial.math.lamar.edu/Classes/Alg/Polynomials.aspx", "kind": "textbook"},
        ],
        "learning_material": """### Building on Functions and Linear Equations
A polynomial $P(x) = \\sum_{k=0}^n a_k x^k$ is built from addition and multiplication. For degree 2 ($ax^2 + bx + c = 0$), completing the square yields:
$$x = \\frac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}$$

### The Discriminant
The sign of $\\Delta = b^2 - 4ac$ determines whether the parabola crosses the $x$-axis twice ($\\Delta > 0$), touches tangentially ($\\Delta = 0$), or has two complex conjugate roots ($\\Delta < 0$).""",
        "diagnostic_question": "Derive the quadratic formula by completing the square on ax^2 + bx + c = 0.",
    },
    {
        "id": "pythagorean-theorem",
        "title": "Pythagorean Theorem and Euclidean Distance",
        "domain": "High School Math",
        "subdomain": "Geometry",
        "summary": "Right-triangle side relation a^2 + b^2 = c^2, Cartesian distance formula, and circle equations.",
        "difficulty": 1,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "keywords": ["pythagorean theorem", "distance", "geometry", "circles"],
        "resources": [
            {"title": "Wikipedia: Pythagorean Theorem", "url": "https://en.wikipedia.org/wiki/Pythagorean_theorem", "kind": "wiki"},
            {"title": "Euclid's Elements Book I", "url": "https://mathcs.clarku.edu/~djoyce/java/elements/bookI/propI47.html", "kind": "textbook"},
        ],
        "learning_material": """### Core Statement
In any Euclidean right triangle with legs $a, b$ and hypotenuse $c$, $a^2 + b^2 = c^2$.

### Coordinate Distance
Placing points $(x_1, y_1)$ and $(x_2, y_2)$ in the plane gives distance $d = \\sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2}$. A circle of radius $r$ centered at the origin is the locus $x^2 + y^2 = r^2$, directly generalizing to the Euclidean $L_2$ norm in $\\mathbb{R}^n$.""",
        "diagnostic_question": "How does the Pythagorean theorem produce both the distance formula in 2D and the equation of the unit circle?",
    },
    {
        "id": "trigonometry-unit-circle",
        "title": "Trigonometry and the Unit Circle",
        "domain": "High School Math",
        "subdomain": "Precalculus",
        "summary": "Radians, unit circle definitions of sin/cos/tan, Pythagorean identity, and angle-addition formulas.",
        "difficulty": 1,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["trigonometry", "sine", "cosine", "radians", "unit circle"],
        "resources": [
            {"title": "Wikipedia: Unit Circle", "url": "https://en.wikipedia.org/wiki/Unit_circle", "kind": "wiki"},
            {"title": "Paul's Online Math Notes: Trig Review", "url": "https://tutorial.math.lamar.edu/Extras/AlgebraTrigReview/TrigIntro.aspx", "kind": "textbook"},
        ],
        "learning_material": """### Building on the Pythagorean Theorem
For an angle $\\theta$ measured in radians (arc length on $x^2 + y^2 = 1$), the point on the unit circle is $(\\cos\\theta, \\sin\\theta)$, giving $\\cos^2\\theta + \\sin^2\\theta = 1$.

### Angle Addition
$$\\cos(\\alpha + \\beta) = \\cos\\alpha\\cos\\beta - \\sin\\alpha\\sin\\beta, \\quad \\sin(\\alpha + \\beta) = \\sin\\alpha\\cos\\beta + \\cos\\alpha\\sin\\beta$$
These identities are the algebraic form of 2D rotation matrices and underpin Fourier analysis and Rotary Position Embeddings (RoPE).""",
        "diagnostic_question": "Why are radians used instead of degrees in calculus and physics?",
    },
    {
        "id": "logarithms",
        "title": "Exponents and Logarithms",
        "domain": "High School Math",
        "subdomain": "Algebra II",
        "summary": "Exponential growth b^x, natural base e, logarithm as inverse of exponentiation, and log-product laws.",
        "difficulty": 1,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["logarithms", "exponents", "natural log", "euler number"],
        "resources": [
            {"title": "Wikipedia: Logarithm", "url": "https://en.wikipedia.org/wiki/Logarithm", "kind": "wiki"},
            {"title": "BetterExplained: Using Logarithms", "url": "https://betterexplained.com/articles/using-logs-in-the-real-world/", "kind": "interactive"},
        ],
        "learning_material": """### Building on Functions
For base $b > 0, b \\neq 1$, $\\log_b(x)$ is the inverse function of $b^x$: $b^{\\log_b(x)} = x$.

### Algebraic Laws
- $\\log_b(xy) = \\log_b x + \\log_b y$
- $\\log_b(x^k) = k \\log_b x$
- Change of base: $\\log_b(x) = \\frac{\\ln x}{\\ln b}$

Converting products into sums is why statistical learning maximizes **log-likelihood** and information theory measures entropy in bits via $\\log_2$.""",
        "diagnostic_question": "Why does maximizing log(p_1 * p_2 * ... * p_n) give the same argmax as maximizing the product itself, while avoiding numerical underflow?",
    },
    {
        "id": "geometric-series",
        "title": "Sequences and Geometric Series",
        "domain": "High School Math",
        "subdomain": "Precalculus",
        "summary": "Sigma summation notation, partial sums of geometric progressions, and infinite series convergence for |r| < 1.",
        "difficulty": 2,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["geometric series", "sigma notation", "convergence", "sequences"],
        "resources": [
            {"title": "Wikipedia: Geometric Series", "url": "https://en.wikipedia.org/wiki/Geometric_series", "kind": "wiki"},
            {"title": "Khan Academy: Geometric Series", "url": "https://www.khanacademy.org/math/ap-calculus-bc/bc-series-new", "kind": "interactive"},
        ],
        "learning_material": """### Building on Exponents
For ratio $r \\neq 1$, multiplying $S_n = \\sum_{k=0}^{n-1} r^k$ by $(1 - r)$ telescopes all middle terms:
$$\\sum_{k=0}^{n-1} r^k = \\frac{1 - r^n}{1 - r}$$

### Infinite Convergence
When $|r| < 1$, $r^n \\to 0$ so $\\sum_{k=0}^\\infty r^k = \\frac{1}{1 - r}$. This identity directly bounds discounted returns in Reinforcement Learning ($\\sum \\gamma^t R_t$).""",
        "diagnostic_question": "Derive the closed form of 1 + r + r^2 + ... for |r| < 1.",
    },
    {
        "id": "combinatorics",
        "title": "Combinatorics and Binomial Coefficients",
        "domain": "High School Math",
        "subdomain": "Discrete Math",
        "summary": "Factorials, permutations, combinations nCk, Pascal's identity, and the Binomial Theorem.",
        "difficulty": 2,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["combinatorics", "combinations", "permutations", "binomial theorem"],
        "resources": [
            {"title": "Wikipedia: Binomial Coefficient", "url": "https://en.wikipedia.org/wiki/Binomial_coefficient", "kind": "wiki"},
            {"title": "Brilliant: Combinatorics", "url": "https://brilliant.org/wiki/combinatorics/", "kind": "interactive"},
        ],
        "learning_material": """### Core Counting Principles
Choosing $k$ distinct items out of $n$ without regard to order divides the $P(n,k) = \\frac{n!}{(n-k)!}$ ordered arrangements by $k!$:
$$\\binom{n}{k} = \\frac{n!}{k!(n-k)!}$$

### Binomial Theorem
$(x + y)^n = \\sum_{k=0}^n \\binom{n}{k} x^{n-k} y^k$, which directly yields the Binomial probability distribution when $x = p, y = 1 - p$.""",
        "diagnostic_question": "Explain combinatorially why C(n, k) = C(n-1, k-1) + C(n-1, k).",
    },
    {
        "id": "complex-numbers",
        "title": "Complex Numbers and Euler's Formula",
        "domain": "High School Math",
        "subdomain": "Precalculus",
        "summary": "The imaginary unit i, complex conjugates, modulus-argument polar form, and Euler's identity e^(i*theta).",
        "difficulty": 2,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["complex numbers", "euler formula", "polar form", "conjugate"],
        "resources": [
            {"title": "Wikipedia: Euler's Formula", "url": "https://en.wikipedia.org/wiki/Euler%27s_formula", "kind": "wiki"},
            {"title": "BetterExplained: Complex Numbers", "url": "https://betterexplained.com/articles/a-visual-intuitive-guide-to-imaginary-numbers/", "kind": "interactive"},
        ],
        "learning_material": """### Building on Trigonometry and Exponents
Extending $\\mathbb{R}$ by $i^2 = -1$ gives $z = a + bi$ with conjugate $\\bar{z} = a - bi$ and modulus $|z| = \\sqrt{z\\bar{z}} = \\sqrt{a^2 + b^2}$.

### Polar Form and Rotations
Euler's formula $e^{i\\theta} = \\cos\\theta + i\\sin\\theta$ writes any complex number as $z = r e^{i\\theta}$. Multiplication adds angles: $(r_1 e^{i\\theta_1})(r_2 e^{i\\theta_2}) = r_1 r_2 e^{i(\\theta_1 + \\theta_2)}$—making $\\mathbb{C}$ the natural algebra of waves, Fourier transforms, RoPE, and quantum amplitudes.""",
        "diagnostic_question": "What geometric transformation does multiplying by e^(i*theta) perform in the complex plane?",
    },
    {
        "id": "basic-probability",
        "title": "Discrete Probability and Conditional Events",
        "domain": "High School Math",
        "subdomain": "Probability",
        "summary": "Sample spaces, axioms of probability, conditional probability P(A|B), independence, and the law of total probability.",
        "difficulty": 1,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["probability", "conditional probability", "independence", "sample space"],
        "resources": [
            {"title": "Wikipedia: Conditional Probability", "url": "https://en.wikipedia.org/wiki/Conditional_probability", "kind": "wiki"},
            {"title": "Seeing Theory: Basic Probability", "url": "https://seeing-theory.brown.edu/basic-probability/index.html", "kind": "interactive"},
        ],
        "learning_material": """### Building on Fractions and Combinatorics
A probability measure $P$ assigns values in $[0,1]$ to events in a sample space $\\Omega$ with $P(\\Omega) = 1$.

### Conditioning and Independence
$$P(A \\mid B) = \\frac{P(A \\cap B)}{P(B)} \\quad (P(B) > 0)$$
Events $A, B$ are **independent** iff $P(A \\cap B) = P(A)P(B)$, meaning observing $B$ does not alter the likelihood of $A$.""",
        "diagnostic_question": "Why are two non-empty mutually exclusive events never independent?",
    },
    {
        "id": "propositional-logic-proofs",
        "title": "Logic, Quantifiers, and Mathematical Induction",
        "domain": "Mathematics",
        "subdomain": "Foundations",
        "summary": "Logical connectives, universal/existential quantifiers, contrapositive, proof by contradiction, and induction.",
        "difficulty": 2,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["logic", "proofs", "induction", "quantifiers", "contradiction"],
        "resources": [
            {"title": "Wikipedia: Mathematical Induction", "url": "https://en.wikipedia.org/wiki/Mathematical_induction", "kind": "wiki"},
            {"title": "Book of Proof (Richard Hammack)", "url": "https://www.people.vcu.edu/~rhammack/BookOfProof/", "kind": "textbook"},
        ],
        "learning_material": """### Formal Proof Structure
An implication $P \\implies Q$ is logically identical to its contrapositive $\\neg Q \\implies \\neg P$. Negating a quantified statement flips quantifiers: $\\neg(\\forall x, P(x)) \\iff \\exists x, \\neg P(x)$.

### Mathematical Induction
To prove $\\forall n \\ge 0, P(n)$: establish the base case $P(0)$ and the inductive step $\\forall k, P(k) \\implies P(k+1)$. Induction is the formal counterpart of recursion in computer science.""",
        "diagnostic_question": "What is the negation of 'For every epsilon > 0, there exists delta > 0 such that P(epsilon, delta)'?",
    },

    # ===================== SINGLE-VARIABLE CALCULUS =====================
    {
        "id": "limits",
        "title": "Limits and Continuity",
        "domain": "Mathematics",
        "subdomain": "Calculus",
        "summary": "Epsilon-delta limits, continuity at a point, Intermediate Value Theorem, and asymptotic growth.",
        "difficulty": 2,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["limits", "continuity", "epsilon-delta", "asymptotics"],
        "resources": [
            {"title": "Wikipedia: Limit of a Function", "url": "https://en.wikipedia.org/wiki/Limit_of_a_function", "kind": "wiki"},
            {"title": "3Blue1Brown: Limits", "url": "https://www.3blue1brown.com/lessons/limits", "kind": "lecture"},
        ],
        "learning_material": """### Building on Functions and Quantifiers
$\\lim_{x \\to a} f(x) = L$ holds iff $\\forall \\epsilon > 0, \\exists \\delta > 0$ such that $0 < |x - a| < \\delta \\implies |f(x) - L| < \\epsilon$.

### Continuity
A function is continuous at $a$ when $\\lim_{x \\to a} f(x) = f(a)$—no jumps or holes. Limits rigorously resolve indeterminate forms like $\\frac{0}{0}$ that define instantaneous derivatives.""",
        "diagnostic_question": "Why does the epsilon-delta definition require 0 < |x - a| < delta rather than |x - a| < delta?",
    },
    {
        "id": "derivatives",
        "title": "Derivatives",
        "domain": "Mathematics",
        "subdomain": "Calculus",
        "summary": "Instantaneous rate of change, tangent line linear approximation, and differentiation rules for elementary functions.",
        "difficulty": 2,
        "estimated_hours": 4.0,
        "is_frontier": False,
        "keywords": ["derivative", "tangent line", "rate of change", "differentiation"],
        "resources": [
            {"title": "Wikipedia: Derivative", "url": "https://en.wikipedia.org/wiki/Derivative", "kind": "wiki"},
            {"title": "3Blue1Brown: Essence of Calculus", "url": "https://www.3blue1brown.com/topics/calculus", "kind": "lecture"},
        ],
        "learning_material": """### Building on Limits
The derivative is the limit of secant slopes:
$$f'(x) = \\lim_{h \\to 0} \\frac{f(x + h) - f(x)}{h}$$

### Linear Approximation View
Equivalently, $f(x + h) = f(x) + f'(x)h + o(h)$. At any interior local minimum or maximum of a differentiable function, $f'(x) = 0$.""",
        "diagnostic_question": "Why is f(x + h) ≈ f(x) + f'(x)h the best local linear approximation to a smooth function?",
    },
    {
        "id": "chain-rule",
        "title": "The Chain Rule",
        "domain": "Mathematics",
        "subdomain": "Calculus",
        "summary": "Differentiating composite functions g(f(x)) by multiplying local sensitivity factors.",
        "difficulty": 2,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "keywords": ["chain rule", "composite functions", "differentiation"],
        "resources": [
            {"title": "Wikipedia: Chain Rule", "url": "https://en.wikipedia.org/wiki/Chain_rule", "kind": "wiki"},
            {"title": "Khan Academy: Chain Rule", "url": "https://www.khanacademy.org/math/ap-calculus-ab/ab-differentiation-2-new/ab-3-1a/v/chain-rule-introduction", "kind": "interactive"},
        ],
        "learning_material": """### Building on Derivatives and Function Composition
If $u = f(x)$ and $y = g(u)$, a nudge $dx$ causes $du \\approx f'(x)\\,dx$, which in turn causes $dy \\approx g'(u)\\,du$:
$$\\frac{dy}{dx} = \\frac{dy}{du} \\cdot \\frac{du}{dx} = g'(f(x)) \\cdot f'(x)$$

### Why It Is Central to AI
Every deep neural network is a long composition of functions; backpropagation is simply the chain rule executed recursively from output to input.""",
        "diagnostic_question": "Compute d/dx [ln(1 + e^(-x))] using the chain rule.",
    },
    {
        "id": "definite-integrals",
        "title": "Definite Integrals and the Fundamental Theorem",
        "domain": "Mathematics",
        "subdomain": "Calculus",
        "summary": "Riemann sums, signed area under a curve, Fundamental Theorem of Calculus, and integration by parts.",
        "difficulty": 2,
        "estimated_hours": 4.5,
        "is_frontier": False,
        "keywords": ["integral", "riemann sum", "ftc", "integration by parts"],
        "resources": [
            {"title": "Wikipedia: Fundamental Theorem of Calculus", "url": "https://en.wikipedia.org/wiki/Fundamental_theorem_of_calculus", "kind": "wiki"},
            {"title": "MIT 18.01 Single Variable Calculus", "url": "https://ocw.mit.edu/courses/18-01sc-single-variable-calculus-fall-2010/", "kind": "lecture"},
        ],
        "learning_material": """### Building on Derivatives and Series
The definite integral $\\int_a^b f(x)\\,dx$ is the limit of Riemann sums $\\sum f(x_i)\\Delta x$.

### Fundamental Theorem & Integration by Parts
- $\\int_a^b F'(x)\\,dx = F(b) - F(a)$ connects accumulation directly to antiderivatives.
- $\\int u\\,dv = uv - \\int v\\,du$ transfers derivatives between factors—used constantly in continuous probability, physics, and score matching.""",
        "diagnostic_question": "How does integration by parts follow directly from integrating the product rule?",
    },
    {
        "id": "taylor-series",
        "title": "Taylor Series",
        "domain": "Mathematics",
        "subdomain": "Calculus",
        "summary": "Representing smooth functions locally as power series of higher-order derivatives around a point.",
        "difficulty": 3,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["taylor series", "maclaurin", "quadratic approximation", "power series"],
        "resources": [
            {"title": "Wikipedia: Taylor Series", "url": "https://en.wikipedia.org/wiki/Taylor_series", "kind": "wiki"},
            {"title": "3Blue1Brown: Taylor Series", "url": "https://www.3blue1brown.com/lessons/taylor-series", "kind": "lecture"},
        ],
        "learning_material": """### Building on Derivatives and Geometric Series
Matching all derivatives at $a$ gives the Taylor expansion:
$$f(x) = \\sum_{n=0}^{\\infty} \\frac{f^{(n)}(a)}{n!}(x - a)^n$$

### Key Consequence
Truncating at second order gives the local quadratic model $f(x + \\Delta x) \\approx f(x) + f'(x)\\Delta x + \\frac{1}{2}f''(x)\\Delta x^2$, which underpins Newton's method and loss-landscape curvature.""",
        "diagnostic_question": "Write the Taylor series of e^x around x = 0 and show how substituting x = i*theta proves Euler's formula.",
    },

    # ===================== LINEAR ALGEBRA =====================
    {
        "id": "vectors",
        "title": "Vectors and Norms",
        "domain": "Mathematics",
        "subdomain": "Linear Algebra",
        "summary": "Vectors in R^n, linear combinations, span, linear independence, and L1/L2 norms.",
        "difficulty": 2,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["vectors", "span", "linear independence", "l2 norm"],
        "resources": [
            {"title": "Wikipedia: Vector Space", "url": "https://en.wikipedia.org/wiki/Vector_space", "kind": "wiki"},
            {"title": "3Blue1Brown: Vectors", "url": "https://www.3blue1brown.com/lessons/vectors", "kind": "lecture"},
        ],
        "learning_material": """### Building on Pythagorean Distance
A vector $v \\in \\mathbb{R}^n$ supports addition and scalar multiplication. Its Euclidean norm $\\|v\\|_2 = \\sqrt{\\sum_{i=1}^n v_i^2}$ generalizes the Pythagorean theorem to $n$ dimensions.

### Span and Independence
The span of $\\{v_1, \\dots, v_k\\}$ is the set of all linear combinations $\\sum c_i v_i$. They are linearly independent iff $\\sum c_i v_i = 0 \\implies \\forall i, c_i = 0$.""",
        "diagnostic_question": "What is the geometric difference between the L1 unit ball and the L2 unit ball in R^2?",
    },
    {
        "id": "dot-product",
        "title": "Dot Product and Cosine Similarity",
        "domain": "Mathematics",
        "subdomain": "Linear Algebra",
        "summary": "Algebraic inner product u · v, geometric angle relation ||u|| ||v|| cos(theta), and Cauchy-Schwarz inequality.",
        "difficulty": 2,
        "estimated_hours": 2.0,
        "is_frontier": False,
        "keywords": ["dot product", "cosine similarity", "cauchy-schwarz", "inner product"],
        "resources": [
            {"title": "Wikipedia: Dot Product", "url": "https://en.wikipedia.org/wiki/Dot_product", "kind": "wiki"},
            {"title": "3Blue1Brown: Dot Products", "url": "https://www.3blue1brown.com/lessons/dot-products", "kind": "lecture"},
        ],
        "learning_material": """### Building on Vectors and Trigonometry
$$u \\cdot v = \\sum_{i=1}^n u_i v_i = \\|u\\|_2 \\|v\\|_2 \\cos\\theta$$

### Cauchy-Schwarz & Orthogonality
$|u \\cdot v| \\le \\|u\\|\\|v\\|$, with $u \\cdot v = 0$ iff $u \\perp v$. In machine learning, dot products measure alignment between query and key embeddings in attention layers.""",
        "diagnostic_question": "Why does normalizing two vectors to unit length make their dot product equal to their cosine similarity?",
    },
    {
        "id": "matrices",
        "title": "Matrices and Linear Transformations",
        "domain": "Mathematics",
        "subdomain": "Linear Algebra",
        "summary": "Matrices as linear maps T(x) = Ax, composition via matrix multiplication AB, rank, nullspace, and determinants.",
        "difficulty": 2,
        "estimated_hours": 4.0,
        "is_frontier": False,
        "keywords": ["matrices", "linear maps", "rank", "determinant", "nullspace"],
        "resources": [
            {"title": "Wikipedia: Matrix (Mathematics)", "url": "https://en.wikipedia.org/wiki/Matrix_(mathematics)", "kind": "wiki"},
            {"title": "MIT 18.06 Linear Algebra (Strang)", "url": "https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/", "kind": "lecture"},
        ],
        "learning_material": """### Building on Vectors and Linear Equations
An $m \\times n$ matrix $A$ encodes a linear map $\\mathbb{R}^n \\to \\mathbb{R}^m$ whose $j$-th column is $A e_j$. Multiplying matrices $AB$ composes transformations.

### Rank-Nullity & Determinants
$\\text{rank}(A) + \\dim(\\ker A) = n$. For square matrices, $|\\det(A)|$ is the volume scaling factor; $\\det(A) = 0$ iff $A$ is singular (non-invertible).""",
        "diagnostic_question": "Why is matrix multiplication associative but generally not commutative?",
    },
    {
        "id": "orthogonal-projection",
        "title": "Orthogonality and Projections",
        "domain": "Mathematics",
        "subdomain": "Linear Algebra",
        "summary": "Orthonormal bases, orthogonal matrices Q^T Q = I, Gram-Schmidt, and least-squares projection onto subspaces.",
        "difficulty": 3,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["orthogonality", "projection", "gram-schmidt", "least squares"],
        "resources": [
            {"title": "Wikipedia: Orthogonal Projection", "url": "https://en.wikipedia.org/wiki/Projection_(linear_algebra)", "kind": "wiki"},
            {"title": "Linear Algebra Done Right (Axler)", "url": "https://linear.axler.net/", "kind": "textbook"},
        ],
        "learning_material": """### Building on Dot Products and Matrices
An orthogonal matrix $Q$ satisfies $Q^T Q = I$ and preserves all Euclidean lengths and angles.

### Least-Squares Projection
The closest point to $b$ in the column space of $A$ has residual $b - A\\hat{x} \\perp \\text{col}(A)$, giving the normal equations $A^T A \\hat{x} = A^T b$. In high dimensions, random unit vectors are nearly orthogonal—the geometric basis of neural **superposition**.""",
        "diagnostic_question": "Why does Q^T = Q^(-1) hold for any square orthogonal matrix Q?",
    },
    {
        "id": "eigenvalues",
        "title": "Eigenvalues and Eigenvectors",
        "domain": "Mathematics",
        "subdomain": "Linear Algebra",
        "summary": "Invariant directions Av = lambda v, characteristic polynomials, diagonalization, and the Spectral Theorem.",
        "difficulty": 3,
        "estimated_hours": 4.0,
        "is_frontier": False,
        "keywords": ["eigenvalues", "eigenvectors", "spectral theorem", "diagonalization"],
        "resources": [
            {"title": "Wikipedia: Eigenvalues and Eigenvectors", "url": "https://en.wikipedia.org/wiki/Eigenvalues_and_eigenvectors", "kind": "wiki"},
            {"title": "3Blue1Brown: Eigenvectors", "url": "https://www.3blue1brown.com/lessons/eigenvalues", "kind": "lecture"},
        ],
        "learning_material": """### Building on Matrices and Orthogonality
Non-zero vector $v$ is an eigenvector of square matrix $A$ with eigenvalue $\\lambda$ if $Av = \\lambda v$, found via $\\det(A - \\lambda I) = 0$.

### Spectral Theorem
Every real symmetric matrix ($S = S^T$) has strictly real eigenvalues and an orthonormal eigenbasis: $S = Q \\Lambda Q^T$. A symmetric matrix is positive semi-definite ($S \\succeq 0$) iff all $\\lambda_i \\ge 0$.""",
        "diagnostic_question": "Why do real symmetric matrices always have real eigenvalues and mutually orthogonal eigenvectors?",
    },
    {
        "id": "svd",
        "title": "Singular Value Decomposition (SVD)",
        "domain": "Mathematics",
        "subdomain": "Linear Algebra",
        "summary": "Factoring any m x n matrix as U Sigma V^T, geometric rotate-stretch-rotate action, and optimal low-rank approximation.",
        "difficulty": 3,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["svd", "singular values", "low rank", "eckart-young", "pca"],
        "resources": [
            {"title": "Wikipedia: Singular Value Decomposition", "url": "https://en.wikipedia.org/wiki/Singular_value_decomposition", "kind": "wiki"},
            {"title": "Immersive Linear Algebra: SVD", "url": "https://immersivemath.com/ila/index.html", "kind": "interactive"},
        ],
        "learning_material": """### Building on Eigenvalues and Orthogonality
While eigendecomposition requires square matrices, **SVD** decomposes *every* $A \\in \\mathbb{R}^{m \\times n}$ as:
$$A = U \\Sigma V^T$$
where $U, V$ are orthogonal and $\\Sigma$ is diagonal with non-negative singular values $\\sigma_1 \\ge \\sigma_2 \\ge \\dots \\ge 0$ (the square roots of eigenvalues of $A^T A$).

### Eckart-Young Theorem
Keeping only the top-$r$ singular values gives the optimal rank-$r$ approximation in Frobenius and spectral norm—powering PCA, compression, and LoRA.""",
        "diagnostic_question": "How are the singular values of A related to the eigenvalues of A^T A?",
    },

    # ===================== MULTIVARIABLE CALCULUS =====================
    {
        "id": "gradient",
        "title": "Partial Derivatives and the Gradient",
        "domain": "Mathematics",
        "subdomain": "Multivariable Calculus",
        "summary": "Partial differentiation, the gradient vector grad f, and directional derivatives along unit vectors.",
        "difficulty": 2,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["gradient", "partial derivatives", "directional derivative"],
        "resources": [
            {"title": "Wikipedia: Gradient", "url": "https://en.wikipedia.org/wiki/Gradient", "kind": "wiki"},
            {"title": "MIT 18.02 Multivariable Calculus", "url": "https://ocw.mit.edu/courses/18-02sc-multivariable-calculus-fall-2010/", "kind": "lecture"},
        ],
        "learning_material": """### Building on Derivatives and Dot Products
For $f: \\mathbb{R}^n \\to \\mathbb{R}$, the gradient $\\nabla f(x) = [\\frac{\\partial f}{\\partial x_1}, \\dots, \\frac{\\partial f}{\\partial x_n}]^T$ collects all partial derivatives.

### Steepest Ascent & Descent
The directional derivative along unit vector $u$ is $D_u f(x) = \\nabla f(x) \\cdot u = \\|\\nabla f(x)\\|\\cos\\theta$. By Cauchy-Schwarz, $f$ decreases fastest along $-\\nabla f(x)$.""",
        "diagnostic_question": "Prove using the dot product that -grad(f) is the direction of steepest local decrease.",
    },
    {
        "id": "jacobian-matrix",
        "title": "Jacobian Matrix and Vector Chain Rule",
        "domain": "Mathematics",
        "subdomain": "Multivariable Calculus",
        "summary": "First-order derivative matrix of vector-valued functions f: R^n -> R^m and Vector-Jacobian Products (VJPs).",
        "difficulty": 3,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["jacobian", "vjp", "multivariable chain rule"],
        "resources": [
            {"title": "Wikipedia: Jacobian Matrix", "url": "https://en.wikipedia.org/wiki/Jacobian_matrix_and_determinant", "kind": "wiki"},
            {"title": "The Matrix Calculus You Need For Deep Learning", "url": "https://explained.ai/matrix-calculus/", "kind": "textbook"},
        ],
        "learning_material": """### Building on Gradients, Matrices, and Chain Rule
For $f: \\mathbb{R}^n \\to \\mathbb{R}^m$, the Jacobian $J_f \\in \\mathbb{R}^{m \\times n}$ has entries $(J_f)_{ij} = \\frac{\\partial f_i}{\\partial x_j}$ and gives the local linear map $f(x + \\Delta x) \\approx f(x) + J_f(x)\\Delta x$.

### Multivariable Chain Rule
$J_{g \\circ f}(x) = J_g(f(x)) J_f(x)$. Reverse-mode autodiff multiplies a row vector $v^T$ from the left ($v^T J_f$, a VJP) without materializing the full $m \\times n$ matrix.""",
        "diagnostic_question": "What are the dimensions of the Jacobian of f: R^1000 -> R^10, and why does reverse-mode AD avoid materializing it?",
    },
    {
        "id": "hessian-matrix",
        "title": "Hessian Matrix and Local Curvature",
        "domain": "Mathematics",
        "subdomain": "Multivariable Calculus",
        "summary": "Second-order partial derivative matrix, multivariable Taylor expansion, condition number, and saddle points.",
        "difficulty": 3,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["hessian", "curvature", "saddle point", "condition number"],
        "resources": [
            {"title": "Wikipedia: Hessian Matrix", "url": "https://en.wikipedia.org/wiki/Hessian_matrix", "kind": "wiki"},
            {"title": "Khan Academy: Multivariable Quadratic Approximation", "url": "https://www.khanacademy.org/math/multivariable-calculus", "kind": "interactive"},
        ],
        "learning_material": """### Building on Jacobians, Taylor Series, and Eigenvalues
The Hessian $H_{ij} = \\frac{\\partial^2 f}{\\partial x_i \\partial x_j}$ is the symmetric Jacobian of $\\nabla f$.

### Classifying Critical Points
Near $\\nabla f(x^*) = 0$, $f(x^* + \\delta) \\approx f(x^*) + \\frac{1}{2}\\delta^T H \\delta$. All eigenvalues $>0$ certifies a strict local minimum; mixed signs indicate a **saddle point** (ubiquitous in high-dimensional deep learning loss landscapes).""",
        "diagnostic_question": "How do the eigenvalues of the Hessian distinguish a local minimum from a saddle point?",
    },

    # ===================== PROBABILITY, INFO THEORY & OPTIMIZATION =====================
    {
        "id": "bayes-theorem",
        "title": "Bayes' Theorem",
        "domain": "Mathematics",
        "subdomain": "Probability Theory",
        "summary": "Updating prior beliefs into posterior distributions given observed evidence, and the intractable evidence integral.",
        "difficulty": 2,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["bayes", "posterior", "prior", "likelihood", "evidence"],
        "resources": [
            {"title": "Wikipedia: Bayes' Theorem", "url": "https://en.wikipedia.org/wiki/Bayes%27_theorem", "kind": "wiki"},
            {"title": "3Blue1Brown: Bayes Theorem", "url": "https://www.3blue1brown.com/lessons/bayes-theorem", "kind": "lecture"},
        ],
        "learning_material": """### Building on Conditional Probability and Integrals
Since $P(A \\cap B) = P(A|B)P(B) = P(B|A)P(A)$:
$$p(\\theta \\mid D) = \\frac{p(D \\mid \\theta) p(\\theta)}{\\int p(D \\mid \\theta') p(\\theta')\\,d\\theta'}$$

### Computational Bottleneck
In high-dimensional latent variable models, computing the normalizing integral $p(D)$ is intractable—motivating MAP estimation, Variational Inference, and Score Matching.""",
        "diagnostic_question": "Why can we find the MAP estimate argmax_theta p(theta | D) without computing the denominator p(D)?",
    },
    {
        "id": "gaussian-distribution",
        "title": "Gaussian Distribution",
        "domain": "Mathematics",
        "subdomain": "Probability Theory",
        "summary": "Univariate and multivariate normal densities, covariance matrices, affine closure, and isotropic noise.",
        "difficulty": 2,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["gaussian", "normal distribution", "covariance", "multivariate"],
        "resources": [
            {"title": "Wikipedia: Multivariate Normal Distribution", "url": "https://en.wikipedia.org/wiki/Multivariate_normal_distribution", "kind": "wiki"},
            {"title": "Seeing Theory: Distributions", "url": "https://seeing-theory.brown.edu/probability-distributions/index.html", "kind": "interactive"},
        ],
        "learning_material": """### Building on Integrals and Matrices
A $d$-dimensional Gaussian $\\mathcal{N}(\\mu, \\Sigma)$ has density:
$$p(x) = \\frac{1}{(2\\pi)^{d/2}|\\Sigma|^{1/2}} \\exp\\left(-\\frac{1}{2}(x-\\mu)^T \\Sigma^{-1}(x-\\mu)\\right)$$

### Closure Properties
Any affine transform $Ax + b$ of a Gaussian is still Gaussian, and conditional/marginal distributions remain Gaussian—which makes VAE reparameterization and DDPM forward noising analytically tractable.""",
        "diagnostic_question": "If X ~ N(0, I), what is the distribution of mu + sigma * X?",
    },
    {
        "id": "expectation-variance",
        "title": "Expectation and Variance",
        "domain": "Mathematics",
        "subdomain": "Probability Theory",
        "summary": "Expected value E[X], linearity of expectation, variance, covariance, and Monte Carlo estimation.",
        "difficulty": 2,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["expectation", "variance", "covariance", "monte carlo"],
        "resources": [
            {"title": "Wikipedia: Expected Value", "url": "https://en.wikipedia.org/wiki/Expected_value", "kind": "wiki"},
            {"title": "Harvard Stat 110 (Blitzstein)", "url": "https://projects.iq.harvard.edu/stat110/home", "kind": "lecture"},
        ],
        "learning_material": """### Building on Integrals and Basic Probability
$\\mathbb{E}[g(X)] = \\int g(x)p(x)\\,dx$. Expectation is **always linear**: $\\mathbb{E}[aX + bY] = a\\mathbb{E}[X] + b\\mathbb{E}[Y]$ even if $X, Y$ are dependent.

### Variance Scaling
$\\text{Var}(aX) = a^2\\text{Var}(X)$. For independent variables, $\\text{Var}(X + Y) = \\text{Var}(X) + \\text{Var}(Y)$—the exact rule showing that a dot product of two $d_k$-dimensional unit-variance vectors has variance $d_k$.""",
        "diagnostic_question": "If q_i and k_i are independent with mean 0 and variance 1, what is Var(sum_{i=1}^{d} q_i k_i)?",
    },
    {
        "id": "central-limit-theorem",
        "title": "Central Limit Theorem",
        "domain": "Mathematics",
        "subdomain": "Probability Theory",
        "summary": "Convergence of standardized i.i.d. sample means to a Gaussian distribution at rate O(1/sqrt(n)).",
        "difficulty": 3,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["clt", "law of large numbers", "sample mean", "concentration"],
        "resources": [
            {"title": "Wikipedia: Central Limit Theorem", "url": "https://en.wikipedia.org/wiki/Central_limit_theorem", "kind": "wiki"},
            {"title": "3Blue1Brown: Central Limit Theorem", "url": "https://www.3blue1brown.com/lessons/clt", "kind": "lecture"},
        ],
        "learning_material": """### Building on Gaussian Distribution and Expectation
For i.i.d. random variables $X_1, \\dots, X_n$ with mean $\\mu$ and finite variance $\\sigma^2$:
$$\\frac{\\bar{X}_n - \\mu}{\\sigma / \\sqrt{n}} \\xrightarrow{d} \\mathcal{N}(0, 1)$$

### Practical Meaning
Monte Carlo estimators (like mini-batch SGD gradients) have standard error shrinking as $1/\\sqrt{n}$: cutting gradient noise in half requires $4\\times$ the batch size.""",
        "diagnostic_question": "To cut the standard error of a Monte Carlo estimate by a factor of 10, how many times more samples do you need?",
    },
    {
        "id": "shannon-entropy",
        "title": "Shannon Entropy",
        "domain": "Mathematics",
        "subdomain": "Information Theory",
        "summary": "Surprisal -log p(x), average uncertainty H(p), lossless source coding limit, and cross-entropy.",
        "difficulty": 3,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["entropy", "shannon", "cross-entropy", "bits", "surprisal"],
        "resources": [
            {"title": "Wikipedia: Entropy (Information Theory)", "url": "https://en.wikipedia.org/wiki/Entropy_(information_theory)", "kind": "wiki"},
            {"title": "Visual Information Theory (Chris Olah)", "url": "https://colah.github.io/posts/2015-09-Visual-Information/", "kind": "interactive"},
            {"title": "A Mathematical Theory of Communication (Shannon, 1948)", "url": "https://people.math.harvard.edu/~ctm/home/text/others/shannon/entropy/entropy.pdf", "kind": "paper"},
        ],
        "learning_material": """### Building on Logarithms and Expectation
The information content (surprisal) of an outcome with probability $p(x)$ is $-\\log_2 p(x)$ bits. Its expected value is **Shannon entropy**:
$$H(p) = -\\sum_x p(x)\\log_2 p(x)$$

### Cross-Entropy
Using code lengths from model $q$ on data from $p$ costs $H(p, q) = -\\mathbb{E}_p[\\log q(X)] \\ge H(p)$—the exact training loss for classification and language modeling.""",
        "diagnostic_question": "Which discrete distribution over K outcomes maximizes Shannon entropy, and what is its value in bits?",
    },
    {
        "id": "kl-divergence",
        "title": "Kullback-Leibler (KL) Divergence",
        "domain": "Mathematics",
        "subdomain": "Information Theory",
        "summary": "Relative entropy D_KL(p || q), Gibbs' inequality (non-negativity), and forward vs. reverse KL asymmetry.",
        "difficulty": 3,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["kl divergence", "relative entropy", "forward kl", "reverse kl"],
        "resources": [
            {"title": "Wikipedia: Kullback-Leibler Divergence", "url": "https://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence", "kind": "wiki"},
            {"title": "Information Theory, Inference, and Learning Algorithms (MacKay)", "url": "https://www.inference.org.uk/mackay/itila/", "kind": "textbook"},
        ],
        "learning_material": """### Building on Shannon Entropy
KL divergence measures the extra bits wasted when encoding $p$ with a code optimized for $q$:
$$D_{\\text{KL}}(p \\| q) = H(p, q) - H(p) = \\mathbb{E}_p\\left[\\log \\frac{p(X)}{q(X)}\\right] \\ge 0$$

### Asymmetry
$D_{\\text{KL}}(p \\| q)$ (forward KL) is **mode-covering** ($q$ must be non-zero wherever $p > 0$); $D_{\\text{KL}}(q \\| p)$ (reverse KL, used in VAEs and RLHF) is **mode-seeking**.""",
        "diagnostic_question": "Why does minimizing reverse KL(q || p) tend to lock onto a single mode of a multimodal distribution p?",
    },
    {
        "id": "convexity",
        "title": "Convex Functions and Jensen's Inequality",
        "domain": "Mathematics",
        "subdomain": "Optimization",
        "summary": "Convex sets, epigraphs, positive semi-definite Hessian criterion, global optimality, and Jensen's inequality.",
        "difficulty": 3,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["convexity", "jensen inequality", "global minimum"],
        "resources": [
            {"title": "Wikipedia: Convex Function", "url": "https://en.wikipedia.org/wiki/Convex_function", "kind": "wiki"},
            {"title": "Convex Optimization (Boyd & Vandenberghe)", "url": "https://web.stanford.edu/~boyd/cvxbook/", "kind": "textbook"},
        ],
        "learning_material": """### Building on Hessians and Expectation
A function $f$ is convex iff for all $t \\in [0, 1]$, $f(tx + (1-t)y) \\le t f(x) + (1-t) f(y)$ (equivalently $H_f(x) \\succeq 0$ everywhere). Every local minimum of a convex function is global.

### Jensen's Inequality
For convex $f$, $f(\\mathbb{E}[X]) \\le \\mathbb{E}[f(X)]$. Applying this to $-\\log$ immediately proves $D_{\\text{KL}}(p \\| q) \\ge 0$ and derives the VAE ELBO.""",
        "diagnostic_question": "Use Jensen's inequality on the concave function log(x) to prove that KL(p || q) >= 0.",
    },
    {
        "id": "lagrange-multipliers",
        "title": "Lagrange Multipliers and Duality",
        "domain": "Mathematics",
        "subdomain": "Optimization",
        "summary": "Constrained optimization via Lagrangians, KKT conditions, and dual problems.",
        "difficulty": 3,
        "estimated_hours": 3.5,
        "is_frontier": False,
        "keywords": ["lagrange multipliers", "kkt", "duality", "constrained optimization"],
        "resources": [
            {"title": "Wikipedia: Lagrange Multiplier", "url": "https://en.wikipedia.org/wiki/Lagrange_multiplier", "kind": "wiki"},
            {"title": "Convex Optimization Ch. 5 (Boyd)", "url": "https://web.stanford.edu/~boyd/cvxbook/", "kind": "textbook"},
        ],
        "learning_material": """### Building on Gradients and Convexity
To minimize $f(x)$ subject to $g(x) = 0$, the constraint surface must be tangent to the level set of $f$, so $\\nabla f(x^*) = \\lambda \\nabla g(x^*)$—stationary points of $\\mathcal{L}(x, \\lambda) = f(x) - \\lambda g(x)$.

### Applications in ML
Lagrange multipliers derive the closed-form maximum-entropy (Boltzmann/softmax) distribution and the exact optimal RLHF policy $\\pi^*(y|x) \\propto \\pi_{\\text{ref}}(y|x)e^{r(x,y)/\\beta}$.""",
        "diagnostic_question": "Geometrically, why must grad f and grad g be parallel at a constrained optimum of f(x) subject to g(x) = 0?",
    },
    {
        "id": "gradient-descent",
        "title": "Gradient Descent and SGD",
        "domain": "Mathematics",
        "subdomain": "Optimization",
        "summary": "Iterative first-order minimization, step-size stability, condition-number bottlenecks, and mini-batch SGD.",
        "difficulty": 3,
        "estimated_hours": 3.0,
        "is_frontier": False,
        "keywords": ["gradient descent", "sgd", "learning rate", "step size"],
        "resources": [
            {"title": "Wikipedia: Gradient Descent", "url": "https://en.wikipedia.org/wiki/Gradient_descent", "kind": "wiki"},
            {"title": "Why Momentum Really Works (Distill)", "url": "https://distill.pub/2017/momentum/", "kind": "interactive"},
        ],
        "learning_material": """### Building on Gradients, Hessians, and CLT
Gradient descent iterates $\\theta_{t+1} = \\theta_t - \\eta \\nabla L(\\theta_t)$. For an $L$-smooth function, convergence requires $\\eta < 2/L$; the convergence rate slows linearly with the Hessian condition number $\\kappa = L/\\mu$.

### Stochastic Gradient Descent (SGD)
Replacing the full dataset gradient with a random mini-batch estimator gives unbiased updates at $O(B)$ cost per step.""",
        "diagnostic_question": "What happens to gradient descent on a quadratic bowl when the step size eta exceeds 2 / lambda_max?",
    },
    {
        "id": "adam-optimizer",
        "title": "Adam and AdamW Optimizers",
        "domain": "Mathematics",
        "subdomain": "Optimization",
        "summary": "Exponential moving averages of first/second gradient moments, bias correction, and decoupled weight decay.",
        "difficulty": 3,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["adam", "adamw", "momentum", "adaptive learning rate"],
        "resources": [
            {"title": "Wikipedia: Stochastic Gradient Descent (Adam)", "url": "https://en.wikipedia.org/wiki/Stochastic_gradient_descent#Adam", "kind": "wiki"},
            {"title": "Adam: A Method for Stochastic Optimization (Kingma & Ba, 2014)", "url": "https://arxiv.org/abs/1412.6980", "kind": "paper"},
            {"title": "Decoupled Weight Decay Regularization (Loshchilov & Hutter, 2017)", "url": "https://arxiv.org/abs/1711.05101", "kind": "paper"},
        ],
        "learning_material": """### Building on Gradient Descent
Adam combines momentum $m_t = \\beta_1 m_{t-1} + (1-\\beta_1)g_t$ with per-parameter diagonal preconditioning $v_t = \\beta_2 v_{t-1} + (1-\\beta_2)g_t^2$.

### AdamW
Standard L2 regularization interacts poorly with Adam's $\\sqrt{\\hat{v}_t}$ denominator; **AdamW** decouples weight decay directly into $\\theta_{t+1} = (1 - \\eta\\lambda)\\theta_t - \\eta \\frac{\\hat{m}_t}{\\sqrt{\\hat{v}_t} + \\epsilon}$.""",
        "diagnostic_question": "Why does Adam apply bias correction m_hat = m_t / (1 - beta_1^t) during the first few training steps?",
    },
    {
        "id": "odes",
        "title": "Ordinary Differential Equations (ODEs)",
        "domain": "Mathematics",
        "subdomain": "Analysis",
        "summary": "Continuous dynamical systems dx/dt = f(x, t), matrix exponentials e^(At), linear stability, and RK4 solvers.",
        "difficulty": 3,
        "estimated_hours": 5.0,
        "is_frontier": False,
        "keywords": ["ode", "matrix exponential", "dynamical systems", "rk4"],
        "resources": [
            {"title": "Wikipedia: Ordinary Differential Equation", "url": "https://en.wikipedia.org/wiki/Ordinary_differential_equation", "kind": "wiki"},
            {"title": "MIT 18.03 Differential Equations", "url": "https://ocw.mit.edu/courses/18-03sc-differential-equations-fall-2011/", "kind": "lecture"},
        ],
        "learning_material": """### Building on Integrals, Taylor Series, and Eigenvalues
A linear ODE $\\dot{x} = Ax$ has exact solution $x(t) = e^{At}x(0)$ where $e^{At} = \\sum_{k=0}^\\infty \\frac{(At)^k}{k!}$.

### Stability & Discretization
Trajectories decay to zero iff every eigenvalue of $A$ satisfies $\\text{Re}(\\lambda_i) < 0$. Zero-order-hold discretization converts continuous LTI ODEs into discrete recurrences used by State Space Models (Mamba).""",
        "diagnostic_question": "How do the eigenvalues of A govern whether x'(t) = Ax(t) decays, oscillates, or diverges?",
    },
    {
        "id": "sdes",
        "title": "Stochastic Differential Equations (SDEs)",
        "domain": "Mathematics",
        "subdomain": "Stochastic Analysis",
        "summary": "Brownian motion, Ito's Lemma, Fokker-Planck density evolution, and Anderson's reverse-time SDE theorem.",
        "difficulty": 4,
        "estimated_hours": 6.0,
        "is_frontier": False,
        "keywords": ["sde", "brownian motion", "ito lemma", "fokker-planck"],
        "resources": [
            {"title": "Wikipedia: Stochastic Differential Equation", "url": "https://en.wikipedia.org/wiki/Stochastic_differential_equation", "kind": "wiki"},
            {"title": "Stochastic Differential Equations (Oksendal)", "url": "https://link.springer.com/book/10.1007/978-3-642-14394-6", "kind": "textbook"},
        ],
        "learning_material": """### Building on ODEs and Gaussian Distributions
An SDE adds infinitesimal Gaussian increments $dW_t \\sim \\mathcal{N}(0, dt)$ to a drift: $dx = f(x, t)\\,dt + g(t)\\,dW_t$.

### Ito's Lemma & Reverse-Time SDEs
Because $(dW_t)^2 = dt$, Ito calculus adds a second-derivative term to the chain rule. Reversing a noising SDE in time requires only the **score** $\\nabla_x \\log p_t(x)$—the continuous foundation of diffusion models.""",
        "diagnostic_question": "Why does Ito's lemma include a second-derivative term that does not appear in ordinary calculus?",
    },
    {
        "id": "hilbert-spaces",
        "title": "Complex Hilbert Spaces",
        "domain": "Mathematics",
        "subdomain": "Functional Analysis",
        "summary": "Complete complex inner-product spaces, Dirac bra-ket notation, Hermitian observables, and tensor products.",
        "difficulty": 3,
        "estimated_hours": 4.5,
        "is_frontier": False,
        "keywords": ["hilbert space", "bra-ket", "hermitian", "tensor product"],
        "resources": [
            {"title": "Wikipedia: Hilbert Space", "url": "https://en.wikipedia.org/wiki/Hilbert_space", "kind": "wiki"},
            {"title": "Quantum Country", "url": "https://quantum.country/", "kind": "interactive"},
        ],
        "learning_material": """### Building on Complex Numbers and Eigenvalues
A complex inner product $\\langle u | v \\rangle = u^\\dagger v$ uses the conjugate transpose so $\\langle v | v \\rangle \\ge 0$.

### Operators & Tensor Products
- **Hermitian** operators ($H^\\dagger = H$) have real eigenvalues and model physical observables.
- **Tensor products** $\\mathcal{H}_A \\otimes \\mathcal{H}_B$ combine subsystems, giving $n$ qubits a $2^n$-dimensional state space.""",
        "diagnostic_question": "Why does combining n two-level systems produce a 2^n-dimensional Hilbert space rather than a 2n-dimensional space?",
    },
    {
        "id": "unitary-operators",
        "title": "Unitary Operators",
        "domain": "Mathematics",
        "subdomain": "Functional Analysis",
        "summary": "Norm-preserving complex linear maps U^dagger U = I, reversible evolution, and quantum logic gates.",
        "difficulty": 3,
        "estimated_hours": 2.5,
        "is_frontier": False,
        "keywords": ["unitary", "isometry", "quantum gates", "reversible"],
        "resources": [
            {"title": "Wikipedia: Unitary Operator", "url": "https://en.wikipedia.org/wiki/Unitary_operator", "kind": "wiki"},
            {"title": "Nielsen & Chuang Ch. 2", "url": "https://michaelnielsen.org/qcqi/", "kind": "textbook"},
        ],
        "learning_material": """### Building on Complex Hilbert Spaces
An operator $U$ is unitary iff $U^\\dagger U = U U^\\dagger = I$. It preserves all inner products $\\langle Uu | Uv \\rangle = \\langle u | v \\rangle$ and has eigenvalues on the complex unit circle ($|\\lambda| = 1$).

### Physical Meaning
Closed quantum time evolution $U(t) = e^{-iHt/\\hbar}$ and every noiseless quantum gate must be unitary so total probability sums to 1.""",
        "diagnostic_question": "Prove that every eigenvalue of a unitary matrix has absolute value 1.",
    },

    # ===================== COMPUTER SCIENCE & SYSTEMS =====================
    {
        "id": "recursion",
        "title": "Programming and Recursion",
        "domain": "Computer Science",
        "subdomain": "Core CS",
        "summary": "Procedural abstraction, call stacks, base/inductive cases in recursion, and numerical Python/C++.",
        "difficulty": 1,
        "estimated_hours": 4.0,
        "is_frontier": False,
        "keywords": ["programming", "recursion", "call stack", "python"],
        "resources": [
            {"title": "Wikipedia: Recursion (Computer Science)", "url": "https://en.wikipedia.org/wiki/Recursion_(computer_science)", "kind": "wiki"},
            {"title": "Harvard CS50x", "url": "https://cs50.harvard.edu/x/", "kind": "lecture"},
        ],
        "learning_material": """### Building on Logic and Induction
A recursive procedure solves a problem by reducing it to smaller instances of itself until reaching a base case—mirroring mathematical induction directly on the runtime call stack.""",
        "diagnostic_question": "How does memoization turn an exponential recursive function (like naive Fibonacci) into linear time?",
    },
    {
        "id": "dags-graph-algorithms",
        "title": "Directed Acyclic Graphs (DAGs)",
        "domain": "Computer Science",
        "subdomain": "Algorithms",
        "summary": "Graph representations, Big-O analysis, BFS/DFS, Kahn's topological sort, and dynamic programming on DAGs.",
        "difficulty": 2,
        "estimated_hours": 5.0,
        "is_frontier": False,
        "keywords": ["dag", "topological sort", "graphs", "dynamic programming", "big-o"],
        "resources": [
            {"title": "Wikipedia: Directed Acyclic Graph", "url": "https://en.wikipedia.org/wiki/Directed_acyclic_graph", "kind": "wiki"},
            {"title": "Algorithms (Jeff Erickson)", "url": "https://jeffe.cs.illinois.edu/teaching/algorithms/", "kind": "textbook"},
        ],
        "learning_material": """### Building on Recursion and Limits
A directed graph is a **DAG** iff it has no directed cycles, which holds iff it admits a topological ordering in $O(V + E)$ time.

### Applications
Dependency resolution (this curriculum!), build systems, computational graphs for automatic differentiation, and dynamic programming subproblem graphs are all DAGs.""",
        "diagnostic_question": "How does Kahn's algorithm detect whether a directed graph contains a cycle?",
    },
    {
        "id": "automatic-differentiation",
        "title": "Automatic Differentiation",
        "domain": "Computer Science",
        "subdomain": "ML Systems",
        "summary": "Reverse-mode AD over computational DAGs, Wengert tape, VJPs, and activation checkpointing.",
        "difficulty": 3,
        "estimated_hours": 4.0,
        "is_frontier": False,
        "keywords": ["autodiff", "autograd", "reverse-mode", "checkpointing"],
        "resources": [
            {"title": "Wikipedia: Automatic Differentiation", "url": "https://en.wikipedia.org/wiki/Automatic_differentiation", "kind": "wiki"},
            {"title": "Karpathy: micrograd", "url": "https://github.com/karpathy/micrograd", "kind": "interactive"},
            {"title": "Automatic Differentiation in ML: A Survey", "url": "https://arxiv.org/abs/1502.05767", "kind": "paper"},
        ],
        "learning_material": """### Building on DAGs and Jacobian Matrices
Reverse-mode AD evaluates a scalar loss forward through a computational DAG, then traverses the DAG in reverse topological order accumulating adjoints $\\bar{v}_i = \\frac{\\partial L}{\\partial v_i}$ via local VJPs.

### Complexity
Computing gradients with respect to $N$ parameters costs only a small constant multiple of one forward pass—regardless of whether $N = 10$ or $N = 10^{11}$.""",
        "diagnostic_question": "Why does reverse-mode AD require storing intermediate forward activations, and how does gradient checkpointing trade compute for memory?",
    },
    {
        "id": "roofline-model",
        "title": "GPU Memory Hierarchy and Roofline Model",
        "domain": "Computer Science",
        "subdomain": "Systems",
        "summary": "SIMT warps, Tensor Cores, on-chip SRAM vs. off-chip HBM bandwidth, and arithmetic intensity.",
        "difficulty": 3,
        "estimated_hours": 4.5,
        "is_frontier": False,
        "keywords": ["roofline", "gpu", "sram", "hbm", "arithmetic intensity"],
        "resources": [
            {"title": "Wikipedia: Roofline Model", "url": "https://en.wikipedia.org/wiki/Roofline_model", "kind": "wiki"},
            {"title": "How to Scale Your Model (DeepMind)", "url": "https://jax-ml.github.io/scaling-book/", "kind": "textbook"},
        ],
        "learning_material": """### Core Hardware Reality
An H100 GPU delivers ~1000 TFLOP/s (FP16) but only ~3.35 TB/s of HBM bandwidth—a ridge point near ~300 FLOPs per byte loaded.

### Compute-Bound vs. Memory-Bound
Operations with arithmetic intensity below the ridge point (softmax, LayerNorm, single-token LLM decoding) stall waiting on HBM reads. Fusing operations inside ultra-fast on-chip **SRAM** eliminates redundant HBM round trips.""",
        "diagnostic_question": "What is the arithmetic intensity of multiplying two N x N FP16 matrices, and why is it compute-bound for large N?",
    },
    {
        "id": "gpu-shared-memory-tiling",
        "title": "GPU Shared-Memory Tiling (CUDA / Triton)",
        "domain": "Computer Science",
        "subdomain": "Systems",
        "summary": "Staging rectangular matrix tiles in SRAM, coalesced global loads, warp reductions, and Triton block kernels.",
        "difficulty": 4,
        "estimated_hours": 6.0,
        "is_frontier": False,
        "keywords": ["cuda", "triton", "tiling", "shared memory", "kernels"],
        "resources": [
            {"title": "Wikipedia: CUDA", "url": "https://en.wikipedia.org/wiki/CUDA", "kind": "wiki"},
            {"title": "Triton Language Tutorials", "url": "https://triton-lang.org/main/getting-started/tutorials/index.html", "kind": "interactive"},
        ],
        "learning_material": """### Building on the Roofline Model
By loading $B \\times B$ blocks of $A$ and $B$ into on-chip shared memory (SRAM) once and reusing each scalar across $B$ multiply-adds, tiled GEMM reduces HBM traffic by a factor of $B$.

### Triton Abstraction
Triton exposes block-level tile operations in Python and compiles coalesced memory loads and shared-memory layouts automatically.""",
        "diagnostic_question": "How much does a B x B shared-memory tile reduce global HBM reads during matrix multiplication?",
    },
    {
        "id": "ring-all-reduce",
        "title": "Collective Communication and Ring All-Reduce",
        "domain": "Computer Science",
        "subdomain": "Distributed Systems",
        "summary": "All-Reduce, Reduce-Scatter, All-Gather, NVLink vs. InfiniBand bandwidth, and communication-compute overlap.",
        "difficulty": 3,
        "estimated_hours": 4.5,
        "is_frontier": False,
        "keywords": ["all-reduce", "reduce-scatter", "all-gather", "nccl", "distributed"],
        "resources": [
            {"title": "Wikipedia: Collective Operation", "url": "https://en.wikipedia.org/wiki/Collective_operation", "kind": "wiki"},
            {"title": "MIT 6.824 Distributed Systems", "url": "https://pdos.csail.mit.edu/6.824/", "kind": "lecture"},
        ],
        "learning_material": """### Building on DAGs and GPU Architecture
A bandwidth-optimal **Ring All-Reduce** executes a `Reduce-Scatter` followed by an `All-Gather`, transferring $2\\frac{N-1}{N}M$ bytes per GPU—constant per-GPU volume regardless of cluster size $N$.

### Connection to FSDP / ZeRO
Because All-Reduce = Reduce-Scatter + All-Gather, sharding parameters across GPUs (FSDP) achieves the exact same communication volume as unsharded Data Parallelism.""",
        "diagnostic_question": "Why does Ring All-Reduce scale to thousands of GPUs without increasing per-GPU bandwidth volume?",
    },
    {
        "id": "finite-fields",
        "title": "Finite Fields and Modular Arithmetic",
        "domain": "Mathematics",
        "subdomain": "Algebra & Cryptography",
        "summary": "Prime fields GF(p), modular inverses, polynomial rings over finite fields, and the Schwartz-Zippel Lemma.",
        "difficulty": 3,
        "estimated_hours": 4.5,
        "is_frontier": False,
        "keywords": ["finite fields", "modular arithmetic", "schwartz-zippel", "cryptography"],
        "resources": [
            {"title": "Wikipedia: Finite Field", "url": "https://en.wikipedia.org/wiki/Finite_field", "kind": "wiki"},
            {"title": "MoonMath Manual", "url": "https://leastauthority.com/community-matters/moonmath-manual/", "kind": "textbook"},
        ],
        "learning_material": """### Building on Polynomials and Proofs
Arithmetic modulo a prime $p$ forms a finite field $\\mathbb{F}_p$ where every non-zero element has a unique multiplicative inverse ($a^{p-2} \\bmod p$).

### Schwartz-Zippel Lemma
Two distinct degree-$d$ polynomials over $\\mathbb{F}_p$ agree on at most $d$ points, so testing equality at a single random challenge $r \\in \\mathbb{F}_p$ catches forgery with probability $\\ge 1 - d/p$.""",
        "diagnostic_question": "Why does the Schwartz-Zippel lemma require a large field size p >> d for cryptographic soundness?",
    },
]
