import Joint
import Probe

/-! The old socket need never announce a at an intermediate deadline.
We record what the socket did carry, on a possibly tiny nonempty subevent
of an old retained response. A cylinder of a fixed old address contains
the two submissions to each table for both addresses reached by W. -/
namespace D0.Independent
open D0.GRFinish D0GRExecution
noncomputable section

variable {I : Type} {q : I → Reading}

structure Block (q : I → Reading) where
  X : Type
  [words : Fintype X]
  port : Port X
  old : Bool
  fresh : X → Bool
  hit : X → Hit q
  diagonal : ∃ x, fresh x = old
  reach : ∀ j i, ∀ hi : i ∉ (q j).last, ∀ s m, ∃ x h,
    fresh x = !old ∧ hit x = ⟨j,i,s,m,h,true,true,fun _ => hi⟩

attribute [instance] Block.words

namespace Block
variable (d : Block q)

def current (p : ∀ j, Order (q j)) (x : d.X) :=
  ((d.hit x).execute p d.old (d.fresh x)).1

theorem fixed (p : ∀ j, Order (q j)) (ok : ∀ j, (p j).good) :
    ∀ x, d.current p x = d.old := by
  intro x
  rw [current,Hit.route]
  by_cases h : (d.hit x).enabled = true
  · rw [ok _ _ ((d.hit x).inside h)]
    simp [pass_pair]
  · simp [pass_pair,h]

theorem necessary (p : ∀ j, Order (q j)) (r : Mark d.port (d.current p)) :
    ∀ j, (p j).good := by
  obtain ⟨x,diag⟩ := d.diagonal
  have name := r.everywhere x
  rw [current,diag,Hit.route] at name
  have a : d.old = r.answer := by
    unfold pass_pair at name
    split at name <;> exact name
  intro j i hi s m
  obtain ⟨w,_,c,t⟩ := d.reach j i hi s m
  have eq := (r.everywhere w).trans a.symm
  rw [current,c,t,Hit.route] at eq
  by_contra ne
  simp [pass_pair,Ne.symm ne] at eq

def verified := ∃ p, Nonempty (Mark d.port (d.current p))

theorem on_record (p : ∀ j, Order (q j)) :
    Nonempty (Mark d.port (d.current p)) ↔ ∀ j, (p j).good := by
  constructor
  · rintro ⟨r⟩
    exact d.necessary p r
  · intro ok
    exact (Mark.iff_constant _ _).mpr ⟨d.old, d.fixed p ok⟩

theorem capacity : d.verified ↔ ∀ j, (q j).possible := by
  simp only [verified,on_record,← order_iff]
  exact Classical.skolem.symm

end Block

namespace Probe
variable {x : ℝ} (a : Probe x)

theorem small (h : a.q.possible) : |x| ≤ a.τ := by
  rw [Reading.possible,first_reading_iff] at h
  have k : Order.H a.q ≤ a.q.last.card := by unfold Order.H; omega
  have ng : 0 < (a.q.last.card : ℝ) := by exact_mod_cast a.last
  apply le_of_mul_le_mul_right _ ng
  rw [a.count]
  exact mul_le_mul_of_nonneg_left (by exact_mod_cast k) a.pos.le

end Probe
end
end D0.Independent
