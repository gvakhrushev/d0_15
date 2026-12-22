import D0.Geometry.ToralLucasPeriodicSeed

/-! The negative conjugate cannot be an adjacency matrix. A three-point orbit
does not by itself supply rectangles, boundary coding or symbolic equivalence.
The obstruction no_equivariant_mark applies to a *marked point* only. -/

namespace D0.Geometry.ToralCanonicalMarkovNoGo

open D0.Geometry.ToralIntegralConjugacy

theorem integral_conjugacy_is_not_symbolic_sse :
    (-Mphi) 0 0 < 0 ∧ Mphi ≠ -Mphi := by
  refine ⟨negative_golden_not_adjacency, ?_⟩
  decide +kernel

theorem toral_canonical_markov_partition_nogo :
    (-Mphi) 0 0 < 0 ∧ Mphi ≠ -Mphi ∧ D0.Geometry.ToralLucasPeriodicSeed.seedCard = 3 := by
  exact ⟨integral_conjugacy_is_not_symbolic_sse.1, integral_conjugacy_is_not_symbolic_sse.2,
    D0.Geometry.ToralLucasPeriodicSeed.lucas_periodic_seed_defined.1⟩

end D0.Geometry.ToralCanonicalMarkovNoGo
