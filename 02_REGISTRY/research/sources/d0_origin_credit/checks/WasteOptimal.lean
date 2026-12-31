import WasteGoal

/-!
Construct ProspectiveExecution.optimal against every action list.
The original stopping task and the task with promised positive services
are distinguished. No competitor has to possess an infinite extension.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open Filter
open scoped Classical Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω} {v : Ω}
  {p r k : ℝ} {N w d i j n K L M c b : ℕ} {P : VerificationProtocol}
  {t u : Dictionary d d} {z z' : Zone}

open Serial
variable {R : Type} {emit : R → List Bool} {A : Stream d ℕ} {work : Expenses ℕ}

variable {F : ∀ d : ℕ, D0.Bias.Stream d ℕ} {s : Zone} {g q : ℕ}

open D0.Meter
variable {y : ℕ → Vertex} {f g : ℕ → ℕ}
open D0.Foundation.M1ClassAdmissibility
variable {b₀ a₀ : Run device Unit} {H U : ℕ → ℕ}
variable {S : Type} {σ : ℕ → S} {a l t₀ : ℕ}

def servesRights (fund : Funded y f) (d n : ℕ) :=
  ∃ e : ProspectiveExecution device, e.initial = (account fund).here d () ∧
    e.goal = keepGoal fund d n ∧ e.chosen = (account fund).prefixAt d n ()

variable (fund : Funded y f)
include fund

theorem reduced_optimal (d n : ℕ) (w : List Move)
    (hit : keepGoal fund d n (device.run ((account fund).here d ()) w)) :
    (account (cut_bill fund d)).priceAt () d n ≤ device.totalPrice ((account fund).here d ()) w := by
  obtain ⟨τ,hi⟩ := tight_challenges fund
  exact compare_finite fund d n hi w (covers_small fund hit τ)

theorem reduced_execution (d n : ℕ) :
    ∃ e : ProspectiveExecution device, e.initial = (account fund).here d () ∧
      e.goal = keepGoal fund d n ∧ e.chosen = (account (cut_bill fund d)).prefixAt d n () := by
  refine ⟨⟨(account fund).here d (),keepGoal fund d n,(account (cut_bill fund d)).prefixAt d n (),
    ?_,keeps_every fund d n,?_⟩,rfl,rfl,rfl⟩
  · rw [at_start fund d]
    exact ((account (cut_bill fund d)).observed d n ()).1
  intro w _ hit
  have le := reduced_optimal fund d n w hit
  rw [at_start fund d]
  rwa [at_start fund d] at le

theorem actual_price (d n : ℕ) : servesRights fund d n ↔
    (account fund).priceAt () d n = (account (cut_bill fund d)).priceAt () d n := by
  constructor
  · rintro ⟨e,start,goal,chosen⟩
    let a := account (cut_bill fund d)
    have paid := e.optimal (a.prefixAt d n ())
      (by rw [start,at_start fund d]; exact (a.observed d n ()).1)
      (by rw [start,goal]; exact keeps_every fund d n)
    rw [start,chosen] at paid
    apply le_antisymm _ (reduced_optimal fund d n _ (keep_actual fund d n))
    change (account fund).priceAt () d n ≤ _
    unfold Run.priceAt
    rw [at_start fund d] at paid ⊢
    exact paid
  intro same
  exact ⟨⟨_,_,_,((account fund).observed d n ()).1,keep_actual fund d n,
    fun w _ hit => same.trans_le (reduced_optimal fund d n w hit)⟩,rfl,rfl,rfl⟩

theorem retained_iff (d n : ℕ) : servesRights fund d n ↔
    ∀ i, d ≤ i → i < d+n → (account fund).spent i () ≤ saturation fund i := by
  rw [actual_price,exact_refund fund d]
  have zero : returned fund d d = 0 := by
    rw [returned,keeps_past fund d _ le_rfl,Nat.sub_self]
  have eq : (account (cut_bill fund d)).priceAt () d n +
      ((returned fund d (d+n) - returned fund d d:ℕ):ℝ) =
      (account (cut_bill fund d)).priceAt () d n ↔ returned fund d (d+n) = 0 := by
    simp [zero]
  rw [eq]
  constructor
  · intro none i early late
    have no : returned fund d (i+1) ≤ returned fund d (d+n) := refund_grows fund d late
    have paid := refund_step fund d i
    rw [trim,if_neg early.not_gt,reduced] at paid
    omega
  intro ok
  suffices out : ∀ i, d ≤ i → i ≤ d+n → returned fund d i = 0 from out _ (by omega) le_rfl
  intro i early late
  induction i,early using Nat.le_induction with
  | base => exact zero
  | succ i prior ih =>
    have paid := refund_step fund d i
    rw [trim,if_neg prior.not_gt,reduced,min_eq_left (ok i prior late),ih (by omega)] at paid
    omega

theorem all_promises (d : ℕ) : (∀ i ≥ d, ∀ n, servesRights fund i n) ↔
    ∀ i ≥ d, (account fund).spent i () ≤ saturation fund i := by
  refine ⟨fun yes i le => (retained_iff fund i 1).mp (yes i le 1) _ le_rfl (by omega),?_⟩
  intro early i hi n
  exact (retained_iff fund i n).mpr fun j le _ => early j (hi.trans le)

#print axioms D0.Origin.Path.reduced_optimal
#print axioms D0.Origin.Path.reduced_execution
#print axioms D0.Origin.Path.actual_price
#print axioms D0.Origin.Path.retained_iff
#print axioms D0.Origin.Path.all_promises
end D0.Origin.Path
