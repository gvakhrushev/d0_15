import Mathlib.Tactic

/-! Reproduction at consecutive deadlines. The fresh challenge is an
    existence test on a given set of occupied, separately testable names.
    Its arithmetic does not postulate an optimal physical execution. -/
namespace D0.WorkOrder
open Finset

/-- Two distinct deadlines on each leg. The inverse reuses precisely
    the same old names as the outward step at the matching position. -/
theorem mirrored {α : Type*} [DecidableEq α] (a b u v : Finset α)
    (ha : a = u) (hb : b = v) :
    ((a ∩ u) ∩ (b ∩ v) = a ∩ b) ∧ ((a ∩ u) ∪ (b ∩ v) = a ∪ b) := by
  subst u v
  simp

/-- A gain in uninterrupted access is an equal loss in the number of
    distinct names that admit at least one mirrored request. -/
theorem fewer_repeated {α : Type*} [DecidableEq α] (a b c d : Finset α)
    (ac : a.card = c.card) (bd : b.card = d.card) :
    (c ∩ d).card > (a ∩ b).card ↔ (c ∪ d).card < (a ∪ b).card := by
  have h := card_union_add_card_inter a b
  have k := card_union_add_card_inter c d
  omega

/-- The four cells of the deadline table. Scores may include either
    Boolean tests or additive combinations of tests. -/
def score (V N K f00 f01 f10 f11 : ℝ) : ℝ :=
  (V - 2*N + K)*f00 + (N-K)*f01 + (N-K)*f10 + K*f11

theorem score_change (V N X Y a b c d : ℝ) :
    score V N Y a b c d - score V N X a b c d =
    (Y-X)*(a + d - b - c) := by
  unfold score
  ring

/-- The cardinal comparison is equivalent to the existence of a
    witness assignment. No conclusion about physical wiring is made. -/
theorem matching (source target : Type*) [Fintype source] [Fintype target] :
    Nonempty (source ↪ target) ↔ Fintype.card source ≤ Fintype.card target :=
  Function.Embedding.nonempty_iff_card_le

/-- A single independently prescribed message can separate two
    menus even when they have the same capacity. -/
theorem label_mismatch {α : Type*} [DecidableEq α] (a b : Finset α)
    (h : a.card = b.card) (diff : a ≠ b) : ∃ x ∈ a, x ∉ b := by
  by_contra! hx
  exact diff (eq_of_subset_of_card_le (fun _ hi => hx _ hi) h.ge)

/-- A candidate address carries its old program again, so the two-issue
    price contains that term twice. Each changed challenge has two paid
    realizations and represents one guarantee. -/
def count (A R K j b : ℤ) := A + R*K - j*b
def bill (base t A R K j b : ℤ) := base - t*(2*A + 2*R*K - 2*j*b)

theorem joint_price (base t A B R K i j b : ℤ) :
    bill base t A R K i b - bill base t B R K j b =
    2*t*(count B R K j b - count A R K i b) := by
  unfold bill count
  ring

theorem downward (base t A B R K i j b target : ℤ) (pos : 0 < t)
    (yes : target ≤ count A R K i b)
    (lower : bill base t B R K j b ≤ bill base t A R K i b) :
    target ≤ count B R K j b := by
  have eq := joint_price base t A B R K i j b
  by_contra! h
  have neg := mul_neg_of_pos_of_neg (show 0 < 2*t by omega)
    (show count B R K j b - count A R K i b < 0 by omega)
  omega

/-- R = 2*M supplementary pairs. The independently occupied reference
    has M expensive pairs. Both ends straddle it for every old record. -/
theorem straddle (A Aref M K b : ℤ) (margin : |A-Aref| < M*b) :
    count A (2*M) K (2*M) b < count Aref (2*M) K M b ∧
    count Aref (2*M) K M b < count A (2*M) K 0 b := by
  rw [abs_lt] at margin
  unfold count
  constructor <;> linarith

/-- Direct construction of the last integer setting. Includes negative
    signed differences between the measured and reference counts. -/
theorem last (A Aref M K b : ℤ) (pos : 0 < b) (j : ℤ) :
    count Aref (2*M) K M b ≤ count A (2*M) K j b ↔
    j ≤ M + (A-Aref) / b := by
  rw [← sub_le_iff_le_add', Int.le_ediv_iff_mul_le pos]
  unfold count
  constructor <;> intro h <;> linarith

/-- Only one spacing of uncertainty, not two. -/
theorem old_gap (A B Aref M b : ℤ) (pos : 0 < b) :
    |A - B - ((M + (A-Aref) / b) - (M + (B-Aref) / b))*b| < b := by
  have h₁ := Int.emod_nonneg (A-Aref) (ne_of_gt pos)
  have h₂ := Int.emod_nonneg (B-Aref) (ne_of_gt pos)
  have h₃ := Int.emod_lt_of_pos (A-Aref) pos
  have h₄ := Int.emod_lt_of_pos (B-Aref) pos
  have ha := Int.emod_add_mul_ediv (A-Aref) b
  have hb := Int.emod_add_mul_ediv (B-Aref) b
  rw [abs_lt]
  constructor <;> linarith

/-- One calibration per challenge would leave the old term doubled.
    The fixed cross-comparison factor forces two paid copies here. -/
theorem multiplicity (p c b : ℝ) (hc : 0 < c) (hb : 0 < b)
    (same : c * (p*b) = 2*c*b) : p = 2 := by
  apply mul_right_cancel₀ (show c*b ≠ 0 by positivity)
  linarith

#print axioms mirrored
#print axioms fewer_repeated
#print axioms score_change
#print axioms matching
#print axioms label_mismatch
#print axioms joint_price
#print axioms downward
#print axioms straddle
#print axioms last
#print axioms old_gap
#print axioms multiplicity
end D0.WorkOrder
