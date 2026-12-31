import WindowGate

/-! Uniform Fibonacci room at a recurrent, explicitly specified
set of lengths. All decimal endpoints are rational constants. -/
noncomputable section
namespace D0.Far
open D0.Stationary D0.ScenePrice

variable {p r k : ℝ} (h : Scale p r k)
include h

theorem dense_count (s : Zone) (n : ℕ) (hn : 5 ≤ n) :
    0.9415*r^n ≤ (entries n s:ℝ) := by
  have rhs (i : ℕ) : r^i ≤ (21.84:ℝ)^i :=
    pow_le_pow_left₀ (by linarith [h.left]) h.right.le _
  let P (i : ℕ) := 0.9415*r^i ≤ (entries i s:ℝ)
  have five : P 5 := by
    unfold P
    cases s <;> norm_num [entries,D0.Fourteen.counts] <;> linarith [rhs 5]
  have six : P 6 := by
    unfold P
    cases s <;> norm_num [entries,D0.Fourteen.counts] <;> linarith [rhs 6]
  have seven : P 7 := by
    unfold P
    cases s <;> norm_num [entries,D0.Fourteen.counts] <;> linarith [rhs 7]
  have more (i : ℕ) (a : P i) (b : P (i+1)) : P (i+3) := by
    unfold P at *
    rw [step_three,pow_add,h.root]
    rw [pow_succ] at b
    push_cast
    linarith
  suffices ∀ i, P (i+5) ∧ P (i+6) ∧ P (i+7) by
    simpa only [Nat.sub_add_cancel hn,P] using (this (n-5)).1
  intro i
  induction i with
  | zero => exact ⟨five,six,seven⟩
  | succ i ih => exact ⟨ih.2.1,ih.2.2,more (i+5) ih.1 ih.2.1⟩

theorem capped_fib (m : ℕ) (hm : 10 ≤ m) :
    (Nat.fib (m+2) : ℝ) ≤ 1.1712*p^m := by
  have eq : ∀ i : ℕ, p^(i+2) = p^(i+1)+p^i := by
    intro i
    rw [pow_add,h.golden,pow_succ]
    ring
  obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le hm
  clear hm
  induction j using Nat.twoStepInduction with
  | zero =>
    have a := pow_le_pow_left₀ (by norm_num) h.lo.le 10
    norm_num
    linarith
  | one =>
    have a := pow_le_pow_left₀ (by norm_num) h.lo.le 11
    norm_num
    linarith
  | more j a b =>
    rw [show 10+(j+2)=10+j+2 by omega,eq,Nat.fib_add_two (n := 10+j+2)]
    rw [show 10+(j+1)=10+j+1 by omega,show 10+j+1+2=10+j+2+1 by omega] at b
    push_cast
    linarith! only [a,b]

theorem turn : 0 < 5*k-32 ∧ 5*k-32 < 1/23 := by
  have pos : 0 < p := by linarith [h.lo]
  have up : 1 ≤ p := by linarith [h.lo]
  have rpos : 0 ≤ r := by linarith [h.left]
  have e : p^(5*k) = r^5 := by
    rw [mul_comm]
    simpa using (show p^(k*((5:ℕ):ℝ)) = r^5 by
      rw [Real.rpow_mul pos.le,h.rate,Real.rpow_natCast])
  have a : p^32 < r^5 := by
    have ha := pow_le_pow_left₀ pos.le h.hi.le 32
    have hb := pow_le_pow_left₀ (by norm_num) h.left.le 5
    linarith
  have b : r^5 < p^32*1.021 := by
    have ha := pow_le_pow_left₀ (by norm_num) h.lo.le 32
    have hb := pow_le_pow_left₀ rpos h.right.le 5
    linarith
  have tiny : (1.021:ℝ) < p^((1:ℝ)/23) := by
    apply (Real.rpow_lt_rpow_iff (by norm_num) (Real.rpow_nonneg pos.le _)
      (show (0:ℝ) < (23:ℕ) by norm_num)).mp
    rw [← Real.rpow_mul pos.le, Real.rpow_natCast]
    norm_num
    linarith [h.lo]
  constructor
  · by_contra! bad
    have test := Real.rpow_le_rpow_of_exponent_le up
      (show 5*k ≤ ((32:ℕ):ℝ) by push_cast; linarith)
    rw [e, Real.rpow_natCast] at test
    linarith
  · by_contra! bad
    have test := Real.rpow_le_rpow_of_exponent_le up
      (show ((32:ℕ):ℝ) + 1/23 ≤ 5*k by push_cast; linarith)
    rw [e, Real.rpow_add pos, Real.rpow_natCast] at test
    linarith [mul_lt_mul_of_pos_left tiny (pow_pos pos 32)]

theorem heavy (s : Zone) {m n : ℕ} (hn : 5 ≤ n)
    (hm : 10 ≤ m) (cell : (m:ℝ)+5/11 ≤ k*n) :
    Nat.fib (m+2) < entries n s := by
  have pos : 0 < p := by linarith [h.lo]
  have up : 1 ≤ p := by linarith [h.lo]
  have large : (1.244:ℝ) < p^((5:ℝ)/11) := by
    apply (Real.rpow_lt_rpow_iff (by norm_num) (Real.rpow_nonneg pos.le _)
      (show (0:ℝ) < (11:ℕ) by norm_num)).mp
    rw [← Real.rpow_mul pos.le, Real.rpow_natCast]
    norm_num
    have t := pow_le_pow_left₀ (by norm_num) h.lo.le 5
    linarith
  have act := Real.rpow_le_rpow_of_exponent_le up cell
  rw [Real.rpow_add pos,Real.rpow_natCast, Real.rpow_mul pos.le,h.rate,Real.rpow_natCast] at act
  have exactBound : (Nat.fib (m+2) : ℝ) < (entries n s : ℝ) := by
    linarith [capped_fib h m hm,dense_count h s n hn,
      mul_lt_mul_of_pos_left large (pow_pos pos m),pow_pos pos m]
  exact_mod_cast exactBound

#print axioms dense_count
#print axioms capped_fib
#print axioms turn
#print axioms heavy
end D0.Far
