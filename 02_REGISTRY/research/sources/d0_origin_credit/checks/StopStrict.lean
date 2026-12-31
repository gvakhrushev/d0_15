import StopMean

/-!
A certificate for the absence of a later crossing needs strict
separation. Equality after taking logarithms is excluded by parity.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far Filter
open scoped Classical Topology

variable {p r k x y : ℝ} {s t : Zone} {l j n b : ℕ}

open Real D0.Shared

def capped (s t : Zone) (l j : ℕ) := ∀ n, joint s (l+n) ≤ j + joint t n

def factor (r : ℝ) (s t : Zone) (l : ℕ) := r^l * amp r s / amp r t

variable (h : Scale p r k)
include h

theorem mean_bound (ok : capped s t l j) :
    2*logb p (amp r s)+2*k*l-2*logb p (amp r t) ≤ (j:ℝ) := by
  apply le_of_tendsto (joint_mean h s t l)
  filter_upwards [eventually_gt_atTop 0] with n pos
  rw [mean,div_le_iff₀ (by positivity : (0:ℝ) < n)]
  have hit := Finset.sum_le_sum (s:=Finset.range n)
    (f:=fun m => diff (fun i => joint s (l+i)) (joint t) (m+1)) (g:=fun _ => (j:ℝ))
    (fun m _ => by
      simp only [diff]
      apply sub_le_iff_le_add.mpr
      exact_mod_cast ok (m+1))
  simp only [Finset.sum_const,Finset.card_range,nsmul_eq_mul] at hit
  rw [mul_comm]
  exact hit

theorem factor_positive (s t : Zone) (l : ℕ) : 0 < factor r s t l :=
  div_pos (mul_pos (pow_pos (by linarith [h.left]) _) (amp_pos h s)) (amp_pos h t)

theorem factor_strict (ok : capped s t l j) (pos : 0 < l) :
    (factor r s t l)^2 < p^j := by
  have pp : 0 < p := by linarith [h.lo]
  have rp : 0 < r := by linarith [h.left]
  have hp : 1 < p := by linarith [h.lo]
  have log : logb p r = k := by rw [← h.rate,logb_rpow pp hp.ne']
  have sl : logb p p = 1 := by
    simpa only [rpow_one] using (logb_rpow (x:=1) pp hp.ne')
  have limit : (factor r s t l)^2 ≤ p^j := by
    by_contra! high
    have more := logb_lt_logb hp (pow_pos pp _) high
    rw [logb_pow,sl,logb_pow,factor,
      logb_div (mul_ne_zero (pow_ne_zero _ rp.ne') (amp_pos h s).ne') (amp_pos h t).ne',
      logb_mul (pow_ne_zero _ rp.ne') (amp_pos h s).ne',logb_pow,log] at more
    push_cast at more
    linarith [mean_bound h ok]
  apply lt_of_le_of_ne limit
  intro eq
  have line : factor r s t l * (r+size s) = r^l * (r+size t) := by
    rw [factor,div_mul_eq_mul_div,mul_assoc,common_constant h s t]
    field_simp [(amp_pos h t).ne']
  apply no_equal_ratio h s t pos j
  rw [← line,mul_pow,eq]

#print axioms D0.Origin.Path.mean_bound
#print axioms D0.Origin.Path.factor_positive
#print axioms D0.Origin.Path.factor_strict
end D0.Origin.Path
