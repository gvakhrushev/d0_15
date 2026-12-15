import Mathlib.Analysis.Convex.Deriv
import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
JF20–21. Compare one measured price with a different reference apparatus.
The arc identities and the curvature of the price with the actual apparatus
held fixed are hypotheses. No physical visit to the intermediate price is needed.
-/

namespace LedgerComparison

open Set

/-- Scalar data on one rotation towards the reference. Here `gap` is the
conditional cost difference, `B = b μ W`, `r = μ W / r₀`, and `diag` is
the difference of the two diagonal entries of K in the rotation plane. -/
structure Sector (f ε : ℝ) where
  gap : ℝ
  y : ℝ
  B : ℝ
  r : ℝ
  first : ℝ
  diag : ℝ
  angle : y ∈ Icc (0 : ℝ) 1
  weight : 0 ≤ B
  ratio : r ≤ 2
  slope : |first| ≤ ε
  stable : -ε ≤ 2 * diag + 4 * B * r * y * (1 - y)
  expansion : f * gap =
    -y * diag - √(y * (1 - y)) * first - B * y

/-- JF20, including the signed correction from the feedback term. -/
theorem jf20 {f ε : ℝ} (s : Sector f ε) :
    f * s.gap ≤ ε * (s.y / 2 + √(s.y * (1 - s.y))) -
      s.B * s.y * (1 - 2 * s.r * s.y * (1 - s.y)) ∧
    f * s.gap ≤ ε := by
  obtain ⟨lo, hi⟩ := s.angle
  have hn := mul_nonneg lo (sub_nonneg.mpr hi)
  have hs := Real.sqrt_nonneg (s.y * (1 - s.y))
  have bound : s.y * (1 - s.y) ≤ 1 / 4 := by
    nlinarith [sq_nonneg (s.y - 1 / 2)]
  have root : √(s.y * (1 - s.y)) ≤ 1 / 2 := by
    nlinarith [Real.sq_sqrt hn]
  have bracket : 0 ≤ 1 - 2 * s.r * s.y * (1 - s.y) := by
    linarith [mul_le_mul_of_nonneg_right s.ratio hn]
  have lower := mul_le_mul_of_nonneg_left (abs_le.mp s.slope).1 hs
  have upper := mul_le_mul_of_nonneg_left s.stable lo
  have sharp : f * s.gap ≤ ε * (s.y / 2 + √(s.y * (1 - s.y))) -
      s.B * s.y * (1 - 2 * s.r * s.y * (1 - s.y)) := by
    rw [s.expansion]
    linarith only [lower, upper]
  refine ⟨sharp, sharp.trans ?_⟩
  have he := (abs_nonneg s.first).trans s.slope
  exact (sub_le_self _ (mul_nonneg (mul_nonneg s.weight lo) bracket)).trans
    (mul_le_of_le_one_right he (by linarith))

/-- A lower bound on the second derivative supplies the quadratic tangent
remainder. Only the fixed apparatus needs derivatives. -/
theorem curvature_support {F D D₂ : ℝ → ℝ} {x q k : ℝ} (hx : x < q)
    (hd : ∀ t ∈ Icc x q, HasDerivAt F (D t) t)
    (hd₂ : ∀ t ∈ Ioo x q, HasDerivAt D (D₂ t) t)
    (hc : ∀ t ∈ Ioo x q, 2 * k ≤ D₂ t) :
    F q - F x + k * (q - x) ^ 2 ≤ D q * (q - x) := by
  let g := fun t => F t - k * (t * t)
  let g' := fun t => D t - k * (t + t)
  have hg (t) (ht : t ∈ Icc x q) : HasDerivAt g (g' t) t := by
    have one := hasDerivAt_id' t
    simpa [g, g'] using (hd t ht).sub ((one.mul one).const_mul k)
  have hg' (t) (ht : t ∈ Ioo x q) : HasDerivAt g' (D₂ t - k * (1 + 1)) t := by
    have one := hasDerivAt_id' t
    exact (hd₂ t ht).sub ((one.add one).const_mul k)
  have convex : ConvexOn ℝ (Icc x q) g := by
    apply convexOn_of_hasDerivWithinAt2_nonneg (convex_Icc x q)
      (f' := g') (f'' := fun t => D₂ t - k * (1 + 1))
    · exact fun t ht => (hg t ht).continuousAt.continuousWithinAt
    · exact fun t ht => (hg t (interior_subset ht)).hasDerivWithinAt
    · rw [interior_Icc]
      exact fun t ht => (hg' t ht).hasDerivWithinAt
    · rw [interior_Icc]
      intro t ht
      linarith [hc t ht]
  have h := convex.slope_le_of_hasDerivAt (left_mem_Icc.mpr hx.le)
    (right_mem_Icc.mpr hx.le) hx (hg q (right_mem_Icc.mpr hx.le))
  rw [slope_def_field, div_le_iff₀ (sub_pos.mpr hx)] at h
  unfold g g' at h
  linarith only [h]

/-- JF19–21. The reference contributes only one value and its two
conditional gaps. Its dependence on the field is unrestricted. -/
theorem jf21 {F D D₂ : ℝ → ℝ} {x q a δ ε reference : ℝ}
    (zero : Sector (1 - q) ε) (one : Sector q ε)
    (hx : 0 ≤ x) (h : x < q) (hq : q < 1) (ha : 0 < a)
    (compare : reference - δ ≤ F q)
    (gaps : F x - reference = (1 - x) * zero.gap + x * one.gap)
    (hd : ∀ t ∈ Icc x q, HasDerivAt F (D t) t)
    (hd₂ : ∀ t ∈ Ioo x q, HasDerivAt D (D₂ t) t)
    (hc : ∀ t ∈ Ioo x q, 4 / a ≤ D₂ t) :
    2 * (q - x) / a - (δ + ε / min (1 - q) q) / (q - x) ≤ D q := by
  have hm : 0 < min (1 - q) q := lt_min (sub_pos.mpr hq) (hx.trans_lt h)
  have he := (abs_nonneg zero.first).trans zero.slope
  have uniform {f : ℝ} (s : Sector f ε) (hf : min (1 - q) q ≤ f) :
      s.gap ≤ ε / min (1 - q) q := by
    apply le_trans _ (div_le_div_of_nonneg_left he hm hf)
    exact (le_div_iff₀ (hm.trans_le hf)).mpr (by rw [mul_comm]; exact (jf20 s).2)
  have h₀ := mul_le_mul_of_nonneg_left (uniform zero (min_le_left _ _))
    (sub_nonneg.mpr (h.trans hq).le)
  have h₁ := mul_le_mul_of_nonneg_left (uniform one (min_le_right _ _)) hx
  have hc' (t) (ht : t ∈ Ioo x q) : 2 * (2 / a) ≤ D₂ t := by
    rw [← mul_div_assoc, div_le_iff₀ ha]
    linarith only [(div_le_iff₀ ha).mp (hc t ht)]
  have taylor := curvature_support h hd hd₂ hc'
  have positive := sub_pos.mpr h
  rw [sub_le_iff_le_add, ← sub_le_iff_le_add', le_div_iff₀ positive,
    mul_div_right_comm (2 : ℝ) (q - x) a]
  linarith only [gaps, compare, h₀, h₁, taylor]

end LedgerComparison
