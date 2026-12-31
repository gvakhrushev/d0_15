import TailBuild

/-!
A common optimality result for every positive terminal question
whose fresh component can be supplied in the proposed last zone.
No length bound on the interval or on the family of questions.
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
variable (fund : Funded y f)
include fund

theorem interval_cap (i : ℕ) (pos : 0 < d) (s : Zone) (n : ℕ) :
    askPrice fund i (d+n) ≤ askPrice fund i d + joint s n + 2 := by
  obtain ⟨t,le,eq⟩ := inherited_charge fund i (d+n)
  have cheap := inherited_bound fund le d
  have cap := two_more (y t).1 s (show 0 < i-t+d by omega) n
  unfold askPrice
  rw [← Nat.add_assoc] at eq
  omega

theorem end_possible (pos : 0 < d) (room : mayEnd (y (i+d)).1 ask) :
    fitsEnd fund i d ask (askPrice fund i d + 2) := by
  refine ⟨by omega,fun n c req => ?_⟩
  have a := interval_cap fund i pos (y (i+d)).1 n
  have b := room n c req
  omega

theorem can_pay_end (pos : 0 < d) (room : mayEnd (y (i+d)).1 ask) (b : ℕ) :
    fitsEnd fund i d ask b ↔
      ∃ w, device.executable ((account fund).here i ()) w ∧
        endGoal fund i d ask (finish ((account fund).here i ()) w) ∧
        device.totalPrice ((account fund).here i ()) w = (b:ℝ) := by
  refine ⟨fun can => ⟨_,realizes_end fund pos can room⟩,?_⟩
  rintro ⟨w,_,hit,pay⟩
  obtain ⟨a,can,eq⟩ := end_lower fund i d w hit
  rwa [← show a=b from by exact_mod_cast eq.symm.trans pay]

theorem first_end (pos : 0 < d) (room : mayEnd (y (i+d)).1 ask) :
    ∃ b, IsLeast {b | fitsEnd fund i d ask b} b ∧
      askPrice fund i d ≤ b ∧ b ≤ askPrice fund i d + 2 := by
  have ok : ∃ b, fitsEnd fund i d ask b := ⟨_,end_possible fund pos room⟩
  exact ⟨Nat.find ok,⟨Nat.find_spec ok,fun _ a => Nat.find_min' ok a⟩,
    (Nat.find_spec ok).1,Nat.find_min' ok (end_possible fund pos room)⟩

theorem end_minimum (pos : 0 < d) (room : mayEnd (y (i+d)).1 ask)
    (least : IsLeast {b | fitsEnd fund i d ask b} b) :
    ∃ e : ProspectiveExecution device, e.initial = (account fund).here i () ∧
      e.goal = endGoal fund i d ask ∧
      e.chosen = (account (end_funded fund i pos b)).prefixAt i d () ∧
      device.totalPrice e.initial e.chosen = (b:ℝ) := by
  have ready := realizes_end fund pos (b:=b) least.1 room
  refine ⟨⟨_,_,_,ready.1,ready.2.1,?_⟩,rfl,rfl,rfl,ready.2.2⟩
  intro w _ ok
  obtain ⟨c,low,amount⟩ := end_lower fund i d w ok
  exact ready.2.2.le.trans ((Nat.cast_le.mpr (least.2 low)).trans amount.ge)

#print axioms D0.Origin.Path.interval_cap
#print axioms D0.Origin.Path.end_possible
#print axioms D0.Origin.Path.can_pay_end
#print axioms D0.Origin.Path.first_end
#print axioms D0.Origin.Path.end_minimum
end D0.Origin.Path
