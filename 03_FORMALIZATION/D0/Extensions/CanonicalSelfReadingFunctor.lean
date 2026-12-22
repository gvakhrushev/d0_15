import D0.Extensions.RepresentationReadoutExtension
import D0.Extensions.SceneHistoryRefinementExtension
import D0.Extensions.ArchiveCoordinateExtension
import D0.Extensions.LeptonSelectorExtension
import D0.Extensions.ExtensionMinimality
import D0.Core.Phi
import D0.SelfReading.RawSceneGraph
import D0.Extensions.RawCommutantWedderburn
import D0.Representation.FinitePathRepresentation
import Mathlib.Tactic

/-!
# D0-CANONICAL-SELF-READING-FUNCTOR-001 — finite inputs to the functor question

The statements collect arithmetic facts and comparisons. Constructing a functor
would also require its action on morphisms and a proof that all the displayed
choices respect the same constraints. No uniqueness claim follows from a list of
numbers. The raw graph computations live in D0.SelfReading.RawSceneGraph.
-/

namespace D0.Extensions.CanonicalSelfReadingFunctor

open D0

/-- Arithmetic of the listed dimensions and product. -/
theorem forced_skeleton_outputs :
    (D0.Representation.FinitePathRepresentation.totalDim = 33) ∧ (D0.Extensions.RawCommutantWedderburn.blockDims.sum =
        D0.SelfReading.RawSceneGraph.commutantDim ∧ D0.SelfReading.RawSceneGraph.commutantDim = 12) ∧ (1 + 12 + 10 + 8 + 2 = 33) ∧
      ((3 / 2 - Real.sqrt 10 / 40) * (3 / 2 + Real.sqrt 10 / 40) = 359 / 160) :=
  ⟨D0.Representation.FinitePathRepresentation.total_dim_eq,
    ⟨D0.Extensions.RawCommutantWedderburn.wedderburn_eq_commutant,
     D0.SelfReading.RawSceneGraph.commutant_dim_raw⟩,
    by decide, D0.Extensions.ArchiveCoordinateExtension.window_product⟩

/-- Several quantities taking different values on their respective examples. -/
theorem disputed_outputs_differ :
    (D0.Extensions.RepresentationReadoutExtension.ncCount 2 1 ≠
        D0.Extensions.RepresentationReadoutExtension.ncCount 3 0) ∧
      ((15708 : ℕ) ≠ 14990) ∧ (phi - 1 ≠ 1) ∧ ((1 / 4 : ℚ) ≠ 1 / 3) ∧
      (D0.Extensions.LeptonSelectorExtension.orbitSizes.length <
        D0.Extensions.LeptonSelectorExtension.numGenerations) :=
  ⟨D0.Extensions.RepresentationReadoutExtension.nc_divergent,
    D0.Extensions.SceneHistoryRefinementExtension.refinement_two_completion,
    D0.Extensions.ArchiveCoordinateExtension.coordinate_cocycle_divergent,
    D0.Extensions.LeptonSelectorExtension.orbit_exponents_distinct,
    D0.Extensions.LeptonSelectorExtension.orbits_fewer_than_generations⟩

/-- Registered conjunction. No functor or uniqueness field occurs here. -/
theorem canonical_self_reading_partial_functor :
    ((D0.Representation.FinitePathRepresentation.totalDim = 33) ∧ (D0.Extensions.RawCommutantWedderburn.blockDims.sum =
        D0.SelfReading.RawSceneGraph.commutantDim ∧ D0.SelfReading.RawSceneGraph.commutantDim = 12) ∧ (1 + 12 + 10 + 8 + 2 = 33)) ∧
      (D0.Extensions.RepresentationReadoutExtension.ncCount 2 1 ≠
        D0.Extensions.RepresentationReadoutExtension.ncCount 3 0) ∧
      ((15708 : ℕ) ≠ 14990) ∧ (phi - 1 ≠ 1) ∧ ((1 / 4 : ℚ) ≠ 1 / 3) ∧
      (D0.Extensions.ExtensionMinimality.edgeCount = 2) :=
  ⟨⟨forced_skeleton_outputs.1, forced_skeleton_outputs.2.1, forced_skeleton_outputs.2.2.1⟩,
    D0.Extensions.RepresentationReadoutExtension.nc_divergent,
    D0.Extensions.SceneHistoryRefinementExtension.refinement_two_completion,
    D0.Extensions.ArchiveCoordinateExtension.coordinate_cocycle_divergent,
    D0.Extensions.LeptonSelectorExtension.orbit_exponents_distinct,
    D0.Extensions.ExtensionMinimality.two_exponent_edges⟩

end D0.Extensions.CanonicalSelfReadingFunctor
