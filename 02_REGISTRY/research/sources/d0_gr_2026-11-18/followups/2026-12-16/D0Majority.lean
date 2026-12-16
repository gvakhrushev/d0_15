import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith

/-!
Stability from a single threshold comparison.  The two linear inequalities
encode the two pieces of the comparison curve at the event with masses a, b.
No division by an event probability is required.
-/

namespace D0Majority

variable {a b s t θ δ ε η : ℝ}

/-- The signs of a and 1 - a allow a common upper bound η on s - t.
The location of s relative to a is unnecessary once a piece is certified. -/
theorem weightedGap (ha : 0 ≤ a) (ha₁ : a ≤ 1) (hba : b ≤ a)
    (hη : 0 ≤ η) (hst : s - t ≤ η)
    (h : t * a ≤ b * s ∨ (t - b) * (1 - a) ≤ (1 - b) * (s - a)) :
    min s (1 - s) * (a - b) ≤ max a (1 - a) * η := by
  have hab := sub_nonneg.mpr hba
  rcases h with h | h
  · calc
      _ ≤ s * (a - b) := mul_le_mul_of_nonneg_right (min_le_left _ _) hab
      _ ≤ a * (s - t) := by linarith only [h]
      _ ≤ a * η := mul_le_mul_of_nonneg_left hst ha
      _ ≤ _ := mul_le_mul_of_nonneg_right (le_max_left _ _) hη
  · calc
      _ ≤ (1 - s) * (a - b) := mul_le_mul_of_nonneg_right (min_le_right _ _) hab
      _ ≤ (1 - a) * (s - t) := by linarith only [h]
      _ ≤ (1 - a) * η := mul_le_mul_of_nonneg_left hst (sub_nonneg.mpr ha₁)
      _ ≤ _ := mul_le_mul_of_nonneg_right (le_max_right _ _) hη

/-- A threshold θ with overshoot δ and shortfall ε.
The coefficient is positive whenever 0 < θ and θ + δ < 1. -/
theorem threshold (ha : 0 ≤ a) (ha₁ : a ≤ 1) (hba : b ≤ a)
    (hδ : 0 ≤ δ) (hε : 0 ≤ ε)
    (hs : θ ≤ s) (hs₁ : s ≤ θ + δ) (ht : θ - ε ≤ t)
    (h : t * a ≤ b * s ∨ (t - b) * (1 - a) ≤ (1 - b) * (s - a)) :
    min θ (1 - θ - δ) * (a - b) ≤ δ + ε := by
  have hη := add_nonneg hδ hε
  have hm : min θ (1 - θ - δ) ≤ min s (1 - s) :=
    min_le_min hs (by linarith only [hs₁])
  have hmax : max a (1 - a) ≤ 1 := max_le ha₁ (by linarith only [ha])
  calc
    _ ≤ min s (1 - s) * (a - b) := mul_le_mul_of_nonneg_right hm (sub_nonneg.mpr hba)
    _ ≤ max a (1 - a) * (δ + ε) :=
      weightedGap ha ha₁ hba hη (by linarith only [hs₁, ht]) h
    _ ≤ 1 * (δ + ε) := mul_le_mul_of_nonneg_right hmax hη
    _ = _ := one_mul _

/-- The majority case, including equality at the threshold and at the join. -/
theorem majority (ha : 0 ≤ a) (ha₁ : a ≤ 1) (hba : b ≤ a) (hδ : 0 ≤ δ)
    (hs : 1 / 2 ≤ s) (hs₁ : s ≤ 1 / 2 + δ) (ht : 1 / 2 ≤ t)
    (h : (s ≤ a ∧ t * a ≤ b * s) ∨
         (a ≤ s ∧ (t - b) * (1 - a) ≤ (1 - b) * (s - a))) :
    (1 / 2 - δ) * (a - b) ≤ δ := by
  have bound := threshold ha ha₁ hba hδ (le_refl (0 : ℝ)) hs hs₁
    (by simpa only [sub_zero] using ht) (h.imp And.right And.right)
  have hm : min (1 / 2 : ℝ) (1 - 1 / 2 - δ) = 1 / 2 - δ := by
    rw [min_eq_right (by linarith only [hδ])]
    linarith
  rwa [hm, add_zero] at bound

#print axioms weightedGap
#print axioms threshold
#print axioms majority

variable {x y u e θ₀ θ₁ θ₂ θ₃ : ℝ}

/-- Each of the four comparisons may use its own coefficient. -/
theorem fourComparisons (he : 0 ≤ e)
    (h₀ : 1 / 4 ≤ θ₀) (h₁ : θ₁ ≤ 3 / 4)
    (h₂ : 1 / 4 ≤ θ₂ ∧ θ₂ ≤ 3 / 4) (h₃ : 1 / 4 ≤ θ₃ ∧ θ₃ ≤ 3 / 4)
    (p₀ : -θ₀ * y ≤ 17 * e) (p₁ : (1 - θ₁) * y ≤ 17 * e)
    (p₂ : x - θ₂ * y ≤ 17 * e) (p₃ : (y - x) - θ₃ * y ≤ 17 * e) :
    |y| ≤ 68 * e ∧ |x| ≤ 68 * e := by
  rw [abs_le, abs_le]
  rcases le_total 0 y with hy | hy
  · have hy' : y ≤ 68 * e := by
      linarith only [p₁, mul_le_mul_of_nonneg_right h₁ hy]
    have k₂ := mul_le_mul_of_nonneg_right h₂.2 hy
    have k₃ := mul_le_mul_of_nonneg_right h₃.2 hy
    exact ⟨⟨by linarith only [he, hy], hy'⟩,
      ⟨by linarith only [p₃, k₃, he, hy], by linarith only [p₂, k₂, hy']⟩⟩
  · have hy' : -(68 * e) ≤ y := by
      linarith only [p₀, mul_le_mul_of_nonpos_right h₀ hy]
    have k₂ := mul_le_mul_of_nonpos_right h₂.1 hy
    have k₃ := mul_le_mul_of_nonpos_right h₃.1 hy
    exact ⟨⟨hy', by linarith only [he, hy]⟩,
      ⟨by linarith only [p₃, k₃, hy'], by linarith only [p₂, k₂, he, hy]⟩⟩

variable {ι : Type*} {S : Finset ι} {w f c : ι → ℝ} {r : ℝ}

/-- Averaging the upper tests does not introduce a factor for their number. -/
theorem weightedUpper (hw : ∀ i ∈ S, 0 ≤ w i) (h1 : ∑ i ∈ S, w i = 1)
    (hf : ∀ i ∈ S, f i ≤ r) : ∑ i ∈ S, w i * f i ≤ r := by
  calc
    _ ≤ ∑ i ∈ S, w i * r :=
      Finset.sum_le_sum fun i hi => mul_le_mul_of_nonneg_left (hf i hi) (hw i hi)
    _ = r := by rw [← Finset.sum_mul, h1, one_mul]

/-- Apply this to each of the four residuals, with its own finite test family.
The signed type error may have a different bounded coefficient in each test. -/
theorem weightedResidual (hu : |u| ≤ 16 * e)
    (hw : ∀ i ∈ S, 0 ≤ w i) (h1 : ∑ i ∈ S, w i = 1)
    (hf : ∀ i ∈ S, f i ≤ e) (hc : ∀ i ∈ S, |c i| ≤ 1)
    (hr : r ≤ ∑ i ∈ S, w i * (f i + c i * u)) : r ≤ 17 * e := by
  apply hr.trans
  refine weightedUpper hw h1 ?_
  intro i hi
  have hcu : c i * u ≤ 16 * e := by
    calc
      _ ≤ |c i * u| := le_abs_self _
      _ = |c i| * |u| := abs_mul _ _
      _ ≤ 1 * |u| := mul_le_mul_of_nonneg_right (hc i hi) (abs_nonneg _)
      _ ≤ _ := by simpa only [one_mul] using hu
  linarith only [hf i hi, hcu]

#print axioms fourComparisons
#print axioms weightedUpper
#print axioms weightedResidual

end D0Majority
