import TailBudget

/-!
Characterize when the actual word of moves itself, including its
actual prices, supplies the optimum for the declared terminal goal.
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

def endPaid (f : ℕ → ℕ) (i d : ℕ) := f (i+d)-f i

def honours (fund : Funded y f) (i d : ℕ) (ask : ℕ → ℕ → Prop) :=
  ∀ n c, ask n c → askPrice fund (i+d) n ≤ c

def endOptimal (fund : Funded y f) (i d : ℕ) (ask : ℕ → ℕ → Prop) :=
  ∃ e : ProspectiveExecution device, e.initial = (account fund).here i () ∧
    e.goal = endGoal fund i d ask ∧ e.chosen = (account fund).prefixAt i d ()

variable {ask : ℕ → ℕ → Prop}
variable (fund : Funded y f)
include fund

theorem actual_end_cost (i d : ℕ) :
    device.totalPrice ((account fund).here i ()) ((account fund).prefixAt i d ()) =
      (endPaid f i d:ℝ) := by
  change (account fund).priceAt () i d = _
  rw [amount,endPaid,Nat.cast_sub (funded_mono fund (Nat.le_add_right i d))]

theorem yes_end (yes : honours fund i d ask) :
    endGoal fund i d ask (finish ((account fund).here i ()) ((account fund).prefixAt i d ())) := by
  have ok := (account fund).observed i d ()
  rw [finish,ok.2.1]
  refine ⟨ok.2.2,fun n c req => ?_⟩
  change answersAt (recallAt (D0.Stationary.tape f y (i+d)) (i+d)) n c
  rw [recall_earlier _ _ _ _ le_rfl]
  exact (reads_at fund _ _ _).mpr (yes n c req)

theorem actual_fits (yes : honours fund i d ask) :
    fitsEnd fund i d ask (endPaid f i d) := by
  obtain ⟨b,hit,cost⟩ := end_lower fund i d _ (yes_end fund yes)
  have eq : endPaid f i d = b := by exact_mod_cast (actual_end_cost fund i d).symm.trans cost
  rwa [eq]

theorem terminal_law (pos : 0 < d) (yes : honours fund i d ask) :
    endOptimal fund i d ask ↔ IsLeast {b | fitsEnd fund i d ask b} (endPaid f i d) := by
  constructor
  · rintro ⟨e,init,given,actual⟩
    refine ⟨actual_fits fund yes,?_⟩
    intro c feasible
    have room : mayEnd (y (i+d)).1 ask :=
      fun n b req => (carry_prices fund (i+d) n).1.trans (yes n b req)
    obtain ⟨w,ok,hit,price⟩ := (can_pay_end fund pos room c).mp feasible
    have lower := e.optimal w (by rwa [init]) (by rwa [given,init])
    rw [init,actual,actual_end_cost,price] at lower
    exact_mod_cast lower
  · intro opt
    refine ⟨⟨_,_,_,((account fund).observed i d ()).1,yes_end fund yes,?_⟩,rfl,rfl,rfl⟩
    intro w _ hit
    obtain ⟨c,ok,price⟩ := end_lower fund i d w hit
    exact (actual_end_cost fund i d).le.trans ((Nat.cast_le.mpr (opt.2 ok)).trans price.ge)

theorem terminal_cap (pos : 0 < d) (yes : honours fund i d ask)
    (good : endOptimal fund i d ask) : endPaid f i d ≤ askPrice fund i d + 2 :=
  ((terminal_law fund pos yes).mp good).2 (end_possible fund pos
    (fun n b req => (carry_prices fund (i+d) n).1.trans (yes n b req)))

#print axioms D0.Origin.Path.actual_end_cost
#print axioms D0.Origin.Path.yes_end
#print axioms D0.Origin.Path.actual_fits
#print axioms D0.Origin.Path.terminal_law
#print axioms D0.Origin.Path.terminal_cap
end D0.Origin.Path
