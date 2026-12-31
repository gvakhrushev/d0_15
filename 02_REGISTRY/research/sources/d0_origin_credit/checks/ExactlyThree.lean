import Chosen

/-!
The same named route costs 18 to finish, 19 to retain the announced
continuation, and actually costs 20. The first two individual cuts
have separate fixed tests of optimality even for this last path.
-/
noncomputable section
namespace D0.Origin.MeterLaw
open D0.ScenePrice D0.Meter D0.Foundation.EndogenousActionQuantum

def Selected (q : Tape) (w : List Move) (d j b : ℕ) : Prop :=
  ∃ E : ProspectiveExecution device, E.initial = q ∧ E.chosen = w ∧
    E.goal = service q d (D0.Meter.single j b)

theorem exact_test {q : Tape} {w : List Move} {d j b : ℕ}
    (pos : 0 < d) (go : device.executable q w) (depth : q.depth+d = (finish q w).depth)
    (paid : device.totalPrice q w + (b:ℝ) = later q (d+j))
    (budget : later (finish q w) j = b) : Selected q w d j b := by
  subst b
  exact tight pos go depth paid

theorem tests :
    later begin 3 = 18 ∧ later begin 4 = 25 ∧ later begin 6 = 38 ∧
    later (finish begin actual) 1 = 6 ∧ later (finish begin saved) 1 = 6 ∧
    later (finish begin short) 1 = 7 := by
  obtain ⟨_,a1,_,_,_,c3,c4,c6,_⟩ := small
  have a3 : price Zone.a 3 = 19 := exactly (by decide) (by decide)
  have b2 : price Zone.b 2 = 12 := exactly (by decide) (by decide)
  have last (i j l : ℕ) :
      later (atThree i j l) 1 = max (max (max 25 (i+19)) (i+j+12)) (i+j+l+6)
        - (i+j+l) := by
    have a := settle (atThree i j l) 1
    rw [third_target,show 3+1 = 4 by rfl,show 2+1 = 3 by rfl,show 1+1 = 2 by rfl,
      a1,a3,b2,c4,show (atThree i j l).now=i+j+l by rw [atThree,post_now,now_two]] at a
    omega
  refine ⟨(initial_price z 3).trans c3,(initial_price z 4).trans c4,
    (initial_price z 6).trans c6,?_,?_,?_⟩
  · exact last 7 6 7
  · exact last 6 6 7
  · exact last 5 7 6

theorem first_two :
    Selected begin [(x,7)] 1 5 31 ∧ Selected begin [(x,7),(y,6)] 2 4 25 := by
  have cap := tests.2.2.1
  have ok : device.executable begin [(x,7)] := ⟨paths.1.1,trivial⟩
  have ok' : device.executable begin [(x,7),(y,6)] := ⟨paths.1.1,paths.1.2.1,trivial⟩
  constructor
  · refine exact_test (by decide) ok rfl ?_ ?_
    · change (7:ℝ)+0+(31:ℕ) = later begin 6
      rw [cap]; norm_num
    · have a := six (q:=begin) (m:=(x,7)) (by decide)
      rw [cap] at a
      exact Nat.add_left_cancel (show 7+later (finish begin [(x,7)]) 5 = 7+31 from a)
  · refine exact_test (by decide) ok' rfl ?_ ?_
    · change (7:ℝ)+(6+0)+(25:ℕ) = later begin 6
      rw [cap]; norm_num
    · have a := two (q:=begin) (m:=(x,7)) (l:=(y,6)) (by decide) (by decide)
      rw [cap] at a
      exact Nat.add_left_cancel
        (show 13+later (finish begin [(x,7),(y,6)]) 4 = 13+25 from a)

theorem trio :
    (∀ w, device.executable begin w → 3 ≤ (finish begin w).depth →
      18 ≤ device.totalPrice begin w) ∧
    ¬ service begin 3 (D0.Meter.single 1 6) (finish begin short) ∧
    Selected begin saved 3 1 6 ∧
    service begin 3 (D0.Meter.single 1 6) (finish begin actual) ∧
    ¬ Selected begin actual 3 1 6 := by
  obtain ⟨low,cross,_,_,enough,_⟩ := tests
  obtain ⟨big,mid,little⟩ := three_prices
  have choice : Selected begin saved 3 1 6 := by
    refine exact_test (by decide) paths.2.1 rfl ?_ enough
    rw [mid,show 3+1=4 by rfl,cross]; norm_num
  obtain ⟨E,start,w,goal⟩ := choice
  have good := E.chosen_goal
  rw [w,start,goal] at good
  refine ⟨?_,?_,⟨E,start,w,goal⟩,(menu identical _ _ _).mpr good,?_⟩
  · intro w ok done
    have a := (cost_bound (q:=begin) (w:=w) (by decide : 0 < 3) ok done).1
    rw [low] at a; norm_num at a; exact a
  · intro ready
    have a := old_right (by decide) paths.2.2 ready
    rw [little,show 3+1=4 by rfl,cross] at a
    norm_num at a
  · rintro ⟨F,q,run,task⟩
    have cheaper := F.optimal saved (by rw [q]; exact paths.2.1) (by rw [q,task]; exact good)
    rw [q,run,big,mid] at cheaper
    norm_num at cheaper

#print axioms D0.Origin.MeterLaw.exact_test
#print axioms D0.Origin.MeterLaw.tests
#print axioms D0.Origin.MeterLaw.first_two
#print axioms D0.Origin.MeterLaw.trio
end D0.Origin.MeterLaw
