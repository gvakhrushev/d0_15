import Sparse
import Mathlib.Probability.Martingale.BorelCantelli

/-!
The actual stamp may be chosen adaptively, with losses. Apply Lévy's
conditional Borel–Cantelli theorem to *successful* checks, or separately
to opportunities when old responses are compulsory. No assertion that
independence of two verification lines implies a probability law.
-/
namespace D0.Independent
open Filter Topology MeasureTheory D0.GRFinish
noncomputable section

variable {F : Family} {d : Record F} {t : F.Tape}

namespace Track
variable {c : Track d t}

theorem arbitrary (pick : Choice d t) (a : ∀ n, Probe ((d.stage t n).x (pick n)))
    (order : ∀ n, Order (a n).q) (m : ℕ → Bool)
    (cover : c.covers pick (fun _ => True))
    (resolution : Tendsto (fun n => c.unit n (pick n)*(a n).τ) atTop (𝓝 0))
    (rate : Tendsto (fun n => c.unit n (pick n) *
      (2*(a n).L*(a n).τ*(a n).rate (order n) (m n))) atTop (𝓝 0)) :
    F.stationary t := by
  apply c.paid
  apply c.zero pick _ cover _
    (show Tendsto (fun n => c.unit n (pick n)*(a n).τ + c.unit n (pick n) *
      (2*(a n).L*(a n).τ*(a n).rate (order n) (m n))) atTop (𝓝 0) from by
      simpa using resolution.add rate)
  intro n _
  rw [← mul_add]
  exact mul_le_mul_of_nonneg_left ((a n).control (order n) (m n)) (c.positive _ _).le

namespace Run

variable {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsFiniteMeasure μ]
  (ℱ : Filtration ℕ ‹MeasurableSpace Ω›) (draw : Ω → Run c)

def hit (k n : ℕ) :=
  {ω | c.place n ((draw ω).pick n) ∈ c.box k ∧ (draw ω).pass n}

/-- Past information may include everything disclosed so far. A divergent
sum is required only on executions whose continuation is counted. -/
def opportunities (ω : Ω) : Prop :=
  ∀ k, Tendsto (fun n => ∑ j ∈ Finset.range n,
    (μ[(hit draw k (j + 1)).indicator (1 : Ω → ℝ) | ℱ j]) ω) atTop atTop

theorem almost (adapted : ∀ k n, MeasurableSet[ℱ n] (hit draw k n)) :
    ∀ᵐ ω ∂μ, opportunities μ ℱ draw ω ↔ c.covers (draw ω).pick (draw ω).pass := by
  have all := ae_all_iff.mpr
    (fun k => MeasureTheory.ae_mem_limsup_atTop_iff μ (adapted k))
  filter_upwards [all] with ω h
  apply forall_congr'
  intro k
  rw [← h k, mem_limsup_iff_frequently_mem]
  rfl

/-- A deterministic statement about this fixed tape. Positive measure,
rather than a selected sample in a set of measure zero, matters. -/
theorem stationary_of_chance
    (adapted : ∀ k n, MeasurableSet[ℱ n] (hit draw k n))
    (chance : 0 < μ {ω | opportunities μ ℱ draw ω}) : F.stationary t := by
  by_contra bad
  have never : ∀ᵐ ω ∂μ, ¬ opportunities μ ℱ draw ω := by
    filter_upwards [almost μ ℱ draw adapted] with ω h
    exact fun good => bad ((draw ω).stationary (h.mp good))
  have z : μ {ω | opportunities μ ℱ draw ω} = 0 := by
    simpa only [ae_iff, not_not] using never
  exact chance.ne' z

end Run
end Track

/-- Same endpoint as GRFinish. No use of Admission.required or Limits.count
for a sparse run. The physical reverse arrow remains explicit. -/
theorem assemble (d : Record F) (stat : ∀ t, F.issued t → F.stationary t)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x)
    (reduce : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (recover : ∀ x, F.solves x →
      ∃ t, F.liftCandidate t ∧ F.tends t x ∧ F.tests t Reading.bound)
    (allow : ∀ t, F.liftCandidate t → F.tests t Reading.possible → F.issued t) :
    F.Conclusion := by
  have lift (x : F.Field) (h : F.solves x) : ∃ t, F.issued t ∧ F.tends t x := by
    obtain ⟨t,l,v,b⟩ := recover x h
    exact ⟨t,allow t l ((F.capacity t).mpr b),v⟩
  refine ⟨d.work.positive,stat,?_,?_,fun x => ⟨?_,?_⟩⟩
  · obtain ⟨t,x,v,k⟩ := wrong
    exact ⟨t,x,v,k,fun h => k (reduce t x v (F.recoverSource d.work t h))⟩
  · obtain ⟨x,b,h⟩ := curved
    obtain ⟨t,i,v⟩ := lift x h
    exact ⟨t,x,i,v,b,h⟩
  · intro h
    obtain ⟨t,i,v⟩ := lift x h
    exact ⟨t,i,v,stat t i⟩
  · rintro ⟨t,_,v,h⟩
    exact reduce t x v (F.recoverSource d.work t h)


theorem sparse_conclusion (d : Record F)
    (used : ∀ t, F.issued t → ∃ c : Track d t, ∃ s : Track.Run c, c.covers s.pick s.pass)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x)
    (reduce : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (recover : ∀ x, F.solves x →
      ∃ t, F.liftCandidate t ∧ F.tends t x ∧ F.tests t Reading.bound)
    (allow : ∀ t, F.liftCandidate t → F.tests t Reading.possible → F.issued t) :
    F.Conclusion := by
  refine assemble d ?_ curved wrong reduce recover allow
  intro t h
  obtain ⟨_,run,cover⟩ := used t h
  exact run.stationary cover

end
end D0.Independent
