import StopReceipt
import WasteCounter

/-!
The single-account analogue of (9) in d0_order_trials/CLOSURE_RU.md.
Only the actual payments and the names enter the running maximum.
This is an identity on funded accounts, with no stationarity or optimality.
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

def twiceInfo (p r k : ℝ) (y : ℕ → Vertex) (n : ℕ) :=
  2*k*n + 2*potential p r (y 0).1 (y n).1

def height (p r k : ℝ) (y : ℕ → Vertex) (f : ℕ → ℕ) (i : ℕ) :=
  (f i:ℝ) - twiceInfo p r k y i

def highMark (p r k : ℝ) (y : ℕ → Vertex) (f : ℕ → ℕ) : ℕ → ℝ
  | 0 => height p r k y f 0
  | i+1 => max (highMark p r k y f i) (height p r k y f (i+1))

def carryDue (p r k : ℝ) (y : ℕ → Vertex) (f : ℕ → ℕ) (i : ℕ) :=
  highMark p r k y f i - height p r k y f i

def rise (p r k : ℝ) (y : ℕ → Vertex) (f : ℕ → ℕ) (i : ℕ) :=
  highMark p r k y f (i+1) - highMark p r k y f i

theorem highMark_mono : Monotone (highMark p r k y f) :=
  monotone_nat_of_le_succ fun i => by rw [highMark]; exact le_max_left _ _

theorem highMark_top (i : ℕ) : height p r k y f i ≤ highMark p r k y f i := by
  cases i with
  | zero => exact le_rfl
  | succ _ => rw [highMark]; exact le_max_right _ _

theorem highMark_hit (i : ℕ) :
    ∃ j ≤ i, height p r k y f j = highMark p r k y f i := by
  induction i with
  | zero => exact ⟨0, le_rfl, rfl⟩
  | succ i prev =>
    rw [highMark]
    rcases le_total (height p r k y f (i+1)) (highMark p r k y f i) with le|le
    · obtain ⟨j,b,hit⟩ := prev
      exact ⟨j, by omega, hit.trans (max_eq_left le).symm⟩
    exact ⟨i+1,le_rfl,(max_eq_right le).symm⟩

theorem score_delta (i d : ℕ) :
    twiceInfo p r k y (i+d) - twiceInfo p r k y i =
      2*(k*d + potential p r (y i).1 (y (i+d)).1) := by
  unfold twiceInfo potential
  push_cast
  ring

theorem step_balance (fund : Funded y f) (i : ℕ) :
    ((account fund).spent i ():ℝ) + carryDue p r k y f (i+1) - carryDue p r k y f i =
      2*(k + potential p r (y i).1 (y (i+1)).1) + rise p r k y f i := by
  have e : (f i:ℝ) + ((account fund).spent i ():ℝ) = (f (i+1):ℝ) := by
    exact_mod_cast paid_nat fund i
  have a := score_delta (p:=p) (r:=r) (k:=k) (y:=y) i 1
  rw [Nat.cast_one,mul_one] at a
  unfold carryDue height rise
  linarith

theorem rise_nonneg (i : ℕ) : 0 ≤ rise p r k y f i :=
  sub_nonneg.mpr (highMark_mono (Nat.le_succ i))

theorem due_nonneg (i : ℕ) : 0 ≤ carryDue p r k y f i :=
  sub_nonneg.mpr (highMark_top i)

theorem drift_zero (fund : Funded y f) :
    highMark p r k y f 0 = 0 ∧ carryDue p r k y f 0 = 0 := by
  simp [carryDue,highMark,height,twiceInfo,potential,fund.zero]

#print axioms D0.Origin.Path.highMark_mono
#print axioms D0.Origin.Path.highMark_top
#print axioms D0.Origin.Path.highMark_hit
#print axioms D0.Origin.Path.score_delta
#print axioms D0.Origin.Path.step_balance
#print axioms D0.Origin.Path.rise_nonneg
#print axioms D0.Origin.Path.due_nonneg
#print axioms D0.Origin.Path.drift_zero
end D0.Origin.Path
