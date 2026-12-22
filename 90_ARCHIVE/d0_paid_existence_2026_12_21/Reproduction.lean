import Mathlib.Tactic

/-! Finite tests for reproduction on a fixed occupied carrier.
    The price formula, physical scope and limits are in REPRODUCTION_RU.md. -/
namespace D0.Reproduction
open Finset

/-- One address identification for the two deadlines. No pairing of
    convenient answers separately at the two times. -/
theorem new_overlap {α : Type*} [DecidableEq α] (a b c d : Finset α) :
    (c ∩ d).card ≤ (a ∩ b).card + ((c \ a).card + (d \ b).card) := by
  have inc : c ∩ d ⊆ (a ∩ b) ∪ ((c \ a) ∪ (d \ b)) := by
    intro i
    simp only [mem_inter, mem_union, mem_sdiff]
    tauto
  exact (card_le_card inc).trans ((card_union_le _ _).trans
    (Nat.add_le_add_left (card_union_le _ _) _))

theorem equal_change {α : Type*} [DecidableEq α] (a b : Finset α)
    (same : a.card = b.card) : (a \ b).card = (b \ a).card := by
  have i := card_sdiff_add_card_inter a b
  have j := card_sdiff_add_card_inter b a
  rw [inter_comm b a] at j
  omega

/-- An increase in the number of consecutive contacts costs old rights.
    This is a one-sided statement even before comparison with the price. -/
theorem lost_rights {α : Type*} [DecidableEq α] (a b c d : Finset α)
    (ac : a.card = c.card) (bd : b.card = d.card) :
    (c ∩ d).card ≤ (a ∩ b).card + ((a \ c).card + (b \ d).card) := by
  rw [equal_change a c ac, equal_change b d bd]
  exact new_overlap a b c d

theorem same_graph {α : Type*} (f g : α → α)
    (kept : ∀ x y, f x = y → g x = y) : f = g :=
  funext fun x => (kept x (f x) rfl).symm

/-- Sum over all adjacent deadlines. Each lost contact can occur twice. -/
theorem all_deadlines (L : ℕ → ℕ) (k a b : ℕ)
    (step : ∀ i < k, b ≤ a + (L i + L (i+1))) :
    k*b + L 0 + L k ≤ k*a + 2 * ∑ i ∈ range (k+1), L i := by
  induction k with
  | zero => simp; omega
  | succ k ih =>
    specialize ih (fun i hi => step i (by omega))
    have h := step k (by omega)
    rw [sum_range_succ, Nat.succ_mul, Nat.succ_mul]
    omega

/-- A coarse observation of the number of affordable whole issues
    can map every current price to the same answer. -/
theorem coarse_test (now cap later u P : ℝ)
    (u0 : 0 < u) (p0 : 0 < P)
    (fits : now ≤ cap) (slack : cap - now ≤ u*P/31)
    (step : 300*(u*P) < later - now) :
    now ≤ cap ∧ ¬ later ≤ cap := by
  have h := mul_pos u0 p0
  constructor
  · exact fits
  · linarith

/-- Upper bound on the width of the current full price in units u.
    The induction step uses the product of occupied address counts. -/
theorem width_step (old extra P Q : ℝ) (hist : old ≤ P/31)
    (here : extra ≤ Q/32) (growth : 256*P ≤ Q) (hp : 0 ≤ P) :
    old + extra ≤ Q/31 := by
  linarith

/-- One accepted and one rejected extension, measured after the very
    same prefix. The cheaper history cannot buy the rejected one if
    the feasible languages agree. -/
theorem price_resolution {ι : Type*} (extra : ι → ℝ)
    (cap costly cheap δ : ℝ) (u v : ι)
    (inside : costly + extra u ≤ cap)
    (outside : ¬ costly + extra v ≤ cap)
    (same : ∀ w, cheap + extra w ≤ cap → costly + extra w ≤ cap)
    (mesh : extra v - extra u ≤ δ) :
    costly - cheap < δ := by
  have bad := lt_of_not_ge (mt (same v) outside)
  linarith

/-- The two extreme, independently rounded presentations give a
    first-order lower bound on the budget resolution needed to hide them. -/
theorem separated (up down center scale response err δ : ℝ)
    (hs : 0 < scale)
    (hi : |(up-center)/scale-response| ≤ err)
    (lo : |(down-center)/scale+response| ≤ err)
    (gap : up - down < δ) :
    response < err + δ/(2*scale) := by
  rw [abs_le] at hi lo
  have a := (le_div_iff₀ hs).mp (show response-err ≤ (up-center)/scale by linarith)
  have b := (div_le_iff₀ hs).mp (show (down-center)/scale ≤ err-response by linarith)
  rw [← sub_lt_iff_lt_add', lt_div_iff₀ (by positivity : 0 < 2*scale)]
  linarith

/-- Positive signed savings do not cancel on any finite growing prefix. -/
theorem accumulated (w gain : ℕ → ℝ) (k : ℕ)
    (save : ∀ i < k, w i / 7 ≤ gain i) :
    (∑ i ∈ range k, w i) / 7 ≤ ∑ i ∈ range k, gain i := by
  rw [sum_div]
  exact sum_le_sum fun i hi => save i (mem_range.mp hi)

/-- Order on comparable complete experiments suffices. Neither a bank
    balance nor a formula for the price of a separate action is used. -/
theorem affordable_rungs (fits : ℝ → Prop)
    (mono : ∀ {x y}, x ≤ y → fits y → fits x)
    (A B base step : ℝ) (m n : ℕ)
    (a : fits (A + base + m * step))
    (a' : ¬ fits (A + base + (m + 1 : ℝ) * step))
    (b : fits (B + base + n * step))
    (b' : ¬ fits (B + base + (n + 1 : ℝ) * step)) :
    |(A - B) - ((n : ℝ) - m) * step| < step := by
  have ab : A + base + m * step < B + base + (n + 1 : ℝ) * step :=
    lt_of_not_ge fun h => b' (mono h a)
  have ba : B + base + n * step < A + base + (m + 1 : ℝ) * step :=
    lt_of_not_ge fun h => a' (mono h b)
  rw [abs_lt]
  constructor <;> linarith

/-- The same clock width on one new address, compared with the actual
    joint scale over the earlier addresses. -/
theorem one_address (u C P n : ℝ) (hu : 0 < u) (hc : 0 < C)
    (hp : 0 < P) (hn : 0 < n) :
    (96 * u * C * n^40) / (512 * P * u * C * n^44) =
    3 / (16 * P * n^4) := by
  field_simp
  ring

#print axioms affordable_rungs
#print axioms one_address
#print axioms new_overlap
#print axioms equal_change
#print axioms lost_rights
#print axioms same_graph
#print axioms all_deadlines
#print axioms coarse_test
#print axioms width_step
#print axioms price_resolution
#print axioms separated
#print axioms accumulated
end D0.Reproduction
