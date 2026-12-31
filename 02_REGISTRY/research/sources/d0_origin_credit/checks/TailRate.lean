import TailReveal

/-!
The proportion of successful budget comparisons is read from
a one-tick intervention. It vanishes exactly when even arbitrarily
late isolated successes are impossible.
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

theorem extra_due (i : ℕ) :
    carryDue p r k y (extraOnce f i) (i+1) =
      max (carryDue p r k y f (i+1)-1) 0 := by
  have shift : height p r k y (extraOnce f i) (i+1) = height p r k y f (i+1)+1 := by
    unfold height extraOnce
    rw [if_pos (Nat.lt_succ_self i),Nat.cast_add,Nat.cast_one]
    ring
  rw [carryDue,carryDue,highMark,highMark,shift,← past_score (extra_old f i)]
  generalize highMark p r k y f i = h
  generalize height p r k y f (i+1) = v
  rcases le_total h v with le|le
  · rw [max_eq_right (show h ≤ v+1 by linarith),max_eq_right le,max_eq_right (by linarith)]
    ring
  rw [max_eq_left le]
  rcases le_total h (v+1) with sm|sm
  · rw [max_eq_right sm,max_eq_right (by linarith)]
    ring
  rw [max_eq_left sm,max_eq_left (by linarith)]
  ring

theorem reveal_amount (fund : Funded y f) (i n : ℕ) :
    (if reveals fund i n then (1:ℝ) else 0) =
      diff (askPrice fund (i+1)) (askPrice (extra_fund fund i) (i+1)) n := by
  rw [diff,extra_quote fund,reveals_iff fund]
  have low := (carry_prices fund (i+1) n).1
  split
  · have gap : askPrice fund (i+1) n =
        max (askPrice fund (i+1) n - 1) (joint (y (i+1)).1 n)+1 := by omega
    have real := congrArg Nat.cast (α:=ℕ) (β:=ℝ) gap
    rw [Nat.cast_add,Nat.cast_one] at real
    linarith
  rw [show max (askPrice fund (i+1) n - 1) (joint (y (i+1)).1 n) =
    askPrice fund (i+1) n by omega,sub_self]

theorem reveal_rate (h : Scale p r k) (fund : Funded y f) (i : ℕ) :
    Tendsto (mean (fun n => if reveals fund i n then (1:ℝ) else 0)) atTop
      (𝓝 (min (carryDue p r k y f (i+1)) 1)) := by
  have irr : Irrational (2*k) := by
    simpa using (irrational h).natCast_mul (m:=2) (by decide)
  have rate := difference irr (quote_band h fund (i+1)) (quote_band h (extra_fund fund i) (i+1))
  rw [add_sub_add_left_eq_sub,extra_due] at rate
  simp only [reveal_amount fund]
  convert rate using 2
  generalize carryDue p r k y f (i+1) = b
  rcases le_total b 1 with lo|lo
  · rw [min_eq_left lo,max_eq_right (by linarith)]
    ring
  rw [min_eq_right lo,max_eq_left (by linarith)]
  ring

#print axioms D0.Origin.Path.extra_due
#print axioms D0.Origin.Path.reveal_amount
#print axioms D0.Origin.Path.reveal_rate
end D0.Origin.Path
