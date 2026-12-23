import D0Application
import D0.Foundation.VerifiabilityNecessity

/-!
At fixed input, read one of two separately prepared copies of the same turn.
Even the two actual answers and the absence of a command are distinguished.
A signed count is determined by either line without choosing a pairing.
-/
namespace D0.Response
open D0GRExecution D0.GRFinish
open D0.Foundation.VerifiabilityNecessity D0.Foundation.M1ClassAdmissibility

/-- The comparison control is the *mandatory* answer of any valid D0
protocol given two distinct encodings of a digit. Neither the representation
of the record nor an externally privileged comparison is being selected. -/
def usesComparison (P : VerificationProtocol) (code : Bool → P.State)
    (l : P.Line) (c : P.Catalogue) (m : Bool) (h : Names) : Bool :=
  P.compare l c (P.record (code (slot h.1 m))) (P.record (code (slot h.2 m)))

theorem comparison_forced {P : VerificationProtocol} (v : VerificationContract P)
    {code : Bool → P.State} (different : Function.Injective code)
    (l : P.Line) (c : P.Catalogue) :
    usesComparison P code l c = comparison := by
  funext m h
  rw [usesComparison, v.correct]
  simp only [ne_eq,different.eq_iff,comparison]
  cases slot h.1 m <;> cases slot h.2 m <;> decide

theorem comparison_invariant {P : VerificationProtocol} (v : VerificationContract P)
    {code : Bool → P.State} (different : Function.Injective code)
    (l : P.Line) (c : P.Catalogue) :
    Blind both (usesComparison P code l c) ∧
    (∀ m b, Preserved separate (usesComparison P code l c m) b ↔ b = m) := by
  rw [comparison_forced v different]
  exact ⟨common,one_copy⟩

/-- The two inputs can be set independently. In the first exchange they
can be chosen *also* at fixed working address. This is separate from a
right to suppress half of a later joint operation. -/
theorem joint_preparation (m a c : Bool) (u v : Bits) :
    ∃ (h : Names) (w : Bool × Bool), h.1 = u ∧ h.2 = v ∧ pass_pair (comparison m h) w = (a,c) := by
  refine ⟨(u,v),pass_pair (comparison m (u,v)) (a,c),rfl,rfl,?_⟩
  cases comparison m (u,v) <;> simp [pass_pair]


def evidence (x : Names) : Option Bool → Names
  | Option.none => x
  | some b => both.act b x

def side (line : Bool) (x : Names) := if line then x.2 else x.1

def experiment (x : Names) : VerificationProtocol where
  State := Option Bool
  Record := Names
  Line := Bool
  Catalogue := ℕ
  record := evidence x
  compare l _ a b := decide (side l a ≠ side l b)

theorem reads (x : Names) (l : Bool) (a b : Option Bool) :
    decide (side l (evidence x a) ≠ side l (evidence x b)) = decide (a ≠ b) := by
  cases a <;> cases b <;> decide +revert

theorem accurate (x : Names) : VerificationContract (experiment x) where
  state_nontrivial := ⟨some false,some true,fun e => Bool.noConfusion (Option.some.inj e)⟩
  line_nontrivial := ⟨false,true,Bool.false_ne_true⟩
  catalogue_nonempty := ⟨(0 : ℕ)⟩
  correct := fun l _ a b => reads x l a b

theorem m1 (x : Names) (l : Bool) :
    M1ClassAdmissible (verificationCatalogueSystem (experiment x)) l :=
  m1_as_verifiability_necessity (accurate x) l

/-- On a marked input, did the first slot change? The second is also
retained and distinguishes a negative answer from a refused delivery. -/
def report (l : Bool) (x y : Names) : Bool := decide ((side l x).1 ≠ (side l y).1)

theorem report_actual (l : Bool) (x : Names) (b : Bool) :
    report l x (both.act b x) = b := by revert l x b; decide

variable {n : ℕ}

def confirmations (l : Bool) (x : Fin n → Names) (early : Fin n → Bool)
    (A : Finset (Fin n)) (p : Equiv.Perm (Fin n)) :=
  Finset.univ.filter (fun i => report l (x i)
    (both.act (delivered (A.image p) i (early i)) (x i)) = early i)

theorem tally (l : Bool) (x : Fin n → Names) (early : Fin n → Bool)
    (A : Finset (Fin n)) (p : Equiv.Perm (Fin n)) :
    (confirmations l x early A p).card = A.card := by
  have eq : confirmations l x early A p = A.image p := by
    ext i
    simp only [confirmations,Finset.mem_filter,Finset.mem_univ,true_and,report_actual]
    by_cases yes : i ∈ A.image p
    · rw [delivered,if_pos yes]
      exact iff_of_true rfl yes
    · rw [delivered,if_neg yes]
      exact iff_of_false (by cases early i <;> decide) yes
  exact (congrArg Finset.card eq).trans (Finset.card_image_of_injective _ p.injective)

/-- Both versions are run on their own repetitions. Every seed and each
permutation can be different. The observed quantity is a signed integer. -/
def contrast (q : Reading) (l : Bool) (x y : Fin q.size → Names)
    (early : Fin q.size → Bool) (p r : Equiv.Perm (Fin q.size)) : ℤ :=
  (confirmations l x early q.right r).card - (confirmations l y early q.left p).card

theorem contrast_eq (q : Reading) (l : Bool) (x y : Fin q.size → Names)
    (early : Fin q.size → Bool) (p r : Equiv.Perm (Fin q.size)) :
    contrast q l x y early p r = (q.right.card : ℤ) - q.left.card := by
  simp only [contrast,tally]

/-- q.last covers the original terminal positions. The work factor is
kept explicit. No clipping or division by a vanishing gain. -/
theorem measured_bill (q : Reading) (l : Bool) (x y : Fin q.size → Names)
    (early : Fin q.size → Bool) (p r : Equiv.Perm (Fin q.size))
    (gamma delta : ℝ) (pos : 0 < gamma)
    (price : delta = -gamma * ((q.right.card : ℝ) - q.left.card))
    (fail : ¬ q.bound) :
    delta = -gamma * (contrast q l x y early p r : ℝ) ∧ delta ≠ 0 := by
  have unequal : q.right.card ≠ q.left.card := by
    unfold Reading.bound at fail
    omega
  have ne : (q.right.card : ℝ) ≠ q.left.card := by exact_mod_cast unequal
  rw [contrast_eq,price]
  push_cast
  exact ⟨rfl,mul_ne_zero (neg_ne_zero.mpr pos.ne') (sub_ne_zero.mpr ne)⟩

/-- Failure of the original comparison implies a measured excess,
for either readout and any pairings. -/
theorem detected_excess (q : Reading) (fail : ¬ q.bound)
    (l : Bool) (x y : Fin q.size → Names) (e : Fin q.size → Bool)
    (p r : Equiv.Perm (Fin q.size)) :
    q.last.card < (contrast q l x y e p r).natAbs := by
  rw [contrast_eq]
  unfold Reading.bound at fail
  omega

end D0.Response
