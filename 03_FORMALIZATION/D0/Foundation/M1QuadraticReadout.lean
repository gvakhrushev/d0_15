import D0.Foundation.VerifiabilityNecessity

/-!
A restriction on record contents cannot follow from correct comparison
alone. The example uses rational readings at every nonzero spacing.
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

end D0.Foundation.M1QuadraticReadout
