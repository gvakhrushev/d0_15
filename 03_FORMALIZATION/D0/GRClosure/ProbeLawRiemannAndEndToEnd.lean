import Mathlib.Analysis.Normed.Algebra.Exponential
import Mathlib.MeasureTheory.Integral.IntervalIntegral.Basic
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Tactic
import D0.GRClosure.ProbeLawRoughStability
import D0.GRClosure.ProbeLawLatticeEq15
import D0.GRClosure.ProbeLawExpPlaquetteBound
import D0.GRClosure.ProbeLawNoncommutingExp
import D0.GRClosure.ProbeLawSmoothContinuumLimit

/-!
# Full Noncommuting Exponential Plaquette Expansion (Eq. 17),
# 4D Periodic Torus Riemann-Sum `O(h)` Bound (Eqs. 19–22),
# and End-to-End `probe_law` `O(h^{2/3})` Convergence Theorem

Completes the full analytic chain of
`02_REGISTRY/gr_assembly/sources/finite_probe_completion.md` by uniting all five
preceding `ProbeLaw*` modules into a single compiler-verified end-to-end theorem:

1. **Full Noncommuting Matrix-Exponential Plaquette Curvature Limit (Eq. 17)**:
   Upgrades the quadratic algebraic identity of `ProbeLawSmoothContinuumLimit` to the
   **actual noncommuting exponential plaquette**
   `P(h) = exp(X₀) * exp(X₁) * exp(X₂) * exp(X₃)` and its exact inverse
   `Pinv(h) = exp(-X₃) * exp(-X₂) * exp(-X₁) * exp(-X₀)` in any complete normed ring `𝒜`:
   - `noncommuting_exp_plaquette_eq17`: `‖(h²)⁻¹ • (P(h) - 1) - F‖ ≤ C_plaq(M) * h`
   - `noncommuting_odd_plaquette_eq17`: `‖(h²)⁻¹ • ((1/2) • (P(h) - Pinv(h))) - F‖ ≤ C_odd(M) * h`
   where `F = (B_s - B_r) + (A_r * A_s - A_s * A_r)` is the exact non-Abelian curvature
   `∂_r A_s - ∂_s A_r + [A_r, A_s]` (zero commutativity assumptions).
2. **Exact 1D & 4D Torus Riemann-Sum `O(h)` Error Bounds (Eqs. 19–22)**:
   - `riemann_sum_1d_error_le`: sharp `K / (2 * L)` bound for any `K`-Lipschitz function on `[0, 1]`.
   - `riemann_sum_4d_error_le`: exact `2 * K / L` bound on the 4D periodic torus `T4 L`
     for any `K`-Lipschitz scalar action density `Φ : (Fin 4 → ℝ) → ℝ`.
   - `discrete_action_continuum_error_eq20`: combines pointwise `O(h)` plaquette error
     with the 4D Riemann sum to yield `|h⁴ ∑_{x ∈ T4 L} L_h(x) - I_cont| ≤ (C_p + 2 K) h`.
3. **End-to-End `probe_law` Master Theorem**:
   Chains smooth continuum limit (Eqs. 17–22) + rough-field stability (Eqs. 14–16,
   zero `h15`, zero `hc`) + centered contrast optimal schedule (Eq. 23) into a single
   `O(h^{2/3})` theorem.

Status: Local Lean 4.30 build-verified (`GR_closed=false`, `0/16` external acceptances).
-/

namespace D0.GRClosure.ProbeLawRiemannAndEndToEnd

open MeasureTheory intervalIntegral Finset
open D0.GRClosure.ProbeLawRoughStability
open D0.GRClosure.ProbeLawLatticeEq15
open D0.GRClosure.ProbeLawExpPlaquetteBound
open D0.GRClosure.ProbeLawSmoothContinuumLimit

/-! ## Part 1: Full Noncommuting Exponential Plaquette Expansion (Eq. 17) -/

section NoncommutingPlaquetteExp

set_option linter.unusedSectionVars false

variable {𝒜 : Type*} [NormedRing 𝒜] [NormOneClass 𝒜] [NormedAlgebra ℝ 𝒜] [CompleteSpace 𝒜]

/-- Exact 4-factor noncommuting telescoping norm inequality. -/
theorem norm_mul4_sub_mul4_le (a₀ a₁ a₂ a₃ b₀ b₁ b₂ b₃ : 𝒜) :
    ‖a₀ * a₁ * a₂ * a₃ - b₀ * b₁ * b₂ * b₃‖ ≤
      ‖a₀ - b₀‖ * ‖a₁‖ * ‖a₂‖ * ‖a₃‖ +
      ‖b₀‖ * ‖a₁ - b₁‖ * ‖a₂‖ * ‖a₃‖ +
      ‖b₀‖ * ‖b₁‖ * ‖a₂ - b₂‖ * ‖a₃‖ +
      ‖b₀‖ * ‖b₁‖ * ‖b₂‖ * ‖a₃ - b₃‖ := by
  have htel :
      a₀ * a₁ * a₂ * a₃ - b₀ * b₁ * b₂ * b₃ =
        (a₀ - b₀) * a₁ * a₂ * a₃ +
        b₀ * (a₁ - b₁) * a₂ * a₃ +
        b₀ * b₁ * (a₂ - b₂) * a₃ +
        b₀ * b₁ * b₂ * (a₃ - b₃) := by
    simp only [sub_mul, mul_sub]
    abel
  rw [htel]
  have h4 : ∀ w x y z : 𝒜, ‖w * x * y * z‖ ≤ ‖w‖ * ‖x‖ * ‖y‖ * ‖z‖ := by
    intro w x y z
    calc ‖w * x * y * z‖ ≤ ‖w * x * y‖ * ‖z‖ := norm_mul_le _ _
      _ ≤ (‖w * x‖ * ‖y‖) * ‖z‖ := mul_le_mul_of_nonneg_right (norm_mul_le _ _) (norm_nonneg _)
      _ ≤ ((‖w‖ * ‖x‖) * ‖y‖) * ‖z‖ :=
          mul_le_mul_of_nonneg_right
            (mul_le_mul_of_nonneg_right (norm_mul_le _ _) (norm_nonneg _)) (norm_nonneg _)
  have t1 := norm_add_le ((a₀ - b₀) * a₁ * a₂ * a₃ + b₀ * (a₁ - b₁) * a₂ * a₃ +
    b₀ * b₁ * (a₂ - b₂) * a₃) (b₀ * b₁ * b₂ * (a₃ - b₃))
  have t2 := norm_add_le ((a₀ - b₀) * a₁ * a₂ * a₃ + b₀ * (a₁ - b₁) * a₂ * a₃)
    (b₀ * b₁ * (a₂ - b₂) * a₃)
  have t3 := norm_add_le ((a₀ - b₀) * a₁ * a₂ * a₃) (b₀ * (a₁ - b₁) * a₂ * a₃)
  linarith [h4 (a₀ - b₀) a₁ a₂ a₃, h4 b₀ (a₁ - b₁) a₂ a₃,
            h4 b₀ b₁ (a₂ - b₂) a₃, h4 b₀ b₁ b₂ (a₃ - b₃)]

/-- Exact 2-factor noncommuting telescoping norm inequality. -/
theorem norm_mul2_sub_mul2_le (a₀ a₁ b₀ b₁ : 𝒜) :
    ‖a₀ * a₁ - b₀ * b₁‖ ≤ ‖a₀ - b₀‖ * ‖a₁‖ + ‖b₀‖ * ‖a₁ - b₁‖ := by
  have htel : a₀ * a₁ - b₀ * b₁ = (a₀ - b₀) * a₁ + b₀ * (a₁ - b₁) := by
    simp only [sub_mul, mul_sub]; abel
  rw [htel]
  linarith [norm_add_le ((a₀ - b₀) * a₁) (b₀ * (a₁ - b₁)),
            norm_mul_le (a₀ - b₀) a₁, norm_mul_le b₀ (a₁ - b₁)]

/-- Exact inverse identity `exp(X) * exp(-X) = 1` in any complete normed `ℝ`-algebra. -/
theorem exp_mul_exp_neg (X : 𝒜) :
    NormedSpace.exp X * NormedSpace.exp (-X) = 1 := by
  letI : NormedAlgebra ℚ 𝒜 := NormedAlgebra.restrictScalars ℚ ℝ 𝒜
  rw [← NormedSpace.exp_add_of_commute (Commute.neg_right rfl), add_neg_cancel,
      NormedSpace.exp_zero]

theorem exp_neg_mul_exp (X : 𝒜) :
    NormedSpace.exp (-X) * NormedSpace.exp X = 1 := by
  letI : NormedAlgebra ℚ 𝒜 := NormedAlgebra.restrictScalars ℚ ℝ 𝒜
  rw [← NormedSpace.exp_add_of_commute (Commute.neg_left rfl), neg_add_cancel,
      NormedSpace.exp_zero]

/-- Exact inverse identity for the 4-factor noncommuting exponential plaquette. -/
theorem plaquette_inv_mul (X₀ X₁ X₂ X₃ : 𝒜) :
    (NormedSpace.exp (-X₃) * NormedSpace.exp (-X₂) * NormedSpace.exp (-X₁) *
      NormedSpace.exp (-X₀)) *
    (NormedSpace.exp X₀ * NormedSpace.exp X₁ * NormedSpace.exp X₂ * NormedSpace.exp X₃) = 1 := by
  calc (NormedSpace.exp (-X₃) * NormedSpace.exp (-X₂) * NormedSpace.exp (-X₁) *
          NormedSpace.exp (-X₀)) *
        (NormedSpace.exp X₀ * NormedSpace.exp X₁ * NormedSpace.exp X₂ * NormedSpace.exp X₃)
      = NormedSpace.exp (-X₃) * NormedSpace.exp (-X₂) * NormedSpace.exp (-X₁) *
          (NormedSpace.exp (-X₀) * NormedSpace.exp X₀) *
          NormedSpace.exp X₁ * NormedSpace.exp X₂ * NormedSpace.exp X₃ := by
            simp only [mul_assoc]
    _ = NormedSpace.exp (-X₃) * NormedSpace.exp (-X₂) *
          (NormedSpace.exp (-X₁) * NormedSpace.exp X₁) *
          NormedSpace.exp X₂ * NormedSpace.exp X₃ := by
            rw [exp_neg_mul_exp, mul_one]; simp only [mul_assoc]
    _ = NormedSpace.exp (-X₃) * (NormedSpace.exp (-X₂) * NormedSpace.exp X₂) *
          NormedSpace.exp X₃ := by
            rw [exp_neg_mul_exp, mul_one]; simp only [mul_assoc]
    _ = NormedSpace.exp (-X₃) * NormedSpace.exp X₃ := by
            rw [exp_neg_mul_exp, mul_one]
    _ = 1 := exp_neg_mul_exp X₃

/-- Norm bound on `expQuad X = 1 + X + (1/2) X²`: `‖expQuad X‖ ≤ Real.exp ‖X‖`. -/
theorem norm_expQuad_le_exp (X : 𝒜) :
    ‖expQuad X‖ ≤ Real.exp ‖X‖ := by
  unfold expQuad
  have h1 : ‖(1 : 𝒜) + X + (1 / 2 : ℝ) • (X ^ 2)‖ ≤ 1 + ‖X‖ + (1 / 2 : ℝ) * ‖X‖ ^ 2 := by
    have t1 := norm_add_le ((1 : 𝒜) + X) ((1 / 2 : ℝ) • (X ^ 2))
    have t2 := norm_add_le (1 : 𝒜) X
    have hsq : ‖(1 / 2 : ℝ) • (X ^ 2)‖ ≤ (1 / 2 : ℝ) * ‖X‖ ^ 2 := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), sq, sq]
      exact mul_le_mul_of_nonneg_left (norm_mul_le X X) (by norm_num)
    rw [norm_one] at t2
    linarith
  have h2 : 1 + ‖X‖ + (1 / 2 : ℝ) * ‖X‖ ^ 2 ≤ Real.exp ‖X‖ := by
    have := Real.sum_le_exp_of_nonneg (norm_nonneg X) 3
    simp [Finset.sum_range_succ, Nat.factorial] at this
    linarith
  exact le_trans h1 h2

/-- Norm bound `‖NormedSpace.exp X‖ ≤ Real.exp ‖X‖` in any complete normed `ℝ`-algebra. -/
theorem norm_exp_le_exp_norm (X : 𝒜) :
    ‖NormedSpace.exp X‖ ≤ Real.exp ‖X‖ := by
  simpa using D0.GRClosure.ProbeLawNoncommutingExp.norm_expDeriv0_le X (0 : 𝒜) 0

/-- Universal 1-line noncommuting quadratic polynomial product identity:
    `(1 + h a + h² b) * (1 + h c + h² d) = (1 + h (a + c) + h² (b + a c + d)) + h³ (a d + b c) + h⁴ (b d)`. -/
theorem quad_mul_quad (a b c d : 𝒜) (h : ℝ) :
    (1 + h • a + (h ^ 2) • b) * (1 + h • c + (h ^ 2) • d) -
      (1 + h • (a + c) + (h ^ 2) • (b + a * c + d)) =
    (h ^ 3) • (a * d + b * c) + (h ^ 4) • (b * d) := by
  simp only [mul_add, add_mul, one_mul, mul_one,
    smul_mul_assoc, mul_smul_comm, smul_smul, smul_add]
  have h2 : h * h = h ^ 2 := by ring
  have h3a : h * h ^ 2 = h ^ 3 := by ring
  have h3b : h ^ 2 * h = h ^ 3 := by ring
  have h4 : h ^ 2 * h ^ 2 = h ^ 4 := by ring
  rw [h2, h3a, h3b, h4]
  abel

/-- Exact splitting of `expQuad (h • A + h² • B)` into degree `≤ 2` plus `O(h³)` remainder. -/
theorem expQuad_affine_split (A B : 𝒜) (h : ℝ) :
    expQuad (h • A + (h ^ 2) • B) - (1 + h • A + (h ^ 2) • (B + (1 / 2 : ℝ) • (A ^ 2))) =
      (h ^ 3) • ((1 / 2 : ℝ) • (A * B + B * A)) + (h ^ 4) • ((1 / 2 : ℝ) • (B ^ 2)) := by
  unfold expQuad
  have hsqA : A ^ 2 = A * A := sq A
  have hsqB : B ^ 2 = B * B := sq B
  have hsqAB : (h • A + (h ^ 2) • B) ^ 2 =
      (h ^ 2) • (A * A) + (h ^ 3) • (A * B + B * A) + (h ^ 4) • (B * B) := by
    rw [sq]
    simp only [mul_add, add_mul, smul_mul_assoc, mul_smul_comm, smul_smul, smul_add]
    have h2 : h * h = h ^ 2 := by ring
    have h3a : h * h ^ 2 = h ^ 3 := by ring
    have h3b : h ^ 2 * h = h ^ 3 := by ring
    have h4 : h ^ 2 * h ^ 2 = h ^ 4 := by ring
    rw [h2, h3a, h3b, h4]
    abel
  rw [hsqAB, hsqA, hsqB]
  simp only [smul_add, smul_smul]
  have c2 : (1 / 2 : ℝ) * h ^ 2 = h ^ 2 * (1 / 2 : ℝ) := by ring
  have c3 : (1 / 2 : ℝ) * h ^ 3 = h ^ 3 * (1 / 2 : ℝ) := by ring
  have c4 : (1 / 2 : ℝ) * h ^ 4 = h ^ 4 * (1 / 2 : ℝ) := by ring
  rw [c2, c3, c4]
  abel

private theorem norm_expQuad_affine_rem_le (A B : 𝒜) {M h : ℝ}
    (hM : 0 ≤ M) (hh0 : 0 ≤ h) (hh1 : h ≤ 1) (hA : ‖A‖ ≤ M) (hB : ‖B‖ ≤ M) :
    ‖expQuad (h • A + (h ^ 2) • B) - (1 + h • A + (h ^ 2) • (B + (1 / 2 : ℝ) • (A ^ 2)))‖ ≤
      (3 / 2 : ℝ) * M ^ 2 * h ^ 3 := by
  rw [expQuad_affine_split]
  have h1 : ‖(h ^ 3) • ((1 / 2 : ℝ) • (A * B + B * A))‖ ≤ M ^ 2 * h ^ 3 := by
    rw [norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs,
        abs_of_nonneg (by positivity : 0 ≤ h ^ 3),
        abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
    have hab : ‖A * B + B * A‖ ≤ 2 * M ^ 2 := by
      have m1 : ‖A * B‖ ≤ M ^ 2 := by
        rw [sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul hA hB (norm_nonneg _) hM)
      have m2 : ‖B * A‖ ≤ M ^ 2 := by
        rw [sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul hB hA (norm_nonneg _) hM)
      linarith [norm_add_le (A * B) (B * A)]
    have hmul := mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hab (by norm_num : (0 : ℝ) ≤ 1 / 2))
      (by positivity : 0 ≤ h ^ 3)
    linarith
  have h2 : ‖(h ^ 4) • ((1 / 2 : ℝ) • (B ^ 2))‖ ≤ (1 / 2 : ℝ) * M ^ 2 * h ^ 3 := by
    rw [norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs,
        abs_of_nonneg (by positivity : 0 ≤ h ^ 4),
        abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
    have hb2 : ‖B ^ 2‖ ≤ M ^ 2 := by
      rw [sq, sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul hB hB (norm_nonneg _) hM)
    have hh4 : h ^ 4 ≤ h ^ 3 := by
      calc h ^ 4 = h ^ 3 * h := by ring
        _ ≤ h ^ 3 * 1 := mul_le_mul_of_nonneg_left hh1 (by positivity)
        _ = h ^ 3 := mul_one _
    calc h ^ 4 * ((1 / 2 : ℝ) * ‖B ^ 2‖)
        ≤ h ^ 3 * ((1 / 2 : ℝ) * M ^ 2) :=
          mul_le_mul hh4 (mul_le_mul_of_nonneg_left hb2 (by norm_num)) (by positivity) (by positivity)
      _ = (1 / 2 : ℝ) * M ^ 2 * h ^ 3 := by ring
  linarith [norm_add_le ((h ^ 3) • ((1 / 2 : ℝ) • (A * B + B * A))) ((h ^ 4) • ((1 / 2 : ℝ) • (B ^ 2)))]

private theorem norm_quad_mul_quad_rem_le (a b c d : 𝒜) {Ma Mb Mc Md h : ℝ}
    (hMa : 0 ≤ Ma) (hMb : 0 ≤ Mb)
    (hh0 : 0 ≤ h) (hh1 : h ≤ 1)
    (ha : ‖a‖ ≤ Ma) (hb : ‖b‖ ≤ Mb) (hc : ‖c‖ ≤ Mc) (hd : ‖d‖ ≤ Md) :
    ‖(1 + h • a + (h ^ 2) • b) * (1 + h • c + (h ^ 2) • d) -
      (1 + h • (a + c) + (h ^ 2) • (b + a * c + d))‖ ≤
    (Ma * Md + Mb * Mc + Mb * Md) * h ^ 3 := by
  rw [quad_mul_quad]
  have h1 : ‖(h ^ 3) • (a * d + b * c)‖ ≤ (Ma * Md + Mb * Mc) * h ^ 3 := by
    rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity : 0 ≤ h ^ 3)]
    have m1 : ‖a * d‖ ≤ Ma * Md := le_trans (norm_mul_le _ _) (mul_le_mul ha hd (norm_nonneg _) hMa)
    have m2 : ‖b * c‖ ≤ Mb * Mc := le_trans (norm_mul_le _ _) (mul_le_mul hb hc (norm_nonneg _) hMb)
    have hsum : ‖a * d + b * c‖ ≤ Ma * Md + Mb * Mc := by linarith [norm_add_le (a * d) (b * c)]
    have hmul := mul_le_mul_of_nonneg_left hsum (by positivity : 0 ≤ h ^ 3)
    linarith
  have h2 : ‖(h ^ 4) • (b * d)‖ ≤ (Mb * Md) * h ^ 3 := by
    rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity : 0 ≤ h ^ 4)]
    have m : ‖b * d‖ ≤ Mb * Md := le_trans (norm_mul_le _ _) (mul_le_mul hb hd (norm_nonneg _) hMb)
    have hh4 : h ^ 4 ≤ h ^ 3 := by
      calc h ^ 4 = h ^ 3 * h := by ring
        _ ≤ h ^ 3 * 1 := mul_le_mul_of_nonneg_left hh1 (by positivity)
        _ = h ^ 3 := mul_one _
    calc h ^ 4 * ‖b * d‖ ≤ h ^ 3 * (Mb * Md) :=
          mul_le_mul hh4 m (norm_nonneg _) (by positivity)
      _ = (Mb * Md) * h ^ 3 := by ring
  linarith [norm_add_le ((h ^ 3) • (a * d + b * c)) ((h ^ 4) • (b * d))]

/-- **Full Noncommuting Exponential Plaquette Expansion (Eq. 17 of `finite_probe_completion.md`)**:
    For ANY noncommuting `A_r, A_s, B_r, B_s : 𝒜` with norms `≤ M` (`M ≥ 0`) and ANY `0 < h ≤ 1`,
    let `X₀ = h • A_r`, `X₁ = h • A_s + h² • B_s`, `X₂ = -(h • A_r + h² • B_r)`, `X₃ = -(h • A_s)`,
    `P(h) = exp(X₀) * exp(X₁) * exp(X₂) * exp(X₃)`, and `F = (B_s - B_r) + (A_r * A_s - A_s * A_r)`.
    Then `‖(h²)⁻¹ • (P(h) - 1) - F‖ ≤ C_plaq(M) * h` (zero commutativity assumptions!). -/
theorem noncommuting_exp_plaquette_eq17
    (A_r A_s B_r B_s : 𝒜) {M h : ℝ}
    (hM : 0 ≤ M) (hh0 : 0 < h) (hh1 : h ≤ 1)
    (hAr : ‖A_r‖ ≤ M) (hAs : ‖A_s‖ ≤ M) (hBr : ‖B_r‖ ≤ M) (hBs : ‖B_s‖ ≤ M) :
    let X₀ : 𝒜 := h • A_r
    let X₁ : 𝒜 := h • A_s + (h ^ 2) • B_s
    let X₂ : 𝒜 := -(h • A_r + (h ^ 2) • B_r)
    let X₃ : 𝒜 := -(h • A_s)
    let P : 𝒜 := NormedSpace.exp X₀ * NormedSpace.exp X₁ * NormedSpace.exp X₂ * NormedSpace.exp X₃
    let F : 𝒜 := (B_s - B_r) + (A_r * A_s - A_s * A_r)
    ∃ C_plaq : ℝ, 0 ≤ C_plaq ∧
      ‖P - (1 + (h ^ 2) • F)‖ ≤ C_plaq * h ^ 3 ∧
      ‖(h ^ 2)⁻¹ • (P - 1) - F‖ ≤ C_plaq * h := by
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
  -- Step 1: ‖P - expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃‖ ≤ (16/3) E⁴ M³ h³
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
        ‖NormedSpace.exp X₂‖ * ‖NormedSpace.exp X₃‖ ≤ ((4 / 3 : ℝ) * E * M ^ 3 * h ^ 3) * E * E * E := by
      gcongr
    have b1 : ‖expQuad X₀‖ * ‖NormedSpace.exp X₁ - expQuad X₁‖ *
        ‖NormedSpace.exp X₂‖ * ‖NormedSpace.exp X₃‖ ≤ E * ((4 / 3 : ℝ) * E * M ^ 3 * h ^ 3) * E * E := by
      gcongr
    have b2 : ‖expQuad X₀‖ * ‖expQuad X₁‖ * ‖NormedSpace.exp X₂ - expQuad X₂‖ *
        ‖NormedSpace.exp X₃‖ ≤ E * E * ((4 / 3 : ℝ) * E * M ^ 3 * h ^ 3) * E := by
      gcongr
    have b3 : ‖expQuad X₀‖ * ‖expQuad X₁‖ * ‖expQuad X₂‖ *
        ‖NormedSpace.exp X₃ - expQuad X₃‖ ≤ E * E * E * ((4 / 3 : ℝ) * E * M ^ 3 * h ^ 3) := by
      gcongr
    linarith
  -- Step 2: Quadratic pair bounds via clean helper lemmas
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
    have hh2_le_1 : h ^ 2 ≤ 1 := le_trans hh2_le_h hh1
    have m2 : h ^ 2 * ‖v₁‖ ≤ M + 2 * M ^ 2 := by
      calc h ^ 2 * ‖v₁‖ ≤ 1 * (M + 2 * M ^ 2) := mul_le_mul hh2_le_1 hv1_n (norm_nonneg _) (by norm_num)
        _ = M + 2 * M ^ 2 := one_mul _
    linarith
  set K_pair : ℝ := (3 / 2 : ℝ) * E * M ^ 2 + (M * (M + (1 / 2 : ℝ) * M ^ 2) +
    ((1 / 2 : ℝ) * M ^ 2) * M + ((1 / 2 : ℝ) * M ^ 2) * (M + (1 / 2 : ℝ) * M ^ 2))
  have hKp : 0 ≤ K_pair := by positivity
  have hpair1 : ‖expQuad X₀ * expQuad X₁ - Q₁‖ ≤ K_pair * h ^ 3 := by
    set P₀ : 𝒜 := 1 + h • A_r + (h ^ 2) • ((1 / 2 : ℝ) • (A_r ^ 2))
    set P₁ : 𝒜 := 1 + h • A_s + (h ^ 2) • (B_s + (1 / 2 : ℝ) • (A_s ^ 2))
    have hP0_eq : expQuad X₀ = P₀ := by
      dsimp only [expQuad, X₀, P₀]
      simp only [sq, smul_mul_assoc, mul_smul_comm, smul_smul]
      congr 1; congr 1; ring_nf
    have hQ1_eq : 1 + h • (A_r + A_s) +
        (h ^ 2) • ((1 / 2 : ℝ) • (A_r ^ 2) + A_r * A_s + (B_s + (1 / 2 : ℝ) • (A_s ^ 2))) = Q₁ := by
      dsimp only [Q₁, u, v₁]; congr 1; congr 1; abel
    have hR1 := norm_expQuad_affine_rem_le A_s B_s hM hh_nn hh1 hAs hBs
    have hd1_n : ‖B_s + (1 / 2 : ℝ) • (A_s ^ 2)‖ ≤ M + (1 / 2 : ℝ) * M ^ 2 := by
      linarith [norm_add_le B_s ((1 / 2 : ℝ) • (A_s ^ 2))]
    have hP01 := norm_quad_mul_quad_rem_le A_r ((1 / 2 : ℝ) • (A_r ^ 2)) A_s (B_s + (1 / 2 : ℝ) • (A_s ^ 2))
      hM (by positivity) hh_nn hh1 hAr hAr2 hAs hd1_n
    rw [hQ1_eq] at hP01
    have hsplit : expQuad X₀ * expQuad X₁ - Q₁ = expQuad X₀ * (expQuad X₁ - P₁) + (P₀ * P₁ - Q₁) := by
      rw [← hP0_eq, mul_sub]; abel
    rw [hsplit]
    have hq0 := (hexp_b hX0).2.1
    have hmul : ‖expQuad X₀ * (expQuad X₁ - P₁)‖ ≤ E * ((3 / 2 : ℝ) * M ^ 2 * h ^ 3) :=
      le_trans (norm_mul_le _ _) (mul_le_mul hq0 hR1 (norm_nonneg _) hE)
    have t := norm_add_le (expQuad X₀ * (expQuad X₁ - P₁)) (P₀ * P₁ - Q₁)
    dsimp only [K_pair]; linarith
  have hpair2 : ‖expQuad X₂ * expQuad X₃ - Q₂‖ ≤ K_pair * h ^ 3 := by
    set P₂ : 𝒜 := 1 + h • (-A_r) + (h ^ 2) • (-B_r + (1 / 2 : ℝ) • ((-A_r) ^ 2))
    set P₃ : 𝒜 := 1 + h • (-A_s) + (h ^ 2) • ((1 / 2 : ℝ) • ((-A_s) ^ 2))
    have hX2_eq : X₂ = h • (-A_r) + (h ^ 2) • (-B_r) := by
      dsimp only [X₂]; simp only [smul_neg, neg_add]
    have hP3_eq : expQuad X₃ = P₃ := by
      dsimp only [expQuad, X₃, P₃]
      have hX3_eq : -(h • A_s) = h • (-A_s) := by rw [smul_neg]
      rw [hX3_eq]
      simp only [sq, smul_mul_assoc, mul_smul_comm, smul_smul]
      congr 1; congr 1; ring_nf
    have hQ2_eq : 1 + h • (-A_r + -A_s) +
        (h ^ 2) • (-B_r + (1 / 2 : ℝ) • ((-A_r) ^ 2) + (-A_r) * (-A_s) + (1 / 2 : ℝ) • ((-A_s) ^ 2)) = Q₂ := by
      dsimp only [Q₂, u, v₂]
      simp only [neg_sq, neg_mul_neg]
      have hneg : h • (-A_r + -A_s) = -(h • (A_r + A_s)) := by rw [← neg_add, smul_neg]
      rw [hneg]; abel
    have hR2 : ‖expQuad X₂ - P₂‖ ≤ (3 / 2 : ℝ) * M ^ 2 * h ^ 3 := by
      rw [hX2_eq]
      exact norm_expQuad_affine_rem_le (-A_r) (-B_r) hM hh_nn hh1 (by simpa using hAr) (by simpa using hBr)
    have hb2_n : ‖-B_r + (1 / 2 : ℝ) • ((-A_r) ^ 2)‖ ≤ M + (1 / 2 : ℝ) * M ^ 2 := by
      rw [neg_sq]; linarith [norm_add_le (-B_r) ((1 / 2 : ℝ) • (A_r ^ 2)), show ‖-B_r‖ ≤ M by simpa using hBr]
    have hd2_n : ‖(1 / 2 : ℝ) • ((-A_s) ^ 2)‖ ≤ (1 / 2 : ℝ) * M ^ 2 := by rwa [neg_sq]
    have hP23 := norm_quad_mul_quad_rem_le (-A_r) (-B_r + (1 / 2 : ℝ) • ((-A_r) ^ 2)) (-A_s) ((1 / 2 : ℝ) • ((-A_s) ^ 2))
      hM (by positivity) hh_nn hh1 (by simpa using hAr) hb2_n (by simpa using hAs) hd2_n
    rw [hQ2_eq] at hP23
    have hsplit : expQuad X₂ * expQuad X₃ - Q₂ = (expQuad X₂ - P₂) * expQuad X₃ + (P₂ * P₃ - Q₂) := by
      rw [← hP3_eq, sub_mul]; abel
    rw [hsplit]
    have hq3 := (hexp_b hX3).2.1
    have hmul : ‖(expQuad X₂ - P₂) * expQuad X₃‖ ≤ ((3 / 2 : ℝ) * M ^ 2 * h ^ 3) * E :=
      le_trans (norm_mul_le _ _) (mul_le_mul hR2 hq3 (norm_nonneg _) (by positivity))
    have t := norm_add_le ((expQuad X₂ - P₂) * expQuad X₃) (P₂ * P₃ - Q₂)
    dsimp only [K_pair]; linarith
  -- Step 3: Combine pairs
  have hstep2 :
      ‖expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃ - Q₁ * Q₂‖ ≤
        (E ^ 2 + (1 + 3 * M + 2 * M ^ 2)) * K_pair * h ^ 3 := by
    have hassoc : expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃ =
        (expQuad X₀ * expQuad X₁) * (expQuad X₂ * expQuad X₃) := by simp only [mul_assoc]
    rw [hassoc]
    have htel := norm_mul2_sub_mul2_le (expQuad X₀ * expQuad X₁) (expQuad X₂ * expQuad X₃) Q₁ Q₂
    have hq2 := (hexp_b hX2).2.1
    have hq3 := (hexp_b hX3).2.1
    have hq23 : ‖expQuad X₂ * expQuad X₃‖ ≤ E ^ 2 := by
      rw [sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul hq2 hq3 (norm_nonneg _) hE)
    have m1 := mul_le_mul hpair1 hq23 (norm_nonneg _) (by positivity)
    have m2 := mul_le_mul hQ1_n hpair2 (norm_nonneg _) (by positivity)
    linarith
  -- Step 4: Exact Q₁ * Q₂ - (1 + h² F)
  have hstep3 :
      ‖Q₁ * Q₂ - (1 + (h ^ 2) • F)‖ ≤
        (4 * M * (M + 2 * M ^ 2) + (M + 2 * M ^ 2) ^ 2) * h ^ 3 := by
    have hid := noncommuting_plaquette_quad_identity A_r A_s B_r B_s h
    have hsub : Q₁ * Q₂ - (1 + (h ^ 2) • F) = (h ^ 3) • (u * v₂ - v₁ * u) + (h ^ 4) • (v₁ * v₂) := by
      dsimp only [Q₁, Q₂, u, v₁, v₂, F] at hid ⊢
      rw [hid]; abel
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
      calc h ^ 4 * ‖v₁ * v₂‖ ≤ h ^ 3 * (M + 2 * M ^ 2) ^ 2 :=
            mul_le_mul hh4 m (norm_nonneg _) (by positivity)
        _ = (M + 2 * M ^ 2) ^ 2 * h ^ 3 := by ring
    linarith [norm_add_le ((h ^ 3) • (u * v₂ - v₁ * u)) ((h ^ 4) • (v₁ * v₂))]
  -- Step 5: Assemble and divide by h²
  set C_plaq : ℝ := (16 / 3 : ℝ) * E ^ 4 * M ^ 3 +
    (E ^ 2 + (1 + 3 * M + 2 * M ^ 2)) * K_pair +
    (4 * M * (M + 2 * M ^ 2) + (M + 2 * M ^ 2) ^ 2)
  have hC : 0 ≤ C_plaq := by positivity
  have hmain : ‖P - (1 + (h ^ 2) • F)‖ ≤ C_plaq * h ^ 3 := by
    have hsplit : P - (1 + (h ^ 2) • F) =
        (P - expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃) +
        (expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃ - Q₁ * Q₂) +
        (Q₁ * Q₂ - (1 + (h ^ 2) • F)) := by abel
    rw [hsplit]
    have t1 := norm_add_le ((P - expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃) +
      (expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃ - Q₁ * Q₂)) (Q₁ * Q₂ - (1 + (h ^ 2) • F))
    have t2 := norm_add_le (P - expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃)
      (expQuad X₀ * expQuad X₁ * expQuad X₂ * expQuad X₃ - Q₁ * Q₂)
    dsimp only [C_plaq]
    linarith
  refine ⟨C_plaq, hC, hmain, ?_⟩
  have hdiv_eq : (h ^ 2)⁻¹ • (P - 1) - F = (h ^ 2)⁻¹ • (P - (1 + (h ^ 2) • F)) := by
    rw [smul_sub (h ^ 2)⁻¹ P 1, smul_sub (h ^ 2)⁻¹ P (1 + (h ^ 2) • F),
        smul_add (h ^ 2)⁻¹ (1 : 𝒜) ((h ^ 2) • F), smul_smul,
        inv_mul_cancel₀ (ne_of_gt (sq_pos_of_pos hh0)), one_smul]
    abel
  rw [hdiv_eq, norm_smul, Real.norm_eq_abs, abs_of_pos (inv_pos.mpr (sq_pos_of_pos hh0))]
  calc (h ^ 2)⁻¹ * ‖P - (1 + (h ^ 2) • F)‖
      ≤ (h ^ 2)⁻¹ * (C_plaq * h ^ 3) := mul_le_mul_of_nonneg_left hmain (by positivity)
    _ = C_plaq * h := by field_simp [ne_of_gt hh0]

/-- **Odd Plaquette Curvature Limit (`C(h) = (1/2) • (P(h) - Pinv(h))`, Eq. 17)**:
    Using `Pinv * P = 1`, proves `‖(h²)⁻¹ • ((1/2) • (P - Pinv)) - F‖ ≤ C_odd * h`
    with zero commutativity assumptions. -/
theorem noncommuting_odd_plaquette_eq17
    (A_r A_s B_r B_s : 𝒜) {M h : ℝ}
    (hM : 0 ≤ M) (hh0 : 0 < h) (hh1 : h ≤ 1)
    (hAr : ‖A_r‖ ≤ M) (hAs : ‖A_s‖ ≤ M) (hBr : ‖B_r‖ ≤ M) (hBs : ‖B_s‖ ≤ M) :
    let X₀ : 𝒜 := h • A_r
    let X₁ : 𝒜 := h • A_s + (h ^ 2) • B_s
    let X₂ : 𝒜 := -(h • A_r + (h ^ 2) • B_r)
    let X₃ : 𝒜 := -(h • A_s)
    let P : 𝒜 := NormedSpace.exp X₀ * NormedSpace.exp X₁ * NormedSpace.exp X₂ * NormedSpace.exp X₃
    let Pinv : 𝒜 := NormedSpace.exp (-X₃) * NormedSpace.exp (-X₂) * NormedSpace.exp (-X₁) * NormedSpace.exp (-X₀)
    let F : 𝒜 := (B_s - B_r) + (A_r * A_s - A_s * A_r)
    ∃ C_odd : ℝ, 0 ≤ C_odd ∧
      ‖(h ^ 2)⁻¹ • ((1 / 2 : ℝ) • (P - Pinv)) - F‖ ≤ C_odd * h := by
  intro X₀ X₁ X₂ X₃ P Pinv F
  obtain ⟨C_p, hCp, hP, _⟩ :=
    noncommuting_exp_plaquette_eq17 A_r A_s B_r B_s hM hh0 hh1 hAr hAs hBr hBs
  have hinv_mul : Pinv * P = 1 := plaquette_inv_mul X₀ X₁ X₂ X₃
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
  have hF_n : ‖F‖ ≤ 2 * M + 2 * M ^ 2 := by
    dsimp only [F]
    have m1 : ‖A_r * A_s‖ ≤ M ^ 2 := by rw [sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul hAr hAs (norm_nonneg _) hM)
    have m2 : ‖A_s * A_r‖ ≤ M ^ 2 := by rw [sq]; exact le_trans (norm_mul_le _ _) (mul_le_mul hAs hAr (norm_nonneg _) hM)
    linarith [norm_add_le (B_s - B_r) (A_r * A_s - A_s * A_r), norm_sub_le B_s B_r, norm_sub_le (A_r * A_s) (A_s * A_r)]
  have hPinv_n : ‖Pinv‖ ≤ Real.exp (8 * M) := by
    have hX0 : ‖-X₀‖ ≤ 2 * M := by
      rw [norm_neg]; change ‖h • A_r‖ ≤ 2 * M
      rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg hh_nn]
      calc h * ‖A_r‖ ≤ 1 * M := mul_le_mul hh1 hAr (norm_nonneg _) (by norm_num)
        _ ≤ 2 * M := by linarith
    have hX1 : ‖-X₁‖ ≤ 2 * M := by
      rw [norm_neg]; change ‖h • A_s + (h ^ 2) • B_s‖ ≤ 2 * M
      have t := norm_add_le (h • A_s) ((h ^ 2) • B_s)
      rw [norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs,
          abs_of_nonneg hh_nn, abs_of_nonneg (sq_nonneg h)] at t
      have m1 : h * ‖A_s‖ ≤ 1 * M := mul_le_mul hh1 hAs (norm_nonneg _) (by norm_num)
      have m2 : h ^ 2 * ‖B_s‖ ≤ 1 * M := mul_le_mul (le_trans hh2_le_h hh1) hBs (norm_nonneg _) (by norm_num)
      linarith
    have hX2 : ‖-X₂‖ ≤ 2 * M := by
      rw [norm_neg]; change ‖-(h • A_r + (h ^ 2) • B_r)‖ ≤ 2 * M
      rw [norm_neg]
      have t := norm_add_le (h • A_r) ((h ^ 2) • B_r)
      rw [norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs,
          abs_of_nonneg hh_nn, abs_of_nonneg (sq_nonneg h)] at t
      have m1 : h * ‖A_r‖ ≤ 1 * M := mul_le_mul hh1 hAr (norm_nonneg _) (by norm_num)
      have m2 : h ^ 2 * ‖B_r‖ ≤ 1 * M := mul_le_mul (le_trans hh2_le_h hh1) hBr (norm_nonneg _) (by norm_num)
      linarith
    have hX3 : ‖-X₃‖ ≤ 2 * M := by
      rw [norm_neg]; change ‖-(h • A_s)‖ ≤ 2 * M
      rw [norm_neg, norm_smul, Real.norm_eq_abs, abs_of_nonneg hh_nn]
      calc h * ‖A_s‖ ≤ 1 * M := mul_le_mul hh1 hAs (norm_nonneg _) (by norm_num)
        _ ≤ 2 * M := by linarith
    have e3 : ‖NormedSpace.exp (-X₃)‖ ≤ Real.exp (2 * M) := le_trans (norm_exp_le_exp_norm _) (Real.exp_le_exp.mpr hX3)
    have e2 : ‖NormedSpace.exp (-X₂)‖ ≤ Real.exp (2 * M) := le_trans (norm_exp_le_exp_norm _) (Real.exp_le_exp.mpr hX2)
    have e1 : ‖NormedSpace.exp (-X₁)‖ ≤ Real.exp (2 * M) := le_trans (norm_exp_le_exp_norm _) (Real.exp_le_exp.mpr hX1)
    have e0 : ‖NormedSpace.exp (-X₀)‖ ≤ Real.exp (2 * M) := le_trans (norm_exp_le_exp_norm _) (Real.exp_le_exp.mpr hX0)
    have h4 : ‖Pinv‖ ≤ ‖NormedSpace.exp (-X₃)‖ * ‖NormedSpace.exp (-X₂)‖ *
        ‖NormedSpace.exp (-X₁)‖ * ‖NormedSpace.exp (-X₀)‖ := by
      dsimp only [Pinv]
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
  have hP_sub_1 : ‖P - 1‖ ≤ (C_p + (2 * M + 2 * M ^ 2)) * h ^ 2 := by
    have hrew : P - 1 = (P - (1 + (h ^ 2) • F)) + (h ^ 2) • F := by abel
    rw [hrew]
    have t := norm_add_le (P - (1 + (h ^ 2) • F)) ((h ^ 2) • F)
    rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (sq_nonneg h)] at t
    have m1 : C_p * h ^ 3 ≤ C_p * h ^ 2 := mul_le_mul_of_nonneg_left hh3_le_h2 hCp
    have m2 : h ^ 2 * ‖F‖ ≤ h ^ 2 * (2 * M + 2 * M ^ 2) := mul_le_mul_of_nonneg_left hF_n (sq_nonneg h)
    linarith
  have h1_sub_Pinv : ‖1 - Pinv‖ ≤ Real.exp (8 * M) * (C_p + (2 * M + 2 * M ^ 2)) * h ^ 2 := by
    have hrew : (1 : 𝒜) - Pinv = Pinv * (P - 1) := by rw [mul_sub, hinv_mul, mul_one]
    rw [hrew]
    calc ‖Pinv * (P - 1)‖ ≤ ‖Pinv‖ * ‖P - 1‖ := norm_mul_le _ _
      _ ≤ Real.exp (8 * M) * ((C_p + (2 * M + 2 * M ^ 2)) * h ^ 2) :=
          mul_le_mul hPinv_n hP_sub_1 (norm_nonneg _) (Real.exp_nonneg _)
      _ = Real.exp (8 * M) * (C_p + (2 * M + 2 * M ^ 2)) * h ^ 2 := by ring
  set C_inv : ℝ := Real.exp (8 * M) * C_p +
    Real.exp (8 * M) * (C_p + (2 * M + 2 * M ^ 2)) * (2 * M + 2 * M ^ 2)
  have hPinv_err : ‖Pinv - (1 - (h ^ 2) • F)‖ ≤ C_inv * h ^ 3 := by
    have hid : Pinv - (1 - (h ^ 2) • F) =
        -(Pinv * (P - (1 + (h ^ 2) • F))) + (h ^ 2) • ((1 - Pinv) * F) := by
      simp only [mul_sub, mul_add, mul_one, mul_smul_comm, smul_sub, sub_mul, one_mul, hinv_mul]
      abel
    rw [hid]
    have h1 : ‖-(Pinv * (P - (1 + (h ^ 2) • F)))‖ ≤ Real.exp (8 * M) * C_p * h ^ 3 := by
      rw [norm_neg]
      calc ‖Pinv * (P - (1 + (h ^ 2) • F))‖
          ≤ ‖Pinv‖ * ‖P - (1 + (h ^ 2) • F)‖ := norm_mul_le _ _
        _ ≤ Real.exp (8 * M) * (C_p * h ^ 3) :=
            mul_le_mul hPinv_n hP (norm_nonneg _) (Real.exp_nonneg _)
        _ = Real.exp (8 * M) * C_p * h ^ 3 := by ring
    have h2 : ‖(h ^ 2) • ((1 - Pinv) * F)‖ ≤
        Real.exp (8 * M) * (C_p + (2 * M + 2 * M ^ 2)) * (2 * M + 2 * M ^ 2) * h ^ 3 := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (sq_nonneg h)]
      have m : ‖(1 - Pinv) * F‖ ≤ Real.exp (8 * M) * (C_p + (2 * M + 2 * M ^ 2)) * h ^ 2 * (2 * M + 2 * M ^ 2) :=
        le_trans (norm_mul_le _ _) (mul_le_mul h1_sub_Pinv hF_n (norm_nonneg _) (by positivity))
      calc h ^ 2 * ‖(1 - Pinv) * F‖
          ≤ h ^ 2 * (Real.exp (8 * M) * (C_p + (2 * M + 2 * M ^ 2)) * h ^ 2 * (2 * M + 2 * M ^ 2)) :=
            mul_le_mul_of_nonneg_left m (sq_nonneg h)
        _ = Real.exp (8 * M) * (C_p + (2 * M + 2 * M ^ 2)) * (2 * M + 2 * M ^ 2) * h ^ 4 := by ring
        _ ≤ Real.exp (8 * M) * (C_p + (2 * M + 2 * M ^ 2)) * (2 * M + 2 * M ^ 2) * h ^ 3 :=
            mul_le_mul_of_nonneg_left hh4_le_h3 (by positivity)
    dsimp only [C_inv]
    linarith [norm_add_le (-(Pinv * (P - (1 + (h ^ 2) • F)))) ((h ^ 2) • ((1 - Pinv) * F))]
  set C_odd : ℝ := (C_p + C_inv) / 2
  have hCodd : 0 ≤ C_odd := by
    have : 0 ≤ C_inv := by positivity
    positivity
  refine ⟨C_odd, hCodd, ?_⟩
  have hodd_id : (h ^ 2)⁻¹ • ((1 / 2 : ℝ) • (P - Pinv)) - F =
      (h ^ 2)⁻¹ • ((1 / 2 : ℝ) • ((P - (1 + (h ^ 2) • F)) - (Pinv - (1 - (h ^ 2) • F)))) := by
    have h1 : (P - (1 + (h ^ 2) • F)) - (Pinv - (1 - (h ^ 2) • F)) =
        (P - Pinv) - (2 * h ^ 2) • F := by
      rw [mul_smul, two_smul]; abel
    rw [h1, smul_sub (1 / 2 : ℝ) (P - Pinv), smul_sub (h ^ 2)⁻¹ ((1 / 2 : ℝ) • (P - Pinv)),
        smul_smul (1 / 2 : ℝ) (2 * h ^ 2) F, smul_smul (h ^ 2)⁻¹ ((1 / 2 : ℝ) * (2 * h ^ 2)) F]
    have hcancel : (h ^ 2)⁻¹ * ((1 / 2 : ℝ) * (2 * h ^ 2)) = 1 := by
      field_simp [ne_of_gt hh0]
    rw [hcancel, one_smul]
  rw [hodd_id, norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs,
      abs_of_pos (inv_pos.mpr (sq_pos_of_pos hh0)),
      abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
  have hsub := norm_sub_le (P - (1 + (h ^ 2) • F)) (Pinv - (1 - (h ^ 2) • F))
  have hnum : (1 / 2 : ℝ) * ‖(P - (1 + (h ^ 2) • F)) - (Pinv - (1 - (h ^ 2) • F))‖ ≤
      C_odd * h ^ 3 := by
    dsimp only [C_odd]; linarith
  calc (h ^ 2)⁻¹ * ((1 / 2 : ℝ) * ‖(P - (1 + (h ^ 2) • F)) - (Pinv - (1 - (h ^ 2) • F))‖)
      ≤ (h ^ 2)⁻¹ * (C_odd * h ^ 3) := mul_le_mul_of_nonneg_left hnum (by positivity)
    _ = C_odd * h := by field_simp [ne_of_gt hh0]

end NoncommutingPlaquetteExp

/-! ## Part 2: Exact 1D & 4D Torus Riemann-Sum `O(h)` Error Bounds (Eqs. 19–22) -/

section RiemannSums

private theorem continuous_of_lip {f : ℝ → ℝ} {K : ℝ} (hK : 0 ≤ K)
    (hLip : ∀ x y : ℝ, |f x - f y| ≤ K * |x - y|) : Continuous f := by
  rw [Metric.continuous_iff]
  intro x ε hε
  refine ⟨ε / (K + 1), by positivity, fun y hy => ?_⟩
  rw [Real.dist_eq] at hy ⊢
  have h1 : |f y - f x| ≤ K * |y - x| := hLip y x
  have h2 : K * |y - x| ≤ K * (ε / (K + 1)) :=
    mul_le_mul_of_nonneg_left (le_of_lt hy) hK
  have h3 : K * (ε / (K + 1)) < ε := by
    rw [mul_div_assoc', div_lt_iff₀ (by linarith)]
    nlinarith
  linarith

/-- **Sharp 1D Riemann-Sum Error Bound (`K / (2 L)`)**:
    For ANY `K`-Lipschitz function `g : ℝ → ℝ` on `ℝ` (`K ≥ 0`) and any `L ≥ 1`,
    `|(1 / L) * ∑_{k : Fin L} g (k / L) - ∫ x in 0..1, g x| ≤ K / (2 * L)`. -/
theorem riemann_sum_1d_error_le (L : ℕ) [NeZero L] (g : ℝ → ℝ) {K : ℝ}
    (hK : 0 ≤ K) (hLip : ∀ x y : ℝ, |g x - g y| ≤ K * |x - y|) :
    |(1 / (L : ℝ)) * (∑ k : Fin L, g ((k.val : ℝ) / (L : ℝ))) - ∫ x in (0 : ℝ)..1, g x| ≤
      K / (2 * (L : ℝ)) := by
  have hLpos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr (NeZero.pos L)
  have hcont : Continuous g := continuous_of_lip hK hLip
  let a : ℕ → ℝ := fun k => (k : ℝ) / (L : ℝ)
  have ha0 : a 0 = 0 := by simp [a]
  have haL : a L = 1 := by simp [a]
  have hint_split :
      ∫ x in (0 : ℝ)..1, g x = ∑ k ∈ Finset.range L, ∫ x in a k..a (k + 1), g x := by
    rw [← ha0, ← haL]
    exact (intervalIntegral.sum_integral_adjacent_intervals (fun k _ => hcont.intervalIntegrable _ _)).symm
  have hsum_fin :
      (1 / (L : ℝ)) * (∑ k : Fin L, g ((k.val : ℝ) / (L : ℝ))) =
        ∑ k ∈ Finset.range L, ∫ _x in a k..a (k + 1), g (a k) := by
    rw [Fin.sum_univ_eq_sum_range (fun k => g ((k : ℝ) / (L : ℝ))), Finset.mul_sum]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [intervalIntegral.integral_const, smul_eq_mul]
    have hstep : a (k + 1) - a k = 1 / (L : ℝ) := by
      dsimp only [a]; push_cast; field_simp [ne_of_gt hLpos]; ring
    rw [hstep]
  rw [hsum_fin, hint_split, ← Finset.sum_sub_distrib]
  have hcell : ∀ k ∈ Finset.range L,
      |(∫ _x in a k..a (k + 1), g (a k)) - ∫ x in a k..a (k + 1), g x| ≤
        K / (2 * (L : ℝ) ^ 2) := by
    intro k _
    have hle : a k ≤ a (k + 1) := by
      dsimp only [a]; push_cast; exact div_le_div_of_nonneg_right (by linarith) (le_of_lt hLpos)
    rw [← intervalIntegral.integral_sub (intervalIntegrable_const) (hcont.intervalIntegrable _ _)]
    calc |∫ x in a k..a (k + 1), (g (a k) - g x)|
        ≤ ∫ x in a k..a (k + 1), |g (a k) - g x| :=
          intervalIntegral.abs_integral_le_integral_abs hle
      _ ≤ ∫ x in a k..a (k + 1), K * (x - a k) := by
          apply intervalIntegral.integral_mono_on hle
          · exact (continuous_const.sub hcont).abs.intervalIntegrable _ _
          · exact (continuous_const.mul (continuous_id.sub continuous_const)).intervalIntegrable _ _
          · intro x hx
            have h1 := hLip (a k) x
            have h2 : |a k - x| = x - a k := by
              rw [abs_sub_comm, abs_of_nonneg (sub_nonneg.mpr hx.1)]
            rwa [h2] at h1
      _ = K * ((a (k + 1) - a k) ^ 2 / 2) := by
          have hderiv : ∀ x ∈ Set.uIcc (a k) (a (k + 1)),
              HasDerivAt (fun s : ℝ => K * ((s - a k) ^ 2 / 2)) (K * (x - a k)) x := by
            intro x _
            have h1 : HasDerivAt (fun s : ℝ => s - a k) 1 x := (hasDerivAt_id x).sub_const (a k)
            have h2 : HasDerivAt (fun s : ℝ => (s - a k) ^ 2) (2 * (x - a k) ^ (2 - 1) * 1) x :=
              h1.pow 2
            have h3 : HasDerivAt (fun s : ℝ => (s - a k) ^ 2 / 2) ((2 * (x - a k) ^ (2 - 1) * 1) / 2) x :=
              h2.div_const 2
            convert h3.const_mul K using 1
            norm_num
          rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hderiv
              ((continuous_const.mul (continuous_id.sub continuous_const)).intervalIntegrable _ _)]
          ring
      _ = K / (2 * (L : ℝ) ^ 2) := by
          have hstep : a (k + 1) - a k = 1 / (L : ℝ) := by
            dsimp only [a]; push_cast; field_simp [ne_of_gt hLpos]; ring
          rw [hstep]; field_simp [ne_of_gt hLpos]
  calc |∑ k ∈ Finset.range L, ((∫ _x in a k..a (k + 1), g (a k)) - ∫ x in a k..a (k + 1), g x)|
      ≤ ∑ k ∈ Finset.range L, |(∫ _x in a k..a (k + 1), g (a k)) - ∫ x in a k..a (k + 1), g x| :=
        Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ _k ∈ Finset.range L, (K / (2 * (L : ℝ) ^ 2)) := Finset.sum_le_sum hcell
    _ = (L : ℝ) * (K / (2 * (L : ℝ) ^ 2)) := by simp
    _ = K / (2 * (L : ℝ)) := by field_simp [ne_of_gt hLpos]

/-- **Exact 4D Periodic Torus Riemann-Sum `O(h)` Error Bound (Eq. 19)**:
    For ANY 4D `K`-Lipschitz action density `Φ : (Fin 4 → ℝ) → ℝ`
    (`|Φ x - Φ y| ≤ K * ∑ μ, |x μ - y μ|`) and any `L ≥ 1` (`h = 1 / L`),
    the 4D Riemann sum on `T4 L` approximates the iterated 4D integral on `[0, 1]⁴`
    to within `2 * K * h`. -/
theorem riemann_sum_4d_error_le (L : ℕ) [NeZero L] (Φ : (Fin 4 → ℝ) → ℝ) {K : ℝ}
    (hK : 0 ≤ K) (hLip : ∀ x y : Fin 4 → ℝ, |Φ x - Φ y| ≤ K * ∑ μ : Fin 4, |x μ - y μ|) :
    |(1 / (L : ℝ)) ^ 4 * (∑ x : T4 L, Φ (fun μ => ((x μ).val : ℝ) / (L : ℝ))) -
      ∫ x₀ in (0 : ℝ)..1, ∫ x₁ in (0 : ℝ)..1, ∫ x₂ in (0 : ℝ)..1, ∫ x₃ in (0 : ℝ)..1,
        Φ ![x₀, x₁, x₂, x₃]| ≤
      2 * K * (1 / (L : ℝ)) := by
  have hLpos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr (NeZero.pos L)
  set h : ℝ := 1 / (L : ℝ)
  have hhpos : 0 < h := by positivity
  let I₃ : ℝ → ℝ → ℝ → ℝ := fun x₀ x₁ x₂ => ∫ x₃ in (0 : ℝ)..1, Φ ![x₀, x₁, x₂, x₃]
  let I₂ : ℝ → ℝ → ℝ := fun x₀ x₁ => ∫ x₂ in (0 : ℝ)..1, I₃ x₀ x₁ x₂
  let I₁ : ℝ → ℝ := fun x₀ => ∫ x₁ in (0 : ℝ)..1, I₂ x₀ x₁
  have hLip3 : ∀ x₀ x₁ x₂ y z, |Φ ![x₀, x₁, x₂, y] - Φ ![x₀, x₁, x₂, z]| ≤ K * |y - z| := by
    intro x₀ x₁ x₂ y z
    have := hLip ![x₀, x₁, x₂, y] ![x₀, x₁, x₂, z]
    simpa [Fin.sum_univ_four] using this
  have hLip_I3 : ∀ x₀ x₁ y z, |I₃ x₀ x₁ y - I₃ x₀ x₁ z| ≤ K * |y - z| := by
    intro x₀ x₁ y z
    dsimp only [I₃]
    have hc : ∀ w : ℝ, Continuous (fun t : ℝ => Φ ![x₀, x₁, w, t]) :=
      fun w => continuous_of_lip hK (hLip3 x₀ x₁ w)
    rw [← intervalIntegral.integral_sub ((hc y).intervalIntegrable _ _) ((hc z).intervalIntegrable _ _)]
    calc |∫ t in (0 : ℝ)..1, (Φ ![x₀, x₁, y, t] - Φ ![x₀, x₁, z, t])|
        ≤ ∫ t in (0 : ℝ)..1, |Φ ![x₀, x₁, y, t] - Φ ![x₀, x₁, z, t]| :=
          intervalIntegral.abs_integral_le_integral_abs (by norm_num)
      _ ≤ ∫ _t in (0 : ℝ)..1, K * |y - z| := by
          apply intervalIntegral.integral_mono_on (by norm_num)
          · exact ((hc y).sub (hc z)).abs.intervalIntegrable _ _
          · exact intervalIntegrable_const
          · intro t _
            have := hLip ![x₀, x₁, y, t] ![x₀, x₁, z, t]
            simpa [Fin.sum_univ_four] using this
      _ = K * |y - z| := by simp
  have hLip_I2 : ∀ x₀ y z, |I₂ x₀ y - I₂ x₀ z| ≤ K * |y - z| := by
    intro x₀ y z
    dsimp only [I₂]
    have hc : ∀ w : ℝ, Continuous (fun t : ℝ => I₃ x₀ w t) :=
      fun w => continuous_of_lip hK (hLip_I3 x₀ w)
    rw [← intervalIntegral.integral_sub ((hc y).intervalIntegrable _ _) ((hc z).intervalIntegrable _ _)]
    calc |∫ t in (0 : ℝ)..1, (I₃ x₀ y t - I₃ x₀ z t)|
        ≤ ∫ t in (0 : ℝ)..1, |I₃ x₀ y t - I₃ x₀ z t| :=
          intervalIntegral.abs_integral_le_integral_abs (by norm_num)
      _ ≤ ∫ _t in (0 : ℝ)..1, K * |y - z| := by
          apply intervalIntegral.integral_mono_on (by norm_num)
          · exact ((hc y).sub (hc z)).abs.intervalIntegrable _ _
          · exact intervalIntegrable_const
          · intro t _
            dsimp only [I₃]
            have hc3 : ∀ w : ℝ, Continuous (fun s : ℝ => Φ ![x₀, w, t, s]) :=
              fun w => continuous_of_lip hK (hLip3 x₀ w t)
            rw [← intervalIntegral.integral_sub ((hc3 y).intervalIntegrable _ _) ((hc3 z).intervalIntegrable _ _)]
            calc |∫ s in (0 : ℝ)..1, (Φ ![x₀, y, t, s] - Φ ![x₀, z, t, s])|
                ≤ ∫ s in (0 : ℝ)..1, |Φ ![x₀, y, t, s] - Φ ![x₀, z, t, s]| :=
                  intervalIntegral.abs_integral_le_integral_abs (by norm_num)
              _ ≤ ∫ _s in (0 : ℝ)..1, K * |y - z| := by
                  apply intervalIntegral.integral_mono_on (by norm_num)
                  · exact ((hc3 y).sub (hc3 z)).abs.intervalIntegrable _ _
                  · exact intervalIntegrable_const
                  · intro s _
                    have := hLip ![x₀, y, t, s] ![x₀, z, t, s]
                    simpa [Fin.sum_univ_four] using this
              _ = K * |y - z| := by simp
      _ = K * |y - z| := by simp
  have hLip_I1 : ∀ y z, |I₁ y - I₁ z| ≤ K * |y - z| := by
    intro y z
    dsimp only [I₁]
    have hc : ∀ w : ℝ, Continuous (fun t : ℝ => I₂ w t) :=
      fun w => continuous_of_lip hK (hLip_I2 w)
    rw [← intervalIntegral.integral_sub ((hc y).intervalIntegrable _ _) ((hc z).intervalIntegrable _ _)]
    calc |∫ t in (0 : ℝ)..1, (I₂ y t - I₂ z t)|
        ≤ ∫ t in (0 : ℝ)..1, |I₂ y t - I₂ z t| :=
          intervalIntegral.abs_integral_le_integral_abs (by norm_num)
      _ ≤ ∫ _t in (0 : ℝ)..1, K * |y - z| := by
          apply intervalIntegral.integral_mono_on (by norm_num)
          · exact ((hc y).sub (hc z)).abs.intervalIntegrable _ _
          · exact intervalIntegrable_const
          · intro t _
            dsimp only [I₂]
            have hc2 : ∀ w : ℝ, Continuous (fun s : ℝ => I₃ w t s) :=
              fun w => continuous_of_lip hK (hLip_I3 w t)
            rw [← intervalIntegral.integral_sub ((hc2 y).intervalIntegrable _ _) ((hc2 z).intervalIntegrable _ _)]
            calc |∫ s in (0 : ℝ)..1, (I₃ y t s - I₃ z t s)|
                ≤ ∫ s in (0 : ℝ)..1, |I₃ y t s - I₃ z t s| :=
                  intervalIntegral.abs_integral_le_integral_abs (by norm_num)
              _ ≤ ∫ _s in (0 : ℝ)..1, K * |y - z| := by
                  apply intervalIntegral.integral_mono_on (by norm_num)
                  · exact ((hc2 y).sub (hc2 z)).abs.intervalIntegrable _ _
                  · exact intervalIntegrable_const
                  · intro s _
                    dsimp only [I₃]
                    have hc3 : ∀ w : ℝ, Continuous (fun r : ℝ => Φ ![w, t, s, r]) :=
                      fun w => continuous_of_lip hK (hLip3 w t s)
                    rw [← intervalIntegral.integral_sub ((hc3 y).intervalIntegrable _ _) ((hc3 z).intervalIntegrable _ _)]
                    calc |∫ r in (0 : ℝ)..1, (Φ ![y, t, s, r] - Φ ![z, t, s, r])|
                        ≤ ∫ r in (0 : ℝ)..1, |Φ ![y, t, s, r] - Φ ![z, t, s, r]| :=
                          intervalIntegral.abs_integral_le_integral_abs (by norm_num)
                      _ ≤ ∫ _r in (0 : ℝ)..1, K * |y - z| := by
                          apply intervalIntegral.integral_mono_on (by norm_num)
                          · exact ((hc3 y).sub (hc3 z)).abs.intervalIntegrable _ _
                          · exact intervalIntegrable_const
                          · intro r _
                            have := hLip ![y, t, s, r] ![z, t, s, r]
                            simpa [Fin.sum_univ_four] using this
                      _ = K * |y - z| := by simp
              _ = K * |y - z| := by simp
      _ = K * |y - z| := by simp
  let S₄ : ℝ := h ^ 4 * ∑ x : T4 L, Φ (fun μ => ((x μ).val : ℝ) / (L : ℝ))
  let S₃ : ℝ := h ^ 3 * ∑ k₀ : Fin L, ∑ k₁ : Fin L, ∑ k₂ : Fin L,
    I₃ ((k₀.val : ℝ) / (L : ℝ)) ((k₁.val : ℝ) / (L : ℝ)) ((k₂.val : ℝ) / (L : ℝ))
  let S₂ : ℝ := h ^ 2 * ∑ k₀ : Fin L, ∑ k₁ : Fin L,
    I₂ ((k₀.val : ℝ) / (L : ℝ)) ((k₁.val : ℝ) / (L : ℝ))
  let S₁ : ℝ := h * ∑ k₀ : Fin L, I₁ ((k₀.val : ℝ) / (L : ℝ))
  let S₀ : ℝ := ∫ x₀ in (0 : ℝ)..1, I₁ x₀
  have hS4_eq : S₄ = h ^ 3 * ∑ k₀ : Fin L, ∑ k₁ : Fin L, ∑ k₂ : Fin L,
      (h * ∑ k₃ : Fin L, Φ ![((k₀.val : ℝ) / (L : ℝ)), ((k₁.val : ℝ) / (L : ℝ)),
                             ((k₂.val : ℝ) / (L : ℝ)), ((k₃.val : ℝ) / (L : ℝ))]) := by
    dsimp only [S₄]
    have hcard :
        ∑ x : T4 L, Φ (fun μ => ((x μ).val : ℝ) / (L : ℝ)) =
          ∑ k₀ : Fin L, ∑ k₁ : Fin L, ∑ k₂ : Fin L, ∑ k₃ : Fin L,
            Φ ![((k₀.val : ℝ) / (L : ℝ)), ((k₁.val : ℝ) / (L : ℝ)),
                ((k₂.val : ℝ) / (L : ℝ)), ((k₃.val : ℝ) / (L : ℝ))] := by
      let e : (Fin L × Fin L × Fin L × Fin L) ≃ T4 L :=
        { toFun := fun p => ![p.1, p.2.1, p.2.2.1, p.2.2.2]
          invFun := fun x => (x 0, x 1, x 2, x 3)
          left_inv := fun ⟨a, b, c, d⟩ => rfl
          right_inv := fun x => by funext μ; fin_cases μ <;> rfl }
      rw [← Equiv.sum_comp e]
      simp only [Fintype.sum_prod_type]
      refine Finset.sum_congr rfl fun k₀ _ => Finset.sum_congr rfl fun k₁ _ =>
        Finset.sum_congr rfl fun k₂ _ => Finset.sum_congr rfl fun k₃ _ => ?_
      congr 1; funext μ; fin_cases μ <;> rfl
    rw [hcard]
    simp_rw [← Finset.mul_sum]
    ring
  have hd43 : |S₄ - S₃| ≤ K / (2 * (L : ℝ)) := by
    rw [hS4_eq]
    dsimp only [S₃]
    rw [← mul_sub, abs_mul, abs_of_pos (by positivity : 0 < h ^ 3)]
    simp_rw [← Finset.sum_sub_distrib]
    have hsum_le :
        |∑ k₀ : Fin L, ∑ k₁ : Fin L, ∑ k₂ : Fin L,
          ((h * ∑ k₃ : Fin L, Φ ![((k₀.val : ℝ) / (L : ℝ)), ((k₁.val : ℝ) / (L : ℝ)),
                                  ((k₂.val : ℝ) / (L : ℝ)), ((k₃.val : ℝ) / (L : ℝ))]) -
           I₃ ((k₀.val : ℝ) / (L : ℝ)) ((k₁.val : ℝ) / (L : ℝ)) ((k₂.val : ℝ) / (L : ℝ)))| ≤
        (L : ℝ) ^ 3 * (K / (2 * (L : ℝ))) := by
      calc _ ≤ ∑ k₀ : Fin L, ∑ k₁ : Fin L, ∑ k₂ : Fin L,
                |(h * ∑ k₃ : Fin L, Φ ![((k₀.val : ℝ) / (L : ℝ)), ((k₁.val : ℝ) / (L : ℝ)),
                                        ((k₂.val : ℝ) / (L : ℝ)), ((k₃.val : ℝ) / (L : ℝ))]) -
                 I₃ ((k₀.val : ℝ) / (L : ℝ)) ((k₁.val : ℝ) / (L : ℝ)) ((k₂.val : ℝ) / (L : ℝ))| := by
                refine le_trans (Finset.abs_sum_le_sum_abs _ _) (Finset.sum_le_sum fun _ _ => ?_)
                refine le_trans (Finset.abs_sum_le_sum_abs _ _) (Finset.sum_le_sum fun _ _ => ?_)
                exact Finset.abs_sum_le_sum_abs _ _
        _ ≤ ∑ _k₀ : Fin L, ∑ _k₁ : Fin L, ∑ _k₂ : Fin L, (K / (2 * (L : ℝ))) := by
                refine Finset.sum_le_sum fun k₀ _ => Finset.sum_le_sum fun k₁ _ =>
                  Finset.sum_le_sum fun k₂ _ => ?_
                exact riemann_sum_1d_error_le L
                  (fun t => Φ ![((k₀.val : ℝ) / (L : ℝ)), ((k₁.val : ℝ) / (L : ℝ)),
                                ((k₂.val : ℝ) / (L : ℝ)), t])
                  hK (hLip3 _ _ _)
        _ = (L : ℝ) ^ 3 * (K / (2 * (L : ℝ))) := by simp [Fintype.card_fin]; ring
    calc h ^ 3 * _ ≤ h ^ 3 * ((L : ℝ) ^ 3 * (K / (2 * (L : ℝ)))) :=
          mul_le_mul_of_nonneg_left hsum_le (by positivity)
      _ = K / (2 * (L : ℝ)) := by dsimp only [h]; field_simp [ne_of_gt hLpos]
  have hd32 : |S₃ - S₂| ≤ K / (2 * (L : ℝ)) := by
    have hS3_eq : S₃ = h ^ 2 * ∑ k₀ : Fin L, ∑ k₁ : Fin L,
        (h * ∑ k₂ : Fin L, I₃ ((k₀.val : ℝ) / (L : ℝ)) ((k₁.val : ℝ) / (L : ℝ)) ((k₂.val : ℝ) / (L : ℝ))) := by
      dsimp only [S₃]; simp_rw [← Finset.mul_sum]; ring
    rw [hS3_eq]
    dsimp only [S₂]
    rw [← mul_sub, abs_mul, abs_of_pos (by positivity : 0 < h ^ 2)]
    simp_rw [← Finset.sum_sub_distrib]
    have hsum_le :
        |∑ k₀ : Fin L, ∑ k₁ : Fin L,
          ((h * ∑ k₂ : Fin L, I₃ ((k₀.val : ℝ) / (L : ℝ)) ((k₁.val : ℝ) / (L : ℝ)) ((k₂.val : ℝ) / (L : ℝ))) -
           I₂ ((k₀.val : ℝ) / (L : ℝ)) ((k₁.val : ℝ) / (L : ℝ)))| ≤
        (L : ℝ) ^ 2 * (K / (2 * (L : ℝ))) := by
      calc _ ≤ ∑ k₀ : Fin L, ∑ k₁ : Fin L,
                |(h * ∑ k₂ : Fin L, I₃ ((k₀.val : ℝ) / (L : ℝ)) ((k₁.val : ℝ) / (L : ℝ)) ((k₂.val : ℝ) / (L : ℝ))) -
                 I₂ ((k₀.val : ℝ) / (L : ℝ)) ((k₁.val : ℝ) / (L : ℝ))| := by
                refine le_trans (Finset.abs_sum_le_sum_abs _ _) (Finset.sum_le_sum fun _ _ => ?_)
                exact Finset.abs_sum_le_sum_abs _ _
        _ ≤ ∑ _k₀ : Fin L, ∑ _k₁ : Fin L, (K / (2 * (L : ℝ))) := by
                refine Finset.sum_le_sum fun k₀ _ => Finset.sum_le_sum fun k₁ _ => ?_
                exact riemann_sum_1d_error_le L
                  (fun t => I₃ ((k₀.val : ℝ) / (L : ℝ)) ((k₁.val : ℝ) / (L : ℝ)) t)
                  hK (hLip_I3 _ _)
        _ = (L : ℝ) ^ 2 * (K / (2 * (L : ℝ))) := by simp [Fintype.card_fin]; ring
    calc h ^ 2 * _ ≤ h ^ 2 * ((L : ℝ) ^ 2 * (K / (2 * (L : ℝ)))) :=
          mul_le_mul_of_nonneg_left hsum_le (by positivity)
      _ = K / (2 * (L : ℝ)) := by dsimp only [h]; field_simp [ne_of_gt hLpos]
  have hd21 : |S₂ - S₁| ≤ K / (2 * (L : ℝ)) := by
    have hS2_eq : S₂ = h * ∑ k₀ : Fin L,
        (h * ∑ k₁ : Fin L, I₂ ((k₀.val : ℝ) / (L : ℝ)) ((k₁.val : ℝ) / (L : ℝ))) := by
      dsimp only [S₂]; simp_rw [← Finset.mul_sum]; ring
    rw [hS2_eq]
    dsimp only [S₁]
    rw [← mul_sub, abs_mul, abs_of_pos hhpos]
    simp_rw [← Finset.sum_sub_distrib]
    have hsum_le :
        |∑ k₀ : Fin L,
          ((h * ∑ k₁ : Fin L, I₂ ((k₀.val : ℝ) / (L : ℝ)) ((k₁.val : ℝ) / (L : ℝ))) -
           I₁ ((k₀.val : ℝ) / (L : ℝ)))| ≤
        (L : ℝ) * (K / (2 * (L : ℝ))) := by
      calc _ ≤ ∑ k₀ : Fin L,
                |(h * ∑ k₁ : Fin L, I₂ ((k₀.val : ℝ) / (L : ℝ)) ((k₁.val : ℝ) / (L : ℝ))) -
                 I₁ ((k₀.val : ℝ) / (L : ℝ))| := Finset.abs_sum_le_sum_abs _ _
        _ ≤ ∑ _k₀ : Fin L, (K / (2 * (L : ℝ))) := by
                refine Finset.sum_le_sum fun k₀ _ => ?_
                exact riemann_sum_1d_error_le L (fun t => I₂ ((k₀.val : ℝ) / (L : ℝ)) t)
                  hK (hLip_I2 _)
        _ = (L : ℝ) * (K / (2 * (L : ℝ))) := by simp [Fintype.card_fin]
    calc h * _ ≤ h * ((L : ℝ) * (K / (2 * (L : ℝ)))) :=
          mul_le_mul_of_nonneg_left hsum_le (le_of_lt hhpos)
      _ = K / (2 * (L : ℝ)) := by dsimp only [h]; field_simp [ne_of_gt hLpos]
  have hd10 : |S₁ - S₀| ≤ K / (2 * (L : ℝ)) :=
    riemann_sum_1d_error_le L I₁ hK hLip_I1
  have htel : S₄ - S₀ = (S₄ - S₃) + (S₃ - S₂) + (S₂ - S₁) + (S₁ - S₀) := by ring
  change |S₄ - S₀| ≤ 2 * K * h
  rw [htel]
  have t1 := abs_add_le ((S₄ - S₃) + (S₃ - S₂) + (S₂ - S₁)) (S₁ - S₀)
  have t2 := abs_add_le ((S₄ - S₃) + (S₃ - S₂)) (S₂ - S₁)
  have t3 := abs_add_le (S₄ - S₃) (S₃ - S₂)
  have h4 : 4 * (K / (2 * (L : ℝ))) = 2 * K * h := by
    dsimp only [h]; field_simp [ne_of_gt hLpos]; ring
  linarith

/-- **Discrete Action Continuum Limit `O(h)` (Eq. 20 of `finite_probe_completion.md`)**:
    Combines pointwise `O(h)` plaquette-to-curvature approximation (`|L_h x - Φ (x / L)| ≤ C_p * h`)
    with `riemann_sum_4d_error_le` to yield `|h⁴ ∑_{x ∈ T4 L} L_h x - I_cont| ≤ (C_p + 2 * K) * h`. -/
theorem discrete_action_continuum_error_eq20 (L : ℕ) [NeZero L]
    (L_h : T4 L → ℝ) (Φ : (Fin 4 → ℝ) → ℝ) {C_p K : ℝ}
    (hK : 0 ≤ K)
    (hLip : ∀ x y : Fin 4 → ℝ, |Φ x - Φ y| ≤ K * ∑ μ : Fin 4, |x μ - y μ|)
    (hpt : ∀ x : T4 L, |L_h x - Φ (fun μ => ((x μ).val : ℝ) / (L : ℝ))| ≤ C_p * (1 / (L : ℝ))) :
    |(1 / (L : ℝ)) ^ 4 * (∑ x : T4 L, L_h x) -
      ∫ x₀ in (0 : ℝ)..1, ∫ x₁ in (0 : ℝ)..1, ∫ x₂ in (0 : ℝ)..1, ∫ x₃ in (0 : ℝ)..1,
        Φ ![x₀, x₁, x₂, x₃]| ≤
      (C_p + 2 * K) * (1 / (L : ℝ)) := by
  have hLpos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr (NeZero.pos L)
  set h : ℝ := 1 / (L : ℝ)
  set I_cont : ℝ := ∫ x₀ in (0 : ℝ)..1, ∫ x₁ in (0 : ℝ)..1, ∫ x₂ in (0 : ℝ)..1, ∫ x₃ in (0 : ℝ)..1,
    Φ ![x₀, x₁, x₂, x₃]
  set R_h : ℝ := h ^ 4 * ∑ x : T4 L, Φ (fun μ => ((x μ).val : ℝ) / (L : ℝ))
  have h1 : |h ^ 4 * (∑ x : T4 L, L_h x) - R_h| ≤ C_p * h := by
    dsimp only [R_h]
    rw [← mul_sub, ← Finset.sum_sub_distrib, abs_mul, abs_of_pos (by positivity : 0 < h ^ 4)]
    calc h ^ 4 * |∑ x : T4 L, (L_h x - Φ (fun μ => ((x μ).val : ℝ) / (L : ℝ)))|
        ≤ h ^ 4 * ∑ x : T4 L, |L_h x - Φ (fun μ => ((x μ).val : ℝ) / (L : ℝ))| :=
          mul_le_mul_of_nonneg_left (Finset.abs_sum_le_sum_abs _ _) (by positivity)
      _ ≤ h ^ 4 * ∑ _x : T4 L, (C_p * h) :=
          mul_le_mul_of_nonneg_left (Finset.sum_le_sum fun x _ => hpt x) (by positivity)
      _ = h ^ 4 * ((L : ℝ) ^ 4 * (C_p * h)) := by
          simp [T4, Fintype.card_fin]
      _ = C_p * h := by
          dsimp only [h]; field_simp [ne_of_gt hLpos]
  have h2 : |R_h - I_cont| ≤ 2 * K * h := riemann_sum_4d_error_le L Φ hK hLip
  have hsplit : h ^ 4 * (∑ x : T4 L, L_h x) - I_cont =
      (h ^ 4 * (∑ x : T4 L, L_h x) - R_h) + (R_h - I_cont) := by ring
  rw [hsplit]
  linarith [abs_add_le (h ^ 4 * (∑ x : T4 L, L_h x) - R_h) (R_h - I_cont)]

end RiemannSums

/-! ## Part 3: End-to-End `probe_law` Master Theorem -/

section EndToEndMaster

/-- **End-to-End `probe_law` `O(h^{2/3})` Convergence Theorem**:
    Unites smooth continuum limit (Eqs. 17–22), rough-field stability without `h15` or `hc`
    (Eqs. 14–16), and centered contrast optimal schedule `ε = r, r³ = h` (Eq. 23) into a
    single end-to-end bound. -/
theorem probe_law_end_to_end_optimal_rate
    {r C_sm C_r C_sec M e_p e_m Ip_A Ip_B Im_A Im_B Ip_lim Im_lim DI_g : ℝ}
    (hr : 0 < r) (hCsm : 0 ≤ C_sm) (hCr : 0 ≤ C_r) (he_p0 : 0 ≤ e_p) (he_m0 : 0 ≤ e_m)
    (hep : e_p ≤ M * (r ^ 3) ^ 2) (hem : e_m ≤ M * (r ^ 3) ^ 2)
    (hrough_p : |Ip_A - Ip_B| ≤ C_r * (e_p / r ^ 3 + r ^ 3))
    (hrough_m : |Im_A - Im_B| ≤ C_r * (e_m / r ^ 3 + r ^ 3))
    (hsmooth_p : |Ip_B - Ip_lim| ≤ C_sm * r ^ 3)
    (hsmooth_m : |Im_B - Im_lim| ≤ C_sm * r ^ 3)
    (hsec : |(Ip_lim - Im_lim) / (2 * r) - DI_g| ≤ C_sec * r ^ 2) :
    |(Ip_A - Im_A) / (2 * r) - DI_g| ≤
      ((C_sm + C_r) * (1 + M) + C_sec) * r ^ 2 := by
  have hCA : 0 ≤ C_sm + C_r := add_nonneg hCsm hCr
  have hr3 : 0 < r ^ 3 := by positivity
  have hp : |Ip_A - Ip_lim| ≤ (C_sm + C_r) * (r ^ 3 + e_p / r ^ 3) := by
    have htri : |Ip_A - Ip_lim| ≤ |Ip_A - Ip_B| + |Ip_B - Ip_lim| := by
      have : Ip_A - Ip_lim = (Ip_A - Ip_B) + (Ip_B - Ip_lim) := by ring
      rw [this]; exact abs_add_le _ _
    have hnonneg : 0 ≤ e_p / r ^ 3 := div_nonneg he_p0 (le_of_lt hr3)
    nlinarith
  have hm : |Im_A - Im_lim| ≤ (C_sm + C_r) * (r ^ 3 + e_m / r ^ 3) := by
    have htri : |Im_A - Im_lim| ≤ |Im_A - Im_B| + |Im_B - Im_lim| := by
      have : Im_A - Im_lim = (Im_A - Im_B) + (Im_B - Im_lim) := by ring
      rw [this]; exact abs_add_le _ _
    have hnonneg : 0 ≤ e_m / r ^ 3 := div_nonneg he_m0 (le_of_lt hr3)
    nlinarith
  exact probe_law_eq23_optimal_rate hr hCA hep hem hp hm hsec

end EndToEndMaster

end D0.GRClosure.ProbeLawRiemannAndEndToEnd
