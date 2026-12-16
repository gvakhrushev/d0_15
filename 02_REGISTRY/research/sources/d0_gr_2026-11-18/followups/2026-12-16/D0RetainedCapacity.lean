import Mathlib.Analysis.Normed.Group.Basic
import Mathlib.Data.Real.Sqrt

/-!
A path contributes to one retained word, with a norm budget. No
orthogonality inside a word, no clock periodicity and no Markov condition.
-/
namespace D0RetainedCapacity

open Finset
variable {L B E : Type*} [Fintype L] [Fintype B]
  [NormedAddCommGroup E]

/-- KO2. Each full history is counted once even if paths interfere. -/
theorem capacity [DecidableEq B] (label : L → B) (amp : L → E) (mass : L → ℝ)
    (h : ∀ i, ‖amp i‖ ≤ mass i) :
    ∑ b : B, ‖∑ i ∈ univ with label i = b, amp i‖ ≤ ∑ i, mass i := by
  calc
    _ ≤ ∑ b : B, ∑ i ∈ univ with label i = b, mass i := by
      refine sum_le_sum fun b _ => ?_
      exact (norm_sum_le _ _).trans (sum_le_sum fun i _ => h i)
    _ = _ := by
      simp_rw [sum_filter]
      rw [sum_comm]
      simp

/-- KO4. Upper bound on the total detectable overlap of two laws.
    No normalization or independence is required of the observed output. -/
theorem overlap (x : B → E) (q : B → ℝ) (m : ℝ)
    (hq : ∀ b, q b ≤ m ^ 2) (hm : 0 ≤ m) :
    ∑ b, min (q b) (‖x b‖ ^ 2) ≤ m * ∑ b, ‖x b‖ := by
  rw [mul_sum]
  refine sum_le_sum fun b _ => ?_
  rcases le_total m ‖x b‖ with h | h
  · exact (min_le_left _ _).trans ((hq b).trans
      (by rw [sq]; exact mul_le_mul_of_nonneg_left h hm))
  · exact (min_le_right _ _).trans
      (by rw [sq]; exact mul_le_mul_of_nonneg_right h (norm_nonneg _))

/-- KO4 for paths with arbitrary correlations, including a retained reference. -/
theorem path_overlap [DecidableEq B] (label : L → B) (amp : L → E) (mass : L → ℝ)
    (h : ∀ i, ‖amp i‖ ≤ mass i) (q : B → ℝ) (m : ℝ)
    (hq : ∀ b, q b ≤ m ^ 2) (hm : 0 ≤ m) :
    ∑ b : B, min (q b) (‖∑ i ∈ univ with label i = b, amp i‖ ^ 2)
      ≤ m * ∑ i, mass i :=
  (overlap (fun b => ∑ i ∈ univ with label i = b, amp i) q m hq hm).trans
    (mul_le_mul_of_nonneg_left (capacity label amp mass h) hm)

/-- KO5. A successful subensemble has an absolute, not conditional, cost. -/
theorem success (x : B → E) (q : B → ℝ) (s : ℝ)
    (hs : 0 ≤ s) (hx : ∀ b, ‖x b‖ ^ 2 = s * q b) :
    Real.sqrt s * ∑ b, Real.sqrt (q b) = ∑ b, ‖x b‖ := by
  rw [mul_sum]
  refine sum_congr rfl fun b _ => ?_
  rw [← Real.sqrt_mul hs, ← hx b, Real.sqrt_sq (norm_nonneg _)]

end D0RetainedCapacity
