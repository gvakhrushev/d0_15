import Half

noncomputable section
namespace D0.Far
open D0.Stationary D0.ScenePrice
variable {p r k : ℝ} (h : Scale p r k)
include h

theorem refine_roots : p < 1.618034 ∧ 21.8373 < r ∧ r < 21.8374 := by
  have g : ∀ y : ℝ, 21 < y → 0 < y^2+y*r+r^2-359 := by
    intro y big
    have rpos := h.left
    nlinarith [sq_nonneg r]
  refine ⟨?_,?_,?_⟩
  · by_contra! bad
    nlinarith [h.golden]
  · by_contra! bad
    have t := mul_nonneg (sub_nonneg.mpr bad) (g 21.8373 (by norm_num)).le
    linarith [h.root]
  · by_contra! bad
    have t := mul_nonneg (sub_nonneg.mpr bad) (g 21.8374 (by norm_num)).le
    linarith [h.root]

theorem bounds : 6.408 < k ∧ k < 6.409 := by
  obtain ⟨ph,rl,_⟩ := refine_roots h
  have pos : 0 < p := by linarith [h.lo]
  have up : 1 ≤ p := by linarith [h.lo]
  have e : p^(5*k) = r^5 := by
    rw [mul_comm]
    simpa using (show p^(k*((5:ℕ):ℝ)) = r^5 by
      rw [Real.rpow_mul pos.le,h.rate,Real.rpow_natCast])
  have a : p^32*1.0195 < r^5 := by
    have ha := pow_le_pow_left₀ pos.le ph.le 32
    have hb := pow_le_pow_left₀ (by norm_num) rl.le 5
    linarith
  have small : p^((1:ℝ)/25) < (1.0195:ℝ) := by
    apply (Real.rpow_lt_rpow_iff (Real.rpow_nonneg pos.le _) (by norm_num)
      (show (0:ℝ) < (25:ℕ) by norm_num)).mp
    rw [← Real.rpow_mul pos.le, Real.rpow_natCast]
    norm_num
    linarith [h.hi]
  constructor
  · by_contra! bad
    have test := Real.rpow_le_rpow_of_exponent_le up
      (show 5*k ≤ ((32:ℕ):ℝ) + 1/25 by push_cast; linarith)
    rw [e,Real.rpow_add pos,Real.rpow_natCast] at test
    linarith [mul_lt_mul_of_pos_left small (pow_pos pos 32)]
  · linarith [(turn h).2]

theorem fine_count (s : Zone) (n : ℕ) (hn : 8 ≤ n) :
    0.9445*r^n ≤ (entries n s:ℝ) := by
  have rhs (i : ℕ) : r^i ≤ (21.8374:ℝ)^i :=
    pow_le_pow_left₀ (by linarith [h.left]) (refine_roots h).2.2.le _
  let P (i : ℕ) := 0.9445*r^i ≤ (entries i s:ℝ)
  have baseA : P 8 := by
    unfold P
    cases s <;> norm_num [entries,D0.Fourteen.counts] <;> linarith [rhs 8]
  have baseB : P 9 := by
    unfold P
    cases s <;> norm_num [entries,D0.Fourteen.counts] <;> linarith [rhs 9]
  have baseC : P 10 := by
    unfold P
    cases s <;> norm_num [entries,D0.Fourteen.counts] <;> linarith [rhs 10]
  have more (i : ℕ) (a : P i) (b : P (i+1)) : P (i+3) := by
    unfold P at *
    rw [step_three,pow_add,h.root]
    rw [pow_succ] at b
    push_cast
    linarith
  suffices ∀ i, P (i+8) ∧ P (i+9) ∧ P (i+10) by
    simpa only [Nat.sub_add_cancel hn,P] using (this (n-8)).1
  intro i
  induction i with
  | zero => exact ⟨baseA,baseB,baseC⟩
  | succ i ih => exact ⟨ih.2.1,ih.2.2,more (i+8) ih.1 ih.2.1⟩

theorem fine (s : Zone) {m n : ℕ} (hn : 8 ≤ n)
    (hm : 10 ≤ m) (cell : (m:ℝ)+17/38 ≤ k*n) :
    Nat.fib (m+2) < entries n s := by
  have pos : 0 < p := by linarith [h.lo]
  have up : 1 ≤ p := by linarith [h.lo]
  have large : (1.2401:ℝ) < p^((17:ℝ)/38) := by
    apply (Real.rpow_lt_rpow_iff (by norm_num) (Real.rpow_nonneg pos.le _)
      (show (0:ℝ) < (38:ℕ) by norm_num)).mp
    rw [← Real.rpow_mul pos.le, Real.rpow_natCast]
    norm_num
    have t := pow_le_pow_left₀ (by norm_num) h.lo.le 17
    linarith
  have act := Real.rpow_le_rpow_of_exponent_le up cell
  rw [Real.rpow_add pos,Real.rpow_natCast, Real.rpow_mul pos.le,h.rate,Real.rpow_natCast] at act
  have exactBound : (Nat.fib (m+2) : ℝ) < (entries n s : ℝ) := by
    linarith [capped_fib h m hm,fine_count h s n hn,
      mul_lt_mul_of_pos_left large (pow_pos pos m),pow_pos pos m]
  exact_mod_cast exactBound

#print axioms refine_roots
#print axioms bounds
#print axioms fine_count
#print axioms fine
end D0.Far
