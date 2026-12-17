import Mathlib.Analysis.Matrix.Order
import Mathlib.Analysis.Complex.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
Finite-dimensional rigidity for a fixed raw matrix. A diagonal degree
is attached to a port, which may stand for several Spin coordinates.
The hypotheses on the peripheral modes of the reference are separate
from the behaviour of the actual step.
-/

open Matrix
open scoped ComplexOrder
namespace D0TagRigidity

variable {n k : Type*} [Fintype n] [DecidableEq n]

/-- Equality in contraction at a unit-circle eigenvalue gives the
reverse equation for the very same vector. -/
theorem peripheral (T : Matrix n n ℂ) (v : n → ℂ) (c : ℂ)
    (cap : PosSemidef (1 - Tᴴ*T)) (unit : star c * c = 1)
    (forward : T *ᵥ v = c • v) : Tᴴ *ᵥ v = star c • v := by
  have sat : (1 - Tᴴ*T) *ᵥ v = 0 := by
    apply (cap.dotProduct_mulVec_zero_iff v).mp
    rw [sub_mulVec, one_mulVec, dotProduct_sub, ← mulVec_mulVec, dotProduct_mulVec,
      ← star_mulVec, forward, star_smul, smul_dotProduct, dotProduct_smul,
      smul_smul, unit, one_smul, sub_self]
  rw [sub_mulVec, one_mulVec, ← mulVec_mulVec, forward, mulVec_smul, sub_eq_zero] at sat
  exact (show star c • v = Tᴴ *ᵥ v from by
    calc
      _ = star c • c • (Tᴴ *ᵥ v) := congrArg (fun w => star c • w) sat
      _ = _ := by rw [smul_smul, unit, one_smul]).symm

/-- A congruence splits a saturated mode into two opposite modes of U. -/
theorem opposite (U T S R : Matrix n n ℂ) (v : n → ℂ) (c : ℂ)
    (hu : U * Uᴴ = 1) (hs : Sᴴ = S) (inv : R*S = 1) (same : T = S*U*S)
    (cap : PosSemidef (1 - Tᴴ*T)) (unit : star c * c = 1)
    (forward : T *ᵥ v = c • v) :
    U *ᵥ (S *ᵥ v + R *ᵥ v) = c • (S *ᵥ v + R *ᵥ v) ∧
    U *ᵥ (S *ᵥ v - R *ᵥ v) = (-c) • (S *ᵥ v - R *ᵥ v) := by
  have back := peripheral T v c cap unit forward
  have a : U *ᵥ (S *ᵥ v) = c • (R *ᵥ v) := by
    have h := congrArg (fun x => R *ᵥ x) forward
    dsimp only at h
    rwa [same, mulVec_mulVec, ← Matrix.mul_assoc, ← Matrix.mul_assoc, inv,
      one_mul, ← mulVec_mulVec, mulVec_smul] at h
  have b : Uᴴ *ᵥ (S *ᵥ v) = star c • (R *ᵥ v) := by
    have h := congrArg (fun x => R *ᵥ x) back
    dsimp only at h
    rwa [same, conjTranspose_mul, conjTranspose_mul, hs, mulVec_mulVec,
      ← Matrix.mul_assoc, inv, one_mul, ← mulVec_mulVec, mulVec_smul] at h
  have d : U *ᵥ (R *ᵥ v) = c • (S *ᵥ v) := by
    have h := congrArg (fun x => c • U *ᵥ x) b
    dsimp only at h
    rw [mulVec_mulVec, hu, one_mulVec, mulVec_smul, smul_smul, mul_comm c, unit,
        one_smul] at h
    exact h.symm
  constructor
  · rw [mulVec_add, a, d, smul_add, add_comm]
  · rw [mulVec_sub, a, d, neg_smul, smul_sub, neg_sub]

noncomputable def weights (port : n → k) (s : k → ℝ) : Matrix n n ℂ :=
  diagonal (fun i => (s (port i) : ℂ))

noncomputable def ratio (x : ℝ) : ℝ := (x - x⁻¹) / (x + x⁻¹)

theorem reciprocal (x y : ℝ) (hx : 0 < x) (hy : 0 < y)
    (h : ratio x = -ratio y) : x*y = 1 := by
  unfold ratio at h
  have sumx : 0 < x+x⁻¹ := by positivity
  have sumy : 0 < y+y⁻¹ := by positivity
  rw [← neg_div, div_eq_div_iff sumx.ne' sumy.ne'] at h
  field_simp at h
  nlinarith [mul_pos hx hy, sq_nonneg (x*y - 1)]

omit [DecidableEq n] in
/-- Tested solely on U. Real pointwise multiples of an opposite pair
must alternate along each occupied entry of the reference. -/
def Rigid (port : n → k) (U : Matrix n n ℂ) : Prop :=
  ∀ (u w : n → ℂ) (c : ℂ) (d : k → ℝ), u ≠ 0 → star c * c = 1 →
    U *ᵥ u = c • u → U *ᵥ w = (-c) • w →
    (∀ i, w i = (d (port i) : ℂ) * u i) →
    ∀ i j, U i j ≠ 0 → d (port i) = -d (port j)

/-- No unitary hypothesis on T, no equality of the degrees and no
assumption that the diagonal rescaling is algebraic. -/
theorem forced_step (port : n → k) (s : k → ℝ) (pos : ∀ a, 0 < s a)
    (U T : Matrix n n ℂ) (hu : U * Uᴴ = 1) (hr : Rigid port U)
    (same : T = weights port s * U * weights port s)
    (cap : PosSemidef (1 - Tᴴ*T)) (v : n → ℂ) (c : ℂ) (nv : v ≠ 0)
    (unit : star c * c = 1) (forward : T *ᵥ v = c • v) : T = U := by
  let S := weights port s
  let R := weights port (fun a => (s a)⁻¹)
  have hs : Sᴴ = S := by
    ext i j
    by_cases h : i = j
    · subst j
      simp [S, weights]
    · simp [S, weights, h, Ne.symm h]
  have inv : R*S = 1 := by
    unfold R S weights
    rw [diagonal_mul_diagonal]
    have heq : (fun i => (((s (port i))⁻¹ : ℝ) : ℂ) * (s (port i) : ℂ)) =
        (fun _ : n => (1:ℂ)) := by
      funext i
      simp [ne_of_gt (pos (port i))]
    rw [heq, diagonal_one]
  have pair := opposite U T S R v c hu hs inv same cap unit forward
  have nz : S *ᵥ v + R *ᵥ v ≠ 0 := by
    intro hz
    apply nv
    funext i
    have hi := congrFun hz i
    simp only [S, R, weights, Pi.add_apply, mulVec_diagonal, Pi.zero_apply,
      ← add_mul, ← Complex.ofReal_add] at hi
    have hpos : 0 < s (port i) + (s (port i))⁻¹ := by
      exact add_pos (pos _) (inv_pos.mpr (pos _))
    exact (mul_eq_zero.mp hi).resolve_left (Complex.ofReal_ne_zero.mpr hpos.ne')
  have point (i : n) :
      (S *ᵥ v - R *ᵥ v) i = (ratio (s (port i)) : ℂ) * (S *ᵥ v + R *ᵥ v) i := by
    have hpos : 0 < s (port i) + (s (port i))⁻¹ :=
      add_pos (pos _) (inv_pos.mpr (pos _))
    simp only [S, R, weights, Pi.sub_apply, Pi.add_apply, mulVec_diagonal,
      ← sub_mul, ← add_mul, ← Complex.ofReal_sub, ← Complex.ofReal_add,
      ← mul_assoc, ← Complex.ofReal_mul, ratio, div_mul_cancel₀ _ hpos.ne']
  have alt := hr _ _ c (fun a => ratio (s a)) nz unit pair.1 pair.2 point
  rw [same]
  ext i j
  rw [weights, mul_diagonal, diagonal_mul]
  by_cases h : U i j = 0
  · simp [h]
  have pr := reciprocal _ _ (pos _) (pos _) (alt i j h)
  rw [mul_right_comm, ← Complex.ofReal_mul, pr, Complex.ofReal_one, one_mul]

omit [DecidableEq n] in
/-- The first admission probability is rank divided by the full width.
A strict gap of one in the trace units already excludes an extra port. -/
theorem first_admission (P E : Matrix n n ℂ) (r : ℕ)
    (inc : PosSemidef (P-E)) (rank : trace (P-E) = (r:ℂ))
    (small : (trace P).re - (trace E).re < 1) : P = E := by
  have h : (r:ℝ) < 1 := by
    have hz := congrArg Complex.re rank
    rw [trace_sub, Complex.sub_re, Complex.natCast_re] at hz
    exact hz ▸ small
  have hr : r = 0 := Nat.eq_zero_of_le_zero (Nat.le_of_lt_succ
    (show r < 1 by exact_mod_cast h))
  apply sub_eq_zero.mp
  apply inc.trace_eq_zero_iff.mp
  rw [rank, hr, Nat.cast_zero]

/-- Applying two diagonal degree vectors to a single signed raw matrix
produces the congruence required by forced_step. -/
theorem one_raw (port : n → k) (a b : k → ℝ) (ha : ∀ i, 0 < a i)
    (A : Matrix n n ℂ) :
    weights port b * A * weights port b =
      weights port (fun i => b i / a i) * (weights port a * A * weights port a) *
      weights port (fun i => b i / a i) := by
  ext i j
  simp only [weights, mul_diagonal, diagonal_mul, Complex.ofReal_div]
  have hi := Complex.ofReal_ne_zero.mpr (ha (port i)).ne'
  have hj := Complex.ofReal_ne_zero.mpr (ha (port j)).ne'
  field_simp

/-- If the edge test fails for an opposite pair, recombining the two
vectors produces a genuine peripheral vector of the rescaled clock. -/
theorem reassemble (U S R : Matrix n n ℂ) (v : n → ℂ) (c : ℂ)
    (inv : S*R = 1)
    (plus : U *ᵥ (S *ᵥ v + R *ᵥ v) = c • (S *ᵥ v + R *ᵥ v))
    (minus : U *ᵥ (S *ᵥ v - R *ᵥ v) = (-c) • (S *ᵥ v - R *ᵥ v)) :
    (S * U * S) *ᵥ v = c • v := by
  rw [mulVec_add, smul_add] at plus
  rw [mulVec_sub, neg_smul, smul_sub] at minus
  have h : U *ᵥ (S *ᵥ v) = c • (R *ᵥ v) := by
    funext i
    have h₁ := congrFun plus i
    have h₂ := congrFun minus i
    simp only [Pi.sub_apply, Pi.add_apply, Pi.neg_apply] at h₁ h₂
    linear_combination (h₁ + h₂)/2
  rw [← mulVec_mulVec, ← mulVec_mulVec, h, mulVec_smul, mulVec_mulVec, inv, one_mulVec]

omit [DecidableEq n] in
/-- On an individual stage a constant ratio of the two modes is
transported with a minus sign by every linear layer. -/
theorem mode_step (F : Matrix n n ℂ) (x y x' y' : n → ℂ) (c b : ℂ)
    (hc : c ≠ 0) (hx : F *ᵥ x = c • x') (hy : F *ᵥ y = (-c) • y')
    (h : y = b • x) : y' = (-b) • x' := by
  rw [h, mulVec_smul, hx] at hy
  funext i
  have e := congrFun hy i
  simp only [Pi.smul_apply, smul_eq_mul] at e ⊢
  apply mul_left_cancel₀ hc
  linear_combination e

section Reduction

variable {R K α β : Type*} [CommRing R] [Field K] [CharP K 2]

/-- The squared quaternion norm of a weighted row remains one modulo
a prime over two when the original row has norm one. -/
theorem transmitted [Fintype α] [Fintype β] (f : R →+* K)
    (z : α → R) (m : α → β → R) (hz : ∀ i, f (z i) = 1)
    (row : ∑ j, ∑ i, (m i j)^2 = 1) :
    f (∑ j, (∑ i, m i j * z i)^2) = 1 := by
  have square (g : α → K) : (∑ i, g i)^2 = ∑ i, (g i)^2 := by
    simpa only [frobenius_def] using map_sum (frobenius K 2) g Finset.univ
  have h := congrArg f row
  simp only [map_sum, map_pow, map_one] at h
  simpa only [map_sum, map_pow, map_mul, hz, mul_one, square] using h

omit [CharP K 2] in
/-- No common complex root when the reductions are a + c X^2
and f X^2 with a,f nonzero. The two quadratics are kept integral. -/
theorem no_common (lift : R →+* ℂ) (inj : Function.Injective lift)
    (red : R →+* K) (a b c d e f : R)
    (ha : red a ≠ 0) (hb : red b = 0) (hd : red d = 0)
    (he : red e = 0) (hf : red f ≠ 0)
    (x : ℂ) (h : lift a + lift b*x + lift c*x^2 = 0)
    (g : lift d + lift e*x + lift f*x^2 = 0) : False := by
  have A : lift a = -(lift b*x + lift c*x^2) := by linear_combination h
  have D : lift d = -(lift e*x + lift f*x^2) := by linear_combination g
  have vanish : (a*f-c*d)^2 = (a*e-b*d)*(b*f-c*e) := by
    apply inj
    simp only [map_pow, map_mul, map_sub, A, D]
    ring
  have contradiction := congrArg red vanish
  simp only [map_pow, map_sub, map_mul, hb, hd, he, zero_mul, mul_zero, sub_zero,
    pow_eq_zero_iff (by decide : 2 ≠ 0), mul_eq_zero, ha, hf, or_self] at contradiction

end Reduction

end D0TagRigidity
