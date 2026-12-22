import Mathlib.Tactic

/-!
# D0-POSTCORE-REPRESENTATION-EXTENSION-NOGO-001 — counts and labels

The two signatures give different grading-even dimensions. Reordering labels
preserves a signature. Invariance of an individual operator under permutations
is stronger. See GradingNeutralCurrentConstruction for this extra constraint.
No anomaly constraints, physical Weyl assignment or spectral-triple axioms
occur in the following count.
-/

namespace D0.Extensions.RepresentationReadoutExtension

/-- Neutral-current channel count for a grading signature `(p,q)` on the 3-dim generation block:
`dim` of the grading-even commutant `= p² + q² + 3` (the `+3` = the three multiplicity-1 standard blocks). -/
def ncCount (p q : ℕ) : ℕ := p * p + q * q + 3

/-- The four possible multiplicity pairs on the 3-dim generation block. -/
def gradingSignatures : List (ℕ × ℕ) := [(3, 0), (2, 1), (1, 2), (0, 3)]

theorem nc_signature_21 : ncCount 2 1 = 8 := by decide
theorem nc_signature_30 : ncCount 3 0 = 12 := by decide
theorem four_admissible_gradings : gradingSignatures.length = 4 := by decide

/-- **The neutral-current count is divergent** across admissible gradings: `8 ≠ 12`. -/
theorem nc_divergent : ncCount 2 1 ≠ ncCount 3 0 := by decide

/-- Two distinct label orders. -/
theorem weyl_role_two_completions : ([0, 1, 2] : List ℕ) ≠ [1, 0, 2] := by decide

/-- Same rank, different counts. The two lists also differ. -/
theorem representation_extension_nogo :
    ncCount 2 1 = 8 ∧ ncCount 3 0 = 12 ∧ ncCount 2 1 ≠ ncCount 3 0 ∧
      ([0, 1, 2] : List ℕ) ≠ [1, 0, 2] :=
  ⟨nc_signature_21, nc_signature_30, nc_divergent, weyl_role_two_completions⟩

end D0.Extensions.RepresentationReadoutExtension
