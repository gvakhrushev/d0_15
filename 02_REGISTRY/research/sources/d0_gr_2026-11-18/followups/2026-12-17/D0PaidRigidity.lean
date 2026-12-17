import Mathlib

/-!
Weighted slack for finite transitions. The state space may change with time.
The balance identity needs neither positivity nor normalization. The rigidity
statements apply only on the support of the transported mass.
-/

namespace D0PaidRigidity

noncomputable section
open Finset

section Step

variable {I J : Type*} [Fintype I] [Fintype J]

def mean (m f : I → ℝ) : ℝ := ∑ i, m i * f i

def slack (P : I → J → ℝ) (f : I → ℝ) (g : J → ℝ) (i : I) : ℝ :=
  f i - ∑ j, P i j * g j

variable {m : I → ℝ} {n : J → ℝ} {P : I → J → ℝ}

theorem step_balance (f : I → ℝ) (g : J → ℝ)
    (hflow : ∀ j, n j = ∑ i, m i * P i j) :
    mean m (slack P f g) = mean m f - mean n g := by
  simp only [mean, slack, mul_sub, sum_sub_distrib, mul_sum, hflow, sum_mul, mul_assoc]
  rw [sum_comm (s := univ) (t := univ) (f := fun i j => m i * (P i j * g j))]

theorem step_rigidity {f : I → ℝ} {g : J → ℝ} (hm : ∀ i, 0 ≤ m i)
    (hflow : ∀ j, n j = ∑ i, m i * P i j)
    (hs : ∀ i, (∑ j, P i j * g j) ≤ f i)
    (hend : mean m f ≤ mean n g) {i : I} (hi : 0 < m i) :
    slack P f g i = 0 := by
  have hpos : ∀ a ∈ univ, 0 ≤ m a * slack P f g a :=
    fun a _ => mul_nonneg (hm a) (sub_nonneg.mpr (hs a))
  have heq : mean m (slack P f g) = 0 := by
    refine le_antisymm ?_ (sum_nonneg hpos)
    rw [step_balance f g hflow]
    exact sub_nonpos.mpr hend
  have hw := (sum_eq_zero_iff_of_nonneg hpos).mp heq i (mem_univ i)
  exact (mul_eq_zero.mp hw).resolve_left hi.ne'

omit [Fintype I] in
theorem step_one {f : I → ℝ} {g : J → ℝ} {i : I}
    (hrow : ∑ j, P i j = 1) (hs : slack P f g i = 0)
    (hone : ∀ j, P i j ≠ 0 → g j = 1) : f i = 1 := by
  calc
    f i = ∑ j, P i j * g j := sub_eq_zero.mp hs
    _ = ∑ j, P i j := by
      refine sum_congr rfl fun j _ => ?_
      by_cases h : P i j = 0
      · rw [h, zero_mul]
      · rw [hone j h, mul_one]
    _ = 1 := hrow

omit [Fintype J] in
theorem positive_successor (hm : ∀ i, 0 ≤ m i) (hp : ∀ i j, 0 ≤ P i j)
    (hflow : ∀ j, n j = ∑ i, m i * P i j)
    {i : I} {j : J} (hi : 0 < m i) (hij : 0 < P i j) : 0 < n j := by
  rw [hflow]
  exact (mul_pos hi hij).trans_le
    (single_le_sum (fun a _ => mul_nonneg (hm a) (hp a j)) (mem_univ i))

end Step

section Chain

variable {I : ℕ → Type*} [∀ t, Fintype (I t)] {T : ℕ}
    {P : ∀ t, I t → I (t+1) → ℝ} {m f : ∀ t, I t → ℝ}
    (hflow : ∀ t < T, ∀ j, m (t+1) j = ∑ i, m t i * P t i j)

include hflow

theorem chain_balance (g : ∀ t, I t → ℝ) :
    (∑ t ∈ range T, mean (m t) (slack (P t) (g t) (g (t+1)))) =
      mean (m 0) (g 0) - mean (m T) (g T) := by
  rw [← sum_range_sub' (fun t => mean (m t) (g t)) T]
  exact sum_congr rfl fun t ht => step_balance _ _ (hflow t (mem_range.mp ht))

variable (hp : ∀ t < T, ∀ i j, 0 ≤ P t i j) (hm0 : ∀ i, 0 ≤ m 0 i)

include hp hm0

theorem mass_nonneg {t : ℕ} (ht : t ≤ T) : ∀ i, 0 ≤ m t i := by
  induction t with
  | zero => exact hm0
  | succ t ih =>
    intro j
    rw [hflow t ht]
    exact sum_nonneg fun i _ => mul_nonneg (ih (Nat.le_of_succ_le ht) i) (hp t ht i j)

/-- Any nonnegative residual dominated by the slack is paid for by total drift. -/
theorem chain_residual {e : ∀ t, I t → ℝ}
    (he : ∀ t < T, ∀ i, 0 ≤ e t i ∧ e t i ≤ slack (P t) (f t) (f (t+1)) i) :
    0 ≤ (∑ t ∈ range T, mean (m t) (e t)) ∧
    (∑ t ∈ range T, mean (m t) (e t)) ≤ mean (m 0) (f 0) - mean (m T) (f T) := by
  constructor
  · refine sum_nonneg fun t ht => sum_nonneg fun i _ => ?_
    have h := mem_range.mp ht
    exact mul_nonneg (mass_nonneg hflow hp hm0 h.le i) (he t h i).1
  · rw [← chain_balance hflow f]
    refine sum_le_sum fun t ht => sum_le_sum fun i _ => ?_
    have h := mem_range.mp ht
    exact mul_le_mul_of_nonneg_left (he t h i).2 (mass_nonneg hflow hp hm0 h.le i)

variable (hs : ∀ t < T, ∀ i, (∑ j, P t i j * f (t+1) j) ≤ f t i)
    (hend : mean (m 0) (f 0) ≤ mean (m T) (f T))

include hs

/-- A single state with positive mass has slack at most the total drift
divided by that mass. The product form remains valid at mass zero. -/
theorem state_bound {t : ℕ} (ht : t < T) (i : I t) :
    m t i * slack (P t) (f t) (f (t+1)) i ≤ mean (m 0) (f 0) - mean (m T) (f T) := by
  have hnonneg : ∀ u < T, ∀ a, 0 ≤ m u a * slack (P u) (f u) (f (u+1)) a :=
    fun u hu a => mul_nonneg (mass_nonneg hflow hp hm0 hu.le a) (sub_nonneg.mpr (hs u hu a))
  rw [← chain_balance hflow f]
  have hpos : ∀ u ∈ range T, 0 ≤ mean (m u) (slack (P u) (f u) (f (u+1))) :=
    fun u hu => sum_nonneg fun a _ => hnonneg u (mem_range.mp hu) a
  refine le_trans ?_ (single_le_sum hpos (mem_range.mpr ht))
  exact single_le_sum (fun a _ => hnonneg t ht a) (mem_univ i)

include hend

theorem chain_rigidity {t : ℕ} (ht : t < T) {i : I t} (hi : 0 < m t i) :
    slack (P t) (f t) (f (t+1)) i = 0 := by
  have h := (state_bound hflow hp hm0 hs ht i).trans (sub_nonpos.mpr hend)
  apply le_antisymm _ (sub_nonneg.mpr (hs t ht i))
  exact le_of_mul_le_mul_left (by rw [mul_zero]; exact h) hi

/-- A terminal value one on positive mass propagates backwards on the support.
Zero-weight successors impose no condition on future values. -/
theorem chain_one (hrow : ∀ t < T, ∀ i, ∑ j, P t i j = 1)
    (hterm : ∀ j, 0 < m T j → f T j = 1) {t : ℕ} (ht : t ≤ T) :
    ∀ i, 0 < m t i → f t i = 1 := by
  induction ht using Nat.decreasingInduction with
  | self => exact hterm
  | of_succ u hu ih =>
    intro i hi
    refine step_one (hrow u hu i) (chain_rigidity hflow hp hm0 hs hend hu hi) ?_
    intro j hij
    exact ih j (positive_successor (mass_nonneg hflow hp hm0 hu.le) (hp u hu)
      (hflow u hu) hi (lt_of_le_of_ne (hp u hu i j) (Ne.symm hij)))

end Chain
end

#print axioms step_rigidity
#print axioms chain_residual
#print axioms chain_rigidity
#print axioms chain_one

end D0PaidRigidity
