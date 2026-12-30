import Joint
import Preparation
import Mathlib.Tactic.NormNum.NatFib

/-!
An address class large enough to resolve the three disputed invoices
even when an operation can serve both sides. The physical ability to
retest and the measured costs of the *complements* remain explicit.
-/
noncomputable section
namespace D0.Fourteen
open D0.JointTest

def counts : ℕ → ℕ × ℕ × ℕ
  | 0 => (1, 1, 1)
  | n+1 =>
    let (a,b,c) := counts n
    (11*b+13*c, 9*a+13*c, 9*a+11*b)

def allOrders : ℕ := (counts 14).1 ^ 2
def maxCell : ℕ := (counts 13).2.1 ^ 2

theorem sizes :
    (counts 1).1 = 24 ∧ (counts 3).1 * 4 = 44760 ∧
    (counts 13).2.2 ≤ (counts 13).2.1 ∧
    (counts 14).1 = 5986628124149309434 ∧
    (counts 13).2.1 = 257453571028232128 := by
  decide

theorem large_address (active : Fin 89 → ℕ)
    (table : (∑ i, active i) = 44760) : ∃ i, 503 ≤ active i := by
  by_contra! h
  have bad : (∑ i, active i) ≤ ∑ _ : Fin 89, (502 : ℕ) :=
    Finset.sum_le_sum (fun i _ => Nat.le_of_lt_succ (h i))
  rw [table] at bad
  norm_num at bad

theorem margin : Nat.fib (178 + 3) + 73 * maxCell < allOrders := by
  unfold maxCell allOrders
  rw [sizes.2.2.2.2, sizes.2.2.2.1]
  norm_num

theorem demand {U : ℕ} (covered : allOrders ≤ U + 73*maxCell) :
    Nat.fib (178 + 3) < U := by
  have h := margin
  omega

variable {A Q : Type} [Fintype A] {test : A → Q → Prop}

theorem invoice (distinct : Separates test)
    (population : allOrders ≤ Fintype.card A + 73 * maxCell)
    (t : Ticket Q) (answers : t.covers test)
    {inside outside due : ℤ}
    (resources : (t.work : ℤ) ≤ inside + outside + 3)
    (other : outside ≤ 178 - due) : due ≤ inside := by
  have necessary : 178 + 3 ≤ t.work := t.minimum (K := 3) (m := 178)
    distinct answers (demand population)
  omega


/-- One ticket for the same live tests in each of three schedules.
Outside charges include both the prefix and the suffix of the disputed
interval. No inequality about the charges within it is assumed. -/
theorem carry_for_shared_operations
    (distinct : Separates test)
    (population : allOrders ≤ Fintype.card A + 73 * maxCell)
    (l m h : Ticket Q) (la : l.covers test) (ma : m.covers test) (ha : h.covers test)
    (lc mc hc lo mo ho : ℤ)
    (lp : (l.work : ℤ) ≤ lc + lo + 3)
    (mp : (m.work : ℤ) ≤ mc + mo + 3)
    (hp : (h.work : ℤ) ≤ hc + ho + 3)
    (lbound : lo ≤ 164) (mbound : mo ≤ 112) (hbound : ho ≤ 164)
    (start l2 m2 m7 h7 h8 : ℤ)
    (single : h8 - start ≤ 90)
    (same : l2 - m2 + (m7 - h7) ≤ 0) :
    2 ≤ lc - (l2-start) ∨ 2 ≤ mc - (m7-m2) ∨ 2 ≤ hc - (h8-h7) := by
  have hL := invoice distinct population l la lp (due := 14) lbound
  have hM := invoice distinct population m ma mp (due := 66) mbound
  have hH := invoice distinct population h ha hp (due := 14) hbound
  have hDrift := D0.PaidPreparation.three_continuations start l2 m2 m7 h7 h8 single same
  omega

/-- A *single* upper bound on the sum of the three complementary
charges suffices. It allows movements between different intervals.
For the conclusion, the charges on the three selected intervals are
integer, not necessarily even. -/
theorem pooled_complements
    (distinct : Separates test)
    (population : allOrders ≤ Fintype.card A + 73 * maxCell)
    (l m h : Ticket Q) (la : l.covers test) (ma : m.covers test) (ha : h.covers test)
    (lc mc hc lo mo ho : ℤ)
    (lp : (l.work : ℤ) ≤ lc + lo + 3)
    (mp : (m.work : ℤ) ≤ mc + mo + 3)
    (hp : (h.work : ℤ) ≤ hc + ho + 3)
    (start l2 m2 m7 h7 h8 : ℤ)
    (bound : lo + mo + ho + (h8-start) + (l2-m2) + (m7-h7) ≤ 530) :
    2 ≤ lc - (l2-start) ∨ 2 ≤ mc - (m7-m2) ∨ 2 ≤ hc - (h8-h7) := by
  have req := demand population
  have hL : 178 + 3 ≤ l.work := l.minimum (K := 3) (m := 178) distinct la req
  have hM : 178 + 3 ≤ m.work := m.minimum (K := 3) (m := 178) distinct ma req
  have hH : 178 + 3 ≤ h.work := h.minimum (K := 3) (m := 178) distinct ha req
  omega

theorem sharp_receipt_budget :
    13 - (12 : ℤ) = 1 ∧ 65 - (64 : ℤ) = 1 ∧ 14 - (13 : ℤ) = 1 ∧
    165 + 113 + 164 + (12 + 64 + 13 : ℤ) = 531 := by decide

#print axioms sizes
#print axioms large_address
#print axioms margin
#print axioms demand
#print axioms invoice
#print axioms carry_for_shared_operations
#print axioms pooled_complements
#print axioms sharp_receipt_budget

end D0.Fourteen
