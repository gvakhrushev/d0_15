import LateCuts

/-!
Whole ticks which remain saved at *every* sufficiently late old deadline.
The initial and residual quotes need not be measurable or stationary.
-/
noncomputable section
namespace D0.Origin.Work
open D0.Stationary D0.ScenePrice D0.Spot D0.Far D0.Bias
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Classical

variable {D : ProspectiveDynamics} {Ω : Type} {s : Run D Ω} {x : Ω}
  {p r k : ℝ} {Y : Ω → Ω}

/-- Lift the previous count bound to every length. -/
theorem lower_nat {i n : ℕ} (z : Zone) (short : Nat.fib (i+2) < entries n z) :
    i ≤ price z n := by
  by_contra! small
  exact short.not_ge ((fits z n).trans (Nat.fib_mono (by omega)))

theorem margin (h : Scale p r k) (z : Zone) {n : ℕ} (pos : 0 < n) :
    k*n < (price z n : ℝ) + 16/11 := by
  have b := D0.Far.bounds h
  by_cases far : 5 ≤ n
  · have hi : (5:ℝ) ≤ (n:ℝ) := by exact_mod_cast far
    have large : (10:ℝ) ≤ (price z n:ℝ)+1 := by
      nlinarith [(strict_gap h z n pos).2,b.1]
    have m : 10 ≤ price z n + 1 := by exact_mod_cast large
    by_contra! bad
    have short := D0.Far.heavy h z far m (by push_cast; linarith)
    exact short.not_ge (fits z n)
  have cases : n=1 ∨ n=2 ∨ n=3 ∨ n=4 := by omega
  rcases cases with rfl|rfl|rfl|rfl
  · have f : (5:ℝ) ≤ price z 1 := by exact_mod_cast five z (by decide : 0 < 1)
    push_cast; linarith [b.2]
  · have f : (12:ℝ) ≤ price z 2 := by
      exact_mod_cast lower_nat (i:=12) (n:=2) z (by cases z <;> decide)
    push_cast; linarith [b.2]
  · have f : (18:ℝ) ≤ price z 3 := by
      exact_mod_cast lower_nat (i:=18) (n:=3) z (by cases z <;> decide)
    push_cast; linarith [b.2]
  · have f : (25:ℝ) ≤ price z 4 := by
      exact_mod_cast lower_nat (i:=25) (n:=4) z (by cases z <;> decide)
    push_cast; linarith [b.2]

theorem quoted_margin (h : Scale p r k) (replay : s.Replay) (i : ℕ)
    {n : ℕ} (pos : 0 < n) (x : Ω) : k*n < (s.quote i n x:ℝ) + 16/11 := by
  obtain ⟨z,pass⟩ := s.billTest replay i n x
  linarith [excludes (edge z pos) pass,margin h z pos]

def Clock (s : Run D Ω) (k : ℝ) (Y : Ω → Ω) (x : Ω) :=
  ∀ i n, s.priceAt x i n = k*n + carry s k (Y^[i+n] x) - carry s k (Y^[i] x)

/-- A future integer difference, defined without a terminal horizon. -/
def Keeps (s : Run D Ω) (x : Ω) (i t : ℕ) :=
  ∀ᶠ n : ℕ in atTop, (s.quote i n x:ℝ) + t ≤ s.priceAt x i n

def left (s : Run D Ω) (x : Ω) (i : ℕ) : ℕ := if Keeps s x i 1 then 1 else 0

theorem at_most (s : Run D Ω) (x : Ω) (i : ℕ) : left s x i ≤ 1 := by
  unfold left; split <;> omega

theorem balance (s : Run D Ω) (x : Ω) (i : ℕ) : Keeps s x i (left s x i) := by
  unfold left
  split
  · assumption
  · exact Eventually.of_forall fun n => by simpa using s.covers x i n

variable [MeasurableSpace Ω] {μ : Measure Ω}
  (h : Scale p r k) (v : Signal s Y μ) (clock : Clock s k Y x)
include v clock

/-- A consequence of the supremum on every shifted orbit.
No distribution or recurrence of the unobserved offers. -/
theorem low_again (m : ℕ) {ε : ℝ} (pos : 0 < ε) :
    ∃ n : ℕ, m ≤ n ∧ carry s k (Y^[n] x) < ε := by
  by_contra! bad
  have no : carry s k (Y^[m] x) ≤ carry s k (Y^[m] x) - ε := by
    apply ciSup_le
    intro n
    rw [v.later,clock]
    linarith [bad (m+n) (by omega)]
  linarith

include h

omit clock in
theorem reserve_cap (y : Ω) : carry s k y ≤ 16/11 := by
  apply ciSup_le
  intro n
  by_cases stop : n = 0
  · subst n; norm_num [Run.priceAt,s.sum]
  linarith [s.covers y 0 n,quoted_margin h v.tests 0 (Nat.pos_of_ne_zero stop) y]

/-- This is a bound on actual spending, not the tariff of a plan. -/
theorem seven (i : ℕ) : s.spent i x ≤ 7 := by
  have a := clock i 1
  rw [D0.Bias.first,Nat.cast_one,mul_one] at a
  have lt : (s.spent i x:ℝ) < 8 := by
    linarith [reserve_cap h v (Y^[i+1] x),(v.band h (Y^[i] x)).1,(D0.Far.bounds h).2]
  exact Nat.le_of_lt_succ (by exact_mod_cast lt : s.spent i x < 8)

theorem bound (i : ℕ) {t : ℕ} (gain : Keeps s x i t) :
    (t:ℝ) + carry s k (Y^[i] x) ≤ 16/11 := by
  obtain ⟨N,enough⟩ := eventually_atTop.1 gain
  by_contra! large
  obtain ⟨j,late,small⟩ := low_again v clock (i+N+1) (sub_pos.mpr large)
  obtain ⟨n,rfl⟩ := Nat.exists_eq_add_of_le (show i ≤ j by omega)
  have a := enough n (by omega)
  rw [clock] at a
  linarith [quoted_margin h v.tests i (show 0 < n by omega) x]

theorem maximal (i : ℕ) {t : ℕ} (gain : Keeps s x i t) : t ≤ left s x i := by
  have lt : (t:ℝ) < 2 := by linarith [bound h v clock i gain,(v.band h (Y^[i] x)).1]
  have tiny : t < 2 := by exact_mod_cast lt
  rcases (show t = 0 ∨ t = 1 by omega) with rfl|rfl
  · exact Nat.zero_le _
  · simp [left,gain]

theorem drops (i d : ℕ) : left s x (i+d) ≤ left s x i := by
  apply maximal h v clock
  obtain ⟨N,a⟩ := eventually_atTop.1 (balance s x (i+d))
  apply eventually_atTop.2
  refine ⟨d+N,fun n hn => ?_⟩
  obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le (show d ≤ n by omega)
  rw [s.chain]
  linarith only [LateCuts.splice (s:=s) (x:=x) i d j,a j (by omega)]

theorem clears : ∃ a : ℕ, ∀ i, a ≤ i → left s x i = 0 := by
  have hi (n : ℕ) : s.priceAt x 0 n ≤ k*n+2 := by
    rw [clock]
    linarith [(v.band h (Y^[0+n] x)).2,(v.band h (Y^[0] x)).1]
  obtain ⟨a,top⟩ := s.crest x 0 2 hi
  suffices e : left s x a = 0 by
    refine ⟨a,fun i ai => ?_⟩
    obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le ai
    exact Nat.eq_zero_of_le_zero ((drops h v clock a d).trans e.le)
  obtain ⟨N,yes⟩ := eventually_atTop.1 (balance s x a)
  obtain ⟨j,_,cell,_⟩ := D0.Far.common h (N+8) (N+8) (by omega) (by omega)
  have optimal := LateCuts.peak v.tests top (n:=N+8+j) cell a le_rfl (by omega)
  rw [Nat.add_sub_cancel_left] at optimal
  obtain ⟨E,start,goal,how⟩ := optimal
  obtain ⟨w,ok,correct,cost⟩ := s.quoted a (N+8+j) x
  have win := E.optimal w (by rw [start]; exact ok) (by rw [start,goal]; exact correct)
  rw [start,how,cost] at win
  have z := yes (N+8+j) (by omega)
  unfold Run.priceAt at z
  have l : (left s x a:ℝ) ≤ 0 := by linarith
  exact Nat.eq_zero_of_le_zero (by exact_mod_cast l)

#print axioms D0.Origin.Work.lower_nat
#print axioms D0.Origin.Work.margin
#print axioms D0.Origin.Work.quoted_margin
#print axioms D0.Origin.Work.at_most
#print axioms D0.Origin.Work.balance
#print axioms D0.Origin.Work.low_again
#print axioms D0.Origin.Work.reserve_cap
#print axioms D0.Origin.Work.seven
#print axioms D0.Origin.Work.bound
#print axioms D0.Origin.Work.maximal
#print axioms D0.Origin.Work.drops
#print axioms D0.Origin.Work.clears
end D0.Origin.Work
