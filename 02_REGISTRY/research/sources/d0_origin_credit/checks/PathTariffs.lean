import PathConstants

/-!
Two-sided bands for the original integer fees. The estimates are
strict, so equality at a rounding boundary is not silently assumed.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open Filter
open scoped Classical Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω} {v : Ω}
  {p r k : ℝ} {N w d i j n K L M c b : ℕ} {P : VerificationProtocol}
  {t u : Dictionary d d} {z z' : Zone}


variable (h : Scale p r k)
include h

theorem fee_band (s : Zone) (hn : 0 < n) (l u α γ : ℝ) (low : 0 < l)
    (count : l*r^n ≤ (entries n s:ℝ) ∧ (entries n s:ℝ) ≤ u*r^n)
    (hi : u^2 * p^α < 1.17) (lo : 1.895 < l^2 * p^γ) :
    2*k*n - γ < (D0.Shared.joint s n:ℝ) ∧ (D0.Shared.joint s n:ℝ)+α < 2*k*n := by
  let a := D0.Shared.joint s n
  have pp : 1 < p := by linarith [h.lo]
  have pos : 0 < p := by linarith
  have rp : 0 < r := by linarith [h.left]
  have exp : p^(2*k*(n:ℝ)) = (r^n)^2 := by
    rw [mul_assoc,mul_comm (2:ℝ),Real.rpow_mul pos.le,Real.rpow_two,
      Real.rpow_mul pos.le,h.rate,Real.rpow_natCast]
  have lower := pow_le_pow_left₀ (by positivity) count.1 2
  have upper := pow_le_pow_left₀ (by positivity) count.2 2
  rw [mul_pow] at lower upper
  have cap : (entries n s:ℝ)^2 ≤ Nat.fib (a+3) := by
    rw [pow_two]
    exact_mod_cast D0.Shared.covers (s,s) n
  have short : (Nat.fib (a+2):ℝ) < (entries n s:ℝ)^2 := by
    rw [pow_two]
    exact_mod_cast D0.Shared.shortage hn (s,s)
  have estimate := capacities h a (D0.Shared.twelve hn _)
  change 2*k*n-γ < (a:ℝ) ∧ (a:ℝ)+α < 2*k*n
  constructor
  · by_contra! bad
    have cmp := Real.rpow_le_rpow_of_exponent_le pp.le (show (a:ℝ)+γ ≤ 2*k*n by linarith)
    rw [Real.rpow_add pos,Real.rpow_natCast,exp] at cmp
    linarith only [mul_le_mul_of_nonneg_left cmp (sq_nonneg l),lower,cap,estimate.2,
      mul_lt_mul_of_pos_right lo (pow_pos pos a)]
  by_contra! bad
  have cmp := Real.rpow_le_rpow_of_exponent_le pp.le bad
  rw [Real.rpow_add pos,Real.rpow_natCast,exp] at cmp
  linarith only [mul_le_mul_of_nonneg_left cmp (sq_nonneg u),upper,short,estimate.1,
    mul_lt_mul_of_pos_right hi (pow_pos pos a)]

theorem left_price (large : 4 ≤ n) :
    2*k*n - 1.08 < (D0.Shared.joint .a n:ℝ) ∧ (D0.Shared.joint .a n:ℝ)+0.04 < 2*k*n := by
  have pp : 0 < p := by linarith [h.lo]
  refine fee_band h .a (by omega) 1.063 1.07 _ _ (by norm_num)
    (beyond h _ large _ _ _ ?_ (by norm_num) (by norm_num)) ?_ ?_
  · intro m hm
    simp at hm
    rcases hm with rfl|rfl|rfl <;> norm_num [entries,D0.Fourteen.counts]
  · have small : p^(0.04:ℝ) < 1.02 := by
      apply lt_of_pow_lt_pow_left₀ 25 (by norm_num)
      rw [← Real.rpow_mul_natCast pp.le]
      norm_num
      linarith [h.hi]
    linarith
  have big : 1.68 < p^(1.08:ℝ) := by
    apply lt_of_pow_lt_pow_left₀ 25 (by positivity)
    rw [← Real.rpow_mul_natCast pp.le]
    norm_num
    linarith [pow_le_pow_left₀ (by norm_num) h.lo.le 27]
  linarith

theorem right_price (large : 4 ≤ n) :
    2*k*n - 1.58 < (D0.Shared.joint .c n:ℝ) ∧ (D0.Shared.joint .c n:ℝ)+0.54 < 2*k*n := by
  have pp : 0 < p := by linarith [h.lo]
  refine fee_band h .c (by omega) 0.942 0.9495 _ _ (by norm_num)
    (beyond h _ large _ _ _ ?_ (by norm_num) (by norm_num)) ?_ ?_
  · intro m hm
    simp at hm
    rcases hm with rfl|rfl|rfl <;> norm_num [entries,D0.Fourteen.counts]
  · have small : p^(0.54:ℝ) < 1.297 := by
      apply lt_of_pow_lt_pow_left₀ 50 (by norm_num)
      rw [← Real.rpow_mul_natCast pp.le]
      norm_num
      linarith [pow_le_pow_left₀ pp.le h.hi.le 27]
    linarith
  have big : 2.138 < p^(1.58:ℝ) := by
    apply lt_of_pow_lt_pow_left₀ 50 (by positivity)
    rw [← Real.rpow_mul_natCast pp.le]
    norm_num
    linarith [pow_le_pow_left₀ (by norm_num) h.lo.le 79]
  linarith

#print axioms D0.Origin.Path.fee_band
#print axioms D0.Origin.Path.left_price
#print axioms D0.Origin.Path.right_price
end D0.Origin.Path
