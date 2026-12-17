import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

/-! Algebra of the one-bank comparison.  The identification of the physical
price, the controllable tangent and the invertible block are separate. -/
namespace D0OneBank
open Finset
variable {ι : Type} [Fintype ι]

def pair (u v : ι → ℝ) : ℝ := ∑ i, u i * v i

-- Pull the complete directional price back along an independently testable
-- correction. No equation for the correcting direction was discarded.
theorem pullback (y Cψ Bdx : ι → ℝ) (dP k : ℝ)
    (h : ∀ i, Bdx i = - Cψ i) :
    k * pair y Cψ + (dP + k * pair y Bdx) = dP := by
  have he : pair y Bdx = - pair y Cψ := by
    simp [pair, h, Finset.sum_neg_distrib]
  rw [he]
  ring

theorem each_constraint [DecidableEq ι] (C : ι → ℝ) (k : ℝ) (hk : k ≠ 0)
    (h : ∀ y, k * pair y C = 0) (j : ι) : C j = 0 := by
  have he := (mul_eq_zero.mp (h (fun i => if i = j then 1 else 0))).resolve_left hk
  simpa [pair, ite_mul] using he

-- Solution of the homogeneous adjoint equation via surjectivity of B.
theorem unique_dual [DecidableEq ι] (B : (ι → ℝ) → (ι → ℝ))
    (onto : Function.Surjective B) (a b : ι → ℝ)
    (h : ∀ x, pair a (B x) = pair b (B x)) : a = b := by
  funext j
  obtain ⟨x,hx⟩ := onto (fun i => if i = j then (1:ℝ) else 0)
  have e := h x
  rw [hx] at e
  simpa [pair, mul_ite] using e

-- Symmetric and skew equations at a true link. The general
-- Neumann argument is in the accompanying note.
theorem polar_pair (u v a b : ℝ) (hs : u + v = 0)
    (hk : u - v = a - b) : u = (a-b)/2 ∧ v = (b-a)/2 := by
  constructor <;> linarith

-- Components of two solutions of an affine stationary system interpolate.
theorem interp (u v a b s t z : ℝ)
    (hu : u + a + s*b = 0) (hv : v + a + t*b = 0) :
    ((1-z)*u + z*v) + a + ((1-z)*s+z*t)*b = 0 := by
  linear_combination (1-z)*hu + z*hv

-- H symmetric, Hv=Hw=-b. The two mixed quadratic forms coincide.
theorem same_value (bv bw vv ww vw c : ℝ)
    (hv : bv + vv = 0) (hw : bw + ww = 0)
    (h1 : bv + vw = 0) (h2 : bw + vw = 0) :
    c + bv + vv/2 = c + bw + ww/2 := by linarith


theorem fourth_difference (a b c d e t : ℝ) :
    let f := fun x : ℝ => a+b*x+c*x^2+d*x^3+e*x^4
    f (2*t) - 4*f t + 6*f 0 - 4*f (-t) + f (-2*t) = 24*e*t^4 := by
  dsimp
  ring

-- A free covariance between a duplicate and its dual survives fixing
-- both marginals.
theorem joint_bias (x y r : ℝ) :
    let m := fun s t : ℝ => (1+s*x+t*y+s*t*r)/4
    m 1 1 + m 1 (-1) = (1+x)/2 ∧
    m 1 1 + m (-1) 1 = (1+y)/2 ∧
    m 1 1 + m (-1) (-1) - m 1 (-1) - m (-1) 1 = r := by
  dsimp
  constructor
  · ring
  constructor <;> ring
end D0OneBank
