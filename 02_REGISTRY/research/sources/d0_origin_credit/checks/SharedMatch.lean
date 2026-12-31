import SharedFuture

/-!
At any cut compare every continuation, without resetting any entry.
An old cut before a change of the counter cannot impose a stronger
remaining constraint. The entire past tape is retained.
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

theorem common (h : Scale p r k) (R : Zone → ℕ → ℕ)
    (smaller : ∀ s n, R s n ≤ D0.Shared.joint s n)
    (join : ∀ s t i n, R s (i+n) ≤ R s i + 5 + R t n)
    (v : Ω) (j n b : ℕ) :
    fits (Pulse.state a (2*k) 6 v j) R n b ↔ fits (Pulse.state a (2*k) 5 v j) R n b := by
  have local_test (u) :
      fits (Pulse.state a (2*k) u v j) R n b ↔
      ∀ i ≤ j, Pulse.total a (2*k) u v i + R (a.v v i).1 (j-i+n) ≤ Pulse.total a (2*k) u v j+b := by
    unfold fits
    apply forall_congr'
    intro i
    apply forall_congr'
    intro le
    change i ≤ j at le
    simp only [Pulse.state,D0.Stationary.tape,Tape.zone,Tape.now,min_eq_left le,min_self]
  rw [local_test,local_test]
  constructor
  · intro paid i le
    have before := paid i le
    have base := shared a h 0 v j i le
    have extra := Pulse.grows a v le
    rcases extra.eq_or_lt with eq|less
    · unfold Pulse.total at before ⊢; omega
    have now := paid j le_rfl
    rw [Nat.sub_self,zero_add] at now
    have use := join (a.v v i).1 (a.v v j).1 (j-i) n
    have bound := smaller (a.v v i).1 (j-i)
    unfold Pulse.total at base ⊢
    omega
  · intro paid i le
    have before := paid i le
    have more := Pulse.grows a v le
    unfold Pulse.total at before ⊢
    omega

theorem same (h : Scale p r k) (v : Ω) (j : ℕ) :
    Same ((run a h 6).here j v) ((run a h 5).here j v) := by
  refine ⟨rfl,rfl,?_,common a h D0.Shared.joint (fun _ _ => le_rfl) (bridge h) v j⟩
  apply common a h price _ _ v j
  · intro s n
    exact (Nat.le_add_right _ _).trans (D0.Shared.separate_le (s,s) n)
  · intro s t i n
    have hi := Pulse.bridge h s t i n
    omega

theorem same_future (h : Scale p r k) (v : Ω) (j : ℕ) (actions : List Move) (n : ℕ) :
    let start := (run a h 6).here j v
    let other := (run a h 5).here j v
    (device.executable start actions ↔ device.executable other actions) ∧
    device.totalPrice start actions = device.totalPrice other actions ∧
    ((run a h 6).goal start n (device.run start actions) ↔
      (run a h 5).goal other n (device.run other actions)) := by
  intro start other
  have heads := same a h v j
  obtain ⟨ok,pay,suffix⟩ := lists heads actions
  refine ⟨ok,pay,?_⟩
  change goal start n (finish start actions) ↔ goal other n (finish other actions)
  unfold start other
  rw [endpoint,endpoint,heads.depth,suffix.depth,suffix.both]

theorem less (h : Scale p r k) (v : Ω) (n : ℕ) :
    (run a h 6).priceAt v 0 (B*n) = (run a h 5).priceAt v 0 (B*n) + n := by
  rw [spent,spent,Pulse.total,Pulse.total,Pulse.many]
  push_cast
  ring

#print axioms D0.Origin.SingleBill.common
#print axioms D0.Origin.SingleBill.same
#print axioms D0.Origin.SingleBill.same_future
#print axioms D0.Origin.SingleBill.less
end D0.Origin.SingleBill
