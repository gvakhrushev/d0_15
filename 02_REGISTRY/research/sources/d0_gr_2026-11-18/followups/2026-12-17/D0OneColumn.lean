import Mathlib.Data.Real.Basic
import Mathlib.Data.Matrix.Basic
import Mathlib.Tactic.Linarith

open Matrix

namespace D0OneColumn

variable {m n k a : Type*} [Fintype m] [Fintype n] [Fintype k] [Fintype a]

theorem naturality (F : Matrix m m ℝ) (F₀ : Matrix n n ℝ)
    (π : Matrix n m ℝ) (W : Matrix m n ℝ)
    (hF : Fᵀ = F) (h₀ : F₀ᵀ = F₀) (hπ : π = Wᵀ)
    (desc : π * F = F₀ * π) :
    F * W = W * F₀ := by
  have h := congrArg Matrix.transpose desc
  simpa only [transpose_mul, hπ, transpose_transpose, hF, h₀] using h

theorem compressed (P Q : Matrix m m ℝ) (R₀ : Matrix n n ℝ) (W : Matrix m n ℝ)
    (hP : Pᵀ = P) (hQ : Qᵀ = Q) (h₀ : R₀ᵀ = R₀) (live : P * W = W)
    (desc : Wᵀ * (P * Q * P) = R₀ * Wᵀ) :
    P * Q * W = W * R₀ := by
  have sym : (P * Q * P)ᵀ = P * Q * P := by
    rw [transpose_mul, transpose_mul, hP, hQ, Matrix.mul_assoc]
  have h := naturality _ _ _ _ sym h₀ rfl desc
  rwa [Matrix.mul_assoc (P*Q) P W, live] at h

omit [Fintype n] in
theorem norm_on_column (L : Matrix k m ℝ) (W : Matrix m n ℝ)
    (desc : Wᵀ * (Lᵀ * L) = Wᵀ) :
    Lᵀ * L * W = W := by
  have h := congrArg Matrix.transpose desc
  simpa only [transpose_mul, transpose_transpose] using h

theorem spanning [DecidableEq m] (L : Matrix k m ℝ)
    (B : Matrix m a ℝ) (C : Matrix a m ℝ)
    (onColumns : Lᵀ * L * B = B) (span : B * C = 1) :
    Lᵀ * L = 1 := by
  have h := congrArg (fun A : Matrix m a ℝ => A * C) onColumns
  change Lᵀ * L * B * C = B * C at h
  rwa [Matrix.mul_assoc, span, Matrix.mul_one] at h

theorem gram_spanning [DecidableEq m] (L : Matrix k m ℝ)
    (B : Matrix m a ℝ) (C : Matrix a m ℝ) (g : ℝ)
    (gram : Bᵀ * Lᵀ * L * B = g^2 • (Bᵀ * B)) (span : B * C = 1) :
    Lᵀ * L = g^2 • (1 : Matrix m m ℝ) := by
  have adj : Cᵀ * Bᵀ = 1 := by rw [← transpose_mul, span, transpose_one]
  calc
    _ = Cᵀ * (Bᵀ * Lᵀ * L * B) * C := by
      rw [Matrix.mul_assoc (Cᵀ), Matrix.mul_assoc (Bᵀ*Lᵀ*L), span,
          Matrix.mul_one, ← Matrix.mul_assoc, ← Matrix.mul_assoc, adj, Matrix.one_mul]
    _ = _ := by
      rw [gram, Matrix.mul_smul, Matrix.smul_mul, ← Matrix.mul_assoc, adj,
          Matrix.one_mul, span]

theorem balance (p r x L : ℝ) (hL : 0 ≤ L)
    (h : |L*x^2| < 1) (eq : p*r = x/(1-L*x^2)) :
    |x| ≤ |p*r| := by
  have hd : 0 < 1-L*x^2 := sub_pos.mpr (le_abs_self _ |>.trans_lt h)
  rw [eq, abs_div, abs_of_pos hd, le_div_iff₀ hd]
  nlinarith [mul_nonneg (abs_nonneg x) (mul_nonneg hL (sq_nonneg x))]

theorem balance_signed (p r x L : ℝ)
    (h : |L*x^2| < 1) (eq : p*r = x/(1-L*x^2)) :
    |x| ≤ 2*|p*r| := by
  have hd : 0 < 1-L*x^2 := sub_pos.mpr (abs_lt.mp h).2
  have hh : 1-L*x^2 ≤ 2 := by linarith [(abs_lt.mp h).1]
  rw [eq, abs_div, abs_of_pos hd, ← mul_div_assoc, le_div_iff₀ hd, mul_comm 2]
  exact mul_le_mul_of_nonneg_left hh (abs_nonneg _)

end D0OneColumn
