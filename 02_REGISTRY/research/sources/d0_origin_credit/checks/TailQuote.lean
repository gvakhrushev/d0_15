import TailBinding

/-!
Compute the charge when the tail in SingleBill.cost is replaced
by the cheapest admissible order from exactly the retained state.
Use the same address and the same horizon on both sides. The actual
clock of PathBill is kept as a separate observable.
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

def quotedCost (fund : Funded y f) (i T N : ℕ) :=
  mean (diff (closedBill fund i 0) (closedBill fund 0 0)) N +
  mean (moved (y 0).1 (y i).1 T) N

def quotedStep (fund : Funded y f) (i T N : ℕ) :=
  quotedCost fund (i+1) T N - quotedCost fund i T N

def localInfo (p r k : ℝ) (y : ℕ → Vertex) (i : ℕ) :=
  k + potential p r (y i).1 (y (i+1)).1

variable (fund : Funded y f)
include fund

theorem measured_bill (i n : ℕ) :
    diff (closedBill fund i 0) (closedBill fund 0 0) n =
      (account fund).priceAt () 0 i + askPrice fund i n - askPrice fund 0 n := by
  simp only [diff,closedBill,Nat.zero_add,amount,Nat.cast_add]
  ring

variable (h : Scale p r k)
include h

theorem quoted_limit (i T : ℕ) :
    Tendsto (quotedCost fund i T) atTop
      (𝓝 (twiceInfo p r k y i + highMark p r k y f i)) := by
  have irr : Irrational (2*k) := by
    simpa using (irrational h).natCast_mul (m:=2) (by decide)
  have lim := (difference irr (closed_round h fund i 0)
    (closed_round h fund 0 0)).add (full_move h (y 0).1 (y i).1 T)
  rw [(drift_zero (p:=p) (r:=r) (k:=k) fund).1,Nat.add_zero,Nat.add_zero,
    Nat.cast_zero,mul_zero,add_zero,add_zero] at lim
  convert lim using 2
  unfold twiceInfo
  ring

theorem quoted_step_limit (i T : ℕ) :
    Tendsto (quotedStep fund i T) atTop
      (𝓝 (2*localInfo p r k y i + rise p r k y f i)) := by
  have lim := (quoted_limit fund h (i+1) T).sub (quoted_limit fund h i T)
  convert lim using 2
  unfold rise localInfo twiceInfo potential
  push_cast
  ring

theorem regular_price (i : ℕ) :
    stableSpan p r k y f i 1 ↔
      Tendsto (quotedStep fund i (i+1)) atTop (𝓝 (2*localInfo p r k y i)) := by
  have lim := quoted_step_limit fund h i (i+1)
  constructor
  · intro eq
    have same : rise p r k y f i = 0 := sub_eq_zero.mpr eq
    rwa [same,add_zero] at lim
  intro ideal
  have e := tendsto_nhds_unique lim ideal
  unfold stableSpan
  unfold rise at e
  linarith

#print axioms D0.Origin.Path.measured_bill
#print axioms D0.Origin.Path.quoted_limit
#print axioms D0.Origin.Path.quoted_step_limit
#print axioms D0.Origin.Path.regular_price
end D0.Origin.Path
