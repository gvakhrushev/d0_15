import Mathlib.LinearAlgebra.Matrix.PosDef
import Mathlib.Data.Real.StarOrdered
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Abel

namespace D0RecordParity

open Matrix
open scoped Matrix

variable {ι : Type} [Fintype ι] [DecidableEq ι]

/-- An odd product of two sharp answers is impossible, even for
    unequal ranks. Z is the reflection of the old register. -/
theorem odd_zero (Z P Q : Matrix ι ι ℝ) (zz : Z * Z = 1)
    (pp : P * P = P) (qq : Q * Q = Q)
    (ps : Pᴴ = P) (qs : Qᴴ = Q)
    (odd : Z * (Q * P) * Z = -(Q * P)) : Q * P = 0 := by
  have t := congrArg Matrix.trace odd
  rw [trace_mul_comm, ← Matrix.mul_assoc, zz, Matrix.one_mul, trace_neg] at t
  have t0 : (Q * P).trace = 0 := by linarith
  apply trace_conjTranspose_mul_self_eq_zero_iff.mp
  rw [conjTranspose_mul, ps, qs, Matrix.mul_assoc, ← Matrix.mul_assoc Q Q,
      qq, trace_mul_comm, Matrix.mul_assoc, pp, t0]

theorem even_product (Z P Q : Matrix ι ι ℝ) (zz : Z * Z = 1)
    (pp : P * P = P) (qq : Q * Q = Q)
    (ps : Pᴴ = P) (qs : Qᴴ = Q)
    (parity : Z * (Q * P) * Z = Q * P ∨ Z * (Q * P) * Z = -(Q * P)) :
    Z * (Q * P) * Z = Q * P := by
  rcases parity with h | h
  · exact h
  · rw [odd_zero Z P Q zz pp qq ps qs h, Matrix.mul_zero, Matrix.zero_mul]

/-- Summing over the other letter forces preservation of the old sectors. -/
theorem sector (Z P Q : Matrix ι ι ℝ) (zz : Z * Z = 1)
    (h : Z * (Q * P) * Z = Q * P)
    (k : Z * ((1-Q) * P) * Z = (1-Q) * P) : Z * P = P * Z := by
  have a := congrArg₂ (· + ·) h k
  dsimp only at a
  have e : Q * P + (1-Q) * P = P := by rw [Matrix.sub_mul, Matrix.one_mul]; abel
  rw [← Matrix.add_mul, ← Matrix.mul_add, e] at a
  have t := congrArg (fun Y : Matrix ι ι ℝ => Y * Z) a
  simpa only [Matrix.mul_assoc, zz, Matrix.mul_one] using t

/-- A nonzero odd block forces a second one on the opposite pair. -/
theorem opposite_block (P Q B : Matrix ι ι ℝ) (qp : Q * P = 0) (bs : Bᴴ = B)
    (ps : Pᴴ = P) (qs : Qᴴ = Q)
    (nonzero : Q * B * P ≠ 0) : (1-Q) * B * (1-P) ≠ 0 := by
  intro zero
  have back := congrArg (fun A : Matrix ι ι ℝ => Q * Aᴴ * P) zero
  simp only [conjTranspose_mul, conjTranspose_sub, conjTranspose_one, ps, qs, bs,
    conjTranspose_zero, Matrix.mul_zero, Matrix.zero_mul] at back
  have l : Q * (1-P) = Q := by rw [Matrix.mul_sub, Matrix.mul_one, qp, sub_zero]
  have r : (1-Q) * P = P := by rw [Matrix.sub_mul, Matrix.one_mul, qp, sub_zero]
  rw [← Matrix.mul_assoc, l, Matrix.mul_assoc, Matrix.mul_assoc B, r, ← Matrix.mul_assoc] at back
  exact nonzero back

theorem complementary (P Q : Matrix ι ι ℝ) (qp : Q * P = 0)
    (opp : (1-Q) * (1-P) = 0) : Q = 1-P := by
  rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one, qp,
    sub_zero, sub_eq_zero] at opp
  exact opp.symm

/-- For old success and the two old rejection channels it is enough
    to have scalar path sums. On the rejection block T need not be invertible. -/
theorem rejection_scalar (T D : Matrix ι ι ℝ) (b c : ℝ)
    (mixed : T * (1-T) ≠ 0)
    (yes : T * D = b • T) (no : (1-T) * D = c • (1-T)) :
    D = b • (1 : Matrix ι ι ℝ) := by
  have swap : (1-T) * T = T * (1-T) := by
    rw [Matrix.sub_mul, Matrix.mul_sub, Matrix.one_mul, Matrix.mul_one]
  have equal : b • (T * (1-T)) = c • (T * (1-T)) := by
    calc
      _ = b • ((1-T) * T) := by rw [swap]
      _ = (1-T) * (T * D) := by rw [yes, Matrix.mul_smul]
      _ = T * ((1-T) * D) := by rw [← Matrix.mul_assoc, swap, Matrix.mul_assoc]
      _ = _ := by rw [no, Matrix.mul_smul]
  have bc : b = c := by
    have h : (b-c) • (T * (1-T)) = 0 := by rw [sub_smul, equal, sub_self]
    exact sub_eq_zero.mp ((smul_eq_zero.mp h).resolve_right mixed)
  rw [← bc] at no
  have h := congrArg₂ (· + ·) no yes
  dsimp only at h
  rwa [← Matrix.add_mul, ← smul_add, sub_add_cancel, Matrix.one_mul] at h

theorem scalar_cut (D : Matrix ι ι ℝ) (b : ℝ) (dd : D * D = D)
    (scale : D = b • (1 : Matrix ι ι ℝ)) : D = 0 ∨ D = 1 := by
  rw [scale, Matrix.smul_mul, Matrix.one_mul] at dd
  have h : (b-1) • (b • (1 : Matrix ι ι ℝ)) = 0 := by rw [sub_smul, one_smul, dd, sub_self]
  rcases smul_eq_zero.mp h with e | e
  · right
    rw [scale, sub_eq_zero.mp e, one_smul]
  · exact Or.inl (scale.trans e)

/-- For occupation addresses a scalar test along the three independent
    role changes leaves only the empty and the full address. -/
theorem scalar_addresses (a b c d : Bool) (x : a = b) (y : a = c) (z : a = d) :
    (a,b,c,d) = (false,false,false,false) ∨ (a,b,c,d) = (true,true,true,true) := by
  subst b
  subst c
  subst d
  cases a <;> simp

/-- Two orientations for each registration. -/
theorem paired_price (n m a b x y u v : ℝ) :
    n * (2*a + 2*x*u) + m * (2*b + 2*y*v) =
    2*(n*a+m*b)+2*(n*x*u+m*y*v) := by ring

/-- Changes to the multiplier are a triangular change of variables. -/
theorem eliminating_rows (w u l a f r s : ℝ) :
    w + u*(a*l+f) + u*(r+s*u) = w + u*(a*l+(f+r+s*u)) := by ring

end D0RecordParity
