import ObservedLaw
import Sustained

/-!
The same ordinary prices in the panel, its limit, and the strictly
minimizing triple. Both work rates may be chosen separately for every
name. No minimization principle is added to the hypotheses.
-/
noncomputable section
namespace D0.Origin.Competition
open D0.ScenePrice D0.Bias D0.Bias.EdgeBill D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open D0.Origin.Forecast MeasureTheory Filter
open scoped Topology

variable {p r k : ℝ} {z : Zone}

def score (p r k : ℝ) (z : Zone) (l g : Orders 1 z → ℝ) (e : Orders 1 z) :=
  l e + g e + (potential p r z (arriving 1 z e) - k)

def flat (k : ℝ) (z : Zone) : Orders 1 z → ℝ := fun _ => k

theorem settled (h : Scale p r k) (z : Zone) (m : ℕ) (e : Orders 1 z)
    {a b : ℕ → ℝ} {l g : Orders 1 z → ℝ}
    (x : Tendsto (fun N => a N / (N:ℝ)) atTop (𝓝 (l e)))
    (y : Tendsto (fun N => b N / (N:ℝ)) atTop (𝓝 (g e))) :
    Tendsto (fun N => bill z (arriving 1 z e) m N (a N) (b N)) atTop
      (𝓝 (score p r k z l g e)) := by
  simpa only [score,bill,add_div] using (x.add y).add (offset_limit h z (arriving 1 z e) m)

theorem at_minimum (p r k : ℝ) (z : Zone) :
    score p r k z (flat k z) (flat k z) = stepPrice p r k z := by
  funext e
  unfold score flat stepPrice
  ring

/-- Entropy concerns the distribution over names. It is not a second
deduction from an individual physical work receipt. -/
theorem separate (p r k : ℝ) (z : Zone) (w l g : Orders 1 z → ℝ) :
    excess p w (score p r k z l g) =
      excess p w (stepPrice p r k z) + ∑ e, w e * ((l e - k) + (g e - k)) := by
  unfold excess expected
  rw [sub_add_eq_add_sub,← Finset.sum_add_distrib]
  congr 1
  refine Finset.sum_congr rfl fun e _ => ?_
  unfold score stepPrice
  ring

theorem joint (h : Scale p r k) {w l g : Orders 1 z → ℝ}
    (law : probability w) (x : ∀ e, k ≤ l e) (y : ∀ e, k ≤ g e) :
    0 ≤ excess p w (score p r k z l g) ∧
      (excess p w (score p r k z l g) = 0 ↔
        w = weight r 1 z ∧ l = flat k z ∧ g = flat k z) := by
  rw [separate]
  have prob := (predicted_law h z).2.2 _ law
  have lo : 0 ≤ excess p w (stepPrice p r k z) := sub_nonneg.mpr prob.1
  have item (e) : 0 ≤ w e * ((l e - k) + (g e - k)) :=
    mul_nonneg (law.1 _) (add_nonneg (sub_nonneg.mpr (x e)) (sub_nonneg.mpr (y e)))
  have total := Finset.sum_nonneg (s:=Finset.univ) (fun i _ => item i)
  refine ⟨add_nonneg lo total,?_⟩
  constructor
  · intro eq
    have first : excess p w (stepPrice p r k z) = 0 := by linarith
    have names := prob.2.mp (sub_eq_zero.mp first).symm
    have both (e) : l e = k ∧ g e = k := by
      have sum := (Finset.sum_eq_zero_iff_of_nonneg (s:=Finset.univ) (fun i _ => item i)).mp
        (show ∑ i, w i * ((l i - k) + (g i - k)) = 0 by linarith) e (Finset.mem_univ _)
      have nz : 0 < w e := by rw [names]; exact weight_pos h _ _ _
      have zero := (mul_eq_zero.mp sum).resolve_left nz.ne'
      constructor <;> linarith [x e,y e]
    exact ⟨names,funext fun e => (both e).1,funext fun e => (both e).2⟩
  · rintro ⟨eq,rfl,rfl⟩
    have first : excess p w (stepPrice p r k z) = 0 := sub_eq_zero.mpr (prob.2.mpr eq).symm
    simp [first,flat]

variable {Ω : Type} {D E : ProspectiveDynamics} {Y Z : Ω → Ω}
  {s : Run D Ω} {t : Run E Ω} {o : Zone} {d : ℕ}
  [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] {P : VerificationProtocol}
  {H : HistoryBook μ o}

theorem continuation (h : Scale p r k) (V : VerificationContract P)
    (one : Instrument s H Y) (test : Trials s H P)
    (active : 0 < μ.real ((H.frame d).atZone o))
    (two : Instrument t H Z) (other : Probes t μ P r k Z) (u : Orders d o) :
    let z := arriving d o u
    let q := nextMass H u
    let a := flat k z
    probability q ∧ (∃ f, witnessed s t k Y Z H u f) ∧
    ∀ f, witnessed s t k Y Z H u f →
      (∀ e, sustained s (f e) (d+1) (a e) ∧ sustained t (f e) (d+1) (a e) ∧
        (∀ m, Tendsto (fun N => showBill s t o d m N f e) atTop (𝓝 (score p r k z a a e))) ∧
        q e = p ^ (-score p r k z a a e)) ∧
      excess p q (score p r k z a a) = 0 ∧
      ∀ w l g, probability w →
        (∀ e, sustained s (f e) (d+1) (l e)) → (∀ e, sustained t (f e) (d+1) (g e)) →
        0 ≤ excess p w (score p r k z l g) ∧
        (excess p w (score p r k z l g) = 0 ↔ w = q ∧ l = a ∧ g = a) := by
  obtain ⟨prob,link,example',_⟩ := physical h V one test active two other u
  have names : nextMass H u = weight r 1 (arriving d o u) :=
    funext fun e => (Trials.conditional h V one test u e active).2
  dsimp only
  refine ⟨prob,example',fun f valid => ⟨fun e => ?_,?_,?_⟩⟩
  · obtain ⟨⟨left,right⟩,_⟩ := valid e
    refine ⟨(iff_rate h one.signal left _ _).mpr le_rfl,
      (iff_rate h two.signal right _ _).mpr le_rfl,fun m => ?_,by rw [at_minimum]; exact link e⟩
    simp only [showBill,account]
    exact settled h _ m e (actually_paid h one.signal left (d+1))
      (actually_paid h two.signal right (d+1))
  · exact (joint h prob (l:=flat k _) (g:=flat k _) (fun _ => le_rfl)
      (fun _ => le_rfl)).2.mpr ⟨names,rfl,rfl⟩
  · intro w l g trial x y
    rw [names]
    exact joint h trial (fun e => necessary h one.signal.tests (x e))
      (fun e => necessary h two.signal.tests (y e))

#print axioms D0.Origin.Competition.settled
#print axioms D0.Origin.Competition.at_minimum
#print axioms D0.Origin.Competition.separate
#print axioms D0.Origin.Competition.joint
#print axioms D0.Origin.Competition.continuation
end D0.Origin.Competition
