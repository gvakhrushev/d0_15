import Mathlib

/-!
A mixed difference certifies two opposite variations of one price.
All comparisons use the same centre. The measured prices may have
independent errors even when two corners have the same exact input.
-/

namespace D0FieldSaddle

variable {a b c d m δ g η : ℝ}

/-- The two diagonal means lie on opposite sides of the arithmetic mean. -/
theorem mixed_corners (hmean : 4 * m = a + b + c + d)
    (hmix : 4 * δ ≤ a - b - c + d) :
    (m + δ ≤ a ∨ m + δ ≤ d) ∧ (b ≤ m - δ ∨ c ≤ m - δ) := by
  constructor
  · by_contra! h
    linarith
  · by_contra! h
    linarith

/-- The slope and accuracy requirements concern only this endpoint and the centre. -/
structure Reading (F : ℝ → ℝ) (m g η x p : ℝ) : Prop where
  up : m ≤ x → g * (x - m) ≤ F x - F m
  down : x ≤ m → g * (m - x) ≤ F m - F x
  error : |p - F x| ≤ η

variable {F : ℝ → ℝ} {x p p₀ pa pb pc pd : ℝ}

theorem higher (h : Reading F m g η x p) (h₀ : |p₀ - F m| ≤ η)
    (hg : 0 ≤ g) (hδ : 0 ≤ δ) (hx : m + δ ≤ x) :
    p₀ + (g * δ - 2 * η) ≤ p := by
  have hgain := mul_le_mul_of_nonneg_left (show δ ≤ x - m by linarith) hg
  linarith only [hgain, h.up (by linarith), (abs_le.mp h.error).1, (abs_le.mp h₀).2]

theorem lower (h : Reading F m g η x p) (h₀ : |p₀ - F m| ≤ η)
    (hg : 0 ≤ g) (hδ : 0 ≤ δ) (hx : x ≤ m - δ) :
    p ≤ p₀ - (g * δ - 2 * η) := by
  have hgain := mul_le_mul_of_nonneg_left (show δ ≤ m - x by linarith) hg
  linarith only [hgain, h.down (by linarith), (abs_le.mp h.error).2, (abs_le.mp h₀).1]

/-- A strict saddle follows whenever the positive signal exceeds both endpoint errors. -/
theorem mixed_prices (hmean : 4 * m = a + b + c + d)
    (hmix : 4 * δ ≤ a - b - c + d) (hg : 0 ≤ g) (hδ : 0 ≤ δ)
    (h₀ : |p₀ - F m| ≤ η) (ha : Reading F m g η a pa)
    (hb : Reading F m g η b pb) (hc : Reading F m g η c pc)
    (hd : Reading F m g η d pd) :
    (p₀ + (g * δ - 2 * η) ≤ pa ∨ p₀ + (g * δ - 2 * η) ≤ pd) ∧
    (pb ≤ p₀ - (g * δ - 2 * η) ∨ pc ≤ p₀ - (g * δ - 2 * η)) := by
  obtain ⟨hu, hl⟩ := mixed_corners hmean hmix
  exact ⟨hu.imp (higher ha h₀ hg hδ) (higher hd h₀ hg hδ),
    hl.imp (lower hb h₀ hg hδ) (lower hc h₀ hg hδ)⟩

variable {ι : Type*} {s : Finset ι} {w k y : ι → ℝ}

/-- The contrast k is a signed perturbation of a probability vector w.
The masses w + k and w - k remain probabilities. This includes asymmetric
rectangles as well as a balanced Walsh contrast with k = ±w. -/
theorem weighted_corners (hw : ∑ i ∈ s, w i = 1)
    (hk : ∑ i ∈ s, k i = 0) (hbound : ∀ i ∈ s, |k i| ≤ w i)
    (hmean : ∑ i ∈ s, w i * y i = m) (hmix : δ ≤ ∑ i ∈ s, k i * y i) :
    (∃ i ∈ s, m + δ ≤ y i) ∧ (∃ j ∈ s, y j ≤ m - δ) := by
  have hs : s.Nonempty := Finset.nonempty_of_sum_ne_zero (hw.trans_ne one_ne_zero)
  obtain ⟨i, hi, hi'⟩ := s.exists_max_image y hs
  obtain ⟨j, hj, hj'⟩ := s.exists_min_image y hs
  constructor
  · refine ⟨i, hi, ?_⟩
    calc
      m + δ ≤ m + ∑ l ∈ s, k l * y l := add_le_add_right hmix _
      _ = ∑ l ∈ s, (w l + k l) * y l := by
        simp only [add_mul, Finset.sum_add_distrib, hmean]
      _ ≤ ∑ l ∈ s, (w l + k l) * y i := by
        apply Finset.sum_le_sum
        intro l hl
        exact mul_le_mul_of_nonneg_left (hi' l hl) (by linarith [(abs_le.mp (hbound l hl)).1])
      _ = y i := by rw [← Finset.sum_mul, Finset.sum_add_distrib, hw, hk, add_zero, one_mul]
  · refine ⟨j, hj, ?_⟩
    calc
      y j = ∑ l ∈ s, (w l - k l) * y j := by
        rw [← Finset.sum_mul, Finset.sum_sub_distrib, hw, hk, sub_zero, one_mul]
      _ ≤ ∑ l ∈ s, (w l - k l) * y l := by
        apply Finset.sum_le_sum
        intro l hl
        exact mul_le_mul_of_nonneg_left (hj' l hl) (sub_nonneg.mpr (abs_le.mp (hbound l hl)).2)
      _ = m - ∑ l ∈ s, k l * y l := by
        simp only [sub_mul, Finset.sum_sub_distrib, hmean]
      _ ≤ m - δ := sub_le_sub_left hmix _

/-- Both measured variations survive arbitrary admissible asymmetric weights. -/
theorem weighted_prices {price : ι → ℝ} (hw : ∑ i ∈ s, w i = 1)
    (hk : ∑ i ∈ s, k i = 0) (hbound : ∀ i ∈ s, |k i| ≤ w i)
    (hmean : ∑ i ∈ s, w i * y i = m) (hmix : δ ≤ ∑ i ∈ s, k i * y i)
    (hg : 0 ≤ g) (hδ : 0 ≤ δ) (h₀ : |p₀ - F m| ≤ η)
    (hp : ∀ i ∈ s, Reading F m g η (y i) (price i)) :
    (∃ i ∈ s, p₀ + (g * δ - 2 * η) ≤ price i) ∧
    (∃ j ∈ s, price j ≤ p₀ - (g * δ - 2 * η)) := by
  obtain ⟨⟨i, hi, hu⟩, ⟨j, hj, hl⟩⟩ := weighted_corners hw hk hbound hmean hmix
  exact ⟨⟨i, hi, higher (hp i hi) h₀ hg hδ hu⟩, ⟨j, hj, lower (hp j hj) h₀ hg hδ hl⟩⟩


end D0FieldSaddle
