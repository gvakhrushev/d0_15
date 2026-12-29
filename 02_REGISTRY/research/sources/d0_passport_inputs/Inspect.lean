import AuditedPassport

/-! Type-check the values and the advertised proofs after compiling the observed
file under a fresh module name. No import of the installed D0 bridge. -/
open D0.Bridge.ConstrainedHamiltonianEmbeddingPassport
open Matrix

namespace D0Audit.Passport

theorem values :
    embedding.activeDim = 3 ∧ embedding.auxiliaryDim = 3 ∧
    embedding.constraintCount = 3 ∧ enlargedDim embedding = 6 ∧
    effectiveDim embedding = 3 ∧ d0Side.retainedDim = 3 ∧
    d0Side.archiveDim = 30 ∧ d0Side.identifiesArchiveWithAuxiliary = false ∧
    Jsymp = !![0, 1; -1, 0] ∧ mirror = !![0, 1; 1, 0] := by decide

example : effectiveDim embedding = embedding.activeDim :=
  auxiliary_extension_does_not_add_core_physics
example : mirror * mirror = (1 : Matrix (Fin 2) (Fin 2) Int) :=
  constrained_embedding_preserves_constraint
example : Jsymp * Jsymp = (-1 : Matrix (Fin 2) (Fin 2) Int) :=
  nonreciprocal_active_dynamics_has_formalism_bridge
example : effectiveDim embedding = d0Side.retainedDim ∧
    d0Side.identifiesArchiveWithAuxiliary = false :=
  feshbach_constraint_submanifold_bridge
example : embedding.status = BridgeStatus.passport ∧
    embedding.status ≠ BridgeStatus.coreConfirmation :=
  bridge_is_formalism_not_core_confirmation

/-- The audit shear at t=1, tested against these exact source matrices. -/
def shear : Matrix (Fin 2) (Fin 2) Int := !![1, 1; 0, 1]

theorem witness : shear.transpose * Jsymp * shear = Jsymp ∧
    mirror * shear ≠ shear * mirror ∧
    shear.mulVec ![(1 : Int), 1] = ![2, 1] := by decide

/-- A difference constraint of any offset, including π, can fail at time 1
for the linear Hamiltonian shear. This is an affine chart test. -/
theorem affine_offset (c : ℝ) :
    ∃ q p : ℝ, q - p = c ∧ q + p - p ≠ c := by
  refine ⟨c + 1, 1, by ring, ?_⟩
  linarith

end D0Audit.Passport
