import D0.Combinatorics.ForcedReturnWindows
import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Tactic

namespace D0.Geometry

/-!
Book 07 §§07.23–24. The two windows are chosen arithmetically.
The second also has the least denominator under a given ratio tolerance.
Its full-turn displacement fails that same tolerance.
-/

/-- Branch-count statement for the terminal and electroweak return windows. -/
def FiniteReturnModulusBranchCount : Prop :=
  D0.qT = 44 /\
    D0.mT = 7 /\
      D0.d13 = 20 /\
        D0.qEW = 710 /\
          D0.mEW = 113 /\
            Nat.totient D0.qEW = 280 /\
              D0.DEW = 35

/-- The finite return moduli unfold the D0 visible branch counts. -/
theorem finite_return_modulus_unfolds_branches :
    FiniteReturnModulusBranchCount := by
  unfold FiniteReturnModulusBranchCount
  refine ⟨D0.lcm_abcd_v11, ?_, D0.d13_from_return_window, D0.qEW_forced, ?_, ?_, D0.ew_depth_from_omega8⟩
  · decide
  · decide
  · rw [D0.qEW_forced]
    exact D0.totient_710

/-- Terminal branch count is Euler's totient of the first return modulus. -/
theorem terminal_return_branch_count :
    Nat.totient D0.qT = 20 := by
  rw [D0.lcm_abcd_v11]
  exact D0.totient_44

/-- Electroweak branch count is Euler's totient of the second return modulus. -/
theorem electroweak_return_branch_count :
    Nat.totient D0.qEW = 280 := by
  rw [D0.qEW_forced]
  exact D0.totient_710

/-- The electroweak branch count projects through the eight-role orientation quotient. -/
theorem electroweak_return_depth_eq_35 :
    D0.DEW = 35 := by
  exact D0.ew_depth_from_omega8

/-- The numerator and denominator come from the chosen scene arithmetic.
This equality does not privilege that choice among possible physical readings. -/
theorem ew_window_values : qEW = 710 ∧ mEW = 113 := by decide

/-- If the error is smaller than that of 377/60, the fraction is strictly
between the neighbours 333/53 and 377/60. Their determinant has absolute
value one. The two positive integer cross differences force m ≥ 53+60. -/
theorem ew_best_before (q m : ℕ) (hm : 0 < m) (hbound : m ≤ 113)
    (better : |(q : ℝ)/m - 2*Real.pi| < 377/60 - 2*Real.pi) :
    q = 710 ∧ m = 113 := by
  obtain ⟨lo, hi⟩ := abs_lt.mp better
  have hm' : (0 : ℝ) < m := by exact_mod_cast hm
  have l : (333 : ℝ)/53 < (q : ℝ)/m := by linarith [Real.pi_gt_d20]
  have r : (q : ℝ)/m < 377/60 := by linarith
  have L : 333*m < q*53 := by
    exact_mod_cast (div_lt_div_iff₀ (by norm_num) hm').mp l
  have R : q*60 < 377*m := by
    exact_mod_cast (div_lt_div_iff₀ hm' (by norm_num)).mp r
  omega

/-- Ratio accuracy and full-turn displacement use different units. -/
theorem ew_two_errors :
    |(qEW : ℝ)/mEW - 2*Real.pi| < 1/1000000 ∧
    1/1000000 < |(qEW : ℝ) - mEW * (2*Real.pi)| ∧
    1/10000 < 377/60 - 2*Real.pi := by
  rw [ew_window_values.1, ew_window_values.2]
  push_cast
  refine ⟨abs_lt.mpr ⟨?_, ?_⟩, lt_of_lt_of_le ?_ (le_abs_self _), ?_⟩
  all_goals linarith [Real.pi_gt_d20, Real.pi_lt_d20]

/-- The only successful denominator at or below the proposed bound, for any
natural numerator. The criterion is the specified absolute error of the ratio. -/
theorem ew_return_unique (q m : ℕ) (hm : 0 < m) (hbound : m ≤ mEW) :
    |(q : ℝ)/m - 2*Real.pi| < 1/1000000 ↔ q = qEW ∧ m = mEW := by
  constructor
  · intro h
    rw [ew_window_values.1, ew_window_values.2]
    exact ew_best_before q m hm (hbound.trans_eq ew_window_values.2)
      (h.trans (by linarith [ew_two_errors.2.2]))
  · rintro ⟨rfl, rfl⟩
    exact ew_two_errors.1

end D0.Geometry
