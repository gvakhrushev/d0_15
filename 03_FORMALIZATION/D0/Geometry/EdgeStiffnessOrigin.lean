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

/-- Bilinear form of the audit's energy identity. Every attainable load
is orthogonal to every permitted K with K B = 0. -/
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

/-- What survives if the prescribed load is allowed to have an arbitrary
diagonal or skew part? Exactly its projection. Here even H is unrestricted.
The energy and kernel statements still concern admissible H. -/
theorem edge_weak_projected_load_iff (P H T : Matrix n n ℝ) :
    edgeWeak P H T ↔ edgeStiffness P H = symmOffDiagPart T := by
  have ht : edgeWeak P H T ↔ edgeWeak P H (symmOffDiagPart T) := by
    unfold edgeWeak
    apply forall_congr'
    intro K
    apply forall_congr'
    intro hK
    rw [hK.1, Matrix.mul_sub, Matrix.mul_sub, trace_sub, trace_sub,
      symmOffDiag_projection_trace_transparent K T hK]
  rw [ht]
  constructor
  · intro hw
    by_contra hne
    obtain ⟨hk, hp⟩ := edge_failed_test P H _ (symmOffDiagPart_is_symmOffDiag T) hne
    exact hp.ne' (hw _ hk)
  · intro he K hK
    rw [edge_raw_test P H _ K hK, he, sub_self, Matrix.mul_zero, trace_zero]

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

/-- Two variations give the same load exactly when their products with B agree. -/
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

/-! ## A test deciding existence

The observation K ↦ K B may have a kernel. We work inside the space of
permitted tests throughout. An impossible load has one witness independent
of the proposed H. No invertibility or initial solution is needed.
-/

section
variable {n : Type} [Fintype n] [DecidableEq n]

theorem edge_null_pairing (B K H : Matrix n n ℝ) (hK : isSymmOffDiag K)
    (hH : isSymmOffDiag H) (hz : K * B = 0) :
    trace (K.transpose * edgeStiffness (capacityCore B) H) = 0 := by
  rw [edge_pairing B K H hK hH, hz, transpose_zero, Matrix.zero_mul, trace_zero]

private theorem edge_range_sup_ker (B : Matrix n n ℝ) :
    let L := edgeLinear (capacityCore B)
    LinearMap.range L ⊔ LinearMap.ker L = ⊤ := by
  intro L
  have hi : LinearMap.range L ⊓ LinearMap.ker L = ⊥ := by
    rw [← disjoint_iff, Submodule.disjoint_def]
    rintro X ⟨Y, hy⟩ hx
    have hz : edgeStiffness (capacityCore B) X.val = 0 :=
      congrArg Subtype.val (LinearMap.mem_ker.mp hx)
    have he : edgeStiffness (capacityCore B) Y.val = X.val := congrArg Subtype.val hy
    have ht := edge_null_pairing B X.val Y.val X.property Y.property
      ((edge_kernel_iff B X.val X.property).mp hz)
    rw [he] at ht
    exact Subtype.ext ((trace_transpose_mul_self_eq_zero_iff X.val).mp ht)
  apply Submodule.eq_top_of_finrank_eq
  have hd := (Submodule.finrank_sup_add_finrank_inf_eq (LinearMap.range L)
    (LinearMap.ker L)).trans L.finrank_range_add_finrank_ker
  have hz : Module.finrank ℝ ↥(LinearMap.range L ⊓ LinearMap.ker L) = 0 :=
    (congrArg (fun U : Submodule ℝ (edgeVariations n) => Module.finrank ℝ U) hi).trans
      (finrank_bot ℝ _)
  rw [hz, add_zero] at hd
  exact hd

/-- Split T into an attainable load and a kernel element K.
Testing T with K gives exactly the squared Frobenius norm of K. -/
theorem edge_load_decomposition (B T : Matrix n n ℝ) (hT : isSymmOffDiag T) :
    ∃ H K : Matrix n n ℝ, isSymmOffDiag H ∧ isSymmOffDiag K ∧ K * B = 0 ∧
      edgeStiffness (capacityCore B) H + K = T ∧
      trace (K.transpose * T) = trace (K.transpose * K) := by
  let L := edgeLinear (capacityCore B)
  have hm : (⟨T, hT⟩ : edgeVariations n) ∈ LinearMap.range L ⊔ LinearMap.ker L := by
    rw [show LinearMap.range L ⊔ LinearMap.ker L = ⊤ from edge_range_sup_ker B]
    exact Submodule.mem_top
  obtain ⟨Y, ⟨H, rfl⟩, K, hk, he⟩ := Submodule.mem_sup.mp hm
  have hz : edgeStiffness (capacityCore B) K.val = 0 :=
    congrArg Subtype.val (LinearMap.mem_ker.mp hk)
  have hb := (edge_kernel_iff B K.val K.property).mp hz
  have ht : edgeStiffness (capacityCore B) H.val + K.val = T := congrArg Subtype.val he
  refine ⟨H.val, K.val, H.property, K.property, hb, ht, ?_⟩
  rw [← ht, Matrix.mul_add, trace_add, edge_null_pairing B K.val H.val K.property H.property hb,
    zero_add]

/-- The load supplies every compatibility check even without a prior solution. -/
theorem edge_solvable_iff (B T : Matrix n n ℝ) (hT : isSymmOffDiag T) :
    (∃ H : Matrix n n ℝ, isSymmOffDiag H ∧ edgeWeak (capacityCore B) H T) ↔
      ∀ K : Matrix n n ℝ, isSymmOffDiag K → K * B = 0 → trace (K.transpose * T) = 0 := by
  constructor
  · rintro ⟨H, hH, hw⟩ K hK hz
    rw [← (edge_weak_iff _ _ _ hH hT).mp hw]
    exact edge_null_pairing B K H hK hH hz
  · intro hc
    obtain ⟨H, K, hH, hK, hz, he, ht⟩ := edge_load_decomposition B T hT
    have hk := (trace_transpose_mul_self_eq_zero_iff K).mp (ht.symm.trans (hc K hK hz))
    refine ⟨H, hH, (edge_weak_iff _ _ _ hH hT).mpr ?_⟩
    simpa only [hk, add_zero] using he

/-- Failure is witnessed by a single permitted test against *all* proposals.
The witness is chosen from B and T before H is submitted. -/
theorem edge_impossible_iff (B T : Matrix n n ℝ) (hT : isSymmOffDiag T) :
    (¬ ∃ H : Matrix n n ℝ, isSymmOffDiag H ∧ edgeWeak (capacityCore B) H T) ↔
      ∃ K : Matrix n n ℝ, isSymmOffDiag K ∧ K * B = 0 ∧ 0 < trace (K.transpose * T) ∧
        ∀ H : Matrix n n ℝ, isSymmOffDiag H →
          trace (K.transpose * ((1/2 : ℝ) • (H * capacityCore B + capacityCore B * H) - T)) =
            -trace (K.transpose * T) := by
  constructor
  · intro h
    obtain ⟨G, K, hG, hK, hz, he, ht⟩ := edge_load_decomposition B T hT
    have hn : K ≠ 0 := by
      intro hk
      apply h
      refine ⟨G, hG, (edge_weak_iff _ _ _ hG hT).mpr ?_⟩
      simpa only [hk, add_zero] using he
    refine ⟨K, hK, hz, ?_, ?_⟩
    · rw [ht]
      exact lt_of_le_of_ne (trace_transpose_mul_self_nonnegative K)
        (Ne.symm (mt (trace_transpose_mul_self_eq_zero_iff K).mp hn))
    · intro H hH
      rw [edge_raw_test _ H T K hK, Matrix.mul_sub, trace_sub,
        edge_null_pairing B K H hK hH hz, zero_sub]
  · rintro ⟨K, hK, hz, hp, _⟩ hs
    exact hp.ne' ((edge_solvable_iff B T hT).mp hs K hK hz)

end

/-! ## Which readings can be recovered from T?

Suppose one solution H₀ is known. Test a requested linear reading R
by using it as a *load* in the very same equation. A solution Y then
reads the answer directly from T. If the test fails, the old observations
allow all real values of the requested reading, on a single affine line.
-/

section
variable {n : Type} [Fintype n] [DecidableEq n]

theorem edge_unique_iff (B H₀ T : Matrix n n ℝ) (h₀ : isSymmOffDiag H₀)
    (hs : edgeStiffness (capacityCore B) H₀ = T) :
    (∀ H, isSymmOffDiag H → edgeWeak (capacityCore B) H T → H = H₀) ↔
    ∀ K, isSymmOffDiag K → K * B = 0 → K = 0 := by
  constructor
  · intro hu K hK hk
    have hd : isSymmOffDiag (H₀ + K) := (edgeVariations n).add_mem h₀ hK
    have he := hu _ hd ((edge_same_load_iff B _ H₀ T hd h₀ hs).mpr
      (by rw [Matrix.add_mul, hk, add_zero]))
    exact add_left_cancel (he.trans (add_zero H₀).symm)
  · intro hinj H hH hw
    apply sub_eq_zero.mp
    apply hinj (H - H₀) ((edgeVariations n).sub_mem hH h₀)
    rw [Matrix.sub_mul, (edge_same_load_iff B _ H₀ T hH h₀ hs).mp hw, sub_self]

theorem edge_readout (B H T Y R : Matrix n n ℝ) (hH : isSymmOffDiag H)
    (hY : isSymmOffDiag Y) (ht : edgeStiffness (capacityCore B) H = T)
    (hr : edgeStiffness (capacityCore B) Y = R) :
    trace (R.transpose * H) = trace (Y.transpose * T) := by
  subst T R
  rw [← trace_transpose ((edgeStiffness _ Y).transpose * H), transpose_mul,
    transpose_transpose, edge_pairing B H Y hH hY, edge_pairing B Y H hY hH,
    ← trace_transpose ((H * B).transpose * (Y * B)), transpose_mul, transpose_transpose]

theorem edge_readout_free (B H₀ T R : Matrix n n ℝ) (h₀ : isSymmOffDiag H₀)
    (hs : edgeStiffness (capacityCore B) H₀ = T) (hR : isSymmOffDiag R)
    (hno : ¬ ∃ Y, isSymmOffDiag Y ∧ edgeWeak (capacityCore B) Y R) :
    ∃ K : Matrix n n ℝ, isSymmOffDiag K ∧ K * B = 0 ∧
      ∀ r : ℝ, ∃ a : ℝ, isSymmOffDiag (H₀ + a • K) ∧
        edgeWeak (capacityCore B) (H₀ + a • K) T ∧ trace (R.transpose * (H₀ + a • K)) = r := by
  obtain ⟨K, hK, hz, hp, _⟩ := (edge_impossible_iff B R hR).mp hno
  have ht : 0 < trace (R.transpose * K) := by
    rw [← trace_transpose (R.transpose * K), transpose_mul, transpose_transpose]
    exact hp
  refine ⟨K, hK, hz, fun r => ?_⟩
  let a := (r - trace (R.transpose * H₀)) / trace (R.transpose * K)
  have hd : isSymmOffDiag (H₀ + a • K) :=
    (edgeVariations n).add_mem h₀ ((edgeVariations n).smul_mem a hK)
  refine ⟨a, hd, (edge_same_load_iff B _ H₀ T hd h₀ hs).mpr ?_, ?_⟩
  · rw [Matrix.add_mul, Matrix.smul_mul, hz, smul_zero, add_zero]
  · rw [Matrix.mul_add, Matrix.mul_smul, trace_add, trace_smul, smul_eq_mul]
    unfold a
    rw [div_mul_cancel₀ _ ht.ne']
    ring

/-- Exact criterion for an independently reproducible linear reading.
The converse uses a second solution with reading larger by one. -/
theorem edge_readout_iff (B H₀ T R : Matrix n n ℝ) (h₀ : isSymmOffDiag H₀)
    (hs : edgeStiffness (capacityCore B) H₀ = T) (hR : isSymmOffDiag R) :
    (∀ H, isSymmOffDiag H → edgeWeak (capacityCore B) H T →
      trace (R.transpose * H) = trace (R.transpose * H₀)) ↔
    ∃ Y, isSymmOffDiag Y ∧ edgeWeak (capacityCore B) Y R := by
  constructor
  · intro hf
    by_contra hno
    obtain ⟨K, _, _, hall⟩ := edge_readout_free B H₀ T R h₀ hs hR hno
    obtain ⟨a, hd, hw, hr⟩ := hall (trace (R.transpose * H₀) + 1)
    rw [hf _ hd hw] at hr
    linarith
  · rintro ⟨Y, hY, hy⟩ H hH hw
    have hT := hs ▸ edge_stiffness_output (capacityCore B) H₀
    have he := (edge_weak_iff _ _ _ hY hR).mp hy
    rw [edge_readout B H T Y R hH hY ((edge_weak_iff _ _ _ hH hT).mp hw) he,
      edge_readout B H₀ T Y R h₀ hY hs he]

end

def edgeLeakP : Matrix (Fin 2) (Fin 2) ℝ :=
  ![![0, 1], ![1, 0]]

def edgeLeakH : Matrix (Fin 2) (Fin 2) ℝ :=
  ![![0, 1], ![1, 0]]

theorem edge_projection_prevents_scalar_leakage :
    (edgeLeakH * edgeLeakP + edgeLeakP * edgeLeakH) 0 0 ≠ 0 := by
  norm_num [edgeLeakH, edgeLeakP, Matrix.add_apply, Matrix.mul_apply]

/-! ## Two sites

Use the same exchange as in the original leakage example. Every permitted
variation has only one independent entry. Testing that entry classifies
the sign for *every* P, including the two indefinite controls below.
-/

theorem edge_exchange_admissible : isSymmOffDiag edgeLeakH := by
  constructor
  · ext i j
    fin_cases i <;> fin_cases j <;> rfl
  · intro i
    fin_cases i <;> rfl

theorem edge_two_site (P H : Matrix (Fin 2) (Fin 2) ℝ) (hH : isSymmOffDiag H) :
    edgeStiffness P H = (trace P / 2) • H := by
  have hs : H 1 0 = H 0 1 := congr_fun (congr_fun hH.1 0) 1
  ext i j
  fin_cases i <;> fin_cases j <;>
    norm_num [edgeStiffness, symmOffDiagPart, Matrix.mul_apply, Fin.sum_univ_two,
      trace_fin_two, hH.2, hs] <;> ring

theorem edge_two_site_energy (P H : Matrix (Fin 2) (Fin 2) ℝ) (hH : isSymmOffDiag H) :
    trace (H * edgeStiffness P H) = trace P * (H 0 1) ^ 2 := by
  have hs : H 1 0 = H 0 1 := congr_fun (congr_fun hH.1 0) 1
  rw [edge_two_site P H hH, Matrix.mul_smul, trace_smul, trace_fin_two (H * H)]
  simp only [smul_eq_mul, Matrix.mul_apply, Fin.sum_univ_two, hH.2, hs]
  ring

theorem edge_two_site_nonneg_iff (P : Matrix (Fin 2) (Fin 2) ℝ) :
    (∀ H, isSymmOffDiag H → 0 ≤ trace (H * edgeStiffness P H)) ↔ 0 ≤ trace P := by
  constructor
  · intro h
    have he := h edgeLeakH edge_exchange_admissible
    rw [edge_two_site_energy P _ edge_exchange_admissible] at he
    simpa [edgeLeakH] using he
  · intro hp H hH
    rw [edge_two_site_energy P H hH]
    exact mul_nonneg hp (sq_nonneg _)

/-- A negative scalar P flips the sign. A negative diagonal entry alone
does not force a negative edge energy, even though it excludes BBᵀ. -/
theorem edge_two_site_signs :
    let N : Matrix (Fin 2) (Fin 2) ℝ := -1
    let D : Matrix (Fin 2) (Fin 2) ℝ := !![-1, 0; 0, 2]
    (¬ ∃ B, D = capacityCore B) ∧
    (∀ H, isSymmOffDiag H →
      trace (H * edgeStiffness N H) = -2 * (H 0 1)^2 ∧
      trace (H * edgeStiffness D H) = (H 0 1)^2) ∧
    trace (edgeLeakH * edgeStiffness N edgeLeakH) < 0 ∧
    (∀ H, isSymmOffDiag H → 0 ≤ trace (H * edgeStiffness D H)) := by
  intro N D
  refine ⟨?_, ?_, ?_, (edge_two_site_nonneg_iff D).mpr ?_⟩
  · rintro ⟨B, he⟩
    have hi := congr_fun (congr_fun he 0) 0
    norm_num [D, capacityCore, Matrix.mul_apply, Fin.sum_univ_two] at hi
    nlinarith [sq_nonneg (B 0 0), sq_nonneg (B 0 1)]
  · intro H hH
    rw [edge_two_site_energy N H hH, edge_two_site_energy D H hH]
    norm_num [N, D, trace_fin_two]
  · rw [edge_two_site_energy N _ edge_exchange_admissible]
    norm_num [N, trace_fin_two, edgeLeakH]
  · norm_num [D, trace_fin_two]

def edgeLeakB : Matrix (Fin 2) (Fin 2) ℝ := !![1, 0; 1, 0]

/-- Positive semidefinite capacity still leaks. The same singular B
nevertheless gives a bijective operator on the permitted variations. -/
theorem edge_capacity_leakage :
    let H := edgeLeakH
    let P := capacityCore edgeLeakB
    let M := H * P + P * H
    P = !![1, 1; 1, 1] ∧ M = (2 : ℝ) • P ∧ (∀ i, M i i = 2) ∧
      symmOffDiagPart M = (2 : ℝ) • H ∧
      trace ((symmOffDiagPart M).transpose * symmOffDiagPart M) = 8 ∧
      trace (H * edgeStiffness P H) = 2 ∧
      ∀ X, isSymmOffDiag X → edgeStiffness P X = X := by
  intro H P M
  have hp : P = !![1, 1; 1, 1] := by
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp only [P, capacityCore, Matrix.mul_apply, Fin.sum_univ_two, transpose_apply] <;>
      norm_num [edgeLeakB]
  have hm : M = (2 : ℝ) • P := by
    unfold M
    rw [hp]
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp only [Matrix.add_apply, Matrix.mul_apply, Fin.sum_univ_two, smul_apply, smul_eq_mul] <;>
      norm_num [H, edgeLeakH]
  have hs : symmOffDiagPart M = (2 : ℝ) • H := by
    rw [hm, hp]
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [symmOffDiagPart, H, edgeLeakH]
  have hall (X) (hx : isSymmOffDiag X) : edgeStiffness P X = X := by
    rw [edge_two_site P X hx, hp]
    norm_num [trace_fin_two]
  have hn : trace (H * H) = 2 := by
    norm_num [H, edgeLeakH, trace_fin_two, Matrix.mul_apply, Fin.sum_univ_two]
  refine ⟨hp, hm, ?_, hs, ?_, ?_, hall⟩
  · intro i
    rw [hm, hp]
    fin_cases i <;> norm_num
  · rw [hs, transpose_smul, show H.transpose = H from edge_exchange_admissible.1,
      Matrix.smul_mul, Matrix.mul_smul, trace_smul, trace_smul, hn]
    norm_num
  · rw [hall _ edge_exchange_admissible, hn]

/-- The zero probe hides an inadmissible input. At B = I its diagonal
is lost by the projection, so its putative energy identity fails. -/
theorem edge_diagonal_failure :
    let I : Matrix (Fin 2) (Fin 2) ℝ := 1
    trace (I * symmOffDiagPart 0) = trace (I * 0) ∧
      (¬ ∀ M, trace (I * symmOffDiagPart M) = trace (I * M)) ∧
      trace (I * edgeStiffness (capacityCore I) I) = 0 ∧
      trace ((I * I).transpose * (I * I)) = 2 := by
  intro I
  have hz : symmOffDiagPart (0 : Matrix (Fin 2) (Fin 2) ℝ) = 0 := by
    ext i j
    simp [symmOffDiagPart]
  refine ⟨by rw [hz], ?_, ?_, ?_⟩
  · rw [symmOffDiag_projection_trace_iff]
    intro hi
    simpa [I] using hi.2 0
  · have he := edge_stiffness_output (capacityCore I) I
    rw [show I * edgeStiffness (capacityCore I) I = edgeStiffness (capacityCore I) I
      from Matrix.one_mul _, trace_fin_two, he.2, he.2, add_zero]
  · norm_num [I, trace_fin_two]

/-- Three sites, numbered 0, 1, 2. The same nonzero load fixes entries
01 and 02 exactly, leaves 12 wholly free, and the missing direction is
itself an impossible load. B, H and K are fixed before the tests. -/
theorem edge_three_site :
    let B : Matrix (Fin 3) (Fin 3) ℝ := Matrix.single 0 0 1
    let H : Matrix (Fin 3) (Fin 3) ℝ := Matrix.single 0 1 1 + Matrix.single 1 0 1
    let K : Matrix (Fin 3) (Fin 3) ℝ := Matrix.single 1 2 1 + Matrix.single 2 1 1
    let T := (1/2 : ℝ) • H
    (∀ G, isSymmOffDiag G → (edgeWeak (capacityCore B) G T ↔ G 0 1 = 1 ∧ G 0 2 = 0)) ∧
      (∀ r : ℝ, let G := H + r • K
        isSymmOffDiag G ∧ G 1 2 = r ∧ G * B = H * B ∧ edgeStiffness (capacityCore B) G = T) ∧
      (¬ ∃ G, isSymmOffDiag G ∧ edgeWeak (capacityCore B) G K) := by
  intro B H K T
  have hH : isSymmOffDiag H := by
    constructor
    · unfold H
      rw [transpose_add, transpose_single, transpose_single, add_comm]
    · intro i
      fin_cases i <;> simp (config := { decide := true }) [H]
  have hK : isSymmOffDiag K := by
    constructor
    · unfold K
      rw [transpose_add, transpose_single, transpose_single, add_comm]
    · intro i
      fin_cases i <;> simp (config := { decide := true }) [K]
  have hu : (1 : Fin 3) ≠ 0 := by decide
  have hv : (2 : Fin 3) ≠ 0 := by decide
  have hd : H 1 0 = 1 := by simp (config := { decide := true }) [H]
  have he0 : H 2 0 = 0 := by simp (config := { decide := true }) [H]
  have he1 : K 1 2 = 1 := by simp (config := { decide := true }) [K]
  have hb : capacityCore B = B := by
    simp [capacityCore, B]
  have hk : K * B = 0 := by
    simp [B, K, Matrix.add_mul, hu, hv]
  have hs : H * B + B * H = H := by
    simp [B, H, Matrix.add_mul, Matrix.mul_add, hu, hu.symm, add_comm]
  have hfix : symmOffDiagPart H = H := by
    apply Matrix.ext_iff_trace_mul_right.mpr
    intro M
    exact (symmOffDiag_projection_adjoint H M).symm.trans
      (symmOffDiag_projection_trace_transparent H M hH)
  have ht : edgeStiffness (capacityCore B) H = T := by
    unfold T
    rw [hb, edgeStiffness, hs, hfix]
  refine ⟨?_, ?_, ?_⟩
  · intro G hg
    rw [edge_same_load_iff B G H T hg hH ht]
    have h1 : G 1 0 = G 0 1 := congr_fun (congr_fun hg.1 0) 1
    have h2 : G 2 0 = G 0 2 := congr_fun (congr_fun hg.1 0) 2
    constructor
    · intro he
      have hx := congr_fun (congr_fun he 1) 0
      have hy := congr_fun (congr_fun he 2) 0
      simp only [B, mul_single_apply_same, mul_one, h1, h2] at hx hy
      exact ⟨hx.trans hd, hy.trans he0⟩
    · rintro ⟨hx, hy⟩
      ext i j
      by_cases hj : j = 0
      · subst j
        simp only [B, mul_single_apply_same, mul_one]
        fin_cases i
        · exact (hg.2 0).trans (hH.2 0).symm
        · exact h1.trans (hx.trans hd.symm)
        · exact h2.trans (hy.trans he0.symm)
      · simp [B, hj]
  · intro r G
    have hg : isSymmOffDiag G :=
      (edgeVariations (Fin 3)).add_mem hH ((edgeVariations (Fin 3)).smul_mem r hK)
    have he : G * B = H * B := by
      unfold G
      rw [Matrix.add_mul, Matrix.smul_mul, hk, smul_zero, add_zero]
    refine ⟨hg, ?_, he, ((edge_load_iff B G H hg hH).mpr he).trans ht⟩
    simp (config := { decide := true }) [G, H, he1]
  · intro hex
    have hz := (edge_solvable_iff B K hK).mp hex K hK hk
    have hn : K ≠ 0 := by
      intro he
      have hi := congr_fun (congr_fun he 1) 2
      rw [he1, Matrix.zero_apply] at hi
      exact one_ne_zero hi
    exact hn ((trace_transpose_mul_self_eq_zero_iff K).mp hz)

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
