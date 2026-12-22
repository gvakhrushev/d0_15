import D0.Synthesis.ActiveSplittingFromDistinctness
import D0.Synthesis.SymmetricFunctionCalculus
import D0.Geometry.SceneActiveEigenvalues

/-!
# Active roots of the normalized Laplacian

The numerator `gap` is `6d²b` on the ladder `(b-d,b,b+d)`.
The squared separation divides this numerator by the degree product.
At `b=11`, changing `d=2` to `d=1` gives `1/40` and `1/161`.
The two scene roots in `D0.Geometry.SceneActiveEigenvalues` round to
`1.42094306` and `1.57905694`. The physical interpretation is separate.
-/

namespace D0.Synthesis.ActiveSpectrumClosedForm

open D0.Combinatorics.TripartiteVieta

def gap (a b c : ℚ) : ℚ := ActiveSplittingFromDistinctness.gap a b c

/-- The product of the degrees `N − nᵢ`. -/
def degProd (a b c : ℚ) : ℚ :=
  (a + b + c - a) * (a + b + c - b) * (a + b + c - c)

/-- **The discriminant of the active quadratic is the gap over the degree product.** Stated with
denominators cleared, so it is an identity in the sizes. -/
theorem discriminant_eq (a b c : ℚ) :
    9 * degProd a b c - 4 * (2 * (a + b + c) * (a * b + a * c + b * c)) = gap a b c := by
  have h := SymmetricFunctionCalculus.degree_product a b c
  unfold SymmetricFunctionCalculus.e1 SymmetricFunctionCalculus.e2
    SymmetricFunctionCalculus.e3 tripartiteV tripartiteE tripartiteT at h
  rw [degProd, h, gap, ActiveSplittingFromDistinctness.gap, tripartiteGap_formula]
  ring

/-- **The ladder form of the gap.** For sizes `(b−d, b, b+d)` the gap is `6·d²·b`. -/
theorem gap_ladder (b d : ℚ) : gap (b - d) b (b + d) = 6 * d ^ 2 * b := by
  rw [gap, ActiveSplittingFromDistinctness.gap_sos]
  ring

/-! ## At the scene -/

theorem scene_gap : gap 9 11 13 = 264 :=
  ActiveSplittingFromDistinctness.scene_gap

theorem scene_degProd : degProd 9 11 13 = 10560 := by unfold degProd; norm_num

/-- **The discriminant is `1/40`.** -/
theorem scene_discriminant : gap 9 11 13 / degProd 9 11 13 = 1 / 40 := by
  rw [scene_gap, scene_degProd]; norm_num

/-- The scene is the ladder with middle `11` and step `2`, so its gap is `6·2²·11`. -/
theorem scene_is_ladder : gap 9 11 13 = 6 * 2 ^ 2 * 11 := by
  have h : gap 9 11 13 = gap (11 - 2) 11 (11 + 2) := by norm_num
  rw [h, gap_ladder]

/-- Halving the step quarters only the numerator. -/
theorem step_one_quarters : gap 10 11 12 = 66 ∧ (264 : ℚ) / 4 = 66 := by
  norm_num [gap, ActiveSplittingFromDistinctness.gap]

theorem step_one_discriminant : gap 10 11 12 / degProd 10 11 12 = 1 / 161 := by
  rw [step_one_quarters.1]
  norm_num [degProd]

/-- **`√10` explained.** `1/40 = 10/400`, so `√(1/40) = √10/20` and the eigenvalues
`(3 ± √(1/40))/2` are `3/2 ± √10/40`. -/
theorem sqrt_ten_origin : (1 : ℚ) / 40 = 10 / 400 ∧ (400 : ℚ) = 20 ^ 2 := by
  refine ⟨by norm_num, by norm_num⟩

/-- Both roots round to the quoted eight decimal places. -/
theorem scene_decimal_check :
    let lo := 3/2 - Real.sqrt 10 / 40
    let hi := 3/2 + Real.sqrt 10 / 40
    160 * lo ^ 2 - 480 * lo + 359 = 0 ∧ 160 * hi ^ 2 - 480 * hi + 359 = 0 ∧
    1420943055 / 10^9 < lo ∧ lo < 1420943065 / 10^9 ∧
    1579056935 / 10^9 < hi ∧ hi < 1579056945 / 10^9 := by
  refine ⟨D0.scene_active_eigenvalue_minus, D0.scene_active_eigenvalue_plus, ?_⟩
  dsimp only
  have hs := Real.sq_sqrt (show (0 : ℝ) ≤ 10 by norm_num)
  have hn := Real.sqrt_nonneg 10
  have h₁ : (31622776 : ℝ) / 10^7 < Real.sqrt 10 := by nlinarith
  have h₂ : Real.sqrt 10 < (31622777 : ℝ) / 10^7 := by nlinarith
  exact ⟨by linarith, by linarith, by linarith, by linarith⟩

theorem active_spectrum_closed_form :
    (∀ a b c : ℚ, 9 * degProd a b c - 4 * (2 * (a + b + c) * (a * b + a * c + b * c))
        = gap a b c) ∧
    (∀ b d : ℚ, gap (b - d) b (b + d) = 6 * d ^ 2 * b) ∧
    gap 9 11 13 / degProd 9 11 13 = 1 / 40 ∧
    gap 9 11 13 = 6 * 2 ^ 2 * 11 :=
  ⟨discriminant_eq, gap_ladder, scene_discriminant, scene_is_ladder⟩

end D0.Synthesis.ActiveSpectrumClosedForm
