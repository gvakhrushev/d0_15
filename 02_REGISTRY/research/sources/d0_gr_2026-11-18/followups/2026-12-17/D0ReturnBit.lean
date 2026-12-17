import Mathlib.Algebra.Algebra.Basic
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! No chosen basis. The two off-diagonal zeros represent orthogonality and
    its adjoint. The physical observation model and analytic limit are external. -/
namespace D0ReturnBit

theorem cannotSeparate (x y : ℝ) (hx : 0 < x) (hy : 0 < y)
    (orth : x*y = 0) : False :=
  (mul_pos hx hy).ne' orth

theorem noWaiting (x y a : ℝ) (hx : 0 < x) (hy : 0 < y)
    (orth : x*y*a = 0) : a = 0 :=
  (mul_eq_zero.mp orth).resolve_left (mul_pos hx hy).ne'

variable {A : Type*} [Ring A]

theorem commute_of_readable (X R : A)
    (h : X*R*(1-X) = 0) (k : (1-X)*R*X = 0) : X*R = R*X := by
  rw [mul_sub, mul_one, sub_eq_zero] at h
  rw [sub_mul, one_mul, sub_mul, sub_eq_zero] at k
  exact h.trans k.symm

theorem hidden_idempotent (X R : A) (xx : X*X = X) (rr : R*R = R)
    (c : X*R = R*X) :
    (X-X*R)*(X-X*R) = X-X*R := by
  have p : X*R*X = X*R := by rw [mul_assoc, ← c, ← mul_assoc, xx]
  have v : X*R*(X*R) = X*R := by rw [← mul_assoc, p, mul_assoc, rr]
  rw [sub_mul, mul_sub, mul_sub, v, p, xx, ← mul_assoc, xx, sub_self, sub_zero]

theorem leakage [Algebra ℝ A] (H X R : A) (q : ℝ) (hx : H*X = 0) (xh : X*H = 0)
    (xx : X*X = X) (c : X*R = R*X) (hr : H*R*H = (1-q) • H) :
    (H+X) - (H+X)*R*(H+X) = q • H + (X-X*R) := by
  have b : X*R*H = 0 := by rw [c, mul_assoc, xh, mul_zero]
  have d : H*R*X = 0 := by rw [mul_assoc, ← c, ← mul_assoc, hx, zero_mul]
  have f : X*R*X = X*R := by rw [mul_assoc, ← c, ← mul_assoc, xx]
  rw [add_mul, mul_add, add_mul, add_mul, b, d, f, hr, sub_smul, one_smul,
      add_zero, zero_add, add_sub_add_comm, sub_sub_cancel]

theorem split_left (H X R : A) (hx : H*X = 0) : H*(X-X*R) = 0 := by
  rw [mul_sub, ← mul_assoc, hx, zero_mul, sub_zero]

theorem split_right (H X R : A) (xh : X*H = 0) (c : X*R = R*X) :
    (X-X*R)*H = 0 := by
  rw [sub_mul, c, mul_assoc, xh, mul_zero, sub_zero]

theorem pointer_forces (u a : ℝ) (ha : 0 < a) (row : a*(u-(-u)) = 0) :
    u = 0 := by
  have := (mul_eq_zero.mp row).resolve_left ha.ne'
  linarith

theorem signed_section (mass adj : ℝ) (hp : -mass < adj) (hn : adj < mass) :
    0 < (mass-adj)/2 ∧ 0 < (mass+adj)/2 ∧
    (mass-adj)/2 + (mass+adj)/2 = mass ∧
    adj + ((mass-adj)/2 - (mass+adj)/2) = 0 := by
  constructor
  · linarith
  constructor
  · linarith
  constructor <;> ring

theorem full_variation (v w a u b z : ℝ) (hu : u = 0) (ha : a + b = 0) :
    v + a*w + b*w + z*u = v := by
  rw [hu, show a = -b by linarith]
  ring

theorem guess_row (b v t u : ℝ) (hb : 0 < b) (row : b*(t-u) = 0) :
    t*v = u*v := by
  rw [sub_eq_zero.mp ((mul_eq_zero.mp row).resolve_left hb.ne')]

theorem guess_section (d a : ℝ) :
    (d+(1-d)*a) - (1-d)*a = d := by ring

end D0ReturnBit
