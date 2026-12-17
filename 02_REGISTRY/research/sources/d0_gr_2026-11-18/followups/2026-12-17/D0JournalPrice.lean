import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith

/-!
Journal price after counting direct choices.
The lower bound m on the number of direct choices is an input.
Attainment here concerns the integer count, not the existence of a path.
-/

namespace D0JournalPrice

theorem ceil_lower {m N : ℕ} (hm : m ≤ N) :
    (m + 1) / 2 ≤ (N + 1) / 2 := by
  omega

theorem ceil_sharp (m : ℕ) :
    ∃ N : ℕ, m ≤ N ∧ N = m ∧ (N + 1) / 2 = (m + 1) / 2 :=
  ⟨m, le_rfl, rfl, rfl⟩

theorem ceil_eq_iff {m N : ℕ} (hm : m ≤ N) :
    (N + 1) / 2 = (m + 1) / 2 ↔ N = m ∨ (m % 2 = 1 ∧ N = m + 1) := by
  omega

theorem signed_lower {m N : ℕ} (hm : m ≤ N) :
    ((m / 2 : ℕ) : ℤ) - 2 ≤ (((N + 1) / 2 : ℕ) : ℤ) - 3 * (↑(N % 2) : ℤ) := by
  omega

/-- The least odd count at or above m attains the signed bound. -/
theorem signed_sharp (m : ℕ) :
    let N := m + 1 - m % 2
    m ≤ N ∧ N ≤ m + 1 ∧ N % 2 = 1 ∧
      (((N + 1) / 2 : ℕ) : ℤ) - 3 * (↑(N % 2) : ℤ) = ((m / 2 : ℕ) : ℤ) - 2 := by
  dsimp only
  omega

theorem signed_eq_iff {m N : ℕ} (hm : m ≤ N) :
    (((N + 1) / 2 : ℕ) : ℤ) - 3 * (↑(N % 2) : ℤ) = ((m / 2 : ℕ) : ℤ) - 2 ↔
      N = m + 1 - m % 2 := by
  have hp : N % 2 = 0 ∨ N % 2 = 1 := by omega
  rcases hp with h | h <;> omega

/-- A common base and additional nonnegative sign costs preserve both bounds. -/
theorem price_bounds {m N : ℕ} {D L z : ℤ} (hm : m ≤ N) (hz : 0 ≤ z)
    (hL : L - D = (((N + 1) / 2 : ℕ) : ℤ) + z) :
    D + (((m + 1) / 2 : ℕ) : ℤ) ≤ L ∧
    D + ((m / 2 : ℕ) : ℤ) - 2 ≤ L - 3 * (↑(N % 2) : ℤ) := by
  have hc := ceil_lower hm
  have hs := signed_lower hm
  omega

theorem floor_error (m : ℕ) :
    |((m / 2 : ℕ) : ℝ) - (m : ℝ) / 2| ≤ 1 / 2 := by
  have lo : (m : ℝ) ≤ 2 * ((m / 2 : ℕ) : ℝ) + 1 := by
    exact_mod_cast (show m ≤ 2 * (m / 2) + 1 by omega)
  have hi : 2 * ((m / 2 : ℕ) : ℝ) ≤ (m : ℝ) := by
    exact_mod_cast (show 2 * (m / 2) ≤ m by omega)
  rw [abs_le]
  constructor <;> linarith only [lo, hi]

theorem ceil_error (m : ℕ) :
    |(((m + 1) / 2 : ℕ) : ℝ) - (m : ℝ) / 2| ≤ 1 / 2 := by
  have lo : (m : ℝ) ≤ 2 * (((m + 1) / 2 : ℕ) : ℝ) := by
    exact_mod_cast (show m ≤ 2 * ((m + 1) / 2) by omega)
  have hi : 2 * (((m + 1) / 2 : ℕ) : ℝ) ≤ (m : ℝ) + 1 := by
    exact_mod_cast (show 2 * ((m + 1) / 2) ≤ m + 1 by omega)
  rw [abs_le]
  constructor <;> linarith only [lo, hi]

theorem gain_lower {σ : ℝ} (hs : σ = 1 ∨ σ = -1) :
    1 / 2 ≤ 1 + σ / 2 := by
  rcases hs with h | h <;> linarith only [h]

end D0JournalPrice
