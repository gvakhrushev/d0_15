import Mathlib.LinearAlgebra.Determinant
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination

/- The two arguments may use different physical channels. The joint
   decision can be arbitrary, after the two alternating projections.
   Only the reduced calibration and not a fixed volume formula is given. -/
namespace D0FourReports

open Module

section Orientation

variable {V : Type*} [AddCommGroup V] [Module ℝ V]
variable {n : Type*} [Fintype n] [DecidableEq n]

theorem pair_forced (e : Basis n ℝ V)
    (f : V [⋀^n]→ₗ[ℝ] (V [⋀^n]→ₗ[ℝ] ℝ)) (u v : n → V) :
    f u v = f e e * e.det u * e.det v := by
  let ev : (V [⋀^n]→ₗ[ℝ] ℝ) →ₗ[ℝ] ℝ :=
    { toFun := fun m => m v
      map_add' := by intros; rfl
      map_smul' := by intros; rfl }
  let g := ev.compAlternatingMap f
  have h : g u = g e * e.det u := by
    conv => lhs; rw [g.eq_smul_basis_det e]
    rfl
  change f u v = f e v * e.det u at h
  have k : f e v = f e e * e.det v := by
    conv => lhs; rw [(f e).eq_smul_basis_det e]
    rfl
  rw [h, k]
  ring

theorem nonzero_calibration (e : Basis n ℝ V)
    (f : V [⋀^n]→ₗ[ℝ] (V [⋀^n]→ₗ[ℝ] ℝ)) (u v : n → V)
    (h : f u v ≠ 0) : f e e ≠ 0 := by
  intro he
  apply h
  rw [pair_forced e f, he, zero_mul, zero_mul]

/-- No accepted repeated letter, tested on the successful amplitudes.
    The output functional can read any one component, including hidden memory. -/
theorem no_duplicate (e : Basis n ℝ V) {W : Type*} [AddCommGroup W] [Module ℝ W]
    (f : MultilinearMap ℝ (fun _ : n => V) W)
    (hz : ∀ (v : n → V) (i j : n), v i = v j → i ≠ j → f v = 0)
    (a : W →ₗ[ℝ] ℝ) (u : n → V) :
    a (f u) = a (f e) * e.det u := by
  let g : V [⋀^n]→ₗ[ℝ] W := { f with map_eq_zero_of_eq' := hz }
  let h := a.compAlternatingMap g
  change h u = h e * e.det u
  conv => lhs; rw [h.eq_smul_basis_det e]
  rfl

/-- A readable component on any input forces one on the old frame. -/
theorem witness (e : Basis n ℝ V) {W : Type*} [AddCommGroup W] [Module ℝ W]
    (f : MultilinearMap ℝ (fun _ : n => V) W)
    (hz : ∀ (v : n → V) (i j : n), v i = v j → i ≠ j → f v = 0)
    (a : W →ₗ[ℝ] ℝ) (u : n → V) (hu : a (f u) ≠ 0) :
    a (f e) ≠ 0 := by
  intro h
  apply hu
  rw [no_duplicate e f hz a u, h, zero_mul]

end Orientation

/-- Polarization using a physical superposition with two nonzero entries. -/
theorem golden_polarization (x y p q : ℝ) (hp : p ≠ 0) (hq : q ≠ 0)
    (h : p*q*x+q*p*y = 0) : x = -y := by
  have hz : p*q*(x+y) = 0 := by linear_combination h
  exact eq_neg_of_add_eq_zero_left ((mul_eq_zero.mp hz).resolve_left (mul_ne_zero hp hq))

/-- The cross term contains exactly one common success overlap. -/
theorem swap_return (p k u v : ℝ) (hp : p+p^2 = 1) :
    1-p^3*(2-2*(k*u*v)) =
      p^2+p^4+2*p^3*k*u*v := by
  linear_combination -(1+p+p^2) * hp

/-- Skewness about one slot suffices for every pair. -/
theorem star_swap (x y z w : ℝ) (a : x = -y) (b : y = -z) (c : z = -w) :
    x = -w := by linarith

/-- Physical rather than assigned overlap when the accepted column is repeated. -/
theorem same_witness_gain (t p : ℝ) (ht : 0 < t) (hp : 0 < p) :
    0 < 2*p^3*t^2 := mul_pos (mul_pos (by linarith) (pow_pos hp _)) (pow_pos ht _)

theorem difference_contrast (x y : ℝ) :
    (x-y)^2 - (x+y)^2 = -4*x*y := by ring


/-- Odd part of a probability, with a common background on both arms. -/
theorem odd (a b c : ℝ) :
    ((a + 2*b + c) - (a - 2*b + c)) / 2 = 2*b := by ring

/-- Joint binary decision including every neutral setting. -/
theorem decision (live even odd inactive : ℝ) (hs : even + odd = live) :
    even + inactive = inactive + (live + (even - odd)) / 2 := by
  rw [← hs]
  ring

theorem ruler (E c k : ℝ) (hc : c^2 = k*E) :
    c^6 = k*(c^4*E) := by
  calc c^6 = c^4*c^2 := by ring
       _ = _ := by rw [hc]; ring

theorem lift (t : ℝ) :
    (t - 4*(t/6))/2 = t/6 ∧ t - 4*(t/6) + 4*(t/6) = t := by
  constructor <;> ring

/-- This is the trace of the independent connection row paired
    with a vector contorsion. No torsion equation is assumed. -/
theorem eliminate (t d w r s : ℝ)
    (h1 : -2*t + 3*d/2 = r) (h2 : (t-3*w)/2 = s) :
    t = 3*w + 2*s ∧ d = 4*w + 8*s/3 + 2*r/3 := by
  constructor <;> linarith

/-- A raw height row is generally nonzero before the independent
    connection is varied. The following is the exact shift in that row. -/
theorem shift (t r w d : ℝ) (h : t = r + 3*d/4) :
    (t - 3*w)/4 = r/4 - 3*(w-d/4)/4 := by rw [h]; ring

theorem crossed (p q : ℝ) :
    2*(p*q + (1-p)*(1-q)) - 1 = (2*p-1)*(2*q-1) := by ring

theorem same_reader (k u v : ℝ) :
    (k*u)*(k*v) = k^2*v*u := by ring

end D0FourReports
