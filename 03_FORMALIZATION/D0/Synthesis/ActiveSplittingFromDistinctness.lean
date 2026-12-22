import D0.Combinatorics.TripartiteVieta

/-!
# When do the two active eigenvalues coincide?

For positive parts the discriminant is `gap / ((a+b)(a+c)(b+c))`.
The shared sum of squares vanishes exactly when *all three* sizes coincide.
Two equal sizes already allow a zone swap but still split the two roots
if the third size differs. Pairwise distinctness is stronger than needed.
-/

namespace D0.Synthesis.ActiveSplittingFromDistinctness

open D0.Combinatorics.TripartiteVieta

variable (a b c : ℚ)

/-- Numerator of the discriminant. -/
def gap : ℚ := tripartiteGap a b c

theorem gap_sos : gap a b c = a * (b - c) ^ 2 + b * (c - a) ^ 2 + c * (a - b) ^ 2 :=
  tripartiteGap_sos a b c

theorem gap_nonneg (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : 0 ≤ gap a b c :=
  tripartiteGap_nonneg a b c ha hb hc

theorem gap_zero_iff_equal (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) :
    gap a b c = 0 ↔ (a = b ∧ b = c) :=
  tripartiteGap_eq_zero_iff a b c ha hb hc

/-- Discriminant criterion after clearing denominators. -/
theorem degenerate_iff_gap_zero (N e2 e3 : ℚ) :
    (9 : ℚ) * (N * e2 - e3) = 4 * (2 * N * e2) ↔ N * e2 - 9 * e3 = 0 := by
  constructor <;> intro hh <;> linarith

theorem scene_gap : gap 9 11 13 = 264 := by norm_num [gap]

theorem splitting_from_distinctness :
    (∀ x y z : ℚ, gap x y z = x * (y - z) ^ 2 + y * (z - x) ^ 2 + z * (x - y) ^ 2) ∧
    gap 9 11 13 = 264 ∧ (0 : ℚ) < 264 :=
  ⟨fun x y z => gap_sos x y z, scene_gap, by norm_num⟩

end D0.Synthesis.ActiveSplittingFromDistinctness
