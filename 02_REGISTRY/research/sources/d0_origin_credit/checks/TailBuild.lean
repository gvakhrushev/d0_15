import TailRequest

/-!
Realizing the bound. Pay the old minimum up to the last move.
At the last move add only what was requested by the terminal question.
The same list witnesses every positive answer separately.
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

variable {ask : ℕ → ℕ → Prop} {b : ℕ}

/-- Top up precisely at the last cut, with no change before it. -/
def settleEnd (fund : Funded y f) (i d b t : ℕ) :=
  dueAt y f i t + if i+d ≤ t then b-askPrice fund i d else 0

variable (fund : Funded y f)
include fund

theorem end_funded (i : ℕ) (pos : 0 < d) (b : ℕ) :
    Funded y (settleEnd fund i d b) := by
  apply fund_plus (continues fund i)
  · exact if_neg (by omega)
  intro j t le
  dsimp
  split_ifs <;> omega

theorem end_bill (pos : 0 < d) (can : fitsEnd fund i d ask b) :
    (∀ t < i+d, settleEnd fund i d b t = dueAt y f i t) ∧
    (∀ t ≤ i, f t = settleEnd fund i d b t) ∧
    settleEnd fund i d b (i+d) = f i + b := by
  have before (t : ℕ) (le : t < i+d) : settleEnd fund i d b t = dueAt y f i t := by
    rw [settleEnd,if_neg le.not_ge,Nat.add_zero]
  refine ⟨before,fun t le => (past y f i t le).trans (before t (by omega)).symm,?_⟩
  have eq : f i + askPrice fund i d = dueAt y f i (i+d) := quote_nat fund i d
  rw [settleEnd,if_pos le_rfl,← eq]
  have := can.1
  omega

theorem ends_fit (pos : 0 < d) (can : fitsEnd fund i d ask b)
    (room : mayEnd (y (i+d)).1 ask) {n c : ℕ} (test : ask n c) :
    askPrice (end_funded fund i pos b) (i+d) n ≤ c := by
  obtain ⟨t,le,hit⟩ := inherited_charge (end_funded fund i pos b) (i+d) n
  unfold askPrice
  obtain ⟨before,_,last⟩ := end_bill fund pos can
  rcases le.eq_or_lt with rfl|lt
  · rw [Nat.sub_self,zero_add] at hit
    have := room n c test
    omega
  have due : dueAt y f i t + joint (y t).1 (i+d+n-t) ≤ dueAt y f i (i+d+n) :=
    (continues fund i).old (i+d+n) t (by omega)
  rw [show i+d+n-t = i+d-t+n by omega,Nat.add_assoc i d n,← quote_nat fund i (d+n)] at due
  rw [before _ lt,last] at hit
  have enough : (account fund).quote i (d+n) () ≤ b+c := can.2 n c test
  omega

theorem realizes_end (pos : 0 < d) (can : fitsEnd fund i d ask b)
    (room : mayEnd (y (i+d)).1 ask) :
    let a := account (end_funded fund i pos b)
    let q := (account fund).here i ()
    let w := a.prefixAt i d ()
    device.executable q w ∧ endGoal fund i d ask (finish q w) ∧
      device.totalPrice q w = (b:ℝ) := by
  let g := end_funded fund i pos b
  obtain ⟨_,before,last⟩ := end_bill fund pos can
  have same := preserved fund g before
  have valid := (account g).observed i d ()
  change device.executable _ _ ∧ _ ∧ _
  rw [same]
  refine ⟨valid.1,?_,?_⟩
  · unfold finish
    rw [valid.2.1]
    refine ⟨?_,fun n c yes => ?_⟩
    · rw [same]
      exact valid.2.2
    change answersAt (recallAt (D0.Stationary.tape _ y (i+d)) (i+d)) n c
    rw [recall_earlier _ _ _ _ le_rfl]
    exact (reads_at g _ _ _).mpr (ends_fit fund pos can room yes)
  change (account g).priceAt () i d = _
  rw [amount,last,← before i le_rfl]
  push_cast
  ring

#print axioms D0.Origin.Path.end_funded
#print axioms D0.Origin.Path.end_bill
#print axioms D0.Origin.Path.ends_fit
#print axioms D0.Origin.Path.realizes_end
end D0.Origin.Path
