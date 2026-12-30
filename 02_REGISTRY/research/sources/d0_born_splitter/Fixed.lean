import D0.Core.BornQuadraticOrigin

/-!
A finite, three-wire comparison. A point in the relation below is a
simultaneous limit of the coordinates and corrected frequencies of actual
finite words. No probability is assigned to a limiting input by definition.
The construction and its physical hypotheses are in FIXED_RU.md.
-/

set_option autoImplicit false
noncomputable section
namespace D0Audit.Splitter

/-- Keep the intensity and background-subtracted probability on the first
and third wires. The other active wire holds the remaining intensity.
The two moves are consequences of steering pairs, leaving the third
question unchanged. Neither move specifies how its new weight is split. -/
structure Rig where
  can : ℝ → ℝ → ℝ → ℝ → Prop
  start : can 0 0 0 0
  bounded : ∀ {r x z y}, can r x z y → |z| ≤ 1
  empty : ∀ {r z y}, can r 0 z y → y = 0
  reserve : ∀ {r x z y t}, can r x z y → 0 ≤ t → r + t ≤ 1 →
    ∃ w, can r t z w
  pair : ∀ {r x z y t}, can r x z y → 0 ≤ t → t ≤ r + x →
    ∃ v w, can (r + x - t) t v w ∧ v + w = z + y

namespace Rig
variable (D : Rig)

/-- Only the finitely many individual questions of the given preparation
need to be readable. This specifies no functional form. -/
def test (x q : ℝ) : Prop :=
  ∀ r z w, D.can r x z w → w = q

theorem credit {r z x q : ℝ} (h : D.can r 0 z 0) (seen : D.test x q)
    (hr : 0 ≤ r) (hx : 0 ≤ x) (fit : r + x ≤ 1) : D.can (r + x) 0 (z + q) 0 := by
  obtain ⟨w, hw⟩ := D.reserve h hx fit
  obtain ⟨v, b, hb, sum⟩ := D.pair hw le_rfl (add_nonneg hr hx)
  rw [D.empty hb, add_zero, seen _ _ _ hw] at sum
  rw [sub_zero, D.empty hb, sum] at hb
  exact hb

theorem debit {r z x q : ℝ} (h : D.can r 0 z 0) (seen : D.test x q)
    (rr : r ≤ 1) (hx : 0 ≤ x) (fit : x ≤ r) : D.can (r - x) 0 (z - q) 0 := by
  obtain ⟨v, w, first, sum⟩ := D.pair h hx (by simpa using fit)
  rw [seen _ _ _ first, add_zero] at sum
  obtain ⟨b, hb⟩ := D.reserve first (le_refl (0 : ℝ)) (by linarith)
  rw [D.empty hb, show v = z - q by linarith, add_zero] at hb
  exact hb

/-- Empty the complementary *list*, without assuming one merged outcome
of its total intensity is itself an old, readable question. -/
theorem debit_many {ι : Type} (s : Finset ι) (x q : ι → ℝ)
    (hx : ∀ i, 0 ≤ x i) (tested : ∀ i, D.test (x i) (q i))
    {r z : ℝ} (h : D.can r 0 z 0) (rr : r ≤ 1) (fit : ∑ i ∈ s, x i ≤ r) :
    D.can (r - ∑ i ∈ s, x i) 0 (z - ∑ i ∈ s, q i) 0 := by
  classical
  induction s using Finset.induction_on generalizing r z with
  | empty => simpa using h
  | @insert i s hi ih =>
    rw [Finset.sum_insert hi] at fit
    rw [Finset.sum_insert hi, Finset.sum_insert hi, ← sub_sub, ← sub_sub]
    have good := D.debit h (tested i) rr (hx i)
      (by linarith [Finset.sum_nonneg (s := s) (fun j _ => hx j)])
    exact ih good (by linarith [hx i]) (by linarith)

variable {ι : Type} [Fintype ι] {x q : ι → ℝ} {C : ℝ}

/-- A discrepancy from C times the intensity accumulates with no
wrap-around. The intensity wraps; the discrepancy cannot. -/
theorem drift (hx : ∀ i, 0 ≤ x i) (total : ∑ j, x j = 1)
    (mass : ∑ j, q j = C) (tested : ∀ j, D.test (x j) (q j)) (i : ι) (n : ℕ) :
    ∃ r z, D.can r 0 z 0 ∧ 0 ≤ r ∧ r < 1 ∧
      z - C * r = (n : ℝ) * (q i - C * x i) := by
  classical
  induction n with
  | zero => exact ⟨0, 0, D.start, le_rfl, zero_lt_one, by simp⟩
  | succ n ih =>
    obtain ⟨r, z, h, hr, rr, hz⟩ := ih
    rw [Nat.cast_succ]
    by_cases low : r + x i < 1
    · refine ⟨_, _, D.credit h (tested i) hr (hx i) low.le, add_nonneg hr (hx i), low, ?_⟩
      linear_combination hz
    · let s := Finset.univ.erase i
      have remain (f : ι → ℝ) : ∑ j ∈ s, f j = ∑ j, f j - f i :=
        eq_sub_of_add_eq (Finset.sum_erase_add _ _ (Finset.mem_univ i))
      have left := (remain x).trans (congrArg (· - x i) total)
      have right := (remain q).trans (congrArg (· - q i) mass)
      have pay := D.debit_many s x q hx tested h rr.le (by linarith)
      refine ⟨_, _, pay, by linarith, ?_, ?_⟩
      · linarith [Finset.sum_nonneg (s := s) (fun j _ => hx j)]
      · rw [left, right]
        linear_combination hz

/-- A contradiction on a finite number of turns. No density or continuity
of any probability on a completed sphere enters this step. -/
theorem forced (hx : ∀ i, 0 ≤ x i) (total : ∑ j, x j = 1)
    (mass : ∑ j, q j = C) (tested : ∀ j, D.test (x j) (q j)) (i : ι) :
    q i = C * x i := by
  by_contra bad
  have gap := abs_pos.mpr (sub_ne_zero.mpr bad)
  obtain ⟨n, hn⟩ := exists_nat_gt ((1 + |C|) / |q i - C * x i|)
  obtain ⟨r, z, h, hr, rr, hz⟩ := D.drift hx total mass tested i n
  apply (not_le.mpr ((div_lt_iff₀ gap).mp hn))
  calc
    (n : ℝ) * |q i - C * x i| = |z - C * r| := by
      rw [hz, abs_mul, Nat.abs_cast]
    _ ≤ |z| + |C * r| := abs_sub _ _
    _ ≤ 1 + |C| := by
      rw [abs_mul, abs_of_nonneg hr]
      exact add_le_add (D.bounded h) (mul_le_of_le_one_right (abs_nonneg _) rr.le)

end Rig
end D0Audit.Splitter
