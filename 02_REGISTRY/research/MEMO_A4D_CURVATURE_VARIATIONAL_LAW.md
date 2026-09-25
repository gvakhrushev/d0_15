# MEMO — Finite curvature variational law: torsion forced, rotation bounded, ratio open

**Status:** RESEARCH SYNTHESIS / candidate, not ledger-minted.
**Grade:** narrated from machine-checked owners, plus exact finite linear algebra
run in this packet. Weakest load-bearing leg: the invariant computation is
`numpy.linalg` over `float64` with residual `1e-8`, reproducible from the script
below, **not** Lean. Nothing here is `CORE-FORMALIZED`.
**Parents:** `A4DAffineOriginSolderBoundary`, `ArchiveAffineCartanConnection`,
`A4DCoframeParentConstraint`, `A4DPrimalDualCellPairing`, `RoleSignature`.
**Does not touch:** the two named parent memos
`MEMO_A4D_MIXED_LETTER_PLAQUETTE_CURVATURE` and
`MEMO_A4D_CURVATURE_ACTION_GRAVITY_GATE` are absent from the tree; this packet
does not reconstruct them.

---

## 0. Verdict

`ROTATIONAL-ACTION-BOUNDED-RATIO-OPEN`

The odd/translation sector splits in two, and only one half is physical:

- On faces with rotational holonomy `P = I`, the translation block is a genuine
  vector, its quadratic action is **unique up to scale**, and its Hessian is
  computed in closed form.
- On faces with `P ≠ I`, the translation block is **pure gauge**: a node
  translation deletes it. No invariant sees it, and none should.

The rotational sector is two-dimensional. Every conjugation-invariant quadratic
form on `so(1,3)` is `α K + β T` with `K` the Killing form and `T` the
`η`-trace form. One-sided definiteness, the energy condition already used for
`fluxEnergy`, forces the ratio into the open interval `|α/β| < 1/2`. It does
**not** pick a point inside it. The two endpoints are degenerate, with kernels
equal to the pure boosts and the pure rotations respectively.

The single missing datum is one real parameter, `α/β`, or a principle that sets
it. No section, no pairing, and no new carrier is missing.

---

## 1. Owned facts used, quoted by file

1. Based gauge law (`ArchiveAffineCartanConnection.lean`,
   `affineBasedHolonomy_gauge_shift`): for a node gauge `h_x = (E, c)`,
   `t' = E t + (I - P') c` and `P' = E P E⁻¹`.
2. Full origin covariance (`A4DAffineOriginSolderBoundary.lean`,
   `affineOrigin_fullCovariance`): a difference of two affine points of the
   **same** node gauge transforms by `E` alone.
3. Linear-only defect (`affineOrigin_linearOnlySolder_defect`,
   `affineOrigin_pureTranslation_residual`): transporting the solder leg by the
   linear part only leaves residual exactly `c`.
4. Raw frame action is linear (`rawFullSolderFrameAction_is_linear_right_action`):
   right multiplication by `Λ`, no additive `RoleSpace` term.
5. `roleSign` (`Algebra/RoleSignature.lean`): `A ↦ +1`, `B, C, D ↦ -1`. A
   signature, not an ordering.
6. `algebraicComplementPairing` pairs scalar cochain degrees `k` with `4 - k`
   only. It does not apply to `AffineCartanMap`.

---

## 2. The translation block is gauge whenever P ≠ I

From fact 1 with `E = I`: `t' = t + (I - P) c`. If `P ≠ I` then `I - P` is
invertible on a line and `c = -(I - P)⁻¹ t` is a node gauge. It sends `t` to
`0`. Explicitly `(L, t) = (2, 5)` is conjugate to `(2, 0)`.

Hence no conjugation invariant of the holonomy depends on `t` when `P ≠ I`.
The character blindness `tr(T_Θ ρ(Λ)) = tr ρ(Λ)` is the abelian face of this,
not a separate defect: `t` carries no conjugacy information there.

At `P = I` the same formula gives `t' = t` for every translation `c`, so no
gauge removes it. That is the only physical odd sector.

### Consequence for the solder section

`q = t + (P - I) v` is a vector for any affine-point section `v`. But for
`P ≠ I` it measures the displacement between the chosen section and a gauge in
which `t = 0`. Two sections give two different `q` from one connection. The
section adds a representative, not an observable. This is why
`AffineSolderOriginAction` is correctly left uninstantiated: its own comment
says so, and the gauge law shows an instantiation cannot change a gauge
invariant.

---

## 3. The flat sector, computed

With `P = I` the plaquette shift is the discrete exterior derivative of the
translation field. In two base directions,

```
t_01(x) = b_0(x) + b_1(x+e_0) - b_1(x) - b_0(x+e_1).
```

### 3.1 The contraction is unique

Symmetric bilinear forms on the 4-dimensional fibre: 10. Invariance under the
owned Lorentz action `Aᵀ η + η A = 0`: constraint rank 9, kernel dimension 1,
and that line is exactly `roleLorentzMetric`. So

```
S[b] = Σ_faces η(t(b), t(b))
```

is the unique quadratic, up to one overall scale.

### 3.2 The Hessian

At `L = 3`, one internal component, 18 real variables:

```
spec K = { 0 ×10,  3 ×4,  6 ×4 }
```

Kernel, exactly and with nothing left over (orthogonal residual `1.2e-15`):

- 2 constant translations, one per direction;
- the image of the discrete gradient `b_r = φ(x+e_r) - φ(x)`, dimension
  `L² - 1 = 8`.

No zero mode is physical. The nonzero spectrum has the closed form

```
λ(p) = 4 sin²(p_0/2) + 4 sin²(p_1/2)
```

once per momentum, the second branch being the kernel. It reproduces `L = 3`
and `L = 5` exactly, including multiplicities
`{0×26, 1.382×4, 2.764×4, 3.618×4, 5×8, 7.236×4}` at `L = 5`. The momentum
dependence comes from the plaquette. No Laplacian was inserted.

`{0×10, 3×4, 6×4}` is the spectrum quoted for `K_A` in the frozen
action-selection no-go. `K_A` is this operator. `K_B` needs a fibre metric
other than `η`, which the Lorentz action excludes in this sector.

---

## 4. The rotational sector

Near the identity the rotational holonomy lands in `so(1,3)`, dimension 6.
Quadratic forms: 21. Invariance under `A ↦ [X, A]` for all `X ∈ so(1,3)`:
constraint rank 19, so **two** invariants.

| form | definition | signature | rank |
|---|---|---|---|
| `T` | `tr(A η C η)` | `(0, 6)` negative definite | 6 |
| `K` | `tr(ad_A ad_C)`, Killing | `(3, 3)` | 6 |

`[K, T] = 0`, so they share an eigenbasis, which is the boost/rotation split of
the basis `{(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)}`:

```
T = -2 · 1_6
K = diag(+4,+4,+4, -4,-4,-4)     on (boosts, rotations)
```

Hence

```
α K + β T = diag( 4α - 2β  [×3 boosts],   -4α - 2β  [×3 rotations] ).
```

### 4.1 What definiteness gives, and where it stops

Requiring one-sided definiteness, the condition already imposed on
`fluxEnergy`:

| `α/β` | signature on (boosts, rotations) |
|---|---|
| `0` | `(0, 6)` definite |
| `±1/2` | `(0, 3)` plus a 3-dimensional kernel |
| `|α/β| > 1/2` | `(3, 3)` indefinite |

So the energy condition forces `|α/β| < 1/2` and **nothing inside it**. The
interval is the result, not a step toward a point.

The two endpoints are not anonymous. At `α/β = +1/2` the kernel is the three
boosts; at `α/β = -1/2` it is the three rotations. Each is a different theory:
one charges only rotations, the other only boosts.

### 4.2 Why there is no third invariant

The Pontryagin pairing needs the Hodge star on 2-forms, hence `ε_abcd`. With
only `roleSign` available the star is identically zero: its matrix on the basis
has rank 0, and so does the cross term `tr(A η (*C) η)`. The parity-odd
invariant is untypable, not unselected. This matches the typing audit, where
the internal orientation was the one item with no owner.

---

## 5. The map

| object | status |
|---|---|
| translation curvature at `P = I` | forced, spectrum computed (§3) |
| translation curvature at `P ≠ I` | pure gauge, no invariant (§2) |
| solder section `v_x` | changes representative only, not observable (§2) |
| rotational curvature, quadratic | `α K + β T`, ratio in `(-1/2, 1/2)` (§4) |
| parity-odd curvature term | untypable, no internal orientation (§4.2) |
| coframe quartic `e⁴` | possible, noncanonical: `referenceCellWeight` carries a free coefficient `c` |

---

## 5b. The torsion action is indefinite, and the rotational one is not

`roleLorentzMetric` has signature `(1,3)`. The scalar Hessian of section 3 is
positive semidefinite, with eigenvalues `mu(p) >= 0`. The full torsion Hessian
is their tensor product, so its eigenvalues are `sign(eta_c) * mu(p)`. One
internal component propagates with the wrong sign.

No overall rescaling repairs it. Flipping the global sign makes the three
spatial components ghostly instead of the one timelike component; both signs
are present either way. At `L = 3` that is 8 propagating modes of the bad sign
against 24 of the good sign, per the `{3 x4, 6 x4}` nonzero spectrum.

By contrast `T = tr(A eta C eta)` is negative definite on all six generators of
`so(1,3)`, boosts and rotations alike, because it is an adjoint form rather
than a vector form. So `-T` is positive definite on the whole rotational
curvature. The rotational action is bounded. The torsion action is not, and
the obstruction is the signature of the owned metric, not a missing
constraint.

This demotes section 3. The torsion quadratic is still the unique
Lorentz-invariant one, and its spectrum stands, but uniqueness no longer reads
as health: the only invariant in that sector is ghostly. Removing the
timelike component by hand would take a preferred direction, which is exactly
the frame structure excluded in section 6.1.

## 5c. No torsion contraction is healthy at generic momentum

Identifying the internal index with the base index at the flat background
`e = delta` allows three independent contractions of the torsion 3-tensor
`t^a_{mn}`:

    A = t_lmn t^lmn,   B = t_lmn t^mln,   C = v_n v^n  with  v_n = t^l_{l n}.

Each is indefinite separately. The teleparallel combination `A/4 + B/2 - C` is
also indefinite: signature `(5,1)` at `p = (2 pi/3, 0, 0, 0)`.

The best-looking alternative, `-A + 2B`, is negative semidefinite on every
momentum with at least one vanishing component, and it fails as soon as all
four are nonzero. At `p = (1.0, 0.7, -0.4, 2.0)` a scan of `17^3` coefficient
triples, all nonzero ratios up to scale 2, finds **no** semidefinite form.
The axis-aligned semidefiniteness is an artifact of a degenerate momentum.

So the ghost in section 5b is not an artifact of using only `A`. It persists
across the whole three-dimensional space of index contractions. Boundedness of
a torsion quadratic requires something other than an index contraction, and
nothing else is typed.

## 6. What remains

Exactly one number: `ρ = α/β ∈ (-1/2, 1/2)`, or a principle fixing it.

Owned conditions that were checked and do **not** fix it: conjugation
covariance, Lorentz covariance, one-sided definiteness, locality, the tested
lattice symmetries. Each is already spent above.

The smallest principle that would fix it is a **relative weighting of boosts
against rotations**. Two concrete forms it could take:

1. equality of the two eigenvalues, which gives `ρ = 0` and recovers the pure
   trace form `T`;
2. vanishing on boosts or on rotations, which gives the endpoints `ρ = ±1/2`
   and a half-flat theory.

Nothing currently owned chooses among these three. Choosing is the whole of the
remaining freedom in the quadratic curvature action.

### 6.1 The selector no-go does not transfer

`FINITE-LORENTZ-SELECTOR-NOGO-TERMINAL` leaves a ratio `beta_N` unfixed in
`E_N = c_N(E_{eta,N} + beta_N E_{sp,N})`. That looks identical to `rho` and is
not. `E_sp` retains a preferred unit timelike vector `T`
(`A4D_ANISOTROPIC_RAYS_NATURALITY_SELECTOR`), and a boost moves it, so `E_sp`
is a metric-plus-frame law. Both `K` and `T` here are built from `eta` and the
bracket alone, so both are invariant under the full Lorentz action, boosts
included. The no-go blocks a frame-dependent ray. There is no such ray here.

### 6.2 The Hessian order cannot see rho

The discrete curl is linear, so at quadratic order a pure boost curls to a pure
boost. The Hessian is block diagonal and

    lambda_boost(p) = (4 rho - 2) mu(p),   lambda_rot(p) = (-4 rho - 2) mu(p),

with the same `mu(p) = 4 sin^2(p/2)` as in section 3. The spectrum reports the
two eigenvalues separately. It does not relate them.

### 6.3 The first order that could

The commutator `[w_r, w_s]` enters one order higher, and the bracket relates
the sectors:

    [B_i, B_j] = rotation,   [R_i, R_j] = rotation,   [B_i, R_j] = boost.

The rotation-only subsector is closed: pure rotation links produce only
rotation commutators, the boost component stays zero, and the energy collapses
to the single eigenvalue `-4 rho - 2`. That subsector is as computable as
section 3, for any fixed `rho`.

The cross bracket is the first coupling, and it multiplies the boost eigenvalue
`4 rho - 2`. A cubic observable built from it depends on `rho` in a way the
quadratic spectrum does not. It measures `rho`; it does not fix it. Fixing
still requires equality of the eigenvalues or the vanishing of one, and no
owned principle supplies either.

---

## 6b. The same shape of gap one floor down

`kernelPoly` (`A4DConstitutiveKernelClassification.lean:31`) is the family

    K_α = I + H + α H²

on the constitutive shadow. `squaredFlux_same_flat_value_and_firstJet` proves
every member shares the flat value and the first jet, so matching `H` kills
nothing. What does cut is positivity: `kernelPoly_positive_of_quarter_lt`
proves `K_α` strictly positive for `α > 1/4`.

The bound is sharp, not an artifact of the proof. On a symmetric `H` the form
in an eigenvalue `λ` reads `1 + λ + α λ²`, with discriminant `1 - 4α`. For
`α < 1/4` the discriminant is positive and the form takes a negative value
(minimum eigenvalue `-0.6` at `α = 0.1` on `H = [[0,2],[2,0]]`). At `α = 1/4`
the minimum is zero. Above it the form is positive.

So the constitutive floor has exactly the gap the curvature floor has: an open
ray of viable coefficients, cut by definiteness, with no owned principle
picking a point. Two floors, one shape of obstruction. A principle that fixes
either fixes the pattern for both; a computation on one floor cannot close the
other, because both are already fully constrained by the same condition.

## 6c. The weight ladder offers a number and withholds the map

`hodgeGramTraceDegree` (`ArchiveRefinementHodgeWeights.lean`) is not a free
parameter. At coarse cycle `L = 2` the node mass is `2` at zero and `1`
elsewhere, so the Gram trace at form degree `k` is `3^(4-k)`: `81, 27, 9, 3, 1`.
The ratio per degree is exactly 3, and the binomial sum is `(1+3)^4 = 256`.

`kernelPoly` weights powers of `H` by `(1, 1, α)`. These are different
gradings: form degree against polynomial degree in an endomorphism. Nothing
owned maps one to the other. But the two naive readings are no longer equal.

- Degree 2 against degree 1 gives `9/27 = 1/3`, and `1/3 > 1/4`, so it lands
  inside the positivity ray.
- Degree 2 against degree 0 gives `9/81 = 1/9`, and `1/9 < 1/4`, so positivity
  kills it outright.

`refinement_sameTrace_distinct` already shows a trace cannot select a matrix.
What it did not show is that the ladder distinguishes the candidates once a
grading identification is supplied: one reading survives, one is excluded. The
missing datum is therefore smaller than a principle. It is a single typed map
from form degree to polynomial degree in `H`. With it, `α` is either `1/3` or
impossible. Without it, the ladder and the kernel sit on adjacent floors with
no stair between them.

## 6d. The grading map is not missing. It is excluded.

`kernelPoly_degree_preserving` derives degree preservation from one hypothesis:
`H` commutes with the degree operator. That hypothesis is not free.
`flatStaggeredH_preserves_degree` (`A4DDiscreteEnergyKernel.lean:920`) proves
the staggered first jet preserves each literal Fock degree. So `H` maps each
form degree to itself, and both `H` and `H²` stay inside one degree sector.

The two readings of section 6c compared Gram traces of **different** degrees,
`9/27` and `9/81`. Both are untyped. A ratio of traces from two sectors cannot
weight an operator that never mixes those sectors. The candidate `α = 1/3` is
withdrawn, and so is `α = 1/9`; neither had a carrier.

What survives inside a single degree is the trace of that degree alone, and a
single trace is a scale, not a ratio. `refinement_sameTrace_distinct` then
applies directly: equal trace, distinct matrices. The ladder fixes the mass of
each sector and says nothing about `α` inside it.

The gap therefore moves back from "one typed map" to a genuine absence. No
owned quantity distinguishes `α` above `1/4`, and the obvious source, the
refinement weights, is structurally barred from doing so because `H` is
degree-diagonal. The same bar applies to `ρ`: the boost and rotation sectors
are likewise unmixed at quadratic order, so no cross-sector trace can set
their ratio either.

## 6e. Retraction: alpha was never a D0 coefficient

The header of `A4DConstitutiveKernelClassification.lean` states the premise
this packet treated as a conclusion: "`H` is an independently supplied
symmetric linear symbol. The constructive flux operator is not on this
baseline, so the family is stated for that supplied `H`. Counting positivity
for `α > 1/4` is not Lorentzian Hodge positivity. No value of `α` is
selected."

`kernelPoly` is used nowhere except its own file and the claim map. The
constructive energy is `fluxEnergy` (`A4DDiscreteEnergyKernel.lean:480`), and
it contains only `ψ·ψ` and terms linear in the coframe. There is no `H²` term
in it at all. So `α` does not range over an open ray of D0 theories. It
ranges over ways to complete an operator that was handed in from outside.

Sections 6b, 6c and 6d are correct about that supplied operator and are
withdrawn as statements about D0. The degree obstruction of 6d explains why
the file's own theorems cannot select `α`; it does not record a gap in the
theory. The theory never contained `α`.

The curvature ratio `ρ` is not affected, because `K` and `T` are built from
`η` and the bracket, both owned, and neither is supplied. That ray stands.
The constitutive ray was a misreading, and the two gaps are not the same
shape after all.

## 6f. The plain character is excluded by definiteness

The cheapest even scalar is `4 - tr Λ`. Expanded through the exponential,
`tr Λ = 4 + φ²` on a boost of rapidity `φ` and `tr Λ = 4 - θ²` on a rotation
by `θ`, verified to `10⁻⁴` at three amplitudes. So

    4 - tr Λ = -|boost|² + |rotation|²

at quadratic order: signature `(3, 3)`. In the eigenbasis of section 4 that is
the Killing direction, and every indefinite point lies outside `|ρ| < 1/2`.
Definiteness removes it at once.

This is the same statement as the trace blindness, one step sharper. The
character does not merely ignore the translation block. On the rotational
block it lands in the sector the energy condition has already ruled out. The
viable ray is exactly the set of forms that are **not** characters: each of
them weights boosts and rotations with the same sign, which no class function
built from `tr Λⁿ` does, since every such power repeats the sign split.

The consequence is practical. A Wilson plaquette action, summed characters of
`Λ`, is indefinite on this carrier for every choice of coefficients, because
each character is. The bounded curvature action has to be written in the
boost/rotation basis directly, as `(-4ρ-2)|R|² + (4ρ-2)|B|²` with `|ρ| < 1/2`,
and it cannot be repackaged as a trace.

## 6g. The linear curvature scalar is identically zero

The Hilbert term is linear in curvature, so it was the obvious thing to reach
for once the quadratic ray refused to collapse. It is typed: `solderMatrix`
exists, equals `η` at the flat coframe, and `SolderNondegenerate` puts the
inverse on exactly the admissible configurations. No `ε` is needed.

It is also zero. The scalar contracts both algebra indices of `F` against
`η`, giving `tr(η F)`. Every `F` in `so(1,3)` satisfies `Fᵀ η + η F = 0`, so
`η F` is skew, and the trace of a skew matrix vanishes. Checked on all six
basis generators and on five random algebra elements drawn by projecting to
the constraint. All ten values are zero.

So the linear term is not unselected and not untyped. It is the zero
functional on this carrier. A torsionful correction does not revive it: the
torsion action is indefinite at generic momentum by section 5c, and adding
zero to an indefinite form leaves it indefinite.

The curvature action is therefore quadratic or nothing. The ray
`|ρ| < 1/2` is not a temporary stand-in for a linear term that will
eventually be derived. There is no linear term to derive.

## 6h. The ray is the dimension of the frame, not a choice of form

`.lin` is typed as `V ≃ₗ V`, a bare linear equivalence. `IsRoleLorentz` is not
part of that type. `LorentzAffineExteriorConnection` adds it afterwards as a
`Prop`, and the comment there says the translations stay unconstrained. So
even curvature lives in `GL(4)` unless something narrows it.

The narrowing decides everything, and the decision is a dimension count.

| algebra | dimension | invariant quadratic forms |
|---|---|---|
| `gl(4)` | 16 | 2: `tr(XY)` and `(tr X)(tr Y)` |
| `so(1,3)` | 6 | 2: Killing and `η`-trace, not proportional |
| `so(4)` | 6 | 2 |
| `so(1,2)` | 3 | 1 |
| `so(3)` | 3 | 1 |

The lemma that simple algebras have one form is right, and it applies exactly
where the frame is three-dimensional. `so(1,2)` and `so(3)` each give a single
invariant, so there `ρ` is an overall scale and there is no family. `so(1,3)`
and `so(4)` give two, with residual 8 between Killing and the trace form, so
the ray is real. The signature is irrelevant: `so(4)` matches `so(1,3)`, and
`so(3)` matches `so(1,2)`.

What produces the second form is the fourth role. The role set is
`{A, B, C, D}`, four elements, and the fourth is what stops the algebra being
simple. The clothing block of degree 1 lives on an `so(1,2)` bracket and
therefore has no ray; it also does not vote, because even curvature is read
off `.lin`, not off the clothing.

So the live fork is no longer "which form". It is "does the variational
channel narrow `.lin` to a three-role subalgebra". If it does, `ρ` collapses
to a scale and the even action is unique up to normalization. If the fourth
role stays in the frame, the ray is forced and the verdict is a two-parameter
family. Nothing owned says which. The fourth role is the whole of the
question.

## 6i. The family is forced, because the frame dimension is

Section 6h left a fork: narrow `.lin` to three roles and the ray dies, keep
four and it survives. The fork was already closed by a theorem.

`role_signature_1_3` proves `positiveRoles = 1` and `negativeRoles = 3`.
`role_cardinality_four` proves the frame has four elements. Dropping `A`
would drop the unique positive role and falsify the first. Dropping any
spatial role would falsify the second. The frame dimension is not a dial.

And the dimension is exactly the one that produces the ray. Counting
invariant quadratic forms on `so(1, d-1)`:

| d | algebra dim | invariants |
|---|---|---|
| 2 | 1 | 1 |
| 3 | 3 | 1 |
| 4 | 6 | 2 |
| 5 | 10 | 1 |
| 6 | 15 | 1 |

Four is the unique Lorentzian dimension in this range with two invariants.
It is the dimension where 2-forms are dual to 2-forms, so the algebra splits
into two three-dimensional ideals and each ideal carries its own form. Every
neighbouring dimension is simple and has one.

Since the owned frame has dimension 4 and cannot be narrowed, the even
curvature action is a two-parameter family. Not a fork, not a missing
principle: a consequence of `role_cardinality_four` together with the
invariant count. The verdict is

    VARIATIONAL-LAW-FORCED-UP-TO-FINITE-FAMILY,  dim = 2.

One parameter is the overall scale. The other is `ρ ∈ (-1/2, 1/2)`, the
relative weight of the two ideals, bounded by definiteness and not fixed by
anything owned. That is the whole of the freedom, and it is finite.

## 7. Reproducibility

All numbers in §§3–4 come from one computation: bases built from `η`,
invariance imposed as `ad_Xᵀ G + G ad_X = 0`, kernels by SVD with tolerance
`1e-8`. The script lives in the working notes for this packet and uses only
`numpy`. Rerunning it is the can-fail check: flipping the sign in
`A[j,i] = -η_ii η_jj` takes the basis out of `so(1,3)` and the invariant
dimension jumps.

## 8. Reopening hooks

- An owned internal orientation `ε_abcd` revives the Pontryagin term and adds a
  third, parity-odd, modulus. Currently no source for it.
- An owned boost/rotation weighting principle collapses `(-1/2, 1/2)` to a
  point and makes the rotational action computable at `L = 3` with no fitted
  coefficient.
- A physical, gauge-invariant reading of `t` at `P ≠ I` would require structure
  beyond `AffineCartanMap` conjugation. None is visible in the owned algebra.

## 9. Formalization queue (not done here)

In order, each independently checkable:

1. `translation_block_gauge_trivial_of_rotational_holonomy` — from fact 1,
   constructing `c` explicitly.
2. `flat_torsion_action_unique` — the rank-9 constraint on `Sym²(RoleSpace)`.
3. `flat_torsion_hessian_spectrum_L3` — the `{0×10, 3×4, 6×4}` evaluation.
4. `rotational_quadratic_invariant_dimension_two` — the rank-19 constraint.
5. `definiteness_forces_open_interval` — the signature table of §4.1.

No item depends on the two absent parent memos.
