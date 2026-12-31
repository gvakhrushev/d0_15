import TailObservable

/-!
Two quoted orders ending at the same date. The (nonnegative)
difference between their complete bills measures the exact change
of the running maximum. The quantifier over continuations is explicit.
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

def closedBill (fund : Funded y f) (i d n : ℕ) :=
  f i + askPrice fund i (d+n)

def preservedLate (fund : Funded y f) (i d : ℕ) :=
  ∀ᶠ n in atTop, closedBill fund (i+d) 0 n = closedBill fund i d n

variable (h : Scale p r k) (fund : Funded y f)
include h fund

theorem closed_round (i d : ℕ) :
    Rounded (2*k) (band p r (y 0).1 + 2*k*(i+d:ℕ) + highMark p r k y f i)
      (closedBill fund i d) := by
  have same := D0.Far.normalized h (y 0).1 (y i).1
  intro ε pos
  filter_upwards [(tendsto_add_atTop_nat d).eventually (quote_band h fund i ε pos)] with n v
  rw [closedBill,Nat.cast_add]
  unfold askPrice
  rw [Nat.add_comm n d] at v
  unfold carryDue height twiceInfo band at v
  unfold band
  push_cast at v ⊢
  constructor <;> linarith [v.1,v.2]

theorem full_change (i d : ℕ) :
    Tendsto (mean (diff (closedBill fund (i+d) 0) (closedBill fund i d))) atTop
      (𝓝 (highMark p r k y f (i+d) - highMark p r k y f i)) := by
  have irr : Irrational (2*k) := by
    simpa using (irrational h).natCast_mul (m:=2) (by decide)
  have yes := difference irr (closed_round h fund (i+d) 0) (closed_round h fund i d)
  rwa [Nat.add_zero,add_sub_add_left_eq_sub] at yes

theorem same_late (i d : ℕ) (eq : highMark p r k y f (i+d) = highMark p r k y f i) :
    preservedLate fund i d := by
  obtain ⟨t,le,hit⟩ := highMark_hit (p:=p) (r:=r) (k:=k) (y:=y) (f:=f) i
  filter_upwards [winner h fund (show t ≤ i+d by omega) (hit.trans eq.symm),
    (tendsto_add_atTop_nat d).eventually (winner h fund le hit)] with n after before
  rw [Nat.add_comm n d] at before
  rw [closedBill,zero_add,closedBill,askPrice,askPrice,after,before]
  unfold postedBill
  rw [show i+d-t+n = i-t+(d+n) by omega]

theorem law_at_cut (i d : ℕ) :
    preservedLate fund i d ↔ highMark p r k y f (i+d) = highMark p r k y f i := by
  refine ⟨fun ok => ?_,same_late h fund i d⟩
  apply le_antisymm _ (highMark_mono (by omega))
  by_contra! lt
  let a := highMark p r k y f (i+d) - highMark p r k y f i
  have ap : 0 < a/2 := by unfold a; linarith
  have lim : Tendsto (mean (fun _ => (0:ℝ))) atTop (𝓝 0) := by
    unfold mean D0.Far.ledger
    simp
  have up : ∀ᶠ n in atTop, diff (closedBill fund (i+d) 0) (closedBill fund i d) n ≤ 0 :=
    ok.mono fun _ eq => by simp [diff,eq]
  have lower := (full_change h fund i d).eventually
    (lt_mem_nhds (show a/2 < highMark p r k y f (i+d) - highMark p r k y f i by
      unfold a; linarith))
  obtain ⟨_,left,right⟩ := (lower.and (below up lim ap)).exists
  exact (not_lt_of_ge right.le) left

#print axioms D0.Origin.Path.closed_round
#print axioms D0.Origin.Path.full_change
#print axioms D0.Origin.Path.same_late
#print axioms D0.Origin.Path.law_at_cut
end D0.Origin.Path
