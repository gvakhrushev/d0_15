import D0.SelfReading.RawSceneGraph
import D0.Extensions.RepresentationReadoutExtension
import D0.Extensions.ExtensionMinimality
import Mathlib.Tactic

/-!
# D0-RAW-CANONICAL-SELF-READING-FUNCTOR-001 — finite comparisons

The conjunction below uses two graph counts, two different grading counts
and the size of a declared relation. The label S3 is historical. Functoriality,
naturality and uniqueness up to equivalence are separate requirements.
-/

namespace D0.SelfReading.RawCanonicalSelfReadingFunctor

open D0.SelfReading.RawSceneGraph

/-- Graph counts, grading comparison and recorded edge count. -/
theorem raw_self_reading_terminal_S3 :
    (commutantDim = 12 ∧ (∑ i : Fin 33, degree i) = 718) ∧
      (D0.Extensions.RepresentationReadoutExtension.ncCount 2 1 ≠
        D0.Extensions.RepresentationReadoutExtension.ncCount 3 0) ∧
      (D0.Extensions.ExtensionMinimality.edgeCount = 2) :=
  ⟨⟨commutant_dim_raw, two_edges⟩,
    D0.Extensions.RepresentationReadoutExtension.nc_divergent,
    D0.Extensions.ExtensionMinimality.two_exponent_edges⟩

end D0.SelfReading.RawCanonicalSelfReadingFunctor
