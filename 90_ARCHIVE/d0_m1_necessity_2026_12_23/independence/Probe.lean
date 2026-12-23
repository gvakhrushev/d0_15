import Ranks

/-! Two routes from one addressed experiment to an error bound on one
raw row. For an arbitrary ordering count all addressed trials. For a
paired suffix order a single preannounced interior rank suffices. -/
namespace D0.Independent
open D0GRExecution D0.GRFinish
noncomputable section

/-- One polarity. The sign of the physical step is already carried by x. -/
structure Probe (x : ℝ) where
  q : Reading
  L : ℕ
  last : 0 < q.last.card
  interior : 2 ≤ L
  size : q.size = L * q.last.card
  τ : ℝ
  pos : 0 < τ
  count : |x| * q.last.card = τ * Order.H q

namespace Probe
variable {x : ℝ} (a : Probe x)

/-- This is the uniform audit measure on ranks and versions.
It is separate from the Golden payments and the signed sums. -/
def rate (p : Order a.q) (m : Bool) : ℝ :=
  (p.errors m : ℝ) / (2*a.q.size)

theorem rate_eq (p : Order a.q) (m : Bool) :
    2*a.L*a.τ*a.rate p m = a.τ * p.errors m / a.q.last.card := by
  have ng : (a.q.last.card : ℝ) ≠ 0 := by exact_mod_cast a.last.ne'
  have nl : (a.L : ℝ) ≠ 0 := by exact_mod_cast (show a.L ≠ 0 by have := a.interior; omega)
  rw [rate, show (a.q.size : ℝ) = (a.L : ℝ)*a.q.last.card by exact_mod_cast a.size]
  field_simp

theorem control (p : Order a.q) (m : Bool) :
    |x| ≤ a.τ + 2*a.L*a.τ*a.rate p m := by
  have ng : 0 < (a.q.last.card : ℝ) := by exact_mod_cast a.last
  rw [a.rate_eq, ← sub_le_iff_le_add', le_div_iff₀ ng]
  have n : (Order.H a.q : ℝ) ≤ a.q.last.card + (p.errors m : ℝ) := by
    exact_mod_cast p.lower m
  nlinarith only [a.count, mul_le_mul_of_nonneg_left n a.pos.le]

theorem exact_rate : ∃ p : Order a.q, ∀ m,
    2*a.L*a.τ*a.rate p m = max 0 (|x|-a.τ) := by
  obtain ⟨p,h⟩ := Order.attainable a.q
  have ng : 0 < (a.q.last.card : ℝ) := by exact_mod_cast a.last
  refine ⟨p,fun m => ?_⟩
  rw [a.rate_eq,h]
  rcases le_total a.q.last.card (Order.H a.q) with l|l
  · have k : (a.q.last.card : ℝ) ≤ Order.H a.q := by exact_mod_cast l
    have b : a.τ ≤ |x| := by
      apply le_of_mul_le_mul_right _ ng
      rw [a.count]
      exact mul_le_mul_of_nonneg_left k a.pos.le
    rw [max_eq_right (sub_nonneg.mpr b),Nat.cast_sub l,div_eq_iff ng.ne']
    linarith only [a.count]
  · have k : (Order.H a.q : ℝ) ≤ a.q.last.card := by exact_mod_cast l
    have b : |x| ≤ a.τ := by
      apply le_of_mul_le_mul_right _ ng
      rw [a.count]
      exact mul_le_mul_of_nonneg_left k a.pos.le
    rw [Nat.sub_eq_zero_of_le l,max_eq_left (sub_nonpos.mpr b)]
    simp

/-- For the sorted order the final H places disagree. Test the c output
on one prepared a, both c and the second version with true controls.
No equation of motion, sign of x or evaluation of x enters the address. -/
def anchor := a.q.size - a.q.last.card - 1
def sent (rank : ℕ) (old : Bool) := if a.q.size ≤ rank + Order.H a.q then !old else old
def read (rank : ℕ) (old first fresh : Bool) :=
  (pass_pair (old != a.sent rank old) (first, fresh)).2

theorem anchor_inside : a.anchor + a.q.last.card + 1 = a.q.size := by
  have b := Nat.mul_le_mul_right a.q.last.card a.interior
  unfold anchor
  have := a.last
  have := a.size
  omega

theorem distinguishes (m old : Bool) :
    a.read a.anchor m old false ≠ a.read a.anchor m old true ↔ |x| ≤ a.τ := by
  have k : |x| ≤ a.τ ↔ Order.H a.q ≤ a.q.last.card := by
    have ng : 0 < (a.q.last.card : ℝ) := by exact_mod_cast a.last
    rw [← mul_le_mul_iff_left₀ ng, a.count, mul_le_mul_iff_right₀ a.pos]
    exact_mod_cast Iff.rfl
  rw [k]
  have n := a.anchor_inside
  by_cases bad : a.q.size ≤ a.anchor + Order.H a.q
  · have ne : ¬ Order.H a.q ≤ a.q.last.card := by omega
    cases m <;> simp [read,sent,bad,pass_pair,ne]
  · have e : Order.H a.q ≤ a.q.last.card := by omega
    simp [read,sent,bad,pass_pair,e]

end Probe

end
end D0.Independent
