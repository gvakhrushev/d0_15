import Mathlib.Data.Matrix.Basic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Tactic

/-!
# Which linear detector reads the sine coefficient?

The direction matters. The entries at (1,0) and (0,1) give opposite
answers. A measurement also has to fix the scale. See Book 02 §02.13.h.
-/

namespace D0.Spectral

open Matrix

def seamG : Matrix (Fin 2) (Fin 2) ℝ := !![0, -1; 1, 0]

theorem seamG_sq : seamG * seamG = -1 := by
  unfold seamG
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [Matrix.mul_apply, Fin.sum_univ_two, Matrix.neg_apply]

noncomputable def seamU (θ : ℝ) : Matrix (Fin 2) (Fin 2) ℝ :=
  Real.cos θ • (1 : Matrix (Fin 2) (Fin 2) ℝ) + Real.sin θ • seamG

theorem seamU_offdiagonal (θ : ℝ) : seamU θ 1 0 = Real.sin θ := by
  unfold seamU seamG
  simp [Matrix.add_apply, Matrix.smul_apply]

theorem seamU_diagonal (θ : ℝ) : seamU θ 0 0 = Real.cos θ := by
  unfold seamU seamG
  simp [Matrix.add_apply, Matrix.smul_apply]

theorem seamU_orthogonal (θ : ℝ) : (seamU θ)ᵀ * (seamU θ) = 1 := by
  unfold seamU seamG
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [Matrix.mul_apply, Fin.sum_univ_two, Matrix.transpose_apply, Matrix.one_apply,
      Matrix.add_apply, Matrix.smul_apply] <;>
    nlinarith [Real.sin_sq_add_cos_sq θ]

theorem seamU_reverse (θ : ℝ) : seamU θ 0 1 = -Real.sin θ := by
  simp [seamU, seamG]

/-- The two calibration values are necessary and sufficient for a linear
detector to read sine on every rotation in this family. -/
theorem sine_detector (L : Matrix (Fin 2) (Fin 2) ℝ →ₗ[ℝ] ℝ) :
    (∀ θ, L (seamU θ) = Real.sin θ) ↔ L 1 = 0 ∧ L seamG = 1 := by
  constructor
  · intro h
    exact ⟨by simpa [seamU] using h 0, by simpa [seamU] using h (Real.pi / 2)⟩
  · rintro ⟨h, k⟩ θ
    simp [seamU, h, k]

end D0.Spectral
