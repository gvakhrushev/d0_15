import BornLimit
import TwoColumns

/-! A reference using twice the initial mark, versus the initial and
returned marks. Both tests use the occupied letter of the recipient.
The detector may depend on the history. Its output on the second
letter may be entirely wrong. -/
namespace D0.Independent.Echo.Born
open D0.GRFinish D0GRExecution Finset
noncomputable section
variable {I : Type} {q : I → Reading}

structure Panel (b : Issue q) where
  t : Test
  ok : t.ready
  read : b.X → Bool → Bool → Effect
  yes : ∀ x i, t.s^2 ≤ (read x i i).a
  no : ∀ x i j, i ≠ j → (read x i j).a ≤ t.t^2

namespace Panel
variable {b : Issue q} (r : Panel b) (p : ∀ i, Order (q i))

/-- These bits describe just the selected local mark, regardless of
the actual command wired into W. -/
def reference := ∑ x, b.w x^2 *
  (r.read x (first (b.hit x)) (first (b.hit x))).rate r.t.c r.t.d

def observed := ∑ x, b.w x^2 *
  (r.read x (first (b.hit x)) (last (b.hit x) p)).rate r.t.c r.t.d

theorem local_bounds (x : b.X) (i j : Bool) :
    (if i ≠ j then r.t.difference else 0) ≤
       (r.read x i i).rate r.t.c r.t.d - (r.read x i j).rate r.t.c r.t.d ∧
    (r.read x i i).rate r.t.c r.t.d - (r.read x i j).rate r.t.c r.t.d ≤
       if i ≠ j then 1 else 0 := by
  by_cases h : i = j
  · simp [h]
  simp only [if_pos h]
  exact ⟨r.t.separated r.ok _ _ (r.yes x i) (r.no x i j h),
    (sub_le_self _ ((r.read x i j).nonneg _ _)).trans
      ((r.read x i i).upper _ _ r.t.unit)⟩

def mass := Instrument.mass (b.toRun.flags Mark.logical p) b.w

theorem interval :
    r.t.difference * mass (b := b) p ≤ r.reference - r.observed p ∧
    r.reference - r.observed p ≤ mass (b := b) p := by
  simp only [reference,observed,mass,Instrument.mass,Run.flags,
    Mark.logical.compare,mul_sum,← sum_sub_distrib]
  constructor
  · refine sum_le_sum fun x _ => ?_
    rw [← mul_sub]
    convert mul_le_mul_of_nonneg_left
      (r.local_bounds x (first (b.hit x)) (last (b.hit x) p)).1 (sq_nonneg (b.w x)) using 1
    split <;> simp [mul_comm]
  refine sum_le_sum fun x _ => ?_
  rw [← mul_sub]
  convert mul_le_mul_of_nonneg_left
    (r.local_bounds x (first (b.hit x)) (last (b.hit x) p)).2 (sq_nonneg (b.w x)) using 1
  split <;> simp

theorem criterion : r.reference ≤ r.observed p ↔ ∀ j, (p j).good := by
  have zero : mass (b := b) p = 0 ↔ ∀ j, (p j).good :=
    (Frame.mass_zero _ b.w b.live).trans (b.toRun.changes Mark.logical p)
  constructor
  · intro passes
    apply zero.mp
    refine le_antisymm ?_ ?_
    · apply le_of_mul_le_mul_left _ (r.t.threshold.mpr r.ok)
      rw [mul_zero]
      exact (r.interval p).1.trans (sub_nonpos.mpr passes)
    unfold mass Instrument.mass
    exact sum_nonneg fun _ _ => by split <;> positivity
  intro good
  exact sub_nonpos.mp ((r.interval p).2.trans_eq (zero.mpr good))

def enough := ∃ u, r.reference ≤ r.observed u

theorem exact : r.enough ↔ ∀ j, (q j).possible := by
  simp only [enough,r.criterion,← order_iff]
  exact Classical.skolem.symm

end Panel

variable (F : Family) (u : Use.Application F) (a : ∀ t n, Panel (u t n))

theorem readings (t : F.Tape) :
    (∀ n, (a t n).enough) ↔ F.tests t Reading.possible := by
  simp only [Panel.exact,Family.tests,Execution.ask,Execution.Idx,Prod.forall]

theorem paid (limits : F.Limits) (ledger : Record F)
    (take : ∀ t, F.issued t → ∀ n, (a t n).enough)
    (issue : ∀ t, F.liftCandidate t → (∀ n, (a t n).enough) → F.issued t) :
    F.Conclusion := by
  apply F.sameFamily limits _ ledger.work
  exact ⟨fun t h => (readings F u a t).mp (take t h),
     fun t h k => issue t h ((readings F u a t).mpr k)⟩

theorem image (limits : F.Limits) (ledger : Record F) (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ ∀ n, (a t n).enough := by
  constructor
  · intro sol
    obtain ⟨t,_,here,ok⟩ := limits.backward x sol
    exact ⟨t,here,(readings F u a t).mpr ((F.capacity t).mpr ok)⟩
  rintro ⟨t,here,ok⟩
  have small := limits.count t ((F.capacity t).mp ((readings F u a t).mp ok))
  exact limits.forward t x here (F.recoverSource ledger.work t ((F.transfer ledger.work t).mpr small))

end
end D0.Independent.Echo.Born
