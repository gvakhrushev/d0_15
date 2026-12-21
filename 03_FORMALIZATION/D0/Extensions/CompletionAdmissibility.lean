import D0.Foundation.ObservableCompletionCanonicity

/-! Book 00 §00.16. Take C to be the class of admitted completions
(including all preservation obligations), r the retained record, o
the specified observable. Results concern only records actually realized.
The historical five flags below classify the scope of a submitted argument.
They supply no evidence of admissibility or of separation. -/

namespace D0.Extensions.CompletionAdmissibility

open D0.Foundation D0.Foundation.ObservableCompletionCanonicity

variable {C R O : Type} (r : C → R) (o : C → O)

/-- An answer is forced on each realized record exactly when retaining
that record suffices to determine the observable. -/
theorem forced_on_records_iff :
    (∀ p ∈ Set.range r, ∃ b, M1Forced (CompletionForcesReadout (fun c => r c = p) o) b)
      ↔ o.FactorsThrough r := by
  constructor
  · intro h x y hxy
    obtain ⟨_, hb⟩ := h (r y) ⟨y, rfl⟩
    exact (hb.forced x hxy).trans (hb.forced y rfl).symm
  · rintro h p ⟨x, rfl⟩
    exact ⟨o x, constant_readout_m1_forced _ _ x rfl (fun _ he => h he)⟩

/-- Keeping only realized records removes arbitrary extensions off the image. -/
theorem unique_decoder_iff :
    (∃! d : Set.range r → O, ∀ x, d (Set.rangeFactorization r x) = o x)
      ↔ o.FactorsThrough r := by
  constructor
  · rintro ⟨d, hd, _⟩ x y he
    exact (hd x).symm.trans ((congrArg d (Subtype.ext he)).trans (hd y))
  · intro h
    let d : Set.range r → O := fun p => o (Classical.choose p.property)
    have hd : ∀ x, d (Set.rangeFactorization r x) = o x :=
      fun x => h (Classical.choose_spec (Set.rangeFactorization r x).property)
    refine ⟨d, hd, fun f hf => ?_⟩
    funext p
    obtain ⟨x, rfl⟩ := Set.rangeFactorization_surjective p
    exact (hf x).trans (hd x).symm

/-- One pair suffices. Enumerating the class is unnecessary. -/
theorem failure_iff_separating_pair :
    ¬ o.FactorsThrough r ↔ ∃ x y, r x = r y ∧ o x ≠ o y := by
  unfold Function.FactorsThrough
  simp only [not_forall, exists_prop]

/-- Further forgetting cannot restore a distinction already lost. -/
theorem coarser_record_also_fails {S : Type} (s : C → S)
    (h : s.FactorsThrough r) {x y : C} (hr : r x = r y) (ho : o x ≠ o y) :
    ¬ o.FactorsThrough s :=
  fun hs => ho (hs (h hr))

/-- The five checkable items of a two-completion witness, plus whether item-5a (exhaustion of the WHOLE class)
holds (vs only a scoped universal-property). -/
structure CompletionWitness where
  hasClass : Bool            -- item 1
  twoCompletions : Bool      -- item 2
  observableSeparates : Bool -- item 3
  preservesOwners : Bool     -- item 4
  item5 : Bool               -- item 5 (exhaustion OR universal-property holds, possibly scoped)
  exhaustionWhole : Bool     -- item 5a holds for the ENTIRE admissible class (=> full maximality)

/-- A witness is VALID iff all five items hold. -/
def valid (w : CompletionWitness) : Prop :=
  w.hasClass ∧ w.twoCompletions ∧ w.observableSeparates ∧ w.preservesOwners ∧ w.item5

/-- Decidable validity. -/
def validB (w : CompletionWitness) : Bool :=
  w.hasClass && w.twoCompletions && w.observableSeparates && w.preservesOwners && w.item5

theorem valid_iff_validB (w : CompletionWitness) : valid w ↔ validB w = true := by
  unfold valid validB; simp [Bool.and_eq_true, and_assoc]

/-- **Item 4 is necessary**: a witness failing owner-preservation is invalid. -/
theorem item4_necessary {w : CompletionWitness} (h : w.preservesOwners = false) : ¬ valid w := by
  rw [valid_iff_validB, validB, h]; simp

/-- Item 5 is required for the stronger audit grade by definition. -/
theorem item5_necessary {w : CompletionWitness} (h : w.item5 = false) : ¬ valid w := by
  rw [valid_iff_validB, validB, h]; simp

/-- A test of the flag checker with each input set. -/
def exemplarFull : CompletionWitness := ⟨true, true, true, true, true, true⟩
theorem exemplar_valid : valid exemplarFull := by rw [valid_iff_validB]; rfl

end D0.Extensions.CompletionAdmissibility
