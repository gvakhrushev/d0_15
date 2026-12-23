import TailTransfer

/-! Compare the full response with a neutral reference at one port.
All labelled records can remain at the receiver, who can have a
different decoder at every state, deadline and collection of coins. -/
namespace D0.Independent.TailTransfer
open Guess Cut Finset
noncomputable section
open scoped Classical

variable {X Y : Type} [Fintype Y]

structure Offer (X Y : Type) where
  U : Type
  [finite : Fintype U]
  law : Law X U
  score : X → U → ℝ
  radius : ℝ
  tag : Bool → X → U → ℝ
  size : ∀ s x u, |tag s x u| ≤ radius
  send : X → U → Bool → Y

attribute [instance] Offer.finite

namespace Offer
variable (a : Offer X Y)

def bit (s : Bool) (x : X) (u : a.U) :=
  decide (0 ≤ a.score x u + a.tag s x u)

def possible (x : X) (u : a.U) :=
  -a.radius ≤ a.score x u ∧ a.score x u < a.radius

def amount (x : X) := ∑ u, if a.possible x u then a.law.p x u else 0

omit [Fintype Y] in
theorem agrees (x : X) (u : a.U) (h : ¬a.possible x u) :
    a.bit true x u = a.bit false x u := by
  unfold bit
  apply decide_eq_decide.mpr
  have hi := abs_le.mp (a.size true x u)
  have lo := abs_le.mp (a.size false x u)
  rcases not_and_or.mp h with b|b
  · exact iff_of_false (by linarith) (by linarith)
  exact iff_of_true (by linarith) (by linarith)

def out (s : Bool) (x : X) (u : a.U) := a.send x u (a.bit s x u)

def gate (s : Bool) : Law X Y where
  p x y := ∑ u with a.out s x u = y, a.law.p x u
  pos x _ := sum_nonneg fun u _ => a.law.pos x u
  unit x := (sum_fiberwise_of_maps_to (fun u _ => mem_univ (a.out s x u))
    (a.law.p x)).trans (a.law.unit x)

theorem see (s : Bool) (x : X) (f : Y → ℝ) :
    view (a.gate s) f x = ∑ u, a.law.p x u * f (a.out s x u) := by
  rw [← sum_fiberwise_of_maps_to (s := univ) (fun u _ => mem_univ (a.out s x u))
    (fun u => a.law.p x u * f (a.out s x u))]
  refine sum_congr rfl fun y _ => ?_
  change (∑ u with a.out s x u = y, a.law.p x u) * f y = _
  rw [sum_mul]
  exact sum_congr rfl fun u hu => by rw [(mem_filter.mp hu).2]

theorem compare (x : X) {f : Y → ℝ} (b : valid f) :
    |view (a.gate true) f x - view (a.gate false) f x| ≤ a.amount x := by
  rw [a.see,a.see,← sum_sub_distrib]
  apply (abs_sum_le_sum_abs _ _).trans
  refine sum_le_sum fun u _ => ?_
  split
  next =>
    rw [← mul_sub,abs_mul,abs_of_nonneg (a.law.pos x _)]
    apply mul_le_of_le_one_right (a.law.pos x u)
    have c := b (a.out true x u)
    have d := b (a.out false x u)
    exact abs_le.mpr ⟨by linarith [c.1,d.2],by linarith [c.2,d.1]⟩
  next h => simp only [out,a.agrees x u h,sub_self,abs_zero,le_refl]

end Offer
end
end D0.Independent.TailTransfer
