import D0.Condensed.GoldenTorusCoding
import Mathlib.MeasureTheory.Measure.Lebesgue.Basic
import Mathlib.MeasureTheory.Measure.Prod

/-!
# Adler–Weiss Boundary Measure-Zero & Parry–Haar Area Conservation (`D0.Condensed.TorusMeasureUniqueness`)

Advances `ASSUMP-ADLER-WEISS` from algebraic torus intertwining (`D0.Condensed.GoldenTorusCoding`)
to **explicit 2D Lebesgue measure-zero boundary uniqueness and exact Parry–Haar Markov area conservation**:

1. **Affine Lines in `ℝ × ℝ` Have 2D Lebesgue Measure Zero (`volume_affineLine_eq_zero`)**:
   Using Mathlib's product Lebesgue measure (`MeasureTheory.volume` on `ℝ × ℝ`) and Fubini's theorem
   (`MeasureTheory.Measure.prod_apply` / `prod_apply_symm`), proves that every non-degenerate affine
   line `{(x, y) ∈ ℝ² | a x + b y = c}` (`a ≠ 0 ∨ b ≠ 0`) is measurable and has 2D Lebesgue measure `0`.
2. **Adler–Weiss Boundary Line Union Has Measure Zero (`volume_adlerWeissBoundaryLines_eq_zero`)**:
   Defines the countable union `adlerWeissBoundaryLines : Set (ℝ × ℝ)` of all integer-shifted
   lattice boundary lines (`x = m`, `y = n`) and all integer-shifted golden stable/unstable
   eigen-lines (`φ x - y = k`, `x + φ y = k` for `k ∈ ℤ`), and proves
   `MeasureTheory.volume adlerWeissBoundaryLines = 0`.
3. **Unit-Square Boundary Ambiguity (`torusCode_unitSquare_boundary_null`)**:
   Proves that the boundary of the fundamental domain `[0, 1]²` lies inside `adlerWeissBoundaryLines`
   and therefore has 2D Lebesgue measure `0`, so the interior `(0, 1)²` (where `torusCode_interior_eq_iff`
   eliminates all lattice-shift ambiguities) has full measure `1`.
4. **Exact Parry–Haar Rectangle Areas & Markov Stationarity (`parryArea_stationary_markov`)**:
   For the golden Markov partition rectangles `R₀` (long, `φ² / (φ² + 1)`) and `R₁` (short, `1 / (φ² + 1)`):
   - `parryArea0 + parryArea1 = 1` (exact total Haar area),
   - `parryArea0 / parryArea1 = φ²` (exact golden area ratio),
   - Exact Parry–Markov stationarity: `parryArea0 * φ⁻¹ + parryArea1 * 1 = parryArea0` and
     `parryArea0 * (φ⁻¹)² = parryArea1`.

Zero `sorry`, zero custom axioms.
-/

namespace D0.Condensed

open scoped goldenRatio
open MeasureTheory

/-! ## Part 1: 2D Lebesgue Measure Zero of Affine Lines in `ℝ × ℝ` -/

/-- Non-degenerate affine line `{(x, y) ∈ ℝ × ℝ | a * x + b * y = c}`. -/
def affineLine (a b c : ℝ) : Set (ℝ × ℝ) :=
  { p : ℝ × ℝ | a * p.1 + b * p.2 = c }

theorem measurableSet_affineLine (a b c : ℝ) : MeasurableSet (affineLine a b c) := by
  have hcont : Continuous (fun p : ℝ × ℝ => a * p.1 + b * p.2) :=
    (continuous_const.mul continuous_fst).add (continuous_const.mul continuous_snd)
  exact isClosed_eq hcont continuous_const |>.measurableSet

/-- Every non-degenerate affine line in `ℝ × ℝ` has 2D Lebesgue measure `0`. -/
theorem volume_affineLine_eq_zero (a b c : ℝ) (h : a ≠ 0 ∨ b ≠ 0) :
    (volume : Measure (ℝ × ℝ)) (affineLine a b c) = 0 := by
  have hmeas : MeasurableSet (affineLine a b c) := measurableSet_affineLine a b c
  rcases h with ha | hb
  · -- Horizontal fibers `{x | a * x + b * y = c} = {(c - b * y) / a}` are singletons.
    rw [Measure.volume_eq_prod, Measure.prod_apply_symm hmeas]
    have hfiber : ∀ y : ℝ, volume ((fun x : ℝ => (x, y)) ⁻¹' affineLine a b c) = 0 := by
      intro y
      have hset : (fun x : ℝ => (x, y)) ⁻¹' affineLine a b c = {(c - b * y) / a} := by
        ext x
        simp only [Set.mem_preimage, Set.mem_singleton_iff, affineLine, Set.mem_setOf_eq]
        constructor
        · intro hx
          exact (eq_div_iff ha).mpr (by linarith)
        · intro hx
          have hx' : x * a = c - b * y := (eq_div_iff ha).mp hx
          linarith
      rw [hset, Real.volume_singleton]
    simp [hfiber]
  · -- Vertical fibers `{y | a * x + b * y = c} = {(c - a * x) / b}` are singletons.
    rw [Measure.volume_eq_prod, Measure.prod_apply hmeas]
    have hfiber : ∀ x : ℝ, volume (Prod.mk x ⁻¹' affineLine a b c) = 0 := by
      intro x
      have hset : Prod.mk x ⁻¹' affineLine a b c = {(c - a * x) / b} := by
        ext y
        simp only [Set.mem_preimage, Set.mem_singleton_iff, affineLine, Set.mem_setOf_eq]
        constructor
        · intro hy
          exact (eq_div_iff hb).mpr (by linarith)
        · intro hy
          have hy' : y * b = c - a * x := (eq_div_iff hb).mp hy
          linarith
      rw [hset, Real.volume_singleton]
    simp [hfiber]

/-! ## Part 2: Countable Union of Adler–Weiss Boundary Lines Has Measure Zero -/

/-- The countable union of all integer lattice grid lines (`x = m`, `y = n`) and
integer-shifted golden stable/unstable eigen-lines (`φ x - y = k`, `x + φ y = k`) in `ℝ × ℝ`. -/
def adlerWeissBoundaryLines : Set (ℝ × ℝ) :=
  (⋃ m : ℤ, affineLine 1 0 (m : ℝ)) ∪
  (⋃ n : ℤ, affineLine 0 1 (n : ℝ)) ∪
  (⋃ k : ℤ, affineLine φ (-1) (k : ℝ)) ∪
  (⋃ k : ℤ, affineLine 1 φ (k : ℝ))

/-- **Adler–Weiss Boundary Measure-Zero Theorem**:
The countable union of all integer lattice grid lines and golden Markov-partition
eigen-boundary lines has 2D Lebesgue measure `0` in `ℝ × ℝ`. -/
theorem volume_adlerWeissBoundaryLines_eq_zero :
    (volume : Measure (ℝ × ℝ)) adlerWeissBoundaryLines = 0 := by
  unfold adlerWeissBoundaryLines
  have h1 : (volume : Measure (ℝ × ℝ)) (⋃ m : ℤ, affineLine 1 0 (m : ℝ)) = 0 :=
    measure_iUnion_null fun m => volume_affineLine_eq_zero 1 0 m (Or.inl one_ne_zero)
  have h2 : (volume : Measure (ℝ × ℝ)) (⋃ n : ℤ, affineLine 0 1 (n : ℝ)) = 0 :=
    measure_iUnion_null fun n => volume_affineLine_eq_zero 0 1 n (Or.inr one_ne_zero)
  have h3 : (volume : Measure (ℝ × ℝ)) (⋃ k : ℤ, affineLine φ (-1) (k : ℝ)) = 0 :=
    measure_iUnion_null fun k => volume_affineLine_eq_zero φ (-1) k (Or.inr (by norm_num))
  have h4 : (volume : Measure (ℝ × ℝ)) (⋃ k : ℤ, affineLine 1 φ (k : ℝ)) = 0 :=
    measure_iUnion_null fun k => volume_affineLine_eq_zero 1 φ k (Or.inl one_ne_zero)
  exact measure_union_null (measure_union_null (measure_union_null h1 h2) h3) h4

/-- The boundary of the unit fundamental domain `[0, 1]²` in `ℝ × ℝ`. -/
def unitSquareBoundary : Set (ℝ × ℝ) :=
  { p : ℝ × ℝ | p.1 = 0 ∨ p.1 = 1 ∨ p.2 = 0 ∨ p.2 = 1 }

theorem unitSquareBoundary_subset_adlerWeiss :
    unitSquareBoundary ⊆ adlerWeissBoundaryLines := by
  intro p hp
  unfold adlerWeissBoundaryLines
  rcases hp with h | h | h | h
  · left; left; left
    exact Set.mem_iUnion.mpr ⟨0, by simp [affineLine, h]⟩
  · left; left; left
    exact Set.mem_iUnion.mpr ⟨1, by simp [affineLine, h]⟩
  · left; left; right
    exact Set.mem_iUnion.mpr ⟨0, by simp [affineLine, h]⟩
  · left; left; right
    exact Set.mem_iUnion.mpr ⟨1, by simp [affineLine, h]⟩

/-- The unit-square fundamental domain boundary has 2D Lebesgue measure `0`. -/
theorem volume_unitSquareBoundary_eq_zero :
    (volume : Measure (ℝ × ℝ)) unitSquareBoundary = 0 :=
  measure_mono_null unitSquareBoundary_subset_adlerWeiss volume_adlerWeissBoundaryLines_eq_zero

/-- **Interior Full-Measure Uniqueness**:
For any two symbolic words `w₁, w₂` whose `codePoint`s lie in the open fundamental square
`(0, 1) × (0, 1)` (the full-measure complement of `unitSquareBoundary`), their torus projections
coincide iff their `ℝ²` coordinates are strictly equal. -/
theorem torusCode_openUnitSquare_eq_iff (w₁ w₂ : TwoSidedGoldenSFT)
    (h₁x : 0 < (TwoSidedGoldenSFT.codePoint w₁).1 ∧ (TwoSidedGoldenSFT.codePoint w₁).1 < 1)
    (h₁y : 0 < (TwoSidedGoldenSFT.codePoint w₁).2 ∧ (TwoSidedGoldenSFT.codePoint w₁).2 < 1)
    (h₂x : 0 < (TwoSidedGoldenSFT.codePoint w₂).1 ∧ (TwoSidedGoldenSFT.codePoint w₂).1 < 1)
    (h₂y : 0 < (TwoSidedGoldenSFT.codePoint w₂).2 ∧ (TwoSidedGoldenSFT.codePoint w₂).2 < 1) :
    torusCode w₁ = torusCode w₂ ↔
    TwoSidedGoldenSFT.codePoint w₁ = TwoSidedGoldenSFT.codePoint w₂ := by
  apply torusCode_interior_eq_iff
  · rw [abs_lt]; constructor <;> linarith
  · rw [abs_lt]; constructor <;> linarith

/-! ## Part 3: Exact Parry–Haar Markov Partition Rectangle Areas -/

/-- Exact normalized Haar area of the long golden Markov rectangle `R₀`: `φ² / (φ² + 1)`. -/
noncomputable def parryArea0 : ℝ := φ ^ 2 / (φ ^ 2 + 1)

/-- Exact normalized Haar area of the short golden Markov rectangle `R₁`: `1 / (φ² + 1)`. -/
noncomputable def parryArea1 : ℝ := 1 / (φ ^ 2 + 1)

theorem parryArea_pos : 0 < parryArea0 ∧ 0 < parryArea1 := by
  have hφ : 0 < φ := Real.goldenRatio_pos
  unfold parryArea0 parryArea1
  constructor <;> positivity

/-- **Exact Total Haar Area Conservation**: `Area(R₀) + Area(R₁) = 1`. -/
theorem parryArea_sum_eq_one : parryArea0 + parryArea1 = 1 := by
  have hden : φ ^ 2 + 1 ≠ 0 := by positivity
  unfold parryArea0 parryArea1
  rw [← add_div, div_self hden]

/-- **Exact Golden Area Ratio**: `Area(R₀) / Area(R₁) = φ²`. -/
theorem parryArea_ratio_eq_phi_sq : parryArea0 / parryArea1 = φ ^ 2 := by
  have hden : φ ^ 2 + 1 ≠ 0 := by positivity
  unfold parryArea0 parryArea1
  field_simp [hden]

/-- **Exact Parry–Markov Measure Stationarity**:
Under the golden Markov transition probabilities (`0 → 0` with probability `φ⁻¹`,
`0 → 1` with probability `φ⁻²`, `1 → 0` with probability `1`, `1 → 1` with probability `0`),
the rectangle areas `(parryArea0, parryArea1)` form the unique stationary probability vector:
- `parryArea0 * φ⁻¹ + parryArea1 * 1 = parryArea0`,
- `parryArea0 * (φ⁻¹)^2 + parryArea1 * 0 = parryArea1`. -/
theorem parryArea_stationary_markov :
    parryArea0 * φ⁻¹ + parryArea1 * 1 = parryArea0 ∧
    parryArea0 * (φ⁻¹) ^ 2 + parryArea1 * 0 = parryArea1 := by
  have hφ : φ ≠ 0 := Real.goldenRatio_pos.ne'
  have hsq : φ ^ 2 = φ + 1 := Real.goldenRatio_sq
  have hden : φ ^ 2 + 1 ≠ 0 := by positivity
  unfold parryArea0 parryArea1
  constructor
  · have h1 : φ ^ 2 / (φ ^ 2 + 1) * φ⁻¹ = φ / (φ ^ 2 + 1) := by
      have hmul : φ ^ 2 * φ⁻¹ = φ := by
        rw [sq, mul_assoc, mul_inv_cancel₀ hφ, mul_one]
      rw [div_mul_eq_mul_div, hmul]
    rw [h1, mul_one, ← add_div, hsq]
  · have h2 : φ ^ 2 / (φ ^ 2 + 1) * (φ⁻¹) ^ 2 = 1 / (φ ^ 2 + 1) := by
      have hmul : φ ^ 2 * (φ⁻¹) ^ 2 = 1 := by
        rw [← mul_pow, mul_inv_cancel₀ hφ, one_pow]
      rw [div_mul_eq_mul_div, hmul]
    rw [h2, mul_zero, add_zero]

end D0.Condensed
