import Mathlib.Tactic
import D0.Core.Phi

/-!
# Normalizing a constant vector

Book 04 uses 39 components on its chosen scalar image. The norm identity
holds in every positive dimension and for arbitrary amplitude. It cannot
infer the dimension, the projector, or a scale in GeV.
-/

namespace D0.VNext2.HiggsAnchorProjector

open D0

/-- `δ₀ = (√5 − 2)/2`, the closure defect. -/
noncomputable def δ₀ : ℝ := (Real.sqrt 5 - 2) / 2

/-- Anchor dimension `N = rank·V₁₃ = 3·13 = 39`. -/
theorem anchor_dim : 3 * 13 = 39 := by decide

private lemma sqrt5_sq : (Real.sqrt 5) ^ 2 = 5 := Real.sq_sqrt (by norm_num)

/-- `δ₀ = 1/(2φ³)` — the same closure defect used across the ledger. -/
theorem delta0_eq_phi : δ₀ = 1 / (2 * phi ^ 3) := by
  unfold δ₀ phi
  have h5 : (Real.sqrt 5) ^ 2 = 5 := sqrt5_sq
  have hs : Real.sqrt 5 > 0 := Real.sqrt_pos.mpr (by norm_num)
  field_simp
  nlinarith [h5, hs]

/-- `δ₀ > 0`. -/
theorem delta0_pos : (0 : ℝ) < δ₀ := by
  unfold δ₀
  have : (2 : ℝ) < Real.sqrt 5 := by
    have h : (2:ℝ)^2 < (Real.sqrt 5)^2 := by rw [sqrt5_sq]; norm_num
    nlinarith [Real.sqrt_nonneg 5, h]
  linarith

theorem constant_norm_sq {n : ℕ} (hn : 0 < n) (a : ℝ) :
    (n : ℝ) * (a / Real.sqrt n)^2 = a^2 := by
  rw [div_pow, Real.sq_sqrt (by positivity)]
  field_simp

theorem constant_norm {n : ℕ} (hn : 0 < n) (a : ℝ) :
    Real.sqrt (∑ _i : Fin n, (a / Real.sqrt n)^2) = |a| := by
  simp [nsmul_eq_mul, constant_norm_sq hn, Real.sqrt_sq_eq_abs]

theorem defect_norm_sq :
    (39 : ℝ) * (δ₀ / Real.sqrt 39) ^ 2 = δ₀ ^ 2 := by
  simpa using constant_norm_sq (n := 39) (by decide) δ₀

/-- Hence `‖defect‖ = δ₀`: the Euclidean norm of the `39`-component defect vector is exactly `δ₀`. -/
theorem defect_norm_eq_delta0 :
    Real.sqrt ((39 : ℝ) * (δ₀ / Real.sqrt 39) ^ 2) = δ₀ := by
  rw [defect_norm_sq, Real.sqrt_sq (le_of_lt delta0_pos)]

end D0.VNext2.HiggsAnchorProjector
