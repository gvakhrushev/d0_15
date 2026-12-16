import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Scalar part of the future-profile rank argument. No physical postulates. -/
namespace D0FutureRank

theorem additiveFromPlanes (h : ℝ → ℝ) (s t : ℝ)
    (plane : h (s+t) + h 0 = h s + h t) :
    (h (s+t) - h 0) = (h s - h 0) + (h t - h 0) := by linarith

/-- The two endpoint errors are a and b. Twice the sine coefficient is u.
    The last two inequalities are exactly the lower and upper bounds on
    the oscillation of the actual first harmonic. -/
theorem oscillation (a b u δ : ℝ) (δ0 : 0 ≤ δ) (δ1 : δ ≤ 1)
    (ha : a ≤ δ^2) (hb : b ≤ δ^2)
    (bot : (1-a-b)^2 + u^2 ≤ (1+a-b)^2)
    (top : (1-a-b)^2 + u^2 ≤ (1-a+b)^2) :
    (a+b)^2 + u^2 ≤ (2*δ - (a-b))^2 ∧
    (a+b)^2 + u^2 ≤ (2*δ + (a-b))^2 := by
  constructor
  · nlinarith [mul_nonneg δ0 (sub_nonneg.mpr ha),
      mul_nonneg (sub_nonneg.mpr δ1) (sub_nonneg.mpr hb)]
  · nlinarith [mul_nonneg δ0 (sub_nonneg.mpr hb),
      mul_nonneg (sub_nonneg.mpr δ1) (sub_nonneg.mpr ha)]

theorem circle (x y c s : ℝ) (unit : c^2+s^2=1) :
    (x*c+y*s)^2 ≤ x^2+y^2 := by
  nlinarith [sq_nonneg (x*s-y*c), congrArg (fun t : ℝ => (x^2+y^2)*t) unit]

theorem sharpBound (a b u δ c s : ℝ) (δ0 : 0 ≤ δ) (δ1 : δ ≤ 1)
    (a0 : 0 ≤ a) (b0 : 0 ≤ b) (ha : a ≤ δ^2) (hb : b ≤ δ^2)
    (bot : (1-a-b)^2 + u^2 ≤ (1+a-b)^2)
    (top : (1-a-b)^2 + u^2 ≤ (1-a+b)^2)
    (unit : c^2+s^2=1) :
    |((a-b)+(a+b)*c+u*s)/2| ≤ δ := by
  obtain ⟨hi, lo⟩ := oscillation a b u δ δ0 δ1 ha hb bot top
  have h := circle (a+b) u c s unit
  have qa : 0 ≤ 2*δ - (a-b) := by nlinarith
  have qb : 0 ≤ 2*δ + (a-b) := by nlinarith
  rw [abs_le]
  constructor
  · by_contra! contra
    have hlt : 2*δ + (a-b) < -((a+b)*c + u*s) := by linarith
    nlinarith [mul_pos (sub_pos.mpr hlt) (show 0 < -((a+b)*c+u*s)+(2*δ+(a-b)) by linarith)]
  · by_contra! contra
    have hlt : 2*δ - (a-b) < (a+b)*c + u*s := by linarith
    nlinarith [mul_pos (sub_pos.mpr hlt) (show 0 < ((a+b)*c+u*s)+(2*δ-(a-b)) by linarith)]

/-- Rotation of a binary projector reaches the bound at a suitable ray. -/
theorem attained (δ t : ℝ) (unit : δ^2+t^2=1) :
    ((δ^2-δ^2) + (δ^2+δ^2)*δ + (2*δ*t)*t)/2 = δ := by
  nlinarith [congrArg (fun x : ℝ => δ*x) unit]

theorem priceScale (m e : ℝ) (hm : 0 ≤ m) :
    Real.sqrt m * Real.sqrt e = Real.sqrt (m*e) := by
  rw [Real.sqrt_mul hm]

/-- Transfer of local three-output inequalities to a rational bound.
    Each carry contributes 1 and the translated grid is a permutation. -/
theorem cyclicBound {ι : Type*} [Fintype ι] (π : Equiv.Perm ι)
    (y c : ι → ℝ) (x m err : ℝ) (cnt : ∑ i, c i = m)
    (row : ∀ i, x + y i ≤ y (π i) + c i + err) :
    (Fintype.card ι : ℝ) * x ≤ m + (Fintype.card ι : ℝ)*err := by
  have h := Finset.sum_le_sum (s := Finset.univ) (fun i _ => row i)
  have hπ : (∑ i, y (π i)) = ∑ i, y i := Equiv.sum_comp π y
  simp only [Finset.sum_add_distrib, hπ, cnt, Finset.sum_const,
    Finset.card_univ, nsmul_eq_mul] at h
  linarith

/-- An imperfect context changes a fixed label by at most a.
    Each frame sum is then within 3a of one. -/
theorem frameError (x y z x' y' z' a : ℝ) (h : x'+y'+z'=1)
    (hx : |x-x'| ≤ a) (hy : |y-y'| ≤ a) (hz : |z-z'| ≤ a) :
    |x+y+z-1| ≤ 3*a := by
  rw [abs_le] at *
  constructor <;> linarith

theorem sameRay (x y z w e : ℝ) (h : |x+z-1| ≤ e) (k : |y+z-1| ≤ e)
    (hw : |x-w| ≤ e) : |y-w| ≤ 3*e := by
  rw [abs_le] at *
  constructor <;> linarith

theorem planeStep (a b c d e : ℝ) (h : |a+c-1| ≤ e)
    (k : |b+d+c-1| ≤ e) (hd : 0 ≤ d) : b ≤ a+2*e := by
  rw [abs_le] at *
  linarith

end D0FutureRank
