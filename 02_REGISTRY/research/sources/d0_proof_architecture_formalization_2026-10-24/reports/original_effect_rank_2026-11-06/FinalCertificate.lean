import D0.Algebra.OriginalBookEffectSpanCertificate
import Scratch.Equality
import Scratch.SavedFutureMatrixDeterminant

/-! Final conditional assembly candidate. The two native-computation axioms
(equality and saved inverse) must be reported if this file is compiled.
No theorem is claimed before the explicit checks succeed. -/

set_option maxRecDepth 4096
namespace D0.Algebra.OriginalEffectRankFinal

open D0.Algebra.OriginalEffectRankInputs
open D0.Algebra.OriginalEffectRankEquality
open D0.Algebra.OriginalBookEffectSpanCertificate
open D0.Geometry.OriginalBookEffectSpanUpper

theorem saved_matrix_defs_agree :
    D0.Algebra.OriginalEffectRankSavedA.A =
      D0.Algebra.SavedFutureMatrixPacked.A := by
  rfl

theorem original_effect_span_rank_and_even :
    Module.finrank ℂ sourceEffectSpan = 128 ∧ sourceEffectSpan = evenSubmodule := by
  apply source_span_of_packed_certificate paths coord D0.Algebra.SavedFutureMatrixPacked.A
  · rw [← saved_matrix_defs_agree]
    exact computed_table_eq_saved
  · exact D0.Algebra.SavedFutureMatrixPacked.saved_matrix_det_ne_zero

#print axioms original_effect_span_rank_and_even
end D0.Algebra.OriginalEffectRankFinal
