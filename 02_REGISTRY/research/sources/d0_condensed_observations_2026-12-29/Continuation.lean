import Mathlib.Data.Nat.Fib.Basic
import Mathlib.NumberTheory.Real.GoldenRatio
import Mathlib.Tactic.FieldSimp
import Mathlib.Data.Fintype.EquivFin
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

/-- Unknown but common integer stock. A fully successful run and a
deadline loss on literal immediate opening pin the available stock.
The final comparison can have any common fixed worst-case cost. -/
theorem reserve (limit best actual tail : ℤ)
    (floor : best ≤ actual) (works : actual+tail ≤ limit)
    (fails : limit < best+1+tail) :
    actual = best ∧ limit = best+tail := by
  omega

/-- On the two-command return, a success with A and physical timeout
with B locate the last usable tick without reading a clock. -/
theorem one_verdict_left (limit direct : ℤ) :
    (direct+1 ≤ limit ∧ limit < direct+2) ↔ limit = direct+1 := by
  omega

/-- In the literal realization H=r+h, with the header counted once
per recipient. A late line identity and its verdict have four values.
This class fits precisely when there was no overshoot at the old cut. -/
theorem line_and_verdict (h r y v e : ℤ)
    (early : r ≤ y ∧ y ≤ r+1)
    (whole : r+h ≤ y+v ∧ y+v ≤ r+h+1)
    (edge : e = 0 ∨ (e = 1 ∧ y = r+1)) :
    let budget := 2*(h+1)+r+3+2
    let issued := y+2*v+3+e
    issued + 2 ≤ budget ∧ (issued+4 ≤ budget ↔ y+v = r+h) := by
  dsimp only
  omega

/-- Compare old and new accounts on one calibrated scan of the suffix.
A short cut always admits the four independent replies. A long one can
do so exactly at an early overshoot with a gain jump and a prior A. -/
theorem scan_and_verdict (h r y v e a b : ℤ)
    (early : r ≤ y ∧ y ≤ r+1)
    (whole : r+h ≤ y+v ∧ y+v ≤ r+h+1)
    (edge : e = 0 ∨ (e = 1 ∧ y = r+1))
    (stage : b ≤ a ∧ a ≤ b+1) (same : y = r → b = a) :
    let budget := 2*(h+1)+r+3+a+2
    let issued := y+2*v+3+e+b
    let old := y+v+b
    issued - old = v+3+e ∧ issued+2 ≤ budget ∧
      (issued+4 ≤ budget ↔ y+v = r+h ∨ (y = r+1 ∧ b+1 = a ∧ e = 0)) ∧
      (e = 1 ∧ y+v = r+h+1 → budget-issued = 2+(a-b)) := by
  dsimp only
  omega

theorem four_answers : seats 3 0 < 4 ∧ 4 ≤ seats 4 0 := by decide

/-- For a genuinely common normalization, the old odds are preserved
only when the new row totals are equal. -/
theorem old_odds (a b f g : ℝ) (ha : 0 < a) (hb : 0 < b) :
    (a*f)*b = (b*g)*a ↔ f = g := by
  rw [show (a*f)*b = (a*b)*f by ring, show (b*g)*a = (a*b)*g by ring]
  exact mul_right_inj' (mul_pos ha hb).ne'

/-- At most one tick of slack relative to the anchor. Two admissible
contributions would already exceed its whole mass. -/
theorem single_completion {I : Type*} [Fintype I] (p a : ℝ) (big : 1 < 2*p)
    (positive : 0 < a) (w : I → ℝ)
    (floor : ∀ i, p*a ≤ w i) (same : (∑ i, w i) = a) :
    ∃ i, (∀ j, j = i) ∧ w i = a := by
  classical
  have low : (Fintype.card I : ℝ)*(p*a) ≤ a := by
    have h := Finset.sum_le_sum (s := Finset.univ) (fun i _ => floor i)
    simpa [same] using h
  have zero : Fintype.card I ≠ 0 := by
    intro eq
    have empty := Fintype.card_eq_zero_iff.mp eq
    simp at same
    linarith
  have small : Fintype.card I < 2 := by
    by_contra! many
    have high : (2:ℝ) ≤ Fintype.card I := by exact_mod_cast many
    have large : a < 2*(p*a) := by nlinarith [mul_lt_mul_of_pos_right big positive]
    exact (not_lt_of_ge low) (large.trans_le
      (mul_le_mul_of_nonneg_right high (mul_nonneg (by linarith) positive.le)))
  obtain ⟨i, hi⟩ := Fintype.card_eq_one_iff.mp (show Fintype.card I = 1 by omega)
  refine ⟨i, hi, ?_⟩
  have univ : (Finset.univ : Finset I) = {i} := by
    ext j
    simp [hi j]
  rw [univ, Finset.sum_singleton] at same
  exact same

/-- The only price preserving all old odds at this clock leaves too
little room for the four-way return, even at the shorter old length. -/
theorem calibrated_refuses_line (h r b : ℤ) (len : r+h ≤ b) :
    2*(h+1)+r+3+2 < b+(h+4)+4 := by omega

/-- Write φ^k as F_k φ + constant. The constant vanishes only at k=1. -/
def constantPart : ℕ → ℕ
  | 0 => 1
  | n+1 => Nat.fib n

theorem expanded (k : ℕ) :
    Real.goldenRatio ^ k = Real.goldenRatio * Nat.fib k + constantPart k := by
  cases k with
  | zero => simp [constantPart]
  | succ n => exact (Real.goldenRatio_mul_fib_succ_add_fib n).symm

/-- After dividing by p^(h+4) and multiplying by φ, an item with bill
S has exponent k=h+5-S ≥ 0. At the saturated reference row all such
exponents are 1. Equality of masses permits arbitrary integer hidden
multiplicity there, but forces every exponent and the multiplicity
on any other row. -/
theorem integer_fibre {I : Type*} [Fintype I] (k : I → ℕ) (m : ℕ)
    (eq : (∑ i, Real.goldenRatio ^ k i) = Real.goldenRatio * m) :
    (∀ i, k i = 1) ∧ Fintype.card I = m := by
  classical
  let a := ∑ i, Nat.fib (k i)
  let b := ∑ i, constantPart (k i)
  have identity : Real.goldenRatio * ((m : ℤ) - a : ℤ) = b := by
    simp only [expanded, Finset.sum_add_distrib, ← Finset.mul_sum] at eq
    unfold a b
    push_cast
    linarith
  have balanced : (m : ℤ) - a = 0 := by
    by_contra bad
    exact (Real.goldenRatio_irrational.mul_intCast bad).ne_nat b identity
  rw [balanced, Int.cast_zero, mul_zero] at identity
  have zero : b = 0 := by exact_mod_cast identity.symm
  have all (i : I) : k i = 1 := by
    have low : constantPart (k i) ≤ b :=
      Finset.single_le_sum (f := fun j => constantPart (k j))
        (fun _ _ => Nat.zero_le _) (Finset.mem_univ i)
    rw [zero, Nat.le_zero] at low
    cases hi : k i with
    | zero => simp [hi, constantPart] at low
    | succ n =>
      rw [hi, constantPart, Nat.fib_eq_zero] at low
      omega
  refine ⟨all, ?_⟩
  have ae : a = Fintype.card I := by simp [a, all]
  omega

/-- Sharpness at two extra ticks: two possible continuations replace
a single unit of mass. The two histories need not have the same cost. -/
theorem two_ticks :
    Real.goldenRatio⁻¹ + Real.goldenRatio⁻¹ ^ 2 = 1 := by
  suffices ∀ x : ℝ, x ≠ 0 → x^2 = x+1 → x⁻¹ + x⁻¹ ^ 2 = 1 from
    this _ Real.goldenRatio_ne_zero Real.goldenRatio_sq
  intro x nz sq
  field_simp
  linarith

#print axioms settle
#print axioms first_letter
#print axioms integer_fibre
#print axioms line_and_verdict
#print axioms scan_and_verdict

end D0.Continuation
