import Mathlib.Analysis.Calculus.FDeriv.Symmetric
import Mathlib.Analysis.Calculus.FDeriv.Mul
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Module

namespace D0FreeReturn

open Filter Topology

-- Integrability of the extra covector, on a neighborhood of one point.
-- The compatibility condition is tested on actual Frechet derivatives.
theorem no_multiplier {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    {f : E → ℝ} {t : E → E →L[ℝ] ℝ} {x : E}
    (hf : ContDiffAt ℝ 2 f x) (ht : DifferentiableAt ℝ t x)
    (he : fderiv ℝ f =ᶠ[𝓝 x] f • t)
    (u v : E) (hne : fderiv ℝ t x u v ≠ fderiv ℝ t x v u) :
    f x = 0 := by
  have step := (hf.differentiableAt (by norm_num)).hasFDerivAt.smul ht.hasFDerivAt
  have hs := (hf.isSymmSndFDerivAt (by simp)).eq u v
  rw [he.fderiv_eq, step.fderiv, he.eq_of_nhds, show (f • t) x = f x • t x from rfl] at hs
  simp only [ContinuousLinearMap.add_apply, ContinuousLinearMap.smul_apply,
    ContinuousLinearMap.smulRight_apply, smul_eq_mul] at hs
  apply (mul_eq_zero.mp (show f x*(fderiv ℝ t x u v - fderiv ℝ t x v u) = 0 from ?_)).resolve_right
      (sub_ne_zero.mpr hne)
  linear_combination hs

-- The two unknown weights are common on the two orientations of a
-- changed name. The frame equations have been divided by the (positive)
-- common count for the corresponding symmetric matrix entry.
def bit {α : Type*} [DecidableEq α] (x y : α) : ℝ := if x = y then 0 else 1

theorem old_code {ι α : Type*} [DecidableEq α]
    (u v : ι → α) (p m : ℝ) (i j : ι) (diff : u i ≠ u j)
    (live : p ≠ 0 ∨ m ≠ 0)
    (frame : ∀ r s, 2*p*bit (u r) (u s) +
        m*(bit (u r) (v s)+bit (u s) (v r)) = 0) :
    v = u ∧ p+m = 0 := by
  have h := frame i j
  rw [show bit (u i) (u j) = 1 by simp [bit, diff]] at h
  have hm : m ≠ 0 := by
    intro hz
    have hp := live.resolve_right (not_not.mpr hz)
    apply hp
    rw [hz] at h
    linarith
  have eqn : v = u := by
    funext k
    by_contra hn
    have ht := frame k k
    simp [bit, Ne.symm hn] at ht
    apply hm
    linarith
  subst v
  simp only [bit, if_neg diff, if_neg (Ne.symm diff)] at h
  exact ⟨rfl, by linarith⟩

theorem perpendicular (a b u v : ℝ) (h : a^2+b^2 = 1)
    (k : u^2+v^2 = 1) (zero : a*u+b*v = 0) :
    (u = -b ∧ v = a) ∨ (u = b ∧ v = -a) := by
  let r := a*v-b*u
  have hr : r^2 = 1 := by
    calc
      r^2 = (a^2+b^2)*(u^2+v^2)-(a*u+b*v)^2 := by unfold r; ring
      _ = 1 := by rw [h, k, zero]; ring
  have hu : u = -b*r := by unfold r; linear_combination a*zero - u*h
  have hv : v = a*r := by unfold r; linear_combination b*zero - v*h
  rcases mul_eq_zero.mp (show (r-1)*(r+1)=0 by nlinarith) with he | he
  · left
    rw [sub_eq_zero.mp he] at hu hv
    exact ⟨by linarith, by linarith⟩
  · right
    rw [show r = -1 by linarith] at hu hv
    exact ⟨by linarith, by linarith⟩

open Matrix

section
abbrev Mat := Matrix (Fin 4) (Fin 4) ℝ

noncomputable def adjust (g G u : Mat) : Mat := u - (trace (g*u)/2) • G

theorem adjust_trace (g G u : Mat) (h : g*G = 1) :
    trace (g*adjust g G u) = -trace (g*u) := by
  rw [adjust, mul_sub, Matrix.mul_smul, h, trace_sub, trace_smul, trace_one,
    Fintype.card_fin, smul_eq_mul]
  norm_num
  ring

theorem adjust_inv (g G u : Mat) (h : g*G = 1) :
    adjust g G (adjust g G u) = u := by
  rw [adjust, adjust_trace g G u h, adjust]
  module

theorem free_frame (g G d : Mat) (h : g*G = 1) (hr : G*g = 1)
    (hg : gᵀ = g) (hd : dᵀ = d) :
    let c := (-1/2 : ℝ) • (d*g);
    -(c*G+G*cᵀ) = d := by
  dsimp only
  rw [transpose_smul, transpose_mul, hg, hd, Matrix.smul_mul, Matrix.mul_smul,
      mul_assoc, h, mul_one, ← mul_assoc, hr, one_mul]
  module

theorem no_exchange (x y w : Mat) (hx : xᵀ = -x) (hy : yᵀ = -y)
    (anti : x*y = -(y*x)) :
    trace (xᵀ*w*y) = -trace (yᵀ*w*x) := by
  rw [trace_mul_comm _ y, trace_mul_comm _ x, hx, hy, neg_mul, neg_mul,
      mul_neg, mul_neg, ← mul_assoc, ← mul_assoc, anti, neg_mul, neg_neg, trace_neg]

end

theorem invertible_count (a b x y z t : ℝ) (ha : a ≠ 0) (hb : b ≠ 0)
    (e0 : a*(y+z+t) = 0) (e1 : a*x+b*(z+t) = 0)
    (e2 : a*x+b*(y+t) = 0) (e3 : a*x+b*(y+z) = 0) :
    x = 0 ∧ y = 0 ∧ z = 0 ∧ t = 0 := by
  have h := (mul_eq_zero.mp e0).resolve_left ha
  have h1 := (mul_eq_zero.mp (show b*(z-y) = 0 by linarith)).resolve_left hb
  have h2 := (mul_eq_zero.mp (show b*(t-z) = 0 by linarith)).resolve_left hb
  have hz : z = 0 := by linarith
  have ht : t = 0 := by linarith
  rw [hz, ht] at e1
  exact ⟨(mul_eq_zero.mp (show a*x = 0 by linarith)).resolve_left ha, by linarith, hz, ht⟩

theorem perturbed_gauge (q slope : ℝ) (nonzero : slope ≠ 0) :
    q ≠ 0 ∨ q+slope ≠ 0 := by
  by_cases h : q = 0
  · exact Or.inr (by simpa [h] using nonzero)
  exact Or.inl h

end D0FreeReturn
