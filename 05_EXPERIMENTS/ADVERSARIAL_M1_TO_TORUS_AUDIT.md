# ADVERSARIAL AUDIT: THE TOP-LEVEL TRANSITION FROM M1 VERIFICATION CONTRACT TO 2-TORUS AND RETURN STERILITY

**Target of Attack:** The top-level foundational transition:
$$\text{Verification Contract (M1)} \quad \longrightarrow \quad \text{2-Torus } \mathbb{T}^2 \text{ and Return Sterility } (\#\mathrm{Fix}_1 = \#\mathrm{Fix}_2 = 1).$$
**Epistemic Status (`GR_closed=false`):** **Conditional / Partially Formalized.** Machine-checked Lean 4.30 obstructions (`03_FORMALIZATION/D0/Condensed/ConcreteDiracLichnerowiczAndTorusObstructions.lean`) rigorously rule out finite automata, finite graphs, and 1D circles $S^1 = \mathbb{T}^1$ from supporting aperiodic hyperbolic reversible dynamics, establishing $d = 2$ as minimal among compact smooth tori $\mathbb{T}^d$. However, ruling out **non-smooth compact phase spaces** (Cantor sets, solenoids, subshifts of finite type) is **not** forced by M1 alone and remains an explicit topological/smooth-manifold modeling assumption.

## 1. Attack Line 1: Why Continuous 2-Torus $\mathbb{T}^2$ and not Finite Automata, Graphs, Spheres, or Non-Smooth Compacta?

### The Skeptic's Attack
"In `VerificationContract.lean`, `State`, `Record`, and `Line` are arbitrary types (e.g. `Bool`). There is no manifold, no topology, no torus $\mathbb{T}^2 = \mathbb{R}^2/\mathbb{Z}^2$. Informal appeals to the Hairy Ball Theorem on $S^2$ or non-compactness of $\mathbb{R}^2$ do not rule out finite automata, finite graphs, or non-smooth compact phase spaces."

### Rigorous Separation: Proved in Lean 4.30 vs. Explicit Modeling Assumptions

1. **Dual-Channel Independence (Channel II does not use $\mathbb{T}^2$):**
   Channel II (Typed Preparation Register) operates on the finite lattice of verification masks $M \subseteq \{1, 2\}$ over a discrete $q$-alphabet with atomic readout $a(q,k) = 1 + q^k$, producing $(q, r) = (2, 2)$ and the zone ladder $(9, 11, 13)$ without invoking $\mathbb{T}^2$ or $\mathrm{GL}_2(\mathbb{Z})$.

2. **Machine-Proved Obstructions in Lean 4.30 (`ConcreteDiracLichnerowiczAndTorusObstructions.lean`, 0 `sorry`, 0 custom `axiom`):**
   - **Finite automata & finite graphs are rigorously excluded from aperiodic dynamics (`finite_state_bijection_is_periodic`, `finite_state_no_aperiodic_orbit`)**: By the Pigeonhole Principle (`Finite.exists_ne_map_eq_of_infinite`), every bijection $T : S \simeq S$ on any finite state space (`[Fintype S]`) has purely periodic orbits ($\forall s \in S,\ \exists k > 0,\ T^k(s) = s$) and admits **no** injective (aperiodic) forward orbit. Hence no deterministic reversible finite automaton or finite-graph bijection can realize unbounded aperiodic hyperbolic mixing.
   - **1D compact torus $S^1 = \mathbb{T}^1$ is rigorously excluded (`gl1_int_periodic_order_two`)**: Every invertible integer endomorphism $A \in \mathrm{GL}_1(\mathbb{Z})$ ($|A| = 1$) satisfies $A^2 = 1$, forcing period $\le 2$ and zero hyperbolicity on $S^1$.
   - **$d = 2$ is strictly minimal among compact tori $\mathbb{T}^d$ with hyperbolic volume-preserving linear automorphisms (`gl2_golden_matrix_minimal_hyperbolic`)**: The golden matrix $A_{\mathrm{gold}} = \begin{pmatrix} 1 & 1 \\ 1 & 0 \end{pmatrix} \in \mathrm{GL}_2(\mathbb{Z})$ has $\det = -1$ ($|\det| = 1$), $\operatorname{tr} = 1$, hyperbolic eigenvalue $\varphi = (1+\sqrt{5})/2 > 1$ with $0 < \varphi^{-1} < 1$, exact eigenvector $(\varphi, 1)^\top$, and unbounded growth $\varphi^n \ge 1 + n(\varphi - 1)$.

3. **Explicitly Open / Assumed Topological Hypotheses (NOT Proved from M1 Alone):**
   - **Non-smooth compact phase spaces survive M1 alone**: Subshifts of finite type on Cantor sets, $p$-adic / profinite solenoids, and symbolic Markov shifts admit reversible aperiodic hyperbolic homeomorphisms without being smooth manifolds. Restricting Channel I from a general compact metric space to a connected compact abelian Lie group ($\mathbb{T}^d$) is an **explicit smoothness/Lie-group postulate**, not a theorem derived from finite M1 records.
   - **Heuristic exclusion of $S^2$ and $\mathbb{R}^2$**: The Hairy Ball obstruction (no pair of commuting non-vanishing vector fields on $S^2$) and non-compactness of $\mathbb{R}^2$ are standard differential-topological heuristics that apply *after* assuming a smooth compact manifold carrier; they are not formalized inside the M1 Lean kernel.

## 2. Attack Line 2: Why Linear Endomorphisms $\mathrm{GL}_2(\mathbb{Z})$ and Area Conservation?

### The Skeptic's Attack
"Even on $\mathbb{T}^2$, general dynamical maps are nonlinear diffeomorphisms. Why must the update map $T$ be a linear integer matrix with $|\det T| = 1$?"

### Honest Assessment
- **Conditional on the $\mathbb{T}^2 = \mathbb{R}^2/\mathbb{Z}^2$ abelian Lie-group postulate**: Group automorphisms of $\mathbb{T}^2$ preserving the zero-phase lattice $\mathbb{Z}^2$ and invertibility (no unrecorded merging of pre-images) are precisely $\mathrm{GL}_2(\mathbb{Z})$ ($|\det T| = 1$).
- **What remains an assumption**: Excluding nonlinear Anosov diffeomorphisms of $\mathbb{T}^2$ relies on the Franks–Manning topological conjugacy theorem (every Anosov diffeomorphism of $\mathbb{T}^2$ is topologically conjugate to its linear action on $H_1(\mathbb{T}^2, \mathbb{Z}) \cong \mathbb{Z}^2$), which is an external smooth-dynamics result not formalized in Lean.

## 3. Attack Line 3: The Sterility Condition ($\#\mathrm{Fix}_1 = 1, \#\mathrm{Fix}_2 = 1$)

- **Operational motivation**: $\#\mathrm{Fix}_1 = 1$ excludes non-origin static fixed points (frozen sectors); $\#\mathrm{Fix}_2 = 1$ excludes 2-cycles (single-bit oscillators collapsing below the 4-role space).
- **Exact algebraic rigidity within $\mathrm{GL}_2(\mathbb{Z})$**: Once $A \in \mathrm{GL}_2(\mathbb{Z})$ satisfies $\#\mathrm{Fix}_1(A) = \#\mathrm{Fix}_2(A) = 1$, $A$ is forced into the golden conjugacy class ($\det A = -1, |\operatorname{tr} A| = 1$), where $\#\mathrm{Fix}_3(A) = L_3 = 4$ identically. No matrix in $\mathrm{GL}_2(\mathbb{Z})$ is sterile at steps 1, 2, and 3.
- **Boundary**: This algebraic rigidity holds *inside* $\mathrm{GL}_2(\mathbb{Z})$; it does not by itself eliminate non-toral dynamical models.

## 4. Attack Line 4: Zone Capacity Threshold ($|V| \ge 9 \implies n^* = 5, m = 11$)

- Given $|\Omega_8| = 8$ active roles plus 1 halt/archive witness, the minimal zone capacity is $|V| \ge 9$.
- Along the golden return sequence $(1, 1, 4, 5, 11, \dots)$, $n^* = 5$ is the first index achieving $\#\mathrm{Fix}_n \ge 9$, giving $m = 11$.

## 5. Honest Audit Summary Table

| Component | Machine-Proved in Lean 4.30 | Explicit External / Modeling Assumption |
|---|---|---|
| **Finite automata / finite graphs excluded from aperiodic dynamics** | **Yes** (`finite_state_bijection_is_periodic`, `finite_state_no_aperiodic_orbit`) | Requires demanding aperiodic/unbounded reversible dynamics |
| **1D torus $S^1$ excluded; $d=2$ minimal for hyperbolic $\mathrm{GL}_d(\mathbb{Z})$** | **Yes** (`gl1_int_periodic_order_two`, `gl2_golden_matrix_minimal_hyperbolic`) | Applies within compact smooth tori $\mathbb{T}^d$ |
| **Exclusion of non-smooth compacta (Cantor sets, solenoids, subshifts)** | **No** | **Explicit smooth-manifold / abelian-Lie-group postulate** |
| **Linearity $\mathrm{GL}_2(\mathbb{Z})$ over nonlinear diffeomorphisms** | **No** (Franks–Manning not formalized) | External smooth-dynamics / group-automorphism postulate |
| **Sterility $\implies$ golden class & $\#\mathrm{Fix}_3 = 4$** | **Yes** (within $\mathrm{GL}_2(\mathbb{Z})$) | Conditional on $\mathrm{GL}_2(\mathbb{Z})$ carrier |

### Conclusion
The M1 $\to \mathbb{T}^2 / \mathrm{GL}_2(\mathbb{Z})$ transition is **not** a pure derivation from finite verification records alone. Finite automata, finite graphs, and 1D circles are rigorously ruled out in Lean 4.30 from supporting aperiodic hyperbolic automorphisms, and Channel II provides an independent finite-register path. However, selecting the smooth 2-torus $\mathbb{T}^2$ over non-smooth compact symbolic/profinite spaces (Cantor sets, solenoids) remains an explicit topological/smoothness modeling assumption that must be stated transparently to external referees.
