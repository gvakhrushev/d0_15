import TailLattice

/-!
Show exactly where a common initial state enters the comparison
of scores. All competitors carry the same outstanding work to this cut.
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

open D0.Bias.EdgeBill
variable {G : ∀ d, D0.Bias.Stream d ℕ} {g : ℕ → ℕ}
  {a : Orders i s} {e : Orders 1 (arriving i s a)} {m : ℕ} {v : ℝ}

theorem same_height (fund : Funded (routeOf F) f) (other : Funded (routeOf G) g)
    (past : samePreparation fund other i) (j : ℕ) (before : j ≤ i) :
    height p r k (routeOf F) f j = height p r k (routeOf G) g j := by
  have zones (l : ℕ) (le : l ≤ i) : routeOf F l = routeOf G l := by
    have eq := congrArg (fun q : Tape => q.point l) (past.1 l le)
    simpa only [account,D0.Stationary.tape,min_self] using eq
  have balance : f j = g j := by
    have eq := congrArg (fun q : Tape => q.balance j) (past.1 j before)
    simpa only [account,D0.Stationary.tape,min_self] using eq
  rw [height,height,twiceInfo,twiceInfo,zones 0 (by omega),zones j before,balance]

theorem same_due (fund : Funded (routeOf F) f) (other : Funded (routeOf G) g)
    (past : samePreparation fund other i) :
    carryDue p r k (routeOf F) f i = carryDue p r k (routeOf G) g i := by
  have eq := same_height (p:=p) (r:=r) (k:=k) fund other past
  have peakEq (j : ℕ) (before : j ≤ i) :
      highMark p r k (routeOf F) f j = highMark p r k (routeOf G) g j := by
    induction j with
    | zero => exact eq _ before
    | succ j ih => rw [highMark,highMark,eq _ before,ih (by omega)]
  rw [carryDue,carryDue,peakEq i le_rfl,eq i le_rfl]

theorem advance_clears (high : 0 < rise p r k y f i) :
    carryDue p r k y f (i+1) = 0 := by
  rw [rise,highMark] at high
  rw [carryDue,highMark,max_eq_right,sub_self]
  by_contra! bad
  rw [max_eq_left bad.le] at high
  linarith

theorem costly_offer (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
    (fund : Funded (routeOf F) f)
    (bill : offersPrice fund P emit work a e m v)
    (more : stepPrice p r k (arriving i s a) e < v) :
    ∃ b : ℕ, (b:ℝ) = 2*stepPrice p r k (arriving i s a) e +
      (carryDue p r k (routeOf F) f i + (v-stepPrice p r k (arriving i s a) e)) := by
  obtain ⟨G,g,other,rec,read,word,past,⟨c,live⟩,hit⟩ := bill
  have actual := (price_value h V ready other rec live read word m v).mp hit
  have high : 0 < rise p r k (routeOf G) g i := by linarith
  have eq := step_balance (p:=p) (r:=r) (k:=k) other i
  rw [advance_clears high,← same_due fund other past] at eq
  have j := has_name (p:=p) (r:=r) (k:=k) rec read word
  unfold localInfo at j
  exact ⟨(account other).spent i (),by linarith⟩

#print axioms D0.Origin.Path.same_height
#print axioms D0.Origin.Path.same_due
#print axioms D0.Origin.Path.advance_clears
#print axioms D0.Origin.Path.costly_offer
end D0.Origin.Path
