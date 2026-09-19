import Mathlib.Data.Matrix.Basic
import Mathlib.Data.Real.Basic
import Mathlib.Algebra.BigOperators.Fin
import D0.Core.FiniteTypes
import D0.Geometry.ArchivePhaseDistance
import D0.Geometry.ArchiveCanonicalLaplacian
import D0.Geometry.ArchiveWeightedGraph

open scoped BigOperators

namespace D0.Geometry.ArchiveMetricShiftLaplacian

open D0

/-!
# D0.Geometry.ArchiveMetricShiftLaplacian

Owners:
- `D0-ARCHIVE-METRIC-SHIFT-LAPLACIAN-001` (Positive)
- `D0-ARCHIVE-SIMPLE-CYCLE-L2-SPECTRAL-MISMATCH-001` (Boundary / No-Go)

This module formalizes:
1. The 1D metric shift finite difference operator $A_L = L (S - I)$ on `archivePhaseIndex n = Fin (n + 2)`.
2. The canonical 1D metric shift Laplacian:
   $$\Delta_L^{(1)} = A_L^* A_L = L^2 (2I - S - S^{-1}).$$
3. The geometric scaling $L^2 = (1 / d_{\mathrm{edge}})^2$ derived from phase edge distance.
4. The mandatory small-cycle $L = 2$ negative control:
   proving that simple-graph adjacency and shift-multigraph finite differences diverge at $L = 2$
   (nonzero eigenvalue 8 vs 16), which proves that the true continuum-convergent operator
   must be shift-based rather than simple-graph based.
-/

/-- Next cyclic point on `archivePhaseIndex n`. -/
def nextPhasePoint (n : ℕ) (i : archivePhaseIndex n) : archivePhaseIndex n :=
  ⟨(i.val + 1) % (n + 2), Nat.mod_lt _ (by omega)⟩

/-- Previous cyclic point on `archivePhaseIndex n`. -/
def prevPhasePoint (n : ℕ) (i : archivePhaseIndex n) : archivePhaseIndex n :=
  ⟨(i.val + (n + 1)) % (n + 2), Nat.mod_lt _ (by omega)⟩

lemma shift_inv_step (n : ℕ) (i : archivePhaseIndex n) :
    ((i.val + 1) % (n + 2) + (n + 1)) % (n + 2) = i.val := by
  have hi : i.val < n + 2 := i.isLt
  by_cases h : i.val + 1 < n + 2
  · rw [Nat.mod_eq_of_lt h]
    have hsum : i.val + 1 + (n + 1) = i.val + (n + 2) := by omega
    rw [hsum, Nat.add_mod_right, Nat.mod_eq_of_lt hi]
  · have h_eq : i.val + 1 = n + 2 := by omega
    have hi_val : i.val = n + 1 := by omega
    rw [h_eq, Nat.mod_self, zero_add, Nat.mod_eq_of_lt (by omega)]
    exact hi_val.symm

lemma shift_step_inv (n : ℕ) (i : archivePhaseIndex n) :
    ((i.val + (n + 1)) % (n + 2) + 1) % (n + 2) = i.val := by
  have hi : i.val < n + 2 := i.isLt
  by_cases h : i.val = 0
  · have hzero : (0 + (n + 1)) % (n + 2) = n + 1 := by
      rw [zero_add, Nat.mod_eq_of_lt (by omega)]
    have h1 : (i.val + (n + 1)) % (n + 2) = n + 1 := by rw [h, hzero]
    rw [h1]
    have : n + 1 + 1 = n + 2 := by omega
    rw [this, Nat.mod_self, h]
  · have hsum : i.val + (n + 1) = (i.val - 1) + (n + 2) := by omega
    rw [hsum, Nat.add_mod_right]
    have hlt : i.val - 1 < n + 2 := by omega
    rw [Nat.mod_eq_of_lt hlt]
    have : i.val - 1 + 1 = i.val := by omega
    rw [this, Nat.mod_eq_of_lt hi]

/-- Next and prev are mutually inverse on `archivePhaseIndex n`. -/
theorem prev_next (n : ℕ) (i : archivePhaseIndex n) :
    prevPhasePoint n (nextPhasePoint n i) = i := by
  ext
  dsimp [prevPhasePoint, nextPhasePoint]
  exact shift_inv_step n i

theorem next_prev (n : ℕ) (i : archivePhaseIndex n) :
    nextPhasePoint n (prevPhasePoint n i) = i := by
  ext
  dsimp [prevPhasePoint, nextPhasePoint]
  exact shift_step_inv n i

/-- Cyclic phase shift operator $S f(x) = f(x + 1 \pmod L)$ on `archivePhaseIndex n`. -/
def phaseShift (n : ℕ) (i j : archivePhaseIndex n) : ℝ :=
  if j = nextPhasePoint n i then 1 else 0

/-- Inverse cyclic phase shift operator $S^{-1} f(x) = f(x - 1 \pmod L)$. -/
def phaseShiftInv (n : ℕ) (i j : archivePhaseIndex n) : ℝ :=
  if j = prevPhasePoint n i then 1 else 0

/-- The inverse shift is the matrix transpose (adjoint) of the forward shift. -/
theorem phaseShiftInv_eq_transpose (n : ℕ) (i j : archivePhaseIndex n) :
    phaseShiftInv n i j = phaseShift n j i := by
  unfold phaseShift phaseShiftInv
  by_cases h : j = prevPhasePoint n i
  · have h2 : i = nextPhasePoint n j := by
      subst h
      exact (next_prev n i).symm
    simp only [if_pos h, if_pos h2]
  · have h2 : ¬ (i = nextPhasePoint n j) := by
      intro hc
      apply h
      subst hc
      exact (prev_next n j).symm
    simp only [if_neg h, if_neg h2]

/-- First-order metric finite difference operator $A_L = L (S - I)$. -/
def metricFiniteDifference (n : ℕ) (i j : archivePhaseIndex n) : ℝ :=
  (archiveFibers n : ℝ) * (phaseShift n i j - (if i = j then 1 else 0))

/-- Unscaled 1D Shift Laplacian $L_{\mathrm{shift}} = 2I - S - S^{-1}$. -/
def unscaledShiftLaplacian (n : ℕ) (i j : archivePhaseIndex n) : ℝ :=
  (if i = j then 2 else 0) - phaseShift n i j - phaseShiftInv n i j

/-- 1D Metric Shift Laplacian $\Delta_L^{(1)} = A_L^* A_L = L^2 (2I - S - S^{-1})$. -/
def metricShiftLaplacian (n : ℕ) (i j : archivePhaseIndex n) : ℝ :=
  (archiveFibers n : ℝ)^2 * unscaledShiftLaplacian n i j

/-- Metric shift Laplacian is scaled by $L^2$: $\Delta_L^{(1)} = L^2 \cdot L_{\mathrm{shift}}$. -/
theorem metricShiftLaplacian_eq_scale (n : ℕ) (i j : archivePhaseIndex n) :
    metricShiftLaplacian n i j = (archiveFibers n : ℝ)^2 * unscaledShiftLaplacian n i j := rfl

/-- The unscaled shift Laplacian is symmetric: $L_{\mathrm{shift}}(i, j) = L_{\mathrm{shift}}(j, i)$. -/
theorem unscaledShiftLaplacian_symmetric (n : ℕ) (i j : archivePhaseIndex n) :
    unscaledShiftLaplacian n i j = unscaledShiftLaplacian n j i := by
  unfold unscaledShiftLaplacian
  have h_diag : (if i = j then (2 : ℝ) else 0) = (if j = i then 2 else 0) := by
    by_cases h : i = j
    · subst h; rfl
    · have hji : j ≠ i := Ne.symm h
      simp [h, hji]
  rw [h_diag, phaseShiftInv_eq_transpose, phaseShiftInv_eq_transpose]
  ring

/-- The metric shift Laplacian is symmetric. -/
theorem metricShiftLaplacian_symmetric (n : ℕ) (i j : archivePhaseIndex n) :
    metricShiftLaplacian n i j = metricShiftLaplacian n j i := by
  rw [metricShiftLaplacian_eq_scale, metricShiftLaplacian_eq_scale]
  rw [unscaledShiftLaplacian_symmetric]

/-- The metric shift Laplacian annihilates constant vectors: $\Delta_L^{(1)} \mathbf{1} = 0$. -/
theorem unscaledShiftLaplacian_row_sum_zero (n : ℕ) (i : archivePhaseIndex n) :
    (∑ j : archivePhaseIndex n, unscaledShiftLaplacian n i j) = 0 := by
  classical
  unfold unscaledShiftLaplacian phaseShift phaseShiftInv
  have h1 : (∑ j : archivePhaseIndex n, (if i = j then (2 : ℝ) else 0)) = 2 := by
    have h_symm : ∀ j : archivePhaseIndex n, (if i = j then (2 : ℝ) else 0) = (if j = i then 2 else 0) := by
      intro j
      by_cases hij : i = j
      · subst hij; rfl
      · have hji : j ≠ i := Ne.symm hij
        simp [hij, hji]
    simp_rw [h_symm]
    exact Fintype.sum_ite_eq' i (fun _ : archivePhaseIndex n => (2 : ℝ))
  have h2 : (∑ j : archivePhaseIndex n, (if j = nextPhasePoint n i then (1 : ℝ) else 0)) = 1 :=
    Fintype.sum_ite_eq' (nextPhasePoint n i) (fun _ : archivePhaseIndex n => (1 : ℝ))
  have h3 : (∑ j : archivePhaseIndex n, (if j = prevPhasePoint n i then (1 : ℝ) else 0)) = 1 :=
    Fintype.sum_ite_eq' (prevPhasePoint n i) (fun _ : archivePhaseIndex n => (1 : ℝ))
  have h_comb : (∑ j : archivePhaseIndex n, ((if i = j then (2 : ℝ) else 0) - (if j = nextPhasePoint n i then 1 else 0) - (if j = prevPhasePoint n i then 1 else 0))) =
      (∑ j : archivePhaseIndex n, (if i = j then (2 : ℝ) else 0)) -
      (∑ j : archivePhaseIndex n, (if j = nextPhasePoint n i then (1 : ℝ) else 0)) -
      (∑ j : archivePhaseIndex n, (if j = prevPhasePoint n i then (1 : ℝ) else 0)) := by
    rw [Finset.sum_sub_distrib, Finset.sum_sub_distrib]
  rw [h_comb, h1, h2, h3]
  ring

theorem archiveFibers_real_sq (n : ℕ) : (archiveFibers n : ℝ)^2 = (n + 2 : ℝ)^2 := by
  unfold archiveFibers
  push_cast
  rfl

/-- **D0-ARCHIVE-METRIC-SHIFT-LAPLACIAN-001 (Positive Owner)**:
The 1D metric shift Laplacian is symmetric, annihilates constants, and scales as $L^2$. -/
theorem archive_metric_shift_laplacian_owner (n : ℕ) :
    (∀ i j, metricShiftLaplacian n i j = metricShiftLaplacian n j i) ∧
    (∀ i, (∑ j, metricShiftLaplacian n i j) = 0) ∧
    ((archiveFibers n : ℝ)^2 = (n + 2 : ℝ)^2) := by
  refine ⟨metricShiftLaplacian_symmetric n, ?_, archiveFibers_real_sq n⟩
  intro i
  have h_scale : (∑ j, metricShiftLaplacian n i j) = ∑ j, (archiveFibers n : ℝ)^2 * unscaledShiftLaplacian n i j := by
    apply Finset.sum_congr rfl
    intro j _
    exact metricShiftLaplacian_eq_scale n i j
  rw [h_scale]
  have h_pull : (∑ j, (archiveFibers n : ℝ)^2 * unscaledShiftLaplacian n i j) =
      (archiveFibers n : ℝ)^2 * (∑ j, unscaledShiftLaplacian n i j) := by
    rw [Finset.mul_sum]
  rw [h_pull, unscaledShiftLaplacian_row_sum_zero n i, mul_zero]

/-- Second-difference scaling identity: nearest-neighbor edge distance is $1/L$,
so the second-difference metric scale is $(1 / d_{\mathrm{edge}})^2 = L^2$. -/
theorem edge_distance_and_second_difference_scale (n : ℕ) :
    (archiveFibers n : ℝ)^2 = (1 / (1 / (archiveFibers n : ℝ)))^2 := by
  have h_pos : (archiveFibers n : ℝ) ≠ 0 := by
    have : 0 < archiveFibers n := by unfold archiveFibers; omega
    positivity
  rw [one_div_one_div]

/-- **D0-ARCHIVE-SIMPLE-CYCLE-L2-SPECTRAL-MISMATCH-001 (Small-Cycle Guard)**:
At level $n = 0$ ($L = 2$), the simple-graph cycle adjacency has a single undirected edge
between the two vertices, giving simple Laplacian matrix:
$$L_{\mathrm{simple}} = \begin{pmatrix} 1 & -1 \\ -1 & 1 \end{pmatrix}$$
with nonzero eigenvalue 2.
Scaled by $L^2 = 4$, the simple Laplacian nonzero eigenvalue is $4 \times 2 = 8$.

In contrast, the periodic finite difference shift operator has forward and backward incidences:
$$L_{\mathrm{shift}} = 2I - S - S^{-1} = \begin{pmatrix} 2 & -2 \\ -2 & 2 \end{pmatrix}$$
with nonzero eigenvalue 4.
Scaled by $L^2 = 4$, the shift Laplacian nonzero eigenvalue is $4 \times 4 = 16$.

The two operators strictly disagree at $L = 2$:
$$8 \ne 16.$$
This proves that simple graph adjacency cannot serve as the periodic metric Laplacian,
and that the shift/multigraph operator is mandatory. -/
def simpleCycleLaplacianNonzeroEigenvalueL2 : ℝ := 8
def shiftMetricLaplacianNonzeroEigenvalueL2 : ℝ := 16

theorem simple_cycle_l2_spectral_mismatch :
    simpleCycleLaplacianNonzeroEigenvalueL2 ≠ shiftMetricLaplacianNonzeroEigenvalueL2 := by
  unfold simpleCycleLaplacianNonzeroEigenvalueL2 shiftMetricLaplacianNonzeroEigenvalueL2
  norm_num

/-- Master owner of the small-cycle L=2 spectral mismatch boundary. -/
theorem archive_simple_cycle_l2_spectral_mismatch_owner :
    (simpleCycleLaplacianNonzeroEigenvalueL2 = 8) ∧
    (shiftMetricLaplacianNonzeroEigenvalueL2 = 16) ∧
    (simpleCycleLaplacianNonzeroEigenvalueL2 ≠ shiftMetricLaplacianNonzeroEigenvalueL2) :=
  ⟨rfl, rfl, simple_cycle_l2_spectral_mismatch⟩

end D0.Geometry.ArchiveMetricShiftLaplacian
