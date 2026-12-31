import PathTariffs

/-!
For every prescribed positive date there is a choice of starting
zone for which one extra tick can be moved to that date from its
successor. Every later constraint at the chosen destination survives.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open Filter
open scoped Classical Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω} {v : Ω}
  {p r k : ℝ} {N w d i j n K L M c b : ℕ} {P : VerificationProtocol}
  {t u : Dictionary d d} {z z' : Zone}


open D0.Shared

theorem short_rates (pos : 0 < n) (small : n < 4) (z : Zone) :
    joint z n = limit (z,z) n := by
  apply Nat.le_antisymm (short pos small _)
  apply from_shortage
  have cases : n=1 ∨ n=2 ∨ n=3 := by omega
  rcases cases with rfl|rfl|rfl <;> cases z <;>
    norm_num [limit,D0.Shared.mass,entries,D0.Fourteen.counts]

variable (h : Scale p r k)
include h

theorem bands (pos : 0 < n) :
    (2*k*n-1.08 < (joint .a n:ℝ) ∧ (joint .a n:ℝ)+0.04 < 2*k*n) ∧
    (2*k*n-1.58 < (joint .c n:ℝ) ∧ (joint .c n:ℝ)+0.54 < 2*k*n) := by
  by_cases big : 4 ≤ n
  · exact ⟨left_price h big,right_price h big⟩
  rw [short_rates pos (by omega),short_rates pos (by omega)]
  have cases : n=1 ∨ n=2 ∨ n=3 := by omega
  have fine := D0.Far.bounds h
  rcases cases with rfl|rfl|rfl <;> norm_num [limit] <;>
    (repeat' constructor) <;> linarith [fine.1,fine.2]

theorem transferable (t : ℕ) (pos : 0 < t) :
    ∃ z : Zone, (t=1 → z=.a) ∧
      ∀ n : ℕ, 0 < n → joint z t + 1 + joint .c n ≤ joint z (t+n) := by
  have first := bands h pos
  rcases le_or_gt ((joint .a t:ℝ)+0.54) (2*k*t) with low|high
  · refine ⟨.a,fun _ => rfl,fun n np => ?_⟩
    have after := (bands h (show 0 < t+n by omega)).1.1
    rw [Nat.cast_add] at after
    have strict : (joint .a t:ℝ)+joint .c n < joint .a (t+n) := by
      linarith only [low,after,(bands h np).2.2]
    have el : joint .a t + joint .c n < joint .a (t+n) := by exact_mod_cast strict
    omega
  have diff : (joint .c t:ℝ) < joint .a t := by linarith only [first.2.2,high]
  have step : joint .c t + 1 ≤ joint .a t := Nat.cast_lt.mp diff
  refine ⟨.c,fun ht => ?_,fun n np => ?_⟩
  · rw [ht,short_rates (by decide) (by decide),short_rates (by decide) (by decide)] at step
    norm_num [limit] at step
  have after := (bands h (show 0 < t+n by omega)).2.1
  rw [Nat.cast_add] at after
  have cost : (joint .c t:ℝ)+1 ≤ joint .a t := by exact_mod_cast step
  have strict : (joint .c t:ℝ)+joint .c n < joint .c (t+n) := by
    linarith only [cost,first.1.2,after,(bands h np).2.2]
  have el : joint .c t + joint .c n < joint .c (t+n) := by exact_mod_cast strict
  omega

#print axioms D0.Origin.Path.short_rates
#print axioms D0.Origin.Path.bands
#print axioms D0.Origin.Path.transferable
end D0.Origin.Path
