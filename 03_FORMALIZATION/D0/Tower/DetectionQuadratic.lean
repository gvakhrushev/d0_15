import D0.Tower.NoExtension

/-!
# D0-DETECTION-QUADRATIC-001 — the specified detector and its two generators

The two labels belong to the definition of `ComparisonKind`. The quadratic
identities come from `D0.Tower.NoExtension`. They give no independent count
of physical comparisons. In particular the powers remain pairwise distinct
by `D0.Tower.NoExtensionBoundary.degree_two_reduction_does_not_bound_value_count`.

See Book 01 §§01.6 and 01.14 and `04_CERTIFICATES/vp_detection_quadratic_types.py`.
-/

namespace D0.Tower

open D0

/-- The labels of the two comparisons in this model. -/
inductive ComparisonKind
  | membership
  | value
deriving DecidableEq, Fintype

/-- The declared type has two elements. -/
theorem two_comparison_kinds : Fintype.card ComparisonKind = 2 := by decide

/-- The cubic contributes no new linear generator. The historical name
of the lemma refers only to this reduction. -/
theorem no_third_comparison_kind : phi⁻¹ ^ 3 = 2 * phi⁻¹ - 1 := p_cubed_reduces

/-- D0-DETECTION-QUADRATIC-001. Two identities for the chosen weights
together with the size of the specified type. -/
theorem detection_quadratic :
    (phi⁻¹ + phi⁻¹ ^ 2 = 1) ∧
    (Fintype.card ComparisonKind = 2) ∧
    (phi⁻¹ ^ 3 = 2 * phi⁻¹ - 1) :=
  ⟨degree2_closure, two_comparison_kinds, no_third_comparison_kind⟩

end D0.Tower
