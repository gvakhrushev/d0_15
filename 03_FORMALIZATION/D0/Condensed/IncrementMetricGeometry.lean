import D0.Condensed.IncrementMetricFrame

/-!
# Feeding the reconstructed stages into the existing determinant theorem

The input is the bounded tower of differences. In particular, no
stagewise coframe, determinant estimate or convergence proof is supplied.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric

open Matrix Filter Topology

lemma margin_four {r : ℝ} (hr : 0 ≤ r) (hs : 4*r < 1) :
    ((1-4*r)^2)^2 ≤ (1-r)*(1-3*r) := by
  have h : (1-4*r)^2 ≤ 1-4*r := by nlinarith
  rw [pow_two]
  exact mul_le_mul (h.trans (by linarith)) (h.trans (by linarith))
    (sq_nonneg _) (by linarith)

/-- The exact common bound also guarantees the two signs and a concrete
positively oriented coframe. -/
theorem geometry {G : Mat} {r : ℝ} (hb : BlockBound G r) (hs : G.IsSymm) (hr : 3*r < 1) :
    Split G ∧ G.det ≤ -((1-r)*(1-3*r)) ∧ G.det < 0 ∧
    coframeMetric (frame G) = G ∧ 0 < (frame G).det := by
  have h := hb.pivots hr
  have hd := hb.det_le hs hr
  exact ⟨hb.split hs hr, hd, hd.trans_lt (neg_neg_of_pos (mul_pos
    (by linarith) (sub_pos.mpr hr))), h.realize hs, h.frame_pos hs⟩

namespace Data

variable {p B : ℝ} {T : LightProfinite.{0}} (u : Data p B T)

theorem euclidean (hp : 0 < p) (h1 : p ≤ 1) (n : ℕ) (t : T) (v : Vec) :
    norm₂ ((u.stage n t - minkowski4) *ᵥ v) ≤ 4 * B ^ p⁻¹ * norm₂ v ∧
    norm₂ ((u.endpoint t - minkowski4) *ᵥ v) ≤ 4 * B ^ p⁻¹ * norm₂ v :=
  ⟨Near.operator_bound (u.stage_bound hp h1 n t) v,
    Near.operator_bound (u.endpoint_bound hp h1 t) v⟩

theorem segment (hp : 0 < p) (h1 : p ≤ 1) (n : ℕ) (t : T)
    {s : ℝ} (hs : 0 ≤ s) (hs1 : s ≤ 1) (v : Vec) :
    (1 - 4*B^p⁻¹) * norm₂ v ≤
      norm₂ ((minkowski4 + s • (u.stage n t - minkowski4)) *ᵥ v) := by
  have hr := Real.rpow_nonneg u.nonneg p⁻¹
  exact (mul_le_mul_of_nonneg_right (by linarith : 1-4*B^p⁻¹ ≤ 1-3*B^p⁻¹)
    (norm₂_nonneg _)).trans
    (Near.segment_lower (u.stage_bound hp h1 n t) (u.stage_symm n t) hs hs1 v)

theorem stage_geometry (hp : 0 < p) (h1 : p ≤ 1) (hr : 3 * B^p⁻¹ < 1) (n : ℕ) (t : T) :
    Split (u.stage n t) ∧ (u.stage n t).det ≤ -((1-B^p⁻¹)*(1-3*B^p⁻¹)) ∧
    (u.stage n t).det < 0 ∧ coframeMetric (frame (u.stage n t)) = u.stage n t ∧
    0 < (frame (u.stage n t)).det :=
  geometry (Near.blocks (u.stage_bound hp h1 n t)) (u.stage_symm n t) hr

/-- The literal c = (1-4r)^2 application on the smaller neighborhood. -/
theorem budget_limit (hp : 0 < p) (h1 : p ≤ 1) (hr : 4 * B^p⁻¹ < 1) (t : T) :
    (u.endpoint t).IsSymm ∧ (u.endpoint t).det ≤ -((1 - 4*B^p⁻¹)^2)^2 ∧
    (u.endpoint t).det < 0 := by
  have h0 := Real.rpow_nonneg u.nonneg p⁻¹
  refine lorentzian_limit_det_le_neg_sq (fun n => u.stage n t) (u.endpoint t)
    (c := (1 - 4*B^p⁻¹)^2) (sq_pos_of_pos (sub_pos.mpr hr)) (fun n => u.stage_symm n t)
    (fun n => ?_) (u.tendsto_entry hp h1 t)
  exact (u.stage_geometry hp h1 (by linarith) n t).2.1.trans
    (neg_le_neg (margin_four h0 hr))

/-- Use the same consumer with the larger, sharp margin. -/
theorem sharp_limit (hp : 0 < p) (h1 : p ≤ 1) (hr : 3 * B^p⁻¹ < 1) (t : T) :
    (u.endpoint t).IsSymm ∧ (u.endpoint t).det ≤ -((1-B^p⁻¹)*(1-3*B^p⁻¹)) ∧
    (u.endpoint t).det < 0 ∧ Split (u.endpoint t) ∧
    coframeMetric (frame (u.endpoint t)) = u.endpoint t ∧ 0 < (frame (u.endpoint t)).det := by
  have hd : 0 < (1-B^p⁻¹)*(1-3*B^p⁻¹) := mul_pos (by linarith) (sub_pos.mpr hr)
  have h := lorentzian_limit_det_le_neg_sq (fun n => u.stage n t) (u.endpoint t)
    (Real.sqrt_pos.mpr hd) (fun n => u.stage_symm n t)
    (fun n => by rw [Real.sq_sqrt hd.le]; exact (u.stage_geometry hp h1 hr n t).2.1)
    (u.tendsto_entry hp h1 t)
  rw [Real.sq_sqrt hd.le] at h
  have hb := Near.blocks (G := u.endpoint t) (u.endpoint_bound hp h1 t)
  have hv := hb.pivots hr
  exact ⟨h.1, h.2.1, h.2.2, hb.split h.1 hr, hv.realize h.1, hv.frame_pos h.1⟩

theorem frame_continuous (hp : 0 < p) (h1 : p ≤ 1) (hr : 3 * B^p⁻¹ < 1)
    (hu : u.UniformTails) : Continuous (fun t => frame (u.endpoint t)) :=
  continuous_frame (u.continuous_endpoint hp h1 hu)
    (fun t => (Near.blocks (u.endpoint_bound hp h1 t)).pivots hr)

end Data

end D0.Condensed.IncrementMetric
