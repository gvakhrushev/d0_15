import D0.Foundation.PopperianBootstrap

/-!
What can be inferred from the actual verification contract?
A state here is a class of proper events having the same probability.
An integer record is the numerator with one common denominator.
-/

namespace D0.EventMemory.Scope
open D0.Foundation.VerifiabilityNecessity D0.Foundation.PopperianBootstrap

def values (a b c : ℕ) : Finset ℕ := {a, b, c, a+b, a+c, b+c}

def protocol (v : Finset ℕ) : VerificationProtocol where
  State := ↥v
  Record := ℕ
  Line := Bool
  Catalogue := Bool
  stateDecidableEq := inferInstance
  record := fun x => x.val
  compare := fun l _ x y => if l then decide (y ≠ x) else decide (x ≠ y)

/-- Two ways of comparing the evidence, neither consumes the other verdict. -/
theorem verified {v : Finset ℕ} (hv : 1 < v.card) : KillingTest (protocol v) where
  prediction_violation := by
    obtain ⟨a,ha,b,hb,h⟩ := Finset.one_lt_card.mp hv
    exact ⟨⟨a,ha⟩,⟨b,hb⟩, fun e => h (congrArg Subtype.val e)⟩
  two_witnesses := ⟨true, false, by simp⟩
  runnable := ⟨false⟩
  verdict := by
    change ∀ (l _ : Bool) (x y : ↥v),
      (if l then decide (y.val ≠ x.val) else decide (x.val ≠ y.val)) = decide (x ≠ y)
    intro l _ x y
    by_cases e : x = y
    · subst y
      simp
    · have h : x.val ≠ y.val := fun eq => e (Subtype.ext eq)
      simp [h, Ne.symm h, e]

def good (v : Finset ℕ) : Prop :=
  VerificationContract (protocol v) ∧ FunctionalTuple (protocol v)

theorem good_of_card {v : Finset ℕ} (h : 1 < v.card) : good v :=
  ⟨(verified h).toContract, killingTest_forces_functional_tuple (verified h)⟩

/-- All four inputs per coordinate can be enumerated on each line.
The first-bit reading splits 2 + 2, Boolean OR splits 3 + 1. -/
def branches (x y : ℕ) : Finset ℕ := values (y*(x+y)) (x*x) (x*y)

theorem verification_does_not_force_four :
    (good (branches 2 2) ∧ (branches 2 2).card = 3) ∧
    (good (branches 3 1) ∧ (branches 3 1).card = 6) ∧
    (good (branches 1 3) ∧ (branches 1 3).card = 6) :=
  ⟨⟨good_of_card (by decide), by decide⟩,
   ⟨good_of_card (by decide), by decide⟩,
   ⟨good_of_card (by decide), by decide⟩⟩

/-- An old verdict can be repeated by any existing line, even if both the
line and the supplied external catalogue change. -/
theorem repeat_old {P : VerificationProtocol} (V : VerificationContract P)
    (l k : P.Line) (c d : P.Catalogue) (x y : P.State) :
    P.compare l c (P.record x) (P.record y) = P.compare k d (P.record x) (P.record y) :=
  (V.correct l c x y).trans (V.correct k d x y).symm

/-- Exact semantic criterion for access through a record on inhabited data. -/
theorem read_iff {X R Y : Type} [Nonempty Y] (rec : X → R) (read : X → Y) :
    (∃ f : R → Y, ∀ x, f (rec x) = read x) ↔
    ∀ x y, rec x = rec y → read x = read y := by
  constructor
  · rintro ⟨f,h⟩ x y e
    exact (h x).symm.trans ((congrArg f e).trans (h y))
  · intro h
    classical
    refine ⟨fun r => if hr : ∃ x, rec x = r then read hr.choose else Classical.arbitrary Y, ?_⟩
    intro x
    have hx : ∃ u, rec u = rec x := ⟨x,rfl⟩
    simp only [dif_pos hx]
    exact h _ _ hx.choose_spec

/-- Each entry is a weight PER ordered word with 3, 2, 1, 0 H letters. -/
structure Triple where
  a : ℕ
  b : ℕ
  c : ℕ
  d : ℕ

def pair (v : Triple) := (v.a + v.b, v.b + v.c, v.b + v.c, v.c + v.d)

def initial (v : Triple) := values (v.b + 2*v.c + v.d) (v.a+v.b) (v.b+v.c)
def afterH (v : Triple) := values (v.b+v.c) v.a v.b
def afterLChoice (v : Triple) := values (v.a+v.b) v.b v.c

def left : Triple := ⟨9,6,3,3⟩
def right : Triple := ⟨10,5,4,2⟩

/-- The sole information available here is the entire ordered pair table.
Its two old four-class protocols are identical. After H the new comparison
has four classes in one preparation and six for either split in the other. -/
theorem pair_check :
    pair left = pair right ∧ initial left = initial right ∧
    good (initial left) ∧ (initial left).card = 4 ∧
    (afterH left).card = 4 ∧ (afterH right).card = 6 ∧ (afterLChoice right).card = 6 :=
  ⟨by decide, by decide, good_of_card (by decide), by decide, by decide, by decide, by decide⟩

def passes (v : Triple) : Bool :=
  decide ((afterH v).card = 4 ∨ (afterLChoice v).card = 4)

theorem pair_data_insufficient :
    ¬ ∃ f : (ℕ × ℕ × ℕ × ℕ) → Bool, f (pair left) = passes left ∧
      f (pair right) = passes right := by
  rintro ⟨f,h,g⟩
  have e := h.symm.trans ((congrArg f pair_check.1).trans g)
  exact (by decide : passes left ≠ passes right) e

/-- When the original comparison already allows intersections with the
retained history, the conditional test needs no new numerical comparison. -/
theorem pullback {d a b : ℝ} (hd : 0 < d) :
    a / d = b / d ↔ a = b :=
  div_left_inj' hd.ne'

/-- For a nonuniform child split, asking for both the total and the retained
portion recovers every old membership bit. -/
theorem child_injective {a b c : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c)
    (hne : b ≠ c) (i j k u v w : Bool)
    (total : (if i then a else 0) + (if j then b else 0) + (if k then c else 0) =
      (if u then a else 0) + (if v then b else 0) + (if w then c else 0))
    (kept : (if j then b else 0) + (if k then c else 0) =
      (if v then b else 0) + (if w then c else 0)) :
    i = u ∧ j = v ∧ k = w := by
  have top : (if i then a else 0) = (if u then a else 0) := by linarith
  constructor
  · cases i <;> cases u <;> simp at top ⊢ <;> linarith
  · clear total top
    cases j <;> cases k <;> cases v <;> cases w <;> simp at kept ⊢ <;> grind

/-- A fair bit available after retaining a positive union of two events.
Their order need not be revealed by the retained evidence. -/
def CanBalance {α : Type} (μ : Finset α → ℝ) : Prop :=
  ∃ u v, Disjoint u v ∧ 0 < μ u ∧ μ u = μ v

/-- Rich access: any event is a legal condition and one may distinguish
a subevent inside it. Equality of masses forces a fair conditional test. -/
theorem no_balance_iff_injective {α : Type} [DecidableEq α] (μ : Finset α → ℝ)
    (zero : μ ∅ = 0) (pos : ∀ u : Finset α, u.Nonempty → 0 < μ u)
    (add : ∀ u v, Disjoint u v → μ (u ∪ v) = μ u + μ v) :
    ¬ CanBalance μ ↔ Function.Injective μ := by
  constructor
  · intro hn s t he
    have hs := add _ _ (Finset.disjoint_sdiff_inter s t)
    have ht := add _ _ (Finset.disjoint_sdiff_inter t s)
    rw [Finset.sdiff_union_inter] at hs
    rw [Finset.sdiff_union_inter, Finset.inter_comm t s] at ht
    have e : μ (s \ t) = μ (t \ s) := by linarith
    have hd : Disjoint (s \ t) (t \ s) := by
      rw [Finset.disjoint_left]
      intro a ha hb
      exact (Finset.mem_sdiff.mp ha).2 (Finset.mem_sdiff.mp hb).1
    apply Finset.Subset.antisymm
    · by_contra h
      exact hn ⟨_,_,hd,pos _ (Finset.sdiff_nonempty.mpr h),e⟩
    · by_contra h
      exact hn ⟨_,_,hd.symm,pos _ (Finset.sdiff_nonempty.mpr h),e.symm⟩
  · rintro inj ⟨u,v,hd,hp,he⟩
    have eq := inj he
    subst v
    have hu : u = ∅ := by simpa using hd
    rw [hu,zero] at hp
    exact lt_irrefl _ hp

/-- Any exact one-way code of more than four distinct numerators fails. -/
theorem two_bits_fail {v : Finset ℕ} (h : 4 < v.card) :
    ¬ ∃ (send : ↥v → Bool × Bool) (test : Bool × Bool → ↥v → Bool),
      ∀ x y, test (send x) y = decide (x = y) := by
  rintro ⟨send,test,ok⟩
  have inj : Function.Injective send := by
    intro x y e
    have eq := ok x y
    rw [e, ok y y] at eq
    simpa using eq.symm
  have hn := Fintype.card_le_of_injective send inj
  simp at hn
  omega

/-- For gap d the copy-or-refresh experiment has k = 2^d and denominator
4k. The first position is fair and either choice of split takes five names. -/
theorem copy_refresh {k : ℕ} (hk : 2 ≤ k) :
    good (values (2*k) (k+1) (k-1)) ∧
    (values (2*k) (k+1) (k-1)).card = 5 ∧
    2 * (2*k) = 2*k + (k+1) + (k-1) := by
  have eq : values (2*k) (k+1) (k-1) = {k-1,k+1,2*k,3*k-1,3*k+1} := by
    ext i
    simp only [values, Finset.mem_insert, Finset.mem_singleton]
    omega
  have h : (values (2*k) (k+1) (k-1)).card = 5 := by
    rw [eq]
    iterate 4
      rw [Finset.card_insert_of_notMem (by
        simp only [Finset.mem_insert, Finset.mem_singleton]
        omega)]
    simp
  exact ⟨good_of_card (by omega),h,by omega⟩

/-- Numerator of an arbitrary Boolean event at depth n for the OR reader.
At most one path (all zero) has weight nonzero modulo three. -/
inductive OrCount : ℕ → ℕ → Prop
  | never : OrCount 0 0
  | always : OrCount 0 1
  | step {n a b} : OrCount n a → OrCount n b → OrCount (n+1) (a+3*b)

theorem or_never_half {n a : ℕ} (h : OrCount n a) : 2*a ≠ 4^n := by
  have h1 : a % 3 = 0 ∨ a % 3 = 1 := by
    induction h with
    | never => decide
    | always => decide
    | step _ _ ha _ => omega
  have h2 : 4^n % 3 = 1 := by
    clear h h1
    induction n with
    | zero => decide
    | succ n ih => rw [pow_succ]; omega
  omega

end D0.EventMemory.Scope
#print axioms D0.EventMemory.Scope.verification_does_not_force_four
#print axioms D0.EventMemory.Scope.pair_data_insufficient
#print axioms D0.EventMemory.Scope.child_injective
#print axioms D0.EventMemory.Scope.no_balance_iff_injective
#print axioms D0.EventMemory.Scope.two_bits_fail
#print axioms D0.EventMemory.Scope.copy_refresh
#print axioms D0.EventMemory.Scope.or_never_half
