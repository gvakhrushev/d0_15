import RoundLive

/-!
All three refunds are realized at the very same complete start.
Each witness is a ProspectiveExecution with its own explicit task.
No optimum of a surrogate cost is used as a physical optimum.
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

def deliveredSaving (q : Tape) (goal : Tape → Prop) (paid saving : ℕ) :=
  ∃ e : ProspectiveExecution device, e.initial = q ∧ e.goal = goal ∧
    device.totalPrice e.initial e.chosen + (saving:ℝ) = (paid:ℝ)

theorem ordinary_attained (fund : Funded y f) (i d : ℕ) :
    deliveredSaving ((account fund).here i ()) (SingleBill.goal ((account fund).here i ()) d)
      (endPaid f i d) (endPaid f i d - askPrice fund i d) := by
  obtain ⟨w,go,hit,eq⟩ := (account fund).quoted i d ()
  refine ⟨⟨_,_,w,go,hit,?_⟩,rfl,rfl,?_⟩
  · intro alt ok yes
    rw [eq]
    exact (account fund).against i d () alt ok yes
  change device.totalPrice _ w + _ = _
  rw [eq,Nat.cast_sub (plain_lower fund i d),askPrice]
  ring

theorem interior_attained (fund : Funded y f) (i d : ℕ) :
    deliveredSaving ((account fund).here i ()) (keepGoal fund i d)
      (endPaid f i d) (returned fund i (i+d)) := by
  obtain ⟨e,start,goal,chosen⟩ := reduced_execution fund i d
  refine ⟨e,start,goal,?_⟩
  rw [start,chosen,at_start fund i]
  change (account (cut_bill fund i)).priceAt () i d + _ = _
  have eq := exact_refund fund i i d
  have zero : returned fund i i = 0 := by rw [returned,keeps_past fund i i le_rfl,Nat.sub_self]
  rw [zero,Nat.sub_zero] at eq
  rw [← eq,amount,endPaid,Nat.cast_sub (funded_mono fund (Nat.le_add_right i d))]

theorem three_refunds (h : Scale p r k) (sharp : SharpPrices p r k) (fund : Funded y f)
    (i : ℕ) (pos : 0 < d) :
    let q := (account fund).here i ()
    let z := fun j => rise p r k y f (i+j)
    let S := ∑ j ∈ Finset.range d, z j
    let A := endPaid f i d
    deliveredSaving q (SingleBill.goal q d) A ⌊S+stock p r k y f (i+d)⌋₊ ∧
    deliveredSaving q (endGoal fund i d (terminalOffers fund i d)) A ⌊S⌋₊ ∧
    deliveredSaving q (keepGoal fund i d) A (∑ j ∈ Finset.range d, ⌊z j⌋₊) := by
  dsimp only
  rw [← increase_sum,← plain_saving h sharp fund i pos,← inside_saving h sharp fund i d]
  refine ⟨ordinary_attained fund i d,?_,interior_attained fund i d⟩
  obtain ⟨e,start,goal,pay⟩ := final_execution h sharp fund i pos
  refine ⟨e,start,goal,?_⟩
  rw [pay]
  exact_mod_cast final_receipt h sharp fund i pos

#print axioms D0.Origin.Path.ordinary_attained
#print axioms D0.Origin.Path.interior_attained
#print axioms D0.Origin.Path.three_refunds
end D0.Origin.Path
