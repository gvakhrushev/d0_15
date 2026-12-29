import D0.LeptonClosure.BranchRowMinimalExtension

/- Alternative proof of the actual Boolean proposition. Avoid direct reduction
   of List.permutations by changing to its provably permuted enumeration.
   No use of exhaustive_row_test or branch_row_minimal_extension. -/
open D0.LeptonClosure.BranchRowMinimalExtension
namespace D0Audit

theorem row_without_native :
    ((List.permutations [0,1,2]).filter (fun p => rowCompatible p)).length = 1 := by
  have h := (List.permutations_perm_permutations' ([0,1,2] : List ℕ)).filter
    (fun p => rowCompatible p)
  rw [h.length_eq]
  decide +kernel

theorem row_boolean_rechecked :
    decide (((List.permutations [0,1,2]).filter (fun p => rowCompatible p)).length = 1) = true :=
  decide_eq_true row_without_native

#print axioms row_boolean_rechecked
end D0Audit
