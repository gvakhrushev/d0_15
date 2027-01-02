import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.LinearAlgebra.Matrix.NonsingularInverse
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Comp
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic

/-!
# Full Non-Diagonal 4D Tensor Einstein Equations from Synthetic Entropic Convexity

Closes two major structural limitations of the earlier diagonal/algebraic bridge in
`D0.Condensed.LorentzianGromovSyntheticEinstein`:

1. **Exact $C^2$ Entropic Convexity $\iff$ Midpoint Bounds (`HasDerivAt`)**
   (Mondino–Suhr *JEMS* 2022, Cavalletti–Mondino *CJM* 2024, Braun–Gigli–McCann–Ohanyan–Sämann
   `arXiv:2507.06836`):
   - Proves from genuine calculus (`exists_hasDerivAt_eq_slope`, `monotoneOn_of_hasDerivWithinAt_nonneg`)
     that any $C^2$ Boltzmann–Shannon entropy profile `U : ℝ → ℝ` with `K_- ℓ² ≤ U''(s) ≤ K_+ ℓ²`
     on `[a, b]` obeys the exact two-sided midpoint entropic convexity inequalities
     `(U a + U b)/2 - (K_+ ℓ² / 8)(b - a)² ≤ U((a+b)/2) ≤ (U a + U b)/2 - (K_- ℓ² / 8)(b - a)²`.
   - Proves the **exact differential localization converse**: via Cauchy's Mean Value Theorem
     (`exists_ratio_hasDerivAt_eq_ratio_slope`), two-sided midpoint entropic bounds on all small
     intervals `[s₀ - h, s₀ + h]` force the exact second-derivative bound `K_- ℓ² ≤ U''(s₀) ≤ K_+ ℓ²`.
2. **Open Timelike Cone Polarization for Arbitrary Non-Diagonal 4D Lorentzian Metrics**:
   - Proves that if two symmetric 4×4 matrices `A, B` agree as quadratic forms on the open
     timelike cone `{v : ℝ⁴ | vᵀ g v > 0}` of ANY symmetric 4×4 metric `g` admitting a single
     timelike vector `e₀`, then `A = B` identically across all 16 entries (spacelike and null
     directions included).
3. **Full 10-Component Non-Diagonal 4D Tensor Einstein Equations with Matter and `Λ`**:
   - Combines open timelike cone polarization with exact 4D matrix trace inversion (`tr(g⁻¹ g) = 4`)
     to prove that synthetic two-sided timelike Ricci pinning
     `∀ v, vᵀ g v > 0 → vᵀ Ric v = Λ (vᵀ g v) + κ (vᵀ T v - (1/2) tr(g⁻¹ T) (vᵀ g v))`
     is **strictly equivalent** to the full non-diagonal 4D Einstein field equations
     `Ric - (1/2) R g + Λ g = κ T` with exact trace `R = tr(g⁻¹ Ric) = 4 Λ - κ tr(g⁻¹ T)`.
4. **Finite KL Divergence / Gibbs Inequality Bridge to `KLEarlyReceiptRigidity`**:
   - Proves `klDiv p q ≥ 0` and `klDiv p q = 0 ↔ p = q` for strictly positive finite probability
     distributions from `Real.log_le_sub_one_of_pos`.

Epistemic scope: `GR_closed=false`. Constructing the infinite-dimensional $p$-Wasserstein
timelike optimal transport geodesic on general Lorentzian metric measure spaces remains outside
this finite/analytic Lean module.
-/

namespace D0.Condensed.LorentzianSyntheticEinsteinTensor

open Matrix Filter Topology Set

/-! ## Part 1: Exact $C^2$ Entropic Convexity $\iff$ Midpoint Bounds (`HasDerivAt`) -/

/-- **Forward $C^2$ Midpoint Entropic Upper Bound**:
    If `f` is twice differentiable on `[a, b]` with `c ≤ f''(s)` everywhere on `[a, b]`,
    then `f((a + b)/2) ≤ (f a + f b)/2 - (c / 8) * (b - a)²`. -/
theorem midpoint_le_of_second_deriv_ge {f f' f'' : ℝ → ℝ} {a b c : ℝ} (hab : a ≤ b)
    (hf : ∀ s ∈ Icc a b, HasDerivAt f (f' s) s)
    (hf' : ∀ s ∈ Icc a b, HasDerivAt f' (f'' s) s)
    (hc : ∀ s ∈ Icc a b, c ≤ f'' s) :
    f ((a + b) / 2) ≤ (f a + f b) / 2 - (c / 8) * (b - a) ^ 2 := by
  by_cases heq : a = b
  · subst heq
    have h1 : (a + a) / 2 = a := by ring
    rw [h1]
    linarith
  have hlt : a < b := lt_of_le_of_ne hab heq
  let g : ℝ → ℝ := fun s => f s - (c / 2) * s ^ 2
  let g' : ℝ → ℝ := fun s => f' s - c * s
  let g'' : ℝ → ℝ := fun s => f'' s - c
  have hg : ∀ s ∈ Icc a b, HasDerivAt g (g' s) s := by
    intro s hs
    have hsq : HasDerivAt (fun x : ℝ => (c / 2) * x ^ 2) (c * s) s := by
      have h1 : HasDerivAt (fun x : ℝ => x ^ 2) (2 * s) s := by
        simpa using hasDerivAt_pow 2 s
      convert h1.const_mul (c / 2) using 1
      ring
    exact (hf s hs).sub hsq
  have hg' : ∀ s ∈ Icc a b, HasDerivAt g' (g'' s) s := by
    intro s hs
    have hlin : HasDerivAt (fun x : ℝ => c * x) c s := by
      simpa using (hasDerivAt_id s).const_mul c
    exact (hf' s hs).sub hlin
  have hmono_g' : MonotoneOn g' (Icc a b) := by
    apply monotoneOn_of_hasDerivWithinAt_nonneg (convex_Icc a b)
    · intro s hs
      exact (hg' s hs).continuousAt.continuousWithinAt
    · intro s hs
      have hs' : s ∈ Icc a b := interior_subset hs
      exact (hg' s hs').hasDerivWithinAt
    · intro s hs
      have hs' : s ∈ Icc a b := interior_subset hs
      dsimp only [g'']
      linarith [hc s hs']
  let m : ℝ := (a + b) / 2
  have ham : a < m := by dsimp only [m]; linarith
  have hmb : m < b := by dsimp only [m]; linarith
  have hcont_am : ContinuousOn g (Icc a m) := fun s hs =>
    (hg s ⟨hs.1, le_trans hs.2 (le_of_lt hmb)⟩).continuousAt.continuousWithinAt
  have hcont_mb : ContinuousOn g (Icc m b) := fun s hs =>
    (hg s ⟨le_trans (le_of_lt ham) hs.1, hs.2⟩).continuousAt.continuousWithinAt
  obtain ⟨c₁, hc₁_mem, hc₁_eq⟩ := exists_hasDerivAt_eq_slope g g' ham hcont_am
    (fun s hs => hg s ⟨le_of_lt hs.1, le_trans (le_of_lt hs.2) (le_of_lt hmb)⟩)
  obtain ⟨c₂, hc₂_mem, hc₂_eq⟩ := exists_hasDerivAt_eq_slope g g' hmb hcont_mb
    (fun s hs => hg s ⟨le_trans (le_of_lt ham) (le_of_lt hs.1), le_of_lt hs.2⟩)
  have hc₁_le_c₂ : c₁ ≤ c₂ := le_of_lt (lt_trans hc₁_mem.2 hc₂_mem.1)
  have hc₁_in : c₁ ∈ Icc a b := ⟨le_of_lt hc₁_mem.1, le_of_lt (lt_trans hc₁_mem.2 hmb)⟩
  have hc₂_in : c₂ ∈ Icc a b := ⟨le_of_lt (lt_trans ham hc₂_mem.1), le_of_lt hc₂_mem.2⟩
  have hslope : (g m - g a) / (m - a) ≤ (g b - g m) / (b - m) := by
    rw [← hc₁_eq, ← hc₂_eq]
    exact hmono_g' hc₁_in hc₂_in hc₁_le_c₂
  have hden : m - a = (b - a) / 2 ∧ b - m = (b - a) / 2 := by
    dsimp only [m]; constructor <;> ring
  have hden_pos : 0 < (b - a) / 2 := by linarith
  rw [hden.1, hden.2, div_le_div_iff_of_pos_right hden_pos] at hslope
  dsimp only [g, m] at hslope
  nlinarith

/-- **Forward $C^2$ Midpoint Entropic Lower Bound**:
    If `f` is twice differentiable on `[a, b]` with `f''(s) ≤ C` everywhere on `[a, b]`,
    then `(f a + f b)/2 - (C / 8) * (b - a)² ≤ f((a + b)/2)`. -/
theorem midpoint_ge_of_second_deriv_le {f f' f'' : ℝ → ℝ} {a b C : ℝ} (hab : a ≤ b)
    (hf : ∀ s ∈ Icc a b, HasDerivAt f (f' s) s)
    (hf' : ∀ s ∈ Icc a b, HasDerivAt f' (f'' s) s)
    (hC : ∀ s ∈ Icc a b, f'' s ≤ C) :
    (f a + f b) / 2 - (C / 8) * (b - a) ^ 2 ≤ f ((a + b) / 2) := by
  have h := midpoint_le_of_second_deriv_ge (f := fun s => -f s) (f' := fun s => -f' s)
    (f'' := fun s => -f'' s) (c := -C) hab
    (fun s hs => (hf s hs).neg)
    (fun s hs => (hf' s hs).neg)
    (fun s hs => by linarith [hC s hs])
  linarith

/-- **Symmetric Second-Difference Limit Theorem**:
    If `f` is differentiable on `[s₀ - δ, s₀ + δ]` (`δ > 0`) and `f'` has derivative `f'' s₀`
    at `s₀`, then `(f(s₀ + h) - 2 f(s₀) + f(s₀ - h)) / h² → f''(s₀)` as `h → 0⁺`. -/
theorem tendsto_symm_second_diff {f f' : ℝ → ℝ} {s₀ d₂ δ : ℝ} (hδ : 0 < δ)
    (hf : ∀ s ∈ Icc (s₀ - δ) (s₀ + δ), HasDerivAt f (f' s) s)
    (hf'₀ : HasDerivAt f' d₂ s₀) :
    Tendsto (fun h : ℝ => (f (s₀ + h) - 2 * f s₀ + f (s₀ - h)) / h ^ 2)
      (nhdsWithin 0 (Ioi 0)) (nhds d₂) := by
  -- Use Cauchy's MVT on `[0, h]` for `φ(t) = f(s₀ + t) - 2 f(s₀) + f(s₀ - t)` and `ψ(t) = t²`.
  have hlim_symm : Tendsto (fun t : ℝ => (f' (s₀ + t) - f' (s₀ - t)) / (2 * t))
      (nhdsWithin 0 (Ioi 0)) (nhds d₂) := by
    have h1 : Tendsto (fun t : ℝ => (f' (s₀ + t) - f' s₀) / t)
        (nhdsWithin 0 (Ioi 0)) (nhds d₂) := by
      have hd := hf'₀.tendsto_slope_zero_right
      simpa [smul_eq_mul, div_eq_inv_mul] using hd
    have h2 : Tendsto (fun t : ℝ => (f' s₀ - f' (s₀ - t)) / t)
        (nhdsWithin 0 (Ioi 0)) (nhds d₂) := by
      have hd := hf'₀.tendsto_slope_zero_left
      have hneg : Tendsto (fun t : ℝ => -t) (nhdsWithin 0 (Ioi 0)) (nhdsWithin 0 (Iio 0)) := by
        rw [tendsto_nhdsWithin_iff]
        constructor
        · simpa using (continuous_neg.tendsto (0 : ℝ)).mono_left nhdsWithin_le_nhds
        · filter_upwards [self_mem_nhdsWithin] with t ht
          exact Set.mem_Iio.mpr (neg_lt_zero.mpr (Set.mem_Ioi.mp ht))
      have hsub := hd.comp hneg
      refine hsub.congr' ?_
      filter_upwards [self_mem_nhdsWithin] with t ht
      have ht0 : t ≠ 0 := ne_of_gt (Set.mem_Ioi.mp ht)
      dsimp only [Function.comp_apply]
      rw [smul_eq_mul]
      have harg : s₀ + -t = s₀ - t := by ring
      rw [harg]
      field_simp [ht0]
      ring
    have havg : Tendsto (fun t : ℝ =>
        ((f' (s₀ + t) - f' s₀) / t + (f' s₀ - f' (s₀ - t)) / t) / 2)
        (nhdsWithin 0 (Ioi 0)) (nhds ((d₂ + d₂) / 2)) :=
      (h1.add h2).div_const 2
    rw [show (d₂ + d₂) / 2 = d₂ by ring] at havg
    refine havg.congr' ?_
    filter_upwards [self_mem_nhdsWithin] with t ht
    have ht0 : t ≠ 0 := ne_of_gt ht
    field_simp [ht0]
    ring
  rw [Metric.tendsto_nhdsWithin_nhds] at hlim_symm ⊢
  intro ε hε
  obtain ⟨η, hη_pos, hη⟩ := hlim_symm ε hε
  refine ⟨min δ η, lt_min hδ hη_pos, fun h hh_pos hh_dist => ?_⟩
  have hh_lt_δ : h < δ := by
    have h1 : |h| < min δ η := by simpa [Real.dist_eq] using hh_dist
    exact lt_of_le_of_lt (le_abs_self h) (lt_of_lt_of_le h1 (min_le_left _ _))
  have hh_lt_η : h < η := by
    have h1 : |h| < min δ η := by simpa [Real.dist_eq] using hh_dist
    exact lt_of_le_of_lt (le_abs_self h) (lt_of_lt_of_le h1 (min_le_right _ _))
  let φ : ℝ → ℝ := fun t => f (s₀ + t) - 2 * f s₀ + f (s₀ - t)
  let φ' : ℝ → ℝ := fun t => f' (s₀ + t) - f' (s₀ - t)
  let ψ : ℝ → ℝ := fun t => t ^ 2
  let ψ' : ℝ → ℝ := fun t => 2 * t
  have hφ_deriv : ∀ t ∈ Icc 0 h, HasDerivAt φ (φ' t) t := by
    intro t ht
    have hplus : HasDerivAt (fun x : ℝ => f (s₀ + x)) (f' (s₀ + t)) t := by
      have hlin : HasDerivAt (fun x : ℝ => s₀ + x) 1 t := by
        simpa using (hasDerivAt_id t).const_add s₀
      have hin : s₀ + t ∈ Icc (s₀ - δ) (s₀ + δ) := ⟨by linarith [ht.1], by linarith [ht.2]⟩
      simpa using (hf (s₀ + t) hin).comp t hlin
    have hminus : HasDerivAt (fun x : ℝ => f (s₀ - x)) (-f' (s₀ - t)) t := by
      have hlin : HasDerivAt (fun x : ℝ => s₀ - x) (-1) t := by
        simpa using (hasDerivAt_id t).const_sub s₀
      have hin : s₀ - t ∈ Icc (s₀ - δ) (s₀ + δ) := ⟨by linarith [ht.2], by linarith [ht.1]⟩
      simpa using (hf (s₀ - t) hin).comp t hlin
    have hcomb := (hplus.sub_const (2 * f s₀)).add hminus
    convert hcomb using 1
  have hψ_deriv : ∀ t ∈ Icc 0 h, HasDerivAt ψ (ψ' t) t := by
    intro t _
    simpa [ψ, ψ'] using hasDerivAt_pow 2 t
  obtain ⟨ξ, hξ_mem, hξ_eq⟩ := exists_ratio_hasDerivAt_eq_ratio_slope φ φ' hh_pos
    (fun t ht => (hφ_deriv t ht).continuousAt.continuousWithinAt)
    (fun t ht => hφ_deriv t ⟨le_of_lt ht.1, le_of_lt ht.2⟩)
    ψ ψ'
    (fun t ht => (hψ_deriv t ht).continuousAt.continuousWithinAt)
    (fun t ht => hψ_deriv t ⟨le_of_lt ht.1, le_of_lt ht.2⟩)
  have hφ0 : φ 0 = 0 := by dsimp only [φ]; simp; ring
  have hψ0 : ψ 0 = 0 := by dsimp only [ψ]; ring
  have hξ_pos : 0 < ξ := hξ_mem.1
  have hξ_ne : 2 * ξ ≠ 0 := ne_of_gt (by linarith)
  have hh2_ne : h ^ 2 ≠ 0 := ne_of_gt (pow_pos hh_pos 2)
  have hratio : φ h / h ^ 2 = φ' ξ / (2 * ξ) := by
    rw [hφ0, hψ0, sub_zero, sub_zero] at hξ_eq
    dsimp only [ψ, ψ'] at hξ_eq
    rw [div_eq_div_iff hh2_ne hξ_ne]
    linarith
  rw [show (f (s₀ + h) - 2 * f s₀ + f (s₀ - h)) / h ^ 2 = φ h / h ^ 2 by rfl, hratio]
  have hξ_dist : dist ξ 0 < η := by
    rw [Real.dist_eq, sub_zero, abs_of_pos hξ_pos]
    exact lt_trans hξ_mem.2 hh_lt_η
  exact hη hξ_pos hξ_dist

/-- **Differential Localization Converse (Two-Sided Midpoint Entropic Bounds $\implies$ Exact Ricci Bound)**:
    If a $C^2$ entropy profile `U` along a timelike geodesic of proper length `ℓ > 0` satisfies
    the two-sided midpoint convexity bounds with `(K_low, K_high)` on all small symmetric intervals
    `[s₀ - h, s₀ + h]`, then `K_low * ℓ² ≤ U''(s₀) ≤ K_high * ℓ²`. In particular,
    `K_low = K_high = Λ` forces `U''(s₀) = Λ * ℓ²`. -/
theorem second_deriv_bounds_of_midpoint_entropic_bounds
    {U U' : ℝ → ℝ} {s₀ U''₀ K_low K_high ℓ δ : ℝ} (hδ : 0 < δ)
    (hU : ∀ s ∈ Icc (s₀ - δ) (s₀ + δ), HasDerivAt U (U' s) s)
    (hU'₀ : HasDerivAt U' U''₀ s₀)
    (hlow : ∀ h : ℝ, 0 < h → h ≤ δ →
      U s₀ ≤ (U (s₀ - h) + U (s₀ + h)) / 2 - (K_low * ℓ ^ 2 / 8) * (2 * h) ^ 2)
    (hhigh : ∀ h : ℝ, 0 < h → h ≤ δ →
      (U (s₀ - h) + U (s₀ + h)) / 2 - (K_high * ℓ ^ 2 / 8) * (2 * h) ^ 2 ≤ U s₀) :
    K_low * ℓ ^ 2 ≤ U''₀ ∧ U''₀ ≤ K_high * ℓ ^ 2 := by
  have htend := tendsto_symm_second_diff hδ hU hU'₀
  have hmem : Ioo (0 : ℝ) δ ∈ nhdsWithin (0 : ℝ) (Ioi 0) :=
    Ioo_mem_nhdsGT hδ
  constructor
  · apply ge_of_tendsto htend
    filter_upwards [hmem] with h hh
    have h1 := hlow h hh.1 (le_of_lt hh.2)
    have hh2 : 0 < h ^ 2 := pow_pos hh.1 2
    rw [le_div_iff₀ hh2]
    nlinarith
  · apply le_of_tendsto htend
    filter_upwards [hmem] with h hh
    have h1 := hhigh h hh.1 (le_of_lt hh.2)
    have hh2 : 0 < h ^ 2 := pow_pos hh.1 2
    rw [div_le_iff₀ hh2]
    nlinarith

/-! ## Part 2: Open Timelike Cone Polarization for Non-Diagonal 4D Lorentzian Metrics -/

/-- Quadratic form `vᵀ A v` associated with a 4×4 real matrix `A`. -/
def quadForm (A : Matrix (Fin 4) (Fin 4) ℝ) (v : Fin 4 → ℝ) : ℝ :=
  dotProduct v (A.mulVec v)

/-- Symmetric bilinear expansion `Q_A(e₀ + t w) = Q_A(e₀) + 2 t ⟨e₀, A w⟩ + t² Q_A(w)`. -/
lemma quadForm_add_smul {A : Matrix (Fin 4) (Fin 4) ℝ} (hA : A.IsSymm)
    (e₀ w : Fin 4 → ℝ) (t : ℝ) :
    quadForm A (e₀ + t • w) =
      quadForm A e₀ + 2 * t * dotProduct e₀ (A.mulVec w) + t ^ 2 * quadForm A w := by
  have hsymm : dotProduct w (A.mulVec e₀) = dotProduct e₀ (A.mulVec w) := by
    rw [dotProduct_mulVec, ← Matrix.mulVec_transpose, hA.eq, dotProduct_comm]
  unfold quadForm
  rw [Matrix.mulVec_add, Matrix.mulVec_smul, add_dotProduct, dotProduct_add, dotProduct_add,
    smul_dotProduct, smul_dotProduct, dotProduct_smul, dotProduct_smul]
  simp only [smul_eq_mul]
  rw [hsymm]
  ring

/-- A quadratic polynomial vanishing on `(-δ, δ)` (`δ > 0`) has identically zero coefficients. -/
lemma quad_poly_eq_zero_of_ball {a₀ a₁ a₂ δ : ℝ} (hδ : 0 < δ)
    (h : ∀ t : ℝ, |t| < δ → a₀ + a₁ * t + a₂ * t ^ 2 = 0) :
    a₀ = 0 ∧ a₁ = 0 ∧ a₂ = 0 := by
  have h0 : a₀ = 0 := by
    have := h 0 (by simpa using hδ)
    linarith
  have hp : a₀ + a₁ * (δ / 2) + a₂ * (δ / 2) ^ 2 = 0 := by
    apply h (δ / 2)
    rw [abs_of_pos (by linarith)]
    linarith
  have hm : a₀ + a₁ * (-(δ / 2)) + a₂ * (-(δ / 2)) ^ 2 = 0 := by
    apply h (-(δ / 2))
    rw [abs_neg, abs_of_pos (by linarith)]
    linarith
  have hδ2_pos : 0 < (δ / 2) ^ 2 := pow_pos (by linarith) 2
  have ha2 : a₂ = 0 := by nlinarith
  have ha1 : a₁ = 0 := by nlinarith
  exact ⟨h0, ha1, ha2⟩

/-- **Open Timelike Cone Polarization Theorem**:
    Let `g, A, B` be arbitrary (possibly non-diagonal) symmetric 4×4 real matrices, where `g`
    admits at least one timelike vector `e₀` (`e₀ᵀ g e₀ > 0`). If `vᵀ A v = vᵀ B v` for every
    timelike vector `v` (`vᵀ g v > 0`), then `A = B` identically across all 16 entries. -/
theorem symm_matrix_eq_of_timelike_cone_eq
    {g A B : Matrix (Fin 4) (Fin 4) ℝ}
    (hg : g.IsSymm) (hA : A.IsSymm) (hB : B.IsSymm)
    (e₀ : Fin 4 → ℝ) (he₀ : 0 < quadForm g e₀)
    (hcone : ∀ v : Fin 4 → ℝ, 0 < quadForm g v → quadForm A v = quadForm B v) :
    A = B := by
  let D : Matrix (Fin 4) (Fin 4) ℝ := A - B
  have hD_symm : D.IsSymm := hA.sub hB
  have hD_cone : ∀ v : Fin 4 → ℝ, 0 < quadForm g v → quadForm D v = 0 := by
    intro v hv
    have heq := hcone v hv
    unfold quadForm D
    rw [Matrix.sub_mulVec, dotProduct_sub]
    unfold quadForm at heq
    linarith
  -- Step 1: `Q_D(w) = 0` for ALL `w : ℝ⁴` (timelike, null, and spacelike alike).
  have hD_all : ∀ w : Fin 4 → ℝ, quadForm D w = 0 := by
    intro w
    have hcont : Continuous (fun t : ℝ => quadForm g (e₀ + t • w)) := by
      have hexp : (fun t : ℝ => quadForm g (e₀ + t • w)) =
          fun t : ℝ => quadForm g e₀ + 2 * t * dotProduct e₀ (g.mulVec w) + t ^ 2 * quadForm g w :=
        funext (quadForm_add_smul hg e₀ w)
      rw [hexp]
      fun_prop
    have h0_val : quadForm g (e₀ + (0 : ℝ) • w) = quadForm g e₀ := by simp
    have hopen : IsOpen {t : ℝ | 0 < quadForm g (e₀ + t • w)} :=
      isOpen_lt continuous_const hcont
    have h0_mem : (0 : ℝ) ∈ {t : ℝ | 0 < quadForm g (e₀ + t • w)} := by
      simpa [h0_val] using he₀
    obtain ⟨δ, hδ_pos, hδ_sub⟩ := Metric.isOpen_iff.mp hopen 0 h0_mem
    have hvan : ∀ t : ℝ, |t| < δ →
        quadForm D e₀ + (2 * dotProduct e₀ (D.mulVec w)) * t + quadForm D w * t ^ 2 = 0 := by
      intro t ht
      have ht_mem : t ∈ Metric.ball (0 : ℝ) δ := by
        simpa [Metric.mem_ball, Real.dist_eq] using ht
      have hgt : 0 < quadForm g (e₀ + t • w) := hδ_sub ht_mem
      have hdt := hD_cone (e₀ + t • w) hgt
      rw [quadForm_add_smul hD_symm e₀ w t] at hdt
      linarith
    exact (quad_poly_eq_zero_of_ball hδ_pos hvan).2.2
  -- Step 2: Polarize `Q_D = 0` on standard basis vectors `Pi.single i 1` to get `D i j = 0`.
  have hD_zero : D = 0 := by
    ext i j
    have hbi : quadForm D (Pi.single i (1 : ℝ)) = D i i := by
      unfold quadForm
      simp [Matrix.mulVec_single]
    have hbj : quadForm D (Pi.single j (1 : ℝ)) = D j j := by
      unfold quadForm
      simp [Matrix.mulVec_single]
    have hbij : quadForm D (Pi.single i (1 : ℝ) + Pi.single j (1 : ℝ)) =
        D i i + D i j + D j i + D j j := by
      have h1 := quadForm_add_smul hD_symm (Pi.single i (1 : ℝ)) (Pi.single j (1 : ℝ)) 1
      simp only [one_smul, one_pow, one_mul, mul_one] at h1
      have hcross : dotProduct (Pi.single i (1 : ℝ)) (D.mulVec (Pi.single j (1 : ℝ))) = D i j := by
        simp [Matrix.mulVec_single]
      have hsym : D j i = D i j := by
        have := congrFun (congrFun hD_symm.eq i) j
        simpa [Matrix.transpose_apply] using this
      rw [hbi, hbj, hcross] at h1
      linarith
    have h0i := hD_all (Pi.single i 1)
    have h0j := hD_all (Pi.single j 1)
    have h0ij := hD_all (Pi.single i 1 + Pi.single j 1)
    have hsym : D j i = D i j := by
      have := congrFun (congrFun hD_symm.eq i) j
      simpa [Matrix.transpose_apply] using this
    rw [hbi] at h0i
    rw [hbj] at h0j
    rw [hbij, hsym] at h0ij
    simp only [Matrix.zero_apply]
    linarith
  exact sub_eq_zero.mp hD_zero

/-! ## Part 3: Full Non-Diagonal 4D Tensor Einstein Equations with Matter & `Λ` -/

/-- **Full Non-Diagonal 4D Tensor Einstein Equivalence from Synthetic Timelike Ricci Pinning**:
    Let `g` be ANY non-diagonal invertible symmetric 4×4 Lorentzian metric (`g⁻¹ * g = 1`,
    admitting a timelike vector `e₀` with `e₀ᵀ g e₀ > 0`), and let `Ric, T` be arbitrary
    symmetric 4×4 tensors. Then synthetic two-sided timelike Ricci pinning on the open timelike
    cone:
      `∀ v, vᵀ g v > 0 → vᵀ Ric v = Λ (vᵀ g v) + κ (vᵀ T v - (1/2) tr(g⁻¹ T) (vᵀ g v))`
    is **strictly equivalent** to the full 10-component 4D Einstein field equations
      `Ric - (1/2) R g + Λ g = κ T`
    with exact scalar curvature `R = tr(g⁻¹ Ric) = 4 Λ - κ tr(g⁻¹ T)`. -/
theorem timelike_synthetic_ricci_iff_full_4d_einstein_tensor
    {g g_inv Ric T : Matrix (Fin 4) (Fin 4) ℝ}
    (hg : g.IsSymm) (hRic : Ric.IsSymm) (hT : T.IsSymm)
    (hinv : g_inv * g = 1)
    (e₀ : Fin 4 → ℝ) (he₀ : 0 < quadForm g e₀)
    (Λ κ : ℝ) :
    (∀ v : Fin 4 → ℝ, 0 < quadForm g v →
      quadForm Ric v =
        Λ * quadForm g v + κ * (quadForm T v - (1 / 2 : ℝ) * Matrix.trace (g_inv * T) * quadForm g v)) ↔
    (Ric - ((1 / 2 : ℝ) * Matrix.trace (g_inv * Ric)) • g + Λ • g = κ • T ∧
      Matrix.trace (g_inv * Ric) = 4 * Λ - κ * Matrix.trace (g_inv * T)) := by
  have htr_id : Matrix.trace (g_inv * g) = (4 : ℝ) := by
    rw [hinv, Matrix.trace_one, Fintype.card_fin]
    norm_num
  constructor
  · intro hcone
    let RHS : Matrix (Fin 4) (Fin 4) ℝ :=
      (Λ - (1 / 2 : ℝ) * κ * Matrix.trace (g_inv * T)) • g + κ • T
    have hRHS_symm : RHS.IsSymm := (hg.smul _).add (hT.smul _)
    have hRic_eq : Ric = RHS := by
      apply symm_matrix_eq_of_timelike_cone_eq hg hRic hRHS_symm e₀ he₀
      intro v hv
      have h1 := hcone v hv
      rw [h1]
      unfold quadForm RHS
      rw [Matrix.add_mulVec, Matrix.smul_mulVec, Matrix.smul_mulVec,
        dotProduct_add, dotProduct_smul, dotProduct_smul]
      simp only [smul_eq_mul]
      ring
    have hR : Matrix.trace (g_inv * Ric) = 4 * Λ - κ * Matrix.trace (g_inv * T) := by
      rw [hRic_eq]
      dsimp only [RHS]
      rw [Matrix.mul_add, Matrix.mul_smul, Matrix.mul_smul,
        Matrix.trace_add, Matrix.trace_smul, Matrix.trace_smul, htr_id]
      simp only [smul_eq_mul]
      ring
    refine ⟨?_, hR⟩
    rw [hR, hRic_eq]
    dsimp only [RHS]
    ext i j
    simp only [Matrix.sub_apply, Matrix.add_apply, Matrix.smul_apply, smul_eq_mul]
    ring
  · rintro ⟨heinst, hR⟩ v hv
    have hRic_eq : Ric =
        (Λ - (1 / 2 : ℝ) * κ * Matrix.trace (g_inv * T)) • g + κ • T := by
      ext i j
      have hij := congrFun (congrFun heinst i) j
      simp only [Matrix.sub_apply, Matrix.add_apply, Matrix.smul_apply, smul_eq_mul] at hij ⊢
      rw [hR] at hij
      linarith
    rw [hRic_eq]
    unfold quadForm
    rw [Matrix.add_mulVec, Matrix.smul_mulVec, Matrix.smul_mulVec,
      dotProduct_add, dotProduct_smul, dotProduct_smul]
    simp only [smul_eq_mul]
    ring

/-! ## Part 4: Finite KL Divergence / Gibbs Inequality Bridge to `KLEarlyReceiptRigidity` -/

/-- Finite Kullback–Leibler divergence `D_KL(p ‖ q) = ∑_i p_i log(p_i / q_i)`. -/
noncomputable def klDiv {n : ℕ} (p q : Fin n → ℝ) : ℝ :=
  ∑ i : Fin n, p i * Real.log (p i / q i)

/-- **Gibbs Inequality & Exact Zero Characterization**:
    For strictly positive finite probability distributions `p, q` (`∑ p = ∑ q = 1`),
    `D_KL(p ‖ q) ≥ 0` and `D_KL(p ‖ q) = 0 ↔ p = q`. -/
theorem klDiv_nonneg_and_eq_zero_iff {n : ℕ} {p q : Fin n → ℝ}
    (hp : ∀ i, 0 < p i) (hq : ∀ i, 0 < q i)
    (hsum_p : ∑ i : Fin n, p i = 1) (hsum_q : ∑ i : Fin n, q i = 1) :
    0 ≤ klDiv p q ∧ (klDiv p q = 0 ↔ p = q) := by
  have hterm : ∀ i : Fin n, p i - q i ≤ p i * Real.log (p i / q i) := by
    intro i
    have hratio : 0 < q i / p i := div_pos (hq i) (hp i)
    have hlog := Real.log_le_sub_one_of_pos hratio
    have hinv : Real.log (q i / p i) = -Real.log (p i / q i) := by
      rw [Real.log_div (ne_of_gt (hq i)) (ne_of_gt (hp i)),
        Real.log_div (ne_of_gt (hp i)) (ne_of_gt (hq i))]
      ring
    rw [hinv] at hlog
    have hmul := mul_le_mul_of_nonneg_left hlog (le_of_lt (hp i))
    have hsimp : p i * (q i / p i - 1) = q i - p i := by
      field_simp [ne_of_gt (hp i)]
    linarith
  have hnn : 0 ≤ klDiv p q := by
    unfold klDiv
    have hsum := Finset.sum_le_sum (s := Finset.univ) fun i _ => hterm i
    rw [Finset.sum_sub_distrib, hsum_p, hsum_q, sub_self] at hsum
    exact hsum
  refine ⟨hnn, ⟨fun h0 => ?_, fun heq => ?_⟩⟩
  · -- `klDiv p q = 0 → p = q`: every nonnegative residual `p i * log(p i / q i) - (p i - q i)` vanishes.
    have hres_sum : ∑ i : Fin n, (p i * Real.log (p i / q i) - (p i - q i)) = 0 := by
      rw [Finset.sum_sub_distrib, Finset.sum_sub_distrib, hsum_p, hsum_q, sub_self, sub_zero]
      exact h0
    have hres_nn : ∀ i ∈ Finset.univ, 0 ≤ p i * Real.log (p i / q i) - (p i - q i) :=
      fun i _ => sub_nonneg.mpr (hterm i)
    ext i
    have hi := (Finset.sum_eq_zero_iff_of_nonneg hres_nn).mp hres_sum i (Finset.mem_univ i)
    have hlog_eq : Real.log (q i / p i) = q i / p i - 1 := by
      have hinv : Real.log (p i / q i) = -Real.log (q i / p i) := by
        rw [Real.log_div (ne_of_gt (hp i)) (ne_of_gt (hq i)),
          Real.log_div (ne_of_gt (hq i)) (ne_of_gt (hp i))]
        ring
      rw [hinv] at hi
      have hmul_eq : p i * (-Real.log (q i / p i)) = p i - q i := by linarith
      have hdiv : -Real.log (q i / p i) = 1 - q i / p i := by
        apply mul_left_cancel₀ (ne_of_gt (hp i))
        rw [hmul_eq]
        field_simp [ne_of_gt (hp i)]
      linarith
    have hratio1 : q i / p i = 1 := by
      by_contra hne
      have hstrict := Real.log_lt_sub_one_of_pos (div_pos (hq i) (hp i)) hne
      linarith
    exact ((div_eq_one_iff_eq (ne_of_gt (hp i))).mp hratio1).symm
  · subst heq
    unfold klDiv
    refine Finset.sum_eq_zero fun i _ => ?_
    rw [div_self (ne_of_gt (hp i)), Real.log_one, mul_zero]

end D0.Condensed.LorentzianSyntheticEinsteinTensor
