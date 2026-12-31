import CompetitionLaw

/-!
Substitute the distribution measured on each retained prefix. No law
of minimizing either a price or a functional is in the inputs.
-/
noncomputable section
namespace D0.Origin.Competition
open D0.ScenePrice D0.Bias D0.Bias.EdgeBill D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open D0.Origin.Forecast MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D E : ProspectiveDynamics} {p r k : ℝ} {Y Z : Ω → Ω}
  {s : Run D Ω} {t : Run E Ω} {o : Zone} {d : ℕ}
  [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] {P : VerificationProtocol}
  {H : HistoryBook μ o}

def witnessed (s : Run D Ω) (t : Run E Ω) (k : ℝ) (Y Z : Ω → Ω)
    (H : HistoryBook μ o) (u : Orders d o) (f : Orders 1 (arriving d o u) → Ω) :=
  ∀ e, Good s t k Y Z (f e) ∧ f e ∈ (H.frame (d+1)).named o (D0.Bias.attach d o u e)

variable (h : Scale p r k) (V : VerificationContract P)
  (one : Instrument s H Y) (test : Trials s H P)
  (active : 0 < μ.real ((H.frame d).atZone o)) (two : Instrument t H Z)
  (other : Probes t μ P r k Z) (u : Orders d o)

include h V one test active two

theorem frozen (e : Orders 1 (arriving d o u)) (m : ℕ) :
    let T := d+1+m
    ∃ i j, SameRun.Quoted one two u T i ∧
      SameRun.Quoted one two (D0.Bias.attach d o u e) T j ∧
      ∀ (x : Ω) (N : ℕ),
        panel s t x o (arriving d o u) (arriving 1 (arriving d o u) e) d m N =
          cost (raw s x 0) (raw t x 0) o (arriving 1 (arriving d o u) e) T (d+1) N -
          cost (raw s x 0) (raw t x 0) o (arriving d o u) T d N - SameRun.increment i j N := by
  have later : 0 < μ.real ((H.frame (d+1)).atZone o) := by rw [H.same]; exact active
  obtain ⟨i,b⟩ := (SameRun.unique h V one test active two u (d+1+m) (by omega)).exists
  obtain ⟨j,c⟩ := (SameRun.unique h V one test later two (D0.Bias.attach d o u e)
    (d+1+m) (by omega)).exists
  have before := SameRun.amount h V one test active two u (by omega : d ≤ d+1+m) b
  have after := SameRun.amount h V one test later two _ (by omega : d+1 ≤ d+1+m) c
  rw [D0.Bias.complete] at after
  refine ⟨i,j,b,c,fun x N => ?_⟩
  unfold panel SameRun.increment
  rw [before,after]
  ring

include other

theorem samples : ∃ f, witnessed s t k Y Z H u f := by
  have all : ∀ᵐ x ∂μ, Good s t k Y Z x :=
    (one.signal.all h V (Trials.probes h one test)).and (two.signal.all h V other)
  have later : 0 < μ.real ((H.frame (d+1)).atZone o) := by rw [H.same]; exact active
  have ok (e : Orders 1 (arriving d o u)) : ∃ x, Good s t k Y Z x ∧
      x ∈ (H.frame (d+1)).named o (D0.Bias.attach d o u e) := by
    have live := (D0.Bias.measured h later (Trials.law h V one test (d+1)
      (D0.Bias.attach d o u e))).1
    have yes : μ ((H.frame (d+1)).named o (D0.Bias.attach d o u e)) ≠ 0 := by
      intro zero
      simp [Measure.real,zero] at live
    obtain ⟨x,inEvent,good⟩ :=
      Measure.exists_mem_of_measure_ne_zero_of_ae yes (ae_restrict_of_ae all)
    exact ⟨x,good,inEvent⟩
  exact Classical.axiomOfChoice ok

theorem physical :
    let z := arriving d o u
    let q := nextMass H u
    probability q ∧ (∀ e, q e = p ^ (-stepPrice p r k z e)) ∧
    (∃ f, witnessed s t k Y Z H u f) ∧
    ∀ f, witnessed s t k Y Z H u f → ∀ m N : ℕ, 0 < N →
      let c := showBill s t o d m N f
      rivals s t d m N f c ∧
      (∀ w b, probability w → rivals s t d m N f b →
        excess p q c + distance w q / Real.log p ≤ excess p w b + 2 * radius p r k z m N) ∧
      (∀ b, rivals s t d m N f b → ∀ e, c e ≤ b e + 4/(N:ℝ)) := by
  have eq : nextMass H u = weight r 1 (arriving d o u) :=
    funext fun e => (Trials.conditional h V one test u e active).2
  dsimp only
  rw [eq]
  have law := predicted_law h (arriving d o u)
  refine ⟨law.1,law.2.1,samples h V one test active two other u,?_⟩
  intro f real m N pos
  have each (e) := (real e).1
  refine ⟨available s t o d m N f,fun _ _ legal moves => stable h one.signal two.signal pos each o legal moves,?_⟩
  intro b works e
  obtain ⟨a,c,ok,go,eq⟩ := works e
  rw [eq]
  exact (saving h one.signal (each e).1 two.signal (each e).2 o _ _ d m N).2.2 a c ok go

#print axioms D0.Origin.Competition.frozen
#print axioms D0.Origin.Competition.samples
#print axioms D0.Origin.Competition.physical
end D0.Origin.Competition
