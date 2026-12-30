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

/-! ## The raw equation and the observed answer

T is the load. A check uses the *unprojected* anticommutator at half
scale. The full class of variations is fixed before H is proposed.
-/

section
variable {n : Type} [Fintype n] [DecidableEq n]

def edgeWeak (P H T : Matrix n n ℝ) : Prop :=
  ∀ K : Matrix n n ℝ, isSymmOffDiag K →
    trace (K.transpose * ((1/2 : ℝ) • (H * P + P * H) - T)) = 0

theorem edge_raw_test (P H T K : Matrix n n ℝ) (hK : isSymmOffDiag K) :
    trace (K.transpose * ((1/2 : ℝ) • (H * P + P * H) - T)) =
      trace (K.transpose * (edgeStiffness P H - T)) := by
  unfold edgeStiffness
  rw [hK.1, Matrix.mul_sub, Matrix.mul_sub, Matrix.mul_smul, Matrix.mul_smul,
    trace_sub, trace_sub, trace_smul, trace_smul,
    symmOffDiag_projection_trace_transparent K _ hK]

/-- No sign or factorization assumption on P enters this step. -/
theorem edge_weak_iff (P H T : Matrix n n ℝ)
    (hH : isSymmOffDiag H) (hT : isSymmOffDiag T) :
    edgeWeak P H T ↔ edgeStiffness P H = T := by
  constructor
  · intro hw
    apply symmOffDiag_stationarity_implies_edge_equation_eq (edgeStiffness P) H T hH hT
      (edge_stiffness_preserves_symmOffDiag P)
    intro K hK
    exact (edge_raw_test P H T K hK).symm.trans (hw K hK)
  · intro he K hK
    rw [edge_raw_test P H T K hK, he, sub_self, Matrix.mul_zero, trace_zero]

/-- One explicit refutation for every wrong candidate. The observer forms
the projected residual and uses that very matrix as a permitted test. -/
theorem edge_failed_test (P H T : Matrix n n ℝ) (hT : isSymmOffDiag T)
    (hne : edgeStiffness P H ≠ T) :
    let K := edgeStiffness P H - T
    isSymmOffDiag K ∧ 0 < trace (K.transpose * ((1/2 : ℝ) • (H * P + P * H) - T)) := by
  intro K
  have hK : isSymmOffDiag K := by
    obtain ⟨hs, hd⟩ := edge_stiffness_output P H
    exact ⟨by unfold K; rw [transpose_sub, hs, hT.1],
      fun i => by simp [K, hd, hT.2]⟩
  refine ⟨hK, ?_⟩
  rw [edge_raw_test P H T K hK]
  exact lt_of_le_of_ne (trace_transpose_mul_self_nonnegative K)
    (Ne.symm (mt (trace_transpose_mul_self_eq_zero_iff K).mp (sub_ne_zero.mpr hne)))

theorem edge_kernel_iff (B K : Matrix n n ℝ) (hK : isSymmOffDiag K) :
    edgeStiffness (capacityCore B) K = 0 ↔ K * B = 0 := by
  constructor
  · intro he
    apply (edge_energy_zero_iff B K hK).mp
    rw [he, Matrix.mul_zero, trace_zero]
  · intro hz
    apply symmOffDiag_orthogonal_to_all_symmOffDiag_is_zero _ (edge_stiffness_output _ _)
    intro D hD
    rw [edge_pairing B D K hD hK, hz, Matrix.mul_zero, trace_zero]

/-- All variations are real symmetric matrices with zero diagonal. -/
def edgeVariations (n : Type) : Submodule ℝ (Matrix n n ℝ) where
  carrier := {H | isSymmOffDiag H}
  zero_mem' := ⟨transpose_zero, fun _ => rfl⟩
  add_mem' := by
    intro X Y hX hY
    exact ⟨by rw [transpose_add, hX.1, hY.1], fun i => by rw [add_apply, hX.2, hY.2, add_zero]⟩
  smul_mem' := by
    intro a X hX
    exact ⟨by rw [transpose_smul, hX.1], fun i => by rw [smul_apply, hX.2, smul_zero]⟩

/-- The existing formula, bundled to use rank-nullity on the actual test space. -/
noncomputable def edgeLinear (P : Matrix n n ℝ) :
    edgeVariations n →ₗ[ℝ] edgeVariations n where
  toFun H := ⟨edgeStiffness P H.val, edge_stiffness_output P H.val⟩
  map_add' X Y := by
    apply Subtype.ext
    change edgeStiffness P (X.val + Y.val) = edgeStiffness P X.val + edgeStiffness P Y.val
    unfold edgeStiffness
    rw [Matrix.add_mul, Matrix.mul_add, ← smul_add]
    congr 1
    ext i j
    simp only [symmOffDiagPart, add_apply]
    split <;> ring
  map_smul' a X := by
    apply Subtype.ext
    change edgeStiffness P (a • X.val) = a • edgeStiffness P X.val
    unfold edgeStiffness
    rw [Matrix.smul_mul, Matrix.mul_smul, smul_comm a]
    congr 1
    ext i j
    simp only [symmOffDiagPart, add_apply, smul_apply, smul_eq_mul]
    split <;> ring

/-- Exactly the same loads are read exactly when H B agrees. -/
theorem edge_load_iff (B H G : Matrix n n ℝ)
    (hH : isSymmOffDiag H) (hG : isSymmOffDiag G) :
    edgeStiffness (capacityCore B) H = edgeStiffness (capacityCore B) G ↔ H * B = G * B := by
  let X : edgeVariations n := ⟨H, hH⟩
  let Y : edgeVariations n := ⟨G, hG⟩
  have he : edgeStiffness (capacityCore B) (H - G) =
      edgeStiffness (capacityCore B) H - edgeStiffness (capacityCore B) G :=
    congrArg Subtype.val (map_sub (edgeLinear (capacityCore B)) X Y)
  have hk := edge_kernel_iff B (H - G) (X - Y).property
  rwa [he, Matrix.sub_mul, sub_eq_zero, sub_eq_zero] at hk

theorem edge_same_load_iff (B H H₀ T : Matrix n n ℝ)
    (hH : isSymmOffDiag H) (h₀ : isSymmOffDiag H₀)
    (hs : edgeStiffness (capacityCore B) H₀ = T) :
    edgeWeak (capacityCore B) H T ↔ H * B = H₀ * B := by
  subst T
  exact (edge_weak_iff _ _ _ hH (edge_stiffness_output _ _)).trans (edge_load_iff B H H₀ hH h₀)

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
