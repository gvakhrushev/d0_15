import Mathlib.Data.Nat.Fib.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
Operational settlement and the finite timing protocol in HANDOVERS_RU.md
and READINESS_RU.md. The serial channel, the admissible readings, the
deadline and the absence of side outputs are physical hypotheses.
-/

namespace D0.Continuation

/-- Prefix-free distinguishable answers on the remaining serial channel. -/
def seats (clock paid : ℤ) : ℕ :=
  if paid ≤ clock then Nat.fib ((clock - paid).toNat + 1) else 0

theorem can_add_bit (clock paid : ℤ) :
    2 ≤ seats clock paid ↔ paid + 2 ≤ clock := by
  unfold seats
  split
  · rename_i h
    have lt := (Nat.fib_lt_fib (m := 2) (n := (clock-paid).toNat+1) (by decide))
    rw [Nat.fib_two] at lt
    omega
  · omega

/-- Success at one clock and failure a tick earlier suffice.
A claim may even try to take credit for work it did not pay. -/
theorem settle (b c gross info : ℤ) :
    (2 ≤ seats (gross+c+2) (b+gross-info) ∧
      ¬ 2 ≤ seats (gross+c+1) (b+gross-info)) ↔ info = b-c := by
  rw [can_add_bit, can_add_bit]
  omega

/-- Credits tied only to the remaining service cancel on a fixed boundary. -/
theorem chain (b : ℕ → ℤ) (n : ℕ) :
    (∑ t ∈ Finset.range n, (b t - b (t+1))) = b 0 - b n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, ih]
    omega

/-- Budget r+3 after the two copies of the content. Opening now
leaves r-1 ticks. Waiting uses up two ticks of the final account. -/
def slots : ℕ → ℕ
  | 0 => 0
  | 1 => 1
  | n+2 => Nat.fib (n+2) + slots n

theorem odd_slots (m : ℕ) : slots (2*m+1) = Nat.fib (2*m+2) := by
  induction m with
  | zero => decide
  | succ m ih =>
    rw [show 2*(m+1)+1 = (2*m+1)+2 by omega, slots, ih,
        show 2*(m+1)+2 = (2*m+2)+2 by omega, Nat.fib_add_two (n := 2*m+2),
        show 2*m+1+2 = 2*m+2+1 by omega]
    omega

theorem even_slots (m : ℕ) : slots (2*m)+1 = Nat.fib (2*m+1) := by
  induction m with
  | zero => decide
  | succ m ih =>
    rw [show 2*(m+1) = 2*m+2 by omega, slots,
        show 2*m+2+1 = (2*m+1)+2 by omega, Nat.fib_add_two (n := 2*m+1),
        show 2*m+1+1 = 2*m+2 by omega]
    omega

/-- Under a full injection the split is forced without a probability law. -/
theorem split_counts (m opened waited : ℕ)
    (full : Nat.fib (2*m+4) ≤ opened + waited)
    (openCap : opened ≤ Nat.fib (2*m+3))
    (waitCap : waited ≤ slots (2*m+1)) :
    opened = Nat.fib (2*m+3) ∧ waited = Nat.fib (2*m+2) := by
  rw [odd_slots] at waitCap
  rw [Nat.fib_add_two (n := 2*m+2), show 2*m+2+1 = 2*m+3 by omega] at full
  omega

/-- If a command can depend only on the next letter of the early
independent input, the A block must open and the B block must wait. -/
theorem first_letter (m : ℕ) (openA openB : Bool)
    (openCap : (if openA then Nat.fib (2*m+3) else 0) +
      (if openB then Nat.fib (2*m+2) else 0) ≤ Nat.fib (2*m+3))
    (waitCap : (if openA then 0 else Nat.fib (2*m+3)) +
      (if openB then 0 else Nat.fib (2*m+2)) ≤ slots (2*m+1)) :
    openA = true ∧ openB = false := by
  rw [odd_slots] at waitCap
  have small : 0 < Nat.fib (2*m+2) := Nat.fib_pos.mpr (by omega)
  have big := Nat.fib_lt_fib_succ (n := 2*m+2) (by omega)
  rw [show 2*m+2+1 = 2*m+3 by omega] at big
  cases openA <;> cases openB <;> simp_all
  omega

/-- The available first-open blocks have a strict Kraft deficit at
each finite horizon. This formula is for two paid time addresses. -/
theorem tail (p : ℝ) (root : p+p^2=1) (m : ℕ) :
    (∑ j ∈ Finset.range m, p^(2*j+1)) + p^(2*m) = 1 := by
  induction m with
  | zero => simp
  | succ m ih =>
    have term : p^(2*m+1) + p^(2*(m+1)) = p^(2*m) := by
      rw [show 2*(m+1) = 2*m+2 by omega, pow_add, pow_add p (2*m),
        ← mul_add, pow_one, root, mul_one]
    rw [Finset.sum_range_succ, add_assoc, term, ih]

/-- No finite set of completed messages covers a complete old code
when the surcharge is bounded by three on each separate message. -/
theorem strict_deficit (p : ℝ) (hp : 0 < p) (root : p+p^2=1) (n : ℕ)
    (mass : ℕ → ℝ)
    (cap : ∀ j ∈ Finset.range n, mass j ≤ p^(2*j+1)) :
    (∑ j ∈ Finset.range n, mass j) < 1 := by
  have h := Finset.sum_le_sum cap
  have gap : 0 < p^(2*n) := pow_pos hp _
  linarith [tail p root n]

/-- One exceptional address suffices to pay for the whole missing mass. -/
theorem boundary (p : ℝ) (root : p+p^2=1) (m : ℕ) :
    (∑ j ∈ Finset.range (m+1), p^(2*j+1)) + p^(2*m) - p^(2*m+1) = 1 := by
  rw [Finset.sum_range_succ]
  linarith [tail p root m]

end D0.Continuation
