import Std

/-!
Local changes of units, their dual coordinates, and the two scalar
quadratic forms. Differentials of the logarithmic scale are supplied
as tangent coordinates. The algebra does not assume any field equation.
-/

namespace D0LocalUnits

open Std Lean.Grind

variable {R : Type} [CommRing R]

theorem edge {cx cy rho rho' : R} (h : rho' * cy = cx * rho) (ex ey : R) :
    cx * (ex + rho * ey) = cx * ex + rho' * cy * ey := by
  grind

/-- In the forward tangent map ds denotes the variation of log c.
The two logarithmic coordinates both lose ds and dw = 2 w ds. -/
theorem pullback {c e y w pe pa pb py pw : R}
    (hw : 2 * w * pw = c * e * pe - pa - pb + c * y * py)
    (de da db dy ds : R) :
    pe * (c * (de + e * ds)) + pa * (da - ds) + pb * (db - ds) +
      py * (c * (dy + y * ds)) =
    (c * pe) * de + pa * da + pb * db + (c * py) * dy + pw * (2 * w * ds) := by
  grind

/-- The scale row is a linear combination of the four original rows.
Here pe and py already include the corresponding factor c. -/
theorem scale_row {e y w pe pa pb py pw : R}
    (hw : 2 * w * pw = e * pe - pa - pb + y * py) (de da db dy ds : R) :
    pe * (de + e * ds) + pa * (da - ds) + pb * (db - ds) + py * (dy + y * ds) =
    pe * de + pa * da + pb * db + py * dy + pw * (2 * w * ds) := by
  grind

/-- Both signs of the contrast coefficient are retained. -/
theorem weighted_square (p t a b : R) :
    p * a ^ 2 + (1 - p) * b ^ 2 - t * (a - b) ^ 2 =
    (p * a + (1 - p) * b) ^ 2 + (p * (1 - p) - t) * (a - b) ^ 2 := by
  grind

/-- At the threshold the contrast can be one while the cost is zero. -/
theorem threshold (p : R) :
    (1 - p) - (-p) = 1 ∧
    p * (1 - p) ^ 2 + (1 - p) * (-p) ^ 2 -
      (p * (1 - p)) * ((1 - p) - (-p)) ^ 2 = 0 := by
  grind

def det3 (a b c d e f g h i : R) : R :=
  a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)

theorem determinant (p : R) :
    det3 (2 * p) 0 (-1) 0 (2 * (1 - p)) 1 (-1) 1 0 = -2 := by
  unfold det3
  grind

/-- A further scalar reparametrization with derivative k rescales the
last row and column. One may take k = p (1 - p). -/
theorem scaled_determinant (p k : R) :
    det3 (2 * p) 0 (-k) 0 (2 * (1 - p)) k (-k) k 0 = -2 * k ^ 2 := by
  unfold det3
  grind

def form (p k a b t : R) : R :=
  a * (2 * p * a - k * t) + b * (2 * (1 - p) * b + k * t) + t * (-k * a + k * b)

theorem opposite_directions (p k : R) :
    form p k 1 1 0 = 2 ∧ form p k k 0 (p + 1) = -2 * k ^ 2 := by
  unfold form
  grind

/-- Pointwise elimination of an arithmetic residual when the separate
indicator row is u and the term W is independent of that indicator. -/
theorem indicator_zero {u : R} (h : ∀ dl : R, u * dl = 0) : u = 0 := by
  have he := h 1
  rwa [Semiring.mul_one] at he

section
variable {F : Type} [Field F]

theorem cancel {c x : F} (hc : c ≠ 0) (h : c * x = 0) : x = 0 :=
  (Field.of_mul_eq_zero h).resolve_left hc

/-- The full zero sets agree for a nonsingular change of scale. -/
theorem zeros_iff {c e y w pe pa pb py pw : F} (hc : c ≠ 0) (hw : 2 * w ≠ 0)
    (h : 2 * w * pw = c * e * pe - pa - pb + c * y * py) :
    (c * pe = 0 ∧ pa = 0 ∧ pb = 0 ∧ c * py = 0 ∧ pw = 0) ↔
    (pe = 0 ∧ pa = 0 ∧ pb = 0 ∧ py = 0) := by
  constructor
  · rintro ⟨he, ha, hb, hy, _⟩
    exact ⟨cancel hc he, ha, hb, cancel hc hy⟩
  · rintro ⟨he, ha, hb, hy⟩
    have hw' := cancel hw (x := pw) (by rw [h, he, ha, hb, hy]; grind)
    grind

theorem square_scale_zeros {c e y pe pa pb py pw : F} (hc : c ≠ 0) (h2 : (2 : F) ≠ 0)
    (h : 2 * c ^ 2 * pw = c * e * pe - pa - pb + c * y * py) :
    (c * pe = 0 ∧ pa = 0 ∧ pb = 0 ∧ c * py = 0 ∧ pw = 0) ↔
    (pe = 0 ∧ pa = 0 ∧ pb = 0 ∧ py = 0) := by
  have hw : 2 * c ^ 2 ≠ 0 := by
    intro hz
    have he : c * c = 0 := by
      have := cancel h2 hz
      grind
    exact hc (cancel hc he)
  exact zeros_iff hc hw h

theorem kernel_zero {p a b t : F} (h2 : (2 : F) ≠ 0)
    (ha : 2 * p * a - t = 0) (hb : 2 * (1 - p) * b + t = 0)
    (ht : -a + b = 0) : a = 0 ∧ b = 0 ∧ t = 0 := by
  have he : 2 * a = 0 := by grind
  have := cancel h2 he
  grind

end

theorem direct_expand (A B C D x : R) :
    (A * x + B) * (C * x + D) - x * (A * D - B * C) =
      A * C * x ^ 2 + 2 * B * C * x + B * D := by
  grind

theorem direct_split (A B C D x : R) :
    (A * x + B) * (C * x + D) - x * (A * D - B * C) =
      (A * x + B) * (C * x) + B * (C * x + D) := by
  grind

/-- The signs of A and D are not required once the two factors are positive. -/
theorem direct_positive [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R]
    {A B C D x : R} (hx : 0 < x) (hb : 0 ≤ B) (hc : 0 ≤ C)
    (hl : 0 < A * x + B) (hr : 0 < C * x + D) (h : 0 < B ∨ 0 < C) :
    0 < (A * x + B) * (C * x + D) - x * (A * D - B * C) := by
  rw [direct_split]
  cases h with
  | inl hB =>
    have h₁ := OrderedRing.mul_nonneg (show 0 ≤ A * x + B by grind)
      (OrderedRing.mul_nonneg hc (show 0 ≤ x by grind))
    have h₂ := OrderedRing.mul_pos hB hr
    grind
  | inr hC =>
    have h₁ := OrderedRing.mul_pos hl (OrderedRing.mul_pos hC hx)
    have h₂ := OrderedRing.mul_nonneg hb (show 0 ≤ C * x + D by grind)
    grind

theorem polarization (p B C l t : R) :
    p * B ^ 2 + p * (2 * l) * (B - C) + t * C =
      p * ((B + l) ^ 2 - (l + C) ^ 2 + C ^ 2) + t * C := by
  grind

theorem shifted_mean (p x y b : R) :
    p * (x + b) ^ 2 + (1 - p) * (y + b) ^ 2 =
      (p * x + (1 - p) * y + b) ^ 2 + p * (1 - p) * (x - y) ^ 2 := by
  grind

/-- A nonzero a is allowed. The linear contrast has t = p a and b = 0. -/
theorem zero_mixed_flow (p a : R) :
    p * a ^ 2 + (1 - p) * (0 : R) ^ 2 - (p * a) * (a - 0) = 0 := by
  grind

end D0LocalUnits
