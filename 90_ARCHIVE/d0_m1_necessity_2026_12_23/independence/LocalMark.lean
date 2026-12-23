import LocalTransfer

/-! The tested variable is one borrower's own mark, irrespective
of how W uses the pair of records. Both clients may receive exactly
the same update. The reference in a local comparison is fixed for
the two uses and may be different on each occupied input. -/
namespace D0.Independent.Echo.Mark
open D0GRExecution Frame

abbrev Tape := Bool → Bool
abbrev Both := Tape × Tape

def side (z : Both) (l : Bool) := if l then z.2 else z.1
def both (z : Both) (b j : Bool) : Both := (marked z.1 b j,marked z.2 b j)
def paired (z : Both) (m : Bool) := z.1 m ^^ z.2 m

theorem returned (z : Both) (b j : Bool) : both (both z b j) b j = z := by
  simp only [both,Borrowed.again]

theorem joint (z : Both) (m b j : Bool) : paired (both z b j) m = paired z m := by
  simp only [paired,both,marked]
  cases j && (m != b) <;> simp

theorem same_selected (z : Both) (l m b j : Bool) :
    side (both z b j) l m = marked (side z l) b j m := by
  cases l <;> rfl

def sample (d : Contact) (x r : Bool) := d.check x r

theorem binary (d : Contact) (x r : Bool) : sample d x r = (x ^^ r) := by
  apply Bool.eq_iff_iff.mpr
  rw [sample,d.compare]
  cases x <;> cases r <;> decide

/-- This is the bit of a local test at one of the two turns.
If a test is omitted on an invalid format its sign is +1. -/
def once (d : Contact) (enable : Bool) (v r : Bool) := enable && sample d v r

def event (d : Contact) (enable m : Bool) (h : Tape) (r b j : Bool) :=
  once d enable (h m) r != once d enable (marked h b j m) r

theorem actual (d : Contact) (enabled m : Bool) (h : Tape) (r b j : Bool) :
    event d enabled m h r b j = (enabled && j && (m != b)) := by
  simp only [event,once,binary,marked]
  cases enabled <;> cases j <;> cases e : (m != b) <;> cases h m <;> cases r <;> rfl

theorem despite (d : Contact) (z : Both) (l m b j r : Bool) :
    paired (both z b j) m = paired z m ∧
    (sample d (side z l m) r != sample d (side (both z b j) l m) r) = (j && (m != b)) := by
  refine ⟨joint z m b j,?_⟩
  rw [same_selected]
  simpa [event,once] using actual d true m (side z l) r b j

/-- If both holders apply the same sign test, two witnesses can
cancel. An independent choice on just one line suffices. -/
theorem simultaneous (d : Contact) (z : Both) (m b j r s : Bool) :
    (event d true m z.1 r b j ^^ event d true m z.2 s b j) = false := by
  simp only [actual]
  simp

theorem moving (d : Contact) (z : Both) (m b j : Bool) :
    sample d (side z false m) (side z true m) =
    sample d (side (both z b j) false m) (side (both z b j) true m) := by
  rw [binary,binary]
  exact (joint z m b j).symm

/-- On the actual working address no verifier has to *measure*
either W control. This identifies our contrast with the event
already used in the admitted one-line calculation. -/
theorem identify {I : Type} {q : I → D0.GRFinish.Reading}
    (w : Hit q) (p : ∀ j, Order (q j)) (d : Contact) (r : Bool) :
    event d w.enabled w.m w.h r ((p w.j).send w.rank w.version w.m) w.issued =
      d.check (first w) (last w p) := by
  apply Bool.eq_iff_iff.mpr
  rw [actual,d.compare]
  simp only [Bool.and_eq_true,bne_iff_ne,ne_eq,controls,Classical.not_imp,and_assoc]
  exact and_congr_right fun _ => and_congr_right fun _ => ne_comm

end D0.Independent.Echo.Mark
