import SharedLaw

/-!
Application to Meter.device. The state, action, posted tick and
ordinary transition permission are unchanged. The terminal question
now asks about either of two independently variable orders at each
old cut. The two paid startup ticks occur only once.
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

def answered (s : Zone) (n before after : ℕ) :=
  ∃ R : Ticket (Orders n s ⊕ Orders n s),
    R.covers (D0.Shared.question (s,s) n) ∧ before + R.work ≤ after+2

def goal (q : Tape) (n : ℕ) (r : Tape) :=
  r.depth = q.depth+n ∧ ∀ t ≤ r.depth, answered (r.zone t) (r.depth-t) (r.balance t) r.now

theorem available (s : Zone) (n before after : ℕ)
    (pays : before+D0.Shared.joint s n ≤ after) : answered s n before after := by
  obtain ⟨R,cap,all⟩ := (D0.Shared.packing (s,s) n (D0.Shared.joint s n + 2)).mpr
    (D0.Shared.covers _ _)
  exact ⟨R,all,by omega⟩

theorem shared (h : Scale p r k) (u : ℕ) (v : Ω) (j : ℕ) :
    ∀ i ≤ j, Pulse.total a (2*k) u v i + D0.Shared.joint (a.v v i).1 (j-i) ≤
      Pulse.total a (2*k) u v j := by
  intro i le
  rcases le.eq_or_lt with eq|lt
  · simp [eq,D0.Shared.joint]
  have pos := D0.Bias.strict h
  have due := D0.Shared.joint_rate h (show 0 < j-i by omega) (a.v v i).1
  rw [Nat.cast_sub lt.le] at due
  have start := Nat.floor_le (show 0 ≤ a.phase v + (2*k)*i by have := a.nonneg v; positivity)
  have enough : ⌊a.phase v+(2*k)*i⌋₊ + D0.Shared.joint (a.v v i).1 (j-i) ≤
      ⌊a.phase v+(2*k)*j⌋₊ := by
    apply Nat.le_floor
    push_cast
    linarith
  have more := Nat.mul_le_mul_left u (Pulse.grows a v lt.le)
  unfold Pulse.total
  omega

theorem basic (h : Scale p r k) (u : ℕ) (v : Ω) (j : ℕ) :
    Solvent (Pulse.total a (2*k) u v) (fun i => (a.v v i).1) j := by
  intro i le
  have budget := shared a h u v j i le
  have tests := D0.Shared.separate_le ((a.v v i).1,(a.v v i).1) (j-i)
  exact le_trans (Nat.add_le_add_left ((Nat.le_add_right _ _).trans tests) _) budget

def run (h : Scale p r k) (u : ℕ) : Run device Ω where
  goal := goal
  here i v := Pulse.state a (2*k) u v i
  step i v := [Pulse.move a (2*k) u v i]
  live i v := ⟨Pulse.live_from a u v i (basic a h u v (i+1)),trivial⟩
  endAt i v := Pulse.arrived_from a u v i (basic a h u v (i+1))
  blank i v := by
    refine ⟨rfl,fun t le => available _ _ _ _ ?_⟩
    change t ≤ i at le
    simpa only [Pulse.state,D0.Stationary.tape,Tape.zone,Tape.now,min_self,min_eq_left le]
      using shared a h u v i t le
  carry i v n t hit := by
    refine ⟨?_,hit.2⟩
    have a : t.depth = i+1+n := hit.1
    change t.depth = i+(n+1)
    omega
  clock _ _ w _ := Pulse.integer _ w

theorem from_goal (s : Run device Ω) (fixed : s.goal = goal) : retest s := by
  intro i n v
  let q : Tape := s.here i v
  refine ⟨(q.zone q.depth,q.zone q.depth),?_⟩
  rintro _ ⟨w,_,win,rfl⟩
  rw [fixed] at win
  change goal q n (finish q w) at win
  have old := D0.Meter.old q w (t:=q.depth) le_rfl
  have done := win.2 q.depth (by rw [win.1]; omega)
  rw [old.1,old.2,win.1,Nat.add_sub_cancel_left] at done
  obtain ⟨R,all,cost⟩ := done
  have high : (q.now:ℝ)+R.work ≤ (finish q w).now+(2:ℝ) := by exact_mod_cast cost
  refine ⟨R,all,?_⟩
  change (R.work:ℝ) ≤ device.totalPrice q w + 2
  linarith [D0.Meter.ledger q w]

theorem checked (h : Scale p r k) (u : ℕ) : retest (run a h u) :=
  from_goal _ rfl

theorem spent (h : Scale p r k) (u : ℕ) (v : Ω) (n : ℕ) :
    (run a h u).priceAt v 0 n = Pulse.total a (2*k) u v n := by
  let f := run a h u
  have eq := D0.Meter.ledger (f.here 0 v) (f.prefixAt 0 n v)
  rw [finish,(f.observed 0 n v).2.1,zero_add] at eq
  change ((Pulse.state a (2*k) u v n).now:ℝ) =
    ((Pulse.state a (2*k) u v 0).now:ℝ) + f.priceAt v 0 n at eq
  simpa only [Pulse.state,Tape.now,D0.Stationary.tape,min_self,
    Pulse.zero,Nat.cast_zero,zero_add] using eq.symm

#print axioms D0.Origin.SingleBill.available
#print axioms D0.Origin.SingleBill.shared
#print axioms D0.Origin.SingleBill.basic
#print axioms D0.Origin.SingleBill.from_goal
#print axioms D0.Origin.SingleBill.checked
#print axioms D0.Origin.SingleBill.spent
end D0.Origin.SingleBill
