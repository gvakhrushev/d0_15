import D0.Algebra.OriginalBookResidueWords
import D0.Algebra.OriginalBookResidueJuliaPairs
import Scratch.Inputs
import Scratch.SavedA

/-! Bounded numerical source-to-saved comparison candidate. Successful
`native_decide` is a native-computation axiom and is not kernel reduction.
No numerical equality, rank or physical selection is claimed before it runs. -/

set_option maxRecDepth 4096
set_option maxHeartbeats 0

namespace D0.Algebra.OriginalEffectRankEquality
open D0.Algebra.OriginalEffectRankInputs
open D0.Algebra.OriginalBookResidueWords
open D0.Algebra.OriginalBookResidueJuliaPairs

/-- Compare the entire packed matrix once, not by 16,384 repeated computations. -/
theorem computed_table_eq_saved :
    computedTable (residueRowPair false) (residueRowPair true) paths coord =
      Vector.ofFn (fun i => Vector.ofFn (D0.Algebra.OriginalEffectRankSavedA.A i)) := by
  native_decide

theorem computed_rows_eq_saved :
    computedRows (residueRowPair false) (residueRowPair true) paths coord =
      D0.Algebra.OriginalEffectRankSavedA.A :=
  computedRows_eq_of_table _ _ paths coord _ computed_table_eq_saved

#print axioms computed_table_eq_saved
#print axioms computed_rows_eq_saved
end D0.Algebra.OriginalEffectRankEquality
