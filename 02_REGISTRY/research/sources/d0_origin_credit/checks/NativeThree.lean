import MeterLaw

/-!
On the retained meter, with its unmodified permissions. No new
apparatus, allowed price, source law or future menu is installed.
-/
noncomputable section
namespace D0.Origin.MeterLaw
open D0.ScenePrice D0.Meter D0.Foundation.EndogenousActionQuantum
open Zone

/-- A simultaneous bound, not an extrapolation of a finite scan. -/
theorem counts (n : ℕ) (hn : 0 < n) : entries (n+3) c ≤ 9330 * entries n a := by
  by_cases h : n = 1
  · subst n; decide
  suffices ∀ j, 2 ≤ j → entries (j+3) c ≤ 9330 * entries j a from this n (by omega)
  apply three
  · decide
  · decide
  · decide
  intro j _ b e
  rw [step_three (j+3),step_three j a,show j+3+1 = j+1+3 by omega]
  omega

theorem capacity (m : ℕ) (hm : 8 ≤ m) : 9330 * Nat.fib m ≤ Nat.fib (m+19) := by
  obtain ⟨i,rfl⟩ := Nat.exists_eq_add_of_le hm
  clear hm
  induction i using Nat.twoStepInduction with
  | zero => norm_num
  | one => norm_num
  | more i e f =>
    rw [show 8+(i+2)=8+i+2 by omega,show 8+i+2+19=8+i+19+2 by omega,
      Nat.fib_add_two (n:=8+i),Nat.fib_add_two (n:=8+i+19)]
    rw [show 8+(i+1)=8+i+1 by omega,show 8+i+1+19=8+i+19+1 by omega] at f
    omega

theorem three_later (n : ℕ) : price c (3+n) ≤ 19 + price a n := by
  apply minimal
  by_cases hn : n = 0
  · rw [hn,price_zero]; norm_num [entries,D0.Fourteen.counts]
  have pos := Nat.pos_of_ne_zero hn
  rw [Nat.add_comm 3 n,show 19+price a n+3 = price a n+3+19 by omega]
  exact (counts n pos).trans ((Nat.mul_le_mul_left _ (fits a n)).trans
    (capacity _ (by have := five a pos; omega)))

theorem exactly {u : Zone} {n w : ℕ} (lo : Nat.fib (w+2) < entries n u)
    (hi : entries n u ≤ Nat.fib (w+3)) : price u n = w := by
  refine (minimal hi).antisymm ?_
  by_contra! lt
  exact lo.not_ge ((fits u n).trans (Nat.fib_mono (by omega)))

theorem small :
    price c 1 = 5 ∧ price a 1 = 6 ∧ price b 1 = 6 ∧
    price c 2 = 12 ∧ price a 2 = 12 ∧ price c 3 = 18 ∧ price c 4 = 25 ∧
    price c 6 = 38 ∧ price a 5 = 31 ∧ price b 4 = 25 := by
  refine ⟨?_,?_,?_,?_,?_,?_,?_,?_,?_,?_⟩ <;>
    apply exactly <;> norm_num [entries,D0.Fourteen.counts]

/-- Old named vertices z,x,y,x in zones c,a,b,a. -/
def begin := fresh z
def route (i j l : ℕ) : List Move := [(x,i),(y,j),(x,l)]
def atOne (i : ℕ) := post begin (x,i)
def atTwo (i j : ℕ) := post (atOne i) (y,j)
def atThree (i j l : ℕ) := post (atTwo i j) (x,l)
def actual := route 7 6 7
def saved := route 6 6 7
def short := route 5 7 6

theorem root (n : ℕ) : target begin n = price c n := by
  simp [target,required,begin,fresh,z,Tape.zone]

theorem now_one (i : ℕ) : (atOne i).now = i := by
  rw [atOne,post_now,show begin.now = 0 by rfl,zero_add]

theorem now_two (i j : ℕ) : (atTwo i j).now = i+j := by
  rw [atTwo,post_now,now_one]

theorem first_target (i n : ℕ) :
    target (atOne i) n = max (price c (1+n)) (i + price a n) := by
  rw [atOne,update,root,show begin.now = 0 by rfl,zero_add]
  rfl

theorem second_target (i j n : ℕ) :
    target (atTwo i j) n =
      max (max (price c (2+n)) (i + price a (1+n))) (i+j + price b n) := by
  rw [atTwo,update,first_target,now_one,← add_assoc]
  rfl

theorem third_target (i j l n : ℕ) :
    target (atThree i j l) n = max (max (max (price c (3+n)) (i + price a (2+n)))
      (i+j + price b (1+n))) (i+j+l + price a n) := by
  rw [atThree,update,second_target,now_two,show 2+(1+n)=3+n by omega,← add_assoc]
  rfl

theorem legal (i j l : ℕ) :
    device.executable begin (route i j l) ↔
      5 ≤ i ∧ 12 ≤ i+j ∧ 6 ≤ j ∧ 18 ≤ i+j+l ∧ 12 ≤ j+l ∧ 6 ≤ l := by
  change permitted begin (x,i) ∧ permitted (atOne i) (y,j) ∧
    permitted (atTwo i j) (x,l) ∧ True ↔ _
  have e₁ : begin.zone begin.depth ≠ x.1 := by intro h; cases h
  have e₂ : (atOne i).zone (atOne i).depth ≠ y.1 := by
    change a ≠ b; intro h; cases h
  have e₃ : (atTwo i j).zone (atTwo i j).depth ≠ x.1 := by
    change b ≠ a; intro h; cases h
  obtain ⟨c1,a1,b1,c2,a2,c3,_⟩ := small
  rw [next_test,next_test,next_test,root,first_target,second_target]
  change (begin.zone begin.depth ≠ x.1 ∧ _) ∧ ((atOne i).zone (atOne i).depth ≠ y.1 ∧ _) ∧
    ((atTwo i j).zone (atTwo i j).depth ≠ x.1 ∧ _) ∧ True ↔ _
  rw [and_iff_right e₁,and_iff_right e₂,and_iff_right e₃,now_one,now_two]
  simp only [and_true,c1,a1,b1,show 1+1=2 by rfl,show 2+1=3 by rfl,
    c2,a2,c3,show begin.now = 0 by rfl]
  omega

theorem paths : device.executable begin actual ∧ device.executable begin saved ∧
    device.executable begin short := by
  simp only [actual,saved,short,legal]
  decide

theorem three_prices : device.totalPrice begin actual = 20 ∧ device.totalPrice begin saved = 19 ∧
    device.totalPrice begin short = 18 := by
  change (7:ℝ)+(6+(7+0)) = 20 ∧ (6:ℝ)+(6+(7+0)) = 19 ∧ (5:ℝ)+(7+(6+0)) = 18
  norm_num

theorem identical :
    Match (finish begin actual) (finish begin saved) 1 := by
  change Match (atThree 7 6 7) (atThree 6 6 7) 1
  refine ⟨rfl,fun _ => rfl,rfl,fun n => ?_⟩
  rw [third_target,third_target]
  have bound := three_later n
  omega

theorem every_future (w : List Move) :
    (device.executable (finish begin actual) w ↔ device.executable (finish begin saved) w) ∧
    device.totalPrice (finish begin actual) w = device.totalPrice (finish begin saved) w ∧
    Match (finish begin (actual++w)) (finish begin (saved++w)) 1 := by
  have e : ∀ v : List Move, finish begin (v++w) = finish (finish begin v) w :=
    fun v => device.run_append _ _ _
  rw [e,e]
  exact all_lists identical w

#print axioms D0.Origin.MeterLaw.counts
#print axioms D0.Origin.MeterLaw.capacity
#print axioms D0.Origin.MeterLaw.three_later
#print axioms D0.Origin.MeterLaw.exactly
#print axioms D0.Origin.MeterLaw.small
#print axioms D0.Origin.MeterLaw.root
#print axioms D0.Origin.MeterLaw.now_one
#print axioms D0.Origin.MeterLaw.now_two
#print axioms D0.Origin.MeterLaw.first_target
#print axioms D0.Origin.MeterLaw.second_target
#print axioms D0.Origin.MeterLaw.third_target
#print axioms D0.Origin.MeterLaw.legal
#print axioms D0.Origin.MeterLaw.paths
#print axioms D0.Origin.MeterLaw.three_prices
#print axioms D0.Origin.MeterLaw.identical
#print axioms D0.Origin.MeterLaw.every_future
end D0.Origin.MeterLaw
