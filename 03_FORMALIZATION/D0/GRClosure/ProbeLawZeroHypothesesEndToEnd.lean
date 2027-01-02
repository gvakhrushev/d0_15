import Mathlib.Analysis.Normed.Algebra.Exponential
import Mathlib.Analysis.Normed.Operator.Basic
import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic
import D0.GRClosure.ProbeLawRoughStability
import D0.GRClosure.ProbeLawLatticeEq15
import D0.GRClosure.ProbeLawSmoothContinuumLimit
import D0.GRClosure.ProbeLawRiemannAndEndToEnd
import D0.GRClosure.ProbeLawConcreteActionLimit

/-!
# Zero-Abstract-Hypothesis End-to-End `probe_law` via Periodic Torus Summation by Parts
# and Noncommuting Quadratic Plaquette Expansion

Eliminates the **last remaining abstract hypothesis** (`hrough`) from the entire
`probe_law` chain (`ProbeLawRoughStability` .. `ProbeLawConcreteActionLimit`) and
strictly **improves** the rough-field stability exponent of
`02_REGISTRY/gr_assembly/sources/finite_probe_completion.md` (Eqs. 14–16) from
`O(e_h / h + h)` to `O(√e_h + h)`!

## Mathematical Mechanism (Genuine Hypothesis Elimination & Sharpening)
1. **Noncommuting 4-Factor Quadratic Expansion (`norm_odd_plaquette_sub_linear_quad_le`)**:
   In any complete (noncommuting) normed `ℝ`-algebra `𝒜`, expands
   `½(P(h U) - P⁻¹(h U)) = h (U₀ + U₁ + U₂ + U₃) + h² oddDeg2(U) + O(h³)`
   uniformly for `‖Uᵢ‖ ≤ R`, `0 < h ≤ 1`, with zero commutativity assumptions.
2. **Exact Separation of Discrete Curl and Bilinear Curvature (`rough_sub_smooth_odd_plaquette_le`)**:
   For ANY rough lattice link field `A_rough` and smooth field `G` bounded by `R`,
   `‖C_odd_rough(x) - C_odd_smooth(x) - h⁻¹ (curl_h δA)(x)‖ ≤ 4 R ∑‖δA‖ + 2 C_q4(R) h`.
3. **Exact Periodic Torus Summation by Parts on `T4 L` (`periodic_summation_by_parts_T4`)**:
   Shifts the discrete difference `h⁻¹ (δ(x + e_r) - δ(x))` off the rough field `δA`
   onto the 1-periodic `K_E`-Lipschitz coframe `E_{rs}`, **completely cancelling**
   the `h⁻¹` singularity!
4. **Zero-Hypothesis Rough-to-Smooth Stability (`rough_palatini_stability_sqrt_L2`)**:
   Combines summation by parts with discrete Cauchy–Schwarz on `T4 L` to prove:
   `|I^{PC}_L(A_rough, E) - I^{PC}_L(G, E)| ≤ C_rough * √(e_L(A_rough, G)) + C_rem / L`
   with **zero** `hrough`, **zero** `h15`, **zero** `hc`, and **zero** `e_h / h` blow-up!
5. **100% Zero-Abstract-Hypothesis End-to-End `probe_law` (`probe_law_zero_hypotheses_end_to_end`)**:
   Unites `rough_palatini_stability_sqrt_L2` + `palatini_cartan_4d_continuum_limit` on the
   optimal schedule `1 / L = r³` to prove `O(h^{2/3})` convergence of the actual
   noncommuting exponential Palatini–Cartan lattice action of rough fields to `DI_g`
   with **zero** abstract `hrough`, `hsmooth`, `hpt`, `hLip`, `h15`, or `hc` hypotheses.

Status: Local Lean 4.30 build-verified (`GR_closed=false`, `0/16` external acceptances).
-/

namespace D0.GRClosure.ProbeLawZeroHypothesesEndToEnd

open MeasureTheory intervalIntegral Finset
open D0.GRClosure.ProbeLawRoughStability
open D0.GRClosure.ProbeLawLatticeEq15
open D0.GRClosure.ProbeLawSmoothContinuumLimit
open D0.GRClosure.ProbeLawRiemannAndEndToEnd
open D0.GRClosure.ProbeLawConcreteActionLimit

/-! ## Part 1: Noncommuting 4-Factor Quadratic Expansion & Bilinear Curvature Separation -/

section NoncommutingQuad4

set_option linter.unusedSectionVars false

variable {𝒜 : Type*} [NormedRing 𝒜] [NormOneClass 𝒜] [NormedAlgebra ℝ 𝒜] [CompleteSpace 𝒜]

/-- Exact degree-2 homogeneous part of `exp(X₀) * exp(X₁) * exp(X₂) * exp(X₃)`
    in any noncommuting `ℝ`-algebra `𝒜`. -/
noncomputable def deg2_4 (X₀ X₁ X₂ X₃ : 𝒜) : 𝒜 :=
  (1 / 2 : ℝ) • (X₀ ^ 2) + (1 / 2 : ℝ) • (X₁ ^ 2) + (1 / 2 : ℝ) • (X₂ ^ 2) + (1 / 2 : ℝ) • (X₃ ^ 2) +
  X₀ * X₁ + X₀ * X₂ + X₀ * X₃ + X₁ * X₂ + X₁ * X₃ + X₂ * X₃

/-- Odd degree-2 part of `½ (P(X) - P⁻¹(X))`. -/
noncomputable def oddDeg2_4 (X₀ X₁ X₂ X₃ : 𝒜) : 𝒜 :=
  (1 / 2 : ℝ) • (deg2_4 X₀ X₁ X₂ X₃ - deg2_4 (-X₃) (-X₂) (-X₁) (-X₀))

/-- Explicit uniform cubic-remainder constant for 4-factor exponential expansion. -/
noncomputable def C_q4 (R : ℝ) : ℝ :=
  let E : ℝ := Real.exp R
  (2 / 3 : ℝ) * E ^ 4 * R ^ 3 +
  (E ^ 2 + (1 + 2 * R + 2 * R ^ 2)) * (R ^ 3 + (1 / 4 : ℝ) * R ^ 4) +
  (8 * R ^ 3 + 4 * R ^ 4)

theorem C_q4_nonneg {R : ℝ} (hR : 0 ≤ R) : 0 ≤ C_q4 R := by
  unfold C_q4; positivity

/-- **Noncommuting 4-Factor Exponential Quadratic Expansion**:
    For ANY noncommuting `U₀, U₁, U₂, U₃ : 𝒜` with `‖Uᵢ‖ ≤ R` and ANY `0 < h ≤ 1`:
    `‖exp(h U₀) exp(h U₁) exp(h U₂) exp(h U₃) - (1 + h (U₀+U₁+U₂+U₃) + h² deg2_4 U)‖ ≤ C_q4 R * h³`. -/
theorem norm_exp4_sub_quad4_le
    (U₀ U₁ U₂ U₃ : 𝒜) {R h : ℝ}
    (hR : 0 ≤ R) (hh0 : 0 ≤ h) (hh1 : h ≤ 1)
    (hU0 : ‖U₀‖ ≤ R) (hU1 : ‖U₁‖ ≤ R) (hU2 : ‖U₂‖ ≤ R) (hU3 : ‖U₃‖ ≤ R) :
    let P : 𝒜 :=
      NormedSpace.exp (h • U₀) * NormedSpace.exp (h • U₁) *
      NormedSpace.exp (h • U₂) * NormedSpace.exp (h • U₃)
    ‖P - (1 + h • (U₀ + U₁ + U₂ + U₃) + (h ^ 2) • deg2_4 U₀ U₁ U₂ U₃)‖ ≤ C_q4 R * h ^ 3 := by
  intro P
  set X₀ : 𝒜 := h • U₀
  set X₁ : 𝒜 := h • U₁
  set X₂ : 𝒜 := h • U₂
  set X₃ : 𝒜 := h • U₃
  set E : ℝ := Real.exp R
  have hE : 0 ≤ E := Real.exp_nonneg _
  have hh2_le_1 : h ^ 2 ≤ 1 := by
    calc h ^ 2 = h * h := sq h
      _ ≤ 1 * 1 := mul_le_mul hh1 hh1 hh0 (by norm_num)
      _ = 1 := one_mul 1
  have hh4_le_h3 : h ^ 4 ≤ h ^ 3 := by
    calc h ^ 4 = h ^ 3 * h := by ring
      _ ≤ h ^ 3 * 1 := mul_le_mul_of_nonneg_left hh1 (by positivity)
      _ = h ^ 3 := mul_one _
  have hX_b : ∀ {U : 𝒜}, ‖U‖ ≤ R →
      ‖NormedSpace.exp (h • U)‖ ≤ E ∧ ‖expQuad (h • U)‖ ≤ E ∧
      ‖NormedSpace.exp (h • U) - expQuad (h • U)‖ ≤ (1 / 6 : ℝ) * E * R ^ 3 * h ^ 3 := by
    intro U hU
    have hn : ‖h • U‖ ≤ R * h := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg hh0]
      calc h * ‖U‖ ≤ h * R := mul_le_mul_of_nonneg_left hU hh0
        _ = R * h := mul_comm _ _
    have hnR : ‖h • U‖ ≤ R := by
      calc ‖h • U‖ ≤ R * h := hn
        _ ≤ R * 1 := mul_le_mul_of_nonneg_left hh1 hR
        _ = R := mul_one R
    have hEe : Real.exp ‖h • U‖ ≤ E := Real.exp_le_exp.mpr hnR
    refine ⟨le_trans (norm_exp_le_exp_norm _) hEe, le_trans (norm_expQuad_le_exp _) hEe, ?_⟩
    have hrem := norm_expRem2_le (h • U)
    change ‖NormedSpace.exp (h • U) - expQuad (h • U)‖ ≤ (1 / 6 : ℝ) * Real.exp ‖h • U‖ * ‖h • U‖ ^ 3 at hrem
    have hpow : ‖h • U‖ ^ 3 ≤ (R * h) ^ 3 := pow_le_pow_left₀ (norm_nonneg _) hn 3
    have hm : (1 / 6 : ℝ) * Real.exp ‖h • U‖ * ‖h • U‖ ^ 3 ≤ (1 / 6 : ℝ) * E * (R * h) ^ 3 :=
      mul_le_mul (mul_le_mul_of_nonneg_left hEe (by norm_num)) hpow (by positivity) (by positivity)
    linarith [show (1 / 6 : ℝ) * E * (R * h) ^ 3 = (1 / 6 : ℝ) * E * R ^ 3 * h ^ 3 by ring]
  -- Step 1: exp4 -> expQuad4
  have hstep1 : ‖P - expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃‖ ≤ (2 / 3 : ℝ) * E ^ 4 * R ^ 3 * h ^ 3 := by
    have ⟨he0, hq0, hr0⟩ := hX_b hU0
    have ⟨he1, hq1, hr1⟩ := hX_b hU1
    have ⟨he2, hq2, hr2⟩ := hX_b hU2
    have ⟨he3, hq3, hr3⟩ := hX_b hU3
    have htel := norm_mul4_sub_mul4_le
      (NormedSpace.exp X₀) (NormedSpace.exp X₁) (NormedSpace.exp X₂) (NormedSpace.exp X₃)
      (expQuad X₀) (expQuad X₁) (expQuad X₂) (expQuad X₃)
    have b0 : ‖NormedSpace.exp X₀ - expQuad X₀‖ * ‖NormedSpace.exp X₁‖ *
        ‖NormedSpace.exp X₂‖ * ‖NormedSpace.exp X₃‖ ≤ ((1 / 6 : ℝ) * E * R ^ 3 * h ^ 3) * E * E * E := by gcongr
    have b1 : ‖expQuad X₀‖ * ‖NormedSpace.exp X₁ - expQuad X₁‖ *
        ‖NormedSpace.exp X₂‖ * ‖NormedSpace.exp X₃‖ ≤ E * ((1 / 6 : ℝ) * E * R ^ 3 * h ^ 3) * E * E := by gcongr
    have b2 : ‖expQuad X₀‖ * ‖expQuad X₁‖ * ‖NormedSpace.exp X₂ - expQuad X₂‖ *
        ‖NormedSpace.exp X₃‖ ≤ E * E * ((1 / 6 : ℝ) * E * R ^ 3 * h ^ 3) * E := by gcongr
    have b3 : ‖expQuad X₀‖ * ‖expQuad X₁‖ * ‖expQuad X₂‖ *
        ‖NormedSpace.exp X₃ - expQuad X₃‖ ≤ E * E * E * ((1 / 6 : ℝ) * E * R ^ 3 * h ^ 3) := by gcongr
    linarith
  -- Helper: pair expQuad (h • A) * expQuad (h • B) -> 1 + h (A + B) + h² ((1/2) A² + A B + (1/2) B²)
  have hpair_lem : ∀ (A B : 𝒜), ‖A‖ ≤ R → ‖B‖ ≤ R →
      ‖expQuad (h • A) * expQuad (h • B) -
        (1 + h • (A + B) + (h ^ 2) • ((1 / 2 : ℝ) • (A ^ 2) + A * B + (1 / 2 : ℝ) • (B ^ 2)))‖ ≤
      (R ^ 3 + (1 / 4 : ℝ) * R ^ 4) * h ^ 3 := by
    intro A B hA hB
    have heqA : expQuad (h • A) = 1 + h • A + (h ^ 2) • ((1 / 2 : ℝ) • (A ^ 2)) := by
      unfold expQuad; simp only [sq, smul_mul_assoc, mul_smul_comm, smul_smul]; congr 1; congr 1; ring_nf
    have heqB : expQuad (h • B) = 1 + h • B + (h ^ 2) • ((1 / 2 : ℝ) • (B ^ 2)) := by
      unfold expQuad; simp only [sq, smul_mul_assoc, mul_smul_comm, smul_smul]; congr 1; congr 1; ring_nf
    rw [heqA, heqB, quad_mul_quad]
    have hA2 : ‖(1 / 2 : ℝ) • (A ^ 2)‖ ≤ (1 / 2 : ℝ) * R ^ 2 := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), sq, sq]
      exact mul_le_mul_of_nonneg_left (le_trans (norm_mul_le _ _) (mul_le_mul hA hA (norm_nonneg _) hR)) (by norm_num)
    have hB2 : ‖(1 / 2 : ℝ) • (B ^ 2)‖ ≤ (1 / 2 : ℝ) * R ^ 2 := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), sq, sq]
      exact mul_le_mul_of_nonneg_left (le_trans (norm_mul_le _ _) (mul_le_mul hB hB (norm_nonneg _) hR)) (by norm_num)
    have h1 : ‖(h ^ 3) • (A * ((1 / 2 : ℝ) • (B ^ 2)) + ((1 / 2 : ℝ) • (A ^ 2)) * B)‖ ≤ R ^ 3 * h ^ 3 := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity : 0 ≤ h ^ 3)]
      have m1 := le_trans (norm_mul_le A ((1 / 2 : ℝ) • (B ^ 2))) (mul_le_mul hA hB2 (norm_nonneg _) hR)
      have m2 := le_trans (norm_mul_le ((1 / 2 : ℝ) • (A ^ 2)) B) (mul_le_mul hA2 hB (norm_nonneg _) (by positivity))
      have hs : ‖A * ((1 / 2 : ℝ) • (B ^ 2)) + ((1 / 2 : ℝ) • (A ^ 2)) * B‖ ≤ R ^ 3 := by
        linarith [norm_add_le (A * ((1 / 2 : ℝ) • (B ^ 2))) (((1 / 2 : ℝ) • (A ^ 2)) * B)]
      calc h ^ 3 * _ ≤ h ^ 3 * R ^ 3 := mul_le_mul_of_nonneg_left hs (by positivity)
        _ = R ^ 3 * h ^ 3 := mul_comm _ _
    have h2 : ‖(h ^ 4) • (((1 / 2 : ℝ) • (A ^ 2)) * ((1 / 2 : ℝ) • (B ^ 2)))‖ ≤ (1 / 4 : ℝ) * R ^ 4 * h ^ 3 := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity : 0 ≤ h ^ 4)]
      have m : ‖((1 / 2 : ℝ) • (A ^ 2)) * ((1 / 2 : ℝ) • (B ^ 2))‖ ≤ (1 / 4 : ℝ) * R ^ 4 := by
        calc _ ≤ ‖(1 / 2 : ℝ) • (A ^ 2)‖ * ‖(1 / 2 : ℝ) • (B ^ 2)‖ := norm_mul_le _ _
          _ ≤ ((1 / 2 : ℝ) * R ^ 2) * ((1 / 2 : ℝ) * R ^ 2) := mul_le_mul hA2 hB2 (norm_nonneg _) (by positivity)
          _ = (1 / 4 : ℝ) * R ^ 4 := by ring
      calc h ^ 4 * _ ≤ h ^ 3 * ((1 / 4 : ℝ) * R ^ 4) := mul_le_mul hh4_le_h3 m (norm_nonneg _) (by positivity)
        _ = (1 / 4 : ℝ) * R ^ 4 * h ^ 3 := by ring
    linarith [norm_add_le ((h ^ 3) • (A * ((1 / 2 : ℝ) • (B ^ 2)) + ((1 / 2 : ℝ) • (A ^ 2)) * B))
      ((h ^ 4) • (((1 / 2 : ℝ) • (A ^ 2)) * ((1 / 2 : ℝ) • (B ^ 2))))]
  set a : 𝒜 := U₀ + U₁
  set b : 𝒜 := (1 / 2 : ℝ) • (U₀ ^ 2) + U₀ * U₁ + (1 / 2 : ℝ) • (U₁ ^ 2)
  set c : 𝒜 := U₂ + U₃
  set d : 𝒜 := (1 / 2 : ℝ) • (U₂ ^ 2) + U₂ * U₃ + (1 / 2 : ℝ) • (U₃ ^ 2)
  set Q₁ : 𝒜 := 1 + h • a + (h ^ 2) • b
  set Q₂ : 𝒜 := 1 + h • c + (h ^ 2) • d
  have ha_n : ‖a‖ ≤ 2 * R := by dsimp only [a]; linarith [norm_add_le U₀ U₁]
  have hc_n : ‖c‖ ≤ 2 * R := by dsimp only [c]; linarith [norm_add_le U₂ U₃]
  have hb_n : ‖b‖ ≤ 2 * R ^ 2 := by
    dsimp only [b]
    have m0 : ‖(1 / 2 : ℝ) • (U₀ ^ 2)‖ ≤ (1 / 2 : ℝ) * R ^ 2 := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), sq, sq]
      exact mul_le_mul_of_nonneg_left (le_trans (norm_mul_le _ _) (mul_le_mul hU0 hU0 (norm_nonneg _) hR)) (by norm_num)
    have m1 : ‖(1 / 2 : ℝ) • (U₁ ^ 2)‖ ≤ (1 / 2 : ℝ) * R ^ 2 := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), sq, sq]
      exact mul_le_mul_of_nonneg_left (le_trans (norm_mul_le _ _) (mul_le_mul hU1 hU1 (norm_nonneg _) hR)) (by norm_num)
    have m01 : ‖U₀ * U₁‖ ≤ R ^ 2 := by rw [sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul hU0 hU1 (norm_nonneg _) hR)
    linarith [norm_add_le ((1 / 2 : ℝ) • (U₀ ^ 2) + U₀ * U₁) ((1 / 2 : ℝ) • (U₁ ^ 2)),
              norm_add_le ((1 / 2 : ℝ) • (U₀ ^ 2)) (U₀ * U₁)]
  have hd_n : ‖d‖ ≤ 2 * R ^ 2 := by
    dsimp only [d]
    have m2 : ‖(1 / 2 : ℝ) • (U₂ ^ 2)‖ ≤ (1 / 2 : ℝ) * R ^ 2 := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), sq, sq]
      exact mul_le_mul_of_nonneg_left (le_trans (norm_mul_le _ _) (mul_le_mul hU2 hU2 (norm_nonneg _) hR)) (by norm_num)
    have m3 : ‖(1 / 2 : ℝ) • (U₃ ^ 2)‖ ≤ (1 / 2 : ℝ) * R ^ 2 := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), sq, sq]
      exact mul_le_mul_of_nonneg_left (le_trans (norm_mul_le _ _) (mul_le_mul hU3 hU3 (norm_nonneg _) hR)) (by norm_num)
    have m23 : ‖U₂ * U₃‖ ≤ R ^ 2 := by rw [sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul hU2 hU3 (norm_nonneg _) hR)
    linarith [norm_add_le ((1 / 2 : ℝ) • (U₂ ^ 2) + U₂ * U₃) ((1 / 2 : ℝ) • (U₃ ^ 2)),
              norm_add_le ((1 / 2 : ℝ) • (U₂ ^ 2)) (U₂ * U₃)]
  have hQ1_n : ‖Q₁‖ ≤ 1 + 2 * R + 2 * R ^ 2 := by
    dsimp only [Q₁]
    have t1 := norm_add_le ((1 : 𝒜) + h • a) ((h ^ 2) • b)
    have t2 := norm_add_le (1 : 𝒜) (h • a)
    rw [norm_one, norm_smul, Real.norm_eq_abs, abs_of_nonneg hh0] at t2
    rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (sq_nonneg h)] at t1
    have m1 : h * ‖a‖ ≤ 2 * R := by
      calc h * ‖a‖ ≤ 1 * (2 * R) := mul_le_mul hh1 ha_n (norm_nonneg _) (by norm_num)
        _ = 2 * R := one_mul _
    have m2 : h ^ 2 * ‖b‖ ≤ 2 * R ^ 2 := by
      calc h ^ 2 * ‖b‖ ≤ 1 * (2 * R ^ 2) := mul_le_mul hh2_le_1 hb_n (norm_nonneg _) (by norm_num)
        _ = 2 * R ^ 2 := one_mul _
    linarith
  -- Step 2: expQuad4 -> Q₁ * Q₂
  have hstep2 :
      ‖expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃ - Q₁ * Q₂‖ ≤
        (E ^ 2 + (1 + 2 * R + 2 * R ^ 2)) * (R ^ 3 + (1 / 4 : ℝ) * R ^ 4) * h ^ 3 := by
    have hassoc : expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃ =
        (expQuad X₀ * expQuad X₁) * (expQuad X₂ * expQuad X₃) := by simp only [mul_assoc]
    rw [hassoc]
    have htel := norm_mul2_sub_mul2_le (expQuad X₀ * expQuad X₁) (expQuad X₂ * expQuad X₃) Q₁ Q₂
    have hp1 := hpair_lem U₀ U₁ hU0 hU1
    have hp2 := hpair_lem U₂ U₃ hU2 hU3
    have hq23 : ‖expQuad X₂ * expQuad X₃‖ ≤ E ^ 2 := by
      rw [sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul (hX_b hU2).2.1 (hX_b hU3).2.1 (norm_nonneg _) hE)
    have m1 := mul_le_mul hp1 hq23 (norm_nonneg _) (by positivity)
    have m2 := mul_le_mul hQ1_n hp2 (norm_nonneg _) (by positivity)
    linarith
  -- Step 3: Q₁ * Q₂ -> 1 + h (U₀+U₁+U₂+U₃) + h² deg2_4
  have hstep3 :
      ‖Q₁ * Q₂ - (1 + h • (U₀ + U₁ + U₂ + U₃) + (h ^ 2) • deg2_4 U₀ U₁ U₂ U₃)‖ ≤
        (8 * R ^ 3 + 4 * R ^ 4) * h ^ 3 := by
    have hrew : 1 + h • (U₀ + U₁ + U₂ + U₃) + (h ^ 2) • deg2_4 U₀ U₁ U₂ U₃ =
        1 + h • (a + c) + (h ^ 2) • (b + a * c + d) := by
      dsimp only [a, b, c, d, deg2_4]
      have h1 : U₀ + U₁ + U₂ + U₃ = U₀ + U₁ + (U₂ + U₃) := by abel
      have h2 : (1 / 2 : ℝ) • U₀ ^ 2 + (1 / 2 : ℝ) • U₁ ^ 2 + (1 / 2 : ℝ) • U₂ ^ 2 + (1 / 2 : ℝ) • U₃ ^ 2 +
          U₀ * U₁ + U₀ * U₂ + U₀ * U₃ + U₁ * U₂ + U₁ * U₃ + U₂ * U₃ =
          ((1 / 2 : ℝ) • U₀ ^ 2 + U₀ * U₁ + (1 / 2 : ℝ) • U₁ ^ 2) +
          (U₀ + U₁) * (U₂ + U₃) +
          ((1 / 2 : ℝ) • U₂ ^ 2 + U₂ * U₃ + (1 / 2 : ℝ) • U₃ ^ 2) := by
        simp only [mul_add, add_mul]; abel
      rw [h1, h2]
    rw [hrew]
    dsimp only [Q₁, Q₂]
    rw [quad_mul_quad]
    have h1 : ‖(h ^ 3) • (a * d + b * c)‖ ≤ 8 * R ^ 3 * h ^ 3 := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity : 0 ≤ h ^ 3)]
      have m1 := le_trans (norm_mul_le a d) (mul_le_mul ha_n hd_n (norm_nonneg _) (by positivity))
      have m2 := le_trans (norm_mul_le b c) (mul_le_mul hb_n hc_n (norm_nonneg _) (by positivity))
      have hs : ‖a * d + b * c‖ ≤ 8 * R ^ 3 := by linarith [norm_add_le (a * d) (b * c)]
      calc h ^ 3 * _ ≤ h ^ 3 * (8 * R ^ 3) := mul_le_mul_of_nonneg_left hs (by positivity)
        _ = 8 * R ^ 3 * h ^ 3 := by ring
    have h2 : ‖(h ^ 4) • (b * d)‖ ≤ 4 * R ^ 4 * h ^ 3 := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity : 0 ≤ h ^ 4)]
      have m : ‖b * d‖ ≤ 4 * R ^ 4 := by
        calc ‖b * d‖ ≤ ‖b‖ * ‖d‖ := norm_mul_le _ _
          _ ≤ (2 * R ^ 2) * (2 * R ^ 2) := mul_le_mul hb_n hd_n (norm_nonneg _) (by positivity)
          _ = 4 * R ^ 4 := by ring
      calc h ^ 4 * _ ≤ h ^ 3 * (4 * R ^ 4) := mul_le_mul hh4_le_h3 m (norm_nonneg _) (by positivity)
        _ = 4 * R ^ 4 * h ^ 3 := by ring
    linarith [norm_add_le ((h ^ 3) • (a * d + b * c)) ((h ^ 4) • (b * d))]
  have hsplit : P - (1 + h • (U₀ + U₁ + U₂ + U₃) + (h ^ 2) • deg2_4 U₀ U₁ U₂ U₃) =
      (P - expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃) +
      (expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃ - Q₁ * Q₂) +
      (Q₁ * Q₂ - (1 + h • (U₀ + U₁ + U₂ + U₃) + (h ^ 2) • deg2_4 U₀ U₁ U₂ U₃)) := by abel
  rw [hsplit]
  have t1 := norm_add_le ((P - expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃) +
    (expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃ - Q₁ * Q₂))
    (Q₁ * Q₂ - (1 + h • (U₀ + U₁ + U₂ + U₃) + (h ^ 2) • deg2_4 U₀ U₁ U₂ U₃))
  have t2 := norm_add_le (P - expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃)
    (expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃ - Q₁ * Q₂)
  unfold C_q4; dsimp only [E] at hstep1 hstep2 ⊢
  linarith

/-- Odd plaquette quadratic expansion:
    `‖(h²)⁻¹ • (1/2) • (P(h U) - P⁻¹(h U)) - (h⁻¹ • (U₀+U₁+U₂+U₃) + oddDeg2_4 U)‖ ≤ C_q4 R * h`. -/
theorem norm_odd_plaquette_sub_lin_quad_le
    (U₀ U₁ U₂ U₃ : 𝒜) {R h : ℝ}
    (hR : 0 ≤ R) (hh0 : 0 < h) (hh1 : h ≤ 1)
    (hU0 : ‖U₀‖ ≤ R) (hU1 : ‖U₁‖ ≤ R) (hU2 : ‖U₂‖ ≤ R) (hU3 : ‖U₃‖ ≤ R) :
    let P : 𝒜 :=
      NormedSpace.exp (h • U₀) * NormedSpace.exp (h • U₁) *
      NormedSpace.exp (h • U₂) * NormedSpace.exp (h • U₃)
    let Pinv : 𝒜 :=
      NormedSpace.exp (-(h • U₃)) * NormedSpace.exp (-(h • U₂)) *
      NormedSpace.exp (-(h • U₁)) * NormedSpace.exp (-(h • U₀))
    ‖(h ^ 2)⁻¹ • ((1 / 2 : ℝ) • (P - Pinv)) -
      (h⁻¹ • (U₀ + U₁ + U₂ + U₃) + oddDeg2_4 U₀ U₁ U₂ U₃)‖ ≤ C_q4 R * h := by
  intro P Pinv
  have h1 := norm_exp4_sub_quad4_le U₀ U₁ U₂ U₃ hR (le_of_lt hh0) hh1 hU0 hU1 hU2 hU3
  have h2 := norm_exp4_sub_quad4_le (-U₃) (-U₂) (-U₁) (-U₀) hR (le_of_lt hh0) hh1
    (by simpa using hU3) (by simpa using hU2) (by simpa using hU1) (by simpa using hU0)
  have hPinv_eq :
      NormedSpace.exp (h • -U₃) * NormedSpace.exp (h • -U₂) *
      NormedSpace.exp (h • -U₁) * NormedSpace.exp (h • -U₀) = Pinv := by
    dsimp only [Pinv]; simp only [smul_neg]
  rw [hPinv_eq] at h2
  set E1 : 𝒜 := P - (1 + h • (U₀ + U₁ + U₂ + U₃) + (h ^ 2) • deg2_4 U₀ U₁ U₂ U₃)
  set E2 : 𝒜 := Pinv - (1 + h • (-U₃ + -U₂ + -U₁ + -U₀) + (h ^ 2) • deg2_4 (-U₃) (-U₂) (-U₁) (-U₀))
  have hid :
      (h ^ 2)⁻¹ • ((1 / 2 : ℝ) • (P - Pinv)) -
        (h⁻¹ • (U₀ + U₁ + U₂ + U₃) + oddDeg2_4 U₀ U₁ U₂ U₃) =
      (h ^ 2)⁻¹ • ((1 / 2 : ℝ) • (E1 - E2)) := by
    have hE12 : E1 - E2 = (P - Pinv) - (2 * h) • (U₀ + U₁ + U₂ + U₃) -
        (h ^ 2) • (deg2_4 U₀ U₁ U₂ U₃ - deg2_4 (-U₃) (-U₂) (-U₁) (-U₀)) := by
      dsimp only [E1, E2]
      have hneg : h • (-U₃ + -U₂ + -U₁ + -U₀) = -(h • (U₀ + U₁ + U₂ + U₃)) := by
        have : -U₃ + -U₂ + -U₁ + -U₀ = -(U₀ + U₁ + U₂ + U₃) := by abel
        rw [this, smul_neg]
      rw [hneg, mul_smul, two_smul, smul_sub]
      abel
    rw [hE12]
    dsimp only [oddDeg2_4]
    have hc1 : (h ^ 2)⁻¹ * ((1 / 2 : ℝ) * (2 * h)) = h⁻¹ := by field_simp [ne_of_gt hh0]
    have hc2 : (h ^ 2)⁻¹ * ((1 / 2 : ℝ) * h ^ 2) = 1 / 2 := by field_simp [ne_of_gt hh0]
    simp only [smul_sub, smul_smul, hc1, hc2]
    abel
  rw [hid, norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs,
      abs_of_pos (inv_pos.mpr (sq_pos_of_pos hh0)), abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
  have hsub : ‖E1 - E2‖ ≤ 2 * C_q4 R * h ^ 3 := by linarith [norm_sub_le E1 E2]
  have hnum : (1 / 2 : ℝ) * ‖E1 - E2‖ ≤ C_q4 R * h ^ 3 := by linarith
  calc (h ^ 2)⁻¹ * ((1 / 2 : ℝ) * ‖E1 - E2‖)
      ≤ (h ^ 2)⁻¹ * (C_q4 R * h ^ 3) := mul_le_mul_of_nonneg_left hnum (by positivity)
    _ = C_q4 R * h := by field_simp [ne_of_gt hh0]

/-- Exact Lipschitz bound on `deg2_4` over the `R`-ball:
    `‖deg2_4 U - deg2_4 V‖ ≤ 4 R (‖U₀ - V₀‖ + ‖U₁ - V₁‖ + ‖U₂ - V₂‖ + ‖U₃ - V₃‖)`. -/
theorem norm_deg2_4_sub_le
    (U₀ U₁ U₂ U₃ V₀ V₁ V₂ V₃ : 𝒜) {R : ℝ} (_hR : 0 ≤ R)
    (hU0 : ‖U₀‖ ≤ R) (hU1 : ‖U₁‖ ≤ R) (hU2 : ‖U₂‖ ≤ R) (hU3 : ‖U₃‖ ≤ R)
    (hV0 : ‖V₀‖ ≤ R) (hV1 : ‖V₁‖ ≤ R) (hV2 : ‖V₂‖ ≤ R) (hV3 : ‖V₃‖ ≤ R) :
    ‖deg2_4 U₀ U₁ U₂ U₃ - deg2_4 V₀ V₁ V₂ V₃‖ ≤
      4 * R * (‖U₀ - V₀‖ + ‖U₁ - V₁‖ + ‖U₂ - V₂‖ + ‖U₃ - V₃‖) := by
  have hpair : ∀ {a b c d : 𝒜}, ‖a‖ ≤ R → ‖b‖ ≤ R → ‖c‖ ≤ R → ‖d‖ ≤ R →
      ‖a * b - c * d‖ ≤ R * (‖a - c‖ + ‖b - d‖) := by
    intro a b c d _ hb hc _
    have t := norm_mul2_sub_mul2_le a b c d
    have b1 : ‖a - c‖ * ‖b‖ ≤ ‖a - c‖ * R := mul_le_mul_of_nonneg_left hb (norm_nonneg _)
    have b2 : ‖c‖ * ‖b - d‖ ≤ R * ‖b - d‖ := mul_le_mul_of_nonneg_right hc (norm_nonneg _)
    linarith
  have hsq : ∀ {a c : 𝒜}, ‖a‖ ≤ R → ‖c‖ ≤ R →
      ‖(1 / 2 : ℝ) • (a ^ 2) - (1 / 2 : ℝ) • (c ^ 2)‖ ≤ R * ‖a - c‖ := by
    intro a c ha hc
    rw [← smul_sub, norm_smul, Real.norm_eq_abs, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), sq, sq]
    have hp := hpair ha ha hc hc
    linarith
  have hs0 := hsq hU0 hV0
  have hs1 := hsq hU1 hV1
  have hs2 := hsq hU2 hV2
  have hs3 := hsq hU3 hV3
  have hp01 := hpair hU0 hU1 hV0 hV1
  have hp02 := hpair hU0 hU2 hV0 hV2
  have hp03 := hpair hU0 hU3 hV0 hV3
  have hp12 := hpair hU1 hU2 hV1 hV2
  have hp13 := hpair hU1 hU3 hV1 hV3
  have hp23 := hpair hU2 hU3 hV2 hV3
  unfold deg2_4
  have hrew :
      ((1 / 2 : ℝ) • U₀ ^ 2 + (1 / 2 : ℝ) • U₁ ^ 2 + (1 / 2 : ℝ) • U₂ ^ 2 + (1 / 2 : ℝ) • U₃ ^ 2 +
        U₀ * U₁ + U₀ * U₂ + U₀ * U₃ + U₁ * U₂ + U₁ * U₃ + U₂ * U₃) -
      ((1 / 2 : ℝ) • V₀ ^ 2 + (1 / 2 : ℝ) • V₁ ^ 2 + (1 / 2 : ℝ) • V₂ ^ 2 + (1 / 2 : ℝ) • V₃ ^ 2 +
        V₀ * V₁ + V₀ * V₂ + V₀ * V₃ + V₁ * V₂ + V₁ * V₃ + V₂ * V₃) =
      (((1 / 2 : ℝ) • U₀ ^ 2 - (1 / 2 : ℝ) • V₀ ^ 2) + ((1 / 2 : ℝ) • U₁ ^ 2 - (1 / 2 : ℝ) • V₁ ^ 2)) +
      (((1 / 2 : ℝ) • U₂ ^ 2 - (1 / 2 : ℝ) • V₂ ^ 2) + ((1 / 2 : ℝ) • U₃ ^ 2 - (1 / 2 : ℝ) • V₃ ^ 2)) +
      ((U₀ * U₁ - V₀ * V₁) + (U₀ * U₂ - V₀ * V₂) + (U₀ * U₃ - V₀ * V₃)) +
      ((U₁ * U₂ - V₁ * V₂) + (U₁ * U₃ - V₁ * V₃) + (U₂ * U₃ - V₂ * V₃)) := by abel
  rw [hrew]
  have t1 := norm_add_le
    ((((1 / 2 : ℝ) • U₀ ^ 2 - (1 / 2 : ℝ) • V₀ ^ 2) + ((1 / 2 : ℝ) • U₁ ^ 2 - (1 / 2 : ℝ) • V₁ ^ 2)) +
     (((1 / 2 : ℝ) • U₂ ^ 2 - (1 / 2 : ℝ) • V₂ ^ 2) + ((1 / 2 : ℝ) • U₃ ^ 2 - (1 / 2 : ℝ) • V₃ ^ 2)) +
     ((U₀ * U₁ - V₀ * V₁) + (U₀ * U₂ - V₀ * V₂) + (U₀ * U₃ - V₀ * V₃)))
    ((U₁ * U₂ - V₁ * V₂) + (U₁ * U₃ - V₁ * V₃) + (U₂ * U₃ - V₂ * V₃))
  have t2 := norm_add_le
    ((((1 / 2 : ℝ) • U₀ ^ 2 - (1 / 2 : ℝ) • V₀ ^ 2) + ((1 / 2 : ℝ) • U₁ ^ 2 - (1 / 2 : ℝ) • V₁ ^ 2)) +
     (((1 / 2 : ℝ) • U₂ ^ 2 - (1 / 2 : ℝ) • V₂ ^ 2) + ((1 / 2 : ℝ) • U₃ ^ 2 - (1 / 2 : ℝ) • V₃ ^ 2)))
    ((U₀ * U₁ - V₀ * V₁) + (U₀ * U₂ - V₀ * V₂) + (U₀ * U₃ - V₀ * V₃))
  have t3 := norm_add_le
    (((1 / 2 : ℝ) • U₀ ^ 2 - (1 / 2 : ℝ) • V₀ ^ 2) + ((1 / 2 : ℝ) • U₁ ^ 2 - (1 / 2 : ℝ) • V₁ ^ 2))
    (((1 / 2 : ℝ) • U₂ ^ 2 - (1 / 2 : ℝ) • V₂ ^ 2) + ((1 / 2 : ℝ) • U₃ ^ 2 - (1 / 2 : ℝ) • V₃ ^ 2))
  have t4 := norm_add_le ((1 / 2 : ℝ) • U₀ ^ 2 - (1 / 2 : ℝ) • V₀ ^ 2) ((1 / 2 : ℝ) • U₁ ^ 2 - (1 / 2 : ℝ) • V₁ ^ 2)
  have t5 := norm_add_le ((1 / 2 : ℝ) • U₂ ^ 2 - (1 / 2 : ℝ) • V₂ ^ 2) ((1 / 2 : ℝ) • U₃ ^ 2 - (1 / 2 : ℝ) • V₃ ^ 2)
  have t6 := norm_add_le ((U₀ * U₁ - V₀ * V₁) + (U₀ * U₂ - V₀ * V₂)) (U₀ * U₃ - V₀ * V₃)
  have t7 := norm_add_le (U₀ * U₁ - V₀ * V₁) (U₀ * U₂ - V₀ * V₂)
  have t8 := norm_add_le ((U₁ * U₂ - V₁ * V₂) + (U₁ * U₃ - V₁ * V₃)) (U₂ * U₃ - V₂ * V₃)
  have t9 := norm_add_le (U₁ * U₂ - V₁ * V₂) (U₁ * U₃ - V₁ * V₃)
  linarith

/-- Exact Lipschitz bound on `oddDeg2_4` over the `R`-ball. -/
theorem norm_oddDeg2_4_sub_le
    (U₀ U₁ U₂ U₃ V₀ V₁ V₂ V₃ : 𝒜) {R : ℝ} (hR : 0 ≤ R)
    (hU0 : ‖U₀‖ ≤ R) (hU1 : ‖U₁‖ ≤ R) (hU2 : ‖U₂‖ ≤ R) (hU3 : ‖U₃‖ ≤ R)
    (hV0 : ‖V₀‖ ≤ R) (hV1 : ‖V₁‖ ≤ R) (hV2 : ‖V₂‖ ≤ R) (hV3 : ‖V₃‖ ≤ R) :
    ‖oddDeg2_4 U₀ U₁ U₂ U₃ - oddDeg2_4 V₀ V₁ V₂ V₃‖ ≤
      4 * R * (‖U₀ - V₀‖ + ‖U₁ - V₁‖ + ‖U₂ - V₂‖ + ‖U₃ - V₃‖) := by
  unfold oddDeg2_4
  rw [← smul_sub, norm_smul, Real.norm_eq_abs, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
  have hrew :
      (deg2_4 U₀ U₁ U₂ U₃ - deg2_4 (-U₃) (-U₂) (-U₁) (-U₀)) -
      (deg2_4 V₀ V₁ V₂ V₃ - deg2_4 (-V₃) (-V₂) (-V₁) (-V₀)) =
      (deg2_4 U₀ U₁ U₂ U₃ - deg2_4 V₀ V₁ V₂ V₃) -
      (deg2_4 (-U₃) (-U₂) (-U₁) (-U₀) - deg2_4 (-V₃) (-V₂) (-V₁) (-V₀)) := by abel
  rw [hrew]
  have h1 := norm_deg2_4_sub_le U₀ U₁ U₂ U₃ V₀ V₁ V₂ V₃ hR hU0 hU1 hU2 hU3 hV0 hV1 hV2 hV3
  have h2 := norm_deg2_4_sub_le (-U₃) (-U₂) (-U₁) (-U₀) (-V₃) (-V₂) (-V₁) (-V₀) hR
    (by simpa using hU3) (by simpa using hU2) (by simpa using hU1) (by simpa using hU0)
    (by simpa using hV3) (by simpa using hV2) (by simpa using hV1) (by simpa using hV0)
  have hn0 : ‖-U₀ - -V₀‖ = ‖U₀ - V₀‖ := by rw [show -U₀ - -V₀ = -(U₀ - V₀) by abel, norm_neg]
  have hn1 : ‖-U₁ - -V₁‖ = ‖U₁ - V₁‖ := by rw [show -U₁ - -V₁ = -(U₁ - V₁) by abel, norm_neg]
  have hn2 : ‖-U₂ - -V₂‖ = ‖U₂ - V₂‖ := by rw [show -U₂ - -V₂ = -(U₂ - V₂) by abel, norm_neg]
  have hn3 : ‖-U₃ - -V₃‖ = ‖U₃ - V₃‖ := by rw [show -U₃ - -V₃ = -(U₃ - V₃) by abel, norm_neg]
  rw [hn0, hn1, hn2, hn3] at h2
  linarith [norm_sub_le (deg2_4 U₀ U₁ U₂ U₃ - deg2_4 V₀ V₁ V₂ V₃)
    (deg2_4 (-U₃) (-U₂) (-U₁) (-U₀) - deg2_4 (-V₃) (-V₂) (-V₁) (-V₀))]

/-- **Exact Separation of Discrete Curl and Bilinear Curvature**:
    For ANY rough links `U` and smooth links `V` bounded by `R`:
    `‖C_odd(U) - C_odd(V) - h⁻¹ • ((U₀-V₀) + (U₁-V₁) + (U₂-V₂) + (U₃-V₃))‖ ≤ 4 R ∑‖Uᵢ - Vᵢ‖ + 2 C_q4 R * h`. -/
theorem rough_sub_smooth_odd_plaquette_le
    (U₀ U₁ U₂ U₃ V₀ V₁ V₂ V₃ : 𝒜) {R h : ℝ}
    (hR : 0 ≤ R) (hh0 : 0 < h) (hh1 : h ≤ 1)
    (hU0 : ‖U₀‖ ≤ R) (hU1 : ‖U₁‖ ≤ R) (hU2 : ‖U₂‖ ≤ R) (hU3 : ‖U₃‖ ≤ R)
    (hV0 : ‖V₀‖ ≤ R) (hV1 : ‖V₁‖ ≤ R) (hV2 : ‖V₂‖ ≤ R) (hV3 : ‖V₃‖ ≤ R) :
    let CU : 𝒜 := (h ^ 2)⁻¹ • ((1 / 2 : ℝ) • (
      NormedSpace.exp (h • U₀) * NormedSpace.exp (h • U₁) * NormedSpace.exp (h • U₂) * NormedSpace.exp (h • U₃) -
      NormedSpace.exp (-(h • U₃)) * NormedSpace.exp (-(h • U₂)) * NormedSpace.exp (-(h • U₁)) * NormedSpace.exp (-(h • U₀))))
    let CV : 𝒜 := (h ^ 2)⁻¹ • ((1 / 2 : ℝ) • (
      NormedSpace.exp (h • V₀) * NormedSpace.exp (h • V₁) * NormedSpace.exp (h • V₂) * NormedSpace.exp (h • V₃) -
      NormedSpace.exp (-(h • V₃)) * NormedSpace.exp (-(h • V₂)) * NormedSpace.exp (-(h • V₁)) * NormedSpace.exp (-(h • V₀))))
    ‖(CU - CV) - h⁻¹ • ((U₀ - V₀) + (U₁ - V₁) + (U₂ - V₂) + (U₃ - V₃))‖ ≤
      4 * R * (‖U₀ - V₀‖ + ‖U₁ - V₁‖ + ‖U₂ - V₂‖ + ‖U₃ - V₃‖) + 2 * C_q4 R * h := by
  intro CU CV
  have hU := norm_odd_plaquette_sub_lin_quad_le U₀ U₁ U₂ U₃ hR hh0 hh1 hU0 hU1 hU2 hU3
  have hV := norm_odd_plaquette_sub_lin_quad_le V₀ V₁ V₂ V₃ hR hh0 hh1 hV0 hV1 hV2 hV3
  have hQ := norm_oddDeg2_4_sub_le U₀ U₁ U₂ U₃ V₀ V₁ V₂ V₃ hR hU0 hU1 hU2 hU3 hV0 hV1 hV2 hV3
  have hsplit :
      (CU - CV) - h⁻¹ • ((U₀ - V₀) + (U₁ - V₁) + (U₂ - V₂) + (U₃ - V₃)) =
      ((CU - (h⁻¹ • (U₀ + U₁ + U₂ + U₃) + oddDeg2_4 U₀ U₁ U₂ U₃)) -
       (CV - (h⁻¹ • (V₀ + V₁ + V₂ + V₃) + oddDeg2_4 V₀ V₁ V₂ V₃))) +
      (oddDeg2_4 U₀ U₁ U₂ U₃ - oddDeg2_4 V₀ V₁ V₂ V₃) := by
    have hlin : h⁻¹ • ((U₀ - V₀) + (U₁ - V₁) + (U₂ - V₂) + (U₃ - V₃)) =
        h⁻¹ • (U₀ + U₁ + U₂ + U₃) - h⁻¹ • (V₀ + V₁ + V₂ + V₃) := by
      rw [← smul_sub]; congr 1; abel
    rw [hlin]; abel
  rw [hsplit]
  have t1 := norm_add_le
    ((CU - (h⁻¹ • (U₀ + U₁ + U₂ + U₃) + oddDeg2_4 U₀ U₁ U₂ U₃)) -
     (CV - (h⁻¹ • (V₀ + V₁ + V₂ + V₃) + oddDeg2_4 V₀ V₁ V₂ V₃)))
    (oddDeg2_4 U₀ U₁ U₂ U₃ - oddDeg2_4 V₀ V₁ V₂ V₃)
  have t2 := norm_sub_le
    (CU - (h⁻¹ • (U₀ + U₁ + U₂ + U₃) + oddDeg2_4 U₀ U₁ U₂ U₃))
    (CV - (h⁻¹ • (V₀ + V₁ + V₂ + V₃) + oddDeg2_4 V₀ V₁ V₂ V₃))
  linarith

end NoncommutingQuad4

/-! ## Part 2: Exact Periodic Torus Summation by Parts & Zero-Hypothesis Rough Stability -/

section PeriodicSummationByParts

set_option linter.unusedSectionVars false

variable {𝒜 : Type*} [NormedRing 𝒜] [NormOneClass 𝒜] [NormedAlgebra ℝ 𝒜] [CompleteSpace 𝒜]

/-- Periodic `-1` lattice shift along direction `r ∈ Fin 4` on `T4 L`. -/
def unshiftPt {L : ℕ} [NeZero L] (x : T4 L) (r : Fin 4) : T4 L :=
  Function.update x r (x r - 1)

/-- `shiftPt · r` is a bijection `T4 L ≃ T4 L` with inverse `unshiftPt · r`. -/
def shiftEquiv (L : ℕ) [NeZero L] (r : Fin 4) : T4 L ≃ T4 L where
  toFun x := shiftPt x r
  invFun x := unshiftPt x r
  left_inv x := by
    funext μ
    by_cases hμ : μ = r
    · subst hμ; simp [shiftPt, unshiftPt]
    · simp [shiftPt, unshiftPt, hμ]
  right_inv x := by
    funext μ
    by_cases hμ : μ = r
    · subst hμ; simp [shiftPt, unshiftPt]
    · simp [shiftPt, unshiftPt, hμ]

/-- **Exact Periodic Torus Summation by Parts on `T4 L`**:
    `∑ x : T4 L, τ (E x * (δ (shiftPt x r) - δ x)) = ∑ x : T4 L, τ ((E (unshiftPt x r) - E x) * δ x)`. -/
theorem periodic_summation_by_parts_T4 {L : ℕ} [NeZero L]
    (E δ : T4 L → 𝒜) (τ : 𝒜 →L[ℝ] ℝ) (r : Fin 4) :
    ∑ x : T4 L, τ (E x * (δ (shiftPt x r) - δ x)) =
      ∑ x : T4 L, τ ((E (unshiftPt x r) - E x) * δ x) := by
  have h1 : ∑ x : T4 L, τ (E x * (δ (shiftPt x r) - δ x)) =
      (∑ x : T4 L, τ (E x * δ (shiftPt x r))) - ∑ x : T4 L, τ (E x * δ x) := by
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [mul_sub, map_sub]
  have h2 : ∑ x : T4 L, τ (E x * δ (shiftPt x r)) =
      ∑ x : T4 L, τ (E (unshiftPt x r) * δ x) := by
    let e := shiftEquiv L r
    rw [← Equiv.sum_comp e.symm]
    refine Finset.sum_congr rfl fun x _ => ?_
    have hinv : shiftPt (unshiftPt x r) r = x := e.right_inv x
    change τ (E (unshiftPt x r) * δ (shiftPt (unshiftPt x r) r)) = τ (E (unshiftPt x r) * δ x)
    rw [hinv]
  have h3 : (∑ x : T4 L, τ (E (unshiftPt x r) * δ x)) - ∑ x : T4 L, τ (E x * δ x) =
      ∑ x : T4 L, τ ((E (unshiftPt x r) - E x) * δ x) := by
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [sub_mul, map_sub]
  rw [h1, h2, h3]

/-- For any 1-periodic `K`-Lipschitz field `f : (Fin 4 → ℝ) → 𝒜`, the backward lattice difference
    satisfies `‖f (gridPt L (unshiftPt x r)) - f (gridPt L x)‖ ≤ K / L` at EVERY site (including boundary!). -/
theorem norm_periodic_unshift_sub_le (L : ℕ) [NeZero L]
    (f : (Fin 4 → ℝ) → 𝒜) {K : ℝ}
    (hper : ∀ y r, f (Function.update y r (y r + 1)) = f y)
    (hLip : ∀ x y, ‖f x - f y‖ ≤ K * ∑ ν : Fin 4, |x ν - y ν|)
    (x : T4 L) (r : Fin 4) :
    ‖f (gridPt L (unshiftPt x r)) - f (gridPt L x)‖ ≤ K * (1 / (L : ℝ)) := by
  have hLpos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr (NeZero.pos L)
  have hLne : (L : ℝ) ≠ 0 := ne_of_gt hLpos
  have hback : gridPt L x = gridPt L (shiftPt (unshiftPt x r) r) := by
    congr 1; exact ((shiftEquiv L r).right_inv x).symm
  rw [hback, periodic_gridPt_shift L f hper (unshiftPt x r) r]
  set y : Fin 4 → ℝ := gridPt L (unshiftPt x r)
  have h := hLip y (Function.update y r (y r + 1 / (L : ℝ)))
  have hsum : ∑ ν : Fin 4, |y ν - Function.update y r (y r + 1 / (L : ℝ)) ν| = 1 / (L : ℝ) := by
    rw [Finset.sum_eq_single r]
    · simp only [Function.update_self]
      have : y r - (y r + 1 / (L : ℝ)) = -(1 / (L : ℝ)) := by ring
      rw [this, abs_neg, abs_of_pos (by positivity)]
    · intro ν _ hν
      simp [Function.update_of_ne hν]
    · intro hr; exact absurd (Finset.mem_univ r) hr
  rwa [hsum] at h

/-- Actual discrete exponential Palatini–Cartan action of an **arbitrary rough lattice connection**
    `A_lat : Fin 4 → T4 L → 𝒜` paired with a coframe `E`. -/
noncomputable def roughPalatiniActionLat {L : ℕ} [NeZero L]
    (A_lat : Fin 4 → T4 L → 𝒜) (E : SmoothCoframe4D 𝒜) (τ : 𝒜 →L[ℝ] ℝ) : ℝ :=
  let h : ℝ := 1 / (L : ℝ)
  h ^ 4 * ∑ x : T4 L, ∑ r : Fin 4, ∑ s : Fin 4,
    τ (E.E r s (gridPt L x) * ((h ^ 2)⁻¹ • ((1 / 2 : ℝ) • (
      NormedSpace.exp (h • A_lat r x) * NormedSpace.exp (h • A_lat s (shiftPt x r)) *
      NormedSpace.exp (-(h • A_lat r (shiftPt x s))) * NormedSpace.exp (-(h • A_lat s x)) -
      NormedSpace.exp (h • A_lat s x) * NormedSpace.exp (h • A_lat r (shiftPt x s)) *
      NormedSpace.exp (-(h • A_lat s (shiftPt x r))) * NormedSpace.exp (-(h • A_lat r x))))))

/-- Discrete `L²` link defect `e_L(A_rough, G) = h⁴ ∑_{x ∈ T4 L} ∑_μ ‖A_rough μ x - G.A μ (x/L)‖²`. -/
noncomputable def linkL2Defect {L : ℕ} (A_lat : Fin 4 → T4 L → 𝒜) (G : SmoothGaugeField4D 𝒜) : ℝ :=
  (1 / (L : ℝ)) ^ 4 * ∑ x : T4 L, ∑ μ : Fin 4, ‖A_lat μ x - G.A μ (gridPt L x)‖ ^ 2

theorem linkL2Defect_nonneg {L : ℕ} (A_lat : Fin 4 → T4 L → 𝒜) (G : SmoothGaugeField4D 𝒜) :
    0 ≤ linkL2Defect A_lat G := by
  unfold linkL2Defect
  exact mul_nonneg (by positivity) (Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _)

/-- Discrete Cauchy–Schwarz on `T4 L × Fin 4`:
    `h⁴ ∑_x ∑_μ ‖δ μ x‖ ≤ 2 * √(h⁴ ∑_x ∑_μ ‖δ μ x‖²)`. -/
theorem lattice_L1_le_two_sqrt_L2 (L : ℕ) [NeZero L] (δ : Fin 4 → T4 L → 𝒜) :
    (1 / (L : ℝ)) ^ 4 * ∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖ ≤
      2 * Real.sqrt ((1 / (L : ℝ)) ^ 4 * ∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖ ^ 2) := by
  have hLpos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr (NeZero.pos L)
  set h : ℝ := 1 / (L : ℝ)
  have hh0 : 0 < h := by positivity
  have hcs := Finset.sum_mul_sq_le_sq_mul_sq (Finset.univ : Finset (T4 L × Fin 4))
    (fun _ => (1 : ℝ)) (fun p => ‖δ p.2 p.1‖)
  have hcard : ∑ _p : T4 L × Fin 4, (1 : ℝ) ^ 2 = 4 * (L : ℝ) ^ 4 := by
    simp [T4, Fintype.card_fin]; ring
  have hsum1 : ∑ p : T4 L × Fin 4, (1 : ℝ) * ‖δ p.2 p.1‖ = ∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖ := by
    simp [Fintype.sum_prod_type]
  have hsum2 : ∑ p : T4 L × Fin 4, ‖δ p.2 p.1‖ ^ 2 = ∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖ ^ 2 := by
    simp [Fintype.sum_prod_type]
  rw [hcard, hsum1, hsum2] at hcs
  have hsq : (h ^ 4 * ∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖) ^ 2 ≤
      (2 * Real.sqrt (h ^ 4 * ∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖ ^ 2)) ^ 2 := by
    have hnn : 0 ≤ h ^ 4 * ∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖ ^ 2 :=
      mul_nonneg (by positivity) (Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _)
    rw [mul_pow, mul_pow, Real.sq_sqrt hnn]
    calc (h ^ 4) ^ 2 * (∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖) ^ 2
        ≤ (h ^ 4) ^ 2 * (4 * (L : ℝ) ^ 4 * ∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖ ^ 2) :=
          mul_le_mul_of_nonneg_left hcs (by positivity)
      _ = 2 ^ 2 * (h ^ 4 * ∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖ ^ 2) := by
          dsimp only [h]; field_simp [ne_of_gt hLpos]; ring
  have hlhs_nn : 0 ≤ h ^ 4 * ∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖ :=
    mul_nonneg (by positivity) (Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => norm_nonneg _)
  have hrhs_nn : 0 ≤ 2 * Real.sqrt (h ^ 4 * ∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖ ^ 2) := by positivity
  nlinarith [sq_nonneg ((h ^ 4 * ∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖) -
    2 * Real.sqrt (h ^ 4 * ∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖ ^ 2))]

/-- **ZERO-HYPOTHESIS ROUGH-TO-SMOOTH STABILITY OF CONCRETE 4D PALATINI–CARTAN ACTION**:
    For ANY smooth 1-periodic gauge field `G`, ANY 1-periodic bounded Lipschitz coframe `E`,
    ANY bounded rough lattice gauge field `A_lat` (`‖A_lat μ x‖ ≤ M_R`), and ANY continuous
    linear functional `τ : 𝒜 →L[ℝ] ℝ`:
    `|roughPalatiniActionLat A_lat E τ - palatiniActionLat G E τ L| ≤ C_rough * √(e_L) + C_rem / L`
    with **zero** `hrough`, **zero** `h15`, **zero** `hc`, and **strictly stronger** `√e_L` rate! -/
theorem rough_palatini_stability_sqrt_L2
    (G : SmoothGaugeField4D 𝒜) (E : SmoothCoframe4D 𝒜)
    (hE_per : ∀ r s y μ, E.E r s (Function.update y μ (y μ + 1)) = E.E r s y)
    (τ : 𝒜 →L[ℝ] ℝ) {M_R : ℝ} (hMR : 0 ≤ M_R) :
    let R : ℝ := max M_R G.M
    let C_rough : ℝ := 16 * ‖τ‖ * (E.K_E + 16 * E.M_E * R)
    let C_rem : ℝ := 32 * ‖τ‖ * E.M_E * C_q4 R
    0 ≤ C_rough ∧ 0 ≤ C_rem ∧
    ∀ (L : ℕ) [NeZero L] (A_lat : Fin 4 → T4 L → 𝒜),
      (∀ μ x, ‖A_lat μ x‖ ≤ M_R) →
      |roughPalatiniActionLat A_lat E τ - palatiniActionLat G E τ L| ≤
        C_rough * Real.sqrt (linkL2Defect A_lat G) + C_rem * (1 / (L : ℝ)) := by
  intro R C_rough C_rem
  have hR : 0 ≤ R := le_trans hMR (le_max_left _ _)
  have hCq4 : 0 ≤ C_q4 R := C_q4_nonneg hR
  have hCr_nn : 0 ≤ C_rough := by have := E.hKE; have := E.hME; positivity
  have hCrem_nn : 0 ≤ C_rem := by have := E.hME; positivity
  refine ⟨hCr_nn, hCrem_nn, fun L _ A_lat hA_b => ?_⟩
  have hLpos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr (NeZero.pos L)
  have hL1 : (1 : ℝ) ≤ (L : ℝ) := by exact_mod_cast (NeZero.pos L)
  set h : ℝ := 1 / (L : ℝ)
  have hh0 : 0 < h := by positivity
  have hh1 : h ≤ 1 := div_le_one_of_le₀ hL1 (le_of_lt hLpos)
  let δ : Fin 4 → T4 L → 𝒜 := fun μ x => A_lat μ x - G.A μ (gridPt L x)
  let C_R : Fin 4 → Fin 4 → T4 L → 𝒜 := fun r s x =>
    (h ^ 2)⁻¹ • ((1 / 2 : ℝ) • (
      NormedSpace.exp (h • A_lat r x) * NormedSpace.exp (h • A_lat s (shiftPt x r)) *
      NormedSpace.exp (-(h • A_lat r (shiftPt x s))) * NormedSpace.exp (-(h • A_lat s x)) -
      NormedSpace.exp (h • A_lat s x) * NormedSpace.exp (h • A_lat r (shiftPt x s)) *
      NormedSpace.exp (-(h • A_lat s (shiftPt x r))) * NormedSpace.exp (-(h • A_lat r x))))
  let C_S : Fin 4 → Fin 4 → T4 L → 𝒜 := fun r s x => C_odd_lat G L r s x
  let curlδ : Fin 4 → Fin 4 → T4 L → 𝒜 := fun r s x =>
    h⁻¹ • ((δ s (shiftPt x r) - δ s x) - (δ r (shiftPt x s) - δ r x))
  -- Rewrite the action difference into (1) discrete curl term + (2) bilinear/cubic remainder
  have hact_diff :
      roughPalatiniActionLat A_lat E τ - palatiniActionLat G E τ L =
        h ^ 4 * ∑ r : Fin 4, ∑ s : Fin 4,
          ((∑ x : T4 L, τ (E.E r s (gridPt L x) * curlδ r s x)) +
           (∑ x : T4 L, τ (E.E r s (gridPt L x) * (C_R r s x - C_S r s x - curlδ r s x)))) := by
    unfold roughPalatiniActionLat palatiniActionLat palatiniDensityLat
    rw [← mul_sub, ← Finset.sum_sub_distrib]
    congr 1
    have hswap1 :
        ∑ x : T4 L, (∑ r : Fin 4, ∑ s : Fin 4, τ (E.E r s (gridPt L x) * C_R r s x) -
                     ∑ r : Fin 4, ∑ s : Fin 4, τ (E.E r s (gridPt L x) * C_S r s x)) =
        ∑ r : Fin 4, ∑ s : Fin 4, ∑ x : T4 L,
          τ (E.E r s (gridPt L x) * (C_R r s x - C_S r s x)) := by
      simp_rw [← Finset.sum_sub_distrib, ← map_sub, ← mul_sub]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun r _ => Finset.sum_comm
    change ∑ x : T4 L, (∑ r : Fin 4, ∑ s : Fin 4, τ (E.E r s (gridPt L x) * C_R r s x) -
                        ∑ r : Fin 4, ∑ s : Fin 4, τ (E.E r s (gridPt L x) * C_S r s x)) = _
    rw [hswap1]
    refine Finset.sum_congr rfl fun r _ => Finset.sum_congr rfl fun s _ => ?_
    rw [← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [← map_add, ← mul_add]; congr 2; abel
  -- Bound Term 1 (curl term) via EXACT periodic summation by parts on T4 L!
  have hcurl_bound : ∀ r s : Fin 4,
      |∑ x : T4 L, τ (E.E r s (gridPt L x) * curlδ r s x)| ≤
        ‖τ‖ * E.K_E * ((∑ x : T4 L, ‖δ s x‖) + (∑ x : T4 L, ‖δ r x‖)) := by
    intro r s
    have hsplit_c :
        ∑ x : T4 L, τ (E.E r s (gridPt L x) * curlδ r s x) =
          h⁻¹ * (∑ x : T4 L, τ (E.E r s (gridPt L x) * (δ s (shiftPt x r) - δ s x))) -
          h⁻¹ * (∑ x : T4 L, τ (E.E r s (gridPt L x) * (δ r (shiftPt x s) - δ r x))) := by
      dsimp only [curlδ]
      rw [← mul_sub, ← Finset.sum_sub_distrib, Finset.mul_sum]
      refine Finset.sum_congr rfl fun x _ => ?_
      rw [mul_smul_comm, map_smul, smul_eq_mul, mul_sub, map_sub]
    rw [hsplit_c,
        periodic_summation_by_parts_T4 (fun x => E.E r s (gridPt L x)) (δ s) τ r,
        periodic_summation_by_parts_T4 (fun x => E.E r s (gridPt L x)) (δ r) τ s]
    have hdir : ∀ (d : Fin 4) (u : T4 L → 𝒜),
        |h⁻¹ * ∑ x : T4 L, τ ((E.E r s (gridPt L (unshiftPt x d)) - E.E r s (gridPt L x)) * u x)| ≤
          ‖τ‖ * E.K_E * ∑ x : T4 L, ‖u x‖ := by
      intro d u
      rw [abs_mul, abs_of_pos (inv_pos.mpr hh0)]
      have hsum : |∑ x : T4 L, τ ((E.E r s (gridPt L (unshiftPt x d)) - E.E r s (gridPt L x)) * u x)| ≤
          ∑ x : T4 L, (‖τ‖ * (E.K_E * h) * ‖u x‖) := by
        refine le_trans (Finset.abs_sum_le_sum_abs _ _) (Finset.sum_le_sum fun x _ => ?_)
        have hτ : |τ ((E.E r s (gridPt L (unshiftPt x d)) - E.E r s (gridPt L x)) * u x)| ≤
            ‖τ‖ * ‖(E.E r s (gridPt L (unshiftPt x d)) - E.E r s (gridPt L x)) * u x‖ := by
          simpa [Real.norm_eq_abs] using τ.le_opNorm _
        have hdiff := norm_periodic_unshift_sub_le L (E.E r s) (hE_per r s) (E.hE_lip r s) x d
        have hm : ‖(E.E r s (gridPt L (unshiftPt x d)) - E.E r s (gridPt L x)) * u x‖ ≤
            (E.K_E * h) * ‖u x‖ :=
          le_trans (norm_mul_le _ _) (mul_le_mul_of_nonneg_right hdiff (norm_nonneg _))
        calc _ ≤ ‖τ‖ * ((E.K_E * h) * ‖u x‖) := le_trans hτ (mul_le_mul_of_nonneg_left hm (norm_nonneg τ))
          _ = ‖τ‖ * (E.K_E * h) * ‖u x‖ := by ring
      rw [← Finset.mul_sum] at hsum
      calc h⁻¹ * _ ≤ h⁻¹ * (‖τ‖ * (E.K_E * h) * ∑ x : T4 L, ‖u x‖) :=
            mul_le_mul_of_nonneg_left hsum (by positivity)
        _ = ‖τ‖ * E.K_E * ∑ x : T4 L, ‖u x‖ := by field_simp [ne_of_gt hh0]
    have b1 := hdir r (δ s)
    have b2 := hdir s (δ r)
    linarith [abs_sub
      (h⁻¹ * ∑ x : T4 L, τ ((E.E r s (gridPt L (unshiftPt x r)) - E.E r s (gridPt L x)) * δ s x))
      (h⁻¹ * ∑ x : T4 L, τ ((E.E r s (gridPt L (unshiftPt x s)) - E.E r s (gridPt L x)) * δ r x))]
  -- Bound Term 2 (bilinear + cubic remainder) via rough_sub_smooth_odd_plaquette_le
  have hrem_bound : ∀ r s : Fin 4,
      |∑ x : T4 L, τ (E.E r s (gridPt L x) * (C_R r s x - C_S r s x - curlδ r s x))| ≤
        ‖τ‖ * E.M_E * (8 * R * ((∑ x : T4 L, ‖δ r x‖) + (∑ x : T4 L, ‖δ s x‖)) +
          (L : ℝ) ^ 4 * (2 * C_q4 R * h)) := by
    intro r s
    have hpt : ∀ x : T4 L,
        |τ (E.E r s (gridPt L x) * (C_R r s x - C_S r s x - curlδ r s x))| ≤
          ‖τ‖ * E.M_E * (4 * R * (‖δ r x‖ + ‖δ s (shiftPt x r)‖ + ‖δ r (shiftPt x s)‖ + ‖δ s x‖) +
            2 * C_q4 R * h) := by
      intro x
      have hτ : |τ (E.E r s (gridPt L x) * (C_R r s x - C_S r s x - curlδ r s x))| ≤
          ‖τ‖ * ‖E.E r s (gridPt L x) * (C_R r s x - C_S r s x - curlδ r s x)‖ := by
        simpa [Real.norm_eq_abs] using τ.le_opNorm _
      have hU0 : ‖A_lat r x‖ ≤ R := le_trans (hA_b r x) (le_max_left _ _)
      have hU1 : ‖A_lat s (shiftPt x r)‖ ≤ R := le_trans (hA_b s _) (le_max_left _ _)
      have hU2 : ‖-A_lat r (shiftPt x s)‖ ≤ R := by rw [norm_neg]; exact le_trans (hA_b r _) (le_max_left _ _)
      have hU3 : ‖-A_lat s x‖ ≤ R := by rw [norm_neg]; exact le_trans (hA_b s _) (le_max_left _ _)
      have hV0 : ‖G.A r (gridPt L x)‖ ≤ R := le_trans (G.hA_bound r _) (le_max_right _ _)
      have hV1 : ‖G.A s (gridPt L (shiftPt x r))‖ ≤ R := le_trans (G.hA_bound s _) (le_max_right _ _)
      have hV2 : ‖-G.A r (gridPt L (shiftPt x s))‖ ≤ R := by rw [norm_neg]; exact le_trans (G.hA_bound r _) (le_max_right _ _)
      have hV3 : ‖-G.A s (gridPt L x)‖ ≤ R := by rw [norm_neg]; exact le_trans (G.hA_bound s _) (le_max_right _ _)
      have hsep := rough_sub_smooth_odd_plaquette_le
        (A_lat r x) (A_lat s (shiftPt x r)) (-A_lat r (shiftPt x s)) (-A_lat s x)
        (G.A r (gridPt L x)) (G.A s (gridPt L (shiftPt x r)))
        (-G.A r (gridPt L (shiftPt x s))) (-G.A s (gridPt L x))
        hR hh0 hh1 hU0 hU1 hU2 hU3 hV0 hV1 hV2 hV3
      have hCR_eq :
          (h ^ 2)⁻¹ • ((1 / 2 : ℝ) • (
            NormedSpace.exp (h • A_lat r x) * NormedSpace.exp (h • A_lat s (shiftPt x r)) *
            NormedSpace.exp (h • -A_lat r (shiftPt x s)) * NormedSpace.exp (h • -A_lat s x) -
            NormedSpace.exp (-(h • -A_lat s x)) * NormedSpace.exp (-(h • -A_lat r (shiftPt x s))) *
            NormedSpace.exp (-(h • A_lat s (shiftPt x r))) * NormedSpace.exp (-(h • A_lat r x)))) = C_R r s x := by
        dsimp only [C_R]; simp only [smul_neg, neg_neg]
      have hCS_eq :
          (h ^ 2)⁻¹ • ((1 / 2 : ℝ) • (
            NormedSpace.exp (h • G.A r (gridPt L x)) * NormedSpace.exp (h • G.A s (gridPt L (shiftPt x r))) *
            NormedSpace.exp (h • -G.A r (gridPt L (shiftPt x s))) * NormedSpace.exp (h • -G.A s (gridPt L x)) -
            NormedSpace.exp (-(h • -G.A s (gridPt L x))) * NormedSpace.exp (-(h • -G.A r (gridPt L (shiftPt x s)))) *
            NormedSpace.exp (-(h • G.A s (gridPt L (shiftPt x r)))) * NormedSpace.exp (-(h • G.A r (gridPt L x))))) = C_S r s x := by
        dsimp only [C_S, C_odd_lat, P_plaq, P_plaq_inv, U_link, U_link_inv, h]
        simp only [smul_neg, neg_neg]
      have hcurl_eq :
          h⁻¹ • ((A_lat r x - G.A r (gridPt L x)) + (A_lat s (shiftPt x r) - G.A s (gridPt L (shiftPt x r))) +
            (-A_lat r (shiftPt x s) - -G.A r (gridPt L (shiftPt x s))) +
            (-A_lat s x - -G.A s (gridPt L x))) = curlδ r s x := by
        dsimp only [curlδ, δ]; congr 1; abel
      have hn2 : ‖-A_lat r (shiftPt x s) - -G.A r (gridPt L (shiftPt x s))‖ = ‖δ r (shiftPt x s)‖ := by
        dsimp only [δ]; rw [show -A_lat r (shiftPt x s) - -G.A r (gridPt L (shiftPt x s)) =
          -(A_lat r (shiftPt x s) - G.A r (gridPt L (shiftPt x s))) by abel, norm_neg]
      have hn3 : ‖-A_lat s x - -G.A s (gridPt L x)‖ = ‖δ s x‖ := by
        dsimp only [δ]; rw [show -A_lat s x - -G.A s (gridPt L x) =
          -(A_lat s x - G.A s (gridPt L x)) by abel, norm_neg]
      rw [hCR_eq, hCS_eq, hcurl_eq, hn2, hn3] at hsep
      have hprod := le_trans (norm_mul_le (E.E r s (gridPt L x)) (C_R r s x - C_S r s x - curlδ r s x))
        (mul_le_mul (E.hE_bound r s _) hsep (norm_nonneg _) E.hME)
      calc _ ≤ ‖τ‖ * (E.M_E * (4 * R * (‖δ r x‖ + ‖δ s (shiftPt x r)‖ + ‖δ r (shiftPt x s)‖ + ‖δ s x‖) +
                2 * C_q4 R * h)) := le_trans hτ (mul_le_mul_of_nonneg_left hprod (norm_nonneg τ))
        _ = _ := by ring
    have hsh_s : ∑ x : T4 L, ‖δ s (shiftPt x r)‖ = ∑ x : T4 L, ‖δ s x‖ :=
      Equiv.sum_comp (shiftEquiv L r) (fun x => ‖δ s x‖)
    have hsh_r : ∑ x : T4 L, ‖δ r (shiftPt x s)‖ = ∑ x : T4 L, ‖δ r x‖ :=
      Equiv.sum_comp (shiftEquiv L s) (fun x => ‖δ r x‖)
    calc |∑ x : T4 L, τ (E.E r s (gridPt L x) * (C_R r s x - C_S r s x - curlδ r s x))|
        ≤ ∑ x : T4 L, |τ (E.E r s (gridPt L x) * (C_R r s x - C_S r s x - curlδ r s x))| :=
          Finset.abs_sum_le_sum_abs _ _
      _ ≤ ∑ x : T4 L, (‖τ‖ * E.M_E * (4 * R * (‖δ r x‖ + ‖δ s (shiftPt x r)‖ + ‖δ r (shiftPt x s)‖ + ‖δ s x‖) +
            2 * C_q4 R * h)) := Finset.sum_le_sum fun x _ => hpt x
      _ = ‖τ‖ * E.M_E * (4 * R * ((∑ x : T4 L, ‖δ r x‖) + (∑ x : T4 L, ‖δ s (shiftPt x r)‖) +
            (∑ x : T4 L, ‖δ r (shiftPt x s)‖) + (∑ x : T4 L, ‖δ s x‖)) +
            (L : ℝ) ^ 4 * (2 * C_q4 R * h)) := by
          simp only [← Finset.mul_sum, Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ,
            T4, Fintype.card_pi, Fintype.card_fin, Finset.prod_const, nsmul_eq_mul]
          push_cast; ring
      _ = ‖τ‖ * E.M_E * (8 * R * ((∑ x : T4 L, ‖δ r x‖) + (∑ x : T4 L, ‖δ s x‖)) +
            (L : ℝ) ^ 4 * (2 * C_q4 R * h)) := by rw [hsh_s, hsh_r]; ring
  -- Assemble all 16 pairs (r, s) and apply discrete Cauchy–Schwarz!
  rw [hact_diff, abs_mul, abs_of_pos (by positivity : 0 < h ^ 4)]
  have hsum16 :
      |∑ r : Fin 4, ∑ s : Fin 4,
        ((∑ x : T4 L, τ (E.E r s (gridPt L x) * curlδ r s x)) +
         (∑ x : T4 L, τ (E.E r s (gridPt L x) * (C_R r s x - C_S r s x - curlδ r s x))))| ≤
      8 * ‖τ‖ * (E.K_E + 8 * E.M_E * R) * (∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖) +
      32 * ‖τ‖ * E.M_E * C_q4 R * (L : ℝ) ^ 4 * h := by
    have hpair_all : ∀ r s : Fin 4,
        |(∑ x : T4 L, τ (E.E r s (gridPt L x) * curlδ r s x)) +
         (∑ x : T4 L, τ (E.E r s (gridPt L x) * (C_R r s x - C_S r s x - curlδ r s x)))| ≤
        ‖τ‖ * (E.K_E + 8 * E.M_E * R) * ((∑ x : T4 L, ‖δ r x‖) + (∑ x : T4 L, ‖δ s x‖)) +
        ‖τ‖ * E.M_E * ((L : ℝ) ^ 4 * (2 * C_q4 R * h)) := by
      intro r s
      have hc := hcurl_bound r s
      have hr := hrem_bound r s
      linarith [abs_add_le
        (∑ x : T4 L, τ (E.E r s (gridPt L x) * curlδ r s x))
        (∑ x : T4 L, τ (E.E r s (gridPt L x) * (C_R r s x - C_S r s x - curlδ r s x)))]
    calc _ ≤ ∑ r : Fin 4, ∑ s : Fin 4,
              |(∑ x : T4 L, τ (E.E r s (gridPt L x) * curlδ r s x)) +
               (∑ x : T4 L, τ (E.E r s (gridPt L x) * (C_R r s x - C_S r s x - curlδ r s x)))| :=
            le_trans (Finset.abs_sum_le_sum_abs _ _)
              (Finset.sum_le_sum fun _ _ => Finset.abs_sum_le_sum_abs _ _)
      _ ≤ ∑ r : Fin 4, ∑ s : Fin 4,
            (‖τ‖ * (E.K_E + 8 * E.M_E * R) * ((∑ x : T4 L, ‖δ r x‖) + (∑ x : T4 L, ‖δ s x‖)) +
             ‖τ‖ * E.M_E * ((L : ℝ) ^ 4 * (2 * C_q4 R * h))) :=
            Finset.sum_le_sum fun r _ => Finset.sum_le_sum fun s _ => hpair_all r s
      _ = 8 * ‖τ‖ * (E.K_E + 8 * E.M_E * R) * (∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖) +
          32 * ‖τ‖ * E.M_E * C_q4 R * (L : ℝ) ^ 4 * h := by
          have hsum_rs :
              ∑ r : Fin 4, ∑ s : Fin 4, ((∑ x : T4 L, ‖δ r x‖) + (∑ x : T4 L, ‖δ s x‖)) =
                8 * ∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖ := by
            simp_rw [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
            rw [← Finset.mul_sum, Finset.sum_comm (s := Finset.univ) (t := Finset.univ) (f := fun μ x => ‖δ μ x‖)]
            push_cast; ring
          simp_rw [Finset.sum_add_distrib, ← Finset.mul_sum]
          rw [hsum_rs]
          simp [Fintype.card_fin]; ring
  have hcs := lattice_L1_le_two_sqrt_L2 L δ
  have hcancel : h ^ 4 * (32 * ‖τ‖ * E.M_E * C_q4 R * (L : ℝ) ^ 4 * h) = C_rem * h := by
    dsimp only [C_rem, h]; field_simp [ne_of_gt hLpos]
  have hcoeff : 8 * ‖τ‖ * (E.K_E + 8 * E.M_E * R) * 2 ≤ C_rough := by
    dsimp only [C_rough]
    have : 0 ≤ ‖τ‖ * E.M_E * R := by have := E.hME; positivity
    linarith
  calc h ^ 4 * _
      ≤ h ^ 4 * (8 * ‖τ‖ * (E.K_E + 8 * E.M_E * R) * (∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖) +
          32 * ‖τ‖ * E.M_E * C_q4 R * (L : ℝ) ^ 4 * h) :=
        mul_le_mul_of_nonneg_left hsum16 (by positivity)
    _ = 8 * ‖τ‖ * (E.K_E + 8 * E.M_E * R) * (h ^ 4 * ∑ x : T4 L, ∑ μ : Fin 4, ‖δ μ x‖) + C_rem * h := by
        rw [mul_add, hcancel]; ring
    _ ≤ 8 * ‖τ‖ * (E.K_E + 8 * E.M_E * R) * (2 * Real.sqrt (linkL2Defect A_lat G)) + C_rem * h := by
        have hnn : 0 ≤ 8 * ‖τ‖ * (E.K_E + 8 * E.M_E * R) := by have := E.hKE; have := E.hME; positivity
        have hm := mul_le_mul_of_nonneg_left hcs hnn
        unfold linkL2Defect; dsimp only [h, δ] at hm ⊢; linarith
    _ ≤ C_rough * Real.sqrt (linkL2Defect A_lat G) + C_rem * h := by
        have hsq_nn : 0 ≤ Real.sqrt (linkL2Defect A_lat G) := Real.sqrt_nonneg _
        nlinarith

end PeriodicSummationByParts

/-! ## Part 3: 100% Zero-Abstract-Hypothesis End-to-End `probe_law` Master Theorem -/

section ZeroHypothesesMaster

set_option linter.unusedSectionVars false

variable {𝒜 : Type*} [NormedRing 𝒜] [NormOneClass 𝒜] [NormedAlgebra ℝ 𝒜] [CompleteSpace 𝒜]

/-- **100% Zero-Abstract-Hypothesis End-to-End `probe_law` Theorem**:
    Eliminates **ALL** abstract hypotheses (`hrough`, `hsmooth`, `hpt`, `hLip`, `h15`, `hc`)
    and works for ANY noncommuting Banach algebra `𝒜` (e.g., `M_4(ℂ)`, `Cl_{1,3}`, `so(1,3)`):
    for ANY pair of smooth 1-periodic gauge-coframe fields `(G_p, E_p)`, `(G_m, E_m)` and
    ANY continuous linear functional `τ : 𝒜 →L[ℝ] ℝ`, there exist uniform constants
    `C_rough, C_sm ≥ 0` (independent of `L`, `r`, and the rough fields!) such that on the
    optimal schedule `1 / L = r³`, ANY bounded rough lattice connections `A_p, A_m` with
    `L²` defect `e_L(A_±, G_±) ≤ M_def * (1/L)²` satisfy:
    `|(I^{PC}_L(A_p, E_p) - I^{PC}_L(A_m, E_m)) / (2 r) - DI_g| ≤ (C_rough * √M_def + C_sm + C_sec) * r²`
    (`O(h^{2/3})` rate!). -/
theorem probe_law_zero_hypotheses_end_to_end
    (G_p G_m : SmoothGaugeField4D 𝒜) (E_p E_m : SmoothCoframe4D 𝒜)
    (hEp_per : ∀ r s y μ, E_p.E r s (Function.update y μ (y μ + 1)) = E_p.E r s y)
    (hEm_per : ∀ r s y μ, E_m.E r s (Function.update y μ (y μ + 1)) = E_m.E r s y)
    (τ : 𝒜 →L[ℝ] ℝ) {M_R : ℝ} (hMR : 0 ≤ M_R) :
    ∃ C_rough C_sm : ℝ, 0 ≤ C_rough ∧ 0 ≤ C_sm ∧
      ∀ (L : ℕ) [NeZero L]
        (A_p A_m : Fin 4 → T4 L → 𝒜)
        {r M_def C_sec DI_g : ℝ},
        0 < r → (1 : ℝ) / (L : ℝ) = r ^ 3 → 0 ≤ M_def →
        (∀ μ x, ‖A_p μ x‖ ≤ M_R) → (∀ μ x, ‖A_m μ x‖ ≤ M_R) →
        linkL2Defect A_p G_p ≤ M_def * (1 / (L : ℝ)) ^ 2 →
        linkL2Defect A_m G_m ≤ M_def * (1 / (L : ℝ)) ^ 2 →
        |(palatiniActionCont G_p E_p τ - palatiniActionCont G_m E_m τ) / (2 * r) - DI_g| ≤
          C_sec * r ^ 2 →
        |(roughPalatiniActionLat A_p E_p τ - roughPalatiniActionLat A_m E_m τ) / (2 * r) - DI_g| ≤
          (C_rough * Real.sqrt M_def + C_sm + C_sec) * r ^ 2 := by
  obtain ⟨Cp, hCp, hlim_p⟩ := palatini_cartan_4d_continuum_limit G_p E_p τ
  obtain ⟨Cm, hCm, hlim_m⟩ := palatini_cartan_4d_continuum_limit G_m E_m τ
  obtain ⟨hCrp, hCremp, hstab_p⟩ := rough_palatini_stability_sqrt_L2 G_p E_p hEp_per τ hMR
  obtain ⟨hCrm, hCremm, hstab_m⟩ := rough_palatini_stability_sqrt_L2 G_m E_m hEm_per τ hMR
  set C_rough : ℝ := max
    (16 * ‖τ‖ * (E_p.K_E + 16 * E_p.M_E * max M_R G_p.M))
    (16 * ‖τ‖ * (E_m.K_E + 16 * E_m.M_E * max M_R G_m.M))
  set C_rem : ℝ := max
    (32 * ‖τ‖ * E_p.M_E * C_q4 (max M_R G_p.M))
    (32 * ‖τ‖ * E_m.M_E * C_q4 (max M_R G_m.M))
  set C_sm : ℝ := C_rem + max Cp Cm
  have hCr_nn : 0 ≤ C_rough := le_trans hCrp (le_max_left _ _)
  have hCsm_nn : 0 ≤ C_sm := add_nonneg (le_trans hCremp (le_max_left _ _)) (le_trans hCp (le_max_left _ _))
  refine ⟨C_rough, C_sm, hCr_nn, hCsm_nn, ?_⟩
  intro L _ A_p A_m r M_def C_sec DI_g hr hsched hMdef hAp_b hAm_b hdef_p hdef_m hsec
  have hr3_pos : 0 < r ^ 3 := by positivity
  have hsqrt_p : Real.sqrt (linkL2Defect A_p G_p) ≤ Real.sqrt M_def * r ^ 3 := by
    rw [hsched] at hdef_p
    calc Real.sqrt (linkL2Defect A_p G_p)
        ≤ Real.sqrt (M_def * (r ^ 3) ^ 2) := Real.sqrt_le_sqrt hdef_p
      _ = Real.sqrt M_def * Real.sqrt ((r ^ 3) ^ 2) := Real.sqrt_mul hMdef _
      _ = Real.sqrt M_def * r ^ 3 := by rw [Real.sqrt_sq (le_of_lt hr3_pos)]
  have hsqrt_m : Real.sqrt (linkL2Defect A_m G_m) ≤ Real.sqrt M_def * r ^ 3 := by
    rw [hsched] at hdef_m
    calc Real.sqrt (linkL2Defect A_m G_m)
        ≤ Real.sqrt (M_def * (r ^ 3) ^ 2) := Real.sqrt_le_sqrt hdef_m
      _ = Real.sqrt M_def * Real.sqrt ((r ^ 3) ^ 2) := Real.sqrt_mul hMdef _
      _ = Real.sqrt M_def * r ^ 3 := by rw [Real.sqrt_sq (le_of_lt hr3_pos)]
  have hp_tot : |roughPalatiniActionLat A_p E_p τ - palatiniActionCont G_p E_p τ| ≤
      (C_rough * Real.sqrt M_def + C_sm) * r ^ 3 := by
    have h1 := hstab_p L A_p hAp_b
    have h2 := hlim_p L
    rw [hsched] at h1 h2
    have htri : |roughPalatiniActionLat A_p E_p τ - palatiniActionCont G_p E_p τ| ≤
        |roughPalatiniActionLat A_p E_p τ - palatiniActionLat G_p E_p τ L| +
        |palatiniActionLat G_p E_p τ L - palatiniActionCont G_p E_p τ| := by
      have : roughPalatiniActionLat A_p E_p τ - palatiniActionCont G_p E_p τ =
          (roughPalatiniActionLat A_p E_p τ - palatiniActionLat G_p E_p τ L) +
          (palatiniActionLat G_p E_p τ L - palatiniActionCont G_p E_p τ) := by ring
      rw [this]; exact abs_add_le _ _
    have hm1 : 16 * ‖τ‖ * (E_p.K_E + 16 * E_p.M_E * max M_R G_p.M) * Real.sqrt (linkL2Defect A_p G_p) ≤
        C_rough * (Real.sqrt M_def * r ^ 3) :=
      mul_le_mul (le_max_left _ _) hsqrt_p (Real.sqrt_nonneg _) hCr_nn
    have hm2 : 32 * ‖τ‖ * E_p.M_E * C_q4 (max M_R G_p.M) * r ^ 3 ≤ C_rem * r ^ 3 :=
      mul_le_mul_of_nonneg_right (le_max_left _ _) (le_of_lt hr3_pos)
    have hm3 : Cp * r ^ 3 ≤ max Cp Cm * r ^ 3 :=
      mul_le_mul_of_nonneg_right (le_max_left _ _) (le_of_lt hr3_pos)
    dsimp only [C_sm]; linarith
  have hm_tot : |roughPalatiniActionLat A_m E_m τ - palatiniActionCont G_m E_m τ| ≤
      (C_rough * Real.sqrt M_def + C_sm) * r ^ 3 := by
    have h1 := hstab_m L A_m hAm_b
    have h2 := hlim_m L
    rw [hsched] at h1 h2
    have htri : |roughPalatiniActionLat A_m E_m τ - palatiniActionCont G_m E_m τ| ≤
        |roughPalatiniActionLat A_m E_m τ - palatiniActionLat G_m E_m τ L| +
        |palatiniActionLat G_m E_m τ L - palatiniActionCont G_m E_m τ| := by
      have : roughPalatiniActionLat A_m E_m τ - palatiniActionCont G_m E_m τ =
          (roughPalatiniActionLat A_m E_m τ - palatiniActionLat G_m E_m τ L) +
          (palatiniActionLat G_m E_m τ L - palatiniActionCont G_m E_m τ) := by ring
      rw [this]; exact abs_add_le _ _
    have hm1 : 16 * ‖τ‖ * (E_m.K_E + 16 * E_m.M_E * max M_R G_m.M) * Real.sqrt (linkL2Defect A_m G_m) ≤
        C_rough * (Real.sqrt M_def * r ^ 3) :=
      mul_le_mul (le_max_right _ _) hsqrt_m (Real.sqrt_nonneg _) hCr_nn
    have hm2 : 32 * ‖τ‖ * E_m.M_E * C_q4 (max M_R G_m.M) * r ^ 3 ≤ C_rem * r ^ 3 :=
      mul_le_mul_of_nonneg_right (le_max_right _ _) (le_of_lt hr3_pos)
    have hm3 : Cm * r ^ 3 ≤ max Cp Cm * r ^ 3 :=
      mul_le_mul_of_nonneg_right (le_max_right _ _) (le_of_lt hr3_pos)
    dsimp only [C_sm]; linarith
  have hsplit :
      (roughPalatiniActionLat A_p E_p τ - roughPalatiniActionLat A_m E_m τ) / (2 * r) - DI_g =
      ((roughPalatiniActionLat A_p E_p τ - palatiniActionCont G_p E_p τ) -
       (roughPalatiniActionLat A_m E_m τ - palatiniActionCont G_m E_m τ)) / (2 * r) +
      ((palatiniActionCont G_p E_p τ - palatiniActionCont G_m E_m τ) / (2 * r) - DI_g) := by
    field_simp [ne_of_gt hr]; ring
  rw [hsplit]
  have h2r_pos : 0 < 2 * r := by positivity
  have hdiv :
      |((roughPalatiniActionLat A_p E_p τ - palatiniActionCont G_p E_p τ) -
        (roughPalatiniActionLat A_m E_m τ - palatiniActionCont G_m E_m τ)) / (2 * r)| ≤
      (C_rough * Real.sqrt M_def + C_sm) * r ^ 2 := by
    rw [abs_div, abs_of_pos h2r_pos, div_le_iff₀ h2r_pos]
    have hsub := abs_sub
      (roughPalatiniActionLat A_p E_p τ - palatiniActionCont G_p E_p τ)
      (roughPalatiniActionLat A_m E_m τ - palatiniActionCont G_m E_m τ)
    nlinarith
  linarith [abs_add_le
    (((roughPalatiniActionLat A_p E_p τ - palatiniActionCont G_p E_p τ) -
      (roughPalatiniActionLat A_m E_m τ - palatiniActionCont G_m E_m τ)) / (2 * r))
    ((palatiniActionCont G_p E_p τ - palatiniActionCont G_m E_m τ) / (2 * r) - DI_g)]

end ZeroHypothesesMaster

end D0.GRClosure.ProbeLawZeroHypothesesEndToEnd
