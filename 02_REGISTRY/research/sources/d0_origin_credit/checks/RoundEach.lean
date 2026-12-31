import RoundMinimum

/-!
At one step the earlier menu-preserving minimum and the minimum
over all terminal requests agree. Sum the actual returned ticks.
This direction uses every one of the original intermediate cuts.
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

theorem reports_fit (fund : Funded y f) (i b : ℕ) :
    fitsEnd fund i 1 (terminalOffers fund i 1) b ↔ reduced fund i ≤ b := by
  rw [← report_price fund,covers_all]
  constructor
  · intro ok n
    rw [Nat.add_comm n 1]
    exact ok.2 n _ le_rfl
  intro yes
  have zero := plain_lower fund (i+1) 0
  rw [endPaid,Nat.add_zero,Nat.sub_self] at zero
  refine ⟨?_,?_⟩
  · have hit := yes 0
    rw [Nat.zero_add] at hit
    unfold askPrice at zero ⊢
    omega
  intro n c ok
  change askPrice fund (i+1) n ≤ c at ok
  rw [Nat.add_comm 1 n]
  exact (yes n).trans (Nat.add_le_add_left ok b)

theorem spent_amount (fund : Funded y f) (i : ℕ) :
    endPaid f i 1 = (account fund).spent i () := by
  have paid := paid_nat fund i
  unfold endPaid
  omega

theorem increase_sum (i d : ℕ) :
    increase p r k y f i d = ∑ j ∈ Finset.range d, rise p r k y f (i+j) := by
  induction d with
  | zero => simp [increase]
  | succ d ih =>
    rw [Finset.sum_range_succ,← ih,increase,increase,rise,← Nat.add_assoc]
    ring

variable (h : Scale p r k) (sharp : SharpPrices p r k) (fund : Funded y f)
include h sharp fund

theorem held_step (i : ℕ) :
    reduced fund i = keptBill p r k y f i 1 := by
  have one (b : ℕ) := (reports_fit fund i b).symm.trans
    (end_floor h sharp fund i (by decide : 0 < 1) b)
  exact le_antisymm ((one _).mpr le_rfl) ((one _).mp le_rfl)

theorem returned_tick (i : ℕ) :
    reduced fund i + ⌊rise p r k y f i⌋₊ = (account fund).spent i () := by
  rw [held_step h sharp fund,← spent_amount fund]
  exact final_receipt h sharp fund i (by decide : 0 < 1)

theorem inside_saving (i d : ℕ) :
    returned fund i (i+d) = ∑ j ∈ Finset.range d, ⌊rise p r k y f (i+j)⌋₊ := by
  induction d with
  | zero => simp [returned,keeps_past fund i i le_rfl]
  | succ d ih =>
    have move := refund_step fund i (i+d)
    have bill := returned_tick h sharp fund (i+d)
    rw [trim,if_neg (by omega)] at move
    rw [Finset.sum_range_succ,← ih,← Nat.add_assoc]
    omega

theorem protects_every_cut (i d : ℕ) :
    servesRights fund i d ↔ ∀ j, i ≤ j → j < i+d → rise p r k y f j < 1 := by
  rw [retained_iff]
  have single (j : ℕ) : (account fund).spent j () ≤ saturation fund j ↔ rise p r k y f j < 1 := by
    have bill := returned_tick h sharp fund j
    unfold reduced at bill
    rw [← Nat.floor_eq_zero]
    omega
  simp only [single]

#print axioms D0.Origin.Path.reports_fit
#print axioms D0.Origin.Path.spent_amount
#print axioms D0.Origin.Path.increase_sum
#print axioms D0.Origin.Path.held_step
#print axioms D0.Origin.Path.returned_tick
#print axioms D0.Origin.Path.inside_saving
#print axioms D0.Origin.Path.protects_every_cut
end D0.Origin.Path
