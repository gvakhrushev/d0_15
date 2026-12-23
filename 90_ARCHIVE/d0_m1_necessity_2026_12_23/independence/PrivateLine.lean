import BorrowedPair

/-! A finite local memory is used twice. For equal controls the holder
can stay in any of its old states, including occupied and refusal states.
No law of the paid field goes into that requirement. -/
namespace D0.Independent.Echo
open D0GRExecution D0.GRFinish
noncomputable section

structure Memory (H : Type) where
  put : Bool → H → H
  get : Bool → H → H
  undo : ∀ i h, get i (put i h) = h

namespace Memory
variable {H : Type} (m : Memory H)

def test (h : H) (x y : Bool) := m.get y (m.put x h)
def sees (h : H) := m.put false h ≠ m.put true h

variable [Finite H]

theorem onto (i : Bool) : Function.Surjective (m.put i) :=
  Finite.surjective_of_injective (Function.LeftInverse.injective (m.undo i))

theorem reverse (i : Bool) (h : H) : m.put i (m.get i h) = h := by
  obtain ⟨x,rfl⟩ := m.onto i h
  rw [m.undo]

theorem difference (h : H) (x y : Bool) :
    m.test h x y = h ↔ x = y ∨ ¬ m.sees h := by
  have k : m.test h x y = h ↔ m.put x h = m.put y h := by
    constructor
    · intro e
      rw [← m.reverse y (m.put x h),show m.get y (m.put x h) = h from e]
    · intro e
      rw [test,e,m.undo]
  rw [k,sees]
  cases x <;> cases y <;> simp [eq_comm]

end Memory

/-- Occupied pair. It is immaterial which of AB and BA it held. -/
def pair : Memory (Bool × Bool) where
  put := pass_pair
  get := pass_pair
  undo i h := by cases i <;> rfl

theorem separating (x y : Bool) : pair.sees (x,y) ↔ x ≠ y := by
  cases x <;> cases y <;> simp [Memory.sees,pair,pass_pair]

variable {I : Type} {q : I → Reading} (w : Hit q) (p : ∀ j, Order (q j))

def first := w.enabled && w.h w.m
def last := w.enabled && marked w.h ((p w.j).send w.rank w.version w.m) w.issued w.m

theorem controls : first w = last w p ↔
    (w.enabled = true → w.issued = true → (p w.j).send w.rank w.version w.m = w.m) := by
  unfold first last marked
  cases w.enabled <;> cases w.issued <;>
    cases w.m <;> cases (p w.j).send w.rank w.version false <;>
    cases (p w.j).send w.rank w.version true <;> simp

/-- No old a or c. The question needs only to occur with both controls
valid. In particular β never needs to be changed by an old exchange. -/
structure Run (q : I → Reading) where
  X : Type
  [words : Fintype X]
  hit : X → Hit q
  reach : ∀ j i, ∀ hi : i ∉ (q j).last, ∀ s m, ∃ x h,
    hit x = ⟨j,i,s,m,h,true,true,fun _ => hi⟩

attribute [instance] Run.words

namespace Run
variable (r : Run q) {H : Type} [Finite H] (m : Memory H) (h : H)

def back (x : r.X) := m.test h (first (r.hit x)) (last (r.hit x) p)

theorem restored :
    (∀ x, r.back p m h x = h) ↔ ¬ m.sees h ∨ ∀ j, (p j).good := by
  simp only [back,Memory.difference,controls]
  by_cases ready : m.sees h
  · simp only [ready,not_true_eq_false,or_false,false_or]
    constructor
    · intro t j i hi s a
      obtain ⟨x,_,eq⟩ := r.reach j i hi s a
      have get := t x
      rw [eq] at get
      exact get rfl rfl
    · exact fun ok x enabled _ => ok _ _ ((r.hit x).inside enabled) _ _
  simp [ready]

theorem possible (seen : m.sees h) :
    (∃ p, ∀ x, r.back p m h x = h) ↔ ∀ j, (q j).possible := by
  simp only [restored,seen,not_true_eq_false,false_or,← order_iff]
  exact Classical.skolem.symm

end Run
end
end D0.Independent.Echo
