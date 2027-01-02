import Mathlib.Analysis.Normed.Algebra.Exponential
import Mathlib.Analysis.Normed.Operator.Basic
import Mathlib.MeasureTheory.Integral.IntervalIntegral.Basic
import Mathlib.Tactic
import D0.GRClosure.ProbeLawRoughStability
import D0.GRClosure.ProbeLawLatticeEq15
import D0.GRClosure.ProbeLawExpPlaquetteBound
import D0.GRClosure.ProbeLawNoncommutingExp
import D0.GRClosure.ProbeLawSmoothContinuumLimit
import D0.GRClosure.ProbeLawRiemannAndEndToEnd

/-!
# Concrete 4D Noncommuting Exponential Lattice Action Continuum Limits
# (Palatini-Cartan & Yang-Mills) and Zero-Abstract-Hypothesis `probe_law`

Closes the final analytic bridge between `ProbeLawRiemannAndEndToEnd` and actual
4D non-Abelian lattice gauge-gravity actions on the periodic 4-torus `T4 L`:

1. **Sharp Noncommuting Banach-Algebra Exponential Lipschitz Bound**:
   - `pow_sub_pow_eq_sum`: exact noncommuting telescoping identity
     `X^n - Y^n = ∑_{k < n} X^k * (X - Y) * Y^(n - 1 - k)`.
   - `norm_exp_sub_exp_le`: for ANY noncommuting `X, Y` in ANY complete normed
     `ℝ`-algebra `𝒜`, `‖exp X - exp Y‖ ≤ Real.exp (max ‖X‖ ‖Y‖) * ‖X - Y‖`.
2. **Shifted-Field Noncommuting Exponential Plaquette Curvature Limit (Eq. 17)**:
   - Upgrades `noncommuting_odd_plaquette_eq17` from pre-expanded affine exponents
     `h • A_s + h² • B_s` to **actual shifted `C²` continuum fields** `h • A_s(x + h e_r)`
     with Taylor remainder `‖A_s_shift - (A_s + h • B_s)‖ ≤ M₂ h²`, proving a
     **uniform** `O(h)` bound independent of the site `x`, direction pair `(r, s)`,
     and mesh size `h ∈ (0, 1]`.
3. **Concrete 4D Periodic Torus Palatini-Cartan & Yang-Mills Continuum Limits**:
   - `palatini_cartan_4d_continuum_limit`: proves
     `|h⁴ ∑_{x ∈ T4 L} ∑_{r,s} τ(E_{rs}(x) * C_{rs,h}(x)) - ∫_{[0,1]⁴} ∑_{r,s} τ(E_{rs} * F_{rs})| ≤ C_PC / L`
     with **zero** abstract `hpt` or `hLip` hypotheses and **zero** commutativity assumptions.
   - `yang_mills_4d_continuum_limit`: proves the analogous uniform `O(1/L)` continuum
     limit for `∑_{r,s} τ(C_{rs,h}(x)²)` against `∑_{r,s} τ(F_{rs}(x)²)`.
4. **End-to-End Concrete Palatini-Cartan `probe_law` Theorem**:
   - `probe_law_concrete_palatini_end_to_end`: chains the concrete exponential
     Palatini-Cartan lattice action directly into `probe_law_end_to_end_optimal_rate`
     to obtain the `O(h^{2/3})` convergence rate with zero abstract smooth-limit hypotheses.

Status: Local Lean 4.30 build-verified (`GR_closed=false`, `0/16` external acceptances).
-/

namespace D0.GRClosure.ProbeLawConcreteActionLimit

open MeasureTheory intervalIntegral Finset
open D0.GRClosure.ProbeLawRoughStability
open D0.GRClosure.ProbeLawLatticeEq15
open D0.GRClosure.ProbeLawSmoothContinuumLimit
open D0.GRClosure.ProbeLawRiemannAndEndToEnd

/-! ## Part 1: Sharp Noncommuting Banach-Algebra Exponential Lipschitz Bound -/

section NoncommutingExpLipschitz

variable {𝒜 : Type*} [NormedRing 𝒜] [NormOneClass 𝒜] [NormedAlgebra ℝ 𝒜] [CompleteSpace 𝒜]

omit [NormOneClass 𝒜] [NormedAlgebra ℝ 𝒜] [CompleteSpace 𝒜] in
/-- Exact noncommuting telescoping identity for powers:
    `X ^ n - Y ^ n = ∑ k ∈ Finset.range n, X ^ k * (X - Y) * Y ^ (n - 1 - k)`. -/
theorem pow_sub_pow_eq_sum (X Y : 𝒜) (n : ℕ) :
    X ^ n - Y ^ n = ∑ k ∈ Finset.range n, X ^ k * (X - Y) * Y ^ (n - 1 - k) := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ]
    have hshift :
        ∑ k ∈ Finset.range n, X ^ k * (X - Y) * Y ^ (n - k) =
          (∑ k ∈ Finset.range n, X ^ k * (X - Y) * Y ^ (n - 1 - k)) * Y := by
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun k hk => ?_
      have hkn : k < n := Finset.mem_range.mp hk
      have hsub : n - k = (n - 1 - k) + 1 := by omega
      rw [hsub, pow_succ]; simp only [mul_assoc]
    simp only [Nat.add_sub_cancel] at hshift ⊢
    rw [hshift, ← ih, Nat.sub_self, pow_zero, mul_one]
    rw [pow_succ, pow_succ, sub_mul, mul_sub]
    abel

omit [NormedAlgebra ℝ 𝒜] [CompleteSpace 𝒜] in
private theorem norm_pow_le_all' (X : 𝒜) (n : ℕ) : ‖X ^ n‖ ≤ ‖X‖ ^ n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [pow_succ', pow_succ']
    exact le_trans (norm_mul_le _ _) (mul_le_mul_of_nonneg_left ih (norm_nonneg _))

omit [NormedAlgebra ℝ 𝒜] [CompleteSpace 𝒜] in
/-- Sharp noncommuting power-difference norm bound:
    `‖X ^ (m + 1) - Y ^ (m + 1)‖ ≤ (m + 1) * (max ‖X‖ ‖Y‖) ^ m * ‖X - Y‖`. -/
theorem norm_pow_succ_sub_pow_succ_le (X Y : 𝒜) (m : ℕ) :
    ‖X ^ (m + 1) - Y ^ (m + 1)‖ ≤ ((m + 1 : ℕ) : ℝ) * (max ‖X‖ ‖Y‖) ^ m * ‖X - Y‖ := by
  set R : ℝ := max ‖X‖ ‖Y‖
  have hR : 0 ≤ R := le_trans (norm_nonneg X) (le_max_left _ _)
  have hXR : ‖X‖ ≤ R := le_max_left _ _
  have hYR : ‖Y‖ ≤ R := le_max_right _ _
  rw [pow_sub_pow_eq_sum]
  calc ‖∑ k ∈ Finset.range (m + 1), X ^ k * (X - Y) * Y ^ (m + 1 - 1 - k)‖
      ≤ ∑ k ∈ Finset.range (m + 1), ‖X ^ k * (X - Y) * Y ^ (m + 1 - 1 - k)‖ :=
        norm_sum_le _ _
    _ ≤ ∑ _k ∈ Finset.range (m + 1), (R ^ m * ‖X - Y‖) := by
        refine Finset.sum_le_sum fun k hk => ?_
        have hkm : k ≤ m := Nat.lt_succ_iff.mp (Finset.mem_range.mp hk)
        have hpow_k : ‖X ^ k‖ ≤ R ^ k :=
          le_trans (norm_pow_le_all' X k) (pow_le_pow_left₀ (norm_nonneg _) hXR k)
        have hpow_mk : ‖Y ^ (m - k)‖ ≤ R ^ (m - k) :=
          le_trans (norm_pow_le_all' Y (m - k)) (pow_le_pow_left₀ (norm_nonneg _) hYR (m - k))
        simp only [Nat.add_sub_cancel]
        calc ‖X ^ k * (X - Y) * Y ^ (m - k)‖
            ≤ ‖X ^ k * (X - Y)‖ * ‖Y ^ (m - k)‖ := norm_mul_le _ _
          _ ≤ (‖X ^ k‖ * ‖X - Y‖) * ‖Y ^ (m - k)‖ :=
              mul_le_mul_of_nonneg_right (norm_mul_le _ _) (norm_nonneg _)
          _ ≤ (R ^ k * ‖X - Y‖) * R ^ (m - k) := by gcongr
          _ = (R ^ k * R ^ (m - k)) * ‖X - Y‖ := by ring
          _ = R ^ (k + (m - k)) * ‖X - Y‖ := by rw [← pow_add]
          _ = R ^ m * ‖X - Y‖ := by rw [Nat.add_sub_of_le hkm]
    _ = ((m + 1 : ℕ) : ℝ) * (R ^ m * ‖X - Y‖) := by simp
    _ = ((m + 1 : ℕ) : ℝ) * R ^ m * ‖X - Y‖ := by ring

/-- **Sharp Noncommuting Banach-Algebra Exponential Lipschitz Bound**:
    For ANY noncommuting `X, Y : 𝒜` in any complete normed `ℝ`-algebra,
    `‖NormedSpace.exp X - NormedSpace.exp Y‖ ≤ Real.exp (max ‖X‖ ‖Y‖) * ‖X - Y‖`. -/
theorem norm_exp_sub_exp_le (X Y : 𝒜) :
    ‖NormedSpace.exp X - NormedSpace.exp Y‖ ≤ Real.exp (max ‖X‖ ‖Y‖) * ‖X - Y‖ := by
  set R : ℝ := max ‖X‖ ‖Y‖
  have hsumX : Summable (fun n : ℕ => ((n.factorial : ℝ)⁻¹) • X ^ n) := by
    refine (Real.summable_pow_div_factorial ‖X‖).of_norm_bounded (fun n => ?_)
    rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity), inv_mul_eq_div]
    exact div_le_div_of_nonneg_right (norm_pow_le_all' X n) (by positivity)
  have hsumY : Summable (fun n : ℕ => ((n.factorial : ℝ)⁻¹) • Y ^ n) := by
    refine (Real.summable_pow_div_factorial ‖Y‖).of_norm_bounded (fun n => ?_)
    rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity), inv_mul_eq_div]
    exact div_le_div_of_nonneg_right (norm_pow_le_all' Y n) (by positivity)
  have hdiff :
      NormedSpace.exp X - NormedSpace.exp Y =
        ∑' m : ℕ, (((m + 1).factorial : ℝ)⁻¹) • (X ^ (m + 1) - Y ^ (m + 1)) := by
    rw [NormedSpace.exp_eq_tsum ℝ]; dsimp only; rw [← hsumX.tsum_sub hsumY]
    have hsub_sum : Summable (fun n : ℕ => ((n.factorial : ℝ)⁻¹) • (X ^ n - Y ^ n)) := by
      simpa only [smul_sub] using hsumX.sub hsumY
    have hrew : (fun n : ℕ => ((n.factorial : ℝ)⁻¹) • X ^ n - ((n.factorial : ℝ)⁻¹) • Y ^ n) =
        fun n : ℕ => ((n.factorial : ℝ)⁻¹) • (X ^ n - Y ^ n) := by
      ext n; rw [smul_sub]
    rw [hrew, hsub_sum.tsum_eq_zero_add]
    simp
  rw [hdiff]
  have hmaj_sum : Summable (fun m : ℕ => (R ^ m / (m.factorial : ℝ)) * ‖X - Y‖) :=
    (Real.summable_pow_div_factorial R).mul_right ‖X - Y‖
  have hmaj_val :
      ∑' m : ℕ, (R ^ m / (m.factorial : ℝ)) * ‖X - Y‖ = Real.exp R * ‖X - Y‖ := by
    rw [(Real.summable_pow_div_factorial R).tsum_mul_right,
        Real.exp_eq_exp_ℝ, NormedSpace.exp_eq_tsum_div]
  have hhas : HasSum (fun m : ℕ => (R ^ m / (m.factorial : ℝ)) * ‖X - Y‖) (Real.exp R * ‖X - Y‖) := by
    rw [← hmaj_val]; exact hmaj_sum.hasSum
  refine tsum_of_norm_bounded hhas (fun m => ?_)
  rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity)]
  have hpow := norm_pow_succ_sub_pow_succ_le X Y m
  have hfac : ((m + 1).factorial : ℝ) = ((m + 1 : ℕ) : ℝ) * (m.factorial : ℝ) := by
    rw [Nat.factorial_succ]; push_cast; ring
  have hm1 : (0 : ℝ) < ((m + 1 : ℕ) : ℝ) := by positivity
  calc (((m + 1).factorial : ℝ)⁻¹) * ‖X ^ (m + 1) - Y ^ (m + 1)‖
      ≤ (((m + 1).factorial : ℝ)⁻¹) * (((m + 1 : ℕ) : ℝ) * R ^ m * ‖X - Y‖) :=
        mul_le_mul_of_nonneg_left hpow (by positivity)
    _ = (R ^ m / (m.factorial : ℝ)) * ‖X - Y‖ := by
        rw [hfac]; field_simp [ne_of_gt hm1, Nat.factorial_ne_zero m]

end NoncommutingExpLipschitz

/-! ## Part 2: Uniform Shifted-Field Noncommuting Exponential Plaquette Bound (Eq. 17) -/

section UniformShiftedPlaquette

set_option linter.unusedSectionVars false

variable {𝒜 : Type*} [NormedRing 𝒜] [NormOneClass 𝒜] [NormedAlgebra ℝ 𝒜] [CompleteSpace 𝒜]

/-- Explicit uniform constant for `noncommuting_exp_plaquette_eq17` depending ONLY on `M`. -/
noncomputable def C_plaq_unif (M : ℝ) : ℝ :=
  let E : ℝ := Real.exp (2 * M)
  let K_pair : ℝ := (3 / 2 : ℝ) * E * M ^ 2 + (M * (M + (1 / 2 : ℝ) * M ^ 2) +
    ((1 / 2 : ℝ) * M ^ 2) * M + ((1 / 2 : ℝ) * M ^ 2) * (M + (1 / 2 : ℝ) * M ^ 2))
  (16 / 3 : ℝ) * E ^ 4 * M ^ 3 +
    (E ^ 2 + (1 + 3 * M + 2 * M ^ 2)) * K_pair +
    (4 * M * (M + 2 * M ^ 2) + (M + 2 * M ^ 2) ^ 2)

/-- Explicit uniform constant for `shifted_field_odd_plaquette_eq17` depending ONLY on `(M, M₂)`. -/
noncomputable def C_odd_shifted_unif (M M₂ : ℝ) : ℝ :=
  let C_p := C_plaq_unif M
  let C_inv := Real.exp (8 * M) * C_p +
    Real.exp (8 * M) * (C_p + (2 * M + 2 * M ^ 2)) * (2 * M + 2 * M ^ 2)
  let C_aff := (C_p + C_inv) / 2
  let E_s := Real.exp (2 * M + M₂)
  C_aff + 2 * E_s ^ 4 * M₂

theorem C_plaq_unif_nonneg {M : ℝ} (hM : 0 ≤ M) : 0 ≤ C_plaq_unif M := by
  unfold C_plaq_unif; positivity

theorem C_odd_shifted_unif_nonneg {M M₂ : ℝ} (hM : 0 ≤ M) (hM2 : 0 ≤ M₂) :
    0 ≤ C_odd_shifted_unif M M₂ := by
  unfold C_odd_shifted_unif
  have hCp : 0 ≤ C_plaq_unif M := C_plaq_unif_nonneg hM
  positivity

/-- Uniform version of `noncommuting_exp_plaquette_eq17`: the constant `C_plaq_unif M`
    depends ONLY on `M` (not on `h` or on the elements `A_r, A_s, B_r, B_s`). -/
theorem noncommuting_exp_plaquette_uniform
    (A_r A_s B_r B_s : 𝒜) {M h : ℝ}
    (hM : 0 ≤ M) (hh0 : 0 < h) (hh1 : h ≤ 1)
    (hAr : ‖A_r‖ ≤ M) (hAs : ‖A_s‖ ≤ M) (hBr : ‖B_r‖ ≤ M) (hBs : ‖B_s‖ ≤ M) :
    let X₀ : 𝒜 := h • A_r
    let X₁ : 𝒜 := h • A_s + (h ^ 2) • B_s
    let X₂ : 𝒜 := -(h • A_r + (h ^ 2) • B_r)
    let X₃ : 𝒜 := -(h • A_s)
    let P : 𝒜 := NormedSpace.exp X₀ * NormedSpace.exp X₁ * NormedSpace.exp X₂ * NormedSpace.exp X₃
    let F : 𝒜 := (B_s - B_r) + (A_r * A_s - A_s * A_r)
    ‖P - (1 + (h ^ 2) • F)‖ ≤ C_plaq_unif M * h ^ 3 := by
  intro X₀ X₁ X₂ X₃ P F
  have hh_nn : 0 ≤ h := le_of_lt hh0
  have hh2_le_h : h ^ 2 ≤ h := by
    calc h ^ 2 = h * h := sq h
      _ ≤ h * 1 := mul_le_mul_of_nonneg_left hh1 hh_nn
      _ = h := mul_one h
  have hX0 : ‖X₀‖ ≤ 2 * M * h := by
    change ‖h • A_r‖ ≤ 2 * M * h
    rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg hh_nn]
    calc h * ‖A_r‖ ≤ h * M := mul_le_mul_of_nonneg_left hAr hh_nn
      _ ≤ 2 * M * h := by nlinarith
  have hX1 : ‖X₁‖ ≤ 2 * M * h := by
    change ‖h • A_s + (h ^ 2) • B_s‖ ≤ 2 * M * h
    have t := norm_add_le (h • A_s) ((h ^ 2) • B_s)
    rw [norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs,
        abs_of_nonneg hh_nn, abs_of_nonneg (sq_nonneg h)] at t
    have m1 : h * ‖A_s‖ ≤ h * M := mul_le_mul_of_nonneg_left hAs hh_nn
    have m2 : h ^ 2 * ‖B_s‖ ≤ h * M := mul_le_mul hh2_le_h hBs (norm_nonneg _) hh_nn
    linarith
  have hX2 : ‖X₂‖ ≤ 2 * M * h := by
    change ‖-(h • A_r + (h ^ 2) • B_r)‖ ≤ 2 * M * h
    rw [norm_neg]
    have t := norm_add_le (h • A_r) ((h ^ 2) • B_r)
    rw [norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs,
        abs_of_nonneg hh_nn, abs_of_nonneg (sq_nonneg h)] at t
    have m1 : h * ‖A_r‖ ≤ h * M := mul_le_mul_of_nonneg_left hAr hh_nn
    have m2 : h ^ 2 * ‖B_r‖ ≤ h * M := mul_le_mul hh2_le_h hBr (norm_nonneg _) hh_nn
    linarith
  have hX3 : ‖X₃‖ ≤ 2 * M * h := by
    change ‖-(h • A_s)‖ ≤ 2 * M * h
    rw [norm_neg, norm_smul, Real.norm_eq_abs, abs_of_nonneg hh_nn]
    calc h * ‖A_s‖ ≤ h * M := mul_le_mul_of_nonneg_left hAs hh_nn
      _ ≤ 2 * M * h := by nlinarith
  set E : ℝ := Real.exp (2 * M)
  have hE : 0 ≤ E := Real.exp_nonneg _
  have h2Mh : 2 * M * h ≤ 2 * M := by
    calc 2 * M * h ≤ 2 * M * 1 := mul_le_mul_of_nonneg_left hh1 (by positivity)
      _ = 2 * M := mul_one _
  have hexp_b : ∀ {X : 𝒜}, ‖X‖ ≤ 2 * M * h →
      ‖NormedSpace.exp X‖ ≤ E ∧ ‖expQuad X‖ ≤ E ∧
      ‖NormedSpace.exp X - expQuad X‖ ≤ (4 / 3 : ℝ) * E * M ^ 3 * h ^ 3 := by
    intro X hX
    have hEe : Real.exp ‖X‖ ≤ E := Real.exp_le_exp.mpr (le_trans hX h2Mh)
    refine ⟨le_trans (norm_exp_le_exp_norm X) hEe,
            le_trans (norm_expQuad_le_exp X) hEe, ?_⟩
    have hrem := norm_expRem2_le X
    change ‖NormedSpace.exp X - expQuad X‖ ≤ (1 / 6 : ℝ) * Real.exp ‖X‖ * ‖X‖ ^ 3 at hrem
    have hpow : ‖X‖ ^ 3 ≤ (2 * M * h) ^ 3 := pow_le_pow_left₀ (norm_nonneg X) hX 3
    have hmul : (1 / 6 : ℝ) * Real.exp ‖X‖ * ‖X‖ ^ 3 ≤ (1 / 6 : ℝ) * E * (2 * M * h) ^ 3 :=
      mul_le_mul (mul_le_mul_of_nonneg_left hEe (by norm_num)) hpow (by positivity) (by positivity)
    linarith [show (1 / 6 : ℝ) * E * (2 * M * h) ^ 3 = (4 / 3 : ℝ) * E * M ^ 3 * h ^ 3 by ring]
  have hstep1 :
      ‖P - expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃‖ ≤
        (16 / 3 : ℝ) * E ^ 4 * M ^ 3 * h ^ 3 := by
    have ⟨he0, hq0, hr0⟩ := hexp_b hX0
    have ⟨he1, hq1, hr1⟩ := hexp_b hX1
    have ⟨he2, hq2, hr2⟩ := hexp_b hX2
    have ⟨he3, hq3, hr3⟩ := hexp_b hX3
    have htel := norm_mul4_sub_mul4_le
      (NormedSpace.exp X₀) (NormedSpace.exp X₁) (NormedSpace.exp X₂) (NormedSpace.exp X₃)
      (expQuad X₀) (expQuad X₁) (expQuad X₂) (expQuad X₃)
    have b0 : ‖NormedSpace.exp X₀ - expQuad X₀‖ * ‖NormedSpace.exp X₁‖ *
        ‖NormedSpace.exp X₂‖ * ‖NormedSpace.exp X₃‖ ≤ ((4 / 3 : ℝ) * E * M ^ 3 * h ^ 3) * E * E * E := by gcongr
    have b1 : ‖expQuad X₀‖ * ‖NormedSpace.exp X₁ - expQuad X₁‖ *
        ‖NormedSpace.exp X₂‖ * ‖NormedSpace.exp X₃‖ ≤ E * ((4 / 3 : ℝ) * E * M ^ 3 * h ^ 3) * E * E := by gcongr
    have b2 : ‖expQuad X₀‖ * ‖expQuad X₁‖ * ‖NormedSpace.exp X₂ - expQuad X₂‖ *
        ‖NormedSpace.exp X₃‖ ≤ E * E * ((4 / 3 : ℝ) * E * M ^ 3 * h ^ 3) * E := by gcongr
    have b3 : ‖expQuad X₀‖ * ‖expQuad X₁‖ * ‖expQuad X₂‖ *
        ‖NormedSpace.exp X₃ - expQuad X₃‖ ≤ E * E * E * ((4 / 3 : ℝ) * E * M ^ 3 * h ^ 3) := by gcongr
    linarith
  set u : 𝒜 := A_r + A_s
  set v₁ : 𝒜 := B_s + (1 / 2 : ℝ) • (A_r ^ 2) + A_r * A_s + (1 / 2 : ℝ) • (A_s ^ 2)
  set v₂ : 𝒜 := -B_r + (1 / 2 : ℝ) • (A_r ^ 2) + A_r * A_s + (1 / 2 : ℝ) • (A_s ^ 2)
  set Q₁ : 𝒜 := 1 + h • u + (h ^ 2) • v₁
  set Q₂ : 𝒜 := 1 - h • u + (h ^ 2) • v₂
  have hAr2 : ‖(1 / 2 : ℝ) • (A_r ^ 2)‖ ≤ (1 / 2 : ℝ) * M ^ 2 := by
    rw [norm_smul, Real.norm_eq_abs, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), sq, sq]
    exact mul_le_mul_of_nonneg_left (le_trans (norm_mul_le _ _) (mul_le_mul hAr hAr (norm_nonneg _) hM)) (by norm_num)
  have hAs2 : ‖(1 / 2 : ℝ) • (A_s ^ 2)‖ ≤ (1 / 2 : ℝ) * M ^ 2 := by
    rw [norm_smul, Real.norm_eq_abs, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), sq, sq]
    exact mul_le_mul_of_nonneg_left (le_trans (norm_mul_le _ _) (mul_le_mul hAs hAs (norm_nonneg _) hM)) (by norm_num)
  have hArAs : ‖A_r * A_s‖ ≤ M ^ 2 := by
    rw [sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul hAr hAs (norm_nonneg _) hM)
  have hu_n : ‖u‖ ≤ 2 * M := by linarith [norm_add_le A_r A_s]
  have hv1_n : ‖v₁‖ ≤ M + 2 * M ^ 2 := by
    dsimp only [v₁]
    linarith [norm_add_le (B_s + (1 / 2 : ℝ) • (A_r ^ 2) + A_r * A_s) ((1 / 2 : ℝ) • (A_s ^ 2)),
              norm_add_le (B_s + (1 / 2 : ℝ) • (A_r ^ 2)) (A_r * A_s),
              norm_add_le B_s ((1 / 2 : ℝ) • (A_r ^ 2))]
  have hv2_n : ‖v₂‖ ≤ M + 2 * M ^ 2 := by
    dsimp only [v₂]
    have hnb : ‖-B_r‖ ≤ M := by simpa using hBr
    linarith [norm_add_le (-B_r + (1 / 2 : ℝ) • (A_r ^ 2) + A_r * A_s) ((1 / 2 : ℝ) • (A_s ^ 2)),
              norm_add_le (-B_r + (1 / 2 : ℝ) • (A_r ^ 2)) (A_r * A_s),
              norm_add_le (-B_r) ((1 / 2 : ℝ) • (A_r ^ 2))]
  have hQ1_n : ‖Q₁‖ ≤ 1 + 3 * M + 2 * M ^ 2 := by
    dsimp only [Q₁]
    have t1 := norm_add_le ((1 : 𝒜) + h • u) ((h ^ 2) • v₁)
    have t2 := norm_add_le (1 : 𝒜) (h • u)
    rw [norm_one, norm_smul, Real.norm_eq_abs, abs_of_nonneg hh_nn] at t2
    rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (sq_nonneg h)] at t1
    have m1 : h * ‖u‖ ≤ 2 * M := by
      calc h * ‖u‖ ≤ 1 * (2 * M) := mul_le_mul hh1 hu_n (norm_nonneg _) (by norm_num)
        _ = 2 * M := one_mul _
    have m2 : h ^ 2 * ‖v₁‖ ≤ M + 2 * M ^ 2 := by
      calc h ^ 2 * ‖v₁‖ ≤ 1 * (M + 2 * M ^ 2) := mul_le_mul (le_trans hh2_le_h hh1) hv1_n (norm_nonneg _) (by norm_num)
        _ = M + 2 * M ^ 2 := one_mul _
    linarith
  have haff_rem : ∀ (A B : 𝒜), ‖A‖ ≤ M → ‖B‖ ≤ M →
      ‖expQuad (h • A + (h ^ 2) • B) - (1 + h • A + (h ^ 2) • (B + (1 / 2 : ℝ) • (A ^ 2)))‖ ≤
        (3 / 2 : ℝ) * M ^ 2 * h ^ 3 := by
    intro A B hA hB
    rw [expQuad_affine_split]
    have h1 : ‖(h ^ 3) • ((1 / 2 : ℝ) • (A * B + B * A))‖ ≤ M ^ 2 * h ^ 3 := by
      rw [norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs,
          abs_of_nonneg (by positivity : 0 ≤ h ^ 3), abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
      have m1 : ‖A * B‖ ≤ M ^ 2 := by rw [sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul hA hB (norm_nonneg _) hM)
      have m2 : ‖B * A‖ ≤ M ^ 2 := by rw [sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul hB hA (norm_nonneg _) hM)
      have hab : ‖A * B + B * A‖ ≤ 2 * M ^ 2 := by linarith [norm_add_le (A * B) (B * A)]
      have hm := mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hab (by norm_num : (0 : ℝ) ≤ 1 / 2))
        (by positivity : 0 ≤ h ^ 3)
      linarith
    have h2 : ‖(h ^ 4) • ((1 / 2 : ℝ) • (B ^ 2))‖ ≤ (1 / 2 : ℝ) * M ^ 2 * h ^ 3 := by
      rw [norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs,
          abs_of_nonneg (by positivity : 0 ≤ h ^ 4), abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
      have hb2 : ‖B ^ 2‖ ≤ M ^ 2 := by rw [sq, sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul hB hB (norm_nonneg _) hM)
      have hh4 : h ^ 4 ≤ h ^ 3 := by
        calc h ^ 4 = h ^ 3 * h := by ring
          _ ≤ h ^ 3 * 1 := mul_le_mul_of_nonneg_left hh1 (by positivity)
          _ = h ^ 3 := mul_one _
      calc h ^ 4 * ((1 / 2 : ℝ) * ‖B ^ 2‖) ≤ h ^ 3 * ((1 / 2 : ℝ) * M ^ 2) :=
            mul_le_mul hh4 (mul_le_mul_of_nonneg_left hb2 (by norm_num)) (by positivity) (by positivity)
        _ = (1 / 2 : ℝ) * M ^ 2 * h ^ 3 := by ring
    linarith [norm_add_le ((h ^ 3) • ((1 / 2 : ℝ) • (A * B + B * A))) ((h ^ 4) • ((1 / 2 : ℝ) • (B ^ 2)))]
  have hqm_rem : ∀ (a b c d : 𝒜) {Ma Mb Mc Md : ℝ},
      0 ≤ Ma → 0 ≤ Mb → ‖a‖ ≤ Ma → ‖b‖ ≤ Mb → ‖c‖ ≤ Mc → ‖d‖ ≤ Md →
      ‖(1 + h • a + (h ^ 2) • b) * (1 + h • c + (h ^ 2) • d) -
        (1 + h • (a + c) + (h ^ 2) • (b + a * c + d))‖ ≤
      (Ma * Md + Mb * Mc + Mb * Md) * h ^ 3 := by
    intro a b c d Ma Mb Mc Md hMa hMb ha hb hc hd
    rw [quad_mul_quad]
    have h1 : ‖(h ^ 3) • (a * d + b * c)‖ ≤ (Ma * Md + Mb * Mc) * h ^ 3 := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity : 0 ≤ h ^ 3)]
      have m1 : ‖a * d‖ ≤ Ma * Md := le_trans (norm_mul_le _ _) (mul_le_mul ha hd (norm_nonneg _) hMa)
      have m2 : ‖b * c‖ ≤ Mb * Mc := le_trans (norm_mul_le _ _) (mul_le_mul hb hc (norm_nonneg _) hMb)
      have hs : ‖a * d + b * c‖ ≤ Ma * Md + Mb * Mc := by linarith [norm_add_le (a * d) (b * c)]
      have hm := mul_le_mul_of_nonneg_left hs (by positivity : 0 ≤ h ^ 3)
      linarith
    have h2 : ‖(h ^ 4) • (b * d)‖ ≤ (Mb * Md) * h ^ 3 := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity : 0 ≤ h ^ 4)]
      have m : ‖b * d‖ ≤ Mb * Md := le_trans (norm_mul_le _ _) (mul_le_mul hb hd (norm_nonneg _) hMb)
      have hh4 : h ^ 4 ≤ h ^ 3 := by
        calc h ^ 4 = h ^ 3 * h := by ring
          _ ≤ h ^ 3 * 1 := mul_le_mul_of_nonneg_left hh1 (by positivity)
          _ = h ^ 3 := mul_one _
      calc h ^ 4 * ‖b * d‖ ≤ h ^ 3 * (Mb * Md) := mul_le_mul hh4 m (norm_nonneg _) (by positivity)
        _ = (Mb * Md) * h ^ 3 := by ring
    linarith [norm_add_le ((h ^ 3) • (a * d + b * c)) ((h ^ 4) • (b * d))]
  set K_pair : ℝ := (3 / 2 : ℝ) * E * M ^ 2 + (M * (M + (1 / 2 : ℝ) * M ^ 2) +
    ((1 / 2 : ℝ) * M ^ 2) * M + ((1 / 2 : ℝ) * M ^ 2) * (M + (1 / 2 : ℝ) * M ^ 2))
  have hKp : 0 ≤ K_pair := by positivity
  have hpair1 : ‖expQuad X₀ * expQuad X₁ - Q₁‖ ≤ K_pair * h ^ 3 := by
    set P₀ : 𝒜 := 1 + h • A_r + (h ^ 2) • ((1 / 2 : ℝ) • (A_r ^ 2))
    set P₁ : 𝒜 := 1 + h • A_s + (h ^ 2) • (B_s + (1 / 2 : ℝ) • (A_s ^ 2))
    have hP0_eq : expQuad X₀ = P₀ := by
      dsimp only [expQuad, X₀, P₀]; simp only [sq, smul_mul_assoc, mul_smul_comm, smul_smul]
      congr 1; congr 1; ring_nf
    have hQ1_eq : 1 + h • (A_r + A_s) +
        (h ^ 2) • ((1 / 2 : ℝ) • (A_r ^ 2) + A_r * A_s + (B_s + (1 / 2 : ℝ) • (A_s ^ 2))) = Q₁ := by
      dsimp only [Q₁, u, v₁]; congr 1; congr 1; abel
    have hR1 := haff_rem A_s B_s hAs hBs
    have hd1_n : ‖B_s + (1 / 2 : ℝ) • (A_s ^ 2)‖ ≤ M + (1 / 2 : ℝ) * M ^ 2 := by
      linarith [norm_add_le B_s ((1 / 2 : ℝ) • (A_s ^ 2))]
    have hP01 := hqm_rem A_r ((1 / 2 : ℝ) • (A_r ^ 2)) A_s (B_s + (1 / 2 : ℝ) • (A_s ^ 2))
      hM (by positivity) hAr hAr2 hAs hd1_n
    rw [hQ1_eq] at hP01
    have hsplit : expQuad X₀ * expQuad X₁ - Q₁ = expQuad X₀ * (expQuad X₁ - P₁) + (P₀ * P₁ - Q₁) := by
      rw [← hP0_eq, mul_sub]; abel
    rw [hsplit]
    have hmul : ‖expQuad X₀ * (expQuad X₁ - P₁)‖ ≤ E * ((3 / 2 : ℝ) * M ^ 2 * h ^ 3) :=
      le_trans (norm_mul_le _ _) (mul_le_mul (hexp_b hX0).2.1 hR1 (norm_nonneg _) hE)
    have t := norm_add_le (expQuad X₀ * (expQuad X₁ - P₁)) (P₀ * P₁ - Q₁)
    dsimp only [K_pair]; linarith
  have hpair2 : ‖expQuad X₂ * expQuad X₃ - Q₂‖ ≤ K_pair * h ^ 3 := by
    set P₂ : 𝒜 := 1 + h • (-A_r) + (h ^ 2) • (-B_r + (1 / 2 : ℝ) • ((-A_r) ^ 2))
    set P₃ : 𝒜 := 1 + h • (-A_s) + (h ^ 2) • ((1 / 2 : ℝ) • ((-A_s) ^ 2))
    have hX2_eq : X₂ = h • (-A_r) + (h ^ 2) • (-B_r) := by dsimp only [X₂]; simp only [smul_neg, neg_add]
    have hP3_eq : expQuad X₃ = P₃ := by
      dsimp only [expQuad, X₃, P₃]
      have hX3_eq : -(h • A_s) = h • (-A_s) := by rw [smul_neg]
      rw [hX3_eq]; simp only [sq, smul_mul_assoc, mul_smul_comm, smul_smul]; congr 1; congr 1; ring_nf
    have hQ2_eq : 1 + h • (-A_r + -A_s) +
        (h ^ 2) • (-B_r + (1 / 2 : ℝ) • ((-A_r) ^ 2) + (-A_r) * (-A_s) + (1 / 2 : ℝ) • ((-A_s) ^ 2)) = Q₂ := by
      dsimp only [Q₂, u, v₂]; simp only [neg_sq, neg_mul_neg]
      have hneg : h • (-A_r + -A_s) = -(h • (A_r + A_s)) := by rw [← neg_add, smul_neg]
      rw [hneg]; abel
    have hR2 : ‖expQuad X₂ - P₂‖ ≤ (3 / 2 : ℝ) * M ^ 2 * h ^ 3 := by
      rw [hX2_eq]; exact haff_rem (-A_r) (-B_r) (by simpa using hAr) (by simpa using hBr)
    have hb2_n : ‖-B_r + (1 / 2 : ℝ) • ((-A_r) ^ 2)‖ ≤ M + (1 / 2 : ℝ) * M ^ 2 := by
      rw [neg_sq]; linarith [norm_add_le (-B_r) ((1 / 2 : ℝ) • (A_r ^ 2)), show ‖-B_r‖ ≤ M by simpa using hBr]
    have hd2_n : ‖(1 / 2 : ℝ) • ((-A_s) ^ 2)‖ ≤ (1 / 2 : ℝ) * M ^ 2 := by rwa [neg_sq]
    have hP23 := hqm_rem (-A_r) (-B_r + (1 / 2 : ℝ) • ((-A_r) ^ 2)) (-A_s) ((1 / 2 : ℝ) • ((-A_s) ^ 2))
      hM (by positivity) (by simpa using hAr) hb2_n (by simpa using hAs) hd2_n
    rw [hQ2_eq] at hP23
    have hsplit : expQuad X₂ * expQuad X₃ - Q₂ = (expQuad X₂ - P₂) * expQuad X₃ + (P₂ * P₃ - Q₂) := by
      rw [← hP3_eq, sub_mul]; abel
    rw [hsplit]
    have hmul : ‖(expQuad X₂ - P₂) * expQuad X₃‖ ≤ ((3 / 2 : ℝ) * M ^ 2 * h ^ 3) * E :=
      le_trans (norm_mul_le _ _) (mul_le_mul hR2 (hexp_b hX3).2.1 (norm_nonneg _) (by positivity))
    have t := norm_add_le ((expQuad X₂ - P₂) * expQuad X₃) (P₂ * P₃ - Q₂)
    dsimp only [K_pair]; linarith
  have hstep2 :
      ‖expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃ - Q₁ * Q₂‖ ≤
        (E ^ 2 + (1 + 3 * M + 2 * M ^ 2)) * K_pair * h ^ 3 := by
    have hassoc : expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃ =
        (expQuad X₀ * expQuad X₁) * (expQuad X₂ * expQuad X₃) := by simp only [mul_assoc]
    rw [hassoc]
    have htel := norm_mul2_sub_mul2_le (expQuad X₀ * expQuad X₁) (expQuad X₂ * expQuad X₃) Q₁ Q₂
    have hq23 : ‖expQuad X₂ * expQuad X₃‖ ≤ E ^ 2 := by
      rw [sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul (hexp_b hX2).2.1 (hexp_b hX3).2.1 (norm_nonneg _) hE)
    have m1 := mul_le_mul hpair1 hq23 (norm_nonneg _) (by positivity)
    have m2 := mul_le_mul hQ1_n hpair2 (norm_nonneg _) (by positivity)
    linarith
  have hstep3 :
      ‖Q₁ * Q₂ - (1 + (h ^ 2) • F)‖ ≤
        (4 * M * (M + 2 * M ^ 2) + (M + 2 * M ^ 2) ^ 2) * h ^ 3 := by
    have hid := noncommuting_plaquette_quad_identity A_r A_s B_r B_s h
    have hsub : Q₁ * Q₂ - (1 + (h ^ 2) • F) = (h ^ 3) • (u * v₂ - v₁ * u) + (h ^ 4) • (v₁ * v₂) := by
      dsimp only [Q₁, Q₂, u, v₁, v₂, F] at hid ⊢; rw [hid]; abel
    rw [hsub]
    have h1 : ‖(h ^ 3) • (u * v₂ - v₁ * u)‖ ≤ (4 * M * (M + 2 * M ^ 2)) * h ^ 3 := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity : 0 ≤ h ^ 3)]
      have m1 := le_trans (norm_mul_le u v₂) (mul_le_mul hu_n hv2_n (norm_nonneg _) (by positivity))
      have m2 := le_trans (norm_mul_le v₁ u) (mul_le_mul hv1_n hu_n (norm_nonneg _) (by positivity))
      have hs : ‖u * v₂ - v₁ * u‖ ≤ 4 * M * (M + 2 * M ^ 2) := by linarith [norm_sub_le (u * v₂) (v₁ * u)]
      have hm := mul_le_mul_of_nonneg_left hs (by positivity : 0 ≤ h ^ 3)
      linarith
    have h2 : ‖(h ^ 4) • (v₁ * v₂)‖ ≤ (M + 2 * M ^ 2) ^ 2 * h ^ 3 := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity : 0 ≤ h ^ 4)]
      have m : ‖v₁ * v₂‖ ≤ (M + 2 * M ^ 2) ^ 2 := by
        rw [sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul hv1_n hv2_n (norm_nonneg _) (by positivity))
      have hh4 : h ^ 4 ≤ h ^ 3 := by
        calc h ^ 4 = h ^ 3 * h := by ring
          _ ≤ h ^ 3 * 1 := mul_le_mul_of_nonneg_left hh1 (by positivity)
          _ = h ^ 3 := mul_one _
      calc h ^ 4 * ‖v₁ * v₂‖ ≤ h ^ 3 * (M + 2 * M ^ 2) ^ 2 := mul_le_mul hh4 m (norm_nonneg _) (by positivity)
        _ = (M + 2 * M ^ 2) ^ 2 * h ^ 3 := by ring
    linarith [norm_add_le ((h ^ 3) • (u * v₂ - v₁ * u)) ((h ^ 4) • (v₁ * v₂))]
  have hsplit : P - (1 + (h ^ 2) • F) =
      (P - expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃) +
      (expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃ - Q₁ * Q₂) +
      (Q₁ * Q₂ - (1 + (h ^ 2) • F)) := by abel
  rw [hsplit]
  have t1 := norm_add_le ((P - expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃) +
    (expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃ - Q₁ * Q₂)) (Q₁ * Q₂ - (1 + (h ^ 2) • F))
  have t2 := norm_add_le (P - expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃)
    (expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃ - Q₁ * Q₂)
  unfold C_plaq_unif; dsimp only [E, K_pair] at hstep1 hstep2 hstep3 ⊢
  linarith

/-- **Uniform Shifted-Field Noncommuting Odd Plaquette Curvature Limit (Eq. 17)**:
    Upgrades `noncommuting_odd_plaquette_eq17` to ACTUAL shifted `C²` fields
    `A_s_shift ≈ A_s + h • B_s`, `A_r_shift ≈ A_r + h • B_r` with Taylor remainder `≤ M₂ h²`.
    The constant `C_odd_shifted_unif M M₂` depends ONLY on `(M, M₂)` — completely uniform
    in `h ∈ (0, 1]` and in all field elements. -/
theorem shifted_field_odd_plaquette_uniform
    (A_r A_s A_s_shift A_r_shift B_r B_s : 𝒜) {M M₂ h : ℝ}
    (hM : 0 ≤ M) (hM2 : 0 ≤ M₂) (hh0 : 0 < h) (hh1 : h ≤ 1)
    (hAr : ‖A_r‖ ≤ M) (hAs : ‖A_s‖ ≤ M) (hBr : ‖B_r‖ ≤ M) (hBs : ‖B_s‖ ≤ M)
    (hTs : ‖A_s_shift - (A_s + h • B_s)‖ ≤ M₂ * h ^ 2)
    (hTr : ‖A_r_shift - (A_r + h • B_r)‖ ≤ M₂ * h ^ 2) :
    let P_act : 𝒜 :=
      NormedSpace.exp (h • A_r) * NormedSpace.exp (h • A_s_shift) *
      NormedSpace.exp (-(h • A_r_shift)) * NormedSpace.exp (-(h • A_s))
    let P_act_inv : 𝒜 :=
      NormedSpace.exp (h • A_s) * NormedSpace.exp (h • A_r_shift) *
      NormedSpace.exp (-(h • A_s_shift)) * NormedSpace.exp (-(h • A_r))
    let F : 𝒜 := (B_s - B_r) + (A_r * A_s - A_s * A_r)
    ‖(h ^ 2)⁻¹ • ((1 / 2 : ℝ) • (P_act - P_act_inv)) - F‖ ≤
      C_odd_shifted_unif M M₂ * h := by
  intro P_act P_act_inv F
  set X₀ : 𝒜 := h • A_r
  set X₁ : 𝒜 := h • A_s + (h ^ 2) • B_s
  set X₂ : 𝒜 := -(h • A_r + (h ^ 2) • B_r)
  set X₃ : 𝒜 := -(h • A_s)
  set P_aff : 𝒜 := NormedSpace.exp X₀ * NormedSpace.exp X₁ * NormedSpace.exp X₂ * NormedSpace.exp X₃
  set P_aff_inv : 𝒜 :=
    NormedSpace.exp (-X₃) * NormedSpace.exp (-X₂) * NormedSpace.exp (-X₁) * NormedSpace.exp (-X₀)
  have hh_nn : 0 ≤ h := le_of_lt hh0
  have hh2_le_h : h ^ 2 ≤ h := by
    calc h ^ 2 = h * h := sq h
      _ ≤ h * 1 := mul_le_mul_of_nonneg_left hh1 hh_nn
      _ = h := mul_one h
  have hh3_le_h2 : h ^ 3 ≤ h ^ 2 := by
    calc h ^ 3 = h ^ 2 * h := by ring
      _ ≤ h ^ 2 * 1 := mul_le_mul_of_nonneg_left hh1 (sq_nonneg h)
      _ = h ^ 2 := mul_one _
  have hh4_le_h3 : h ^ 4 ≤ h ^ 3 := by
    calc h ^ 4 = h ^ 3 * h := by ring
      _ ≤ h ^ 3 * 1 := mul_le_mul_of_nonneg_left hh1 (by positivity)
      _ = h ^ 3 := mul_one _
  have hP_aff := noncommuting_exp_plaquette_uniform A_r A_s B_r B_s hM hh0 hh1 hAr hAs hBr hBs
  change ‖P_aff - (1 + (h ^ 2) • F)‖ ≤ C_plaq_unif M * h ^ 3 at hP_aff
  set C_p : ℝ := C_plaq_unif M
  have hCp : 0 ≤ C_p := C_plaq_unif_nonneg hM
  -- Step 1: Uniform affine odd-plaquette bound
  have hF_n : ‖F‖ ≤ 2 * M + 2 * M ^ 2 := by
    dsimp only [F]
    have m1 : ‖A_r * A_s‖ ≤ M ^ 2 := by rw [sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul hAr hAs (norm_nonneg _) hM)
    have m2 : ‖A_s * A_r‖ ≤ M ^ 2 := by rw [sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul hAs hAr (norm_nonneg _) hM)
    linarith [norm_add_le (B_s - B_r) (A_r * A_s - A_s * A_r), norm_sub_le B_s B_r, norm_sub_le (A_r * A_s) (A_s * A_r)]
  have hX0_2M : ‖X₀‖ ≤ 2 * M := by
    dsimp only [X₀]; rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg hh_nn]
    calc h * ‖A_r‖ ≤ 1 * M := mul_le_mul hh1 hAr (norm_nonneg _) (by norm_num)
      _ ≤ 2 * M := by linarith
  have hX1_2M : ‖X₁‖ ≤ 2 * M := by
    dsimp only [X₁]
    have t := norm_add_le (h • A_s) ((h ^ 2) • B_s)
    rw [norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs,
        abs_of_nonneg hh_nn, abs_of_nonneg (sq_nonneg h)] at t
    have m1 : h * ‖A_s‖ ≤ 1 * M := mul_le_mul hh1 hAs (norm_nonneg _) (by norm_num)
    have m2 : h ^ 2 * ‖B_s‖ ≤ 1 * M := mul_le_mul (le_trans hh2_le_h hh1) hBs (norm_nonneg _) (by norm_num)
    linarith
  have hX2_2M : ‖X₂‖ ≤ 2 * M := by
    dsimp only [X₂]; rw [norm_neg]
    have t := norm_add_le (h • A_r) ((h ^ 2) • B_r)
    rw [norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs,
        abs_of_nonneg hh_nn, abs_of_nonneg (sq_nonneg h)] at t
    have m1 : h * ‖A_r‖ ≤ 1 * M := mul_le_mul hh1 hAr (norm_nonneg _) (by norm_num)
    have m2 : h ^ 2 * ‖B_r‖ ≤ 1 * M := mul_le_mul (le_trans hh2_le_h hh1) hBr (norm_nonneg _) (by norm_num)
    linarith
  have hX3_2M : ‖X₃‖ ≤ 2 * M := by
    dsimp only [X₃]; rw [norm_neg, norm_smul, Real.norm_eq_abs, abs_of_nonneg hh_nn]
    calc h * ‖A_s‖ ≤ 1 * M := mul_le_mul hh1 hAs (norm_nonneg _) (by norm_num)
      _ ≤ 2 * M := by linarith
  have hPinv_n : ‖P_aff_inv‖ ≤ Real.exp (8 * M) := by
    have e3 : ‖NormedSpace.exp (-X₃)‖ ≤ Real.exp (2 * M) :=
      le_trans (norm_exp_le_exp_norm _) (Real.exp_le_exp.mpr (by simpa using hX3_2M))
    have e2 : ‖NormedSpace.exp (-X₂)‖ ≤ Real.exp (2 * M) :=
      le_trans (norm_exp_le_exp_norm _) (Real.exp_le_exp.mpr (by simpa using hX2_2M))
    have e1 : ‖NormedSpace.exp (-X₁)‖ ≤ Real.exp (2 * M) :=
      le_trans (norm_exp_le_exp_norm _) (Real.exp_le_exp.mpr (by simpa using hX1_2M))
    have e0 : ‖NormedSpace.exp (-X₀)‖ ≤ Real.exp (2 * M) :=
      le_trans (norm_exp_le_exp_norm _) (Real.exp_le_exp.mpr (by simpa using hX0_2M))
    have h4 : ‖P_aff_inv‖ ≤ ‖NormedSpace.exp (-X₃)‖ * ‖NormedSpace.exp (-X₂)‖ *
        ‖NormedSpace.exp (-X₁)‖ * ‖NormedSpace.exp (-X₀)‖ := by
      dsimp only [P_aff_inv]
      calc ‖NormedSpace.exp (-X₃) * NormedSpace.exp (-X₂) * NormedSpace.exp (-X₁) * NormedSpace.exp (-X₀)‖
          ≤ ‖NormedSpace.exp (-X₃) * NormedSpace.exp (-X₂) * NormedSpace.exp (-X₁)‖ * ‖NormedSpace.exp (-X₀)‖ := norm_mul_le _ _
        _ ≤ (‖NormedSpace.exp (-X₃) * NormedSpace.exp (-X₂)‖ * ‖NormedSpace.exp (-X₁)‖) * ‖NormedSpace.exp (-X₀)‖ :=
            mul_le_mul_of_nonneg_right (norm_mul_le _ _) (norm_nonneg _)
        _ ≤ ((‖NormedSpace.exp (-X₃)‖ * ‖NormedSpace.exp (-X₂)‖) * ‖NormedSpace.exp (-X₁)‖) * ‖NormedSpace.exp (-X₀)‖ :=
            mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_right (norm_mul_le _ _) (norm_nonneg _)) (norm_nonneg _)
    have hexp8 : Real.exp (2 * M) * Real.exp (2 * M) * Real.exp (2 * M) * Real.exp (2 * M) = Real.exp (8 * M) := by
      rw [← Real.exp_add, ← Real.exp_add, ← Real.exp_add]; congr 1; ring
    have hprod : ‖NormedSpace.exp (-X₃)‖ * ‖NormedSpace.exp (-X₂)‖ * ‖NormedSpace.exp (-X₁)‖ * ‖NormedSpace.exp (-X₀)‖ ≤
        Real.exp (2 * M) * Real.exp (2 * M) * Real.exp (2 * M) * Real.exp (2 * M) := by gcongr
    linarith
  have hinv_mul : P_aff_inv * P_aff = 1 := plaquette_inv_mul X₀ X₁ X₂ X₃
  have hP_sub_1 : ‖P_aff - 1‖ ≤ (C_p + (2 * M + 2 * M ^ 2)) * h ^ 2 := by
    have hrew : P_aff - 1 = (P_aff - (1 + (h ^ 2) • F)) + (h ^ 2) • F := by abel
    rw [hrew]
    have t := norm_add_le (P_aff - (1 + (h ^ 2) • F)) ((h ^ 2) • F)
    rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (sq_nonneg h)] at t
    have m1 : C_p * h ^ 3 ≤ C_p * h ^ 2 := mul_le_mul_of_nonneg_left hh3_le_h2 hCp
    have m2 : h ^ 2 * ‖F‖ ≤ h ^ 2 * (2 * M + 2 * M ^ 2) := mul_le_mul_of_nonneg_left hF_n (sq_nonneg h)
    linarith
  have h1_sub_Pinv : ‖1 - P_aff_inv‖ ≤ Real.exp (8 * M) * (C_p + (2 * M + 2 * M ^ 2)) * h ^ 2 := by
    have hrew : (1 : 𝒜) - P_aff_inv = P_aff_inv * (P_aff - 1) := by rw [mul_sub, hinv_mul, mul_one]
    rw [hrew]
    calc ‖P_aff_inv * (P_aff - 1)‖ ≤ ‖P_aff_inv‖ * ‖P_aff - 1‖ := norm_mul_le _ _
      _ ≤ Real.exp (8 * M) * ((C_p + (2 * M + 2 * M ^ 2)) * h ^ 2) :=
          mul_le_mul hPinv_n hP_sub_1 (norm_nonneg _) (Real.exp_nonneg _)
      _ = Real.exp (8 * M) * (C_p + (2 * M + 2 * M ^ 2)) * h ^ 2 := by ring
  set C_inv : ℝ := Real.exp (8 * M) * C_p +
    Real.exp (8 * M) * (C_p + (2 * M + 2 * M ^ 2)) * (2 * M + 2 * M ^ 2)
  have hPinv_err : ‖P_aff_inv - (1 - (h ^ 2) • F)‖ ≤ C_inv * h ^ 3 := by
    have hid : P_aff_inv - (1 - (h ^ 2) • F) =
        -(P_aff_inv * (P_aff - (1 + (h ^ 2) • F))) + (h ^ 2) • ((1 - P_aff_inv) * F) := by
      simp only [mul_sub, mul_add, mul_one, mul_smul_comm, smul_sub, sub_mul, one_mul, hinv_mul]
      abel
    rw [hid]
    have h1 : ‖-(P_aff_inv * (P_aff - (1 + (h ^ 2) • F)))‖ ≤ Real.exp (8 * M) * C_p * h ^ 3 := by
      rw [norm_neg]
      calc ‖P_aff_inv * (P_aff - (1 + (h ^ 2) • F))‖
          ≤ ‖P_aff_inv‖ * ‖P_aff - (1 + (h ^ 2) • F)‖ := norm_mul_le _ _
        _ ≤ Real.exp (8 * M) * (C_p * h ^ 3) := mul_le_mul hPinv_n hP_aff (norm_nonneg _) (Real.exp_nonneg _)
        _ = Real.exp (8 * M) * C_p * h ^ 3 := by ring
    have h2 : ‖(h ^ 2) • ((1 - P_aff_inv) * F)‖ ≤
        Real.exp (8 * M) * (C_p + (2 * M + 2 * M ^ 2)) * (2 * M + 2 * M ^ 2) * h ^ 3 := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (sq_nonneg h)]
      have m : ‖(1 - P_aff_inv) * F‖ ≤ Real.exp (8 * M) * (C_p + (2 * M + 2 * M ^ 2)) * h ^ 2 * (2 * M + 2 * M ^ 2) :=
        le_trans (norm_mul_le _ _) (mul_le_mul h1_sub_Pinv hF_n (norm_nonneg _) (by positivity))
      calc h ^ 2 * ‖(1 - P_aff_inv) * F‖
          ≤ h ^ 2 * (Real.exp (8 * M) * (C_p + (2 * M + 2 * M ^ 2)) * h ^ 2 * (2 * M + 2 * M ^ 2)) :=
            mul_le_mul_of_nonneg_left m (sq_nonneg h)
        _ = Real.exp (8 * M) * (C_p + (2 * M + 2 * M ^ 2)) * (2 * M + 2 * M ^ 2) * h ^ 4 := by ring
        _ ≤ Real.exp (8 * M) * (C_p + (2 * M + 2 * M ^ 2)) * (2 * M + 2 * M ^ 2) * h ^ 3 :=
            mul_le_mul_of_nonneg_left hh4_le_h3 (by positivity)
    dsimp only [C_inv]
    linarith [norm_add_le (-(P_aff_inv * (P_aff - (1 + (h ^ 2) • F)))) ((h ^ 2) • ((1 - P_aff_inv) * F))]
  set C_aff : ℝ := (C_p + C_inv) / 2
  have hodd_aff : ‖(h ^ 2)⁻¹ • ((1 / 2 : ℝ) • (P_aff - P_aff_inv)) - F‖ ≤ C_aff * h := by
    have hodd_id : (h ^ 2)⁻¹ • ((1 / 2 : ℝ) • (P_aff - P_aff_inv)) - F =
        (h ^ 2)⁻¹ • ((1 / 2 : ℝ) • ((P_aff - (1 + (h ^ 2) • F)) - (P_aff_inv - (1 - (h ^ 2) • F)))) := by
      have h1 : (P_aff - (1 + (h ^ 2) • F)) - (P_aff_inv - (1 - (h ^ 2) • F)) =
          (P_aff - P_aff_inv) - (2 * h ^ 2) • F := by rw [mul_smul, two_smul]; abel
      rw [h1, smul_sub (1 / 2 : ℝ) (P_aff - P_aff_inv),
          smul_sub (h ^ 2)⁻¹ ((1 / 2 : ℝ) • (P_aff - P_aff_inv)),
          smul_smul (1 / 2 : ℝ) (2 * h ^ 2) F, smul_smul (h ^ 2)⁻¹ ((1 / 2 : ℝ) * (2 * h ^ 2)) F]
      have hcancel : (h ^ 2)⁻¹ * ((1 / 2 : ℝ) * (2 * h ^ 2)) = 1 := by field_simp [ne_of_gt hh0]
      rw [hcancel, one_smul]
    rw [hodd_id, norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs,
        abs_of_pos (inv_pos.mpr (sq_pos_of_pos hh0)), abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
    have hsub := norm_sub_le (P_aff - (1 + (h ^ 2) • F)) (P_aff_inv - (1 - (h ^ 2) • F))
    have hnum : (1 / 2 : ℝ) * ‖(P_aff - (1 + (h ^ 2) • F)) - (P_aff_inv - (1 - (h ^ 2) • F))‖ ≤ C_aff * h ^ 3 := by
      dsimp only [C_aff]; linarith
    calc (h ^ 2)⁻¹ * ((1 / 2 : ℝ) * ‖(P_aff - (1 + (h ^ 2) • F)) - (P_aff_inv - (1 - (h ^ 2) • F))‖)
        ≤ (h ^ 2)⁻¹ * (C_aff * h ^ 3) := mul_le_mul_of_nonneg_left hnum (by positivity)
      _ = C_aff * h := by field_simp [ne_of_gt hh0]
  -- Step 2: Perturbation from actual shifted exponents to affine exponents via norm_exp_sub_exp_le
  set E_s : ℝ := Real.exp (2 * M + M₂)
  have hEs : 0 ≤ E_s := Real.exp_nonneg _
  have hdiff1 : ‖h • A_s_shift - X₁‖ ≤ M₂ * h ^ 3 := by
    have hrew : h • A_s_shift - X₁ = h • (A_s_shift - (A_s + h • B_s)) := by
      dsimp only [X₁]; rw [smul_sub, smul_add, smul_smul, ← sq]
    rw [hrew, norm_smul, Real.norm_eq_abs, abs_of_nonneg hh_nn]
    calc h * ‖A_s_shift - (A_s + h • B_s)‖ ≤ h * (M₂ * h ^ 2) := mul_le_mul_of_nonneg_left hTs hh_nn
      _ = M₂ * h ^ 3 := by ring
  have hdiff2 : ‖-(h • A_r_shift) - X₂‖ ≤ M₂ * h ^ 3 := by
    have hrew : -(h • A_r_shift) - X₂ = -(h • (A_r_shift - (A_r + h • B_r))) := by
      dsimp only [X₂]; rw [smul_sub, smul_add, smul_smul, ← sq]; abel
    rw [hrew, norm_neg, norm_smul, Real.norm_eq_abs, abs_of_nonneg hh_nn]
    calc h * ‖A_r_shift - (A_r + h • B_r)‖ ≤ h * (M₂ * h ^ 2) := mul_le_mul_of_nonneg_left hTr hh_nn
      _ = M₂ * h ^ 3 := by ring
  have hsh1_n : ‖h • A_s_shift‖ ≤ 2 * M + M₂ := by
    have hrew : h • A_s_shift = X₁ + (h • A_s_shift - X₁) := by abel
    rw [hrew]
    have hm3 : M₂ * h ^ 3 ≤ M₂ := by
      calc M₂ * h ^ 3 ≤ M₂ * 1 := mul_le_mul_of_nonneg_left (le_trans hh3_le_h2 (le_trans hh2_le_h hh1)) hM2
        _ = M₂ := mul_one _
    linarith [norm_add_le X₁ (h • A_s_shift - X₁)]
  have hsh2_n : ‖-(h • A_r_shift)‖ ≤ 2 * M + M₂ := by
    have hrew : -(h • A_r_shift) = X₂ + (-(h • A_r_shift) - X₂) := by abel
    rw [hrew]
    have hm3 : M₂ * h ^ 3 ≤ M₂ := by
      calc M₂ * h ^ 3 ≤ M₂ * 1 := mul_le_mul_of_nonneg_left (le_trans hh3_le_h2 (le_trans hh2_le_h hh1)) hM2
        _ = M₂ := mul_one _
    linarith [norm_add_le X₂ (-(h • A_r_shift) - X₂)]
  have hlip_exp : ∀ {U V : 𝒜}, ‖U‖ ≤ 2 * M + M₂ → ‖V‖ ≤ 2 * M + M₂ →
      ‖U - V‖ ≤ M₂ * h ^ 3 → ‖NormedSpace.exp U - NormedSpace.exp V‖ ≤ E_s * M₂ * h ^ 3 := by
    intro U V hU hV hUV
    have hmax : max ‖U‖ ‖V‖ ≤ 2 * M + M₂ := max_le hU hV
    calc ‖NormedSpace.exp U - NormedSpace.exp V‖
        ≤ Real.exp (max ‖U‖ ‖V‖) * ‖U - V‖ := norm_exp_sub_exp_le U V
      _ ≤ E_s * (M₂ * h ^ 3) := mul_le_mul (Real.exp_le_exp.mpr hmax) hUV (norm_nonneg _) hEs
      _ = E_s * M₂ * h ^ 3 := by ring
  have hexp_le_Es : ∀ {U : 𝒜}, ‖U‖ ≤ 2 * M + M₂ → ‖NormedSpace.exp U‖ ≤ E_s :=
    fun hU => le_trans (norm_exp_le_exp_norm _) (Real.exp_le_exp.mpr hU)
  have hP_pert : ‖P_act - P_aff‖ ≤ 2 * E_s ^ 4 * M₂ * h ^ 3 := by
    have htel := norm_mul4_sub_mul4_le
      (NormedSpace.exp (h • A_r)) (NormedSpace.exp (h • A_s_shift))
      (NormedSpace.exp (-(h • A_r_shift))) (NormedSpace.exp (-(h • A_s)))
      (NormedSpace.exp X₀) (NormedSpace.exp X₁) (NormedSpace.exp X₂) (NormedSpace.exp X₃)
    have h0 : NormedSpace.exp (h • A_r) - NormedSpace.exp X₀ = 0 := sub_self _
    have h3 : NormedSpace.exp (-(h • A_s)) - NormedSpace.exp X₃ = 0 := sub_self _
    rw [h0, h3, norm_zero, zero_mul, zero_mul, zero_mul, zero_add, mul_zero, add_zero] at htel
    have d1 : ‖NormedSpace.exp (h • A_s_shift) - NormedSpace.exp X₁‖ ≤ E_s * M₂ * h ^ 3 :=
      hlip_exp hsh1_n (by linarith) hdiff1
    have d2 : ‖NormedSpace.exp (-(h • A_r_shift)) - NormedSpace.exp X₂‖ ≤ E_s * M₂ * h ^ 3 :=
      hlip_exp hsh2_n (by linarith) hdiff2
    have e0 : ‖NormedSpace.exp X₀‖ ≤ E_s := hexp_le_Es (by linarith)
    have e1 : ‖NormedSpace.exp X₁‖ ≤ E_s := hexp_le_Es (by linarith)
    have e2 : ‖NormedSpace.exp (-(h • A_r_shift))‖ ≤ E_s := hexp_le_Es hsh2_n
    have e3 : ‖NormedSpace.exp (-(h • A_s))‖ ≤ E_s := hexp_le_Es (by linarith)
    have b1 : ‖NormedSpace.exp X₀‖ * ‖NormedSpace.exp (h • A_s_shift) - NormedSpace.exp X₁‖ *
        ‖NormedSpace.exp (-(h • A_r_shift))‖ * ‖NormedSpace.exp (-(h • A_s))‖ ≤
        E_s * (E_s * M₂ * h ^ 3) * E_s * E_s := by gcongr
    have b2 : ‖NormedSpace.exp X₀‖ * ‖NormedSpace.exp X₁‖ *
        ‖NormedSpace.exp (-(h • A_r_shift)) - NormedSpace.exp X₂‖ * ‖NormedSpace.exp (-(h • A_s))‖ ≤
        E_s * E_s * (E_s * M₂ * h ^ 3) * E_s := by gcongr
    linarith
  have hPinv_pert : ‖P_act_inv - P_aff_inv‖ ≤ 2 * E_s ^ 4 * M₂ * h ^ 3 := by
    have htel := norm_mul4_sub_mul4_le
      (NormedSpace.exp (h • A_s)) (NormedSpace.exp (h • A_r_shift))
      (NormedSpace.exp (-(h • A_s_shift))) (NormedSpace.exp (-(h • A_r)))
      (NormedSpace.exp (-X₃)) (NormedSpace.exp (-X₂)) (NormedSpace.exp (-X₁)) (NormedSpace.exp (-X₀))
    have h0 : NormedSpace.exp (h • A_s) - NormedSpace.exp (-X₃) = 0 := by
      dsimp only [X₃]; rw [neg_neg, sub_self]
    have h3 : NormedSpace.exp (-(h • A_r)) - NormedSpace.exp (-X₀) = 0 := sub_self _
    rw [h0, h3, norm_zero, zero_mul, zero_mul, zero_mul, zero_add, mul_zero, add_zero] at htel
    have hdiff2' : ‖h • A_r_shift - (-X₂)‖ ≤ M₂ * h ^ 3 := by
      have hrew : h • A_r_shift - (-X₂) = -(-(h • A_r_shift) - X₂) := by abel
      rw [hrew, norm_neg]; exact hdiff2
    have hdiff1' : ‖-(h • A_s_shift) - (-X₁)‖ ≤ M₂ * h ^ 3 := by
      have hrew : -(h • A_s_shift) - (-X₁) = -(h • A_s_shift - X₁) := by abel
      rw [hrew, norm_neg]; exact hdiff1
    have hsh2_n' : ‖h • A_r_shift‖ ≤ 2 * M + M₂ := by simpa using hsh2_n
    have hsh1_n' : ‖-(h • A_s_shift)‖ ≤ 2 * M + M₂ := by simpa using hsh1_n
    have d2 : ‖NormedSpace.exp (h • A_r_shift) - NormedSpace.exp (-X₂)‖ ≤ E_s * M₂ * h ^ 3 :=
      hlip_exp hsh2_n' (by rw [norm_neg]; linarith) hdiff2'
    have d1 : ‖NormedSpace.exp (-(h • A_s_shift)) - NormedSpace.exp (-X₁)‖ ≤ E_s * M₂ * h ^ 3 :=
      hlip_exp hsh1_n' (by rw [norm_neg]; linarith) hdiff1'
    have e3 : ‖NormedSpace.exp (-X₃)‖ ≤ E_s := hexp_le_Es (by rw [norm_neg]; linarith)
    have e2 : ‖NormedSpace.exp (-X₂)‖ ≤ E_s := hexp_le_Es (by rw [norm_neg]; linarith)
    have e1 : ‖NormedSpace.exp (-(h • A_s_shift))‖ ≤ E_s := hexp_le_Es hsh1_n'
    have e0 : ‖NormedSpace.exp (-(h • A_r))‖ ≤ E_s := hexp_le_Es (by simpa [X₀] using show ‖X₀‖ ≤ 2 * M + M₂ by linarith)
    have b1 : ‖NormedSpace.exp (-X₃)‖ * ‖NormedSpace.exp (h • A_r_shift) - NormedSpace.exp (-X₂)‖ *
        ‖NormedSpace.exp (-(h • A_s_shift))‖ * ‖NormedSpace.exp (-(h • A_r))‖ ≤
        E_s * (E_s * M₂ * h ^ 3) * E_s * E_s := by gcongr
    have b2 : ‖NormedSpace.exp (-X₃)‖ * ‖NormedSpace.exp (-X₂)‖ *
        ‖NormedSpace.exp (-(h • A_s_shift)) - NormedSpace.exp (-X₁)‖ * ‖NormedSpace.exp (-(h • A_r))‖ ≤
        E_s * E_s * (E_s * M₂ * h ^ 3) * E_s := by gcongr
    linarith
  -- Step 3: Combine affine odd-plaquette bound with shift perturbation
  have hsplit :
      (h ^ 2)⁻¹ • ((1 / 2 : ℝ) • (P_act - P_act_inv)) - F =
        ((h ^ 2)⁻¹ • ((1 / 2 : ℝ) • (P_aff - P_aff_inv)) - F) +
        (h ^ 2)⁻¹ • ((1 / 2 : ℝ) • ((P_act - P_aff) - (P_act_inv - P_aff_inv))) := by
    have h1 : (P_act - P_aff) - (P_act_inv - P_aff_inv) = (P_act - P_act_inv) - (P_aff - P_aff_inv) := by abel
    rw [h1, smul_sub (1 / 2 : ℝ) (P_act - P_act_inv) (P_aff - P_aff_inv),
        smul_sub (h ^ 2)⁻¹ ((1 / 2 : ℝ) • (P_act - P_act_inv)) ((1 / 2 : ℝ) • (P_aff - P_aff_inv))]
    abel
  rw [hsplit]
  have hpert_odd :
      ‖(h ^ 2)⁻¹ • ((1 / 2 : ℝ) • ((P_act - P_aff) - (P_act_inv - P_aff_inv)))‖ ≤
        2 * E_s ^ 4 * M₂ * h := by
    rw [norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs,
        abs_of_pos (inv_pos.mpr (sq_pos_of_pos hh0)), abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
    have hsub := norm_sub_le (P_act - P_aff) (P_act_inv - P_aff_inv)
    have hnum : (1 / 2 : ℝ) * ‖(P_act - P_aff) - (P_act_inv - P_aff_inv)‖ ≤ 2 * E_s ^ 4 * M₂ * h ^ 3 := by
      linarith
    calc (h ^ 2)⁻¹ * ((1 / 2 : ℝ) * ‖(P_act - P_aff) - (P_act_inv - P_aff_inv)‖)
        ≤ (h ^ 2)⁻¹ * (2 * E_s ^ 4 * M₂ * h ^ 3) := mul_le_mul_of_nonneg_left hnum (by positivity)
      _ = 2 * E_s ^ 4 * M₂ * h := by field_simp [ne_of_gt hh0]
  have t := norm_add_le ((h ^ 2)⁻¹ • ((1 / 2 : ℝ) • (P_aff - P_aff_inv)) - F)
    ((h ^ 2)⁻¹ • ((1 / 2 : ℝ) • ((P_act - P_aff) - (P_act_inv - P_aff_inv))))
  unfold C_odd_shifted_unif
  dsimp only [C_aff, C_inv, C_p, E_s] at hodd_aff hpert_odd ⊢
  linarith

end UniformShiftedPlaquette

/-! ## Part 3: Concrete 4D Palatini-Cartan & Yang-Mills Continuum Limits (Zero Abstract `hpt`/`hLip`) -/

section Concrete4DActions

set_option linter.unusedSectionVars false

variable {𝒜 : Type*} [NormedRing 𝒜] [NormOneClass 𝒜] [NormedAlgebra ℝ 𝒜] [CompleteSpace 𝒜]

/-- A smooth 1-periodic `C²` non-Abelian gauge connection on the 4-torus `[0, 1]⁴`. -/
structure SmoothGaugeField4D (𝒜 : Type*) [NormedRing 𝒜] [NormOneClass 𝒜]
    [NormedAlgebra ℝ 𝒜] [CompleteSpace 𝒜] where
  A : Fin 4 → (Fin 4 → ℝ) → 𝒜
  dA : Fin 4 → Fin 4 → (Fin 4 → ℝ) → 𝒜
  M : ℝ
  M₂ : ℝ
  K_A : ℝ
  hM : 0 ≤ M
  hM2 : 0 ≤ M₂
  hKA : 0 ≤ K_A
  hA_periodic : ∀ μ x r, A μ (Function.update x r (x r + 1)) = A μ x
  hA_bound : ∀ μ x, ‖A μ x‖ ≤ M
  hdA_bound : ∀ r s x, ‖dA r s x‖ ≤ M
  hA_lip : ∀ μ x y, ‖A μ x - A μ y‖ ≤ K_A * ∑ ν : Fin 4, |x ν - y ν|
  hdA_lip : ∀ r s x y, ‖dA r s x - dA r s y‖ ≤ K_A * ∑ ν : Fin 4, |x ν - y ν|
  hA_taylor : ∀ r s x h, 0 < h → h ≤ 1 →
    ‖A s (Function.update x r (x r + h)) - (A s x + h • dA r s x)‖ ≤ M₂ * h ^ 2

/-- A bounded Lipschitz coframe bivector field `E_{rs}(x)` on `[0, 1]⁴`. -/
structure SmoothCoframe4D (𝒜 : Type*) [NormedRing 𝒜] [NormOneClass 𝒜]
    [NormedAlgebra ℝ 𝒜] [CompleteSpace 𝒜] where
  E : Fin 4 → Fin 4 → (Fin 4 → ℝ) → 𝒜
  M_E : ℝ
  K_E : ℝ
  hME : 0 ≤ M_E
  hKE : 0 ≤ K_E
  hE_bound : ∀ r s x, ‖E r s x‖ ≤ M_E
  hE_lip : ∀ r s x y, ‖E r s x - E r s y‖ ≤ K_E * ∑ ν : Fin 4, |x ν - y ν|

/-- Continuum coordinates of a lattice site `x ∈ T4 L`. -/
noncomputable def gridPt (L : ℕ) (x : T4 L) : Fin 4 → ℝ :=
  fun μ => ((x μ).val : ℝ) / (L : ℝ)

/-- Periodic `+1` lattice shift along direction `r ∈ Fin 4` on `T4 L`. -/
def shiftPt {L : ℕ} [NeZero L] (x : T4 L) (r : Fin 4) : T4 L :=
  Function.update x r (x r + 1)

/-- Exact periodicity bridge: for any 1-periodic field `f` on `ℝ⁴`,
    `f (gridPt L (shiftPt x r)) = f (Function.update (gridPt L x) r (gridPt L x r + 1 / L))`. -/
theorem periodic_gridPt_shift {β : Type*} (L : ℕ) [NeZero L]
    (f : (Fin 4 → ℝ) → β)
    (hper : ∀ y r, f (Function.update y r (y r + 1)) = f y)
    (x : T4 L) (r : Fin 4) :
    f (gridPt L (shiftPt x r)) =
      f (Function.update (gridPt L x) r (gridPt L x r + 1 / (L : ℝ))) := by
  have hLpos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr (NeZero.pos L)
  have hLne : (L : ℝ) ≠ 0 := ne_of_gt hLpos
  by_cases hwrap : (x r).val + 1 < L
  · congr 1
    funext μ
    by_cases hμ : μ = r
    · subst hμ
      simp only [gridPt, shiftPt, Function.update_self]
      have hval : (x μ + 1).val = (x μ).val + 1 := by
        rw [Fin.val_add]
        have h1 : (1 : Fin L).val = 1 := by
          change 1 % L = 1
          exact Nat.mod_eq_of_lt (by omega)
        rw [h1, Nat.mod_eq_of_lt hwrap]
      rw [hval]; push_cast; field_simp [hLne]
    · simp only [gridPt, shiftPt, Function.update_of_ne hμ]
  · have hlast : (x r).val + 1 = L := by have := (x r).isLt; omega
    have hzero : (x r + 1).val = 0 := by
      by_cases hL1 : L = 1
      · have hlt : (x r + 1).val < 1 := hL1 ▸ (x r + 1).isLt
        exact Nat.lt_one_iff.mp hlt
      · rw [Fin.val_add]
        have h1' : (1 : Fin L).val = 1 := by
          change 1 % L = 1
          exact Nat.mod_eq_of_lt (by have := NeZero.pos L; omega)
        rw [h1', hlast, Nat.mod_self]
    have hstep_eq :
        Function.update (gridPt L x) r (gridPt L x r + 1 / (L : ℝ)) =
          Function.update (gridPt L (shiftPt x r)) r (gridPt L (shiftPt x r) r + 1) := by
      funext μ
      by_cases hμ : μ = r
      · subst hμ
        simp only [gridPt, shiftPt, Function.update_self, hzero, Nat.cast_zero, zero_div, zero_add]
        have hcast : ((x μ).val : ℝ) + 1 = (L : ℝ) := by exact_mod_cast hlast
        field_simp [hLne]; linarith
      · simp only [gridPt, shiftPt, Function.update_of_ne hμ]
    rw [hstep_eq, hper]

/-- Continuum non-Abelian curvature `F_{rs}(x) = (∂_r A_s - ∂_s A_r) + [A_r, A_s]`. -/
def F_cont (G : SmoothGaugeField4D 𝒜) (r s : Fin 4) (x : Fin 4 → ℝ) : 𝒜 :=
  (G.dA r s x - G.dA s r x) + (G.A r x * G.A s x - G.A s x * G.A r x)

/-- Actual discrete noncommuting exponential link `U_μ(x) = exp((1/L) • A_μ(x/L))`. -/
noncomputable def U_link (G : SmoothGaugeField4D 𝒜) (L : ℕ) (μ : Fin 4) (x : T4 L) : 𝒜 :=
  NormedSpace.exp ((1 / (L : ℝ)) • G.A μ (gridPt L x))

/-- Inverse discrete exponential link `U_μ(x)⁻¹ = exp(-(1/L) • A_μ(x/L))`. -/
noncomputable def U_link_inv (G : SmoothGaugeField4D 𝒜) (L : ℕ) (μ : Fin 4) (x : T4 L) : 𝒜 :=
  NormedSpace.exp (-((1 / (L : ℝ)) • G.A μ (gridPt L x)))

/-- Actual discrete noncommuting exponential plaquette `P_{rs}(x)` on `T4 L`. -/
noncomputable def P_plaq (G : SmoothGaugeField4D 𝒜) (L : ℕ) [NeZero L]
    (r s : Fin 4) (x : T4 L) : 𝒜 :=
  U_link G L r x * U_link G L s (shiftPt x r) *
    U_link_inv G L r (shiftPt x s) * U_link_inv G L s x

/-- Exact inverse discrete exponential plaquette `P_{rs}(x)⁻¹` on `T4 L`. -/
noncomputable def P_plaq_inv (G : SmoothGaugeField4D 𝒜) (L : ℕ) [NeZero L]
    (r s : Fin 4) (x : T4 L) : 𝒜 :=
  U_link G L s x * U_link G L r (shiftPt x s) *
    U_link_inv G L s (shiftPt x r) * U_link_inv G L r x

/-- Actual discrete odd-plaquette curvature `C_{rs,L}(x) = L² · (1/2)(P_{rs}(x) - P_{rs}(x)⁻¹)`. -/
noncomputable def C_odd_lat (G : SmoothGaugeField4D 𝒜) (L : ℕ) [NeZero L]
    (r s : Fin 4) (x : T4 L) : 𝒜 :=
  ((1 / (L : ℝ)) ^ 2)⁻¹ • ((1 / 2 : ℝ) • (P_plaq G L r s x - P_plaq_inv G L r s x))

/-- Pointwise `O(1/L)` convergence of the actual discrete odd plaquette curvature `C_odd_lat`
    to the continuum non-Abelian curvature `F_cont` at every site `x ∈ T4 L` and every `(r, s)`. -/
theorem C_odd_lat_pointwise_error (G : SmoothGaugeField4D 𝒜) (L : ℕ) [NeZero L]
    (r s : Fin 4) (x : T4 L) :
    ‖C_odd_lat G L r s x - F_cont G r s (gridPt L x)‖ ≤
      C_odd_shifted_unif G.M G.M₂ * (1 / (L : ℝ)) := by
  have hLpos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr (NeZero.pos L)
  have hL1 : (1 : ℝ) ≤ (L : ℝ) := by exact_mod_cast (NeZero.pos L)
  have hh0 : (0 : ℝ) < 1 / (L : ℝ) := by positivity
  have hh1 : (1 : ℝ) / (L : ℝ) ≤ 1 := div_le_one_of_le₀ hL1 (le_of_lt hLpos)
  have hsh_s : G.A s (gridPt L (shiftPt x r)) =
      G.A s (Function.update (gridPt L x) r (gridPt L x r + 1 / (L : ℝ))) :=
    periodic_gridPt_shift L (G.A s) (G.hA_periodic s) x r
  have hsh_r : G.A r (gridPt L (shiftPt x s)) =
      G.A r (Function.update (gridPt L x) s (gridPt L x s + 1 / (L : ℝ))) :=
    periodic_gridPt_shift L (G.A r) (G.hA_periodic r) x s
  have hTs : ‖G.A s (gridPt L (shiftPt x r)) -
      (G.A s (gridPt L x) + (1 / (L : ℝ)) • G.dA r s (gridPt L x))‖ ≤ G.M₂ * (1 / (L : ℝ)) ^ 2 := by
    rw [hsh_s]; exact G.hA_taylor r s (gridPt L x) (1 / (L : ℝ)) hh0 hh1
  have hTr : ‖G.A r (gridPt L (shiftPt x s)) -
      (G.A r (gridPt L x) + (1 / (L : ℝ)) • G.dA s r (gridPt L x))‖ ≤ G.M₂ * (1 / (L : ℝ)) ^ 2 := by
    rw [hsh_r]; exact G.hA_taylor s r (gridPt L x) (1 / (L : ℝ)) hh0 hh1
  exact shifted_field_odd_plaquette_uniform
    (G.A r (gridPt L x)) (G.A s (gridPt L x))
    (G.A s (gridPt L (shiftPt x r))) (G.A r (gridPt L (shiftPt x s)))
    (G.dA s r (gridPt L x)) (G.dA r s (gridPt L x))
    G.hM G.hM2 hh0 hh1
    (G.hA_bound r _) (G.hA_bound s _) (G.hdA_bound s r _) (G.hdA_bound r s _) hTs hTr

/-- Uniform norm bound on the continuum curvature `‖F_cont G r s x‖ ≤ 2 M + 2 M²`. -/
theorem norm_F_cont_le (G : SmoothGaugeField4D 𝒜) (r s : Fin 4) (x : Fin 4 → ℝ) :
    ‖F_cont G r s x‖ ≤ 2 * G.M + 2 * G.M ^ 2 := by
  unfold F_cont
  have m1 : ‖G.A r x * G.A s x‖ ≤ G.M ^ 2 := by
    rw [sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul (G.hA_bound r x) (G.hA_bound s x) (norm_nonneg _) G.hM)
  have m2 : ‖G.A s x * G.A r x‖ ≤ G.M ^ 2 := by
    rw [sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul (G.hA_bound s x) (G.hA_bound r x) (norm_nonneg _) G.hM)
  linarith [norm_add_le (G.dA r s x - G.dA s r x) (G.A r x * G.A s x - G.A s x * G.A r x),
            norm_sub_le (G.dA r s x) (G.dA s r x), G.hdA_bound r s x, G.hdA_bound s r x,
            norm_sub_le (G.A r x * G.A s x) (G.A s x * G.A r x)]

/-- Uniform 4D Lipschitz bound on `F_cont G r s`:
    `‖F_cont G r s x - F_cont G r s y‖ ≤ (2 + 4 M) K_A ∑ |x ν - y ν|`. -/
theorem F_cont_lip (G : SmoothGaugeField4D 𝒜) (r s : Fin 4) (x y : Fin 4 → ℝ) :
    ‖F_cont G r s x - F_cont G r s y‖ ≤
      ((2 + 4 * G.M) * G.K_A) * ∑ ν : Fin 4, |x ν - y ν| := by
  unfold F_cont
  set D : ℝ := ∑ ν : Fin 4, |x ν - y ν|
  have hsplit :
      (G.dA r s x - G.dA s r x) + (G.A r x * G.A s x - G.A s x * G.A r x) -
      ((G.dA r s y - G.dA s r y) + (G.A r y * G.A s y - G.A s y * G.A r y)) =
      (G.dA r s x - G.dA r s y) - (G.dA s r x - G.dA s r y) +
      ((G.A r x * G.A s x - G.A r y * G.A s y) - (G.A s x * G.A r x - G.A s y * G.A r y)) := by
    abel
  rw [hsplit]
  have h1 := G.hdA_lip r s x y
  have h2 := G.hdA_lip s r x y
  have hD_nn : 0 ≤ D := Finset.sum_nonneg fun _ _ => abs_nonneg _
  have h3 : ‖G.A r x * G.A s x - G.A r y * G.A s y‖ ≤ 2 * G.M * G.K_A * D := by
    have t := norm_mul2_sub_mul2_le (G.A r x) (G.A s x) (G.A r y) (G.A s y)
    have b1 : ‖G.A r x - G.A r y‖ * ‖G.A s x‖ ≤ (G.K_A * D) * G.M :=
      mul_le_mul (G.hA_lip r x y) (G.hA_bound s x) (norm_nonneg _) (mul_nonneg G.hKA hD_nn)
    have b2 : ‖G.A r y‖ * ‖G.A s x - G.A s y‖ ≤ G.M * (G.K_A * D) :=
      mul_le_mul (G.hA_bound r y) (G.hA_lip s x y) (norm_nonneg _) G.hM
    linarith
  have h4 : ‖G.A s x * G.A r x - G.A s y * G.A r y‖ ≤ 2 * G.M * G.K_A * D := by
    have t := norm_mul2_sub_mul2_le (G.A s x) (G.A r x) (G.A s y) (G.A r y)
    have b1 : ‖G.A s x - G.A s y‖ * ‖G.A r x‖ ≤ (G.K_A * D) * G.M :=
      mul_le_mul (G.hA_lip s x y) (G.hA_bound r x) (norm_nonneg _) (mul_nonneg G.hKA hD_nn)
    have b2 : ‖G.A s y‖ * ‖G.A r x - G.A r y‖ ≤ G.M * (G.K_A * D) :=
      mul_le_mul (G.hA_bound s y) (G.hA_lip r x y) (norm_nonneg _) G.hM
    linarith
  have t1 := norm_add_le ((G.dA r s x - G.dA r s y) - (G.dA s r x - G.dA s r y))
    ((G.A r x * G.A s x - G.A r y * G.A s y) - (G.A s x * G.A r x - G.A s y * G.A r y))
  have t2 := norm_sub_le (G.dA r s x - G.dA r s y) (G.dA s r x - G.dA s r y)
  have t3 := norm_sub_le (G.A r x * G.A s x - G.A r y * G.A s y) (G.A s x * G.A r x - G.A s y * G.A r y)
  linarith

/-- Concrete discrete 4D Palatini-Cartan lattice action density on `T4 L`. -/
noncomputable def palatiniDensityLat (G : SmoothGaugeField4D 𝒜) (E : SmoothCoframe4D 𝒜)
    (τ : 𝒜 →L[ℝ] ℝ) (L : ℕ) [NeZero L] (x : T4 L) : ℝ :=
  ∑ r : Fin 4, ∑ s : Fin 4, τ (E.E r s (gridPt L x) * C_odd_lat G L r s x)

/-- Concrete continuum 4D Palatini-Cartan action density on `[0, 1]⁴`. -/
noncomputable def palatiniDensityCont (G : SmoothGaugeField4D 𝒜) (E : SmoothCoframe4D 𝒜)
    (τ : 𝒜 →L[ℝ] ℝ) (y : Fin 4 → ℝ) : ℝ :=
  ∑ r : Fin 4, ∑ s : Fin 4, τ (E.E r s y * F_cont G r s y)

/-- Concrete discrete 4D Palatini-Cartan lattice action `I^{PC}_L(G, E)`. -/
noncomputable def palatiniActionLat (G : SmoothGaugeField4D 𝒜) (E : SmoothCoframe4D 𝒜)
    (τ : 𝒜 →L[ℝ] ℝ) (L : ℕ) [NeZero L] : ℝ :=
  (1 / (L : ℝ)) ^ 4 * ∑ x : T4 L, palatiniDensityLat G E τ L x

/-- Concrete continuum 4D Palatini-Cartan action `I^{PC}_cont(G, E)`. -/
noncomputable def palatiniActionCont (G : SmoothGaugeField4D 𝒜) (E : SmoothCoframe4D 𝒜)
    (τ : 𝒜 →L[ℝ] ℝ) : ℝ :=
  ∫ x₀ in (0 : ℝ)..1, ∫ x₁ in (0 : ℝ)..1, ∫ x₂ in (0 : ℝ)..1, ∫ x₃ in (0 : ℝ)..1,
    palatiniDensityCont G E τ ![x₀, x₁, x₂, x₃]

/-- **Concrete 4D Noncommuting Palatini-Cartan Continuum Limit (Zero Abstract `hpt`/`hLip`)**:
    For ANY smooth 1-periodic non-Abelian gauge field `G`, ANY bounded Lipschitz coframe
    bivector field `E`, and ANY continuous linear functional `τ : 𝒜 →L[ℝ] ℝ`, there exists
    a uniform constant `C_PC ≥ 0` (independent of `L`) such that for ALL `L ≥ 1`:
    `|palatiniActionLat G E τ L - palatiniActionCont G E τ| ≤ C_PC * (1 / L)`. -/
theorem palatini_cartan_4d_continuum_limit (G : SmoothGaugeField4D 𝒜) (E : SmoothCoframe4D 𝒜)
    (τ : 𝒜 →L[ℝ] ℝ) :
    ∃ C_PC : ℝ, 0 ≤ C_PC ∧ ∀ (L : ℕ) [NeZero L],
      |palatiniActionLat G E τ L - palatiniActionCont G E τ| ≤ C_PC * (1 / (L : ℝ)) := by
  set C_p : ℝ := 16 * ‖τ‖ * E.M_E * C_odd_shifted_unif G.M G.M₂
  set K : ℝ := 16 * ‖τ‖ * (E.K_E * (2 * G.M + 2 * G.M ^ 2) + E.M_E * ((2 + 4 * G.M) * G.K_A))
  have hCp_nn : 0 ≤ C_p := by
    have := C_odd_shifted_unif_nonneg G.hM G.hM2
    have := E.hME
    positivity
  have hK_nn : 0 ≤ K := by
    have := G.hM; have := G.hKA; have := E.hME; have := E.hKE
    positivity
  refine ⟨C_p + 2 * K, by linarith, fun L _ => ?_⟩
  have hLip : ∀ x y : Fin 4 → ℝ,
      |palatiniDensityCont G E τ x - palatiniDensityCont G E τ y| ≤
        K * ∑ ν : Fin 4, |x ν - y ν| := by
    intro x y
    unfold palatiniDensityCont
    set D : ℝ := ∑ ν : Fin 4, |x ν - y ν|
    have hD : 0 ≤ D := Finset.sum_nonneg fun _ _ => abs_nonneg _
    simp_rw [← Finset.sum_sub_distrib]
    calc |∑ r : Fin 4, ∑ s : Fin 4, (τ (E.E r s x * F_cont G r s x) - τ (E.E r s y * F_cont G r s y))|
        ≤ ∑ r : Fin 4, ∑ s : Fin 4, |τ (E.E r s x * F_cont G r s x) - τ (E.E r s y * F_cont G r s y)| :=
          le_trans (Finset.abs_sum_le_sum_abs _ _)
            (Finset.sum_le_sum fun _ _ => Finset.abs_sum_le_sum_abs _ _)
      _ ≤ ∑ _r : Fin 4, ∑ _s : Fin 4,
            (‖τ‖ * (E.K_E * (2 * G.M + 2 * G.M ^ 2) + E.M_E * ((2 + 4 * G.M) * G.K_A)) * D) := by
          refine Finset.sum_le_sum fun r _ => Finset.sum_le_sum fun s _ => ?_
          rw [← map_sub]
          have hτ : |τ (E.E r s x * F_cont G r s x - E.E r s y * F_cont G r s y)| ≤
              ‖τ‖ * ‖E.E r s x * F_cont G r s x - E.E r s y * F_cont G r s y‖ := by
            simpa [Real.norm_eq_abs] using τ.le_opNorm (E.E r s x * F_cont G r s x - E.E r s y * F_cont G r s y)
          have h2 := norm_mul2_sub_mul2_le (E.E r s x) (F_cont G r s x) (E.E r s y) (F_cont G r s y)
          have b1 : ‖E.E r s x - E.E r s y‖ * ‖F_cont G r s x‖ ≤
              (E.K_E * D) * (2 * G.M + 2 * G.M ^ 2) :=
            mul_le_mul (E.hE_lip r s x y) (norm_F_cont_le G r s x) (norm_nonneg _) (mul_nonneg E.hKE hD)
          have b2 : ‖E.E r s y‖ * ‖F_cont G r s x - F_cont G r s y‖ ≤
              E.M_E * (((2 + 4 * G.M) * G.K_A) * D) :=
            mul_le_mul (E.hE_bound r s y) (F_cont_lip G r s x y) (norm_nonneg _) E.hME
          have hmul : ‖τ‖ * ‖E.E r s x * F_cont G r s x - E.E r s y * F_cont G r s y‖ ≤
              ‖τ‖ * (E.K_E * (2 * G.M + 2 * G.M ^ 2) + E.M_E * ((2 + 4 * G.M) * G.K_A)) * D := by
            have hinner : ‖E.E r s x * F_cont G r s x - E.E r s y * F_cont G r s y‖ ≤
                (E.K_E * (2 * G.M + 2 * G.M ^ 2) + E.M_E * ((2 + 4 * G.M) * G.K_A)) * D := by linarith
            calc ‖τ‖ * ‖E.E r s x * F_cont G r s x - E.E r s y * F_cont G r s y‖
                ≤ ‖τ‖ * ((E.K_E * (2 * G.M + 2 * G.M ^ 2) + E.M_E * ((2 + 4 * G.M) * G.K_A)) * D) :=
                  mul_le_mul_of_nonneg_left hinner (norm_nonneg τ)
              _ = ‖τ‖ * (E.K_E * (2 * G.M + 2 * G.M ^ 2) + E.M_E * ((2 + 4 * G.M) * G.K_A)) * D := by ring
          exact le_trans hτ hmul
      _ = K * D := by simp [K]; ring
  have hpt : ∀ x : T4 L,
      |palatiniDensityLat G E τ L x - palatiniDensityCont G E τ (gridPt L x)| ≤
        C_p * (1 / (L : ℝ)) := by
    intro x
    unfold palatiniDensityLat palatiniDensityCont
    simp_rw [← Finset.sum_sub_distrib]
    calc |∑ r : Fin 4, ∑ s : Fin 4,
            (τ (E.E r s (gridPt L x) * C_odd_lat G L r s x) -
             τ (E.E r s (gridPt L x) * F_cont G r s (gridPt L x)))|
        ≤ ∑ r : Fin 4, ∑ s : Fin 4,
            |τ (E.E r s (gridPt L x) * C_odd_lat G L r s x) -
             τ (E.E r s (gridPt L x) * F_cont G r s (gridPt L x))| :=
          le_trans (Finset.abs_sum_le_sum_abs _ _)
            (Finset.sum_le_sum fun _ _ => Finset.abs_sum_le_sum_abs _ _)
      _ ≤ ∑ _r : Fin 4, ∑ _s : Fin 4,
            (‖τ‖ * E.M_E * (C_odd_shifted_unif G.M G.M₂ * (1 / (L : ℝ)))) := by
          refine Finset.sum_le_sum fun r _ => Finset.sum_le_sum fun s _ => ?_
          rw [← map_sub, ← mul_sub]
          have hτ : |τ (E.E r s (gridPt L x) * (C_odd_lat G L r s x - F_cont G r s (gridPt L x)))| ≤
              ‖τ‖ * ‖E.E r s (gridPt L x) * (C_odd_lat G L r s x - F_cont G r s (gridPt L x))‖ := by
            simpa [Real.norm_eq_abs] using τ.le_opNorm _
          have hprod : ‖E.E r s (gridPt L x) * (C_odd_lat G L r s x - F_cont G r s (gridPt L x))‖ ≤
              E.M_E * (C_odd_shifted_unif G.M G.M₂ * (1 / (L : ℝ))) :=
            le_trans (norm_mul_le _ _)
              (mul_le_mul (E.hE_bound r s _) (C_odd_lat_pointwise_error G L r s x) (norm_nonneg _) E.hME)
          calc _ ≤ ‖τ‖ * (E.M_E * (C_odd_shifted_unif G.M G.M₂ * (1 / (L : ℝ)))) :=
                le_trans hτ (mul_le_mul_of_nonneg_left hprod (norm_nonneg τ))
            _ = ‖τ‖ * E.M_E * (C_odd_shifted_unif G.M G.M₂ * (1 / (L : ℝ))) := by ring
      _ = C_p * (1 / (L : ℝ)) := by simp [C_p]; ring
  exact discrete_action_continuum_error_eq20 L (palatiniDensityLat G E τ L)
    (palatiniDensityCont G E τ) hK_nn hLip hpt

/-- Concrete discrete 4D Yang-Mills lattice action density on `T4 L`. -/
noncomputable def yangMillsDensityLat (G : SmoothGaugeField4D 𝒜)
    (τ : 𝒜 →L[ℝ] ℝ) (L : ℕ) [NeZero L] (x : T4 L) : ℝ :=
  ∑ r : Fin 4, ∑ s : Fin 4, τ (C_odd_lat G L r s x * C_odd_lat G L r s x)

/-- Concrete continuum 4D Yang-Mills action density on `[0, 1]⁴`. -/
noncomputable def yangMillsDensityCont (G : SmoothGaugeField4D 𝒜)
    (τ : 𝒜 →L[ℝ] ℝ) (y : Fin 4 → ℝ) : ℝ :=
  ∑ r : Fin 4, ∑ s : Fin 4, τ (F_cont G r s y * F_cont G r s y)

/-- Concrete discrete 4D Yang-Mills lattice action `I^{YM}_L(G)`. -/
noncomputable def yangMillsActionLat (G : SmoothGaugeField4D 𝒜)
    (τ : 𝒜 →L[ℝ] ℝ) (L : ℕ) [NeZero L] : ℝ :=
  (1 / (L : ℝ)) ^ 4 * ∑ x : T4 L, yangMillsDensityLat G τ L x

/-- Concrete continuum 4D Yang-Mills action `I^{YM}_cont(G)`. -/
noncomputable def yangMillsActionCont (G : SmoothGaugeField4D 𝒜)
    (τ : 𝒜 →L[ℝ] ℝ) : ℝ :=
  ∫ x₀ in (0 : ℝ)..1, ∫ x₁ in (0 : ℝ)..1, ∫ x₂ in (0 : ℝ)..1, ∫ x₃ in (0 : ℝ)..1,
    yangMillsDensityCont G τ ![x₀, x₁, x₂, x₃]

/-- **Concrete 4D Noncommuting Yang-Mills Continuum Limit (Zero Abstract `hpt`/`hLip`)**:
    For ANY smooth 1-periodic non-Abelian gauge field `G` and ANY continuous linear functional
    `τ : 𝒜 →L[ℝ] ℝ`, there exists a uniform constant `C_YM ≥ 0` (independent of `L`) such that
    for ALL `L ≥ 1`: `|yangMillsActionLat G τ L - yangMillsActionCont G τ| ≤ C_YM * (1 / L)`. -/
theorem yang_mills_4d_continuum_limit (G : SmoothGaugeField4D 𝒜) (τ : 𝒜 →L[ℝ] ℝ) :
    ∃ C_YM : ℝ, 0 ≤ C_YM ∧ ∀ (L : ℕ) [NeZero L],
      |yangMillsActionLat G τ L - yangMillsActionCont G τ| ≤ C_YM * (1 / (L : ℝ)) := by
  set M_F : ℝ := 2 * G.M + 2 * G.M ^ 2
  set C_od : ℝ := C_odd_shifted_unif G.M G.M₂
  have hMF : 0 ≤ M_F := by have := G.hM; positivity
  have hCod : 0 ≤ C_od := C_odd_shifted_unif_nonneg G.hM G.hM2
  set C_p : ℝ := 16 * ‖τ‖ * (2 * M_F + C_od) * C_od
  set K : ℝ := 16 * ‖τ‖ * (2 * M_F * ((2 + 4 * G.M) * G.K_A))
  have hCp_nn : 0 ≤ C_p := by positivity
  have hK_nn : 0 ≤ K := by have := G.hM; have := G.hKA; positivity
  refine ⟨C_p + 2 * K, by linarith, fun L _ => ?_⟩
  have hLpos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr (NeZero.pos L)
  have hL1 : (1 : ℝ) ≤ (L : ℝ) := by exact_mod_cast (NeZero.pos L)
  have hh1 : (1 : ℝ) / (L : ℝ) ≤ 1 := div_le_one_of_le₀ hL1 (le_of_lt hLpos)
  have hLip : ∀ x y : Fin 4 → ℝ,
      |yangMillsDensityCont G τ x - yangMillsDensityCont G τ y| ≤
        K * ∑ ν : Fin 4, |x ν - y ν| := by
    intro x y
    unfold yangMillsDensityCont
    set D : ℝ := ∑ ν : Fin 4, |x ν - y ν|
    simp_rw [← Finset.sum_sub_distrib]
    calc |∑ r : Fin 4, ∑ s : Fin 4, (τ (F_cont G r s x * F_cont G r s x) - τ (F_cont G r s y * F_cont G r s y))|
        ≤ ∑ r : Fin 4, ∑ s : Fin 4, |τ (F_cont G r s x * F_cont G r s x) - τ (F_cont G r s y * F_cont G r s y)| :=
          le_trans (Finset.abs_sum_le_sum_abs _ _)
            (Finset.sum_le_sum fun _ _ => Finset.abs_sum_le_sum_abs _ _)
      _ ≤ ∑ _r : Fin 4, ∑ _s : Fin 4, (‖τ‖ * (2 * M_F * ((2 + 4 * G.M) * G.K_A)) * D) := by
          refine Finset.sum_le_sum fun r _ => Finset.sum_le_sum fun s _ => ?_
          rw [← map_sub]
          have hτ : |τ (F_cont G r s x * F_cont G r s x - F_cont G r s y * F_cont G r s y)| ≤
              ‖τ‖ * ‖F_cont G r s x * F_cont G r s x - F_cont G r s y * F_cont G r s y‖ := by
            simpa [Real.norm_eq_abs] using τ.le_opNorm (F_cont G r s x * F_cont G r s x - F_cont G r s y * F_cont G r s y)
          have h2 := norm_mul2_sub_mul2_le (F_cont G r s x) (F_cont G r s x) (F_cont G r s y) (F_cont G r s y)
          have hF_lip := F_cont_lip G r s x y
          have hD : 0 ≤ D := Finset.sum_nonneg fun _ _ => abs_nonneg _
          have b1 : ‖F_cont G r s x - F_cont G r s y‖ * ‖F_cont G r s x‖ ≤
              (((2 + 4 * G.M) * G.K_A) * D) * M_F :=
            mul_le_mul hF_lip (norm_F_cont_le G r s x) (norm_nonneg _)
              (mul_nonneg (mul_nonneg (by linarith [G.hM]) G.hKA) hD)
          have b2 : ‖F_cont G r s y‖ * ‖F_cont G r s x - F_cont G r s y‖ ≤
              M_F * (((2 + 4 * G.M) * G.K_A) * D) :=
            mul_le_mul (norm_F_cont_le G r s y) hF_lip (norm_nonneg _) hMF
          have hinner : ‖F_cont G r s x * F_cont G r s x - F_cont G r s y * F_cont G r s y‖ ≤
              2 * M_F * ((2 + 4 * G.M) * G.K_A) * D := by linarith
          calc _ ≤ ‖τ‖ * (2 * M_F * ((2 + 4 * G.M) * G.K_A) * D) :=
                le_trans hτ (mul_le_mul_of_nonneg_left hinner (norm_nonneg τ))
            _ = ‖τ‖ * (2 * M_F * ((2 + 4 * G.M) * G.K_A)) * D := by ring
      _ = K * D := by simp [K]; ring
  have hpt : ∀ x : T4 L,
      |yangMillsDensityLat G τ L x - yangMillsDensityCont G τ (gridPt L x)| ≤
        C_p * (1 / (L : ℝ)) := by
    intro x
    unfold yangMillsDensityLat yangMillsDensityCont
    simp_rw [← Finset.sum_sub_distrib]
    calc |∑ r : Fin 4, ∑ s : Fin 4,
            (τ (C_odd_lat G L r s x * C_odd_lat G L r s x) -
             τ (F_cont G r s (gridPt L x) * F_cont G r s (gridPt L x)))|
        ≤ ∑ r : Fin 4, ∑ s : Fin 4,
            |τ (C_odd_lat G L r s x * C_odd_lat G L r s x) -
             τ (F_cont G r s (gridPt L x) * F_cont G r s (gridPt L x))| :=
          le_trans (Finset.abs_sum_le_sum_abs _ _)
            (Finset.sum_le_sum fun _ _ => Finset.abs_sum_le_sum_abs _ _)
      _ ≤ ∑ _r : Fin 4, ∑ _s : Fin 4, (‖τ‖ * ((2 * M_F + C_od) * C_od * (1 / (L : ℝ)))) := by
          refine Finset.sum_le_sum fun r _ => Finset.sum_le_sum fun s _ => ?_
          rw [← map_sub]
          have hτ : |τ (C_odd_lat G L r s x * C_odd_lat G L r s x -
              F_cont G r s (gridPt L x) * F_cont G r s (gridPt L x))| ≤
              ‖τ‖ * ‖C_odd_lat G L r s x * C_odd_lat G L r s x -
                F_cont G r s (gridPt L x) * F_cont G r s (gridPt L x)‖ := by
            simpa [Real.norm_eq_abs] using τ.le_opNorm (C_odd_lat G L r s x * C_odd_lat G L r s x -
              F_cont G r s (gridPt L x) * F_cont G r s (gridPt L x))
          have herr := C_odd_lat_pointwise_error G L r s x
          have hF_b : ‖F_cont G r s (gridPt L x)‖ ≤ M_F := norm_F_cont_le G r s _
          have hC_b : ‖C_odd_lat G L r s x‖ ≤ M_F + C_od := by
            have hrew : C_odd_lat G L r s x =
                F_cont G r s (gridPt L x) + (C_odd_lat G L r s x - F_cont G r s (gridPt L x)) := by abel
            rw [hrew]
            have h1 : C_od * (1 / (L : ℝ)) ≤ C_od := by
              calc C_od * (1 / (L : ℝ)) ≤ C_od * 1 := mul_le_mul_of_nonneg_left hh1 hCod
                _ = C_od := mul_one _
            linarith [norm_add_le (F_cont G r s (gridPt L x)) (C_odd_lat G L r s x - F_cont G r s (gridPt L x))]
          have h2 := norm_mul2_sub_mul2_le (C_odd_lat G L r s x) (C_odd_lat G L r s x)
            (F_cont G r s (gridPt L x)) (F_cont G r s (gridPt L x))
          have b1 : ‖C_odd_lat G L r s x - F_cont G r s (gridPt L x)‖ * ‖C_odd_lat G L r s x‖ ≤
              (C_od * (1 / (L : ℝ))) * (M_F + C_od) :=
            mul_le_mul herr hC_b (norm_nonneg _) (by positivity)
          have b2 : ‖F_cont G r s (gridPt L x)‖ * ‖C_odd_lat G L r s x - F_cont G r s (gridPt L x)‖ ≤
              M_F * (C_od * (1 / (L : ℝ))) :=
            mul_le_mul hF_b herr (norm_nonneg _) hMF
          have hinner : ‖C_odd_lat G L r s x * C_odd_lat G L r s x -
              F_cont G r s (gridPt L x) * F_cont G r s (gridPt L x)‖ ≤
              (2 * M_F + C_od) * C_od * (1 / (L : ℝ)) := by linarith
          exact le_trans hτ (mul_le_mul_of_nonneg_left hinner (norm_nonneg τ))
      _ = C_p * (1 / (L : ℝ)) := by simp [C_p]; ring
  exact discrete_action_continuum_error_eq20 L (yangMillsDensityLat G τ L)
    (yangMillsDensityCont G τ) hK_nn hLip hpt

end Concrete4DActions

/-! ## Part 4: Zero-Abstract-`hsmooth` End-to-End Concrete Palatini-Cartan `probe_law` Theorem -/

section ConcreteEndToEnd

set_option linter.unusedSectionVars false

variable {𝒜 : Type*} [NormedRing 𝒜] [NormOneClass 𝒜] [NormedAlgebra ℝ 𝒜] [CompleteSpace 𝒜]

/-- **Concrete End-to-End Palatini-Cartan `probe_law` `O(h^{2/3})` Theorem**:
    Eliminates all abstract smooth-limit hypotheses (`hsmooth`, `hpt`, `hLip`):
    for ANY pair of smooth 1-periodic non-Abelian gauge-coframe fields `(G_p, E_p)`, `(G_m, E_m)`
    and ANY continuous linear functional `τ : 𝒜 →L[ℝ] ℝ`, there exists a uniform constant
    `C_sm ≥ 0` (independent of `L` and `r`) such that on the optimal schedule `1 / L = r³`,
    any rough discrete actions `Ip_A, Im_A` within `C_r (e / r³ + r³)` of the actual
    noncommuting exponential Palatini-Cartan lattice actions reconstruct `DI_g` with rate `O(r²) = O(h^{2/3})`. -/
theorem probe_law_concrete_palatini_end_to_end
    (G_p G_m : SmoothGaugeField4D 𝒜) (E_p E_m : SmoothCoframe4D 𝒜) (τ : 𝒜 →L[ℝ] ℝ) :
    ∃ C_sm : ℝ, 0 ≤ C_sm ∧
      ∀ (L : ℕ) [NeZero L] {r C_r C_sec M e_p e_m Ip_A Im_A DI_g : ℝ},
        0 < r → (1 : ℝ) / (L : ℝ) = r ^ 3 →
        0 ≤ C_r → 0 ≤ e_p → 0 ≤ e_m →
        e_p ≤ M * (r ^ 3) ^ 2 → e_m ≤ M * (r ^ 3) ^ 2 →
        |Ip_A - palatiniActionLat G_p E_p τ L| ≤ C_r * (e_p / r ^ 3 + r ^ 3) →
        |Im_A - palatiniActionLat G_m E_m τ L| ≤ C_r * (e_m / r ^ 3 + r ^ 3) →
        |(palatiniActionCont G_p E_p τ - palatiniActionCont G_m E_m τ) / (2 * r) - DI_g| ≤
          C_sec * r ^ 2 →
        |(Ip_A - Im_A) / (2 * r) - DI_g| ≤
          ((C_sm + C_r) * (1 + M) + C_sec) * r ^ 2 := by
  obtain ⟨Cp, hCp, hlim_p⟩ := palatini_cartan_4d_continuum_limit G_p E_p τ
  obtain ⟨Cm, hCm, hlim_m⟩ := palatini_cartan_4d_continuum_limit G_m E_m τ
  refine ⟨max Cp Cm, le_trans hCp (le_max_left _ _), ?_⟩
  intro L _ r C_r C_sec M e_p e_m Ip_A Im_A DI_g hr hsched hCr hep0 hem0 hep hem hrough_p hrough_m hsec
  have hs_p : |palatiniActionLat G_p E_p τ L - palatiniActionCont G_p E_p τ| ≤ max Cp Cm * r ^ 3 := by
    have h1 := hlim_p L
    rw [hsched] at h1
    exact le_trans h1 (mul_le_mul_of_nonneg_right (le_max_left _ _) (by positivity))
  have hs_m : |palatiniActionLat G_m E_m τ L - palatiniActionCont G_m E_m τ| ≤ max Cp Cm * r ^ 3 := by
    have h1 := hlim_m L
    rw [hsched] at h1
    exact le_trans h1 (mul_le_mul_of_nonneg_right (le_max_right _ _) (by positivity))
  exact probe_law_end_to_end_optimal_rate hr (le_trans hCp (le_max_left _ _)) hCr hep0 hem0
    hep hem hrough_p hrough_m hs_p hs_m hsec

end ConcreteEndToEnd

end D0.GRClosure.ProbeLawConcreteActionLimit
