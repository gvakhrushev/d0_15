import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Tactic.Abel
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Module

/-! Constant generators cancel the first-order term of each transported
corner. The remaining GL variation inserts one symmetric matrix between
factors. This change of variables does not assume a Lorentz generator M. -/
namespace D0.Independent.Currents
open Matrix
noncomputable section

abbrev Mat := Matrix (Fin 4) (Fin 4) ℝ
abbrev Col := Matrix (Fin 4) Unit ℝ

def act (M W : Mat) := M*W + W*Mᵀ - M.trace • W
def strain (M H : Mat) := Mᵀ*H + H*M - M.trace • H
def choose (H D : Mat) := (1/2:ℝ) • (H*D) - ((H*D).trace/4) • (1:Mat)

theorem symmetric (M H : Mat) (h : Hᵀ = H) : (strain M H)ᵀ = strain M H := by
  simp only [strain,transpose_sub,transpose_add,transpose_mul,transpose_transpose,h,
    transpose_smul]
  rw [add_comm]

theorem tr (H D : Mat) : (choose H D).trace = -(H*D).trace/2 := by
  simp only [choose,trace_sub,trace_smul,smul_eq_mul,trace_one,Fintype.card_fin]
  norm_num
  ring

theorem right (H D : Mat) (h : Hᵀ = H) (i : H * H = 1) (d : Dᵀ = D) :
    strain (choose H D) H = D := by
  rw [strain,tr]
  have r : H*(H*D) = D := by rw [← mul_assoc,i,one_mul]
  have l : D*H*H = D := by rw [mul_assoc,i,mul_one]
  simp only [choose,transpose_sub,transpose_smul,transpose_mul,transpose_one,h,d,
    sub_mul,mul_sub,Matrix.smul_mul,Matrix.mul_smul,one_mul,mul_one,l,r]
  module

theorem kernel (M H : Mat) (i : H*H = 1) :
    strain M H = 0 ↔ Mᵀ*H+H*M = 0 := by
  have tr0 : (strain M H * H).trace = -2*M.trace := by
    have r : H*M*H = H*(M*H) := mul_assoc _ _ _
    have t : (H*M*H).trace = M.trace := by
      rw [r,trace_mul_comm,mul_assoc,i,mul_one]
    rw [strain,sub_mul,add_mul,Matrix.smul_mul,mul_assoc Mᵀ H H,i,mul_one,
      trace_sub,trace_add,t,trace_transpose,trace_smul,trace_one,Fintype.card_fin,smul_eq_mul]
    norm_num
    ring
  constructor
  · intro h
    rw [h,zero_mul,trace_zero] at tr0
    simpa only [strain,show M.trace = 0 by linarith,zero_smul,sub_zero] using h
  intro h
  rw [strain,h,zero_sub] at tr0 ⊢
  simp only [neg_mul,Matrix.smul_mul,i,trace_neg,trace_smul,trace_one,
    Fintype.card_fin,smul_eq_mul] at tr0
  norm_num at tr0
  rw [show M.trace = 0 by linarith,zero_smul,neg_zero]

theorem insert (M H U V : Mat) :
    act M U*H*V + U*H*act M V =
      act M (U*H*V) + U*strain M H*V := by
  simp only [act,strain,add_mul,sub_mul,mul_add,mul_sub,Matrix.smul_mul,Matrix.mul_smul,
    mul_assoc]
  abel

def skew (A : Mat) := (1/2:ℝ) • (A - Aᵀ)

theorem projection (P : Mat →ₗ[ℝ] ℝ) (odd : ∀ A, P Aᵀ = -P A) (A : Mat) :
    P (skew A) = P A := by
  rw [skew,map_smul,map_sub,odd,smul_eq_mul]
  ring

theorem translation (M : Mat) (B c : Col) (f : ℝ) :
    (M*B + f • B)*cᵀ + B*(M*c - (M.trace+f) • c)ᵀ = act M (B*cᵀ) := by
  rw [transpose_sub,transpose_smul,transpose_mul,Matrix.add_mul,Matrix.mul_sub,
    Matrix.mul_smul,Matrix.smul_mul,add_smul,act,Matrix.mul_assoc,Matrix.mul_assoc]
  abel

theorem cancellation (M W : Mat) (B c ξ : Col) (f : ℝ)
    (P : Mat →ₗ[ℝ] ℝ) (odd : ∀ A, P Aᵀ = -P A) :
    P (act M W-skew (B*ξᵀ)+(M*B+f • B)*cᵀ+B*(M*c-(M.trace+f) • c+ξ)ᵀ) =
      P (act M (W+B*cᵀ)) := by
  have a : act M (W+B*cᵀ) = act M W + act M (B*cᵀ) := by
    simp only [act,mul_add,add_mul,smul_add]
    abel
  rw [a,← translation M B c f,transpose_add,Matrix.mul_add B]
  simp only [map_add,map_sub,projection P odd]
  ring

end
end D0.Independent.Currents
