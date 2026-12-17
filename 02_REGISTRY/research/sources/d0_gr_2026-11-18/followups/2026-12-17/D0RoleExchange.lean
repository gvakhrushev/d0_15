import Mathlib.LinearAlgebra.Determinant
import Mathlib.LinearAlgebra.Matrix.NonsingularInverse
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring

namespace D0RoleExchange

open Matrix

section
variable {ι V : Type*} [DecidableEq ι]
variable [AddCommGroup V] [Module ℝ V]
variable (f : MultilinearMap ℝ (fun _ : ι => V) ℝ)

theorem duplicate_zero
    (shear : ∀ x i j, i ≠ j → f (Function.update x i (x i+x j)) = f x)
    (x : ι → V) (i j : ι) (he : x i = x j) (hne : i ≠ j) : f x = 0 := by
  have h := shear x i j hne
  rw [← he, f.map_update_add, Function.update_eq_self] at h
  linarith

variable [Fintype ι]

theorem calibrated_volume
    (shear : ∀ x i j, i ≠ j → f (Function.update x i (x i+x j)) = f x)
    (e : Module.Basis ι ℝ V) (x : ι → V) :
    f x = f e * (e.toMatrix x).det := by
  let a : AlternatingMap ℝ V ℝ ι := ⟨f, duplicate_zero f shear⟩
  have h := congrArg (fun z : AlternatingMap ℝ V ℝ ι => z x)
    (AlternatingMap.eq_smul_basis_det e a)
  simpa only [AlternatingMap.smul_apply, smul_eq_mul, Module.Basis.det_apply] using h

theorem repeated_index (F : (ι → ι) → ℝ)
    (reflect : ∀ x k, (∀ i, x i ≠ k) → F x = -F x) (x : ι → ι)
    (i j : ι) (h : x i = x j) (hne : i ≠ j) : F x = 0 := by
  by_contra hne0
  have onto : Function.Surjective x := by
    intro k
    by_contra miss
    have h₁ := reflect x k (fun a ha => miss ⟨a, ha⟩)
    exact hne0 (by linarith)
  exact hne (Finite.injective_iff_surjective.mpr onto h)

theorem future_readings (M : Matrix ι ι ℝ) :
    (∀ u v, (∀ z, u ⬝ᵥ M *ᵥ z = v ⬝ᵥ M *ᵥ z) → u = v) ↔ M.det ≠ 0 := by
  rw [← isUnit_iff_ne_zero, ← Matrix.isUnit_iff_isUnit_det,
      ← Matrix.vecMul_injective_iff_isUnit]
  constructor
  · intro h u v e
    refine h u v (fun z => ?_)
    rw [dotProduct_mulVec, dotProduct_mulVec]
    change u ᵥ* M = v ᵥ* M at e
    rw [e]
  · intro h u v he
    apply h
    funext i
    have e := he (Pi.single i 1)
    simpa only [dotProduct_mulVec, dotProduct_single, mul_one] using e

theorem recover_mix (M : Matrix ι ι ℝ) (hd : M.det ≠ 0) (v : ι → ℝ) :
    M⁻¹ *ᵥ (M *ᵥ v) = v ∧ M *ᵥ (M⁻¹ *ᵥ v) = v := by
  have h := isUnit_iff_ne_zero.mpr hd
  rw [mulVec_mulVec, mulVec_mulVec, nonsing_inv_mul M h, mul_nonsing_inv M h,
      one_mulVec]
  exact ⟨rfl, rfl⟩

end

theorem balanced_columns {a b c d : ℕ} (h : a+b+c+d = 4)
    (hab : a = b) (hbc : b = c) (hcd : c = d) :
    a = 1 ∧ b = 1 ∧ c = 1 ∧ d = 1 := by omega

theorem boost_pair (x y : ℝ) (test : 5*3*x + 3*5*y = 0) :
    x = -y := by linarith

theorem drop_even (a b : ℝ) (h : a+b = a-b) : b = 0 := by linarith

theorem common_gain (a b : ℝ) (h : a*1+b*(-1) = 0) :
    a = b := by linarith

theorem ordered_pair (a b c d r s : ℝ) :
    a*c*r + b*d*(-r) + a*d*s + b*c*(-s) =
    (a*c-b*d)*r+(a*d-b*c)*s := by ring

theorem signed_mixing {c : ℝ} (hc : c ≠ 0) (x u y a b : ℝ) :
    c^2*x + c^2*(c*u)*((a*y+b)/c^3) = c^2*x + u*(a*y+b) := by
  field_simp

theorem endpoint_unit {c d l : ℝ} (hc : c ≠ 0) (hd : d ≠ 0)
    (hl : l ≠ 0) (a : ℝ) : (a/d)/(l/c) = c/d*(a/l) := by
  field_simp

theorem half_step {x y : ℝ} (hy : y ≠ 0) (a e f : ℝ) :
    (x*e + x/y*a*(y*f))/2 = x*((e+a*f)/2) := by
  field_simp

theorem axial_constraint (k p u w : ℝ)
    (trace : p-2*k*u = w) (axial : u = 2*k*p) :
    (1-4*k^2)*p = w ∧ (1-4*k^2)*u = 2*k*w := by
  subst u
  constructor
  · linarith
  · have h : (1-4*k^2)*p = w := by linarith
    rw [← h]
    ring

theorem axial_value (k p u : ℝ) (axial : u = 2*k*p) :
    (1-4*k^2)*(-3*p^2+3*u^2) = -3*(p-2*k*u)^2 := by
  rw [axial]
  ring

theorem axial_failure (p u w : ℝ)
    (trace : p-2*(1/2)*u = w) (axial : u = 2*(1/2)*p) : w = 0 := by
  linarith

theorem detector_gauge {ι : Type*} [Fintype ι] [DecidableEq ι]
    (L R dL dR : Matrix ι ι ℝ) (left : R*L=1)
    (compat : dL*R + L*dR=0) : dL = -(L*dR)*L := by
  calc
    dL = dL*(R*L) := by rw [left, mul_one]
    _ = (dL*R)*L := (mul_assoc dL R L).symm
    _ = -(L*dR)*L := by rw [eq_neg_of_add_eq_zero_left compat]

theorem complementary_slots {ι : Type*} [Fintype ι] (u v x y : ι → ℝ) :
    (u ⬝ᵥ x)*(v ⬝ᵥ y) - (v ⬝ᵥ x)*(u ⬝ᵥ y) =
    ∑ i, ∑ j, (u i*v j-v i*u j)*x i*y j := by
  simp only [dotProduct, Finset.sum_mul]
  simp only [Finset.mul_sum, ← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  refine Finset.sum_congr rfl (fun j _ => ?_)
  ring


theorem directed_shift (s x y a b i j : ℝ) :
    (s/2*(s*a + s*b+s^2*j/2) + s^2*x)
      - (s/2*(s*b+s*a-s^2*i/2) + s^2*y)
      - s^3*(i+j) =
      s^2*(x-y-3*s*(i+j)/4) := by
  ring

theorem directed_rotation (s a b u : ℝ) :
    (s*a + (s*b+s^2*u/2)) - (s*b + (s*a-s^2*u/2)) = s^2*u := by
  ring

theorem local_calibration {B T Z : Type*} [AddCommGroup B] [Module ℝ B]
    [AddCommGroup T] [Module ℝ T] (L : B ≃ₗ[ℝ] T) (q : Z → T) :
    Function.Bijective (fun p : Z × B => (p.1, L p.2 - q p.1)) := by
  constructor
  · rintro ⟨z, b⟩ ⟨w, c⟩ h
    have h₁ : z = w := congrArg Prod.fst h
    subst w
    have h₂ : L b - q z = L c - q z := congrArg Prod.snd h
    have h₃ : b = c := L.injective (sub_left_inj.mp h₂)
    rw [h₃]
  · rintro ⟨z, t⟩
    exact ⟨(z, L.symm (t+q z)), by simp⟩

theorem higher_term (a b f g x : ℝ) :
    f*(x+a)-g*(x+b)+(g-f)*x = f*a-g*b := by
  ring

end D0RoleExchange
