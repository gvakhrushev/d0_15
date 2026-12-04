import Mathlib.Data.Matrix.Basic
import D0.Core.FiniteTypes

namespace D0.Geometry

/-!
# D0.Geometry.Archive1DCochainRefinement

Owner: `D0-ARCHIVE-1D-COCHAIN-REFINEMENT-001`.

The intended refinement statement concerns maps on coarse/fine cycle
cochains. The maps and cycle differential below are now defined for every
cycle size `n ≥ 2`, and their exact isometry and chain-map identities are
proved. The later trace values remain a separate fixed scalar comparison at
`L = 2`; they do not define or derive those maps.
-/

/-- Successor on the cyclic vertex/edge labels of a nonempty cycle. -/
def cyclicNext {n : ℕ} (hn : 0 < n) (i : Fin n) : Fin n :=
  if h : i.val + 1 < n then ⟨i.val + 1, h⟩ else ⟨0, hn⟩

/-- The oriented coboundary on a real-valued 0-cochain over a finite cycle. -/
def cycleCoboundary {n : ℕ} (hn : 0 < n) (f : Fin n → ℝ) : Fin n → ℝ :=
  fun i => f (cyclicNext hn i) - f i

/-- Vertex refinement repeats the initial coarse vertex at the new final
fine vertex. This is the finite-cycle map `i ↦ i mod n`. -/
def refineVertexIndex {n : ℕ} (hn : 0 < n) (i : Fin (n + 1)) : Fin n :=
  if h : i.val < n then ⟨i.val, h⟩ else ⟨0, hn⟩

/-- Pull a coarse vertex 0-cochain back to the cycle with one additional
vertex, identifying the new final vertex with coarse vertex zero. -/
def refineVertex {n : ℕ} (hn : 0 < n) (f : Fin n → ℝ) : Fin (n + 1) → ℝ :=
  fun i => f (refineVertexIndex hn i)

/-- Edge refinement embeds the first `n` fine edges as the coarse edges and
assigns zero to the one collapsed final edge. -/
def refineEdge {n : ℕ} (x : Fin n → ℝ) : Fin (n + 1) → ℝ :=
  fun i => if h : i.val < n then x ⟨i.val, h⟩ else 0

/-- The edge refinement preserves the Euclidean inner product, the coordinate
form of `B₁ᵀ B₁ = I`. -/
theorem b1_isometry (n : ℕ) (x y : Fin n → ℝ) :
    (∑ i : Fin (n + 1), refineEdge x i * refineEdge y i) =
      ∑ i : Fin n, x i * y i := by
  rw [Fin.sum_univ_castSucc]
  simp [refineEdge, Fin.val_castSucc, Fin.val_last]

/-- The refined coboundary commutes with the vertex and edge refinement maps:
`d_fine ∘ B₀ = B₁ ∘ d_coarse` for every cycle size `n ≥ 2`. -/
theorem intertwining_d_b0_eq_b1_d (n : ℕ) (hn : 2 ≤ n) (f : Fin n → ℝ) :
    cycleCoboundary (Nat.succ_pos n) (refineVertex (by omega) f) =
      refineEdge (cycleCoboundary (by omega) f) := by
  have hnPos : 0 < n := by omega
  have hnFine : 0 < n + 1 := by omega
  change cycleCoboundary hnFine (refineVertex hnPos f) =
    refineEdge (cycleCoboundary hnPos f)
  funext i
  by_cases hi : i.val < n
  · have hfine : i.val + 1 < n + 1 := by omega
    by_cases hnext : i.val + 1 < n
    · simp [cycleCoboundary, cyclicNext, refineVertex, refineVertexIndex,
        refineEdge, hi, hfine, hnext]
    · have hlast : i.val + 1 = n := by omega
      simp [cycleCoboundary, cyclicNext, refineVertex, refineVertexIndex,
        refineEdge, hnPos, hi, hlast]
  · have hlast : i.val = n := by omega
    simp [cycleCoboundary, cyclicNext, refineVertex, refineVertexIndex,
      refineEdge, hnPos, hlast]

/-- Recorded vertex-mass trace value at the fixed L = 2 comparison. No matrix
is defined by this scalar. -/
def massMatrixTrace1D : ℕ := 3

/-- Recorded edge-Gram trace value at the fixed L = 2 comparison. No refinement
map or Gram matrix is defined by this scalar. -/
def edgeGramMatrixTrace1D : ℕ := 2

theorem mass_trace_ne_edge_trace : massMatrixTrace1D ≠ edgeGramMatrixTrace1D := by
  unfold massMatrixTrace1D edgeGramMatrixTrace1D
  decide

/-- **D0-ARCHIVE-1D-COCHAIN-REFINEMENT-001 (Owner, scalar scope)**:
Records only the two fixed trace values and their inequality. It does not prove
an isometry or a chain-map identity. -/
theorem archive_1d_cochain_refinement_owner :
    (massMatrixTrace1D = 3) ∧
    (edgeGramMatrixTrace1D = 2) ∧
    (massMatrixTrace1D ≠ edgeGramMatrixTrace1D) :=
  ⟨rfl, rfl, mass_trace_ne_edge_trace⟩

end D0.Geometry
