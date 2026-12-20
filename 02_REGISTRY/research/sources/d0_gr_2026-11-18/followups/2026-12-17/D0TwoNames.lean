import Mathlib.LinearAlgebra.Basis.Defs
import Mathlib.LinearAlgebra.Determinant
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.LinearCombination

namespace D0TwoNames

open Module

section
variable {V W I J : Type*} [AddCommGroup V] [Module ℝ V]
  [AddCommGroup W] [Module ℝ W]

theorem one_family (b : Basis I ℝ V) (t : I) (d : V →ₗ[ℝ] ℝ)
    (hit : d (b t) = 1) (miss : ∀ k, k ≠ t → d (b k) = 0)
    (F : V →ₗ[ℝ] W) (zero : ∀ k, k ≠ t → F (b k) = 0) (v : V) :
    F v = d v • F (b t) := by
  have h : F = d.smulRight (F (b t)) := by
    apply b.ext
    intro k
    by_cases hk : k = t
    · subst k
      simp [hit]
    · simp [zero k hk, miss k hk]
  exact DFunLike.congr_fun h v

theorem both_names (b : Basis I ℝ V) (good : Basis J ℝ V) (t : I)
    (d : V →ₗ[ℝ] ℝ)
    (hit : d (b t) = 1) (miss : ∀ k, k ≠ t → d (b k) = 0)
    (F : V →ₗ[ℝ] (V →ₗ[ℝ] W))
    (left : ∀ k, k ≠ t → ∀ j, F (b k) (good j) = 0)
    (right : ∀ k, k ≠ t → F (b t) (b k) = 0) (x y : V) :
    F x y = (d x * d y) • F (b t) (b t) := by
  have first : ∀ k, k ≠ t → F (b k) = 0 := by
    intro k hk
    apply good.ext
    intro j
    exact left k hk j
  rw [one_family b t d hit miss F first x, LinearMap.smul_apply,
      one_family b t d hit miss (F (b t)) right y, mul_smul]

theorem measured_nonzero (b : Basis I ℝ V) (good : Basis J ℝ V) (t : I)
    (d : V →ₗ[ℝ] ℝ)
    (hit : d (b t) = 1) (miss : ∀ k, k ≠ t → d (b k) = 0)
    (F : V →ₗ[ℝ] (V →ₗ[ℝ] W))
    (left : ∀ k, k ≠ t → ∀ j, F (b k) (good j) = 0)
    (right : ∀ k, k ≠ t → F (b t) (b k) = 0) (x y : V) (h : F x y ≠ 0) :
    F (b t) (b t) ≠ 0 := by
  intro z
  exact h (by rw [both_names b good t d hit miss F left right, z, smul_zero])

end

theorem no_false {I : Type*} (s : Finset I) (w e : I → ℝ)
    (pos : ∀ i ∈ s, 0 < w i) (he : ∀ i ∈ s, 0 ≤ e i) :
    (∑ i ∈ s, w i * e i) = 0 ↔ ∀ i ∈ s, e i = 0 := by
  rw [Finset.sum_eq_zero_iff_of_nonneg (fun i hi => mul_nonneg (pos i hi).le (he i hi))]
  exact ⟨fun h i hi => (mul_eq_zero.mp (h i hi)).resolve_left (pos i hi).ne',
    fun h i hi => by rw [h i hi, mul_zero]⟩

theorem marked_overlap (B : Type*) [AddCommGroup B] [Module ℝ B]
    (g : B →ₗ[ℝ] (B →ₗ[ℝ] ℝ)) (w : B) (x y u v : ℝ) :
    g ((x*y) • w) ((u*v) • w) = (x*y*u*v)*g w w := by
  rw [map_smul, map_smul, LinearMap.smul_apply]
  simp only [smul_eq_mul]
  ring

theorem mask_signal (p a q : ℝ) (h : p+p^2=1) :
    p*(a+2*p^3*q)+p^2*a = a+2*p^4*q := by
  linear_combination a*h

theorem match_support (p : ℝ) (h : p+p^2=1) :
    p^2+p^3 = p := by linear_combination p*h

theorem calibration_rate (p b a r u : ℝ) (hp : 0 < p) (ha : 0 < a)
    (joint : u = p^2*b+p^3*(p^2*a*r)) : (u-p^2*b)/(p^5*a) = r := by
  rw [joint]
  field_simp
  ring

theorem first_and_last (b u v : ℝ) (j : ℝ → ℝ) :
    j b+j (1-b)+j (u+(1-u))+j (v+(1-v)) =
      2*j 1 + (j b+j (1-b)) := by
  rw [show u+(1-u)=1 by ring, show v+(1-v)=1 by ring]
  ring

theorem exact_four {I : Type*} [Fintype I] (a : ℝ) (f g : I → ℝ) :
    (∑ i, a * f i * g i) = a * ∑ i, f i * g i := by
  simp only [Finset.mul_sum, mul_assoc]

theorem frame_inverse (k c e : ℝ) (h : c^2 = k*e^3) :
    c^14 = k*(c^4*e)^3 := by
  calc
    c^14 = c^12*c^2 := by ring
    _ = _ := by rw [h]; ring

theorem volume_match (x y u v k a b : ℝ)
    (hy : y ≠ 0) (hu : u ≠ 0) (hk : k ≠ 0)
    (h : x^4 = k*u^3) :
    a*u*v^2*b = (a/k*(v/u)^2*y^3/x^3)*(x^7/y^3*b) := by
  field_simp
  rw [h]
  ring

theorem rank_factor (z : ℝ) : 1 + (z+12)/2 = 7+z/2 := by ring

theorem error_product (x y a b : ℝ) :
    (x+a)*(y+b)-x*y = x*b+a*y+a*b := by ring

end D0TwoNames
