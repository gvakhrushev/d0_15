import Mathlib.Data.Matrix.Mul
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
Scalar and operator identities for the prefix endpoint construction.
The branch law, carrier and cut hypotheses are explicit.
-/

namespace D0PrefixEndpoints

/-- The two direct columns have unknown coarse coefficients u,w and
subtractions v,z. Comparing on the constant and checking the B component
of the transpose pins the coefficients. -/
theorem no_leak (a p u w v z : ℝ) (ha : 0 < a) (hp : 0 < p)
    (mass : p + p^2 = 1)
    (aa : a * v = p * w * a) (ab : p * z = p * w * p)
    (back : a * w - a * p * z = a * p * u) :
    w = u ∧ v = p * u ∧ z = p * u := by
  have v0 : v = p * w := by
    apply mul_left_cancel₀ ha.ne'
    linear_combination aa
  have z0 : z = p * w := by
    apply mul_left_cancel₀ hp.ne'
    linear_combination ab
  have e : w = u := by
    apply mul_left_cancel₀ (mul_pos ha hp).ne'
    linear_combination back + a * p * z0 + a * w * mass
  exact ⟨e, by rw [v0, e], by rw [z0, e]⟩

/-- The cancellation relation at unused addresses fixes the odds,
without fixing the overall normalization or assuming a gate angle. -/
theorem odds (p x y : ℝ) (mass : p + p^2 = 1)
    (hx : 0 < x) (h : x * (x-y) = p * (x*y)) :
    y = p * x := by
  have e : x-y = p*y := by
    apply mul_left_cancel₀ hx.ne'
    linear_combination h
  linear_combination -p * e - y * mass

theorem absolute_scale (p u t : ℝ) (mass : p + p^2 = 1)
    (hu : 0 < u) (ht : t = p*u) (norm : p * u^2 + t^2 = 1) :
    u = 1 ∧ t = p := by
  have e : u^2 = 1 := by
    rw [ht] at norm
    linear_combination norm - u^2 * mass
  have h : u = 1 := by nlinarith
  exact ⟨h, by rw [ht, h, mul_one]⟩

/-- Coupling to the same terminal prefix A in different roles
rules out a relative factor for the passive embedding. -/
theorem same_address (p u w v t : ℝ) (mass : p + p^2 = 1) (hu : 0 < u)
    (e : w = u) (hv : v = p*u) (ht : t = p*w) (norm : p*u^2+t^2=1) :
    u = 1 ∧ w = 1 ∧ v = p ∧ t = p := by
  obtain ⟨h, h'⟩ := absolute_scale p u t mass hu (by rw [ht, e]) norm
  exact ⟨h, e.trans h, by rw [hv, h, mul_one], h'⟩

/-- Half of the mixed Gram condition for direct and crossed routes. -/
theorem mixed (u w a p : ℝ) (ha : a^2 = p) (mass : p + p^2 = 1)
    (e : w = u) :
    a * (a*p*u) + p * (p^2*u) = a * (a*w) := by
  rw [e]
  linear_combination (p-1)*u * ha + p*u * mass

open Matrix

/-- Transfer of the entire quadratic return uses the forward equation
and the actual leakage map. It requires no inverse of a state preparation. -/
theorem return_eq {I J K : Type} [Fintype I] [Fintype J] [Fintype K]
    [DecidableEq J] (E : Matrix K J ℝ) (A : Matrix J I ℝ) (B : Matrix K I ℝ)
    (hE : Eᵀ * E = 1) (h : B = E * A) :
    Bᵀ * B = Aᵀ * A := by
  rw [h, Matrix.transpose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc Eᵀ E,
    hE, Matrix.one_mul]

theorem rank_budget (q d extra : ℝ) (hq : 0 ≤ q) (hq' : q ≤ 1/16)
    (hd : 0 < d) (he : extra ≤ d * q * (2 + 1/(1-q))) :
    extra ≤ 4 * d * q := by
  have hx : 1/(1-q) ≤ (2 : ℝ) := by
    apply (div_le_iff₀ (show 0 < 1-q by linarith)).2
    linarith
  calc
    _ ≤ _ := he
    _ ≤ d * q * 4 := mul_le_mul_of_nonneg_left (by linarith) (mul_nonneg hd.le hq)
    _ = _ := by ring

end D0PrefixEndpoints

namespace D0PrefixEndpoints

/-- After fixing the signs, a single forward input leaves one overlap.
The two premises below are Bessel's inequality and the unit vector bound. -/
theorem hidden_record (p variance overlap dist2 : ℝ)
    (hp : 0 < p) (h : (p^2*(overlap-1))^2 ≤ p * variance)
    (dist : dist2 = 2*(1-overlap)) :
    p^3 * dist2^2 ≤ 4 * variance := by
  apply le_of_mul_le_mul_left _ hp
  rw [dist]
  linear_combination 4 * h

theorem correction (p m : ℝ)
    (e : (1+p)^2 + 1 - 2*(1+p)*m = p^2) (hp : 0 < p) :
    m = 1 := by
  apply mul_left_cancel₀ (show (2*(1+p)) ≠ 0 by linarith)
  linear_combination -e

theorem leakage (p xi : ℝ) (mass : p+p^2=1) :
    p + 2*p^2*(1-xi) + 2*p^2*(1-xi) + p^2 =
    1 + 4*p^2*(1-xi) := by
  linear_combination mass

end D0PrefixEndpoints

namespace D0PrefixEndpoints

/-- After the copied report, X is a controlled flip, B the actual reverse
bank and H the helper rotation. K and L are the two paid inverses. -/
theorem cancel_helper {M : Type*} [Monoid M] (B H L K X W : M)
    (hk : K * H = 1) (hl : L * B = 1) (hx : X * X = 1) :
    X * (L * (K * (H * (B * (X * W))))) = W := by
  rw [← mul_assoc K H, hk, one_mul, ← mul_assoc L B, hl, one_mul,
      ← mul_assoc X X, hx, one_mul]

/-- A common frame on consecutive stages gives exact covariance of the
square transport. Birth frames and the return must be checked separately. -/
theorem stage_frame {M : Type*} [Monoid M] (U V P Q R S : M)
    (left : R * U = P) (right : S = V * Q) :
    (S * R) * U = V * (Q * P) := by
  rw [mul_assoc, left, right, mul_assoc]

end D0PrefixEndpoints
