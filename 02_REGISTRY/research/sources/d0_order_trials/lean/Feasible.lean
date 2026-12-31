import Terminal
import LocalMoves

/-!
Non-circular reverse check for the operational packet trial. This file
is downstream of the necessity proof. Its hypothesis on the masses of
orders is used ONLY to construct examples and is absent from TwoCounters.
-/
noncomputable section
namespace D0.Bias
open D0.Stationary D0.ScenePrice D0.Far D0.Foundation.EndogenousActionQuantum
open D0.Foundation.VerifiabilityNecessity MeasureTheory Filter
variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {D : ProspectiveDynamics} {x : Run D Ω} {P : VerificationProtocol}
  {s : Zone} {H : HistoryBook μ s} {p r k : ℝ} {d L : ℕ}

omit [MeasurableSpace Ω] in
theorem route (b : Stream d Ω) (L : ℕ) : (b.send L).Linked :=
  fun y => (Stream.terminal b y (steps L)).symm

def Supports (H : HistoryBook μ s) (r : ℝ) :=
  ∀ d L, 0 < d → 0 < L →
    ((H.frame d).send L).Thin (route _ L) μ r 2

/-- A one-tick parser. The opening is part of the clock, not an
additional supply. A new test can have its own fixed finite dictionary. -/
def service (x : Run D Ω) (d L : ℕ) (y : Ω) (i : ℕ) :=
  x.priceAt y 0 (d*steps L*(i+2))-1

theorem feasible (h : Scale p r k) (V : VerificationContract P)
    (upper : ∀ y n, x.priceAt y 0 n ≤ k*n+2)
    (q : Supports H r) {u v : Orders d s} (eq : arriving d s u = arriving d s v)
    (hd : 0 < d) (hi : 0 < L) : Exercise x H P u v L := by
  obtain ⟨t,full⟩ := dictionary eq hd hi
  have all (z) : Knows (t z) := fun a => ⟨_,(full z).2.1 a⟩
  let a := (H.frame d).send L
  have enough : ∀ y n, service x d L y n ≤
      k*(d*steps L:ℕ)*(n+1:ℕ) + (k*(d*steps L:ℕ)+1) := by
    intro y n
    unfold service
    have c := upper y (d*steps L*(n+2))
    push_cast at c ⊢
    linarith
  have ends := a.ends (route _ L) t all _ h (by norm_num : (0:ℝ) ≤ 2)
    (q d L hd hi) enough
  obtain ⟨z,cost⟩ := a.makes t all _ V ends
  refine ⟨t,full,z,?_⟩
  rw [cost]
  have long : (5:ℝ) ≤ price Zone.a (d*steps L) := by
    exact_mod_cast five Zone.a (hi.trans_le (blocks hd hi))
  exact ae_of_all _ fun y i => by unfold service; linarith

theorem protocol (h : Scale p r k) (V : VerificationContract P)
    (upper : ∀ y n, x.priceAt y 0 n ≤ k*n+2)
    (q : Supports H r) : Program x H P := by
  intro n t
  obtain ⟨v,ev⟩ := D0.Bias.available n s t
  refine ⟨v,ev,?_⟩
  intro u _ e
  exact ((eventually_gt_atTop 0).mono fun _ hi =>
    feasible h V upper q (e.trans ev.symm) (by omega) hi).frequently

/-- In the reverse test all local moves at a chosen depth can
use the very same size. No unions over unknown empirical laws. -/
theorem local_program (h : Scale p r k) (V : VerificationContract P)
    (upper : ∀ y n, x.priceAt y 0 n ≤ k*n+2)
    (q : Supports H r) : LocalMoves.Sparse x H P := by
  apply Frequently.of_forall
  intro n u v _ e
  refine ⟨(n+2)*72^(n+2), le_rfl, ?_⟩
  exact feasible h V upper q (LocalMoves.endpoint e) (by omega) (by positivity)

#print axioms local_program
#print axioms route
#print axioms feasible
#print axioms protocol
end D0.Bias
