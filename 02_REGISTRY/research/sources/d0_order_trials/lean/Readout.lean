import IntegralCode
import SamePrice

/-!
Actual integer bills for one confirmed address. The two measured limits
in the service theorem are derived from the path counts. This is not a
derivation of the physical ability to perform all indicated substitutions.
-/
noncomputable section
namespace D0.Far
open D0.ScenePrice D0.Stationary Filter Real
open scoped Topology

def old (s x : Zone) (T n : ℕ) := fee (address s x T n)
def moved (s x : Zone) (T : ℕ) := diff (old s x T) (old s s T)
def saved (s x : Zone) (T d : ℕ) := diff (old s x T) (old x x (T-d))
def potential (p r : ℝ) (s x : Zone) :=
  logb p (1/(r+size s)) - logb p (1/(r+size x))

variable {p r k : ℝ} (h : Scale p r k)
include h

theorem normalized (s x : Zone) :
    logb p (amp r s) - logb p (amp r x) = potential p r s x := by
  have head (z : Zone) : 0 < r+size z := by cases z <;> unfold size <;> linarith [h.left]
  have equality := congrArg (logb p) (common_constant h s x)
  rw [logb_mul (amp_pos h s).ne' (head s).ne', logb_mul (amp_pos h x).ne' (head x).ne']
    at equality
  unfold potential
  rw [logb_div one_ne_zero (head s).ne',logb_div one_ne_zero (head x).ne']
  linarith

theorem cents (s x : Zone) (T : ℕ) :
    Rounded k (logb p (amp r s) + k*T - 2*logb p (amp r x) -
      logb p (1/(2*p-1)) - 1) (old s x T) := by
  have pr : 0 < r := by linarith [h.left]
  have top : 0 < p := by linarith [h.lo]
  have e : logb p r = k := by rw [← h.rate,logb_rpow top (by linarith [h.lo])]
  have bound := discrete h (weight h s x T) (order_count h s x T)
  unfold contribution at bound
  rw [logb_div (mul_ne_zero (amp_pos h s).ne' (pow_ne_zero _ pr.ne'))
      (pow_ne_zero _ (amp_pos h x).ne'),
      logb_mul (amp_pos h s).ne' (pow_ne_zero _ pr.ne'),
      logb_pow,logb_pow,e,mul_comm (T:ℝ)] at bound
  push_cast at bound
  exact bound

theorem full_move (s x : Zone) (T : ℕ) :
    Tendsto (mean (moved s x T)) atTop (𝓝 (2*potential p r s x)) := by
  have c := difference (irrational h) (cents h s x T) (cents h s s T)
  unfold moved
  rw [← normalized h s x]
  convert c using 2
  ring

theorem one_answer (s x : Zone) {T d : ℕ} (stop : d ≤ T) :
    Tendsto (mean (saved s x T d)) atTop (𝓝 (k*d + potential p r s x)) := by
  have c := difference (irrational h) (cents h s x T) (cents h x x (T-d))
  rw [Nat.cast_sub stop] at c
  unfold saved
  rw [← normalized h s x]
  convert c using 2
  ring

#print axioms normalized
#print axioms cents
#print axioms full_move
#print axioms one_answer

namespace Run
open D0.Foundation.EndogenousActionQuantum MeasureTheory
variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {D D' : ProspectiveDynamics} {C G : ℝ}

/-- Pinned starting state, actually paid actions, independently quoted
continuations and the old numerator. The same address is charged once.
The fixed spelling of the fee imports neither of the two desired limits. -/
theorem book03 (u : Run D Ω) (v : Run D' Ω)
    (left : Evidence u μ k C) (right : Evidence v μ k G) :
    ∀ᵐ y ∂μ, ∀ i d T : ℕ, d ≤ T → ∀ s x : Zone,
      let J := k*d+potential p r s x
      let cost := fun N => mean (u.charge y i d) N + mean (v.charge y i d) N + mean (moved s x T) N
      Tendsto cost atTop (𝓝 (2*J)) ∧
      Tendsto (mean (saved s x T d)) atTop (𝓝 J) ∧
      Tendsto (fun N => cost N - mean (saved s x T d) N) atTop (𝓝 J) := by
  filter_upwards [u.net v left right] with y full
  intro i d T stop s x
  have b := one_answer h s x stop
  have t := full i d _ _ _ (full_move h s x T) b
  exact ⟨t.1,b,t.2⟩

#print axioms book03
end Run
end D0.Far
