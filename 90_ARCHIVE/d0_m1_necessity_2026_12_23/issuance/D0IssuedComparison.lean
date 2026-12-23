import D0.Foundation.VerifiabilityNecessity

/-! What one compulsory, exact use of a binary record implies at a specified
    handover. Neither the handover nor this use is asserted by M1 alone. -/
namespace D0.TwoQuestions

/-- The only visible letter at the first return is r. The diagonal fixes
    the encoding. No decoder is supplied with the other letter. -/
theorem first_use (r : Bool → Bool → Bool) (read ask : Bool → Bool)
    (live : ask false ≠ ask true) (diagonal : ∀ a, r a a = a)
    (correct : ∀ a c, read (r a c) = ask a) (a c : Bool) : r a c = a := by
  have own (b) : read b = ask b := by simpa only [diagonal] using correct b b
  have eq := (own (r a c)).symm.trans (correct a c)
  generalize r a c = b at *
  cases b <;> cases a <;> simp_all

/-! Timing. An answer is certified only if it is an assertion about the old
    value. A local strategy may stay silent. Include all its settings and
    memory in the context before reducing the visible input to one bit. -/

section Contract
open D0.Foundation.VerifiabilityNecessity

/-- Two occupied records exchange places, then return. On each handover
    compare the actual local record with the requested reference. -/
def handovers (P : VerificationProtocol) (l : P.Line) (k : P.Catalogue)
    (h : P.State × P.State) (ref : P.State) : (P.Record × Bool) × Bool :=
  let there := h.swap
  let back := there.swap
  ((P.record there.1, P.compare l k (P.record there.1) (P.record ref)),
    P.compare l k (P.record back.1) (P.record ref))

/-- Every nontrivial verification contract has this execution. Each line
    uses its own inputs, including when the other copy is changed.
    The other socket can check the old claim even if renewal is refused.
    Neither a choice of catalogue nor one decoder for all physical inputs
    can supply the old comparison at the first slot. -/
theorem contract_and_delay {P : VerificationProtocol} (v : VerificationContract P) :
    (∀ l k h y, (handovers P l k h y).1.2 = decide (h.2 ≠ y) ∧
                (handovers P l k h.swap y).1.2 = decide (h.1 ≠ y) ∧
                (handovers P l k h y).2 = decide (h.1 ≠ y)) ∧
    (∀ (f g : P.Line → P.State × P.State) l k y, f l = g l →
                handovers P l k (f l) y = handovers P l k (g l) y) ∧
    (∀ l k, ¬ ∃ read : (P.Record × Bool) → P.State → Bool,
      ∀ h y, read (handovers P l k h y).1 y = decide (h.1 ≠ y)) := by
  refine ⟨fun l k h y => ⟨v.correct l k _ _, v.correct l k _ _, v.correct l k _ _⟩,
    fun _ _ _ _ _ eq => by rw [eq], ?_⟩
  rintro l k ⟨read, right⟩
  obtain ⟨x, y, diff⟩ := v.state_nontrivial.exists_pair_ne
  have a := right (x, y) y
  have b := right (y, y) y
  simp only [handovers, Prod.swap, diff, ne_eq, not_true_eq_false, decide_false] at a b
  simp_all

end Contract

/-- At either occurrence of the same pass only an exchange of the two
    letters is allowed. The other registers, including the marks, may move.
    Vary just the first input at the second occurrence in separate trials. -/
theorem other_end_iff {Y : Type*} (V : ((Bool × Y) × Bool) → ((Bool × Y) × Bool))
    (pair : ∀ x, ((V x).1.1 = x.1.1 ∧ (V x).2 = x.2) ∨
                 ((V x).1.1 = x.2 ∧ (V x).2 = x.1.1)) :
    (∀ y c, (V ((false,y),c)).2 = (V ((true,y),c)).2) ↔
    ∀ x, (V x).1.1 = x.1.1 := by
  constructor
  · intro independent
    rintro ⟨⟨a,y⟩,c⟩
    have eq : (V ((a,y),c)).2 = (V ((c,y),c)).2 := by
      cases a <;> cases c <;> simp [independent]
    have fixed : (V ((c,y),c)).2 = c := (pair ((c,y),c)).elim And.right And.right
    rcases pair ((a,y),c) with good | ⟨moved,other⟩
    · exact good.1
    · exact moved.trans ((eq.trans fixed).symm.trans other)
  · intro early y c
    have fixed (a : Bool) : (V ((a,y),c)).2 = c := by
      rcases pair ((a,y),c) with good | ⟨moved,other⟩
      · exact good.2
      · exact other.trans ((early _).symm.trans moved)
    exact (fixed false).trans (fixed true).symm

/-- One comparison total replaces all pairwise tests. The weights may
    be the conditional masses within each of the two preparations.
    Every lost letter creates a match at the opposite socket. -/
theorem one_count_iff {Y : Type*} [Fintype Y]
    (V : ((Bool × Y) × Bool) → ((Bool × Y) × Bool))
    (pair : ∀ x, ((V x).1.1 = x.1.1 ∧ (V x).2 = x.2) ∨
                 ((V x).1.1 = x.2 ∧ (V x).2 = x.1.1))
    (w : ((Bool × Y) × Bool) → ℝ) (positive : ∀ x, 0 < w x) :
    (∑ x, if x.1.1 = (V x).2 then w x else 0) ≤
    (∑ x, if x.1.1 = x.2 then w x else 0) ↔
    ∀ y c, (V ((false,y),c)).2 = (V ((true,y),c)).2 := by
  rw [other_end_iff V pair, ← sub_nonpos, ← Finset.sum_sub_distrib]
  have term (x) :
      (if x.1.1 = (V x).2 then w x else 0) - (if x.1.1 = x.2 then w x else 0) =
      if (V x).1.1 = x.1.1 then 0 else w x := by
    rcases pair x with ⟨a,c⟩ | ⟨a,c⟩
    · simp [a,c]
    · by_cases h : x.1.1 = x.2
      · simp [a,c,h]
      · simp [a,c,h,Ne.symm h]
  simp_rw [term]
  have nn (x) (_ : x ∈ Finset.univ) :
      (0:ℝ) ≤ if (V x).1.1 = x.1.1 then 0 else w x := by
    split
    · exact le_rfl
    · exact (positive x).le
  constructor
  · intro bound x
    have z := (Finset.sum_eq_zero_iff_of_nonneg nn).mp
      (le_antisymm bound (Finset.sum_nonneg nn)) x (Finset.mem_univ _)
    by_contra bad
    exact (positive x).ne' (by simpa only [if_neg bad] using z)
  · intro keep
    simp [keep]

open D0.Foundation.VerifiabilityNecessity

/-- A record witnessed by successful preparations only. The success
    predicate is fixed before choosing the test or its encoding. -/
def usableOn (ok : Bool → Prop) (s : Bool → Bool) : Prop :=
  ∃ P : VerificationProtocol, VerificationContract P ∧
    ∃ (prepare : P.State → Bool) (code : Bool → P.Record),
      ∀ u, ok (prepare u) ∧ P.record u = code (s (prepare u))

theorem usableOn_iff (ok : Bool → Prop) (s : Bool → Bool) :
    usableOn ok s ↔ (∀ c, ok c) ∧ s false ≠ s true := by
  constructor
  · rintro ⟨P, verified, prep, code, factors⟩
    obtain ⟨x,y,different⟩ := verified.state_nontrivial.exists_pair_ne
    have sep : s (prep x) ≠ s (prep y) := by
      intro eq
      apply different
      apply record_injective verified
      rw [(factors x).2, (factors y).2, eq]
    have hx := (factors x).1
    have hy := (factors y).1
    generalize prep x = u at hx sep
    generalize prep y = v at hy sep
    cases u <;> cases v <;> simp_all [Bool.forall_bool, ne_comm]
  · rintro ⟨success,distinct⟩
    refine ⟨canonicalProtocol, canonicalProtocol_verifiable, id,
      fun b => decide (b = s true), fun b => ⟨success _, ?_⟩⟩
    change b = decide (s b = s true)
    cases b <;> simp [distinct]

def usable := usableOn (fun _ => True)

theorem usable_iff (s : Bool → Bool) : usable s ↔ s false ≠ s true := by
  simp [usable, usableOn_iff]

/-- Fix the data u seen without the second output. Each implementation
    can produce both completions. The verifier confirms the rest of the
    old word from u, including the fact of issue. This forces a separate
    binary record in each implementation. A single old-word comparison
    at one completion calibrates that record across implementations. -/
theorem occupied_word {I X U : Type*} (V : I → X × Bool → U × Bool)
    (ok : I → X × Bool → Prop) (x : X) (u : U) (s c : Bool)
    (covers : ∀ i b, ∃ t, V i t = (u,b))
    (old : ∀ i t, (V i t).1 = u → ok i t ∧ t.1 = x) :
    (∀ i, usableOn (fun d => ok i (x,d) ∧ (V i (x,d)).1 = u)
      (fun d => (V i (x,d)).2)) ∧
    ((∀ i t, V i t = (u,s) → t.2 = c) ↔
      ∀ i d, (V i (x,d)).2 = s ↔ d = c) := by
  have lift (i b) : ∃ d, ok i (x,d) ∧ V i (x,d) = (u,b) := by
    obtain ⟨⟨a,d⟩, h⟩ := covers i b
    obtain ⟨yes, eq⟩ := old i (a,d) (congrArg Prod.fst h)
    change a = x at eq
    subst a
    exact ⟨d, yes, h⟩
  have both (i) : usableOn (fun d => ok i (x,d) ∧ (V i (x,d)).1 = u)
      (fun d => (V i (x,d)).2) := by
    obtain ⟨a, ha, fa⟩ := lift i false
    obtain ⟨b, hb, fb⟩ := lift i true
    rw [usableOn_iff]
    cases a <;> cases b <;> simp_all [Bool.forall_bool]
  refine ⟨both, ?_, ?_⟩
  · intro exactAt i d
    have same := ((usableOn_iff ..).mp (both i)).1 d
    refine ⟨fun h => exactAt i (x,d) (Prod.ext same.2 h), ?_⟩
    rintro rfl
    obtain ⟨a, _, ha⟩ := lift i s
    have ad : a = d := exactAt i (x,a) ha
    subst a
    exact congrArg Prod.snd ha
  · rintro read i ⟨a,d⟩ h
    have eq : a = x := (old i _ (congrArg Prod.fst h)).2
    subst a
    exact (read i d).mp (congrArg Prod.snd h)

/-- Only the first holder is tested. The equal input fixes the other
    signal, so one unequal input is decisive. No detector on S is assumed. -/
theorem unequal_iff (a : Bool) (out : Bool → Bool × Bool)
    (pair : ∀ c, out c = (a,c) ∨ out c = (c,a)) :
    (out (!a)).1 = a ↔ usable (fun c => (out c).2) := by
  have diag : out a = (a,a) := (pair a).elim id id
  rw [usable_iff]
  rcases pair (!a) with keep | swap <;> cases a <;> simp_all

/-- A faithful first answer on successful inputs leaves exactly one
    issue: can BOTH preparations succeed with this fixed old context? -/
theorem issued_iff (a : Bool) (out : Bool → Bool × Bool)
    (pair : ∀ c, out c = (a,c) ∨ out c = (c,a))
    (ok : Bool → Prop) (old : ∀ c, ok c → (out c).1 = a) :
    usableOn ok (fun c => (out c).2) ↔ ∀ c, ok c := by
  rw [usableOn_iff]
  exact ⟨And.left, fun all =>
    ⟨all, (usable_iff _).mp ((unequal_iff a out pair).mp (old _ (all _)))⟩⟩

/-- An actual dependence forces a constant record for the second holder
    with the first input fixed. This is a statement about one socket. -/
theorem independent_iff_usable {Y : Type*} (V : ((Bool × Y) × Bool) → ((Bool × Y) × Bool))
    (pair : ∀ x, ((V x).1.1 = x.1.1 ∧ (V x).2 = x.2) ∨
                 ((V x).1.1 = x.2 ∧ (V x).2 = x.1.1)) :
    (∀ y c, (V ((false,y),c)).2 = (V ((true,y),c)).2) ↔
    ∀ a y, usable (fun c => (V ((a,y),c)).2) := by
  have diag (a y) : (V ((a,y),a)).2 = a := (pair ((a,y),a)).elim And.right And.right
  simp only [usable_iff]
  constructor
  · intro h a y
    cases a <;> simp only [h y false, h y true, diag] <;>
      have d := h y false <;> rw [diag] at d <;> simp [← d]
  · intro h y c
    have l := h false y
    have r := h true y
    rw [diag] at l r
    cases c <;> rw [diag] <;> simp_all

/-- One conclusive old answer on one visible letter suffices. Working on
    this type makes the reverse trial a legal first trial with the SAME
    certificate. It need not actually be run. No finite or measure assumption. -/
theorem one_hit {Y : Type*} (V : ((Bool × Y) × Bool) → ((Bool × Y) × Bool))
    (pair : ∀ x, ((V x).1.1 = x.1.1 ∧ (V x).2 = x.2) ∨
                 ((V x).1.1 = x.2 ∧ (V x).2 = x.1.1))
    (back : Function.Involutive V) (a : Bool) (cert : Bool → Prop)
    (hit : ∃ x, cert (V x).1.1)
    (sound : ∀ x, cert (V x).1.1 → x.1.1 = a) :
    (∀ x, (V x).1.1 = x.1.1) ∧
    ∀ y, usableOn (fun c => cert (V ((a,y),c)).1.1)
      (fun c => (V ((a,y),c)).2) := by
  obtain ⟨w, yes⟩ := hit
  let q := (V w).1.1
  have diag : (V ((q,w.1.2),q)).1.1 = q :=
    (pair ((q,w.1.2),q)).elim And.left And.left
  have qa : q = a := sound ((q,w.1.2),q) (by rw [diag]; exact yes)
  have live : cert a := qa ▸ (show cert q from yes)
  have only (x) (e : (V x).1.1 = a) : x.1.1 = a := sound x (e.symm ▸ live)
  have keep (x) : (V x).1.1 = x.1.1 := by
    have same : (V x).1.1 = a ↔ x.1.1 = a :=
      ⟨only x, fun h => only (V x) (by rw [back x]; exact h)⟩
    have binary : ∀ u r b : Bool, (r = u ↔ b = u) → r = b := by decide
    exact binary a _ _ same
  refine ⟨keep, fun y => ?_⟩
  have ok (c) : cert (V ((a,y),c)).1.1 := by rw [keep]; exact live
  exact (usableOn_iff ..).mpr ⟨ok, (usable_iff _).mp
    (((independent_iff_usable V pair).mp ((other_end_iff V pair).mpr keep)) a y)⟩

/-- At this successful handover can all the other outputs, together with
    retained evidence e, settle q? Pull back the sole alternative by the
    very same operation. No constancy of the auxiliary registers is needed. -/
theorem without_second_iff {Y E Z : Type*} (V : Y × Bool → Y × Bool)
    (back : Function.Involutive V) (ok : Y × Bool → Prop)
    (e : Y × Bool → E) (q : Y × Bool → Z) (x : Y × Bool) (hx : ok x) :
    let z := V ((V x).1, !(V x).2)
    (∃ b, ∀ t, ok t → e t = e x → (V t).1 = (V x).1 → q t = b) ↔
      (ok z → e z = e x → q z = q x) := by
  dsimp only
  constructor
  · rintro ⟨b,h⟩ hz he
    exact (h _ hz he (by rw [back])).trans (h x hx rfl rfl).symm
  · intro h
    refine ⟨q x, fun t ht he same => ?_⟩
    have two : ∀ u v : Bool, u = v ∨ u = !v := by decide
    rcases two (V t).2 (V x).2 with equal | other
    · exact congrArg q (back.injective (Prod.ext same equal))
    · have t_eq : t = V ((V x).1, !(V x).2) :=
        back.injective (by rw [back]; exact Prod.ext same other)
      subst t
      exact h ht he

/-- Compare two actual results of one test. No reference verdict, inverse,
    choice of input labels or further run is needed for this comparison.
    Refusal counts if it is one of the reported results. -/
theorem compare_second {Z : Type*} (q : Bool → Bool → Z)
    (rename : ∀ a b, q (!a) (!b) = q a b)
    (live : ∃ a b c d, q a b ≠ q c d) (r s u v : Bool) :
    s = v ↔ (r = u ↔ q r s = q u v) := by
  have diag : q true true = q false false := rename false false
  have cross : q true false = q false true := rename false true
  have distinct : q false false ≠ q false true := by
    intro flat
    have all (a b : Bool) : q a b = q false true := by
      cases a <;> cases b <;> simp only [diag, cross, flat]
    obtain ⟨a, b, c, d, diff⟩ := live
    exact diff ((all a b).trans (all c d).symm)
  cases r <;> cases s <;> cases u <;> cases v <;>
    simp [diag, cross, distinct, Ne.symm distinct]

/-- A verdict can include refusal. At fixed context it need only survive
    a simultaneous renaming and have two distinct values somewhere.
    The test need not be specified as equality in advance. -/
theorem unmarked_iff {Y E Z : Type*}
    (V : ((Bool × Y) × Bool) → ((Bool × Y) × Bool))
    (back : Function.Involutive V) (legal : (Bool × Y) × Bool → Prop)
    (e : (Bool × Y) × Bool → E) (q : Bool → Bool → Z)
    (rename : ∀ a b, q (!a) (!b) = q a b)
    (live : ∃ a b c d, q a b ≠ q c d)
    (x : (Bool × Y) × Bool) (hx : legal x) :
    let z := V ((V x).1, !(V x).2)
    (∃ b, ∀ t, legal t → e t = e x → (V t).1 = (V x).1 →
      q (V t).1.1 (V t).2 = b) ↔ ¬(legal z ∧ e z = e x) := by
  have rule := without_second_iff V back legal e (fun t => q (V t).1.1 (V t).2) x hx
  dsimp only at rule ⊢
  rw [rule, back]
  refine ⟨fun h a => ?_, fun h a b => (h ⟨a, b⟩).elim⟩
  have same := (compare_second q rename live (V x).1.1 (!(V x).2) (V x).1.1 (V x).2).mpr
    (iff_of_true rfl (h a.1 a.2))
  exact Bool.not_ne_self _ same

/-- A refusal must be detectable too. Fix everything the verifier sees
    except S. Both second letters occur on successful inputs iff the opposite output
    is possible and success follows from the remaining evidence alone.
    Only the first letter is required to be correct on successful inputs. -/
theorem confirm_iff_both {Y E : Type*}
    (V : ((Bool × Y) × Bool) → ((Bool × Y) × Bool))
    (pair : ∀ x, ((V x).1.1 = x.1.1 ∧ (V x).2 = x.2) ∨
                 ((V x).1.1 = x.2 ∧ (V x).2 = x.1.1))
    (back : Function.Involutive V) (legal : (Bool × Y) × Bool → Prop)
    (e : (Bool × Y) × Bool → E) (issued : (Bool × Y) × Bool → Bool)
    (first : ∀ t, legal t → issued t = true → (V t).1.1 = t.1.1)
    (x : (Bool × Y) × Bool) (hx : legal x) (yes : issued x = true) :
    let z := V ((V x).1, !(V x).2)
    (legal z ∧ e z = e x ∧
      ∃ b, ∀ t, legal t → e t = e x → (V t).1 = (V x).1 → issued t = b) ↔
    ∃ t, legal t ∧ issued t = true ∧ e t = e x ∧ (V t).1 = (V x).1 ∧
      t.1.1 = x.1.1 ∧ t.2 ≠ x.2 := by
  have kept (t) (ht : legal t) (ok : issued t = true) : (V t).2 = t.2 := by
    rcases pair t with h | h
    · exact h.2
    · exact h.2.trans ((first t ht ok).symm.trans h.1)
  have criterion := without_second_iff V back legal e issued x hx
  dsimp only at criterion ⊢
  rw [criterion]
  constructor
  · rintro ⟨hz, he, sound⟩
    have ok := (sound hz he).trans yes
    refine ⟨_, hz, ok, he, by rw [back], ?_, ?_⟩
    · rw [← first _ hz ok, back, first _ hx yes]
    · rw [← kept _ hz ok, back, ← kept _ hx yes]
      exact Bool.not_ne_self _
  · rintro ⟨t, ht, ok, he, same, _, diff⟩
    rw [← kept t ht ok, ← kept x hx yes] at diff
    have flip : ∀ a b : Bool, a ≠ b → a = !b := by decide
    have eq : V ((V x).1, !(V x).2) = t :=
      back.injective (by rw [back]; exact Prod.ext same.symm (flip _ _ diff).symm)
    rw [eq]
    exact ⟨ht, he, fun _ _ => ok.trans yes.symm⟩

/-- One common possible future transcript per pair suffices. The transcript
    may be different for every pair. The reader is not required to speak
    at the cut. -/
theorem before_renewal {H V T : Type*} (visible : H → V) (old : H → Bool)
    (possible : H → T → Prop) (read : V → T → Bool)
    (correct : ∀ h t, possible h t → read (visible h) t = old h)
    (overlap : ∀ h k, visible h = visible k → ∃ t, possible h t ∧ possible k t)
    (h k : H) (same : visible h = visible k) : old h = old k := by
  obtain ⟨t, ht, kt⟩ := overlap h k same
  rw [← correct h t ht, ← correct k t kt, same]

/-- If the bit varies at one old value it takes BOTH available signals.
    Therefore the opposite old value cannot be certified even once.
    'can' includes launch and the support of any private random choices. -/
theorem one_certificate {A : Type*} (signal : Bool → A → Bool)
    (can : Bool → Bool → Prop)
    (sound : ∀ m a v, can (signal m a) v → m = v)
    (m : Bool) (opposite : ∃ q, can q (!m)) (a b : A) :
    signal m a = signal m b := by
  obtain ⟨q, cert⟩ := opposite
  have avoid (x : A) : signal m x ≠ q := by
    intro eq
    have bad := sound m x (!m) (eq.symm ▸ cert)
    cases m <;> simp at bad
  have left := avoid a
  have right := avoid b
  cases q <;> simp_all

/-- At the old socket the two diagonal offers anchor the encoding.
    No repeat duty on the off-diagonal inputs is assumed. -/
theorem old_at_first_return (r : Bool → Bool → Bool)
    (diagonal : ∀ a, r a a = a) (can : Bool → Bool → Prop)
    (sound : ∀ a c v, can (r a c) v → a = v)
    (witness : ∀ v, ∃ q, can q v) (a c : Bool) : r a c = a :=
  (one_certificate r can sound a (witness (!a)) c a).trans (diagonal a)

#print axioms contract_and_delay
#print axioms other_end_iff
#print axioms one_count_iff
#print axioms usableOn_iff
#print axioms unequal_iff
#print axioms issued_iff
#print axioms usable_iff
#print axioms independent_iff_usable
#print axioms one_hit
#print axioms without_second_iff
#print axioms compare_second
#print axioms unmarked_iff
#print axioms occupied_word
#print axioms confirm_iff_both
#print axioms before_renewal
#print axioms one_certificate
#print axioms old_at_first_return
#print axioms first_use
end D0.TwoQuestions
