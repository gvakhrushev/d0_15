import D0.Algebra.SedenionClifford8
import Mathlib.Analysis.Complex.Basic
import Mathlib.LinearAlgebra.Dimension.Constructions

/-!
# Which three spaces are independent?

Book 04 §04.8 distinguishes two conjugations and three choices of row.
For each row w the matrices x wᵀ, with x arbitrary, form a minimal left
ideal. Here the reflection-even projection of the vacuum row has support
at 0 and 4. Its two Brown rotations add coordinate 12. These three entries
alone recover the three columns x, and the two Brown maps permute the ideals.

The exact certificate checks the vacuum coordinates and the legacy rank
tests. No physical interpretation of the choice of row is assumed.
-/

namespace D0.Algebra.CliffordThreeFamilies

open Matrix D0.Algebra.SedenionBrownS3 D0.Algebra.SedenionClifford8
open Complex (I)

noncomputable section
abbrev V := Fin 16 → ℂ
abbrev Op := Matrix (Fin 16) (Fin 16) ℂ
abbrev Generation := Fin 3

def root : ℂ := (Real.sqrt 3 : ℝ)
lemma root_sq : root ^ 2 = 3 := by
  unfold root
  exact_mod_cast Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 3)

def unitCol (i : Fin 16) : V := Pi.single i 1

/-- The row at g = 0 is the conjugate of e₀ + i e₄. -/
def familyRow (g : Generation) : V :=
  unitCol 0 + (if g = 0 then -I else I / 2) • unitCol 4 +
    (if g = 0 then 0 else if g = 1 then I * root / 2 else -I * root / 2) • unitCol 12

/-- Collect independent coefficients in a single matrix. -/
def collect (n : ℕ) : (Generation → Fin n → ℂ) →ₗ[ℂ] Matrix (Fin n) (Fin 16) ℂ where
  toFun x := ∑ g, vecMulVec (x g) (familyRow g)
  map_add' x y := by simp [add_vecMulVec, Finset.sum_add_distrib]
  map_smul' c x := by simp [smul_vecMulVec, Finset.smul_sum]

theorem collect_injective (n : ℕ) : Function.Injective (collect n) := by
  intro x y eq
  funext g i
  have hs (j : Fin 16) := congrArg (fun A => A i j) eq
  have h0 := hs 0
  have h4 := hs 4
  have h12 := hs 12
  simp (config := { decide := true }) [collect, Fin.sum_univ_three, familyRow, unitCol, vecMulVec_apply] at h0 h4 h12
  have hI := Complex.I_ne_zero
  have hr : root ≠ 0 := by
    intro h
    have hh := root_sq
    rw [h] at hh
    norm_num at hh
  have hsum : x 0 i - (x 1 i + x 2 i) / 2 = y 0 i - (y 1 i + y 2 i) / 2 := by
    apply mul_left_cancel₀ hI
    linear_combination -h4
  have hdiff : x 1 i - x 2 i = y 1 i - y 2 i := by
    apply mul_left_cancel₀ (mul_ne_zero hI hr)
    linear_combination 2 * h12
  fin_cases g
  · linear_combination (norm := ring1!) h0 / 3 + 2 * hsum / 3
  · linear_combination (norm := ring1!) h0 / 3 - hsum / 3 + hdiff / 2
  · linear_combination (norm := ring1!) h0 / 3 - hsum / 3 - hdiff / 2

theorem collected_dim (n : ℕ) :
    Module.finrank ℂ (LinearMap.range (collect n)) = 3 * n := by
  rw [LinearMap.finrank_range_of_inj (collect_injective n), Module.finrank_pi_fintype]
  simp

theorem semi_spinor_total_dim_eq :
    Module.finrank ℂ (LinearMap.range (collect 8)) = 24 := collected_dim 8

theorem full_gen_total_dim_eq :
    Module.finrank ℂ (LinearMap.range (collect 16)) = 48 := collected_dim 16

/-- From any nonzero element in the ideal one can reach every other
element by left multiplication. -/
theorem cyclic_row (w x y : V) (hx : x ≠ 0) :
    ∃ A : Op, A * vecMulVec x w = vecMulVec y w := by
  obtain ⟨j,hj⟩ : ∃ j, x j ≠ 0 := Function.ne_iff.mp hx
  refine ⟨of fun i k => if k = j then y i / x j else 0, ?_⟩
  rw [mul_vecMulVec]
  congr 1
  ext i
  simp [mulVec, dotProduct, hj, ite_mul]

/-- Read the actual columns of the finite Q(√3) maps. -/
def readMap (f : SVec → SVec) : Op := of fun i j =>
  let t := (f (basisVec j))[i.val]!
  (t.1 : ℂ) + (t.2 : ℂ) * root

private theorem columns : ∀ i : Fin 16,
    (psi (basisVec 0))[i.val]! = (if i = 0 then q3Rat 1 else (0,0)) ∧
    (psi (basisVec 4))[i.val]! = (if i = 4 then q3MHalf else if i = 12 then q3MSqrt3Half else (0,0)) ∧
    (psi (basisVec 12))[i.val]! = (if i = 4 then q3PSqrt3Half else if i = 12 then q3MHalf else (0,0)) ∧
    (epsilon (basisVec 0))[i.val]! = (if i = 0 then q3Rat 1 else (0,0)) ∧
    (epsilon (basisVec 4))[i.val]! = (if i = 4 then q3Rat 1 else (0,0)) ∧
    (epsilon (basisVec 12))[i.val]! = (if i = 12 then q3Rat (-1) else (0,0)) := by
  decide +kernel

theorem brown_rows (g : Generation) :
    readMap psi *ᵥ familyRow g = familyRow (g + 1) ∧
    readMap epsilon *ᵥ familyRow g = familyRow (-g) := by
  have hm (f : SVec → SVec) (j : Fin 16) :
      readMap f *ᵥ unitCol j = (readMap f).col j := mulVec_single_one ..
  constructor <;> funext i <;>
    simp only [familyRow, mulVec_add, mulVec_smul, hm, Pi.add_apply, Pi.smul_apply,
      smul_eq_mul, Matrix.col_apply]
  all_goals
    rcases columns i with ⟨h0,h4,h12,e0,e4,e12⟩
    simp only [readMap, of_apply, h0, h4, h12, e0, e4, e12, unitCol, Pi.single_apply]
    fin_cases g <;> simp (config := { decide := true }) only [↓reduceIte]
    all_goals split_ifs <;> first
      | omega
      | (norm_num [q3Rat, q3MHalf, q3PSqrt3Half, q3MSqrt3Half] <;>
          ring_nf <;> simp [root_sq] <;> ring)

/-- Brown action by conjugation on the orbit of the reflection-even row ideal.
The coefficients x transform by the same action in every sector. -/
theorem brown_transport (g : Generation) (x : V) :
    readMap psi * vecMulVec x (familyRow g) * (readMap psi)ᵀ =
      vecMulVec (readMap psi *ᵥ x) (familyRow (g + 1)) ∧
    readMap epsilon * vecMulVec x (familyRow g) * (readMap epsilon)ᵀ =
      vecMulVec (readMap epsilon *ᵥ x) (familyRow (-g)) := by
  simp only [mul_vecMulVec, vecMulVec_mul, vecMul_transpose,
    (brown_rows g).1, (brown_rows g).2, and_self]

theorem clifford_three_independent_families_owner :
    Function.Injective (collect 16) ∧
    Module.finrank ℂ (LinearMap.range (collect 16)) = 48 ∧
    ∀ g : Generation, ∀ x y : V, x ≠ 0 →
      ∃ A : Op, A * vecMulVec x (familyRow g) = vecMulVec y (familyRow g) :=
  ⟨collect_injective _, full_gen_total_dim_eq, fun g => cyclic_row (familyRow g)⟩

end

/-- The integer ladders are twice the normalized ladders. Each of four
pairs contributes a factor four. This matrix is 256 times the projection. -/
def vacProj0 : CMat16 :=
  let p := fun j => cmMul (wittA j) (wittAdag j)
  cmMul (cmMul (cmMul (p 0) (p 1)) (p 2)) (p 3)

theorem vac_proj0_nonzero :
    vacProj0 ≠ cmZero ∧ vacProj0.re[0]! = 64 ∧
    cmMul vacProj0 vacProj0 = cmScaleReal 256 vacProj0 := by
  native_decide

/-- Zero-based indices. This is four times the normalized number bilinear. -/
def colorBivector (j k : Fin 3) : CMat16 :=
  cmMul (wittAdag ⟨j.val, by omega⟩) (wittA ⟨k.val, by omega⟩)

def hyperchargeOp : CMat16 :=
  let Nq := cmAdd (colorBivector 0 0) (cmAdd (colorBivector 1 1) (colorBivector 2 2))
  cmAdd (cmScaleReal (-1) Nq) (cmScaleReal 3 (cmMul (wittAdag 3) (wittA 3)))

/-- Candidate weak generator from the old dimension count. -/
def weakT3 : CMat16 := cmAdd (colorBivector 2 2) (cmScaleReal (-1) (colorBivector 1 1))

/-- A commuting weak factor must commute with the complexified color
operators. The proposed W already fails on E₁₂. -/
theorem clifford_single_gauge_sector_owner :
    let B := colorBivector 1 2
    cmMul weakT3 B ≠ cmMul B weakT3 ∧
    cmAdd (cmMul weakT3 B) (cmScaleReal (-1) (cmMul B weakT3)) = cmScaleReal (-8) B := by
  native_decide

end D0.Algebra.CliffordThreeFamilies
