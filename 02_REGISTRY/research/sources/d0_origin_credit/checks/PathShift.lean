import PathReceipt

/-!
Starting at cut i makes no new physical preparation. One state, goal,
list of actions and price from the old execution are used at every cut.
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

/-- The parameter is a cut in the same list of actions. -/
def cuts (x : Run D Ω) (v : Ω) : Run D ℕ where
  goal := x.goal
  here j i := x.here (i+j) v
  step j i := x.step (i+j) v
  live j i := x.live (i+j) v
  endAt j i := x.endAt (i+j) v
  blank j i := x.blank (i+j) v
  carry j i := x.carry (i+j) v
  clock j i := x.clock (i+j) v

theorem same_work (x : Run D Ω) (v : Ω) (i j n : ℕ) :
    (cuts x v).priceAt i j n = x.priceAt v (i+j) n := by
  unfold Run.priceAt
  rw [Run.sum,Run.sum]
  congr 1
  refine Finset.sum_congr rfl (fun a _ => ?_)
  apply Nat.cast_injective (R:=ℝ)
  rw [← Run.paid,← Run.paid]
  change D.totalPrice (x.here (i+(j+a)) v) (x.step (i+(j+a)) v) = _
  rw [Nat.add_assoc]

theorem same_goal (old : SingleBill.retest x) (v : Ω) : SingleBill.retest (cuts x v) := by
  intro j n i
  exact old (i+j) n v

theorem same_rivals (x : Run D Ω) (v : Ω) (i n : ℕ) (b : ℝ) :
    makes (cuts x v) i 0 n b ↔ makes x v i n b := by rfl

theorem offset {f : ℕ → ℕ} (shift : ∀ i, f i = i+d) (i m : ℕ) :
    f^[m] i = i + d*m := by
  induction m with
  | zero => simp
  | succ m ih =>
    rw [Function.iterate_succ_apply',ih,shift]
    ring

theorem packet (A : Stream d ℕ) (jump : ∀ i, A.jump i = i+d) (i j : ℕ) :
    (A.send d).turn i j = i + Calendar.width d*(j+2) := by
  have advance (i) : (A.send d).T i = i + Calendar.width d := offset jump i (steps d)
  unfold Shipping.turn
  rw [offset advance,advance,advance]
  ring

theorem forward (x : Run D Ω) (v : Ω) (i n : ℕ) :
    x.priceAt v 0 (i+n) = x.priceAt v 0 i + x.priceAt v i n := by
  rw [x.chain,zero_add]

#print axioms D0.Origin.Path.same_work
#print axioms D0.Origin.Path.same_goal
#print axioms D0.Origin.Path.same_rivals
#print axioms D0.Origin.Path.offset
#print axioms D0.Origin.Path.packet
#print axioms D0.Origin.Path.forward
end D0.Origin.Path
