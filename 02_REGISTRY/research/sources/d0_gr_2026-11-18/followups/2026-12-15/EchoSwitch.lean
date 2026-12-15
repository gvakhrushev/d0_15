import Mathlib.Analysis.InnerProductSpace.LinearMap
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

/-!
Four sign settings for a coherent echo. A visible vector tensored with a
hidden vector is represented by contraction against the visible argument.
The error norm below is the operator norm of that contraction.
-/

namespace EchoSwitch

open scoped RealInnerProductSpace

variable {V H : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
  [NormedAddCommGroup H] [NormedSpace ℝ H]

noncomputable def product (v : V) (h : H) : V →L[ℝ] H :=
  (innerSL ℝ v).smulRight h

/-- Settings in the order ++, +−, −+, −−. At the other split both the
negative-σ columns and the missing coefficient acquire an extra sign. -/
noncomputable def missing (j : ℝ) (a b c d : V →L[ℝ] H) : V →L[ℝ] H :=
  a - b + j • (c - d)

noncomputable def residual (j : ℝ) (f₀ f₁ f₂ : V) (a b c d : H) : V →L[ℝ] H :=
  missing j (product (f₀ + f₁ + f₂) a) (product (f₀ + f₁ - f₂) b)
    (product (j • (f₀ - f₁ - f₂)) c) (product (j • (f₀ - f₁ + f₂)) d)

/-- Sum of the two dual vectors. It kills both τ-negative columns. -/
noncomputable def probe (x y : V) : V :=
  (‖x‖ ^ 2)⁻¹ • x + (‖y‖ ^ 2)⁻¹ • y

variable {j : ℝ} {f₀ f₁ f₂ : V} {a b c d : H}

theorem contract (hj : j ^ 2 = 1)
    (h₁ : f₁ ≠ 0) (h₂ : f₂ ≠ 0)
    (h₀₁ : ⟪f₀, f₁⟫ = 0) (h₀₂ : ⟪f₀, f₂⟫ = 0) (h₁₂ : ⟪f₁, f₂⟫ = 0) :
    residual j f₀ f₁ f₂ a b c d (probe f₁ f₂) = (2 : ℝ) • (a - c) := by
  have h₂₁ : ⟪f₂, f₁⟫ = 0 := (real_inner_comm _ _).trans h₁₂
  have one (x : V) (hx : x ≠ 0) : (‖x‖ ^ 2)⁻¹ * ‖x‖ ^ 2 = 1 :=
    inv_mul_cancel₀ (pow_ne_zero _ (norm_ne_zero_iff.mpr hx))
  have h0 : ⟪f₀, probe f₁ f₂⟫ = 0 := by
    simp [probe, inner_add_right, real_inner_smul_right, h₀₁, h₀₂]
  have h1 : ⟪f₁, probe f₁ f₂⟫ = 1 := by
    simp [probe, inner_add_right, real_inner_smul_right, h₁₂, one f₁ h₁]
  have h2 : ⟪f₂, probe f₁ f₂⟫ = 1 := by
    simp [probe, inner_add_right, real_inner_smul_right, h₂₁, one f₂ h₂]
  simp only [residual, missing, product, ContinuousLinearMap.add_apply,
    ContinuousLinearMap.sub_apply, ContinuousLinearMap.smul_apply,
    ContinuousLinearMap.smulRight_apply, innerSL_apply_apply, inner_add_left,
    inner_sub_left, real_inner_smul_left, h0, h1, h2]
  norm_num [smul_smul, smul_sub, sub_eq_add_neg]
  rw [← mul_assoc, ← sq, hj, one_mul]

/-- The missing Fourier coefficient fixes the hidden vector between ++
and −+ without assuming either hidden vector is normalized. -/
theorem exact_echo (hj : j ^ 2 = 1)
    (h₁ : f₁ ≠ 0) (h₂ : f₂ ≠ 0)
    (h₀₁ : ⟪f₀, f₁⟫ = 0) (h₀₂ : ⟪f₀, f₂⟫ = 0) (h₁₂ : ⟪f₁, f₂⟫ = 0)
    (hw : residual j f₀ f₁ f₂ a b c d = 0) : a = c := by
  have hz := contract (a := a) (b := b) (c := c) (d := d) hj h₁ h₂ h₀₁ h₀₂ h₁₂
  rw [hw, ContinuousLinearMap.zero_apply] at hz
  exact sub_eq_zero.mp ((smul_eq_zero.mp hz.symm).resolve_left (by norm_num))

theorem norm_probe_sq (h₁₂ : ⟪f₁, f₂⟫ = 0) :
    ‖probe f₁ f₂‖ ^ 2 = (‖f₁‖ ^ 2)⁻¹ + (‖f₂‖ ^ 2)⁻¹ := by
  have scaled (x : V) : ‖(‖x‖ ^ 2)⁻¹ • x‖ ^ 2 = (‖x‖ ^ 2)⁻¹ := by
    by_cases hx : x = 0
    · simp [hx]
    rw [norm_smul, norm_inv, Real.norm_of_nonneg (sq_nonneg _), mul_pow,
      sq ((‖x‖ ^ 2)⁻¹), mul_assoc, inv_mul_cancel₀ (pow_ne_zero _ (norm_ne_zero_iff.mpr hx)),
      mul_one]
  rw [probe, norm_add_sq_real, scaled, scaled, real_inner_smul_left,
    real_inner_smul_right, h₁₂]
  ring

/-- Estimate the difference using the *unnormalized* signed sum of four
columns. The inverse weights are the exact squared norm of the probe. -/
theorem echo_bound (hj : j ^ 2 = 1)
    (h₁ : f₁ ≠ 0) (h₂ : f₂ ≠ 0)
    (h₀₁ : ⟪f₀, f₁⟫ = 0) (h₀₂ : ⟪f₀, f₂⟫ = 0) (h₁₂ : ⟪f₁, f₂⟫ = 0)
    {ε : ℝ} (hr : ‖residual j f₀ f₁ f₂ a b c d‖ ≤ ε) :
    2 * ‖a - c‖ ≤ ε * √((‖f₁‖ ^ 2)⁻¹ + (‖f₂‖ ^ 2)⁻¹) := by
  have h := (residual j f₀ f₁ f₂ a b c d).le_opNorm (probe f₁ f₂)
  rw [contract hj h₁ h₂ h₀₁ h₀₂ h₁₂, norm_smul, Real.norm_of_nonneg (by norm_num : (0 : ℝ) ≤ 2)] at h
  rw [← norm_probe_sq h₁₂, Real.sqrt_sq (norm_nonneg _)]
  exact h.trans (mul_le_mul_of_nonneg_right hr (norm_nonneg _))

/-- If the actually paid maps have zero missing coefficient, the signed
sum of the ideal maps costs at most the sum of the four recovery errors. -/
theorem missing_error {A B C D A' B' C' D' : V →L[ℝ] H}
    (hj : j ^ 2 = 1) (hw : missing j A' B' C' D' = 0) :
    ‖missing j A B C D‖ ≤
      (‖A - A'‖ + ‖B - B'‖) + (‖C - C'‖ + ‖D - D'‖) := by
  have normj : ‖j‖ = 1 := by
    rcases sq_eq_one_iff.mp hj with e | e <;> simp [e]
  have sub : missing j A B C D =
      (A - A' - (B - B')) + j • (C - C' - (D - D')) := by
    calc
      _ = missing j A B C D - missing j A' B' C' D' := by rw [hw, sub_zero]
      _ = _ := by simp only [missing, smul_sub]; abel
  rw [sub]
  refine (norm_add_le _ _).trans (add_le_add (norm_sub_le _ _) ?_)
  rw [norm_smul, normj, one_mul]
  exact norm_sub_le _ _

end EchoSwitch
