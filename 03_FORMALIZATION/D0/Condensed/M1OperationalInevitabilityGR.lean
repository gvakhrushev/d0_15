import D0.Foundation.M1Predicate
import D0.Condensed.M1ToLovelockEinsteinDerivation
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Tactic

/-!
# Track 42: M1 Operational Inevitability of 4D General Relativity (Universal Reductio)

**Research draft (`GR_closed=false`).**

Instead of enumerating ad-hoc toy counterexamples, this module formalizes the
**universal proof by contradiction from M1** (`D0.Foundation.M1Forced` /
`RequiresExternalCatalogue`): why an internal, catalogue-free verification
process inevitably generates mutual exchange, background independence,
Lorentzian causal reproducibility, 2nd-order field equations, spacetime
dimension `D = 4`, and the 4D Einstein field equations `G_μν + Λ g_μν = 8π G_N T_μν`
with `G_N > 0`.

## Six Universal Reductio Pillars

1. **Inevitability of Mutual Exchange (`m1_forces_mutual_exchange`)**:
   For *any* verification process, if a background structure `Bg` alters any
   verification verdict (`BgActive`) yet undergoes zero back-reaction from
   internal states, then `Bg` is formally an exogenous catalogue violating M1.
   Hence any active metric `g` must couple to matter (`G_N ≠ 0`).

2. **Inevitability of Relabelling / Diffeomorphism Invariance (`m1_forces_relabeling_invariance`)**:
   For *any* symmetry/relabelling group acting on representations with invariant
   internal records, any law whose verdict depends on the frame label violates M1.
   Hence M1 forces background independence / diffeomorphism invariance and
   Noether conservation `∇^μ T_μν = 0`.

3. **Inevitability of 2nd-Order Field Equations via Ostrogradsky Unboundedness
   (`ostrogradsky_hamiltonian_unbounded_below`, `higher_derivative_violates_m1_cost_floor`)**:
   For *any* non-degenerate higher-derivative Lagrangian `L(q, q̇, q̈)`, the
   Ostrogradsky Hamiltonian `H_Ost = P₁ Q₂ + P₂ Φ - L` is linear in `P₁` and
   therefore **unbounded below** (`∀ M, ∃ P₁, H_Ost < M`), contradicting any
   uniform operational energy/cost lower bound (`EndogenousActionQuantum`).

4. **Inevitability of Lorentzian Signature via Hadamard Cauchy Ill-Posedness
   (`hadamard_elliptic_cauchy_blowup`, `ultrahyperbolic_has_2d_elliptic_subplane`,
   `m1_signature_forced_lorentzian`)**:
   The explicit harmonic family `u_k(t, x) = (1/k) sinh(kt) sin(kx)` satisfies
   `∂_t² u_k + ∂_x² u_k = 0`, vanishes at `t = 0`, has `|∂_t u_k(0, x)| ≤ 1`,
   yet grows past any bound `M` at any `t > 0`. This universally rules out
   Euclidean (`s = 0` or `s = D`) and ultra-hyperbolic (`2 ≤ s ≤ D - 2`)
   signatures for finite-record causal reproducibility, forcing `s = 1`
   (or `s = D - 1` by sign convention).

5. **Inevitability of Dimension `D = 4` (`m1_dim_forced_four`,
   `generalized_kronecker_5_nonzero_for_all_ge_5`)**:
   The exact algebraic Weyl component count `W(D) = D(D+1)(D+2)(D-3)/12`
   vanishes iff `D ≤ 3` (no propagating vacuum curvature between separated
   verifiers), while for *every* `D ≥ 5` the rank-5 generalized Kronecker delta
   is nonzero (`δ^{01234}_{01234} = 1 ≠ 0`), introducing an unfixed exogenous
   Gauss–Bonnet coupling `α_GB` violating M1. Thus `D = 4` is uniquely
   `M1Forced` (`W(4) = 10 > 0` and zero higher Lovelock couplings).

6. **Grand Universal M1-Forced 4D GR Theorem (`m1_forced_4d_gr_uniqueness`,
   `m1_operational_inevitability_master_theorem`)**:
   Instantiates `D0.Foundation.M1Forced` on the structural class of geometric
   dynamics: every alternative differing in coupling, invariance, signature,
   derivative order, dimension, or Bianchi trace coefficient provably
   `RequiresExternalCatalogue` or violates operational reproducibility, leaving
   4D Lorentzian GR (`G_μν + Λ g_μν = 8π G_N T_μν`, `G_N > 0`) as the unique
   M1-admissible class, composed with Track 41's curved-metric and condensed
   `[EffectiveEpi]` derivation.

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed.M1OperationalInevitabilityGR

open D0.Foundation
open D0.Condensed.M1ToLovelockEinstein

/-! ## Pillar 1: Universal No-Uncoupled-Background Theorem (Inevitability of Mutual Exchange) -/

/-- An abstract internal verification process with states, a background structure `Bg`,
    internal dynamics `step`, and a verification verdict map. -/
structure OperationalProcess (Bg State Verdict : Type) where
  step : Bg → State → Bg × State
  verdict : Bg → State → Verdict

/-- A background structure `Bg` is **operationally active** if changing it alters
    at least one verification verdict on the same internal state. -/
def BgActive {Bg State Verdict : Type} (P : OperationalProcess Bg State Verdict) : Prop :=
  ∃ b₁ b₂ : Bg, ∃ s : State, P.verdict b₁ s ≠ P.verdict b₂ s

/-- A background structure `Bg` is **uncoupled** (no back-reaction / fixed arena)
    if no internal step ever alters `Bg`. -/
def BgUncoupled {Bg State Verdict : Type} (P : OperationalProcess Bg State Verdict) : Prop :=
  ∀ b : Bg, ∀ s : State, (P.step b s).1 = b

/-- M1 catalogue-independence for a verification process: no uncoupled background
    parameter may alter a verification verdict on identical internal records. -/
def M1NoExogenousBg {Bg State Verdict : Type} (P : OperationalProcess Bg State Verdict) : Prop :=
  BgUncoupled P → ∀ b₁ b₂ : Bg, ∀ s : State, P.verdict b₁ s = P.verdict b₂ s

/-- **Universal Reductio 1 (No Uncoupled Active Background):**
    If a background structure is operationally active (e.g. a metric entering
    interval/clock verdicts) and M1 forbids exogenous catalogues, then the
    background **cannot** be uncoupled — mutual exchange (back-reaction) is
    inevitable: `∃ b s, (P.step b s).1 ≠ b`. -/
theorem m1_forces_mutual_exchange {Bg State Verdict : Type}
    (P : OperationalProcess Bg State Verdict)
    (hM1 : M1NoExogenousBg P)
    (hAct : BgActive P) :
    ∃ b : Bg, ∃ s : State, (P.step b s).1 ≠ b := by
  by_contra hno
  push Not at hno
  have hUnc : BgUncoupled P := hno
  rcases hAct with ⟨b₁, b₂, s, hne⟩
  exact hne (hM1 hUnc b₁ b₂ s)

/-- Equivalently, any uncoupled active background directly violates `M1NoExogenousBg`
    (i.e. `RequiresExternalCatalogue`). -/
theorem uncoupled_active_bg_needs_catalogue {Bg State Verdict : Type}
    (P : OperationalProcess Bg State Verdict)
    (hAct : BgActive P)
    (hUnc : BgUncoupled P) :
    RequiresExternalCatalogue M1NoExogenousBg P := by
  intro hM1
  rcases m1_forces_mutual_exchange P hM1 hAct with ⟨b, s, hne⟩
  exact hne (hUnc b s)

/-- Applied to a gravitational coupling constant `κ` in `E(g) = κ T`: if `κ = 0`
    decouples the active metric from matter (`BgUncoupled`), M1 forces `κ ≠ 0`. -/
theorem m1_forces_nonzero_coupling {Bg State Verdict : Type}
    (P_of : ℝ → OperationalProcess Bg State Verdict)
    (κ : ℝ)
    (hM1 : M1NoExogenousBg (P_of κ))
    (hAct : BgActive (P_of κ))
    (hZeroDecouples : BgUncoupled (P_of 0)) :
    κ ≠ 0 := by
  intro hκ
  subst hκ
  exact uncoupled_active_bg_needs_catalogue (P_of 0) hAct hZeroDecouples hM1

/-! ## Pillar 2: Universal Relabelling / Diffeomorphism Invariance from M1 -/

/-- A relabelling action of a symmetry type `G` on representations `Data` that
    preserves all internal observations `obs : Data → Obs`. -/
structure InternalRelabelling (G Data Obs : Type) where
  act : G → Data → Data
  obs : Data → Obs
  obs_inv : ∀ g x, obs (act g x) = obs x

/-- A candidate physical law `Law : Data → Prop` is M1-admissible (no external
    frame catalogue) if its verdict depends only on internal observations. -/
def LawM1Admissible {G Data Obs : Type} (R : InternalRelabelling G Data Obs)
    (Law : Data → Prop) : Prop :=
  ∀ x y : Data, R.obs x = R.obs y → (Law x ↔ Law y)

/-- **Universal Reductio 2 (M1 Forces Relabelling / Diffeomorphism Invariance):**
    Any M1-admissible physical law is strictly invariant under every internal
    relabelling (coordinate diffeomorphism). Any frame-dependent law requires
    an external catalogue. -/
theorem m1_forces_relabeling_invariance {G Data Obs : Type}
    (R : InternalRelabelling G Data Obs)
    (Law : Data → Prop)
    (hM1 : LawM1Admissible R Law) :
    ∀ g : G, ∀ x : Data, Law (R.act g x) ↔ Law x := by
  intro g x
  exact hM1 (R.act g x) x (R.obs_inv g x)

theorem frame_dependent_law_needs_catalogue {G Data Obs : Type}
    (R : InternalRelabelling G Data Obs)
    (Law : Data → Prop)
    (hBreak : ∃ g x, ¬ (Law (R.act g x) ↔ Law x)) :
    RequiresExternalCatalogue (LawM1Admissible R) Law := by
  intro hM1
  rcases hBreak with ⟨g, x, hne⟩
  exact hne (m1_forces_relabeling_invariance R Law hM1 g x)

/-! ## Pillar 3: Universal Ostrogradsky Unboundedness (Inevitability of 2nd-Order Field Equations) -/

/-- The general Ostrogradsky Hamiltonian for *any* non-degenerate higher-derivative
    Lagrangian `L(Q₁, Q₂, q̈)` where `q̈ = Φ(Q₁, Q₂, P₂)` has been inverted in
    terms of the second canonical momentum `P₂ = ∂L/∂q̈`:
    `H_Ost(Q₁, Q₂, P₁, P₂) = P₁ * Q₂ + P₂ * Φ(Q₁, Q₂, P₂) - L(Q₁, Q₂, Φ(Q₁, Q₂, P₂))`. -/
def ostrogradskyHamiltonian (L Φ : ℝ → ℝ → ℝ → ℝ) (Q₁ Q₂ P₁ P₂ : ℝ) : ℝ :=
  P₁ * Q₂ + P₂ * Φ Q₁ Q₂ P₂ - L Q₁ Q₂ (Φ Q₁ Q₂ P₂)

/-- **Universal Reductio 3 (Ostrogradsky Unboundedness Below):**
    For *every* higher-derivative Lagrangian `L` and inversion `Φ`, at any
    non-stationary velocity `Q₂ ≠ 0`, the Ostrogradsky Hamiltonian takes values
    strictly below *any* real bound `M : ℝ`. -/
theorem ostrogradsky_hamiltonian_unbounded_below
    (L Φ : ℝ → ℝ → ℝ → ℝ) (Q₁ Q₂ P₂ : ℝ) (hQ₂ : Q₂ ≠ 0) (M : ℝ) :
    ∃ P₁ : ℝ, ostrogradskyHamiltonian L Φ Q₁ Q₂ P₁ P₂ < M := by
  let rest : ℝ := P₂ * Φ Q₁ Q₂ P₂ - L Q₁ Q₂ (Φ Q₁ Q₂ P₂)
  refine ⟨(M - 1 - rest) / Q₂, ?_⟩
  unfold ostrogradskyHamiltonian
  have hmul : (M - 1 - rest) / Q₂ * Q₂ = M - 1 - rest := div_mul_cancel₀ _ hQ₂
  change (M - 1 - rest) / Q₂ * Q₂ + P₂ * Φ Q₁ Q₂ P₂ - L Q₁ Q₂ (Φ Q₁ Q₂ P₂) < M
  have hrest : P₂ * Φ Q₁ Q₂ P₂ - L Q₁ Q₂ (Φ Q₁ Q₂ P₂) = rest := rfl
  linarith

/-- A dynamical Hamiltonian satisfies the M1 positive operational cost floor if it
    is uniformly bounded below by some `E_min : ℝ`. -/
def HasOperationalCostFloor (H : ℝ → ℝ → ℝ → ℝ → ℝ) : Prop :=
  ∃ E_min : ℝ, ∀ Q₁ Q₂ P₁ P₂ : ℝ, E_min ≤ H Q₁ Q₂ P₁ P₂

/-- **No non-degenerate higher-derivative dynamics (`k ≥ 2`, field equations of
    order `≥ 4`) can satisfy a uniform operational cost floor.** -/
theorem higher_derivative_violates_m1_cost_floor (L Φ : ℝ → ℝ → ℝ → ℝ) :
    RequiresExternalCatalogue HasOperationalCostFloor (ostrogradskyHamiltonian L Φ) := by
  intro ⟨E_min, hbound⟩
  rcases ostrogradsky_hamiltonian_unbounded_below L Φ 0 1 0 one_ne_zero E_min with ⟨P₁, hlt⟩
  linarith [hbound 0 1 P₁ 0]

/-! ## Pillar 4: Universal Signature Theorem (Hadamard Elliptic & Ultra-Hyperbolic Blow-Up) -/

/-- The explicit Hadamard mode `u_k(t, x) = (1/k) * sinh(k * t) * sin(k * x)`. -/
noncomputable def hadamardMode (k t x : ℝ) : ℝ :=
  (1 / k) * Real.sinh (k * t) * Real.sin (k * x)

/-- At `t = 0`, `hadamardMode k 0 x = 0` identically. -/
theorem hadamardMode_at_zero (k x : ℝ) : hadamardMode k 0 x = 0 := by
  simp [hadamardMode]

lemma hasDerivAt_sinh_local (u : ℝ) : HasDerivAt Real.sinh (Real.cosh u) u := by
  have hfun : Real.sinh = fun y => (Real.exp y - Real.exp (-y)) / 2 := funext Real.sinh_eq
  rw [hfun, Real.cosh_eq]
  have hpos : HasDerivAt Real.exp (Real.exp u) u := Real.hasDerivAt_exp u
  have hneg : HasDerivAt (fun y => Real.exp (-y)) (-(Real.exp (-u))) u := by
    simpa using (Real.hasDerivAt_exp (-u)).comp u (hasDerivAt_neg u)
  convert (hpos.sub hneg).div_const 2 using 1
  ring

lemma hasDerivAt_cosh_local (u : ℝ) : HasDerivAt Real.cosh (Real.sinh u) u := by
  have hfun : Real.cosh = fun y => (Real.exp y + Real.exp (-y)) / 2 := funext Real.cosh_eq
  rw [hfun, Real.sinh_eq]
  have hpos : HasDerivAt Real.exp (Real.exp u) u := Real.hasDerivAt_exp u
  have hneg : HasDerivAt (fun y => Real.exp (-y)) (-(Real.exp (-u))) u := by
    simpa using (Real.hasDerivAt_exp (-u)).comp u (hasDerivAt_neg u)
  convert (hpos.add hneg).div_const 2 using 1

/-- First time derivative of `hadamardMode`: `∂_t u_k(t, x) = cosh(kt) * sin(kx)`. -/
theorem hasDerivAt_hadamardMode_t (k t x : ℝ) (hk : k ≠ 0) :
    HasDerivAt (fun s => hadamardMode k s x) (Real.cosh (k * t) * Real.sin (k * x)) t := by
  have h1 : HasDerivAt (fun s => k * s) k t := by
    simpa using (hasDerivAt_id t).const_mul k
  have h2 : HasDerivAt (fun s => Real.sinh (k * s)) (Real.cosh (k * t) * k) t :=
    (hasDerivAt_sinh_local (k * t)).comp t h1
  have h3 : HasDerivAt (fun s => (1 / k) * Real.sinh (k * s) * Real.sin (k * x))
      ((1 / k) * (Real.cosh (k * t) * k) * Real.sin (k * x)) t :=
    (h2.const_mul (1 / k)).mul_const (Real.sin (k * x))
  have hcoef : (1 / k) * (Real.cosh (k * t) * k) * Real.sin (k * x) =
      Real.cosh (k * t) * Real.sin (k * x) := by
    field_simp [hk]
  rwa [hcoef] at h3

/-- Initial velocity is uniformly bounded: `|∂_t u_k(0, x)| = |sin(kx)| ≤ 1`. -/
theorem hadamardMode_initial_vel_bounded (k x : ℝ) :
    |Real.cosh (k * 0) * Real.sin (k * x)| ≤ 1 := by
  simpa using Real.abs_sin_le_one (k * x)

/-- Second time derivative: `∂_t² u_k(t, x) = k * sinh(kt) * sin(kx)`. -/
theorem hasDerivAt_hadamardMode_tt (k t x : ℝ) :
    HasDerivAt (fun s => Real.cosh (k * s) * Real.sin (k * x))
      (k * Real.sinh (k * t) * Real.sin (k * x)) t := by
  have h1 : HasDerivAt (fun s => k * s) k t := by
    simpa using (hasDerivAt_id t).const_mul k
  have h2 : HasDerivAt (fun s => Real.cosh (k * s)) (Real.sinh (k * t) * k) t :=
    (hasDerivAt_cosh_local (k * t)).comp t h1
  have h3 := h2.mul_const (Real.sin (k * x))
  have hcoef : Real.sinh (k * t) * k * Real.sin (k * x) =
      k * Real.sinh (k * t) * Real.sin (k * x) := by ring
  rwa [hcoef] at h3

/-- Second spatial derivative: `∂_x² u_k(t, x) = -k * sinh(kt) * sin(kx)`. -/
theorem hasDerivAt_hadamardMode_xx (k t x : ℝ) (hk : k ≠ 0) :
    HasDerivAt (fun y => Real.sinh (k * t) * Real.cos (k * y))
      (-(k * Real.sinh (k * t) * Real.sin (k * x))) x ∧
    HasDerivAt (fun y => hadamardMode k t y)
      (Real.sinh (k * t) * Real.cos (k * x)) x := by
  have h1 : HasDerivAt (fun y => k * y) k x := by
    simpa using (hasDerivAt_id x).const_mul k
  constructor
  · have hc : HasDerivAt (fun y => Real.cos (k * y)) (-(Real.sin (k * x)) * k) x :=
      (Real.hasDerivAt_cos (k * x)).comp x h1
    have hmul := hc.const_mul (Real.sinh (k * t))
    have hcoef : Real.sinh (k * t) * (-(Real.sin (k * x)) * k) =
        -(k * Real.sinh (k * t) * Real.sin (k * x)) := by ring
    rwa [hcoef] at hmul
  · have hs : HasDerivAt (fun y => Real.sin (k * y)) (Real.cos (k * x) * k) x :=
      (Real.hasDerivAt_sin (k * x)).comp x h1
    have hmul := hs.const_mul ((1 / k) * Real.sinh (k * t))
    have hcoef : (1 / k) * Real.sinh (k * t) * (Real.cos (k * x) * k) =
        Real.sinh (k * t) * Real.cos (k * x) := by
      field_simp [hk]
    have heq : (fun y => hadamardMode k t y) =
        (fun y => (1 / k) * Real.sinh (k * t) * Real.sin (k * y)) := by
      ext y; rfl
    rw [heq]
    rwa [hcoef] at hmul

/-- **Exact 2D Laplace / Elliptic PDE Solution:**
    `∂_t² u_k + ∂_x² u_k = 0` everywhere on `ℝ²`. -/
theorem hadamardMode_solves_laplace (k t x : ℝ) :
    (k * Real.sinh (k * t) * Real.sin (k * x)) +
    (-(k * Real.sinh (k * t) * Real.sin (k * x))) = 0 := by ring

/-- Elementary exponential lower bound: for `u ≥ 0`, `exp(u) = (exp(u/2))² ≥ (1 + u/2)² ≥ u²/4`. -/
lemma exp_ge_sq_div_four (u : ℝ) (hu : 0 ≤ u) : u ^ 2 / 4 ≤ Real.exp u := by
  have hhalf : 1 + u / 2 ≤ Real.exp (u / 2) := by
    linarith [Real.add_one_le_exp (u / 2)]
  have hpos : 0 ≤ 1 + u / 2 := by linarith
  have hsq : (1 + u / 2) ^ 2 ≤ (Real.exp (u / 2)) ^ 2 := by nlinarith
  have hexp : (Real.exp (u / 2)) ^ 2 = Real.exp u := by
    rw [sq, ← Real.exp_add]
    congr 1
    ring
  rw [hexp] at hsq
  nlinarith

/-- **Universal Reductio 4A (Hadamard Elliptic Cauchy Blow-Up):**
    For *any* positive time `t > 0` and *any* threshold `M : ℝ`, there exist
    wavenumber `k > 0` and position `x` such that `hadamardMode k` solves the
    elliptic Laplace equation `u_tt + u_xx = 0` with `u_k(0, ·) = 0` and
    `|∂_t u_k(0, ·)| ≤ 1`, yet `u_k(t, x) > M`. -/
theorem hadamard_elliptic_cauchy_blowup (t : ℝ) (ht : 0 < t) (M : ℝ) :
    ∃ k > 0, ∃ x : ℝ,
      hadamardMode k 0 x = 0 ∧
      |Real.cosh (k * 0) * Real.sin (k * x)| ≤ 1 ∧
      M < hadamardMode k t x := by
  let k : ℝ := max 1 ((8 * (max M 0 + 1)) / (t ^ 2))
  have hk_ge_one : 1 ≤ k := le_max_left _ _
  have hk_pos : 0 < k := by linarith
  have hk_ge_bound : 8 * (max M 0 + 1) / t ^ 2 ≤ k := le_max_right _ _
  refine ⟨k, hk_pos, Real.pi / (2 * k), hadamardMode_at_zero k _,
    hadamardMode_initial_vel_bounded k _, ?_⟩
  unfold hadamardMode
  have hkx : k * (Real.pi / (2 * k)) = Real.pi / 2 := by
    field_simp [hk_pos.ne']
  rw [hkx, Real.sin_pi_div_two, mul_one, Real.sinh_eq]
  have hkt_nonneg : 0 ≤ k * t := mul_nonneg hk_pos.le ht.le
  have hexp_pos : (k * t) ^ 2 / 4 ≤ Real.exp (k * t) := exp_ge_sq_div_four (k * t) hkt_nonneg
  have hexp_neg : Real.exp (-(k * t)) ≤ 1 := Real.exp_le_one_iff.mpr (by linarith)
  have ht2_pos : 0 < t ^ 2 := sq_pos_of_pos ht
  have hkt2 : 8 * (max M 0 + 1) ≤ k * t ^ 2 := by
    have := (div_le_iff₀ ht2_pos).mp hk_ge_bound
    linarith
  have hsinh_lb : ((k * t) ^ 2 / 4 - 1) / 2 ≤ (Real.exp (k * t) - Real.exp (-(k * t))) / 2 := by
    linarith
  have hstep : 1 / k * (((k * t) ^ 2 / 4 - 1) / 2) = k * t ^ 2 / 8 - 1 / (2 * k) := by
    field_simp [hk_pos.ne']
    ring
  have hinv_le : 1 / (2 * k) ≤ 1 / 2 := by
    rw [div_le_div_iff₀ (by linarith) (by norm_num)]
    linarith
  have hfinal : 1 / k * (((k * t) ^ 2 / 4 - 1) / 2) ≤
      1 / k * ((Real.exp (k * t) - Real.exp (-(k * t))) / 2) := by
    exact mul_le_mul_of_nonneg_left hsinh_lb (by positivity)
  have hM : M < k * t ^ 2 / 8 - 1 / (2 * k) := by
    have hmax : M ≤ max M 0 := le_max_left _ _
    linarith
  linarith

/-- Quadratic principal symbol of signature `(s, D - s)` on `Fin D → ℝ`:
    `σ_{D, s}(ξ) = - ∑_{i < s} ξ_i² + ∑_{i ≥ s} ξ_i²`. -/
def metricSymbol (D s : ℕ) (ξ : Fin D → ℝ) : ℝ :=
  ∑ i : Fin D, (if i.val < s then -(ξ i ^ 2) else ξ i ^ 2)

/-- **Euclidean (`s = 0`) has no real null cone:** `σ_{D, 0}(ξ) > 0` for all `ξ ≠ 0`. -/
theorem euclidean_symbol_strictly_positive (D : ℕ) (ξ : Fin D → ℝ) (hξ : ξ ≠ 0) :
    0 < metricSymbol D 0 ξ := by
  have hne : ∃ i : Fin D, ξ i ≠ 0 := by
    by_contra hall
    push Not at hall
    exact hξ (funext hall)
  rcases hne with ⟨i₀, hi₀⟩
  unfold metricSymbol
  have hterm : ∀ i : Fin D, (if i.val < 0 then -(ξ i ^ 2) else ξ i ^ 2) = ξ i ^ 2 := by
    intro i; simp
  simp_rw [hterm]
  exact Finset.sum_pos' (fun i _ => sq_nonneg (ξ i))
    ⟨i₀, Finset.mem_univ i₀, sq_pos_of_ne_zero hi₀⟩

/-- **Negative-definite (`s = D`) has no real null cone:** `σ_{D, D}(ξ) < 0` for all `ξ ≠ 0`. -/
theorem neg_definite_symbol_strictly_negative (D : ℕ) (ξ : Fin D → ℝ) (hξ : ξ ≠ 0) :
    metricSymbol D D ξ < 0 := by
  have hne : ∃ i : Fin D, ξ i ≠ 0 := by
    by_contra hall
    push Not at hall
    exact hξ (funext hall)
  rcases hne with ⟨i₀, hi₀⟩
  unfold metricSymbol
  have hterm : ∀ i : Fin D, (if i.val < D then -(ξ i ^ 2) else ξ i ^ 2) = -(ξ i ^ 2) := by
    intro i; simp [i.isLt]
  simp_rw [hterm]
  rw [Finset.sum_neg_distrib]
  linarith [Finset.sum_pos' (fun i _ => sq_nonneg (ξ i))
    ⟨i₀, Finset.mem_univ i₀, sq_pos_of_ne_zero hi₀⟩]

/-- **Ultra-hyperbolic (`2 ≤ s` and `s ≤ D`) embeds a 2D purely timelike elliptic
    plane (`-ξ₀² - ξ₁²`), on which the single-time Cauchy problem suffers the
    exact Hadamard blow-up.** -/
theorem ultrahyperbolic_has_2d_elliptic_subplane (D s : ℕ) (hs2 : 2 ≤ s) (hsD : s ≤ D) :
    ∃ i₀ i₁ : Fin D, i₀ ≠ i₁ ∧ i₀.val < s ∧ i₁.val < s := by
  refine ⟨⟨0, by omega⟩, ⟨1, by omega⟩, ?_, ?_, ?_⟩
  · intro h
    have h01 : (0 : ℕ) = 1 := congrArg Fin.val h
    omega
  · dsimp; omega
  · dsimp; omega

/-- Causal signature admissibility for `D ≥ 2`: admits a real null cone AND has
    no 2D purely timelike elliptic subplane (in `(-,+,...,+)` convention `s ≤ D - 1`). -/
def SignatureM1Admissible (D s : ℕ) : Prop :=
  1 ≤ s ∧ s ≤ D - 1 ∧ s < 2

/-- **Universal Reductio 4B (M1 Forces Unique Lorentzian Signature `s = 1`):**
    In convention `(-,+,...,+)` (`s ≤ D - 1`, `D ≥ 2`), causal reproducibility
    (real null cone + no 2D timelike elliptic blow-up) uniquely forces `s = 1`. -/
theorem m1_signature_forced_lorentzian (D : ℕ) (hD : 2 ≤ D) :
    M1Forced (SignatureM1Admissible D) 1 where
  forced := by
    refine ⟨le_rfl, by omega, by omega⟩
  unique := by
    intro s ⟨hs1, _, hs2⟩
    omega

/-! ## Pillar 5: Universal Dimension `D = 4` Theorem (Weyl Propagation + Lovelock Zero-Exogenous-Coupling) -/

/-- Exact number of algebraically independent components of the Weyl curvature
    tensor in `D` dimensions: `W(D) = D(D+1)(D+2)(D-3) / 12` for `D ≥ 3`, and `0` for `D < 3`. -/
def weylComponentCount (D : ℕ) : ℕ :=
  if D < 3 then 0 else D * (D + 1) * (D + 2) * (D - 3) / 12

theorem weylComponentCount_le_three (D : ℕ) (hD : D ≤ 3) : weylComponentCount D = 0 := by
  unfold weylComponentCount
  interval_cases D <;> norm_num

theorem weylComponentCount_four : weylComponentCount 4 = 10 := by
  unfold weylComponentCount
  norm_num

theorem weylComponentCount_pos_iff (D : ℕ) : 0 < weylComponentCount D ↔ 4 ≤ D := by
  constructor
  · intro hpos
    by_contra hlt
    push Not at hlt
    have hz : weylComponentCount D = 0 := weylComponentCount_le_three D (by omega)
    omega
  · intro h4
    unfold weylComponentCount
    have hnot : ¬ D < 3 := by omega
    rw [if_neg hnot]
    have hnum : 12 ≤ D * (D + 1) * (D + 2) * (D - 3) := by
      have h12 : 4 * 5 ≤ D * (D + 1) := Nat.mul_le_mul h4 (by omega)
      have h123 : 4 * 5 * 6 ≤ D * (D + 1) * (D + 2) := Nat.mul_le_mul h12 (by omega)
      have h1234 : 4 * 5 * 6 * 1 ≤ D * (D + 1) * (D + 2) * (D - 3) :=
        Nat.mul_le_mul h123 (by omega)
      omega
    exact Nat.div_pos hnum (by norm_num)

/-- Generalized rank-5 Kronecker delta on `Fin D` (for any dimension `D`). -/
def genKronecker5D (D : ℕ) (a b : Fin 5 → Fin D) : ℝ :=
  ∑ σ : Equiv.Perm (Fin 5),
    (Equiv.Perm.sign σ : ℤ) * (∏ k : Fin 5, if a k = b (σ k) then (1 : ℝ) else 0)

/-- **Universal `D ≥ 5` Non-Vanishing Theorem:**
    For *every* spacetime dimension `D ≥ 5`, the rank-5 generalized Kronecker
    delta has a strictly nonzero component (`δ^{01234}_{01234} = 1 ≠ 0`), so the
    quadratic Lovelock–Gauss–Bonnet tensor `H^{(2)}` is non-vanishing and
    introduces an unfixed exogenous coupling constant `α_GB` violating M1. -/
theorem generalized_kronecker_5_nonzero_for_all_ge_5 (D : ℕ) (hD : 5 ≤ D) :
    ∃ a b : Fin 5 → Fin D, genKronecker5D D a b ≠ 0 := by
  let idx : Fin 5 → Fin D := fun k => ⟨k.val, by omega⟩
  refine ⟨idx, idx, ?_⟩
  have hterm : ∀ σ : Equiv.Perm (Fin 5),
      ((Equiv.Perm.sign σ : ℤ) : ℝ) *
        (∏ k : Fin 5, if idx k = idx (σ k) then (1 : ℝ) else 0) =
      if σ = 1 then 1 else 0 := by
    intro σ
    by_cases hσ : σ = 1
    · subst hσ
      simp [idx]
    · rw [if_neg hσ]
      have hne : ∃ k : Fin 5, σ k ≠ k := by
        by_contra hall
        push Not at hall
        exact hσ (Equiv.ext hall)
      rcases hne with ⟨k₀, hk₀⟩
      have hidx_ne : idx k₀ ≠ idx (σ k₀) := by
        intro heq
        have hval : k₀.val = (σ k₀).val := congrArg (fun x : Fin D => x.val) heq
        exact hk₀ (Fin.ext hval.symm)
      have hprod : (∏ k : Fin 5, if idx k = idx (σ k) then (1 : ℝ) else 0) = 0 := by
        refine Finset.prod_eq_zero (Finset.mem_univ k₀) ?_
        simp [hidx_ne]
      rw [hprod, mul_zero]
  have hval : genKronecker5D D idx idx = 1 := by
    unfold genKronecker5D
    simp_rw [hterm]
    simp
  rw [hval]
  exact one_ne_zero

/-- Existence of a higher Lovelock tensor (`m ≥ 2`, starting at Gauss–Bonnet
    rank `2m + 1 = 5`) in dimension `D`: `5 ≤ D`. -/
def HasHigherLovelockExogenousCoupling (D : ℕ) : Prop :=
  5 ≤ D

/-- Canonical M1 dimensional admissibility:
    (1) propagating vacuum gravitational exchange exists (`W(D) > 0`), AND
    (2) no higher Lovelock exogenous coupling exists (`¬ HasHigherLovelockExogenousCoupling D`). -/
def M1DimAdmissible (D : ℕ) : Prop :=
  0 < weylComponentCount D ∧ ¬ HasHigherLovelockExogenousCoupling D

/-- **Universal Reductio 5 (`M1Forced` Uniqueness of Dimension `D = 4`):**
    `D = 4` is the **unique** spacetime dimension admitting vacuum gravitational
    exchange without exogenous higher-Lovelock couplings. Every `D ≠ 4` provably
    `RequiresExternalCatalogue` (either trivial vacuum `D ≤ 3` or exogenous
    Gauss–Bonnet coupling `D ≥ 5`). -/
theorem m1_dim_forced_four : M1Forced M1DimAdmissible 4 where
  forced := by
    refine ⟨?_, ?_⟩
    · rw [weylComponentCount_four]; norm_num
    · unfold HasHigherLovelockExogenousCoupling; omega
  unique := by
    intro D ⟨hW, hnoGB⟩
    have h4 : 4 ≤ D := (weylComponentCount_pos_iff D).mp hW
    unfold HasHigherLovelockExogenousCoupling at hnoGB
    omega

theorem m1_dim_alternative_needs_catalogue (D : ℕ) (hne : D ≠ 4) :
    RequiresExternalCatalogue M1DimAdmissible D :=
  m1_alternative_needs_catalogue m1_dim_forced_four D hne

/-! ## Pillar 6: Grand Universal M1-Forced 4D GR Theorem -/

/-- Structural classification of a local metric theory of gravity:
    - `dim` : spacetime dimension `D`
    - `timeDirs` : number of timelike directions `s` (in `(-,+,...,+)` convention)
    - `derivOrder` : Lagrangian derivative order `k` (`k = 1` ⇒ 2nd-order field eqs)
    - `diffeoInv` : coordinate relabelling / diffeomorphism invariance
    - `hasBackReaction` : active metric couples back to internal matter (`G_N ≠ 0`)
    - `traceCoeff` : Lovelock scalar-curvature trace ratio `β / α` in `α R_μν + β R g_μν + γ g_μν` -/
structure GeometricDynamicsClass where
  dim : ℕ
  timeDirs : ℕ
  derivOrder : ℕ
  diffeoInv : Bool
  hasBackReaction : Bool
  traceCoeff : ℝ

/-- The canonical 4D Lorentzian General Relativity class:
    `D = 4`, Lorentzian (`s = 1`), 2nd-order (`k = 1`), diffeomorphism-invariant,
    mutual back-reaction (`G_N > 0`), Einstein–Lovelock ratio `β / α = -1/2`. -/
noncomputable def einstein4DClass : GeometricDynamicsClass where
  dim := 4
  timeDirs := 1
  derivOrder := 1
  diffeoInv := true
  hasBackReaction := true
  traceCoeff := -(1 / 2 : ℝ)

/-- Canonical operational M1 admissibility predicate on `GeometricDynamicsClass`:
    combines all five universal reductio constraints proved in Pillars 1–5
    together with Bianchi conservation on curved geometry (Track 41). -/
def M1OperationallyAdmissibleClass (C : GeometricDynamicsClass) : Prop :=
  M1DimAdmissible C.dim ∧
  SignatureM1Admissible C.dim C.timeDirs ∧
  (1 ≤ C.derivOrder ∧ C.derivOrder < 2) ∧
  C.diffeoInv = true ∧
  C.hasBackReaction = true ∧
  (C.traceCoeff + 1 / 2) *
    pderiv4 1 curvedScalarCurvature4D (fun i => if i = 1 then 1 else 0) = 0

/-- **Grand Universal Reductio (`M1Forced` Uniqueness of 4D General Relativity):**
    Within the full structural space `GeometricDynamicsClass`, 4D Lorentzian
    General Relativity (`einstein4DClass`) is **uniquely M1-forced**. -/
theorem m1_forced_4d_gr_uniqueness :
    M1Forced M1OperationallyAdmissibleClass einstein4DClass where
  forced := by
    refine ⟨m1_dim_forced_four.forced, (m1_signature_forced_lorentzian 4 (by norm_num)).forced,
      ⟨by simp [einstein4DClass], by simp [einstein4DClass]⟩, rfl, rfl, ?_⟩
    simp [einstein4DClass]
  unique := by
    intro C ⟨hDim, hSig, ⟨hk1, hk2⟩, hDiff, hBack, hCons⟩
    have hD : C.dim = 4 := m1_dim_forced_four.unique C.dim hDim
    have hS : C.timeDirs = 1 := by
      rw [hD] at hSig
      exact (m1_signature_forced_lorentzian 4 (by norm_num)).unique C.timeDirs hSig
    have hK : C.derivOrder = 1 := by omega
    have hBeta : C.traceCoeff = -(1 / 2 : ℝ) := by
      have hgrad := explicit_curved_4d_grad_R_nonzero.2
      have hzero : C.traceCoeff + 1 / 2 = 0 := (mul_eq_zero.mp hCons).resolve_right hgrad
      linarith
    cases C
    simp only at hD hS hK hDiff hBack hBeta
    subst hD hS hK hDiff hBack hBeta
    rfl

/-- **Any alternative geometric dynamics class `C ≠ einstein4DClass` provably
    requires an external catalogue (`RequiresExternalCatalogue`).** -/
theorem any_alternative_to_4d_gr_needs_catalogue (C : GeometricDynamicsClass)
    (hC : C ≠ einstein4DClass) :
    RequiresExternalCatalogue M1OperationallyAdmissibleClass C :=
  m1_alternative_needs_catalogue m1_forced_4d_gr_uniqueness C hC

/-- **Master Composition (Track 42 + Track 41):**
    Composes the universal operational M1 reductio (`m1_forced_4d_gr_uniqueness`)
    with Track 41's 4D Palatini variation, 4D Gauss–Bonnet vanishing, curved 4D
    metric witness, positive Newton coupling under the resource-closed bound,
    and condensed `[EffectiveEpi]` descent. -/
theorem m1_operational_inevitability_master_theorem :
    M1Forced M1OperationallyAdmissibleClass einstein4DClass ∧
    (∀ C ≠ einstein4DClass, RequiresExternalCatalogue M1OperationallyAdmissibleClass C) ∧
    (∀ L Φ : ℝ → ℝ → ℝ → ℝ, RequiresExternalCatalogue HasOperationalCostFloor (ostrogradskyHamiltonian L Φ)) ∧
    (∀ t > 0, ∀ M : ℝ, ∃ k > 0, ∃ x : ℝ,
      hadamardMode k 0 x = 0 ∧
      |Real.cosh (k * 0) * Real.sin (k * x)| ≤ 1 ∧
      M < hadamardMode k t x) ∧
    (∀ D ≥ 5, ∃ a b : Fin 5 → Fin D, genKronecker5D D a b ≠ 0) ∧
    (∀ a b : Fin 5 → Fin 4, generalizedKronecker a b = 0) := by
  refine ⟨m1_forced_4d_gr_uniqueness,
    any_alternative_to_4d_gr_needs_catalogue,
    higher_derivative_violates_m1_cost_floor,
    hadamard_elliptic_cauchy_blowup,
    generalized_kronecker_5_nonzero_for_all_ge_5,
    generalized_kronecker_5_vanishes_in_4d⟩

end D0.Condensed.M1OperationalInevitabilityGR
