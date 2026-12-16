import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset

/-! Detector comparison on actual matched clocks. The circuit, irrational
    lattice, secant lower bound for j and heat conjugacy are separate inputs. -/
namespace D0RejectionSource
open Finset

def q (p k l h : ℝ) := p^2 + p^3 * (k * h + l * (1 - h))

theorem field_change (p k l x y : ℝ) :
    q p k l x - q p k l y = p^3 * (k-l) * (x-y) := by
  unfold q
  ring

theorem setting_change (p k x y h : ℝ) :
    q p k x h - q p k y h = p^3 * (1-h) * (x-y) := by
  unfold q
  ring

theorem paid_probe (p k a s t h : ℝ) :
    q p k (a+s*t) h - q p k (a-s*t) h = 2*p^3*(1-h)*s*t := by
  rw [setting_change]
  ring

theorem paired_field (p k a s t x y : ℝ) :
    q p k (a+s*t) x - q p k (a-s*t) y =
    p^3*((k-a)*(x-y)+s*t*(2-x-y)) := by
  unfold q
  ring

/-- A vanishing paid probe excludes all but the two extrema.
    The lattice exclusion of the upper one can replace the strict bound. -/
theorem zero_of_probe {p k a s t h l : ℝ} (hp : 0 < p) (hh : h < 1)
    (ht : t ≠ 0) (hl : l < 1) (sq : s^2 = l*(1-l))
    (j : ℝ → ℝ)
    (inj : ∀ x y : ℝ, 0 ≤ x → x ≤ 1 → 0 ≤ y → y ≤ 1 → j x = j y → x = y)
    (plus : 0 ≤ q p k (a+s*t) h ∧ q p k (a+s*t) h ≤ 1)
    (minus : 0 ≤ q p k (a-s*t) h ∧ q p k (a-s*t) h ≤ 1) (heat : ℝ)
    (eq : heat + j (q p k (a+s*t) h) = heat + j (q p k (a-s*t) h)) : l = 0 := by
  have he := inj _ _ plus.1 plus.2 minus.1 minus.2 (add_left_cancel eq)
  have hz : p^3 * (1-h) * (2*t) * s = 0 := by
    have hu := paid_probe p k a s t h
    rw [he, sub_self] at hu
    linarith
  have hpos : p^3 * (1-h) ≠ 0 := mul_ne_zero (pow_ne_zero _ hp.ne') (sub_pos.mpr hh).ne'
  have hs := (mul_eq_zero.mp hz).resolve_left
    (mul_ne_zero hpos (mul_ne_zero (by norm_num) ht))
  rw [hs, zero_pow (by decide)] at sq
  exact (mul_eq_zero.mp sq.symm).resolve_right (sub_pos.mpr hl).ne'

theorem collar {l h k : ℝ} (hk : 0 ≤ k) (hl : 0 ≤ l)
    (hh : 0 ≤ h) (hm : h ≤ 1/4) (bound : k*h+l*(1-h) ≤ 1/2) :
    l ≤ 2/3 := by nlinarith [mul_nonneg hk hh, mul_nonneg hl (sub_nonneg.mpr hm)]

theorem stable {l s : ℝ} (norm : s^2 = l*(1-l))
    (hl : 0 ≤ l) (gap : l ≤ 2/3) : l ≤ 3*s^2 := by
  nlinarith [mul_nonneg hl (sub_nonneg.mpr gap)]

/-- Independent measured signs in MAX norm. A constant heat term cancels
    before dividing by a step or gain. No common sign is imposed. -/
theorem weighted_probe {ι : Type} [Fintype ι] (b w u v : ι → ℝ) (C heat : ℝ)
    (cost : ∀ i, b i ≤ C * (u i - v i))
    (bound : ∀ i, 0 ≤ w i) :
    ∑ i, w i * b i ≤ C * ((heat + ∑ i, w i * u i) - (heat + ∑ i, w i * v i)) := by
  rw [add_sub_add_left_eq_sub, ← sum_sub_distrib, mul_sum]
  apply sum_le_sum
  intro i _
  calc
    _ ≤ w i * (C * (u i - v i)) := mul_le_mul_of_nonneg_left (cost i) (bound i)
    _ = _ := by ring

theorem mixed_mode {a b m : ℤ} (freq : b = 512 ∨ b = -512)
    (lo : -512 ≤ 8*a+b) (hi : 8*a+b ≤ 512) (zero : a+512*m = 0) :
    a = 0 ∧ m = 0 := by omega

/-- Gap from the lower eigenvalue of the two-outcome mixture. -/
theorem lower_gap {C S ρ : ℝ} (unit : C^2 + S^2 = ρ^2)
    (branch : 0 ≤ C) (gap : 1/2 ≤ ρ) :
    0 ≤ (1-C)/2 - (1-ρ)/2 ∧ (1-C)/2 - (1-ρ)/2 ≤ S^2 := by
  have le : C ≤ ρ := by nlinarith [sq_nonneg S]
  constructor
  · linarith
  · nlinarith [mul_nonneg (sub_nonneg.mpr le) (show 0 ≤ C+ρ-1/2 by linarith)]

/-- Cross multiplication, including finite steps and the continuous diagonal. -/
theorem eigen_secant {x y k r t : ℝ} (hx : r^2 = 1-4*k*x*(1-x))
    (hy : t^2 = 1-4*k*y*(1-y)) :
    ((1-r)/2-(1-t)/2)*(r+t) = 2*k*(x-y)*(1-x-y) := by
  nlinarith

theorem eigen_gain {h k r : ℝ} (h0 : 0 ≤ h) (h1 : h ≤ 1/4)
    (hk : 0 < k) (r0 : 0 ≤ r) (r1 : r ≤ 1)
    (eq : r^2 = 1-4*k*h*(1-h)) (k1 : k ≤ 1) :
    1/2 ≤ r ∧ (k/2)*r ≤ k*(1-2*h) ∧ k*(1-2*h) ≤ k*r := by
  have low : 1-2*h ≤ r := by
    nlinarith [mul_nonneg (sub_nonneg.mpr k1) (mul_nonneg h0 (show 0 ≤ 1-h by linarith))]
  exact ⟨by linarith, by nlinarith, mul_le_mul_of_nonneg_left low hk.le⟩

/-- Gain-weighted distance to an ideal binary answer. -/
theorem contrast {x y : ℝ} (x0 : 0 ≤ x) (x1 : x ≤ 2/3)
    (y0 : 0 ≤ y) (y1 : y ≤ 1) :
    |y-x| * (1-(y-x)) ≤ 6*x*(1-x)+y*(1-y) := by
  have hy := mul_nonneg y0 (sub_nonneg.mpr y1)
  have hx := mul_nonneg x0 (sub_nonneg.mpr x1)
  rcases le_total x y with h|h
  · rw [abs_of_nonneg (sub_nonneg.mpr h)]
    nlinarith [mul_nonneg x0 (sub_nonneg.mpr y1), sq_nonneg x]
  · rw [abs_of_nonpos (sub_nonpos.mpr h)]
    have hh := mul_le_mul_of_nonneg_left (show 1-(y-x) ≤ 2 by linarith)
      (sub_nonneg.mpr h)
    nlinarith

theorem signed_loss {x y : ℝ} (x0 : 0 ≤ x) (x1 : x ≤ 2/3)
    (y0 : 0 ≤ y) :
    |y-x| - (y-x) ≤ 6*x*(1-x) := by
  have hx := mul_nonneg x0 (sub_nonneg.mpr x1)
  rcases le_total x y with h|h
  · rw [abs_of_nonneg (sub_nonneg.mpr h)]
    nlinarith
  · rw [abs_of_nonpos (sub_nonpos.mpr h)]
    nlinarith

theorem weighted_contrast {ι : Type} [Fintype ι] (w x y : ι → ℝ)
    (hw : ∀ i, 0 ≤ w i) (hx : ∀ i, 0 ≤ x i ∧ x i ≤ 2/3)
    (hy : ∀ i, 0 ≤ y i ∧ y i ≤ 1) :
    (∑ i, w i * |y i - x i|) - (∑ i, w i * (y i - x i)) ≤
    (∑ i, w i * (6*x i*(1-x i))) ∧
    (∑ i, w i * (|y i - x i| * (1-(y i-x i)))) ≤
    (∑ i, w i * (6*x i*(1-x i)+y i*(1-y i))) := by
  constructor
  · rw [← sum_sub_distrib]
    apply sum_le_sum
    intro i _
    rw [← mul_sub]
    exact mul_le_mul_of_nonneg_left
      (signed_loss (hx i).1 (hx i).2 (hy i).1) (hw i)
  · apply sum_le_sum
    intro i _
    exact mul_le_mul_of_nonneg_left
      (contrast (hx i).1 (hx i).2 (hy i).1 (hy i).2) (hw i)

theorem actual_gain {x y u v : ℝ} (hx : u^2 = x*(1-x))
    (hy : v^2 = y*(1-y)) (hu : 0 ≤ u) (hv : 0 ≤ v)
    (h0 : 0 ≤ x) (h1 : y ≤ 1) :
    2*(y-x)*(1-(y-x)) ≤ u+v := by
  have hu' : u ≤ 1/2 := by nlinarith [sq_nonneg (x-1/2)]
  have hv' : v ≤ 1/2 := by nlinarith [sq_nonneg (y-1/2)]
  nlinarith [mul_nonneg h0 (sub_nonneg.mpr h1),
    mul_nonneg hu (sub_nonneg.mpr hu'), mul_nonneg hv (sub_nonneg.mpr hv')]

end D0RejectionSource
