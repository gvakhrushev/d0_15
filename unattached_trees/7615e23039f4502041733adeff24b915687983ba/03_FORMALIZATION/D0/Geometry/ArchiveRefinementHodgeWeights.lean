import Mathlib.Data.Real.Basic
import D0.Core.FiniteTypes
import D0.Core.DyadABCD
import D0.Geometry.ArchiveCubicalCochainCarrier
import D0.Geometry.Archive1DCochainRefinement

namespace D0.Geometry

open D0

/-!
# D0.Geometry.ArchiveRefinementHodgeWeights

Owner: `D0-ARCHIVE-REFINEMENT-HODGE-WEIGHTS-001`.

The intended application says the refinement maps force the complete
16-component Hodge mass metric:
  W_S = B_Sᵀ B_S = ⨂_{r ∉ S} M
since directions along S have B_1ᵀ B_1 = I.

Pointwise formula on grid nodes:
  W_S(x) = ∏_{r ∉ S} m(x_r)
where m(0) = 2, m(j) = 1 for j ≠ 0.

Exact trace invariants on coarse cycle of size L = 2:
  - 0-forms (S = ∅):      trace(W_∅) = 3⁴ = 81
  - 1-forms (|S| = 1):     trace(W_1) = 3³ = 27
  - 2-forms (|S| = 2):     trace(W_2) = 3² = 9
  - 3-forms (|S| = 3):     trace(W_3) = 3¹ = 3
  - 4-forms (S = Role):    trace(W_4) = 3⁰ = 1.

This module does not define the refinement maps `B_S` or mass matrices `W_S`,
and does not derive uniqueness from a refinement. Its Lean content is the
prescribed scalar degree formula and the resulting finite arithmetic only.
-/

/-- Prescribed scalar trace formula for each form degree k at L = 2. -/
def hodgeGramTraceDegree (k : ℕ) : ℕ :=
  3 ^ (4 - k)

theorem hodge_gram_trace_0 : hodgeGramTraceDegree 0 = 81 := rfl
theorem hodge_gram_trace_1 : hodgeGramTraceDegree 1 = 27 := rfl
theorem hodge_gram_trace_2 : hodgeGramTraceDegree 2 = 9 := rfl
theorem hodge_gram_trace_3 : hodgeGramTraceDegree 3 = 3 := rfl
theorem hodge_gram_trace_4 : hodgeGramTraceDegree 4 = 1 := rfl

/-- Total sum of Gram traces across all 16 cell sectors at L = 2:
∑_{k=0}⁴ \binom{4}{k} 3^{4-k} = (3 + 1)⁴ = 4⁴ = 256. -/
def totalHodgeGramTraceSum : ℕ :=
  1 * 81 + 4 * 27 + 6 * 9 + 4 * 3 + 1 * 1

theorem total_hodge_gram_trace_sum_eq : totalHodgeGramTraceSum = 256 := rfl

/-- The recorded degree-weighted scalar trace sum is 256. This is an
arithmetic consequence of the displayed formula, not a derivation of the
refinement-forced Hodge metric. -/
theorem hodge_mass_trace_sum : totalHodgeGramTraceSum = 256 :=
  total_hodge_gram_trace_sum_eq

/-- **D0-ARCHIVE-REFINEMENT-HODGE-WEIGHTS-001 (Owner, scalar scope)**:
Collects the endpoint degree values, arithmetic total, and role count. The
claimed derivation from refinement maps remains open. -/
theorem archive_refinement_hodge_weights_owner :
    (hodgeGramTraceDegree 0 = 81) ∧
    (hodgeGramTraceDegree 4 = 1) ∧
    (totalHodgeGramTraceSum = 256) ∧
    (Fintype.card Role = 4) :=
  ⟨rfl, rfl, hodge_mass_trace_sum, card_role⟩

end D0.Geometry
