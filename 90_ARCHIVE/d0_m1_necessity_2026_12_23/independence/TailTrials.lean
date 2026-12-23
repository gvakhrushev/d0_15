import JointAnswer
import Mathlib.MeasureTheory.Integral.Bochner.Set

/-! Paired exchanges give an alternative test. Only one number per
exchange is compared with the law of one observable. Neither a
common reader nor a coupling of all editions is an input. -/
namespace D0.Independent
open D0.GRFinish MeasureTheory Set Filter Topology
noncomputable section

theorem Tail.continuous (j : ℕ) : Continuous (exchange j) := by
  apply continuous_pi
  intro i
  obtain ⟨k,rfl⟩ := (move j).surjective i
  have eq : (fun h : Tape => exchange j h (move j k)) = (fun h => h k) :=
    funext fun h => MeasurableEquiv.piCongrLeft_apply_apply (move j)
      (β := fun _ => Bool) h k
  rw [eq]
  exact continuous_apply _

namespace Printer
variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x} (f : Printer v)
  (μ : Measure Old) [IsProbabilityMeasure μ]

def rate (j : ℕ) := ∫ h, Sheet.gap v (f.word h) (f.word (Tail.exchange j h)) ∂μ

def live (j : ℕ) (β : ℝ) :=
  ∃ E : Set Old, MeasurableSet E ∧ β ≤ μ.real E ∧ ∀ h ∈ E, f.distinct h (Tail.exchange j h)

theorem cost {j : ℕ} {β : ℝ} (ok : f.live μ j β) : β * level f.plan ≤ f.rate μ j := by
  obtain ⟨E,m,w,u⟩ := ok
  have cont : Continuous fun h => Sheet.gap v (f.word h) (f.word (Tail.exchange j h)) := by
    have c : Continuous fun p : Sheet v × Sheet v => Sheet.gap v p.1 p.2 :=
      continuous_of_discreteTopology
    have both : Continuous fun h => (f.word h, f.word (Tail.exchange j h)) :=
      f.finite.prodMk (f.finite.comp (Tail.continuous j))
    simpa only [Function.comp_apply] using c.comp both
  apply le_trans (mul_le_mul_of_nonneg_right w (show 0 ≤ level f.plan by
    unfold level; positivity))
  rw [← smul_eq_mul,← integral_indicator_const _ m]
  refine integral_mono ((integrable_const _).indicator m)
    (cont.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)) fun h => ?_
  by_cases e : h ∈ E
  · rw [indicator_of_mem e]
    exact f.obstruction (u h e)
  rw [indicator_of_notMem e]
  unfold Sheet.gap
  positivity

variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {z : ∀ n, Volume (J n) (y n)} (p : ∀ n, Printer (z n))

theorem paired {ν : Measure Bool} [IsProbabilityMeasure ν] {A : Set Tail.Tape}
    (meas : MeasurableSet A) {β : ℝ} (pos : 0 < β)
    (check : ∃ᶠ j in atTop, (∀ᶠ n in atTop, (p n).live μ j β) ∧
      ∀ ε : ℝ, 0 < ε → ∀ᶠ n in atTop, (p n).rate μ j ≤ Tail.change (Tail.law ν) A j + ε) :
    Volume.robust z := by
  refine (Volume.threshold _).mpr (Metric.tendsto_nhds.mpr fun ε h => ?_)
  have b : 0 < β*ε/2 := by positivity
  obtain ⟨j,⟨k,test⟩,low⟩ := (check.and_eventually ((Tail.product ν meas).eventually
    (gt_mem_nhds b))).exists
  filter_upwards [k,test _ b] with n good small
  rw [Real.dist_eq,sub_zero,abs_of_nonneg (show 0 ≤ (z n).load by
    unfold Volume.load; positivity)]
  apply lt_of_mul_lt_mul_left _ pos.le
  have weak : (z n).load ≤ level (p n).plan := by
    apply div_le_div_of_nonneg_right _ (by positivity)
    exact Nat.cast_le.mpr (le_trans ((z n).necessary _) (Nat.le_succ _))
  apply lt_of_le_of_lt ((mul_le_mul_of_nonneg_left weak pos.le).trans ((p n).cost μ good))
  linarith

end Printer
end
end D0.Independent
