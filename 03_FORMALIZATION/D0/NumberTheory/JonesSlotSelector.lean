import Mathlib.Tactic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.NumberTheory.Real.Irrational

/-!
# D0-JONES-SLOT-SELECTOR-001 — the least irrational slot

Within the series `4 cos²(π/n)`, n ≥ 3, the smallest n with an irrational
value is 5. Evaluating just 3, 4 and 5 proves minimality. There is no need
to classify later rational values. To apply this observation to a system,
exhibit the subfactor, bound its index below four, apply the external Jones
theorem and justify *both* irrationality and least n. Finiteness of the
carrier and the verification protocol do not supply those hypotheses.
-/

namespace D0.NumberTheory

open Real

/-- The Jones index slot `4cos²(π/n)` of the discrete series below `4`. -/
noncomputable def jonesSlot (n : ℕ) : ℝ := 4 * Real.cos (Real.pi / (n : ℝ)) ^ 2

/-- `n = 3` is a rational slot: `4cos²(π/3) = 1`. -/
theorem jonesSlot_three : jonesSlot 3 = 1 := by
  unfold jonesSlot
  norm_num [Real.cos_pi_div_three]

/-- `n = 4` is a rational slot: `4cos²(π/4) = 2`. -/
theorem jonesSlot_four : jonesSlot 4 = 2 := by
  unfold jonesSlot
  rw [show ((4 : ℕ) : ℝ) = 4 by norm_num, Real.cos_pi_div_four]
  rw [div_pow, Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 2)]
  norm_num

/-- `n = 6` is a rational slot: `4cos²(π/6) = 3`. -/
theorem jonesSlot_six : jonesSlot 6 = 3 := by
  unfold jonesSlot
  rw [show ((6 : ℕ) : ℝ) = 6 by norm_num, Real.cos_pi_div_six]
  rw [div_pow, Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 3)]
  norm_num

/-- **The `n = 5` slot is `φ²`.** `4cos²(π/5) = (3+√5)/2 = ((1+√5)/2)²`, computed from mathlib's
`cos(π/5) = (1+√5)/4`. The golden ratio appears here as a VALUE, not as an assumed equation. -/
theorem jonesSlot_five : jonesSlot 5 = (3 + Real.sqrt 5) / 2 := by
  unfold jonesSlot
  rw [show ((5 : ℕ) : ℝ) = 5 by norm_num, Real.cos_pi_div_five]
  have h5 : Real.sqrt 5 ^ 2 = 5 := Real.sq_sqrt (by norm_num)
  field_simp
  nlinarith [h5]

/-- The `n = 5` slot is exactly the square of `(1+√5)/2`. -/
theorem jonesSlot_five_eq_phi_sq : jonesSlot 5 = ((1 + Real.sqrt 5) / 2) ^ 2 := by
  rw [jonesSlot_five]
  have h5 : Real.sqrt 5 ^ 2 = 5 := Real.sq_sqrt (by norm_num)
  field_simp
  nlinarith [h5]

/-- Bounds on `√5`, used to separate the `n = 5` slot from every rational neighbour. -/
theorem sqrt_five_bounds : 2 < Real.sqrt 5 ∧ Real.sqrt 5 < 3 := by
  constructor
  · have : (2 : ℝ) = Real.sqrt 4 := by
      rw [show (4 : ℝ) = 2 ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]
    rw [this]
    exact Real.sqrt_lt_sqrt (by norm_num) (by norm_num)
  · have : (3 : ℝ) = Real.sqrt 9 := by
      rw [show (9 : ℝ) = 3 ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]
    rw [this]
    exact Real.sqrt_lt_sqrt (by norm_num) (by norm_num)

/-- Separation from the three displayed integer slots. -/
theorem jonesSlot_five_ne_rational_slots :
    jonesSlot 5 ≠ jonesSlot 3 ∧ jonesSlot 5 ≠ jonesSlot 4 ∧ jonesSlot 5 ≠ jonesSlot 6 := by
  obtain ⟨hlo, hhi⟩ := sqrt_five_bounds
  rw [jonesSlot_five, jonesSlot_three, jonesSlot_four, jonesSlot_six]
  refine ⟨?_, ?_, ?_⟩ <;> intro h <;> nlinarith [hlo, hhi]

theorem jonesSlot_five_irrational : Irrational (jonesSlot 5) := by
  have h5 : Irrational (Real.sqrt 5) := by
    simpa using (by norm_num : Nat.Prime 5).irrational_sqrt
  rw [jonesSlot_five]
  rintro ⟨q, hq⟩
  exact h5 ⟨2 * q - 3, by push_cast; linarith [hq]⟩

theorem jonesSlot_least_irrational :
    IsLeast {n : ℕ | 3 ≤ n ∧ Irrational (jonesSlot n)} 5 := by
  refine ⟨⟨by decide, jonesSlot_five_irrational⟩, ?_⟩
  intro n hn
  obtain ⟨h3, hirr⟩ := hn
  by_contra h
  rcases (show n = 3 ∨ n = 4 by omega) with rfl | rfl
  · exact hirr ⟨1, by norm_num [jonesSlot_three]⟩
  · exact hirr ⟨2, by norm_num [jonesSlot_four]⟩

/-- Four exact values and the irrationality at n = 5. -/
theorem jones_slot_selector :
    jonesSlot 3 = 1 ∧ jonesSlot 4 = 2 ∧ jonesSlot 6 = 3 ∧
    jonesSlot 5 = ((1 + Real.sqrt 5) / 2) ^ 2 ∧
    Irrational (jonesSlot 5) ∧
    (jonesSlot 5 ≠ jonesSlot 3 ∧ jonesSlot 5 ≠ jonesSlot 4 ∧ jonesSlot 5 ≠ jonesSlot 6) :=
  ⟨jonesSlot_three, jonesSlot_four, jonesSlot_six, jonesSlot_five_eq_phi_sq,
   jonesSlot_five_irrational, jonesSlot_five_ne_rational_slots⟩

end D0.NumberTheory
