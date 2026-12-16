import Mathlib.Tactic.FieldSimp
import Mathlib.Data.Matrix.Mul
import Mathlib.Data.ZMod.Basic
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

/-!
Scalar part of the one-column rigidity argument. R is the ratio of
the actual diagonal to the reference diagonal. L is the length of one
packet. The hypothesis is the coordinate form of V* V j = j, with
the common factor B* exposed. No gate-matching equation is assumed.
-/

namespace D0RegularClock

abbrev Residue := ZMod 6

theorem forced_input {W : Type*} (L : W → Residue) (u v : W)
    (hu : L u = 3) (hv : L v = 4) (R f : Residue → ℝ)
    (b : W → ℝ) (x : ℝ) (hx : x ≠ 0) (hb : ∀ w, b w ≠ 0)
    (hs : ∀ r w, R r * (b w * f (r - L w)) = b w * x) :
    ∀ r, R r = R 0 := by
  have move (r : Residue) : R r = R (r + 1) := by
    have h := hs r u
    have k := hs (r + 1) v
    rw [hu] at h
    rw [hv, show r + 1 - 4 = r - 3 by ring] at k
    have cancel (t y a : ℝ) (ht : t ≠ 0) (he : a * (t * y) = t * x) :
        a * y = x := by
      apply mul_left_cancel₀ ht
      linear_combination he
    have h₁ := cancel _ _ _ (hb u) h
    have h₂ := cancel _ _ _ (hb v) k
    have nz : f (r - 3) ≠ 0 := by
      intro hz
      rw [hz, mul_zero] at h₁
      exact hx h₁.symm
    exact mul_right_cancel₀ nz (h₁.trans h₂.symm)
  have byNat : ∀ n : ℕ, R (n : Residue) = R 0 := by
    intro n
    induction n with
    | zero => simp
    | succ n ih =>
      rw [Nat.cast_succ, ← move, ih]
  intro r
  simpa using byNat r.val

/-- After input rigidity the only mixing in the output is a half-turn.
The identity also covers a birth. -/
theorem forced_output (p c : ℝ) (g : Residue → ℝ)
    (mass : p + p^2 = 1) (imbalance : p ≠ p^2)
    (eq : ∀ r, p * g (r + 3) + p^2 * g r = c) :
    ∀ r, g r = c := by
  intro r
  have h := eq (r + 3)
  rw [show r + 3 + 3 = r by
    rw [add_assoc, show (3 : Residue) + 3 = 0 by decide, add_zero]] at h
  have same : g (r + 3) = g r := by
    apply sub_eq_zero.mp
    apply mul_left_cancel₀ (sub_ne_zero.mpr imbalance)
    rw [mul_zero]
    linear_combination eq r - h
  have e := eq r
  rw [same, ← add_mul, mass, one_mul] at e
  exact e

theorem equal_ratio (x y : ℝ) (hx : 0 < x) (hy : 0 < y)
    (h : (x^2)⁻¹ = (y^2)⁻¹) : x = y := by
  have hh : x^2 = y^2 := inv_injective h
  apply sub_eq_zero.mp
  apply mul_left_cancel₀ (ne_of_gt (add_pos hx hy))
  rw [mul_zero]
  linear_combination hh

end D0RegularClock

namespace D0RegularClock

open Matrix

/-- U' and Z are the conjugate logical step and the twisted lift.
This argument needs no inverse for V, nor a square logical step. -/
theorem crossing {A B I J : Type} [Fintype A] [Fintype B] [Fintype I] [Fintype J]
    (V : Matrix B A ℝ) (U U' : Matrix J I ℝ)
    (E Z : Matrix A I ℝ) (F Y : Matrix B J ℝ)
    (back : Fᵀ * V = U * Eᵀ) (twisted : V * Z = Y * U') :
    (Fᵀ * Y) * U' = U * (Eᵀ * Z) := by
  rw [Matrix.mul_assoc, ← twisted, ← Matrix.mul_assoc, back, Matrix.mul_assoc]

theorem scalar_probe (q q' h : ℝ) (nz : h ≠ 0) (e : h * q' = q * h) :
    q' = q := by
  apply mul_left_cancel₀ nz
  rw [e, mul_comm]

/-- Difference of two resolvents after freezing calibration at f. -/
theorem resolvent (z a x f : ℝ) (h1 : 1 - z * a * x ≠ 0)
    (h2 : 1 - z * a * f ≠ 0) (h3 : 1 - z * x ≠ 0) :
    z * a / (1 - z * a * x) - a * (1 - z * f) / (1 - z * a * f) *
      (z / (1 - z * x)) =
    a * z^2 * (1 - a) * (f - x) /
      ((1 - z * a * x) * (1 - z * a * f) * (1 - z * x)) := by
  field_simp
  ring

end D0RegularClock

namespace D0RegularClock

/-- Only the Gram data of u and R u are used.
The second moment must belong to the same response. -/
theorem second_moment {ι : Type} [Fintype ι] (u v : ι → ℝ) (q : ℝ)
    (norm : ∑ i, u i ^ 2 = 1) (mean : ∑ i, u i * v i = q) :
    ∑ i, (v i - q * u i)^2 = (∑ i, v i ^ 2) - q^2 := by
  calc
    _ = ∑ i, (v i ^ 2 - (2*q) * (u i * v i) + q^2 * u i ^ 2) := by
      apply Finset.sum_congr rfl
      intro i _
      ring
    _ = _ := by
      rw [Finset.sum_add_distrib, Finset.sum_sub_distrib,
        ← Finset.mul_sum, ← Finset.mul_sum, mean, norm]
      ring

end D0RegularClock
