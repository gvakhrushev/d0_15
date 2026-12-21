import D0.Extensions.RepresentationReadoutExtension

/-!
# Minimizing the grading count

The class consists of signatures of size three. It contains no ordering
of individual states. Using the count as a physical objective, or
identifying a grading with its negative, requires a separate argument.
-/

namespace D0.Extensions.GradingMinimalCompletion

open D0.Extensions.RepresentationReadoutExtension

theorem grading_axis_exhaustive :
    ∀ p q : ℕ, p + q = 3 ↔ (p, q) ∈ gradingSignatures := by
  intro p q
  simp only [gradingSignatures, List.mem_cons, List.not_mem_nil, or_false, Prod.mk.injEq]
  omega

theorem nc_values : gradingSignatures.map (fun s => ncCount s.1 s.2) = [12,8,8,12] := by
  decide

theorem nc_floor : ∀ s ∈ gradingSignatures, 8 ≤ ncCount s.1 s.2 := by decide

theorem min_attained_iff :
    ∀ s ∈ gradingSignatures, (ncCount s.1 s.2 = 8 ↔ s = (2,1) ∨ s = (1,2)) := by
  decide

theorem minimizers_flip_pair : ((1,2) : ℕ × ℕ) = Prod.swap (2,1) := rfl

theorem saturation_surplus : ncCount 3 0 = 12 ∧ ncCount 0 3 = 12 ∧ 12 - 8 = 4 := by
  decide

theorem grading_minimal_completion_selection :
    (∀ p q : ℕ, p + q = 3 ↔ (p, q) ∈ gradingSignatures) ∧
    (∀ s ∈ gradingSignatures, 8 ≤ ncCount s.1 s.2) ∧
    (∀ s ∈ gradingSignatures, (ncCount s.1 s.2 = 8 ↔ s = (2,1) ∨ s = (1,2))) ∧
    ncCount 2 1 ≠ ncCount 3 0 :=
  ⟨grading_axis_exhaustive, nc_floor, min_attained_iff, nc_divergent⟩

end D0.Extensions.GradingMinimalCompletion
