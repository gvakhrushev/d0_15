import Route

/-!
Use endpoint consistency to fix the relative weights between zones.
The relative rates below are a proof device. The two-price program
has already been fixed by integer counts.
-/
noncomputable section
namespace D0.Bias
open D0.ScenePrice Zone D0.Stationary
open D0.Far (amp amp_pos)

theorem average {v : ℝ} (w : Zone → ℝ) (y z : Zone) {A B : ℝ}
    (a : 0 < A) (b : 0 < B) (l : B ≤ 3*A)
    (e : (A+B)*v = A*w y+B*w z) :
    3*low w + w y ≤ 4*v ∧ 4*v ≤ 3*top w + w y := by
  have pos := add_pos a b
  constructor
  · apply le_of_mul_le_mul_left _ pos
    linarith [mul_nonneg (sub_nonneg.mpr l) (sub_nonneg.mpr (between w y).1),
      mul_nonneg b.le (sub_nonneg.mpr (between w z).1)]
  · apply le_of_mul_le_mul_left _ pos
    linarith [mul_nonneg (sub_nonneg.mpr l) (sub_nonneg.mpr (between w y).2),
      mul_nonneg b.le (sub_nonneg.mpr (between w z).2)]

variable {p r k : ℝ} (h : Scale p r k)
include h

theorem pull (v w : Zone → ℝ)
    (eq : ∀ s, r*amp r s*v s = push (fun t => amp r t*w t) s) :
    Pull v w := by
  have e (s y z : Zone) (A B : ℝ)
      (n : 9 ≤ A) (j : 9 ≤ B) (j' : B ≤ 13)
      (val : r*amp r s = A*amp r y + B*amp r z)
      (gain : push (fun t => amp r t*w t) s = A*(amp r y*w y)+B*(amp r z*w z)) :
      3*low w+w y ≤ 4*v s ∧ 4*v s ≤ 3*top w+w y := by
    have a := amp_pos h y
    have b := amp_pos h z
    refine average w y z (A:=A*amp r y) (B:=B*amp r z)
      (mul_pos (by linarith) a) (mul_pos (by linarith) b) ?_ ?_
    · linarith [mul_le_mul_of_nonneg_right n a.le, mul_le_mul_of_nonneg_right j' b.le,
        amp_close h z y]
    · rw [← val,eq s,gain]; ring
  obtain ⟨aa,bb,cc⟩ := root_sums h
  intro s t ne
  cases s <;> cases t
  · contradiction
  · exact e a b c 11 13 (by norm_num) (by norm_num) (by norm_num) aa.symm rfl
  · exact e a c b 13 11 (by norm_num) (by norm_num) (by norm_num)
      (by rw [add_comm (13*_ )]; exact aa.symm) (add_comm _ _)
  · exact e b a c 9 13 (by norm_num) (by norm_num) (by norm_num) bb.symm rfl
  · contradiction
  · exact e b c a 13 9 (by norm_num) (by norm_num) (by norm_num)
      (by rw [add_comm (13*_)]; exact bb.symm) (add_comm _ _)
  · exact e c a b 9 11 (by norm_num) (by norm_num) (by norm_num) cc.symm rfl
  · exact e c b a 11 9 (by norm_num) (by norm_num) (by norm_num)
      (by rw [add_comm (11*_)]; exact cc.symm) (add_comm _ _)
  · contradiction

theorem scaled (root : Zone) (g : ℕ → Zone → ℝ)
    (pos : ∀ n t, 0 ≤ g n t) (extend : ∀ n s, g n s = push (g (n+1)) s) :
    Reverse (fun n t => g n t * (r^(n+2)*amp r root)/amp r t) := by
  have rr : 0 < r := by linarith [h.left]
  constructor
  · exact fun n t => div_nonneg
      (mul_nonneg (pos n t) (mul_pos (pow_pos rr _) (amp_pos h root)).le) (amp_pos h t).le
  intro n
  apply pull h
  intro s
  dsimp only
  have aux (t : Zone) : amp r t * (g (n+1) t * (r^(n+1+2)*amp r root)/amp r t)
      = g (n+1) t * (r^(n+1+2)*amp r root) := by
    rw [mul_div_cancel₀ _ (amp_pos h t).ne']
  rw [show r*amp r s*(g n s*(r^(n+2)*amp r root)/amp r s) =
       r*(g n s*(r^(n+2)*amp r root)) by
         rw [mul_assoc,mul_div_cancel₀ _ (amp_pos h s).ne'], extend]
  cases s <;> simp only [push,aux] <;> ring

#print axioms average
#print axioms pull
#print axioms scaled

end D0.Bias
