import ClockFlow
import Toll

/-! The conditional distribution of the next letter is a conclusion
if occupied transitions use single prefix addresses. They need not be
given by appending one letter to the *old* address. Real excess cost is
allowed by the upper bound. Which physical child is short is separate. -/
namespace D0.Independent.Paths
noncomputable section
open scoped Classical
open Finset

namespace Atomic
open D0.Independent.Toll

theorem atLeast {a b m : ℕ} (h : p^a + p^b = p^m) : m < a := by
  by_contra! k
  linarith only [h,pow_le_pow_of_le_one pos.le short.le k,pow_pos pos b]

theorem ordered {a b m : ℕ} (h : p^a + p^b = p^m) (lt : a ≤ b) :
    p^a / p^m = p ∧ p^b / p^m = p^2 := by
  have k := atLeast h
  have x := pow_pos pos m
  have e : a = m+1 := by
    by_contra ne
    have u := pow_le_pow_of_le_one pos.le short.le (show m+2 ≤ a by omega)
    have v := pow_le_pow_of_le_one pos.le short.le (show m+2 ≤ b by omega)
    have small : 2 * p^2 < 1 := by nlinarith only [root,mul_lt_mul_of_pos_left short pos]
    rw [pow_add] at u v
    linarith only [h,u,v,mul_lt_mul_of_pos_left small x]
  rw [e,pow_succ] at h ⊢
  rw [div_eq_iff x.ne',div_eq_iff x.ne']
  constructor
  · ring
  linarith only [h,congrArg (fun r : ℝ => p^m * r) root]

theorem split {a b m : ℕ} (h : p^a + p^b = p^m) :
    (p^a / p^m = p ∧ p^b / p^m = p^2) ∨ (p^a / p^m = p^2 ∧ p^b / p^m = p) := by
  rcases le_total a b with x|x
  · exact .inl (ordered h x)
  exact .inr (ordered ((add_comm _ _).trans h) x).symm

end Atomic

variable {H V E B : Type} [Fintype H] {f : Flow H}

namespace Paid
open D0.Independent.Toll
variable (c : Paid f V E B)

structure Addresses where
  size : E → ℕ
  charge : ∀ e ∈ names c.edge, c.r e ≤ p ^ size e
  count : ∑ e ∈ names c.edge, p ^ size e ≤ 1

theorem full (k : c.Calibrated) : ∑ e ∈ names c.edge, c.r e = 1 := by
  refine Eq.trans ?_ (f.weight c.edge)
  refine sum_congr rfl fun e he => ?_
  obtain ⟨w,_,rfl⟩ := mem_image.mp he
  exact k.price w

theorem address (k : c.Calibrated) (a : c.Addresses) (w : H) :
    f.m c.output w = p ^ a.size (c.edge w) := by
  rw [← k.reverse w,← k.price w]
  exact (sum_eq_sum_iff_of_le a.charge).mp
    (le_antisymm (sum_le_sum a.charge) (a.count.trans_eq (c.full k).symm)) _ (used _ w)

theorem motion (k : c.Calibrated) (w : H)
    (unique : ∀ v, c.input v = c.input w → c.output v = c.output w) :
    c.power w = 1 := by
  have eq := le_antisymm (f.order _ _ w unique)
    (f.order _ _ w (fun _ e => (c.determined k e).2))
  rw [c.actual k w,eq,div_self (f.pos _ _).ne']

theorem birth (k : c.Calibrated) (a : c.Addresses) (v w : H)
    (ne : c.edge v ≠ c.edge w)
    (both : (names c.edge).filter (fun e => c.source e = c.input v) =
      {c.edge v,c.edge w})
    {m : ℕ} (prior : f.m c.input v = p^m) :
    (c.power v = p ∧ c.power w = p^2) ∨ (c.power v = p^2 ∧ c.power w = p) := by
  have h : c.input w = c.input v :=
    (mem_filter.mp (show c.edge w ∈ (names c.edge).filter
      (fun e => c.source e = c.input v) by rw [both]; simp)).2
  have e := f.coarse c.edge c.source (c.input v)
  rw [both,sum_pair ne] at e
  change f.m c.edge v + f.m c.edge w = f.m c.input v at e
  rw [k.reverse,k.reverse,c.address k a,c.address k a,prior] at e
  have equal : f.m c.input w = f.m c.input v := congrArg (f.atName c.input) h
  rw [c.actual k v,c.actual k w,equal,prior,c.address k a,c.address k a]
  exact Atomic.split e

end Paid
end
end D0.Independent.Paths
