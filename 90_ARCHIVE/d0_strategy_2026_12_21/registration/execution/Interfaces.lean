import D0.Foundation.VerifiabilityNecessity
import D0.Foundation.ProspectiveExecution

namespace D0GRExecution

/-- On the complete clock one can repeat either of the two controls.
If a physical price bound holds for just these two alternatives, even
with a tolerance below one rank step, the weights must agree. -/
theorem execution_repeat {A : Type*} (r : A → ℕ) (B : A → A → ℝ)
    (a b : A) (gap tol : ℝ) (small : tol < gap)
    (step : ∀ i j k l, r i+r j < r k+r l → gap ≤ B i j-B k l)
    (aa : B a b ≤ B a a + tol) (bb : B a b ≤ B b b + tol) : r a = r b := by
  rcases lt_trichotomy (r a) (r b) with h|h|h
  · linarith [step a b b b (by omega)]
  · exact h
  · linarith [step a b a a (by omega)]

end D0GRExecution

open D0.Foundation
open D0.Foundation.M1ClassAdmissibility
open D0.Foundation.VerifiabilityNecessity
open D0.Foundation.EndogenousActionQuantum

namespace D0GRBinding

/-- A family of closures of the same verifier. Either the whole
physical output or a field ratio can be retained in the last slot. -/
def completeOutput (P : VerificationProtocol) {A B : Type}
    (law : A → P.Catalogue → B) : CatalogueSystem where
  Candidate := P.Line × A
  Catalogue := P.Catalogue
  Output := (P.State → P.State → Bool) × B
  eval l c := (verificationLineOutcome P l.1 c, law l.2 c)

/-- No equality between two different physical extensions is entailed
by varying only the catalogue of a fixed extension. -/
theorem binding_class_exact (P : VerificationProtocol) (V : VerificationContract P)
    {A B : Type} (law : A → P.Catalogue → B) (l : P.Line) (a : A) :
    M1ClassAdmissible (completeOutput P law) (l,a) ↔
    ∀ c d, law a c = law a d := by
  constructor
  · intro ok c d
    exact congrArg Prod.snd (ok c d)
  · intro eq c d
    apply Prod.ext
    · exact m1_as_verifiability_necessity V l c d
    · exact eq c d

/-- This is a statement about the operational M1 quantifiers. It does
not grant a physical device or any particular initial state. -/
theorem binding_no_unique_ratio (P : VerificationProtocol) (V : VerificationContract P)
    (l : P.Line) {A : Type} (weights : A → ℕ × ℕ)
    (i j : A) (normal : weights i=(961,961)) (tilted : weights j=(769,961)) :
    let S := completeOutput P (fun a _ => weights a)
    let possible := fun w => ∃ a, M1ClassAdmissible S (l,a) ∧ weights a=w
    ¬ ∃ w, M1Forced possible w := by
  intro S possible
  have good (a : A) : M1ClassAdmissible S (l,a) :=
    (binding_class_exact P V (fun a _ => weights a) l a).mpr (by intros; rfl)
  rintro ⟨w, hw⟩
  have t := hw.unique (961,961) ⟨i,good i,normal⟩
  have u := hw.unique (769,961) ⟨j,good j,tilted⟩
  exact (by decide : (961,961) ≠ ((769,961) : ℕ × ℕ)) (t.trans u.symm)

/-- The old prospective selection premise can be used, but only with
an actual common initial state, both allowed replacements and a price
comparison on those very trajectories. -/
theorem binding_prospective {D : ProspectiveDynamics} (E : ProspectiveExecution D)
    {A : Type} (r : A → ℕ) (run : A → A → List D.Action) (a b : A)
    (chosen : E.chosen=run a b)
    (aa : D.executable E.initial (run a a)) (bb : D.executable E.initial (run b b))
    (ga : E.goal (D.run E.initial (run a a))) (gb : E.goal (D.run E.initial (run b b)))
    (gap : ℝ) (positive : 0 < gap)
    (total : ∀ i j k l, r i+r j < r k+r l →
      gap ≤ D.totalPrice E.initial (run i j) - D.totalPrice E.initial (run k l)) :
    r a = r b := by
  have ha := E.optimal _ aa ga
  have hb := E.optimal _ bb gb
  rw [chosen] at ha hb
  exact D0GRExecution.execution_repeat r (fun i j => D.totalPrice E.initial (run i j))
    a b gap 0 positive total (by simpa) (by simpa)

end D0GRBinding

#print axioms D0GRBinding.binding_class_exact
#print axioms D0GRBinding.binding_no_unique_ratio
#print axioms D0GRBinding.binding_prospective
