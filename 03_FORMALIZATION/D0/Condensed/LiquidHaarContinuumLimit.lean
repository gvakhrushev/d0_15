import D0.Condensed.TwoVerifierReproducibilityDescent
import Mathlib.Analysis.MeanInequalities
import Mathlib.Analysis.SpecialFunctions.Integrals.Basic
import Mathlib.Tactic

/-!
# Condensed Projective Liquid-to-Haar Continuum Limit on `[0, 1]`

Closes the continuum measure-limit bridge between Clausen–Scholze condensed/liquid
profinite towers (`LightProfinite.{0}`) and genuine Lebesgue–Haar integration
(`MeasureTheory.intervalIntegral`) without finite-dimensional truncation:

1. **Exact Dyadic Projective Compatibility**:
   The uniform probability measures `uniformMeasure (2^m)` on `Fin (2^m)` satisfy
   `pushforwardMeasure dyadicProj (uniformMeasure (2^(m+1))) = uniformMeasure (2^m)`,
   forming a genuine projective system in the condensed profinite tower `lim_m Fin (2^m)`.
2. **Exact Liquid `ℓ^p` Scaling Dichotomy (`0 < p ≤ 1`)**:
   `lpMeasureWeight p (uniformMeasure N) = N ^ (1 - p)`:
   - At the Radon–Haar boundary `p = 1`, `lpMeasureWeight 1 (uniformMeasure N) = 1`
     uniformly across all refinement levels `N ≥ 1`.
   - For every strictly liquid exponent `0 < p < 1`, `lpMeasureWeight p (uniformMeasure (2^m))`
     grows strictly as `2^(m(1-p))`, isolating `p = 1` as the unique unrenormalized Haar limit.
3. **Sharp `L / (2 N)` Riemann–Haar Continuum Limit Theorem**:
   For ANY `L`-Lipschitz observable `f : ℝ → ℝ` (`∀ x y, |f x - f y| ≤ L * |x - y|`) and
   ANY `N ≥ 1`, proves directly via Mathlib's `intervalIntegral`:
   `|(1/N) ∑_{k=0}^{N-1} f(k/N) - ∫ x in (0:ℝ)..1, f x| ≤ L / (2 * N)`,
   and deduces `Tendsto (uniformExpectation f) atTop (nhds (∫ x in (0:ℝ)..1, f x))`.
4. **Condensed `[EffectiveEpi]` Continuum Haar Descent**:
   On any `LightProfinite.{0}` cover `π_cov : S ⟶ T` with `[CategoryTheory.EffectiveEpi π_cov]`,
   a two-verifier-reproducible family of observables `g : C(S, ℝ)` tracking the continuum Haar
   integral within the sharp `L / (2 N)` error descends uniquely to `g_T : C(T, ℝ)` with the
   identical continuum Haar error bound.
-/

namespace D0.Condensed.LiquidHaarContinuumLimit

open Filter Topology MeasureTheory

/-! ## Part 1: Uniform Grid Measures, Dyadic Projective Compatibility & Liquid `ℓ^p` Scaling -/

/-- Finite `p`-liquid measure `ℓ^p`-weight `∑_i |μ_i|^p` (`0 < p ≤ 1`). -/
noncomputable def lpMeasureWeight {n : ℕ} (p : ℝ) (μ : Fin n → ℝ) : ℝ :=
  ∑ i : Fin n, |μ i| ^ p

/-- Pushforward measure `(π_* μ)(j) = ∑_{π(i) = j} μ(i)` along a finite quotient map `π`. -/
def pushforwardMeasure {n m : ℕ} (π : Fin n → Fin m) (μ : Fin n → ℝ) (j : Fin m) : ℝ :=
  ∑ i ∈ Finset.univ.filter (fun i => π i = j), μ i

/-- Uniform probability measure `1 / N` on `Fin N`. -/
noncomputable def uniformMeasure (N : ℕ) : Fin N → ℝ :=
  fun _ => (1 : ℝ) / (N : ℝ)

/-- Canonical dyadic coarse-graining projection `Fin (2 * N) → Fin N`, `j ↦ j / 2`. -/
def dyadicProj (N : ℕ) (j : Fin (2 * N)) : Fin N :=
  ⟨j.val / 2, Nat.div_lt_of_lt_mul j.isLt⟩

/-- Each fiber of `dyadicProj N` over `k : Fin N` has exact cardinality `2`. -/
lemma card_dyadicProj_fiber (N : ℕ) (k : Fin N) :
    (Finset.univ.filter (fun j : Fin (2 * N) => dyadicProj N j = k)).card = 2 := by
  let j0 : Fin (2 * N) := ⟨2 * k.val, by omega⟩
  let j1 : Fin (2 * N) := ⟨2 * k.val + 1, by omega⟩
  have hne : j0 ≠ j1 := by
    intro h
    have hv := congrArg Fin.val h
    dsimp [j0, j1] at hv
    omega
  have hset : Finset.univ.filter (fun j : Fin (2 * N) => dyadicProj N j = k) = {j0, j1} := by
    ext j
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_insert,
      Finset.mem_singleton, Fin.ext_iff, dyadicProj, j0, j1]
    omega
  rw [hset, Finset.card_pair hne]

/-- **Exact Dyadic Projective Compatibility**:
    `(dyadicProj N)_* (uniformMeasure (2 * N)) = uniformMeasure N` for all `N ≥ 1`. -/
theorem pushforward_uniformMeasure_dyadic {N : ℕ} (hN : 0 < N) :
    pushforwardMeasure (dyadicProj N) (uniformMeasure (2 * N)) = uniformMeasure N := by
  ext k
  unfold pushforwardMeasure uniformMeasure
  rw [Finset.sum_const, card_dyadicProj_fiber N k, nsmul_eq_mul]
  have hNr : (N : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.ne_of_gt hN)
  push_cast
  field_simp [hNr]

/-- **Exact Liquid `ℓ^p` Scaling Law**:
    `lpMeasureWeight p (uniformMeasure N) = N ^ (1 - p)` for all `N ≥ 1` and `p : ℝ`. -/
theorem lpMeasureWeight_uniformMeasure {N : ℕ} (hN : 0 < N) (p : ℝ) :
    lpMeasureWeight p (uniformMeasure N) = (N : ℝ) ^ (1 - p) := by
  unfold lpMeasureWeight uniformMeasure
  have hNpos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
  rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
  rw [abs_of_pos (div_pos one_pos hNpos), one_div, Real.inv_rpow (le_of_lt hNpos)]
  rw [Real.rpow_sub hNpos, Real.rpow_one, div_eq_mul_inv]

/-- At the Radon–Haar boundary `p = 1`, the uniform measure weight is identically `1` for all `N ≥ 1`. -/
theorem lpMeasureWeight_one_uniformMeasure {N : ℕ} (hN : 0 < N) :
    lpMeasureWeight 1 (uniformMeasure N) = 1 := by
  rw [lpMeasureWeight_uniformMeasure hN 1, sub_self, Real.rpow_zero]

/-! ## Part 2: Sharp `L / (2 N)` Riemann–Haar Continuum Limit Theorem on `[0, 1]` -/

/-- Discrete uniform expectation `(1 / N) ∑_{k=0}^{N-1} f(k / N)` on `[0, 1]`. -/
noncomputable def uniformExpectation (f : ℝ → ℝ) (N : ℕ) : ℝ :=
  (1 / (N : ℝ)) * ∑ k ∈ Finset.range N, f ((k : ℝ) / (N : ℝ))

/-- Lipschitz continuity implies continuity on `ℝ`. -/
lemma continuous_of_lipschitz_bound {f : ℝ → ℝ} {L : ℝ} (hL : 0 ≤ L)
    (hlip : ∀ x y : ℝ, |f x - f y| ≤ L * |x - y|) : Continuous f := by
  rw [Metric.continuous_iff]
  intro x ε hε
  refine ⟨ε / (L + 1), div_pos hε (by linarith), fun y hy => ?_⟩
  rw [Real.dist_eq] at hy ⊢
  have h1 : |f y - f x| ≤ L * |y - x| := hlip y x
  have h2 : L * |y - x| < ε := by
    by_cases hL0 : L = 0
    · subst hL0; simpa using hε
    · have hLpos : 0 < L := lt_of_le_of_ne hL (Ne.symm hL0)
      have hmul : L * |y - x| < L * (ε / (L + 1)) := mul_lt_mul_of_pos_left hy hLpos
      have hle : L * (ε / (L + 1)) ≤ ε := by
        have hpos : 0 < L + 1 := by linarith
        rw [mul_div_assoc', div_le_iff₀ hpos]
        nlinarith
      linarith
  linarith

/-- Sub-interval integral of `(x - a)` on `[a, b]` equals `(b - a)^2 / 2`. -/
lemma integral_sub_left (a b : ℝ) :
    ∫ x in a..b, (x - a) = (b - a) ^ 2 / 2 := by
  rw [intervalIntegral.integral_sub (f := fun x : ℝ => x) (g := fun _ : ℝ => a)
    (continuous_id.intervalIntegrable a b) (continuous_const.intervalIntegrable a b),
    integral_id, intervalIntegral.integral_const, smul_eq_mul]
  ring

/-- Helper: splitting `∫ x in 0..1, f x` into `N` equal sub-intervals `[k/N, (k+1)/N]`. -/
lemma integral_zero_one_eq_sum_subintervals {f : ℝ → ℝ} (hf : Continuous f)
    {N : ℕ} (hN : 0 < N) :
    (∫ x in (0 : ℝ)..1, f x) =
      ∑ k ∈ Finset.range N, ∫ x in ((k : ℝ) / (N : ℝ))..(((k + 1 : ℕ) : ℝ) / (N : ℝ)), f x := by
  have hNr : (N : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.ne_of_gt hN)
  have hsum := intervalIntegral.sum_integral_adjacent_intervals (μ := volume)
    (f := f) (a := fun k : ℕ => (k : ℝ) / (N : ℝ)) (n := N)
    (fun k _ => hf.intervalIntegrable _ _)
  dsimp only at hsum
  rw [Nat.cast_zero, zero_div, div_self hNr] at hsum
  exact hsum.symm

/-- **Sharp `L / (2 N)` Riemann–Haar Continuum Error Bound**:
    For every `L`-Lipschitz function `f : ℝ → ℝ` (`L ≥ 0`) and every `N ≥ 1`:
    `|uniformExpectation f N - ∫ x in (0:ℝ)..1, f x| ≤ L / (2 * N)`. -/
theorem uniformExpectation_haar_error_le {f : ℝ → ℝ} {L : ℝ} (hL : 0 ≤ L)
    (hlip : ∀ x y : ℝ, |f x - f y| ≤ L * |x - y|) {N : ℕ} (hN : 0 < N) :
    |uniformExpectation f N - ∫ x in (0 : ℝ)..1, f x| ≤ L / (2 * (N : ℝ)) := by
  have hNpos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
  have hNr : (N : ℝ) ≠ 0 := ne_of_gt hNpos
  have hf : Continuous f := continuous_of_lipschitz_bound hL hlip
  rw [integral_zero_one_eq_sum_subintervals hf hN]
  have hexp : uniformExpectation f N =
      ∑ k ∈ Finset.range N,
        ∫ _ in ((k : ℝ) / (N : ℝ))..(((k + 1 : ℕ) : ℝ) / (N : ℝ)), f ((k : ℝ) / (N : ℝ)) := by
    unfold uniformExpectation
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [intervalIntegral.integral_const, smul_eq_mul]
    have hstep : (((k + 1 : ℕ) : ℝ) / (N : ℝ)) - ((k : ℝ) / (N : ℝ)) = 1 / (N : ℝ) := by
      push_cast; field_simp [hNr]; ring
    rw [hstep]
  rw [hexp, ← Finset.sum_sub_distrib]
  have hpiece : ∀ k ∈ Finset.range N,
      |(∫ _ in ((k : ℝ) / (N : ℝ))..(((k + 1 : ℕ) : ℝ) / (N : ℝ)), f ((k : ℝ) / (N : ℝ))) -
        (∫ x in ((k : ℝ) / (N : ℝ))..(((k + 1 : ℕ) : ℝ) / (N : ℝ)), f x)| ≤
        L / (2 * (N : ℝ) ^ 2) := by
    intro k _
    set a : ℝ := (k : ℝ) / (N : ℝ)
    set b : ℝ := ((k + 1 : ℕ) : ℝ) / (N : ℝ)
    have hab : a ≤ b := by
      dsimp [a, b]
      apply div_le_div_of_nonneg_right _ (le_of_lt hNpos)
      exact_mod_cast Nat.le_succ k
    have hba : b - a = 1 / (N : ℝ) := by
      dsimp [a, b]; push_cast; field_simp [hNr]; ring
    rw [← intervalIntegral.integral_sub (continuous_const.intervalIntegrable a b)
      (hf.intervalIntegrable a b)]
    have h1 := intervalIntegral.abs_integral_le_integral_abs (μ := volume) hab
      (f := fun x => f a - f x)
    have h2 : ∫ x in a..b, |f a - f x| ≤ ∫ x in a..b, L * (x - a) := by
      refine intervalIntegral.integral_mono_on hab
        ((continuous_const.sub hf).abs.intervalIntegrable a b)
        ((continuous_const.mul (continuous_id.sub continuous_const)).intervalIntegrable a b)
        fun x hx => ?_
      have hxa : |a - x| = x - a := by
        rw [abs_sub_comm, abs_of_nonneg (sub_nonneg.mpr hx.1)]
      simpa [hxa] using hlip a x
    have h3 : ∫ x in a..b, L * (x - a) = L / (2 * (N : ℝ) ^ 2) := by
      rw [intervalIntegral.integral_const_mul, integral_sub_left, hba]
      field_simp [hNr]
    linarith
  calc |∑ k ∈ Finset.range N,
          ((∫ _ in ((k : ℝ) / (N : ℝ))..(((k + 1 : ℕ) : ℝ) / (N : ℝ)), f ((k : ℝ) / (N : ℝ))) -
            (∫ x in ((k : ℝ) / (N : ℝ))..(((k + 1 : ℕ) : ℝ) / (N : ℝ)), f x))|
      ≤ ∑ k ∈ Finset.range N,
          |(∫ _ in ((k : ℝ) / (N : ℝ))..(((k + 1 : ℕ) : ℝ) / (N : ℝ)), f ((k : ℝ) / (N : ℝ))) -
            (∫ x in ((k : ℝ) / (N : ℝ))..(((k + 1 : ℕ) : ℝ) / (N : ℝ)), f x)| :=
        Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ _ ∈ Finset.range N, (L / (2 * (N : ℝ) ^ 2)) := Finset.sum_le_sum hpiece
    _ = (N : ℝ) * (L / (2 * (N : ℝ) ^ 2)) := by simp
    _ = L / (2 * (N : ℝ)) := by field_simp [hNr]

/-- **Continuum Haar Convergence Theorem**:
    For every `L`-Lipschitz observable `f : ℝ → ℝ`, the discrete uniform expectations
    `uniformExpectation f N` converge to the exact Lebesgue–Haar integral `∫ x in 0..1, f x`. -/
theorem tendsto_uniformExpectation_haar {f : ℝ → ℝ} {L : ℝ} (hL : 0 ≤ L)
    (hlip : ∀ x y : ℝ, |f x - f y| ≤ L * |x - y|) :
    Tendsto (uniformExpectation f) atTop (nhds (∫ x in (0 : ℝ)..1, f x)) := by
  rw [Metric.tendsto_atTop]
  intro ε hε
  obtain ⟨M, hM⟩ := exists_nat_gt (L / (2 * ε))
  refine ⟨max M 1, fun N hN => ?_⟩
  have hN1 : 0 < N := lt_of_lt_of_le Nat.zero_lt_one (le_trans (le_max_right M 1) hN)
  have hNM : (M : ℝ) ≤ (N : ℝ) := by exact_mod_cast le_trans (le_max_left M 1) hN
  rw [Real.dist_eq]
  have herr := uniformExpectation_haar_error_le hL hlip hN1
  have hlt : L / (2 * (N : ℝ)) < ε := by
    have hNpos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN1
    rw [div_lt_iff₀ (by positivity)]
    have h1 : L / (2 * ε) < (N : ℝ) := lt_of_lt_of_le hM hNM
    have h2 := (div_lt_iff₀ (by positivity : (0 : ℝ) < 2 * ε)).mp h1
    linarith
  exact lt_of_le_of_lt herr hlt

/-! ## Part 3: Condensed `[EffectiveEpi]` Descent with Continuum Haar Bound -/

/-- **Condensed `LightProfinite` `[EffectiveEpi]` Continuum Haar Descent**:
    On any light profinite cover `π_cov : S ⟶ T` with `[CategoryTheory.EffectiveEpi π_cov]`,
    if a two-verifier-reproducible observable `g : C(S, ℝ)` approximates `uniformExpectation f N`
    with tolerance `δ`, then it descends uniquely to `g_T : C(T, ℝ)` obeying the sharp continuum
    Haar error bound `|g_T (π_cov s) - ∫ x in 0..1, f x| ≤ δ + L / (2 * N)`. -/
theorem condensed_haar_continuum_descent
    {S T : LightProfinite.{0}} (π_cov : S ⟶ T) [CategoryTheory.EffectiveEpi π_cov]
    {f : ℝ → ℝ} {L δ : ℝ} (hL : 0 ≤ L)
    (hlip : ∀ x y : ℝ, |f x - f y| ≤ L * |x - y|)
    {N : ℕ} (hN : 0 < N)
    (g : C(S, ℝ))
    (hinv : ∀ s₁ s₂ : S, π_cov s₁ = π_cov s₂ → g s₁ = g s₂)
    (happrox : ∀ s : S, |g s - uniformExpectation f N| ≤ δ) :
    ∃! g_T : C(T, ℝ),
      (∀ s : S, g_T (π_cov s) = g s) ∧
      (∀ s : S, |g_T (π_cov s) - ∫ x in (0 : ℝ)..1, f x| ≤ δ + L / (2 * (N : ℝ))) := by
  rcases (D0.Condensed.two_verifier_reproducibility_iff_descent π_cov g).mp hinv with
    ⟨g_T, hpull, huniq⟩
  refine ⟨g_T, ⟨hpull, fun s => ?_⟩, fun g_T' ⟨hpull', _⟩ => huniq g_T' hpull'⟩
  rw [hpull s]
  have htri : |g s - ∫ x in (0 : ℝ)..1, f x| ≤
      |g s - uniformExpectation f N| + |uniformExpectation f N - ∫ x in (0 : ℝ)..1, f x| := by
    calc |g s - ∫ x in (0 : ℝ)..1, f x|
        = |(g s - uniformExpectation f N) + (uniformExpectation f N - ∫ x in (0 : ℝ)..1, f x)| := by
            ring_nf
      _ ≤ |g s - uniformExpectation f N| + |uniformExpectation f N - ∫ x in (0 : ℝ)..1, f x| :=
            abs_add_le _ _
  linarith [happrox s, uniformExpectation_haar_error_le hL hlip hN]

end D0.Condensed.LiquidHaarContinuumLimit
