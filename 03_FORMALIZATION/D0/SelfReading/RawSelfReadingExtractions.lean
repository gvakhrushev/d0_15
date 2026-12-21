import D0.SelfReading.RawSceneGraph
import D0.Extensions.RepresentationReadoutExtension
import D0.Extensions.SceneHistoryRefinementExtension
import D0.Extensions.LeptonSelectorExtension
import D0.Extensions.ArchiveCoordinateExtension
import D0.Core.Phi
import Mathlib.Tactic

/-!
# D0-RAW-SELF-READING-EXTRACTIONS-001 — four finite comparisons

Each statement concerns the indicated counts or exact numbers. A functor
realizing all choices on the same input would need a separate construction.
-/

namespace D0.SelfReading.RawSelfReadingExtractions

open D0 D0.SelfReading.RawSceneGraph

/-- **II-A grading (G2).** Forced: commutant 12 (raw). Disputed: neutral-current `8 ≠ 12` (two gradings). -/
theorem extraction_grading_G2 :
    commutantDim = 12 ∧ D0.Extensions.RepresentationReadoutExtension.ncCount 2 1 ≠
      D0.Extensions.RepresentationReadoutExtension.ncCount 3 0 :=
  ⟨commutant_dim_raw, D0.Extensions.RepresentationReadoutExtension.nc_divergent⟩

/-- **II-B refinement (C4).** Forced: no-`φ³` (min-successor 19). Disputed: refinement carrier `15708 ≠ 14990`
on two history rules. -/
theorem extraction_refinement_C4 :
    phi ^ 3 < (D0.Extensions.SceneHistoryRefinementExtension.minSuccessor : ℝ) ∧ (15708 : ℕ) ≠ 14990 :=
  ⟨D0.Extensions.SceneHistoryRefinementExtension.path_perron_above_phi3,
    D0.Extensions.SceneHistoryRefinementExtension.refinement_two_completion⟩

/-- **II-C lepton (L3).** Forced: orbit exponents `1/4 ≠ 1/3`. Disputed: swap-invariant (`2 orbits < 3 gen`). -/
theorem extraction_lepton_L3 :
    (1 / 4 : ℚ) ≠ 1 / 3 ∧ D0.Extensions.LeptonSelectorExtension.orbitSizes.length <
      D0.Extensions.LeptonSelectorExtension.numGenerations :=
  ⟨D0.Extensions.LeptonSelectorExtension.orbit_exponents_distinct,
    D0.Extensions.LeptonSelectorExtension.orbits_fewer_than_generations⟩

/-- **II-D archive (P3).** Forced: window `359/160` (two-mode product). Disputed: coordinate `φ−1 ≠ 1`. -/
theorem extraction_archive_P3 :
    (3 / 2 - Real.sqrt 10 / 40) * (3 / 2 + Real.sqrt 10 / 40) = 359 / 160 ∧ phi - 1 ≠ 1 :=
  ⟨D0.Extensions.ArchiveCoordinateExtension.window_product,
    D0.Extensions.ArchiveCoordinateExtension.coordinate_cocycle_divergent⟩

end D0.SelfReading.RawSelfReadingExtractions
