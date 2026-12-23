import GRFinish
import D0.Foundation.VerificationCore
import D0.Foundation.EndogenousActionQuantum

/-!
An executable test of a universal implication. All configurations below are inputs of
ONE append-only instrument. They are observed and held fixed between repetitions.
They are not a catalogue argument of the verifier. This is not a replacement for the
Book III instrument of §7.7с.6.
-/

namespace D0.M1Test

open D0.GRFinish
open D0.Foundation.VerifiabilityNecessity
open D0.Foundation.EmpiricalTheoryFactorization
open D0.Foundation.VerificationCore
open D0.Foundation.M1ClassAdmissibility
open D0.Foundation.EndogenousActionQuantum

/-- The two occupied inputs of the apparatus. -/
abbrev Pair := Bool × Bool

/-- The return buffer is shared, the second cell is reread, or the last position
is available for deferral. These are three separately readable bits of the apparatus. -/
structure Setup where
  shared : Bool
  reread : Bool
  defer : Bool
  deriving DecidableEq, Repr

def ordinary : Setup := ⟨false, false, false⟩
def busy     : Setup := ⟨true,  false, false⟩
def extra    : Setup := ⟨false, true,  false⟩
def wide     : Setup := ⟨false, false, true⟩

def both (x : Pair) : Bool := x.1 && x.2

/-- On the distinguished channel, one fixed position plus one possible position.
The second presentation reverses the order of the lists. -/
def flag (x : Pair) (i : Fin 74) (sign : Bool) : Bool :=
  (i == 0) && (if sign then x.1 else x.2)

def terminal (a : Setup) (x : Pair) (i : Fin 74) : Bool :=
  (i == 0) && a.defer && x.2

def places (b : Bool) : Finset (Fin 2) := if b then {0,1} else {0}
def lastSlot (b : Bool) : Finset (Fin 2) := if b then {1} else ∅

def reading (a : Setup) (x : Pair) (i : Fin 74) (sign : Bool) : Reading :=
  ⟨2, places (flag x i sign), places (flag x i (!sign)), lastSlot (terminal a x i)⟩

/-- The actual contact succeeds if every mismatch at the second position can
be put at the terminal position. In this two-place apparatus the identity
permutation already works. -/
def contact (a : Setup) (x : Pair) (i : Fin 74) (sign : Bool) : Bool :=
  (flag x i sign == flag x i (!sign)) || terminal a x i

theorem contact_exact (a : Setup) (x : Pair) (i : Fin 74) (sign : Bool) :
    (reading a x i sign).bound ↔ contact a x i sign = true := by
  unfold reading Reading.bound contact
  cases flag x i sign <;> cases flag x i (!sign) <;> cases terminal a x i <;> decide

/-- With two occupied cells the shared output buffer cannot be borrowed. -/
def free (a : Setup) (x : Pair) : Bool := !(a.shared && both x)

def deliver (a : Setup) (x : Pair) : Bool :=
  contact a x 0 true && free a x

/-- On a shared output the third slot does not exist. A retained
old letter blocks its own slot, so it cannot be used to send a new answer. -/
def writable (a : Setup) (x : Pair) (i : Fin 3) : Prop :=
  (i = 0 ∧ x.1 = false) ∨ (i = 1 ∧ x.2 = false) ∨ (i = 2 ∧ a.shared = false)

theorem free_iff (a : Setup) (x : Pair) : free a x = true ↔ ∃ i, writable a x i := by
  rcases x with ⟨b,c⟩
  unfold free both writable
  cases a.shared <;> cases b <;> cases c <;> simp

/-- Every event costs one tick. The extra read, when present, really occurs
on the positive channel if the second cell is occupied. It is in the receipt. -/
def ticks (a : Setup) (x : Pair) (i : Fin 74) (s : Bool) : ℕ :=
  1 + (flag x i s).toNat + (a.reread && x.2 && (i == 0) && s).toNat

theorem ticks_pos (a : Setup) (x : Pair) (i : Fin 74) (s : Bool) :
    1 ≤ ticks a x i s := by unfold ticks; omega

structure Request where
  setup : Setup
  inputs : Pair
  level : ℕ
  copy : Fin (level+1)
  channel : Fin 74
  polarity : Bool
  deriving DecidableEq

structure Receipt where
  request : Request
  lhs : Bool
  rhs : Bool
  late : Bool
  early : Bool
  room : Bool
  accept : Bool
  length : ℕ
  deriving DecidableEq

def observe (r : Request) : Receipt :=
  let a := r.setup
  let x := r.inputs
  let i := r.channel
  let s := r.polarity
  ⟨r, flag x i s, flag x i (!s), terminal a x i, contact a x i s, free a x,
    deliver a x, ticks a x i s⟩

abbrev History := List Request

def receipt (h : History) := h.map observe

theorem receipt_injective : Function.Injective receipt :=
  List.map_injective_iff.mpr (fun _ _ e => congrArg Receipt.request e)

def sample (a : Setup) (x : Pair) : Request := ⟨a,x,0,0,0,true⟩

/-- Repetition starts on the indicated line's own input word. A catalogue
may swap the two presentations. It cannot select a different answer. -/
def compareRecords (swap : Bool) (u v : List Receipt) : Bool :=
  if swap then decide (v ≠ u) else decide (u ≠ v)

def verifier : VerificationProtocol where
  State := History
  Record := List Receipt
  Line := Bool
  Catalogue := Bool
  record := receipt
  compare _ := compareRecords

theorem verified : VerificationContract verifier where
  state_nontrivial := ⟨[], [sample ordinary (false, false)], by
    change ([] : History) ≠ [sample ordinary (false,false)]
    simp⟩
  line_nontrivial := ⟨false, true, by change (false : Bool) ≠ true; decide⟩
  catalogue_nonempty := ⟨false⟩
  correct := by
    intro l c x y
    change compareRecords c (receipt x) (receipt y) = decide (x ≠ y)
    change History at x y
    change Bool at c
    cases c <;> simp [compareRecords, receipt_injective.eq_iff, ne_comm] <;> rfl

theorem comparison_M1 (l : verifier.Line) :
    M1ClassAdmissible (verificationCatalogueSystem verifier) l :=
  m1_as_verifiability_necessity verified l

/-- No verdict is supplied as an input to the other line. Intervening
on either local history or renaming cannot change the other output. -/
abbrev Trial := History × History
def replay (b : Bool) (x : Trial) : Bool := compareRecords b (receipt x.1) (receipt x.2)
def twoRuns (b c : Bool) (x y : Trial) : Bool × Bool := (replay b x, replay c y)

theorem disjoint (b c d : Bool) (x y z : Trial) :
    (twoRuns b c x y).2 = (twoRuns d c z y).2 ∧
    (twoRuns b c x y).1 = (twoRuns b d x z).1 := ⟨rfl,rfl⟩

theorem can_disagree :
    ∃ x y, twoRuns false false x y = (false,true) ∧
      twoRuns false false y x = (true,false) := by
  exact ⟨([],[]),([],[sample ordinary (true,false)]), by decide, by decide⟩

/-- Append-only finite histories, including refused deliveries. -/
def apparatus : FutureExecution where
  State := History
  Action := Request
  Test := Unit
  Outcome := List Receipt
  step := List.cons
  observe h _ := receipt h

theorem profile_exact (s t : apparatus.State) :
    apparatus.profile s = apparatus.profile t ↔ s = t := by
  constructor
  · intro e
    exact receipt_injective (congrFun (congrFun e []) ())
  · rintro rfl
    rfl

def verifiedTheory : TheoryVerification apparatus.futureEmpiricalTheory where
  protocol := verifier
  contract := verified
  represents := Equiv.trans
    { toFun := fun s => Quotient.mk apparatus.futureSetoid s
      invFun := Quotient.lift id (fun s t e => (profile_exact s t).mp e)
      left_inv := fun _ => rfl
      right_inv := by
        intro q
        exact Quotient.inductionOn q (fun _ => rfl) }
    apparatus.futureClassEquivEmpirical

theorem kernel : FunctionalTuple verifiedTheory.protocol :=
  (verification_core verifiedTheory).1

theorem distinguish (x y : apparatus.State) :
    representedRecord verifiedTheory x = representedRecord verifiedTheory y ↔ x = y :=
  (representedRecord_eq_iff verifiedTheory x y).trans (profile_exact x y)

def newestTicks : History → ℕ
  | [] => 1
  | r :: _ => (observe r).length

theorem newest_pos (h : History) : 1 ≤ newestTicks h := by
  cases h with
  | nil => exact le_rfl
  | cons r _ => exact ticks_pos r.setup r.inputs r.channel r.polarity

/-- Only cons edges are native. The unit-floor contract also asks for a
price on arbitrary ordered pairs. Those other values are never used. -/
def meter : ActionProtocol verifier where
  action h k := if h = k then 0 else ((newestTicks k : ℕ) : ℝ)
  action_refl := by intro h; simp
  action_nontrivial := by
    intro h k e
    rw [if_neg e]
    exact_mod_cast newest_pos k

theorem meter_exact (h : History) (r : Request) :
    meter.action h (r :: h) = ((observe r).length : ℝ) := by
  change (if h = r :: h then (0 : ℝ) else (newestTicks (r :: h) : ℝ)) = _
  rw [if_neg (Ne.symm (List.cons_ne_self r h))]
  rfl

end D0.M1Test
