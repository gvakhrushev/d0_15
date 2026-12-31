import TailLaw
import WasteMenu

/-!
In the same operational menu a change of the measured correction is
exactly the integer work returned. This takes place before averaging.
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

variable {g : ℕ → ℕ}

theorem menu_correction (h : Scale p r k) (fund : Funded y f) (other : Funded y g)
    (keep : menu (account fund) (account other)) (i : ℕ) :
    rise p r k y f i - rise p r k y g i =
      ((account fund).spent i ():ℝ) - ((account other).spent i ():ℝ) := by
  have eq (j : ℕ) := observer_unique h fund other j
    (Eventually.of_forall ((menu_readings fund other).mp keep j))
  have one := step_balance (p:=p) (r:=r) (k:=k) fund i
  have two := step_balance (p:=p) (r:=r) (k:=k) other i
  linarith [eq i,eq (i+1)]

theorem refund_in_correction (h : Scale p r k) (fund : Funded y f) (d i : ℕ) :
    rise p r k y f i = rise p r k y (cumulative (trim fund d)) i +
      (((account fund).spent i () - trim fund d i : ℕ) : ℝ) := by
  have eq := menu_correction h fund _ (cut_menu fund d) i
  rw [cut_paid] at eq
  rw [Nat.cast_sub (never_higher fund d i)]
  linarith

theorem detectable_loss (h : Scale p r k) (fund : Funded y f)
    (lost : ¬ servesRights fund i 1) : 1 ≤ rise p r k y f i := by
  have lt : saturation fund i < (account fund).spent i () := by
    by_contra! hi
    apply lost
    apply (retained_iff fund i 1).mpr
    intro j lo bound
    rwa [show j = i by omega]
  have pos : (1:ℝ) ≤ (((account fund).spent i () - trim fund i i : ℕ) : ℝ) := by
    norm_cast
    unfold trim reduced
    rw [if_neg (by omega)]
    omega
  rw [refund_in_correction h fund i i]
  exact le_add_of_nonneg_of_le (rise_nonneg i) pos

#print axioms D0.Origin.Path.menu_correction
#print axioms D0.Origin.Path.refund_in_correction
#print axioms D0.Origin.Path.detectable_loss
end D0.Origin.Path
