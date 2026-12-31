import TailCount
import FiniteAddress

/-!
Every change of the determining row is counted, even if the
associated increase is arbitrarily small. No recurrence, stationarity
or bounded delay from the initial cut is assumed beyond tests.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open D0.Meter D0.Shared Filter Serial
open scoped Classical Topology

variable {p r k : ℝ} {i j n l d t M N c : ℕ} {s u : Zone}
  {y : ℕ → Vertex} {f : ℕ → ℕ} {F : ∀ d, D0.Bias.Stream d ℕ}
  {P : VerificationProtocol} {R : Type} {emit : R → List Bool} {work : Expenses ℕ}

variable (h : Scale p r k) (fund : Funded y f)
  (V : VerificationContract P) (ready : supplies emit)
  (live : tests (account fund) () P emit work F c)
include h fund

theorem mark_bounds (i : ℕ) :
    0 ≤ highMark p r k y f i ∧ highMark p r k y f i ≤ drift (account fund) () k i + 3 := by
  constructor
  · exact (drift_zero (p:=p) (r:=r) (k:=k) fund).1.ge.trans (highMark_mono (Nat.zero_le i))
  have a := carry_ceiling h fund i
  have ang := (abs_le.mp (D0.Origin.Sequence.angle h (y 0).1 (y i).1)).1
  rw [drift,amount,zero_add,fund.zero,Nat.cast_zero]
  unfold carryDue height twiceInfo at a
  linarith

include V ready live

theorem mark_rate (M : ℕ) :
    Tendsto (fun n : ℕ => highMark p r k y f (M+n)/(n:ℝ)) atTop (𝓝 0) := by
  have lim := (deviation h V ready (retained fund) live M).add
    (tendsto_const_div_atTop_nhds_zero_nat (drift (account fund) () k M+3))
  rw [zero_add] at lim
  apply tendsto_of_tendsto_of_tendsto_of_le_of_le tendsto_const_nhds lim
  · exact fun n => div_nonneg (mark_bounds h fund _).1 (Nat.cast_nonneg _)
  intro n
  dsimp only
  rw [← add_div]
  apply div_le_div_of_nonneg_right _ (Nat.cast_nonneg n)
  refine (mark_bounds h fund _).2.trans ?_
  unfold drift
  rw [forward,Nat.cast_add]
  exact le_of_eq (by ring)

theorem changes_rare (M : ℕ) :
    Tendsto (fun n : ℕ => changes p r k y f (M+n)/(n:ℝ)) atTop (𝓝 0) := by
  refine Metric.tendsto_nhds.mpr ?_
  intro δ pos
  obtain ⟨d,big⟩ := exists_nat_gt (1/δ)
  have above : 1 < (d:ℝ)*δ := (div_lt_iff₀ pos).mp big
  obtain ⟨ε,gap⟩ := fixed_spacing p r k d
  have ep := gap.1
  have less : ε < ε*d*δ := by linarith [mul_lt_mul_of_pos_left above ep]
  have limit := (((tendsto_const_div_atTop_nhds_zero_nat (M:ℝ)).add_const 1).const_mul ε).add
    ((mark_rate h fund V ready live M).const_mul (d:ℝ))
  simp only [zero_add,mul_one,mul_zero,add_zero] at limit
  filter_upwards [limit.eventually (gt_mem_nhds less),eventually_gt_atTop (0:ℕ)] with n hi np
  have nz : (0:ℝ) < n := Nat.cast_pos.mpr np
  have dp : (0:ℝ) < d := lt_trans (by positivity) big
  have nonneg : 0 ≤ changes p r k y f (M+n) :=
    Finset.sum_nonneg fun _ _ => riseFlag_nonneg _
  rw [Real.dist_eq,sub_zero,abs_of_nonneg (div_nonneg nonneg nz.le),div_lt_iff₀ nz]
  apply lt_of_mul_lt_mul_left _ (mul_nonneg ep.le dp.le)
  refine (count_bound fund gap _).trans_lt ?_
  rw [Nat.cast_add]
  have small := mul_lt_mul_of_pos_right hi nz
  rw [add_mul, mul_assoc ε,add_mul,div_mul_cancel₀ _ nz.ne',one_mul,
    mul_assoc (d:ℝ),div_mul_cancel₀ _ nz.ne'] at small
  linarith only [small]

#print axioms D0.Origin.Path.mark_bounds
#print axioms D0.Origin.Path.mark_rate
#print axioms D0.Origin.Path.changes_rare
end D0.Origin.Path
