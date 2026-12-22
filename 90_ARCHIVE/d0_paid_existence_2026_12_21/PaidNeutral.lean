import Mathlib.Tactic

/-! Finite comparison tests for the two clock prices of #334.
The physical availability of the tests is not an axiom of these lemmas. -/

namespace D0.PaidNeutral
open Finset

/-- A deterministic copy can depend on the old answer and add no distinction. -/
theorem no_new_bit :
    ∃ N : Bool → Bool, N true ≠ N false ∧
      ∀ x y : Bool, ((x, N x) = (y, N y) ↔ x = y) := by
  exact ⟨id, by decide, by simp⟩

/-- The old A line supplies a reference for a coherent test if access to
both superpositions is physical. x,y are the two parts of the overlap. -/
theorem reference_defect (p x y : ℝ) (split : p + p^2 = 1) :
    1 - ((p + p^2*x)^2 + (p^2*y)^2) =
      p^3 * (2-2*x) + p^4 * (1-(x^2+y^2)) := by
  linear_combination -(1+p+p^2) * split

theorem reference_forces_match (p x y : ℝ) (split : p + p^2 = 1) (pos : 0 < p)
    (bounded : x^2+y^2 ≤ 1) (success : (p + p^2*x)^2 + (p^2*y)^2 = 1) :
    x = 1 ∧ y = 0 := by
  have h := reference_defect p x y split
  have e : 0 ≤ p^4 * (1-(x^2+y^2)) :=
    mul_nonneg (by positivity) (by linarith)
  have top : x ≤ 1 := by nlinarith [sq_nonneg (x-1), sq_nonneg y]
  have hx : x = 1 := by
    by_contra ne
    have hp : 0 < p^3 * (2-2*x) :=
      mul_pos (by positivity) (by linarith [lt_of_le_of_ne top ne])
    linarith
  exact ⟨hx, by rw [hx] at bounded; nlinarith [sq_nonneg y]⟩

/-- Eliminate one spectral value at a time. The coefficients can be signed,
including the trace of the first variation in a degenerate eigenspace. -/
theorem finite_moments (s : Finset ℝ) (c : ℝ → ℝ)
    (mom : ∀ n : ℕ, n < s.card → ∑ x ∈ s, c x * x ^ n = 0) :
    ∀ x ∈ s, c x = 0 := by
  classical
  induction s using Finset.induction_on generalizing c with
  | empty => simp
  | @insert a s ha ih =>
    rw [card_insert_of_notMem ha] at mom
    have rest : ∀ x ∈ s, c x * (x - a) = 0 := by
      apply ih (fun x => c x * (x - a))
      intro n hn
      have h := mom n (by omega)
      have h' := mom (n+1) (by omega)
      rw [sum_insert ha] at h h'
      calc
        _ = ∑ x ∈ s, (c x * x ^ (n+1) - c x * x ^ n * a) := by
              apply sum_congr rfl
              intro x _
              ring
        _ = 0 := by
              rw [sum_sub_distrib, ← sum_mul]
              rw [pow_succ a] at h'
              linarith [congrArg (· * a) h]
    have zero : ∀ x ∈ s, c x = 0 := by
      intro x hx
      exact (mul_eq_zero.mp (rest x hx)).resolve_right
        (sub_ne_zero.mpr (by rintro rfl; contradiction))
    intro x hx
    rcases mem_insert.mp hx with rfl | hx
    · have h := mom 0 (by omega)
      rw [sum_insert ha, sum_eq_zero (fun y hy => by rw [zero y hy, zero_mul])] at h
      simpa using h
    · exact zero x hx

theorem changed_weight_has_test (s : Finset ℝ) (c weight : ℝ → ℝ)
    (change : ∑ x ∈ s, c x * weight x ≠ 0) :
    ∃ n : ℕ, n < s.card ∧ ∑ x ∈ s, c x * x ^ n ≠ 0 := by
  by_contra! same
  exact change (sum_eq_zero fun x hx => by rw [finite_moments s c same x hx, zero_mul])

/-- A comparison of two possible integer explanations is unique if the
entire thermal remainder is strictly smaller than half a paid verdict. -/
theorem unique_count (k l : ℤ) (bill unit : ℝ) (pos : 0 < unit)
    (first : |bill - k * unit| < unit / 2)
    (second : |bill - l * unit| < unit / 2) : k = l := by
  rw [abs_lt] at first second
  by_contra h
  rcases lt_or_gt_of_ne h with h' | h'
  · have hle : (k : ℝ) + 1 ≤ l := by exact_mod_cast (show k + 1 ≤ l by omega)
    linarith [mul_le_mul_of_nonneg_right hle pos.le]
  · have hle : (l : ℝ) + 1 ≤ k := by exact_mod_cast (show l + 1 ≤ k by omega)
    linarith [mul_le_mul_of_nonneg_right hle pos.le]

/-- Cancellation of a nonzero old count forces an observable error budget.
'leak' is an upper bound on the change of heat for two complete clocks. -/
theorem cancelled_requires_error (k : ℤ) (change : k ≠ 0)
    (unit fee leak errors : ℝ) (pos : 0 < unit)
    (bound : |0 - k * unit| ≤ leak + fee * errors) :
    unit - leak ≤ fee * errors := by
  rw [abs_le] at bound
  rcases lt_or_gt_of_ne change with h | h
  · have hm : (k : ℝ) ≤ -1 := by exact_mod_cast (show k ≤ -1 by omega)
    linarith [mul_le_mul_of_nonneg_right hm pos.le]
  · have hm : (1 : ℝ) ≤ k := by exact_mod_cast (show 1 ≤ k by omega)
    linarith [mul_le_mul_of_nonneg_right hm pos.le]

/-- Tangent at a certain rejection. Applies eigenvalue by eigenvalue. -/
theorem lost_verdict (z x : ℝ) (hz : 0 ≤ z) (small : z < 1) (h : x ≤ 1) :
    -Real.log (1-z) - z / (1-z) * (1-x) ≤ -Real.log (1-z*x) := by
  have pos : 0 < 1-z := by linarith
  have px : 0 < 1-z*x := by nlinarith
  have hlog := Real.log_le_sub_one_of_pos (div_pos px pos)
  rw [Real.log_div px.ne' pos.ne'] at hlog
  have eq : (1-z*x)/(1-z) - 1 = z/(1-z)*(1-x) := by field_simp; ring
  linarith

#print axioms no_new_bit
#print axioms reference_defect
#print axioms reference_forces_match
#print axioms finite_moments
#print axioms changed_weight_has_test
#print axioms unique_count
#print axioms cancelled_requires_error
#print axioms lost_verdict

end D0.PaidNeutral
