import D0.Geometry.SceneCochainComplex
import D0.Topology.GenericTripartiteFirstHomologyRing
import Mathlib.LinearAlgebra.Matrix.Rank
import Mathlib.Tactic

/-!
# C1 — typed common carrier for the literal `K(9,11,13)` scene

This file keeps the unsigned A1 endpoint-sum operator and the signed
transitive incidence/current-divergence operator on the same literal edge
carrier.  The local symmetry is the product of independent within-zone
permutations.  Its edge action is pullback along the induced permutation of
`SceneEdge`; no second edge carrier is introduced.

The semantic firewall is intentional: `BPlus` is the unsigned A1
Weyl/Ward endpoint-sum operator, while `BMinus` is the signed current
 divergence.  This file does not import any TT wave/dynamics module.
-/

namespace D0.Geometry.SignlessSignedCommonCarrier

open BigOperators Matrix
open D0.Geometry.SceneCochainComplex
open D0.Topology.GenericTripartiteHomology

abbrev V9T := Fin 9
abbrev V11T := Fin 11
abbrev V13T := Fin 13

/-- Independent within-zone relabellings; zones are not mixed. -/
abbrev LocalRelabelling :=
  Equiv.Perm V9T × Equiv.Perm V11T × Equiv.Perm V13T

/-- The induced relabelling of the literal edge carrier. -/
def edgeRelabel (h : LocalRelabelling) : SceneEdge → SceneEdge
  | Sum.inl (x, y) => Sum.inl (h.1 x, h.2.1 y)
  | Sum.inr (Sum.inl (x, z)) => Sum.inr (Sum.inl (h.1 x, h.2.2 z))
  | Sum.inr (Sum.inr (y, z)) => Sum.inr (Sum.inr (h.2.1 y, h.2.2 z))

/-- Inverse of a product relabelling, componentwise. -/
def localRelabellingInv (h : LocalRelabelling) : LocalRelabelling :=
  (h.1.symm, (h.2.1.symm, h.2.2.symm))

/-- Pullback action on `SceneC1 = SceneEdge → ℚ`, written componentwise. -/
def sceneAction (h : LocalRelabelling) (X : SceneC1) : SceneC1 :=
  fun e => X (edgeRelabel (localRelabellingInv h) e)

/-- Pullback action on vertex fields. -/
def vertexAction (h : LocalRelabelling) (A : SceneC0) : SceneC0
  | Sum.inl x => A (Sum.inl (h.1.symm x))
  | Sum.inr (Sum.inl y) => A (Sum.inr (Sum.inl (h.2.1.symm y)))
  | Sum.inr (Sum.inr z) => A (Sum.inr (Sum.inr (h.2.2.symm z)))

/-- Literal unsigned A1 Weyl/Ward endpoint-sum operator. -/
def BPlus (X : SceneC1) : SceneC0 := fun v =>
  match v with
  | Sum.inl x =>
      (∑ y : V11T, X (Sum.inl (x, y))) +
        ∑ z : V13T, X (Sum.inr (Sum.inl (x, z)))
  | Sum.inr (Sum.inl y) =>
      (∑ x : V9T, X (Sum.inl (x, y))) +
        ∑ z : V13T, X (Sum.inr (Sum.inr (y, z)))
  | Sum.inr (Sum.inr z) =>
      (∑ x : V9T, X (Sum.inr (Sum.inl (x, z)))) +
        ∑ y : V11T, X (Sum.inr (Sum.inr (y, z)))

/-- Literal signed incidence/current divergence for `9 → 11 → 13`. -/
def BMinus (X : SceneC1) : SceneC0 := fun v =>
  match v with
  | Sum.inl x =>
      -(∑ y : V11T, X (Sum.inl (x, y))) -
        ∑ z : V13T, X (Sum.inr (Sum.inl (x, z)))
  | Sum.inr (Sum.inl y) =>
      (∑ x : V9T, X (Sum.inl (x, y))) -
        ∑ z : V13T, X (Sum.inr (Sum.inr (y, z)))
  | Sum.inr (Sum.inr z) =>
      (∑ x : V9T, X (Sum.inr (Sum.inl (x, z)))) +
        ∑ y : V11T, X (Sum.inr (Sum.inr (y, z)))

/-- Matrix form of the unsigned A1 endpoint-sum operator. -/
def BPlusMatrix : Matrix SceneVertex SceneEdge ℚ
  | Sum.inl x, Sum.inl (x', _) => if x = x' then 1 else 0
  | Sum.inl x, Sum.inr (Sum.inl (x', _)) => if x = x' then 1 else 0
  | Sum.inl _, Sum.inr (Sum.inr _) => 0
  | Sum.inr (Sum.inl y), Sum.inl (_, y') => if y = y' then 1 else 0
  | Sum.inr (Sum.inl _), Sum.inr (Sum.inl _) => 0
  | Sum.inr (Sum.inl y), Sum.inr (Sum.inr (y', _)) => if y = y' then 1 else 0
  | Sum.inr (Sum.inr _), Sum.inl _ => 0
  | Sum.inr (Sum.inr z), Sum.inr (Sum.inl (_, c')) => if z = c' then 1 else 0
  | Sum.inr (Sum.inr z), Sum.inr (Sum.inr (_, c')) => if z = c' then 1 else 0

def BPlusLin : SceneC1 →ₗ[ℚ] SceneC0 := BPlusMatrix.mulVecLin

def BMinusLin : SceneC1 →ₗ[ℚ] SceneC0 := sceneBoundary1.mulVecLin

theorem BPlus_eq_BPlusLin (X : SceneC1) : BPlus X = BPlusLin X := by
  funext v; rcases v with x | y | z
  · unfold BPlus BPlusLin Matrix.mulVecLin
    simp [Matrix.mulVec, dotProduct, BPlusMatrix, Fintype.sum_sum_type, Fintype.sum_prod_type]
    simp only [Finset.sum_ite_eq, Finset.mem_univ, if_true, one_mul, zero_mul, ite_mul, add_zero]
  · unfold BPlus BPlusLin Matrix.mulVecLin
    simp [Matrix.mulVec, dotProduct, BPlusMatrix, Fintype.sum_sum_type, Fintype.sum_prod_type]
    simp only [Finset.sum_ite_eq, Finset.mem_univ, if_true, one_mul, zero_mul, ite_mul, add_zero]
  · unfold BPlus BPlusLin Matrix.mulVecLin
    simp [Matrix.mulVec, dotProduct, BPlusMatrix, Fintype.sum_sum_type, Fintype.sum_prod_type]
    simp only [Finset.sum_ite_eq, Finset.mem_univ, if_true, one_mul, zero_mul, ite_mul, add_zero]

theorem BMinus_eq_BMinusLin (X : SceneC1) : BMinus X = BMinusLin X := by
  funext v; rcases v with x | y | z
  · unfold BMinus BMinusLin Matrix.mulVecLin
    simp [Matrix.mulVec, dotProduct, sceneBoundary1, boundary1, Fintype.sum_sum_type, Fintype.sum_prod_type]
    simp only [Finset.sum_ite_eq, Finset.mem_univ, if_true, neg_mul, one_mul, zero_mul, ite_mul, add_zero]
  · unfold BMinus BMinusLin Matrix.mulVecLin
    simp [Matrix.mulVec, dotProduct, sceneBoundary1, boundary1, Fintype.sum_sum_type, Fintype.sum_prod_type]
    simp only [Finset.sum_ite_eq, Finset.mem_univ, if_true, neg_mul, one_mul, zero_mul, ite_mul, add_zero]
  · unfold BMinus BMinusLin Matrix.mulVecLin
    simp [Matrix.mulVec, dotProduct, sceneBoundary1, boundary1, Fintype.sum_sum_type, Fintype.sum_prod_type]
    simp only [Finset.sum_ite_eq, Finset.mem_univ, if_true, neg_mul, one_mul, zero_mul, ite_mul, add_zero]

/-- The signed carrier agrees with the specialized incidence matrix action. -/
theorem BMinus_eq_sceneBoundary1_mulVec (X : SceneC1) :
    BMinus X = sceneBoundary1 *ᵥ X := by
  exact BMinus_eq_BMinusLin X

theorem BMinus_kernel_finrank :
    Module.finrank ℚ (LinearMap.ker BMinusLin) = 327 := by
  have h := LinearMap.finrank_range_add_finrank_ker BMinusLin
  have hdom : Module.finrank ℚ SceneC1 = 359 := by
    rw [Module.finrank_fintype_fun_eq_card]
    exact scene_carrier_cardinalities.2.1
  have hrange : Module.finrank ℚ (LinearMap.range BMinusLin) = 32 := by
    simpa [BMinusLin, Matrix.rank] using scene_boundary_ranks.1
  rw [hrange, hdom] at h
  omega

lemma BPlusMatrix_transpose_mulVec_inl (xi : SceneC0) (x : V9T) (y : V11T) :
    (BPlusMatrix.transpose *ᵥ xi) (Sum.inl (x, y)) = xi (Sum.inl x) + xi (Sum.inr (Sum.inl y)) := by
  simp [Matrix.mulVec, dotProduct, transpose_apply, BPlusMatrix, Fintype.sum_sum_type, Fintype.sum_prod_type]

lemma BPlusMatrix_transpose_mulVec_inr_inl (xi : SceneC0) (x : V9T) (z : V13T) :
    (BPlusMatrix.transpose *ᵥ xi) (Sum.inr (Sum.inl (x, z))) = xi (Sum.inl x) + xi (Sum.inr (Sum.inr z)) := by
  simp [Matrix.mulVec, dotProduct, transpose_apply, BPlusMatrix, Fintype.sum_sum_type, Fintype.sum_prod_type]

lemma BPlusMatrix_transpose_mulVec_inr_inr (xi : SceneC0) (y : V11T) (z : V13T) :
    (BPlusMatrix.transpose *ᵥ xi) (Sum.inr (Sum.inr (y, z))) = xi (Sum.inr (Sum.inl y)) + xi (Sum.inr (Sum.inr z)) := by
  simp [Matrix.mulVec, dotProduct, transpose_apply, BPlusMatrix, Fintype.sum_sum_type, Fintype.sum_prod_type]

theorem BPlus_transpose_injective :
    Function.Injective BPlusMatrix.transpose.mulVecLin := by
  rw [injective_iff_map_eq_zero]
  intro xi hxi
  funext v
  have h_val : ∀ e, (BPlusMatrix.transpose *ᵥ xi) e = 0 := by
    intro e; exact congr_fun hxi e
  rcases v with x | y | z
  · let e1 : SceneEdge := Sum.inl (x, (0 : V11T))
    let e2 : SceneEdge := Sum.inr (Sum.inl (x, (0 : V13T)))
    let e3 : SceneEdge := Sum.inr (Sum.inr ((0 : V11T), (0 : V13T)))
    have v1 : xi (Sum.inl x) + xi (Sum.inr (Sum.inl (0 : V11T))) = 0 := by
      rw [← BPlusMatrix_transpose_mulVec_inl]; exact h_val e1
    have v2 : xi (Sum.inl x) + xi (Sum.inr (Sum.inr (0 : V13T))) = 0 := by
      rw [← BPlusMatrix_transpose_mulVec_inr_inl]; exact h_val e2
    have v3 : xi (Sum.inr (Sum.inl (0 : V11T))) + xi (Sum.inr (Sum.inr (0 : V13T))) = 0 := by
      rw [← BPlusMatrix_transpose_mulVec_inr_inr]; exact h_val e3
    change xi (Sum.inl x) = 0
    linarith
  · let e1 : SceneEdge := Sum.inl ((0 : V9T), y)
    let e2 : SceneEdge := Sum.inr (Sum.inr (y, (0 : V13T)))
    let e3 : SceneEdge := Sum.inr (Sum.inl ((0 : V9T), (0 : V13T)))
    have v1 : xi (Sum.inl (0 : V9T)) + xi (Sum.inr (Sum.inl y)) = 0 := by
      rw [← BPlusMatrix_transpose_mulVec_inl]; exact h_val e1
    have v2 : xi (Sum.inr (Sum.inl y)) + xi (Sum.inr (Sum.inr (0 : V13T))) = 0 := by
      rw [← BPlusMatrix_transpose_mulVec_inr_inr]; exact h_val e2
    have v3 : xi (Sum.inl (0 : V9T)) + xi (Sum.inr (Sum.inr (0 : V13T))) = 0 := by
      rw [← BPlusMatrix_transpose_mulVec_inr_inl]; exact h_val e3
    change xi (Sum.inr (Sum.inl y)) = 0
    linarith
  · let e1 : SceneEdge := Sum.inr (Sum.inl ((0 : V9T), z))
    let e2 : SceneEdge := Sum.inr (Sum.inr ((0 : V11T), z))
    let e3 : SceneEdge := Sum.inl ((0 : V9T), (0 : V11T))
    have v1 : xi (Sum.inl (0 : V9T)) + xi (Sum.inr (Sum.inr z)) = 0 := by
      rw [← BPlusMatrix_transpose_mulVec_inr_inl]; exact h_val e1
    have v2 : xi (Sum.inr (Sum.inl (0 : V11T))) + xi (Sum.inr (Sum.inr z)) = 0 := by
      rw [← BPlusMatrix_transpose_mulVec_inr_inr]; exact h_val e2
    have v3 : xi (Sum.inl (0 : V9T)) + xi (Sum.inr (Sum.inl (0 : V11T))) = 0 := by
      rw [← BPlusMatrix_transpose_mulVec_inl]; exact h_val e3
    change xi (Sum.inr (Sum.inr z)) = 0
    linarith

/-- The signless map has full row rank `33`. -/
theorem BPlus_rank : Matrix.rank BPlusMatrix = 33 := by
  have h := Matrix.rank_transpose BPlusMatrix
  rw [← h, Matrix.rank]
  rw [LinearMap.finrank_range_of_inj BPlus_transpose_injective]
  rw [Module.finrank_fintype_fun_eq_card]
  exact scene_carrier_cardinalities.1

/-- The actual unsigned linear owner has kernel dimension `326`. -/
theorem BPlus_kernel_finrank :
    Module.finrank ℚ (LinearMap.ker BPlusLin) = 326 := by
  have h := LinearMap.finrank_range_add_finrank_ker BPlusLin
  have hdom : Module.finrank ℚ SceneC1 = 359 := by
    rw [Module.finrank_fintype_fun_eq_card]
    exact scene_carrier_cardinalities.2.1
  have hrange : Module.finrank ℚ (LinearMap.range BPlusLin) = 33 := by
    simpa [BPlusLin, Matrix.rank] using BPlus_rank
  rw [hrange, hdom] at h
  omega

/-- The explicit C1 carrier map. -/
def U (X : SceneC1) : SceneC1 := fun e =>
  match e with
  | Sum.inl _ => X e
  | Sum.inr (Sum.inl _) => X e
  | Sum.inr (Sum.inr (y, _)) =>
      X e - (2 / 13 : ℚ) *
        ((∑ z' : V13T, X (Sum.inr (Sum.inr (y, z')))) -
          (1 / 11 : ℚ) *
            ∑ y' : V11T, ∑ z' : V13T,
              X (Sum.inr (Sum.inr (y', z'))))

/-- `U` is a linear operator on `SceneC1`. -/
def ULin : SceneC1 →ₗ[ℚ] SceneC1 where
  toFun := U
  map_add' X Y := by
    funext e
    rcases e with ⟨x, y⟩ | ⟨x, z⟩ | ⟨y, z⟩
    · rfl
    · rfl
    · simp only [U, Pi.add_apply, Finset.sum_add_distrib]
      ring
  map_smul' r X := by
    funext e
    rcases e with ⟨x, y⟩ | ⟨x, z⟩ | ⟨y, z⟩
    · rfl
    · rfl
    · simp only [U, Pi.smul_apply, smul_eq_mul, RingHom.id_apply]
      rw [← Finset.mul_sum, ← Finset.mul_sum]
      ring

theorem U_involutive (X : SceneC1) : U (U X) = X := by
  funext e
  rcases e with ⟨x, y⟩ | ⟨x, z⟩ | ⟨y, z⟩
  · rfl
  · rfl
  · simp only [U]
    let Ry (f : SceneC1) (y' : V11T) := ∑ z' : V13T, f (Sum.inr (Sum.inr (y', z')))
    let T (f : SceneC1) := ∑ y' : V11T, Ry f y'
    have hRy : ∀ y', Ry (U X) y' = Ry X y' - (2 / 13) * (13 * Ry X y' - (13 / 11) * T X) := by
      intro y'
      simp only [Ry, U]
      rw [Finset.sum_sub_distrib, Finset.sum_const]
      simp only [Finset.card_fin, nsmul_eq_mul]
      ring
    have hRy_simp : ∀ y', Ry (U X) y' = -Ry X y' + (2 / 11) * T X := by
      intro y'; rw [hRy y']; ring
    have hT : T (U X) = -T X + (2 / 11) * (11 * T X) := by
      simp only [T, hRy_simp]
      rw [Finset.sum_add_distrib, Finset.sum_const, Finset.sum_neg_distrib]
      simp only [Finset.card_fin, nsmul_eq_mul]
      ring
    have hT_simp : T (U X) = T X := by rw [hT]; ring
    simp only [hRy_simp, hT_simp]
    ring

/-- Standard inner product on `SceneC1`. -/
def inner (X Y : SceneC1) : ℚ := ∑ e, X e * Y e

/-- `U` is an isometry with respect to the standard inner product. -/
theorem U_isometry (X Y : SceneC1) : inner (U X) (U Y) = inner X Y := by
  simp only [inner, U, Fintype.sum_sum_type, Fintype.sum_prod_type]
  congr 1; congr 1
  let Sz (f : SceneC1) (y : V11T) := ∑ z : V13T, f (Sum.inr (Sum.inr (y, z)))
  let Tz (f : SceneC1) := ∑ y : V11T, Sz f y
  have h_block : ∑ y : V11T, ∑ z : V13T,
      (X (Sum.inr (Sum.inr (y, z))) - (2 / 13) * (Sz X y - (1 / 11) * Tz X)) *
      (Y (Sum.inr (Sum.inr (y, z))) - (2 / 13) * (Sz Y y - (1 / 11) * Tz Y)) =
      ∑ y : V11T, ∑ z : V13T, X (Sum.inr (Sum.inr (y, z))) * Y (Sum.inr (Sum.inr (y, z))) := by
    simp only [sub_mul, mul_sub, Sz, Tz, RingHom.id_apply]
    repeat rw [Finset.sum_sub_distrib]
    simp only [Finset.sum_mul, Finset.mul_sum, Finset.sum_const, Finset.card_fin, nsmul_eq_mul]
    field_simp; ring
  exact h_block

/-- The block-constant signed cycle mode. -/
def omega : SceneC1 := fun e =>
  match e with
  | Sum.inl _ => 13
  | Sum.inr (Sum.inl _) => -11
  | Sum.inr (Sum.inr _) => 9

theorem omega_norm : ∑ e : SceneEdge, (omega e) ^ 2 = 42471 := by native_decide

theorem omega_BMinus_zero : BMinus omega = 0 := by
  funext v; rcases v with x | y | z <;> (simp [BMinus, omega, Finset.sum_const]; ring)

/-- Orthogonality to the block-constant mode. -/
def omega_perp (X : SceneC1) : Prop := inner X omega = 0

def innerₗ (Y : SceneC1) : SceneC1 →ₗ[ℚ] ℚ where
  toFun X := inner X Y
  map_add' X1 X2 := by simp only [inner, Pi.add_apply, Finset.sum_add_distrib, add_mul]; ring
  map_smul' r X := by simp only [inner, Pi.smul_apply, smul_eq_mul, Finset.mul_sum, RingHom.id_apply]; ring

theorem T_of_omega_perp_ker_BMinus {X : SceneC1} (hB : BMinus X = 0) (hO : omega_perp X) :
    ∑ y : V11T, ∑ z : V13T, X (Sum.inr (Sum.inr (y, z))) = 0 := by
  let Sx := ∑ x : V9T, ∑ y : V11T, X (Sum.inl (x, y))
  let Sy := ∑ x : V9T, ∑ z : V13T, X (Sum.inr (Sum.inl (x, z)))
  let Sz := ∑ y : V11T, ∑ z : V13T, X (Sum.inr (Sum.inr (y, z)))
  have h1 : Sx + Sy = 0 := by
    have h := congrArg (fun f => ∑ x, f (Sum.inl x)) hB
    simp only [BMinus, Pi.zero_apply, Finset.sum_const_zero, Finset.sum_neg_distrib, Finset.sum_sub_distrib, Finset.sum_add_distrib] at h
    linarith
  have h2 : Sx - Sz = 0 := by
    have h := congrArg (fun f => ∑ y, f (Sum.inr (Sum.inl y))) hB
    simp only [BMinus, Pi.zero_apply, Finset.sum_const_zero, Finset.sum_neg_distrib, Finset.sum_sub_distrib, Finset.sum_add_distrib] at h
    linarith
  have h3 : 13 * Sx - 11 * Sy + 9 * Sz = 0 := by
    simp [omega_perp, omega, inner, Fintype.sum_sum_type, Fintype.sum_prod_type] at hO
    unfold Sx Sy Sz
    rw [← hO]
    ring
  linarith

theorem U_maps_ker_BMinus_to_ker_BPlus {X : SceneC1} (hB : BMinus X = 0) (hO : omega_perp X) :
    BPlus (U X) = 0 := by
  have hT := T_of_omega_perp_ker_BMinus hB hO
  funext v
  rcases v with x | y | z
  · simp [BPlus, U, Sum.inl]
    have h_val := congrFun hB (Sum.inl x)
    simp [BMinus] at h_val
    linarith
  · simp [BPlus, U, hT]
    have h_val := congrFun hB (Sum.inr (Sum.inl y))
    simp [BMinus] at h_val
    let Ry := ∑ z' : V13T, X (Sum.inr (Sum.inr (y, z')))
    have hsum : ∑ z : V13T, (X (Sum.inr (Sum.inr (y, z))) - (2 / 13) * Ry) = -Ry := by
      simp [Finset.sum_sub_distrib, Finset.sum_const, Ry]
      field_simp; ring
    simp [Fintype.sum_prod_type]
    linarith
  · simp [BPlus, U, hB]
    have h_val := congrFun hB (Sum.inr (Sum.inr z))
    simp [BMinus] at h_val; exact h_val

theorem U_maps_ker_BPlus_to_ker_BMinus {X : SceneC1} (hB : BPlus X = 0) :
    BMinus (U X) = 0 ∧ omega_perp (U X) := by
  let Sx := ∑ x, ∑ y, X (Sum.inl (x, y))
  let Sy := ∑ x, ∑ z, X (Sum.inr (Sum.inl (x, z)))
  let Sz := ∑ y, ∑ z, X (Sum.inr (Sum.inr (y, z)))
  have hSx : Sx = 0 := by
    have h1 := congrArg (fun f => ∑ x, f (Sum.inl x)) hB
    simp [BPlus, Finset.sum_add_distrib, Pi.zero_apply, Finset.sum_const_zero] at h1
    have h2 := congrArg (fun f => ∑ y, f (Sum.inr (Sum.inl y))) hB
    simp [BPlus, Finset.sum_add_distrib, Pi.zero_apply, Finset.sum_const_zero] at h2
    have h3 := congrArg (fun f => ∑ z, f (Sum.inr (Sum.inr z))) hB
    simp [BPlus, Finset.sum_add_distrib, Pi.zero_apply, Finset.sum_const_zero] at h3
    linarith
  have hSy : Sy = 0 := by
    have h1 := congrArg (fun f => ∑ x, f (Sum.inl x)) hB
    simp [BPlus, Finset.sum_add_distrib, Pi.zero_apply, Finset.sum_const_zero] at h1; linarith
  have hSz : Sz = 0 := by
    have h2 := congrArg (fun f => ∑ y, f (Sum.inr (Sum.inl y))) hB
    simp [BPlus, Finset.sum_add_distrib, Pi.zero_apply, Finset.sum_const_zero] at h2; linarith
  have hT : (∑ y', ∑ z', X (Sum.inr (Sum.inr (y', z')))) = 0 := hSz
  constructor
  · funext v
    rcases v with x | y | z
    · simp [BMinus, U, Sum.inl]
      have h_val := congrFun hB (Sum.inl x); simp [BPlus] at h_val; linarith
    · simp [BMinus, U, hT]
      have h_val := congrFun hB (Sum.inr (Sum.inl y))
      simp [BPlus] at h_val
      let Ry := ∑ z' : V13T, X (Sum.inr (Sum.inr (y, z')))
      have hsum : ∑ z : V13T, (X (Sum.inr (Sum.inr (y, z))) - (2 / 13) * Ry) = -Ry := by
        simp [Finset.sum_sub_distrib, Finset.sum_const, Ry]
        field_simp; ring
      simp [Fintype.sum_prod_type]
      linarith
    · simp [BMinus, U]; have h_val := congrFun hB (Sum.inr (Sum.inr z)); simp [BPlus] at h_val; exact h_val
  · simp [omega_perp, omega, inner, Fintype.sum_sum_type, Fintype.sum_prod_type]
    have hUz : ∑ y, ∑ z, (U X (Sum.inr (Sum.inr (y, z)))) = 0 := by
      simp only [U, hT, hSz, Finset.sum_sub_distrib, Finset.sum_const, Finset.card_fin, nsmul_eq_mul]
      ring
    unfold Sx Sy Sz at *; linarith

def KerBMinusPerp : Submodule ℚ SceneC1 :=
  (LinearMap.ker BMinusLin) ⊓ (LinearMap.ker (innerₗ omega))

/-- The kernel mapping isomorphism theorem. -/
noncomputable def ker_BPlus_iso_ker_BMinus_perp :
    LinearMap.ker BPlusLin ≃ₗ[ℚ] KerBMinusPerp where
  toFun X := ⟨U X.1, by
    have hB : BPlus X.1 = 0 := by
      have h' := LinearMap.mem_ker.mp X.2
      rw [← BPlus_eq_BPlusLin]; exact h'
    have h := U_maps_ker_BPlus_to_ker_BMinus hB
    constructor
    · rw [LinearMap.mem_ker, ← BMinus_eq_BMinusLin]; exact h.1
    · rw [LinearMap.mem_ker, innerₗ]; exact h.2⟩
  map_add' X Y := by
    ext e; dsimp
    rcases e with ⟨x, y⟩ | ⟨x, z⟩ | ⟨y, z⟩
    · simp only [U, Pi.add_apply, Submodule.coe_add]; rfl
    · simp only [U, Pi.add_apply, Submodule.coe_add]; rfl
    · simp only [U, Pi.add_apply, Submodule.coe_add, Finset.sum_add_distrib]; ring
  map_smul' r X := by
    ext e; dsimp
    rcases e with ⟨x, y⟩ | ⟨x, z⟩ | ⟨y, z⟩
    · simp only [U, Pi.smul_apply, Submodule.coe_smul, smul_eq_mul, RingHom.id_apply]; ring
    · simp only [U, Pi.smul_apply, Submodule.coe_smul, smul_eq_mul, RingHom.id_apply]; ring
    · simp only [U, Pi.smul_apply, Submodule.coe_smul, smul_eq_mul, Finset.mul_sum, RingHom.id_apply]; ring
  invFun Y := ⟨U Y.1, by
    have hB : BMinus Y.1 = 0 := by
      have h := LinearMap.mem_ker.mp Y.2.1
      rw [← BMinus_eq_BMinusLin]; exact h
    have hO : omega_perp Y.1 := by
      have := LinearMap.mem_ker.mp Y.2.2
      exact this
    have h := U_maps_ker_BMinus_to_ker_BPlus hB hO
    rw [LinearMap.mem_ker, ← BPlus_eq_BPlusLin]; exact h⟩
  left_inv X := by ext; exact U_involutive X.1
  right_inv Y := by ext; exact U_involutive Y.1

/-- Projection onto the matter-gravity sector. -/
def Pmg (Y : SceneC1) : SceneC1 := Y - ((inner Y omega) / 42471) • omega

theorem Pmg_omega_perp (Y : SceneC1) : omega_perp (Pmg Y) := by
  unfold omega_perp Pmg inner
  simp only [Pi.sub_apply, Pi.smul_apply, smul_eq_mul, Finset.sum_sub_distrib, Finset.sum_mul]
  have hnorm : ∑ e, omega e * omega e = 42471 := by
    simpa [pow_two] using omega_norm
  rw [show (∑ e, (inner Y omega / 42471 * omega e) * omega e) =
      (inner Y omega / 42471) * ∑ e, omega e * omega e by
        simp [mul_assoc, Finset.mul_sum]]
  rw [hnorm]
  field_simp; ring

theorem ker_BMinus_decomposition (Y : SceneC1) (hY : BMinus Y = 0) :
    Y = Pmg Y + ((inner Y omega) / 42471) • omega ∧
    BMinus (Pmg Y) = 0 ∧ omega_perp (Pmg Y) := by
  constructor
  · simp [Pmg]
  · constructor
    · simp only [Pmg, Pi.sub_apply, Pi.smul_apply, smul_eq_mul]
      have : BMinus (Y - (inner Y omega / 42471) • omega) = BMinus Y - (inner Y omega / 42471) • BMinus omega := by
        rw [BMinus_eq_BMinusLin, LinearMap.map_sub, LinearMap.map_smul, ← BMinus_eq_BMinusLin, ← BMinus_eq_BMinusLin]
      rw [this, hY, omega_BMinus_zero]; simp
    · exact Pmg_omega_perp Y

theorem Pmg_omega : Pmg omega = 0 := by
  unfold Pmg
  have hinner : inner omega omega = 42471 := by
    unfold inner
    simpa [pow_two] using omega_norm
  rw [hinner]
  ext e
  simp only [Pi.sub_apply, Pi.smul_apply, smul_eq_mul]
  field_simp
  ring

theorem Pmg_eq_self_of_omega_perp {Y : SceneC1} (h : omega_perp Y) : Pmg Y = Y := by
  unfold Pmg
  have h' : inner Y omega = 0 := h
  rw [h']
  simp

theorem Pmg_idempotent (Y : SceneC1) : Pmg (Pmg Y) = Pmg Y :=
  Pmg_eq_self_of_omega_perp (Pmg_omega_perp Y)

/-- Sum functional on the zone-11 coefficient space. -/
def rowCoeffSum : (V11T → ℚ) →ₗ[ℚ] ℚ where
  toFun a := ∑ y, a y
  map_add' a b := Finset.sum_add_distrib
  map_smul' r a := by simp [Finset.mul_sum]

/-- The centered coefficient subspace. -/
def CenteredRowCoeff : Submodule ℚ (V11T → ℚ) := LinearMap.ker rowCoeffSum

theorem CenteredRowCoeff_finrank : Module.finrank ℚ CenteredRowCoeff = 10 := by
  have h_range : LinearMap.range rowCoeffSum = ⊤ := by
    rw [LinearMap.range_eq_top]; intro r; use fun _ => r / 11
    dsimp [rowCoeffSum]; rw [Finset.sum_const, Finset.card_fin]
    norm_num; field_simp; ring
  have h := LinearMap.finrank_range_add_finrank_ker rowCoeffSum
  have h_dom : Module.finrank ℚ (V11T → ℚ) = 11 := by
    rw [Module.finrank_fintype_fun_eq_card]
    simp
  have h_r : Module.finrank ℚ (LinearMap.range rowCoeffSum) = 1 := by
    rw [h_range, finrank_top, Module.finrank_self ℚ]
  rw [h_r, h_dom] at h
  norm_num at h ⊢
  omega

/-- Embedding of centered coefficients into the edge space. -/
def rowCorrectionEmbed : CenteredRowCoeff →ₗ[ℚ] SceneC1 where
  toFun a e := match e with
    | Sum.inl _ => 0
    | Sum.inr (Sum.inl _) => 0
    | Sum.inr (Sum.inr (y, _)) => a.1 y
  map_add' a b := by
    funext e
    rcases e with ⟨x, y⟩ | ⟨x, z⟩ | ⟨y, z⟩
    · rfl
    · rfl
    · change (a + b).1 y = a.1 y + b.1 y
      rfl
  map_smul' r a := by
    funext e
    rcases e with ⟨x, y⟩ | ⟨x, z⟩ | ⟨y, z⟩
    · rfl
    · rfl
    · change (r • a).1 y = r * a.1 y
      rfl

theorem rowCorrectionEmbed_injective : Function.Injective rowCorrectionEmbed := by
  rw [← LinearMap.ker_eq_bot, LinearMap.ker_eq_bot']; intro a ha; ext y
  have h := congrFun ha (Sum.inr (Sum.inr (y, 0))); simpa using h

/-- The rank-10 space of centered row corrections on (11,13). -/
def RowCorrectionSpace : Submodule ℚ SceneC1 := LinearMap.range rowCorrectionEmbed

theorem RowCorrectionSpace_finrank : Module.finrank ℚ RowCorrectionSpace = 10 := by
  rw [RowCorrectionSpace, LinearMap.finrank_range_of_inj rowCorrectionEmbed_injective]
  exact CenteredRowCoeff_finrank

theorem U_minus_I_in_RowCorrectionSpace (X : SceneC1) : U X - X ∈ RowCorrectionSpace := by
  let a : V11T → ℚ := fun y => -(2 / 13) * (
    (∑ z', X (Sum.inr (Sum.inr (y, z')))) -
    (1 / 11) * ∑ y', ∑ z', X (Sum.inr (Sum.inr (y', z')))
  )
  have ha : a ∈ CenteredRowCoeff := by
    rw [CenteredRowCoeff, LinearMap.mem_ker]; dsimp [rowCoeffSum, a]
    simp only [Finset.sum_neg_distrib, Finset.mul_sum, Finset.sum_sub_distrib]
    simp only [Finset.sum_const, Finset.card_fin, nsmul_eq_mul]; field_simp; ring
  use ⟨a, ha⟩; funext e; rcases e with ⟨x, y⟩ | ⟨x, z⟩ | ⟨y, z⟩
  · dsimp [U, rowCorrectionEmbed, Pi.sub_apply]; ring
  · dsimp [U, rowCorrectionEmbed, Pi.sub_apply]; ring
  · dsimp [U, rowCorrectionEmbed, Pi.sub_apply]; ring

end D0.Geometry.SignlessSignedCommonCarrier
