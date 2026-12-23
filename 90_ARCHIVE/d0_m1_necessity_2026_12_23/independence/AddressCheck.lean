import MarkedTurn
import ReadBack

/-! The two sites can run identical checks, without independently
switching any interaction on or off. The reference says which slot
and which value was claimed. At fixed m the other slot is a reference
that disagrees with both possible contents of m. -/
namespace D0.Independent.Echo.Mark
open D0GRExecution Frame D0.Foundation.VerifiabilityNecessity
noncomputable section

abbrev Label := Bool × Bool

structure Receiver where
  P : VerificationProtocol
  valid : VerificationContract P
  word : Label → P.State
  recorded : Function.Injective word
  line : P.Line
  catalog : P.Catalogue

namespace Receiver
variable (a : Receiver)

def ask (x r : Label) :=
  a.P.compare a.line a.catalog (a.P.record (a.word x)) (a.P.record (a.word r))

theorem forced (x r : Label) : a.ask x r = (x != r) := by
  apply Bool.eq_iff_iff.mpr
  rw [ask,a.valid.correct,decide_eq_true_eq,bne_iff_ne,ne_eq,ne_eq,a.recorded.eq_iff]

def switch (x y r : Label) := a.ask x r != a.ask y r

theorem membership (x y r : Label) :
    a.switch x y r = ((x == r) != (y == r)) := by
  rw [switch,a.forced,a.forced]
  simp [bne]

theorem slot (m x y : Bool) (r : Label) :
    a.switch (m,x) (m,y) r = ((m == r.1) && (x != y)) := by
  rw [a.membership]
  revert m x y r
  decide +kernel

end Receiver

/-- With an unaddressed two-symbol word every allowed reference
changes its answer on a flip. The two contributions would cancel. -/
theorem binary_cancel (d e : Contact) (x y r s : Bool) :
    (sample d x r != sample d (!x) r) = (sample e y s != sample e (!y) s) := by
  rw [binary,binary,binary,binary]
  cases x <;> cases y <;> cases r <;> cases s <;> decide

def questions (a b : Receiver) (z : Both) (m : Bool) (r t : Label) :=
  a.ask (m,z.1 m) r ^^ b.ask (m,z.2 m) t

theorem crossed (a b : Receiver) (z : Both) (m v j : Bool) (r t : Label) :
    (questions a b z m r t != questions a b (both z v j) m r t) =
       ((r.1 != t.1) && j && (m != v)) := by
  have law : ∀ i k l n : Bool, ((i ^^ k) != (l ^^ n)) = ((i != l) ^^ (k != n)) := by
    decide
  unfold questions
  rw [law,← Receiver.switch,← Receiver.switch,Receiver.slot,Receiver.slot]
  simp only [both,marked]
  split <;> rename_i h
  · cases m <;> cases r.1 <;> cases t.1 <;> simp_all
  simp [Bool.and_assoc,h]

theorem hardware (a b : Receiver) (z : Both) (m v j : Bool) (r t : Label)
    (e : Bool) :
    sign e (questions a b z m r t) * sign e (questions a b (both z v j) m r t) =
    sign (r.1 != t.1) (e && j && (m != v)) := by
  rw [turn,crossed]
  simp only [sign,Bool.and_assoc]
  rw [Bool.and_left_comm]

theorem both_slots (r t : Label) : (∀ m : Bool,
    ((m == r.1) != (m == t.1)) = true) ↔ r.1 ≠ t.1 := by
  revert r t
  decide +kernel

end
end D0.Independent.Echo.Mark
