import Mathlib.MeasureTheory.Measure.MeasuredSets
import Mathlib.Probability.ProductMeasure
import Mathlib.MeasureTheory.Measure.Real
import Mathlib.Tactic.Linarith

/-! An old binary reading on the paid product is insensitive in probability
to a sufficiently late exchange of two places. No bound on a computation,
no independence of outputs and no continuity of the event is used. -/
namespace D0.Independent.Tail
open MeasureTheory Filter MeasurableSpace Set Topology
open scoped symmDiff ENNReal
noncomputable section

abbrev Tape := ℕ → Bool

def move (j : ℕ) := Equiv.swap (3*j) (3*j+1)

def exchange (j : ℕ) : Tape ≃ᵐ Tape :=
  MeasurableEquiv.piCongrLeft (fun _ : ℕ => Bool) (move j)

def change (μ : Measure Tape) (A : Set Tape) (j : ℕ) :=
  μ.real (A ∆ (exchange j ⁻¹' A))

theorem before (h : Tape) {j i : ℕ} (small : i < 3*j) : exchange j h i = h i := by
  have e : move j i = i := Equiv.swap_apply_of_ne_of_ne (by omega) (by omega)
  have eq : exchange j h (move j i) = h i :=
    MeasurableEquiv.piCongrLeft_apply_apply (move j) (β := fun _ => Bool) h i
  rwa [e] at eq

theorem same (B : Set Tape) (hB : B ∈ measurableCylinders (fun _ : ℕ => Bool)) :
    ∀ᶠ j in atTop, exchange j ⁻¹' B = B := by
  obtain ⟨I,T,_,rfl⟩ := (mem_measurableCylinders _).mp hB
  filter_upwards [eventually_gt_atTop (I.sup id)] with j hj
  ext h
  have eq : I.restrict (exchange j h) = I.restrict h := by
    funext i
    have lo : i.val ≤ I.sup id := Finset.le_sup (f := id) i.property
    exact before h (by omega)
  simp only [Set.mem_preimage,mem_cylinder,eq]

variable (ν : Measure Bool) [IsProbabilityMeasure ν]

def law (ν : Measure Bool) [IsProbabilityMeasure ν] : Measure Tape :=
  Measure.infinitePi (fun _ : ℕ => ν)

instance : IsProbabilityMeasure (law ν) := by unfold law; infer_instance

theorem preserves (j : ℕ) : MeasurePreserving (exchange j) (law ν) (law ν) :=
  ⟨(exchange j).measurable,Measure.infinitePi_map_piCongrLeft (fun _ : ℕ => ν) (move j)⟩

theorem approx {μ : Measure Tape} [IsFiniteMeasure μ] {A : Set Tape} (h : MeasurableSet A)
    {ε : ℝ} (pos : 0 < ε) :
    ∃ B ∈ measurableCylinders (fun _ : ℕ => Bool), μ.real (B ∆ A) < ε := by
  have cover : ∃ D : Set (Set Tape), D.Countable ∧ D ⊆ measurableCylinders
      (fun _ : ℕ => Bool) ∧ μ (⋃₀ D)ᶜ = 0 := by
    exact ⟨{univ},countable_singleton _,
      singleton_subset_iff.mpr (univ_mem_measurableCylinders _),by simp⟩
  obtain ⟨B,m,l⟩ := exists_measure_symmDiff_lt_of_generateFrom_isSetRing
    isSetRing_measurableCylinders cover generateFrom_measurableCylinders.symm h
      (ENNReal.ofReal_pos.mpr pos)
  exact ⟨B,m,by simpa [measureReal_def,ENNReal.toReal_ofReal pos.le] using
    (ENNReal.toReal_lt_toReal (measure_ne_top μ _) ENNReal.ofReal_ne_top).mpr l⟩

theorem late {μ : Measure Tape} [IsFiniteMeasure μ]
    (invariant : ∀ j, MeasurePreserving (exchange j) μ μ)
    {A : Set Tape} (h : MeasurableSet A) :
    Tendsto (change μ A) atTop (𝓝 0) := by
  refine Metric.tendsto_nhds.mpr fun ε pos => ?_
  obtain ⟨B,m,l⟩ := approx (μ := μ) h (half_pos pos)
  have b : MeasurableSet B := MeasurableSet.of_mem_measurableCylinders m
  filter_upwards [same _ m] with j eq
  have right := (invariant j).measureReal_preimage ((b.symmDiff h).nullMeasurableSet)
  rw [preimage_symmDiff,eq] at right
  rw [change,Real.dist_eq,sub_zero,abs_of_nonneg measureReal_nonneg]
  apply lt_of_le_of_lt (measureReal_symmDiff_le (t := B) _)
  rw [right,symmDiff_comm A B]
  linarith

theorem product {A : Set Tape} (h : MeasurableSet A) :
    Tendsto (change (law ν) A) atTop (𝓝 0) := late (preserves ν) h

end
end D0.Independent.Tail
