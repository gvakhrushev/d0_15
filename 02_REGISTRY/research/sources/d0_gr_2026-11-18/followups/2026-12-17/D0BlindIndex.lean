import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith

/-!
Two independently tested finite laws. Only their real mass equations
are needed. The hypotheses distinguish the two families of responses.
-/

namespace D0BlindIndex

variable {I : Type*} [Fintype I] [Nonempty I]

private theorem constant_average (u : I → ℝ) (h : ∀ i j, u i = u j) (i : I) :
    u i = (∑ j, u j) / (Fintype.card I : ℝ) := by
  have hn : 0 < (Fintype.card I : ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  rw [eq_div_iff hn.ne']
  calc
    u i * (Fintype.card I : ℝ) = ∑ _j : I, u i := by
      simp only [Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_comm]
    _ = ∑ j, u j := Finset.sum_congr rfl fun j _ => h i j

variable {π τ r : I → ℝ}

/-- Changes of the second law test the first law alone. Changes of the
first law test the second law plus the error of the stated response. -/
theorem independent_index (hπ : ∑ i, π i = 1) (hτ : ∑ i, τ i = 1)
    (htestτ : ∀ i j, π i = π j)
    (htestπ : ∀ i j, r i + τ i = r j + τ j) :
    (∀ i, π i = 1 / (Fintype.card I : ℝ)) ∧
    (∀ i, τ i = 1 / (Fintype.card I : ℝ) + (∑ j, r j) / (Fintype.card I : ℝ) - r i) := by
  constructor
  · intro i
    simpa only [hπ] using constant_average π htestτ i
  · intro i
    have h := constant_average (fun j => r j + τ j) htestπ i
    rw [Finset.sum_add_distrib, hτ, add_div] at h
    linarith only [h]

theorem zero_error (hπ : ∑ i, π i = 1) (hτ : ∑ i, τ i = 1)
    (htestτ : ∀ i j, π i = π j)
    (htestπ : ∀ i j, r i + τ i = r j + τ j) (hr : ∀ i, r i = 0) :
    (∀ i, π i = 1 / (Fintype.card I : ℝ)) ∧ (∀ i, τ i = 1 / (Fintype.card I : ℝ)) := by
  obtain ⟨h₁, h₂⟩ := independent_index hπ hτ htestτ htestπ
  exact ⟨h₁, by simpa [hr] using h₂⟩

/-- Averaging pairwise differences retains both endpoint errors. -/
theorem mean_error {c δ : ℝ} (u : I → ℝ) (h : ∀ i, |u i - c| ≤ δ) (i : I) :
    |u i - (∑ j, u j) / (Fintype.card I : ℝ)| ≤ 2 * δ := by
  have hn : 0 < (Fintype.card I : ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  have hs : |∑ j, (u i - u j)| ≤ ∑ _j : I, 2 * δ := by
    refine (Finset.abs_sum_le_sum_abs _ _).trans (Finset.sum_le_sum ?_)
    intro j _
    obtain ⟨hi₁, hi₂⟩ := abs_le.mp (h i)
    obtain ⟨hj₁, hj₂⟩ := abs_le.mp (h j)
    rw [abs_le]
    constructor <;> linarith only [hi₁, hi₂, hj₁, hj₂]
  have hid : u i - (∑ j, u j) / (Fintype.card I : ℝ) =
      (∑ j, (u i - u j)) / (Fintype.card I : ℝ) := by
    rw [Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ, nsmul_eq_mul,
      sub_div, mul_comm _ (u i), mul_div_cancel_right₀ _ hn.ne']
  rw [hid, abs_div, abs_of_pos hn, div_le_iff₀ hn, mul_comm (2 * δ)]
  simpa only [Finset.sum_const, Finset.card_univ, nsmul_eq_mul] using hs

theorem uniform_error {c δ : ℝ} (hπ : ∑ i, π i = 1)
    (h : ∀ i, |π i - c| ≤ δ) (i : I) :
    |π i - 1 / (Fintype.card I : ℝ)| ≤ 2 * δ := by
  simpa only [hπ] using mean_error π h i

theorem corrected_error {c δ : ℝ} (hτ : ∑ i, τ i = 1)
    (h : ∀ i, |r i + τ i - c| ≤ δ) (i : I) :
    |τ i - (1 / (Fintype.card I : ℝ) + (∑ j, r j) / (Fintype.card I : ℝ) - r i)| ≤
      2 * δ := by
  have hmean := mean_error (fun j => r j + τ j) h i
  rw [Finset.sum_add_distrib, hτ, add_div, abs_le] at hmean
  rw [abs_le]
  constructor <;> linarith only [hmean.1, hmean.2]

end D0BlindIndex
