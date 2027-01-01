import D0.Foundation.VerifiabilityNecessity

/-!
These first lemmas concern values of a supplied readout. They do not
construct a process capable of producing or delivering those values. The example uses rational readings at every nonzero spacing.
The identification of the trace with the vacuum equation is a separate
geometric calculation in the research map. No law of issuance is assumed.
-/
namespace D0.Foundation.M1QuadraticReadout

open VerifiabilityNecessity M1ClassAdmissibility

variable {X : Type} [DecidableEq X]

def direct (X : Type) [DecidableEq X] (C : Type) : VerificationProtocol where
  State := X
  Record := X
  Line := Bool
  Catalogue := C
  stateDecidableEq := inferInstance
  record := id
  compare := fun l _ x y => if l then decide (x ≠ y) else decide (y ≠ x)

theorem correct [Nontrivial X] (C : Type) [Nonempty C] :
    VerificationContract (direct X C) := by
  refine ⟨inferInstanceAs (Nontrivial X), inferInstanceAs (Nontrivial Bool),
    inferInstanceAs (Nonempty C), ?_⟩
  change ∀ (l : Bool) (_ : C) (x y : X),
    (if l then decide (x ≠ y) else decide (y ≠ x)) = decide (x ≠ y)
  intro l _ x y
  cases l
  · simp [ne_comm]
  · rfl

/-- The identity readout is sufficient to test any proposed restriction. -/
theorem restriction_iff [Nontrivial X] (law : X → Prop) :
    (∀ (P : VerificationProtocol) (read : P.State → X),
      VerificationContract P →
      (∀ l, M1ClassAdmissible (verificationCatalogueSystem P) l) →
      ∀ s, law (read s)) ↔ ∀ x, law x := by
  constructor
  · intro h
    exact h (direct X Bool) id (correct Bool) (m1_as_verifiability_necessity (correct Bool))
  · exact fun h _ read _ _ s => h (read s)

abbrev Word := ℚ × ℚ × ℚ

/-- The metric reading in the u direction is twice the quadratic profile. -/
def profile (w : Word) (x y : ℚ) : ℚ := w.1*x^2 + w.2.1*x*y + w.2.2*y^2

def traceAt (w : Word) (x y h : ℚ) : ℚ :=
  (profile w (x+h) y + profile w (x-h) y + profile w x (y+h) +
   profile w x (y-h) - 4*profile w x y) / h^2

theorem exact_trace (w : Word) (x y h : ℚ) (hh : h ≠ 0) :
    traceAt w x y h = 2*(w.1 + w.2.2) := by
  unfold traceAt profile
  field_simp
  ring

/-- A quotient preserving the three readings must separate the words. -/
theorem observable (h : ℚ) (hh : h ≠ 0) :
    Function.Injective (fun w => (profile w h 0, profile w 0 h, profile w h h)) := by
  rintro ⟨a,b,d⟩ ⟨a',b',d'⟩ heq
  simp only [Prod.mk.injEq, profile, zero_pow (by decide : 2 ≠ 0), mul_zero,
    zero_mul, zero_add, add_zero] at heq
  obtain ⟨ha, hd, hb⟩ := heq
  have ea := mul_right_cancel₀ (pow_ne_zero 2 hh) ha
  have ed := mul_right_cancel₀ (pow_ne_zero 2 hh) hd
  subst a'
  subst d'
  have eb := mul_right_cancel₀ hh (mul_right_cancel₀ hh
    (add_left_cancel (add_right_cancel hb)))
  rw [eb]

/-- Every rational residual occurs in the same protocol. -/
theorem every_residual (C : Type) [Nonempty C] (r : ℚ) :
    VerificationContract (direct Word C) ∧
    (∀ l, M1ClassAdmissible (verificationCatalogueSystem (direct Word C)) l) ∧
    ∀ x y h : ℚ, h ≠ 0 →
      traceAt (0,4,0) x y h = 0 ∧ traceAt (r/2,4,0) x y h = r := by
  refine ⟨correct C, m1_as_verifiability_necessity (correct C), ?_⟩
  intro x y h hh
  rw [exact_trace _ _ _ _ hh, exact_trace _ _ _ _ hh]
  norm_num
  ring

theorem trace_not_forced :
    ¬ (∀ (P : VerificationProtocol) (read : P.State → Word),
      VerificationContract P →
      (∀ l, M1ClassAdmissible (verificationCatalogueSystem P) l) →
      ∀ s x y h, h ≠ 0 → traceAt (read s) x y h = 0) := by
  intro force
  have hall := (restriction_iff (X := Word)
    (fun w => ∀ x y h, h ≠ 0 → traceAt w x y h = 0)).mp force
  have bad := hall (1,4,0) 0 0 1 one_ne_zero
  norm_num [traceAt, profile] at bad

/-!
When a record is produced by the same process, its use has to survive the
physical delivery. The following implication concerns that extra step.
It does not assume that all possible words can be prepared. For each
tested position it uses only two actual old inputs and one common value
of the supplementary evidence. The value may depend on the position and
the last submission. No decoder or clock is selected by the comparison.
-/

section Delivery

/-- Histories are executions of one preparation, including their actual
choices and private evidence. No closure under splicing them is assumed. -/
def determinedAt {H S : Type} (a : H → Bool) (localState : ℕ → H → S)
    (x : H) (t : ℕ) : Prop :=
  ∀ y, localState t y = localState t x → a y = a x

/-- Localize a real distinction on one history. Even if different histories
finish at different times or the reader later forgets the answer, at the
first decisive step some other admissible history had the same prior state
but had to supply a different incoming observation. -/
theorem first_distinguishing_step {H S U : Type}
    (a : H → Bool) (localState : ℕ → H → S) (incoming : ℕ → H → U)
    (step : ∀ t x y, localState t y = localState t x → incoming t y = incoming t x →
      localState (t+1) y = localState (t+1) x)
    (x : H) (initial : ¬ determinedAt a localState x 0)
    (done : ∃ n, determinedAt a localState x n) :
    ∃ t, determinedAt a localState x (t+1) ∧
      (∀ k ≤ t, ¬ determinedAt a localState x k) ∧
      ∃ y, localState t y = localState t x ∧ a y ≠ a x ∧ incoming t y ≠ incoming t x := by
  classical
  have atFirst := Nat.find_spec done
  obtain ⟨t, ht⟩ := Nat.exists_eq_succ_of_ne_zero (show Nat.find done ≠ 0 from
    fun e => initial (e ▸ atFirst))
  rw [ht] at atFirst
  have prior : ∀ k ≤ t, ¬ determinedAt a localState x k := by
    intro k hk
    exact Nat.find_min done (by omega)
  have no := prior t le_rfl
  unfold determinedAt at no
  push Not at no
  obtain ⟨y, same, diff⟩ := no
  exact ⟨t, atFirst, prior, y, same, diff, fun h => diff (atFirst y (step t x y same h))⟩

variable {Z : Type}

/-- At the first exchange the marked place is active. At the second one
it is active exactly when the mark was not flipped on the turn. -/
def socket (a c m issued : Bool) : Bool × Bool :=
  let afterFirst := (c, a)
  if issued = m then afterFirst.swap else afterFirst

/-- Two alternative old values must remain distinguishable. All additional
evidence available for that decision, including any returning letter,
is represented by Z. This test makes no surjectivity assumption. -/
theorem old_input_survives {c m issued : Bool} (evidence : Bool → Set Z)
    (common : ∃ z, z ∈ evidence false ∧ z ∈ evidence true)
    (answer : Bool → Z → Bool)
    (faithful : ∀ a z, z ∈ evidence a → answer (socket a c m issued).1 z = a) :
    issued = m := by
  by_contra wrong
  obtain ⟨z, ha, hb⟩ := common
  have eq₀ := faithful false z ha
  have eq₁ := faithful true z hb
  simp only [socket, if_neg wrong] at eq₀ eq₁
  exact Bool.false_ne_true (eq₀.symm.trans eq₁)

/-- If the second letter is available, actual inverse routing can matter.
For the same fixed control the two letters recover the old one. -/
theorem two_sockets (a c m issued : Bool) :
    (if issued = m then (socket a c m issued).1 else (socket a c m issued).2) = a := by
  by_cases h : issued = m <;> simp [socket, h]

/-- A position includes its old polarity. The exception set need cover only
positions not tested by both pairs, including all terminal marks. -/
theorem discrepancy_budget {I : Type} [Fintype I] (excluded : Finset I)
    (written mark c : I → Bool) (turn : I → Bool → Bool)
    (extra : I → Bool → Bool → Set Z) (read : I → Bool → Bool → Z → Bool)
    (common : ∀ i ∉ excluded, ∀ s, ∃ z, z ∈ extra i s false ∧ z ∈ extra i s true)
    (faithful : ∀ i ∉ excluded, ∀ s a z, z ∈ extra i s a →
      read i s (socket a (c i) (mark i) (turn i s)).1 z = a) :
    let kept := fun s => (Finset.univ : Finset I).filter (fun i => turn i s = written i)
    (kept false).card ≤ (kept true).card + excluded.card ∧
    (kept true).card ≤ (kept false).card + excluded.card := by
  intro kept
  classical
  have bound (s t : Bool) : (kept s).card ≤ (kept t).card + excluded.card := by
    have sub : kept s ⊆ kept t ∪ excluded := by
      intro i hi
      by_cases h : i ∈ excluded
      · exact Finset.mem_union_right _ h
      have fixed (u : Bool) : turn i u = mark i :=
        old_input_survives (extra i u) (common i h u) (read i u) (faithful i h u)
      apply Finset.mem_union_left
      exact Finset.mem_filter.mpr ⟨Finset.mem_univ i,
        (fixed t).trans ((fixed s).symm.trans (Finset.mem_filter.mp hi).2)⟩
    exact (Finset.card_le_card sub).trans (Finset.card_union_le _ _)
  exact ⟨bound false true, bound true false⟩

end Delivery

end D0.Foundation.M1QuadraticReadout
