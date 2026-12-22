import Mathlib.Tactic

/-!
# D0-PROTON-001 — when do the two counts agree?

For sizes n, n+2, n+4 let d = n+(n+2). Divide both counts by 2n and
clear the last denominator. Writing the removed rank on the left avoids
truncated natural subtraction. Equality itself is an input.
-/

namespace D0.Matter

def terminalCountsAgree (n r : ℕ) : Prop :=
  (2 * n + 2) * (n + 2) + 1 + r * (n + 4) = (2 * n + 2) * (n + 4)

theorem terminal_counts_iff (n r : ℕ) (hn : 0 < n) :
    terminalCountsAgree n r ↔ n = 9 ∧ r = 3 := by
  constructor
  · intro h
    unfold terminalCountsAgree at h
    have eq : 13 + r * (n + 4) = 4 * (n + 4) := by
      nlinarith
    have hr : r < 4 := by
      by_contra! h4
      nlinarith [Nat.mul_le_mul_right (n + 4) h4]
    interval_cases r <;> omega
  · rintro ⟨rfl, rfl⟩
    unfold terminalCountsAgree
    norm_num

theorem proton_readout306_rational : (3960 : ℚ) / 13 + 3960 / (13 * 20 * 11) = 306 := by
  norm_num

theorem proton_readout306_control : (3960 : ℚ) / 12 + 3960 / (12 * 20 * 11) ≠ 306 := by
  norm_num

end D0.Matter
