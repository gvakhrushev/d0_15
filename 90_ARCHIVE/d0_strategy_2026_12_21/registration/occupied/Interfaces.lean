import D0.Claims.Q8DedekindMinimality
import D0.Core.RoleAlternatingPairing
import D0.Foundation.FutureExecution
import D0.Foundation.ProspectiveExecution
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity

open D0.Foundation
open D0.Foundation.VerifiabilityNecessity
open D0.Foundation.M1ClassAdmissibility
open D0.Foundation.EndogenousActionQuantum

namespace RegisteredWork

/-- Full trajectories with the same initial state, time and specified task.
An archive may record which actual actions were taken as well. -/
def programs (D : ProspectiveDynamics) (s : D.State) (duration : ℕ)
    (goal : D.State → Prop) :=
  {l : List D.Action // D.executable s l ∧ l.length = duration ∧ goal (D.run s l)}

/-- One declared history of states, including all prefixes, unaltered
if the instructions act identically on the actual inputs. -/
def states (D : ProspectiveDynamics) (s : D.State) (l : List D.Action) :=
  fun n : ℕ => D.run s (l.take n)

variable {W B : Type}

/-- An internally specified program and a catalogue are different inputs. -/
def declared (P : VerificationProtocol) (price : W → B) : CatalogueSystem where
  Candidate := W × P.Line
  Catalogue := P.Catalogue
  Output := (P.State → P.State → Bool) × B
  eval pair c := (verificationLineOutcome P pair.2 c, price pair.1)

/-- If a price really needs an independently selected external program
for the same registered fact, the catalogue ranges over it. -/
def outsourced (P : VerificationProtocol) (price : W → B) : CatalogueSystem where
  Candidate := P.Line
  Catalogue := W × P.Catalogue
  Output := (P.State → P.State → Bool) × B
  eval l choice := (verificationLineOutcome P l choice.2, price choice.1)

theorem program_boundary (P : VerificationProtocol) (V : VerificationContract P)
    (D : ProspectiveDynamics) (s : D.State) (time : ℕ) (goal : D.State → Prop)
    (price : programs D s time goal → B)
    (x y : programs D s time goal)
    (matched : states D s x.val = states D s y.val)
    (gap : price x ≠ price y) :
    (∀ a, M1ClassAdmissible (declared P price) a) ∧
    (∀ l, ¬ M1ClassAdmissible (outsourced P price) l) ∧
    (¬ ∃ read : (ℕ → D.State) → B, ∀ a, price a = read (states D s a.val)) ∧
    (¬ ∃ b, M1Forced (fun c => ∃ a, states D s (Subtype.val a) = states D s x.val ∧
      price a = c) b) := by
  obtain ⟨c⟩ := V.catalogue_nonempty
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro a i j
    exact Prod.ext (m1_as_verifiability_necessity V a.2 i j) rfl
  · intro l h
    exact gap (congrArg Prod.snd (h (x,c) (y,c)))
  · rintro ⟨read, h⟩
    exact gap ((h x).trans ((congrArg read matched).trans (h y).symm))
  · exact non_singleton_class_not_M1Forced _ ⟨x, rfl, rfl⟩ ⟨y, matched.symm, rfl⟩ gap

/-- Equality on all tested states (including all prefixes) by itself does
not identify transition charges, even with a retained past. This equivalence
exhibits exactly the equality needed for factorization on observed histories. -/
theorem observable_price_iff {T : Type} (test : W → T) (price : W → B) :
    (∃ read : Set.range test → B,
      ∀ w, read ⟨test w, w, rfl⟩ = price w) ↔
    ∀ w v, test w = test v → price w = price v := by
  classical
  constructor
  · rintro ⟨read, h⟩ w v hv
    exact (h w).symm.trans ((congrArg read (Subtype.ext hv)).trans (h v))
  · intro h
    refine ⟨fun t => price (Classical.choose t.property), ?_⟩
    intro w
    apply h
    exact Classical.choose_spec (show test w ∈ Set.range test from ⟨w, rfl⟩)

end RegisteredWork
#print axioms RegisteredWork.program_boundary
#print axioms RegisteredWork.observable_price_iff

namespace RegisteredWork

/-- If prices only examine the visited states, looking at every
past state and paying for every transition still cannot distinguish
the two tilted responses. This does not restrict action-dependent price. -/
theorem matched_total (D : ProspectiveDynamics)
    (stepPrice : ∀ s a b, D.step s a = D.step s b → D.price s a = D.price s b)
    (s : D.State) (x y : List D.Action)
    (len : x.length = y.length) (same : states D s x = states D s y) :
    D.totalPrice s x = D.totalPrice s y := by
  induction x generalizing s y with
  | nil =>
    cases y <;> simp_all [ProspectiveDynamics.totalPrice]
  | cons a more ih =>
    cases y with
    | nil => simp at len
    | cons b rest =>
      have eq : D.step s a = D.step s b := by
        simpa [states, ProspectiveDynamics.run] using congrFun same 1
      have tail : states D (D.step s b) more = states D (D.step s b) rest := by
        funext j
        simpa [states, ProspectiveDynamics.run, eq] using congrFun same (j+1)
      rw [ProspectiveDynamics.totalPrice, ProspectiveDynamics.totalPrice, stepPrice s a b eq, eq]
      rw [ih (D.step s b) rest (by simpa using len) tail]

/-- Two available addresses can verify the same result even when
the end-to-end operation has a distinct action on the spare labels. -/
def lines : VerificationProtocol where
  State := Bool
  Record := Bool × Bool
  Line := Bool
  Catalogue := Bool
  record x := (x,x)
  compare l _ x y := if l then decide (x.1 ≠ y.1) else decide (x.2 ≠ y.2)

theorem lines_check : VerificationContract lines where
  state_nontrivial := inferInstanceAs (Nontrivial Bool)
  line_nontrivial := inferInstanceAs (Nontrivial Bool)
  catalogue_nonempty := inferInstanceAs (Nonempty Bool)
  correct := by intro l _ x y; cases l <;> rfl

/-- The two paid relay operations in birth coordinates (Вз4).
'out' may be any computed output of the **whole** apparatus, so this
statement is independent of the analytic method used to obtain it. -/
def transmission (plain z e r s : Bool) :=
  (z ^^ s, if plain then e else e ^^ s, if plain then r ^^ s else r, s)

def old (op : Bool) := fun z e r => transmission op z e r false

theorem nonunique_on_actual_record {A : Type} (out : Bool → A)
    (gap : out false ≠ out true) :
    VerificationContract lines ∧
    (∀ a, M1ClassAdmissible (declared lines out) a) ∧
    (∀ l, ¬ M1ClassAdmissible (outsourced lines out) l) ∧
    (∀ r e z, old true z e r = (z,e,r,false) ∧ old false z e r = (z,e,r,false)) ∧
    ¬ ∃ b, M1Forced (fun y => ∃ w, old w = old true ∧ out w = y) b := by
  have h : old false = old true := by
    funext z e r
    cases z <;> cases e <;> cases r <;> rfl
  refine ⟨lines_check, ?_, ?_, ?_, ?_⟩
  · intro a i j
    exact Prod.ext (m1_as_verifiability_necessity lines_check a.2 i j) rfl
  · intro l eq
    exact gap (congrArg Prod.snd (eq (false,false) (true,false)))
  · intro r e z
    cases z <;> cases e <;> cases r <;> exact ⟨rfl,rfl⟩
  · exact non_singleton_class_not_M1Forced _ ⟨false,h,rfl⟩ ⟨true,rfl,rfl⟩ gap

end RegisteredWork

#print axioms RegisteredWork.matched_total
#print axioms RegisteredWork.nonunique_on_actual_record


namespace RetainedAddress

open RegisteredWork

/-- Status, ordinal of the terminal column, and two decoded incoming bits.
The written tuple retains exactly these four bits after the return;
the ordinal is restored after the query. -/
abbrev Name := Bool × Bool × Bool × Bool

def write (x : Name) : Name :=
  let z := x.1
  let r := x.2.2.1
  let s := x.2.2.2
  (z ^^ (r ^^ s), x.2.1, r ^^ (!z), s ^^ (!z))

def read (u : Name) : Name :=
  let z := u.1 ^^ u.2.2.1 ^^ u.2.2.2
  (z,u.2.1,u.2.2.1 ^^ (!z),u.2.2.2 ^^ (!z))

theorem recovered (x : Name) : read (write x)=x := by
  rcases x with ⟨z,a,r,s⟩
  cases z <;> cases r <;> cases s <;> rfl

def device : VerificationProtocol where
  State := Name
  Record := Name
  Line := Bool
  Catalogue := Bool
  record := write
  compare l _ x y := if l then decide (read x ≠ read y) else decide (x ≠ y)

theorem verified : VerificationContract device where
  state_nontrivial := inferInstanceAs (Nontrivial Name)
  line_nontrivial := inferInstanceAs (Nontrivial Bool)
  catalogue_nonempty := inferInstanceAs (Nonempty Bool)
  correct := by
    intro l _ x y
    change Bool at l
    change Name at x y
    cases l
    · change decide (write x ≠ write y) = decide (x ≠ y)
      have inj : Function.Injective write := (show Function.LeftInverse read write from recovered).injective
      simp [inj.eq_iff]
    · change decide (read (write x) ≠ read (write y)) = decide (x ≠ y)
      rw [recovered,recovered]

/-- The two literal orders of the same comparison and receipt in (Св4). -/
def fetch (before : Bool) (x : Name) : Bool :=
  x.2.1 ^^ (if before then x.2.2.1 ^^ x.2.2.2 else x.2.2.2)

def fresh (before : Bool) (z a : Bool) := fetch before (z,a,false,false)

theorem fetch_reversible_and_equivariant (before z a r s : Bool) :
    fetch before (z,fetch before (z,a,r,s),r,s) = a ∧
    fetch before (z,!a,r,s) = !(fetch before (z,a,r,s)) ∧
    fresh before z a = a := by
  cases before <;> cases a <;> cases r <;> cases s <;> exact ⟨rfl,rfl,rfl⟩

/-- Old relative terminal test, in units of its own nonzero derivative on
one of the two equal-trace branches. Uses 00 and 11 with equal weight. -/
def contrast (before : Bool) : ℤ :=
  let response := fun a : Bool => if a then (-1 : ℤ) else 1
  response (fetch before (false,false,false,false)) +
    response (fetch before (false,false,true,true))

theorem contrast_cases : contrast false=0 ∧ contrast true=2 := by decide

/-- A concrete pair in the repository interfaces. No assumed price gap.
The identification of this contrast with the leading spectral source
is the analytical calculation (Св7–14), not an axiom about a matrix. -/
theorem address_not_forced :
    VerificationContract device ∧
    (∀ a, M1ClassAdmissible (declared device contrast) a) ∧
    (∀ l, ¬ M1ClassAdmissible (outsourced device contrast) l) ∧
    (¬ ∃ b, M1Forced (fun k => ∃ order, fresh order=fresh true ∧ contrast order=k) b) := by
  have h : fresh false=fresh true := by
    funext z a
    cases a <;> rfl
  have diff : contrast false ≠ contrast true := by decide
  refine ⟨verified, ?_, ?_, ?_⟩
  · intro a i j
    exact Prod.ext (m1_as_verifiability_necessity verified a.2 i j) rfl
  · intro l eq
    exact diff (congrArg Prod.snd (eq (false,false) (true,false)))
  · exact non_singleton_class_not_M1Forced _ ⟨false,h,rfl⟩ ⟨true,rfl,rfl⟩ diff

end RetainedAddress

#print axioms RetainedAddress.verified
#print axioms RetainedAddress.fetch_reversible_and_equivariant
#print axioms RetainedAddress.contrast_cases
#print axioms RetainedAddress.address_not_forced


namespace RetainedSlot

open RegisteredWork

abbrev Name := Bool × Bool × Bool × Bool

def write (x : Name) : Name :=
  let z := x.1
  (z,x.2.1,x.2.2.1 ^^ (!z),x.2.2.2 ^^ (!z))

theorem retained (x : Name) : write (write x) = x := by
  rcases x with ⟨z,a,r,s⟩
  cases z <;> cases r <;> cases s <;> rfl

def device : VerificationProtocol where
  State := Name
  Record := Name
  Line := Bool
  Catalogue := Bool
  record := write
  compare l _ x y := if l then decide (write x ≠ write y) else decide (x ≠ y)

theorem verified : VerificationContract device where
  state_nontrivial := inferInstanceAs (Nontrivial Name)
  line_nontrivial := inferInstanceAs (Nontrivial Bool)
  catalogue_nonempty := inferInstanceAs (Nonempty Bool)
  correct := by
    intro l _ x y
    change Bool at l
    change Name at x y
    cases l
    · change decide (write x ≠ write y) = decide (x ≠ y)
      have inj : Function.Injective write := (show Function.LeftInverse write write from retained).injective
      simp [inj.eq_iff]
    · change decide (write (write x) ≠ write (write y)) = decide (x ≠ y)
      rw [retained,retained]

/-- The second decoded name s is inverted on the old status wire.
On a fresh input both programs execute exactly the same required X. -/
def flip (control s : Bool) : Bool := if control then !s else true
def test (control : Bool) (x : Bool × Bool) : Bool × Bool :=
  (x.1,x.2 ^^ flip control false)

/-- First trace on all four paid names, without the common 4 p d.
No gap between programs is a hypothesis. See (Ш4). -/
noncomputable def first (p : ℝ) (control : Bool) (x y : ℝ) : ℝ :=
  let contribution (r s : Bool) :=
    let g := if r = s then p^2+p^4 else p^2-p^4
    let q := y + (if flip control s then x else -x)
    (-4)*g*(1-(p^6+2*q)^2)
  contribution false false + contribution true false +
    contribution false true + contribution true true

noncomputable def paired (p u : ℝ) (control : Bool) : ℝ × ℝ :=
  (first p control u 0 - first p control (-u) 0,
   first p control 0 u - first p control 0 (-u))

theorem all_four_names (p u : ℝ) :
    paired p u false = (128*p^8*u,128*p^8*u) ∧
    paired p u true = (0,128*p^8*u) := by
  constructor <;> apply Prod.ext <;> simp [paired, first, flip] <;> ring

theorem strict_preference (p x y : ℝ) :
    first p true x y - first p false x y = -64*p^2*x*(p^6+2*y) := by
  simp [first, flip]
  ring

/-- Consequence on the actual M1 definitions for the two signed
responses of one whole first trace in the same register. -/
theorem response_not_forced (p u : ℝ) (positive : 0 < p) (live : 0 < u) :
    VerificationContract device ∧
    (∀ a, M1ClassAdmissible (declared device (paired p u)) a) ∧
    (∀ l, ¬ M1ClassAdmissible (outsourced device (paired p u)) l) ∧
    (¬ ∃ b, M1Forced (fun k => ∃ control, test control = test false ∧
           paired p u control = k) b) := by
  have same : test true = test false := by rfl
  have diff : paired p u false ≠ paired p u true := by
    rw [(all_four_names p u).1, (all_four_names p u).2]
    exact fun e => (show 128*p^8*u ≠ 0 by positivity) (congrArg Prod.fst e)
  refine ⟨verified, ?_, ?_, ?_⟩
  · intro a i j
    exact Prod.ext (m1_as_verifiability_necessity verified a.2 i j) rfl
  · intro l eq
    exact diff (congrArg Prod.snd (eq (false,false) (true,false)))
  · exact non_singleton_class_not_M1Forced _ ⟨false,rfl,rfl⟩ ⟨true,same,rfl⟩ diff

end RetainedSlot

#print axioms RetainedSlot.verified
#print axioms RetainedSlot.all_four_names
#print axioms RetainedSlot.strict_preference
#print axioms RetainedSlot.response_not_forced

namespace ThreeRecords

open RegisteredWork

/-- Both wires can be read separately after the check for occupancy.
Coordinates are expressed in the two physical decoding frames. -/
def code : Option Bool → Bool × Bool
  | none => (false,true)
  | some b => (b,b)

def read (l : Bool) (p : Bool × Bool) : Option Bool :=
  if p.1 ^^ p.2 then none else some (if l then p.2 else p.1)

theorem correct_reading (l : Bool) (x : Option Bool) : read l (code x) = x := by
  cases x with
  | none => rfl
  | some b => cases l <;> cases b <;> rfl

def protocol : VerificationProtocol where
  State := Option Bool
  Record := Bool × Bool
  Line := Bool
  Catalogue := Bool
  record := code
  compare l _ x y := decide (read l x ≠ read l y)

theorem contract : VerificationContract protocol where
  state_nontrivial := ⟨none,some true, by intro h; cases h⟩
  line_nontrivial := inferInstanceAs (Nontrivial Bool)
  catalogue_nonempty := inferInstanceAs (Nonempty Bool)
  correct := by
    intro l c x y
    change decide (read l (code x) ≠ read l (code y)) = decide (x ≠ y)
    apply Bool.eq_iff_iff.mpr
    simp only [decide_eq_true_eq,correct_reading]
    exact Iff.rfl

/-- The two complementary possibilities if both readouts are sharp,
each has only two coordinates and the unrecorded pair is separate.
r and s are squared overlaps of local output zero with the blank. -/
theorem only_two_blank_codes (r s : ℝ) (empty0 : r*s=0)
    (empty1 : (1-r)*(1-s)=0) :
    (r=0 ∧ s=1) ∨ (r=1 ∧ s=0) := by
  rcases mul_eq_zero.mp empty0 with e|e
  · left
    rw [e,sub_zero,one_mul] at empty1
    exact ⟨e,(sub_eq_zero.mp empty1).symm⟩
  · right
    rw [e,sub_zero,mul_one] at empty1
    exact ⟨(sub_eq_zero.mp empty1).symm,e⟩

/-- At the second working comparison, the selector has access to both
stored wires and the old status. A zero selector chooses the common block. -/
def chooseSecond (branch z r s : Bool) := (r ^^ s) && (z ^^ branch)

def common (branch : Bool) (z b : Bool) :=
  (code (some b), chooseSecond branch z b b)

/-- Unscaled second trace. The constant 8d is retained on both branches. -/
noncomputable def moment (d k : ℝ) (branch : Bool) (x y : ℝ) :=
  let c := (k+2*x+2*y)^2
  if branch then 8*(d-4*(1-c)) else 8*d

noncomputable def response (d k u : ℝ) (branch : Bool) :=
  (moment d k branch u 0 - moment d k branch (-u) 0,
   moment d k branch 0 u - moment d k branch 0 (-u))

theorem contrast (d k u : ℝ) :
    response d k u false = (0,0) ∧
    response d k u true = (256*k*u,256*k*u) := by
  constructor <;> apply Prod.ext <;> simp [response,moment] <;> ring

theorem three_record_result (d k u : ℝ) (hk : 0 < k) (hu : 0 < u) :
    VerificationContract protocol ∧
    (∀ a, M1ClassAdmissible (declared protocol (response d k u)) a) ∧
    (∀ l, ¬ M1ClassAdmissible (outsourced protocol (response d k u)) l) ∧
    (¬ ∃ b, M1Forced (fun w => ∃ branch, common branch = common false ∧
          response d k u branch = w) b) := by
  have diff : response d k u false ≠ response d k u true := by
    rw [(contrast d k u).1, (contrast d k u).2]
    exact fun e => (show 0 < 256*k*u by positivity).ne (congrArg Prod.fst e)
  have h : common true = common false := by
    funext z b
    cases b <;> rfl
  refine ⟨contract, ?_, ?_, ?_⟩
  · intro a i j
    exact Prod.ext (m1_as_verifiability_necessity contract a.2 i j) rfl
  · intro l eq
    exact diff (congrArg Prod.snd (eq (false,false) (true,false)))
  · exact non_singleton_class_not_M1Forced _ ⟨false,rfl,rfl⟩ ⟨true,h,rfl⟩ diff

end ThreeRecords

#print axioms ThreeRecords.contract
#print axioms ThreeRecords.only_two_blank_codes
#print axioms ThreeRecords.contrast
#print axioms ThreeRecords.three_record_result

namespace SameReceipt

open RegisteredWork

/-- The two logical arguments may disagree. They are old records.
Every reader can read either argument on their own copy. -/
abbrev Pair := Bool × Bool

def encode (a : Pair) : Pair × Pair := ((a.1,a.1),(a.2,a.2))

def readBoth (l : Bool) (t : Pair × Pair) : Pair :=
  if l then (t.1.1,t.2.1) else (t.1.2,t.2.2)

def test : VerificationProtocol where
  State := Pair
  Record := Pair × Pair
  Line := Bool
  Catalogue := Bool
  record := encode
  compare l _ x y := decide (readBoth l x ≠ readBoth l y)

theorem contract : VerificationContract test where
  state_nontrivial := inferInstanceAs (Nontrivial Pair)
  line_nontrivial := inferInstanceAs (Nontrivial Bool)
  catalogue_nonempty := inferInstanceAs (Nonempty Bool)
  correct := by
    intro l c x y
    change decide (readBoth l (encode x) ≠ readBoth l (encode y)) = decide (x ≠ y)
    change Bool at l
    cases l <;> rfl

def slot (free : Bool) (p : Pair) : Pair :=
  let agree := (!p.1) ^^ p.2
  (p.2 ^^ (if free then true else agree),!agree)

def saved (free : Bool) (x : Pair) :=
  (slot free (encode x).1,slot free (encode x).2)

noncomputable def normalizedTilt (p : ℝ) (free : Bool) :=
  if free then (1-3*p)/5 else (10-8*p)/29

theorem same_receipt_not_enough (p : ℝ) (lo : 1/2 < p) (hi : p < 1) :
    VerificationContract test ∧ saved true = saved false ∧
    (∀ a, M1ClassAdmissible (declared test (normalizedTilt p)) a) ∧
    (∀ l, ¬ M1ClassAdmissible (outsourced test (normalizedTilt p)) l) ∧
    (¬ ∃ v, M1Forced (fun w => ∃ driver, saved driver = saved false ∧
                normalizedTilt p driver = w) v) := by
  have h : saved true = saved false := by
    funext x
    rcases x with ⟨a,b⟩
    cases a <;> cases b <;> rfl
  have e : normalizedTilt p false ≠ normalizedTilt p true := by
    simp [normalizedTilt]
    linarith
  refine ⟨contract,h,?_,?_,?_⟩
  · intro a b c
    exact Prod.ext (m1_as_verifiability_necessity contract a.2 b c) rfl
  · intro l x
    exact e (congrArg Prod.snd (x (false,false) (true,false)))
  · exact non_singleton_class_not_M1Forced _ ⟨false,rfl,rfl⟩ ⟨true,h,rfl⟩ e

end SameReceipt

#print axioms SameReceipt.contract
#print axioms SameReceipt.same_receipt_not_enough


namespace OccupiedOutcomes
open D0.Foundation.EmpiricalTheoryFactorization RegisteredWork

/-- A retained letter is already distinguishable by a single later
joint confirmation. This statement allows any outcome space, any
controller and any memory sufficient for *all* future profiles. -/
theorem separate_occupied (F : FutureExecution) {C : Type}
    (encode : F.State → C) (decode : C → List F.Action → F.Test → F.Outcome)
    (correct : ∀ s, decode (encode s) = F.profile s)
    (s t : F.State) (u : List F.Action) (e : F.Test) (score : F.Outcome → ℝ)
    (p : ℝ) (r : ℕ) (pos : 0 < p) (lt : p < 1)
    (zero : score (F.profile s u e) = p^(2+r))
    (one : score (F.profile t u e) = p^(2+r+1)) :
    encode s ≠ encode t := by
  intro equ
  have same := F.sufficient_memory_reflects_future encode decode correct equ
  have h : F.profile s = F.profile t := congrArg F.quotientProfile same
  rw [h, one, pow_succ] at zero
  have h' := mul_lt_mul_of_pos_left lt (show 0 < p^(2+r) by positivity)
  exact (ne_of_lt (show p^(2+r)*p < p^(2+r) by simpa using h')) zero

/-- Both readers can recover the old status up to every comparison.
The good pair is precisely the one issued on a confirmed call. -/
def retained : VerificationProtocol where
  State := Bool
  Record := Bool × Bool
  Line := Bool
  Catalogue := Bool
  record b := (!b,!b)
  compare l _ x y := decide ((if l then x.1 else x.2) ≠ (if l then y.1 else y.2))

theorem checked : VerificationContract retained where
  state_nontrivial := inferInstanceAs (Nontrivial Bool)
  line_nontrivial := inferInstanceAs (Nontrivial Bool)
  catalogue_nonempty := inferInstanceAs (Nonempty Bool)
  correct := by
    intro l c x y
    change Bool at x y l
    cases l <;> cases x <;> cases y <;> rfl

/-- The arguments below are two fixed contact words, not two
outcomes of a random scheduler. Indices count occupied copies. -/
noncomputable def good (p : ℝ) (_ : Bool) (k : ℕ) (j : Bool) :=
  (retained.record j, p^(2+k))

noncomputable def contrast (p : ℝ) (word : Bool) :=
  if word then 38941184*p-24066976 else 2881440-4662272*p

noncomputable def powers (p : ℝ) (word : Bool) :=
  let δ := if word then -contrast p word else contrast p word
  (64*p^8+8*p^5*δ,64*p^8+8*p^6*δ)

def signature (p : ℝ) (word : Bool) : Prop :=
  0 < (powers p word).1*(powers p word).2

theorem signed_limits (p : ℝ) (pos : 0 < p) (gold : p^2+p=1) :
    ¬signature p false ∧ signature p true := by
  have lo : 61803398874989/100000000000000 < p := by
    by_contra! v
    nlinarith [mul_nonneg (sub_nonneg.mpr v) (show 0 ≤ p+1+61803398874989/100000000000000 by positivity)]
  have hi : p < 61803398874990/100000000000000 := by
    by_contra! v
    nlinarith [mul_nonneg (sub_nonneg.mpr v) (show 0 ≤ p+1+61803398874990/100000000000000 by positivity)]
  have h : p^2 = 1-p := by linarith
  have pr (n : ℕ) : p^(n+2) = p^n - p^(n+1) := by
    rw [pow_add, h, pow_succ]; ring
  have h3 := pr 1
  have h4 := pr 2
  have h5 := pr 3
  have h6 := pr 4
  have h7 := pr 5
  have h8 := pr 6
  norm_num at h3 h4 h5 h6 h7 h8
  have x : (powers p false).1 < 0 := by
    simp only [powers, contrast, Bool.false_eq_true, if_false]
    ring_nf
    linarith
  have y : 0 < (powers p false).2 := by
    simp only [powers, contrast, Bool.false_eq_true, if_false]
    ring_nf
    linarith
  have t : 0 < (powers p true).1 := by
    simp only [powers, contrast, if_true]
    ring_nf
    linarith
  have v : 0 < (powers p true).2 := by
    simp only [powers, contrast, if_true]
    ring_nf
    linarith
  exact ⟨not_lt.mpr (mul_nonpos_of_nonpos_of_nonneg x.le y.le), mul_pos t v⟩

/-- Non-uniqueness *relative to* the two old-name checks and all
joint confirmation masses. If ordered failure probabilities are
also part of a class, it is a different observable quotient. -/
theorem price_sign_not_forced (p : ℝ) (pos : 0 < p) (gold : p^2+p=1) :
    VerificationContract retained ∧ good p false = good p true ∧
    (∀ a, M1ClassAdmissible (declared retained (signature p)) a) ∧
    (∀ l, ¬M1ClassAdmissible (outsourced retained (signature p)) l) ∧
    (¬ ∃ y, M1Forced (fun v => ∃ w, good p w = good p false ∧ signature p w = v) y) := by
  obtain ⟨hx,hy⟩ := signed_limits p pos gold
  have neq : signature p false ≠ signature p true := fun h => hx (h.symm ▸ hy)
  refine ⟨checked,rfl,?_,?_,?_⟩
  · intro a c d
    exact Prod.ext (m1_as_verifiability_necessity checked a.2 c d) rfl
  · intro l h
    exact neq (congrArg Prod.snd (h (false,false) (true,false)))
  · exact non_singleton_class_not_M1Forced _ ⟨false,rfl,rfl⟩ ⟨true,rfl,rfl⟩ neq

end OccupiedOutcomes
#print axioms OccupiedOutcomes.separate_occupied
#print axioms OccupiedOutcomes.checked
#print axioms OccupiedOutcomes.signed_limits
#print axioms OccupiedOutcomes.price_sign_not_forced


namespace OccupiedOrder
open RegisteredWork D0.Foundation.EmpiricalTheoryFactorization

/-- An actual discrepancy, with old orientation available. The two
readings of an internal result (status, head) each have four names.
No decoding convention is needed for equality of these pairs. -/
def mark (early bit j t : Bool) : Bool := (j ^^ (early && t)) ^^ bit

def recode (early bit : Bool) (x : Bool × Bool) : Bool × Bool :=
  (x.2,mark early bit x.1 x.2)

theorem essential (early bit : Bool) : Function.Bijective (recode early bit) := by
  have h : Function.LeftInverse
      (fun x : Bool × Bool => (mark early bit x.2 x.1,x.1)) (recode early bit) := by
    rintro ⟨j,t⟩
    cases early <;> cases bit <;> cases j <;> cases t <;> rfl
  have k : Function.RightInverse
      (fun x : Bool × Bool => (mark early bit x.2 x.1,x.1)) (recode early bit) := by
    rintro ⟨t,v⟩
    cases early <;> cases bit <;> cases t <;> cases v <;> rfl
  exact ⟨h.injective,k.surjective⟩

def answers (early bit : Bool) : VerificationProtocol where
  State := Bool × Bool
  Record := Bool × Bool × Bool
  Line := Bool
  Catalogue := Bool
  record x := (x.1,recode early bit x)
  compare line _ x y :=
    if line then decide (x.2 ≠ y.2) else decide ((x.1,x.2.1) ≠ (y.1,y.2.1))

theorem checked (early bit : Bool) : VerificationContract (answers early bit) where
  state_nontrivial := inferInstanceAs (Nontrivial (Bool × Bool))
  line_nontrivial := inferInstanceAs (Nontrivial Bool)
  catalogue_nonempty := inferInstanceAs (Nonempty Bool)
  correct := by
    intro l c x y
    change Bool at l
    change Bool × Bool at x y
    cases l
    · rfl
    · change decide (recode early bit x ≠ recode early bit y) = decide (x ≠ y)
      simp only [ne_eq, (essential early bit).1.eq_iff]

/-- Even equality of the two statuses alone can be recovered at
different old heads. The order calibration cancels in this test. -/
theorem status (early bit j t k v : Bool) :
    (mark early bit j t ^^ (early && t) = mark early bit k v ^^ (early && v)) ↔ j = k := by
  cases early <;> cases bit <;> cases j <;> cases t <;> cases k <;> cases v <;> decide

/-- A single absolute decoder ignoring the retained head is possible
for the late words only. -/
theorem decode_alone (early bit : Bool) :
    (∃ f : Bool → Bool, ∀ j t : Bool, f (mark early bit j t) = j) ↔ early = false := by
  constructor
  · rintro ⟨f,h⟩
    cases early with
    | false => rfl
    | true =>
      have a := h true true
      have b := h false false
      have e : mark true bit true true = mark true bit false false := rfl
      rw [e,b] at a
      contradiction
  · intro h
    subst early
    exact ⟨fun j => j ^^ bit, fun j t => by cases bit <;> cases j <;> rfl⟩

/-- Distinct predictions of the very next status require distinct
records for all representations sufficient for this future. -/
theorem predictive_bit (F : FutureExecution) {C : Type}
    (encode : F.State → C) (decode : C → List F.Action → F.Test → F.Outcome)
    (correct : ∀ s, decode (encode s) = F.profile s)
    (s t : F.State) (u : List F.Action) (e : F.Test) (score : F.Outcome → ℝ)
    (r c η : ℝ) (pos : 0 < η) (lt : r < 1) (bound : 2*c*r < 1)
    (difference : (1-c*r)*(score (F.profile s u e)-score (F.profile t u e)) =
      η*(1-r)*(1-2*c*r)) : encode s ≠ encode t := by
  intro equ
  have same := F.sufficient_memory_reflects_future encode decode correct equ
  have h : F.profile s = F.profile t := congrArg F.quotientProfile same
  rw [h,sub_self,mul_zero] at difference
  exact (ne_of_gt (mul_pos (mul_pos pos (sub_pos.mpr lt))
    (sub_pos.mpr bound))) difference.symm

noncomputable def weights (p : ℝ) (early bit : Bool) : ℝ × ℝ :=
  if early then
    if bit then (-(p^5),p^4) else (p^2+p^4+p,p^2+p^4+p^2)
  else
    let k := p^2+p^4+(if bit then -(p^3) else p^3)
    (k,k)

def same (p : ℝ) (early bit : Bool) : Prop :=
  (weights p early bit).1 = (weights p early bit).2

def positive (p : ℝ) (bit : Bool) : Prop :=
  0 < (weights p true bit).1 * (weights p true bit).2

/-- Class-level M1 and forced equality on the same minimal pair
of four-name verification records have different quantifiers.
Actual pricing of those words is the computation in the text. -/
theorem boundary (p : ℝ) (pos : 0 < p) (gold : p^2+p=1) :
    (∀ e b : Bool, VerificationContract (answers e b)) ∧
    (∀ e b : Bool, same p e b ↔ ¬ e = true) ∧
    (∀ b : Bool, ¬ ∃ v, M1Forced
      (fun q => ∃ e, VerificationContract (answers e b) ∧ same p e b = q) v) ∧
    (∀ a, M1ClassAdmissible (declared (answers true false) (positive p)) a) ∧
    (∀ l, ¬M1ClassAdmissible (outsourced (answers true false) (positive p)) l) ∧
    (¬ ∃ v, M1Forced
      (fun q => ∃ b, VerificationContract (answers true b) ∧ positive p b = q) v) := by
  have yes : positive p false := by
    simp only [positive, weights,if_true,Bool.false_eq_true,if_false]
    positivity
  have no : ¬positive p true := by
    simp only [positive, weights,if_true]
    exact not_lt.mpr (mul_nonpos_of_nonpos_of_nonneg (by exact neg_nonpos.mpr (by positivity))
      (by positivity))
  have neq : positive p false ≠ positive p true := fun h => no (h ▸ yes)
  have s : ∀ e b : Bool, same p e b ↔ ¬e = true := by
    intro e b
    cases e
    · exact iff_of_true rfl (by decide)
    · have ne : ¬same p true b := by
        cases b
        · simp only [same,weights,if_true,Bool.false_eq_true,if_false]
          intro h
          have a : p = 1/2 := by linarith
          rw [a] at gold
          norm_num at gold
        · simp only [same,weights,if_true]
          exact ne_of_lt (lt_trans (neg_neg_of_pos (by positivity)) (by positivity))
      exact iff_of_false ne (by decide)
  refine ⟨checked,s,?_,?_,?_,?_⟩
  · intro b
    have f : same p false b := rfl
    have distinct : same p false b ≠ same p true b :=
      fun h => (s true b).mp (h ▸ f) rfl
    exact non_singleton_class_not_M1Forced _
      ⟨false,checked false b,rfl⟩ ⟨true,checked true b,rfl⟩ distinct
  · intro a c d
    exact Prod.ext (m1_as_verifiability_necessity (checked true false) a.2 c d) rfl
  · intro l h
    exact neq (congrArg Prod.snd (h (false,false) (true,false)))
  · exact non_singleton_class_not_M1Forced _
      ⟨false,checked true false,rfl⟩ ⟨true,checked true true,rfl⟩ neq

end OccupiedOrder

#print axioms OccupiedOrder.essential
#print axioms OccupiedOrder.checked
#print axioms OccupiedOrder.status
#print axioms OccupiedOrder.decode_alone
#print axioms OccupiedOrder.predictive_bit
#print axioms OccupiedOrder.boundary

namespace NativeEight
open D0 D0.Claims D0.Core.RoleAlternatingPairing

def omega (r s o : Bool) : Omega8 :=
  ((if r then 1 else 0, if s then 1 else 0),o)

def packed (a : Omega8) : Fin 8 :=
  if a.1 = A then (if a.2 then 1 else 0)
  else if a.1 = B then (if a.2 then 3 else 2)
  else if a.1 = C then (if a.2 then 5 else 4)
  else if a.2 then 7 else 6

/-- The two bits and their orientation are all eight actual names.
The lift of a simultaneous flip is the B row of the D0 table. -/
theorem left_b : ∀ r s o : Bool,
    Q8.mul 2 (packed (omega r s o)) = packed (omega (!r) (!s) (o ^^ r)) ∧
    roleOmega B (omega r s o).1 = (r ^^ s) := by decide

def bits (x : Bool × Bool × Bool × Bool × Bool) :=
  (x.1, x.2.1, packed (omega x.2.2.1 x.2.2.2.1 x.2.2.2.2))

abbrev WordState := Bool × Bool × Bool × Bool × Bool

/-- Only the old order name is affected by this command. -/
def turn (b : Bool) (x : WordState) : WordState :=
  let (z,t,r,s,o) := x
  (z,t,r ^^ b,s ^^ b,o ^^ (b && r))

theorem actual : ∀ (z t r s o b : Bool),
    bits (turn b (z,t,r,s,o)) =
      (z,t,if b then Q8.mul 2 (packed (omega r s o)) else packed (omega r s o)) := by decide

/-- Compact implementation. The three middle actions have the
same unsigned product, including the B-turn. -/
def short (early bit j t r s o : Bool) : WordState :=
  let t := t ^^ s
  let z := j ^^ t
  let r := r ^^ z
  let t := t ^^ s
  let z := z ^^ s
  let z := z ^^ r
  let r := r ^^ ((!early) && t) ^^ ((!bit) && z)
  let (_,_,r,s,o) := turn z (z,t,r,s,o)
  let r := r ^^ (early && t) ^^ (bit && z)
  let z := z ^^ r
  let r := r ^^ s
  let s := s ^^ z
  (z,t,r,s,o)

/-- The first thirteen commands of the version with all changes
of the occupied role executed by the B row of Q8. -/
def before (early bit j t r s o : Bool) : WordState :=
  let a := (!early) ^^ bit
  let b := !early
  let t := t ^^ j
  let z := j ^^ (if a then s else r)
  let t := t ^^ r
  let z := z ^^ t
  let u := turn z (turn z (z,t,r,s,o))
  let (_,_,r,s,o) := u
  let z := z ^^ (if a then r else s)
  let (_,_,r,s,o) := turn z (z,t,r,s,o)
  let t := t ^^ s
  let z := z ^^ (if b then s else r)
  let (_,_,r,s,o) := turn z (turn t (z,t,r,s,o))
  let t := t ^^ s
  (z,t,r,s,o)

def complete (early bit j t r s o : Bool) : WordState :=
  let (z,t,r,s,o) := before early bit j t r s o
  let (_,_,r,s,o) := turn t (z,t,r,s,o)
  let t := t ^^ z
  let z := z ^^ (if early then s else r)
  (z,t,r,s,o)

def issue (early bit j t r s o : Bool) : WordState :=
  (j,t,s ^^ j,r ^^ j,o ^^ ((r ^^ s) && OccupiedOrder.mark early bit j t))

set_option maxRecDepth 8192 in
set_option maxHeartbeats 1500000 in
theorem joint : ∀ (early bit j t r s o : Bool),
    complete early bit j t r s o = issue early bit j t r s o ∧
    short early bit j t r s o = issue early bit j t r s o := by decide

def outside (x : WordState) := (x.1,x.2.1)

set_option maxRecDepth 8192 in
set_option maxHeartbeats 1500000 in
theorem no_bypass : ∀ (a b t r s o : Bool),
    outside (before a b true t r s o) = outside (before a b false t r s o) ∧
    before a b true t r s o ≠ before a b false t r s o := by decide

end NativeEight

#print axioms NativeEight.left_b
#print axioms NativeEight.actual
#print axioms NativeEight.joint
#print axioms NativeEight.no_bypass

namespace PaidComparator
open D0.Foundation.PopperianBootstrap
open RegisteredWork

abbrev Memory := Bool × Bool × Bool × Bool × Bool × Bool × Bool × Bool

/-- Flash the native verification bits on both independent lines.
The initial b is the expected name. The old verdict registers u,v
need not be fresh. -/
def act (f : Bool) (x : Memory) : Memory :=
  let (d,b,l,e,r,s,u,v) := x
  let d := d ^^ b
  let u := u ^^ r
  let v := v ^^ s
  let r := r ^^ l
  let l := l ^^ d
  let r := r ^^ l
  let s := s ^^ e
  let e := e ^^ d
  let s := s ^^ e
  let l := l ^^ (if f then r else d)
  let e := e ^^ (if f then r else d)
  let u := u ^^ b
  let u := u ^^ r
  let v := v ^^ b
  let v := v ^^ s
  let d := d ^^ b
  (d,b,l,e,r,s,u,v)

def formula (f : Bool) (x : Memory) : Memory :=
  let (d,b,l,e,r,s,u,v) := x
  (d,b,l ^^ (f && r),e ^^ (f && r),r ^^ b ^^ d,s ^^ b ^^ d,
   u ^^ d,v ^^ d)

set_option maxHeartbeats 3000000 in
theorem all_columns : ∀ f d b l e r s u v : Bool,
    act f (d,b,l,e,r,s,u,v) = formula f (d,b,l,e,r,s,u,v) := by
  intro f d b l e r s u v
  simp only [act,formula]
  cases f <;> cases d <;> cases b <;> cases l <;> cases e <;> cases r <;> cases s <;> cases u <;> cases v <;> rfl

def takeLine (i : Bool) (x : Bool × Bool) := if i then x.1 else x.2

def verifier : VerificationProtocol where
  State := Bool
  Record := Bool × Bool
  Line := Bool
  Catalogue := Bool
  record x := (x,x)
  compare i _ x y := takeLine i x ^^ takeLine i y

theorem honest : VerificationContract verifier where
  state_nontrivial := inferInstanceAs (Nontrivial Bool)
  line_nontrivial := inferInstanceAs (Nontrivial Bool)
  catalogue_nonempty := inferInstanceAs (Nonempty Bool)
  correct := by
    intro i c x y
    change Bool at i x y
    cases i <;> cases x <;> cases y <;> rfl

def observations (f : Bool) (x : Memory) :=
  let (d,b,_,_,r,s,u,v) := act f x
  (d,b,r,s,u,v)

theorem same_occupied : observations false = observations true := by
  funext x
  rcases x with ⟨d,b,l,e,r,s,u,v⟩
  simp only [observations,all_columns,formula]

/- The answer *is* the executed update, even when r and s disagree.
No equality of two labels is being postulated on dirty inputs. -/
set_option maxHeartbeats 3000000 in
theorem physical_verdict : ∀ f d b l e r s u v i c : Bool,
    let (_,_,r',s',u',v') := observations f (d,b,l,e,r,s,u,v)
    takeLine i (u',v') ^^ takeLine i (u,v) =
      verifier.compare i c (b,b) (r ^^ r',s ^^ s') := by decide

noncomputable def coefficient (p : ℝ) (f : Bool) :=
  if f then -((44+68*p)/71) else 1

theorem forced_status_does_not_force_weight (p : ℝ) (hp : 0 < p) :
    KillingTest verifier ∧
    (∀ a, M1ClassAdmissible (declared verifier (coefficient p)) a) ∧
    (∀ l, ¬ M1ClassAdmissible (outsourced verifier (coefficient p)) l) ∧
    (¬ ∃ g, M1Forced (fun y => ∃ f, observations f = observations false ∧
                  coefficient p f = y) g) := by
  have gap : coefficient p false ≠ coefficient p true := by
    change (1:ℝ) ≠ -((44+68*p)/71)
    have h : 0 < (44+68*p)/71 := by positivity
    exact ne_of_gt (lt_trans (neg_neg_of_pos h) zero_lt_one)
  obtain ⟨c⟩ := honest.catalogue_nonempty
  refine ⟨contract_toKillingTest honest, ?_, ?_, ?_⟩
  · intro a i j
    exact Prod.ext (m1_as_verifiability_necessity honest a.2 i j) rfl
  · intro l h
    exact gap (congrArg Prod.snd (h (false,c) (true,c)))
  · exact non_singleton_class_not_M1Forced _ ⟨false,rfl,rfl⟩
      ⟨true,same_occupied.symm,rfl⟩ gap

end PaidComparator

#print axioms PaidComparator.all_columns
#print axioms PaidComparator.physical_verdict
#print axioms PaidComparator.forced_status_does_not_force_weight
