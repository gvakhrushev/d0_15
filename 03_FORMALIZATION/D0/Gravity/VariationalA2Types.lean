import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Tactic

/-!
# D0.Gravity.VariationalA2Types

Execution of Task W-A0b of the D0 Level II Master Plan:
"Upgrade the variational audit while A1 research runs".

This module prepares the formal landing zone for the A1 variational memo:
1. Configuration spaces: symmetric edge variables `h`, positive vertex measure `ρ`.
2. Action functional `S_A2(h, ρ) = ∑_{i ≠ j} h_ij² / (ρ_i ρ_j)`.
3. Raw edge gradient `G_A2^{ij} = 4 h_ij / (ρ_i ρ_j)` (with vanishing diagonal).
4. Normalized coupling tensor `M_ij = h_ij / (ρ_i ρ_j)`, degree vector `d_i(M)`,
   diagonal matrix `D_M = diag(d_i(M))`, and Laplacian `L_M = D_M - M`.
5. Exact raw divergence formula: `(Div G_A2)_i = 4 d_i(M)`.
6. Conserved Laplacian response: `Div(2 L_M) = 0`.
7. Exact completion identity: `G_A2 = 4 D_M - 4 L_M = 4 D_M - 2 • (2 L_M)`.

WARNING: As mandated by Task W-A0b, `2 L_M` is NOT called the physical variational response
in this module; conceptual resolution is deferred to the A1 research brief.
-/

namespace D0.Gravity.VariationalA2Types

set_option linter.unusedSectionVars false

open Matrix BigOperators

noncomputable section

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- Admissible edge weight carrier: symmetric matrix with vanishing diagonal. -/
structure EdgeWeights (V : Type*) [Fintype V] where
  h : Matrix V V ℝ
  symm : h.transpose = h
  diag_zero : ∀ i, h i i = 0

/-- Positive vertex measure carrier: pointwise positive scalar field. -/
structure VertexMeasure (V : Type*) [Fintype V] where
  rho : V → ℝ
  pos : ∀ i, 0 < rho i

/-- Dual pairing of edge variables: ⟨A, B⟩ = ∑_{i, j} A_{ij} B_{ij}. -/
def edgePairing (A B : Matrix V V ℝ) : ℝ :=
  ∑ i, ∑ j, A i j * B i j

/-- Symmetry of the dual pairing. -/
theorem edgePairing_comm (A B : Matrix V V ℝ) :
    edgePairing A B = edgePairing B A := by
  unfold edgePairing
  simp_rw [mul_comm]

/-- The A2 action functional: S_A2(h, ρ) = ∑_{i ≠ j} h_ij² / (ρ_i ρ_j). -/
def S_A2 (h : Matrix V V ℝ) (rho : V → ℝ) : ℝ :=
  ∑ i, ∑ j, if i = j then (0 : ℝ) else (h i j) ^ 2 / (rho i * rho j)

/-- The raw fixed-ρ edge gradient tensor G_A2^{ij}:
    G_A2^{ij} = 4 h_ij / (ρ_i ρ_j) for i ≠ j, and 0 for i = j. -/
def G_A2 (h : Matrix V V ℝ) (rho : V → ℝ) : Matrix V V ℝ :=
  fun i j => if i = j then (0 : ℝ) else 4 * h i j / (rho i * rho j)

/-- G_A2 is symmetric if h is symmetric. -/
theorem G_A2_symm (h : Matrix V V ℝ) (rho : V → ℝ) (hs : h.transpose = h) :
    (G_A2 h rho).transpose = G_A2 h rho := by
  ext i j
  simp only [transpose_apply, G_A2]
  by_cases hij : i = j
  · subst hij
    simp
  · have hji : j ≠ i := Ne.symm hij
    simp only [if_neg hij, if_neg hji]
    have h_entry : h j i = h i j := congr_fun (congr_fun hs i) j
    rw [h_entry, mul_comm (rho j) (rho i)]

/-- Normalized coupling tensor M_{ij} = h_ij / (ρ_i ρ_j) for i ≠ j, 0 for i = j. -/
def M_tensor (h : Matrix V V ℝ) (rho : V → ℝ) : Matrix V V ℝ :=
  fun i j => if i = j then (0 : ℝ) else h i j / (rho i * rho j)

/-- Row sum degree vector d_i(M) = ∑_j M_{ij}. -/
def d_M (h : Matrix V V ℝ) (rho : V → ℝ) (i : V) : ℝ :=
  ∑ j, M_tensor h rho i j

/-- Diagonal degree matrix D_M = diag(d_i(M)). -/
def D_M (h : Matrix V V ℝ) (rho : V → ℝ) : Matrix V V ℝ :=
  Matrix.diagonal (d_M h rho)

/-- Graph Laplacian of M: L_M = D_M - M. -/
def L_M (h : Matrix V V ℝ) (rho : V → ℝ) : Matrix V V ℝ :=
  D_M h rho - M_tensor h rho

/-- Discrete row-sum divergence operator: (Div A)_i = ∑_j A_{ij}. -/
def rowDivergence (A : Matrix V V ℝ) (i : V) : ℝ :=
  ∑ j, A i j

/-- **Identity 1: Raw divergence of G_A2**:
    (Div G_A2)_i = 4 * d_i(M). -/
theorem raw_divergence_G_A2 (h : Matrix V V ℝ) (rho : V → ℝ) (i : V) :
    rowDivergence (G_A2 h rho) i = 4 * d_M h rho i := by
  unfold rowDivergence d_M G_A2 M_tensor
  rw [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro j _
  split_ifs with hij
  · simp
  · ring

/-- **Identity 2: Row sum of Laplacian L_M vanishes identically**:
    Div(L_M) = 0. -/
theorem L_M_rowDivergence_zero (h : Matrix V V ℝ) (rho : V → ℝ) (i : V) :
    rowDivergence (L_M h rho) i = 0 := by
  unfold rowDivergence L_M D_M d_M
  simp only [sub_apply, diagonal_apply]
  rw [Finset.sum_sub_distrib]
  have h_diag : (∑ j, if i = j then ∑ j', M_tensor h rho i j' else 0) =
                ∑ j', M_tensor h rho i j' := by
    rw [Finset.sum_ite_eq]
    simp
  rw [h_diag, sub_self]

/-- Conserved response of 2 • L_M: Div(2 • L_M) = 0. -/
theorem two_L_M_conserved (h : Matrix V V ℝ) (rho : V → ℝ) (i : V) :
    rowDivergence ((2 : ℝ) • L_M h rho) i = 0 := by
  unfold rowDivergence
  simp only [smul_apply, smul_eq_mul]
  rw [← Finset.mul_sum]
  have h_zero : (∑ j, L_M h rho i j) = 0 := L_M_rowDivergence_zero h rho i
  rw [h_zero, mul_zero]

/-- **Identity 3: Exact completion identity**:
    G_A2 = 4 • D_M - 4 • L_M. -/
theorem completion_identity (h : Matrix V V ℝ) (rho : V → ℝ) :
    G_A2 h rho = (4 : ℝ) • D_M h rho - (4 : ℝ) • L_M h rho := by
  ext i j
  unfold G_A2 L_M M_tensor
  simp only [sub_apply, smul_apply, smul_eq_mul]
  by_cases hij : i = j
  · subst hij
    simp
  · simp only [if_neg hij]
    ring

/-- **Identity 4: Factored completion identity**:
    G_A2 = 4 • D_M - 2 • (2 • L_M). -/
theorem completion_identity_two_L (h : Matrix V V ℝ) (rho : V → ℝ) :
    G_A2 h rho = (4 : ℝ) • D_M h rho - (2 : ℝ) • ((2 : ℝ) • L_M h rho) := by
  have h_smul : (2 : ℝ) • ((2 : ℝ) • L_M h rho) = (4 : ℝ) • L_M h rho := by
    rw [← mul_smul]
    norm_num
  rw [h_smul, completion_identity]

/-- **D0-GRAVITY-VARIATIONAL-A2-TYPES-001 (Owner)**:
    Master theorem establishing the variational A2 typing framework:
    1. Raw divergence formula: Div(G_A2) = 4 • d_M;
    2. Laplacian conservation: Div(2 • L_M) = 0;
    3. Exact completion identity: G_A2 = 4 • D_M - 2 • (2 • L_M). -/
theorem variational_a2_types_owner (h : Matrix V V ℝ) (rho : V → ℝ) (i : V) :
    (rowDivergence (G_A2 h rho) i = 4 * d_M h rho i) ∧
    (rowDivergence ((2 : ℝ) • L_M h rho) i = 0) ∧
    (G_A2 h rho = (4 : ℝ) • D_M h rho - (2 : ℝ) • ((2 : ℝ) • L_M h rho)) :=
  ⟨raw_divergence_G_A2 h rho i, two_L_M_conserved h rho i, completion_identity_two_L h rho⟩

end

end D0.Gravity.VariationalA2Types
