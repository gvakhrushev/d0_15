import Std

/-!
Eliminate the first component of a block rotation after attenuating
the second. Blocks on different steps need not commute. Identities
use only a left inverse of S. The scalar specialization is t = 1.
-/

namespace D0WeakRead

open Std Lean.Grind

variable {M : Type} [Ring M]

/-- Here w is the already attenuated previous second component. -/
theorem eliminate {C S D : M} (hi : D * S = 1) (hc : C * S = S * C)
    (hu : C * C + S * S = 1) (x w : M) :
    x = D * (S * x + C * w) - D * C * w ∧
    C * x - S * w = D * C * (S * x + C * w) - D * w := by
  have hcs : D * C * S = C := by
    rw [Semiring.mul_assoc, hc, ← Semiring.mul_assoc, hi, Semiring.one_mul]
  have hcc : D * C * C * w + S * w = D * w := by
    have h : D * C * C + S = D := by
      have e := congrArg (fun X => D * X) hu
      simp only [Semiring.left_distrib, ← Semiring.mul_assoc, hi,
        Semiring.one_mul, Semiring.mul_one] at e
      exact e
    rw [← Semiring.right_distrib, h]
  constructor
  · rw [Semiring.left_distrib, ← Semiring.mul_assoc D S x, hi,
      Semiring.one_mul, ← Semiring.mul_assoc D C w]
    grind
  · rw [Semiring.left_distrib, ← Semiring.mul_assoc (D * C) S x, hcs,
      ← Semiring.mul_assoc (D * C) C w]
    grind

/-- No commutation between C or S and any input vector is assumed. -/
structure Step (t D K x₀ y₀ x y : M) : Prop where
  left : x₀ = D * y - t * K * y₀
  right : x = K * y - t * D * y₀

theorem rotation {t C S D : M} (hi : D * S = 1) (hc : C * S = S * C)
    (hu : C * C + S * S = 1) (ht : ∀ A : M, A * t = t * A) (x₀ y₀ : M) :
    Step t D (D * C) x₀ y₀
      (C * x₀ - S * (t * y₀)) (S * x₀ + C * (t * y₀)) := by
  obtain ⟨h₁, h₂⟩ := eliminate hi hc hu x₀ (t * y₀)
  rw [← Semiring.mul_assoc (D * C) t y₀, ht (D * C)] at h₁
  rw [← Semiring.mul_assoc D t y₀, ht D] at h₂
  exact ⟨h₁, h₂⟩

variable {t D K D' K' x₀ y₀ x y x' y' : M}

theorem jacobi (a : Step t D K x₀ y₀ x y) (b : Step t D' K' x y x' y') :
    t * D * y₀ + D' * y' = K * y + t * K' * y := by
  have h := a.right
  have h' := b.left
  grind

theorem terminal (a : Step t D K x₀ y₀ x y) :
    x = 0 ↔ K * y = t * D * y₀ := by
  rw [a.right]
  grind

section Scalar

variable {F : Type} [CommRing F]

/-- For t = 1 the scalar angle addition laws give x_i = cos(sum)
and y_i = sin(sum). The quadratic term telescopes along this solution. -/
def term (D K u v : F) : F := K * (u ^ 2 + v ^ 2) - 2 * D * u * v

theorem telescope {D K u v a b : F} (h : Step 1 D K a u b v) :
    term D K u v = b * v - a * u := by
  rw [h.left, h.right]
  unfold term
  grind

/-- The indices of D and K start at zero, with step j joining j to j+1. -/
def energy (D K y : Nat → F) : Nat → F
  | 0 => 0
  | j + 1 => energy D K y j + term (D j) (K j) (y j) (y (j + 1))

theorem null_test (D K x y : Nat → F) (N : Nat)
    (steps : ∀ j, j < N → Step 1 (D j) (K j) (x j) (y j) (x (j + 1)) (y (j + 1)))
    (h₀ : y 0 = 0) (hN : x N = 0) : energy D K y N = 0 := by
  have partial_sum : ∀ i, i ≤ N → energy D K y i = x i * y i := by
    intro i
    induction i with
    | zero => intro; rw [energy, h₀, Semiring.mul_zero]
    | succ i ih =>
      intro hi
      rw [energy, telescope (steps i (by omega)), ih (by omega)]
      grind
  rw [partial_sum N (Nat.le_refl N), hN, Semiring.zero_mul]

end Scalar

end D0WeakRead
