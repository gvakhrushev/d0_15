import D0.Extensions.RawCommutantWedderburn
import D0.Extensions.RepresentationReadoutExtension
import D0.Representation.CompatibleInvolutionClassification

/-!
# D0-GRADING-NEUTRAL-CURRENT-001 — rank and permutation invariance

Changing basis preserves the count but need not fix the grading itself.
The final statement tests simultaneous permutation invariance of the
operator at fixed degree frame, an extra condition on the three axes.
-/

namespace D0.Extensions.GradingNeutralCurrentConstruction

open D0.Extensions.RawCommutantWedderburn D0.Extensions.RepresentationReadoutExtension

/-- The grading lives on the derived `M₃` block (dim `9 = 3²`, from the diagonal-class count). -/
theorem grading_on_derived_M3 : blockDims.head! = diagonalClasses ^ 2 ∧ diagonalClasses = 3 :=
  ⟨M3_block_from_diagonal, diagonal_classes_three⟩

/-- The rank allows two values of the count. -/
theorem grading_neutral_current_G2 :
    ncCount 2 1 = 8 ∧ ncCount 3 0 = 12 ∧ ncCount 2 1 ≠ ncCount 3 0 ∧ blockDims.head! = 9 :=
  ⟨nc_signature_21, nc_signature_30, nc_divergent, by decide⟩

open D0.Representation.CompatibleInvolutionClassification
open D0.Representation.TypedRepresentationFunctor

/-- Commuting with the simple degree operator forces diagonality.
Fixing the grading under all coordinate permutations then forces equal signs. -/
theorem permutation_fixed_compatible_count (X : M3) (h : CompatibleInvolution X)
    (fixed : ∀ (σ : Equiv.Perm (Fin 3)) (i j : Fin 3), X (σ i) (σ j) = X i j) :
    (X = (1 : M3) ∨ X = -(1 : M3)) ∧ ncReadout X = 12 := by
  have diag (i : Fin 3) : X i i = X 0 0 := by
    simpa using fixed (Equiv.swap 0 i) 0 0
  have off := degree_commutant_diagonal X h.1
  have form : X = X 0 0 • (1 : M3) := by
    ext i j
    by_cases hij : i = j
    · subst j; simp [diag i]
    · simp [hij, off i j hij]
  have scalar : X = (1 : M3) ∨ X = -(1 : M3) := by
    rcases (compatible_diagonal_signs X h).1 with h0 | h0
    · left; simpa [h0] using form
    · right; simpa [h0] using form
  refine ⟨scalar, ?_⟩
  rcases scalar with rfl | rfl <;> decide

end D0.Extensions.GradingNeutralCurrentConstruction
