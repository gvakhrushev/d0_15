import RoundLift

/-!
The complete set of no-rise continuations factors by endpoint.
The lower cut is the original price, the open upper cut is the old
maximum. No compatibility between chosen columns is assumed.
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

def allowedBalance (p r k : ℝ) (fund : Funded y f) (i d b : ℕ) :=
  f i + askPrice fund i d ≤ b ∧
    (b:ℝ) - twiceInfo p r k y (i+d) < highMark p r k y f i

def columns (p r k : ℝ) (fund : Funded y f) (g : ℕ → ℕ) (i : ℕ) :=
  ∀ d, 0 < d → allowedBalance p r k fund i d (g (i+d))

theorem shift_level (h : Scale p r k) (i d : ℕ) :
    band p r (y (i+d)).1 + highMark p r k y f i + twiceInfo p r k y (i+d) =
    f i + 2*k*d - stock p r k y f i := by
  have line := row_level (f:=f) (y:=y) h (Nat.le_add_right i d)
  rw [Nat.add_sub_cancel_left,level] at line
  unfold stock carryDue
  linarith

theorem no_rise_columns (fund : Funded y f) (old : ∀ j ≤ i, f j = g j)
    (pick : columns p r k fund g i) (d : ℕ) : stableSpan p r k y g i d := by
  induction d with
  | zero => rfl
  | succ d ih =>
    have cost : height p r k y g (i+d+1) < highMark p r k y g i := by
      rw [← past_score old,Nat.add_assoc]
      exact (pick (d+1) (by omega)).2
    rw [stableSpan,← Nat.add_assoc,highMark,ih,max_eq_left cost.le]

theorem solvent_columns (h : Scale p r k) (sharp : SharpPrices p r k) (fund : Funded y f)
    (old : ∀ j ≤ i, f j = g j) (pick : columns p r k fund g i) :
    Funded y g := by
  refine ⟨fund.edge,(old _ (Nat.zero_le i)).symm.trans fund.zero,?_⟩
  intro j t le
  change g t + joint (y t).1 (j-t) ≤ g j
  by_cases pre : j ≤ i
  · rw [← old _ pre,← old _ (le.trans pre)]
    exact fund.old j t le
  by_cases eq : t = j
  · simp [eq]
  obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le (show i ≤ j by omega)
  have pos : 0 < d := by omega
  have lower := (pick d pos).1
  apply le_trans _ lower
  by_cases early : t ≤ i
  · rw [← old t early,show i+d-t=i-t+d by omega]
    exact inherited_bound fund early d
  have up : height p r k y g t < highMark p r k y f i := by
    obtain ⟨a,ha⟩ := Nat.exists_eq_add_of_le (show i ≤ t by omega)
    rw [ha]
    exact (pick a (by omega)).2
  have one := (row_sharp (y:=y) (f:=g) h sharp le (show 0 < i+d-t+0 by omega)).1
  rw [postedBill,Nat.add_zero,level,Nat.cast_zero,Nat.cast_add] at one
  have price := (all_quotes h sharp fund i pos).2
  have same := shift_level (y:=y) (f:=f) h i d
  have lt : (g t:ℝ) + (joint (y t).1 (i+d-t):ℝ) < f i + (askPrice fund i d:ℝ) + 1 := by
    linarith
  have less : g t + joint (y t).1 (i+d-t) < f i + askPrice fund i d + 1 := by exact_mod_cast lt
  omega

#print axioms D0.Origin.Path.shift_level
#print axioms D0.Origin.Path.no_rise_columns
#print axioms D0.Origin.Path.solvent_columns
end D0.Origin.Path
