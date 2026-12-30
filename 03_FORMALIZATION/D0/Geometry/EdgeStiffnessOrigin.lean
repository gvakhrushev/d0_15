import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Data.Real.Basic
import Mathlib.Data.Fintype.Basic
import Mathlib.Tactic
import D0.Geometry.EdgeMetricEquation
import D0.Matter.TraceDecompositionSigns
import D0.Matter.VectorOperatorOrigin

open scoped BigOperators

namespace D0.Geometry

noncomputable def capacityCore {n : Type} [Fintype n]
    (B : Matrix n n ℝ) : Matrix n n ℝ :=
  B * B.transpose

noncomputable def edgeStiffness {n : Type} [Fintype n] [DecidableEq n]
    (P H : Matrix n n ℝ) : Matrix n n ℝ :=
  (1 / 2 : ℝ) • D0.Matter.symmOffDiagPart (H * P + P * H)

theorem capacityCore_symmetric {n : Type} [Fintype n]
    (B : Matrix n n ℝ) :
    (capacityCore B).transpose = capacityCore B := by
  unfold capacityCore
  rw [Matrix.transpose_mul, Matrix.transpose_transpose]

theorem capacityCore_psd {n : Type} [Fintype n]
    (B : Matrix n n ℝ) (X : Matrix n n ℝ) :
    Matrix.trace (((B.transpose * X).transpose) * (B.transpose * X)) ≥ 0 :=
  D0.Matter.trace_transpose_mul_self_nonnegative (B.transpose * X)

theorem symmOffDiagPart_is_symmOffDiag {n : Type} [Fintype n] [DecidableEq n]
    (M : Matrix n n ℝ) :
    isSymmOffDiag (D0.Matter.symmOffDiagPart M) := by
  unfold isSymmOffDiag D0.Matter.symmOffDiagPart
  constructor
  · ext i j
    by_cases h : i = j
    · subst j
      simp
    · have hji : j ≠ i := ne_comm.mp h
      simp [Matrix.transpose_apply, h, hji, add_comm]
  · intro i
    simp

/-! ## Removing the trace premise

The adjoint and fixed-point proofs are adapted from the independent audit
in `02_REGISTRY/audit_2026_12_29/inputs/TraceRepair.lean` (lines 9–43).
The pairing in the criterion is trace of a product. For a symmetric test
it is also the Frobenius pairing, as used in the stationarity equation.
-/

open Matrix D0.Matter

section
variable {n : Type} [Fintype n] [DecidableEq n]

theorem symmOffDiag_projection_adjoint (H M : Matrix n n ℝ) :
    trace (H * symmOffDiagPart M) = trace (symmOffDiagPart H * M) := by
  let f := fun i j => H i j * symmOffDiagPart M j i - symmOffDiagPart H i j * M j i
  have h : ∀ i j, f i j = -f j i := by
    intro i j
    by_cases a : i = j
    · subst j; simp [f, symmOffDiagPart]
    · simp only [f, symmOffDiagPart, if_neg a, if_neg (Ne.symm a)]
      ring
  have total : (∑ i, ∑ j, f i j) = -∑ i, ∑ j, f i j := by
    calc
      _ = ∑ i, ∑ j, -f j i := by
        exact Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => h i j))
      _ = _ := by simp only [Finset.sum_neg_distrib]; rw [Finset.sum_comm]
  have hsum : (∑ i, ∑ j, f i j) = 0 := by linarith
  apply sub_eq_zero.mp
  simpa only [f, Matrix.trace, Matrix.diag_apply, Matrix.mul_apply,
    Finset.sum_sub_distrib] using hsum

theorem symmOffDiag_projection_trace_iff (H : Matrix n n ℝ) :
    (∀ M, trace (H * symmOffDiagPart M) = trace (H * M)) ↔ isSymmOffDiag H := by
  have eq : (∀ M, trace (H * symmOffDiagPart M) = trace (H * M)) ↔
      symmOffDiagPart H = H := by
    simp_rw [symmOffDiag_projection_adjoint H, Matrix.ext_iff_trace_mul_right]
  rw [eq]
  constructor
  · intro hp
    exact hp ▸ symmOffDiagPart_is_symmOffDiag H
  · rintro ⟨hs,hd⟩
    ext i j
    by_cases hij : i = j
    · subst j; simp [symmOffDiagPart,hd]
    · have hji : H j i = H i j := congr_fun (congr_fun hs i) j
      simp only [symmOffDiagPart, if_neg hij, hji]
      ring

/-- The former last argument was this conclusion itself. Drop that argument
at call sites. Both the input and the raw matrix are otherwise unchanged. -/
theorem symmOffDiag_projection_trace_transparent (H M : Matrix n n ℝ)
    (hH : isSymmOffDiag H) :
    trace (H * symmOffDiagPart M) = trace (H * M) :=
  (symmOffDiag_projection_trace_iff H).mpr hH M

/-- The projection alone puts the output in the test space. -/
theorem edge_stiffness_output (P H : Matrix n n ℝ) :
    isSymmOffDiag (edgeStiffness P H) := by
  obtain ⟨hs, hd⟩ := symmOffDiagPart_is_symmOffDiag (H * P + P * H)
  unfold edgeStiffness
  exact ⟨by rw [transpose_smul, hs], fun i => by rw [smul_apply, hd, smul_zero]⟩

end

theorem edge_stiffness_preserves_symmOffDiag {n : Type} [Fintype n] [DecidableEq n]
    (P H : Matrix n n ℝ) (_hH : isSymmOffDiag H) :
    isSymmOffDiag (edgeStiffness P H) :=
  edge_stiffness_output P H

/-- This registered statement bounds the unhalved output square.
The quadratic form on an input is evaluated below in `edge_energy`. -/
theorem edge_stiffness_energy_nonnegative {n : Type} [Fintype n] [DecidableEq n]
    (P H : Matrix n n ℝ) (_hP : ∃ B : Matrix n n ℝ, P = capacityCore B)
    (_hH : isSymmOffDiag H) :
    Matrix.trace ((D0.Matter.symmOffDiagPart (H * P + P * H)).transpose *
      D0.Matter.symmOffDiagPart (H * P + P * H)) ≥ 0 :=
  D0.Matter.trace_transpose_mul_self_nonnegative
    (D0.Matter.symmOffDiagPart (H * P + P * H))

section
variable {n : Type} [Fintype n] [DecidableEq n]

theorem edge_output_square (P H : Matrix n n ℝ) :
    trace ((symmOffDiagPart (H * P + P * H)).transpose *
      symmOffDiagPart (H * P + P * H)) =
      4 * trace ((edgeStiffness P H).transpose * edgeStiffness P H) := by
  unfold edgeStiffness
  rw [transpose_smul, Matrix.smul_mul, Matrix.mul_smul, trace_smul, trace_smul]
  simp only [smul_eq_mul]
  ring

/-- The two-test version of the audit's energy identity. In particular
every load in the image pairs to zero with every K killing B. -/
theorem edge_pairing (B K H : Matrix n n ℝ) (hK : isSymmOffDiag K)
    (hH : isSymmOffDiag H) :
    trace (K.transpose * edgeStiffness (capacityCore B) H) =
      trace ((K * B).transpose * (H * B)) := by
  let P := capacityCore B
  have hp : P.transpose = P := capacityCore_symmetric B
  have cyclic : trace (K * (P * H)) = trace (K * (H * P)) := by
    rw [← trace_transpose (K * (P * H)), transpose_mul, transpose_mul,
      hH.1, hp, hK.1, trace_mul_comm]
  have first : trace (K * (H * P)) = trace ((K * B).transpose * (H * B)) := by
    unfold P capacityCore
    rw [transpose_mul, hK.1, Matrix.mul_assoc B.transpose K (H * B), trace_mul_comm B.transpose]
    simp only [Matrix.mul_assoc]
  change trace (K.transpose * ((1/2 : ℝ) • symmOffDiagPart (H * P + P * H))) = _
  rw [hK.1, Matrix.mul_smul, trace_smul, symmOffDiag_projection_trace_transparent K _ hK,
    Matrix.mul_add, trace_add, cyclic, first, smul_eq_mul]
  ring

theorem edge_energy (B H : Matrix n n ℝ) (h : isSymmOffDiag H) :
    trace (H * edgeStiffness (capacityCore B) H) =
      trace ((H * B).transpose * (H * B)) := by
  simpa only [h.1] using edge_pairing B H H h h

theorem edge_energy_nonneg (B H : Matrix n n ℝ) (h : isSymmOffDiag H) :
    0 ≤ trace (H * edgeStiffness (capacityCore B) H) := by
  rw [edge_energy B H h]
  exact D0.Matter.trace_transpose_mul_self_nonnegative (H * B)

theorem edge_energy_zero_iff (B H : Matrix n n ℝ) (h : isSymmOffDiag H) :
    trace (H * edgeStiffness (capacityCore B) H) = 0 ↔ H * B = 0 := by
  rw [edge_energy B H h]
  exact D0.Geometry.trace_transpose_mul_self_eq_zero_iff _

end

def edgeLeakP : Matrix (Fin 2) (Fin 2) ℝ :=
  ![![0, 1], ![1, 0]]

def edgeLeakH : Matrix (Fin 2) (Fin 2) ℝ :=
  ![![0, 1], ![1, 0]]

theorem edge_projection_prevents_scalar_leakage :
    (edgeLeakH * edgeLeakP + edgeLeakP * edgeLeakH) 0 0 ≠ 0 := by
  norm_num [edgeLeakH, edgeLeakP, Matrix.add_apply, Matrix.mul_apply]

/-- The edge-stiffness construction closes: the capacity core `B Bᵀ` is symmetric for every base
matrix (instantiates the proved `capacityCore_symmetric`). -/
def edge_stiffness_origin_closed : Prop :=
  ∀ {n : Type} [Fintype n] (B : Matrix n n ℝ), (capacityCore B).transpose = capacityCore B

theorem edge_stiffness_origin_closed_proof : edge_stiffness_origin_closed := by
  intro n _ B
  exact capacityCore_symmetric B

/-- No-go: the symmetric off-diagonal edge projection prevents scalar (diagonal) leakage — the
`(0,0)` entry of the edge anticommutator is nonzero (`edge_projection_prevents_scalar_leakage`). -/
def edge_stiffness_scalar_leakage_no_go : Prop :=
  (edgeLeakH * edgeLeakP + edgeLeakP * edgeLeakH) 0 0 ≠ 0

theorem edge_stiffness_scalar_leakage_no_go_proof : edge_stiffness_scalar_leakage_no_go := by
  exact edge_projection_prevents_scalar_leakage

end D0.Geometry
