# Millennium Legacy Notes (Archived from Book 02 in Stage IV)

The five sections below were archived from `01_BOOKS/BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md` to keep the active corpus focused on finite verification logic and its genuine combinatorial/geometric theorems, without millennium-problem framing. Each corresponding Lean file remains in `03_FORMALIZATION/D0/` for registry and build compatibility (`0` Lean importers).

---

## 1. Former Book 02 §02.10.3 (P vs NP / `HeatTraceLyapunov.lean`)

### 02.10.3 Runtime as navigation, not search: the global potential complexity cell

A finite predicate permits checking an answer. Additional information is needed to find one efficiently.

**What is proved.** In [HeatTraceLyapunov](../03_FORMALIZATION/D0/Complexity/HeatTraceLyapunov.lean), `LyapunovNavigable` supplies a finite score, a solution and strict selection of that solution (`D0-PVSNP-LYAPUNOV-M1-001`, `ASSUMP-GLOBAL-LYAPUNOV-POTENTIAL`) [^b02-23].

The solution is then unique for this score. Each other state fails the same selection criterion.

This statement quantifies over competitors for one supplied selector. It gives no lower bound for algorithms that lack that selector [^b02-24].

**Check of the proposed heat limit.** Extend accept/reject labels to a vector `b`. For the symmetric graph Laplacian the proposed expression is

```math
V:=\lim_{u\to\infty}e^{-uL}\,b,
```

With no boundary conditions, diagonalizing `L` shows that this is the orthogonal projection onto `ker L` [^b02-25]. On a connected graph it is the constant mean. In particular it cannot strictly separate two vertices.

For example, start with labels `(1,0)` on a single edge. The difference vector has eigenvalue two. Its coefficient decays as `exp(−2u)` while the mean is unchanged.

A harmonic extension with clamped boundary values solves a different problem. Even then one must prove that the resulting score selects the desired state [^b02-26].

**Cost.** A tolerance alone gives no iteration bound without a convergence estimate. The cost of one step also depends on the representation of the graph [^b02-27].

Bounds at a fixed finite level can depend on the entire level size. Relating that size to the length of an encoded instance is an additional obligation [^b02-28].

The proposed regularized complexity inclusion remains unproved [^b02-29]. A bound on a spectral gap alone does not supply a uniform solver or address the classical P versus NP question.

No dimension threshold separating easy and hard instances follows from the selector theorem [^b02-30].

The reusable result here is uniqueness conditional on strict selection.

---

## 2. Former Book 02 §02.27.1 (Navier–Stokes / `LatticeHydroNoBlowup.lean`)

### 02.27.1 Bounds at fixed resolution [^b02-52]

[LatticeHydroNoBlowup](../03_FORMALIZATION/D0/Dynamics/LatticeHydroNoBlowup.lean) proves the following bound for a finite matrix with entries bounded in magnitude by `B` and density at least `ρ_min>0` (`D0-HYDRO-NO-BLOWUP-KAPPA-001`).

$$
|\mathrm{spectralTracePower}(L,\rho,k)|
 \le |N|^{k+1}(B/\rho_{\min})^k,\qquad k\ge3.
$$

The second conclusion is nonemptiness of the inverse limit of the specified archive system. Neither conclusion provides a
velocity trajectory satisfying fluid equations. The bound can grow with the number of lattice sites and the inverse density floor.

Finite dimension alone permits finite-time divergence, as in `x′=x²` with `x(0)=1`. A fluid regularity argument needs evolution estimates that persist under refinement. No continuum regularity claim follows here.

---

## 3. Former Book 02 §02.28 tail (Hodge / `HodgeAlgebraicRealization.lean`)

### A second example of a conditional result

The proposed finite analogue (D0-Hodge-class) uses compatible rational cohomology data. Its proposed realization uses rational combinations of subcomplexes respecting refinement [^b02-53].

The [formal statement](../03_FORMALIZATION/D0/Topology/HodgeAlgebraicRealization.lean) has a smaller domain. It supplies a selector on two labels,

1. `algebraic`
2. `nonAlgebraicIndex`

The field `algebraic_forced` supplies strict selection of the first label (`ASSUMP-HODGE-ALGEBRAIC-FORCING`). The uniqueness in `D0-HODGE-M1-REDUCTIO-001` follows from that field.
The model does not construct cycles or show that a given cohomology class admits such a representative.

In particular, stability under conjugation does not by itself determine Hodge type. A sum of conjugate classes of two different types can be fixed by conjugation.

The classical conjecture lies outside this two-label selector [^b02-54]. The lesson for the detector
calculation is the same. Identify which part of the result is already specified by the input.

---

## 4. Former Book 02 §02.29 tail (Riemann / `CriticalAxisM1.lean`)

### Reflection in a spectral parameter

A finite spectrum permits several encodings. One has to specify which, if any, has the proposed reflection symmetry.

For example, on the nonzero spectrum of a finite self-adjoint `D` write `ζ_D(s)=Tr |D|^(−s)=Σ λ_n^(−s/2)` with `λ_n` the positive eigenvalues of `D²`.

**Reflection [^b02-55].** The equation $\sigma=1-\sigma$ has the unique solution $\sigma=1/2$. This is the content of
[CriticalAxisM1](../03_FORMALIZATION/D0/Spectral/CriticalAxisM1.lean) (`D0-RIEMANN-AXIS-M1-001`). The
application of the reflection to a spectrum is an additional premise (`ASSUMP-PACKAGING-REFLECTION-SYMMETRY`).

A spectral sum need not have this symmetry. For `D=[2]` the values at zero and one are 1 and 1/2. Even
a reflection-symmetric function can have distinct
zeros interchanged by reflection, as `s(1−s)` does.

Consequently the fixed point of the chosen reflection establishes neither a functional equation
nor the location of any zeros. The Riemann hypothesis is outside the finite calculation.

---

## 5. Former Book 02 §02.30 tail (BSD / `BSDRankNullityPassport.lean`)

### Master-chain anchor: one $\kappa$-invariant, two passports

The general question is whether two readouts of a finite object measure the same invariant. A shared input is insufficient. An adjacency matrix, for example, has both a nullity and a trace.

The historical analogy [^b02-56] concerns two proposed records of rank. The finite result actually available here concerns the adjacency matrix of the scene.

[BSDRankNullityPassport](../03_FORMALIZATION/D0/Synthesis/BSDRankNullityPassport.lean) reuses the scene calculation
(`D0-BSD-RANK-PASSPORT-001`, `D0-KERNEL-ZONE-SPLIT-001`). The theorem records the vertex and
edge counts, three row patterns and a list of thirty within-zone differences in the kernel.

The dimension count is transparent. In a zone of size `n`, choose one base vertex. Subtract its basis vector from
each of the other `n−1` basis vectors. These differences are independent, and the three disjoint supports give

$$
(9-1)+(11-1)+(13-1)=30.
$$

The three constant-zone directions carry `A_W` of §02.18.4. Its determinant is `2·9·11·13`, so this block is invertible. Thus the scene adjacency has nullity thirty and rank three.

The analogy with analytic rank [^b02-57] supplies no identification of the two measurements. No conclusion
concerning the Birch–Swinnerton-Dyer conjecture or its further arithmetic factors [^b02-58] enters the derivation.

For the phase calculation, the useful quantities remain the specified counts and the drift accumulated during the observation window.
