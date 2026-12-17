import Mathlib

/-! Scalar part of the verified-copy argument. Physical selection of the
classical norm, the path tariff and the active cut are separate questions. -/

namespace D0VerifiedCopy

variable {x y a b w u v K E : ℝ}

/-- Two one-sided tests suffice, including errors. -/
theorem deficit (unit : a^2 + b^2 = 1) (share : x^2 + y^2 ≤ 1 + K)
    (blind : 1 - E ≤ x*a + y*b) :
    (x-a)^2 + (y-b)^2 ≤ K + 2*E := by
  nlinarith

theorem calibrated (unit : a^2 + b^2 = 1) (share : x^2 + y^2 ≤ 1)
    (blind : 1 ≤ x*a + y*b) : x = a ∧ y = b := by
  have t : (x-a)^2 + (y-b)^2 ≤ 0 := by nlinarith
  constructor
  · nlinarith [sq_nonneg (y-b)]
  · nlinarith [sq_nonneg (x-a)]

/-- A Hilbert contraction cannot perform the same task on a nontrivial split. -/
theorem hilbert_loss (unit : a^2 + b^2 = 1) (ha : 0 < a) (hb : 0 < b)
    (share : x^2 + y^2 ≤ 1) : (x*a)^2 + (y*b)^2 < 1 := by
  have l : (x*a)^2 + (y*b)^2 ≤ max (a^2) (b^2) := by
    calc
      _ = x^2*a^2 + y^2*b^2 := by ring
      _ ≤ x^2*max (a^2) (b^2) + y^2*max (a^2) (b^2) :=
        add_le_add (mul_le_mul_of_nonneg_left (le_max_left _ _) (sq_nonneg _))
          (mul_le_mul_of_nonneg_left (le_max_right _ _) (sq_nonneg _))
      _ = (x^2+y^2)*max (a^2) (b^2) := by ring
      _ ≤ 1*max (a^2) (b^2) := mul_le_mul_of_nonneg_right share
        (le_trans (sq_nonneg a) (le_max_left _ _))
      _ = _ := one_mul _
  exact lt_of_le_of_lt l (max_lt (by nlinarith) (by nlinarith))

theorem completion (hw : w < 1) :
    w*x + (1-w)*y = 1 ↔ y = (1-w*x)/(1-w) := by
  rw [eq_div_iff (by linarith : 1-w ≠ 0)]
  constructor <;> intro h <;> linarith

theorem agreement_mass (h : x + y = 1) :
    (x^2 + y^2)^2 = (1 - 2*x*y)^2 := by
  have hz : x^2 + y^2 = 1 - 2*x*y := by
    have t : (x+y)^2 = 1 := by rw [h]; norm_num
    nlinarith
  rw [hz]

/-- Success weight times the live multiplier plus failure times its conditional mean. -/
theorem one_copy_impossible (hw : 381/1000 ≤ w) (hw' : w ≤ 1)
    (hx : x ≤ 708/1000) (hy : y ≤ 1176/1000) :
    w*x + (1-w)*y < 1 := by
  nlinarith [mul_le_mul_of_nonneg_left hx (show 0 ≤ w by linarith),
    mul_le_mul_of_nonneg_left hy (show 0 ≤ 1-w by linarith)]

theorem two_copies (hw : 0 < w) (hw' : w ≤ 28/100)
    (hx : 618/1000 ≤ x) (hx' : x < 1)
    (h : w*x + (1-w)*y = 1) : 1 < y ∧ y < 115/100 := by
  constructor
  · by_contra! hle
    nlinarith [mul_pos hw (sub_pos.mpr hx'),
      mul_nonneg (show 0 ≤ 1-w by linarith) (sub_nonneg.mpr hle)]
  · by_contra! hle
    nlinarith [mul_le_mul_of_nonneg_left hx hw.le,
      mul_le_mul_of_nonneg_left hle (show 0 ≤ 1-w by linarith)]

/-- An active erroneous leaf has a uniformly positive directional row. -/
theorem dark_row (hu : 0 < u) (hv : 1 ≤ v)
    (h : x*v ≤ u) (hx : 0 < x) (hb : 1 ≤ b) :
    1/u - 1 ≤ (b-x)/x := by
  have hxu : x ≤ u := by nlinarith
  have hid : (b-x)/x = b/x - 1 := by field_simp
  rw [hid]
  have hh : 1/u ≤ b/x := (div_le_div_iff₀ hu hx).mpr (by nlinarith)
  linarith

/-- Only erroneous winners contribute to the independent direction. -/
theorem hidden_mass {ι : Type*} (s : Finset ι) (lam row : ι → ℝ)
    (h : ∀ i ∈ s, 0 ≤ lam i) (hrow : ∀ i ∈ s, K ≤ row i)
    (bound : ∑ i ∈ s, lam i * row i ≤ E) :
    (∑ i ∈ s, lam i) * K ≤ E := by
  rw [Finset.sum_mul]
  exact le_trans (Finset.sum_le_sum fun i hi =>
    mul_le_mul_of_nonneg_left (hrow i hi) (h i hi)) bound


/-- Group the reference cylinders by label. The conditional coding bound
is already multiplied by the corresponding coarse share. -/
theorem refine_forces {ι : Type*} (mass share : ι → ℝ)
    (s : Finset ι) (cover : ∑ i ∈ s, mass i = 1)
    (budget : ∑ i ∈ s, share i ≤ 1) (refine : ∀ i ∈ s, mass i ≤ share i) :
    ∀ i ∈ s, mass i = share i := by
  intro i hi
  by_contra failure
  have lt : ∑ j ∈ s, mass j < ∑ j ∈ s, share j :=
    Finset.sum_lt_sum refine ⟨i, hi, lt_of_le_of_ne (refine i hi) failure⟩
  linarith

/-- At fixed total code volume, blind loss is exactly quadratic. -/
theorem blind_exact (unit : a^2 + b^2 = 1) (share : x^2 + y^2 = 1) :
    (x-a)^2 + (y-b)^2 = 2*(1 - (x*a + y*b)) := by
  nlinarith

end D0VerifiedCopy
