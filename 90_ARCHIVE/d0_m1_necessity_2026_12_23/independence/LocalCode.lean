import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.LinearAlgebra.Dimension.Constructions
import Mathlib.LinearAlgebra.FiniteDimensional.Basic

/-! Single use of a port with one missing binary output. The matrices of
the second port tested on w,w and w,v are enough. An upper bound on all
complex codewords follows without fixing the prefix or a decoding basis. -/
namespace D0.Independent
noncomputable section
open scoped ComplexConjugate
open Finset

namespace LocalCode
variable {I J : Type} [Fintype I]

def test (d : I → ℝ) (y x : I → ℂ) : ℂ :=
  ∑ i, d i * (x i * conj (y i))

theorem null {d : I → ℝ} (pos : ∀ i, 0 ≤ d i) (y : I → ℂ) :
    test d y y = 0 ↔ ∀ i, d i ≠ 0 → y i = 0 := by
  have eq : test d y y = ↑(∑ i, d i * Complex.normSq (y i)) := by
    simp only [test,Complex.mul_conj,Complex.ofReal_sum,Complex.ofReal_mul]
  rw [eq,Complex.ofReal_eq_zero,sum_eq_zero_iff_of_nonneg (fun i _ =>
    mul_nonneg (pos i) (Complex.normSq_nonneg _))]
  simp only [mem_univ,forall_true_left,mul_eq_zero,Complex.normSq_eq_zero]
  exact forall_congr' fun i => or_iff_not_imp_left

variable [Fintype J]
theorem sum_test (d : I → ℝ) (y : I → ℂ) (x : J → I → ℂ) (a : J → ℂ)
    (zero : ∀ i, (∑ j, a j * x j i) = 0) : (∑ j, a j * test d y (x j)) = 0 := by
  simp only [test,mul_sum]
  rw [sum_comm]
  apply sum_eq_zero
  intro i _
  have step (j : J) : a j * (d i * (x j i * conj (y i))) =
      (d i * conj (y i)) * (a j * x j i) := by ac_rfl
  simp_rw [step, ← mul_sum,zero,mul_zero]

/-- These are the off-diagonal matrix elements of the identity and
two hidden operators. Inputs need not be products across prefix and letter. -/
structure Orthogonal (d : I → ℝ) (u y : J → I → ℂ) : Prop where
  pos : ∀ i, 0 ≤ d i
  unit : ∀ j, test 1 (u j) (u j) + test 1 (y j) (y j) = 1
  off : ∀ j k, k ≠ j → test 1 (u j) (u k) + test 1 (y j) (y k) = 0
  wy : ∀ j k, k ≠ j → test d (y j) (y k) = 0
  wu : ∀ j k, k ≠ j → test d (y j) (u k) = 0

def head (d : I → ℝ) (u y : J → I → ℂ) (j : J) : I → ℂ :=
  if test d (y j) (y j) = 0 then u j else y j

def pack (d : I → ℝ) (u y : J → I → ℂ) (j : J) :
    (I ⊕ {i // d i = 0}) → ℂ :=
  Sum.elim (head d u y j) fun i => y j i.val

namespace Orthogonal
variable {d : I → ℝ} {u y : J → I → ℂ} (h : Orthogonal d u y)
include h

theorem active (a : J → ℂ) (zero : ∀ i, (∑ j, a j * head d u y j i) = 0)
    (j : J) (hit : test d (y j) (y j) ≠ 0) : a j = 0 := by
  have s := sum_test d (y j) _ a zero
  rw [sum_eq_single j] at s
  · rw [head,if_neg hit] at s
    exact (mul_eq_zero.mp s).resolve_right hit
  · intro k _ ne
    unfold head
    split <;> simp only [h.wu j k ne,h.wy j k ne,mul_zero]
  · simp

theorem independent : LinearIndependent ℂ (pack d u y) := by
  rw [Fintype.linearIndependent_iff]
  intro a relation
  have left (i : I) : (∑ j, a j * head d u y j i) = 0 := by
    simpa only [sum_apply,Pi.smul_apply,pack,Sum.elim_inl,smul_eq_mul,Pi.zero_apply]
      using congrFun relation (Sum.inl i)
  have right (i : I) : (∑ j, a j * y j i) = 0 := by
    by_cases hi : d i = 0
    · simpa only [sum_apply,Pi.smul_apply,pack,Sum.elim_inr,smul_eq_mul,Pi.zero_apply]
        using congrFun relation (Sum.inr ⟨i,hi⟩)
    apply sum_eq_zero
    intro j _
    by_cases gone : test d (y j) (y j) = 0
    · rw [(null h.pos _).mp gone i hi,mul_zero]
    rw [h.active a left j gone,zero_mul]
  have upper (i : I) : (∑ j, a j * u j i) = 0 := by
    rw [← left i]
    refine sum_congr rfl fun j _ => ?_
    unfold head
    split
    · rfl
    · next nz => simp only [h.active a left j nz,zero_mul]
  intro j
  have s := congrArg₂ (· + ·) (sum_test 1 (u j) _ a upper) (sum_test 1 (y j) _ a right)
  dsimp only at s
  rw [← sum_add_distrib,sum_eq_single j] at s
  · simpa only [← mul_add,h.unit,mul_one,add_zero] using s
  · intro k _ ne
    rw [← mul_add,h.off j k ne,mul_zero]
  · simp

theorem count : Fintype.card J ≤ Fintype.card I + Fintype.card {i // d i = 0} := by
  simpa only [Module.finrank_pi,Fintype.card_sum] using h.independent.fintype_card_le_finrank

theorem extra (more : Fintype.card I < Fintype.card J) : ∃ i, d i = 0 := by
  obtain ⟨⟨i,p⟩⟩ := Fintype.card_pos_iff.mp (show 0 < Fintype.card {i // d i = 0} by
    have bound := h.count
    omega)
  exact ⟨i,p⟩

end Orthogonal
end LocalCode
end
end D0.Independent
