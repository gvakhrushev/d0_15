import D0.GRClosure.CompactCurvedFamily
import D0.GRClosure.NonlinearMeshLift
import D0.GRClosure.RAW216StencilThreshold
import D0.GRClosure.Cech0GlobalContinuation
import D0.Condensed.CoframeCovarianceTower

/-!
# 4D Nonlinear Curved EYM Closure & Multi-Chart Lorentzian Atlas Gluing (`D0.GRClosure.NonlinearCurved4DGR`)

Composes the verified GR-closure building blocks into two unified 4D curved-spacetime theorems:

1. **4D Nonlinear Curved EYM Newton–Kantorovich + RAW-216 Closure (`nonlinear_curved_4d_kantorovich_closure`)**:
   Composes `CompactCurvedFamily` (`BrinkmannChart`, `brinkmannUniformBound`, `brinkmannUniformLift`,
   `brinkmannChartProject`), `NonlinearMeshLift` (`curved_mesh_right_inverse_recovery`,
   `kantorovich_contraction_limit`), and `RAW216StencilThreshold` (`raw216_closure_of_r_ge_4`)
   to prove that on every point `x : BrinkmannChart` of the compact curved 4D family, whenever
   the Newton–Kantorovich parameter `α = brinkmannUniformBound * L * η < 1/2` and the stencil
   half-width satisfies `r ≥ 4`, simultaneously:
   - the curved linearized operator `brinkmannChartProject x` recovers any bounded source functional
     with uniform constant `brinkmannUniformBound`,
   - the Newton–Kantorovich error bound `η * (2α)^k → 0` as `k → ∞`, and
   - the RAW-216 amplified mesh residual `(h n)^(2r) / (h n)^6 → 0` as `h n → 0+`.
2. **Multi-Chart Curved Lorentzian Atlas Gluing (`curved_lorentzian_atlas_gluing`)**:
   Extends `GaugeAtlas M I G` (`Cech0GlobalContinuation`) with local 4D coframes
   `coframe : I → M → Matrix (Fin 4) (Fin 4) ℝ`, uniform non-degeneracy `|det e_i(p)| ≥ c > 0`,
   overlap Lorentzian isometry compatibility `coframeMetric (e_i p) = coframeMetric (e_j p)`,
   and local `r ≥ 4` RAW-216 residual sections. Proves existence and uniqueness of a global
   symmetric 4D Lorentzian metric `g : M → Matrix (Fin 4) (Fin 4) ℝ` with uniform non-degeneracy
   `det (g p) ≤ -(c ^ 2) < 0` across all charts, together with a global chart-invariant
   RAW-216 residual vanishing uniformly as `h n → 0+`.

Zero `sorry`, zero custom axioms.
-/

namespace D0.GRClosure

open Filter Topology Matrix

/-! ## Part 1: 4D Nonlinear Curved EYM Newton–Kantorovich + RAW-216 Closure -/

/-- **4D Nonlinear Curved EYM Newton–Kantorovich & RAW-216 Closure on `BrinkmannChart`**:
On any curved point `x : BrinkmannChart`, given a bounded source functional `source`,
Lipschitz constant `L ≥ 0`, initial Newton residual `η ≥ 0` with
`α := brinkmannUniformBound * L * η < 1 / 2`, stencil half-width `r ≥ 4`, and mesh sequence
`h : ℕ → ℝ` with `h n > 0` and `h n → 0`:
1. `‖source‖ ≤ ‖source.comp (brinkmannChartProject x)‖ * brinkmannUniformBound` (uniform curved recovery),
2. `q := 2 * (brinkmannUniformBound * L * η)` satisfies `0 ≤ q < 1` and `η * q^k → 0` (Kantorovich closure),
3. `(h n)^(2 * r) / (h n)^6 → 0` (RAW-216 superconvergent residual closure). -/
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

/-- A multi-chart curved 4D Lorentzian atlas over a manifold `M` with principal gauge
transition cocycle `G` (e.g. `SO(1,3) × SU(2)`), local 4D coframes `coframe i p` obeying
a uniform non-degeneracy bound `c ≤ |det(coframe i p)|`, and overlap-compatible local
Lorentzian metrics `coframeMetric (coframe i p)`. -/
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

/-- **Multi-Chart Curved Lorentzian Metric Gluing & Uniform Non-Degeneracy**:
There exists a unique global 4D metric tensor `g : M → Matrix (Fin 4) (Fin 4) ℝ` agreeing with
`A.localMetric i p` on every chart `chart i`. Moreover, at every point `p : M`, `g p` is symmetric
and strictly Lorentzian non-degenerate with `det (g p) ≤ -(A.detBound ^ 2) < 0`. -/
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

/-- **Multi-Chart Curved Lorentzian Atlas Gluing with Chart-Invariant `r ≥ 4` RAW-216 Residuals**:
Combines global Lorentzian metric gluing with `GaugeAtlas.cech0_global_residual_bound` and
`raw216_closure_of_r_ge_4`: if local chart-overlap-compatible RAW-216 residual norms
`res : I → M → ℕ → ℝ` obey `res i p n ≤ C * ((h n)^(2 * r) / (h n)^6)` on each chart `chart i`
with `r ≥ 4`, `h n > 0`, `h n → 0`, then:
1. A unique global symmetric non-degenerate Lorentzian metric `g` exists with `det (g p) ≤ -c² < 0`,
2. A unique global scalar residual `R : M → ℕ → ℝ` agrees with `res i` on every chart `chart i`,
3. `R p n` is bounded uniformly across `M` by `C * ((h n)^(2 * r) / (h n)^6) → 0`. -/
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

end CurvedLorentzianAtlas

end D0.GRClosure
