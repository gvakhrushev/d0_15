import PriceForcesLaw
import Feasible

/-!
Reverse check only. Thinness is used to construct the repeated trial
on the retained ledger. It is absent from the forward implication.
-/
noncomputable section
namespace D0.Origin.OneReader
open D0.ScenePrice D0.Bias D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Classical Topology

variable {p r k : ℝ} {d L : ℕ} {z : Zone} {Ω : Type} [MeasurableSpace Ω]
  {μ : Measure Ω} [IsProbabilityMeasure μ] {H : HistoryBook μ z}
  {D : ProspectiveDynamics} {x : Run D Ω} {P : VerificationProtocol}

theorem example_trial (h : Scale p r k) (V : VerificationContract P)
    (upper : ∀ y n, x.priceAt y 0 n ≤ k*n+2) (q : Supports H r)
    (hd : 0 < d) (hi : 0 < L) : trial x H P d L := by
  obtain ⟨t,full⟩ := table h hd hi z
  have all (s) : Knows (t s) := fun a => ⟨_,(full s).2.1 a⟩
  let a := (H.frame d).send L
  have enough : ∀ y n, service x d L y n ≤
      k*(d*steps L:ℕ)*(n+1:ℕ) + (k*(d*steps L:ℕ)+1) := by
    intro y n
    unfold service
    have c := upper y (d*steps L*(n+2))
    push_cast at c ⊢
    linarith
  have ends := a.ends (route _ L) t all _ h (by norm_num : (0:ℝ) ≤ 2) (q d L hd hi) enough
  obtain ⟨test,slots⟩ := a.makes t all _ V ends
  refine ⟨t,full,test,?_⟩
  rw [slots]
  have long : (5:ℝ) ≤ price Zone.a (d*steps L) := by
    exact_mod_cast five Zone.a (hi.trans_le (blocks hd hi))
  exact ae_of_all _ fun y i => by unfold service; linarith

omit [IsProbabilityMeasure μ] in
/-- Along this schedule the physical word count per packet is
d² L² where d=2^L. Building or storing a lookup table is separate. -/
theorem scheduled (ok : ∀ L : ℕ, 0 < L → trial x H P (2^L) L) : program x H P := by
  intro n
  exact ⟨2^(n+1),n+1,(Nat.lt_succ_self _).trans (Nat.lt_two_pow_self),
    by omega,ok _ (by omega)⟩

#print axioms D0.Origin.OneReader.example_trial
#print axioms D0.Origin.OneReader.scheduled
end D0.Origin.OneReader
