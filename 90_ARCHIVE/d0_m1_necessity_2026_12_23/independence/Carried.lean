import ScoreBill

/-! One actual sample space for both questions. After the second
conjugated pass even a bad order must restore the whole borrowed
alphabet. That contact calibrates prices also off the accepted set. -/
namespace D0.Independent.Echo.Born
open Finset D0.GRFinish
open scoped Classical
noncomputable section

variable {I : Type} {q : I → Reading} {b : Issue q} (c : Borrow b)

structure Carried (c : Borrow b) where
  bill : Bill
  gold : bill.a^2 = bill.b
  method : Method bill
  -- The still active short A inside the B task has no further
  -- letters. It and any other untouched sectors count as declines.
  Idle : Type
  [idle : Fintype Idle]
  share : ℝ
  positive : 0 < share
  names : (Idle ⊕ (b.X × c.s.H)) ≃ bill.X
  prepared : ∀ x y, bill.μ (names (.inr (x,y))) = share * (b.w x^2 * c.s.mass y)
  room : share * c.s.mass c.s.top < 1

attribute [instance] Carried.idle

namespace Carried
variable {c} (r : Carried c) (p : ∀ i, Order (q i))

def changed (x : b.X) (y : c.s.H) :=
  (c.cell x).cell.test y (first (b.hit x)) (last (b.hit x) p)

theorem returned (x : b.X) (y : c.s.H) :
    (c.cell x).cell.test (changed (c := c) p x y)
      (last (b.hit x) p) (first (b.hit x)) = y :=
  (c.cell x).reverse _ _ _

def event (pick : b.X → c.s.H → c.s.H) : Stop r.bill where
  gold := r.gold
  method := r.method
  yes w := (r.names.symm w).elim (fun _ => false)
    (fun a => decide (pick a.1 a.2 = c.s.top))

theorem rate (pick : b.X → c.s.H → c.s.H) :
    (r.event pick).initial = r.share * (∑ x, b.w x^2 *
      ∑ y, if pick x y = c.s.top then c.s.mass y else 0) := by
  rw [Stop.initial,← Equiv.sum_comp r.names,Fintype.sum_sum_type,Fintype.sum_prod_type]
  simp only [event,Equiv.symm_apply_apply,Sum.elim_inl,Sum.elim_inr,decide_eq_true_eq,
    Bool.false_eq_true,↓reduceIte,sum_const_zero,zero_add,r.prepared,mul_sum]
  refine sum_congr rfl fun x _ => sum_congr rfl fun y _ => ?_
  split <;> simp

def finalContact := r.event (fun _ y => y)
def firstContact := r.event (changed (c := c) p)

theorem terminal : r.finalContact.initial = r.share * c.s.mass c.s.top := by
  rw [finalContact,rate]
  simp [← sum_mul,b.unit]

theorem early : (r.firstContact p).initial = r.share * c.count p := by
  rw [firstContact,rate]
  apply congrArg (r.share * ·)
  apply sum_congr rfl
  intro x _
  exact congrArg (b.w x^2 * ·)
    ((c.cell x).probability (first (b.hit x)) (last (b.hit x) p))

def accepts := (r.firstContact p).passes (r.share * c.s.mass c.s.top)
def pays := r.finalContact.passes (r.share * c.s.mass c.s.top)

theorem expenses : r.pays ↔ r.bill.calibrated := by
  rw [pays,r.finalContact.exact _ r.room r.terminal.le,r.terminal]
  simp

theorem holds :
    r.accepts p ↔ r.bill.calibrated ∧ ∀ i, (p i).good := by
  have nn : 0 ≤ Panel.mass (b := b) p := by
    unfold Panel.mass Instrument.mass
    exact sum_nonneg fun _ _ => by split <;> positivity
  have bound : (r.firstContact p).initial ≤ r.share * c.s.mass c.s.top := by
    rw [r.early]
    exact mul_le_mul_of_nonneg_left (sub_nonneg.mp ((mul_nonneg c.s.positive.le nn).trans (c.loss p))) r.positive.le
  rw [accepts,(r.firstContact p).exact _ r.room bound,r.early,mul_le_mul_iff_right₀ r.positive,c.iff_all]

theorem necessary (pass : r.accepts p) : r.pays :=
  r.expenses.mpr ((r.holds p).mp pass).1

theorem actual (h : r.pays) : Readings r.bill := by
  have calibrated := r.expenses.mp h
  have tests := r.bill.calibrated_readings calibrated
  exact .literal (fun i x => (calibrated.2 i x).1.le) tests.1.le tests.2.ge

end Carried
end
end D0.Independent.Echo.Born
