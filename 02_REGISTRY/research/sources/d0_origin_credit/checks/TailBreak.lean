import TailCriterion
import WasteCounter

/-!
The optimality result for every positive interior service cannot
be substituted for the new old-price criterion. On the very pair
of histories already checked, the difference is unbounded on all
long enough windows from the common starting cut.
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

def losesEnd (fund : Funded y f) (i : ℕ) :=
  ∀ B : ℕ, ∀ᶠ n in atTop, askPrice fund i n + B < endPaid f i n

theorem protected_gap (fund : Funded (routeOf F) f) (split : Separation F fund d) :
    losesEnd (cut_bill fund d) d := by
  let a := cut_bill fund d
  intro B
  obtain ⟨L,big⟩ := split.gaps B
  filter_upwards [eventually_ge_atTop L] with n late
  have lo := (big n late).1
  have paid : (account (continues fund d)).priceAt () d n = ((account a).quote d n ():ℝ) := by
    rw [← (menu_readings fund a).mp (cut_menu fund d) d n,amount,bill_at,← past _ _ _ _ le_rfl]
  have now : (account a).priceAt () d n = (endPaid (cumulative (trim fund d)) d n:ℝ) := by
    rw [amount,endPaid,Nat.cast_sub (funded_mono a (Nat.le_add_right d n))]
  rw [paid,now] at lo
  unfold askPrice
  exact_mod_cast lo

theorem no_terminal_task (fund : Funded y f) (gap : losesEnd fund i) :
    ∀ᶠ d in atTop, ∀ ask, honours fund i d ask → ¬ endOptimal fund i d ask := by
  filter_upwards [gap 2,eventually_gt_atTop 0] with d high pos
  exact fun _ yes win => high.not_ge (terminal_cap fund pos yes win)

theorem unbounded_change (h : Scale p r k) (fund : Funded y f) (gap : losesEnd fund i) :
    Tendsto (fun n => highMark p r k y f (i+n) - highMark p r k y f i) atTop atTop := by
  apply tendsto_atTop.2
  intro a
  obtain ⟨B,large⟩ := exists_nat_gt (a+2)
  filter_upwards [gap B] with n high
  have up : (askPrice fund i n:ℝ)+B < endPaid f i n := by exact_mod_cast high
  linarith [(abs_lt.mp (whole_bound h fund i n)).2]

theorem infinitely_many_misses (h : Scale p r k) (fund : Funded y f) (gap : losesEnd fund i) :
    ∀ M, ∃ j ≥ M, ¬ lateDifference fund j := by
  intro M
  by_contra! all
  obtain ⟨n,up⟩ := ((unbounded_change h fund gap).eventually
    (eventually_gt_atTop (highMark p r k y f M - highMark p r k y f i))).exists
  have ok := (repeated_comparison h fund M (i+n)).mp (fun j le _ => all j le)
  have fixed := (paid_criterion h fund M _).mp ok
  have cmp : highMark p r k y f (i+n) ≤ highMark p r k y f M :=
    (highMark_mono (Nat.le_add_left (i+n) M)).trans_eq fixed
  linarith

#print axioms D0.Origin.Path.protected_gap
#print axioms D0.Origin.Path.no_terminal_task
#print axioms D0.Origin.Path.unbounded_change
#print axioms D0.Origin.Path.infinitely_many_misses
end D0.Origin.Path
