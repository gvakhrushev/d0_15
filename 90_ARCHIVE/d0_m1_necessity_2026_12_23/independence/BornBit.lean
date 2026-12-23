import MarkUse

/-! The answer is calibrated on one of the two possible letters.
A device with arbitrary apparatus induces a positive contraction on
their span. On real input amplitudes only the real off-diagonal
part matters. All other outcomes, including refusals, are retained. -/
namespace D0.Independent.Echo.Born
noncomputable section

structure Effect where
  a : ℝ
  b : ℝ
  k : ℝ
  a0 : 0 ≤ a
  a1 : a ≤ 1
  b0 : 0 ≤ b
  b1 : b ≤ 1
  hit : k^2 ≤ a*b
  miss : k^2 ≤ (1-a)*(1-b)

namespace Effect
variable (E : Effect) (c d : ℝ)

def rate := c^2*E.a + d^2*E.b + 2*c*d*E.k

def other : Effect where
  a := 1-E.a
  b := 1-E.b
  k := -E.k
  a0 := sub_nonneg.mpr E.a1
  a1 := sub_le_self 1 E.a0
  b0 := sub_nonneg.mpr E.b1
  b1 := sub_le_self 1 E.b0
  hit := by simpa using E.miss
  miss := by simpa using E.hit

theorem complement (norm : c^2+d^2=1) : E.other.rate c d = 1 - E.rate c d := by
  simp only [rate,other]
  linear_combination norm

theorem quadratic : (c*E.a+d*E.k)^2 ≤ E.a*E.rate c d := by
  unfold rate
  linear_combination d^2*E.hit

theorem cross : E.k^2 ≤ E.a * (1-E.a) := by
  by_cases h : E.a + E.b ≤ 1
  · exact E.hit.trans (mul_le_mul_of_nonneg_left (by linarith only [h]) E.a0)
  apply E.miss.trans
  rw [mul_comm E.a]
  exact mul_le_mul_of_nonneg_left (by linarith only [h]) (sub_nonneg.mpr E.a1)

/-- At a sharp answer coherent and classical preparations give
the same probability. No dephasing operation has been added. -/
theorem sharp (h : E.a=0 ∨ E.a=1) : E.rate c d = c^2*E.a + d^2*E.b := by
  have z := E.cross
  have zero : E.k = 0 := by rcases h with k|k <;> rw [k] at z <;> nlinarith
  simp [rate,zero]

theorem nonneg : 0 ≤ E.rate c d := by
  by_cases h : E.a = 0
  · rw [E.sharp c d (.inl h),h,mul_zero,zero_add]
    exact mul_nonneg (sq_nonneg _) E.b0
  exact nonneg_of_mul_nonneg_right ((sq_nonneg _).trans (E.quadratic c d))
    (lt_of_le_of_ne E.a0 (Ne.symm h))

theorem upper (norm : c^2+d^2=1) : E.rate c d ≤ 1 := by
  exact sub_nonneg.mp ((E.complement c d norm) ▸ E.other.nonneg c d :
    0 ≤ 1-E.rate c d)

/-- If the answer is correct with probability ≥ s² on A,
the following bound is sharp in arbitrary dimension. -/
theorem lower (s t : ℝ) (sp : 0 < s) (tp : 0 ≤ t) (unit : s^2+t^2=1)
    (dp : 0 ≤ d) (angle : 0 ≤ c*s-d*t) (good : s^2 ≤ E.a) :
    (c*s-d*t)^2 ≤ E.rate c d := by
  have positive := (sq_pos_of_pos sp).trans_le good
  have ctl : E.k^2*s^2 ≤ (E.a*t)^2 := by
    calc
      _ ≤ E.a*(1-E.a)*s^2 := mul_le_mul_of_nonneg_right E.cross (sq_nonneg _)
      _ ≤ E.a*t^2*E.a := by
        apply mul_le_mul _ good (sq_nonneg _) (mul_nonneg E.a0 (sq_nonneg _))
        exact mul_le_mul_of_nonneg_left (by linarith only [unit,good]) E.a0
      _ = _ := by ring
  have bk : -(E.a*t) ≤ E.k*s := by
    rw [← mul_pow] at ctl
    nlinarith only [ctl,mul_nonneg E.a0 tp]
  have cmp : (c*s-d*t)*E.a ≤ (c*E.a+d*E.k)*s := by
    linear_combination d*bk
  apply le_of_mul_le_mul_right _ (sq_pos_of_pos positive)
  calc
    _ = ((c*s-d*t)*E.a)^2 := by rw [mul_pow]
    _ ≤ ((c*E.a+d*E.k)*s)^2 :=
      pow_le_pow_left₀ (mul_nonneg angle E.a0) cmp _
    _ ≤ E.a*E.rate c d*E.a := by
      rw [mul_pow]
      exact mul_le_mul (E.quadratic c d) good (sq_nonneg _)
        (mul_nonneg E.a0 (E.nonneg c d))
    _ = E.rate c d*E.a^2 := by ring

end Effect
end
end D0.Independent.Echo.Born
