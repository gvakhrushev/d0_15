import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.PSeries
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Topology.Algebra.InfiniteSum.Basic
import Mathlib.Topology.Algebra.InfiniteSum.Order
import Mathlib.Topology.Algebra.InfiniteSum.Real
import Mathlib.Tactic

/-!
# Track 20B: Curved 4-Sphere (`S^4_r`) Dirac Heat-Trace & Non-Zero Seeley–DeWitt Curvature Coefficient `a_2`

On the flat 4-torus `𝕋^4`, scalar curvature vanishes (`R ≡ 0`), so the Seeley–DeWitt curvature
coefficient `a_2 = 0` and the spectral action produces no Einstein–Hilbert term.

This module closes that flat-geometry gap by proving the exact heat-trace asymptotics of the
squared Dirac operator `D_{S^4_r}^2` on the round 4-sphere `S^4_r` of radius `r > 0`
(scalar curvature `R = 12 / r^2 > 0`, volume `Vol(S^4_r) = (8π^2 / 3) r^4`):

1. **Exact Dirac spectrum on `S^4_r`**: eigenvalues `μ_n = n^2 / r^2` (`n ≥ 2`) with exact
   spinor multiplicity `m(n) = (4/3)(n^3 - n)` (vanishing at `n = 0, 1`), giving
   `Z_{S^4}(r, t) = (4/3) ∑'_{n : ℕ} (n^3 - n) exp(-(t / r^2) n^2)`.
2. **Exact 3rd-order Euler–Maclaurin Peano formula** (`euler_maclaurin_step`, `euler_maclaurin_finite_bound`)
   via a single Fundamental Theorem of Calculus identity on `[a, a+1]` with the cubic Bernoulli
   polynomial `B_3(u) = u^3 - (3/2)u^2 + (1/2)u`, `|B_3(u)/6| ≤ 1/48`.
3. **Explicit non-asymptotic quantitative bounds** for all `s > 0`:
   - `|∑' n, n^3 exp(-s n^2) - 1/(2 s^2)| ≤ (441 / 8) / √s` (`sum_cube_exp_bound`),
   - `|∑' n, n exp(-s n^2) + 1/12 - 1/(2 s)| ≤ (59 / 8) * √s` (`sum_lin_exp_bound`).
4. **Exact non-zero Seeley–DeWitt Einstein–Hilbert coefficient**:
   - `a_0(S^4_r) = 4 Vol(S^4_r) = (32π^2 / 3) r^4 > 0`,
   - `a_2(S^4_r) = -(1/3) R(S^4_r) Vol(S^4_r) = -(32π^2 / 3) r^2 ≠ 0`,
   - `Tendsto (fun t => ((4π t)^2 * Z_{S^4}(r, t) - a_0(S^4_r)) / t) (𝓝[>] 0) (𝓝 (a_2(S^4_r)))`
     (`dirac_S4_seeley_dewitt_a2`).
5. **Sharp flat-limit negative control**: `a_2(S^4_r) / Vol(S^4_r) = -4 / r^2 → 0` as `r → ∞`
   (`flat_limit_curvature_density_zero`), explaining why flat `𝕋^4` has `a_2 = 0` and why
   non-zero curvature `R ≠ 0` is necessary and sufficient for a non-vanishing Einstein–Hilbert term.
-/

namespace D0.GRClosure.SeeleyDeWittCurvature

open Filter Topology MeasureTheory
open scoped BigOperators

/-! ### 1. Elementary Exponential-Polynomial Bounds and Integral Domination -/

/-- For all `u ≥ 0`, `exp u ≥ 1 + u + u^2 / 2 + u^3 / 6` (elementary Taylor lower bound). -/
lemma exp_ge_taylor3 {u : ℝ} (hu : 0 ≤ u) :
    1 + u + u ^ 2 / 2 + u ^ 3 / 6 ≤ Real.exp u := by
  have h := Real.sum_le_exp_of_nonneg hu 4
  simp [Finset.sum_range_succ, Nat.factorial] at h
  linarith

/-- For `u ≥ 0`, `u * exp(-u) ≤ 1`. -/
lemma mul_exp_neg_le_one {u : ℝ} (_hu : 0 ≤ u) : u * Real.exp (-u) ≤ 1 := by
  rw [Real.exp_neg, mul_inv_le_iff₀ (Real.exp_pos u), one_mul]
  linarith [Real.add_one_le_exp u]

/-- For `u ≥ 0`, `u^2 * exp(-u) ≤ 2`. -/
lemma sq_mul_exp_neg_le_two {u : ℝ} (hu : 0 ≤ u) : u ^ 2 * Real.exp (-u) ≤ 2 := by
  rw [Real.exp_neg, mul_inv_le_iff₀ (Real.exp_pos u)]
  have h := exp_ge_taylor3 hu
  nlinarith

/-- For `u ≥ 0`, `u^3 * exp(-u) ≤ 6`. -/
lemma cube_mul_exp_neg_le_six {u : ℝ} (hu : 0 ≤ u) : u ^ 3 * Real.exp (-u) ≤ 6 := by
  rw [Real.exp_neg, mul_inv_le_iff₀ (Real.exp_pos u)]
  have h := exp_ge_taylor3 hu
  nlinarith

/-- Elementary Gaussian integral upper bound on `[0, N]` without invoking `∫ exp(-x^2)`:
`∫_0^N exp(-(s/2) x^2) dx ≤ 3 / √s` for all `s > 0`, `N ≥ 0`. -/
lemma integral_exp_half_le (s : ℝ) (hs : 0 < s) (N : ℝ) (hN : 0 ≤ N) :
    ∫ x in (0 : ℝ)..N, Real.exp (-(s / 2) * x ^ 2) ≤ 3 / Real.sqrt s := by
  have hsq : 0 < Real.sqrt s := Real.sqrt_pos.mpr hs
  have hcont : Continuous (fun x : ℝ => Real.exp (-(s / 2) * x ^ 2)) := by fun_prop
  let c : ℝ := 1 / Real.sqrt s
  have hc_pos : 0 < c := by positivity
  by_cases hNc : N ≤ c
  · calc ∫ x in (0 : ℝ)..N, Real.exp (-(s / 2) * x ^ 2)
        ≤ ∫ _x in (0 : ℝ)..N, (1 : ℝ) := by
          apply intervalIntegral.integral_mono_on hN (hcont.intervalIntegrable 0 N) (continuous_const.intervalIntegrable 0 N)
          intro x _
          exact Real.exp_le_one_iff.mpr (by nlinarith [sq_nonneg x])
      _ = N := by simp
      _ ≤ c := hNc
      _ ≤ 3 / Real.sqrt s := by
          change 1 / Real.sqrt s ≤ 3 / Real.sqrt s
          exact div_le_div_of_nonneg_right (by norm_num) (le_of_lt hsq)
  · push Not at hNc
    have hsplit : (∫ x in (0 : ℝ)..N, Real.exp (-(s / 2) * x ^ 2)) =
        (∫ x in (0 : ℝ)..c, Real.exp (-(s / 2) * x ^ 2)) +
        (∫ x in c..N, Real.exp (-(s / 2) * x ^ 2)) :=
      (intervalIntegral.integral_add_adjacent_intervals
        (hcont.intervalIntegrable 0 c) (hcont.intervalIntegrable c N)).symm
    have hpart1 : ∫ x in (0 : ℝ)..c, Real.exp (-(s / 2) * x ^ 2) ≤ c := by
      calc ∫ x in (0 : ℝ)..c, Real.exp (-(s / 2) * x ^ 2)
          ≤ ∫ _x in (0 : ℝ)..c, (1 : ℝ) := by
            apply intervalIntegral.integral_mono_on (le_of_lt hc_pos)
              (hcont.intervalIntegrable 0 c) (continuous_const.intervalIntegrable 0 c)
            intro x _
            exact Real.exp_le_one_iff.mpr (by nlinarith [sq_nonneg x])
        _ = c := by simp
    have hdom_cont : ContinuousOn (fun x : ℝ => (2 / s) * x⁻¹ ^ 2) (Set.uIcc c N) := by
      apply ContinuousOn.mul continuousOn_const
      apply ContinuousOn.pow
      apply continuousOn_inv₀.mono
      intro x hx
      rw [Set.uIcc_of_le (le_of_lt hNc)] at hx
      exact ne_of_gt (lt_of_lt_of_le hc_pos hx.1)
    have hpart2 : ∫ x in c..N, Real.exp (-(s / 2) * x ^ 2) ≤ 2 / Real.sqrt s := by
      have hmono : ∫ x in c..N, Real.exp (-(s / 2) * x ^ 2) ≤
          ∫ x in c..N, (2 / s) * x⁻¹ ^ 2 := by
        apply intervalIntegral.integral_mono_on (le_of_lt hNc)
          (hcont.intervalIntegrable c N) hdom_cont.intervalIntegrable
        intro x hx
        have hxpos : 0 < x := lt_of_lt_of_le hc_pos hx.1
        have hu : 0 ≤ (s / 2) * x ^ 2 := by positivity
        have h1 : (s / 2) * x ^ 2 * Real.exp (-((s / 2) * x ^ 2)) ≤ 1 := mul_exp_neg_le_one hu
        have hden : 0 < (s / 2) * x ^ 2 := by positivity
        have h2 : Real.exp (-(s / 2) * x ^ 2) ≤ ((s / 2) * x ^ 2)⁻¹ := by
          rw [inv_eq_one_div, le_div_iff₀ hden, mul_comm,
              show -(s / 2) * x ^ 2 = -((s / 2) * x ^ 2) by ring]
          exact h1
        calc Real.exp (-(s / 2) * x ^ 2) ≤ ((s / 2) * x ^ 2)⁻¹ := h2
          _ = (2 / s) * x⁻¹ ^ 2 := by field_simp [ne_of_gt hs, ne_of_gt hxpos]
      have hftc : ∫ x in c..N, (2 / s) * x⁻¹ ^ 2 = (2 / s) * (c⁻¹ - N⁻¹) := by
        have hderiv : ∀ x ∈ Set.uIcc c N,
            HasDerivAt (fun t : ℝ => -(2 / s) * t⁻¹) ((2 / s) * x⁻¹ ^ 2) x := by
          intro x hx
          rw [Set.uIcc_of_le (le_of_lt hNc)] at hx
          have hxne : x ≠ 0 := ne_of_gt (lt_of_lt_of_le hc_pos hx.1)
          have h := ((hasDerivAt_id x).inv hxne).const_mul (-(2 / s))
          convert h using 1
          simp only [id_eq]; field_simp [hxne]
        rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hderiv hdom_cont.intervalIntegrable]
        ring
      have hNpos : 0 < N := lt_trans hc_pos hNc
      have hcinv : c⁻¹ = Real.sqrt s := by simp [c]
      calc ∫ x in c..N, Real.exp (-(s / 2) * x ^ 2)
          ≤ (2 / s) * (c⁻¹ - N⁻¹) := hmono.trans_eq hftc
        _ ≤ (2 / s) * c⁻¹ := by
            apply mul_le_mul_of_nonneg_left _ (by positivity)
            linarith [inv_pos.mpr hNpos]
        _ = 2 / Real.sqrt s := by
            rw [hcinv]
            have hsq2 : Real.sqrt s * Real.sqrt s = s := Real.mul_self_sqrt (le_of_lt hs)
            field_simp [ne_of_gt hs, ne_of_gt hsq]
            nlinarith
    rw [hsplit]
    have hc_eq : c = 1 / Real.sqrt s := rfl
    linarith [show 1 / Real.sqrt s + 2 / Real.sqrt s = 3 / Real.sqrt s by ring]

/-! ### 2. Exact 3rd-Order Euler–Maclaurin Peano Formula -/

/-- Cubic Bernoulli polynomial `B_3(u) = u^3 - (3/2)u^2 + (1/2)u`. -/
noncomputable def B3 (u : ℝ) : ℝ := u ^ 3 - (3 / 2 : ℝ) * u ^ 2 + (1 / 2 : ℝ) * u

/-- Sharp bound `|B_3(u) / 6| ≤ 1 / 48` on `[0, 1]`. -/
lemma abs_B3_div_six_le {u : ℝ} (hu0 : 0 ≤ u) (hu1 : u ≤ 1) :
    |B3 u / 6| ≤ 1 / 48 := by
  have hfac : B3 u = -(u * (1 - u) * (u - 1 / 2)) := by unfold B3; ring
  have h1 : 0 ≤ u * (1 - u) := mul_nonneg hu0 (by linarith)
  have h2 : u * (1 - u) ≤ 1 / 4 := by nlinarith [sq_nonneg (u - 1 / 2)]
  have h3 : |u - 1 / 2| ≤ 1 / 2 := abs_le.mpr ⟨by linarith, by linarith⟩
  have hB : |B3 u| ≤ 1 / 8 := by
    rw [hfac, abs_neg, abs_mul, abs_of_nonneg h1]
    nlinarith
  rw [abs_div, abs_of_pos (by norm_num : (0 : ℝ) < 6)]
  linarith

/-- **One-step 3rd-order Euler–Maclaurin Peano identity** on `[a, a+1]`:
`(f(a) + f(a+1))/2 - (f'(a+1) - f'(a))/12 = ∫_0^1 f(a+u) du + ∫_0^1 (B_3(u)/6) f'''(a+u) du`. -/
theorem euler_maclaurin_step (f f' f'' f''' : ℝ → ℝ) (a : ℝ)
    (hf1 : ∀ x, HasDerivAt f (f' x) x)
    (hf2 : ∀ x, HasDerivAt f' (f'' x) x)
    (hf3 : ∀ x, HasDerivAt f'' (f''' x) x)
    (hc0 : Continuous f) (hc3 : Continuous f''') :
    (f a + f (a + 1)) / 2 - (f' (a + 1) - f' a) / 12 =
      (∫ u in (0 : ℝ)..1, f (a + u)) +
      (∫ u in (0 : ℝ)..1, (B3 u / 6) * f''' (a + u)) := by
  let F : ℝ → ℝ := fun u =>
    (B3 u / 6) * f'' (a + u) -
    ((3 * u ^ 2 - 3 * u + 1 / 2) / 6) * f' (a + u) +
    ((6 * u - 3) / 6) * f (a + u)
  have hshift : ∀ u : ℝ, HasDerivAt (fun t : ℝ => a + t) 1 u := fun u => by
    simpa using (hasDerivAt_const u a).add (hasDerivAt_id u)
  have hderivF : ∀ u ∈ Set.uIcc (0 : ℝ) 1,
      HasDerivAt F (f (a + u) + (B3 u / 6) * f''' (a + u)) u := by
    intro u _
    have hB1 : HasDerivAt (fun t => B3 t / 6) ((3 * u ^ 2 - 3 * u + 1 / 2) / 6) u := by
      have h1 : HasDerivAt (fun t : ℝ => t ^ 3) (3 * u ^ 2) u := by
        simpa using hasDerivAt_pow 3 u
      have h2 : HasDerivAt (fun t : ℝ => (3 / 2 : ℝ) * t ^ 2) (3 * u) u := by
        have h := (hasDerivAt_pow 2 u).const_mul (3 / 2 : ℝ)
        convert h using 1; ring
      have h3 : HasDerivAt (fun t : ℝ => (1 / 2 : ℝ) * t) (1 / 2) u := by
        have h := (hasDerivAt_id u).const_mul (1 / 2 : ℝ)
        convert h using 1; ring
      have hB : HasDerivAt B3 (3 * u ^ 2 - 3 * u + 1 / 2) u := (h1.sub h2).add h3
      exact hB.div_const 6
    have hB2 : HasDerivAt (fun t => (3 * t ^ 2 - 3 * t + 1 / 2) / 6) ((6 * u - 3) / 6) u := by
      have h1 : HasDerivAt (fun t : ℝ => 3 * t ^ 2) (6 * u) u := by
        have h := (hasDerivAt_pow 2 u).const_mul (3 : ℝ)
        convert h using 1; ring
      have h2 : HasDerivAt (fun t : ℝ => 3 * t) 3 u := by
        have h := (hasDerivAt_id u).const_mul (3 : ℝ)
        convert h using 1; ring
      have h3 : HasDerivAt (fun _ : ℝ => (1 / 2 : ℝ)) 0 u := hasDerivAt_const u (1 / 2 : ℝ)
      have h := ((h1.sub h2).add h3).div_const 6
      convert h using 1; ring
    have hB3 : HasDerivAt (fun t => (6 * t - 3) / 6) 1 u := by
      have h1 : HasDerivAt (fun t : ℝ => 6 * t) 6 u := by
        have h := (hasDerivAt_id u).const_mul (6 : ℝ)
        convert h using 1; ring
      have h := (h1.sub (hasDerivAt_const u (3 : ℝ))).div_const 6
      convert h using 1; norm_num
    have hfa : HasDerivAt (fun t => f (a + t)) (f' (a + u)) u := by
      simpa using (hf1 (a + u)).comp u (hshift u)
    have hf'a : HasDerivAt (fun t => f' (a + t)) (f'' (a + u)) u := by
      simpa using (hf2 (a + u)).comp u (hshift u)
    have hf''a : HasDerivAt (fun t => f'' (a + t)) (f''' (a + u)) u := by
      simpa using (hf3 (a + u)).comp u (hshift u)
    have htot := ((hB1.mul hf''a).sub (hB2.mul hf'a)).add (hB3.mul hfa)
    convert htot using 1
    ring
  have hc_rhs : Continuous (fun u : ℝ => f (a + u) + (B3 u / 6) * f''' (a + u)) := by
    have hBcont : Continuous B3 := by unfold B3; fun_prop
    exact (hc0.comp (continuous_const.add continuous_id)).add
      ((hBcont.div_const 6).mul (hc3.comp (continuous_const.add continuous_id)))
  have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt hderivF (hc_rhs.intervalIntegrable 0 1)
  have hc1 : Continuous (fun u : ℝ => f (a + u)) := by fun_prop
  have hc2 : Continuous (fun u : ℝ => (B3 u / 6) * f''' (a + u)) := by unfold B3; fun_prop
  have hadd := intervalIntegral.integral_add (μ := volume)
    (hc1.intervalIntegrable 0 1) (hc2.intervalIntegrable 0 1)
  rw [hadd] at hftc
  have hF10 : F 1 - F 0 = (f a + f (a + 1)) / 2 - (f' (a + 1) - f' a) / 12 := by
    simp only [F, B3, add_zero]
    ring
  linarith

/-- **Finite-N 3rd-order Euler–Maclaurin error bound**:
For any `C^3` function `f` with `f(0) = 0`,
`|(∑_{n ∈ range N} f n) + f(N)/2 - (f'(N) - f'(0))/12 - ∫_0^N f(x) dx| ≤ (1/48) ∫_0^N |f'''(x)| dx`. -/
theorem euler_maclaurin_finite_bound (f f' f'' f''' : ℝ → ℝ)
    (hf1 : ∀ x, HasDerivAt f (f' x) x)
    (hf2 : ∀ x, HasDerivAt f' (f'' x) x)
    (hf3 : ∀ x, HasDerivAt f'' (f''' x) x)
    (hc0 : Continuous f) (hc3 : Continuous f''') (hf0 : f 0 = 0) (N : ℕ) :
    |(∑ n ∈ Finset.range N, f n) + f N / 2 - (f' N - f' 0) / 12 -
      ∫ x in (0 : ℝ)..(N : ℝ), f x| ≤
    (1 / 48 : ℝ) * ∫ x in (0 : ℝ)..(N : ℝ), |f''' x| := by
  induction N with
  | zero =>
    simp [hf0]
  | succ N ih =>
    have hstep := euler_maclaurin_step f f' f'' f''' (N : ℝ) hf1 hf2 hf3 hc0 hc3
    have hint_shift : ∫ u in (0 : ℝ)..1, f ((N : ℝ) + u) =
        ∫ x in (N : ℝ)..((N + 1 : ℕ) : ℝ), f x := by
      have h := intervalIntegral.integral_comp_add_left f (N : ℝ) (a := (0 : ℝ)) (b := 1)
      simp only [add_zero] at h; rw [Nat.cast_succ]; exact h
    have hint_f : ∫ x in (0 : ℝ)..((N + 1 : ℕ) : ℝ), f x =
        (∫ x in (0 : ℝ)..(N : ℝ), f x) + ∫ x in (N : ℝ)..((N + 1 : ℕ) : ℝ), f x :=
      (intervalIntegral.integral_add_adjacent_intervals
        (hc0.intervalIntegrable 0 (N : ℝ)) (hc0.intervalIntegrable (N : ℝ) ((N + 1 : ℕ) : ℝ))).symm
    have hint_abs : ∫ x in (0 : ℝ)..((N + 1 : ℕ) : ℝ), |f''' x| =
        (∫ x in (0 : ℝ)..(N : ℝ), |f''' x|) + ∫ x in (N : ℝ)..((N + 1 : ℕ) : ℝ), |f''' x| :=
      (intervalIntegral.integral_add_adjacent_intervals
        (hc3.abs.intervalIntegrable 0 (N : ℝ)) (hc3.abs.intervalIntegrable (N : ℝ) ((N + 1 : ℕ) : ℝ))).symm
    have hrem : |∫ u in (0 : ℝ)..1, (B3 u / 6) * f''' ((N : ℝ) + u)| ≤
        (1 / 48 : ℝ) * ∫ x in (N : ℝ)..((N + 1 : ℕ) : ℝ), |f''' x| := by
      have hshift3 : ∫ u in (0 : ℝ)..1, |f''' ((N : ℝ) + u)| =
          ∫ x in (N : ℝ)..((N + 1 : ℕ) : ℝ), |f''' x| := by
        have h := intervalIntegral.integral_comp_add_left (fun x => |f''' x|) (N : ℝ)
          (a := (0 : ℝ)) (b := 1)
        simp only [add_zero] at h; rw [Nat.cast_succ]; exact h
      rw [← hshift3, ← intervalIntegral.integral_const_mul]
      calc |∫ u in (0 : ℝ)..1, (B3 u / 6) * f''' ((N : ℝ) + u)|
          ≤ ∫ u in (0 : ℝ)..1, |(B3 u / 6) * f''' ((N : ℝ) + u)| :=
            intervalIntegral.abs_integral_le_integral_abs (by norm_num)
        _ ≤ ∫ u in (0 : ℝ)..1, (1 / 48 : ℝ) * |f''' ((N : ℝ) + u)| := by
            apply intervalIntegral.integral_mono_on (by norm_num)
            · have hBcont : Continuous B3 := by unfold B3; fun_prop
              exact (((hBcont.div_const 6).mul
                (hc3.comp (continuous_const.add continuous_id))).abs).intervalIntegrable 0 1
            · exact (continuous_const.mul
                (hc3.comp (continuous_const.add continuous_id)).abs).intervalIntegrable 0 1
            · intro u hu
              rw [abs_mul]
              exact mul_le_mul_of_nonneg_right (abs_B3_div_six_le hu.1 hu.2) (abs_nonneg _)
    have hsplit_eq :
        (∑ n ∈ Finset.range (N + 1), f n) + f (N + 1 : ℕ) / 2 - (f' (N + 1 : ℕ) - f' 0) / 12 -
          ∫ x in (0 : ℝ)..((N + 1 : ℕ) : ℝ), f x =
        ((∑ n ∈ Finset.range N, f n) + f N / 2 - (f' N - f' 0) / 12 -
          ∫ x in (0 : ℝ)..(N : ℝ), f x) +
        ∫ u in (0 : ℝ)..1, (B3 u / 6) * f''' ((N : ℝ) + u) := by
      rw [Finset.sum_range_succ, hint_f, ← hint_shift]
      have hcast : ((N + 1 : ℕ) : ℝ) = (N : ℝ) + 1 := Nat.cast_succ N
      rw [hcast]
      linarith
    rw [hsplit_eq, hint_abs, mul_add]
    exact (abs_add_le _ _).trans (add_le_add ih hrem)

/-! ### 3. Quantitative Bounds for `S_3(s) = ∑' n, n^3 exp(-s n^2)` and `S_1(s) = ∑' n, n exp(-s n^2)` -/

/-- `f_3(s, x) = x^3 exp(-s x^2)`. -/
noncomputable def f3 (s x : ℝ) : ℝ := x ^ 3 * Real.exp (-s * x ^ 2)

/-- `f_1(s, x) = x exp(-s x^2)`. -/
noncomputable def f1 (s x : ℝ) : ℝ := x * Real.exp (-s * x ^ 2)

lemma f3_derivs (s : ℝ) :
    (∀ x, HasDerivAt (f3 s) ((3 * x ^ 2 - 2 * s * x ^ 4) * Real.exp (-s * x ^ 2)) x) ∧
    (∀ x, HasDerivAt (fun t => (3 * t ^ 2 - 2 * s * t ^ 4) * Real.exp (-s * t ^ 2))
      ((6 * x - 14 * s * x ^ 3 + 4 * s ^ 2 * x ^ 5) * Real.exp (-s * x ^ 2)) x) ∧
    (∀ x, HasDerivAt (fun t => (6 * t - 14 * s * t ^ 3 + 4 * s ^ 2 * t ^ 5) * Real.exp (-s * t ^ 2))
      ((6 - 54 * s * x ^ 2 + 48 * s ^ 2 * x ^ 4 - 8 * s ^ 3 * x ^ 6) * Real.exp (-s * x ^ 2)) x) := by
  have hexp : ∀ x, HasDerivAt (fun t => Real.exp (-s * t ^ 2)) (-2 * s * x * Real.exp (-s * x ^ 2)) x := by
    intro x
    have h1 : HasDerivAt (fun t : ℝ => -s * t ^ 2) (-2 * s * x) x := by
      have h := (hasDerivAt_pow 2 x).const_mul (-s)
      convert h using 1; ring
    have h2 := h1.exp
    convert h2 using 1; ring
  refine ⟨?_, ?_, ?_⟩
  · intro x
    have h := (hasDerivAt_pow 3 x).mul (hexp x)
    convert h using 1; ring
  · intro x
    have hp : HasDerivAt (fun t : ℝ => 3 * t ^ 2 - 2 * s * t ^ 4) (6 * x - 8 * s * x ^ 3) x := by
      have h1 := (hasDerivAt_pow 2 x).const_mul (3 : ℝ)
      have h2 := (hasDerivAt_pow 4 x).const_mul (2 * s)
      convert h1.sub h2 using 1; ring
    have h := hp.mul (hexp x)
    convert h using 1; ring
  · intro x
    have hp : HasDerivAt (fun t : ℝ => 6 * t - 14 * s * t ^ 3 + 4 * s ^ 2 * t ^ 5)
        (6 - 42 * s * x ^ 2 + 20 * s ^ 2 * x ^ 4) x := by
      have h1 := (hasDerivAt_id x).const_mul (6 : ℝ)
      have h2 := (hasDerivAt_pow 3 x).const_mul (14 * s)
      have h3 := (hasDerivAt_pow 5 x).const_mul (4 * s ^ 2)
      convert (h1.sub h2).add h3 using 1; ring
    have h := hp.mul (hexp x)
    convert h using 1; ring

lemma f1_derivs (s : ℝ) :
    (∀ x, HasDerivAt (f1 s) ((1 - 2 * s * x ^ 2) * Real.exp (-s * x ^ 2)) x) ∧
    (∀ x, HasDerivAt (fun t => (1 - 2 * s * t ^ 2) * Real.exp (-s * t ^ 2))
      ((-6 * s * x + 4 * s ^ 2 * x ^ 3) * Real.exp (-s * x ^ 2)) x) ∧
    (∀ x, HasDerivAt (fun t => (-6 * s * t + 4 * s ^ 2 * t ^ 3) * Real.exp (-s * t ^ 2))
      ((-6 * s + 24 * s ^ 2 * x ^ 2 - 8 * s ^ 3 * x ^ 4) * Real.exp (-s * x ^ 2)) x) := by
  have hexp : ∀ x, HasDerivAt (fun t => Real.exp (-s * t ^ 2)) (-2 * s * x * Real.exp (-s * x ^ 2)) x := by
    intro x
    have h1 : HasDerivAt (fun t : ℝ => -s * t ^ 2) (-2 * s * x) x := by
      have h := (hasDerivAt_pow 2 x).const_mul (-s)
      convert h using 1; ring
    have h2 := h1.exp
    convert h2 using 1; ring
  refine ⟨?_, ?_, ?_⟩
  · intro x
    have h := (hasDerivAt_id x).mul (hexp x)
    convert h using 1; simp only [id_eq]; ring
  · intro x
    have hp : HasDerivAt (fun t : ℝ => 1 - 2 * s * t ^ 2) (-4 * s * x) x := by
      have h := (hasDerivAt_const x (1 : ℝ)).sub ((hasDerivAt_pow 2 x).const_mul (2 * s))
      convert h using 1; ring
    have h := hp.mul (hexp x)
    convert h using 1; ring
  · intro x
    have hp : HasDerivAt (fun t : ℝ => -6 * s * t + 4 * s ^ 2 * t ^ 3)
        (-6 * s + 12 * s ^ 2 * x ^ 2) x := by
      have h1 := (hasDerivAt_id x).const_mul (-6 * s)
      have h2 := (hasDerivAt_pow 3 x).const_mul (4 * s ^ 2)
      convert h1.add h2 using 1; ring
    have h := hp.mul (hexp x)
    convert h using 1; ring

lemma integral_f3 (s : ℝ) (hs : 0 < s) (N : ℝ) :
    ∫ x in (0 : ℝ)..N, f3 s x =
      1 / (2 * s ^ 2) - ((1 + s * N ^ 2) / (2 * s ^ 2)) * Real.exp (-s * N ^ 2) := by
  have hderiv : ∀ x ∈ Set.uIcc (0 : ℝ) N,
      HasDerivAt (fun t => -((1 + s * t ^ 2) / (2 * s ^ 2)) * Real.exp (-s * t ^ 2)) (f3 s x) x := by
    intro x _
    have h1 : HasDerivAt (fun t : ℝ => -((1 + s * t ^ 2) / (2 * s ^ 2))) (-(x / s)) x := by
      have h := (((hasDerivAt_const x (1 : ℝ)).add ((hasDerivAt_pow 2 x).const_mul s)).div_const (2 * s ^ 2)).neg
      convert h using 1
      field_simp [ne_of_gt hs]; ring
    have h2 : HasDerivAt (fun t => Real.exp (-s * t ^ 2)) (-2 * s * x * Real.exp (-s * x ^ 2)) x := by
      have h := ((hasDerivAt_pow 2 x).const_mul (-s)).exp
      convert h using 1; ring
    have h := h1.mul h2
    convert h using 1
    unfold f3
    field_simp [ne_of_gt hs]; ring
  have hc : Continuous (f3 s) := by unfold f3; fun_prop
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hderiv (hc.intervalIntegrable 0 N)]
  simp; ring

lemma integral_f1 (s : ℝ) (hs : 0 < s) (N : ℝ) :
    ∫ x in (0 : ℝ)..N, f1 s x = 1 / (2 * s) - (1 / (2 * s)) * Real.exp (-s * N ^ 2) := by
  have hderiv : ∀ x ∈ Set.uIcc (0 : ℝ) N,
      HasDerivAt (fun t => -(1 / (2 * s)) * Real.exp (-s * t ^ 2)) (f1 s x) x := by
    intro x _
    have h2 : HasDerivAt (fun t => Real.exp (-s * t ^ 2)) (-2 * s * x * Real.exp (-s * x ^ 2)) x := by
      have h := ((hasDerivAt_pow 2 x).const_mul (-s)).exp
      convert h using 1; ring
    have h := h2.const_mul (-(1 / (2 * s)))
    convert h using 1
    unfold f1
    field_simp [ne_of_gt hs]
  have hc : Continuous (f1 s) := by unfold f1; fun_prop
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hderiv (hc.intervalIntegrable 0 N)]
  simp; ring

/-- Summability of `n ↦ n^3 exp(-s n^2)` for `s > 0`. -/
lemma summable_f3 (s : ℝ) (hs : 0 < s) : Summable (fun n : ℕ => f3 s n) := by
  have hp : Summable (fun n : ℕ => (6 / s ^ 3) * ((1 : ℝ) / (n : ℝ) ^ 2)) :=
    (Real.summable_one_div_nat_pow.mpr (by norm_num : 1 < 2)).mul_left (6 / s ^ 3)
  refine Summable.of_nonneg_of_le (fun n => by unfold f3; positivity) (fun n => ?_) hp
  unfold f3
  by_cases hn : n = 0
  · subst hn; simp
  · have hn1 : (1 : ℝ) ≤ n := Nat.one_le_cast.mpr (Nat.pos_of_ne_zero hn)
    have hn_pos : (0 : ℝ) < n := by linarith
    have hu : 0 ≤ s * (n : ℝ) ^ 2 := by positivity
    have h6 := cube_mul_exp_neg_le_six hu
    have hstep : (n : ℝ) ^ 3 * Real.exp (-s * (n : ℝ) ^ 2) ≤ (6 / s ^ 3) * (1 / (n : ℝ) ^ 3) := by
      rw [show (6 / s ^ 3) * (1 / (n : ℝ) ^ 3) = 6 / (s ^ 3 * (n : ℝ) ^ 3) by ring,
          le_div_iff₀ (by positivity)]
      have hmul : (n : ℝ) ^ 3 * Real.exp (-s * (n : ℝ) ^ 2) * (s ^ 3 * (n : ℝ) ^ 3) =
          (s * (n : ℝ) ^ 2) ^ 3 * Real.exp (-(s * (n : ℝ) ^ 2)) := by
        rw [show -s * (n : ℝ) ^ 2 = -(s * (n : ℝ) ^ 2) by ring]; ring
      rw [hmul]; exact h6
    have hpow : (1 : ℝ) / (n : ℝ) ^ 3 ≤ 1 / (n : ℝ) ^ 2 :=
      one_div_le_one_div_of_le (by positivity) (by nlinarith)
    exact hstep.trans (mul_le_mul_of_nonneg_left hpow (by positivity))

/-- Summability of `n ↦ n exp(-s n^2)` for `s > 0`. -/
lemma summable_f1 (s : ℝ) (hs : 0 < s) : Summable (fun n : ℕ => f1 s n) := by
  have hp : Summable (fun n : ℕ => (2 / s ^ 2) * ((1 : ℝ) / (n : ℝ) ^ 2)) :=
    (Real.summable_one_div_nat_pow.mpr (by norm_num : 1 < 2)).mul_left (2 / s ^ 2)
  refine Summable.of_nonneg_of_le (fun n => by unfold f1; positivity) (fun n => ?_) hp
  unfold f1
  by_cases hn : n = 0
  · subst hn; simp
  · have hn1 : (1 : ℝ) ≤ n := Nat.one_le_cast.mpr (Nat.pos_of_ne_zero hn)
    have hu : 0 ≤ s * (n : ℝ) ^ 2 := by positivity
    have h2 := sq_mul_exp_neg_le_two hu
    have hstep : (n : ℝ) * Real.exp (-s * (n : ℝ) ^ 2) ≤ (2 / s ^ 2) * (1 / (n : ℝ) ^ 3) := by
      rw [show (2 / s ^ 2) * (1 / (n : ℝ) ^ 3) = 2 / (s ^ 2 * (n : ℝ) ^ 3) by ring,
          le_div_iff₀ (by positivity)]
      have hmul : (n : ℝ) * Real.exp (-s * (n : ℝ) ^ 2) * (s ^ 2 * (n : ℝ) ^ 3) =
          (s * (n : ℝ) ^ 2) ^ 2 * Real.exp (-(s * (n : ℝ) ^ 2)) := by
        rw [show -s * (n : ℝ) ^ 2 = -(s * (n : ℝ) ^ 2) by ring]; ring
      rw [hmul]; exact h2
    have hpow : (1 : ℝ) / (n : ℝ) ^ 3 ≤ 1 / (n : ℝ) ^ 2 :=
      one_div_le_one_div_of_le (by positivity) (by nlinarith)
    exact hstep.trans (mul_le_mul_of_nonneg_left hpow (by positivity))

/-- `N^k * exp(-s N^2) → 0` as `N → ∞` for `k ≤ 4` and `s > 0`. -/
lemma nat_pow_mul_exp_tendsto_zero (s : ℝ) (hs : 0 < s) (k : ℕ) (hk : k ≤ 4) :
    Tendsto (fun N : ℕ => (N : ℝ) ^ k * Real.exp (-s * (N : ℝ) ^ 2)) atTop (𝓝 0) := by
  have h1 : Tendsto (fun N : ℕ => (6 / s ^ 3) / (N : ℝ)) atTop (𝓝 0) :=
    tendsto_const_nhds.div_atTop tendsto_natCast_atTop_atTop
  refine squeeze_zero_norm' ?_ h1
  filter_upwards [eventually_ge_atTop 1] with N hN
  have hN1 : (1 : ℝ) ≤ N := Nat.one_le_cast.mpr hN
  have hNpos : (0 : ℝ) < N := by linarith
  rw [Real.norm_of_nonneg (by positivity)]
  have hpow : (N : ℝ) ^ k ≤ (N : ℝ) ^ 4 := pow_le_pow_right₀ hN1 hk
  have hu : 0 ≤ s * (N : ℝ) ^ 2 := by positivity
  have h6 := cube_mul_exp_neg_le_six hu
  have h4 : (N : ℝ) ^ 4 * Real.exp (-s * (N : ℝ) ^ 2) ≤ (6 / s ^ 3) / (N : ℝ) := by
    have hstep : (N : ℝ) ^ 4 * Real.exp (-s * (N : ℝ) ^ 2) * (s ^ 3 * (N : ℝ) ^ 2) =
        (s * (N : ℝ) ^ 2) ^ 3 * Real.exp (-(s * (N : ℝ) ^ 2)) := by
      rw [show -s * (N : ℝ) ^ 2 = -(s * (N : ℝ) ^ 2) by ring]; ring
    have hdiv : (N : ℝ) ^ 4 * Real.exp (-s * (N : ℝ) ^ 2) ≤ (6 / s ^ 3) / (N : ℝ) ^ 2 := by
      rw [show (6 / s ^ 3) / (N : ℝ) ^ 2 = 6 / (s ^ 3 * (N : ℝ) ^ 2) by ring,
          le_div_iff₀ (by positivity)]
      rw [hstep]; exact h6
    have hinv : (6 / s ^ 3) / (N : ℝ) ^ 2 ≤ (6 / s ^ 3) / (N : ℝ) := by
      apply div_le_div_of_nonneg_left (by positivity) hNpos (by nlinarith)
    exact hdiv.trans hinv
  exact (mul_le_mul_of_nonneg_right hpow (Real.exp_nonneg _)).trans h4

/-- **EXPLICIT QUANTITATIVE BOUND FOR `S_3(s)`**:
For every `s > 0`, `|∑' n : ℕ, n^3 exp(-s n^2) - 1/(2 s^2)| ≤ (441 / 8) / √s`. -/
theorem sum_cube_exp_bound (s : ℝ) (hs : 0 < s) :
    |∑' n : ℕ, f3 s n - 1 / (2 * s ^ 2)| ≤ (441 / 8 : ℝ) / Real.sqrt s := by
  obtain ⟨hf1, hf2, hf3⟩ := f3_derivs s
  have hc0 : Continuous (f3 s) := by unfold f3; fun_prop
  have hc3 : Continuous (fun x => (6 - 54 * s * x ^ 2 + 48 * s ^ 2 * x ^ 4 - 8 * s ^ 3 * x ^ 6) *
      Real.exp (-s * x ^ 2)) := by fun_prop
  have hfin : ∀ N : ℕ,
      |(∑ n ∈ Finset.range N, f3 s n) + f3 s N / 2 -
        (3 * (N : ℝ) ^ 2 - 2 * s * (N : ℝ) ^ 4) * Real.exp (-s * (N : ℝ) ^ 2) / 12 -
        (1 / (2 * s ^ 2) - ((1 + s * (N : ℝ) ^ 2) / (2 * s ^ 2)) * Real.exp (-s * (N : ℝ) ^ 2))| ≤
      (441 / 8 : ℝ) / Real.sqrt s := by
    intro N
    have hem := euler_maclaurin_finite_bound (f3 s)
      (fun x => (3 * x ^ 2 - 2 * s * x ^ 4) * Real.exp (-s * x ^ 2))
      (fun x => (6 * x - 14 * s * x ^ 3 + 4 * s ^ 2 * x ^ 5) * Real.exp (-s * x ^ 2))
      (fun x => (6 - 54 * s * x ^ 2 + 48 * s ^ 2 * x ^ 4 - 8 * s ^ 3 * x ^ 6) * Real.exp (-s * x ^ 2))
      hf1 hf2 hf3 hc0 hc3 (by simp [f3]) N
    rw [integral_f3 s hs (N : ℝ)] at hem
    simp only [mul_zero, zero_pow (by norm_num : 2 ≠ 0), zero_pow (by norm_num : 4 ≠ 0),
      sub_zero, zero_mul] at hem
    have hpt : ∀ x : ℝ,
        |(6 - 54 * s * x ^ 2 + 48 * s ^ 2 * x ^ 4 - 8 * s ^ 3 * x ^ 6) * Real.exp (-s * x ^ 2)| ≤
        882 * Real.exp (-(s / 2) * x ^ 2) := by
      intro x
      set u : ℝ := (s / 2) * x ^ 2
      have hu : 0 ≤ u := by positivity
      have hexp_split : Real.exp (-s * x ^ 2) = Real.exp (-u) * Real.exp (-u) := by
        rw [← Real.exp_add]; congr 1; simp [u]; ring
      have h1 : u * Real.exp (-u) ≤ 1 := mul_exp_neg_le_one hu
      have h2 : u ^ 2 * Real.exp (-u) ≤ 2 := sq_mul_exp_neg_le_two hu
      have h3 : u ^ 3 * Real.exp (-u) ≤ 6 := cube_mul_exp_neg_le_six hu
      have h0 : Real.exp (-u) ≤ 1 := Real.exp_le_one_iff.mpr (by linarith)
      rw [abs_mul, abs_of_pos (Real.exp_pos _), hexp_split]
      have htri : |6 - 54 * s * x ^ 2 + 48 * s ^ 2 * x ^ 4 - 8 * s ^ 3 * x ^ 6| ≤
          6 + 108 * u + 192 * u ^ 2 + 64 * u ^ 3 := by
        have heq : 6 - 54 * s * x ^ 2 + 48 * s ^ 2 * x ^ 4 - 8 * s ^ 3 * x ^ 6 =
            6 + (-108 * u) + 192 * u ^ 2 + (-64 * u ^ 3) := by simp [u]; ring
        rw [heq]
        have ha1 := abs_add_le (6 + -108 * u + 192 * u ^ 2) (-64 * u ^ 3)
        have ha2 := abs_add_le (6 + -108 * u) (192 * u ^ 2)
        have ha3 := abs_add_le (6 : ℝ) (-108 * u)
        have hb1 : |(6 : ℝ)| = 6 := by norm_num
        have hb2 : |-108 * u| = 108 * u := by
          rw [abs_mul, abs_neg, abs_of_nonneg (by norm_num), abs_of_nonneg hu]
        have hb3 : |192 * u ^ 2| = 192 * u ^ 2 := abs_of_nonneg (by positivity)
        have hb4 : |-64 * u ^ 3| = 64 * u ^ 3 := by
          rw [abs_mul, abs_neg, abs_of_nonneg (by norm_num), abs_of_nonneg (by positivity)]
        linarith
      have hmul : (6 + 108 * u + 192 * u ^ 2 + 64 * u ^ 3) * Real.exp (-u) ≤ 882 := by
        linarith [show (6 + 108 * u + 192 * u ^ 2 + 64 * u ^ 3) * Real.exp (-u) =
          6 * Real.exp (-u) + 108 * (u * Real.exp (-u)) + 192 * (u ^ 2 * Real.exp (-u)) +
          64 * (u ^ 3 * Real.exp (-u)) by ring]
      have hres : |6 - 54 * s * x ^ 2 + 48 * s ^ 2 * x ^ 4 - 8 * s ^ 3 * x ^ 6| *
          (Real.exp (-u) * Real.exp (-u)) ≤ 882 * Real.exp (-u) := by
        calc |6 - 54 * s * x ^ 2 + 48 * s ^ 2 * x ^ 4 - 8 * s ^ 3 * x ^ 6| *
              (Real.exp (-u) * Real.exp (-u))
            = (|6 - 54 * s * x ^ 2 + 48 * s ^ 2 * x ^ 4 - 8 * s ^ 3 * x ^ 6| * Real.exp (-u)) *
              Real.exp (-u) := by ring
          _ ≤ ((6 + 108 * u + 192 * u ^ 2 + 64 * u ^ 3) * Real.exp (-u)) * Real.exp (-u) :=
              mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_right htri (Real.exp_nonneg _)) (Real.exp_nonneg _)
          _ ≤ 882 * Real.exp (-u) := mul_le_mul_of_nonneg_right hmul (Real.exp_nonneg _)
      simpa [u, neg_mul] using hres
    have hint_le : ∫ x in (0 : ℝ)..(N : ℝ),
        |(6 - 54 * s * x ^ 2 + 48 * s ^ 2 * x ^ 4 - 8 * s ^ 3 * x ^ 6) * Real.exp (-s * x ^ 2)| ≤
        882 * (3 / Real.sqrt s) := by
      have h1 : ∫ x in (0 : ℝ)..(N : ℝ),
          |(6 - 54 * s * x ^ 2 + 48 * s ^ 2 * x ^ 4 - 8 * s ^ 3 * x ^ 6) * Real.exp (-s * x ^ 2)| ≤
          ∫ x in (0 : ℝ)..(N : ℝ), 882 * Real.exp (-(s / 2) * x ^ 2) := by
        apply intervalIntegral.integral_mono_on (Nat.cast_nonneg N)
          (hc3.abs.intervalIntegrable 0 (N : ℝ)) ((by fun_prop : Continuous (fun x => 882 * Real.exp (-(s / 2) * x ^ 2))).intervalIntegrable 0 (N : ℝ))
        intro x _; exact hpt x
      rw [intervalIntegral.integral_const_mul] at h1
      exact h1.trans (mul_le_mul_of_nonneg_left (integral_exp_half_le s hs (N : ℝ) (Nat.cast_nonneg N)) (by norm_num))
    calc |(∑ n ∈ Finset.range N, f3 s n) + f3 s N / 2 -
            (3 * (N : ℝ) ^ 2 - 2 * s * (N : ℝ) ^ 4) * Real.exp (-s * (N : ℝ) ^ 2) / 12 -
            (1 / (2 * s ^ 2) - ((1 + s * (N : ℝ) ^ 2) / (2 * s ^ 2)) * Real.exp (-s * (N : ℝ) ^ 2))|
        ≤ (1 / 48 : ℝ) * (882 * (3 / Real.sqrt s)) :=
          hem.trans (mul_le_mul_of_nonneg_left hint_le (by norm_num))
      _ = (441 / 8 : ℝ) / Real.sqrt s := by ring
  have htend_sum : Tendsto (fun N : ℕ => ∑ n ∈ Finset.range N, f3 s n) atTop (𝓝 (∑' n : ℕ, f3 s n)) :=
    (summable_f3 s hs).hasSum.tendsto_sum_nat
  have ht0 := nat_pow_mul_exp_tendsto_zero s hs 0 (by norm_num)
  have ht2 := nat_pow_mul_exp_tendsto_zero s hs 2 (by norm_num)
  have ht3 := nat_pow_mul_exp_tendsto_zero s hs 3 (by norm_num)
  have ht4 := nat_pow_mul_exp_tendsto_zero s hs 4 (by norm_num)
  have htend_all : Tendsto (fun N : ℕ =>
      |(∑ n ∈ Finset.range N, f3 s n) + f3 s N / 2 -
        (3 * (N : ℝ) ^ 2 - 2 * s * (N : ℝ) ^ 4) * Real.exp (-s * (N : ℝ) ^ 2) / 12 -
        (1 / (2 * s ^ 2) - ((1 + s * (N : ℝ) ^ 2) / (2 * s ^ 2)) * Real.exp (-s * (N : ℝ) ^ 2))|)
      atTop (𝓝 |∑' n : ℕ, f3 s n - 1 / (2 * s ^ 2)|) := by
    have hrew : ∀ N : ℕ,
        (∑ n ∈ Finset.range N, f3 s n) + f3 s N / 2 -
        (3 * (N : ℝ) ^ 2 - 2 * s * (N : ℝ) ^ 4) * Real.exp (-s * (N : ℝ) ^ 2) / 12 -
        (1 / (2 * s ^ 2) - ((1 + s * (N : ℝ) ^ 2) / (2 * s ^ 2)) * Real.exp (-s * (N : ℝ) ^ 2)) =
        (∑ n ∈ Finset.range N, f3 s n) - 1 / (2 * s ^ 2) +
        (1 / 2) * ((N : ℝ) ^ 3 * Real.exp (-s * (N : ℝ) ^ 2)) -
        (1 / 4) * ((N : ℝ) ^ 2 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (s / 6) * ((N : ℝ) ^ 4 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (1 / (2 * s ^ 2)) * ((N : ℝ) ^ 0 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (1 / (2 * s)) * ((N : ℝ) ^ 2 * Real.exp (-s * (N : ℝ) ^ 2)) := by
      intro N; have hf3N : f3 s (N : ℝ) = (N : ℝ) ^ 3 * Real.exp (-s * (N : ℝ) ^ 2) := rfl; rw [hf3N]; simp only [pow_zero, one_mul]; field_simp [ne_of_gt hs]; ring
    simp_rw [hrew]
    have hlim : Tendsto (fun N : ℕ =>
        (∑ n ∈ Finset.range N, f3 s n) - 1 / (2 * s ^ 2) +
        (1 / 2) * ((N : ℝ) ^ 3 * Real.exp (-s * (N : ℝ) ^ 2)) -
        (1 / 4) * ((N : ℝ) ^ 2 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (s / 6) * ((N : ℝ) ^ 4 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (1 / (2 * s ^ 2)) * ((N : ℝ) ^ 0 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (1 / (2 * s)) * ((N : ℝ) ^ 2 * Real.exp (-s * (N : ℝ) ^ 2)))
        atTop (𝓝 (∑' n : ℕ, f3 s n - 1 / (2 * s ^ 2))) := by
      have h := ((((((htend_sum.sub (tendsto_const_nhds (x := 1 / (2 * s ^ 2)))).add (ht3.const_mul (1 / 2))).sub
        (ht2.const_mul (1 / 4))).add (ht4.const_mul (s / 6))).add
        (ht0.const_mul (1 / (2 * s ^ 2)))).add (ht2.const_mul (1 / (2 * s))))
      simpa using h
    exact hlim.abs
  exact le_of_tendsto htend_all (Eventually.of_forall hfin)

/-- **EXPLICIT QUANTITATIVE BOUND FOR `S_1(s)`**:
For every `s > 0`, `|∑' n : ℕ, n exp(-s n^2) + 1/12 - 1/(2 s)| ≤ (59 / 8) * √s`. -/
theorem sum_lin_exp_bound (s : ℝ) (hs : 0 < s) :
    |∑' n : ℕ, f1 s n + 1 / 12 - 1 / (2 * s)| ≤ (59 / 8 : ℝ) * Real.sqrt s := by
  obtain ⟨hf1, hf2, hf3⟩ := f1_derivs s
  have hc0 : Continuous (f1 s) := by unfold f1; fun_prop
  have hc3 : Continuous (fun x => (-6 * s + 24 * s ^ 2 * x ^ 2 - 8 * s ^ 3 * x ^ 4) *
      Real.exp (-s * x ^ 2)) := by fun_prop
  have hfin : ∀ N : ℕ,
      |(∑ n ∈ Finset.range N, f1 s n) + f1 s N / 2 -
        ((1 - 2 * s * (N : ℝ) ^ 2) * Real.exp (-s * (N : ℝ) ^ 2) - 1) / 12 -
        (1 / (2 * s) - (1 / (2 * s)) * Real.exp (-s * (N : ℝ) ^ 2))| ≤
      (59 / 8 : ℝ) * Real.sqrt s := by
    intro N
    have hem := euler_maclaurin_finite_bound (f1 s)
      (fun x => (1 - 2 * s * x ^ 2) * Real.exp (-s * x ^ 2))
      (fun x => (-6 * s * x + 4 * s ^ 2 * x ^ 3) * Real.exp (-s * x ^ 2))
      (fun x => (-6 * s + 24 * s ^ 2 * x ^ 2 - 8 * s ^ 3 * x ^ 4) * Real.exp (-s * x ^ 2))
      hf1 hf2 hf3 hc0 hc3 (by simp [f1]) N
    rw [integral_f1 s hs (N : ℝ)] at hem
    simp only [mul_zero, zero_pow (by norm_num : 2 ≠ 0), sub_zero, Real.exp_zero, mul_one] at hem
    have hpt : ∀ x : ℝ,
        |(-6 * s + 24 * s ^ 2 * x ^ 2 - 8 * s ^ 3 * x ^ 4) * Real.exp (-s * x ^ 2)| ≤
        (118 * s) * Real.exp (-(s / 2) * x ^ 2) := by
      intro x
      set u : ℝ := (s / 2) * x ^ 2
      have hu : 0 ≤ u := by positivity
      have hexp_split : Real.exp (-s * x ^ 2) = Real.exp (-u) * Real.exp (-u) := by
        rw [← Real.exp_add]; congr 1; simp [u]; ring
      have h1 : u * Real.exp (-u) ≤ 1 := mul_exp_neg_le_one hu
      have h2 : u ^ 2 * Real.exp (-u) ≤ 2 := sq_mul_exp_neg_le_two hu
      have h0 : Real.exp (-u) ≤ 1 := Real.exp_le_one_iff.mpr (by linarith)
      rw [abs_mul, abs_of_pos (Real.exp_pos _), hexp_split]
      have htri : |-6 * s + 24 * s ^ 2 * x ^ 2 - 8 * s ^ 3 * x ^ 4| ≤
          s * (6 + 48 * u + 32 * u ^ 2) := by
        have heq : -6 * s + 24 * s ^ 2 * x ^ 2 - 8 * s ^ 3 * x ^ 4 =
            s * ((-6) + 48 * u + (-32 * u ^ 2)) := by simp [u]; ring
        rw [heq, abs_mul, abs_of_pos hs]
        apply mul_le_mul_of_nonneg_left _ (le_of_lt hs)
        have ha1 := abs_add_le (-6 + 48 * u) (-32 * u ^ 2)
        have ha2 := abs_add_le (-6 : ℝ) (48 * u)
        have hb1 : |(-6 : ℝ)| = 6 := by norm_num
        have hb2 : |48 * u| = 48 * u := abs_of_nonneg (by positivity)
        have hb3 : |-32 * u ^ 2| = 32 * u ^ 2 := by
          rw [abs_mul, abs_neg, abs_of_nonneg (by norm_num), abs_of_nonneg (by positivity)]
        linarith
      have hmul : (6 + 48 * u + 32 * u ^ 2) * Real.exp (-u) ≤ 118 := by
        linarith [show (6 + 48 * u + 32 * u ^ 2) * Real.exp (-u) =
          6 * Real.exp (-u) + 48 * (u * Real.exp (-u)) + 32 * (u ^ 2 * Real.exp (-u)) by ring]
      have hres : |-6 * s + 24 * s ^ 2 * x ^ 2 - 8 * s ^ 3 * x ^ 4| *
          (Real.exp (-u) * Real.exp (-u)) ≤ (118 * s) * Real.exp (-u) := by
        calc |-6 * s + 24 * s ^ 2 * x ^ 2 - 8 * s ^ 3 * x ^ 4| *
              (Real.exp (-u) * Real.exp (-u))
            = (|-6 * s + 24 * s ^ 2 * x ^ 2 - 8 * s ^ 3 * x ^ 4| * Real.exp (-u)) *
              Real.exp (-u) := by ring
          _ ≤ (s * (6 + 48 * u + 32 * u ^ 2) * Real.exp (-u)) * Real.exp (-u) :=
              mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_right htri (Real.exp_nonneg _)) (Real.exp_nonneg _)
          _ = (s * ((6 + 48 * u + 32 * u ^ 2) * Real.exp (-u))) * Real.exp (-u) := by ring
          _ ≤ (s * 118) * Real.exp (-u) :=
              mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hmul (le_of_lt hs)) (Real.exp_nonneg _)
          _ = (118 * s) * Real.exp (-u) := by ring
      simpa [u, neg_mul] using hres
    have hint_le : ∫ x in (0 : ℝ)..(N : ℝ),
        |(-6 * s + 24 * s ^ 2 * x ^ 2 - 8 * s ^ 3 * x ^ 4) * Real.exp (-s * x ^ 2)| ≤
        (118 * s) * (3 / Real.sqrt s) := by
      have h1 : ∫ x in (0 : ℝ)..(N : ℝ),
          |(-6 * s + 24 * s ^ 2 * x ^ 2 - 8 * s ^ 3 * x ^ 4) * Real.exp (-s * x ^ 2)| ≤
          ∫ x in (0 : ℝ)..(N : ℝ), (118 * s) * Real.exp (-(s / 2) * x ^ 2) := by
        apply intervalIntegral.integral_mono_on (Nat.cast_nonneg N)
          (hc3.abs.intervalIntegrable 0 (N : ℝ)) ((by fun_prop : Continuous (fun x => (118 * s) * Real.exp (-(s / 2) * x ^ 2))).intervalIntegrable 0 (N : ℝ))
        intro x _; exact hpt x
      rw [intervalIntegral.integral_const_mul] at h1
      exact h1.trans (mul_le_mul_of_nonneg_left (integral_exp_half_le s hs (N : ℝ) (Nat.cast_nonneg N)) (by positivity))
    have hsq_eq : (1 / 48 : ℝ) * ((118 * s) * (3 / Real.sqrt s)) = (59 / 8 : ℝ) * Real.sqrt s := by
      have hsq : Real.sqrt s ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr hs)
      have hsq2 : Real.sqrt s * Real.sqrt s = s := Real.mul_self_sqrt (le_of_lt hs)
      field_simp [hsq]
      nlinarith
    exact (hem.trans (mul_le_mul_of_nonneg_left hint_le (by norm_num))).trans_eq hsq_eq
  have htend_sum : Tendsto (fun N : ℕ => ∑ n ∈ Finset.range N, f1 s n) atTop (𝓝 (∑' n : ℕ, f1 s n)) :=
    (summable_f1 s hs).hasSum.tendsto_sum_nat
  have ht0 := nat_pow_mul_exp_tendsto_zero s hs 0 (by norm_num)
  have ht1 := nat_pow_mul_exp_tendsto_zero s hs 1 (by norm_num)
  have ht2 := nat_pow_mul_exp_tendsto_zero s hs 2 (by norm_num)
  have htend_all : Tendsto (fun N : ℕ =>
      |(∑ n ∈ Finset.range N, f1 s n) + f1 s N / 2 -
        ((1 - 2 * s * (N : ℝ) ^ 2) * Real.exp (-s * (N : ℝ) ^ 2) - 1) / 12 -
        (1 / (2 * s) - (1 / (2 * s)) * Real.exp (-s * (N : ℝ) ^ 2))|)
      atTop (𝓝 |∑' n : ℕ, f1 s n + 1 / 12 - 1 / (2 * s)|) := by
    have hrew : ∀ N : ℕ,
        (∑ n ∈ Finset.range N, f1 s n) + f1 s N / 2 -
        ((1 - 2 * s * (N : ℝ) ^ 2) * Real.exp (-s * (N : ℝ) ^ 2) - 1) / 12 -
        (1 / (2 * s) - (1 / (2 * s)) * Real.exp (-s * (N : ℝ) ^ 2)) =
        (∑ n ∈ Finset.range N, f1 s n) + 1 / 12 - 1 / (2 * s) +
        (1 / 2) * ((N : ℝ) ^ 1 * Real.exp (-s * (N : ℝ) ^ 2)) -
        (1 / 12) * ((N : ℝ) ^ 0 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (s / 6) * ((N : ℝ) ^ 2 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (1 / (2 * s)) * ((N : ℝ) ^ 0 * Real.exp (-s * (N : ℝ) ^ 2)) := by
      intro N; have hf1N : f1 s (N : ℝ) = (N : ℝ) * Real.exp (-s * (N : ℝ) ^ 2) := rfl; rw [hf1N]; simp only [pow_zero, pow_one, one_mul]; field_simp [ne_of_gt hs]; ring
    simp_rw [hrew]
    have hlim : Tendsto (fun N : ℕ =>
        (∑ n ∈ Finset.range N, f1 s n) + 1 / 12 - 1 / (2 * s) +
        (1 / 2) * ((N : ℝ) ^ 1 * Real.exp (-s * (N : ℝ) ^ 2)) -
        (1 / 12) * ((N : ℝ) ^ 0 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (s / 6) * ((N : ℝ) ^ 2 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (1 / (2 * s)) * ((N : ℝ) ^ 0 * Real.exp (-s * (N : ℝ) ^ 2)))
        atTop (𝓝 (∑' n : ℕ, f1 s n + 1 / 12 - 1 / (2 * s))) := by
      have h := ((((((htend_sum.add (tendsto_const_nhds (x := (1 / 12 : ℝ)))).sub
        (tendsto_const_nhds (x := 1 / (2 * s)))).add
        (ht1.const_mul (1 / 2))).sub (ht0.const_mul (1 / 12))).add
        (ht2.const_mul (s / 6))).add (ht0.const_mul (1 / (2 * s))))
      simpa using h
    exact hlim.abs
  exact le_of_tendsto htend_all (Eventually.of_forall hfin)

/-! ### 4. Round 4-Sphere `S^4_r` Geometry & Non-Zero Seeley–DeWitt `a_2` Theorem -/

/-- Volume of the round 4-sphere `S^4_r` of radius `r > 0`: `Vol(S^4_r) = (8π^2 / 3) r^4`. -/
noncomputable def volumeS4 (r : ℝ) : ℝ := (8 * Real.pi ^ 2 / 3) * r ^ 4

/-- Constant positive scalar curvature of `S^4_r`: `R(S^4_r) = 12 / r^2`. -/
noncomputable def scalarCurvatureS4 (r : ℝ) : ℝ := 12 / r ^ 2

/-- Leading Seeley–DeWitt coefficient for the 4-component Dirac spinor bundle on `S^4_r`:
`a_0(S^4_r) = 4 Vol(S^4_r) = (32π^2 / 3) r^4`. -/
noncomputable def a0S4 (r : ℝ) : ℝ := 4 * volumeS4 r

/-- Subleading Seeley–DeWitt Einstein–Hilbert curvature coefficient for `D_{S^4_r}^2`
(from Lichnerowicz `D^2 = ∇*∇ + R/4`, giving `(1/6 - 1/4) * 4 * ∫ R dvol = -(1/3) ∫ R dvol`):
`a_2(S^4_r) = -(1/3) R(S^4_r) Vol(S^4_r) = -(32π^2 / 3) r^2 ≠ 0`. -/
noncomputable def a2S4 (r : ℝ) : ℝ := -(1 / 3 : ℝ) * scalarCurvatureS4 r * volumeS4 r

lemma a0S4_eq (r : ℝ) : a0S4 r = (32 * Real.pi ^ 2 / 3) * r ^ 4 := by
  unfold a0S4 volumeS4; ring

lemma a2S4_eq (r : ℝ) (hr : 0 < r) : a2S4 r = -(32 * Real.pi ^ 2 / 3) * r ^ 2 := by
  unfold a2S4 scalarCurvatureS4 volumeS4
  field_simp [ne_of_gt hr]; ring

lemma a2S4_ne_zero (r : ℝ) (hr : 0 < r) : a2S4 r ≠ 0 := by
  rw [a2S4_eq r hr]
  have hpi : 0 < Real.pi := Real.pi_pos
  exact ne_of_lt (by nlinarith [sq_pos_of_pos hpi, sq_pos_of_pos hr])

/-- Exact spectral heat trace of the squared Dirac operator `D_{S^4_r}^2`:
`Z_{S^4}(r, t) = (4/3) ∑'_{n : ℕ} (n^3 - n) exp(-(t / r^2) n^2)`. -/
noncomputable def diracHeatTraceS4 (r t : ℝ) : ℝ :=
  (4 / 3 : ℝ) * (∑' n : ℕ, (f3 (t / r ^ 2) n - f1 (t / r ^ 2) n))

/-- **EXACT CURVED SEELEY–DEWITT `a_2` THEOREM ON `S^4_r`**:
For every radius `r > 0`, as `t → 0⁺`,
`((4π t)^2 * Tr(exp(-t D_{S^4_r}^2)) - a_0(S^4_r)) / t → a_2(S^4_r) = -(1/3) ∫_{S^4_r} R dvol ≠ 0`. -/
theorem dirac_S4_seeley_dewitt_a2 (r : ℝ) (hr : 0 < r) :
    Tendsto (fun t : ℝ => ((4 * Real.pi * t) ^ 2 * diracHeatTraceS4 r t - a0S4 r) / t)
      (𝓝[>] 0) (𝓝 (a2S4 r)) := by
  have hbound : ∀ t : ℝ, 0 < t →
      |((4 * Real.pi * t) ^ 2 * diracHeatTraceS4 r t - a0S4 r) / t - a2S4 r| ≤
      (64 * Real.pi ^ 2 / 3) * ((441 / 8) * r * Real.sqrt t + (1 / 12) * t +
        (59 / 8) * (t * Real.sqrt t) / r) := by
    intro t ht
    set s : ℝ := t / r ^ 2
    have hs : 0 < s := by positivity
    have hsplit : ∑' n : ℕ, (f3 s n - f1 s n) = (∑' n : ℕ, f3 s n) - (∑' n : ℕ, f1 s n) :=
      (summable_f3 s hs).tsum_sub (summable_f1 s hs)
    have h3 := sum_cube_exp_bound s hs
    have h1 := sum_lin_exp_bound s hs
    have halg : ((4 * Real.pi * t) ^ 2 * diracHeatTraceS4 r t - a0S4 r) / t - a2S4 r =
        (64 * Real.pi ^ 2 / 3) * t *
          ((∑' n : ℕ, f3 s n - 1 / (2 * s ^ 2)) -
           (∑' n : ℕ, f1 s n + 1 / 12 - 1 / (2 * s)) + 1 / 12) := by
      unfold diracHeatTraceS4
      rw [hsplit, a0S4_eq r, a2S4_eq r hr]
      have hsr : s = t / r ^ 2 := rfl
      rw [hsr]
      field_simp [ne_of_gt hr, ne_of_gt ht]
      ring
    rw [halg, abs_mul, abs_of_pos (by positivity : 0 < (64 * Real.pi ^ 2 / 3) * t)]
    have htri : |(∑' n : ℕ, f3 s n - 1 / (2 * s ^ 2)) -
        (∑' n : ℕ, f1 s n + 1 / 12 - 1 / (2 * s)) + 1 / 12| ≤
        (441 / 8 : ℝ) / Real.sqrt s + (59 / 8 : ℝ) * Real.sqrt s + 1 / 12 := by
      have ha1 := abs_add_le ((∑' n : ℕ, f3 s n - 1 / (2 * s ^ 2)) -
        (∑' n : ℕ, f1 s n + 1 / 12 - 1 / (2 * s))) (1 / 12 : ℝ)
      have ha2 := abs_sub (∑' n : ℕ, f3 s n - 1 / (2 * s ^ 2))
        (∑' n : ℕ, f1 s n + 1 / 12 - 1 / (2 * s))
      have hb : |(1 / 12 : ℝ)| = 1 / 12 := by norm_num
      linarith
    have hsq_s : Real.sqrt s = Real.sqrt t / r := by
      simp only [s, Real.sqrt_div (le_of_lt ht), Real.sqrt_sq (le_of_lt hr)]
    have hsq_t : Real.sqrt t * Real.sqrt t = t := Real.mul_self_sqrt (le_of_lt ht)
    have hsq_t_ne : Real.sqrt t ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr ht)
    calc (64 * Real.pi ^ 2 / 3) * t *
          |(∑' n : ℕ, f3 s n - 1 / (2 * s ^ 2)) -
           (∑' n : ℕ, f1 s n + 1 / 12 - 1 / (2 * s)) + 1 / 12|
        ≤ (64 * Real.pi ^ 2 / 3) * t *
          ((441 / 8 : ℝ) / Real.sqrt s + (59 / 8 : ℝ) * Real.sqrt s + 1 / 12) :=
          mul_le_mul_of_nonneg_left htri (by positivity)
      _ = (64 * Real.pi ^ 2 / 3) * ((441 / 8) * r * Real.sqrt t + (1 / 12) * t +
          (59 / 8) * (t * Real.sqrt t) / r) := by
          rw [hsq_s]
          field_simp [ne_of_gt hr, hsq_t_ne]
          nlinarith [hsq_t]
  have hzero : Tendsto (fun t : ℝ =>
      (64 * Real.pi ^ 2 / 3) * ((441 / 8) * r * Real.sqrt t + (1 / 12) * t +
        (59 / 8) * (t * Real.sqrt t) / r)) (𝓝[>] 0) (𝓝 0) := by
    have ht_id : Tendsto (fun t : ℝ => t) (𝓝[>] 0) (𝓝 0) := tendsto_nhdsWithin_of_tendsto_nhds tendsto_id
    have ht_sq : Tendsto (fun t : ℝ => Real.sqrt t) (𝓝[>] 0) (𝓝 0) := by
      simpa using (Real.continuous_sqrt.tendsto 0).mono_left nhdsWithin_le_nhds
    have h := ((((ht_sq.const_mul ((441 / 8 : ℝ) * r)).add (ht_id.const_mul (1 / 12 : ℝ))).add
      (((ht_id.mul ht_sq).const_mul (59 / 8 : ℝ)).div_const r)).const_mul (64 * Real.pi ^ 2 / 3))
    simpa using h
  rw [Metric.tendsto_nhds]
  intro ε hε
  have hev := (Metric.tendsto_nhds.mp hzero) ε hε
  filter_upwards [hev, self_mem_nhdsWithin] with t ht_eps ht_pos
  rw [Real.dist_eq] at ht_eps ⊢
  have hnonneg : 0 ≤ (64 * Real.pi ^ 2 / 3) * ((441 / 8) * r * Real.sqrt t + (1 / 12) * t +
      (59 / 8) * (t * Real.sqrt t) / r) := by
    have : 0 < t := ht_pos
    positivity
  rw [sub_zero, abs_of_nonneg hnonneg] at ht_eps
  exact lt_of_le_of_lt (hbound t ht_pos) ht_eps

/-- **SHARP FLAT-LIMIT NEGATIVE CONTROL**:
The Einstein–Hilbert curvature density `a_2(S^4_r) / Vol(S^4_r) = -4 / r^2` vanishes as `r → ∞`
(flat limit `R → 0`), proving why flat `𝕋^4` has `a_2 = 0` while curved `S^4_r` has `a_2 ≠ 0`. -/
theorem flat_limit_curvature_density_zero :
    (∀ r : ℝ, 0 < r → a2S4 r / volumeS4 r = -4 / r ^ 2) ∧
    Tendsto (fun r : ℝ => a2S4 r / volumeS4 r) atTop (𝓝 0) := by
  have heq : ∀ r : ℝ, 0 < r → a2S4 r / volumeS4 r = -4 / r ^ 2 := by
    intro r hr
    unfold a2S4 scalarCurvatureS4 volumeS4
    have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
    field_simp [ne_of_gt hr, hpi]; ring
  refine ⟨heq, ?_⟩
  have hlim : Tendsto (fun r : ℝ => (-4 : ℝ) / r ^ 2) atTop (𝓝 0) :=
    tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by norm_num : 2 ≠ 0))
  refine hlim.congr' ?_
  filter_upwards [eventually_gt_atTop (0 : ℝ)] with r hr
  exact (heq r hr).symm

end D0.GRClosure.SeeleyDeWittCurvature
