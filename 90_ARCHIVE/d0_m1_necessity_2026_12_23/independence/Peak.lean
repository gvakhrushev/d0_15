import BornUse

/-! No choice of truth table for a reversible comparison on occupied
letters. Only one local preparation has to expose the compared bit.
The final test need not track histories or perform interference. -/
namespace D0.Independent.Echo.Born
open Finset D0.GRFinish D0.Foundation.VerifiabilityNecessity
noncomputable section

structure Peak where
  H : Type
  [finite : Fintype H]
  mass : H → ℝ
  valid : ∀ i, 0 ≤ mass i
  total : ∑ i, mass i = 1
  top : H
  gap : ℝ
  positive : 0 < gap
  lead : ∀ j, j ≠ top → gap ≤ mass top - mass j

attribute [instance] Peak.finite

/-- Distinguish the two settings only on this one input. There
is no requirement for a readout during the delivered trial. -/
structure Exposed (s : Peak) where
  cell : Memory s.H
  test : Contact
  observe : s.H → Bool
  seen : ∀ i, observe (cell.put i s.top) = test.check i false

namespace Exposed
variable {s : Peak} (b : Exposed s)

theorem separates : b.cell.sees s.top := by
  intro h
  have d := congrArg b.observe h
  rw [b.seen,b.seen] at d
  exact (b.test.compare false false).mp (d.trans ((b.test.compare true false).mpr (by decide))) rfl

theorem reverse (i j : Bool) (v : s.H) :
    b.cell.test (b.cell.test v i j) j i = v := by
  rw [Memory.test,Memory.test,b.cell.reverse,b.cell.undo]

def measured (i j : Bool) := s.mass (b.cell.test s.top j i)

theorem probability [DecidableEq s.H] (i j : Bool) :
    (∑ v, if b.cell.test v i j = s.top then s.mass v else 0) = b.measured i j := by
  have d (v : s.H) : b.cell.test v i j = s.top ↔ b.cell.test s.top j i = v := by
    constructor
    · intro h
      rw [← h,b.reverse]
    intro h
    rw [← h,b.reverse]
  simp only [d,sum_ite_eq,mem_univ,ite_true,measured]

theorem top (i j : Bool) :
    (if i ≠ j then s.gap else 0) ≤ s.mass s.top - b.measured i j ∧
    (i=j → b.measured i j = s.mass s.top) := by
  by_cases eq : i=j
  · simp [eq,measured,Memory.test,b.cell.undo]
  simp only [if_pos eq]
  exact ⟨s.lead _ (fun h => ((b.cell.difference s.top j i).mp h).elim
    (Ne.symm eq) (fun f => f b.separates)),fun h => (eq h).elim⟩

end Exposed

variable {I : Type} {q : I → Reading} {word : Issue q}
structure Borrow (word : Issue q) where
  s : Peak
  cell : word.X → Exposed s

namespace Borrow
variable (b : Borrow word) (p : ∀ i, Order (q i))

def count := ∑ x, word.w x^2 *
   (b.cell x).measured (first (word.hit x)) (last (word.hit x) p)

theorem loss : b.s.gap * Panel.mass (b := word) p ≤ b.s.mass b.s.top - b.count p := by
  simp only [Panel.mass,Instrument.mass,Run.flags,Mark.logical.compare,mul_sum,count]
  conv_rhs => lhs; rw [← one_mul (b.s.mass b.s.top),← word.unit,sum_mul]
  rw [← sum_sub_distrib]
  refine sum_le_sum fun x _ => ?_
  rw [← mul_sub]
  convert mul_le_mul_of_nonneg_left
    ((b.cell x).top (first (word.hit x)) (last (word.hit x) p)).1 (sq_nonneg (word.w x)) using 1
  split <;> simp [mul_comm]

theorem iff_all : b.s.mass b.s.top ≤ b.count p ↔ ∀ i, (p i).good := by
  rw [← word.toRun.changes Mark.logical p]
  constructor
  · intro h
    apply (Frame.mass_zero _ word.w word.live).mp
    change Panel.mass (b := word) p = 0
    refine le_antisymm ?_ (sum_nonneg fun _ _ => by split <;> positivity)
    apply le_of_mul_le_mul_left _ b.s.positive
    rw [mul_zero]
    exact (b.loss p).trans (sub_nonpos.mpr h)
  intro good
  have same (x : word.X) : first (word.hit x) = last (word.hit x) p :=
    Classical.byContradiction fun ne => good x ((Mark.logical.compare _ _).mpr ne)
  have n (x : word.X) :
      (b.cell x).measured (first (word.hit x)) (last (word.hit x) p) = b.s.mass b.s.top :=
    ((b.cell x).top _ _).2 (same x)
  simp only [count,n,← sum_mul,word.unit,one_mul,le_refl]

def accepted := ∃ u, b.s.mass b.s.top ≤ b.count u

theorem capacity : b.accepted ↔ ∀ i, (q i).possible := by
  simp only [accepted,b.iff_all,← order_iff]
  exact Classical.skolem.symm

end Borrow
end
end D0.Independent.Echo.Born
