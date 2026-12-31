import Continuation

/-!
The old signal already preserves the observation measure. A missed
gain guaranteed every time a public test fires is impossible. Neither
the cheapest offers nor the rejected opportunities must be measurable.
-/
noncomputable section
namespace D0.Origin.Work
open D0.Stationary D0.ScenePrice D0.Far D0.Bias
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter

variable {D E : ProspectiveDynamics} {Ω : Type} [MeasurableSpace Ω]
  {s : Run D Ω} {t : Run E Ω} {μ : Measure Ω} [IsProbabilityMeasure μ]
  {p r k : ℝ} {Y Z : Ω → Ω} {P : VerificationProtocol} {z : Zone}
  {H : HistoryBook μ z}

/-- Proved using only finite mass and preservation of the old signal. -/
theorem again (m : MeasurePreserving Y μ μ) {B : Set Ω} (read : MeasurableSet B) :
    ∀ᵐ x ∂μ, ∀ i N : ℕ, Y^[i] x ∈ B → ∃ j ≥ N, Y^[j] x ∈ B := by
  let S := ⋃ n : ℕ, Y^[n] ⁻¹' B
  have ms : MeasurableSet S := MeasurableSet.iUnion
    fun n => (m.iterate n).measurable read
  have shift (N : ℕ) : Y^[N] ⁻¹' S =ᵐ[μ] S := by
    have sub : Y^[N] ⁻¹' S ⊆ S := by
      intro x hx
      obtain ⟨n,hn⟩ := Set.mem_iUnion.mp (show Y^[N] x ∈ S from hx)
      exact Set.mem_iUnion.mpr ⟨n+N,by
        simpa only [Set.mem_preimage,Function.iterate_add_apply] using hn⟩
    exact ae_eq_of_subset_of_measure_ge sub
      ((m.iterate N).measure_preimage ms.nullMeasurableSet).ge
      ((m.iterate N).measurable ms).nullMeasurableSet (measure_ne_top _ _)
  filter_upwards [ae_all_iff.mpr shift] with x all
  intro i N first
  have once : x ∈ S := Set.mem_iUnion.mpr ⟨i,first⟩
  have back : Y^[N] x ∈ S := Eq.mpr (all N) once
  obtain ⟨n,hn⟩ := Set.mem_iUnion.mp back
  exact ⟨n+N,by omega,by simpa only [Set.mem_preimage,Function.iterate_add_apply] using hn⟩

/-- A counterexample to actual minimum at *some* request which preserves
the remaining service. No constraint on what data the alternative uses. -/
def Loss (s : Run D Ω) (x : Ω) (i : ℕ) :=
  ∃ d w, D.executable (s.here i x) w ∧ s.goal (s.here i x) d (D.run (s.here i x) w) ∧
    Preserves s x i d (D.run (s.here i x) w) ∧
    D.totalPrice (s.here i x) w < s.priceAt x i d

omit [IsProbabilityMeasure μ] in
theorem no_loss (h : Scale p r k) (v : Signal s Y μ) {x : Ω} (clock : Clock s k Y x)
    {i : ℕ} (clean : left s x i = 0) : ¬ Loss s x i := by
  rintro ⟨d,w,go,_,preserve,less⟩
  have le := saving h v clock go preserve
  simp only [gap,clean,Nat.zero_sub,Nat.cast_zero,add_zero] at le
  exact less.not_ge le

theorem repeatable (h : Scale p r k) (V : VerificationContract P)
    (v : Signal s Y μ) (test : Probes s μ P r k Y)
    {A : Type} [Countable A] (B : A → Set Ω) (read : ∀ a, MeasurableSet (B a)) :
    ∀ᵐ x ∂μ, ∀ i : ℕ, ∀ a, Y^[i] x ∈ B a →
      ∀ N : ℕ, ∃ j ≥ N, Y^[j] x ∈ B a ∧ ¬ Loss s x j := by
  filter_upwards [v.all h V test,
    ae_all_iff.mpr (fun a => again v.stable (read a))] with x clock back
  obtain ⟨m,done⟩ := clears h v clock
  intro i a first N
  obtain ⟨j,late,hit⟩ := back a i (m+N) first
  exact ⟨j,by omega,hit,no_loss h v clock (done j (by omega))⟩

/-- Same word and same two finite strings of actual clock readings.
A shift of the source does not reset the paid state of either device. -/
def cell (s : Run D Ω) (t : Run E Ω) (H : HistoryBook μ z) (Y : Ω → Ω)
    (d : ℕ) (u : Orders d z) (a b : Fin d → ℕ) : Set Ω :=
  (H.frame d).named z u ∩
    ⋂ l : Fin d, {y | starting s (Y^[l.val] y) = (a l:ℝ)} ∩
      {y | starting t (Y^[l.val] y) = (b l:ℝ)}

omit [IsProbabilityMeasure μ] in
theorem shared (one : Instrument s H Y) (two : Instrument t H Z) : Y = Z := by
  simpa using (one.time 1).symm.trans (two.time 1)

omit [IsProbabilityMeasure μ] in
theorem visible (one : Instrument s H Y) (two : Instrument t H Z)
    (d : ℕ) (u : Orders d z) (a b : Fin d → ℕ) : MeasurableSet (cell s t H Y d u a b) := by
  have named : MeasurableSet ((H.frame d).named z u) :=
    (H.visible d).localSet 1 (fun q w => (⟨q,w.1⟩ : Item d) = ⟨z,u⟩)
  refine named.inter (MeasurableSet.iInter fun l => ?_)
  exact (measurableSet_eq_fun (one.signal.obs.comp (one.signal.stable.iterate l.val).measurable)
    measurable_const).inter (measurableSet_eq_fun
      (two.signal.obs.comp (one.signal.stable.iterate l.val).measurable) measurable_const)

theorem both_again (h : Scale p r k) (V : VerificationContract P)
    (one : Instrument s H Y) (test : LocalMoves.Sparse s H P)
    (two : Instrument t H Z) (other : Probes t μ P r k Z) :
    ∀ᵐ x ∂μ, ∀ d : ℕ, ∀ u : Orders d z, ∀ a b : Fin d → ℕ, ∀ i N : ℕ,
      Y^[i] x ∈ cell s t H Y d u a b →
      ∃ j ≥ N, Y^[j] x ∈ cell s t H Y d u a b ∧ ¬ Loss s x j ∧ ¬ Loss t x j := by
  have recurrent (d : ℕ) (u : Orders d z) (a b : Fin d → ℕ) :=
    again one.signal.stable (visible one two d u a b)
  have all : ∀ᵐ x ∂μ, ∀ d : ℕ, ∀ u : Orders d z, ∀ a b : Fin d → ℕ, ∀ i N : ℕ,
      Y^[i] x ∈ cell s t H Y d u a b → ∃ j ≥ N, Y^[j] x ∈ cell s t H Y d u a b :=
    ae_all_iff.mpr fun d => ae_all_iff.mpr fun u => ae_all_iff.mpr fun a =>
      ae_all_iff.mpr fun b => recurrent d u a b
  filter_upwards [one.signal.all h V (LocalMoves.probes h one test),
    two.signal.all h V other,all] with x f g back
  obtain ⟨m,done⟩ := clears h one.signal f
  obtain ⟨n,done'⟩ := clears h two.signal g
  intro d u a b i N hit
  obtain ⟨j,late,same⟩ := back d u a b i (m+n+N) hit
  exact ⟨j,by omega,same,no_loss h one.signal f (done j (by omega)),
    no_loss h two.signal g (done' j (by omega))⟩

#print axioms D0.Origin.Work.again
#print axioms D0.Origin.Work.no_loss
#print axioms D0.Origin.Work.repeatable
#print axioms D0.Origin.Work.shared
#print axioms D0.Origin.Work.visible
#print axioms D0.Origin.Work.both_again
end D0.Origin.Work
