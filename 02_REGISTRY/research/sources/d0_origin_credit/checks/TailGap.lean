import TailBarrier

/-!
The accumulation of the price corrections tracks the entire
ordinary saving within two ticks on intervals of arbitrary length.
This applies also after all menu-preserving savings are used.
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

theorem fractional_due (h : Scale p r k) (fund : Funded y f) (i b : ℕ)
    (pos : 0 < carryDue p r k y f i) : carryDue p r k y f i ≠ (b:ℝ) := by
  obtain ⟨l,le,eq⟩ := highMark_hit (p:=p) (r:=r) (k:=k) (y:=y) (f:=f) i
  have lt : l < i := by
    refine lt_of_le_of_ne le ?_
    rintro rfl
    exact (sub_pos.mp pos).ne eq
  obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le le
  intro hit
  apply separation_log h (y l).1 (y (l+d)).1 d (by omega) (f (l+d)-f l+b)
  rw [Nat.cast_add,Nat.cast_sub (funded_mono fund le)]
  rw [carryDue,← eq] at hit
  unfold height at hit
  unfold baseline
  linarith [score_delta (y:=y) (p:=p) (r:=r) (k:=k) l d]

theorem due_strict (h : Scale p r k) (fund : Funded y f) (i : ℕ) :
    carryDue p r k y f i < 2 := by
  apply lt_of_le_of_ne (carry_ceiling h fund i)
  intro eq
  exact fractional_due h fund i 2 (by linarith) (by simpa using eq)

theorem unused_credit (h : Scale p r k) (fund : Funded y f) (i d : ℕ) :
    lastLimit p r k y f i d - (askPrice fund i d:ℝ) = carryDue p r k y (dueAt y f i) (i+d) := by
  have ok := flat_after h _ i (all_later fund i) d
  rw [carryDue,ok,← past_score (past y f i),height,← quote_nat fund i d,Nat.cast_add]
  unfold lastLimit baseline carryDue height askPrice
  linarith [score_delta (y:=y) (p:=p) (r:=r) (k:=k) i d]

theorem whole_difference (h : Scale p r k) (fund : Funded y f) (i d : ℕ) :
    ((endPaid f i d:ℝ) - askPrice fund i d) -
    (highMark p r k y f (i+d) - highMark p r k y f i) =
      carryDue p r k y (dueAt y f i) (i+d) - carryDue p r k y f (i+d) := by
  rw [← unused_credit h fund i d]
  have delta := terminal_score (p:=p) (r:=r) (k:=k) fund i d
  unfold carryDue
  linarith

theorem whole_bound (h : Scale p r k) (fund : Funded y f) (i d : ℕ) :
    |((endPaid f i d:ℝ) - askPrice fund i d) -
    (highMark p r k y f (i+d) - highMark p r k y f i)| < 2 := by
  rw [whole_difference h fund]
  apply abs_sub_lt_iff.mpr
  constructor
  · linarith [due_strict h (continues fund i) (i+d),
      due_nonneg (p:=p) (r:=r) (k:=k) (y:=y) (f:=f) (i+d)]
  linarith [due_strict h fund (i+d),
    due_nonneg (p:=p) (r:=r) (k:=k) (y:=y) (f:=dueAt y f i) (i+d)]

theorem initial_limit (h : Scale p r k) (fund : Funded y f) (i : ℕ) (pos : 0 < d) :
    (askPrice fund i d:ℝ) < lastLimit p r k y f i d ∧
    lastLimit p r k y f i d < (askPrice fund i d:ℝ)+2 := by
  have ok := flat_after h _ i (all_later fund i) d
  have early := due_end h (continues fund i) pos ok
  have late := due_strict h (continues fund i) (i+d)
  have eq := unused_credit h fund i d
  constructor <;> linarith

#print axioms D0.Origin.Path.fractional_due
#print axioms D0.Origin.Path.due_strict
#print axioms D0.Origin.Path.unused_credit
#print axioms D0.Origin.Path.whole_difference
#print axioms D0.Origin.Path.whole_bound
#print axioms D0.Origin.Path.initial_limit
end D0.Origin.Path
