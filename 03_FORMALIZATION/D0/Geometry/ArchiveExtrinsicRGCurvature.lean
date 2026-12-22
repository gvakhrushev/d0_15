import D0.Geometry.ArchiveSeamCurvatureScope
import Mathlib.LinearAlgebra.Matrix.Rank

/-! The isometric compression is a different construction from the unnormalized
cochain lift. Separate the general compression identity, its rank-one endpoint
case, and the product law for a sum of four independent copies. -/

namespace D0.Geometry.ArchiveExtrinsicRGCurvature

open Matrix ArchiveSeamCurvatureScope

section Compression

variable {n m : Type} [Fintype n] [Fintype m] [DecidableEq n] [DecidableEq m]
    (J : Matrix n m ℝ) (D : Matrix n n ℝ)

omit [DecidableEq m] in
theorem rg_curvature_identity :
    Jᵀ * D * (1 - J * Jᵀ) * D * J =
    Jᵀ * (D * D) * J - (Jᵀ * D * J) * (Jᵀ * D * J) := by
  simp only [Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, Matrix.mul_assoc]

def defectOperator := (1 - J * Jᵀ) * (D * J)

theorem projector_orthogonal_idempotent (hJ : Jᵀ * J = 1) :
    (1 - J * Jᵀ) * (1 - J * Jᵀ) = 1 - J * Jᵀ := by
  have e : (J*Jᵀ)*(J*Jᵀ) = J*Jᵀ := by
    rw [Matrix.mul_assoc, ← Matrix.mul_assoc Jᵀ J, hJ, Matrix.one_mul]
  simp only [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one,
    e, sub_self, sub_zero]

theorem rg_curvature_as_gram (hD : Dᵀ = D) (hJ : Jᵀ * J = 1) :
    (defectOperator J D)ᵀ * defectOperator J D =
      Jᵀ * (D * D) * J - (Jᵀ * D * J) * (Jᵀ * D * J) := by
  rw [← rg_curvature_identity, defectOperator, Matrix.transpose_mul, Matrix.transpose_mul,
    hD, Matrix.transpose_sub, Matrix.transpose_one, Matrix.transpose_mul,
    Matrix.transpose_transpose]
  simp only [Matrix.mul_assoc]
  rw [← Matrix.mul_assoc (1-J*Jᵀ) (1-J*Jᵀ), projector_orthogonal_idempotent J hJ]

end Compression

noncomputable section

/-- After orthogonal projection only one discarded direction couples to
the coarse degrees of freedom. The amplitude row v determines the Gram operator. -/
theorem rank_one_defect {n m : Type} [Fintype n] [Fintype m] [DecidableEq n] [DecidableEq m]
    (J : Matrix n m ℝ) (D : Matrix n n ℝ) (hD : Dᵀ = D) (hJ : Jᵀ * J = 1)
    (u : n → ℝ) (v : m → ℝ) (hu : u ⬝ᵥ u = 1)
    (h : defectOperator J D = vecMulVec u v) :
    Jᵀ * (D * D) * J - (Jᵀ * D * J) * (Jᵀ * D * J) = vecMulVec v v := by
  rw [← rg_curvature_as_gram J D hD hJ, h, show (vecMulVec u v)ᵀ = vecMulVec v u by
    ext; simp [vecMulVec_apply, mul_comm], vecMulVec_mul_vecMulVec, hu, one_smul]

/-- On L vertices and L edges, the first and last edge each enter
with coefficient 1/√2. The two endpoints are distinct for L ≥ 2. -/
def endpoint (L : ℕ) : Fin L × Bool → ℝ :=
  fun p => if p.2 = true ∧ (p.1.val = 0 ∨ p.1.val+1 = L) then Real.sqrt 2 / 2 else 0

def frozenGram (L : ℕ) := vecMulVec (endpoint L) (endpoint L)

theorem frozen1DExtrinsicInvariants (L : ℕ) (hL : 2 ≤ L) :
    (frozenGram L).rank = 1 ∧ (frozenGram L).trace = 1 := by
  let a : Fin L := ⟨0, by omega⟩
  let b : Fin L := ⟨L-1, by omega⟩
  have entry (i : Fin L) :
      (∑ j : Bool, endpoint L (i,j) * endpoint L (i,j)) =
        (if i = a then (1:ℝ)/2 else 0) + (if i = b then (1:ℝ)/2 else 0) := by
    have sq : Real.sqrt 2 / 2 * (Real.sqrt 2 / 2) = 1/2 := by
      nlinarith [Real.sq_sqrt (show (0:ℝ) ≤ 2 by norm_num)]
    simp [endpoint, Fin.ext_iff, a, b]
    split_ifs <;> first | norm_num [sq]; done | omega
  have tr : (frozenGram L).trace = 1 := by
    rw [frozenGram, trace_vecMulVec, dotProduct, Fintype.sum_prod_type]
    simp only [entry, Finset.sum_add_distrib]
    norm_num
  refine ⟨le_antisymm (rank_vecMulVec_le _ _) ?_, tr⟩
  by_contra! h
  have hz : (frozenGram L).rank = 0 := by omega
  rw [Matrix.rank, Submodule.finrank_eq_zero, LinearMap.range_eq_bot] at hz
  have hm : frozenGram L = 0 := by
    apply Matrix.ext_of_mulVec_single
    intro i
    exact congrArg (fun f => f (Pi.single i 1)) (hz.trans Matrix.mulVecLin_zero.symm)
  rw [hm, trace_zero] at tr
  norm_num at tr

theorem trace_twice {I : Type} [Fintype I] [DecidableEq I] (R : Matrix I I ℝ) :
    (twice R).trace = 2 * (Fintype.card I : ℝ) * R.trace := by
  simp only [twice, trace_add, trace_kronecker, trace_one]
  ring

theorem product_trace_4d (L : ℕ) (hL : 2 ≤ L) :
    (twice (twice (frozenGram L))).trace = 32 * (L : ℝ)^3 := by
  simp [trace_twice, (frozen1DExtrinsicInvariants L hL).2]
  ring

theorem product_trace_density_4d (L : ℕ) (hL : 2 ≤ L) :
    (twice (twice (frozenGram L))).trace / (16 * (L : ℝ)^4) = 2 / L := by
  rw [product_trace_4d L hL]
  have h : (0:ℝ) < L := by exact_mod_cast (show 0 < L by omega)
  field_simp
  ring

end

end D0.Geometry.ArchiveExtrinsicRGCurvature
