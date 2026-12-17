import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Data.Real.StarOrdered
import Mathlib.LinearAlgebra.Matrix.Kronecker
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
An old bit chooses between the identity and exchange of the whole
released payload. The two preparations are independent. No division
by either success probability is used, even at empty stages.
-/

open Matrix
open scoped Kronecker

namespace D0TagExchange

variable {n r l : Type*} [Fintype n] [Fintype r] [Fintype l]

section Pair

variable [DecidableEq n]

def exchange (n : Type*) [DecidableEq n] : Matrix (n × n) (n × n) ℝ :=
  of fun i j => if i.swap = j then 1 else 0

omit [Fintype n] in
theorem self_adjoint : (exchange n)ᴴ = exchange n := by
  ext ⟨i,j⟩ ⟨k,o⟩
  simp only [exchange, conjTranspose_apply, of_apply, Prod.swap_prod_mk, star_trivial]
  simp [eq_comm, and_comm]

theorem self_inverse : exchange n * exchange n = 1 := by
  ext i j
  simp only [exchange, Matrix.mul_apply, of_apply, ite_mul, one_mul, zero_mul,
    Finset.sum_ite_eq, Finset.mem_univ, if_true, Prod.swap_swap, Matrix.one_apply]

theorem exchange_trace (A B : Matrix n n ℝ) :
    trace (exchange n * (A ⊗ₖ B)) = trace (A*B) := by
  simp [trace, Matrix.mul_apply, exchange, Fintype.sum_prod_type, kroneckerMap_apply]
  rw [Finset.sum_comm]

/-- Error effect for the other golden column after either input bit. -/
noncomputable def error (p : ℝ) (A : Matrix n n ℝ) :=
  p^3 * trace (((1-exchange n)ᴴ*(1-exchange n)) * (A ⊗ₖ A))

theorem observable (p : ℝ) (A : Matrix n n ℝ) :
    error p A = 2*p^3*((trace A)^2-trace (A*A)) := by
  unfold error
  rw [conjTranspose_sub, conjTranspose_one, self_adjoint,
    Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one,
    self_inverse, Matrix.sub_mul, Matrix.sub_mul, Matrix.sub_mul,
    Matrix.one_mul, trace_sub, trace_sub, trace_sub, trace_kronecker, exchange_trace]
  ring

end Pair

theorem purity (C : Matrix n r ℝ) :
    trace ((C*Cᴴ)*(C*Cᴴ)) ≤ (trace (C*Cᴴ))^2 := by
  have bound (i j : n) : (C*Cᴴ) i j * (C*Cᴴ) j i ≤ (C*Cᴴ) i i * (C*Cᴴ) j j := by
    have cs := Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (C i) (C j)
    simp only [Matrix.mul_apply, conjTranspose_apply, star_trivial]
    rw [show ∑ k, C j k * C i k = ∑ k, C i k * C j k from
        Finset.sum_congr rfl fun k _ => mul_comm _ _]
    simpa only [sq] using cs
  rw [sq, trace, trace, Finset.sum_mul]
  apply Finset.sum_le_sum
  intro i _
  rw [Finset.mul_sum, diag_apply, Matrix.mul_apply]
  exact Finset.sum_le_sum fun j _ => bound i j

/-- Count the two old header values in a single announced class.
Reference systems holding the preparation labels are outside this payload. -/
noncomputable def headers (p : ℝ) (A B : Matrix n n ℝ) :=
  fromBlocks (p • A) (0 : Matrix n n ℝ) 0 ((p^2) • B)

theorem block_trace (A B C D : Matrix n n ℝ) :
    trace (fromBlocks A B C D) = trace A + trace D := by
  simp only [trace, Fintype.sum_sum_type, diag_apply, fromBlocks_apply₁₁, fromBlocks_apply₂₂]

theorem split [DecidableEq n] (p : ℝ) (A B : Matrix n n ℝ) :
    error p (headers p A B) =
      4*p^6*trace A*trace B + p^2 * error p A + p^4 * error p B := by
  rw [observable, observable, observable, headers, fromBlocks_multiply,
    block_trace, block_trace]
  simp only [Matrix.mul_zero, add_zero, zero_add, trace_smul,
    Matrix.smul_mul, Matrix.mul_smul, smul_eq_mul]
  ring

theorem nonnegative [DecidableEq n] (p : ℝ) (hp : 0 < p) (C : Matrix n r ℝ) :
    0 ≤ error p (C*Cᴴ) := by
  rw [observable]
  exact mul_nonneg (by positivity) (sub_nonneg.mpr (purity C))

theorem lower [DecidableEq n] (p : ℝ) (hp : 0 < p) (A B : Matrix n r ℝ) :
    4*p^6*trace (A*Aᴴ)*trace (B*Bᴴ) ≤ error p (headers p (A*Aᴴ) (B*Bᴴ)) := by
  rw [split]
  have a := mul_nonneg (sq_nonneg p) (nonnegative p hp A)
  have b := mul_nonneg (show 0 ≤ p^4 by positivity) (nonnegative p hp B)
  linarith

section Select

variable [DecidableEq n]

theorem mass (Q B D : Matrix n n ℝ) (μ : ℝ)
    (full : PosSemidef (B*Bᴴ - μ • (1 : Matrix n n ℝ)))
    (hq : Qᴴ = Q) (qq : Q*Q = Q) (hd : Dᴴ = D) (dd : D*D = D) :
    μ * trace (Q*D) ≤ trace ((D*Q*B)*(D*Q*B)ᴴ) := by
  have e := (full.mul_mul_conjTranspose_same (D*Q)).trace_nonneg
  rw [Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_smul, Matrix.mul_one,
    Matrix.smul_mul, trace_sub, trace_smul, smul_eq_mul] at e
  have v : trace (D*Q*(D*Q)ᴴ) = trace (Q*D) := by
    rw [conjTranspose_mul, hq, hd, ← Matrix.mul_assoc, Matrix.mul_assoc D Q Q,
      qq, trace_mul_cycle, dd, trace_mul_comm]
  rw [v, ← Matrix.mul_assoc (D*Q) B Bᴴ, Matrix.mul_assoc _ Bᴴ, ← conjTranspose_mul] at e
  exact sub_nonneg.mp e

theorem compare_trace (Q E : Matrix n n ℝ)
    (hq : Qᴴ = Q) (qq : Q*Q = Q) (he : Eᴴ = E) (ee : E*E = E)
    (old : trace E ≤ trace Q) :
    trace ((Q-E)ᴴ*(Q-E)) ≤ 2*trace (Q*(1-E)) := by
  rw [conjTranspose_sub, hq, he, Matrix.sub_mul, Matrix.mul_sub,
    Matrix.mul_sub, qq, ee, trace_sub, trace_sub, trace_sub, trace_mul_comm E,
    Matrix.mul_sub, Matrix.mul_one, trace_sub]
  linarith

/-- The first group is G = 1-E plus one live label, if one exists.
Only its overlap with the actual accepted sector is used here. -/
theorem estimate (Q E G B : Matrix n n ℝ) (μ p : ℝ)
    (full : PosSemidef (B*Bᴴ - μ • (1 : Matrix n n ℝ)))
    (pos : 0 < μ) (gold : 0 < p)
    (hq : Qᴴ = Q) (qq : Q*Q = Q) (he : Eᴴ = E) (ee : E*E = E)
    (hg : Gᴴ = G) (gg : G*G = G)
    (old : trace E ≤ trace Q) (meet : 1 ≤ trace (Q*G)) :
    2*p^6*μ^2 * trace ((Q-E)ᴴ*(Q-E)) ≤
      error p (headers p ((G*Q*B)*(G*Q*B)ᴴ)
        (((1-E)*Q*B)*((1-E)*Q*B)ᴴ)) := by
  have a := mass Q B G μ full hq qq hg gg
  have b := mass Q B (1-E) μ full hq qq (by rw [conjTranspose_sub, conjTranspose_one, he])
    (by rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one, ee, sub_self,
      sub_zero])
  have a0 : μ ≤ trace ((G*Q*B)*(G*Q*B)ᴴ) :=
    le_trans (le_mul_of_one_le_right pos.le meet) a
  have b0 := (posSemidef_self_mul_conjTranspose ((1-E)*Q*B)).trace_nonneg
  have c := mul_le_mul_of_nonneg_left (compare_trace Q E hq qq he ee old)
    (show 0 ≤ μ^2 by positivity)
  have d := mul_le_mul_of_nonneg_left b pos.le
  have e := mul_le_mul_of_nonneg_right a0 b0
  have h : μ^2 * trace ((Q-E)ᴴ*(Q-E)) ≤
      2*trace ((G*Q*B)*(G*Q*B)ᴴ)*trace (((1-E)*Q*B)*((1-E)*Q*B)ᴴ) := by linarith
  have h' := mul_le_mul_of_nonneg_left h (show 0 ≤ 2*p^6 by positivity)
  exact le_trans (by linarith) (lower p gold (G*Q*B) ((1-E)*Q*B))

theorem select (Q E G B : Matrix n n ℝ) (μ p : ℝ)
    (full : PosSemidef (B*Bᴴ - μ • (1 : Matrix n n ℝ)))
    (pos : 0 < μ) (gold : 0 < p)
    (hq : Qᴴ = Q) (qq : Q*Q = Q) (he : Eᴴ = E) (ee : E*E = E)
    (hg : Gᴴ = G) (gg : G*G = G)
    (old : trace E ≤ trace Q) (meet : Q ≠ 0 → 1 ≤ trace (Q*G))
    (test : error p (headers p ((G*Q*B)*(G*Q*B)ᴴ)
      (((1-E)*Q*B)*((1-E)*Q*B)ᴴ)) = 0) :
    Q = E := by
  have gap := (posSemidef_conjTranspose_mul_self (Q-E)).trace_nonneg
  apply sub_eq_zero.mp
  apply trace_conjTranspose_mul_self_eq_zero_iff.mp
  apply le_antisymm _ gap
  by_cases h : Q = 0
  · have le := compare_trace Q E hq qq he ee old
    simpa only [h, Matrix.zero_mul, trace_zero, mul_zero] using le
  have le := estimate Q E G B μ p full pos gold hq qq he ee hg gg old (meet h)
  rw [test] at le
  exact nonpos_of_mul_nonpos_right le (by positivity)

end Select

/-- G keeps every direction except at most k-1 independent slots. -/
theorem meet_bound [DecidableEq n] (G Q : Matrix n n ℝ)
    (q : PosSemidef (1-Q)) (hg : Gᴴ = G) (gg : G*G = G)
    (room : 1 + trace (1-G) ≤ trace Q) :
    1 ≤ trace (Q*G) := by
  have h := (q.mul_mul_conjTranspose_same (1-G)).trace_nonneg
  have comp : (1-G)*(1-G) = 1-G := by
    rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one, gg,
      sub_self, sub_zero]
  rw [conjTranspose_sub, conjTranspose_one, hg, trace_mul_cycle, comp, Matrix.mul_sub,
    Matrix.mul_one, trace_sub, trace_mul_comm (1-G) Q, Matrix.mul_sub, Matrix.mul_one,
    trace_sub, trace_sub] at h
  rw [trace_sub] at room
  linarith

/-- A single repeated label can carry only a pure state if its
exchange bit is read exactly. This bound needs no selected basis. -/
theorem payload [DecidableEq n] (C : Matrix l n ℝ)
    (pass : PosSemidef (1-Cᴴ*C)) :
    trace ((C*Cᴴ)*(C*Cᴴ)) ≤ trace (C*Cᴴ) := by
  have h := (pass.mul_mul_conjTranspose_same C).trace_nonneg
  rw [Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, trace_sub,
    ← Matrix.mul_assoc C Cᴴ C, Matrix.mul_assoc (C*Cᴴ) C Cᴴ] at h
  exact sub_nonneg.mp h

theorem anonymous [DecidableEq n] [DecidableEq l]
    (p R : ℝ) (gold : 0 < p) (C : r → Matrix l n ℝ)
    (pass : ∀ i, PosSemidef (1-(C i)ᴴ*C i))
    (all_labels : ∑ i, trace (C i*(C i)ᴴ) = R) :
    2*p^3*R*(R-(Fintype.card r:ℝ)) ≤
      (Fintype.card r:ℝ) * ∑ i, error p (C i*(C i)ᴴ) := by
  let A := fun i => C i*(C i)ᴴ
  have a := Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (fun _ : r => (1:ℝ))
    (fun i => trace (A i))
  simp only [one_mul, one_pow, Finset.sum_const, Finset.card_univ, nsmul_eq_mul,
    mul_one] at a
  have total : ∑ i, trace (A i) = R := all_labels
  rw [total] at a
  have b : ∑ i, trace (A i * A i) ≤ R :=
    le_trans (Finset.sum_le_sum fun i _ => payload (C i) (pass i)) total.le
  have bound := mul_le_mul_of_nonneg_left b (show 0 ≤ (Fintype.card r:ℝ) by positivity)
  have d : R*(R-(Fintype.card r:ℝ)) ≤ (Fintype.card r:ℝ) *
      ∑ i, ((trace (A i))^2-trace (A i*A i)) := by
    rw [Finset.sum_sub_distrib]
    linarith
  change _ ≤ (Fintype.card r:ℝ) * ∑ i, error p (A i)
  simp_rw [observable]
  rw [← Finset.mul_sum]
  have h := mul_le_mul_of_nonneg_left d (show 0 ≤ 2*p^3 by positivity)
  linarith

theorem anonymous_selects [DecidableEq n] [DecidableEq l]
    (p R : ℝ) (gold : 0 < p) (C : r → Matrix l n ℝ)
    (pass : ∀ i, PosSemidef (1-(C i)ᴴ*C i))
    (all_labels : ∑ i, trace (C i*(C i)ᴴ) = R)
    (old : (Fintype.card r:ℝ) ≤ R)
    (read : ∑ i, error p (C i*(C i)ᴴ) = 0) :
    R = (Fintype.card r:ℝ) := by
  have h := anonymous p R gold C pass all_labels
  rw [read, mul_zero] at h
  refine le_antisymm ?_ old
  by_contra! large
  have gt : 0 < R := lt_of_le_of_lt (by positivity) large
  exact (not_lt.mpr h) (mul_pos (by positivity) (sub_pos.mpr large))

theorem terminal_charge (a d N J : ℝ) :
    2*(d^2-N^2)*J + 2*N^2*J + a = 2*d^2*J + a := by ring

end D0TagExchange
