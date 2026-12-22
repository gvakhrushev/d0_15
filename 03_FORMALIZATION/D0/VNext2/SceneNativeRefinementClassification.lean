import D0.VNext2.SceneSpectralFingerprint
import Mathlib.Tactic

/-!
# D0-VNEXT2-SCENE-NATIVE-REFINEMENT-NOGO-001

At depth two the two counts differ by the number of directed edges.
Book 02 §02.15.4 compares normalized transitions on one common edge space.
Its one-step and two-step conclusions require more than the dimension tests below.
-/

namespace D0.VNext2.SceneNativeRefinementClassification

open D0.VNext2.SceneSpectralFingerprint

/-- Depth-2 carrier of the all-walks family: `Σ n_i·deg_i²`. -/
def allWalksDepth2 : ℕ := 9 * 24 ^ 2 + 11 * 22 ^ 2 + 13 * 20 ^ 2

/-- Depth-2 carrier of the non-backtracking family: `Σ n_i·deg_i·(deg_i − 1)`. -/
def nonBacktrackingDepth2 : ℕ := 9 * 24 * 23 + 11 * 22 * 21 + 13 * 20 * 19

/-- All-walks vertex transfer acts on `H_scene` (dim 33); directed-edge / non-backtracking on `2|E| = 718`. -/
def allWalksVertexDim : ℕ := 33
def directedEdgeDim : ℕ := 2 * numEdges

/-- **The all-walks and non-backtracking families have different depth-2 carriers**, differing by exactly
the `2|E| = 718` backtracking walks. -/
theorem walk_families_carriers_differ :
    allWalksDepth2 = 15708 ∧ nonBacktrackingDepth2 = 14990
      ∧ allWalksDepth2 - nonBacktrackingDepth2 = 2 * numEdges := by
  refine ⟨by decide, by decide, by decide⟩

/-- **The vertex transfer and the directed-edge transfer have different dimensions** (`33 ≠ 718`). -/
theorem transfer_dimensions_differ : allWalksVertexDim ≠ directedEdgeDim := by decide

/-- Distinct path counts and distinct vertex and directed-edge dimensions. -/
theorem scene_native_refinement_underdetermined :
    allWalksDepth2 ≠ nonBacktrackingDepth2
      ∧ allWalksVertexDim ≠ directedEdgeDim := by
  refine ⟨by decide, by decide⟩

end D0.VNext2.SceneNativeRefinementClassification
