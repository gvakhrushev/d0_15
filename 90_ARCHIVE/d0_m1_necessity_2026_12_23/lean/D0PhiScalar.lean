import D0PhiThreshold

/-! Quantitative test for the extra branch C = 15/16.
The centre estimate and its uniform upper bound are continuum inputs.
The conclusion identifies the exact disagreement on the original masses. -/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution Filter Topology
noncomputable section

variable {F : Family} {A V : ℝ} {J : ℕ} {l : Log}
  {a : Sequence F (fun _ => 0) V} (s : Assay a A J l)

theorem band (t : F.Tape) (k m z : ℕ) (hz : can (2*pairs l (J+k)) z)
    (low : ∀ i, (2*(m:ℝ)) * unitBill a t k i + A * standardMesh J k ≤ V)
    (high : V + A * standardMesh J k <
      (2*(m:ℝ)+2) * unitBill a t k (scaleIndex F t k)) :
    result s t k z ↔ untilStep m z := by
  constructor
  · intro ok
    by_contra bad
    unfold untilStep at bad
    have le : (2*(m:ℝ)+2) ≤ (z:ℝ) := by
      exact_mod_cast (by unfold can at hz; omega : 2*m+2 ≤ z)
    let i := scaleIndex F t k
    have up := (assay_iff s t k z i).mp (ok i)
    have h := (abs_le.mp (s.linear t k i z hz)).1
    have g := mul_le_mul_of_nonneg_right le (show 0 ≤ unitBill a t k i from abs_nonneg _)
    change _ < _ * unitBill a t k i at high
    linarith
  · intro le i
    rw [assay_iff]
    unfold untilStep at le
    have g := mul_le_mul_of_nonneg_right (by exact_mod_cast le : (z:ℝ) ≤ 2*m)
      (show 0 ≤ unitBill a t k i from abs_nonneg _)
    linarith [(abs_le.mp (s.linear t k i z hz)).2,low i]

theorem value (sep : separates l) (t : F.Tape) (m : ℕ)
    (low : ∀ᶠ k in atTop, ∀ i, (2*(m:ℝ)) * unitBill a t k i + A * standardMesh J k ≤ V)
    (high : ∀ᶠ k in atTop, V + A * standardMesh J k <
      (2*(m:ℝ)+2) * unitBill a t k (scaleIndex F t k)) :
    Tendsto (exchanged s t) atTop (𝓝 (2*p^3 * (1-p^(2*m+1)))) := by
  classical
  have growing := ((count_iff l).mp sep).comp
    (tendsto_atTop_mono (fun k => show k ≤ J+k by omega) tendsto_id)
  have large : Tendsto (fun k => pairs l (J+k)) atTop atTop :=
    tendsto_atTop_mono (fun k => Nat.le_succ (count l (J+k))) growing
  apply ((exchange_value m).comp large).congr'
  filter_upwards [low,high] with k lo hi
  unfold exchanged
  simp only [Function.comp_apply,swapMass]
  apply congrArg (fun u : ℝ => 2*p^3*u)
  apply Finset.sum_congr rfl
  intro w _
  have h := band s t k m _ (plain_can w) lo hi
  have e := band s t k m _ (attainable _ w) lo hi
  refine congrArg (fun u : ℝ => weight w * u) ?_
  exact if_congr (iff_congr h.symm e.symm) rfl rfl

theorem extra_value {a : Sequence F (fun _ => 0) 18} (u : Assay a A J l)
    (sep : separates l) (t : F.Tape)
    (upper : ∀ᶠ k in atTop, ∀ i, unitBill a t k i ≤ 2)
    (scalar : Tendsto (scaleBill (a.panels t)) atTop (𝓝 (-15/8))) :
    Tendsto (exchanged u t) atTop (𝓝 (2*p^3 * (1-p^9))) := by
  have q := (tendsto_pow_atTop_nhds_zero_of_lt_one
    (by norm_num : (0:ℝ) ≤ 1/4) (by norm_num : (1/4:ℝ) < 1)).comp
      (tendsto_atTop_mono (fun k => show k ≤ J+k by omega) tendsto_id)
  have mesh : Tendsto (fun k => A * standardMesh J k) atTop (𝓝 0) := by
    simpa [Function.comp_def,standardMesh] using q.const_mul A
  have tiny := mesh.eventually (gt_mem_nhds (show (0:ℝ) < 1/4 by norm_num))
  apply value u sep t 4
  · filter_upwards [upper,tiny] with k hi e
    intro i
    norm_num
    linarith [hi i]
  · filter_upwards [scalar.eventually (gt_mem_nhds
      (show (-15/8:ℝ) < -37/20 by norm_num)),tiny] with k lower e
    have bound : -(scaleBill (a.panels t) k) ≤ unitBill a t k (scaleIndex F t k) :=
      neg_le_abs _
    norm_num
    linarith

end
end D0.PhiTest
