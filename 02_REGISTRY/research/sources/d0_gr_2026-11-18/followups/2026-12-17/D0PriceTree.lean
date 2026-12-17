import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
A finite journal with two possible continuations at each internal address.
The two branches may stop at different depths. Each internal node owns
its own conditional probability of choosing the right branch.
-/

namespace D0PriceTree

inductive Tree where
  | leaf (price : ℝ)
  | node (q : ℝ) (hq : 0 < q) (hq' : q < 1) (left right : Tree)

def depth : Tree → ℕ
  | .leaf _ => 0
  | .node _ _ _ l r => max (depth l) (depth r) + 1

def mean : Tree → ℝ
  | .leaf x => x
  | .node q _ _ l r => (1 - q) * mean l + q * mean r

def second : Tree → ℝ
  | .leaf x => x ^ 2
  | .node q _ _ l r => (1 - q) * second l + q * second r

def variance (t : Tree) : ℝ := second t - mean t ^ 2

/-- Sum of the conditional variance contributions weighted by reach. -/
def energy : Tree → ℝ
  | .leaf _ => 0
  | .node q _ _ l r =>
      q * (1 - q) * (mean r - mean l) ^ 2 + ((1 - q) * energy l + q * energy r)

/-- A separate absolute contrast for every internal address. -/
def contrasts : Tree → ℝ
  | .leaf _ => 0
  | .node q _ _ l r =>
      |mean r - mean l| + ((1 - q) * contrasts l + q * contrasts r)

def covered (a : ℝ) : Tree → Prop
  | .leaf _ => True
  | .node q _ _ l r => a ≤ q * (1 - q) ∧ covered a l ∧ covered a r

theorem energy_eq_variance (t : Tree) : energy t = variance t := by
  induction t with
  | leaf x => simp [variance, energy, mean, second]
  | node q hq hq' l r ihl ihr =>
    rw [energy, ihl, ihr]
    simp only [variance, mean, second]
    ring

theorem energy_nonneg (t : Tree) : 0 ≤ energy t := by
  induction t with
  | leaf x => exact le_rfl
  | node q hq hq' l r ihl ihr =>
    have hc := sub_nonneg.mpr hq'.le
    exact add_nonneg (mul_nonneg (mul_nonneg hq.le hc) (sq_nonneg _))
      (add_nonneg (mul_nonneg hc ihl) (mul_nonneg hq.le ihr))

private theorem mix {a m q x y u v : ℝ} (ha : 0 ≤ a) (hq : 0 ≤ q) (hc : 0 ≤ 1 - q)
    (hl : x ^ 2 * a ≤ m * u) (hr : y ^ 2 * a ≤ m * v) :
    ((1 - q) * x + q * y) ^ 2 * a ≤ m * ((1 - q) * u + q * v) := by
  have hj : ((1 - q) * x + q * y) ^ 2 ≤ (1 - q) * x ^ 2 + q * y ^ 2 := by
    linarith only [mul_nonneg (mul_nonneg hq hc) (sq_nonneg (x - y))]
  refine (mul_le_mul_of_nonneg_right hj ha).trans ?_
  linarith only [mul_le_mul_of_nonneg_left hl hc, mul_le_mul_of_nonneg_left hr hq]

/-- The square comparison avoids division even when the subtree depth is zero. -/
private theorem add_root {a m w e s : ℝ} (d : ℝ) (ha : 0 ≤ a) (hm : 0 ≤ m)
    (he : 0 ≤ e) (hw : a ≤ w) (hs : s ^ 2 * a ≤ m * e) :
    (d + s) ^ 2 * a ≤ (m + 1) * (w * d ^ 2 + e) := by
  have cross : 2 * a * d * s ≤ m * a * d ^ 2 + e := by
    refine le_of_sq_le_sq ?_ (add_nonneg (mul_nonneg (mul_nonneg hm ha) (sq_nonneg d)) he)
    have h := mul_le_mul_of_nonneg_left hs (mul_nonneg ha (sq_nonneg d))
    linarith only [h, sq_nonneg (m * a * d ^ 2 - e)]
  have hw' := mul_le_mul_of_nonneg_right hw
    (mul_nonneg (add_nonneg hm zero_le_one) (sq_nonneg d))
  linarith only [cross, hs, hw']

private theorem depth_bound {a : ℝ} (ha : 0 ≤ a) (t : Tree) (hw : covered a t) :
    contrasts t ^ 2 * a ≤ (depth t : ℝ) * energy t := by
  induction t with
  | leaf x => simp [depth, contrasts, energy]
  | node q hq hq' l r ihl ihr =>
    obtain ⟨hwq, hl, hr⟩ := hw
    have hc := sub_nonneg.mpr hq'.le
    let m : ℝ := ↑(max (depth l) (depth r))
    have hml : (depth l : ℝ) ≤ m := Nat.cast_le.mpr (le_max_left _ _)
    have hmr : (depth r : ℝ) ≤ m := Nat.cast_le.mpr (le_max_right _ _)
    have hmix := mix ha hq.le hc
      ((ihl hl).trans (mul_le_mul_of_nonneg_right hml (energy_nonneg l)))
      ((ihr hr).trans (mul_le_mul_of_nonneg_right hmr (energy_nonneg r)))
    have he := add_nonneg (mul_nonneg hc (energy_nonneg l)) (mul_nonneg hq.le (energy_nonneg r))
    have h := add_root |mean r - mean l| ha (show 0 ≤ m from Nat.cast_nonneg _) he hwq hmix
    rw [sq_abs] at h
    simp only [depth, contrasts, energy, Nat.cast_add, Nat.cast_one]
    exact h

/-- The same bound holds for any deadline m covering the entire journal. -/
theorem contrast_bound {a : ℝ} (t : Tree) (hw : covered a t) {m : ℕ} (hm : depth t ≤ m) :
    contrasts t ^ 2 * a ≤ (m : ℝ) * variance t := by
  rw [← energy_eq_variance]
  rcases le_total 0 a with ha | ha
  · exact (depth_bound ha t hw).trans
      (mul_le_mul_of_nonneg_right (Nat.cast_le.mpr hm) (energy_nonneg t))
  · exact (mul_nonpos_of_nonneg_of_nonpos (sq_nonneg _) ha).trans
      (mul_nonneg (Nat.cast_nonneg _) (energy_nonneg t))

end D0PriceTree
