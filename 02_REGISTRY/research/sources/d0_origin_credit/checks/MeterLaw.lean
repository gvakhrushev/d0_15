import WarmExample

/-!
An exact equivalence test on the actual #708 meter. The observer
can specify any later action list and any budget. The paid past is
retained and the absolute sums themselves remain readable.
-/
noncomputable section
namespace D0.Origin.MeterLaw
open D0.ScenePrice D0.Meter D0.Foundation.EndogenousActionQuantum

/-- The old permission expressed at a single step, without a selector. -/
theorem next_test (q : Tape) (m : Move) :
    permitted q m ↔ q.zone q.depth ≠ m.1.1 ∧ target q 1 ≤ q.now + m.2 := by
  rw [equivalence]
  apply and_congr_right
  intro _
  constructor
  · intro all
    obtain ⟨t,ht,e⟩ := witness q.balance q.zone q.depth 1
    unfold target
    rw [e,show q.depth-t+1 = q.depth+1-t by omega]
    exact all t ht
  · intro ok t ht
    rw [show q.depth+1-t = q.depth-t+1 by omega]
    exact (from_cut q.balance q.zone q.depth ht 1).trans ok

theorem update (q : Tape) (m : Move) (n : ℕ) :
    target (post q m) n = max (target q (1+n)) (q.now + m.2 + price m.1.1 n) := by
  have head : (post q m).zone (post q m).depth = m.1.1 := by simp [post,Tape.zone]
  have prior (t : ℕ) (ht : t ≤ q.depth) :
      (post q m).balance t + price ((post q m).zone t) ((post q m).depth-t+n) =
        q.balance t + price (q.zone t) (q.depth-t+(1+n)) := by
    simp only [post,Tape.zone,if_pos ht,show q.depth+1-t+n = q.depth-t+(1+n) by omega]
  apply le_antisymm
  · obtain ⟨t,ht,e⟩ := witness (post q m).balance (post q m).zone (post q m).depth n
    unfold target
    rw [e]
    rcases ht.eq_or_lt with rfl|lt
    · apply le_max_of_le_right
      rw [Nat.sub_self,zero_add,head]
      exact le_of_eq (congrArg (fun a => a+price m.1.1 n) (post_now q m))
    · have old : t ≤ q.depth := Nat.le_of_lt_succ lt
      rw [prior t old]
      exact le_max_of_le_left (from_cut _ _ _ old _)
  · apply max_le
    · obtain ⟨t,ht,e⟩ := witness q.balance q.zone q.depth (1+n)
      unfold target
      rw [e,← prior t ht]
      exact from_cut _ _ _ (Nat.le_succ_of_le ht) _
    · have a := from_cut (post q m).balance (post q m).zone (post q m).depth (le_refl _) n
      rw [Nat.sub_self,zero_add,head] at a
      rw [← post_now]
      exact a

/-- K fewer ticks have been paid, with *all* named vertices unchanged.
No identification of the two physical clocks is made. -/
structure Match (q r : Tape) (K : ℕ) : Prop where
  depth : q.depth = r.depth
  record : ∀ i, q.point i = r.point i
  paid : q.now = r.now + K
  holds : ∀ n, target q n = target r n + K

variable {q r : Tape} {K : ℕ} (e : Match q r K)
include e

theorem residual (n : ℕ) : later q n = later r n := by
  have a := settle q n
  rw [e.holds,e.paid] at a
  have b := settle r n
  omega

theorem allowed (m : Move) : permitted q m ↔ permitted r m := by
  rw [next_test,next_test,Tape.zone,Tape.zone,e.depth,e.record,e.holds,e.paid]
  exact and_congr_right fun _ => by omega

theorem extend (m : Move) : Match (post q m) (post r m) K := by
  constructor
  · simp [post,e.depth]
  · intro i; simp only [post,e.depth,e.record]
  · rw [post_now,post_now,e.paid]; omega
  · intro n
    rw [update,update,e.holds,e.paid]
    omega

theorem all_lists (w : List Move) :
    (device.executable q w ↔ device.executable r w) ∧
    device.totalPrice q w = device.totalPrice r w ∧ Match (finish q w) (finish r w) K := by
  induction w generalizing q r with
  | nil => exact ⟨Iff.rfl,rfl,e⟩
  | cons a w ih =>
    obtain ⟨ok,price,endAt⟩ := ih (extend e a)
    exact ⟨and_congr (allowed e a) ok,congrArg (fun f : ℝ => (a.2:ℝ) + f) price,endAt⟩

theorem menu (start : Tape) (d : ℕ) (R : Menu) :
    service start d R q ↔ service start d R r := by
  unfold service
  rw [e.depth]
  refine and_congr_right fun _ => forall_congr' fun n =>
    forall_congr' fun b => forall_congr' fun _ => exists_congr fun w => ?_
  obtain ⟨ok,pay,same⟩ := all_lists e w
  rw [ok,pay,same.depth]

#print axioms D0.Origin.MeterLaw.next_test
#print axioms D0.Origin.MeterLaw.update
#print axioms D0.Origin.MeterLaw.residual
#print axioms D0.Origin.MeterLaw.allowed
#print axioms D0.Origin.MeterLaw.extend
#print axioms D0.Origin.MeterLaw.all_lists
#print axioms D0.Origin.MeterLaw.menu
end D0.Origin.MeterLaw
