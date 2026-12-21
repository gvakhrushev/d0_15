import D0.Representation.TypedRepresentationFunctorNoGo

/-!
# What the count determines

Two signatures have the same count exactly when one is the other up
to sign reversal. The terminal signs are computed in the regular
representation. Their interpretation as a grading is a convention.
-/

namespace D0.Representation.CompletionResidualCollapse

open D0.Representation.TypedRepresentationFunctorNoGo
open D0.Representation.TypedRepresentationFunctorClassification
open D0.Extensions.RepresentationReadoutExtension (gradingSignatures)
open D0.UnifiedFiniteCore.Q8Terminal

theorem completion_nc_dichotomy : ∀ c : Completion, c.nc = 12 ∨ c.nc = 8 :=
  residual_minimal_two_classes.2

def flip (c : Completion) : Completion := ⟨c.q, c.p, (Nat.add_comm _ _).trans c.sum_three⟩

theorem nc_flip_invariant (c : Completion) : (flip c).nc = c.nc := by
  unfold Completion.nc ncCount D0.Extensions.RepresentationReadoutExtension.ncCount flip
  exact congrArg (· + 3) (Nat.add_comm _ _)

theorem completion_cases (c : Completion) :
    (c.p, c.q) = (3,0) ∨ (c.p, c.q) = (2,1) ∨
    (c.p, c.q) = (1,2) ∨ (c.p, c.q) = (0,3) := by
  simpa only [gradingSignatures, List.mem_cons, List.not_mem_nil, or_false] using c.admissible

theorem nc_eq_iff_flip_class_sig :
    ∀ a ∈ gradingSignatures, ∀ b ∈ gradingSignatures,
      (ncCount a.1 a.2 = ncCount b.1 b.2 ↔ a = b ∨ a = Prod.swap b) := by decide

theorem nc_eq_iff_flip_class (c d : Completion) :
    c.nc = d.nc ↔ ((c.p, c.q) = (d.p, d.q) ∨ (c.p, c.q) = Prod.swap (d.p, d.q)) :=
  nc_eq_iff_flip_class_sig _ c.admissible _ d.admissible

/-- Count the sectors with negative square average. The choice of which
grading sign they occupy is explicit in each implication. -/
theorem fs_orientation_selects (c : Completion) :
    (c.q = q8FSsignature.2 ↔ (c.p, c.q) = (2,1)) ∧
    (c.p = q8FSsignature.2 ↔ (c.p, c.q) = (1,2)) := by
  have := c.sum_three
  rw [q8FS_is_2_1]
  simp only [Prod.mk.injEq]
  omega

theorem completion_residual_collapse :
    (∀ c : Completion, c.nc = 12 ∨ c.nc = 8) ∧
    (∀ c d : Completion, c.nc = d.nc ↔
       (c.p, c.q) = (d.p, d.q) ∨ (c.p, c.q) = Prod.swap (d.p, d.q)) ∧
    [squareMean E0, squareMean E4, squareMean E3] = [1,-2,3] ∧
    q8FSsignature = (2,1) :=
  ⟨completion_nc_dichotomy, nc_eq_iff_flip_class, terminal_means, q8FS_is_2_1⟩

end D0.Representation.CompletionResidualCollapse
