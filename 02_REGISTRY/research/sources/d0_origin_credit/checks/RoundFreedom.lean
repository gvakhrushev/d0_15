import RoundColumns

/-!
Both directions of the endpoint classification and its use on
arbitrary subintervals of a continuation. The binary digits encode
independently adjustable endpoint balances, not separate time fees.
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

theorem all_choices (h : Scale p r k) (sharp : SharpPrices p r k) (fund : Funded y f)
    (old : ∀ j ≤ i, f j = g j) :
    columns p r k fund g i ↔ ∃ other : Funded y g, ∀ d, PaidWindow p r k other i d := by
  constructor
  · intro pick
    let other := solvent_columns h sharp fund old pick
    exact ⟨other,fun d => (paid_criterion h other i d).mpr (no_rise_columns fund old pick d)⟩
  rintro ⟨other,all⟩ d pos
  have good := (paid_criterion h other i d).mp (all d)
  have strict := due_end h other pos good
  rw [carryDue,good,← past_score old] at strict
  refine ⟨?_,sub_pos.mp strict⟩
  have low := plain_lower other i d
  have le := funded_mono other (Nat.le_add_right i d)
  unfold askPrice endPaid at *
  rw [old i le_rfl,quoted_equal fund other i old d]
  omega

theorem digit_offer (h : Scale p r k) (fund : Funded y f) (pos : 0 < d) (b : ℕ) :
    allowedBalance p r k fund i d b ↔
      b = f i + askPrice fund i d ∨
      b = f i + askPrice fund i d + 1 ∧ 1 < carryDue p r k y (dueAt y f i) (i+d) := by
  let a := f i + askPrice fund i d
  have line : (a:ℝ)-twiceInfo p r k y (i+d) =
      highMark p r k y f i - carryDue p r k y (dueAt y f i) (i+d) := by
    have same := flat_after h _ i (all_later fund i) d
    unfold a askPrice
    rw [carryDue,same,← past_score (past y f i),height,← quote_nat fund]
    ring
  have lo := due_end h (continues fund i) pos (flat_after h _ i (all_later fund i) d)
  have hi := due_strict h (continues fund i) (i+d)
  change (a ≤ b ∧ (b:ℝ)-_ < _) ↔ b = a ∨ b = a+1 ∧ _
  constructor
  · rintro ⟨lower,upper⟩
    have lt : (b:ℝ) < (a:ℝ)+2 := by linarith
    have le : b < a+2 := by exact_mod_cast lt
    rcases show b=a ∨ b=a+1 by omega with eq|eq
    · exact Or.inl eq
    rw [eq,Nat.cast_add,Nat.cast_one] at upper
    exact Or.inr ⟨eq,by linarith⟩
  rintro (rfl | ⟨eq,lt⟩)
  · exact ⟨le_rfl,by linarith⟩
  rw [eq,Nat.cast_add,Nat.cast_one]
  exact ⟨by omega,by linarith⟩

theorem original_by_digit (h : Scale p r k) (sharp : SharpPrices p r k) (fund : Funded y f)
    (old : ∀ j ≤ i, f j = g j) (pick : columns p r k fund g i)
    {j l : ℕ} (le : i ≤ j) (pos : 0 < l) :
    (account (solvent_columns h sharp fund old pick)).HasRun () j l ↔
      g (j+l) = f i + askPrice fund i (j+l-i) := by
  let other := solvent_columns h sharp fund old pick
  let d := j+l-i
  have eq : i+d=j+l := by unfold d; omega
  have ok := no_rise_columns fund old pick d
  rw [← common_end h sharp other ok (by omega) le eq.symm pos,plain_iff]
  unfold endPaid askPrice
  rw [← quoted_equal fund other i old d,← eq, Nat.add_sub_cancel_left,← old _ le_rfl]
  have paid := (pick d (by omega)).1
  unfold askPrice at paid
  omega

#print axioms D0.Origin.Path.all_choices
#print axioms D0.Origin.Path.digit_offer
#print axioms D0.Origin.Path.original_by_digit
end D0.Origin.Path
