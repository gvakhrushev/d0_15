import D0.Condensed.MeasureKernelEquiv

/-!
# Tail cells and escaping atoms

These equalities distinguish pushforward from deletion. Even for a
single bounded light family, the mass of the singleton at infinity need
not be a continuous parameter, although each clopen tail mass is.
-/

noncomputable section

namespace D0.Condensed.MeasureKernel

open SectionOperator Filter Topology LightProfinite OnePoint

variable {p : ℝ}

/-- The exact tower of the signed point measure δ₀ − δ∞. -/
def pointDiff (n : ℕ) : Stage n :=
  (fun i => unitVec 0 i, if 0 < n then -1 else 0)

theorem point_pack (hp : 0 < p) (h1 : p ≤ 1) (n : ℕ) :
    (pack hp h1 (basis hp 0)).val.stage () n = pointDiff n := by
  apply Prod.ext
  · rfl
  · change (pack hp h1 (basis hp 0)).val.star n () = _
    rw [pack_star]
    by_cases hn : 0 < n <;> simp [basis, unitVec, pointDiff, hn]

/-- The first transition distinguishes the two maps and realizes 2B at B = 1. -/
theorem point_control (hp : 0 < p) (h1 : p ≤ 1) :
    let μ := (pack hp h1 (basis hp 0)).val
    Bound p 1 ((basis hp 0).toFun ()) ∧
    (∀ n, cost p (μ.stage () n) ≤ 2) ∧ cost p (μ.stage () 1) = 2 ∧
    coarsen (μ.stage () 1) = μ.stage () 0 ∧
    (μ.stage () 0).2 = 0 ∧ (μ.stage () 1).2 = -1 := by
  intro μ
  refine ⟨unitVec_bound hp 0, fun n => ?_, ?_, μ.compatible () 0, ?_, ?_⟩
  · simpa only [mul_one] using
      (pack_bound hp h1 (x := basis hp 0) (t := ()) (B := 1) (unitVec_bound hp 0) n)
  · unfold μ
    rw [point_pack]
    norm_num [cost, pointDiff, unitVec, Fin.sum_univ_one]
  · unfold μ
    rw [point_pack]
    rfl
  · unfold μ
    rw [point_pack]
    rfl

/-- At finite j the charge is δⱼ − δ∞. At infinity it vanishes. -/
theorem escaping_star (hp : 0 < p) (h1 : p ≤ 1) (n : ℕ) :
    let μ := (pack hp h1 (escaping hp)).val
    μ.star n ∞ = 0 ∧ ∀ j : ℕ, μ.star n (OnePoint.some j) = if j < n then -1 else 0 := by
  dsimp only
  constructor
  · rw [pack_star]
    change -(∑ _j ∈ Finset.range n, (0 : ℝ)) = 0
    simp
  · intro j
    rw [pack_star]
    change -(∑ i ∈ Finset.range n, unitVec j i) = _
    by_cases hj : j < n <;> simp [unitVec, hj]

/-- The pointwise limit of the clopen tail masses cannot be continuous. -/
theorem no_continuous_tail_limit (hp : 0 < p) (h1 : p ≤ 1) :
    let μ := (pack hp h1 (escaping hp)).val
    ¬ ∃ a : C(ℕ∪{∞}, ℝ), ∀ t, Tendsto (fun n => μ.star n t) atTop (𝓝 (a t)) := by
  intro μ
  rintro ⟨a, ha⟩
  have ha0 : a ∞ = 0 := tendsto_nhds_unique (ha ∞)
    (tendsto_const_nhds.congr' (Eventually.of_forall fun n => (escaping_star hp h1 n).1.symm))
  have ha1 (j : ℕ) : a (OnePoint.some j) = -1 := by
    apply tendsto_nhds_unique (ha (OnePoint.some j))
    apply tendsto_const_nhds.congr'
    filter_upwards [eventually_gt_atTop j] with n hn
    exact ((escaping_star hp h1 n).2 j |>.trans (if_pos hn)).symm
  have ht := (LightProfinite.continuous_iff_convergent _).mp a.continuous
  rw [ha0] at ht
  have hne : (0 : ℝ) ≠ -1 := by norm_num
  exact hne (tendsto_nhds_unique ht
    (tendsto_const_nhds.congr' (Eventually.of_forall fun j => (ha1 j).symm)))

end D0.Condensed.MeasureKernel
