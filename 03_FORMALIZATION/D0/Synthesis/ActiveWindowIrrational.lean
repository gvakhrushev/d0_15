import Mathlib.Tactic

/-!
# The two active roots avoid the rational spectrum

If `160x²−480x+359 = 0`, then `(40x−60)² = 10`. This excludes every
rational value directly, including all archive degrees. The divisor
list is retained as a finite check. Identifying a physical transfer
with an intertwiner still requires a separate argument.
-/

namespace D0.Synthesis.ActiveWindowIrrational

/-- The active-window quadratic, cleared of denominators. -/
def activeQ (x : ℚ) : ℚ := 160 * x ^ 2 - 480 * x + 359

/-- **Completing the square.** `160x² − 480x + 359 = 160(x − 3/2)² − 1`. -/
theorem activeQ_square_form (x : ℚ) : activeQ x = 160 * (x - 3 / 2) ^ 2 - 1 := by
  unfold activeQ; ring

/-- Divisors of the constant term `359`, which is prime. -/
def numerators : List ℤ := [1, 359, -1, -359]

/-- Divisors of the leading coefficient `160`. -/
def denominators : List ℤ := [1, 2, 4, 5, 8, 10, 16, 20, 32, 40, 80, 160]

/-- **Finite check.** Cleared of denominators a root `p/q` satisfies
`160p² − 480pq + 359q² = 0`; no admissible pair does. -/
theorem active_no_rational_root :
    ∀ p ∈ numerators, ∀ q ∈ denominators,
      160 * p ^ 2 - 480 * p * q + 359 * q ^ 2 ≠ 0 := by decide

/-- `160` carries an odd power of two, which is the structural reason: `160p² = q²` would give an
odd two-adic valuation on the left and an even one on the right. -/
theorem one_sixty_odd_two_power : (160 : ℕ) = 2 ^ 5 * 5 := by norm_num

/-- A rational root would give a rational square root of 10. -/
theorem activeQ_ne_zero (x : ℚ) : activeQ x ≠ 0 := by
  intro h
  have bad : ¬ IsSquare (10 : ℚ) := by norm_num
  apply bad
  refine ⟨40 * x - 60, ?_⟩
  unfold activeQ at h
  linear_combination -10 * h

theorem disjoint_from_integers (m : ℤ) : 160 * m ^ 2 - 480 * m + 359 ≠ 0 := by
  have h := activeQ_ne_zero (m : ℚ)
  unfold activeQ at h
  exact_mod_cast h

/-- The archive spectrum, the zone degrees. -/
def archiveSpectrum : List ℤ := [24, 22, 20]

/-- **The SEP leg, structurally.** No degree is in the active window — indeed no integer is. -/
theorem sep_leg_structural :
    (∀ m ∈ archiveSpectrum, 160 * m ^ 2 - 480 * m + 359 ≠ 0) ∧
    (∀ m : ℤ, 160 * m ^ 2 - 480 * m + 359 ≠ 0) :=
  ⟨fun m _ => disjoint_from_integers m, disjoint_from_integers⟩

/-- The three degrees, for the record, and their non-membership computed directly. -/
theorem degrees_values :
    160 * (24 : ℤ) ^ 2 - 480 * 24 + 359 = 80999 ∧
    160 * (22 : ℤ) ^ 2 - 480 * 22 + 359 = 67239 ∧
    160 * (20 : ℤ) ^ 2 - 480 * 20 + 359 = 54759 := by
  refine ⟨by decide, by decide, by decide⟩

end D0.Synthesis.ActiveWindowIrrational
