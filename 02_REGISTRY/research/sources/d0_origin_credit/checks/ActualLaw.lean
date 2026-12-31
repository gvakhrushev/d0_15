import EveryWord

/-!
Continuation on a single issued history. The same realisation gives
both clocks, both integer tables and the observed frequencies. No
choice of a representative branch is needed for this conclusion.
-/
noncomputable section
namespace D0.Origin.Sequence
open D0.ScenePrice D0.Bias D0.Bias.EdgeBill D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open D0.Origin.Competition MeasureTheory Filter
open scoped Classical Topology

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {s : Zone} {H : HistoryBook μ s} {p r k : ℝ} {a : Ω}
  {P : VerificationProtocol} {D E : ProspectiveDynamics}
  {x : Run D Ω} {y : Run E Ω} {Y Z : Ω → Ω}

omit [IsProbabilityMeasure μ] in
theorem issued (start : a ∈ (H.frame 0).named s ()) (d : ℕ) :
    ∃! u, a ∈ (H.frame d).named s u := by
  induction d with
  | zero => exact ⟨(),start,fun _ _ => rfl⟩
  | succ d ih =>
    obtain ⟨u,hit,_⟩ := ih
    rw [H.extend,Set.mem_iUnion] at hit
    obtain ⟨e,yes⟩ := hit
    refine ⟨attach d s u e,yes,fun w also => ?_⟩
    have eq : (⟨s,w⟩ : Item (d+1)) = ⟨s,attach d s u e⟩ := Eq.trans (Eq.symm also) yes
    exact eq_of_heq (Sigma.mk.inj eq).2

omit [IsProbabilityMeasure μ] in
theorem starts : (H.frame 0).named s () = (H.frame 0).atZone s := by
  ext a
  constructor
  · intro yes
    exact congrArg Sigma.fst yes
  · intro atZone
    have f (x : Item 0) (eq : x.1 = s) : x = ⟨s,()⟩ := by
      obtain ⟨t,w⟩ := x
      change t = s at eq
      subst t
      rfl
    exact f _ atZone

def minimumAt (x : Run D Ω) (a : Ω) (k : ℝ) :=
  ∀ i, (∀ c, sustained x a i c ↔ k ≤ c) ∧
    Tendsto (fun N : ℕ => x.priceAt a i N / (N:ℝ)) atTop (𝓝 k)

def accountAt (one : Instrument x H Y) (two : Instrument y H Z) (a : Ω)
    (p r k : ℝ) (d : ℕ) (u : Orders d s) (e : Orders 1 (arriving d s u)) :=
  let z := arriving d s u
  let t := arriving 1 z e
  let J := stepPrice p r k z e
  nextMass H u e = p ^ (-J) ∧
  ∀ T ≥ d+1, ∃ i j, SameRun.Quoted one two u T i ∧
    SameRun.Quoted one two (attach d s u e) T j ∧
    let gross := fun N => cost (raw x a 0) (raw y a 0) s t T (d+1) N -
      cost (raw x a 0) (raw y a 0) s z T d N
    Tendsto gross atTop (𝓝 (2*J)) ∧
    Tendsto (SameRun.increment i j) atTop (𝓝 J) ∧
    Tendsto (fun N => gross N - SameRun.increment i j N) atTop (𝓝 J)

def history (one : Instrument x H Y) (two : Instrument y H Z) (p r k : ℝ) (a : Ω) :=
  (∀ d, ∃! u, a ∈ (H.frame d).named s u) ∧
  minimumAt x a k ∧ minimumAt y a k ∧
  (∀ z l, ∀ w : Orders l z, often H a z w ∧
    ∀ f, rateAt H a w f (p ^ (-stepPrice p r k (arriving l z w) f))) ∧
  ∀ d u e, a ∈ (H.frame (d+1)).named s (attach d s u e) → accountAt one two a p r k d u e

theorem by_accounts (h : Scale p r k) (one : Instrument x H Y) (two : Instrument y H Z)
    (sym : H.Fair) (left : ∀ᵐ a ∂μ, Work.Clock x k Y a) (right : ∀ᵐ a ∂μ, Work.Clock y k Z a)
    (active : 0 < μ.real ((H.frame 0).atZone s)) :
    (∀ᵐ a ∂μ, a ∈ (H.frame 0).atZone s → history one two p r k a) ∧
    (∃ a, a ∈ (H.frame 0).atZone s ∧ history one two p r k a) := by
  have book : ∀ᵐ a ∂μ, ∀ d u e, accountAt one two a p r k d u e := by
    refine ae_all_iff.mpr fun d => ae_all_iff.mpr fun u => ae_all_iff.mpr fun e => ?_
    filter_upwards [Trials.by_clocks h one u e two left right] with a gross
    have live (n : ℕ) : 0 < μ.real ((H.frame n).atZone s) := by
      rw [OneReader.same_start H n 0]
      exact active
    have same := (Trials.by_fair h u e (live d) sym).2
    refine ⟨same.trans ((Forecast.predicted_law h _).2.1 e),fun T hi => ?_⟩
    obtain ⟨i,first⟩ := (SameRun.unique_of_fair h one (live d) two sym u T (by omega)).exists
    obtain ⟨j,last⟩ := (SameRun.unique_of_fair h one (live (d+1)) two sym (attach d s u e) T hi).exists
    have credit := SameRun.marginal_of_fair h one (live d) two sym u e hi first last
    rw [same,points h,Nat.cast_one,mul_one] at credit
    have net := (gross T).sub credit
    change Tendsto _ _ (𝓝 (2*stepPrice p r k (arriving d s u) e -
      stepPrice p r k (arriving d s u) e)) at net
    rw [two_mul,add_sub_cancel_right] at net
    exact ⟨i,j,first,last,gross T,credit,net⟩
  have all : ∀ᵐ a ∂μ, a ∈ (H.frame 0).atZone s → history one two p r k a := by
    filter_upwards [left,right,from_fair h sym,book] with a c g paths full
    intro root
    rw [← starts] at root
    exact ⟨issued root,fun i => ⟨iff_rate h one.signal c i,actually_paid h one.signal c i⟩,
      fun i => ⟨iff_rate h two.signal g i,actually_paid h two.signal g i⟩,
      paths root,fun d u e _ => full d u e⟩
  have positive := (measureReal_eq_zero_iff (measure_ne_top μ _)).not.mp active.ne'
  obtain ⟨a,yes,valid⟩ := Measure.exists_mem_of_measure_ne_zero_of_ae positive (ae_restrict_of_ae all)
  exact ⟨all,a,yes,valid yes⟩

theorem continuation (h : Scale p r k) (V : VerificationContract P) (one : Instrument x H Y)
    (tests : Trials x H P) (two : Instrument y H Z) (other : Probes y μ P r k Z)
    (active : 0 < μ.real ((H.frame 0).atZone s)) :
    (∀ᵐ a ∂μ, a ∈ (H.frame 0).atZone s → history one two p r k a) ∧
    (∃ a, a ∈ (H.frame 0).atZone s ∧ history one two p r k a) :=
  by_accounts h one two (Trials.fair h V one tests) (one.signal.all h V (Trials.probes h one tests))
    (two.signal.all h V other) active

#print axioms D0.Origin.Sequence.issued
#print axioms D0.Origin.Sequence.starts
#print axioms D0.Origin.Sequence.by_accounts
#print axioms D0.Origin.Sequence.continuation
end D0.Origin.Sequence
