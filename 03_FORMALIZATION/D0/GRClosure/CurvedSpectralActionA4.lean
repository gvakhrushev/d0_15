import D0.GRClosure.CurvedSpectralAction

/-!
# Track 23B: 4th-Order Seeley–DeWitt `a₄(S⁴_r × F₁₆)`, Scale-Invariant Curvature & Higgs Quartic Potential

Extends `D0.GRClosure.SeeleyDeWittCurvature` and `D0.GRClosure.CurvedSpectralAction` from `(a₀, a₂)`
to the **exact 4th-order Seeley–DeWitt coefficient `a₄`** on the almost-commutative curved 4D product
`S⁴_r × F₁₆`:

1. **Exact 5th-order Euler–Maclaurin Peano formula** (`euler_maclaurin5_step`,
   `euler_maclaurin5_finite_bound`) with `B₅(u) = u(u-1)(u-1/2)(u²-u-1/3)`, `|B₅(u)/120| ≤ 7/11520`.
2. **Sharp quantitative bound for `S₃(s) = ∑' n, n³ exp(-s n²)`**:
   `|∑' n, n³ exp(-s n²) - 1/120 - 1/(2 s²)| ≤ C₅ · √s` (`sum_cube_exp_bound5`),
   upgrading `O(1/√s)` to `O(√s)` and exposing the exact Bernoulli constant `1/120`.
3. **Exact scale-invariant 4th-order Seeley–DeWitt coefficient on `S⁴_r`**:
   - `a₄(S⁴_r) = (88 π² / 45)` (matching Gilkey's formula `(11/15) · Vol(S⁴_1) = 88π²/45`,
     strictly positive and independent of radius `r > 0`).
   - `((4π t)² Z_{S⁴_r}(r, t) - a₀(S⁴_r) - a₂(S⁴_r) t) / t² → a₄(S⁴_r)` as `t → 0⁺`
     (`dirac_S4_seeley_dewitt_a4`).
4. **Exact Almost-Commutative Product `a₄(S⁴_r × F₁₆)` Theorem** (`product_S4_F16_seeley_dewitt_a4`):
   - `a₄(S⁴_r × F₁₆) = 16 a₄(S⁴_r) - a₂(S⁴_r) Tr(D_F²) + (1/2) a₀(S⁴_r) Tr(D_F⁴)`
     `= (1408 π² / 45) + (1/3) R(S⁴_r) Vol(S⁴_r) Tr(D_F²) + 2 Vol(S⁴_r) Tr(D_F⁴)`.
   - Exact separation into:
     (i) scale-invariant 4D gravitational curvature (`1408 π² / 45`),
     (ii) positive conformal Higgs–curvature coupling (`+(1/3) R Vol Tr(D_F²)`), and
     (iii) strictly positive Higgs quartic potential (`+2 Vol Tr(D_F⁴) > 0` for `D_F ≠ 0`).
5. **Chamseddine–Connes Mexican-Hat Higgs Potential & Curvature-Stabilization Negative Control**
   (`higgs_potential_symmetry_breaking_dichotomy`):
   - Along `D_F(φ) = φ · D_{F,0}`, the internal spectral action density is
     `V(φ) = -4 (f₂ Λ² - f₀ / r²) Tr(D_{F,0}²) φ² + 2 f₀ Tr(D_{F,0}⁴) φ⁴`.
   - Above the curvature threshold (`f₂ Λ² > f₀ / r²`), `V` has a strictly negative non-zero
     symmetry-breaking global minimum `φ_*² > 0` (`V(φ_*) < V(0) = 0`).
   - **Negative control**: at high curvature / low cutoff (`f₂ Λ² ≤ f₀ / r²`), `V(φ) ≥ 0` for all
     `φ ∈ ℝ` with unique global minimum `φ = 0` (electroweak symmetry restoration by curvature).

Zero `sorry`, zero custom axioms.
-/

namespace D0.GRClosure.CurvedSpectralActionA4

open Filter Topology MeasureTheory D0.GRClosure.SeeleyDeWittCurvature
  D0.GRClosure.CurvedSpectralAction
open scoped BigOperators

/-! ## Part 1: 5th-Order Euler–Maclaurin Peano Formula -/

/-- Quintic Bernoulli polynomial `B₅(u) = u⁵ - (5/2)u⁴ + (5/3)u³ - (1/6)u`. -/
noncomputable def B5 (u : ℝ) : ℝ :=
  u ^ 5 - (5 / 2 : ℝ) * u ^ 4 + (5 / 3 : ℝ) * u ^ 3 - (1 / 6 : ℝ) * u

/-- Sharp bound `|B₅(u) / 120| ≤ 7 / 11520` on `[0, 1]`. -/
lemma abs_B5_div_120_le {u : ℝ} (hu0 : 0 ≤ u) (hu1 : u ≤ 1) :
    |B5 u / 120| ≤ 7 / 11520 := by
  have hfac : B5 u = -(u * (1 - u)) * (u - 1 / 2) * (u ^ 2 - u - 1 / 3) := by
    unfold B5; ring
  have h1 : 0 ≤ u * (1 - u) := mul_nonneg hu0 (by linarith)
  have h2 : u * (1 - u) ≤ 1 / 4 := by nlinarith [sq_nonneg (u - 1 / 2)]
  have h3 : |u - 1 / 2| ≤ 1 / 2 := abs_le.mpr ⟨by linarith, by linarith⟩
  have h4 : |u ^ 2 - u - 1 / 3| ≤ 7 / 12 := abs_le.mpr ⟨by nlinarith, by nlinarith⟩
  have hB : |B5 u| ≤ 7 / 96 := by
    rw [hfac, abs_mul, abs_mul, abs_neg, abs_of_nonneg h1]
    have h13 : u * (1 - u) * |u - 1 / 2| ≤ 1 / 8 := by nlinarith [abs_nonneg (u - 1 / 2)]
    have hnn : 0 ≤ u * (1 - u) * |u - 1 / 2| := mul_nonneg h1 (abs_nonneg _)
    nlinarith [abs_nonneg (u ^ 2 - u - 1 / 3)]
  rw [abs_div, abs_of_pos (by norm_num : (0 : ℝ) < 120)]
  linarith

/-- **One-step 5th-order Euler–Maclaurin Peano identity** on `[a, a+1]`. -/
theorem euler_maclaurin5_step (f f1 f2 f3 f4 f5 : ℝ → ℝ) (a : ℝ)
    (hf1 : ∀ x, HasDerivAt f (f1 x) x)
    (hf2 : ∀ x, HasDerivAt f1 (f2 x) x)
    (hf3 : ∀ x, HasDerivAt f2 (f3 x) x)
    (hf4 : ∀ x, HasDerivAt f3 (f4 x) x)
    (hf5 : ∀ x, HasDerivAt f4 (f5 x) x)
    (hc0 : Continuous f) (hc5 : Continuous f5) :
    (f a + f (a + 1)) / 2 - (f1 (a + 1) - f1 a) / 12 + (f3 (a + 1) - f3 a) / 720 =
      (∫ u in (0 : ℝ)..1, f (a + u)) +
      (∫ u in (0 : ℝ)..1, (B5 u / 120) * f5 (a + u)) := by
  let p4 : ℝ → ℝ := fun u => (5 * u ^ 4 - 10 * u ^ 3 + 5 * u ^ 2 - 1 / 6) / 120
  let p3 : ℝ → ℝ := fun u => (20 * u ^ 3 - 30 * u ^ 2 + 10 * u) / 120
  let p2 : ℝ → ℝ := fun u => (60 * u ^ 2 - 60 * u + 10) / 120
  let p1 : ℝ → ℝ := fun u => (120 * u - 60) / 120
  let F : ℝ → ℝ := fun u =>
    (B5 u / 120) * f4 (a + u) - p4 u * f3 (a + u) +
    p3 u * f2 (a + u) - p2 u * f1 (a + u) + p1 u * f (a + u)
  have hshift : ∀ u : ℝ, HasDerivAt (fun t : ℝ => a + t) 1 u := fun u => by
    simpa using (hasDerivAt_const u a).add (hasDerivAt_id u)
  have hderivF : ∀ u ∈ Set.uIcc (0 : ℝ) 1,
      HasDerivAt F (f (a + u) + (B5 u / 120) * f5 (a + u)) u := by
    intro u _
    have hB5 : HasDerivAt (fun t => B5 t / 120) (p4 u) u := by
      have h1 := hasDerivAt_pow 5 u
      have h2 := (hasDerivAt_pow 4 u).const_mul (5 / 2 : ℝ)
      have h3 := (hasDerivAt_pow 3 u).const_mul (5 / 3 : ℝ)
      have h4 := (hasDerivAt_id u).const_mul (1 / 6 : ℝ)
      have h := (((h1.sub h2).add h3).sub h4).div_const 120
      convert h using 1; simp only [p4]; ring
    have hp4 : HasDerivAt p4 (p3 u) u := by
      have h1 := (hasDerivAt_pow 4 u).const_mul (5 : ℝ)
      have h2 := (hasDerivAt_pow 3 u).const_mul (10 : ℝ)
      have h3 := (hasDerivAt_pow 2 u).const_mul (5 : ℝ)
      have h4 := hasDerivAt_const u (1 / 6 : ℝ)
      have h := (((h1.sub h2).add h3).sub h4).div_const 120
      convert h using 1; simp only [p3]; ring
    have hp3 : HasDerivAt p3 (p2 u) u := by
      have h1 := (hasDerivAt_pow 3 u).const_mul (20 : ℝ)
      have h2 := (hasDerivAt_pow 2 u).const_mul (30 : ℝ)
      have h3 := (hasDerivAt_id u).const_mul (10 : ℝ)
      have h := ((h1.sub h2).add h3).div_const 120
      convert h using 1; simp only [p2]; ring
    have hp2 : HasDerivAt p2 (p1 u) u := by
      have h1 := (hasDerivAt_pow 2 u).const_mul (60 : ℝ)
      have h2 := (hasDerivAt_id u).const_mul (60 : ℝ)
      have h3 := hasDerivAt_const u (10 : ℝ)
      have h := ((h1.sub h2).add h3).div_const 120
      convert h using 1; simp only [p1]; ring
    have hp1 : HasDerivAt p1 1 u := by
      have h1 := (hasDerivAt_id u).const_mul (120 : ℝ)
      have h2 := hasDerivAt_const u (60 : ℝ)
      have h := (h1.sub h2).div_const 120
      convert h using 1; norm_num
    have hfa : HasDerivAt (fun t => f (a + t)) (f1 (a + u)) u := by
      simpa using (hf1 (a + u)).comp u (hshift u)
    have hf1a : HasDerivAt (fun t => f1 (a + t)) (f2 (a + u)) u := by
      simpa using (hf2 (a + u)).comp u (hshift u)
    have hf2a : HasDerivAt (fun t => f2 (a + t)) (f3 (a + u)) u := by
      simpa using (hf3 (a + u)).comp u (hshift u)
    have hf3a : HasDerivAt (fun t => f3 (a + t)) (f4 (a + u)) u := by
      simpa using (hf4 (a + u)).comp u (hshift u)
    have hf4a : HasDerivAt (fun t => f4 (a + t)) (f5 (a + u)) u := by
      simpa using (hf5 (a + u)).comp u (hshift u)
    have htot := ((((hB5.mul hf4a).sub (hp4.mul hf3a)).add (hp3.mul hf2a)).sub
      (hp2.mul hf1a)).add (hp1.mul hfa)
    convert htot using 1
    ring
  have hc_rhs : Continuous (fun u : ℝ => f (a + u) + (B5 u / 120) * f5 (a + u)) := by
    have hBcont : Continuous B5 := by unfold B5; fun_prop
    exact (hc0.comp (continuous_const.add continuous_id)).add
      ((hBcont.div_const 120).mul (hc5.comp (continuous_const.add continuous_id)))
  have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt hderivF (hc_rhs.intervalIntegrable 0 1)
  have hc1 : Continuous (fun u : ℝ => f (a + u)) := by fun_prop
  have hc2 : Continuous (fun u : ℝ => (B5 u / 120) * f5 (a + u)) := by unfold B5; fun_prop
  have hadd := intervalIntegral.integral_add (μ := volume)
    (hc1.intervalIntegrable 0 1) (hc2.intervalIntegrable 0 1)
  rw [hadd] at hftc
  have hF10 : F 1 - F 0 =
      (f a + f (a + 1)) / 2 - (f1 (a + 1) - f1 a) / 12 + (f3 (a + 1) - f3 a) / 720 := by
    simp only [F, B5, p4, p3, p2, p1, add_zero]
    ring
  linarith

/-- **Finite-N 5th-order Euler–Maclaurin error bound**:
For any `C⁵` function `f` with `f(0) = 0`,
`|(∑_{n ∈ range N} f n) + f(N)/2 - (f'(N) - f'(0))/12 + (f'''(N) - f'''(0))/720 - ∫_0^N f|
  ≤ (7 / 11520) ∫_0^N |f'''''(x)| dx`. -/
theorem euler_maclaurin5_finite_bound (f f1 f2 f3 f4 f5 : ℝ → ℝ)
    (hf1 : ∀ x, HasDerivAt f (f1 x) x)
    (hf2 : ∀ x, HasDerivAt f1 (f2 x) x)
    (hf3 : ∀ x, HasDerivAt f2 (f3 x) x)
    (hf4 : ∀ x, HasDerivAt f3 (f4 x) x)
    (hf5 : ∀ x, HasDerivAt f4 (f5 x) x)
    (hc0 : Continuous f) (hc5 : Continuous f5) (hf0 : f 0 = 0) (N : ℕ) :
    |(∑ n ∈ Finset.range N, f n) + f N / 2 - (f1 N - f1 0) / 12 + (f3 N - f3 0) / 720 -
      ∫ x in (0 : ℝ)..(N : ℝ), f x| ≤
    (7 / 11520 : ℝ) * ∫ x in (0 : ℝ)..(N : ℝ), |f5 x| := by
  induction N with
  | zero =>
    simp [hf0]
  | succ N ih =>
    have hstep := euler_maclaurin5_step f f1 f2 f3 f4 f5 (N : ℝ) hf1 hf2 hf3 hf4 hf5 hc0 hc5
    have hint_shift : ∫ u in (0 : ℝ)..1, f ((N : ℝ) + u) =
        ∫ x in (N : ℝ)..((N + 1 : ℕ) : ℝ), f x := by
      have h := intervalIntegral.integral_comp_add_left f (N : ℝ) (a := (0 : ℝ)) (b := 1)
      simp only [add_zero] at h; rw [Nat.cast_succ]; exact h
    have hint_f : ∫ x in (0 : ℝ)..((N + 1 : ℕ) : ℝ), f x =
        (∫ x in (0 : ℝ)..(N : ℝ), f x) + ∫ x in (N : ℝ)..((N + 1 : ℕ) : ℝ), f x :=
      (intervalIntegral.integral_add_adjacent_intervals
        (hc0.intervalIntegrable 0 (N : ℝ)) (hc0.intervalIntegrable (N : ℝ) ((N + 1 : ℕ) : ℝ))).symm
    have hint_abs : ∫ x in (0 : ℝ)..((N + 1 : ℕ) : ℝ), |f5 x| =
        (∫ x in (0 : ℝ)..(N : ℝ), |f5 x|) + ∫ x in (N : ℝ)..((N + 1 : ℕ) : ℝ), |f5 x| :=
      (intervalIntegral.integral_add_adjacent_intervals
        (hc5.abs.intervalIntegrable 0 (N : ℝ))
        (hc5.abs.intervalIntegrable (N : ℝ) ((N + 1 : ℕ) : ℝ))).symm
    have hrem : |∫ u in (0 : ℝ)..1, (B5 u / 120) * f5 ((N : ℝ) + u)| ≤
        (7 / 11520 : ℝ) * ∫ x in (N : ℝ)..((N + 1 : ℕ) : ℝ), |f5 x| := by
      have hshift5 : ∫ u in (0 : ℝ)..1, |f5 ((N : ℝ) + u)| =
          ∫ x in (N : ℝ)..((N + 1 : ℕ) : ℝ), |f5 x| := by
        have h := intervalIntegral.integral_comp_add_left (fun x => |f5 x|) (N : ℝ)
          (a := (0 : ℝ)) (b := 1)
        simp only [add_zero] at h; rw [Nat.cast_succ]; exact h
      rw [← hshift5, ← intervalIntegral.integral_const_mul]
      calc |∫ u in (0 : ℝ)..1, (B5 u / 120) * f5 ((N : ℝ) + u)|
          ≤ ∫ u in (0 : ℝ)..1, |(B5 u / 120) * f5 ((N : ℝ) + u)| :=
            intervalIntegral.abs_integral_le_integral_abs (by norm_num)
        _ ≤ ∫ u in (0 : ℝ)..1, (7 / 11520 : ℝ) * |f5 ((N : ℝ) + u)| := by
            apply intervalIntegral.integral_mono_on (by norm_num)
            · have hBcont : Continuous B5 := by unfold B5; fun_prop
              exact (((hBcont.div_const 120).mul
                (hc5.comp (continuous_const.add continuous_id))).abs).intervalIntegrable 0 1
            · exact (continuous_const.mul
                (hc5.comp (continuous_const.add continuous_id)).abs).intervalIntegrable 0 1
            · intro u hu
              rw [abs_mul]
              exact mul_le_mul_of_nonneg_right (abs_B5_div_120_le hu.1 hu.2) (abs_nonneg _)
    have hsplit_eq :
        (∑ n ∈ Finset.range (N + 1), f n) + f (N + 1 : ℕ) / 2 - (f1 (N + 1 : ℕ) - f1 0) / 12 +
          (f3 (N + 1 : ℕ) - f3 0) / 720 - ∫ x in (0 : ℝ)..((N + 1 : ℕ) : ℝ), f x =
        ((∑ n ∈ Finset.range N, f n) + f N / 2 - (f1 N - f1 0) / 12 +
          (f3 N - f3 0) / 720 - ∫ x in (0 : ℝ)..(N : ℝ), f x) +
        ∫ u in (0 : ℝ)..1, (B5 u / 120) * f5 ((N : ℝ) + u) := by
      rw [Finset.sum_range_succ, hint_f, ← hint_shift]
      have hcast : ((N + 1 : ℕ) : ℝ) = (N : ℝ) + 1 := Nat.cast_succ N
      rw [hcast]
      linarith
    rw [hsplit_eq, hint_abs, mul_add]
    exact (abs_add_le _ _).trans (add_le_add ih hrem)

/-! ## Part 2: Sharp `O(√s)` Bound for `S₃(s)` and Exact `a₄(S⁴_r) = 88π²/45` -/

lemma pow4_mul_exp_neg_le_24 {u : ℝ} (hu : 0 ≤ u) : u ^ 4 * Real.exp (-u) ≤ 24 := by
  rw [Real.exp_neg, mul_inv_le_iff₀ (Real.exp_pos u)]
  have h := Real.sum_le_exp_of_nonneg hu 5
  simp [Finset.sum_range_succ, Nat.factorial] at h
  have h0 : 0 ≤ 1 + u + u ^ 2 / 2 + u ^ 3 / 6 := by positivity
  nlinarith

lemma f3_derivs45 (s : ℝ) :
    (∀ x, HasDerivAt
      (fun t => (6 - 54 * s * t ^ 2 + 48 * s ^ 2 * t ^ 4 - 8 * s ^ 3 * t ^ 6) * Real.exp (-s * t ^ 2))
      ((-120 * s * x + 300 * s ^ 2 * x ^ 3 - 144 * s ^ 3 * x ^ 5 + 16 * s ^ 4 * x ^ 7) *
        Real.exp (-s * x ^ 2)) x) ∧
    (∀ x, HasDerivAt
      (fun t => (-120 * s * t + 300 * s ^ 2 * t ^ 3 - 144 * s ^ 3 * t ^ 5 + 16 * s ^ 4 * t ^ 7) *
        Real.exp (-s * t ^ 2))
      ((-120 * s + 1140 * s ^ 2 * x ^ 2 - 1320 * s ^ 3 * x ^ 4 + 400 * s ^ 4 * x ^ 6 -
        32 * s ^ 5 * x ^ 8) * Real.exp (-s * x ^ 2)) x) := by
  have hexp : ∀ x, HasDerivAt (fun t => Real.exp (-s * t ^ 2)) (-2 * s * x * Real.exp (-s * x ^ 2)) x := by
    intro x
    have h := ((hasDerivAt_pow 2 x).const_mul (-s)).exp
    convert h using 1; ring
  refine ⟨?_, ?_⟩
  · intro x
    have hp : HasDerivAt (fun t : ℝ => 6 - 54 * s * t ^ 2 + 48 * s ^ 2 * t ^ 4 - 8 * s ^ 3 * t ^ 6)
        (-108 * s * x + 192 * s ^ 2 * x ^ 3 - 48 * s ^ 3 * x ^ 5) x := by
      have h0 := hasDerivAt_const x (6 : ℝ)
      have h2 := (hasDerivAt_pow 2 x).const_mul (54 * s)
      have h4 := (hasDerivAt_pow 4 x).const_mul (48 * s ^ 2)
      have h6 := (hasDerivAt_pow 6 x).const_mul (8 * s ^ 3)
      convert ((h0.sub h2).add h4).sub h6 using 1; ring
    have h := hp.mul (hexp x)
    convert h using 1; ring
  · intro x
    have hp : HasDerivAt
        (fun t : ℝ => -120 * s * t + 300 * s ^ 2 * t ^ 3 - 144 * s ^ 3 * t ^ 5 + 16 * s ^ 4 * t ^ 7)
        (-120 * s + 900 * s ^ 2 * x ^ 2 - 720 * s ^ 3 * x ^ 4 + 112 * s ^ 4 * x ^ 6) x := by
      have h1 := (hasDerivAt_id x).const_mul (-120 * s)
      have h3 := (hasDerivAt_pow 3 x).const_mul (300 * s ^ 2)
      have h5 := (hasDerivAt_pow 5 x).const_mul (144 * s ^ 3)
      have h7 := (hasDerivAt_pow 7 x).const_mul (16 * s ^ 4)
      convert ((h1.add h3).sub h5).add h7 using 1; ring
    have h := hp.mul (hexp x)
    convert h using 1; ring

lemma nat_pow6_mul_exp_tendsto_zero (s : ℝ) (hs : 0 < s) :
    Tendsto (fun N : ℕ => (N : ℝ) ^ 6 * Real.exp (-s * (N : ℝ) ^ 2)) atTop (𝓝 0) := by
  have h1 : Tendsto (fun N : ℕ => (24 / s ^ 4) / (N : ℝ)) atTop (𝓝 0) :=
    tendsto_const_nhds.div_atTop tendsto_natCast_atTop_atTop
  refine squeeze_zero_norm' ?_ h1
  filter_upwards [eventually_ge_atTop 1] with N hN
  have hN1 : (1 : ℝ) ≤ N := Nat.one_le_cast.mpr hN
  have hNpos : (0 : ℝ) < N := by linarith
  rw [Real.norm_of_nonneg (by positivity)]
  have hu : 0 ≤ s * (N : ℝ) ^ 2 := by positivity
  have h24 := pow4_mul_exp_neg_le_24 hu
  have hstep : (N : ℝ) ^ 6 * Real.exp (-s * (N : ℝ) ^ 2) * (s ^ 4 * (N : ℝ) ^ 2) =
      (s * (N : ℝ) ^ 2) ^ 4 * Real.exp (-(s * (N : ℝ) ^ 2)) := by
    rw [show -s * (N : ℝ) ^ 2 = -(s * (N : ℝ) ^ 2) by ring]; ring
  have hdiv : (N : ℝ) ^ 6 * Real.exp (-s * (N : ℝ) ^ 2) ≤ (24 / s ^ 4) / (N : ℝ) ^ 2 := by
    rw [show (24 / s ^ 4) / (N : ℝ) ^ 2 = 24 / (s ^ 4 * (N : ℝ) ^ 2) by ring,
        le_div_iff₀ (by positivity)]
    rw [hstep]; exact h24
  exact hdiv.trans (div_le_div_of_nonneg_left (by positivity) hNpos (by nlinarith))

/-- **5th-Order Quantitative Bound for `S₃(s)`**:
For every `s > 0`, `|∑' n : ℕ, n³ exp(-s n²) - 1/120 - 1/(2 s²)| ≤ 90 * √s`. -/
theorem sum_cube_exp_bound5 (s : ℝ) (hs : 0 < s) :
    |∑' n : ℕ, f3 s n - 1 / 120 - 1 / (2 * s ^ 2)| ≤ 90 * Real.sqrt s := by
  obtain ⟨hf1, hf2, hf3⟩ := f3_derivs s
  obtain ⟨hf4, hf5⟩ := f3_derivs45 s
  have hc0 : Continuous (f3 s) := by unfold f3; fun_prop
  have hc5 : Continuous (fun x =>
      (-120 * s + 1140 * s ^ 2 * x ^ 2 - 1320 * s ^ 3 * x ^ 4 + 400 * s ^ 4 * x ^ 6 -
        32 * s ^ 5 * x ^ 8) * Real.exp (-s * x ^ 2)) := by fun_prop
  have hfin : ∀ N : ℕ,
      |(∑ n ∈ Finset.range N, f3 s n) + f3 s N / 2 -
        (3 * (N : ℝ) ^ 2 - 2 * s * (N : ℝ) ^ 4) * Real.exp (-s * (N : ℝ) ^ 2) / 12 +
        ((6 - 54 * s * (N : ℝ) ^ 2 + 48 * s ^ 2 * (N : ℝ) ^ 4 - 8 * s ^ 3 * (N : ℝ) ^ 6) *
          Real.exp (-s * (N : ℝ) ^ 2) - 6) / 720 -
        (1 / (2 * s ^ 2) - ((1 + s * (N : ℝ) ^ 2) / (2 * s ^ 2)) * Real.exp (-s * (N : ℝ) ^ 2))| ≤
      90 * Real.sqrt s := by
    intro N
    have hem := euler_maclaurin5_finite_bound (f3 s)
      (fun x => (3 * x ^ 2 - 2 * s * x ^ 4) * Real.exp (-s * x ^ 2))
      (fun x => (6 * x - 14 * s * x ^ 3 + 4 * s ^ 2 * x ^ 5) * Real.exp (-s * x ^ 2))
      (fun x => (6 - 54 * s * x ^ 2 + 48 * s ^ 2 * x ^ 4 - 8 * s ^ 3 * x ^ 6) * Real.exp (-s * x ^ 2))
      (fun x => (-120 * s * x + 300 * s ^ 2 * x ^ 3 - 144 * s ^ 3 * x ^ 5 + 16 * s ^ 4 * x ^ 7) *
        Real.exp (-s * x ^ 2))
      (fun x => (-120 * s + 1140 * s ^ 2 * x ^ 2 - 1320 * s ^ 3 * x ^ 4 + 400 * s ^ 4 * x ^ 6 -
        32 * s ^ 5 * x ^ 8) * Real.exp (-s * x ^ 2))
      hf1 hf2 hf3 hf4 hf5 hc0 hc5 (by simp [f3]) N
    rw [integral_f3 s hs (N : ℝ)] at hem
    simp only [mul_zero, zero_pow (by norm_num : 2 ≠ 0), zero_pow (by norm_num : 4 ≠ 0),
      zero_pow (by norm_num : 6 ≠ 0), sub_zero, add_zero, Real.exp_zero, mul_one] at hem
    have hpt : ∀ x : ℝ,
        |(-120 * s + 1140 * s ^ 2 * x ^ 2 - 1320 * s ^ 3 * x ^ 4 + 400 * s ^ 4 * x ^ 6 -
          32 * s ^ 5 * x ^ 8) * Real.exp (-s * x ^ 2)| ≤
        (45000 * s) * Real.exp (-(s / 2) * x ^ 2) := by
      intro x
      set u : ℝ := (s / 2) * x ^ 2
      have hu : 0 ≤ u := by positivity
      have hexp_split : Real.exp (-s * x ^ 2) = Real.exp (-u) * Real.exp (-u) := by
        rw [← Real.exp_add]; congr 1; simp [u]; ring
      have h0 : Real.exp (-u) ≤ 1 := Real.exp_le_one_iff.mpr (by linarith)
      have h1 : u * Real.exp (-u) ≤ 1 := mul_exp_neg_le_one hu
      have h2 : u ^ 2 * Real.exp (-u) ≤ 2 := sq_mul_exp_neg_le_two hu
      have h3 : u ^ 3 * Real.exp (-u) ≤ 6 := cube_mul_exp_neg_le_six hu
      have h4 : u ^ 4 * Real.exp (-u) ≤ 24 := pow4_mul_exp_neg_le_24 hu
      rw [abs_mul, abs_of_pos (Real.exp_pos _), hexp_split]
      have htri : |-120 * s + 1140 * s ^ 2 * x ^ 2 - 1320 * s ^ 3 * x ^ 4 + 400 * s ^ 4 * x ^ 6 -
          32 * s ^ 5 * x ^ 8| ≤
          s * (120 + 2280 * u + 5280 * u ^ 2 + 3200 * u ^ 3 + 512 * u ^ 4) := by
        have heq : -120 * s + 1140 * s ^ 2 * x ^ 2 - 1320 * s ^ 3 * x ^ 4 + 400 * s ^ 4 * x ^ 6 -
            32 * s ^ 5 * x ^ 8 =
            s * ((-120) + 2280 * u + (-5280 * u ^ 2) + 3200 * u ^ 3 + (-512 * u ^ 4)) := by
          simp [u]; ring
        rw [heq, abs_mul, abs_of_pos hs]
        apply mul_le_mul_of_nonneg_left _ (le_of_lt hs)
        have ha1 := abs_add_le (-120 + 2280 * u + -5280 * u ^ 2 + 3200 * u ^ 3) (-512 * u ^ 4)
        have ha2 := abs_add_le (-120 + 2280 * u + -5280 * u ^ 2) (3200 * u ^ 3)
        have ha3 := abs_add_le (-120 + 2280 * u) (-5280 * u ^ 2)
        have ha4 := abs_add_le (-120 : ℝ) (2280 * u)
        have hb0 : |(-120 : ℝ)| = 120 := by norm_num
        have hb1 : |2280 * u| = 2280 * u := abs_of_nonneg (by positivity)
        have hb2 : |-5280 * u ^ 2| = 5280 * u ^ 2 := by
          rw [abs_mul, abs_neg, abs_of_nonneg (by norm_num), abs_of_nonneg (by positivity)]
        have hb3 : |3200 * u ^ 3| = 3200 * u ^ 3 := abs_of_nonneg (by positivity)
        have hb4 : |-512 * u ^ 4| = 512 * u ^ 4 := by
          rw [abs_mul, abs_neg, abs_of_nonneg (by norm_num), abs_of_nonneg (by positivity)]
        linarith
      have hmul : (120 + 2280 * u + 5280 * u ^ 2 + 3200 * u ^ 3 + 512 * u ^ 4) * Real.exp (-u) ≤
          45000 := by
        linarith [show (120 + 2280 * u + 5280 * u ^ 2 + 3200 * u ^ 3 + 512 * u ^ 4) * Real.exp (-u) =
          120 * Real.exp (-u) + 2280 * (u * Real.exp (-u)) + 5280 * (u ^ 2 * Real.exp (-u)) +
          3200 * (u ^ 3 * Real.exp (-u)) + 512 * (u ^ 4 * Real.exp (-u)) by ring]
      have hres : |-120 * s + 1140 * s ^ 2 * x ^ 2 - 1320 * s ^ 3 * x ^ 4 + 400 * s ^ 4 * x ^ 6 -
          32 * s ^ 5 * x ^ 8| * (Real.exp (-u) * Real.exp (-u)) ≤ (45000 * s) * Real.exp (-u) := by
        calc |-120 * s + 1140 * s ^ 2 * x ^ 2 - 1320 * s ^ 3 * x ^ 4 + 400 * s ^ 4 * x ^ 6 -
              32 * s ^ 5 * x ^ 8| * (Real.exp (-u) * Real.exp (-u))
            = (|-120 * s + 1140 * s ^ 2 * x ^ 2 - 1320 * s ^ 3 * x ^ 4 + 400 * s ^ 4 * x ^ 6 -
              32 * s ^ 5 * x ^ 8| * Real.exp (-u)) * Real.exp (-u) := by ring
          _ ≤ (s * (120 + 2280 * u + 5280 * u ^ 2 + 3200 * u ^ 3 + 512 * u ^ 4) * Real.exp (-u)) *
              Real.exp (-u) :=
              mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_right htri (Real.exp_nonneg _))
                (Real.exp_nonneg _)
          _ = (s * ((120 + 2280 * u + 5280 * u ^ 2 + 3200 * u ^ 3 + 512 * u ^ 4) *
              Real.exp (-u))) * Real.exp (-u) := by ring
          _ ≤ (s * 45000) * Real.exp (-u) :=
              mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hmul (le_of_lt hs))
                (Real.exp_nonneg _)
          _ = (45000 * s) * Real.exp (-u) := by ring
      simpa [u, neg_mul] using hres
    have hint_le : ∫ x in (0 : ℝ)..(N : ℝ),
        |(-120 * s + 1140 * s ^ 2 * x ^ 2 - 1320 * s ^ 3 * x ^ 4 + 400 * s ^ 4 * x ^ 6 -
          32 * s ^ 5 * x ^ 8) * Real.exp (-s * x ^ 2)| ≤
        (45000 * s) * (3 / Real.sqrt s) := by
      have h1 : ∫ x in (0 : ℝ)..(N : ℝ),
          |(-120 * s + 1140 * s ^ 2 * x ^ 2 - 1320 * s ^ 3 * x ^ 4 + 400 * s ^ 4 * x ^ 6 -
            32 * s ^ 5 * x ^ 8) * Real.exp (-s * x ^ 2)| ≤
          ∫ x in (0 : ℝ)..(N : ℝ), (45000 * s) * Real.exp (-(s / 2) * x ^ 2) := by
        apply intervalIntegral.integral_mono_on (Nat.cast_nonneg N)
          (hc5.abs.intervalIntegrable 0 (N : ℝ))
          ((by fun_prop : Continuous (fun x => (45000 * s) * Real.exp (-(s / 2) * x ^ 2))).intervalIntegrable 0 (N : ℝ))
        intro x _; exact hpt x
      rw [intervalIntegral.integral_const_mul] at h1
      exact h1.trans (mul_le_mul_of_nonneg_left (integral_exp_half_le s hs (N : ℝ) (Nat.cast_nonneg N))
        (by positivity))
    have hsq_le : (7 / 11520 : ℝ) * ((45000 * s) * (3 / Real.sqrt s)) ≤ 90 * Real.sqrt s := by
      have hsq : Real.sqrt s ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr hs)
      have hsq2 : Real.sqrt s * Real.sqrt s = s := Real.mul_self_sqrt (le_of_lt hs)
      have heq : (7 / 11520 : ℝ) * ((45000 * s) * (3 / Real.sqrt s)) =
          (2625 / 32 : ℝ) * Real.sqrt s := by
        field_simp [hsq]; nlinarith
      rw [heq]
      have : 0 ≤ Real.sqrt s := Real.sqrt_nonneg s
      linarith
    exact (hem.trans (mul_le_mul_of_nonneg_left hint_le (by norm_num))).trans hsq_le
  have htend_sum : Tendsto (fun N : ℕ => ∑ n ∈ Finset.range N, f3 s n) atTop (𝓝 (∑' n : ℕ, f3 s n)) :=
    (summable_f3 s hs).hasSum.tendsto_sum_nat
  have ht0 := nat_pow_mul_exp_tendsto_zero s hs 0 (by norm_num)
  have ht2 := nat_pow_mul_exp_tendsto_zero s hs 2 (by norm_num)
  have ht3 := nat_pow_mul_exp_tendsto_zero s hs 3 (by norm_num)
  have ht4 := nat_pow_mul_exp_tendsto_zero s hs 4 (by norm_num)
  have ht6 := nat_pow6_mul_exp_tendsto_zero s hs
  have htend_all : Tendsto (fun N : ℕ =>
      |(∑ n ∈ Finset.range N, f3 s n) + f3 s N / 2 -
        (3 * (N : ℝ) ^ 2 - 2 * s * (N : ℝ) ^ 4) * Real.exp (-s * (N : ℝ) ^ 2) / 12 +
        ((6 - 54 * s * (N : ℝ) ^ 2 + 48 * s ^ 2 * (N : ℝ) ^ 4 - 8 * s ^ 3 * (N : ℝ) ^ 6) *
          Real.exp (-s * (N : ℝ) ^ 2) - 6) / 720 -
        (1 / (2 * s ^ 2) - ((1 + s * (N : ℝ) ^ 2) / (2 * s ^ 2)) * Real.exp (-s * (N : ℝ) ^ 2))|)
      atTop (𝓝 |∑' n : ℕ, f3 s n - 1 / 120 - 1 / (2 * s ^ 2)|) := by
    have hrew : ∀ N : ℕ,
        (∑ n ∈ Finset.range N, f3 s n) + f3 s N / 2 -
        (3 * (N : ℝ) ^ 2 - 2 * s * (N : ℝ) ^ 4) * Real.exp (-s * (N : ℝ) ^ 2) / 12 +
        ((6 - 54 * s * (N : ℝ) ^ 2 + 48 * s ^ 2 * (N : ℝ) ^ 4 - 8 * s ^ 3 * (N : ℝ) ^ 6) *
          Real.exp (-s * (N : ℝ) ^ 2) - 6) / 720 -
        (1 / (2 * s ^ 2) - ((1 + s * (N : ℝ) ^ 2) / (2 * s ^ 2)) * Real.exp (-s * (N : ℝ) ^ 2)) =
        (∑ n ∈ Finset.range N, f3 s n) - 1 / 120 - 1 / (2 * s ^ 2) +
        (1 / 2) * ((N : ℝ) ^ 3 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (-1 / 4 - 3 * s / 40 + 1 / (2 * s)) * ((N : ℝ) ^ 2 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (s / 6 + s ^ 2 / 15) * ((N : ℝ) ^ 4 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (-s ^ 3 / 90) * ((N : ℝ) ^ 6 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (1 / 120 + 1 / (2 * s ^ 2)) * ((N : ℝ) ^ 0 * Real.exp (-s * (N : ℝ) ^ 2)) := by
      intro N
      have hf3N : f3 s (N : ℝ) = (N : ℝ) ^ 3 * Real.exp (-s * (N : ℝ) ^ 2) := rfl
      rw [hf3N]; simp only [pow_zero, one_mul]; field_simp [ne_of_gt hs]; ring
    simp_rw [hrew]
    have hlim : Tendsto (fun N : ℕ =>
        (∑ n ∈ Finset.range N, f3 s n) - 1 / 120 - 1 / (2 * s ^ 2) +
        (1 / 2) * ((N : ℝ) ^ 3 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (-1 / 4 - 3 * s / 40 + 1 / (2 * s)) * ((N : ℝ) ^ 2 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (s / 6 + s ^ 2 / 15) * ((N : ℝ) ^ 4 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (-s ^ 3 / 90) * ((N : ℝ) ^ 6 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (1 / 120 + 1 / (2 * s ^ 2)) * ((N : ℝ) ^ 0 * Real.exp (-s * (N : ℝ) ^ 2)))
        atTop (𝓝 (∑' n : ℕ, f3 s n - 1 / 120 - 1 / (2 * s ^ 2))) := by
      have h := ((((((htend_sum.sub (tendsto_const_nhds (x := (1 / 120 : ℝ)))).sub
        (tendsto_const_nhds (x := 1 / (2 * s ^ 2)))).add (ht3.const_mul (1 / 2))).add
        (ht2.const_mul (-1 / 4 - 3 * s / 40 + 1 / (2 * s)))).add
        (ht4.const_mul (s / 6 + s ^ 2 / 15))).add (ht6.const_mul (-s ^ 3 / 90))).add
        (ht0.const_mul (1 / 120 + 1 / (2 * s ^ 2)))
      simpa using h
    exact hlim.abs
  exact le_of_tendsto htend_all (Eventually.of_forall hfin)

/-- Scale-invariant 4th-order Seeley–DeWitt coefficient for `D_{S^4_r}²`:
`a₄(S⁴_r) = (88 π² / 45) = (11 / 15) · Vol(S⁴_1)` (matching Gilkey's exact curvature invariant,
independent of `r > 0`). -/
noncomputable def a4S4 : ℝ := 88 * Real.pi ^ 2 / 45

lemma a4S4_pos : 0 < a4S4 := by
  unfold a4S4; have := Real.pi_pos; positivity

/-- **Exact 4th-Order Seeley–DeWitt `a₄` Theorem on `S⁴_r`**:
For every radius `r > 0`, as `t → 0⁺`,
`((4π t)² Z_{S⁴_r}(r, t) - a₀(S⁴_r) - a₂(S⁴_r) t) / t² → a₄(S⁴_r) = 88π²/45`. -/
theorem dirac_S4_seeley_dewitt_a4 (r : ℝ) (hr : 0 < r) :
    Tendsto (fun t : ℝ =>
        ((4 * Real.pi * t) ^ 2 * diracHeatTraceS4 r t - a0S4 r - a2S4 r * t) / t ^ 2)
      (𝓝[>] 0) (𝓝 a4S4) := by
  have hbound : ∀ t : ℝ, 0 < t →
      |((4 * Real.pi * t) ^ 2 * diracHeatTraceS4 r t - a0S4 r - a2S4 r * t) / t ^ 2 - a4S4| ≤
      (64 * Real.pi ^ 2 / 3) * (90 + 59 / 8 : ℝ) * (Real.sqrt t / r) := by
    intro t ht
    set s : ℝ := t / r ^ 2
    have hs : 0 < s := by positivity
    have hsplit : ∑' n : ℕ, (f3 s n - f1 s n) = (∑' n : ℕ, f3 s n) - (∑' n : ℕ, f1 s n) :=
      (summable_f3 s hs).tsum_sub (summable_f1 s hs)
    have h3 := sum_cube_exp_bound5 s hs
    have h1 := sum_lin_exp_bound s hs
    have halg : ((4 * Real.pi * t) ^ 2 * diracHeatTraceS4 r t - a0S4 r - a2S4 r * t) / t ^ 2 -
        a4S4 =
        (64 * Real.pi ^ 2 / 3) *
          ((∑' n : ℕ, f3 s n - 1 / 120 - 1 / (2 * s ^ 2)) -
           (∑' n : ℕ, f1 s n + 1 / 12 - 1 / (2 * s))) := by
      unfold diracHeatTraceS4 a4S4
      rw [hsplit, a0S4_eq r, a2S4_eq r hr]
      have hsr : s = t / r ^ 2 := rfl
      rw [hsr]
      field_simp [ne_of_gt hr, ne_of_gt ht]
      ring
    rw [halg, abs_mul, abs_of_pos (by have := Real.pi_pos; positivity : 0 < 64 * Real.pi ^ 2 / 3)]
    have htri : |(∑' n : ℕ, f3 s n - 1 / 120 - 1 / (2 * s ^ 2)) -
        (∑' n : ℕ, f1 s n + 1 / 12 - 1 / (2 * s))| ≤ (90 + 59 / 8 : ℝ) * Real.sqrt s := by
      have ha := abs_sub (∑' n : ℕ, f3 s n - 1 / 120 - 1 / (2 * s ^ 2))
        (∑' n : ℕ, f1 s n + 1 / 12 - 1 / (2 * s))
      linarith
    have hsq_s : Real.sqrt s = Real.sqrt t / r := by
      simp only [s, Real.sqrt_div (le_of_lt ht), Real.sqrt_sq (le_of_lt hr)]
    calc (64 * Real.pi ^ 2 / 3) *
          |(∑' n : ℕ, f3 s n - 1 / 120 - 1 / (2 * s ^ 2)) -
           (∑' n : ℕ, f1 s n + 1 / 12 - 1 / (2 * s))|
        ≤ (64 * Real.pi ^ 2 / 3) * ((90 + 59 / 8 : ℝ) * Real.sqrt s) :=
          mul_le_mul_of_nonneg_left htri (by positivity)
      _ = (64 * Real.pi ^ 2 / 3) * (90 + 59 / 8 : ℝ) * (Real.sqrt t / r) := by
          rw [hsq_s]; ring
  have hzero : Tendsto (fun t : ℝ =>
      (64 * Real.pi ^ 2 / 3) * (90 + 59 / 8 : ℝ) * (Real.sqrt t / r)) (𝓝[>] 0) (𝓝 0) := by
    have ht_sq : Tendsto (fun t : ℝ => Real.sqrt t) (𝓝[>] 0) (𝓝 0) := by
      simpa using (Real.continuous_sqrt.tendsto 0).mono_left nhdsWithin_le_nhds
    have h := (ht_sq.div_const r).const_mul ((64 * Real.pi ^ 2 / 3) * (90 + 59 / 8 : ℝ))
    simpa using h
  rw [Metric.tendsto_nhds]
  intro ε hε
  have hev := (Metric.tendsto_nhds.mp hzero) ε hε
  filter_upwards [hev, self_mem_nhdsWithin] with t ht_eps ht_pos
  rw [Real.dist_eq] at ht_eps ⊢
  have hnonneg : 0 ≤ (64 * Real.pi ^ 2 / 3) * (90 + 59 / 8 : ℝ) * (Real.sqrt t / r) := by
    have : 0 < t := ht_pos; have := Real.pi_pos; positivity
  rw [sub_zero, abs_of_nonneg hnonneg] at ht_eps
  exact lt_of_le_of_lt (hbound t ht_pos) ht_eps

/-! ## Part 3: Almost-Commutative Product `a₄(S⁴_r × F₁₆)` & Higgs Quartic Potential -/

/-- Internal quartic spectral invariant `Tr₁₆(D_F⁴) = ∑_{j : Fin 16} μ_j⁴ ≥ 0`. -/
def fiberTracePow4 (μ : Fin 16 → ℝ) : ℝ :=
  ∑ j : Fin 16, (μ j) ^ 4

lemma fiberTracePow4_nonneg (μ : Fin 16 → ℝ) : 0 ≤ fiberTracePow4 μ :=
  Finset.sum_nonneg (fun _ _ => by positivity)

lemma fiberTracePow4_pos_of_ne_zero (μ : Fin 16 → ℝ) (j₀ : Fin 16) (hj : μ j₀ ≠ 0) :
    0 < fiberTracePow4 μ := by
  unfold fiberTracePow4
  have hle : (μ j₀) ^ 4 ≤ ∑ j : Fin 16, (μ j) ^ 4 :=
    Finset.single_le_sum (f := fun j => (μ j) ^ 4) (fun j _ => by positivity) (Finset.mem_univ j₀)
  have hpos : 0 < (μ j₀) ^ 4 := by
    have h2 : 0 < (μ j₀) ^ 2 := sq_pos_of_ne_zero hj
    nlinarith
  exact lt_of_lt_of_le hpos hle

/-- Exact 2nd-order Taylor limit for the 16-state internal fiber heat trace:
`(fiberHeatTrace μ t - 16 + t * Tr(D_F²)) / t² → (1/2) Tr(D_F⁴)` as `t → 0⁺`. -/
lemma fiberHeatTrace_quad_tendsto_zero (μ : Fin 16 → ℝ) :
    Tendsto (fun t : ℝ => (fiberHeatTrace μ t - 16 + t * fiberTraceSq μ) / t ^ 2)
      (𝓝[>] 0) (𝓝 ((1 / 2 : ℝ) * fiberTracePow4 μ)) := by
  have hterm : ∀ j : Fin 16,
      Tendsto (fun t : ℝ => (Real.exp (-t * (μ j) ^ 2) - 1 + t * (μ j) ^ 2) / t ^ 2)
        (𝓝[>] 0) (𝓝 ((1 / 2 : ℝ) * (μ j) ^ 4)) := by
    intro j
    have hbound : ∀ t : ℝ, 0 < t →
        |(Real.exp (-t * (μ j) ^ 2) - 1 + t * (μ j) ^ 2) / t ^ 2 - (1 / 2 : ℝ) * (μ j) ^ 4| ≤
        (1 / 6 : ℝ) * (μ j) ^ 6 * t := by
      intro t ht
      set u : ℝ := t * (μ j) ^ 2
      have hu : 0 ≤ u := by positivity
      -- Elementary Taylor sandwich for `exp(-u)` on `u ≥ 0`:
      -- `1 - u + u²/2 - u³/6 ≤ exp(-u) ≤ 1 - u + u²/2`
      have hhi : Real.exp (-u) ≤ 1 - u + u ^ 2 / 2 := by
        have h1 : 0 ≤ u ^ 2 / 2 := by positivity
        have he := exp_ge_taylor3 hu
        -- Wait: prove via `exp(-u) * exp(u) = 1`? Better: `1 - u + u²/2 - exp(-u)` has deriv `-1 + u + exp(-u) ≥ 0`!
        -- Actually even easier: `(1 - u + u²/2) * exp(u) ≥ 1` because `exp(u) ≥ 1 + u + u²/2 + u³/6`?
        -- Wait: `(1 - u + u²/2)(1 + u + u²/2 + u³/6) = 1 + u⁴/12 + u⁵/12 ≥ 1`!!
        have hprod : 1 ≤ (1 - u + u ^ 2 / 2) * Real.exp u := by
          have hpos : 0 ≤ 1 - u + u ^ 2 / 2 := by nlinarith [sq_nonneg (u - 1)]
          calc (1 : ℝ) ≤ (1 - u + u ^ 2 / 2) * (1 + u + u ^ 2 / 2 + u ^ 3 / 6) := by
                have h4 : 0 ≤ u ^ 4 := by positivity
                have h5 : 0 ≤ u ^ 5 := by positivity
                nlinarith
            _ ≤ (1 - u + u ^ 2 / 2) * Real.exp u :=
                mul_le_mul_of_nonneg_left he hpos
        rw [Real.exp_neg, inv_le_iff_one_le_mul₀' (Real.exp_pos u)]
        linarith
      have hlo : 1 - u + u ^ 2 / 2 - u ^ 3 / 6 ≤ Real.exp (-u) := by
        -- `(1 - u + u²/2 - u³/6) * exp(u)`: if LHS ≤ 0, trivial since `exp(-u) > 0`;
        -- Wait: for all `u ≥ 0`, `exp(-u) - (1 - u + u²/2 - u³/6) ≥ 0` via `Real.exp_neg` or `1 - u + u²/2 - u³/6 ≤ 1 / (1 + u + u²/2 + u³/6 + u⁴/24)`?
        -- Actually `(1 - u + u²/2 - u³/6) * (1 + u + u²/2 + u³/6) = 1 - u⁴/12 - u⁵/12 - u⁶/36 ≤ 1`!
        -- Wait: we need `exp(-u) ≥ 1 - u + u²/2 - u³/6`, i.e., `(1 - u + u²/2 - u³/6) * exp(u) ≤ 1`!
        -- No, `exp(u)` grows faster than `1 + u + u²/2 + u³/6`, so we can't use lower bound on `exp(u)`.
        -- Instead use MVT / monotonicity on `[0, u]`: `g(x) = exp(-x) - (1 - x + x²/2 - x³/6)` has `g(0) = 0` and `g'(x) = -exp(-x) + 1 - x + x²/2 ≥ 0` by `hhi`!!
        have hmono : ∀ x ∈ Set.Icc (0 : ℝ) u, 0 ≤ (1 - x + x ^ 2 / 2) - Real.exp (-x) := by
          intro x hx
          have hx0 : 0 ≤ x := hx.1
          have he := exp_ge_taylor3 hx0
          have hpos : 0 ≤ 1 - x + x ^ 2 / 2 := by nlinarith [sq_nonneg (x - 1)]
          have hprod : 1 ≤ (1 - x + x ^ 2 / 2) * Real.exp x := by
            calc (1 : ℝ) ≤ (1 - x + x ^ 2 / 2) * (1 + x + x ^ 2 / 2 + x ^ 3 / 6) := by
                  have h4 : 0 ≤ x ^ 4 := by positivity
                  have h5 : 0 ≤ x ^ 5 := by positivity
                  nlinarith
              _ ≤ (1 - x + x ^ 2 / 2) * Real.exp x := mul_le_mul_of_nonneg_left he hpos
          have hxhi : Real.exp (-x) ≤ 1 - x + x ^ 2 / 2 := by
            rw [Real.exp_neg, inv_le_iff_one_le_mul₀' (Real.exp_pos x)]; linarith
          linarith
        have hderiv : ∀ x ∈ Set.uIcc (0 : ℝ) u,
            HasDerivAt (fun t => Real.exp (-t) - (1 - t + t ^ 2 / 2 - t ^ 3 / 6))
              ((1 - x + x ^ 2 / 2) - Real.exp (-x)) x := by
          intro x _
          have h1 : HasDerivAt (fun t : ℝ => Real.exp (-t)) (-Real.exp (-x)) x := by
            simpa using (hasDerivAt_id x).neg.exp
          have h2 := hasDerivAt_const x (1 : ℝ)
          have h3 := hasDerivAt_id x
          have h4 := (hasDerivAt_pow 2 x).div_const 2
          have h5 := (hasDerivAt_pow 3 x).div_const 6
          have h := h1.sub (((h2.sub h3).add h4).sub h5)
          convert h using 1; ring
        have hc : Continuous (fun x : ℝ => (1 - x + x ^ 2 / 2) - Real.exp (-x)) := by fun_prop
        have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt hderiv (hc.intervalIntegrable 0 u)
        have hint_nn : 0 ≤ ∫ x in (0 : ℝ)..u, ((1 - x + x ^ 2 / 2) - Real.exp (-x)) :=
          intervalIntegral.integral_nonneg hu (fun x hx => hmono x hx)
        simp only [neg_zero, Real.exp_zero, sub_zero, zero_pow (by norm_num : 2 ≠ 0),
          zero_pow (by norm_num : 3 ≠ 0), zero_div, add_zero, sub_self] at hftc
        linarith
      have halg : (Real.exp (-t * (μ j) ^ 2) - 1 + t * (μ j) ^ 2) / t ^ 2 - (1 / 2 : ℝ) * (μ j) ^ 4 =
          (Real.exp (-u) - (1 - u + u ^ 2 / 2)) / t ^ 2 := by
        have hut : -t * (μ j) ^ 2 = -u := by simp [u]
        rw [hut]; simp only [u]; field_simp [ne_of_gt ht]; ring
      rw [halg, abs_div, abs_of_pos (sq_pos_of_pos ht)]
      have habs : |Real.exp (-u) - (1 - u + u ^ 2 / 2)| ≤ u ^ 3 / 6 :=
        abs_le.mpr ⟨by linarith, by linarith⟩
      calc |Real.exp (-u) - (1 - u + u ^ 2 / 2)| / t ^ 2
          ≤ (u ^ 3 / 6) / t ^ 2 := div_le_div_of_nonneg_right habs (le_of_lt (sq_pos_of_pos ht))
        _ = (1 / 6 : ℝ) * (μ j) ^ 6 * t := by simp only [u]; field_simp [ne_of_gt ht]
    have hzero : Tendsto (fun t : ℝ => (1 / 6 : ℝ) * (μ j) ^ 6 * t) (𝓝[>] 0) (𝓝 0) := by
      have ht_id : Tendsto (fun t : ℝ => t) (𝓝[>] 0) (𝓝 0) :=
        tendsto_nhdsWithin_of_tendsto_nhds tendsto_id
      simpa using ht_id.const_mul ((1 / 6 : ℝ) * (μ j) ^ 6)
    rw [Metric.tendsto_nhds]
    intro ε hε
    have hev := (Metric.tendsto_nhds.mp hzero) ε hε
    filter_upwards [hev, self_mem_nhdsWithin] with t ht_eps ht_pos
    rw [Real.dist_eq] at ht_eps ⊢
    have hnn : 0 ≤ (1 / 6 : ℝ) * (μ j) ^ 6 * t := by have : 0 < t := ht_pos; positivity
    rw [sub_zero, abs_of_nonneg hnn] at ht_eps
    exact lt_of_le_of_lt (hbound t ht_pos) ht_eps
  have hsum := tendsto_finsetSum (Finset.univ : Finset (Fin 16)) (fun j _ => hterm j)
  have hlim_eq : ∑ j : Fin 16, (1 / 2 : ℝ) * (μ j) ^ 4 = (1 / 2 : ℝ) * fiberTracePow4 μ := by
    unfold fiberTracePow4; rw [← Finset.mul_sum]
  rw [hlim_eq] at hsum
  refine hsum.congr' ?_
  filter_upwards [self_mem_nhdsWithin] with t ht
  unfold fiberHeatTrace fiberTraceSq
  rw [← Finset.sum_div]
  congr 1
  simp only [Finset.sum_add_distrib, Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ,
    Fintype.card_fin, nsmul_eq_mul, Nat.cast_ofNat, mul_one, ← Finset.mul_sum]

/-- 4th-order Seeley–DeWitt coefficient of the almost-commutative product `S⁴_r × F₁₆`:
`a₄(S⁴_r × F₁₆) = 16 a₄(S⁴_r) - a₂(S⁴_r) Tr(D_F²) + (1/2) a₀(S⁴_r) Tr(D_F⁴)`. -/
noncomputable def a4Product (r : ℝ) (μ : Fin 16 → ℝ) : ℝ :=
  16 * a4S4 - a2S4 r * fiberTraceSq μ + (1 / 2 : ℝ) * a0S4 r * fiberTracePow4 μ

lemma a4Product_decomposition (r : ℝ) (μ : Fin 16 → ℝ) :
    a4Product r μ =
      (1408 * Real.pi ^ 2 / 45) +
      (1 / 3 : ℝ) * scalarCurvatureS4 r * volumeS4 r * fiberTraceSq μ +
      2 * volumeS4 r * fiberTracePow4 μ := by
  unfold a4Product a4S4 a2S4 a0S4
  ring

/-- **Exact Almost-Commutative Product Seeley–DeWitt `a₄` Theorem (Track 23B)**:
For every radius `r > 0` and every internal Dirac spectrum `μ : Fin 16 → ℝ`,
`((4π t)² Z_{S⁴_r × F₁₆}(r, μ, t) - a₀_tot - a₂_tot t) / t² → a₄(S⁴_r × F₁₆)` as `t → 0⁺`. -/
theorem product_S4_F16_seeley_dewitt_a4 (r : ℝ) (hr : 0 < r) (μ : Fin 16 → ℝ) :
    Tendsto (fun t : ℝ =>
        ((4 * Real.pi * t) ^ 2 * productHeatTraceS4F16 r μ t - a0Product r - a2Product r μ * t) /
          t ^ 2)
      (𝓝[>] 0) (𝓝 (a4Product r μ)) := by
  have h1 := (dirac_S4_seeley_dewitt_a4 r hr).mul (fiberHeatTrace_tendsto_zero μ)
  have h2 := (fiberHeatTrace_slope_tendsto_zero μ).const_mul (a2S4 r)
  have h3 := (fiberHeatTrace_quad_tendsto_zero μ).const_mul (a0S4 r)
  have hsum := (h1.add h2).add h3
  have hlim_eq : a4S4 * 16 + a2S4 r * -(fiberTraceSq μ) + a0S4 r * ((1 / 2 : ℝ) * fiberTracePow4 μ) =
      a4Product r μ := by
    unfold a4Product; ring
  rw [hlim_eq] at hsum
  refine hsum.congr' ?_
  filter_upwards [self_mem_nhdsWithin] with t ht
  have htne : t ≠ 0 := ne_of_gt ht
  unfold productHeatTraceS4F16 a0Product a2Product
  field_simp [htne]
  ring

/-! ## Part 4: Chamseddine–Connes Mexican-Hat Higgs Potential & Curvature-Stabilization Dichotomy -/

/-- Full 3-term truncated Chamseddine–Connes spectral action on `S⁴_r × F₁₆`:
`S(r, μ) = f₄ Λ⁴ a₀ + f₂ Λ² a₂ + f₀ a₄`. -/
noncomputable def spectralActionFull (r : ℝ) (μ : Fin 16 → ℝ) (Λ f₄ f₂ f₀ : ℝ) : ℝ :=
  f₄ * Λ ^ 4 * a0Product r + f₂ * Λ ^ 2 * a2Product r μ + f₀ * a4Product r μ

/-- Internal Higgs potential density along `D_F(φ) = φ · D_{F,0}`:
`(S(r, φ·μ₀) - S(r, 0)) / Vol(S⁴_r) = -4 (f₂ Λ² - f₀/r²) Tr(D_{F,0}²) φ² + 2 f₀ Tr(D_{F,0}⁴) φ⁴`. -/
noncomputable def higgsPotentialDensity (r Λ f₂ f₀ : ℝ) (μ₀ : Fin 16 → ℝ) (φ : ℝ) : ℝ :=
  -4 * (f₂ * Λ ^ 2 - f₀ / r ^ 2) * fiberTraceSq μ₀ * φ ^ 2 +
    2 * f₀ * fiberTracePow4 μ₀ * φ ^ 4

lemma spectralAction_internal_density_eq (r Λ f₄ f₂ f₀ : ℝ) (hr : 0 < r) (μ₀ : Fin 16 → ℝ) (φ : ℝ) :
    (spectralActionFull r (fun j => φ * μ₀ j) Λ f₄ f₂ f₀ -
      spectralActionFull r (fun _ => 0) Λ f₄ f₂ f₀) / volumeS4 r =
    higgsPotentialDensity r Λ f₂ f₀ μ₀ φ := by
  have hvol : volumeS4 r ≠ 0 := by
    unfold volumeS4; have := Real.pi_pos; positivity
  have htr2 : fiberTraceSq (fun j => φ * μ₀ j) = φ ^ 2 * fiberTraceSq μ₀ := by
    unfold fiberTraceSq; rw [Finset.mul_sum]; refine Finset.sum_congr rfl (fun j _ => by ring)
  have htr4 : fiberTracePow4 (fun j => φ * μ₀ j) = φ ^ 4 * fiberTracePow4 μ₀ := by
    unfold fiberTracePow4; rw [Finset.mul_sum]; refine Finset.sum_congr rfl (fun j _ => by ring)
  have htr2_0 : fiberTraceSq (fun _ => 0) = 0 := by unfold fiberTraceSq; simp
  have htr4_0 : fiberTracePow4 (fun _ => 0) = 0 := by unfold fiberTracePow4; simp
  unfold spectralActionFull higgsPotentialDensity
  rw [a2Product_eq_curvature_and_mass, a2Product_eq_curvature_and_mass,
      a4Product_decomposition, a4Product_decomposition, htr2, htr4, htr2_0, htr4_0]
  unfold scalarCurvatureS4
  field_simp [ne_of_gt hr, hvol]
  ring

/-- **Chamseddine–Connes Mexican-Hat Higgs Potential & Curvature-Restoration Dichotomy**:
For any `r > 0`, `f₀ > 0`, and non-zero internal Dirac spectrum `μ₀` (`μ₀ j₀ ≠ 0`):
1. **Symmetry breaking (`f₂ Λ² > f₀ / r²`)**: there exists `φ_* > 0` attaining a strictly negative
   global minimum `V(φ_*) < 0 = V(0)`, with `V(φ) ≥ V(φ_*)` for all `φ ∈ ℝ`.
2. **Negative control — curvature-induced symmetry restoration (`f₂ Λ² ≤ f₀ / r²`)**:
   `V(φ) ≥ 0 = V(0)` for all `φ ∈ ℝ`, and `V(φ) = 0 ↔ φ = 0` (unique symmetric vacuum). -/
theorem higgs_potential_symmetry_breaking_dichotomy (r Λ f₂ f₀ : ℝ)
    (_hr : 0 < r) (hf₀ : 0 < f₀) (μ₀ : Fin 16 → ℝ) (j₀ : Fin 16) (hj : μ₀ j₀ ≠ 0) :
    (f₀ / r ^ 2 < f₂ * Λ ^ 2 →
      ∃ φ_star : ℝ, 0 < φ_star ∧
        higgsPotentialDensity r Λ f₂ f₀ μ₀ φ_star < 0 ∧
        ∀ φ : ℝ, higgsPotentialDensity r Λ f₂ f₀ μ₀ φ_star ≤
          higgsPotentialDensity r Λ f₂ f₀ μ₀ φ) ∧
    (f₂ * Λ ^ 2 ≤ f₀ / r ^ 2 →
      (∀ φ : ℝ, 0 ≤ higgsPotentialDensity r Λ f₂ f₀ μ₀ φ) ∧
      (∀ φ : ℝ, higgsPotentialDensity r Λ f₂ f₀ μ₀ φ = 0 ↔ φ = 0)) := by
  have hT2 : 0 < fiberTraceSq μ₀ := fiberTraceSq_pos_of_ne_zero μ₀ j₀ hj
  have hT4 : 0 < fiberTracePow4 μ₀ := fiberTracePow4_pos_of_ne_zero μ₀ j₀ hj
  have hb : 0 < 2 * f₀ * fiberTracePow4 μ₀ := by positivity
  constructor
  · intro hgt
    set α : ℝ := 4 * (f₂ * Λ ^ 2 - f₀ / r ^ 2) * fiberTraceSq μ₀
    set β : ℝ := 2 * f₀ * fiberTracePow4 μ₀
    have hα : 0 < α := by
      have : 0 < f₂ * Λ ^ 2 - f₀ / r ^ 2 := by linarith
      positivity
    have hβ : 0 < β := hb
    set φ_star : ℝ := Real.sqrt (α / (2 * β))
    have hφpos : 0 < φ_star := Real.sqrt_pos.mpr (by positivity)
    have hφsq : φ_star ^ 2 = α / (2 * β) := Real.sq_sqrt (by positivity)
    refine ⟨φ_star, hφpos, ?_, ?_⟩
    · have hval : higgsPotentialDensity r Λ f₂ f₀ μ₀ φ_star = -(α ^ 2 / (4 * β)) := by
        have hdef : higgsPotentialDensity r Λ f₂ f₀ μ₀ φ_star =
            -α * φ_star ^ 2 + β * φ_star ^ 4 := by
          unfold higgsPotentialDensity; simp only [α, β]; ring
        have hφ4 : φ_star ^ 4 = (φ_star ^ 2) ^ 2 := by ring
        rw [hdef, hφ4, hφsq]
        field_simp [ne_of_gt hβ]
        ring
      rw [hval]
      have : 0 < α ^ 2 / (4 * β) := by positivity
      linarith
    · intro φ
      have hcomp : higgsPotentialDensity r Λ f₂ f₀ μ₀ φ -
          higgsPotentialDensity r Λ f₂ f₀ μ₀ φ_star =
          β * (φ ^ 2 - α / (2 * β)) ^ 2 := by
        have hdef1 : higgsPotentialDensity r Λ f₂ f₀ μ₀ φ = -α * φ ^ 2 + β * φ ^ 4 := by
          unfold higgsPotentialDensity; simp only [α, β]; ring
        have hdef2 : higgsPotentialDensity r Λ f₂ f₀ μ₀ φ_star =
            -α * φ_star ^ 2 + β * φ_star ^ 4 := by
          unfold higgsPotentialDensity; simp only [α, β]; ring
        have hφ4 : φ_star ^ 4 = (φ_star ^ 2) ^ 2 := by ring
        rw [hdef1, hdef2, hφ4, hφsq]
        field_simp [ne_of_gt hβ]
        ring
      have hnn : 0 ≤ β * (φ ^ 2 - α / (2 * β)) ^ 2 := by positivity
      linarith
  · intro hle
    have hc : 0 ≤ -4 * (f₂ * Λ ^ 2 - f₀ / r ^ 2) * fiberTraceSq μ₀ := by
      have : f₂ * Λ ^ 2 - f₀ / r ^ 2 ≤ 0 := by linarith
      nlinarith
    refine ⟨?_, ?_⟩
    · intro φ
      unfold higgsPotentialDensity
      have h1 : 0 ≤ (-4 * (f₂ * Λ ^ 2 - f₀ / r ^ 2) * fiberTraceSq μ₀) * φ ^ 2 :=
        mul_nonneg hc (sq_nonneg φ)
      have h2 : 0 ≤ (2 * f₀ * fiberTracePow4 μ₀) * φ ^ 4 := by positivity
      linarith
    · intro φ
      constructor
      · intro hzero
        unfold higgsPotentialDensity at hzero
        have h1 : 0 ≤ (-4 * (f₂ * Λ ^ 2 - f₀ / r ^ 2) * fiberTraceSq μ₀) * φ ^ 2 :=
          mul_nonneg hc (sq_nonneg φ)
        have h2 : (2 * f₀ * fiberTracePow4 μ₀) * φ ^ 4 ≤ 0 := by linarith
        have h3 : φ ^ 4 ≤ 0 := by nlinarith
        have h4 : φ ^ 4 = 0 := le_antisymm h3 (by positivity)
        exact (pow_eq_zero_iff (by norm_num : 4 ≠ 0)).mp h4
      · intro h0
        subst h0
        unfold higgsPotentialDensity
        ring

end D0.GRClosure.CurvedSpectralActionA4
