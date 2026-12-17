import Std

/-!
Scalar calculations for sequential tests of A and B. On the two-dimensional
plane B selects v and A selects a v + t w, with v,w orthonormal. The remaining
component u belongs to B and is killed by A. Its squared norm is U.
-/

namespace D0OpenPort

open Std Lean.Grind

variable {R : Type} [CommRing R]

/-- The A click, the second click outside B, and the surviving v amplitude. -/
theorem one_round {a t q : R} (ha : a ^ 2 = 1 - q) (ht : t ^ 2 = q) (x : R) :
    (a * x) ^ 2 = (1 - q) * x ^ 2 ∧
    (-t * (a * x)) ^ 2 = q * (1 - q) * x ^ 2 ∧
    x - a * (a * x) = q * x := by
  grind

def survivor (q x : R) : Nat → R
  | 0 => x
  | L + 1 => q * survivor q x L

theorem amplitude (q x : R) (L : Nat) : survivor q x L = q ^ L * x := by
  induction L with
  | zero => rw [survivor, Semiring.pow_zero]; grind
  | succ L ih => rw [survivor, ih, Semiring.pow_succ]; grind

/-- Total mass of one type of click in the first L rounds.
The surviving amplitude is never renormalized. -/
def clicks (q weight x : R) : Nat → R
  | 0 => 0
  | L + 1 => clicks q weight x L + weight * (q ^ L * x) ^ 2

theorem total (q x U : R) (L : Nat) :
    clicks q (1 - q) x L + clicks q (q * (1 - q)) x L +
      ((q ^ L * x) ^ 2 + U) = x ^ 2 + U := by
  induction L with
  | zero => rw [clicks, clicks, Semiring.pow_zero]; grind
  | succ L ih => rw [clicks, clicks, Semiring.pow_succ]; grind

/-- A click of either kind declares v. Survival declares the other class. -/
theorem pure_inputs (q : R) (L : Nat) :
    clicks q (1 - q) 1 L + clicks q (q * (1 - q)) 1 L + (q ^ L) ^ 2 = 1 ∧
    clicks q (1 - q) 0 L + clicks q (q * (1 - q)) 0 L = 0 := by
  have hv := total q 1 0 L
  have hu := total q 0 1 L
  grind

def price (H : R) (f : Nat → Bool → Bool → R) (x y : Bool) : Nat → R
  | 0 => H
  | L + 1 => price H f x y L + f L x y

/-- A fixed cut, constant heat, and no individual step depending on
both settings. The length includes the entire reverse program. -/
theorem mixed_zero (H : R) (f : Nat → Bool → Bool → R)
    (sep : ∀ i, (∀ x, f i x false = f i x true) ∨ (∀ y, f i false y = f i true y))
    (L : Nat) :
    price H f false false L - price H f false true L -
      price H f true false L + price H f true true L = 0 := by
  induction L with
  | zero => simp only [price]; grind
  | succ L ih =>
    simp only [price]
    cases sep L with
    | inl h => rw [h false, h true]; grind
    | inr h => rw [h false, h true]; grind

variable [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R]

/-- LB268 on one marked input. The empty output is a v and the marked
output is x v + u. No postselection or lower bound on input mass is used. -/
theorem marked_error {q a c d x : R} (ha : a ^ 2 = 1 - q)
    (hoverlap : a * x = -c * d) (L : Nat) :
    (1 - q) * (clicks q (1 - q) x L + clicks q (q * (1 - q)) x L)
      ≤ (c * d) ^ 2 := by
  have h := total q x 0 L
  have he : (c * d) ^ 2 = a ^ 2 * x ^ 2 := by grind
  have hbound : clicks q (1 - q) x L + clicks q (q * (1 - q)) x L ≤ x ^ 2 := by
    have hsq : 0 ≤ (q ^ L * x) ^ 2 := OrderedRing.sq_nonneg
    grind
  rw [he, ha]
  have hpos : 0 ≤ 1 - q := by rw [← ha]; exact OrderedRing.sq_nonneg
  exact OrderedRing.mul_le_mul_of_nonneg_left hbound hpos

end D0OpenPort

namespace D0OpenPort

/-- Cumulative allowance on transitions 0 → 1 through (m-1) → m. -/
def rankSpent (a : Nat → Nat) : Nat → Nat
  | 0 => 0
  | j + 1 => rankSpent a j + a j

/-- Every rank up to and including the issue position obeys the same
bound. Rank drops require no allowance, and there is no restriction
on the transition out of the issue position. -/
theorem rank_budget (n a : Nat → Nat) (r m : Nat)
    (step : ∀ j, j < m → n (j + 1) ≤ n j + a j) :
    ∀ i, i ≤ m → n i ≤ r + (n 0 - r) + rankSpent a m := by
  induction m with
  | zero =>
    intro i hi
    have hz : i = 0 := by omega
    rw [hz, rankSpent]
    omega
  | succ m ih =>
    have prev := ih (fun j hj => step j (by omega))
    intro i hi
    rw [rankSpent]
    by_cases h : i ≤ m
    · have := prev i h
      omega
    · have he : i = m + 1 := by omega
      rw [he]
      have := prev m (Nat.le_refl m)
      have := step m (by omega)
      omega

/-- The live inputs force a lower bound r. A total allowance of less
than one rank excludes every extra axis, even a transient one. -/
theorem rank_exact (n a : Nat → Nat) (r m : Nat)
    (live : ∀ i, i ≤ m → r ≤ n i)
    (step : ∀ j, j < m → n (j + 1) ≤ n j + a j)
    (small : n 0 - r + rankSpent a m < 1) :
    ∀ i, i ≤ m → n i = r := by
  intro i hi
  have hlow := live i hi
  have hupp := rank_budget n a r m step i hi
  omega

end D0OpenPort
