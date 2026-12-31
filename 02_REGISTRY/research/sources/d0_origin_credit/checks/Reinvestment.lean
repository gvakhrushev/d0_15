import PriceGap
import Repeated

/-!
No publicly repeatable work discount can remain unused. The target
is fixed in advance. Competitors need not retain the intermediate
answers, run at the same speed or use the same implementation at
different deadlines. The allowed startup correction can depend on x.
-/
noncomputable section
namespace D0.Origin.Competition
open D0.ScenePrice D0.Bias D0.Bias.EdgeBill D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D : ProspectiveDynamics} {s : Run D Ω}
  {p r k : ℝ} {Y : Ω → Ω} {i d : ℕ} {x : Ω}

def rate (s : Run D Ω) (i d : ℕ) (x : Ω) := s.priceAt x i d

/-- A rival reports a budget per block of the old preparation.
Even an arbitrarily late subsequence of actual feasible receipts
suffices. No new fixed allowance for each block is permitted. -/
def reusable (s : Run D Ω) (Y : Ω → Ω) (i d : ℕ) (b : Ω → ℝ) (x : Ω) :=
  ∃ K : ℝ, ∀ M : ℕ, ∃ n ≥ M, ∃ a, makes s x i (d*n) a ∧
    a ≤ K + chunk (Y^[d]) b n x

theorem grows {T : Ω → Ω} {g : Ω → ℝ} {ε : ℝ} (positive : 0 < ε)
    (none : ∀ j : ℕ, 0 ≤ g (T^[j] x))
    (back : ∀ N : ℕ, ∃ j ≥ N, ε ≤ g (T^[j] x)) (B : ℝ) :
    ∃ M : ℕ, ∀ n ≥ M, B < chunk T g n x := by
  have mono {m n : ℕ} (le : m ≤ n) : chunk T g m x ≤ chunk T g n x :=
    Finset.sum_le_sum_of_subset_of_nonneg (Finset.range_mono le) (fun j _ _ => none j)
  have many (l : ℕ) : ∃ j : ℕ, l*ε ≤ chunk T g j x := by
    induction l with
    | zero => exact ⟨0,by simp [chunk]⟩
    | succ l ih =>
      obtain ⟨j,hj⟩ := ih
      obtain ⟨k,hk,hit⟩ := back j
      have pre := hj.trans (mono hk)
      refine ⟨k+1,?_⟩
      rw [Nat.cast_succ,add_mul,one_mul,chunk,Finset.sum_range_succ]
      exact add_le_add pre hit
  obtain ⟨l,h⟩ := exists_nat_gt (B/ε)
  obtain ⟨M,big⟩ := many l
  exact ⟨M,fun _ le => ((div_lt_iff₀ positive).mp h).trans_le (big.trans (mono le))⟩

variable [MeasurableSpace Ω] {μ : Measure Ω}

theorem chunks (v : Signal s Y μ) (x : Ω) (i d n : ℕ) :
    chunk (Y^[d]) (rate s i d) n x = s.priceAt x i (d*n) := by
  induction n with
  | zero => simp [chunk,v.prices]
  | succ n ih =>
    rw [Nat.mul_succ,s.chain,chunk,Finset.sum_range_succ,← Function.iterate_mul]
    unfold chunk at ih
    rw [ih,rate,← v.later (Y^[d*n] x) i d,← Function.iterate_add_apply,v.later]

theorem at_cost (v : Signal s Y μ) (i d : ℕ) (x : Ω) :
    reusable s Y i d (rate s i d) x := by
  refine ⟨0,fun M => ⟨M,le_rfl,_,paid s x i (d*M),?_⟩⟩
  rw [chunks v,zero_add]

theorem published (v : Signal s Y μ) (i d : ℕ) : Measurable (rate s i d) := by
  have e : rate s i d = fun x => ∑ j ∈ Finset.range d, starting s (Y^[i+j] x) :=
    funext fun x => v.prices x i d
  rw [e]
  exact Finset.measurable_fun_sum _ (fun j _ => v.obs.comp (v.stable.iterate _).measurable)

theorem finite_loss (h : Scale p r k) (v : Signal s Y μ) (clock : Work.Clock s k Y x)
    (b : Ω → ℝ) {K a : ℝ} {n : ℕ} (yes : makes s x i (d*n) a)
    (offered : a ≤ K + chunk (Y^[d]) b n x) :
    chunk (Y^[d]) (fun u => rate s i d u - b u) n x ≤ K+2 := by
  unfold chunk
  rw [Finset.sum_sub_distrib]
  change chunk (Y^[d]) (rate s i d) n x - chunk (Y^[d]) b n x ≤ _
  rw [chunks v]
  linarith [least yes,two_ticks h v clock i (d*n)]

variable [IsProbabilityMeasure μ] {P : VerificationProtocol}

/-- A weakly lower, measurable price schedule purchasable repeatedly
on this account must coincide with the actual cost almost everywhere.
In particular this excludes a strictly lower price on any event of
positive measure, with no integrability of a quote as an input. -/
theorem exhausted_of_gap (v : Signal s Y μ)
    (bounded : ∀ᵐ x ∂μ, ∃ B : ℝ, ∀ n a, makes s x i n a → s.priceAt x i n ≤ a+B)
    {b : Ω → ℝ} (read : Measurable b) (lower : b ≤ᵐ[μ] rate s i d)
    (issued : ∀ᵐ x ∂μ, reusable s Y i d b x) : b =ᵐ[μ] rate s i d := by
  let T := Y^[d]
  have stable : MeasurePreserving T μ μ := v.stable.iterate d
  let g := fun x => rate s i d x - b x
  have vis : Measurable g := (published v i d).sub read
  have none : ∀ᵐ x ∂μ, ∀ j : ℕ, 0 ≤ g (T^[j] x) := by
    apply ae_all_iff.mpr
    intro j
    exact (stable.iterate j).quasiMeasurePreserving.ae
      (lower.mono fun y le => sub_nonneg.mpr le)
  let B (n : ℕ) := {x | 1/((n:ℝ)+1) ≤ g x}
  have tests (n) : MeasurableSet (B n) := measurableSet_le measurable_const vis
  filter_upwards [bounded,lower,issued,none,
    ae_all_iff.mpr (fun n => Work.again stable (tests n))] with x clock le easy no turns
  apply le.antisymm
  by_contra! less
  have pos : 0 < g x := sub_pos.mpr less
  obtain ⟨n,higher⟩ := exists_nat_gt (1/g x)
  have first : 1/((n:ℝ)+1) ≤ g x := by
    rw [div_le_iff₀ (by positivity)]
    linarith [(div_lt_iff₀ pos).mp higher]
  obtain ⟨B,bound⟩ := clock
  obtain ⟨K,can⟩ := easy
  obtain ⟨M,large⟩ := grows (by positivity : 0 < 1/((n:ℝ)+1)) no (fun N => turns n 0 N first) (K+B)
  obtain ⟨l,hl,a,go,ok⟩ := can M
  apply (large l hl).not_ge
  unfold g chunk
  rw [Finset.sum_sub_distrib]
  change chunk (Y^[d]) (rate s i d) l x - chunk (Y^[d]) b l x ≤ _
  rw [chunks v]
  linarith [bound _ _ go]

theorem exhausted_at (h : Scale p r k) (v : Signal s Y μ)
    (clocks : ∀ᵐ x ∂μ, Work.Clock s k Y x)
    {b : Ω → ℝ} (read : Measurable b) (lower : b ≤ᵐ[μ] rate s i d)
    (issued : ∀ᵐ x ∂μ, reusable s Y i d b x) : b =ᵐ[μ] rate s i d :=
  exhausted_of_gap v (clocks.mono fun x clock => ⟨2,fun n _ go =>
    by linarith [least go,two_ticks h v clock i n]⟩) read lower issued

theorem exhausted (h : Scale p r k) (V : VerificationContract P)
    (v : Signal s Y μ) (probes : Probes s μ P r k Y)
    {b : Ω → ℝ} (read : Measurable b) (lower : b ≤ᵐ[μ] rate s i d)
    (issued : ∀ᵐ x ∂μ, reusable s Y i d b x) : b =ᵐ[μ] rate s i d :=
  exhausted_at h v (v.all h V probes) read lower issued

#print axioms D0.Origin.Competition.grows
#print axioms D0.Origin.Competition.chunks
#print axioms D0.Origin.Competition.at_cost
#print axioms D0.Origin.Competition.published
#print axioms D0.Origin.Competition.finite_loss
#print axioms D0.Origin.Competition.exhausted_of_gap
#print axioms D0.Origin.Competition.exhausted_at
#print axioms D0.Origin.Competition.exhausted
end D0.Origin.Competition
