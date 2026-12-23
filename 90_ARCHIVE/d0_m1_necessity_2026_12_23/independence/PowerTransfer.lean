import FeesAtWork
import TailPower

/-! Use one affine calibration on all copies of a probe inside an address.
Bound the *sum of absolute errors*. Cancellations between different
contacts are used only when they belong to the same actual signed step. -/
namespace D0.Independent.Toll
noncomputable section
namespace Change
variable (x : Change)

def remaining := power x.large x.middle x.small

def charge (u v : ℝ) := (J 2 - 2*evenFee) + evenScale*(u+v) + oddScale*(u-v)
def front (u : ℝ) := x.signal - x.count*u
def tail (v : ℝ) := x.remaining - x.count*v

theorem transfer (u v : ℝ) :
    x.cost - x.count*charge u v = evenScale*(x.front u + x.tail v) +
      oddScale*(x.front u - x.tail v) := by
  rw [cost,interpolate]
  unfold front tail signal remaining count charge
  push_cast
  ring

theorem stable (u v : ℝ) :
    |x.cost - x.count*charge u v| ≤
      (|evenScale|+|oddScale|) * (|x.front u| + |x.tail v|) := by
  rw [transfer,add_mul]
  refine (abs_add_le _ _).trans (add_le_add ?_ ?_) <;> rw [abs_mul]
  · exact mul_le_mul_of_nonneg_left (abs_add_le _ _) (abs_nonneg _)
  exact mul_le_mul_of_nonneg_left (abs_sub _ _) (abs_nonneg _)

theorem pair_gap (y : Change) :
    (y.count:ℝ)*x.cost = x.count*y.cost ↔
    |(y.count:ℝ)*x.signal - x.count*y.signal| *
    |(y.count:ℝ)*x.remaining - x.count*y.remaining| < p^8 := by
  have e : (x.multiple y).remaining =
      (y.count:ℝ)*x.remaining - x.count*y.remaining := by
    simp only [multiple,remaining,power,Int.cast_sub,Int.cast_mul]
    ring
  rw [← sub_eq_zero,← compare_power,← compare_cost,← e]
  exact two_readings (x.size y)

variable {I V : Type} [Fintype I] [NormedAddCommGroup V] [NormedSpace ℝ V]

/-- The orientation may be signed on each coordinate. The error on older
tapes and the global heat are still required by the parent inequality. -/
theorem absolute (m : I → Change) (u v : I → ℝ)
    (w : I → V) (unit : ∀ i, ‖w i‖ ≤ 1) :
    ‖∑ i, ((m i).cost - (m i).count * charge (u i) (v i)) • w i‖ ≤
    (|evenScale|+|oddScale|) *
      ∑ i, (|(m i).front (u i)| + |(m i).tail (v i)|) := by
  refine (norm_sum_le _ _).trans ?_
  rw [Finset.mul_sum]
  refine Finset.sum_le_sum fun i _ => ?_
  rw [norm_smul,Real.norm_eq_abs]
  exact (mul_le_of_le_one_right (abs_nonneg _) (unit i)).trans ((m i).stable _ _)

end Change
end
end D0.Independent.Toll
