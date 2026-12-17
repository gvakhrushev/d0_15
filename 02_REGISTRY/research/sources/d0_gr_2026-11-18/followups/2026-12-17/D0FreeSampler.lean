import Mathlib.Algebra.BigOperators.Group.Finset.Piecewise
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith

/-!
A test index has a single freely varied answer regardless of how its
coefficient is computed. Both permitted comparisons must leave the other
answers, weights, baseline and coefficients unchanged.
-/

namespace D0FreeSampler

variable {ι : Type*} [Fintype ι]

noncomputable def price (c ε P : ℝ) (π y C : ι → ℝ) : ℝ :=
  c + ε * P + ∑ i, π i * y i * C i

variable {c ε P : ℝ} {π y C : ι → ℝ}

/-- A change of weights leaves every coefficient test unchanged if the
effective multipliers are held fixed. Admissibility of new answers is separate. -/
theorem fixed_multipliers {π' y' : ι → ℝ} (h : ∀ i, π' i * y' i = π i * y i) :
    price c ε P π' y' C = price c ε P π y C := by
  unfold price
  simp_rw [h]

/-- At a solved test the weights and the answers can both change. -/
theorem solved_price (h : ∀ i, C i = 0) :
    price c ε P π y C = c + ε * P := by
  simp [price, h]

/-- Finite drift under a weight change with independently bounded residuals. -/
theorem weight_error (π' : ι → ℝ) {e : ι → ℝ} (he : ∀ i, |C i| ≤ e i) :
    |price c ε P π' y C - price c ε P π y C| ≤
      ∑ i, |(π' i - π i) * y i| * e i := by
  unfold price
  rw [add_sub_add_left_eq_sub, ← Finset.sum_sub_distrib]
  refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
  apply Finset.sum_le_sum
  intro i _
  rw [← sub_mul, ← sub_mul, abs_mul]
  exact mul_le_mul_of_nonneg_left (he i) (abs_nonneg _)

variable [DecidableEq ι]

noncomputable def step (y : ι → ℝ) (i : ι) (t : ℝ) (j : ι) : ℝ :=
  y j + if j = i then t else 0

theorem step_price (i : ι) (t : ℝ) :
    price c ε P π (step y i t) C = price c ε P π y C + π i * t * C i := by
  have hd : ∀ j, π j * step y i t j * C j =
      π j * y j * C j + (if j = i then π i * t * C i else 0) := by
    intro j
    by_cases h : j = i
    · subst j
      simp [step, mul_add, add_mul]
    · simp [step, h]
  unfold price
  simp_rw [hd]
  rw [Finset.sum_add_distrib]
  simp [add_assoc]

/-- Only the positive step is needed for the lower bound. -/
theorem lower_of_plus {i : ι} {t δ : ℝ} (hp : 0 < π i) (ht : 0 < t)
    (h : price c ε P π y C ≤ price c ε P π (step y i t) C + δ) :
    -(δ / (π i * t)) ≤ C i := by
  rw [step_price] at h
  rw [← neg_div, div_le_iff₀ (mul_pos hp ht)]
  linarith only [h]

/-- The negative step may have an independent radius and error budget. -/
theorem upper_of_minus {i : ι} {t δ : ℝ} (hp : 0 < π i) (ht : 0 < t)
    (h : price c ε P π y C ≤ price c ε P π (step y i (-t)) C + δ) :
    C i ≤ δ / (π i * t) := by
  rw [step_price] at h
  rw [le_div_iff₀ (mul_pos hp ht)]
  linarith only [h]

theorem residual_bound {i : ι} {t δ : ℝ} (hp : 0 < π i) (ht : 0 < t)
    (hplus : price c ε P π y C ≤ price c ε P π (step y i t) C + δ)
    (hminus : price c ε P π y C ≤ price c ε P π (step y i (-t)) C + δ) :
    |C i| ≤ δ / (π i * t) :=
  abs_le.mpr ⟨lower_of_plus hp ht hplus, upper_of_minus hp ht hminus⟩

/-- No common step size and no symmetry between the two tests is required. -/
theorem free_sampler {t u : ι → ℝ} (hp : ∀ i, 0 < π i)
    (ht : ∀ i, 0 < t i) (hu : ∀ i, 0 < u i)
    (hplus : ∀ i, price c ε P π y C ≤ price c ε P π (step y i (t i)) C)
    (hminus : ∀ i, price c ε P π y C ≤ price c ε P π (step y i (-(u i))) C) :
    (∀ i, C i = 0) ∧
      ∀ π' y', price c ε P π' y' C = price c ε P π y C := by
  have hz : ∀ i, C i = 0 := by
    intro i
    have lo := lower_of_plus (δ := 0) (hp i) (ht i) (le_add_of_le_of_nonneg
      (hplus i) (le_refl (0 : ℝ)))
    have hi := upper_of_minus (δ := 0) (hp i) (hu i) (le_add_of_le_of_nonneg
      (hminus i) (le_refl (0 : ℝ)))
    exact le_antisymm (by simpa using hi) (by simpa using lo)
  refine ⟨hz, ?_⟩
  intro π' y'
  rw [solved_price hz, solved_price hz]

end D0FreeSampler
