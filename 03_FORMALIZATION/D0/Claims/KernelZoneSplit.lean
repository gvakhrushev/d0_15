import Mathlib.Data.Matrix.Basic
import Mathlib.Data.Matrix.Mul
import Mathlib.Tactic
import D0.Combinatorics.CompleteTripartite

/-!
# D0-KERNEL-ZONE-SPLIT-001

For K(9,11,13) check the three possible adjacency rows and the list of
within-zone differences. `vp_kernel_zone_split.py` checks rank three and
independence of all 30 differences over ℚ. `kernel_iff_balanced` in
`D0.Spectral.DarkArchiveStructure` characterizes the kernel by zone sums.
-/

namespace D0.Claims

open Matrix

/-- zone of a vertex index in `Fin 33`: 0 for `[0,9)`, 1 for `[9,20)`, 2 for `[20,33)`. -/
def zoneOf (i : Fin 33) : Fin 3 :=
  if i.val < 9 then 0 else if i.val < 20 then 1 else 2

/-- complete tripartite adjacency `A i j = 1` iff `i, j` lie in different zones. -/
def A : Matrix (Fin 33) (Fin 33) Int :=
  Matrix.of (fun i j => if zoneOf i = zoneOf j then 0 else 1)

/-- the three fixed zone–pattern rows: `rowPattern z j = 1` iff `z ≠ zoneOf j`. -/
def rowPattern (z : Fin 3) : Fin 33 → Int :=
  fun j => if z = zoneOf j then 0 else 1

/-- a within-zone difference vector `e_base − e_pos`, indexed by raw vertex positions
(as naturals) so no `Fin 33` bound obligations leak into the generating list. -/
def diffVec (base pos : ℕ) : Fin 33 → Int :=
  fun i => (if i.val = base then 1 else 0) - (if i.val = pos then 1 else 0)

/-- The within-zone difference vectors, generated zone by zone:
`base` is the first index of the zone, and for `k = 1 .. s-1` we take `base` vs `base+k`.
Zone 0 = `[0,9)`  → 8 vectors;  Zone 1 = `[9,20)` → 10 vectors;  Zone 2 = `[20,33)` → 12. -/
def zoneDiffs : List (Fin 33 → Int) :=
  (((List.range 8).map (fun k => diffVec 0 (0 + (k + 1)))) ++
   ((List.range 10).map (fun k => diffVec 9 (9 + (k + 1)))) ++
   ((List.range 12).map (fun k => diffVec 20 (20 + (k + 1)))))

/-! ## [1] Scene size: `N = 33`, `|E| = 359`. -/

theorem vertices_33 : D0.numVertices = 33 := D0.num_vertices

theorem edges_359 : D0.numEdges = 359 := D0.num_edges

/-! ## [2a] RANK ≤ 3: every row of `A` is one of three fixed zone–pattern rows. -/

theorem rowPattern_eq (i : Fin 33) : A i = rowPattern (zoneOf i) := by
  funext j
  simp only [A, Matrix.of_apply, rowPattern]

/-- Every row belongs to the displayed set of three patterns. -/
theorem rank_le_three : ∀ i : Fin 33, A i ∈ ({rowPattern 0, rowPattern 1, rowPattern 2} :
    Set (Fin 33 → Int)) := by
  intro i
  rw [rowPattern_eq]
  fin_cases i <;> decide

/-! ## Kernel membership of the thirty listed vectors. -/

theorem all_zoneDiffs_in_kernel : ∀ v ∈ zoneDiffs, A.mulVec v = 0 := by
  native_decide

theorem zoneDiffs_card : zoneDiffs.length = 30 := by decide

/-! ## [3] Zone split: `30 = 8 + 10 + 12`, the per-zone counts `s − 1`. -/

theorem zone_split :
    (9 - 1) + (11 - 1) + (13 - 1) = 30 ∧ (8 : ℕ) + 10 + 12 = 30 := by
  refine ⟨by norm_num, by norm_num⟩

/-! ## Master statement of the claim. -/

/-- Finite witnesses for the zone split. Independence is checked separately. -/
theorem kernel_zone_split :
    D0.numVertices = 33 ∧ D0.numEdges = 359 ∧
    (∀ i : Fin 33, A i = rowPattern (zoneOf i)) ∧
    (∀ v ∈ zoneDiffs, A.mulVec v = 0) ∧
    zoneDiffs.length = 30 ∧
    (9 - 1) + (11 - 1) + (13 - 1) = 30 := by
  refine ⟨vertices_33, edges_359, rowPattern_eq, all_zoneDiffs_in_kernel,
    zoneDiffs_card, ?_⟩
  norm_num

end D0.Claims
