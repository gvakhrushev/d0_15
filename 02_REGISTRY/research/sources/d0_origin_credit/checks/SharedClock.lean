import SharedMean

/-!
The same aggregate meter supplies the bounded residual and all
fixed- and variable-length comparisons, including coupled rivals.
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
variable [MeasurableSpace Ω] {μ : Measure Ω} {H : HistoryBook μ z} {T U : Ω → Ω}

omit [MeasurableSpace Ω] in
theorem above (h : Scale p r k) (old : retest x) (v : Ω) (n : ℕ) :
    (2*k)*n - x.priceAt v 0 n ≤ carry x (2*k) v := by
  have b : BddAbove (Set.range fun i : ℕ => (2*k)*i - x.priceAt v 0 i) := by
    refine ⟨32/11,?_⟩
    rintro _ ⟨i,rfl⟩
    linarith [payment h old v 0 i]
  exact le_ciSup b n

theorem band (h : Scale p r k) (old : retest x) (sig : Signal x T μ) (v : Ω) :
    0 ≤ carry x (2*k) v ∧ carry x (2*k) v ≤ 32/11 := by
  refine ⟨?_,ciSup_le (fun n => ?_)⟩
  · simpa [sig.prices] using above h old v 0
  · linarith [payment h old v 0 n]

theorem due_le (h : Scale p r k) (old : retest x) (sig : Signal x T μ) (v : Ω) :
    due x (2*k) T v ≤ starting x v := by
  have upper : carry x (2*k) (T v) ≤ starting x v + carry x (2*k) v - 2*k := by
    apply ciSup_le
    intro n
    have b := above h old v (1+n)
    rw [x.chain,Nat.zero_add,D0.Bias.first,Nat.cast_add,Nat.cast_one,← sig.later,Function.iterate_one] at b
    unfold starting
    linarith
  unfold due
  linarith

theorem charge (h : Scale p r k) (old : retest x) (sig : Signal x T μ)
    {v : Ω} (clock : Work.Clock x (2*k) T v) (i n : ℕ) :
    x.priceAt v i n ≤ (2*k)*n + 32/11 := by
  rw [clock]
  linarith [(band h old sig (T^[i+n] v)).2,(band h old sig (T^[i] v)).1]

theorem gap (h : Scale p r k) (old : retest x) (sig : Signal x T μ)
    {v : Ω} (clock : Work.Clock x (2*k) T v) (i n : ℕ) :
    x.priceAt v i n ≤ (x.quote i n v:ℝ) + 5 := by
  have loose : x.priceAt v i n < (x.quote i n v:ℝ) + 6 := by
    linarith [charge h old sig clock i n,low h old v i n]
  unfold Run.priceAt at loose ⊢
  rw [x.sum] at loose ⊢
  exact_mod_cast (show (∑ j ∈ Finset.range n, x.spent (i+j) v) ≤ x.quote i n v + 5 from by
    have strict : (∑ j ∈ Finset.range n, x.spent (i+j) v) < x.quote i n v + 6 := by
      exact_mod_cast loose
    omega)

variable [IsProbabilityMeasure μ]

theorem valid (h : Scale p r k) (old : retest x) (sig : Signal x T μ) :
    Integrable (carry x (2*k)) μ := by
  apply Integrable.of_bound sig.probe.aestronglyMeasurable (32/11)
  apply ae_of_all
  intro v
  rw [Real.norm_eq_abs,abs_of_nonneg (band h old sig v).1]
  exact (band h old sig v).2

theorem force_of_losses (h : Scale p r k) (one : Instrument x H T)
    (old : retest x) {extra : ℕ} (tests : manyLosses x H extra) :
    Calendar.conclusion x H T (2*k) := by
  obtain ⟨int,mean,fair⟩ := exact_of_losses h one old tests
  have ci := valid h old one.signal
  have real := Debit.clock_from_carry one.signal ci (due_le h old one.signal) int mean
  refine ⟨?_,fair,real,least_from_carry one.signal (B:=32/11)
    (fun v j n _ ok => by linarith [low h old v j n,least ok]) ci real⟩
  intro j _ _
  apply exhausted_of_gap one.signal
  filter_upwards [real] with v clock
  exact ⟨5,fun n _ ok => by linarith [least ok,gap h old one.signal clock j n]⟩

theorem force (h : Scale p r k) (V : VerificationContract P) (one : Instrument x H T)
    (old : retest x) (small : Calendar.scales C W) (live : series x H P C W F) :
    Calendar.conclusion x H T (2*k) :=
  force_of_losses h one old (losses h V old small live)

#print axioms D0.Origin.SingleBill.above
#print axioms D0.Origin.SingleBill.band
#print axioms D0.Origin.SingleBill.due_le
#print axioms D0.Origin.SingleBill.charge
#print axioms D0.Origin.SingleBill.gap
#print axioms D0.Origin.SingleBill.valid
#print axioms D0.Origin.SingleBill.force_of_losses
#print axioms D0.Origin.SingleBill.force
end D0.Origin.SingleBill
