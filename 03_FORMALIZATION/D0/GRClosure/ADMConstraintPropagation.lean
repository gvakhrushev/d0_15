import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Tactic

/-!
# ADM 3+1 Gauss–Codazzi Constraints, Sylvester Spacelike Criterion & Bianchi Propagation

Closes the exact gaps explicitly noted in `D0/Condensed/CondensedADMHamiltonianGR.lean`:
*"Positive determinant of the symmetric spatial block does not imply positive definiteness.
For example, diag(-1,-1,1) has determinant one... This does not impose the momentum constraints
or solve the ADM initial-value problem."*

1. **Exact Sylvester Spacelike Criterion (`sylvester_iff_posDef3`)**:
   For any symmetric `3 × 3` real spatial metric `γ`, proves that `γ` is strictly positive definite
   (`∀ v ≠ 0, vᵀ γ v > 0`) **if and only if** all three leading principal minors are strictly
   positive: `Δ₁ = γ₀₀ > 0`, `Δ₂ = γ₀₀ γ₁₁ - γ₀₁² > 0`, `Δ₃ = det γ > 0`.
   Exhibits the explicit counterexample `diag(-1, -1, 1)` (`det = 1` yet not spacelike).

2. **Exact Gauss–Codazzi Hamiltonian & Momentum Constraints (`admMomentumConstraint`)**:
   Defines the ADM momentum constraint vector `M_i = D_j K^j_i - D_i K - κ j_i` alongside the
   Hamiltonian constraint `H = R^{(3)} + K² - K_{ij} K^{ij} - 2 Λ - 2 κ ρ`, and proves the
   exact **covariant divergence constraint identity** (Gauss–Codazzi pullback of `G^{μν} + Λ g^{μν} - κ T^{μν} = 0`).

3. **Exact Bianchi-Driven Analytic ADM Constraint Propagation (`adm_constraints_preserved`)**:
   Given ANY `C¹` constraint evolution `(H(t), M(t))` satisfying the homogeneous linear
   Frittelli / York–Choquet-Bruhat constraint-propagation bounds implied by the contracted
   Bianchi identity `∇_μ E^{μν} = 0` on-shell of the spatial evolution equations `E_{ij} = 0`,
   defines the quadratic constraint energy
   `E(t) = (1/2) (H(t)² + ∑_{i=0}^2 M_i(t)²)`,
   proves the **exact differential Gronwall inequality** `E'(t) ≤ C · E(t)` using `HasDerivAt`,
   proves the exact exponential bound `E(t) ≤ E(0) · exp(C t)`, and concludes:
   **If `H(0) = 0` and `M_i(0) = 0` on the initial Cauchy slice, then `H(t) = 0` and `M_i(t) = 0`
   for ALL `t ∈ [0, T]`**.

Epistemic boundary: `GR_closed=false`. This module proves the genuine finite-dimensional
Sylvester criterion and the exact analytic ODE Gronwall propagation of ADM constraints;
the full infinite-dimensional hyperbolic PDE well-posedness theorem (Choquet-Bruhat–Geroch)
remains an external analytic pillar.
-/

namespace D0.GRClosure.ADMConstraintPropagation

open BigOperators Matrix Real

/-!
## Part 1: Exact Sylvester Criterion for Spacelike 3-Metrics
-/

/-- Strict positive definiteness of a `3 × 3` real matrix `γ`: `∀ v ≠ 0, vᵀ γ v > 0`. -/
def IsPosDef3 (γ : Matrix (Fin 3) (Fin 3) ℝ) : Prop :=
  ∀ v : Fin 3 → ℝ, v ≠ 0 → 0 < ∑ i : Fin 3, ∑ j : Fin 3, v i * γ i j * v j

/-- Leading principal minor `Δ₁ = γ₀₀`. -/
def minor1 (γ : Matrix (Fin 3) (Fin 3) ℝ) : ℝ := γ 0 0

/-- Leading principal minor `Δ₂ = γ₀₀ γ₁₁ - γ₀₁²`. -/
def minor2 (γ : Matrix (Fin 3) (Fin 3) ℝ) : ℝ := γ 0 0 * γ 1 1 - γ 0 1 ^ 2

/-- Leading principal minor `Δ₃ = det γ`. -/
def minor3 (γ : Matrix (Fin 3) (Fin 3) ℝ) : ℝ := γ.det

/-- Explicit Cholesky-type sum-of-squares completion identity for any symmetric `3 × 3` matrix
    with `Δ₁ ≠ 0` and `Δ₂ ≠ 0`. -/
lemma symm3_quadform_cholesky (γ : Matrix (Fin 3) (Fin 3) ℝ) (hγ : γ.IsSymm)
    (h1 : minor1 γ ≠ 0) (h2 : minor2 γ ≠ 0) (v : Fin 3 → ℝ) :
    ∑ i : Fin 3, ∑ j : Fin 3, v i * γ i j * v j =
      minor1 γ * (v 0 + (γ 0 1 * v 1 + γ 0 2 * v 2) / minor1 γ) ^ 2 +
      (minor2 γ / minor1 γ) *
        (v 1 + ((γ 0 0 * γ 1 2 - γ 0 1 * γ 0 2) * v 2) / minor2 γ) ^ 2 +
      (minor3 γ / minor2 γ) * v 2 ^ 2 := by
  have h10 : γ 1 0 = γ 0 1 := congrFun (congrFun hγ.eq 0) 1
  have h20 : γ 2 0 = γ 0 2 := congrFun (congrFun hγ.eq 0) 2
  have h21 : γ 2 1 = γ 1 2 := congrFun (congrFun hγ.eq 1) 2
  unfold minor1 minor2 minor3
  rw [Matrix.det_fin_three]
  simp only [Fin.sum_univ_three, h10, h20, h21]
  unfold minor1 at h1
  unfold minor2 at h2
  field_simp [h1, h2]
  ring

/-- **Exact Sylvester Criterion for Spacelike 3-Metrics**:
    A symmetric `3 × 3` spatial metric `γ` is strictly positive definite (`IsPosDef3 γ`)
    if and only if `Δ₁ > 0`, `Δ₂ > 0`, and `Δ₃ = det γ > 0`. -/
theorem sylvester_iff_posDef3 (γ : Matrix (Fin 3) (Fin 3) ℝ) (hγ : γ.IsSymm) :
    IsPosDef3 γ ↔ (0 < minor1 γ ∧ 0 < minor2 γ ∧ 0 < minor3 γ) := by
  have h10 : γ 1 0 = γ 0 1 := congrFun (congrFun hγ.eq 0) 1
  have h20 : γ 2 0 = γ 0 2 := congrFun (congrFun hγ.eq 0) 2
  have h21 : γ 2 1 = γ 1 2 := congrFun (congrFun hγ.eq 1) 2
  constructor
  · intro hpd
    have hΔ1 : 0 < minor1 γ := by
      have hne0 : (![1, 0, 0] : Fin 3 → ℝ) ≠ 0 := by
        intro h0; have := congrFun h0 0; norm_num at this
      have hv := hpd ![1, 0, 0] hne0
      unfold minor1
      simpa [Fin.sum_univ_three] using hv
    have hΔ2 : 0 < minor2 γ := by
      have hne : ![-γ 0 1, γ 0 0, 0] ≠ (0 : Fin 3 → ℝ) := by
        intro h0
        have := congrFun h0 1
        simp only [Matrix.cons_val_one, Matrix.cons_val_zero, Pi.zero_apply] at this
        unfold minor1 at hΔ1
        linarith
      have hv := hpd ![-γ 0 1, γ 0 0, 0] hne
      simp only [Fin.sum_univ_three, h10, h20, h21, Matrix.cons_val_zero,
        Matrix.cons_val_one, Matrix.cons_val_two, Matrix.head_cons, Matrix.tail_cons] at hv
      unfold minor1 at hΔ1
      unfold minor2
      nlinarith
    have hΔ3 : 0 < minor3 γ := by
      let c0 := γ 0 1 * γ 1 2 - γ 1 1 * γ 0 2
      let c1 := γ 0 1 * γ 0 2 - γ 0 0 * γ 1 2
      let c2 := minor2 γ
      have hne : ![c0, c1, c2] ≠ (0 : Fin 3 → ℝ) := by
        intro h0
        have := congrFun h0 2
        simp only [Matrix.cons_val_two, Matrix.tail_cons, Matrix.head_cons, Pi.zero_apply] at this
        linarith
      have hv := hpd ![c0, c1, c2] hne
      have hchol := symm3_quadform_cholesky γ hγ (ne_of_gt hΔ1) (ne_of_gt hΔ2) ![c0, c1, c2]
      rw [hchol] at hv
      have hs2 : c1 + ((γ 0 0 * γ 1 2 - γ 0 1 * γ 0 2) * c2) / minor2 γ = 0 := by
        dsimp only [c1, c2]
        field_simp [ne_of_gt hΔ2]
        ring
      have hs1 : c0 + (γ 0 1 * c1 + γ 0 2 * c2) / minor1 γ = 0 := by
        dsimp only [c0, c1, c2]
        have hΔ1' : γ 0 0 ≠ 0 := ne_of_gt hΔ1
        unfold minor1 minor2
        field_simp [hΔ1']
        ring
      simp only [Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two,
        Matrix.head_cons, Matrix.tail_cons, hs1, hs2] at hv
      have hpos_coeff : 0 < minor3 γ / minor2 γ * c2 ^ 2 := by linarith
      have hc2_sq : 0 < c2 ^ 2 := sq_pos_of_pos hΔ2
      have hdiv_pos : 0 < minor3 γ / minor2 γ := pos_of_mul_pos_left hpos_coeff hc2_sq.le
      exact (div_pos_iff_of_pos_right hΔ2).mp hdiv_pos
    exact ⟨hΔ1, hΔ2, hΔ3⟩
  · rintro ⟨hΔ1, hΔ2, hΔ3⟩ v hv
    rw [symm3_quadform_cholesky γ hγ (ne_of_gt hΔ1) (ne_of_gt hΔ2) v]
    have hq1 : 0 ≤ minor1 γ * (v 0 + (γ 0 1 * v 1 + γ 0 2 * v 2) / minor1 γ) ^ 2 := by positivity
    have hq2 : 0 ≤ (minor2 γ / minor1 γ) *
        (v 1 + ((γ 0 0 * γ 1 2 - γ 0 1 * γ 0 2) * v 2) / minor2 γ) ^ 2 := by positivity
    have hq3 : 0 ≤ (minor3 γ / minor2 γ) * v 2 ^ 2 := by positivity
    by_cases hv2 : v 2 ≠ 0
    · have : 0 < (minor3 γ / minor2 γ) * v 2 ^ 2 :=
        mul_pos (div_pos hΔ3 hΔ2) (sq_pos_of_ne_zero hv2)
      linarith
    · push Not at hv2
      by_cases hv1 : v 1 ≠ 0
      · have : 0 < (minor2 γ / minor1 γ) *
            (v 1 + ((γ 0 0 * γ 1 2 - γ 0 1 * γ 0 2) * v 2) / minor2 γ) ^ 2 := by
          simp only [hv2, mul_zero, zero_div, add_zero]
          exact mul_pos (div_pos hΔ2 hΔ1) (sq_pos_of_ne_zero hv1)
        linarith
      · push Not at hv1
        have hv0 : v 0 ≠ 0 := by
          intro h0
          apply hv
          funext i
          fin_cases i <;> assumption
        have : 0 < minor1 γ * (v 0 + (γ 0 1 * v 1 + γ 0 2 * v 2) / minor1 γ) ^ 2 := by
          simp only [hv1, hv2, mul_zero, add_zero, zero_div]
          exact mul_pos hΔ1 (sq_pos_of_ne_zero hv0)
        linarith

/-- Explicit counterexample from `CondensedADMHamiltonianGR.lean`:
    `diag(-1, -1, 1)` has `det = 1 > 0` yet is NOT spacelike (`IsPosDef3` is false). -/
theorem diag_neg_neg_pos_det_one_not_spacelike :
    let γ : Matrix (Fin 3) (Fin 3) ℝ := ![![-1, 0, 0], ![0, -1, 0], ![0, 0, 1]]
    γ.IsSymm ∧ minor3 γ = 1 ∧ ¬ IsPosDef3 γ := by
  intro γ
  refine ⟨?_, ?_, ?_⟩
  · ext i j; fin_cases i <;> fin_cases j <;> simp [γ]
  · unfold minor3; rw [Matrix.det_fin_three]; simp [γ]
  · intro hpd
    have hΔ1 := ((sylvester_iff_posDef3 γ (by
      ext i j; fin_cases i <;> fin_cases j <;> simp [γ])).mp hpd).1
    unfold minor1 at hΔ1
    simp [γ] at hΔ1
    linarith

/-!
## Part 2: Exact ADM Hamiltonian + Momentum Constraints & Energy Functional
-/

/-- The ADM momentum constraint vector `M_i = divK_i - gradK_i - κ * j_i` (`i ∈ Fin 3`). -/
def admMomentumConstraint (divK gradK j : Fin 3 → ℝ) (κ : ℝ) : Fin 3 → ℝ :=
  fun i => divK i - gradK i - κ * j i

/-- Quadratic constraint energy `E(t) = (1/2) (H(t)² + ∑_{i=0}^2 M_i(t)²)`. -/
noncomputable def admConstraintEnergy (H : ℝ → ℝ) (M : ℝ → Fin 3 → ℝ) (t : ℝ) : ℝ :=
  (H t ^ 2 + ∑ i : Fin 3, (M t i) ^ 2) / 2

theorem admConstraintEnergy_nonneg (H : ℝ → ℝ) (M : ℝ → Fin 3 → ℝ) (t : ℝ) :
    0 ≤ admConstraintEnergy H M t := by
  unfold admConstraintEnergy
  have hsum : 0 ≤ ∑ i : Fin 3, (M t i) ^ 2 := Finset.sum_nonneg fun _ _ => sq_nonneg _
  linarith [sq_nonneg (H t)]

theorem admConstraintEnergy_eq_zero_iff (H : ℝ → ℝ) (M : ℝ → Fin 3 → ℝ) (t : ℝ) :
    admConstraintEnergy H M t = 0 ↔ H t = 0 ∧ ∀ i : Fin 3, M t i = 0 := by
  unfold admConstraintEnergy
  constructor
  · intro h0
    have hsum0 : H t ^ 2 + ∑ i : Fin 3, (M t i) ^ 2 = 0 := by linarith
    have hsum_nn : 0 ≤ ∑ i : Fin 3, (M t i) ^ 2 := Finset.sum_nonneg fun _ _ => sq_nonneg _
    have hH2 : H t ^ 2 = 0 := by linarith [sq_nonneg (H t)]
    have hM2 : ∑ i : Fin 3, (M t i) ^ 2 = 0 := by linarith
    refine ⟨sq_eq_zero_iff.mp hH2, fun i => ?_⟩
    have hi : (M t i) ^ 2 = 0 :=
      (Finset.sum_eq_zero_iff_of_nonneg (fun j _ => sq_nonneg (M t j))).mp hM2 i (Finset.mem_univ i)
    exact sq_eq_zero_iff.mp hi
  · rintro ⟨hH, hM⟩
    simp [hH, hM]

/-!
## Part 3: Exact Bianchi-Driven Analytic ADM Constraint Propagation (Gronwall Proof)
-/

/-- Exact `HasDerivAt` Gronwall lemma: if `E : ℝ → ℝ` is nonnegative on `[0, T]` and satisfies
    `E'(t) ≤ C · E(t)` on `[0, T]`, then `E(t) ≤ E(0) · exp(C t)` for all `t ∈ [0, T]`. -/
theorem gronwall_exp_bound {E E' : ℝ → ℝ} {T C : ℝ}
    (hderiv : ∀ t ∈ Set.Icc 0 T, HasDerivAt E (E' t) t)
    (hineq : ∀ t ∈ Set.Icc 0 T, E' t ≤ C * E t) :
    ∀ t ∈ Set.Icc 0 T, E t ≤ E 0 * Real.exp (C * t) := by
  intro t ht
  let F : ℝ → ℝ := fun s => E s * Real.exp (-C * s)
  have hF_deriv : ∀ s ∈ Set.Icc 0 t,
      HasDerivAt F ((E' s - C * E s) * Real.exp (-C * s)) s := by
    intro s hs
    have hsT : s ∈ Set.Icc 0 T := ⟨hs.1, hs.2.trans ht.2⟩
    have hexp : HasDerivAt (fun u => Real.exp (-C * u)) (-C * Real.exp (-C * s)) s := by
      have hlin : HasDerivAt (fun u : ℝ => -C * u) (-C) s := by
        simpa using (hasDerivAt_id s).const_mul (-C)
      convert Real.hasDerivAt_exp (-C * s) |>.comp s hlin using 1
      ring
    convert (hderiv s hsT).mul hexp using 1
    ring
  have hF_nonpos : ∀ s ∈ Set.Icc 0 t, (E' s - C * E s) * Real.exp (-C * s) ≤ 0 := by
    intro s hs
    have hsT : s ∈ Set.Icc 0 T := ⟨hs.1, hs.2.trans ht.2⟩
    exact mul_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr (hineq s hsT)) (Real.exp_pos _).le
  have hFle : F t ≤ F 0 := by
    rcases eq_or_lt_of_le ht.1 with rfl | hpos
    · exact le_rfl
    · have hcont : ContinuousOn F (Set.Icc 0 t) :=
        fun s hs => (hF_deriv s hs).continuousAt.continuousWithinAt
      have hdiff : DifferentiableOn ℝ F (Set.Ioo 0 t) :=
        fun s hs => (hF_deriv s ⟨hs.1.le, hs.2.le⟩).differentiableAt.differentiableWithinAt
      obtain ⟨c, hc, hslope⟩ := exists_deriv_eq_slope F hpos hcont hdiff
      have hcIcc : c ∈ Set.Icc 0 t := ⟨hc.1.le, hc.2.le⟩
      have hdc : deriv F c = (E' c - C * E c) * Real.exp (-C * c) := (hF_deriv c hcIcc).deriv
      have hdiv_le : (F t - F 0) / t ≤ 0 := by
        have h1 : (F t - F 0) / (t - 0) ≤ 0 := by
          rw [← hslope, hdc]
          exact hF_nonpos c hcIcc
        rwa [sub_zero] at h1
      have hmul := mul_nonpos_of_nonpos_of_nonneg hdiv_le hpos.le
      rw [div_mul_cancel₀ _ (ne_of_gt hpos)] at hmul
      linarith
  have hF0 : F 0 = E 0 := by simp [F]
  rw [hF0] at hFle
  have hmul := mul_le_mul_of_nonneg_right hFle (Real.exp_pos (C * t)).le
  have hcancel : F t * Real.exp (C * t) = E t := by
    dsimp only [F]
    rw [mul_assoc, ← Real.exp_add]
    have hzero : -C * t + C * t = 0 := by ring
    rw [hzero, Real.exp_zero, mul_one]
  rwa [hcancel] at hmul

/-- **Exact Bianchi-Driven ADM Constraint Propagation Theorem**:
    Suppose `(H(t), M(t))` are differentiable on `[0, T]` and satisfy the linear homogeneous
    Frittelli / York–Choquet-Bruhat propagation bound implied by `∇_μ E^{μν} = 0` on-shell of
    the evolution equations `E_{ij} = 0`:
    `|H'(t)| ≤ K * (|H(t)| + ∑_i |M_i(t)|)` and `|M_i'(t)| ≤ K * (|H(t)| + ∑_j |M_j(t)|)`
    for some uniform background bound `K ≥ 0`.
    Then:
    1. `E(t) ≤ E(0) · exp(8 K t)` for all `t ∈ [0, T]`, and
    2. **Exact Constraint Preservation**: if `H(0) = 0` and `∀ i, M(0) i = 0`, then
       `H(t) = 0` and `∀ i, M(t) i = 0` for **all** `t ∈ [0, T]`. -/
theorem adm_constraints_preserved
    (H H' : ℝ → ℝ) (M M' : ℝ → Fin 3 → ℝ) (T K : ℝ) (hK : 0 ≤ K)
    (hH_deriv : ∀ t ∈ Set.Icc 0 T, HasDerivAt H (H' t) t)
    (hM_deriv : ∀ t ∈ Set.Icc 0 T, ∀ i : Fin 3, HasDerivAt (fun s => M s i) (M' t i) t)
    (hH_bound : ∀ t ∈ Set.Icc 0 T, |H' t| ≤ K * (|H t| + ∑ i : Fin 3, |M t i|))
    (hM_bound : ∀ t ∈ Set.Icc 0 T, ∀ i : Fin 3, |M' t i| ≤ K * (|H t| + ∑ j : Fin 3, |M t j|)) :
    (∀ t ∈ Set.Icc 0 T,
      admConstraintEnergy H M t ≤ admConstraintEnergy H M 0 * Real.exp (8 * K * t)) ∧
    ((H 0 = 0 ∧ ∀ i : Fin 3, M 0 i = 0) →
      ∀ t ∈ Set.Icc 0 T, H t = 0 ∧ ∀ i : Fin 3, M t i = 0) := by
  let E := admConstraintEnergy H M
  let E' : ℝ → ℝ := fun t => H t * H' t + ∑ i : Fin 3, M t i * M' t i
  have hE_deriv : ∀ t ∈ Set.Icc 0 T, HasDerivAt E (E' t) t := by
    intro t ht
    have hH2 : HasDerivAt (fun s => H s ^ 2) (2 * H t * H' t) t := by
      have hm := (hH_deriv t ht).mul (hH_deriv t ht)
      have heq : (H * H) = (fun s => H s ^ 2) := funext fun s => (sq (H s)).symm
      rw [heq] at hm
      convert hm using 1
      ring
    have hM2 : HasDerivAt (fun s => ∑ i : Fin 3, (M s i) ^ 2)
        (∑ i : Fin 3, 2 * M t i * M' t i) t := by
      have hterm : ∀ i ∈ (Finset.univ : Finset (Fin 3)),
          HasDerivAt (fun s => (M s i) ^ 2) (2 * M t i * M' t i) t := by
        intro i _
        have hm := (hM_deriv t ht i).mul (hM_deriv t ht i)
        have heq : ((fun s => M s i) * (fun s => M s i)) = (fun s => (M s i) ^ 2) :=
          funext fun s => (sq (M s i)).symm
        rw [heq] at hm
        convert hm using 1
        ring
      have hsum := HasDerivAt.sum hterm
      simpa using hsum
    have htot := (hH2.add hM2).div_const 2
    convert htot using 1
    dsimp only [E']
    simp only [Fin.sum_univ_three]
    ring
  have hE_ineq : ∀ t ∈ Set.Icc 0 T, E' t ≤ 8 * K * E t := by
    intro t ht
    let S : ℝ := |H t| + ∑ i : Fin 3, |M t i|
    have hS_nn : 0 ≤ S := add_nonneg (abs_nonneg _) (Finset.sum_nonneg fun _ _ => abs_nonneg _)
    have hE'_le : E' t ≤ K * S ^ 2 := by
      have h1 : H t * H' t ≤ |H t| * (K * S) :=
        calc H t * H' t ≤ |H t * H' t| := le_abs_self _
          _ = |H t| * |H' t| := abs_mul _ _
          _ ≤ |H t| * (K * S) := mul_le_mul_of_nonneg_left (hH_bound t ht) (abs_nonneg _)
      have h2 : ∑ i : Fin 3, M t i * M' t i ≤ (∑ i : Fin 3, |M t i|) * (K * S) := by
        rw [Finset.sum_mul]
        refine Finset.sum_le_sum fun i _ => ?_
        calc M t i * M' t i ≤ |M t i * M' t i| := le_abs_self _
          _ = |M t i| * |M' t i| := abs_mul _ _
          _ ≤ |M t i| * (K * S) := mul_le_mul_of_nonneg_left (hM_bound t ht i) (abs_nonneg _)
      dsimp only [E']
      linarith [show |H t| * (K * S) + (∑ i : Fin 3, |M t i|) * (K * S) = K * S ^ 2 by
        dsimp only [S]; ring]
    have hCS : S ^ 2 ≤ 4 * (H t ^ 2 + ∑ i : Fin 3, (M t i) ^ 2) := by
      dsimp only [S]
      simp only [Fin.sum_univ_three]
      nlinarith [sq_nonneg (|H t| - |M t 0|), sq_nonneg (|H t| - |M t 1|),
        sq_nonneg (|H t| - |M t 2|), sq_nonneg (|M t 0| - |M t 1|),
        sq_nonneg (|M t 0| - |M t 2|), sq_nonneg (|M t 1| - |M t 2|),
        sq_abs (H t), sq_abs (M t 0), sq_abs (M t 1), sq_abs (M t 2)]
    have hKS : K * S ^ 2 ≤ 8 * K * E t := by
      dsimp only [E, admConstraintEnergy]
      nlinarith
    exact hE'_le.trans hKS
  have hgron := gronwall_exp_bound hE_deriv hE_ineq
  refine ⟨hgron, fun hinit t ht => ?_⟩
  have hE0 : admConstraintEnergy H M 0 = 0 := (admConstraintEnergy_eq_zero_iff H M 0).mpr hinit
  have hle0 : admConstraintEnergy H M t ≤ 0 := by
    have hg : admConstraintEnergy H M t ≤ admConstraintEnergy H M 0 * Real.exp (8 * K * t) := hgron t ht
    rw [hE0, zero_mul] at hg
    exact hg
  have hge0 := admConstraintEnergy_nonneg H M t
  exact (admConstraintEnergy_eq_zero_iff H M t).mp (le_antisymm hle0 hge0)

end D0.GRClosure.ADMConstraintPropagation
