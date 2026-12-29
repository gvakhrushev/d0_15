import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
Finite algebra used in PRECISION_COST_RU.md, equations (6)-(7) and (11).
The powers of the clock base enter as weights. No law for physical instruments
or empirical frequencies is inferred from the Lean type of a weight.
-/

namespace D0.PrecisionPrice

variable {X : Type*} [Fintype X]

/-- Equality after averaging positive rows with nonnegative losses. -/
private theorem no_loss (w d : X → ℝ) (hw : ∀ x, 0 < w x) (hd : ∀ x, 0 ≤ d x)
    (h : ∑ x, w x * d x ≤ 0) (x : X) : d x = 0 := by
  have hn : ∀ y ∈ Finset.univ, 0 ≤ w y * d y :=
    fun y _ => mul_nonneg (hw y).le (hd y)
  have h0 := le_antisymm h (Finset.sum_nonneg hn)
  have h1 := (Finset.sum_eq_zero_iff_of_nonneg hn).mp h0 x (Finset.mem_univ x)
  exact (mul_eq_zero.mp h1).resolve_left (hw x).ne'

/-- The three unnormalized rows have weights 1, f, f, b.
The last may have a surplus over the product. -/
theorem repeated_read (w f b : X → ℝ) (hw : ∀ x, 0 < w x)
    (hb : ∀ x, f x ^ 2 ≤ b x)
    (h : ∑ x, w x * (1 - f x - f x + b x) ≤ 0) (x : X) :
    f x = 1 ∧ b x = 1 := by
  have hd : ∀ y, 0 ≤ 1 - f y - f y + b y := by
    intro y
    nlinarith [sq_nonneg (1 - f y), hb y]
  have hx := no_loss w _ hw hd h x
  have sq : (1 - f x) ^ 2 = 0 := by
    nlinarith [sq_nonneg (1 - f x), hb x]
  have hf := sub_eq_zero.mp (sq_eq_zero_iff.mp sq)
  exact ⟨hf.symm, by linarith⟩

/-- a is the common full-address weight and u the credit weight.
The conclusion applies to every occupied name, not just on average. -/
theorem calibrated_read (w f b μ a u : X → ℝ)
    (hw : ∀ x, 0 < w x) (hb : ∀ x, f x ^ 2 ≤ b x)
    (h : ∑ x, w x * (1 - f x - f x + b x) ≤ 0)
    (factor : ∀ x, a x = f x * u x)
    (cap : ∀ x, μ x ≤ u x) (mass : ∑ x, μ x = 1)
    (kraft : ∑ x, a x ≤ 1) (x : X) :
    μ x = a x ∧ a x = u x := by
  have ha (y : X) : a y = u y := by
    rw [factor, (repeated_read w f b hw hb h y).1, one_mul]
  have hd (y : X) : 0 ≤ a y - μ y := by rw [ha]; exact sub_nonneg.mpr (cap y)
  have hsum : ∑ y, (1 : ℝ) * (a y - μ y) ≤ 0 := by
    simp only [one_mul, Finset.sum_sub_distrib, mass]
    exact sub_nonpos.mpr kraft
  have he := no_loss (fun _ => (1 : ℝ)) _ (fun _ => one_pos) hd hsum x
  exact ⟨(sub_eq_zero.mp he).symm, ha x⟩

/-- A positive comparison with the branch that keeps its old receipt.
Here f can be the product of all the multipliers on a path. -/
theorem paid_branch (μ f : X → ℝ) (hμ : ∀ x, 0 < μ x)
    (bound : ∀ x, f x ≤ 1)
    (odds : ∑ x, μ x ≤ ∑ x, μ x * f x) (x : X) : f x = 1 := by
  have h : ∑ y, μ y * (1 - f y) ≤ 0 := by
    simp only [mul_sub, mul_one, Finset.sum_sub_distrib]
    exact sub_nonpos.mpr odds
  exact (sub_eq_zero.mp (no_loss μ _ hμ (fun y => sub_nonneg.mpr (bound y)) h x)).symm

/-- The sign of the price difference when f is a decreasing exponential. -/
noncomputable def report (r : ℝ) : ℝ := if r < 1 then 1 else if 1 < r then -1 else 0

theorem report_abs (r : ℝ) : |report r| ≤ 1 := by
  by_cases h : r < 1
  · simp [report, h]
  · by_cases h' : 1 < r <;> simp [report, h, h']

theorem report_difference (r : ℝ) : report r - r * report r = |r - 1| := by
  rcases lt_trichotomy r 1 with h | h | h
  · rw [abs_of_nonpos (sub_nonpos.mpr h.le)]
    simp only [report, if_pos h]
    ring
  · simp [h]
  · rw [abs_of_nonneg (sub_nonneg.mpr h.le)]
    simp only [report, if_neg (not_lt.mpr h.le), if_pos h]
    ring

noncomputable def bias (μ f : X → ℝ) := ∑ x, μ x * report (f x)
noncomputable def normalizer (μ f : X → ℝ) := ∑ x, μ x * f x
noncomputable def loss (μ f : X → ℝ) := ∑ x, μ x * |f x - 1|
noncomputable def discrepancy (μ f : X → ℝ) :=
  bias μ f * normalizer μ f - ∑ x, μ x * f x * report (f x)

theorem signed_identity (μ f : X → ℝ) : discrepancy μ f =
    loss μ f + bias μ f * (normalizer μ f - 1) := by
  have h : bias μ f - (∑ x, μ x * f x * report (f x)) = loss μ f := by
    unfold bias loss
    rw [← Finset.sum_sub_distrib]
    apply Finset.sum_congr rfl
    intro x _
    rw [← report_difference, mul_sub, mul_assoc]
  unfold discrepancy
  linarith

theorem normalizer_bound (μ f : X → ℝ) (hμ : ∀ x, 0 ≤ μ x) (mass : ∑ x, μ x = 1) :
    |normalizer μ f - 1| ≤ loss μ f := by
  have h : normalizer μ f - 1 = ∑ x, μ x * (f x - 1) := by
    simp only [normalizer, mul_sub, mul_one, Finset.sum_sub_distrib, mass]
  rw [h]
  refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
  apply Finset.sum_le_sum
  intro y _
  rw [abs_mul, abs_of_nonneg (hμ y)]

theorem signed_bound (μ f : X → ℝ) (hμ : ∀ x, 0 ≤ μ x) (mass : ∑ x, μ x = 1) :
    (1 - |bias μ f|) * loss μ f ≤ discrepancy μ f := by
  have t := mul_le_mul_of_nonneg_left (normalizer_bound μ f hμ mass) (abs_nonneg (bias μ f))
  rw [← abs_mul] at t
  rw [signed_identity]
  linarith [neg_le_abs (bias μ f * (normalizer μ f - 1))]

theorem stop_bias (μ f : X → ℝ) (hμ : ∀ x, 0 ≤ μ x) (mass : ∑ x, μ x = 1)
    (s : X) (stop : f s = 1) : μ s ≤ 1 - |bias μ f| := by
  let d (x : X) := μ x - |μ x * report (f x)|
  have hn : ∀ y ∈ Finset.univ, 0 ≤ d y := by
    intro y _
    unfold d
    rw [abs_mul, abs_of_nonneg (hμ y)]
    exact sub_nonneg.mpr (mul_le_of_le_one_right (hμ y) (report_abs _))
  have h := Finset.single_le_sum hn (Finset.mem_univ s)
  have hs : d s = μ s := by simp [d, stop, report]
  rw [hs] at h
  unfold d at h
  rw [Finset.sum_sub_distrib, mass] at h
  exact h.trans (sub_le_sub_left (Finset.abs_sum_le_sum_abs _ _) _)

theorem stopped_bound (μ f : X → ℝ) (hμ : ∀ x, 0 ≤ μ x) (mass : ∑ x, μ x = 1)
    (s : X) (stop : f s = 1) : μ s * loss μ f ≤ discrepancy μ f := by
  have hl : 0 ≤ loss μ f := Finset.sum_nonneg (fun y _ => mul_nonneg (hμ y) (abs_nonneg _))
  exact (mul_le_mul_of_nonneg_right (stop_bias μ f hμ mass s stop) hl).trans
    (signed_bound μ f hμ mass)

theorem stopped_equality (μ f : X → ℝ) (hμ : ∀ x, 0 < μ x) (mass : ∑ x, μ x = 1)
    (s : X) (stop : f s = 1) (agree : discrepancy μ f ≤ 0) (x : X) : f x = 1 := by
  have h := (stopped_bound μ f (fun y => (hμ y).le) mass s stop).trans agree
  have hl : loss μ f ≤ 0 := nonpos_of_mul_nonpos_right h (hμ s)
  exact sub_eq_zero.mp (abs_eq_zero.mp (no_loss μ _ hμ (fun y => abs_nonneg (f y - 1)) hl x))

/-- One finite test for the actual law and the net bill. u is the warm
address capacity multiplied by the sampling probability of the old prefix,
r is the observed conditional probability divided by the warm capacity.
The first launch has law m. t is phi^(net charge - warm address cost).
The second independent launch is integrated out by the collision test.

On occupied (old task, new answer) rows, a is the old task's capacity
and b is cold address capacity times residual witness capacity. The
old rows cover their whole code. No outcome probabilities are assumed
equal to those capacities. -/
theorem paired_receipt {K : Type*} [Fintype K] (name : X → K)
    (m t a b : X → ℝ) (u r : K → ℝ)
    (hm : ∀ x, 0 < m x) (hu : ∀ k, 0 < u k) (hr : ∀ k, 0 ≤ r k)
    (mass : ∑ x, m x = 1) (kraft : ∑ k, u k ≤ 1)
    (push : ∀ f : K → ℝ, ∑ x, m x * f (name x) = ∑ k, u k * (r k * f k))
    (test : ∑ x, m x * (r (name x) * max 1 (t x)) ≤ 1)
    (hb : ∀ x, 0 < b x) (covered : 1 ≤ ∑ x, a x)
    (witness : ∑ x, b x ≤ 1) (paid : ∀ x, a x ≤ t x * b x) :
    (∀ k, r k = 1) ∧ (∀ x, t x = 1 ∧ a x = b x) ∧
    (∑ k, u k) = 1 ∧ (∑ x, a x) = 1 ∧ (∑ x, b x) = 1 := by
  have first := push (fun _ => 1)
  simp only [mul_one, mass] at first
  have second : ∑ k, u k * (r k * r k) ≤ 1 := by
    rw [← push r]
    refine le_trans (Finset.sum_le_sum fun x _ => ?_) test
    exact mul_le_mul_of_nonneg_left
      (le_mul_of_one_le_right (hr _) (le_max_left _ _)) (hm x).le
  have sq : ∑ k, u k * (1 - r k - r k + r k * r k) ≤ 0 := by
    simp only [mul_add, mul_sub, mul_one, Finset.sum_add_distrib, Finset.sum_sub_distrib]
    linarith
  have correct (k : K) : r k = 1 :=
    (repeated_read u r (fun i => r i * r i) hu (fun i => (pow_two (r i)).le) sq k).1
  simp only [correct, mul_one, one_mul] at first test
  have clip (x : X) : t x ≤ 1 := by
    have h : ∑ y, m y * (max 1 (t y) - 1) ≤ 0 := by
      simp only [mul_sub, mul_one, Finset.sum_sub_distrib, mass]
      exact sub_nonpos.mpr test
    have h' := no_loss m _ hm (fun y => sub_nonneg.mpr (le_max_left _ _)) h x
    exact (le_max_right _ _).trans (sub_eq_zero.mp h').le
  have le (x : X) : a x ≤ b x :=
    (paid x).trans (mul_le_of_le_one_left (hb x).le (clip x))
  have eq (x : X) : a x = b x := by
    have h : ∑ y, (1 : ℝ) * (b y - a y) ≤ 0 := by
      simp only [one_mul, Finset.sum_sub_distrib]
      linarith
    exact (sub_eq_zero.mp (no_loss _ _ (fun _ => one_pos)
      (fun y => sub_nonneg.mpr (le y)) h x)).symm
  have bt (x : X) : 1 ≤ t x := by
    apply le_of_mul_le_mul_right _ (hb x)
    rw [one_mul]
    simpa only [eq] using paid x
  have total := Finset.sum_le_sum (s := Finset.univ) (fun x _ => le x)
  exact ⟨correct, fun x => ⟨le_antisymm (clip x) (bt x), eq x⟩,
    first.symm, le_antisymm (total.trans witness) covered,
    le_antisymm witness (covered.trans total)⟩

end D0.PrecisionPrice
