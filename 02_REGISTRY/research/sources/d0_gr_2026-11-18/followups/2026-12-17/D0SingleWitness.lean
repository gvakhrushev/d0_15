import Mathlib.Data.Real.Basic
import Mathlib.LinearAlgebra.Matrix.SemiringInverse
import Mathlib.Tactic.Ring

/-!
One distinguished input column j of a real orthogonal matrix. Full
support is needed to identify the law on every row, but not to quantify
the weighted variance. No uniform lower bound on the weights is assumed.
-/

namespace D0SingleWitness

open Matrix

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

noncomputable def response (O : Matrix ι ι ℝ) (q : ι → ℝ) : Matrix ι ι ℝ :=
  Oᵀ * diagonal q * O

variable {O : Matrix ι ι ℝ} {q : ι → ℝ} {j : ι}

theorem mean_column (O : Matrix ι ι ℝ) (q : ι → ℝ) (j : ι) :
    response O q j j = ∑ l, O l j ^ 2 * q l := by
  rw [response, Matrix.mul_apply]
  apply Finset.sum_congr rfl
  intro l _
  rw [Matrix.mul_diagonal, Matrix.transpose_apply]
  ring

theorem reconstruct (hO : O * Oᵀ = 1) (q : ι → ℝ) :
    O * response O q = diagonal q * O := by
  rw [response, ← Matrix.mul_assoc, ← Matrix.mul_assoc, hO, Matrix.one_mul]

/-- Vanishing of the off-diagonal responses forces constancy on the
support of j. Taking j to have full support gives the whole law. -/
theorem on_support (hO : O * Oᵀ = 1)
    (h : ∀ i, i ≠ j → response O q i j = 0) {l : ι} (hl : O l j ≠ 0) :
    q l = response O q j j := by
  apply mul_right_cancel₀ hl
  calc
    q l * O l j = (O * response O q) l j := by
      rw [reconstruct hO, Matrix.diagonal_mul]
    _ = response O q j j * O l j := by
      rw [Matrix.mul_apply, Finset.sum_eq_single j, mul_comm]
      · intro i _ hij
        rw [h i hij, mul_zero]
      · intro hj
        exact (hj (Finset.mem_univ j)).elim

theorem single_witness (hO : O * Oᵀ = 1) (hs : ∀ l, O l j ≠ 0)
    (h : ∀ i, i ≠ j → response O q i j = 0) :
    ∀ l k, q l = q k := by
  intro l k
  exact (on_support hO h (hs l)).trans (on_support hO h (hs k)).symm

/-- The total squared response away from j is exactly the weighted
variance, even with some zero entries in the distinguished column. -/
theorem variance_identity (hO : O * Oᵀ = 1) (q : ι → ℝ) (j : ι) :
    ∑ l, O l j ^ 2 * (q l - response O q j j) ^ 2 =
      ∑ i ∈ Finset.univ.erase j, response O q i j ^ 2 := by
  let μ := response O q j j
  let R := response O q - μ • (1 : Matrix ι ι ℝ)
  have hor : Oᵀ * O = 1 := mul_eq_one_comm.mp hO
  have horR : (O * R)ᵀ * (O * R) = Rᵀ * R := by
    rw [Matrix.transpose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc Oᵀ O R,
      hor, Matrix.one_mul]
  have hprod : O * R = diagonal q * O - μ • O := by
    rw [show R = _ from rfl, mul_sub, reconstruct hO, Matrix.mul_smul, Matrix.mul_one]
  have hzero : R j j = 0 := by
    simp [R, μ]
  calc
    _ = ((O * R)ᵀ * (O * R)) j j := by
      rw [Matrix.mul_apply]
      apply Finset.sum_congr rfl
      intro l _
      rw [Matrix.transpose_apply, hprod, Matrix.sub_apply, Matrix.diagonal_mul,
        Matrix.smul_apply, smul_eq_mul]
      unfold μ
      ring
    _ = (Rᵀ * R) j j := by rw [horR]
    _ = _ := by
      rw [Matrix.mul_apply, ← Finset.sum_erase_add _ _ (Finset.mem_univ j),
        Matrix.transpose_apply, hzero, mul_zero, add_zero]
      apply Finset.sum_congr rfl
      intro i hi
      have hij := (Finset.mem_erase.mp hi).1
      simp [R, Matrix.one_apply_ne hij, sq]

end D0SingleWitness
