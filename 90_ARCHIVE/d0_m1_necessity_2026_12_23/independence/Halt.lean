import History
import Mathlib.MeasureTheory.Measure.Real

/-! Count the actual addresses under consistent refinement. Finite
inspection for almost every continued preparation implies tightness,
with no bound on the mean or on the time to the last answer. -/
namespace D0.Independent.History
open Filter Topology MeasureTheory
noncomputable section

variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {a : ∀ n, Volume (J n) (y n)} (f : ∀ n, History (a n))

abbrev Name (n : ℕ) := Σ i, Fin ((a n).probe i).q.last.card

def number (n : ℕ) (z : Name (a := a) n) :=
  Ask.spent ((f n).query z.1) (f n).start z.2

variable {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
  (draw : ∀ n, Ω → Name (a := a) n)

def event (m : ℕ) : Set Ω := {ω | ∃ n, m < number f n (draw n ω)}

theorem finite_of_halt
    (visible : ∀ n, Measurable (fun ω => number f n (draw n ω)))
    (mass : ∀ n m, μ.real {ω | m < number f n (draw n ω)} =
      ((f n).heavy m:ℝ)/(a n).base)
    (halts : ∀ᵐ ω ∂μ, ∃ m, ∀ n, number f n (draw n ω) ≤ m) :
    finiteReading f := by
  have meas (m) : MeasurableSet (event f draw m) := by
    unfold event
    rw [Set.setOf_exists]
    exact MeasurableSet.iUnion fun n =>
      measurableSet_lt measurable_const (visible n)
  have mono : Antitone (event f draw) := by
    rintro m k le ω ⟨n,h⟩
    exact ⟨n,le.trans_lt h⟩
  have zero : μ (⋂ m, event f draw m) = 0 := by
    apply measure_mono_null _ (ae_iff.mp halts)
    intro ω hw
    rintro ⟨m,hm⟩
    obtain ⟨n,bad⟩ := Set.mem_iInter.mp hw m
    exact (not_lt.mpr (hm n)) bad
  have small := tendsto_measure_iInter_atTop (μ := μ)
    (fun m => (meas m).nullMeasurableSet) mono ⟨0,measure_ne_top _ _⟩
  rw [zero] at small
  have real : Tendsto (fun m => μ.real (event f draw m)) atTop (𝓝 0) := by
    simpa only [Function.comp_def,ENNReal.toReal_zero,measureReal_def] using
      (ENNReal.tendsto_toReal ENNReal.zero_ne_top).comp small
  intro c
  have sc : Tendsto (fun m => μ.real (event f draw m) * c) atTop (𝓝 0) := by
    simpa only [zero_mul] using real.mul_const (c:ℝ)
  obtain ⟨m,h⟩ := (sc.eventually (gt_mem_nhds zero_lt_one)).exists
  refine ⟨m,Eventually.of_forall fun n => ?_⟩
  have sub : {ω | m < number f n (draw n ω)} ⊆ event f draw m :=
    fun _ hi => ⟨n,hi⟩
  have z := (mul_le_mul_of_nonneg_right (measureReal_mono (μ := μ) sub)
    (Nat.cast_nonneg c)).trans_lt h
  have pos : 0 < ((a n).base:ℝ) := by exact_mod_cast (a n).occupied
  rw [mass,div_mul_eq_mul_div,div_lt_iff₀ pos,one_mul] at z
  exact_mod_cast z

end
end D0.Independent.History
