import PathResidual
import LateCuts

/-!
The genuine operational step law and the full selection premise have
the same strength on this device. Existence is supplied separately by
a single realized continuation, with all of its suffixes.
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

open D0.Meter D0.Origin.SingleBill

variable {y : ℕ → Vertex} {f g : ℕ → ℕ}


theorem correct_price (chosen : x.HasRun v i n) :
    x.priceAt v i n = (x.quote i n v:ℝ) := by
  obtain ⟨e,init,goal,acts⟩ := chosen
  obtain ⟨w,go,accept,pay⟩ := x.quoted i n v
  have low := e.optimal w (by rw [init]; exact go) (by rw [init,goal]; exact accept)
  rw [init,acts,pay] at low
  exact le_antisymm low (x.covers v i n)

variable (fund : Funded y f)
include fund

theorem policy (i n : ℕ) :
    (account fund).HasRun () i n ↔ f (i+n) = dueAt y f i (i+n) := by
  constructor
  · intro chosen
    have eq := correct_price chosen
    rw [amount,bill_at] at eq
    have same : (f (i+n):ℝ) = (dueAt y f i (i+n):ℝ) := by linarith
    exact_mod_cast same
  intro same
  have eq : (account fund).priceAt () i n = ((account fund).quote i n ():ℝ) := by
    rw [amount,bill_at,same]
  exact ⟨(account fund).actual eq,rfl,rfl,rfl⟩

theorem all_later (i : ℕ) (j : ℕ) (le : i ≤ j) (n : ℕ) :
    (account (continues fund i)).HasRun () j n := by
  let a := account (continues fund i)
  obtain ⟨l,rfl⟩ := Nat.exists_eq_add_of_le le
  apply D0.Bias.LateCuts.suffix
  have yes := quoted a () i (l+n)
  have ok : makes (account fund) () i (l+n) (a.quote i (l+n) ()) := by
    unfold makes
    rw [preserved fund (continues fund i) (past y f i)]
    exact yes
  have hi := demanded fund i (l+n) ok
  have eq : a.priceAt () i (l+n) = (a.quote i (l+n) ():ℝ) := by
    apply le_antisymm _ (a.covers () i _)
    unfold a
    rw [amount,← past y f i i le_rfl]
    exact sub_le_iff_le_add'.mpr hi
  exact ⟨a.actual eq,rfl,rfl,rfl⟩

theorem one_step (i : ℕ) :
    (∀ j ≥ i, (account fund).HasRun () j 1) ↔
      ∀ j, f j = dueAt y f i j := by
  constructor
  · intro steps j
    induction j using Nat.strong_induction_on with
    | h j ih =>
      by_cases le : j ≤ i
      · exact past y f i _ le
      obtain ⟨j,rfl⟩ := Nat.exists_eq_succ_of_ne_zero (show j ≠ 0 by omega)
      have earlier (t : ℕ) (le : t ≤ j) := ih t (by omega)
      have can := least (switch fund (continues fund i) earlier 1)
      rw [← correct_price (steps j (by omega)),amount,← earlier j le_rfl] at can
      exact le_antisymm (by exact_mod_cast (sub_le_sub_iff_right _).mp can)
        (never_more fund _ _)
  intro same j le
  have next := all_later fund i j le 1
  have eq : dueAt y f i = f := (funext same).symm
  have convert {g : ℕ → ℕ} (e : g = f) (a : Funded y g)
      (go : (account a).HasRun () j 1) : (account fund).HasRun () j 1 := by
    subst g
    exact go
  exact convert eq _ next

theorem whole (i : ℕ) : (∀ j ≥ i, (account fund).HasRun () j 1) ↔
    ∀ j ≥ i, ∀ n, (account fund).HasRun () j n := by
  refine ⟨fun steps j le n => ?_,fun yes j le => yes j le 1⟩
  obtain ⟨l,rfl⟩ := Nat.exists_eq_add_of_le le
  exact D0.Bias.LateCuts.suffix ((policy fund i (l+n)).mpr ((one_step fund i).mp steps _))

theorem root_rule (n : ℕ) : dueAt y f 0 n = D0.Shared.joint (y 0).1 n := by
  have eq := future fund 0 n
  rw [zero_add] at eq
  rw [eq]
  obtain ⟨t,le,bind⟩ := D0.Shared.tight f (pairOf y) 0 n
  rw [bind,Nat.eq_zero_of_le_zero le,fund.zero]
  simp [pairOf,D0.Shared.joint]

#print axioms D0.Origin.Path.correct_price
#print axioms D0.Origin.Path.policy
#print axioms D0.Origin.Path.all_later
#print axioms D0.Origin.Path.one_step
#print axioms D0.Origin.Path.whole
#print axioms D0.Origin.Path.root_rule
end D0.Origin.Path
