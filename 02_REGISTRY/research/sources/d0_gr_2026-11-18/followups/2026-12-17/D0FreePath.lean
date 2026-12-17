import Std

/-!
Midpoint equations in an arbitrary unital ring. The two factorizations
below express one range condition and one dual range condition.
No commutativity, division by two, or adjoint operation is needed.
-/

namespace D0FreePath

open Std Lean.Grind

variable {M : Type} [Ring M]

def reflOp (Q : M) : M := 2 * Q - 1

theorem refl_left (Q X : M) : reflOp Q * X = Q * X + Q * X - X := by
  simp only [reflOp, Semiring.ofNat_succ 1, Ring.sub_eq_add_neg,
    Semiring.right_distrib, Ring.neg_mul, Semiring.one_mul]

theorem refl_right (X Q : M) : X * reflOp Q = X * Q + X * Q - X := by
  simp only [reflOp, Semiring.ofNat_succ 1, Ring.sub_eq_add_neg,
    Semiring.right_distrib, Semiring.left_distrib, Ring.mul_neg,
    Semiring.one_mul, Semiring.mul_one]

variable {P Q R : M}

theorem involution (hq : Q * Q = Q) : reflOp Q * reflOp Q = 1 := by
  have hfix : Q * reflOp Q = Q := by rw [refl_right, hq]; grind
  rw [refl_left, hfix]
  unfold reflOp
  rw [Semiring.ofNat_succ 1, Semiring.right_distrib, Semiring.one_mul]
  grind

theorem midpoint (hq : Q * Q = Q)
    (hbal : Q * P * Q = Q * R * Q) (hcom : (P + R) * Q = Q * (P + R)) :
    R * Q = reflOp Q * P * Q ∧ Q * R = Q * P * reflOp Q := by
  have hmid : (P + R) * Q = Q * (P + R) * Q := by
    rw [← hcom, Semiring.mul_assoc, hq]
  have hsum : P * Q + R * Q = Q * P * Q + Q * P * Q := by
    rw [← Semiring.right_distrib, hmid, Semiring.left_distrib,
      Semiring.right_distrib, ← hbal]
  rw [Semiring.right_distrib, Semiring.left_distrib] at hcom
  constructor
  · rw [Semiring.mul_assoc, refl_left, ← Semiring.mul_assoc]
    grind
  · rw [refl_right]
    grind

/-- Only the right factorization of R and the left factorization of P
are needed. For orthogonal projections the latter follows by adjoint
from P = P Q B. -/
theorem reflection (hp : P * P = P) (hq : Q * Q = Q) (hr : R * R = R)
    (hbal : Q * P * Q = Q * R * Q) (hcom : (P + R) * Q = Q * (P + R))
    {A B : M} (hra : R = R * Q * A) (hbp : P = B * Q * P) :
    R = reflOp Q * P * reflOp Q := by
  obtain ⟨h₁, h₂⟩ := midpoint hq hbal hcom
  let S := reflOp Q
  have hs : S * S = 1 := involution hq
  calc
    R = R * Q * A := hra
    _ = S * P * S * (R * Q * A) := by
      rw [h₁]
      simp only [← Semiring.mul_assoc]
      rw [Semiring.mul_assoc (S * P) S S, hs,
        Semiring.mul_one, Semiring.mul_assoc S P P, hp]
    _ = S * P * S * R := by rw [← hra]
    _ = S * (B * Q * P) * S * R := by rw [← hbp]
    _ = S * (B * Q * P) * S := by
      simp only [Semiring.mul_assoc]
      rw [← Semiring.mul_assoc P S R, ← Semiring.mul_assoc Q (P * S) R,
        ← Semiring.mul_assoc Q P S, ← h₂, Semiring.mul_assoc Q R R, hr, h₂,
        Semiring.mul_assoc Q P S]
    _ = S * P * S := by rw [← hbp]

theorem constant_rotation (hq : Q * Q = Q) (h : R = reflOp Q * P * reflOp Q) :
    reflOp R * reflOp Q = reflOp Q * reflOp P := by
  have hh : R * reflOp Q = reflOp Q * P := by
    rw [h, Semiring.mul_assoc, involution hq, Semiring.mul_one]
  rw [refl_left, refl_right (reflOp Q) P, hh]

/-- All reflections on a finite path are obtained by the same rotation,
provided the local reflection identity holds at each interior index. -/
theorem finite_path (X : Nat → M) (m : Nat)
    (hid : ∀ i, i ≤ m → X i * X i = X i)
    (step : ∀ i, i + 2 ≤ m → X (i + 2) =
      reflOp (X (i + 1)) * X i * reflOp (X (i + 1))) :
    ∀ i, i ≤ m → reflOp (X i) =
      (reflOp (X 1) * reflOp (X 0)) ^ i * reflOp (X 0) := by
  let W := reflOp (X 1) * reflOp (X 0)
  have rot : ∀ j, j + 1 ≤ m → reflOp (X (j + 1)) * reflOp (X j) = W := by
    intro j
    induction j with
    | zero => intro; rfl
    | succ j ih =>
      intro hj
      exact (constant_rotation (hid (j + 1) (by omega)) (step j hj)).trans
        (ih (by omega))
  intro i
  induction i with
  | zero => intro; rw [Semiring.pow_zero, Semiring.one_mul]
  | succ i ih =>
    intro hi
    have hs : W * reflOp (X i) = reflOp (X (i + 1)) := by
      rw [← rot i hi, Semiring.mul_assoc, involution (hid i (by omega)), Semiring.mul_one]
    have hp : W ^ (i + 1) = W * W ^ i := by
      rw [Nat.add_comm i 1, Semiring.pow_add, Semiring.pow_one]
    change reflOp (X (i + 1)) = W ^ (i + 1) * reflOp (X 0)
    rw [← hs, ih (by omega), hp, Semiring.mul_assoc W (W ^ i)]

end D0FreePath
