import WindowGate

/-!
One earlier test and at most one following observation. Neither
terminal time nor an equality of final states is imposed on rivals.
The later service at the observed price is needed only if the raw
stopping bound at the originally requested time is not already sharp.
-/
noncomputable section
namespace D0.Spot
open D0.ScenePrice D0.Stationary D0.JointTest
open D0.Foundation.EndogenousActionQuantum

variable {D : ProspectiveDynamics} {s : D.State} {goal finish : D.State → Prop}

/-- The actual observations and the independently available service.
The before/quote experiment must use the same k-prefix, with the two
depths of the main run inheriting the indicated charge readings. -/
structure TwoStops (D : ProspectiveDynamics) (s : D.State)
    (g h : D.State → Prop) (m n count next : ℕ) where
  main : List D.Action
  more : List D.Action
  live : D.executable s main
  first : g (D.run s main)
  live_more : D.executable (D.run s main) more
  second : h (D.run (D.run s main) more)
  stop : Audited D s g count
  long : Audited D s h next
  prior : ℝ
  quote : ℝ
  base : ℕ
  warm : ℕ
  prepCount : ℕ
  prep : Receipt prepCount (prior+quote)
  lacks : Nat.fib (base+warm+2)<prepCount
  offer : quote ≤ base
  timed : prior + D.totalPrice s main ≤ (warm : ℝ)+m
  timed_next : prior + D.totalPrice s (main++more) ≤ (warm : ℝ)+n

variable {m n pop next : ℕ} (x : TwoStops D s goal finish m n pop next)

def canFollow : Prop :=
  ∀ w, D.executable s w → goal (D.run s w) →
    ∃ r, D.executable (D.run s w) r ∧ finish (D.run (D.run s w) r) ∧
      D.totalPrice (D.run s w) r ≤ D.totalPrice (D.run s x.main) x.more

theorem caps :
    D.totalPrice s x.main ≤ (m:ℝ) ∧ D.totalPrice s (x.main++x.more) ≤ (n:ℝ) := by
  have a := excludes x.lacks x.prep
  push_cast at a
  constructor <;> linarith [x.offer,x.timed,x.timed_next]

def apply_observations {a b t : ℕ}
    (h : Nat.fib (a+2) < pop) (i : Nat.fib (b+2) < next)
    (joint : a < m → n ≤ m+t ∧ m+t ≤ b)
    (retain : a < m → canFollow x) :
    ProspectiveExecution D :=
  original h i joint x.stop x.long x.main x.more x.live x.first
    (caps x).1 (caps x).2 retain

/-- Every cheaper raw ending must fail the one specific follow-up,
without assuming such a service obligation was part of the goal. -/
theorem loses_one {a b t : ℕ}
    (h : Nat.fib (a+2) < pop) (i : Nat.fib (b+2) < next)
    (joint : a < m → n ≤ m+t ∧ m+t ≤ b)
    (w : List D.Action) (live : D.executable s w) (ok : goal (D.run s w))
    (cheap : D.totalPrice s w < D.totalPrice s x.main) :
    ∀ r, D.executable (D.run s w) r → finish (D.run (D.run s w) r) →
      D.totalPrice (D.run s x.main) x.more < D.totalPrice (D.run s w) r :=
  alternative h i joint x.stop x.long x.main x.more (caps x).1 (caps x).2 w live ok cheap

variable {p r k : ℝ} {d : ℕ} (scale : Scale p r k)

include scale in
theorem deadline {a b t : ℕ} {y : ℝ}
    (low : p^n ≤ y) (short : a < m → y < p^(m+t+1) ∧ m+t ≤ b) :
    a < m → n ≤ m+t ∧ m+t ≤ b := by
  intro small
  have h := short small
  refine ⟨?_,h.2⟩
  by_contra! large
  have pay := pow_le_pow_right₀ (by linarith [scale.lo] : 1 ≤ p)
    (show m+t+1 ≤ n by omega)
  exact h.1.not_ge (pay.trans low)

/-- No input asserting a minimum or fixing a probability. The two
integer clock readings need only lie below the indicated powers. -/
def line (hd : 0 < d) (hm : 6 ≤ m)
    (lo : p^m ≤ r^d) (endRate : p^n ≤ r^(d+1))
    (data : TwoStops D s goal finish m n (entries d .a) (entries (d+1) .a))
    (retained : price .a d < m → canFollow data) :
    ProspectiveExecution D :=
  apply_observations data (edge .a hd) (edge .a (Nat.succ_pos d))
    (deadline scale endRate (single scale hd hm lo)) retained

def shared_channel (hd : 0 < d) (hm : 6 ≤ m)
    (lo : p^m ≤ (r^d)^2) (endRate : p^n ≤ (r^(d+1))^2)
    (data : TwoStops D s goal finish m n
      (D0.Shared.mass (.a,.a) d) (D0.Shared.mass (.a,.a) (d+1)))
    (retained : D0.Shared.joint .a d < m → canFollow data) :
    ProspectiveExecution D :=
  apply_observations data (D0.Shared.shortage hd (.a,.a))
    (D0.Shared.shortage (Nat.succ_pos d) (.a,.a))
    (deadline scale endRate (pair scale hd hm lo)) retained

#print axioms caps
#print axioms loses_one
#print axioms deadline
#print axioms line
#print axioms shared_channel
end D0.Spot
