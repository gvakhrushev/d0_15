import BestMean

/-!
A sustainable posted rate is tested on actual lists from one old
state. Even this deliberately weak form of availability, without
closure under concatenation, gives the same sharp lower boundary.
-/
noncomputable section
namespace D0.Origin.Competition
open D0.ScenePrice D0.Bias D0.Bias.EdgeBill D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D : ProspectiveDynamics} {s : Run D Ω} {p r k : ℝ}
  {Y : Ω → Ω} {i : ℕ} {x : Ω} {c : ℝ}

def sustained (s : Run D Ω) (x : Ω) (i : ℕ) (c : ℝ) :=
  ∃ K : ℝ, ∀ M : ℕ, ∃ N ≥ M, ∃ a, makes s x i N a ∧ a ≤ K+c*N

theorem constant (s : Run D Ω) (Y : Ω → Ω) (x : Ω) (i : ℕ) (c : ℝ) :
    sustained s x i c ↔ reusable s Y i 1 (fun _ => c) x := by
  simp only [sustained,reusable,one_mul,chunk,Finset.sum_const,Finset.card_range,nsmul_eq_mul,
    mul_comm c]

theorem necessary (h : Scale p r k) (v : s.Replay) (yes : sustained s x i c) : k ≤ c := by
  by_contra! cheaper
  obtain ⟨K,works⟩ := yes
  obtain ⟨M,high⟩ := exists_nat_gt ((K+2)/(k-c))
  obtain ⟨N,late,a,⟨w,go,done,rfl⟩,cap⟩ := works M
  have lo := s.receipt_floor h v i _ x w go done
  have hi := (div_lt_iff₀ (sub_pos.mpr cheaper)).mp (high.trans_le (Nat.cast_le.mpr late))
  linarith

variable [MeasurableSpace Ω] {μ : Measure Ω}

theorem iff_rate (h : Scale p r k) (v : Signal s Y μ) (clock : Work.Clock s k Y x)
    (i : ℕ) (c : ℝ) : sustained s x i c ↔ k ≤ c := by
  refine ⟨necessary h v.tests,fun le => ⟨16/11,fun M => ⟨M,le_rfl,_,paid s x i M,?_⟩⟩⟩
  linarith [charged h v clock i M,mul_le_mul_of_nonneg_right le (Nat.cast_nonneg (α:=ℝ) M)]

theorem actually_paid (h : Scale p r k) (v : Signal s Y μ) (clock : Work.Clock s k Y x)
    (i : ℕ) : Tendsto (fun N : ℕ => s.priceAt x i N / (N:ℝ)) atTop (𝓝 k) := by
  have zero := tendsto_const_div_atTop_nhds_zero_nat (2:ℝ)
  have lo : Tendsto (fun n : ℕ => k - 2/(n:ℝ)) atTop (𝓝 k) := by
    simpa using (tendsto_const_nhds (x:=k)).sub zero
  have hi : Tendsto (fun n : ℕ => k + 2/(n:ℝ)) atTop (𝓝 k) := by
    simpa using (tendsto_const_nhds (x:=k)).add zero
  apply tendsto_of_tendsto_of_tendsto_of_le_of_le' lo hi
  · filter_upwards [eventually_gt_atTop 0] with n pos
    rw [le_div_iff₀ (by positivity : (0:ℝ)<n),sub_mul,div_mul_cancel₀ _ (by positivity)]
    exact paid_floor s h v.tests x i n
  · filter_upwards [eventually_gt_atTop 0] with n pos
    rw [div_le_iff₀ (by positivity : (0:ℝ)<n),add_mul,div_mul_cancel₀ _ (by positivity)]
    linarith [charged h v clock i n]

#print axioms D0.Origin.Competition.constant
#print axioms D0.Origin.Competition.necessary
#print axioms D0.Origin.Competition.iff_rate
#print axioms D0.Origin.Competition.actually_paid
end D0.Origin.Competition
