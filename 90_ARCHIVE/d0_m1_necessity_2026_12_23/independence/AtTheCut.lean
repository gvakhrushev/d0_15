import Mathlib.LinearAlgebra.Matrix.PosDef
import Mathlib.Analysis.Complex.Basic

/-! Compatibility of an amplitude and a *single trace* at its actual
isometric inclusion. The full response part of Book I §01.15 suffices.
No new measurement on the inaccessible port is required. -/
namespace D0.Independent.LocalCode
open Matrix
open scoped ComplexOrder
noncomputable section

section
variable {X Y : Type} [Fintype X] [Fintype Y] [DecidableEq X]
  {L : Matrix Y X ℂ} {A : Matrix Y Y ℂ} {S : Matrix X X ℂ}

theorem lift (iso : Lᴴ * L = 1) (old : Lᴴ * A = S * Lᴴ)
    (size : trace ((A * L)ᴴ * (A * L)) = trace (Sᴴ * S)) : A * L = L * S := by
  have base : Lᴴ * (A * L) = S := by
    rw [← Matrix.mul_assoc,old,Matrix.mul_assoc,iso,Matrix.mul_one]
  have same : Lᴴ * (L * S) = S := by rw [← Matrix.mul_assoc,iso,Matrix.one_mul]
  have e : (L * S)ᴴ * (A * L) = Sᴴ * S := by
    rw [conjTranspose_mul,Matrix.mul_assoc,base]
  have f : (A * L)ᴴ * (L * S) = Sᴴ * S := by
    simpa only [conjTranspose_mul,conjTranspose_conjTranspose] using congrArg conjTranspose e
  have g : (L * S)ᴴ * (L * S) = Sᴴ * S := by
    rw [conjTranspose_mul,Matrix.mul_assoc,same]
  rw [← sub_eq_zero,← trace_conjTranspose_mul_self_eq_zero_iff]
  rw [conjTranspose_sub,Matrix.sub_mul,Matrix.mul_sub,Matrix.mul_sub,e,f,g,
    sub_self,sub_zero,trace_sub,size,sub_self]

theorem trace_old (iso : Lᴴ * L = 1) (response : Lᴴ * (Aᴴ * A) = (Sᴴ * S) * Lᴴ) :
    trace ((A * L)ᴴ * (A * L)) = trace (Sᴴ * S) := by
  rw [conjTranspose_mul,← Matrix.mul_assoc,Matrix.mul_assoc Lᴴ Aᴴ A,response,
    Matrix.mul_assoc,iso,Matrix.mul_one]

theorem remote (iso : Lᴴ * L = 1) (old : Lᴴ * A = S * Lᴴ)
    (size : trace ((A * L)ᴴ * (A * L)) = trace (Sᴴ * S))
    {B : Matrix Y Y ℂ} (away : A * B = B * A) :
    S * (Lᴴ * B * L) = (Lᴴ * B * L) * S := by
  rw [← Matrix.mul_assoc,← Matrix.mul_assoc,← old,Matrix.mul_assoc Lᴴ A B,away,
    ← Matrix.mul_assoc Lᴴ B A,Matrix.mul_assoc,lift iso old size]
  simp only [Matrix.mul_assoc]

end

section
variable {I : Type} [DecidableEq I]
abbrev Act (I : Type) := Matrix (I × Bool) (I × Bool) ℂ

def side (d : I → ℝ) (a b : Bool) : Act I :=
  Matrix.of fun i j =>
    if i.1 = j.1 ∧ i.2 = a ∧ j.2 = b then (d i.1 : ℂ) else 0

variable [Fintype I] (d : I → ℝ) (S : Act I)

theorem components (a b : Bool) (h : S * side d a b = side d a b * S)
    (i j : I) (c e : Bool) :
    (if e = b then S (i,c) (j,a) * d j else 0) =
      (if c = a then (d i : ℂ) * S (i,b) (j,e) else 0) := by
  have eq := congrFun (congrFun h (i,c)) (j,e)
  simp only [Matrix.mul_apply,Fintype.sum_prod_type,side,of_apply,mul_ite,ite_mul,
    zero_mul,mul_zero,ite_and] at eq
  simpa only [Finset.sum_ite_eq',Finset.sum_ite_eq,Finset.mem_univ,if_true,
    ← Finset.ite_sum_zero,Fintype.sum_bool] using eq

def prefixOnly {I : Type} (S : Act I) :=
  ∃ P : Matrix I I ℂ, ∀ i j a b, S (i,a) (j,b) = if a = b then P i j else 0

variable (up : S * side d true false = side d true false * S)
    (down : S * side d false true = side d false true * S)

include up down in
theorem scalar (i j : I) (nz : 0 < d i + d j) :
    S (i,false) (j,true) = 0 ∧ S (i,true) (j,false) = 0 ∧
    S (i,true) (j,true) = S (i,false) (j,false) ∧
    (d i ≠ d j → S (i,false) (j,false) = 0) := by
  have pos : (d i : ℂ) + d j ≠ 0 := by exact_mod_cast nz.ne'
  have p := components _ _ _ _ up i j
  have q := components _ _ _ _ down i j
  have e := p true false
  have f := q false true
  simp only [if_true] at e f
  have same : S (i,true) (j,true) = S (i,false) (j,false) := by
    apply mul_left_cancel₀ pos
    rw [add_mul,add_mul,← f,← e,mul_comm (d j : ℂ) _,mul_comm (d j : ℂ) _,add_comm]
  refine ⟨?_,?_,same,?_⟩
  · apply (mul_eq_zero.mp (show ((d i : ℂ) + d j) * S (i,false) (j,true) = 0 from ?_)).resolve_left pos
    have s := p false false
    have t := p true true
    simp only [if_true,Bool.false_eq_true,Bool.true_eq_false,if_false] at s t
    rw [add_mul,← t,mul_comm (d j : ℂ),s,zero_add]
  · apply (mul_eq_zero.mp (show ((d i : ℂ) + d j) * S (i,true) (j,false) = 0 from ?_)).resolve_left pos
    have s := q true true
    have t := q false false
    simp only [if_true,Bool.false_eq_true,Bool.true_eq_false,if_false] at s t
    rw [add_mul,← t,mul_comm (d j : ℂ),s,zero_add]
  · intro ne
    rw [same,mul_comm (S _ _)] at e
    by_contra w
    exact ne (Complex.ofReal_injective (mul_right_cancel₀ w e.symm))

include up down in
theorem blind (live : ∀ i, 0 < d i) : prefixOnly S := by
  refine ⟨Matrix.of fun i j => S (i,false) (j,false),fun i j a b => ?_⟩
  obtain ⟨q,r,s,_⟩ := scalar d S up down i j (add_pos (live i) (live j))
  cases a <;> cases b <;> simp [q,r,s]

end
end
end D0.Independent.LocalCode
