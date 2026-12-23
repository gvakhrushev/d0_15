import LocalTransfer
import D0.Representation.OrientationZoneDescentNoGo

/-! A single relative product from the signed roles of Book 01.
States are the order C,D or D,C and the two individual sign bits.
The experiment asks for the pre-existing order bit, not the switch
command. A common change of both signs has no effect. -/
namespace D0.Independent.Echo.Oriented
open D0.Foundation.EmpiricalTheoryFactorization D0.Representation.PointedShell
open D0.Claims (Q8)

abbrev Labels := Bool × Bool × Bool
abbrev Device := Bool × Bool
def phase (s : Device) (i : Bool) := if i then s.2 else s.1
def code (i b : Bool) := bookIndex (if i then D else C,b)
def verdict (x : Labels) := x.1 ^^ x.2.1 ^^ x.2.2

theorem product : ∀ x : Labels,
    Q8.mul (code x.1 x.2.1) (code (!x.1) x.2.2) = bookIndex (B,verdict x) := by
  decide +kernel

def moved (s : Device) (u : Bool) (x : Labels) : Labels :=
  if u then (!x.1, x.2.1 ^^ phase s x.1, x.2.2 ^^ phase s (!x.1)) else x

theorem shift : ∀ s u x,
    verdict (moved s u x) = (verdict x ^^ (u && (s.1 == s.2))) := by
  decide +kernel

/-- The command sector is not in the received word. -/
def receipt (s : Device) : EmpiricalTheory where
  State := Bool × Labels
  Catalogue := Unit
  Test := Unit
  Outcome := Labels
  observe r _ _ := moved s r.1 r.2

def keeps (s : Device) := Frame.descends (receipt s) (fun r => verdict r.2)

/-- Even a decoder chosen from scratch must be the old one on all
the received labels, since the switch can also be inactive. -/
theorem criterion (s : Device) : keeps s ↔ s.1 ≠ s.2 := by
  rw [keeps, Frame.sameClass]
  constructor
  · intro h e
    let x : Labels := (false,false,false)
    have c := h (true,x) (false,moved s true x) rfl
    change verdict x = verdict (moved s true x) at c
    rw [shift] at c
    simp [e] at c
  intro d i j sig
  have k : moved s i.1 i.2 = moved s j.1 j.2 := congrFun (congrFun sig ()) ()
  have off : (s.1 == s.2) = false := by simpa using d
  simpa [shift,off] using congrArg verdict k

/-- Reading the returned switch command itself supplies the missing bit. -/
theorem disclosed : ∀ s u x,
    (verdict (moved s u x) ^^ (u && (s.1 == s.2))) = verdict x := by
  decide +kernel

/-- Exact change of coordinates on the full table. Minus sign for
the role B is independently optional in this check only. -/
def extension (s : Device) (flipB : Bool) (k : Fin 8) : Fin 8 :=
  ![0,1,bookIndex (B,flipB),bookIndex (B,!flipB),code true s.1,
    code true (!s.1),code false s.2,code false (!s.2)] k

theorem full_table : ∀ s f,
    respectsProduct (extension s f) ↔ (s.1 = s.2 ↔ f = true) := by
  unfold respectsProduct
  decide +kernel

theorem fixed (s : Device) : respectsProduct (extension s false) ↔ keeps s := by
  simp [full_table,criterion]

/-- The same signed transposition twice on a separated arm. -/
def step (s : Device) (x : Bool × Bool) : Bool × Bool :=
  (!x.1,x.2 ^^ phase s x.1)

theorem square : ∀ s x,
    step s (step s x) = (x.1, x.2 ^^ (s.1 != s.2)) := by
  decide +kernel

theorem directed (s : Device) (x : Bool × Bool) :
    step s (step s x) ≠ x ↔ keeps s := by
  rw [criterion,square]
  revert s x
  decide +kernel

end D0.Independent.Echo.Oriented
