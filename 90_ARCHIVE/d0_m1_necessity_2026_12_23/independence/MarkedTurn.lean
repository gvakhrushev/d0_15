import LocalMark

/-! Both V's have exactly the same hardware. One local pulse on one
holder just before each actual update. Nothing is inserted between
two deliveries from a common command. -/
namespace D0.Independent.Echo.Mark
open D0GRExecution Frame
noncomputable section
abbrev Legs := Bool × Bool

structure Turn where
  enabled : Bool
  m : Bool
  delivered : Bool
  issued : Bool
  reference : Bool

structure Setup where
  command : Both → Bool
  read : Legs → Turn
  left : Bool
  test : Contact

namespace Setup
variable (a : Setup)

def update (v : Legs) (z : Both) :=
  both z (a.read v).delivered (a.read v).issued

def question (v : Legs) (z : Both) :=
  let w := a.read v
  once a.test w.enabled (side z a.left w.m) w.reference

def invoke (x : Legs × Both) :=
  let y := pass_pair (a.command x.2) x.1
  let z := a.update y x.2
  (pass_pair (a.command z) y,z)

def pulse (x : Legs × Both) (on : Bool) :=
  sign on (a.question (pass_pair (a.command x.2) x.1) x.2)

theorem twice (x : Legs × Both) (on : Bool) :
    let w := a.read (pass_pair (a.command x.2) x.1)
    a.invoke (a.invoke x) = x ∧
    a.pulse x on * a.pulse (a.invoke x) on =
      sign on (w.enabled && w.issued && (w.m != w.delivered)) := by
  have idem (u : Bool) (v : Legs) : pass_pair u (pass_pair u v) = v := by
    cases u <;> rfl
  obtain ⟨v,z⟩ := x
  dsimp only [pulse,invoke]
  rw [idem]
  constructor
  · simp only [update,returned,idem]
  let y := pass_pair (a.command z) v
  have diff : (a.question y z != a.question y (a.update y z)) =
      ((a.read y).enabled && (a.read y).issued && ((a.read y).m != (a.read y).delivered)) := by
    simp only [question,update,same_selected]
    exact actual a.test _ _ _ _ _ _
  rw [turn]
  exact congrArg (sign on) diff

/-- All earlier preparations of the actual working address are
present even for a constant command, a command using both holders,
or a command invariant under every available update. -/
theorem present (v : Legs) (z : Both) :
    ∃ x : Legs × Both, x.2 = z ∧ pass_pair (a.command x.2) x.1 = v := by
  refine ⟨(pass_pair (a.command z) v,z),rfl,?_⟩
  cases a.command z <;> simp [pass_pair]

end Setup

/-! On one occupied pair the seven operations from the real old
clock code the direct test BA versus AB. Its value on the invalid
BB arm is also negative. That arm never flips, so its two signs
cancel on the complete word. -/
namespace Ports
open Frame.Word

def program (a p : ℝ) (on : Bool) (v : Four) :=
  let t := if on then top a p (v.2.1,v.2.2.1,v.2.2.2)
    else plain a p (v.2.1,v.2.2.1,v.2.2.2)
  (v.1,t.1,t.2.1,t.2.2)

theorem occupied (a p : ℝ) (square : a^2 = p) (root : p+p^2 = 1) (v : Four) :
    program a p false v = v ∧
    program a p true v = (v.1,-v.2.1,v.2.2.1,-v.2.2.2) := by
  obtain ⟨w,x,y,z⟩ := v
  simp [program,plain_id a p square root,(Frame.Word.pair a p square root _ _ _).1]

/-- The raw sign on all four inputs is exactly the second bit. -/
theorem both_dates : ∀ u x, (x.2 != (pass_pair u x).2) = (u && (x.1 != x.2)) := by
  decide +kernel

theorem raw (h : Legs) (m b j : Bool) (ok : j = true → h.1 ≠ h.2) :
    (h.2 != (pass_pair (j && (m != b)) h).2) = (j && (m != b)) := by
  rw [both_dates]
  by_cases k : j = true
  · simp [k,ok k]
  simp [k]

end Ports
end
end D0.Independent.Echo.Mark
