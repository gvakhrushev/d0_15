import SharedCheck

/-!
Keep all old obligations, every future executable list, its price,
and the final answer about either side of the ordered pair.
The two past cumulative prices themselves remain distinguishable.
-/
noncomputable section
namespace D0.Origin.SingleBill
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω}
  {p r k : ℝ} {N K w d i n : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ} {P : VerificationProtocol}
  {z : Zone}
open D0.Meter D0.JointTest
variable {B u : ℕ} (a : Pulse.Plan B Ω)

def fits (q : Tape) (R : Zone → ℕ → ℕ) (n b : ℕ) :=
  ∀ i ≤ q.depth, q.balance i + R (q.zone i) (q.depth-i+n) ≤ q.now+b

theorem after (q : Tape) (m : Move) (R : Zone → ℕ → ℕ) (n b : ℕ) :
    fits (post q m) R n b ↔ fits q R (1+n) (m.2+b) ∧ R m.1.1 n ≤ b := by
  have prior (t) (le : t ≤ q.depth) :
      (post q m).balance t + R ((post q m).zone t) ((post q m).depth-t+n) =
      q.balance t + R (q.zone t) (q.depth-t+(1+n)) := by
    simp only [post,Tape.zone,if_pos le,show q.depth+1-t+n = q.depth-t+(1+n) by omega]
  have last :
      (post q m).balance (q.depth+1) + R ((post q m).zone (q.depth+1))
        ((post q m).depth-(q.depth+1)+n) = q.now+m.2+R m.1.1 n := by simp [post,Tape.zone]
  constructor
  · intro yes
    constructor
    · intro t le
      have f := yes t (Nat.le_succ_of_le le)
      rw [prior t le,post_now,add_assoc] at f
      exact f
    · have f := yes (q.depth+1) le_rfl
      rw [last,post_now] at f
      omega
  · rintro ⟨yes,ok⟩ t le
    rw [post_now]
    change t ≤ q.depth+1 at le
    rcases le.eq_or_lt with eq|lt
    · rw [eq,last]; omega
    · have prev : t ≤ q.depth := by omega
      rw [prior t prev,add_assoc]
      exact yes t prev

theorem endpoint (q t : Tape) (n : ℕ) :
    goal q n t ↔ t.depth = q.depth+n ∧ fits t D0.Shared.joint 0 0 := by
  refine and_congr_right fun _ => ?_
  unfold fits
  simp only [add_zero]
  constructor
  · intro ok i le
    by_cases last : i = t.depth
    · simp [last,D0.Shared.joint,Tape.now]
    obtain ⟨R,all,cost⟩ := ok i le
    have cap := (D0.Shared.packing (t.zone i,t.zone i) (t.depth-i) R.work).mp ⟨R,le_rfl,all⟩
    have hi := D0.Shared.shortage (show 0 < t.depth-i by omega) (t.zone i,t.zone i)
    have need : D0.Shared.joint (t.zone i) (t.depth-i)+2 ≤ R.work := by
      by_contra! too
      exact hi.not_ge (cap.trans (Nat.fib_mono (by unfold D0.Shared.joint at too; omega)))
    omega
  · exact fun ok i le => available _ _ _ _ (ok i le)

theorem next (q : Tape) (m : Move) :
    permitted q m ↔ q.zone q.depth ≠ m.1.1 ∧ fits q price 1 m.2 := by
  rw [D0.Meter.equivalence]
  refine and_congr_right fun _ => forall_congr' fun i => forall_congr' fun le => ?_
  rw [show q.depth+1-i = q.depth-i+1 by omega]

structure Same (q r : Tape) : Prop where
  depth : q.depth = r.depth
  name : q.zone q.depth = r.zone r.depth
  single : ∀ n b, fits q price n b ↔ fits r price n b
  both : ∀ n b, fits q D0.Shared.joint n b ↔ fits r D0.Shared.joint n b

theorem follow {q r : Tape} (same : Same q r) (m : Move) :
    Same (post q m) (post r m) := by
  refine ⟨congrArg Nat.succ same.depth,by simp [post,Tape.zone],?_,?_⟩
  · intro n b
    rw [after,after,same.single]
  · intro n b
    rw [after,after,same.both]

theorem lists {q r : Tape} (same : Same q r) (w : List Move) :
    (device.executable q w ↔ device.executable r w) ∧
    device.totalPrice q w = device.totalPrice r w ∧ Same (finish q w) (finish r w) := by
  induction w generalizing q r with
  | nil => exact ⟨Iff.rfl,rfl,same⟩
  | cons m w ih =>
    obtain ⟨ok,fee,done⟩ := ih (follow same m)
    have allow : permitted q m ↔ permitted r m := by rw [next,next,same.name,same.single]
    exact ⟨and_congr allow ok,congrArg (fun c : ℝ => (m.2:ℝ) + c) fee,done⟩

theorem bridge (h : Scale p r k) (s t : Zone) (i n : ℕ) :
    D0.Shared.joint s (i+n) ≤ D0.Shared.joint s i + 5 + D0.Shared.joint t n := by
  by_cases blank : i+n = 0
  · rw [blank]; simp [D0.Shared.joint]
  have lo (v : Zone) (j : ℕ) : (2*k)*j ≤ (D0.Shared.joint v j:ℝ)+32/11 := by
    by_cases eq : j=0
    · rw [eq,Nat.cast_zero,mul_zero]; positivity
    have enough : (price v j:ℝ)+price v j ≤ D0.Shared.joint v j := by
      exact_mod_cast D0.Shared.separate_le (v,v) j
    linarith [Work.margin h v (Nat.pos_of_ne_zero eq)]
  have high := D0.Shared.joint_rate h (Nat.pos_of_ne_zero blank) s
  rw [Nat.cast_add] at high
  have eq : (D0.Shared.joint s (i+n):ℝ) < D0.Shared.joint s i + 6 + (D0.Shared.joint t n:ℝ) :=
    by linarith [lo s i,lo t n]
  have lower : D0.Shared.joint s (i+n) < D0.Shared.joint s i + 6 + D0.Shared.joint t n :=
    by exact_mod_cast eq
  omega

#print axioms D0.Origin.SingleBill.after
#print axioms D0.Origin.SingleBill.endpoint
#print axioms D0.Origin.SingleBill.next
#print axioms D0.Origin.SingleBill.follow
#print axioms D0.Origin.SingleBill.lists
#print axioms D0.Origin.SingleBill.bridge
end D0.Origin.SingleBill
