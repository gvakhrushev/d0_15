import Mathlib.InformationTheory.Coding.KraftMcMillan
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

/-- Physical interchange of the first two output ports, acting on event masks. -/
abbrev Mask := Bool × Bool × Bool

def switch (e : Mask) : Mask := (e.2.1,e.1,e.2.2)

def weight (a b c : ℝ) (e : Mask) :=
  (if e.1 then a else 0) + (if e.2.1 then b else 0) + (if e.2.2 then c else 0)

theorem switch_iff (a b c : ℝ) :
    (∀ e, weight a b c (switch e) = weight a b c e) ↔ a = b := by
  constructor
  · intro h
    simpa [weight, switch] using (h (true,false,false)).symm
  · rintro rfl ⟨i,j,k⟩
    cases i <;> cases j <;> simp [weight, switch]

def orMass (e : Mask) : ℕ :=
  (if e.1 then 4 else 0) + (if e.2.1 then 9 else 0) + (if e.2.2 then 3 else 0)

theorem or_separates : Function.Injective orMass := by
  rintro ⟨a,b,c⟩ ⟨d,e,f⟩
  cases a <;> cases b <;> cases c <;> cases d <;> cases e <;> cases f <;> decide

/-- Both inputs have been switched when the comparison is made. -/
theorem same_verdict (e f : Mask) :
    orMass (switch e) = orMass (switch f) ↔ orMass e = orMass f := by
  rw [or_separates.eq_iff, or_separates.eq_iff]
  exact (show Function.Involutive switch from fun _ => rfl).injective.eq_iff

def checkStep (v : Mask × Mask × Bool) : Mask × Mask × Bool :=
  let e := switch v.1
  let f := switch v.2.1
  (e, f, if orMass e = orMass f then v.2.2 else !v.2.2)

theorem reversible_check : Function.Involutive checkStep := by
  rintro ⟨e,f,z⟩
  change (e,f,if orMass e = orMass f then
    (if orMass (switch e) = orMass (switch f) then z else !z) else
    !(if orMass (switch e) = orMass (switch f) then z else !z)) = (e,f,z)
  by_cases h : orMass e = orMass f <;> simp [same_verdict, h]

theorem switch_counterexample :
    good (values 4 9 3) ∧ Function.Involutive checkStep ∧
    (∀ e f, orMass (switch e) = orMass (switch f) ↔ orMass e = orMass f) ∧
    orMass (true,false,false) ≠ orMass (switch (true,false,false)) :=
  ⟨good_of_card (by decide),reversible_check,same_verdict,by decide⟩

/-- The old evidence must factor through the actual destination address.
The protocol only has to distinguish sources inside this one branch. -/
theorem destination_bound {P : VerificationProtocol} (V : VerificationContract P)
    {S D : Type} [Fintype S] [Fintype D] (src : S ↪ P.State) (move : S → D)
    (recover : D → P.Record) (ok : ∀ x, recover (move x) = P.record (src x)) :
    Fintype.card S ≤ Fintype.card D := by
  apply Fintype.card_le_of_injective move
  intro x y e
  apply src.injective
  apply record_injective V
  rw [← ok, ← ok, e]

theorem closed_exchange {P : VerificationProtocol} (V : VerificationContract P)
    {S D : Type} [Fintype S] [Fintype D] (s : S ↪ P.State) (d : D ↪ P.State)
    (f : S → D) (g : D → S) (u : D → P.Record) (v : S → P.Record)
    (hf : ∀ x, u (f x) = P.record (s x)) (hg : ∀ y, v (g y) = P.record (d y)) :
    Fintype.card S = Fintype.card D :=
  le_antisymm (destination_bound V s f u hf) (destination_bound V d g v hg)

/-- Additional destinations are counted even when the branch itself is read correctly. -/
theorem excess_destinations {P : VerificationProtocol} (V : VerificationContract P)
    {S D A : Type} [Fintype S] [Fintype D] [Fintype A] (src : S ↪ P.State)
    (move : S → D ⊕ A) (recover : D ⊕ A → P.Record)
    (ok : ∀ x, recover (move x) = P.record (src x)) :
    Fintype.card S - Fintype.card D ≤ Fintype.card A := by
  have h := destination_bound V src move recover ok
  rw [Fintype.card_sum] at h
  omega

/-- Local changes of grouping on a fixed exterior. No probabilities occur here. -/
theorem local_regrouping (H L : Type) [Fintype H] [Fintype L] :
    Nonempty (L ≃ (H × H)) ↔ Fintype.card L = Fintype.card H ^ 2 := by
  constructor
  · rintro ⟨f⟩
    simpa [Fintype.card_prod, pow_two] using Fintype.card_congr f
  · intro h
    exact ⟨Fintype.equivOfCardEq (by simpa [Fintype.card_prod, pow_two] using h)⟩

/-- A single fixed reference detects the defect even for correlated lines.
Only equality of the two original short marginals is needed. -/
theorem mismatch (s d ref both : ℝ) (h : s = ref) :
    (d - both) - (ref - both) = d - s := by
  rw [h]
  ring

/-- The reader chooses the first or the second old question after the same encoding. -/
theorem late_choice {A B R : Type} (g : A × B → R) (l : R → A) (r : R → B)
    (hl : ∀ p, l (g p) = p.1) (hr : ∀ p, r (g p) = p.2) :
    Function.Injective g := by
  intro x y e
  exact Prod.ext ((hl x).symm.trans ((congrArg l e).trans (hl y)))
    ((hr x).symm.trans ((congrArg r e).trans (hr y)))

/-- A valid record drawn only from a subset of the same two cells must use
the entire set if either old question is still answerable. -/
theorem full_when_internal {A : Type} [Fintype A] (L : Finset (A × A))
    (g : A × A → ↥L) (l r : ↥L → A) (hl : ∀ p, l (g p) = p.1)
    (hr : ∀ p, r (g p) = p.2) : L = Finset.univ := by
  have h := Fintype.card_le_of_injective g (late_choice g l r hl hr)
  rw [Fintype.card_coe] at h
  exact Finset.eq_univ_of_card L (le_antisymm (Finset.card_le_univ L) h)

/-- L displays a repeated mark. The internal detector separately retains the parity. -/
def parityReceipt (p : Bool × Bool) : Bool × Bool := (p.1, xor p.1 p.2)

theorem parity_receipt :
    Function.Involutive parityReceipt ∧
    (∀ p : Bool × Bool, (parityReceipt p).1 = p.1 ∧
      xor (parityReceipt p).1 (parityReceipt p).2 = p.2) ∧
    ¬ Function.Injective (fun p => (parityReceipt p).1) := by
  refine ⟨?_, ?_, ?_⟩
  · rintro ⟨x,y⟩
    cases x <;> cases y <;> rfl
  · rintro ⟨x,y⟩
    cases x <;> cases y <;> decide
  · intro h
    exact (by decide : (false,false) ≠ (false,true)) (h rfl)

/-- Outside evidence, clock, routing and any accessible previous source are
all part of Z. Only the successful inputs have to pass the check. -/
theorem block_capacity {A B Z G : Type} [Fintype B] [Fintype Z] [Fintype G]
    {n : ℕ} (input : G ↪ (Fin n → A)) (pack : G → (Fin n → B) × Z)
    (read : (Fin n → B) × Z → Fin n → A)
    (ok : ∀ g i, read (pack g) i = input g i) :
    Fintype.card G ≤ Fintype.card B ^ n * Fintype.card Z := by
  have h : Function.Injective pack := by
    intro x y e
    apply input.injective
    funext i
    rw [← ok, ← ok, e]
  simpa [Fintype.card_prod, Fintype.card_fun] using Fintype.card_le_of_injective pack h

open Finset

/-- Even with unequal multiplicities, the same calibrated readings can be
matched only on the overlap. The whole block can be processed jointly. -/
theorem block_overlap {U : Type} [Fintype U] {n : ℕ} (d s : U → ℝ) (K : ℝ)
    (hd : ∀ i, 0 ≤ d i) (hs : ∀ i, 0 ≤ s i) (hk : 0 ≤ K)
    (success : (Fin n → U) → ℝ) (hpos : ∀ w, 0 ≤ success w)
    (h₁ : ∀ w, success w ≤ ∏ i, d (w i))
    (h₂ : ∀ w, success w ≤ K * ∏ i, s (w i)) :
    (∑ w, success w) ≤ Real.sqrt K * (∑ u, Real.sqrt (d u) * Real.sqrt (s u)) ^ n := by
  classical
  rw [Fintype.sum_pow, Finset.mul_sum]
  refine Finset.sum_le_sum ?_
  intro w _
  have h := mul_le_mul (h₁ w) (h₂ w) (hpos w) (Finset.prod_nonneg fun i _ => hd (w i))
  have b := Real.sqrt_le_sqrt h
  rw [Real.sqrt_mul_self (hpos w),
    Real.sqrt_mul (Finset.prod_nonneg fun i _ => hd (w i)), Real.sqrt_mul hk,
    Real.sqrt_prod _ (fun i _ => hd (w i)), Real.sqrt_prod _ (fun i _ => hs (w i))] at b
  rw [Finset.prod_mul_distrib]
  exact b.trans_eq (by ring)

/-- Any imbalance of the visible fibres gives a strict exponential loss. -/
theorem overlap_strict {U : Type} [Fintype U] (d s : U → ℝ)
    (hd : ∀ i, 0 ≤ d i) (hs : ∀ i, 0 ≤ s i) (different : ∃ i, d i ≠ s i) :
    (∑ i, Real.sqrt (d i) * Real.sqrt (s i)) < max (∑ i, d i) (∑ i, s i) := by
  classical
  have gap (i : U) :
      d i + s i - 2 * (Real.sqrt (d i) * Real.sqrt (s i)) =
        (Real.sqrt (d i) - Real.sqrt (s i)) ^ 2 := by
    rw [sub_sq, Real.sq_sqrt (hd i), Real.sq_sqrt (hs i)]
    ring
  obtain ⟨j,hj⟩ := different
  have neq : Real.sqrt (d j) ≠ Real.sqrt (s j) := by
    intro eq
    apply hj
    rw [← Real.sq_sqrt (hd j), eq, Real.sq_sqrt (hs j)]
  have ht : (∑ i, 2 * (Real.sqrt (d i) * Real.sqrt (s i))) < ∑ i, (d i + s i) := by
    apply Finset.sum_lt_sum
    · intro i _
      exact sub_nonneg.mp ((gap i).symm ▸ sq_nonneg _)
    · refine ⟨j, Finset.mem_univ j, sub_pos.mp ?_⟩
      rw [gap]
      exact sq_pos_of_ne_zero (sub_ne_zero.mpr neq)
  rw [← Finset.mul_sum, Finset.sum_add_distrib] at ht
  rcases le_total (∑ i, d i) (∑ i, s i) with h | h
  · rw [max_eq_right h]; linarith
  · rw [max_eq_left h]; linarith

open InformationTheory

/-- All old distinctions must survive refusals if the same questions are still due. -/
theorem refusal_capacity {X B Z F : Type} [Fintype X] [Fintype B] [Fintype Z] [Fintype F]
    (out : X → (B × Z) ⊕ F) (read : (B × Z) ⊕ F → X)
    (ok : Function.LeftInverse read out) :
    Fintype.card X ≤ Fintype.card B * Fintype.card Z + Fintype.card F := by
  simpa [Fintype.card_sum,Fintype.card_prod] using Fintype.card_le_of_injective out ok.injective

/-- A successful attempt may be arbitrarily rare. If there is an accepted output for
each input and the same decoder works on all of them, these sets are disjoint. -/
theorem possible_coverage {X Y : Type} [Fintype X] [Fintype Y] (ok : X → Y → Prop)
    (hit : ∀ x, ∃ y, ok x y) (read : Y → X) (sound : ∀ x y, ok x y → read y = x) :
    Fintype.card X ≤ Fintype.card Y := by
  choose f hf using hit
  exact Fintype.card_le_of_injective f
    (show Function.LeftInverse read f from fun x => sound x _ (hf x)).injective

/-- A large initial archive cancels if any of its values can precede any input
and its previous contents, as well as the new input, remain distinguishable. -/
theorem reused_archive {X B C : Type} [Fintype X] [Fintype B] [Fintype C] [Nonempty C]
    (ok : (X × C) → (B × C) → Prop) (hit : ∀ x, ∃ y, ok x y)
    (read : B × C → X × C) (sound : ∀ x y, ok x y → read y = x) :
    Fintype.card X ≤ Fintype.card B := by
  have h := possible_coverage ok hit read sound
  rw [Fintype.card_prod,Fintype.card_prod] at h
  exact Nat.le_of_mul_le_mul_right h Fintype.card_pos

/-- Minimal nonempty input prefixes at which a full reset is possible. -/
theorem first_return_code {A : Type} (S : Finset (List A)) (hne : [] ∉ S)
    (pfx : ∀ x ∈ S, ∀ y ∈ S, List.IsPrefix x y → x = y) :
    UniquelyDecodable (S : Set (List A)) := by
  intro u
  induction u with
  | nil =>
    rintro (_ | ⟨y,v⟩) _ hv e
    · rfl
    · have h : y = [] := (List.append_eq_nil_iff.mp (List.flatten_cons.symm.trans e.symm)).1
      exact False.elim (hne (h ▸ hv y (by simp)))
  | cons x u ih =>
    rintro (_ | ⟨y,v⟩) hu hv e
    · have h : x = [] := (List.append_eq_nil_iff.mp (List.flatten_cons.symm.trans e)).1
      exact False.elim (hne (h ▸ hu x (by simp)))
    · rw [List.flatten_cons, List.flatten_cons] at e
      have hx := hu x (by simp)
      have hy := hv y (by simp)
      have ex : x = y := by
        rcases le_total x.length y.length with h | h
        · exact pfx x hx y hy ((List.isPrefix_append_of_length (l₃ := v.flatten) h).mp
            ⟨u.flatten,e⟩)
        · exact (pfx y hy x hx ((List.isPrefix_append_of_length (l₃ := u.flatten) h).mp
            ⟨v.flatten,e.symm⟩)).symm
      subst y
      exact congrArg (List.cons x) (ih v (fun a ha => hu a (by simp [ha]))
        (fun a ha => hv a (by simp [ha])) (List.append_cancel_left e))

private theorem lift_outputs {A B : Type} (S : Finset (List A))
    (code : List A → List B) (v : List (List B)) (hv : ∀ w ∈ v, w ∈ code '' (S : Set (List A))) :
    ∃ u : List (List A), (∀ w ∈ u, w ∈ S) ∧ u.map code = v := by
  induction v with
  | nil => exact ⟨[],by simp⟩
  | cons w v ih =>
    obtain ⟨x,hx,rfl⟩ := hv w (by simp)
    obtain ⟨u,hu,h⟩ := ih (fun a ha => hv a (by simp [ha]))
    refine ⟨x :: u, ?_, by simp [h]⟩
    intro a ha
    rcases List.mem_cons.mp ha with rfl | hh
    · exact hx
    · exact hu a hh

/-- Each loop starts and ends at the same ready state. The reader can recover
old inputs from the concatenated tiles alone, without the reset boundaries.
There is no constraint on the size of the apparatus between returns. -/
theorem reset_bound {A B : Type} [Fintype A] [Fintype B] [Nonempty B]
    (S : Finset (List A)) (code : List A → List B)
    (hp : UniquelyDecodable (S : Set (List A))) (hlen : ∀ w ∈ S, (code w).length = w.length)
    (late : ∀ u v : List (List A), (∀ w ∈ u, w ∈ S) → (∀ w ∈ v, w ∈ S) →
      (u.map code).flatten = (v.map code).flatten → u.flatten = v.flatten)
    (size : Fintype.card B ≤ Fintype.card A) :
    (∑ w ∈ S, (1 / Fintype.card A : ℝ) ^ w.length) ≤
      (Fintype.card B : ℝ) / Fintype.card A := by
  classical
  have inj : Set.InjOn code (S : Set (List A)) := by
    intro x hx y hy he
    simpa using late [x] [y] (by simpa using hx) (by simpa using hy) (by simp [he])
  have ud : UniquelyDecodable (↑(S.image code) : Set (List B)) := by
    rw [Finset.coe_image]
    intro u v hu hv e
    obtain ⟨l,hl,rfl⟩ := lift_outputs S code u hu
    obtain ⟨r,hr,rfl⟩ := lift_outputs S code v hv
    exact congrArg (List.map code) (hp l r hl hr (late l r hl hr e))
  have kraft := kraft_mcmillan_inequality ud
  rw [Finset.sum_image inj] at kraft
  have hb : (0:ℝ) < Fintype.card B := by exact_mod_cast Fintype.card_pos
  have hba : (Fintype.card B : ℝ) ≤ Fintype.card A := by exact_mod_cast size
  have ha := lt_of_lt_of_le hb hba
  have rat : (1 / Fintype.card A : ℝ) =
      ((Fintype.card B : ℝ) / Fintype.card A) * (1 / Fintype.card B) := by field_simp
  refine le_trans ?_ (mul_le_of_le_one_right (div_nonneg hb.le ha.le) kraft)
  rw [Finset.mul_sum]
  apply Finset.sum_le_sum
  intro w hw
  rw [hlen w hw, rat, mul_pow]
  apply mul_le_mul_of_nonneg_right _ (by positivity)
  have hw0 : w ≠ [] := by rintro rfl; exact hp.epsilon_not_mem hw
  exact pow_le_of_le_one (div_nonneg hb.le ha.le) ((div_le_one ha).mpr hba)
    (List.length_pos_of_ne_nil hw0).ne'

/-! Three distinguishable control states, an output on every input, and no return. -/
abbrev PairBits := Bool × Bool

def emitPair (c : Option Bool) (p : PairBits) : PairBits :=
  match c with
  | none => (xor p.1 p.2, false)
  | some old => (p.1, old)

def delayRun (c : Option Bool) : List PairBits → List PairBits × Option Bool
  | [] => ([],c)
  | p :: ps =>
    let tail := delayRun (some p.2) ps
    (emitPair c p :: tail.1, tail.2)

def unpackTail : List PairBits → Bool → Bool × List PairBits
  | [], last => (last, [])
  | (x,old) :: rest, last =>
    let ans := unpackTail rest last
    (old, (x,ans.1) :: ans.2)

def unpackDelay (r : List PairBits × Option Bool) : List PairBits :=
  match r.1 with
  | [] => []
  | (z,_) :: rest =>
    let ans := unpackTail rest (r.2.getD false)
    (xor z ans.1, ans.1) :: ans.2

theorem unpack_tail_exact (ps : List PairBits) (old : Bool) :
    unpackTail (delayRun (some old) ps).1 ((delayRun (some old) ps).2.getD false) =
      (old,ps) := by
  induction ps generalizing old with
  | nil => rfl
  | cons p ps ih =>
    rcases p with ⟨x,y⟩
    simp only [delayRun, emitPair, unpackTail, ih]

theorem unpack_delay_exact : Function.LeftInverse unpackDelay (delayRun none) := by
  rintro (_ | ⟨⟨x,y⟩,ps⟩)
  · rfl
  · simp only [unpackDelay, delayRun, emitPair, unpack_tail_exact]
    cases x <;> cases y <;> rfl

theorem pending_stays (ps : List PairBits) (old : Bool) :
    (delayRun (some old) ps).2 ≠ none := by
  induction ps generalizing old with
  | nil => simp [delayRun]
  | cons p ps ih => exact ih p.2

theorem control_separates :
    Function.Injective (fun c => emitPair c (false,true)) := by
  rintro (_ | x) (_ | y)
  · simp
  · cases y <;> decide
  · cases x <;> decide
  · cases x <;> cases y <;> decide

def delayProtocol : VerificationProtocol where
  State := List PairBits
  Record := List PairBits × Option Bool
  Line := Bool
  Catalogue := Bool
  stateDecidableEq := inferInstance
  record := delayRun none
  compare := fun l _ x y => if l then decide (x ≠ y)
    else decide (unpackDelay y ≠ unpackDelay x)

theorem delay_killing : KillingTest delayProtocol where
  prediction_violation := by
    change ∃ x y : List PairBits, x ≠ y
    exact ⟨[(false,false)], [(true,false)], by decide⟩
  two_witnesses := ⟨true,false,by simp⟩
  runnable := ⟨false⟩
  verdict := by
    change ∀ (l _ : Bool) (x y : List PairBits),
      (if l then decide (delayRun none x ≠ delayRun none y)
       else decide (unpackDelay (delayRun none y) ≠ unpackDelay (delayRun none x))) =
      decide (x ≠ y)
    intro l _ x y
    cases l
    · simp [unpack_delay_exact y, unpack_delay_exact x, ne_comm]
    · simp [Ne, unpack_delay_exact.injective.eq_iff]

theorem verified_no_return :
    VerificationContract delayProtocol ∧ FunctionalTuple delayProtocol ∧
    Function.Injective (fun c => emitPair c (false,true)) ∧
    (∀ p ps, (delayRun none (p :: ps)).2 ≠ none) :=
  ⟨delay_killing.toContract, killingTest_forces_functional_tuple delay_killing,
    control_separates, fun p ps => pending_stays ps p.2⟩

/-- A refinement at the boundary of three possible output symbols.
Every one-step loop spends one third of the Kraft sum. -/
theorem strict_three {A : Type} (S : Finset (List A))
    (hne : [] ∉ S) (kraft : (∑ w ∈ S, (1/3 : ℝ) ^ w.length) ≤ 1) :
    16 * (∑ w ∈ S, (1/4 : ℝ) ^ w.length) ≤
      9 + ((S.filter (fun w => w.length = 1)).card : ℝ) := by
  have point (w : List A) (hw : w ∈ S) : 16 * (1/4 : ℝ) ^ w.length ≤
      9 * (1/3 : ℝ) ^ w.length + (if w.length = 1 then (1:ℝ) else 0) := by
    cases w with
    | nil => exact False.elim (hne hw)
    | cons a w =>
      cases w with
      | nil => norm_num
      | cons b w =>
        simp only [List.length_cons, Nat.succ_ne_zero, Nat.succ.injEq, if_false, pow_succ]
        have h : (1/4 : ℝ)^w.length ≤ (1/3 : ℝ)^w.length :=
          pow_le_pow_left₀ (by norm_num) (by norm_num) _
        linarith
  have h := Finset.sum_le_sum point
  rw [Finset.sum_add_distrib, ← Finset.mul_sum, ← Finset.mul_sum,
    ← Finset.sum_filter] at h
  simp only [Finset.sum_const, nsmul_eq_mul, mul_one] at h
  linarith

/-- A sufficient recurrence condition on the actual table: each non-initial
destination has at most unit incoming mass.  w j s is the fraction of input words that
reach s at step j without a positive-time visit to the starting state. -/
theorem balanced_return {C : Type} [Fintype C] (start : C)
    (p : C → C → ℝ) (nn : ∀ s t, 0 ≤ p s t)
    (rows : ∀ s, ∑ t, p s t = 1) (cols : ∀ t, t ≠ start → ∑ s, p s t ≤ 1)
    (w : ℕ → C → ℝ) (pos : ∀ j t, 0 ≤ w j t)
    (initial : w 0 start = 1) (rest : ∀ t, t ≠ start → w 0 t = 0)
    (avoid : ∀ j, w (j+1) start = 0)
    (step : ∀ j t, t ≠ start → w (j+1) t = ∑ s, w j s * p s t)
    (N : ℕ) (long : 4 * Fintype.card C ≤ N + 3) :
    (3:ℝ) / 4 < 1 - ∑ t, w N t := by
  classical
  have cap (j : ℕ) (t : C) : ∑ i ∈ range (j+1), w i t ≤ 1 := by
    induction j generalizing t with
    | zero =>
      by_cases h : t = start
      · subst t; simp [initial]
      · simp [rest t h]
    | succ j ih =>
      by_cases h : t = start
      · subst t
        rw [sum_range_succ, avoid, add_zero]
        exact ih _
      · rw [sum_range_succ', rest _ h, add_zero]
        simp_rw [fun i => step i t h]
        rw [Finset.sum_comm]
        refine le_trans (sum_le_sum (fun s _ => ?_)) (cols t h)
        rw [← Finset.sum_mul]
        exact mul_le_of_le_one_left (nn s t) (ih s)
  have mono : Antitone (fun i => ∑ t, w i t) := by
    apply antitone_nat_of_succ_le
    intro i
    calc
      ∑ t, w (i+1) t ≤ ∑ t, ∑ s, w i s * p s t := by
        refine Finset.sum_le_sum (fun t _ => ?_)
        by_cases h : t = start
        · subst t
          rw [avoid]
          exact sum_nonneg fun s _ => mul_nonneg (pos i s) (nn s start)
        · exact le_of_eq (step i t h)
      _ = ∑ t, w i t := by
        rw [Finset.sum_comm]
        simp_rw [← Finset.mul_sum, rows, mul_one]
  have total : (∑ i ∈ range (N+1), ∑ t, w i t) ≤ Fintype.card C := by
    rw [Finset.sum_comm]
    simpa using (Finset.sum_le_sum (s := univ) (fun t _ => cap N t))
  rw [Finset.sum_range_succ'] at total
  have unit : (1:ℝ) ≤ ∑ t, w 0 t :=
    initial ▸ Finset.single_le_sum (f := w 0) (fun t _ => pos 0 t) (mem_univ start)
  have low : (N:ℝ) * (∑ t, w N t) ≤ ∑ i ∈ range N, ∑ t, w (i+1) t := by
    simpa using (Finset.sum_le_sum (s := range N)
      (fun i hi => mono (show i+1 ≤ N from Finset.mem_range.mp hi)))
  have hN : (4:ℝ) * Fintype.card C ≤ (N:ℝ) + 3 := by exact_mod_cast long
  by_contra! h
  have nz : (0:ℝ) ≤ N := Nat.cast_nonneg _
  nlinarith [mul_nonneg nz (show (0:ℝ) ≤ (∑ t, w N t) - 1/4 by linarith)]

/-- The previous record may be held fixed separately for each candidate pair.
A single common history for all states is not required. -/
theorem common_past {W H C X Y : Type} (past : W → H) (state : W → C)
    (move : C × X → Y × C)
    (verifiedStep : Function.Injective (fun v : W × X =>
      (past v.1, move (state v.1, v.2))))
    (u v : C × X)
    (shared : ∃ l r, state l = u.1 ∧ state r = v.1 ∧ past l = past r)
    (same : move u = move v) : u = v := by
  obtain ⟨l,r,hl,hr,eq⟩ := shared
  have e : (l,u.2) = (r,v.2) := by
    apply verifiedStep
    change (past l, move (state l,u.2)) = (past r, move (state r,v.2))
    rw [hl,hr,eq]
    exact Prod.ext rfl same
  exact Prod.ext (hl.symm.trans ((congrArg state (congrArg Prod.fst e)).trans hr))
    (congrArg (fun z : W × X => z.2) e)

theorem incoming_limit {W H C X Y : Type} [Fintype C] [Fintype X] [Fintype Y]
    (past : W → H) (state : W → C) (move : C × X → Y × C)
    (verifiedStep : Function.Injective (fun v : W × X =>
      (past v.1, move (state v.1, v.2))))
    (t : C) [DecidableEq C]
    (share : ∀ u v : C × X, (move u).2 = t → (move v).2 = t →
      ∃ l r, state l = u.1 ∧ state r = v.1 ∧ past l = past r) :
    Fintype.card {u : C × X // (move u).2 = t} ≤ Fintype.card Y := by
  apply Fintype.card_le_of_injective (fun u : {u : C × X // (move u).2 = t} =>
    (move u.val).1)
  intro u v h
  exact Subtype.ext (common_past past state move verifiedStep u.val v.val
    (share _ _ u.property v.property) (Prod.ext h (u.property.trans v.property.symm)))

namespace Tape

abbrev State := Fin 3
abbrev Mark := Fin 4

/-- State 0 is ready. In row 2, interchanging inputs 1 and 2 also hides the
current input. In the main variant even the final input may be supplied. -/
def tick (s : State) (x : Mark) : Mark × State :=
  match s.val, x.val with
  | 0,0 => (0,0)
  | 0,1 => (0,1)
  | 0,2 => (1,0)
  | 0,_ => (2,0)
  | 1,0 => (1,1)
  | 1,1 => (2,1)
  | 1,2 => (3,1)
  | 1,_ => (3,2)
  | _,0 => (0,2)
  | _,1 => (0,1)
  | _,2 => (2,2)
  | _,_ => (1,2)

/-- We store the most recent symbol at the head of each list. -/
def trace : List Mark → List Mark × State
  | [] => ([],0)
  | x :: xs =>
    let p := trace xs
    let q := tick p.2 x
    (q.1 :: p.1, q.2)

def seen : List Mark → Bool
  | [] => false
  | x :: xs => decide (x = 3) || seen xs

def allowed (b : Bool) (s : State) : Bool :=
  if b then decide (s ≠ 0) else decide (s ≠ 2)

theorem propagate : ∀ (b : Bool) (s : State) (x : Mark),
    allowed b s = true →
    allowed (decide ((tick s x).1 = 3) || b) (tick s x).2 = true := by decide

theorem separated : ∀ (b : Bool) (s t : State) (x y : Mark),
    allowed b s = true → allowed b t = true → tick s x = tick t y →
    s = t ∧ x = y := by decide

theorem reachable (xs : List Mark) : allowed (seen (trace xs).1) (trace xs).2 = true := by
  induction xs with
  | nil => rfl
  | cons x xs ih => exact propagate _ _ x ih

theorem trace_injective : Function.Injective trace := by
  intro xs
  induction xs with
  | nil =>
    rintro (_ | ⟨y,ys⟩) e
    · rfl
    · simp [trace] at e
  | cons x xs ih =>
    rintro (_ | ⟨y,ys⟩) e
    · simp [trace] at e
    · have htail : (trace xs).1 = (trace ys).1 :=
        congrArg (fun p => p.1.tail) e
      have hs : tick (trace xs).2 x = tick (trace ys).2 y :=
        congrArg (fun p => (p.1.headD 0,p.2)) e
      have ha := reachable xs
      rw [htail] at ha
      obtain ⟨hstate,hinput⟩ := separated _ _ _ _ _ ha (reachable ys) hs
      exact congrArg₂ List.cons hinput (ih (Prod.ext htail hstate))

def apparatus : VerificationProtocol where
  State := List Mark
  Record := List Mark × State
  Line := Bool
  Catalogue := Bool
  stateDecidableEq := inferInstance
  record := trace
  compare := fun l _ x y => if l then decide (x ≠ y) else decide (y ≠ x)

theorem witness : KillingTest apparatus where
  prediction_violation := by
    change ∃ x y : List Mark, x ≠ y
    exact ⟨[0],[1],by decide⟩
  two_witnesses := ⟨true,false,by simp⟩
  runnable := ⟨false⟩
  verdict := by
    change ∀ (l _ : Bool) (x y : List Mark),
      (if l then decide (trace x ≠ trace y) else decide (trace y ≠ trace x)) =
      decide (x ≠ y)
    intro l _ x y
    cases l <;> simp [Ne, trace_injective.eq_iff, eq_comm]

theorem zeros (k : ℕ) :
    trace (List.replicate k 0 ++ [0,0]) = (List.replicate k 0 ++ [0,0],0) ∧
    trace (List.replicate k 0 ++ [3,1]) = (List.replicate k 0 ++ [3,0],2) := by
  induction k with
  | zero => exact ⟨rfl,rfl⟩
  | succ k ih =>
    rw [List.replicate_succ, List.cons_append, List.cons_append]
    simp only [trace, ih.1, ih.2]
    exact ⟨rfl,rfl⟩

theorem no_local_reader (k : ℕ) :
    VerificationContract apparatus ∧
    trace (1 :: (List.replicate k 0 ++ [0,0])) =
      (List.replicate (k+1) 0 ++ [0,0],1) ∧
    trace (1 :: (List.replicate k 0 ++ [3,1])) =
      (List.replicate (k+1) 0 ++ [3,0],1) ∧
    ¬ ∃ f : List Mark × State → State,
      f (List.replicate (k+1) 0,1) = (trace (List.replicate k 0 ++ [0,0])).2 ∧
      f (List.replicate (k+1) 0,1) = (trace (List.replicate k 0 ++ [3,1])).2 := by
  obtain ⟨h0,h2⟩ := zeros k
  refine ⟨witness.toContract, ?_, ?_, ?_⟩
  · simp only [trace,h0,List.replicate_succ,List.cons_append]
    rfl
  · simp only [trace,h2,List.replicate_succ,List.cons_append]
    rfl
  · rw [h0,h2]
    rintro ⟨f,h,g⟩
    exact (by decide : (0:State) ≠ 2) (h.symm.trans g)

theorem actual_last_input :
    ∀ (s t : State) (x y : Mark), tick s x = tick t y → x = y := by decide

/-- Permuting the labels of two inputs in just one state hides the last
input as well. It leaves all reachable output/state pairs unchanged. -/
def relabel (s : State) (x : Mark) : Mark :=
  if s = 2 then (if x = 1 then 2 else if x = 2 then 1 else x) else x

theorem variant :
    (∀ s x, relabel s (relabel s x) = x) ∧
    tick 0 (relabel 0 1) = tick 2 (relabel 2 2) ∧
    (∀ s, relabel s 0 = 0) := by decide

end Tape

section TapeCount

variable {U X Y C : Type} [Fintype U] [Fintype X] [Fintype Y]
  [DecidableEq Y] [DecidableEq C]

/-- U contains the possible pre-states for one fixed old tape. -/
def nextStates (move : U × X → Y × C) (y : Y) : Finset C :=
  (univ.filter fun v => (move v).1 = y).image fun v => (move v).2

theorem tape_count (move : U × X → Y × C) (sep : Function.Injective move) :
    (∑ y, (nextStates move y).card) = Fintype.card U * Fintype.card X := by
  have eq (y : Y) : (nextStates move y).card =
      (univ.filter fun v => (move v).1 = y).card := by
    apply Finset.card_image_of_injOn
    intro p hp q hq he
    apply sep
    exact Prod.ext ((Finset.mem_filter.mp hp).2.trans (Finset.mem_filter.mp hq).2.symm) he
  simp_rw [eq]
  rw [Finset.sum_card_fiberwise_eq_card_filter]
  simp [Fintype.card_prod]

theorem tape_bound [Nonempty U] (move : U × X → Y × C)
    (sep : Function.Injective move)
    (maximal : ∀ y, (nextStates move y).card ≤ Fintype.card U) :
    Fintype.card X ≤ Fintype.card Y := by
  have h := Finset.sum_le_sum (s := univ) (fun y _ => maximal y)
  rw [tape_count move sep, Finset.sum_const, Finset.card_univ, smul_eq_mul,
    Nat.mul_comm (Fintype.card Y)] at h
  exact Nat.le_of_mul_le_mul_left h Fintype.card_pos

end TapeCount

/-- Four logical calls of the comparator, two possible verdicts. -/
theorem four_calls {P : VerificationProtocol} (V : VerificationContract P) :
    ∃ r : Bool → P.Record, Function.Injective r ∧
      ∀ l c i j, P.compare l c (r i) (r j) = xor i j := by
  obtain ⟨a,b,hab⟩ := V.state_nontrivial.exists_pair_ne
  let u : Bool → P.State := fun i => if i then b else a
  have hu : Function.Injective u := by
    intro i j
    cases i <;> cases j <;> simp [u, hab, Ne.symm hab]
  refine ⟨P.record ∘ u,(record_injective V).comp hu,?_⟩
  intro l c i j
  simp only [Function.comp_apply, V.correct, Ne, hu.eq_iff]
  cases i <;> cases j <;> decide

namespace Cut

/-- The visible leaf is L on 00 and 01, HL on 10, HH on 11. -/
def leaf (p : PairBits) : Fin 3 := if p.1 then (if p.2 then 2 else 1) else 0
def extra (p : PairBits) : Bool := !p.1 && p.2
def recover (t : Fin 3) (e : Bool) : PairBits :=
  if t = 0 then (false,e) else (true,decide (t = 2))

theorem three_readings :
    (∀ p, recover (leaf p) (extra p) = p) ∧
    (∀ p, p ≠ (false,true) → recover (leaf p) false = p) ∧
    leaf (false,false) = leaf (false,true) ∧
    (∀ t, leaf (recover t false) = t) := by
  refine ⟨?_,?_,rfl,by decide⟩
  · rintro ⟨i,j⟩
    cases i <;> cases j <;> rfl
  · rintro ⟨i,j⟩
    cases i <;> cases j <;> decide

/-- On the all-L visible tape every n-bit second coordinate is still possible.
If later comparisons distinguish it, a fixed finite side register cannot suffice. -/
theorem no_uniform_memory (Z : Type) [Fintype Z] :
    ¬ ∀ n : ℕ, ∃ enc : (Fin n → Bool) → Z, Function.Injective enc := by
  intro h
  obtain ⟨enc,he⟩ := h (Fintype.card Z)
  have low := Fintype.card_le_of_injective enc he
  simp at low
  exact (Nat.not_le_of_gt (Nat.lt_two_pow_self (n := Fintype.card Z))) low

/-- A fixed cut, all observable classes realised, arbitrary recoding allowed.
The type of classes is determined by the required future answers. -/
theorem exact_capacity {W R : Type} [Fintype R] [Nonempty R] (profile : W → R)
    (onto : Function.Surjective profile) (b k : ℕ) :
    (∃ (write : W → Fin b × Fin k) (read : Fin b × Fin k → R),
      ∀ w, read (write w) = profile w) ↔ Fintype.card R ≤ b * k := by
  classical
  constructor
  · rintro ⟨write,read,ok⟩
    have h : Function.LeftInverse read (write ∘ Function.surjInv onto) := by
      intro r
      exact (ok _).trans (Function.surjInv_eq onto r)
    simpa [Fintype.card_prod] using Fintype.card_le_of_injective _ h.injective
  · intro h
    obtain ⟨f⟩ : Nonempty (R ↪ Fin b × Fin k) :=
      Function.Embedding.nonempty_of_card_le (by simpa [Fintype.card_prod] using h)
    exact ⟨f ∘ profile, Function.invFun f, fun w => Function.leftInverse_invFun f.injective _⟩

/-- u counts unavailable rows and j counts the reduction in the number of
required profiles. The cut is frozen before looking for a code. -/
theorem force_four {m u j r b k : ℕ} (count : r + j + u = 4*m)
    (budget : r ≤ b*k) (marks : b ≤ 4) (gap : u+j+3*k < 4*m) : b = 4 := by
  by_contra h
  have low := Nat.mul_le_mul_right k (show b ≤ 3 by omega)
  omega

def admitted (m s x : ℕ) : Prop := s < m ∧ x < 4 ∧ ¬(x = 2 ∧ s+1 = m)

def index (m s x : ℕ) : ℕ :=
  if x = 0 then s else if x = 1 then m+s else if x = 2 then 2*m+s
  else 3*m-1+(s-1)

/-- Only old 0 versus old 1 under input 3 ceases to be a required distinction. -/
theorem index_eq {m s t x y : ℕ} (hm : 2 ≤ m) (hs : admitted m s x) (ht : admitted m t y) :
    index m s x = index m t y ↔ x = y ∧ (s = t ∨ (x = 3 ∧ s < 2 ∧ t < 2)) := by
  unfold admitted at hs ht
  unfold index
  split_ifs <;> omega

theorem index_range {m : ℕ} (hm : 2 ≤ m) (i : ℕ) :
    (∃ s x, admitted m s x ∧ index m s x = i) ↔ i < 4*m-2 := by
  constructor
  · rintro ⟨s,x,h,rfl⟩
    unfold admitted at h
    unfold index
    split_ifs <;> omega
  · intro hi
    by_cases h : i < m
    · exact ⟨i,0,by unfold admitted; omega,by simp [index]⟩
    by_cases h' : i < 2*m
    · refine ⟨i-m,1,by unfold admitted; omega,?_⟩
      simp [index]; omega
    by_cases h'' : i < 3*m-1
    · refine ⟨i-2*m,2,by unfold admitted; omega,?_⟩
      simp [index]; omega
    · refine ⟨i-(3*m-1)+1,3,by unfold admitted; omega,?_⟩
      simp [index]; omega

theorem five_six (m : ℕ) : 3*(m+1) < 4*m-2 ↔ 6 ≤ m := by omega

end Cut

namespace Prefix

/-- Minimum possible maximal number of profiles on one printed prefix.
There are four freely selectable profile extensions and at most three digits. -/
def least : ℕ → ℕ
  | 0 => 1
  | n+1 => (4 * least n + 2) / 3

/-- The common-prefix cut. No enumeration of distinct implementations is used. -/
theorem cut {U C : Type} [Fintype U] [DecidableEq C]
    (move : U × Fin 4 → Fin 3 × C) (sep : Function.Injective move)
    (k : ℕ) (bound : ∀ y, (nextStates move y).card ≤ k) :
    4 * Fintype.card U ≤ 3 * k := by
  have h := Finset.sum_le_sum (s := univ) (fun y _ => bound y)
  rw [tape_count move sep, Finset.sum_const, Finset.card_univ, smul_eq_mul,
    Fintype.card_fin,Fintype.card_fin] at h
  omega

theorem necessary {m : ℕ → ℕ} (init : 1 ≤ m 0)
    (step : ∀ n, 4 * m n ≤ 3 * m (n+1)) : ∀ n, least n ≤ m n
  | 0 => init
  | n+1 => by
    have a := necessary init step n
    have b := step n
    rw [least]
    omega

theorem least_width (n : ℕ) :
    least 0 = 1 ∧ 0 < least n ∧ least n ≤ least (n+1) ∧
    least (n+1) ≤ 4 * least n ∧ 4 * least n ≤ 3 * least (n+1) := by
  have pos : 0 < least n := by
    induction n with
    | zero => decide
    | succ n ih => rw [least]; omega
  refine ⟨rfl,pos,?_⟩
  rw [least]
  omega

theorem no_strict_horizon (n : ℕ) : 4^n ≤ 3^n * least n := by
  induction n with
  | zero => decide
  | succ n ih =>
    rw [pow_succ, pow_succ, Nat.mul_assoc]
    calc
      _ ≤ (3^n * least n) * 4 := Nat.mul_le_mul_right 4 ih
      _ = 3^n * (4 * least n) := by ring
      _ ≤ _ := Nat.mul_le_mul_left _ (least_width n).2.2.2.2

/-- Tight one-time bound, without having to preserve earlier digits. -/
def block (n : ℕ) := (4^n + 3^n - 1) / 3^n

theorem block_le (n w : ℕ) : block n ≤ w ↔ 4^n ≤ 3^n * w := by
  have hp : 0 < (3:ℕ)^n := by positivity
  rw [block, ← Nat.lt_succ_iff, Nat.div_lt_iff_lt_mul hp, Nat.succ_mul, Nat.mul_comm w]
  omega

theorem block_width (n : ℕ) :
    block 0 = 1 ∧ 0 < block n ∧ block n ≤ block (n+1) ∧
    block (n+1) ≤ 4 * block n ∧ 4^n ≤ 3^n * block n := by
  have good (j : ℕ) := (block_le j (block j)).mp le_rfl
  have h := good n
  have g := good (n+1)
  rw [pow_succ, pow_succ] at g
  have hn : 0 < 4^n := by positivity
  refine ⟨rfl,?_,(block_le _ _).mpr ?_,(block_le _ _).mpr ?_,h⟩
  · by_contra! e
    rw [Nat.eq_zero_of_le_zero e, Nat.mul_zero] at h
    omega
  · rw [mul_right_comm (3^n)] at g
    omega
  · rw [pow_succ, pow_succ]
    nlinarith [Nat.zero_le (3^n * block n)]

theorem strict_prefix_gap : block 2 = 2 ∧ least 2 = 3 ∧
    ¬ ∃ m : ℕ → ℕ, 1 ≤ m 0 ∧ (∀ n, 4*m n ≤ 3*m (n+1)) ∧ m 2 ≤ block 2 := by
  refine ⟨by decide, by decide, ?_⟩
  rintro ⟨m,h,s,b⟩
  exact (by decide : ¬ least 2 ≤ block 2) ((necessary h s 2).trans b)

abbrev Digit := Fin 4
abbrev Output := List ℕ × ℕ

/-- Newest digit at the head. The capacity schedule w is fixed in advance. -/
def write (w : ℕ → ℕ) : List Digit → Output
  | [] => ([],0)
  | x :: xs =>
    let prev := write w xs
    let v := 4*prev.2 + x.val
    let t := w (xs.length+1)
    (v / t :: prev.1,v % t)

theorem read_unique (w : ℕ → ℕ) : Function.Injective (write w) := by
  have size (xs : List Digit) : (write w xs).1.length = xs.length := by
    induction xs with
    | nil => rfl
    | cons x xs ih => simp [write,ih]
  intro xs ys
  induction xs generalizing ys with
  | nil =>
    cases ys with
    | nil => exact fun _ => rfl
    | cons y ys => simp [write]
  | cons x xs ih =>
    cases ys with
    | nil => simp [write]
    | cons y ys =>
      intro hh
      have len : xs.length = ys.length := by
        have he := congrArg (fun p : Output => p.1.length) hh
        simpa only [size, List.length_cons, Nat.succ.injEq] using he
      simp only [write, len, Prod.mk.injEq, List.cons.injEq] at hh
      obtain ⟨⟨hd,ht⟩,hr⟩ := hh
      have h : 4*(write w xs).2 + x.val = 4*(write w ys).2 + y.val := by
        let t := w (ys.length+1)
        exact (Nat.div_add_mod (4*(write w xs).2 + x.val) t).symm.trans
          ((congrArg₂ (fun a b => t*a+b) hd hr).trans
            (Nat.div_add_mod (4*(write w ys).2 + y.val) t))
      have hx : x = y := Fin.ext (by omega)
      have hs : (write w xs).2 = (write w ys).2 := by omega
      exact congrArg₂ List.cons hx (ih (Prod.ext ht hs))

theorem within (w : ℕ → ℕ) (b : ℕ) (init : w 0 = 1) (positive : ∀ n, 0 < w n)
    (capacity : ∀ n, 4*w n ≤ b*w (n+1)) (xs : List Digit) :
    (write w xs).2 < w xs.length ∧ ∀ d ∈ (write w xs).1, d < b := by
  induction xs with
  | nil => simp [write,init]
  | cons x xs ih =>
    simp only [write, List.length_cons, List.forall_mem_cons]
    refine ⟨Nat.mod_lt _ (positive _), (Nat.div_lt_iff_lt_mul (positive _)).mpr ?_, ih.2⟩
    exact lt_of_lt_of_le (by have := ih.1; omega) (capacity xs.length)

/-- Each auxiliary value is actually reachable with exactly the same visible tape. -/
theorem zero_tape (w : ℕ → ℕ) (init : w 0 = 1) (growth : ∀ n, w (n+1) ≤ 4*w n)
    (n s : ℕ) (hs : s < w n) :
    ∃ xs : List Digit, xs.length = n ∧ write w xs = (List.replicate n 0,s) := by
  induction n generalizing s with
  | zero =>
    rw [init] at hs
    have : s = 0 := by omega
    exact ⟨[],rfl,by simp [write,this]⟩
  | succ n ih =>
    obtain ⟨xs,hl,he⟩ := ih (s/4) (by have := growth n; omega)
    refine ⟨⟨s%4,by omega⟩ :: xs,by simp [hl],?_⟩
    have recov : 4*(s/4) + s%4 = s := by omega
    simp only [write,he,hl,recov,Nat.div_eq_of_lt hs,Nat.mod_eq_of_lt hs,List.replicate_succ]

def instrument (w : ℕ → ℕ) : VerificationProtocol where
  State := List Digit
  Record := Output
  Line := Bool
  Catalogue := Bool
  stateDecidableEq := inferInstance
  record := write w
  compare := fun l _ x y => if l then decide (x ≠ y) else decide (y ≠ x)

theorem verified_print (w : ℕ → ℕ) : KillingTest (instrument w) where
  prediction_violation := by
    change ∃ x y : List Digit, x ≠ y
    exact ⟨[],[0],by decide⟩
  two_witnesses := ⟨true,false,by simp⟩
  runnable := ⟨false⟩
  verdict := by
    change ∀ (l _ : Bool) (x y : List Digit),
      (if l then decide (write w x ≠ write w y) else decide (write w y ≠ write w x)) =
      decide (x ≠ y)
    intro l _ x y
    cases l <;> simp [Ne,(read_unique w).eq_iff,eq_comm]

theorem ternary :
    VerificationContract (instrument least) ∧
    (∀ xs, (write least xs).2 < least xs.length ∧ ∀ d ∈ (write least xs).1, d < 3) ∧
    (∀ n s, s < least n → ∃ xs : List Digit, xs.length = n ∧
      write least xs = (List.replicate n 0,s)) ∧ ∀ n, 4^n ≤ 3^n * least n :=
  ⟨(verified_print _).toContract,
    within least 3 rfl (fun n => (least_width n).2.1) (fun n => (least_width n).2.2.2.2),
    zero_tape least rfl (fun n => (least_width n).2.2.2.1), no_strict_horizon⟩

theorem four_required :
    VerificationContract (instrument block) ∧
    (∀ xs, (write block xs).2 < block xs.length ∧ ∀ d ∈ (write block xs).1, d < 4) ∧
    (∀ n s, s < block n → ∃ xs : List Digit, xs.length = n ∧
      write block xs = (List.replicate n 0,s)) ∧
    (∀ n, 4^n ≤ 3^n * block n) ∧ block 2 < least 2 :=
  ⟨(verified_print _).toContract,
    within block 4 rfl (fun n => (block_width n).2.1)
      (fun n => Nat.mul_le_mul_left _ (block_width n).2.2.1),
    zero_tape block rfl (fun n => (block_width n).2.2.2.1),
    fun n => (block_width n).2.2.2.2, by decide⟩

end Prefix


namespace Marks

/-- A physical mark and a free message are different projections of the same runs.
If the mark admits four values at most, one-way recovery of the required profile
from the mark alone suffices for a fixed relabeling, and is also necessary. -/
theorem same_runs {W B : Type} [Fintype B] (small : Fintype.card B ≤ 4)
    (profile code : W → Fin 4) (mark : W → B)
    (full : Function.Surjective profile) (decode : Fin 4 → Fin 4)
    (good : ∀ w, decode (code w) = profile w) :
    (∀ u v, mark u = mark v → profile u = profile v) ↔
      ∃ e : Fin 4 ≃ B, ∀ w, e (code w) = mark w := by
  constructor
  · intro h
    obtain ⟨read,ok⟩ := (read_iff mark profile).mpr h
    have rc : Function.Surjective read := by
      intro p
      obtain ⟨w,rfl⟩ := full p
      exact ⟨mark w,ok w⟩
    have dc : Function.Surjective decode := by
      intro p
      obtain ⟨w,rfl⟩ := full p
      exact ⟨code w,good w⟩
    have rb := (Fintype.bijective_iff_surjective_and_card read).mpr
      ⟨rc,le_antisymm (by simpa using small) (Fintype.card_le_of_surjective read rc)⟩
    have db := (Fintype.bijective_iff_surjective_and_card decode).mpr ⟨dc,rfl⟩
    let e := Equiv.ofBijective read rb
    refine ⟨(Equiv.ofBijective decode db).trans e.symm,fun w => ?_⟩
    change e.symm (decode (code w)) = mark w
    exact e.symm_apply_eq.mpr ((good w).trans (ok w).symm)
  · rintro ⟨e,he⟩ u v eq
    rw [← good,← good]
    exact congrArg decode (e.injective ((he u).trans (eq.trans (he v).symm)))

/-- Every tiling with t ≥ r tiles carries exactly the same number of periodic
bit assignments. The bound on t is essential for reading the complete seed. -/
def periodic (r t : ℕ) :=
  {f : Fin t → Bool // ∀ i j : Fin t, i.val % r = j.val % r → f i = f j}

def periodicEquiv (r t : ℕ) (hr : 0 < r) (ht : r ≤ t) :
    (Fin r → Bool) ≃ periodic r t where
  toFun u := ⟨fun i => u ⟨i.val % r, Nat.mod_lt _ hr⟩,
    fun i j h => congrArg u (Fin.ext h)⟩
  invFun f := fun j => f.1 (Fin.castLE ht j)
  left_inv u := by
    funext j
    exact congrArg u (Fin.ext (Nat.mod_eq_of_lt j.isLt))
  right_inv f := by
    apply Subtype.ext
    funext j
    apply f.2
    exact Nat.mod_mod _ _

theorem count (r t : ℕ) (hr : 0 < r) (ht : r ≤ t) :
    Nat.card (periodic r t) = 2^r := by
  rw [Nat.card_congr (periodicEquiv r t hr ht).symm, Nat.card_eq_fintype_card]
  simp

/-- The two equal leaves and the smaller positive leaf distinguish precisely
four proper event masses. This does not count the labels of either tile. -/
theorem four_profile (a b : ℕ) (hb : 0 < b) (h : b < a) :
    good (values a a b) ∧ (values a a b).card = 4 := by
  have h4 : (values a a b).card = 4 := by
    have rep : values a a b = {a,b,a+a,a+b} := by
      ext x
      simp only [values,Finset.mem_insert,Finset.mem_singleton]
      tauto
    rw [rep]
    iterate 3
      rw [Finset.card_insert_of_notMem (by simp only [Finset.mem_insert,Finset.mem_singleton]; omega)]
    rfl
  exact ⟨good_of_card (by omega),h4⟩

theorem fewer_marks :
    good (values 3 3 2) ∧ (values 3 3 2).card > 3 * 1 ∧
    ¬ ∃ f : Fin 4 → Bool, Function.Injective f := by
  obtain ⟨ok,h⟩ := four_profile 3 2 (by decide) (by decide)
  refine ⟨ok, by omega, ?_⟩
  rintro ⟨f,hf⟩
  have := Fintype.card_le_of_injective f hf
  simp at this

end Marks


namespace Turn

/-- An edge carries the signed increment for the fixed question, including its
old condition. No probability distribution or ordering of edges is supplied. -/
inductive Route {V : Type} (E : V → V → ℤ → Prop) : V → V → ℤ → Prop
  | rest (x : V) : Route E x x 0
  | edge {x y : V} {d : ℤ} : E x y d → Route E x y d
  | join {x y z : V} {a b : ℤ} : Route E x y a → Route E y z b → Route E x z (a+b)

theorem telescope {V : Type} {E : V → V → ℤ → Prop} (f : V → ℤ)
    (edge : ∀ x y d, E x y d → d = f y - f x) {x y : V} {d : ℤ} (p : Route E x y d) :
    d = f y - f x := by
  induction p with
  | rest => omega
  | edge h => exact edge _ _ _ h
  | join _ _ h g => omega

theorem closed_iff {V : Type} (E : V → V → ℤ → Prop) (r : V)
    (toState : ∀ x, ∃ a, Route E r x a) (fromState : ∀ x, ∃ b, Route E x r b) :
    (∀ d, Route E r r d → d = 0) ↔
    ∃ f : V → ℤ, ∀ x y d, E x y d → d = f y - f x := by
  constructor
  · intro zero
    choose f hf using toState
    refine ⟨f,fun x y d e => ?_⟩
    obtain ⟨b,hb⟩ := fromState y
    have one := zero _ ((hf y).join hb)
    have two := zero _ (((hf x).join (.edge e)).join hb)
    omega
  · rintro ⟨f,h⟩ d p
    have := telescope f h p
    omega

theorem stationary {V X : Type} [Fintype X] (src dst : X → V) (weight : X → ℝ)
    (keep : ∀ g : V → ℝ, ∑ e, weight e * g (dst e) = ∑ e, weight e * g (src e))
    (f : V → ℤ) (d : X → ℤ) (grad : ∀ e, d e = f (dst e) - f (src e)) :
    ∑ e, weight e * (d e : ℝ) = 0 := by
  simp_rw [grad, Int.cast_sub, mul_sub]
  rw [Finset.sum_sub_distrib,keep (fun v => (f v : ℝ)),sub_self]

/-- Complete legal transitions, parsed into atoms of one or two cells. -/
inductive Atom
  | h | l | splitL | joinHH
  deriving DecidableEq

def undo : Atom → Atom
  | .h => .h
  | .l => .l
  | .splitL => .joinHH
  | .joinHH => .splitL

def source : Atom → List Bool
  | .h => [true]
  | .l | .splitL => [false]
  | .joinHH => [true,true]

theorem reverse_tick : Function.Involutive (List.map undo) := by
  intro xs
  have hu : undo ∘ undo = id := by funext a; cases a <;> rfl
  simp [List.map_map,hu]

def steps : ℕ → List (List Atom)
  | 0 => [[]]
  | 1 => [[.h]]
  | n+2 =>
    (steps (n+1)).map (Atom.h :: ·) ++
    (steps n).map (Atom.l :: ·) ++
    (steps n).map (Atom.splitL :: ·) ++
    (steps n).map (Atom.joinHH :: ·)

def Z : ℕ → ℕ
  | 0 => 1
  | 1 => 1
  | n+2 => Z (n+1) + 3*Z n

theorem number : ∀ n, (steps n).length = Z n
  | 0 => rfl
  | 1 => rfl
  | n+2 => by
    simp only [steps,List.length_append,List.length_map,number (n+1),number n]
    rw [Z]
    omega

theorem pos : ∀ n, 0 < Z n
  | 0 => by decide
  | 1 => by decide
  | n+2 => by
    have h := pos (n+1)
    rw [Z]
    omega

def leaves (xs : List Atom) : Fin 3 :=
  match xs.flatMap source with
  | false :: _ => 0
  | true :: true :: _ => 1
  | _ => 2

def count (n : ℕ) (leaf : Fin 3) :=
  ((steps n).filter (fun w => decide (leaves w = leaf))).length

def flux (n : ℕ) (a : Atom) :=
  ((steps n).filter (fun w => decide (w.head? = some a))).length

theorem five :
    (steps 5).length = 40 ∧
    flux 5 .splitL = 7 ∧ flux 5 .joinHH = 7 ∧
    count 5 0 = 14 ∧ count 5 1 = 18 ∧ count 5 2 = 8 ∧
    good (values (count 5 0) (count 5 1) (count 5 2)) ∧
    count 5 0 ≠ count 5 1 := by
  exact ⟨by decide,by decide,by decide,by decide,by decide,by decide,
    good_of_card (by decide),by decide⟩

/-- Coefficients for a given source prefix. The second component allows
the last H of the prefix to be paired with the first H of the suffix. -/
def addH (w : ℕ × ℕ) := (w.1 + w.2,w.1)
def addL (w : ℕ × ℕ) := (2*w.1,0)
def mass (w : ℕ × ℕ) (n : ℕ) := w.1 * Z (n+1) + w.2 * Z n

theorem difference (w : ℕ × ℕ) (n : ℕ) :
    mass (addH (addH w)) n = mass (addL w) n +
      w.2 * Z (n+1) + (w.1+w.2) * Z n := by
  simp only [mass,addH,addL]
  ring

theorem strict (w : ℕ × ℕ) (hw : 0 < w.1) (n : ℕ) :
    mass (addL w) n < mass (addH (addH w)) n := by
  have h := Nat.mul_pos (show 0 < w.1 + w.2 by omega) (pos n)
  rw [difference]
  omega

theorem limit_gap (t a b : ℝ) (ht : 0 < t) (ha : 0 < a) (hb : 0 ≤ b) :
    0 < t^2 * (b + t*(a+b))/(a + t*b) := by positivity

/-- The two orders after fixing all other outcomes imply symmetry and
the Fibonacci relation. No normalization or independence is assumed. -/
theorem two_orders (hh hl lh ll : ℝ) :
    lh+ll = hh ∧ hl+ll = hh ↔ hl = lh ∧ hh = hl+ll := by
  constructor <;> rintro ⟨h,g⟩ <;> constructor <;> linarith

def completion (a b : ℕ) : ℕ → ℕ
  | 0 => b
  | 1 => a
  | j+2 => completion a b (j+1) + completion a b j

theorem fib_form (a b n : ℕ) :
    completion a b (n+1) = Nat.fib (n+1) * a + Nat.fib n * b := by
  induction n using Nat.twoStepInduction with
  | zero => simp [completion]
  | one => simp [completion]
  | more n h g =>
    change completion a b (n+1+2) = _
    rw [completion,g,h]
    change Nat.fib (n+2)*a + Nat.fib (n+1)*b + (Nat.fib (n+1)*a + Nat.fib n*b) =
      Nat.fib (n+1+2)*a + Nat.fib (n+2)*b
    rw [Nat.fib_add_two (n := n+1),Nat.fib_add_two (n := n)]
    ring

end Turn


namespace Reset

/-- The first bit says H. The second is still stored even if the leaf is L. -/
def delta (x : PairBits) : ℤ := if x.1 then (if x.2 then 1 else 0) else -1
def score (xs : List PairBits) : ℤ := (xs.map delta).sum

theorem add (x y : List PairBits) : score (x ++ y) = score x + score y := by
  simp [score]

/-- One returning control state, all four inputs available. All old bits
are recorded; the two checks read from opposite ends. -/
def apparatus : VerificationProtocol where
  State := List PairBits
  Record := Unit × List PairBits
  Line := Bool
  Catalogue := Bool
  stateDecidableEq := inferInstance
  record := fun x => ((),x)
  compare := fun l _ x y => if l then decide (x.2 ≠ y.2)
    else decide (x.2.reverse ≠ y.2.reverse)

theorem recorded : KillingTest apparatus where
  prediction_violation := by
    change ∃ x y : List PairBits, x ≠ y
    exact ⟨[],[(true,true)],by decide⟩
  two_witnesses := ⟨true,false,by simp⟩
  runnable := ⟨false⟩
  verdict := by
    change ∀ (l _ : Bool) (x y : List PairBits),
      (if l then decide (x ≠ y) else decide (x.reverse ≠ y.reverse)) = decide (x ≠ y)
    intro l _ x y
    cases l <;> simp

theorem counter :
    VerificationContract apparatus ∧
    (∀ xs : List PairBits, (show Unit × List PairBits from apparatus.record xs).1 = ()) ∧
    (∀ xs : List PairBits, (show Unit × List PairBits from apparatus.record xs).2 = xs) ∧
    ¬ ∃ f : Unit → ℤ, ∀ x : PairBits, delta x = f () - f () := by
  refine ⟨recorded.toContract,fun _ => rfl,fun _ => rfl,?_⟩
  rintro ⟨f,h⟩
  have := h (true,true)
  simp [delta] at this

/-- No extra delimiter survives. The decoder sees the entire concatenated
tape, which may carry arbitrarily much other information. -/
theorem unmarked_iff (closed : List PairBits → Prop)
    (join : ∀ x y, closed x → closed y → closed (x ++ y)) :
    (∃ check : List PairBits → Bool, ∀ x y, closed x → closed y →
        check (x ++ y) = decide (score x = score y)) ↔
      ∀ x, closed x → score x = 0 := by
  constructor
  · rintro ⟨check,ok⟩ x hx
    have h2 := join x x hx hx
    have h3 := join x (x ++ x) hx h2
    have a := ok (x ++ x) (x ++ x) h2 h2
    have b := ok x (x ++ (x ++ x)) hx h3
    rw [List.append_assoc] at a
    have same := a.symm.trans b
    simp [add] at same
    omega
  · intro zero
    exact ⟨fun _ => true,fun x y hx hy => by simp [zero x hx,zero y hy]⟩

/-- Comparing two closed blocks at equal duration leaves a possible
common linear drift. T n d means a clock interval n with signed score d. -/
def EqualTime (T : ℕ → ℤ → Prop) : Prop :=
  ∀ n a b, T n a → T n b → a = b

theorem common_rate (T : ℕ → ℤ → Prop)
    (repeatable : ∀ n a k, T n a → T (k*n) ((k:ℕ)*a))
    (same : EqualTime T) {n m : ℕ} {a b : ℤ} (ha : T n a) (hb : T m b) :
    (m:ℤ)*a = (n:ℤ)*b := by
  apply same (m*n) _ _ (repeatable n a m ha)
  rw [Nat.mul_comm]
  exact repeatable m b n hb

theorem integer_rate (T : ℕ → ℤ → Prop)
    (repeatable : ∀ n a k, T n a → T (k*n) ((k:ℕ)*a))
    (same : EqualTime T) {n m : ℕ} {a b u v : ℤ} (ha : T n a) (hb : T m b)
    (bezout : u*(n:ℤ)+v*(m:ℤ) = 1) :
    ∃ r : ℤ, ∀ t d, T t d → d = (t:ℤ)*r := by
  refine ⟨u*a+v*b,fun t d hd => ?_⟩
  have f := common_rate T repeatable same hd ha
  have g := common_rate T repeatable same hd hb
  calc
    d = (u*n+v*m)*d := by rw [bezout,one_mul]
    _ = u*((n:ℤ)*d)+v*((m:ℤ)*d) := by ring
    _ = _ := by rw [f,g]; ring

theorem no_integer_drift (T : ℕ → ℤ → Prop)
    (rate : ∃ r : ℤ, ∀ t d, T t d → d = (t:ℤ)*r)
    {n : ℕ} {a : ℤ} (ha : T n a) (small : |a| < (n:ℤ)) :
    ∀ t d, T t d → d = 0 := by
  obtain ⟨r,h⟩ := rate
  rw [h n a ha,abs_mul,abs_of_nonneg (Int.natCast_nonneg n)] at small
  have hz : r = 0 := by
    by_contra hn
    have e : (1:ℤ) ≤ |r| := by have := abs_pos.mpr hn; omega
    have := mul_le_mul_of_nonneg_left e (Int.natCast_nonneg n)
    linarith
  intro t d hd
  rw [h t d hd,hz,mul_zero]

/-- z(A,B) is the oriented signed count with H fixed on A and L on B.
The index type omits the two tested positions. The split relation already
absorbs the parity change on the H child. -/
theorem mixed {I : Type} [DecidableEq I] (z : Finset I → Finset I → ℤ)
    (start : ∀ a, 0 ≤ z a ∅)
    (split : ∀ a b i, Disjoint a b → i ∉ a → i ∉ b →
      z a (insert i b) = z a b + z (insert i a) b)
    (b a : Finset I) (sep : Disjoint a b) :
    0 ≤ z a ∅ ∧ z a ∅ ≤ z a b := by
  refine ⟨start a,?_⟩
  induction b using Finset.induction_on generalizing a with
  | empty => exact le_rfl
  | @insert i b hi ih =>
    rw [Finset.disjoint_insert_right] at sep
    have h1 := ih a sep.2
    have h2 := ih (insert i a) (by simp [Finset.disjoint_insert_left,hi,sep.2])
    rw [split a b i sep.2 sep.1 hi]
    linarith [start (insert i a)]

/-- All-L restrictions halve the available mass at every new position. -/
theorem halving {I : Type} [DecidableEq I] (w : Finset I → ℤ)
    (step : ∀ b i, i ∉ b → 2*w (insert i b) ≤ w b)
    (b : Finset I) : 2^b.card * w b ≤ w ∅ := by
  induction b using Finset.induction_on with
  | empty => simp
  | @insert i b hi ih =>
    rw [Finset.card_insert_of_notMem hi,pow_succ,mul_assoc]
    exact le_trans (mul_le_mul_of_nonneg_left (step b i hi) (by positivity)) ih

theorem defect_bound {I : Type} [DecidableEq I]
    (z : Finset I → Finset I → ℤ) (w : Finset I → ℤ)
    (start : ∀ a, 0 ≤ z a ∅)
    (split : ∀ a b i, Disjoint a b → i ∉ a → i ∉ b →
      z a (insert i b) = z a b + z (insert i a) b)
    (step : ∀ b i, i ∉ b → 2*w (insert i b) ≤ w b)
    (b a : Finset I) (sep : Disjoint a b) (dom : z a b ≤ w b) :
    2^b.card * |z a ∅| ≤ w ∅ := by
  have h := mixed z start split b a sep
  rw [abs_of_nonneg h.1]
  exact le_trans (mul_le_mul_of_nonneg_left (h.2.trans dom) (by positivity)) (halving w step b)

/-- A finite family with strict inequalities and unit imbalance at every
allowed H-only context. Its perturbation changes sign on each fresh H. -/
theorem unit_defect (a b e : ℤ) :
    (a+b-e) + (b+e) - (a+2*b-e) = e := by ring

end Reset


namespace Sign

/-- Actual input to each primitive comparison is the label of one of five
internally enumerated addresses. Both readers use the inequality bit. -/
def label (mode : Bool) (i : Fin 5) : ℕ :=
  if mode then i.val % 3 else min i.val 2

def hits (mode : Bool) : ℕ :=
  (Finset.univ.filter (fun u : Fin 5 × Fin 5 => label mode u.1 ≠ label mode u.2)).card

theorem primitive : hits true = 16 ∧ hits false = 14 ∧
    good (Finset.range 3) ∧
    (∀ l c (i j : ↥(Finset.range 3)),
      (protocol (Finset.range 3)).compare l c i.val j.val = decide (i ≠ j)) := by
  have h : 1 < (Finset.range 3).card := by decide
  exact ⟨by decide, by decide,good_of_card h,(verified h).verdict⟩

def eventMass (a b c : ℕ) (e : Mask) : ℕ :=
  (if e.1 then a else 0) + (if e.2.1 then b else 0) + (if e.2.2 then c else 0)

theorem same_tests :
    (∀ e f, eventMass 225 256 144 e = eventMass 225 256 144 f ↔
      eventMass 275 196 154 e = eventMass 275 196 154 f) ∧
    (225 : ℕ) < 256 ∧ (196 : ℕ) < 275 ∧
    good (values 225 256 144) ∧ good (values 275 196 154) := by
  refine ⟨?_,by decide,by decide,good_of_card (by decide),good_of_card (by decide)⟩
  rintro ⟨a,b,c⟩ ⟨d,e,f⟩
  cases a <;> cases b <;> cases c <;> cases d <;> cases e <;> cases f <;> decide

theorem persists (m : ℤ) (hm : 0 < m) :
    0 < (256-225 : ℤ) * m ∧ (196-275 : ℤ) * m < 0 := by omega

/-- Signed perturbation at H-only conditions, then at arbitrary mixed events.
The first marginal and total mass remain unchanged. -/
def change (e : ℕ → ℤ) : ℕ → ℤ
  | 0 => 0
  | 1 => 0
  | a+2 => 2^a * e a + change e a - change e (a+1)

def mixed (e : ℕ → ℤ) (a : ℕ) : ℕ → ℤ
  | 0 => change e a
  | b+1 => mixed e a b - mixed e (a+1) b

theorem signed_at (e : ℕ → ℤ) (a : ℕ) :
    mixed e (a+2) 0 - mixed e a 1 = 2^a * e a := by
  simp only [mixed,change]
  ring

theorem change_bound (e : ℕ → ℤ) (he : ∀ j, |e j| ≤ 1) (a : ℕ) :
    |change e a| ≤ 2^a := by
  induction a using Nat.twoStepInduction with
  | zero => simp [change]
  | one => simp [change]
  | more a h g =>
    rw [change]
    have bound : |(2:ℤ)^a * e a| ≤ 2^a := by
      rw [abs_mul,abs_of_nonneg (by positivity : (0:ℤ) ≤ 2^a)]
      simpa using mul_le_mul_of_nonneg_left (he a) (by positivity : (0:ℤ) ≤ 2^a)
    simp only [pow_succ] at g ⊢
    rw [abs_le] at h g bound ⊢
    constructor <;> linarith

theorem mixed_bound (e : ℕ → ℤ) (he : ∀ j, |e j| ≤ 1) (a b : ℕ) :
    |mixed e a b| ≤ 2^a * 3^b := by
  induction b generalizing a with
  | zero => simpa [mixed] using change_bound e he a
  | succ b ih =>
    rw [mixed]
    have h := ih a
    have g := ih (a+1)
    rw [abs_le] at h g ⊢
    rw [pow_succ] at g
    rw [pow_succ]
    constructor <;> linarith

/-- A zero cannot be created by subsequently restricting any number of L's.
At depth a the scaled perturbation is odd, the next depth is even. -/
theorem parity (e : ℕ → ℤ) (odd : ∀ j, ∃ v : ℤ, e j = 2*v+1) (a b : ℕ) :
    ∃ v : ℤ, mixed e (a+2) b - mixed e a (b+1) = 2^a * (2*v+1) := by
  induction b generalizing a with
  | zero =>
    obtain ⟨v,h⟩ := odd a
    exact ⟨v, by rw [signed_at,h]⟩
  | succ b ih =>
    obtain ⟨u,h⟩ := ih a
    obtain ⟨v,g⟩ := ih (a+1)
    refine ⟨u-2*v-1,?_⟩
    calc
      _ = (mixed e (a+2) b - mixed e a (b+1)) -
          (mixed e (a+1+2) b - mixed e (a+1) (b+1)) := by
            rw [mixed, mixed.eq_2 e a (b+1)]
            ring
      _ = _ := by rw [h,g,pow_succ]; ring

/-- The following algebraic steps concern limiting moments of a single
consistent family. No exchangeability assumption occurs in these lemmas. -/
theorem moment_obstruction {p a b c d : ℝ} (hp : 0 < p)
    (ab : a*b ≤ 0) (bc : b*c ≤ 0) (cd : c*d ≤ 0)
    (f : p*a ≤ b) (g : p*b ≤ c) (h : p*c ≤ d) :
    a ≤ 0 ∧ b = 0 ∧ c = 0 := by
  have b0 : b ≤ 0 := by
    by_contra! hb
    exact (not_lt_of_ge bc) (mul_pos hb (lt_of_lt_of_le (mul_pos hp hb) g))
  have a0 : a ≤ 0 := by
    by_contra! ha
    exact (not_lt_of_ge b0) (lt_of_lt_of_le (mul_pos hp ha) f)
  have b1 : 0 ≤ b := by
    by_contra! hb
    have ha : a < 0 := by
      by_contra! he
      exact (not_lt_of_ge (le_trans (mul_nonneg hp.le he) f)) hb
    exact (not_lt_of_ge ab) (mul_pos_of_neg_of_neg ha hb)
  have c0 : c ≤ 0 := by
    by_contra! hc
    exact (not_lt_of_ge cd) (mul_pos hc (lt_of_lt_of_le (mul_pos hp hc) h))
  exact ⟨a0,le_antisymm b0 b1,le_antisymm c0 (le_trans (mul_nonneg hp.le b1) g)⟩

theorem concentration {p t : ℝ} (hp : 0 < p) (hp2 : p+p^2=1) (ht : 0 ≤ t) :
    t*(t-p)^2 ≤ t*(t-p)*(t^2+t-1) := by
  have f : t^2+t-1 = (t-p)*(1+t+p) := by nlinarith
  rw [f]
  nlinarith [show 0 ≤ t*(t-p)^2*(t+p) by positivity]

theorem conditional_zero {p d : ℝ} (hp : 0 < p) (h : d * (p*d) ≤ 0) : d = 0 := by
  by_contra he
  exact (not_lt_of_ge h) (by nlinarith [mul_pos hp (sq_pos_of_ne_zero he)])

theorem residual {a p : ℝ} (ha : 0 < a) (ha1 : a < 1)
    (hp : 0 < p) :
    (1-a)*p^2*(1-p) < (1-a)*p^2 ∧ (1-a)*p^2 < a+(1-a)*p^2 := by
  have h : 0 < (1-a)*p^2 := by positivity
  constructor <;> nlinarith [mul_pos h hp]

end Sign


namespace Repeat

abbrev Address := (Bool × Bool) × (Bool × Bool)

def count (f : Bool → Bool → Bool) (x : Address) : ℕ :=
  (f x.1.1 x.1.2).toNat + (f x.2.1 x.2.2).toNat

def freq (f : Bool → Bool → Bool) (k : ℕ) : ℕ :=
  (Finset.univ.filter (fun x : Address => count f x = k)).card

/-- The only primitive calls are on the two records from the original
contract. Free enumeration is an implementation, not a consequence of M1. -/
theorem nested {P : VerificationProtocol} (V : VerificationContract P) :
    ∃ r : Bool → P.Record, Function.Injective r ∧
      ∀ l c, let f := fun i j => P.compare l c (r i) (r j)
             freq f 0 = 4 ∧ freq f 1 = 8 ∧ freq f 2 = 4 ∧
             16^2 - (freq f 0 ^ 2 + freq f 1 ^ 2 + freq f 2 ^ 2) = 160 := by
  obtain ⟨r,hr,h⟩ := four_calls V
  refine ⟨r,hr,fun l c => ?_⟩
  have f : (fun i j => P.compare l c (r i) (r j)) = xor := funext fun i => funext (h l c i)
  rw [f]
  decide

theorem persistent :
    good (Finset.range 3) ∧ good (branches 5 3) ∧
    (branches 5 3).card = 6 ∧
    (∀ n : ℕ, 0 < ((5:ℚ)/8)^n * (((5:ℚ)/8)^2 - 3/8)) := by
  refine ⟨good_of_card (by decide),good_of_card (by decide),by decide,fun n => ?_⟩
  exact mul_pos (by positivity) (by norm_num)

end Repeat


end D0.EventMemory.Scope
#print axioms D0.EventMemory.Scope.verification_does_not_force_four
#print axioms D0.EventMemory.Scope.pair_data_insufficient
#print axioms D0.EventMemory.Scope.child_injective
#print axioms D0.EventMemory.Scope.no_balance_iff_injective
#print axioms D0.EventMemory.Scope.two_bits_fail
#print axioms D0.EventMemory.Scope.copy_refresh
#print axioms D0.EventMemory.Scope.or_never_half
#print axioms D0.EventMemory.Scope.switch_iff
#print axioms D0.EventMemory.Scope.switch_counterexample
#print axioms D0.EventMemory.Scope.closed_exchange
#print axioms D0.EventMemory.Scope.excess_destinations
#print axioms D0.EventMemory.Scope.local_regrouping
#print axioms D0.EventMemory.Scope.mismatch
#print axioms D0.EventMemory.Scope.late_choice
#print axioms D0.EventMemory.Scope.full_when_internal
#print axioms D0.EventMemory.Scope.parity_receipt
#print axioms D0.EventMemory.Scope.block_capacity
#print axioms D0.EventMemory.Scope.block_overlap
#print axioms D0.EventMemory.Scope.overlap_strict
#print axioms D0.EventMemory.Scope.refusal_capacity
#print axioms D0.EventMemory.Scope.possible_coverage
#print axioms D0.EventMemory.Scope.reused_archive
#print axioms D0.EventMemory.Scope.first_return_code
#print axioms D0.EventMemory.Scope.reset_bound
#print axioms D0.EventMemory.Scope.unpack_delay_exact
#print axioms D0.EventMemory.Scope.verified_no_return
#print axioms D0.EventMemory.Scope.strict_three
#print axioms D0.EventMemory.Scope.balanced_return
#print axioms D0.EventMemory.Scope.common_past
#print axioms D0.EventMemory.Scope.incoming_limit
#print axioms D0.EventMemory.Scope.Tape.trace_injective
#print axioms D0.EventMemory.Scope.Tape.no_local_reader
#print axioms D0.EventMemory.Scope.Tape.actual_last_input
#print axioms D0.EventMemory.Scope.Tape.variant
#print axioms D0.EventMemory.Scope.tape_count
#print axioms D0.EventMemory.Scope.tape_bound
#print axioms D0.EventMemory.Scope.four_calls
#print axioms D0.EventMemory.Scope.Cut.three_readings
#print axioms D0.EventMemory.Scope.Cut.no_uniform_memory
#print axioms D0.EventMemory.Scope.Cut.exact_capacity
#print axioms D0.EventMemory.Scope.Cut.force_four
#print axioms D0.EventMemory.Scope.Cut.index_eq
#print axioms D0.EventMemory.Scope.Cut.index_range
#print axioms D0.EventMemory.Scope.Cut.five_six
#print axioms D0.EventMemory.Scope.Prefix.cut
#print axioms D0.EventMemory.Scope.Prefix.necessary
#print axioms D0.EventMemory.Scope.Prefix.strict_prefix_gap
#print axioms D0.EventMemory.Scope.Prefix.ternary
#print axioms D0.EventMemory.Scope.Prefix.four_required
#print axioms D0.EventMemory.Scope.Marks.same_runs
#print axioms D0.EventMemory.Scope.Marks.count
#print axioms D0.EventMemory.Scope.Marks.four_profile
#print axioms D0.EventMemory.Scope.Marks.fewer_marks
#print axioms D0.EventMemory.Scope.Turn.closed_iff
#print axioms D0.EventMemory.Scope.Turn.stationary
#print axioms D0.EventMemory.Scope.Turn.reverse_tick
#print axioms D0.EventMemory.Scope.Turn.number
#print axioms D0.EventMemory.Scope.Turn.five
#print axioms D0.EventMemory.Scope.Turn.difference
#print axioms D0.EventMemory.Scope.Turn.strict
#print axioms D0.EventMemory.Scope.Turn.limit_gap
#print axioms D0.EventMemory.Scope.Turn.two_orders
#print axioms D0.EventMemory.Scope.Turn.fib_form
#print axioms D0.EventMemory.Scope.Reset.counter
#print axioms D0.EventMemory.Scope.Reset.unmarked_iff
#print axioms D0.EventMemory.Scope.Reset.common_rate
#print axioms D0.EventMemory.Scope.Reset.integer_rate
#print axioms D0.EventMemory.Scope.Reset.no_integer_drift
#print axioms D0.EventMemory.Scope.Reset.mixed
#print axioms D0.EventMemory.Scope.Reset.halving
#print axioms D0.EventMemory.Scope.Reset.defect_bound
#print axioms D0.EventMemory.Scope.Reset.unit_defect
#print axioms D0.EventMemory.Scope.Sign.primitive
#print axioms D0.EventMemory.Scope.Sign.same_tests
#print axioms D0.EventMemory.Scope.Sign.persists
#print axioms D0.EventMemory.Scope.Sign.signed_at
#print axioms D0.EventMemory.Scope.Sign.change_bound
#print axioms D0.EventMemory.Scope.Sign.mixed_bound
#print axioms D0.EventMemory.Scope.Sign.parity
#print axioms D0.EventMemory.Scope.Sign.moment_obstruction
#print axioms D0.EventMemory.Scope.Sign.concentration
#print axioms D0.EventMemory.Scope.Sign.conditional_zero
#print axioms D0.EventMemory.Scope.Sign.residual
#print axioms D0.EventMemory.Scope.Repeat.nested
#print axioms D0.EventMemory.Scope.Repeat.persistent
