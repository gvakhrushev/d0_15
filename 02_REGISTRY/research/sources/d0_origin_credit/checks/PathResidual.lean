import PathMeter

/-!
After any given physical preparation all old deadlines have a single
simultaneous cheapest continuation. The previous charge and all past
names are retained. No minimization hypothesis on the given run.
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

open D0.Meter D0.Origin.SingleBill

variable {y : ℕ → Vertex} {f g : ℕ → ℕ}


/-- A proposed way to continue the old physical account. No new reserve.
At a future date take the largest payment still demanded by any old cut. -/
def dueAt (y : ℕ → Vertex) (f : ℕ → ℕ) (i j : ℕ) :=
  if j ≤ i then f j else D0.Shared.total f (pairOf y) i (j-i)

theorem past (y : ℕ → Vertex) (f : ℕ → ℕ) (i : ℕ) :
    ∀ t ≤ i, f t = dueAt y f i t := fun _ le => (if_pos le).symm

variable (fund : Funded y f)
include fund

theorem future (i n : ℕ) : dueAt y f i (i+n) = D0.Shared.total f (pairOf y) i n := by
  by_cases zero : n=0
  · subst n
    rw [Nat.add_zero,← past _ _ _ _ le_rfl,← D0.Shared.add_once,
      D0.Shared.starts _ _ _ (fund.old i),Nat.add_zero]
  rw [dueAt,if_neg (by omega),Nat.add_sub_cancel_left]

theorem continues (i : ℕ) : Funded y (dueAt y f i) := by
  refine ⟨fund.edge,(past y f i 0 (Nat.zero_le i)).symm.trans fund.zero,?_⟩
  intro j t earlier
  by_cases before : j ≤ i
  · rw [← past _ _ _ _ before,← past _ _ _ _ (earlier.trans before)]
    exact fund.old j t earlier
  obtain ⟨n,rfl⟩ := Nat.exists_eq_add_of_le (show i ≤ j by omega)
  rw [future fund]
  by_cases initial : t ≤ i
  · rw [← past _ _ _ _ initial,show i+n-t = i-t+n by omega]
    exact D0.Shared.posted _ _ _ initial n
  obtain ⟨m,rfl⟩ := Nat.exists_eq_add_of_le (show i ≤ t by omega)
  rw [future fund,Nat.add_sub_add_left]
  have use := D0.Shared.later f (pairOf y) i (show 0 < m by omega) (n-m) (pairOf y (i+m))
  rw [Nat.add_sub_of_le (show m ≤ n by omega)] at use
  have left := D0.Shared.add_once f (pairOf y) i m
  have right := D0.Shared.add_once f (pairOf y) i n
  omega

theorem demanded (i n : ℕ) {a : ℝ} (ok : makes (account fund) () i n a) :
    (dueAt y f i (i+n):ℝ) ≤ f i + a := by
  obtain ⟨w,_,win,rfl⟩ := ok
  let q := D0.Stationary.tape f y i
  change SingleBill.goal q n (finish q w) at win
  obtain ⟨depth,tests⟩ := (SingleBill.endpoint _ _ _).mp win
  change (finish q w).depth=i+n at depth
  obtain ⟨t,le,eq⟩ := D0.Shared.tight f (pairOf y) i n
  have paid := tests t (by omega)
  have kept := D0.Meter.old q w (t:=t) le
  rw [kept.1,kept.2,depth,Nat.add_zero,Nat.add_zero,show i+n-t=i-t+n by omega] at paid
  have bound : f t + D0.Shared.fee (pairOf y t) (i-t+n) ≤ (finish q w).now := by
    simpa only [q,D0.Stationary.tape,Tape.zone,min_eq_left le,pairOf,D0.Shared.joint] using paid
  rw [future fund,eq]
  have start : q.now = f i := by simp [q,Tape.now,D0.Stationary.tape]
  change _ ≤ (f i:ℝ)+device.totalPrice q w
  rw [← start,← D0.Meter.ledger]
  exact_mod_cast bound

theorem bill_at (i n : ℕ) :
    ((account fund).quote i n ():ℝ) = (dueAt y f i (i+n):ℝ)-f i := by
  apply le_antisymm
  · have can := least (switch fund (continues fund i) (past y f i) n)
    rwa [← past y f i i le_rfl] at can
  linarith [demanded fund i n (quoted (account fund) () i n)]

theorem never_more (i j : ℕ) : dueAt y f i j ≤ f j := by
  rcases le_total j i with le|le
  · rw [← past y f i j le]
  obtain ⟨n,rfl⟩ := Nat.exists_eq_add_of_le le
  have less := demanded fund i n (paid (account fund) () i n)
  rw [amount] at less
  exact_mod_cast (show (dueAt y f i (i+n):ℝ) ≤ (f (i+n):ℝ) by linarith)

#print axioms D0.Origin.Path.past
#print axioms D0.Origin.Path.future
#print axioms D0.Origin.Path.continues
#print axioms D0.Origin.Path.demanded
#print axioms D0.Origin.Path.bill_at
#print axioms D0.Origin.Path.never_more
end D0.Origin.Path
