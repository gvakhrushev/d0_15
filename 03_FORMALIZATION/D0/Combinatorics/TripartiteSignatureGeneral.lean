import D0.Combinatorics.MultipartiteLorentzian
import D0.VNext2.Rank3MetricSignature
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic

/-!
# D0-TRIPARTITE-SIGNATURE-GENERAL-001. The three-part quotient

Book 06 §06.36.1 and Book 07 §07.51.3 use the same equitable quotient.
Conjugation with the square roots of the positive part sizes gives the
symmetric form in `MultipartiteLorentzian`. Here the determinant fixes
the characteristic cubic, including the discriminant test for repeated
roots. At (9,11,13) three disjoint intervals locate all three roots.

The conclusion concerns a real form in three dimensions. An application
to spacetime would require a fourth coordinate and a physical metric.
-/

namespace D0.Combinatorics

def quotient3 (a b c : ℝ) : Matrix (Fin 3) (Fin 3) ℝ := !![0, b, c; a, 0, c; a, b, 0]

theorem quotient_charpoly (a b c l : ℝ) :
    (l • (1 : Matrix (Fin 3) (Fin 3) ℝ) - quotient3 a b c).det
      = l ^ 3 - (a * b + a * c + b * c) * l - 2 * (a * b * c) := by
  simp [Matrix.det_fin_three, quotient3]
  ring

theorem quotient3_eq (a b c : ℝ) :
    quotient3 a b c = multipartiteQuotient ![a,b,c] := by
  ext i j
  fin_cases i <;> fin_cases j <;> rfl

open D0.VNext2.Rank3MetricSignature in
/-- Evaluate the determinant on the quotient, with the same coefficients as the integer record. -/
theorem scene_characteristic (l : ℝ) :
    (l • (1 : Matrix (Fin 3) (Fin 3) ℝ) - multipartiteQuotient sceneSizes).det =
      l^3 - (e₁ : ℝ)*l^2 + (e₂ : ℝ)*l - (e₃ : ℝ) := by
  rw [sceneSizes, ← quotient3_eq, quotient_charpoly]
  obtain ⟨h₁, h₂, h₃⟩ := symmetric_functions_are_scene_invariants
  rw [h₁, h₂, h₃]
  norm_num [n₁, n₂, n₃]
  ring

noncomputable def sceneDet (l : ℝ) : ℝ :=
  (l • (1 : Matrix (Fin 3) (Fin 3) ℝ) - multipartiteQuotient sceneSizes).det

/-- Each printed root lies within half a unit in the last displayed place. -/
theorem scene_roots :
    (0 : ℝ) ∈ sceneDet '' Set.Ioo (-12.07915) (-12.07905) ∧
    (0 : ℝ) ∈ sceneDet '' Set.Ioo (-9.75835) (-9.75825) ∧
    (0 : ℝ) ∈ sceneDet '' Set.Ioo 21.83735 21.83745 := by
  have h (x : ℝ) : sceneDet x = x^3 - 359*x - 2574 := by
    rw [sceneDet, scene_characteristic]
    norm_num [VNext2.Rank3MetricSignature.e₁, VNext2.Rank3MetricSignature.e₂,
      VNext2.Rank3MetricSignature.e₃]
    ring
  have hc : Continuous sceneDet := by
    rw [funext h]
    fun_prop
  refine ⟨intermediate_value_Ioo (by norm_num) hc.continuousOn ?_,
    intermediate_value_Ioo' (by norm_num) hc.continuousOn ?_,
    intermediate_value_Ioo (by norm_num) hc.continuousOn ?_⟩
  all_goals norm_num [Set.mem_Ioo, h]

theorem quotient3_trace_zero (a b c : ℝ) : Matrix.trace (quotient3 a b c) = 0 := by
  simp [Matrix.trace, quotient3, Fin.sum_univ_three]

/-- The sign conclusion needs both the sum and product of three real numbers. -/
theorem one_positive_two_negative (r₁ r₂ r₃ : ℝ)
    (hsum : r₁ + r₂ + r₃ = 0) (hprod : 0 < r₁ * r₂ * r₃) :
    (0 < r₁ ∧ r₂ < 0 ∧ r₃ < 0) ∨ (r₁ < 0 ∧ 0 < r₂ ∧ r₃ < 0) ∨ (r₁ < 0 ∧ r₂ < 0 ∧ 0 < r₃) := by
  have hne : r₁ ≠ 0 ∧ r₂ ≠ 0 ∧ r₃ ≠ 0 := by
    refine ⟨?_, ?_, ?_⟩ <;> intro h <;> rw [h] at hprod <;> simp at hprod
  obtain ⟨h1, h2, h3⟩ := hne
  rcases lt_or_gt_of_ne h1 with p1 | p1 <;>
  rcases lt_or_gt_of_ne h2 with p2 | p2 <;>
  rcases lt_or_gt_of_ne h3 with p3 | p3
  -- (−,−,−): the sum cannot vanish
  · exact absurd hsum (by linarith)
  · exact Or.inr (Or.inr ⟨p1, p2, p3⟩)
  · exact Or.inr (Or.inl ⟨p1, p2, p3⟩)
  -- (−,+,+): the product is negative
  · exact absurd hprod (by
      have := mul_neg_of_neg_of_pos (mul_neg_of_neg_of_pos p1 p2) p3; linarith)
  · exact Or.inl ⟨p1, p2, p3⟩
  -- (+,−,+): the product is negative
  · exact absurd hprod (by
      have := mul_neg_of_neg_of_pos (mul_neg_of_pos_of_neg p1 p2) p3; linarith)
  -- (+,+,−): the product is negative
  · exact absurd hprod (by
      have := mul_neg_of_pos_of_neg (mul_pos p1 p2) p3; linarith)
  -- (+,+,+): the sum cannot vanish
  · exact absurd hsum (by linarith)

theorem product_positive {a b c : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) :
    0 < 2 * (a * b * c) := by positivity

theorem discriminant_nonneg {a b c : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) :
    0 ≤ 4 * (a * b + a * c + b * c) ^ 3 - 108 * (a * b * c) ^ 2 := by
  nlinarith [sq_nonneg (a * b - a * c), sq_nonneg (a * b - b * c), sq_nonneg (a * c - b * c),
             sq_nonneg (a * b + a * c + b * c), mul_pos ha hb, mul_pos ha hc, mul_pos hb hc,
             mul_pos (mul_pos ha hb) hc]

theorem equal_zones_discriminant_zero (n : ℝ) :
    4 * (n * n + n * n + n * n) ^ 3 - 108 * (n * n * n) ^ 2 = 0 := by ring

theorem scene_discriminant_positive :
    (0 : ℝ) < 4 * ((9:ℝ) * 11 + 9 * 13 + 11 * 13) ^ 3 - 108 * ((9:ℝ) * 11 * 13) ^ 2 := by
  norm_num

theorem amgm_sos_identity (x y z : ℝ) :
    (x + y + z) ^ 3 - 27 * (x * y * z)
      = (x + y + z) * ((x - y) ^ 2 + (y - z) ^ 2 + (z - x) ^ 2) / 2
        + 3 * (x * (y - z) ^ 2 + y * (z - x) ^ 2 + z * (x - y) ^ 2) := by
  ring

theorem amgm_equality {x y z : ℝ} (hx : 0 < x) (hy : 0 < y) (hz : 0 < z)
    (h : (x + y + z) ^ 3 = 27 * (x * y * z)) : x = y ∧ y = z := by
  have hid := amgm_sos_identity x y z
  have hxy : (x - y) ^ 2 ≤ 0 := by nlinarith [sq_nonneg (x - y), sq_nonneg (y - z), sq_nonneg (z - x)]
  have hyz : (y - z) ^ 2 ≤ 0 := by nlinarith [sq_nonneg (x - y), sq_nonneg (y - z), sq_nonneg (z - x)]
  constructor
  · have := le_antisymm hxy (sq_nonneg (x - y))
    have : x - y = 0 := by nlinarith [sq_nonneg (x - y)]
    linarith
  · have := le_antisymm hyz (sq_nonneg (y - z))
    have : y - z = 0 := by nlinarith [sq_nonneg (y - z)]
    linarith

/-- Necessity for positive sizes. The equal-size substitution gives the converse above. -/
theorem discriminant_zero_iff_equal_zones {a b c : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c)
    (h : 4 * (a * b + a * c + b * c) ^ 3 - 108 * (a * b * c) ^ 2 = 0) :
    a = b ∧ b = c := by
  have hx : (0:ℝ) < a * b := mul_pos ha hb
  have hy : (0:ℝ) < a * c := mul_pos ha hc
  have hz : (0:ℝ) < b * c := mul_pos hb hc
  have hkey : (a * b + a * c + b * c) ^ 3 = 27 * ((a * b) * (a * c) * (b * c)) := by nlinarith [h]
  obtain ⟨h1, h2⟩ := amgm_equality hx hy hz hkey
  -- `h1 : a*b = a*c` cancels `a`; `h2 : a*c = b*c` cancels `c`
  exact ⟨mul_right_cancel₀ (ne_of_gt hc) h2, mul_left_cancel₀ (ne_of_gt ha) h1⟩

/-- Arithmetic sign and discriminant tests for the coefficients in `quotient_charpoly`. -/
theorem tripartite_signature_general :
    (∀ r₁ r₂ r₃ : ℝ, r₁ + r₂ + r₃ = 0 → 0 < r₁ * r₂ * r₃ →
      (0 < r₁ ∧ r₂ < 0 ∧ r₃ < 0) ∨ (r₁ < 0 ∧ 0 < r₂ ∧ r₃ < 0) ∨ (r₁ < 0 ∧ r₂ < 0 ∧ 0 < r₃)) ∧
    (∀ a b c : ℝ, 0 < a → 0 < b → 0 < c → 0 < 2 * (a * b * c)) ∧
    (∀ a b c : ℝ, 0 < a → 0 < b → 0 < c →
      0 ≤ 4 * (a * b + a * c + b * c) ^ 3 - 108 * (a * b * c) ^ 2) ∧
    (∀ n : ℝ, 4 * (n * n + n * n + n * n) ^ 3 - 108 * (n * n * n) ^ 2 = 0) ∧
    ((0 : ℝ) < 4 * ((9:ℝ) * 11 + 9 * 13 + 11 * 13) ^ 3 - 108 * ((9:ℝ) * 11 * 13) ^ 2) ∧
    (∀ a b c : ℝ, 0 < a → 0 < b → 0 < c →
      4 * (a * b + a * c + b * c) ^ 3 - 108 * (a * b * c) ^ 2 = 0 → a = b ∧ b = c) ∧
    (∀ a b c l : ℝ, (l • (1 : Matrix (Fin 3) (Fin 3) ℝ) - quotient3 a b c).det
      = l ^ 3 - (a * b + a * c + b * c) * l - 2 * (a * b * c)) :=
  ⟨one_positive_two_negative, fun _ _ _ ha hb hc => product_positive ha hb hc,
   fun _ _ _ ha hb hc => discriminant_nonneg ha hb hc, equal_zones_discriminant_zero,
   scene_discriminant_positive,
   fun _ _ _ ha hb hc h => discriminant_zero_iff_equal_zones ha hb hc h,
   quotient_charpoly⟩

end D0.Combinatorics
