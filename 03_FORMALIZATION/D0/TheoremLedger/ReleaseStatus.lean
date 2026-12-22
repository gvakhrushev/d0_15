import D0.TheoremLedger.ClaimMap

/-!
These checks read named rows of the generated map. They test metadata only.
CheckClaimReferences.lean resolves declarations. Applying their statements
requires the actual hypotheses.
-/

namespace D0

def hasReleaseRow (id : String) (status : ClaimStatus) : Bool :=
  claimMap.any (fun row => row.claimId == id && decide (row.status = status))

def releaseHasM1Claims : Prop :=
  ["D0-FOUND-001", "D0-PHI-HURWITZ-001", "D0-PHASE-UNFOLD-002"].all
    (fun id => hasReleaseRow id .leanCoreProved) = true

theorem release_m1_claims_present : releaseHasM1Claims := by
  unfold releaseHasM1Claims
  decide

def LeanCoreReleaseCandidate : Prop :=
  claimMap ≠ [] ∧ releaseHasM1Claims

theorem lean_core_release_candidate : LeanCoreReleaseCandidate :=
  ⟨claimMap_nonempty, release_m1_claims_present⟩

def BridgeAssumptionsExplicit : Prop :=
  ["D0-RG-001", "D0-SMOOTH-001"].all
    (fun id => hasReleaseRow id .leanBridgeAssumptionsExplicit) = true

theorem lean_bridge_assumptions_explicit : BridgeAssumptionsExplicit := by
  unfold BridgeAssumptionsExplicit
  decide

end D0
