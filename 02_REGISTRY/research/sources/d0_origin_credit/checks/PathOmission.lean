import PathSlip
import PathPermanent

/-!
A counterexample at any one omitted date. The origin and price
of every *other* endpoint meet the sharp test. All the long-run
tests, including the earliest feasible deadlines on the other
endpoints, remain in force.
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
variable {B : Stream 1 ℕ} {j₀ : Fin 502} {l₀ : Fin 457}

def checkedDate (fund : Funded (routeOf F) f) (P : VerificationProtocol)
    (emit : R → List Bool) (work : Expenses ℕ) (N w t : ℕ) :=
  if t < N*2 then lastTick (routeOf F) f (t-1) ((account fund).priceAt () (t-1) 1)
  else ¬ loses (account fund) F P emit work N w (t-N*2)

variable (h : Scale p r k) (board : Board N w work)
  (V : VerificationContract P) (ready : supplies emit) (rec : Record F)
  (fund : Funded (routeOf F) f)
include h board V ready

include rec fund in
theorem dated (live : tests (account fund) () P emit work F c)
    (t : ℕ) (pos : 0 < t) (yes : checkedDate fund P emit work N w t) :
    (account fund).HasRun () (t-1) 1 := by
  unfold checkedDate at yes
  split at yes
  · exact (policy fund _ _).mpr ((binds fund _).mp yes)
  rename_i late
  rw [show t-1 = t-N*2+(N*2-1) by have := board.least; omega]
  exact Classical.byContradiction fun no =>
    yes (missed_at_end h board V ready rec fund live _ no)

include rec fund in
theorem on_other (light : diffuse F r) (t : ℕ) (pos : 0 < t)
    (exactEnd : ∀ i n, i+n=t → (account fund).HasRun () i n) :
    checkedDate fund P emit work N w t := by
  unfold checkedDate
  split
  · exact (binds fund _).mpr ((policy fund _ _).mp (exactEnd _ _ (by omega)))
  rename_i late
  exact fun bad => (failure_iff board V ready h rec light fund _).mp bad
    (exactEnd _ _ (by omega))

theorem single_date (t : ℕ) (pos : 0 < t) :
    ∃ F : ∀ d : ℕ, D0.Bias.Stream d ℕ, Record F ∧ alignedAt F ∧
      ∃ f, ∃ a : Funded (routeOf F) f, acceptsAll (account a) F ∧
      tests (account a) () P emit work F 1 ∧
      (∀ j, f j = D0.Shared.joint (routeOf F 0).1 j + if j=t then 1 else 0) ∧
      (∀ i n, i+n ≠ t → (account a).HasRun () i n) ∧
      (∀ j > 0, j ≠ t → checkedDate a P emit work N w j) ∧
      ¬ (account a).HasRun () (t-1) 1 := by
  obtain ⟨G,record,al,light,money⟩ := lagged h t pos
  let z := (routeOf G 0).1
  have runs : acceptsAll (account money) G := by
    intro T ok S line cost
    refine sound h ok record light money (account_speed h money (z:=z) ?_)
    intro i
    unfold bumped z
    split <;> omega
  have tested := probes h (show aligned G from fun L => ⟨L+1,by omega,al _⟩)
    (runs V emit work).2.2.2
  have precise (i n : ℕ) (no : i+n ≠ t) : (account money).HasRun () i n :=
    exact_at money i n (by simp [bumped,no])
  refine ⟨G,record,al,_,money,runs,tested,fun _ => rfl,precise,
    fun j early diff => on_other h board V ready record money light _ early
      (fun i n eq => precise i n (eq ▸ diff)),?_⟩
  intro opt
  have other : Funded (routeOf G) (D0.Shared.joint z) := main_account (legal record) rfl
  have pastPay (j) (le : j ≤ t-1) : bumped z t j = D0.Shared.joint z j := by
    simp [bumped,show j ≠ t by omega]
  have comp := least (switch money other pastPay 1)
  rw [← correct_price opt,amount,pastPay _ le_rfl,show t-1+1 = t by omega] at comp
  change (bumped z t t:ℝ)-_ ≤ _ at comp
  rw [bumped,if_pos rfl,Nat.cast_add,Nat.cast_one] at comp
  linarith

#print axioms D0.Origin.Path.dated
#print axioms D0.Origin.Path.on_other
#print axioms D0.Origin.Path.single_date
end D0.Origin.Path
