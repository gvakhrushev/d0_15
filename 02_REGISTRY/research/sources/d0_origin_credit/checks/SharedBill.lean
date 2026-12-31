import SharedClock

/-!
Use one raw list in the bill. The two held address slots describe
jointly available orders, not two charges for the same computation.
-/
noncomputable section
namespace D0.Origin.SingleBill
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω}
  {p r k : ℝ} {N K w d i n : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ} {P : VerificationProtocol}
  {z : Zone}
open D0.Bias.EdgeBill

def cost (x : Run D Ω) (v : Ω) (s t : Zone) (L j N : ℕ) :=
  mean (raw x v 0 j) N + mean (moved s t L) N

def gross (x : Run D Ω) (v : Ω) (s t u : Zone) (L j N : ℕ) :=
  cost x v s u L (j+1) N - cost x v s t L j N

theorem window (x : Run D Ω) (v : Ω) (s t u : Zone) (d m N : ℕ) :
    let L := d+1+m
    gross x v s t u L d N -
      (mean (saved s u L (d+1)) N - mean (saved s t L d) N) =
      x.priceAt v (d+1) N / (N:ℝ) + Competition.offset t u m N := by
  have a := slide_one x v 0 d N
  rw [zero_add] at a
  dsimp only [gross,cost]
  rw [← a,← same_address s t u d m N]
  ring

variable [MeasurableSpace Ω] {μ : Measure Ω} {H : HistoryBook μ z} {T U : Ω → Ω}

theorem minimum (h : Scale p r k) (old : retest x) (sig : Signal x T μ)
    {v : Ω} (clock : Work.Clock x (2*k) T v) :
    Sequence.minimumAt x v (2*k) := by
  intro i
  constructor
  · intro c
    refine ⟨?_,fun le => ⟨32/11,fun M => ⟨M,le_rfl,_,paid x v i M,?_⟩⟩⟩
    · rintro ⟨B,reachable⟩
      by_contra! high
      obtain ⟨M,big⟩ := exists_nat_gt ((B+3)/(2*k-c))
      obtain ⟨N,late,a,go,offer⟩ := reachable M
      have more := (div_lt_iff₀ (sub_pos.mpr high)).mp (big.trans_le (Nat.cast_le.mpr late))
      linarith [low h old v i N,least go]
    · linarith [charge h old sig clock i M,mul_le_mul_of_nonneg_right le (Nat.cast_nonneg (α:=ℝ) M)]
  · have zero := tendsto_const_div_atTop_nhds_zero_nat (32/11:ℝ)
    have lo : Tendsto (fun n : ℕ => 2*k - 32/11/(n:ℝ)) atTop (𝓝 (2*k)) := by
      simpa using (tendsto_const_nhds (x:=2*k)).sub zero
    have hi : Tendsto (fun n : ℕ => 2*k + 32/11/(n:ℝ)) atTop (𝓝 (2*k)) := by
      simpa using (tendsto_const_nhds (x:=2*k)).add zero
    apply tendsto_of_tendsto_of_tendsto_of_le_of_le' lo hi
    · filter_upwards [eventually_gt_atTop 0] with n pos
      rw [le_div_iff₀ (by positivity : (0:ℝ)<n),sub_mul,div_mul_cancel₀ _ (by positivity)]
      linarith [payment h old v i n]
    · filter_upwards [eventually_gt_atTop 0] with n pos
      rw [div_le_iff₀ (by positivity : (0:ℝ)<n),add_mul,div_mul_cancel₀ _ (by positivity)]
      exact charge h old sig clock i n

variable [IsProbabilityMeasure μ]

def formula (one : Instrument x H T) (v : Ω) (p r k : ℝ)
    (d : ℕ) (u : Orders d z) (e : Orders 1 (arriving d z u)) :=
  let pre := arriving d z u
  let post := arriving 1 pre e
  let J := stepPrice p r k pre e
  nextMass H u e = p ^ (-J) ∧
  ∀ L ≥ d+1, ∃ i j, SameRun.Quoted one one u L i ∧
    SameRun.Quoted one one (attach d z u e) L j ∧
    Tendsto (gross x v z pre post L d) atTop (𝓝 (2*J)) ∧
    Tendsto (SameRun.increment i j) atTop (𝓝 J) ∧
    Tendsto (fun n => gross x v z pre post L d n - SameRun.increment i j n) atTop (𝓝 J)

theorem step (h : Scale p r k) (one : Instrument x H T)
    (fair : H.Fair) (start : 0 < μ.real ((H.frame 0).atZone z)) {v : Ω}
    (best : Sequence.minimumAt x v (2*k)) (d : ℕ) (u : Orders d z)
    (e : Orders 1 (arriving d z u)) :
    formula one v p r k d u e := by
  have active (n) : 0 < μ.real ((H.frame n).atZone z) := by
    rw [OneReader.same_start H n 0]
    exact start
  have same := (Trials.by_fair h u e (active d) fair).2
  refine ⟨same.trans ((Forecast.predicted_law h _).2.1 e),fun L enough => ?_⟩
  obtain ⟨i,first⟩ := (SameRun.unique_of_fair h one (active d) one fair u L (by omega)).exists
  obtain ⟨j,last⟩ := (SameRun.unique_of_fair h one (active (d+1)) one fair
    (attach d z u e) L enough).exists
  have credit := SameRun.marginal_of_fair h one (active d) one fair u e enough first last
  rw [same,points h,Nat.cast_one,mul_one] at credit
  let pre := arriving d z u
  let post := arriving 1 pre e
  let J := stepPrice p r k pre e
  have net : Tendsto (fun n => gross x v z pre post L d n - SameRun.increment i j n) atTop (𝓝 J) := by
    let m := L-(d+1)
    have date : L = d+1+m := by unfold m; omega
    have cut := SameRun.amount_of_fair h one (active d) one fair u (by omega : d ≤ L) first
    have next := SameRun.amount_of_fair h one (active (d+1)) one fair _ enough last
    rw [D0.Bias.complete] at next
    have terms (n : ℕ) : gross x v z pre post L d n - SameRun.increment i j n =
        x.priceAt v (d+1) n / (n:ℝ) + Competition.offset pre post m n := by
      unfold SameRun.increment
      rw [cut,next]
      exact date.symm ▸ window x v z pre post d m n
    simp_rw [terms]
    have amount := (best (d+1)).2.add (offset_limit h pre post m)
    rw [show 2*k+(potential p r pre post-k) = J by unfold J stepPrice post; ring] at amount
    exact amount
  have total := net.add credit
  change Tendsto (fun n => gross x v z pre post L d n - SameRun.increment i j n +
    SameRun.increment i j n) atTop (𝓝 (J+J)) at total
  simp only [sub_add_cancel,← two_mul] at total
  exact ⟨i,j,first,last,total,credit,net⟩

#print axioms D0.Origin.SingleBill.window
#print axioms D0.Origin.SingleBill.minimum
#print axioms D0.Origin.SingleBill.step
end D0.Origin.SingleBill
