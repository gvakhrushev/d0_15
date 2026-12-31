import SharedBill

/-!
One list, one charged address change, two possible late questions.
The score is computed after the physical work and empirical law have
been established. There is no split of the physical actions.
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
open D0.Bias.EdgeBill D0.Origin.Forecast

def score (p r k : ℝ) (z : Zone) (b : Orders 1 z → ℝ) (e : Orders 1 z) :=
  b e + (potential p r z (arriving 1 z e)-k)

theorem unique (h : Scale p r k) {q b : Orders 1 z → ℝ}
    (law : probability q) (offered : ∀ e, 2*k ≤ b e) :
    0 ≤ excess p q (score p r k z b) ∧
      (excess p q (score p r k z b) = 0 ↔ q = weight r 1 z ∧ b = flat (2*k) z) := by
  let l := fun e => b e - k
  have eq : score p r k z b = Competition.score p r k z l (flat k z) := by
    funext e
    unfold score Competition.score l flat
    ring
  rw [eq]
  have done := joint h (l:=l) (g:=flat k z) law
    (fun e => by unfold l; linarith [offered e]) (fun _ => le_rfl)
  refine ⟨done.1,done.2.trans ?_⟩
  refine and_congr_right fun _ => ⟨fun pair => ?_,fun base => ⟨?_,rfl⟩⟩
  · funext e
    have at_e := congrFun pair.1 e
    unfold l flat at at_e
    unfold flat
    linarith
  · funext e
    unfold l
    rw [base]
    unfold flat
    ring

variable [MeasurableSpace Ω] {μ : Measure Ω} {H : HistoryBook μ z} {T U : Ω → Ω}
variable [IsProbabilityMeasure μ]

def history (one : Instrument x H T) (p r k : ℝ) (v : Ω) :=
  (∀ d, ∃! u, v ∈ (H.frame d).named z u) ∧
  Sequence.minimumAt x v (2*k) ∧
  (∀ s l, ∀ w : Orders l s, Sequence.often H v s w ∧
    ∀ f, Sequence.rateAt H v w f (p ^ (-stepPrice p r k (arriving l s w) f))) ∧
  ∀ d u e, v ∈ (H.frame (d+1)).named z (attach d z u e) → formula one v p r k d u e

theorem continuation_of_losses (h : Scale p r k) (one : Instrument x H T)
    (old : retest x) {extra : ℕ} (tests : manyLosses x H extra)
    (active : 0 < μ.real ((H.frame 0).atZone z)) :
    Calendar.conclusion x H T (2*k) ∧
    (∀ᵐ v ∂μ, v ∈ (H.frame 0).atZone z → history one p r k v) ∧
    (∃ v, v ∈ (H.frame 0).atZone z ∧ history one p r k v) := by
  have result := force_of_losses h one old tests
  have all : ∀ᵐ v ∂μ, v ∈ (H.frame 0).atZone z → history one p r k v := by
    filter_upwards [result.2.2.1,Sequence.from_fair h result.2.1] with v clock words
    intro start
    rw [← Sequence.starts] at start
    have paid := minimum h old one.signal clock
    exact ⟨Sequence.issued start,paid,words start,
      fun d u e _ => step h one result.2.1 active paid d u e⟩
  have positive := (measureReal_eq_zero_iff (measure_ne_top μ _)).not.mp active.ne'
  obtain ⟨v,yes,valid⟩ := Measure.exists_mem_of_measure_ne_zero_of_ae positive (ae_restrict_of_ae all)
  exact ⟨result,all,v,yes,valid yes⟩

theorem continuation (h : Scale p r k) (V : VerificationContract P) (one : Instrument x H T)
    (old : retest x) (small : Calendar.scales C W) (live : series x H P C W F)
    (active : 0 < μ.real ((H.frame 0).atZone z)) :
    Calendar.conclusion x H T (2*k) ∧
    (∀ᵐ v ∂μ, v ∈ (H.frame 0).atZone z → history one p r k v) ∧
    (∃ v, v ∈ (H.frame 0).atZone z ∧ history one p r k v) :=
  continuation_of_losses h one old (losses h V old small live) active

#print axioms D0.Origin.SingleBill.unique
#print axioms D0.Origin.SingleBill.continuation_of_losses
#print axioms D0.Origin.SingleBill.continuation
end D0.Origin.SingleBill
