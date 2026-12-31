import TailCost

/-!
An arbitrary family of positive terminal requests can be declared
before acting. They need not protect any interior permission or refusal.
Every finite competitor has to pass the same old cuts.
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

/-- A request (n,c) asks for an attainable terminal continuation of
length n at additional cost at most c. -/
def endGoal (fund : Funded y f) (i d : ℕ) (ask : ℕ → ℕ → Prop) (q : Tape) :=
  SingleBill.goal ((account fund).here i ()) d q ∧
    ∀ n c, ask n c → answersAt (recallAt q (i+d)) n c

def fitsEnd (fund : Funded y f) (i d : ℕ) (ask : ℕ → ℕ → Prop) (b : ℕ) :=
  askPrice fund i d ≤ b ∧ ∀ n c, ask n c → askPrice fund i (d+n) ≤ b+c

def mayEnd (s : Zone) (ask : ℕ → ℕ → Prop) :=
  ∀ n c, ask n c → joint s n ≤ c

theorem past_pressure (q : Tape) (i d n : ℕ) :
    pressure q i (d+n) ≤ pressure q (i+d) n := by
  obtain ⟨t,le,hit⟩ := D0.Shared.tight q.balance (pairOf q.point) i (d+n)
  rw [pressure,hit,show i-t+(d+n) = i+d-t+n by omega]
  exact posted q.balance (pairOf q.point) (i+d) (by omega) n

variable {ask : ℕ → ℕ → Prop} {b : ℕ}
variable (fund : Funded y f)
include fund

theorem end_lower (i d : ℕ) (w : List Move)
    (hit : endGoal fund i d ask (finish ((account fund).here i ()) w)) :
    ∃ b, fitsEnd fund i d ask b ∧ device.totalPrice ((account fund).here i ()) w = (b:ℝ) := by
  let q := finish ((account fund).here i ()) w
  have depth : q.depth = i+d := hit.1.1
  have price : q.now = q.balance (i+d) := by rw [Tape.now,depth]
  have low (n c : ℕ) (ok : answersAt (recallAt q (i+d)) n c) :
      f i + askPrice fund i (d+n) ≤ q.now + c := by
    rw [price]
    exact (same_past fund i (d+n) w).symm.le.trans
      ((past_pressure q i d n).trans (pressure_low ok))
  have last : f i + askPrice fund i d ≤ q.now := by
    obtain ⟨t,le,eq⟩ := inherited_charge fund i d
    obtain ⟨_,all⟩ := (SingleBill.endpoint _ _ _).mp hit.1
    have test := all t (by change t ≤ q.depth; omega)
    have kept := D0.Meter.old ((account fund).here i ()) w (t:=t) le
    change q.balance t + joint (q.zone t) (q.depth-t) ≤ q.now at test
    unfold askPrice
    rw [eq,show i-t+d = i+d-t by omega]
    rw [depth,kept.1,kept.2] at test
    simpa [account,Tape.zone,D0.Stationary.tape,min_eq_left le] using test
  refine ⟨q.now-f i, ⟨by omega,fun n c yes => ?_⟩,?_⟩
  · have h := low n c (hit.2 n c yes)
    omega
  have start : ((account fund).here i ()).now = f i := by
    simp [account,Tape.now,D0.Stationary.tape]
  rw [Nat.cast_sub (show f i ≤ q.now by omega),D0.Meter.ledger,start]
  ring

#print axioms D0.Origin.Path.past_pressure
#print axioms D0.Origin.Path.end_lower
end D0.Origin.Path
