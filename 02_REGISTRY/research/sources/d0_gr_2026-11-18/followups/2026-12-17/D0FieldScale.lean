import Mathlib

/-!
Two successive positive gains on the same test domain.
The mean value theorem supplies a gain at one interior point.
Its lower bound may include the errors of both endpoint readings.
-/

namespace D0FieldScale

variable {G b e d : ℝ}

/-- The residuals are measured at their respective gains before normalization. -/
theorem transfer {E J P r R : ℝ} (hG : 0 < G) (hb : 0 < b)
    (hJ : J = G * E + r) (hr : |r| ≤ G * e)
    (hP : P = b * J + R) (hR : |R| ≤ b * G * d) :
    |P / (b * G) - E| ≤ e + d := by
  have hpos : 0 < b * G := mul_pos hb hG
  have hid : P / (b * G) - E = (b * r + R) / (b * G) := by
    rw [hP, hJ]
    field_simp
    ring
  rw [hid, abs_div, abs_of_pos hpos, div_le_iff₀ hpos]
  calc
    |b * r + R| ≤ |b * r| + |R| := abs_add_le _ _
    _ = b * |r| + |R| := by rw [abs_mul, abs_of_pos hb]
    _ ≤ b * (G * e) + b * G * d :=
      add_le_add (mul_le_mul_of_nonneg_left hr hb.le) hR
    _ = (e + d) * (b * G) := by ring

/-- The domain may be the full physical unit ball, including independent controls. -/
theorem transfer_on {X : Type*} {D : Set X} {E J P r R : X → ℝ}
    (hG : 0 < G) (hb : 0 < b)
    (hJ : ∀ x ∈ D, J x = G * E x + r x) (hr : ∀ x ∈ D, |r x| ≤ G * e)
    (hP : ∀ x ∈ D, P x = b * J x + R x) (hR : ∀ x ∈ D, |R x| ≤ b * G * d) :
    ∀ x ∈ D, |P x / (b * G) - E x| ≤ e + d := by
  intro x hx
  exact transfer hG hb (hJ x hx) (hr x hx) (hP x hx) (hR x hx)

variable {φ : ℝ → ℝ} {a c : ℝ}

/-- Continuity at both endpoints and differentiability in the interior suffice. -/
theorem positive_slope (hac : a < c) (hcont : ContinuousOn φ (Set.Icc a c))
    (hdiff : DifferentiableOn ℝ φ (Set.Ioo a c)) (hrise : φ a < φ c) :
    ∃ t ∈ Set.Ioo a c, ∃ b : ℝ, 0 < b ∧ HasDerivAt φ b t ∧
      b = (φ c - φ a) / (c - a) := by
  obtain ⟨t, ht, heq⟩ := exists_deriv_eq_slope φ hac hcont hdiff
  refine ⟨t, ht, deriv φ t, ?_, ?_, heq⟩
  · rw [heq]
    exact div_pos (sub_pos.mpr hrise) (sub_pos.mpr hac)
  · exact ((hdiff t ht).differentiableAt (isOpen_Ioo.mem_nhds ht)).hasDerivAt

/-- A measured rise beyond the endpoint errors certifies an explicit positive gain. -/
theorem measured_slope {u v η₁ η₂ : ℝ} (hac : a < c)
    (hcont : ContinuousOn φ (Set.Icc a c)) (hdiff : DifferentiableOn ℝ φ (Set.Ioo a c))
    (ha : |u - φ a| ≤ η₁) (hc : |v - φ c| ≤ η₂) (hrise : η₁ + η₂ < v - u) :
    ∃ t ∈ Set.Ioo a c, ∃ b : ℝ, HasDerivAt φ b t ∧
      0 < (v - u - (η₁ + η₂)) / (c - a) ∧
      (v - u - (η₁ + η₂)) / (c - a) ≤ b ∧
      b = (φ c - φ a) / (c - a) := by
  have hgap : v - u - (η₁ + η₂) ≤ φ c - φ a := by
    linarith only [(abs_le.mp ha).1, (abs_le.mp hc).2]
  have hr : 0 < v - u - (η₁ + η₂) := sub_pos.mpr hrise
  obtain ⟨t, ht, b, _, hderiv, heq⟩ :=
    positive_slope hac hcont hdiff (sub_pos.mp (hr.trans_le hgap))
  refine ⟨t, ht, b, hderiv, div_pos hr (sub_pos.mpr hac), ?_, heq⟩
  rw [heq]
  exact div_le_div_of_nonneg_right hgap (sub_nonneg.mpr hac.le)


end D0FieldScale
