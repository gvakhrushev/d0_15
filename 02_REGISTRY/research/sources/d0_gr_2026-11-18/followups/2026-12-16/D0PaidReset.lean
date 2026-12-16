import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith

/-! Exact algebra for the paid reset argument. D is the defect I - WᵀW.
The results do not assume or assert physical access to these tests. -/
namespace D0PaidReset

theorem anchor {b x y : ℝ} (hb : 0 < b) (hx : 0 ≤ x) (hy : 0 ≤ y)
    (loss : y ≤ x) (h : b / (b + y) ≤ b / (b + x)) : x = y := by
  have eq := (div_le_div_iff₀ (by linarith : 0 < b + y) (by linarith : 0 < b + x)).mp h
  exact le_antisymm (le_of_mul_le_mul_left (by linarith : b * x ≤ b * y) hb) loss

/-- Two saturated successive inputs kill every row of the same defect. -/
theorem row_zero {x y t u v : ℝ} (hy : 0 < y) (ht : 0 < t)
    (first : u * x - v * y = 0) (second : u * t = 0) : u = 0 ∧ v = 0 := by
  have hu := (mul_eq_zero.mp second).resolve_right ht.ne'
  rw [hu, zero_mul, zero_sub, neg_eq_zero] at first
  exact ⟨hu, (mul_eq_zero.mp first).resolve_right hy.ne'⟩

/-- W = ((A,-B),(C,D)). Wᵀ(t,0) = (x,-y) and W(x,-y) = (t,0).
The unit first column and orthogonality fix the positive second row. -/
theorem reset {A B C D x y t : ℝ} (hB : 0 < B)
    (hC : 0 < C) (ht : 0 < t)
    (hx : A * t = x) (hy : B * t = y)
    (norm : x^2 + y^2 = t^2) (col : A^2 + C^2 = 1)
    (cross : A * B = C * D) :
    A * t = x ∧ B * t = y ∧ C = B ∧ D = A := by
  subst x
  subst y
  have unit : A^2 + B^2 = 1 := by
    apply mul_right_cancel₀ (pow_ne_zero 2 ht.ne')
    linarith only [norm]
  have same : C = B := by nlinarith
  rw [same] at cross
  exact ⟨rfl, rfl, same, mul_left_cancel₀ hB.ne' (by linarith : B * D = B * A)⟩

/-- Equality of the reset ratio on the original and once-reset square
forces independence of the two bits conditional on all other bits. -/
theorem minor {a b c d u v : ℝ}
    (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (hd : 0 < d)
    (hu : u^2 = a^2 + c^2) (hv : v^2 = b^2 + d^2)
    (h : u * b = v * a) : a * d = b * c := by
  have eq : (a*d)^2 = (b*c)^2 := by
    have sq := congrArg (fun w : ℝ => w^2) h
    change (u*b)^2 = (v*a)^2 at sq
    rw [mul_pow, mul_pow, hu, hv] at sq
    linarith only [sq]
  nlinarith [mul_pos ha hd, mul_pos hb hc]

theorem gold {x : ℝ} (hx : 0 < x) (h : 1 - 2*x^2 - x^3 = 0) :
    x + x^2 = 1 := by
  have eq : (1 + x) * (x + x^2 - 1) = 0 := by linarith
  exact sub_eq_zero.mp ((mul_eq_zero.mp eq).resolve_left (by linarith))

#print axioms anchor
#print axioms row_zero
#print axioms reset
#print axioms minor
#print axioms gold

end D0PaidReset
