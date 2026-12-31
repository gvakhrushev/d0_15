import Reset

/-!
At a fixed intermediate test even a *perpetually reusable* saving can
be ignored. Keep all names and all future offers at every cut, with no
reset, on the same meter as the forward necessity proof.
-/
noncomputable section
namespace D0.Origin.Cycle
open D0.ScenePrice D0.Meter D0.Stationary D0.Origin.MeterLaw
open D0.Foundation.EndogenousActionQuantum
open Zone

variable {p r k : ℝ} {q : Tape} {u : ℕ}

def centre (q : Tape) := ready q ∧ q.zone q.depth = a

def firstFive : List Move := [(y,6),(x,6),(y,7),(x,6),(y,7)]
def round (u : ℕ) : List Move := firstFive ++ [(x,u)]

theorem old (q : Tape) (h : centre q) (n : ℕ) : target q n = q.now + price a n := by
  rw [← settle,h.1,h.2]

theorem at_end (q : Tape) (m : Move) :
    (post q m).zone (post q m).depth = m.1.1 := by simp [post,Tape.zone]

theorem basic (h : Scale p r k) (s : Zone) :
    price s 1 ≤ 6 ∧ price s 2 ≤ 12 ∧ price s 3 ≤ 19 := by
  have u := (strict_gap h s 1 (by decide)).1
  have v := (strict_gap h s 2 (by decide)).1
  have w := (strict_gap h s 3 (by decide)).1
  norm_num at u v w
  have x : (price s 1:ℝ) < 7 ∧ (price s 2:ℝ) < 13 ∧ (price s 3:ℝ) < 20 :=
    by constructor; linarith [(D0.Far.bounds h).2]; constructor <;> linarith [(D0.Far.bounds h).2]
  have y : price s 1 < 7 ∧ price s 2 < 13 ∧ price s 3 < 20 := by exact_mod_cast x
  omega

def node (q : Tape) (u : ℕ) := post (post (post (post (post (post q (y,6)) (x,6))
    (y,7)) (x,6)) (y,7)) (x,u)

theorem legal (h : Scale p r k) (start : centre q) (pay : 7 ≤ u) :
    device.executable q (round u) := by
  change permitted q (y,6) ∧ permitted (post q (y,6)) (x,6) ∧
    permitted (post (post q (y,6)) (x,6)) (y,7) ∧
    permitted (post (post (post q (y,6)) (x,6)) (y,7)) (x,6) ∧
    permitted (post (post (post (post q (y,6)) (x,6)) (y,7)) (x,6)) (y,7) ∧
    permitted (post (post (post (post (post q (y,6)) (x,6)) (y,7)) (x,6)) (y,7)) (x,u) ∧ True
  have ax : x.1 = a := rfl
  have by' : y.1 = b := rfl
  simp only [next_test,at_end,start.2,ax,by',ne_eq,reduceCtorEq,not_false_eq_true,
    true_and,and_true,update,old q start,post_now,show 1+1=2 by rfl,show 1+2=3 by rfl,
    show 1+3=4 by rfl,show 1+4=5 by rfl,show 1+5=6 by rfl,max_le_iff]
  have i := basic h a
  have j := basic h b
  have e := prices a
  have f := prices b
  omega

theorem last (h : Scale p r k) (n : ℕ) :
    price b (1+n) ≤ 7 + price a n ∧ price a (2+n) ≤ 14 + price a n ∧
    price b (3+n) ≤ 20 + price a n ∧ price a (4+n) ≤ 27 + price a n ∧
    price b (5+n) ≤ 33 + price a n ∧ price a (6+n) ≤ 39 + price a n := by
  have avail : k*n ≤ (price a n:ℝ)+16/11 := by
    by_cases zero : n = 0
    · rw [zero,Nat.cast_zero,mul_zero]; positivity
    exact (Work.margin h a (Nat.pos_of_ne_zero zero)).le
  have step (s : Zone) (i w : ℕ) (hi : 0 < i) (line : (6.409:ℝ)*i + 16/11 - 1/10 < w+1) :
      price s (i+n) ≤ w + price a n := by
    have cap := (strict_gap h s (i+n) (by omega)).1
    rw [Nat.cast_add] at cap
    have low := mul_le_mul_of_nonneg_right (D0.Far.bounds h).2.le (Nat.cast_nonneg (α:=ℝ) i)
    have bound : (price s (i+n):ℝ) < w + (price a n:ℝ) + 1 := by linarith
    have goal : price s (i+n) < w + price a n + 1 := by exact_mod_cast bound
    omega
  exact ⟨step b 1 7 (by decide) (by norm_num),step a 2 14 (by decide) (by norm_num),
    step b 3 20 (by decide) (by norm_num),step a 4 27 (by decide) (by norm_num),
    step b 5 33 (by decide) (by norm_num),step a 6 39 (by decide) (by norm_num)⟩

theorem again (h : Scale p r k) (start : centre q) (pay : 7 ≤ u) :
    centre (finish q (round u)) := by
  change centre (node q u)
  have at_a : (node q u).zone (node q u).depth = a := at_end _ _
  refine ⟨fun n => ?_,at_a⟩
  rw [at_a]
  have final := settle (node q u) n
  have ax : x.1 = a := rfl
  have by' : y.1 = b := rfl
  simp only [node,update,post_now,old q start,ax,by',← Nat.add_assoc] at final
  have bound := last h n
  unfold node
  norm_num only at final
  omega

#print axioms D0.Origin.Cycle.old
#print axioms D0.Origin.Cycle.at_end
#print axioms D0.Origin.Cycle.basic
#print axioms D0.Origin.Cycle.legal
#print axioms D0.Origin.Cycle.last
#print axioms D0.Origin.Cycle.again
end D0.Origin.Cycle
