import D0.GRClosure.CompactCurvedFamily
import D0.GRClosure.NonlinearMeshLift
import D0.GRClosure.RAW216StencilThreshold
import D0.GRClosure.Cech0GlobalContinuation
import D0.Condensed.CoframeCovarianceTower

/-!
# Source bounds, scalar decay and gluing on a cover

Research draft. The first result combines a right-inverse estimate with two scalar
limits. A nonlinear iteration, its error estimate and an actual solution
would still have to be supplied. Matrix gluing assumes equality of the
metrics on overlaps. A one-sided residual bound alone allows negative
residuals bounded away from zero. A separate result below handles
nonnegative residuals.
-/

namespace D0.GRClosure

open Filter Topology Matrix

/-! ## Part 1: Projection estimate and scalar limits -/

/-- The linear source estimate, geometric bound and mesh factor hold simultaneously. -/
theorem nonlinear_curved_4d_kantorovich_closure
    (x : BrinkmannChart)
    (source : (Fin 42 → ℝ) →L[ℝ] ℝ)
    (L η : ℝ) (hL : 0 ≤ L) (hη : 0 ≤ η)
    (hAlpha : brinkmannUniformBound * L * η < 1 / 2)
    (r : ℕ) (hr : 4 ≤ r)
    (h : ℕ → ℝ) (hPos : ∀ n, 0 < h n) (hLim : Tendsto h atTop (𝓝 0)) :
    let q := 2 * (brinkmannUniformBound * L * η)
    ‖source‖ ≤ ‖source.comp (brinkmannChartProject x)‖ * brinkmannUniformBound ∧
    0 ≤ q ∧ q < 1 ∧
    Tendsto (fun k : ℕ => η * q ^ k) atTop (𝓝 0) ∧
    Tendsto (fun n : ℕ => (h n) ^ (2 * r) / (h n) ^ 6) atTop (𝓝 0) := by
  intro q
  have hRec : ‖source‖ ≤ ‖source.comp (brinkmannChartProject x)‖ * ‖brinkmannUniformLift x‖ :=
    curved_mesh_right_inverse_recovery
      (brinkmannChartProject x) (brinkmannUniformLift x) source
      (brinkmannUniformLift_rightInverse x)
  have hRecUnif :
      ‖source‖ ≤ ‖source.comp (brinkmannChartProject x)‖ * brinkmannUniformBound :=
    hRec.trans (mul_le_mul_of_nonneg_left (brinkmannUniformLift_opNorm_le x) (norm_nonneg _))
  have ⟨hq0, hq1, hqLim⟩ :=
    kantorovich_contraction_limit brinkmannUniformBound L η
      brinkmannUniformBound_nonneg hL hη hAlpha
  have hRaw := raw216_closure_of_r_ge_4 r hr h hPos hLim
  exact ⟨hRecUnif, hq0, hq1, hqLim, hRaw⟩

/-! ## Part 2: Multi-Chart Curved Lorentzian Atlas Gluing -/

/-- A set cover with local coframes. Metric equality on overlaps is part of the data. -/
structure CurvedLorentzianAtlas (M I G : Type*) [Group G] extends GaugeAtlas M I G where
  /-- Local 4D coframe field on chart `i : I`. -/
  coframe : I → M → Matrix (Fin 4) (Fin 4) ℝ
  /-- Uniform lower bound `c > 0` on `|det e_i(p)|` across all charts. -/
  detBound : ℝ
  detBound_pos : 0 < detBound
  coframe_nondeg : ∀ i p, p ∈ chart i → detBound ≤ |(coframe i p).det|
  /-- Overlap isometry compatibility: local Lorentzian metrics `e_iᵀ η₄ e_i` agree on `chart i ∩ chart j`. -/
  metric_overlap : ∀ i j p, p ∈ chart i → p ∈ chart j →
    D0.Condensed.coframeMetric (coframe i p) = D0.Condensed.coframeMetric (coframe j p)

namespace CurvedLorentzianAtlas

variable {M I G : Type*} [Group G] (A : CurvedLorentzianAtlas M I G)

/-- Local 4D Lorentzian metric on chart `i : I` induced by `A.coframe i p`. -/
def localMetric (i : I) (p : M) : Matrix (Fin 4) (Fin 4) ℝ :=
  D0.Condensed.coframeMetric (A.coframe i p)

/-- A unique matrix field on the set, with the given local values and determinant bound. -/
theorem global_lorentzian_metric_gluing :
    ∃! g : M → Matrix (Fin 4) (Fin 4) ℝ,
      (∀ i p, p ∈ A.chart i → g p = A.localMetric i p) ∧
      (∀ p, (g p).IsSymm ∧ (g p).det ≤ -(A.detBound ^ 2) ∧ (g p).det < 0) := by
  let g : M → Matrix (Fin 4) (Fin 4) ℝ :=
    fun p => A.localMetric (A.cover p).choose p
  have hg_agree : ∀ i p, p ∈ A.chart i → g p = A.localMetric i p := by
    intro i p hp
    exact A.metric_overlap (A.cover p).choose i p (A.cover p).choose_spec hp
  have hg_props : ∀ p, (g p).IsSymm ∧ (g p).det ≤ -(A.detBound ^ 2) ∧ (g p).det < 0 := by
    intro p
    let i := (A.cover p).choose
    have hi : p ∈ A.chart i := (A.cover p).choose_spec
    have hsymm : (A.localMetric i p).IsSymm :=
      D0.Condensed.coframeMetric_isSymm (A.coframe i p)
    have ⟨hle, hlt⟩ :=
      D0.Condensed.coframeMetric_det_le_neg_sq (A.coframe i p) A.detBound_pos (A.coframe_nondeg i p hi)
    exact ⟨hsymm, hle, hlt⟩
  refine ⟨g, ⟨hg_agree, hg_props⟩, ?_⟩
  intro g' ⟨hg'_agree, _⟩
  funext p
  obtain ⟨i, hi⟩ := A.cover p
  rw [hg'_agree i p hi, hg_agree i p hi]

/-- Gluing scalar data with a one-sided upper bound whose majorant tends to zero. -/
theorem curved_lorentzian_atlas_gluing
    (r : ℕ) (hr : 4 ≤ r) (C : ℝ)
    (h : ℕ → ℝ) (hPos : ∀ n, 0 < h n) (hLim : Tendsto h atTop (𝓝 0))
    (res : I → M → ℕ → ℝ)
    (hres_overlap : ∀ i j p n, p ∈ A.chart i → p ∈ A.chart j → res i p n = res j p n)
    (hres_bound : ∀ i p n, p ∈ A.chart i → res i p n ≤ C * ((h n) ^ (2 * r) / (h n) ^ 6)) :
    (∃! g : M → Matrix (Fin 4) (Fin 4) ℝ,
      (∀ i p, p ∈ A.chart i → g p = A.localMetric i p) ∧
      (∀ p, (g p).IsSymm ∧ (g p).det ≤ -(A.detBound ^ 2) ∧ (g p).det < 0)) ∧
    (∃ R : M → ℕ → ℝ,
      (∀ i p n, p ∈ A.chart i → R p n = res i p n) ∧
      (∀ p n, R p n ≤ C * ((h n) ^ (2 * r) / (h n) ^ 6)) ∧
      Tendsto (fun n => C * ((h n) ^ (2 * r) / (h n) ^ 6)) atTop (𝓝 0)) := by
  refine ⟨A.global_lorentzian_metric_gluing, ?_⟩
  let R : M → ℕ → ℝ := fun p n => res (A.cover p).choose p n
  refine ⟨R, ?_, ?_, ?_⟩
  · intro i p n hp
    exact hres_overlap (A.cover p).choose i p n (A.cover p).choose_spec hp
  · intro p n
    exact hres_bound (A.cover p).choose p n (A.cover p).choose_spec
  · have hRaw := raw216_closure_of_r_ge_4 r hr h hPos hLim
    simpa only [mul_zero] using hRaw.const_mul C


/-- A signed residual can satisfy an upper estimate with zero majorant
without even tending to zero. -/
theorem signed_residual_obstruction :
    (∀ _ : ℕ, (-1 : ℝ) ≤ 0) ∧
    ¬ Tendsto (fun _ : ℕ => (-1 : ℝ)) atTop (𝓝 0) := by
  refine ⟨fun _ => by norm_num, fun h => ?_⟩
  have he : (-1 : ℝ) = 0 := tendsto_nhds_unique tendsto_const_nhds h
  norm_num at he

/-- For nonnegative chart readings the same uniform majorant gives
actual convergence at every point, with a unique glued reading. -/
theorem glued_nonnegative_residual_tendsto
    (r : ℕ) (hr : 4 ≤ r) (C : ℝ)
    (h : ℕ → ℝ) (hPos : ∀ n, 0 < h n) (hLim : Tendsto h atTop (𝓝 0))
    (res : I → M → ℕ → ℝ)
    (hag : ∀ i j p n, p ∈ A.chart i → p ∈ A.chart j → res i p n = res j p n)
    (hbd : ∀ i p n, p ∈ A.chart i → res i p n ≤ C * ((h n) ^ (2 * r) / (h n) ^ 6))
    (hnn : ∀ i p n, p ∈ A.chart i → 0 ≤ res i p n) :
    ∃! R : M → ℕ → ℝ,
      (∀ i p n, p ∈ A.chart i → R p n = res i p n) ∧
      (∀ p, Tendsto (R p) atTop (𝓝 0)) := by
  obtain ⟨R, hR, hle, hzero⟩ :=
    (A.curved_lorentzian_atlas_gluing r hr C h hPos hLim res hag hbd).2
  refine ⟨R, ⟨hR, fun p => ?_⟩, ?_⟩
  · obtain ⟨i, hi⟩ := A.cover p
    exact squeeze_zero (fun n => (hR i p n hi).symm ▸ hnn i p n hi) (hle p) hzero
  · rintro S ⟨hS, _⟩
    funext p n
    obtain ⟨i, hi⟩ := A.cover p
    exact (hS i p n hi).trans (hR i p n hi).symm

end CurvedLorentzianAtlas

end D0.GRClosure
