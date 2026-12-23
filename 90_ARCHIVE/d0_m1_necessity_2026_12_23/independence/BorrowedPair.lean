import Dated
import Criterion

/-! The old letter is temporarily on one already occupied leg of r.
The two rank runs use the same address β. They may read that address,
the submission and the other controls but neither entering value of r
nor c. The pair of borrowed marks is returned on all inputs. -/
namespace D0.Independent
open D0GRExecution D0.GRFinish Paths
noncomputable section

namespace Borrowed

structure Cell where
  a : Bool
  d : Bool
  c : Bool
  h : Bool → Bool

def place (x : Cell) := {x with a := x.d, d := x.a}

def gate (m active : Bool) (x : Cell) :=
  let e := pass_pair (active && x.h m) (x.d,x.c)
  {x with d := e.1, c := e.2}

def turn (answer valid : Bool → Bool) (x : Cell) :=
  {x with h := marked x.h (answer x.a) (valid x.a)}

def run (m active : Bool) (answer valid : Bool → Bool) (x : Cell) :=
  place (turn answer valid (gate m active (turn answer valid (gate m active (place x)))))

theorem again (h : Bool → Bool) (v b : Bool) :
    marked (marked h b v) b v = h := by
  funext i
  simp only [marked]
  split <;> simp

theorem end_state (m active : Bool) (answer valid : Bool → Bool) (x : Cell) :
    run m active answer valid x =
      let ac := pass_pair (active && valid x.d && (m != answer x.d)) (x.a,x.c)
      ⟨ac.1,x.d,ac.2,x.h⟩ := by
  change Cell.mk
    (pass_pair (active && marked x.h (answer x.d) (valid x.d) m)
      (pass_pair (active && x.h m) (x.a,x.c))).1 x.d
    (pass_pair (active && marked x.h (answer x.d) (valid x.d) m)
      (pass_pair (active && x.h m) (x.a,x.c))).2
    (marked (marked x.h (answer x.d) (valid x.d)) (answer x.d) (valid x.d)) = _
  rw [again,paired_switch]

/-- The old leg must not be used secretly to select the second table.
Once the two runs use one address all auxiliary bits are back even
if this entry is wrong. -/
theorem restored (m active : Bool) (answer valid : Bool → Bool) (x : Cell) :
    (run m active answer valid x).d = x.d ∧
    (run m active answer valid x).h = x.h := by
  rw [end_state]
  exact ⟨rfl,rfl⟩

theorem involution (m active : Bool) (answer valid : Bool → Bool) (x : Cell) :
    run m active answer valid (run m active answer valid x) = x := by
  rw [end_state, end_state]
  simp only [pass_pair]
  split <;> rfl

end Borrowed

variable {I : Type} {q : I → Reading}
namespace Block
open Borrowed

/-- On a fixed signed old input. β need only be tied to the occupied
entry d. The route at the other value of d is immaterial on this run. -/
structure Circuit (b : Block q) (p : ∀ j, Order (q j)) where
  paid : Dated Bool b.X
  leg : b.X → Bool
  answer : b.X → Bool → Bool
  valid : b.X → Bool → Bool
  table : ∀ x, answer x (leg x) =
    (p (b.hit x).j).send (b.hit x).rank (b.hit x).version (b.hit x).m
  known : ∀ x, valid x (leg x) = (b.hit x).issued
  wire : ∀ x, (paid.step (b.old,x)).1 =
    (run (b.hit x).m (b.hit x).enabled (answer x) (valid x)
      ⟨b.old,leg x,b.fresh x,(b.hit x).h⟩).a

namespace Circuit
variable {b : Block q} {p : ∀ j, Order (q j)} (u : Circuit b p)

theorem point (x : b.X) : (u.paid.step (b.old,x)).1 = b.current p x := by
  rw [u.wire,end_state,current,Hit.route]
  simp only [u.table,u.known]

theorem same : ∃ x, (u.paid.step (b.old,x)).1 = b.old := by
  obtain ⟨x,diag⟩ := b.diagonal
  refine ⟨x,?_⟩
  rw [u.point,current,Hit.route,diag]
  unfold pass_pair
  split <;> rfl

theorem full : u.paid.stable b.old ↔ ∀ j, (p j).good := by
  constructor
  · intro fixed
    apply (b.on_record p).mp
    exact (Mark.iff_constant _ _).mpr
      ⟨b.old,fun x => (u.point x).symm.trans (fixed x)⟩
  · exact fun ok x => (u.point x).trans (b.fixed p ok x)

theorem test : (∃ f : Bool → b.X → ℝ, u.paid.old b.old f) ↔
    Nonempty (Mark b.port (b.current p)) := by
  rw [u.paid.possible _ u.same,u.full,b.on_record]

theorem no_new {E : Type} [NormedAddCommGroup E] [NormedSpace ℝ E]
    {f : Bool → b.X → E} (off : u.paid.old b.old f) :
    Nonempty (Mark b.port (b.current p)) :=
  (b.on_record p).mpr (u.full.mp (u.paid.holds u.same off))

end Circuit
end Block
end
end D0.Independent
