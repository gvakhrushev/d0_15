import PooledLaw
import Ports

/-!
One actual list of actions, one price and a single two-tick allowance.
The late observer asks about just one side, chosen after the joint
record is made. No sum or decomposition of the price is an input.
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
open D0.JointTest D0.Spot

def retest (x : Run D Ω) :=
  ∀ i n v, ∃ t : D0.Shared.Cell, ∀ b, makes x v i n b →
    ∃ R : Ticket (Orders n t.1 ⊕ Orders n t.2),
      R.covers (D0.Shared.question t n) ∧ (R.work:ℝ) ≤ b+2

theorem replay (old : retest x) : x.Replay := by
  intro i n v
  obtain ⟨t,ok⟩ := old i n v
  refine ⟨t.1,?_⟩
  intro w go win
  obtain ⟨R,covers,cost⟩ := ok _ ⟨w,go,win,rfl⟩
  have size := (D0.Shared.packing t n R.work).mp ⟨R,le_rfl,covers⟩
  have one : entries n t.1 ≤ Nat.fib (R.work+1) :=
    (Nat.le_mul_of_pos_right _ (D0.ScenePrice.nonempty n t.2)).trans size
  let f := fun j (q : Fin (entries n t.1)) => j = q.val
  obtain ⟨B,le,all⟩ := full_tree R.work f
  refine ⟨B,?_,(Nat.cast_le.mpr le).trans cost⟩
  intro u
  refine ⟨_,all u.val (u.isLt.trans_le one),?_⟩
  intro q
  exact Fin.ext_iff.symm

theorem quoted (old : retest x) (v : Ω) (i n : ℕ) :
    ∃ t, D0.Shared.fee t n ≤ x.quote i n v := by
  obtain ⟨t,ok⟩ := old i n v
  obtain ⟨R,covers,cost⟩ := ok _ (Competition.quoted x v i n)
  have size := (D0.Shared.packing t n R.work).mp ⟨R,le_rfl,covers⟩
  have limit : R.work ≤ x.quote i n v + 2 := by exact_mod_cast cost
  exact ⟨t,D0.Shared.at_most (size.trans (Nat.fib_mono (by omega)))⟩

theorem low (h : Scale p r k) (old : retest x) (v : Ω) (i n : ℕ) :
    (2*k)*n < (x.quote i n v:ℝ) + 32/11 := by
  by_cases pos : 0 < n
  · obtain ⟨t,cheap⟩ := quoted old v i n
    have a : (price t.1 n:ℝ)+price t.2 n ≤ x.quote i n v := by
      exact_mod_cast (D0.Shared.separate_le t n).trans cheap
    linarith [Work.margin h t.1 pos,Work.margin h t.2 pos]
  · have zero : n=0 := by omega
    rw [zero,Nat.cast_zero,mul_zero]
    positivity

theorem payment (h : Scale p r k) (old : retest x) (v : Ω) (i n : ℕ) :
    (2*k)*n < x.priceAt v i n + 32/11 :=
  (low h old v i n).trans_le (by linarith [x.covers v i n])

/-- Gross amount available for the single comparison, before rounding
down to whole pairs. There is exactly one opening subtraction. -/
def room (x : Run D Ω) (N w : ℕ) (v : Ω) (i : ℕ) :=
  x.priceAt v 0 (N*(i+2))-((D0.Shared.joint .a N:ℝ)-2)-2*w*(i+1:ℕ)

theorem transfer (h : Scale p r k) (old : retest x)
    (hd : 0 < d) (fit : Calendar.fitsAt N w d) (v : Ω) (i : ℕ) :
    let K := Calendar.width d
    let j := Calendar.frame N K i
    x.priceAt v 0 (K*(i+1)) + 16/55 + 2*((i+1:ℕ):ℝ) <
      room x N w v j - 1 + 2*(Batch.saved (Calendar.keep N K) (i+1):ℝ) := by
  intro K j
  let G := N*(j+1)-K*(i+1)
  have lim := Calendar.afford fit hd
  have pending : K*(i+1) ≤ N*(j+1) := (Calendar.dates i (Calendar.width_pos hd) lim.1).1
  have split : N*(j+2) = K*(i+1)+(N+G) := by
    unfold G
    rw [show N*(j+2)=N*(j+1)+N by ring]
    omega
  have extra := payment h old v (K*(i+1)) (N+G)
  rw [Nat.cast_add] at extra
  have fee : (w:ℝ)*(j+1:ℕ)+(i+1:ℕ)+2 ≤
      (G:ℝ)+(Batch.saved (Calendar.keep N K) (i+1):ℝ) := by
    exact_mod_cast Calendar.cash fit (Calendar.width_pos hd) i
  have outer := D0.Shared.joint_rate h (show 0 < N by omega) Zone.a
  have pad : 2*(G:ℝ) ≤ 2*k*G :=
    mul_le_mul_of_nonneg_right (by linarith [(D0.Far.bounds h).1]) (Nat.cast_nonneg _)
  unfold room
  rw [split,x.chain,zero_add]
  linarith

#print axioms D0.Origin.SingleBill.replay
#print axioms D0.Origin.SingleBill.quoted
#print axioms D0.Origin.SingleBill.low
#print axioms D0.Origin.SingleBill.payment
#print axioms D0.Origin.SingleBill.transfer
end D0.Origin.SingleBill
