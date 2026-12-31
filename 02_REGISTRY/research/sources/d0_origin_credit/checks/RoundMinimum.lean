import RoundEnd

/-!
Every final positive service can be guaranteed after returning
the entire integer part of the increase. One larger refund spoils
such a service at arbitrarily late maturities.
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

def endRefund (p r k : ℝ) (y : ℕ → Vertex) (f : ℕ → ℕ) (i d : ℕ) :=
  ⌊increase p r k y f i d⌋₊

def keptBill (p r k : ℝ) (y : ℕ → Vertex) (f : ℕ → ℕ) (i d : ℕ) :=
  endPaid f i d - endRefund p r k y f i d

theorem fee_comparison (a b : ℕ) (z : ℝ) (pos : 0 ≤ z) :
    (a:ℝ) - b ≤ z ↔ a - ⌊z⌋₊ ≤ b := by
  constructor
  · intro le
    by_cases hi : a ≤ b
    · omega
    have low : a - b ≤ ⌊z⌋₊ := Nat.le_floor (by rw [Nat.cast_sub (by omega)]; exact le)
    omega
  intro ok
  have cast : (a:ℝ) ≤ b + (⌊z⌋₊:ℝ) := by exact_mod_cast (show a ≤ b+⌊z⌋₊ by omega)
  linarith [Nat.floor_le pos]

variable (h : Scale p r k) (sharp : SharpPrices p r k) (fund : Funded y f)
include h sharp fund

theorem end_floor (i : ℕ) (pos : 0 < d) (b : ℕ) :
    fitsEnd fund i d (terminalOffers fund i d) b ↔ keptBill p r k y f i d ≤ b := by
  rw [keptBill,endRefund,← fee_comparison _ _ _ (increase_nonneg i d)]
  exact ⟨fun ok => late_lower_bound h fund ((late_iff_all h sharp fund pos b).mp ok),
    fits_after h sharp fund pos⟩

theorem tight_final (i : ℕ) (pos : 0 < d) :
    IsLeast {b | fitsEnd fund i d (terminalOffers fund i d) b} (keptBill p r k y f i d) :=
  ⟨(end_floor h sharp fund i pos _).mpr le_rfl,
    fun b ok => (end_floor h sharp fund i pos b).mp ok⟩

theorem final_receipt (i : ℕ) (pos : 0 < d) :
    keptBill p r k y f i d + endRefund p r k y f i d = endPaid f i d := by
  have le : endRefund p r k y f i d ≤ endPaid f i d-askPrice fund i d := by
    rw [plain_saving h sharp fund i pos]
    exact Nat.floor_mono (le_add_of_nonneg_right (stock_bounds h sharp fund (i+d)).1.le)
  exact Nat.sub_add_cancel (le.trans (Nat.sub_le _ _))

theorem final_execution (i : ℕ) (pos : 0 < d) :
    ∃ e : ProspectiveExecution device, e.initial = (account fund).here i () ∧
      e.goal = endGoal fund i d (terminalOffers fund i d) ∧
      device.totalPrice e.initial e.chosen = (keptBill p r k y f i d:ℝ) := by
  have room : mayEnd (y (i+d)).1 (terminalOffers fund i d) :=
    fun n _ hi => (carry_prices fund (i+d) n).1.trans hi
  obtain ⟨e,start,goal,_,bill⟩ := end_minimum fund pos room (tight_final h sharp fund i pos)
  exact ⟨e,start,goal,bill⟩

theorem protect_every_end (i : ℕ) (pos : 0 < d) :
    endOptimal fund i d (terminalOffers fund i d) ↔ increase p r k y f i d < 1 := by
  have yes : honours fund i d (terminalOffers fund i d) := fun _ _ hi => hi
  rw [terminal_law fund pos yes]
  have receipt := final_receipt h sharp fund i pos
  have winner := tight_final h sharp fund i pos
  constructor
  · intro least
    have same := least.unique winner
    have empty : endRefund p r k y f i d = 0 := by omega
    exact Nat.floor_eq_zero.mp empty
  intro low
  have empty : endRefund p r k y f i d = 0 := Nat.floor_eq_zero.mpr low
  rw [show endPaid f i d = keptBill p r k y f i d by omega]
  exact winner

#print axioms D0.Origin.Path.fee_comparison
#print axioms D0.Origin.Path.end_floor
#print axioms D0.Origin.Path.tight_final
#print axioms D0.Origin.Path.final_receipt
#print axioms D0.Origin.Path.final_execution
#print axioms D0.Origin.Path.protect_every_end
end D0.Origin.Path
