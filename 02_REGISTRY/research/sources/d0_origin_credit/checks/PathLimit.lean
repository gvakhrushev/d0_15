import PathGrid

/-!
Dilution at cofinal packet lengths. The price of every feasible rival
is bounded from below by the same physical question. A bounded total
gap is deliberately absent from the conclusion.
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

open Serial
variable {R : Type} {emit : R → List Bool} {A : Stream d ℕ} {work : Expenses ℕ}

/-- The intercept can depend on the scale, the slope cannot. -/
theorem dilute {f : ℕ → ℝ} {C : ℝ}
    (test : ∀ L : ℕ, ∃ d : ℕ, L < d ∧ ∃ B : ℝ, ∀ n : ℕ, d*|f n| ≤ C*n+B) :
    Tendsto (fun n : ℕ => f n/(n:ℝ)) atTop (𝓝 0) := by
  refine Metric.tendsto_nhds.mpr ?_
  intro ε pos
  obtain ⟨l,big⟩ := exists_nat_gt (C/ε)
  obtain ⟨m,high,B,all⟩ := test l
  have gap : C < m*ε := (div_lt_iff₀ pos).mp (big.trans (Nat.cast_lt.mpr high))
  have ok := (tendsto_const_div_atTop_nhds_zero_nat B).eventually
    (gt_mem_nhds (sub_pos.mpr gap))
  filter_upwards [ok,eventually_gt_atTop (0:ℕ)] with n small hn
  have nz : (0:ℝ) < n := Nat.cast_pos.mpr hn
  have mz : (0:ℝ) < m := Nat.cast_pos.mpr (by omega)
  rw [Real.dist_eq,sub_zero,abs_div,abs_of_pos nz,div_lt_iff₀ nz]
  apply lt_of_mul_lt_mul_left _ mz.le
  have aux := (div_lt_iff₀ nz).mp small
  linarith [all n]

/-- All probes concern the very same path. No time-homogeneity or
frequency condition on F is in this definition. -/
def tests (x : Run D Ω) (v : Ω) (P : VerificationProtocol) (emit : R → List Bool)
    (work : Expenses ℕ) (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (c : ℕ) :=
  ∀ L : ℕ, ∃ d : ℕ, L < d ∧ ∃ N w b, Probe x v P emit work (F d) N w c b

variable {F : ∀ d : ℕ, D0.Bias.Stream d ℕ} (h : Scale p r k) (V : VerificationContract P)
  (ready : supplies emit) (old : SingleBill.retest x) (pass : tests x v P emit work F c)
include h V ready old pass

theorem deviation (i : ℕ) :
    Tendsto (fun n : ℕ => (x.priceAt v i n - 2*k*n)/(n:ℝ)) atTop (𝓝 0) := by
  apply dilute (C:=cost work c)
  intro L
  obtain ⟨d,big,N,w,b,ok⟩ := pass L
  let K := Calendar.width d
  have kp : 0 < K := Calendar.width_pos ok.depth
  have pos : 0 < (K:ℝ) := Nat.cast_pos.mpr kp
  refine ⟨K,big.trans_le (blocks ok.depth ok.depth),
    (79/5+(work.limit:ℝ))*((1+c:ℝ)*i+b)+2*(32/11)*K,fun n => ?_⟩
  have hi := finite_bill h V ready old ok (i+n)
  rw [forward,Nat.cast_add] at hi
  have raw := mul_le_mul_of_nonneg_right hi pos.le
  rw [add_mul,mul_right_comm (_ / _),div_mul_cancel₀ _ pos.ne'] at raw
  have lo := mul_le_mul_of_nonneg_right (SingleBill.payment h old v i n).le pos.le
  have past := mul_le_mul_of_nonneg_right (SingleBill.payment h old v 0 i).le pos.le
  rw [← abs_of_pos pos,← abs_mul,abs_le]
  rw [abs_of_pos pos]
  have slack : 0 ≤ (79/5+(work.limit:ℝ))*((1+c:ℝ)*i+b) := by positivity
  have ck : 0 ≤ cost work c*n := by unfold cost; positivity
  unfold cost K at *
  have slack' : 0 ≤ (1+c:ℝ)*n := by positivity
  constructor <;> linarith

theorem rate (i : ℕ) :
    Tendsto (fun n : ℕ => x.priceAt v i n / (n:ℝ)) atTop (𝓝 (2*k)) := by
  have lim := (deviation h V ready old pass i).add_const (2*k)
  rw [zero_add] at lim
  apply lim.congr'
  filter_upwards [eventually_gt_atTop (0:ℕ)] with n hn
  rw [sub_div,mul_div_cancel_right₀ _ (by positivity : (n:ℝ) ≠ 0),sub_add_cancel]

/-- For all sufficiently late prefix lengths simultaneously, no
competitor can save a fixed positive fraction of the observed cost. -/
theorem rivals (i : ℕ) (ε : ℝ) (pos : 0 < ε) :
    ∀ᶠ n : ℕ in atTop, ∀ a : ℝ, makes x v i n a → x.priceAt v i n < a + ε*n := by
  have hi := (deviation h V ready old pass i).eventually (gt_mem_nhds (half_pos pos))
  have low := (tendsto_const_div_atTop_nhds_zero_nat (32/11:ℝ)).eventually
    (gt_mem_nhds (half_pos pos))
  filter_upwards [hi,low,eventually_gt_atTop (0:ℕ)] with n bound small more
  have nz : (0:ℝ) < n := Nat.cast_pos.mpr more
  intro a ok
  linarith [(div_lt_iff₀ nz).mp bound,(div_lt_iff₀ nz).mp small,SingleBill.low h old v i n,least ok]

#print axioms D0.Origin.Path.dilute
#print axioms D0.Origin.Path.deviation
#print axioms D0.Origin.Path.rate
#print axioms D0.Origin.Path.rivals
end D0.Origin.Path
