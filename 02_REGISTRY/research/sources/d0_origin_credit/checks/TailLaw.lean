import TailNormalize

/-!
A law on the actual continuation, including the price of each
subinterval. The proportion of exceptions tends to zero, while an
individual nonrepeating exception is not ruled out.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open D0.Meter D0.Shared Filter Serial
open scoped Classical Topology

variable {p r k : ℝ} {i j n l d t M N c : ℕ} {s u : Zone}
  {y : ℕ → Vertex} {f : ℕ → ℕ} {F : ∀ d, D0.Bias.Stream d ℕ}
  {P : VerificationProtocol} {R : Type} {emit : R → List Bool} {work : Expenses ℕ}

structure PaidWindow (p r k : ℝ) (fund : Funded y f) (i d : ℕ) : Prop where
  fits : ∀ᶠ n in atTop, closesTogether fund i d n
  actual : servesRights fund i d
  one : ∀ j l, i ≤ j → j+l ≤ i+d → 0 < l →
    askPrice fund j l ≤ endPaid f j l ∧ endPaid f j l ≤ askPrice fund j l+1 ∧
    endOptimal fund j l (terminalOffers fund j l) ∧
    (∃ᶠ n in atTop, joint (y (j+l)).1 n < askPrice fund (j+l) n ∧
      askPrice fund j (l+n) = endPaid f j l + askPrice fund (j+l) n ∧
      endOptimal fund j l (oneAt fund j l n))
  cost : ∀ j, i ≤ j → j < i+d →
    ((account fund).spent j ():ℝ) + carryDue p r k y f (j+1) - carryDue p r k y f j =
      2*localInfo p r k y j ∧
    ∀ T, Tendsto (quotedStep fund j T) atTop (𝓝 (2*localInfo p r k y j))

theorem paid_criterion (h : Scale p r k) (fund : Funded y f) (i d : ℕ) :
    PaidWindow p r k fund i d ↔ stableSpan p r k y f i d := by
  refine ⟨fun w => (together_iff fund h i d).mp w.fits,fun ok => ?_⟩
  refine ⟨(together_iff fund h i d).mpr ok,keeps_interior h fund ok,?_,?_⟩
  · intro j l lo hi pos
    have stay := inside_span ok lo hi
    have gap := gap_on_span h fund pos stay
    exact ⟨gap.1,gap.2,late_minimum fund j pos (same_late h fund j l stay),
      legal_tail h fund pos stay⟩
  intro j lo hi
  have zero : rise p r k y f j = 0 :=
    sub_eq_zero.mpr (inside_span ok lo (show j+1 ≤ i+d by omega))
  constructor
  · rw [step_balance,zero,add_zero]
    rfl
  intro T
  have t := quoted_step_limit fund h j T
  rwa [zero,add_zero] at t

theorem actual_law (h : Scale p r k) (fund : Funded y f)
    (V : VerificationContract P) (ready : supplies emit)
    (live : tests (account fund) () P emit work F c) (d : ℕ) :
    Tendsto (fun n : ℕ => tallyIf (fun i => ¬ PaidWindow p r k fund i d) n / n)
      atTop (𝓝 0) :=
  nearly_every h fund V ready live d (fun i => (paid_criterion h fund i d).mpr)

#print axioms D0.Origin.Path.paid_criterion
#print axioms D0.Origin.Path.actual_law
end D0.Origin.Path
