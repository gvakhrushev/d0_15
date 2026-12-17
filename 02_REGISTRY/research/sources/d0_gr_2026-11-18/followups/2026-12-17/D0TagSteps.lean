import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Data.Real.StarOrdered
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
Finite golden steps. Spectral arithmetic and moving-frame estimates
used to bound the price and the measured return at finite accuracy.
-/

open Matrix
namespace D0TagSteps

def twiceCos {R : Type*} [CommRing R] (x : R) : ℕ → R
  | 0 => 2
  | 1 => x
  | n+2 => x * twiceCos x (n+1) - twiceCos x n

theorem reciprocal {R : Type*} [CommRing R] (u v : R) (h : u*v = 1) (n : ℕ) :
    twiceCos (u+v) n = u^n+v^n := by
  induction n using Nat.twoStepInduction with
  | zero => simp [twiceCos]; ring
  | one => simp [twiceCos]
  | more n ih step =>
    rw [twiceCos, step, ih]
    calc
      _ = u^(n+2) + v^(n+2) + (u*v-1)*(u^n+v^n) := by ring
      _ = _ := by rw [h, sub_self, zero_mul, add_zero]

theorem factor {R : Type*} [CommRing R] (u v s : R)
    (h : u*v = 1) (root : u+v = 2-4*s) :
    16*s*(1-s) = -(u-v)^2 := by
  have hsq := congrArg (fun x : R => x^2) root
  change (u+v)^2 = (2-4*s)^2 at hsq
  calc
    _ = 4-(2-4*s)^2 := by ring
    _ = -(u-v)^2 := by rw [← hsq, show 4 = 4*(u*v) by rw [h, mul_one]]; ring

theorem reflected_plane {R : Type*} [CommRing R] (q w : R) :
    (w-(1-2*q))*(w-(1-2*q))+4*q*(1-q) = w^2-(2-4*q)*w+1 := by
  ring

theorem two_roots {R : Type*} [CommRing R] (u v q : R) (L : ℕ)
    (h : u*v = 1) (link : twiceCos (u+v) L = 2-4*q) :
    (u^L)^2-(2-4*q)*u^L+1 = 0 := by
  rw [← link, reciprocal u v h]
  have hp : u^L*v^L = 1 := by rw [← mul_pow, h, one_pow]
  calc
    _ = 1-u^L*v^L := by ring
    _ = 0 := by rw [hp, sub_self]

theorem golden_bound (f : ℝ) (eq : f^2 = f+1) :
    (3/16 : ℝ)*(1/4)*(f^6/4)^2 < 1 := by
  have small : f < 5/3 := by
    by_contra! h
    nlinarith [sq_nonneg (f-5/3)]
  have a : f^3 = 2*f+1 := by nlinarith [congrArg (fun t => f*t) eq]
  have b : f^6 = 8*f+5 := by
    rw [show f^6=(f^3)^2 by ring, a]
    nlinarith
  rw [b]
  nlinarith

/-- The four absolute values of a nonzero algebraic integer
cannot lie in the indicated spectral boxes. -/
theorem obstruction (f a b c d : ℝ) (n : ℕ) (hn : n ≠ 0)
    (eq : f^2 = f+1) (hb : 0 ≤ b) (hc : 0 ≤ c) (hd : 0 ≤ d)
    (real1 : a ≤ (3/16)^n) (real2 : b ≤ (1/4)^n)
    (imag1 : c ≤ (f^6/4)^n) (imag2 : d ≤ (f^6/4)^n)
    (arith : 1 ≤ a*b*(c*d)) : False := by
  have h₁ := mul_le_mul real1 real2 hb (by positivity)
  have h₂ := mul_le_mul imag1 imag2 hd (by positivity)
  have top := mul_le_mul h₁ h₂ (mul_nonneg hc hd) (by positivity)
  rw [← mul_pow, ← mul_pow, ← mul_pow, ← sq] at top
  exact (not_lt.mpr (arith.trans top)) (pow_lt_one₀ (by positivity) (golden_bound f eq) hn)

section Frames

variable {d r : Type*} [Fintype d] [Fintype r] [DecidableEq r]

noncomputable def chord (A : Matrix r r ℝ) : ℝ := trace A - trace (A*A)/4

omit [Fintype d] in
theorem frame_step (S : Matrix r r ℝ) :
    chord ((1-S)+(1-S)) = trace (1-S*S) := by
  simp only [chord, Matrix.add_mul, Matrix.mul_add, Matrix.sub_mul,
    Matrix.mul_sub, Matrix.one_mul, Matrix.mul_one, trace_add, trace_sub]
  ring

omit [Fintype d] in
theorem chord_gap (A B T : Matrix r r ℝ) (h : B = (1-T)+(1-T)) :
    chord A - chord B = trace (T*(A-B)) - trace ((A-B)*(A-B))/4 := by
  rw [h]
  simp only [chord, Matrix.add_mul, Matrix.mul_add, Matrix.sub_mul, Matrix.mul_sub,
    Matrix.one_mul, Matrix.mul_one, trace_add, trace_sub]
  rw [trace_mul_comm A T]
  ring

omit [DecidableEq r] [Fintype r] in
theorem increments (A B : Matrix d r ℝ) :
    Aᴴ*A - Bᴴ*B = (A-B)ᴴ*A+Bᴴ*(A-B) := by
  rw [conjTranspose_sub, Matrix.sub_mul, Matrix.mul_sub]
  abel

omit [Fintype r] in
theorem isometry_diff (X Y : Matrix d r ℝ) (hx : Xᴴ*X=1) (hy : Yᴴ*Y=1) :
    Yᴴ*(X-Y)+(X-Y)ᴴ*Y = -((X-Y)ᴴ*(X-Y)) := by
  simp only [conjTranspose_sub, Matrix.mul_sub, Matrix.sub_mul, hx, hy]
  abel

omit [DecidableEq r] in
theorem hidden_overlap (X Y : Matrix d r ℝ) (Q Z : Matrix d d ℝ)
    [DecidableEq d] (C : Matrix r r ℝ) (step : Q*X = Y*C)
    (orth : Xᴴ*Z = 0) :
    Cᴴ*(Yᴴ*Z) = -(Xᴴ*((1-Qᴴ)*Z)) := by
  rw [← Matrix.mul_assoc, ← conjTranspose_mul, ← step, conjTranspose_mul,
      Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, orth, Matrix.mul_assoc]
  abel

end Frames

/-- Green identity on one interior column with its ideal chord. -/
theorem green_row (u v w a b c t : ℝ) (rec : a+c = 2*t*b) :
    (v-u)*(b-a)+(w-v)*(c-b) =
       2*(1-t)*v*b - u*(b-a) + w*(c-b) := by
  linear_combination -v * rec

/-- Energy controls the frame even when the extra ranks grow. -/
theorem frame_bound (inc gap first loss extra : ℝ) (hi : 0 ≤ inc)
    (eq : gap = first - loss + extra)
    (slope : 19/45*inc ≤ first)
    (estimate : loss ≤ 64/225*inc)
    (add : 0 ≤ extra) : inc ≤ 8*gap := by
  linarith

theorem increment_square (n x bound v : ℝ)
    (hb : 0 ≤ bound) (hx : x ≤ n*v) (hv : 0 ≤ v)
    (small : n*bound ≤ 5/9) :
    4/9*v ≤ v - bound*x := by
  nlinarith [mul_le_mul_of_nonneg_left hx hb, mul_le_mul_of_nonneg_right small hv]

theorem extra_loss (a b f : ℝ) (decomp : f = a+b)
    (estimate : b ≤ a) : f ≤ 2*a := by linarith

theorem nesting (x y u v : ℝ) (hx : x ≤ 4*u)
    (hy : y ≤ 6*u) (hv : v ≤ 3*y/2) : x+v ≤ 13*u := by
  linarith

/-- A two-sided probe on a nonnegative gap controls the whole first variation. -/
theorem derivative_bound (a s f c : ℝ) (hs : 0 < s)
    (pos : 0 ≤ f+s*a+c*s^2/2) (neg : 0 ≤ f-s*a+c*s^2/2) :
    |a| ≤ f/s+c*s/2 := by
  rw [div_add' _ _ _ hs.ne']
  rw [le_div_iff₀ hs, show |a| * s = |a*s| by rw [abs_mul, abs_of_pos hs], abs_le]
  constructor <;> linarith

theorem separation (u L v gap : ℝ) (hL : 0 < L)
    (arith : u^2/16 ≤ v) (analytic : v ≤ 32*L^2*gap) :
    u^2/(512*L^2) ≤ gap := by
  rw [div_le_iff₀ (by positivity : 0 < 512*L^2)]
  linarith

/-- A moving reference for one input does not remove the independent response
of the other inputs. Their residuals must be tested separately. -/
theorem two_lifts (field normal tangent speed fieldStep angleStep : ℝ)
    (f : tangent = field + speed * normal)
    (e : |tangent| ≤ fieldStep) (a : |normal| ≤ angleStep) :
    |field| ≤ fieldStep + |speed| * angleStep := by
  calc
    _ = |tangent - speed * normal| := by rw [f, add_sub_cancel_right]
    _ ≤ |tangent| + |speed * normal| := abs_sub _ _
    _ ≤ _ := by rw [abs_mul]; exact add_le_add e (mul_le_mul_of_nonneg_left a (abs_nonneg _))

theorem two_scales (L t g : ℝ) (hL : 0 < L) (ht : 0 < t)
    (hg : 0 < g) :
    L^2 * (t/L^2) = t ∧ L^2 * (t/L^2)^4 / t = t^3/L^6 ∧
    (g*L)*(t/L^2)/g = t/L := by
  constructor
  · field_simp
  constructor <;> field_simp

end D0TagSteps
