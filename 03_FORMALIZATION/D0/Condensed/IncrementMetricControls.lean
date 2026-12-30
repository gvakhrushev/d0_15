import D0.Condensed.IncrementMetricSharp

/-!
# Late and cancelling increments

Each control below constructs continuous finite slices in the original
tower. Smallness protects the split, independently of parameter continuity.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric.Controls

open SectionOperator Filter Topology LightProfinite OnePoint Matrix

variable {p a : ℝ}

def mark (c : Fin 10) (a : ℝ) : Mat := sym4OfVec (fun k => if k = c then a else 0)

theorem pulse_bound (hp : 0 < p) (ha : 0 ≤ a) (j : ℕ) :
    Bound p (a ^ p) (fun i => a * unitVec j i) := by
  intro n
  have h (i : ℕ) : |a * unitVec j i| ^ p = if i = j then a^p else 0 := by
    by_cases e : i = j <;> simp [unitVec, e, abs_of_nonneg ha, Real.zero_rpow hp.ne']
  simp_rw [h]
  rw [Finset.sum_ite_eq']
  split
  · exact le_rfl
  · exact Real.rpow_nonneg ha _

def pulse (hp : 0 < p) (ha : 0 ≤ a) (c : Fin 10) : Data p (a^p) ℕ∪{∞} :=
  Data.ofStreams (Real.rpow_nonneg ha _)
    (fun t i k => if k = c then a * (escaping hp).toFun t i else 0)
    (by
      intro i k
      by_cases e : k = c
      · simp only [if_pos e]
        exact continuous_const.mul ((continuous_apply i).comp (escaping hp).continuous_toFun)
      · simp only [if_neg e]; exact continuous_const)
    (by
      intro t k
      by_cases e : k = c
      · simp only [if_pos e]
        cases t with
        | none =>
          intro n
          change (∑ _ ∈ Finset.range n, |a * (0 : ℝ)| ^ p) ≤ a^p
          simpa [Real.zero_rpow hp.ne'] using Real.rpow_nonneg ha p
        | some j => exact pulse_bound hp ha j
      · simp only [if_neg e]
        intro n
        simpa [Real.zero_rpow hp.ne'] using Real.rpow_nonneg ha p)

variable (hp : 0 < p) (ha : 0 ≤ a) (c : Fin 10)

theorem pulse_inc (j i : ℕ) :
    (pulse hp ha c).inc (OnePoint.some j) i = if i = j then mark c a else 0 := by
  ext b d
  change (if sym4Index b d = c then a * unitVec j i else 0) = _
  by_cases hi : i = j <;> simp [hi, unitVec, mark, sym4OfVec]

theorem pulse_stage (j n : ℕ) :
    (pulse hp ha c).stage n (OnePoint.some j) =
      minkowski4 + if j < n then mark c a else 0 := by
  simp only [Data.stage, pulse_inc, Finset.sum_ite_eq', Finset.mem_range]

theorem pulse_endpoint (h1 : p ≤ 1) (j : ℕ) :
    (pulse hp ha c).endpoint (OnePoint.some j) = minkowski4 + mark c a := by
  ext b d
  apply tendsto_nhds_unique ((pulse hp ha c).tendsto_entry hp h1 _ b d)
  apply tendsto_const_nhds.congr'
  filter_upwards [eventually_gt_atTop j] with n hn
  rw [pulse_stage, if_pos hn]

theorem pulse_infty : (pulse hp ha c).endpoint ∞ = minkowski4 := by
  ext b d
  change minkowski4 b d + (∑' _ : ℕ,
    if sym4Index b d = c then a * (0 : ℝ) else 0) = _
  simp

/-- At j = 0 there is just one nonzero increment, with zero tail. -/
theorem first_step (h1 : p ≤ 1) :
    (pulse hp ha 4).inc (OnePoint.some 0) 0 = mark 4 a ∧
    (∀ i, (pulse hp ha 4).inc (OnePoint.some 0) (i+1) = 0) ∧
    (pulse hp ha 4).endpoint (OnePoint.some 0) = minkowski4 + mark 4 a := by
  exact ⟨by simp [pulse_inc], fun i => by simp [pulse_inc], pulse_endpoint hp ha 4 h1 0⟩

/-- The time impulse E00 destroys invertibility at the first step. -/
theorem singular_first :
    ((pulse (p := 1) zero_lt_one (a := 1) zero_le_one 0).stage 1 (OnePoint.some 0)).det = 0 := by
  rw [pulse_stage, if_pos (show 0 < 1 by decide)]
  have hz (j : Fin 4) : (minkowski4 + mark 0 1) 0 j = 0 := by
    fin_cases j <;> norm_num [mark, sym4OfVec, sym4Index, minkowski4, minkowskiDiag] <;> decide
  rw [det_succ_row_zero]
  simp only [hz, mul_zero, zero_mul, Finset.sum_const_zero]

/-- This holds throughout the sharp smallness range, in particular for
0 < a < 1/4. The fourth slot (zero based) is the 11 entry. -/
theorem escaping_field (h1 : p ≤ 1) (hpos : 0 < a) (hs : a < 1/3) :
    let u := pulse hp hpos.le 4
    (∀ n t, Split (u.stage n t) ∧ (u.stage n t).det < 0) ∧
    (∀ t, Split (u.endpoint t) ∧ (u.endpoint t).det < 0) ∧
    ¬ Continuous u.endpoint ∧ ¬ u.UniformTails := by
  intro u
  have hr : 3 * (a^p)^p⁻¹ < 1 := by
    rw [Real.rpow_rpow_inv hpos.le hp.ne']
    linarith
  have hbad : ¬ Continuous u.endpoint := by
    intro hc
    have ht := (LightProfinite.continuous_iff_convergent _).mp (hc.matrix_elem 1 1)
    change Tendsto (fun j : ℕ => (pulse hp hpos.le 4).endpoint (OnePoint.some j) 1 1)
      atTop (𝓝 ((pulse hp hpos.le 4).endpoint ∞ 1 1)) at ht
    rw [pulse_infty] at ht
    have he : minkowski4 1 1 = (minkowski4 + mark 4 a) 1 1 :=
      tendsto_nhds_unique ht (tendsto_const_nhds.congr' (Eventually.of_forall fun j =>
        congrArg (fun G : Mat => G 1 1) (pulse_endpoint hp hpos.le 4 h1 j).symm))
    rw [add_apply, show mark 4 a 1 1 = a by rfl] at he
    linarith
  refine ⟨fun n t => ?_, fun t => ?_, hbad, fun h => hbad (u.continuous_endpoint hp h1 h)⟩
  · have h := u.stage_geometry hp h1 hr n t
    exact ⟨h.1, h.2.2.1⟩
  · have h := u.sharp_limit hp h1 hr t
    exact ⟨h.2.2.2.1, h.2.2.1⟩

end D0.Condensed.IncrementMetric.Controls
