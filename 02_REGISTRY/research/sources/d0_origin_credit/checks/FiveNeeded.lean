import ExactlyThree

/-!
Five more moves are sufficient and necessary in the worst case on
the retained meter. All shorter residual questions may be combined.
-/
noncomputable section
namespace D0.Origin.MeterLaw
open D0.ScenePrice D0.Meter D0.Foundation.EndogenousActionQuantum

theorem short_equal (j : ℕ) (hj : j < 5) :
    later (atOne 6) j = later (atOne 7) j := by
  have a := settle (atOne 6) j
  have b := settle (atOne 7) j
  rw [first_target,now_one] at a b
  have cap : price Zone.c (1+j) ≤ 6 + price Zone.a j := by
    have c : price Zone.c 5 = 31 := (prices Zone.c).2.1
    have e : price Zone.a 4 = 25 := (prices Zone.a).1
    have f : price Zone.a 3 = 19 := exactly (by decide) (by decide)
    obtain ⟨c1,a1,_,c2,a2,c3,c4,_⟩ := small
    interval_cases j <;> norm_num [c1,a1,c2,a2,c3,c4,c,e,f]
  omega

theorem first_difference : later (atOne 6) 5 = 32 ∧ later (atOne 7) 5 = 31 := by
  have a := six (q:=begin) (m:=(x,6)) (by decide)
  have b := six (q:=begin) (m:=(x,7)) (by decide)
  rw [tests.2.2.1] at a b
  exact ⟨Nat.add_left_cancel (show 6+later (atOne 6) 5 = 6+32 from a),
    Nat.add_left_cancel (show 7+later (atOne 7) 5 = 7+31 from b)⟩

theorem ready_iff {q r : Tape} {d : ℕ} {R : Menu}
    (depth : q.depth + d = r.depth) (solvent : solventAt r) :
    service q d R r ↔ ∀ j b, R j b → later r j ≤ b := by
  constructor
  · intro first j b test
    obtain ⟨l,ok,done,cheap⟩ := first.2 j b test
    rw [depth] at done
    have a := (lower (l:=l) solvent ok done).trans cheap
    exact_mod_cast a
  · intro all
    refine ⟨depth.le,fun j b test => ?_⟩
    obtain ⟨l,ok,done,cheap⟩ := (offers depth solvent j).2 _ _ ⟨rfl,rfl⟩
    exact ⟨l,ok,done,cheap.trans (by exact_mod_cast all j b test)⟩

theorem shorter (R : Menu) (limited : ∀ j b, R j b → j < 5) :
    device.executable begin [(x,6)] ∧ device.executable begin [(x,7)] ∧
    device.totalPrice begin [(x,6)] < device.totalPrice begin [(x,7)] ∧
    (service begin 1 R (atOne 6) ↔ service begin 1 R (atOne 7)) := by
  have small : permitted begin (x,6) := paths.2.1.1
  have big : permitted begin (x,7) := paths.1.1
  refine ⟨⟨small,trivial⟩,⟨big,trivial⟩,?_,?_⟩
  · change (6:ℝ)+0 < 7+0; norm_num
  · have first : begin.depth+1 = (atOne 6).depth := rfl
    have second : begin.depth+1 = (atOne 7).depth := rfl
    rw [ready_iff first (post_solvent small),ready_iff second (post_solvent big)]
    exact forall_congr' fun j => forall_congr' fun b =>
      forall_congr' fun test => by rw [short_equal j (limited j b test)]

theorem separates :
    service begin 1 (D0.Meter.single 5 31) (atOne 7) ∧
      ¬ service begin 1 (D0.Meter.single 5 31) (atOne 6) := by
  obtain ⟨E,start,step,g⟩ := first_two.1
  have a := E.chosen_goal
  rw [step,start,g] at a
  refine ⟨a,fun wrong => ?_⟩
  have small : device.executable begin [(x,6)] := ⟨paths.2.1.1,trivial⟩
  have b := old_right (q:=begin) (d:=1) (n:=5) (b:=31) (by decide) small wrong
  change (later begin 6:ℝ) ≤ 6+0+(31:ℕ) at b
  rw [tests.2.2.1] at b
  norm_num at b

#print axioms D0.Origin.MeterLaw.short_equal
#print axioms D0.Origin.MeterLaw.first_difference
#print axioms D0.Origin.MeterLaw.ready_iff
#print axioms D0.Origin.MeterLaw.shorter
#print axioms D0.Origin.MeterLaw.separates
end D0.Origin.MeterLaw
