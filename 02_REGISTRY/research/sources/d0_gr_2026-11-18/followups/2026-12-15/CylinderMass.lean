import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Data.Real.Archimedean
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
Cylinder masses after any fixed past x. The values b i and h i are the
masses of x A^i and x A^i B. Only the finite prefix in question is used.
No normalization by the mass of x, or choice of dynamics, is required.
-/

namespace CylinderMass

variable {p : ℝ} (hp : 0 < p) (gold : p + p ^ 2 = 1)
variable {b h : ℕ → ℝ} {N : ℕ}

include hp gold in
/-- The terminal discrepancy is kept until the last step of the estimate. -/
theorem with_tail (split : ∀ i < N, b i = b (i + 1) + h i) :
    |b 1 - p * b 0| ≤ p ^ N * |b (N + 1) - p * b N| +
      ∑ i ∈ Finset.range N, p ^ (i + 1) * |h i - b (i + 2)| := by
  induction N with
  | zero => simp
  | succ n ih =>
    have rec_step : b (n + 1) - p * b n =
        -(p * ((b (n + 2) - p * b (n + 1)) + (h n - b (n + 2)))) := by
      rw [split n (Nat.lt_succ_self n)]
      linarith only [congrArg (fun t : ℝ => t * b (n + 1)) gold]
    refine (ih (fun i hi => split i (Nat.lt_succ_of_lt hi))).trans ?_
    rw [rec_step, abs_neg, abs_mul, abs_of_pos hp, Finset.sum_range_succ]
    have tri := mul_le_mul_of_nonneg_left
      (abs_add_le (b (n + 2) - p * b (n + 1)) (h n - b (n + 2)))
      (pow_nonneg hp.le (n + 1))
    rw [pow_succ] at tri
    simp only [pow_succ]
    linarith only [tri]

include hp gold in
/-- Error bound with nonnegative masses and the actual discrepancies. -/
theorem finite (bn : ∀ i ≤ N + 1, 0 ≤ b i) (hn : ∀ i ≤ N, 0 ≤ h i)
    (split : ∀ i ≤ N, b i = b (i + 1) + h i) :
    |b 1 - p * b 0| ≤ p ^ N * b 0 +
      ∑ i ∈ Finset.range N, p ^ (i + 1) * |h i - b (i + 2)| := by
  have mono : ∀ i ≤ N + 1, b i ≤ b 0 := by
    intro i
    induction i with
    | zero => exact fun _ => le_rfl
    | succ i ih =>
      intro hi
      have hi' := Nat.le_of_succ_le_succ hi
      have step : b (i + 1) ≤ b i := by
        linarith only [split i hi', hn i hi']
      exact step.trans (ih (Nat.le_of_succ_le hi))
  have bN := bn N (Nat.le_succ N)
  have upper := (mul_le_of_le_one_left bN (show p ≤ 1 by linarith [sq_nonneg p])).trans
    (mono N (Nat.le_succ N))
  have tail : |b (N + 1) - p * b N| ≤ b 0 := by
    exact abs_le.mpr ⟨by linarith only [upper, bn (N + 1) le_rfl],
      by linarith only [mono (N + 1) le_rfl, mul_nonneg hp.le bN]⟩
  exact (with_tail hp gold (b := b) (h := h) (N := N)
    (fun i hi => split i hi.le)).trans
    (add_le_add (mul_le_mul_of_nonneg_left tail (pow_nonneg hp.le N)) le_rfl)

include hp gold in
/-- Arbitrarily deep exact extensions may differ, provided their two
initial masses agree. No compatibility of the extensions is needed. -/
theorem of_arbitrarily_deep {u v : ℝ}
    (extend : ∀ n : ℕ, ∃ (N : ℕ) (b h : ℕ → ℝ),
      n ≤ N ∧ b 0 = u ∧ b 1 = v ∧
      (∀ i ≤ N + 1, 0 ≤ b i) ∧ (∀ i ≤ N, 0 ≤ h i) ∧
      (∀ i ≤ N, b i = b (i + 1) + h i) ∧
      (∀ i < N, h i = b (i + 2))) :
    v = p * u := by
  have small : p < 1 := by linarith [sq_pos_of_pos hp]
  by_contra hne
  have positive := abs_pos.mpr (sub_ne_zero.mpr hne)
  have denom : 0 < |u| + 1 := by linarith [abs_nonneg u]
  obtain ⟨n, cut⟩ := exists_pow_lt_of_lt_one (div_pos positive denom) small
  obtain ⟨N, b, h, hn, hu, hv, bn, nonneg, split, exact_match⟩ := extend n
  have err := finite hp gold bn nonneg split
  have vanish : (∑ i ∈ Finset.range N, p ^ (i + 1) * |h i - b (i + 2)|) = 0 := by
    apply Finset.sum_eq_zero
    intro i hi
    simp [exact_match i (Finset.mem_range.mp hi)]
  rw [vanish, add_zero, hu, hv] at err
  have contradiction : p ^ N * u < |v - p * u| := calc
    p ^ N * u ≤ p ^ N * (|u| + 1) :=
      mul_le_mul_of_nonneg_left (by linarith [le_abs_self u]) (pow_nonneg hp.le N)
    _ ≤ p ^ n * (|u| + 1) :=
      mul_le_mul_of_nonneg_right (pow_le_pow_of_le_one hp.le small.le hn) denom.le
    _ < |v - p * u| := (lt_div_iff₀ denom).mp cut
  exact (not_lt_of_ge err) contradiction

include hp gold in
/-- In particular the exact relation along one infinite chain fixes the
first mass, including the case b 0 = 0. -/
theorem exact_split (bn : ∀ i, 0 ≤ b i) (hn : ∀ i, 0 ≤ h i)
    (split : ∀ i, b i = b (i + 1) + h i) (matchB : ∀ i, h i = b (i + 2)) :
    b 1 = p * b 0 := by
  apply of_arbitrarily_deep hp gold
  intro n
  exact ⟨n, b, h, le_rfl, rfl, rfl, fun i _ => bn i, fun i _ => hn i,
    fun i _ => split i, fun i _ => matchB i⟩

end CylinderMass
