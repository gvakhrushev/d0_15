import Contexts
import StoppedReceipt

/-!
The same price gives the next-name frequency after every fixed
finite suffix, on one and the same typical issued record. All words
occur arbitrarily often. There is no shift or ergodicity assumption
on the nested record beyond the original experiments.
-/
noncomputable section
namespace D0.Origin.Sequence
open D0.ScenePrice D0.Bias D0.Bias.EdgeBill D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Classical Topology

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {s z : Zone} {H : HistoryBook μ s} {p r k : ℝ} {a : Ω} {l : ℕ}
  {P : VerificationProtocol} {D : ProspectiveDynamics} {x : Run D Ω} {Y : Ω → Ω}

def often (H : HistoryBook μ s) (a : Ω) (z : Zone) (w : Orders l z) :=
  ∀ M : ℝ, ∃ N : ℕ, ∀ d ≥ N, ∀ u, a ∈ (H.frame d).named s u → M ≤ seen s z w d u

def rateAt (H : HistoryBook μ s) (a : Ω) (w : Orders l z) (e : Orders 1 (arriving l z w))
    (q : ℝ) :=
  ∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ d ≥ N, ∀ u, a ∈ (H.frame d).named s u →
    0 < seen s z w d u ∧ |(inspect s z w e).actual d u / seen s z w d u - q| ≤ ε

theorem many (h : Scale p r k) (fair : H.Fair) (z : Zone) :
    ∀ᵐ y ∂μ, y ∈ (H.frame 0).named s () → often H y z (l:=0) () := by
  filter_upwards [returns h fair z] with y visit
  intro start M
  obtain ⟨N,all⟩ := visit start
  obtain ⟨n,big⟩ := exists_nat_gt (90*M+88)
  refine ⟨max N n,fun d bound u yes => ?_⟩
  obtain ⟨left,right⟩ := max_le_iff.mp bound
  change M ≤ visits s z d u
  linarith [all d left u yes,show (n:ℝ) ≤ d by exact_mod_cast right]

omit [IsProbabilityMeasure μ] in
theorem estimate (w : Orders l z) (e : Orders 1 (arriving l z w))
    (law : (inspect s z w e).agrees H r a) {ε : ℝ} (pos : 0 < ε) :
    ∃ M : ℕ, 0 < M ∧ ∀ d u, a ∈ (H.frame d).named s u → (M:ℝ) ≤ seen s z w d u →
      |(inspect s z w e).actual d u - weight r 1 (arriving l z w) e * seen s z w d u| ≤
        ε*seen s z w d u := by
  obtain ⟨M,big,all⟩ := law ε pos
  refine ⟨M,big,fun d u yes high => ?_⟩
  rw [← factorization r s w e]
  exact all d u yes high

omit [IsProbabilityMeasure μ] in
theorem extend (h : Scale p r k) (w : Orders l z) (e : Orders 1 (arriving l z w))
    (visits' : often H a z w) (law : (inspect s z w e).agrees H r a) :
    often H a z (attach l z w e) := by
  let q := weight r 1 (arriving l z w) e
  have pos : 0 < q/2 := half_pos (weight_pos h _ _ _)
  obtain ⟨B,_,all⟩ := estimate w e law pos
  intro M
  obtain ⟨N,big⟩ := visits' (max B ((M+1)/(q/2)))
  refine ⟨N,fun d limit u yes => ?_⟩
  obtain ⟨high,large⟩ := max_le_iff.mp (big d limit u yes)
  have val := (div_le_iff₀ pos).mp large
  have limit' := (abs_le.mp (all d u yes high)).1
  rw [adjacent_counts s w e] at limit'
  unfold q at *
  split at limit' <;> linarith

omit [IsProbabilityMeasure μ] in
theorem ratio_limit (w : Orders l z) (e : Orders 1 (arriving l z w))
    (visits' : often H a z w) (law : (inspect s z w e).agrees H r a) :
    rateAt H a w e (weight r 1 (arriving l z w) e) := by
  intro ε pos
  obtain ⟨M,positive,all⟩ := estimate w e law pos
  obtain ⟨N,big⟩ := visits' M
  refine ⟨N,fun d lo u yes => ?_⟩
  have le := big d lo u yes
  have denom : 0 < seen s z w d u := lt_of_lt_of_le (Nat.cast_pos.mpr positive) le
  refine ⟨denom,?_⟩
  rw [div_sub' denom.ne',mul_comm (seen s z w d u),abs_div,abs_of_pos denom,div_le_iff₀ denom]
  exact all d u yes le

theorem all_contexts (h : Scale p r k) (fair : H.Fair) (z : Zone) :
    ∀ᵐ y ∂μ, y ∈ (H.frame 0).named s () → ∀ l, ∀ w : Orders l z, often H y z w ∧
      ∀ e, rateAt H y w e (p ^ (-stepPrice p r k (arriving l z w) e)) := by
  have all : ∀ᵐ y ∂μ, ∀ l, ∀ (w : Orders l z), ∀ e : Orders 1 (arriving l z w),
      y ∈ (H.frame 0).named s () → (inspect s z w e).agrees H r y :=
    ae_all_iff.mpr fun l => ae_all_iff.mpr fun w => ae_all_iff.mpr fun e =>
      (inspect s z w e).strong h fair
  filter_upwards [all,many h fair z] with y ok base
  intro start
  have each : ∀ n, ∀ w : Orders n z, often H y z w :=
    chain (M:=fun n w => often H y z (l:=n) w) (base start)
      (fun n w e prior => extend h w e prior (ok n w e start))
  intro n w
  refine ⟨each n w,fun e => ?_⟩
  rw [← (Forecast.predicted_law h (arriving n z w)).2.1 e]
  exact ratio_limit w e (each n w) (ok n w e start)

theorem from_fair (h : Scale p r k) (sym : H.Fair) :
    ∀ᵐ y ∂μ, y ∈ (H.frame 0).named s () → ∀ z l, ∀ w : Orders l z, often H y z w ∧
      ∀ e, rateAt H y w e (p ^ (-stepPrice p r k (arriving l z w) e)) := by
  have take := all_contexts h sym
  filter_upwards [take .a,take .b,take .c] with y f g i
  intro start z
  cases z
  · exact f start
  · exact g start
  · exact i start

theorem named (h : Scale p r k) (V : VerificationContract P) (one : Instrument x H Y)
    (tests : Trials x H P) :
    ∀ᵐ y ∂μ, y ∈ (H.frame 0).named s () → ∀ z l, ∀ w : Orders l z, often H y z w ∧
      ∀ e, rateAt H y w e (p ^ (-stepPrice p r k (arriving l z w) e)) :=
  from_fair h (Trials.fair h V one tests)

#print axioms D0.Origin.Sequence.many
#print axioms D0.Origin.Sequence.estimate
#print axioms D0.Origin.Sequence.extend
#print axioms D0.Origin.Sequence.ratio_limit
#print axioms D0.Origin.Sequence.all_contexts
#print axioms D0.Origin.Sequence.from_fair
#print axioms D0.Origin.Sequence.named
end D0.Origin.Sequence
