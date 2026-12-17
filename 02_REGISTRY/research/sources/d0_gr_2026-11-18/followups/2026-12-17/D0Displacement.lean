import Mathlib.Algebra.Polynomial.BigOperators
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Local algebra, the no-cancellation theorem for arbitrary finite trees
and the trace bound.  No physical admission or limit is axiomatized. -/
namespace D0Displacement

noncomputable def pair (x y z t : ℝ) := -(x-y-z+t)/8

-- The two permutations are the same four queries with a different
-- positive distinguished step (even response under total reversal).
theorem same_address (x y z t : ℝ) :
    (x-y+z-t)/4 = 2 * pair y x z t ∧
    (x+y-z-t)/4 = -2 * pair x t z y := by
  unfold pair
  constructor <;> ring

theorem joint_first_variation (x y z t u v : ℝ) :
    pair (x*(u+v)) (y*(u-v)) (z*(-u+v)) (t*(-u-v)) =
    pair x t z y * v - u * pair y x z t := by
  unfold pair
  ring

theorem invisible_at_base (x y z t a b : ℝ) :
    pair (x+a+b) (y+a-b) (z-a+b) (t-a-b) = pair x y z t := by
  unfold pair
  ring

theorem exposed_roles (a b u v : ℝ) :
    pair ((a+b)*(u+v)) ((a-b)*(u-v)) ((-a+b)*(-u+v)) ((-a-b)*(-u-v)) =
    -(a*v+b*u)/2 := by
  unfold pair
  ring

-- Two free coefficients in a role-labelled pair span both rows
-- when the two gradient columns are independent.
theorem two_rows (a b c d x y : ℝ) (hd : a*d-b*c ≠ 0)
    (hx : a*x+b*y=0) (hy : c*x+d*y=0) : x=0 ∧ y=0 := by
  have ex : (a*d-b*c)*x=0 := by
    calc
      _ = d*(a*x+b*y)-b*(c*x+d*y) := by ring
      _ = 0 := by rw [hx, hy]; ring
  have ey : (a*d-b*c)*y=0 := by
    calc
      _ = a*(c*x+d*y)-c*(a*x+b*y) := by ring
      _ = 0 := by rw [hx, hy]; ring
  exact ⟨(mul_eq_zero.mp ex).resolve_left hd, (mul_eq_zero.mp ey).resolve_left hd⟩

open Polynomial

theorem tree_nonconstant {ι : Type*} (s : Finset ι) (f : ι → Polynomial ℝ)
    (h : ∀ i ∈ s, f i ≠ 0) :
    0 < (∏ i ∈ s, f i).natDegree ↔ ∃ i ∈ s, 0 < (f i).natDegree := by
  rw [Polynomial.natDegree_prod s f h]
  constructor
  · intro hn
    by_contra he
    have hz : (∑ i ∈ s, (f i).natDegree) = 0 := by
      apply Finset.sum_eq_zero
      intro i hi
      exact Nat.eq_zero_of_not_pos (fun hpos => he ⟨i, hi, hpos⟩)
    exact (Nat.ne_of_gt hn) hz
  · exact Finset.sum_pos' (fun _ _ => Nat.zero_le _)

-- One summand of the identity for the two full address laws.
-- On summation both deviations add to zero, n*u = 1.
theorem address_row (s r d p t b m u : ℝ) (hd : r*d=s) :
    s*p*b+r*p*t =
    s*u*b+r*u*u+r*(p-u)*(t-(u+d*(m-b)))+
    (r*u+s*m)*(p-u)+r*u*(t-u) := by
  rw [← hd]
  ring

theorem excess (a b c k : ℝ) (h₁ : a ≤ b) (h₂ : b ≤ a+k)
    (h₃ : c ≤ b) (h₄ : b ≤ c+k) : -k ≤ a-c ∧ a-c ≤ k := by
  constructor <;> linarith

end D0Displacement
