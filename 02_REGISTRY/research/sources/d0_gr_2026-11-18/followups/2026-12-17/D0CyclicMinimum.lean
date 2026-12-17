import Std

/-!
Integer checks for D0_GR_CYCLIC_MINIMUM_RU.md (5)–(7b).
This file only proves the rank margin, the discrete step of the stationary
argument and telescoping. The operator inequalities are proved in the note.
-/
namespace D0CyclicMinimum

-- Clear 256 (2^20-1) in (5) / j(1). Use
-- u = 31/32, alpha = 3/4, b0 = 1/256 and C/j(1) ≤ 2^20/(2^20-1).
def excess (k l d : Nat) : Int :=
  1048575 * (256 * (max (k : Int) (l : Int)) - 248 * k + 256 * d) -
    1048576 * (min (256 * (d : Int)) (192 * (d : Int) + 256 * l) + d)

theorem margin (k l d : Nat) :
    1048318 * (d : Int) ≤ excess k l d := by
  unfold excess
  omega

theorem rigid (k l d : Nat)
    (small : 257 * excess k l d < 256 * 1048575) :
    k = 0 ∧ l = 0 ∧ d = 0 := by
  have hd := margin k l d
  unfold excess at *
  omega

theorem trace_rigid (k l d : Nat)
    (small : 257 * (256 * (max (k : Int) (l : Int)) - 248 * k + 255 * d -
        min (256 * (d : Int)) (192 * (d : Int) + 256 * l)) < 256) :
    k = 0 ∧ l = 0 ∧ d = 0 := by
  omega

theorem projection_zero (rank : Nat) (small : 257 * rank < 1) :
    rank = 0 := by omega

theorem propagate (h g : Nat → Nat) (first : h 0 = 0)
    (step : ∀ t, h (t+1) ≤ g t + h t) (stationary : ∀ t, g t = 0) :
    ∀ t, h t = 0 := by
  intro t
  induction t with
  | zero => exact first
  | succ t ih =>
    have hs := step t
    rw [stationary t, ih] at hs
    omega

end D0CyclicMinimum
