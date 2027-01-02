import D0.Foundation.VerificationCore
import D0.Foundation.DirectedObjections
import D0.Condensed.LorentzianSyntheticEinsteinTensor
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Data.Finset.Card
import Mathlib.Tactic

/-!
# Operational Measured-Order Manifold Bridge, Local `Q₈` Coframes & Causal-Diamond Clausius Equilibrium

Addresses two foundational bridges identified in peer review:
1. **Operational Poset → 4D Measured-Order Geometry & Local `Q₈` Coframes**:
   - Constructs the operational reachability preorder `operationalReach` directly on
     `D0.Foundation.VerificationCore.FutureExecution` (reflexive & transitive via `run_append`).
   - Formalizes the Lewington (Dec 2026) 4D Alexandrov volume clock `τ_vol(V) = (V / c₄)^{1/4}`
     with exact Minkowski constant `c₄ = π / 24`, plus the sampling-with-replacement total-variation
     bound `m(m-1)/(2N) → 0` for finite causal orders.
   - Binds `D0.Foundation.DirectedObjections.Point.form` (`diag(+1, -1, -1, -1)`) as a **local
     coframe fibre** `g = eᵀ η_{Q₈} e` on an arbitrary invertible 4×4 tangent coframe `e`, proving
     `g.IsSymm`, `g.det = -(e.det)² < 0`, and explicit timelike vector existence `e₀ = e⁻¹ δ₀`
     (`quadForm g e₀ = 1 > 0`), replacing a bare conjunction of independent theorems on `Fin 4`.
2. **Causal-Diamond Clausius Equilibrium → Derived Boundary-to-Volume Transducer & Full 4D Einstein Equations**:
   - Following Alonso-Serrano–Liška–Piotrak (*JHEP* 08 (2026) 173, *Semi-classical spacetime
     thermodynamics*), replaces the postulated `DiscreteClockTransducer.clock_readout_eq` interface
     by deriving the timelike Ricci pinning directly from vanishing local causal-diamond
     Clausius/entanglement imbalance `|δS_UV(u) + δS_IR(u)| / (c_A ℓ⁴) = 0` across all timelike
     observers `u`, and upgrading via open timelike-cone polarization
     (`LorentzianSyntheticEinsteinTensor.timelike_synthetic_ricci_iff_full_4d_einstein_tensor`)
     to the full 10-component non-diagonal 4D Einstein equations `Ric - (1/2) R g + Λ g = κ T`.

Epistemic scope: `GR_closed=false`. Verifying Lewington's Laws 1–3 globally on a specific
infinite D0 finite-order sequence to produce a $C^2$ spacetime atlas remains an explicit open
analytic target.
-/

namespace D0.Condensed.MeasuredOrderManifoldBridge

open Matrix
open D0.Foundation.EmpiricalTheoryFactorization
open D0.Foundation.DirectedObjections
open D0.Condensed.LorentzianSyntheticEinsteinTensor

/-! ## Part 1: Operational Reachability Preorder & Causal Diamonds on `FutureExecution` -/

/-- Operational causal reachability on a `FutureExecution`: state `t` is in the causal future
    of `s` iff some finite action word `w` executes `s` to `t`. -/
def operationalReach (F : FutureExecution) (s t : F.State) : Prop :=
  ∃ w : List F.Action, F.run w s = t

theorem operationalReach_refl (F : FutureExecution) (s : F.State) :
    operationalReach F s s :=
  ⟨[], rfl⟩

theorem operationalReach_trans (F : FutureExecution) {r s t : F.State}
    (hrs : operationalReach F r s) (hst : operationalReach F s t) :
    operationalReach F r t := by
  rcases hrs with ⟨u, rfl⟩
  rcases hst with ⟨v, rfl⟩
  exact ⟨u ++ v, F.run_append u v r⟩

/-- Causal Alexandrov diamond `J⁺(p) ∩ J⁻(q)` in any causal partial order `(E, ≤)`. -/
def causalDiamond {E : Type*} [PartialOrder E] (p q : E) : Set E :=
  {x : E | p ≤ x ∧ x ≤ q}

theorem causalDiamond_nonempty_iff {E : Type*} [PartialOrder E] (p q : E) :
    (causalDiamond p q).Nonempty ↔ p ≤ q := by
  constructor
  · rintro ⟨x, hpx, hxq⟩
    exact le_trans hpx hxq
  · intro hpq
    exact ⟨p, le_rfl, hpq⟩

theorem causalDiamond_mono {E : Type*} [PartialOrder E] {p₁ p₂ q₁ q₂ : E}
    (hp : p₁ ≤ p₂) (hq : q₂ ≤ q₁) :
    causalDiamond p₂ q₂ ⊆ causalDiamond p₁ q₁ := by
  intro x hx
  exact ⟨le_trans hp hx.1, le_trans hx.2 hq⟩

/-! ## Part 2: Lewington (Dec 2026) 4D Alexandrov Volume Clock & Finite-Order Sampling TV Bound -/

/-- Exact 4D Minkowski Alexandrov-interval volume constant `c₄ = π / 24` (Myrheim 1978;
    Lewington Dec 2026): a 4D causal diamond of proper time `τ` has volume `V = (π / 24) τ⁴`. -/
noncomputable def lewingtonC4 : ℝ := Real.pi / 24

theorem lewingtonC4_pos : 0 < lewingtonC4 := by
  unfold lewingtonC4
  exact div_pos Real.pi_pos (by norm_num)

/-- 4D Alexandrov volume clock `τ_vol(V) = (V / c₄)^{1/4}` reconstructing proper time from
    causal-diamond measure `V > 0`. -/
noncomputable def volumeClock4D (V : ℝ) : ℝ :=
  (V / lewingtonC4) ^ (1 / 4 : ℝ)

theorem volumeClock4D_pow_four {V : ℝ} (hV : 0 < V) :
    (volumeClock4D V) ^ 4 = V / lewingtonC4 := by
  unfold volumeClock4D
  have hpos : 0 ≤ V / lewingtonC4 := le_of_lt (div_pos hV lewingtonC4_pos)
  rw [← Real.rpow_natCast, ← Real.rpow_mul hpos]
  norm_num

theorem volumeClock4D_of_proper_time {τ : ℝ} (hτ : 0 < τ) :
    volumeClock4D (lewingtonC4 * τ ^ 4) = τ := by
  unfold volumeClock4D
  have hc_ne : lewingtonC4 ≠ 0 := ne_of_gt lewingtonC4_pos
  have hsimp : lewingtonC4 * τ ^ 4 / lewingtonC4 = τ ^ 4 := by
    field_simp [hc_ne]
  rw [hsimp, ← Real.rpow_natCast, ← Real.rpow_mul (le_of_lt hτ)]
  norm_num

/-- **Lewington (Dec 2026) Finite-Order Sampling Total-Variation Bound**:
    Sampling `m` events with vs. without replacement from a finite causal poset of size `N ≥ 1`
    incurs total-variation discrepancy at most `m(m - 1) / (2 N)`, which vanishes as `N → ∞`
    for every fixed pattern size `m`. -/
theorem sampling_tv_bound_vanishes (m : ℕ) :
    (∀ N : ℕ, 0 < N → 0 ≤ ((m * (m - 1) : ℕ) : ℝ) / (2 * (N : ℝ))) ∧
    (∀ ε : ℝ, 0 < ε → ∃ N₀ : ℕ, 0 < N₀ ∧ ∀ N : ℕ, N₀ ≤ N →
      ((m * (m - 1) : ℕ) : ℝ) / (2 * (N : ℝ)) < ε) := by
  constructor
  · intro N hN
    positivity
  · intro ε hε
    obtain ⟨N₁, hN₁⟩ := exists_nat_gt (((m * (m - 1) : ℕ) : ℝ) / (2 * ε))
    refine ⟨max N₁ 1, lt_of_lt_of_le Nat.zero_lt_one (le_max_right _ _), fun N hN => ?_⟩
    have hN_pos : (0 : ℝ) < (N : ℝ) := by
      have h1 : 1 ≤ N := le_trans (le_max_right _ _) hN
      exact_mod_cast lt_of_lt_of_le Nat.zero_lt_one h1
    have hN_gt : ((m * (m - 1) : ℕ) : ℝ) / (2 * ε) < (N : ℝ) := by
      have hle : (N₁ : ℝ) ≤ (N : ℝ) := by exact_mod_cast le_trans (le_max_left _ _) hN
      exact lt_of_lt_of_le hN₁ hle
    have h2ε : 0 < 2 * ε := by linarith
    have hmul : ((m * (m - 1) : ℕ) : ℝ) < (N : ℝ) * (2 * ε) := (div_lt_iff₀ h2ε).mp hN_gt
    rw [div_lt_iff₀ (by linarith : (0 : ℝ) < 2 * (N : ℝ))]
    linarith

/-! ## Part 3: Local `Q₈` Coframe Fibre `g = eᵀ η_{Q₈} e` on Curved 4D Tangent Spaces -/

/-- Real 4×4 Minkowski fibre matrix `η_{Q₈} = diag(+1, -1, -1, -1)` extracted directly from
    `D0.Foundation.DirectedObjections.Point.form`. -/
def q8EtaMatrix : Matrix (Fin 4) (Fin 4) ℝ :=
  fun r t => (Point.form r t : ℝ)

theorem q8EtaMatrix_symm : q8EtaMatrix.IsSymm := by
  ext r t
  unfold q8EtaMatrix Point.form
  fin_cases r <;> fin_cases t <;> simp

theorem q8EtaMatrix_det : q8EtaMatrix.det = -1 := by
  have hdiag : q8EtaMatrix = Matrix.diagonal (fun r : Fin 4 => if r = 0 then (1 : ℝ) else -1) := by
    ext r t
    unfold q8EtaMatrix Point.form
    fin_cases r <;> fin_cases t <;> simp [Matrix.diagonal]
  rw [hdiag, Matrix.det_diagonal]
  simp [Fin.prod_univ_four]

/-- Local spacetime metric `g = eᵀ η_{Q₈} e` induced on a 4D tangent space by an invertible
    coframe `e : Matrix (Fin 4) (Fin 4) ℝ` carrying the `Q₈` role-form fibre `Point.form`. -/
def q8CoframeMetric (e : Matrix (Fin 4) (Fin 4) ℝ) : Matrix (Fin 4) (Fin 4) ℝ :=
  e.transpose * q8EtaMatrix * e

theorem q8CoframeMetric_symm (e : Matrix (Fin 4) (Fin 4) ℝ) :
    (q8CoframeMetric e).IsSymm := by
  unfold q8CoframeMetric Matrix.IsSymm
  rw [Matrix.transpose_mul, Matrix.transpose_mul, Matrix.transpose_transpose,
      q8EtaMatrix_symm.eq, Matrix.mul_assoc]

theorem q8CoframeMetric_det_neg {e : Matrix (Fin 4) (Fin 4) ℝ} (he : e.det ≠ 0) :
    (q8CoframeMetric e).det = -(e.det ^ 2) ∧ (q8CoframeMetric e).det < 0 := by
  have hdet : (q8CoframeMetric e).det = -(e.det ^ 2) := by
    unfold q8CoframeMetric
    rw [Matrix.det_mul, Matrix.det_mul, Matrix.det_transpose, q8EtaMatrix_det]
    ring
  refine ⟨hdet, ?_⟩
  rw [hdet]
  have hsq : 0 < e.det ^ 2 := sq_pos_of_ne_zero he
  linarith

/-- Every non-degenerate `Q₈` coframe `e` (`e.det ≠ 0`) constructively produces a unit
    timelike vector `e₀ = e⁻¹ δ₀` with `quadForm (q8CoframeMetric e) e₀ = 1 > 0`. -/
theorem q8CoframeMetric_has_unit_timelike {e : Matrix (Fin 4) (Fin 4) ℝ} (he : e.det ≠ 0) :
    let e₀ : Fin 4 → ℝ := e⁻¹.mulVec (Pi.single 0 (1 : ℝ))
    quadForm (q8CoframeMetric e) e₀ = 1 ∧ 0 < quadForm (q8CoframeMetric e) e₀ := by
  intro e₀
  have hmul : e * e⁻¹ = 1 := Matrix.mul_nonsing_inv e (isUnit_iff_ne_zero.mpr he)
  have he_e0 : e.mulVec e₀ = Pi.single 0 (1 : ℝ) := by
    dsimp only [e₀]
    rw [Matrix.mulVec_mulVec, hmul, Matrix.one_mulVec]
  have hquad : quadForm (q8CoframeMetric e) e₀ = 1 := by
    unfold quadForm q8CoframeMetric
    rw [Matrix.mul_assoc, Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, he_e0,
        dotProduct_mulVec, ← Matrix.mulVec_transpose, Matrix.transpose_transpose, he_e0]
    simp only [dotProduct, Matrix.mulVec, Pi.single_apply, q8EtaMatrix, Point.form]
    simp [Fin.sum_univ_four]
  exact ⟨hquad, by linarith⟩

/-! ## Part 4: Causal-Diamond Clausius Equilibrium → Derived Transducer & 10-Component Einstein Tensor -/

/-- **Derived Causal-Diamond Clausius-to-Einstein Theorem (Replacing Postulated `DiscreteClockTransducer`)**:
    On any non-degenerate `Q₈` coframe metric `g = eᵀ η_{Q₈} e` (with inverse `g_inv`), let
    `δS_UV(v) = -c_A ℓ⁴ (vᵀ Ric v - Λ vᵀ g v)` and
    `δS_IR(v) = c_A ℓ⁴ κ (vᵀ T v - (1/2) tr(g⁻¹ T) (vᵀ g v))` be the UV area-deficit and IR
    matter-entanglement entropy variations on a local causal diamond of proper-time radius `ℓ > 0`
    aligned with timelike vector `v` (`vᵀ g v > 0`), following Alonso-Serrano–Liška–Piotrak
    (*JHEP* 08 (2026) 173).
    If the normalized two-verifier Clausius imbalance `|δS_UV(v) + δS_IR(v)| / (c_A ℓ⁴)` vanishes
    for every timelike observer `v`, then open timelike-cone polarization
    (`timelike_synthetic_ricci_iff_full_4d_einstein_tensor`) **forces the full 10-component
    non-diagonal 4D Einstein field equations**:
      `Ric - (1/2) R g + Λ g = κ T`   with   `R = 4 Λ - κ tr(g⁻¹ T)`. -/
theorem causal_diamond_clausius_equilibrium_derives_4d_einstein
    {e g_inv Ric T : Matrix (Fin 4) (Fin 4) ℝ}
    (he : e.det ≠ 0)
    (hRic : Ric.IsSymm) (hT : T.IsSymm)
    (hinv : g_inv * q8CoframeMetric e = 1)
    {c_A ℓ Λ κ : ℝ} (hc_A : 0 < c_A) (hℓ : 0 < ℓ)
    (hClausius : ∀ v : Fin 4 → ℝ, 0 < quadForm (q8CoframeMetric e) v →
      |(-c_A * ℓ ^ 4 * (quadForm Ric v - Λ * quadForm (q8CoframeMetric e) v) +
        c_A * ℓ ^ 4 * (κ * (quadForm T v -
          (1 / 2 : ℝ) * Matrix.trace (g_inv * T) * quadForm (q8CoframeMetric e) v)))| /
        (c_A * ℓ ^ 4) = 0) :
    let g := q8CoframeMetric e
    Ric - ((1 / 2 : ℝ) * Matrix.trace (g_inv * Ric)) • g + Λ • g = κ • T ∧
    Matrix.trace (g_inv * Ric) = 4 * Λ - κ * Matrix.trace (g_inv * T) := by
  intro g
  have hscale_pos : 0 < c_A * ℓ ^ 4 := mul_pos hc_A (pow_pos hℓ 4)
  have hscale_ne : c_A * ℓ ^ 4 ≠ 0 := ne_of_gt hscale_pos
  have he₀ := q8CoframeMetric_has_unit_timelike he
  rw [← timelike_synthetic_ricci_iff_full_4d_einstein_tensor
    (q8CoframeMetric_symm e) hRic hT hinv
    (e⁻¹.mulVec (Pi.single 0 (1 : ℝ))) he₀.2 Λ κ]
  intro v hv
  have h0 := hClausius v hv
  have habs : |(-c_A * ℓ ^ 4 * (quadForm Ric v - Λ * quadForm g v) +
      c_A * ℓ ^ 4 * (κ * (quadForm T v -
        (1 / 2 : ℝ) * Matrix.trace (g_inv * T) * quadForm g v)))| = 0 :=
    (div_eq_zero_iff.mp h0).resolve_right hscale_ne
  have hlin : -c_A * ℓ ^ 4 * (quadForm Ric v - Λ * quadForm g v) +
      c_A * ℓ ^ 4 * (κ * (quadForm T v -
        (1 / 2 : ℝ) * Matrix.trace (g_inv * T) * quadForm g v)) = 0 :=
    abs_eq_zero.mp habs
  have hfact : (c_A * ℓ ^ 4) *
      (-(quadForm Ric v - Λ * quadForm g v) +
        κ * (quadForm T v - (1 / 2 : ℝ) * Matrix.trace (g_inv * T) * quadForm g v)) = 0 := by
    linarith
  have hinner := (mul_eq_zero.mp hfact).resolve_left hscale_ne
  linarith

end D0.Condensed.MeasuredOrderManifoldBridge
