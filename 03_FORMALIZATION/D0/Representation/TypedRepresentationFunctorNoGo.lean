import D0.Representation.TypedRepresentationFunctorClassification
import D0.Extensions.GradingMinimalCompletion

/-!
# Two readouts on signatures of size three

Only the ordered pair of multiplicities is stored. Two different
invariants remain possible even after the frame has been diagonalized.
An operator-level classification would require a separate representation.
-/

namespace D0.Representation.TypedRepresentationFunctorNoGo

open D0.Representation.TypedRepresentationFunctorClassification
open D0.Extensions.RepresentationReadoutExtension (gradingSignatures)
open D0.Extensions.GradingMinimalCompletion

structure Completion where
  p : ℕ
  q : ℕ
  sum_three : p + q = 3

theorem Completion.admissible (c : Completion) :
    (c.p, c.q) ∈ gradingSignatures :=
  (grading_axis_exhaustive _ _).mp c.sum_three

def Completion.nc (c : Completion) : ℕ := ncCount c.p c.q

def Phi1 : Completion := ⟨3, 0, rfl⟩
def Phi2 : Completion := ⟨2, 1, rfl⟩

theorem typed_underdetermined : Phi1.nc ≠ Phi2.nc := two_signature_classes

theorem residual_necessary : ∃ c d : Completion, c.nc ≠ d.nc :=
  ⟨Phi1, Phi2, typed_underdetermined⟩

theorem residual_sufficient (c d : Completion) (hp : c.p = d.p) (hq : c.q = d.q) :
    c.nc = d.nc := by simp [Completion.nc, hp, hq]

theorem residual_minimal_two_classes :
    ncCount 3 0 ≠ ncCount 2 1 ∧ (∀ c : Completion, c.nc = 12 ∨ c.nc = 8) := by
  refine ⟨two_signature_classes, fun c => ?_⟩
  have h := List.mem_map_of_mem (f := fun s : ℕ × ℕ => ncCount s.1 s.2) c.admissible
  change c.nc ∈ gradingSignatures.map (fun s => ncCount s.1 s.2) at h
  rw [nc_values] at h
  simpa [or_comm, or_left_comm, or_assoc] using h

theorem typed_representation_functor_nogo :
    Phi1.nc = 12 ∧ Phi2.nc = 8 ∧ Phi1.nc ≠ Phi2.nc :=
  ⟨nc_30, nc_21, typed_underdetermined⟩

end D0.Representation.TypedRepresentationFunctorNoGo
