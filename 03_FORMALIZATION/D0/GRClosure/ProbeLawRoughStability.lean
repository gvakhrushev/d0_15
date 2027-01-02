import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Tactic

/-!
# `probe_law` Rough-Field Action Stability & Centered Contrast Bounds (Eqs. 14–16, 23, 6a)

Formalizes the core analytic inequalities of `02_REGISTRY/gr_assembly/sources/finite_probe_completion.md`
(`endpoint-probe-to-geometric-law`, Draft PR #310):
1. **Exact Cubic Hermite–Peano Identity (Eq. 14)**:
   For any `C³` path `f : ℝ → ℝ`,
   `f 1 - f 0 = (f' 0 + f' 1) / 2 - (1 / 2) * ∫ t in 0..1, t * (1 - t) * f''' t`.
   Proved in one line by FTC applied to the exact antiderivative
   `G t = f t - (t - 1/2) * f' t + (1/2) * t * (t - 1) * f'' t`.
2. **Sharp Remainder Bound**:
   Using `∫ t in 0..1, t * (1 - t) = 1 / 6`, `|f''' t| ≤ M3` on `[0, 1]` yields
   `|f 1 - f 0| ≤ (|f' 0| + |f' 1|) / 2 + M3 / 12`.
3. **Exact `h`-Scaling Rough-Field Action Stability (Eq. 16)**:
   For `h > 0`, `R ≥ 0`, `C ≥ 0`, `|h² * (f 1 - f 0)| ≤ 24 * C * R * ((eA + eB) / h) + 16 * C * R³ * h`.
4. **Unrestricted Central-State Cancellation (Eq. 6a) & Centered Contrast Error (Eq. 23)**:
   `T_{h,ε}` cancels `I_h(g, A₀)` identically, obeys
   `|T_{h,ε} - DI_g| ≤ C_A * (h / ε + (e_+ + e_-) / (2 * h * ε)) + C_sec * ε²`,
   and scales as `(C_A * (1 + M) + C_sec) * r²` whenever `e_± ≤ M * h²` and `ε = r` with `r³ = h` (`r = h^{1/3}`).

Scope boundary: This module formalizes the exact 1D/scalar inequalities (14)–(16), (6a), and (23).
The 4D lattice link-incidence norm bound (eq. 15) and Riemann-sum limit (eqs. 18–20) remain
analytic obligations awaiting external referee acceptance (`GR_closed=false`, `0/16`).
Status: Pending local `lake --dir=03_FORMALIZATION build D0.GRClosure.ProbeLawRoughStability`.
-/

namespace D0.GRClosure.ProbeLawRoughStability

open MeasureTheory intervalIntegral Set

/-- Exact antiderivative whose derivative is `-(1/2) * t * (1 - t) * f''' t`. -/
noncomputable def hermiteAux (f f' f'' : ℝ → ℝ) (t : ℝ) : ℝ :=
  f t - (t - (1 / 2 : ℝ)) * f' t + (1 / 2 : ℝ) * (t * (t - 1)) * f'' t

theorem hasDerivAt_hermiteAux (f f' f'' f''' : ℝ → ℝ) (t : ℝ)
    (hf : HasDerivAt f (f' t) t)
    (hf' : HasDerivAt f' (f'' t) t)
    (hf'' : HasDerivAt f'' (f''' t) t) :
    HasDerivAt (hermiteAux f f' f'') (-(1 / 2 : ℝ) * (t * (1 - t) * f''' t)) t := by
  have h1 : HasDerivAt (fun s : ℝ => s - (1 / 2 : ℝ)) 1 t := (hasDerivAt_id t).sub_const _
  have h2 : HasDerivAt (fun s : ℝ => (s - (1 / 2 : ℝ)) * f' s)
      (1 * f' t + (t - (1 / 2 : ℝ)) * f'' t) t := h1.mul hf'
  have h3a : HasDerivAt (fun s : ℝ => s * (s - 1)) (1 * (t - 1) + t * 1) t :=
    (hasDerivAt_id t).mul ((hasDerivAt_id t).sub_const 1)
  have h3b : HasDerivAt (fun s : ℝ => (1 / 2 : ℝ) * (s * (s - 1)))
      ((1 / 2 : ℝ) * (1 * (t - 1) + t * 1)) t := h3a.const_mul (1 / 2 : ℝ)
  have h3 : HasDerivAt (fun s : ℝ => (1 / 2 : ℝ) * (s * (s - 1)) * f'' s)
      ((1 / 2 : ℝ) * (1 * (t - 1) + t * 1) * f'' t +
        (1 / 2 : ℝ) * (t * (t - 1)) * f''' t) t := h3b.mul hf''
  have hsum := (hf.sub h2).add h3
  convert hsum using 1
  ring

/-- **Exact Cubic Hermite–Peano Identity (`finite_probe_completion.md`, eq. 14)**:
    `f 1 - f 0 = (f' 0 + f' 1) / 2 - (1 / 2) * ∫ t in 0..1, t * (1 - t) * f''' t`. -/
theorem hermite_trapezoid_ibp (f f' f'' f''' : ℝ → ℝ)
    (hf : ∀ t, HasDerivAt f (f' t) t)
    (hf' : ∀ t, HasDerivAt f' (f'' t) t)
    (hf'' : ∀ t, HasDerivAt f'' (f''' t) t)
    (hcont : Continuous f''') :
    f 1 - f 0 = (f' 0 + f' 1) / 2 -
      (1 / 2 : ℝ) * ∫ t in (0 : ℝ)..1, t * (1 - t) * f''' t := by
  have hderiv : ∀ t ∈ uIcc (0 : ℝ) 1,
      HasDerivAt (hermiteAux f f' f'') (-(1 / 2 : ℝ) * (t * (1 - t) * f''' t)) t :=
    fun t _ => hasDerivAt_hermiteAux f f' f'' f''' t (hf t) (hf' t) (hf'' t)
  have hint : IntervalIntegrable
      (fun t : ℝ => -(1 / 2 : ℝ) * (t * (1 - t) * f''' t)) volume (0 : ℝ) 1 := by
    have hc : Continuous (fun t : ℝ => -(1 / 2 : ℝ) * (t * (1 - t) * f''' t)) := by
      continuity
    exact hc.intervalIntegrable (0 : ℝ) 1
  have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt hderiv hint
  rw [intervalIntegral.integral_const_mul] at hftc
  have hend : hermiteAux f f' f'' 1 - hermiteAux f f' f'' 0 =
      (f 1 - f 0) - (f' 0 + f' 1) / 2 := by
    unfold hermiteAux
    ring
  linarith

/-- Exact integral of the Peano kernel: `∫ t in 0..1, t * (1 - t) = 1 / 6`. -/
theorem peano_kernel_integral :
    ∫ t in (0 : ℝ)..1, t * (1 - t) = (1 / 6 : ℝ) := by
  have hderiv : ∀ t ∈ uIcc (0 : ℝ) 1,
      HasDerivAt (fun s : ℝ => s ^ 2 / 2 - s ^ 3 / 3) (t * (1 - t)) t := by
    intro t _
    have h1 : HasDerivAt (fun s : ℝ => s ^ 2 / 2) t t := by
      convert ((hasDerivAt_pow 2 t).div_const (2 : ℝ)) using 1; norm_num
    have h2 : HasDerivAt (fun s : ℝ => s ^ 3 / 3) (t ^ 2) t := by
      convert ((hasDerivAt_pow 3 t).div_const (3 : ℝ)) using 1; norm_num
    convert h1.sub h2 using 1; ring
  have hc : Continuous (fun t : ℝ => t * (1 - t)) := by continuity
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hderiv (hc.intervalIntegrable _ _)]
  norm_num

/-- **Sharp Cubic Hermite–Peano Error Bound**:
    If `|f''' t| ≤ M3` on `[0, 1]`, then `|f 1 - f 0| ≤ (|f' 0| + |f' 1|) / 2 + M3 / 12`. -/
theorem hermite_remainder_bound (f f' f'' f''' : ℝ → ℝ) (M3 : ℝ)
    (hf : ∀ t, HasDerivAt f (f' t) t)
    (hf' : ∀ t, HasDerivAt f' (f'' t) t)
    (hf'' : ∀ t, HasDerivAt f'' (f''' t) t)
    (hcont : Continuous f''')
    (hM3 : ∀ t ∈ Icc (0 : ℝ) 1, |f''' t| ≤ M3) :
    |f 1 - f 0| ≤ (|f' 0| + |f' 1|) / 2 + M3 / 12 := by
  rw [hermite_trapezoid_ibp f f' f'' f''' hf hf' hf'' hcont]
  have htri :
      |(f' 0 + f' 1) / 2 - (1 / 2 : ℝ) * ∫ t in (0 : ℝ)..1, t * (1 - t) * f''' t| ≤
      |(f' 0 + f' 1) / 2| + (1 / 2 : ℝ) * |∫ t in (0 : ℝ)..1, t * (1 - t) * f''' t| := by
    calc |(f' 0 + f' 1) / 2 - (1 / 2 : ℝ) * ∫ t in (0 : ℝ)..1, t * (1 - t) * f''' t|
        ≤ |(f' 0 + f' 1) / 2| + |(1 / 2 : ℝ) * ∫ t in (0 : ℝ)..1, t * (1 - t) * f''' t| :=
          abs_sub _ _
      _ = |(f' 0 + f' 1) / 2| + (1 / 2 : ℝ) * |∫ t in (0 : ℝ)..1, t * (1 - t) * f''' t| := by
          rw [abs_mul, abs_of_nonneg (by norm_num : (0 : ℝ) ≤ 1 / 2)]
  have hlin : |(f' 0 + f' 1) / 2| ≤ (|f' 0| + |f' 1|) / 2 := by
    rw [abs_div, abs_of_nonneg (by norm_num : (0 : ℝ) ≤ 2)]
    exact div_le_div_of_nonneg_right (abs_add_le _ _) (by norm_num)
  have hint_abs :
      |∫ t in (0 : ℝ)..1, t * (1 - t) * f''' t| ≤ M3 / 6 := by
    calc |∫ t in (0 : ℝ)..1, t * (1 - t) * f''' t|
        ≤ ∫ t in (0 : ℝ)..1, |t * (1 - t) * f''' t| :=
          intervalIntegral.abs_integral_le_integral_abs (by norm_num : (0 : ℝ) ≤ 1)
      _ ≤ ∫ t in (0 : ℝ)..1, t * (1 - t) * M3 := by
          apply intervalIntegral.integral_mono_on (by norm_num : (0 : ℝ) ≤ 1)
          · exact (by continuity : Continuous fun t : ℝ => |t * (1 - t) * f''' t|).intervalIntegrable _ _
          · exact (by continuity : Continuous fun t : ℝ => t * (1 - t) * M3).intervalIntegrable _ _
          · intro t ht
            have hker : 0 ≤ t * (1 - t) := mul_nonneg ht.1 (sub_nonneg.mpr ht.2)
            rw [abs_mul, abs_of_nonneg hker]
            exact mul_le_mul_of_nonneg_left (hM3 t ht) hker
      _ = (∫ t in (0 : ℝ)..1, t * (1 - t)) * M3 := intervalIntegral.integral_mul_const _ _
      _ = M3 / 6 := by rw [peano_kernel_integral]; ring
  linarith

/-- **Exact `h`-Scaling Rough-Field Action Stability (`finite_probe_completion.md`, eq. 16)**:
    Combining eq. (14) with the eq. (15) bounds
    `|f' 0| + |f' 1| ≤ C * (eA + eB) * (48 * R * h⁻³)` and `M3 ≤ C * (2 * R * h)² * (48 * R * h⁻³)`
    gives `|h² * (f 1 - f 0)| ≤ 24 * C * R * ((eA + eB) / h) + 16 * C * R³ * h`. -/
theorem probe_law_eq16_bound {h C R eA eB dI : ℝ}
    (hh : 0 < h)
    {fp0 fp1 M3 : ℝ}
    (hbase : |dI| ≤ (|fp0| + |fp1|) / 2 + M3 / 12)
    (h15a : |fp0| + |fp1| ≤ C * (eA + eB) * (48 * R / h ^ 3))
    (h15b : M3 ≤ C * (2 * R * h) ^ 2 * (48 * R / h ^ 3)) :
    |h ^ 2 * dI| ≤ 24 * C * R * ((eA + eB) / h) + 16 * C * R ^ 3 * h := by
  have hh2 : 0 ≤ h ^ 2 := by positivity
  rw [abs_mul, abs_of_nonneg hh2]
  have h1 : h ^ 2 * ((|fp0| + |fp1|) / 2 + M3 / 12) ≤
      h ^ 2 * (C * (eA + eB) * (48 * R / h ^ 3) / 2 +
        C * (2 * R * h) ^ 2 * (48 * R / h ^ 3) / 12) := by
    apply mul_le_mul_of_nonneg_left _ hh2
    linarith
  have h2 : h ^ 2 * (C * (eA + eB) * (48 * R / h ^ 3) / 2 +
      C * (2 * R * h) ^ 2 * (48 * R / h ^ 3) / 12) =
      24 * C * R * ((eA + eB) / h) + 16 * C * R ^ 3 * h := by
    field_simp [ne_of_gt hh]
    ring
  calc h ^ 2 * |dI|
      ≤ h ^ 2 * ((|fp0| + |fp1|) / 2 + M3 / 12) := mul_le_mul_of_nonneg_left hbase hh2
    _ ≤ 24 * C * R * ((eA + eB) / h) + 16 * C * R ^ 3 * h := by linarith

/-- **Exact Central-State Cancellation (`finite_probe_completion.md`, eqs. 4 & 6a)**:
    `T_{h,ε} = ((I_+ - I_0)/ε + (I_0 - I_-)/ε) / 2 = (I_+ - I_-) / (2ε)`. -/
theorem centered_contrast_cancels_center (I0 Ip Im ε : ℝ) :
    (((Ip - I0) / ε) + ((I0 - Im) / ε)) / 2 = (Ip - Im) / (2 * ε) := by
  ring

/-- **Exact Centered Contrast Error Bound (`finite_probe_completion.md`, eq. 23)**:
    If `|Ip - Ip_lim| ≤ C_A * (h + e_p / h)`, `|Im - Im_lim| ≤ C_A * (h + e_m / h)`,
    and `|(Ip_lim - Im_lim) / (2 * ε) - DI_g| ≤ C_sec * ε²`, then
    `|(Ip - Im) / (2 * ε) - DI_g| ≤ C_A * (h / ε + (e_p + e_m) / (2 * h * ε)) + C_sec * ε²`. -/
theorem probe_law_eq23_centered_bound {h ε C_A C_sec e_p e_m Ip Im Ip_lim Im_lim DI_g : ℝ}
    (hh : 0 < h) (hε : 0 < ε)
    (hp : |Ip - Ip_lim| ≤ C_A * (h + e_p / h))
    (hm : |Im - Im_lim| ≤ C_A * (h + e_m / h))
    (hsec : |(Ip_lim - Im_lim) / (2 * ε) - DI_g| ≤ C_sec * ε ^ 2) :
    |(Ip - Im) / (2 * ε) - DI_g| ≤
      C_A * (h / ε + (e_p + e_m) / (2 * h * ε)) + C_sec * ε ^ 2 := by
  have hsplit : (Ip - Im) / (2 * ε) - DI_g =
      ((Ip - Ip_lim) - (Im - Im_lim)) / (2 * ε) + ((Ip_lim - Im_lim) / (2 * ε) - DI_g) := by
    field_simp [ne_of_gt hε]; ring
  rw [hsplit]
  have h1 : |((Ip - Ip_lim) - (Im - Im_lim)) / (2 * ε)| ≤
      (|Ip - Ip_lim| + |Im - Im_lim|) / (2 * ε) := by
    rw [abs_div, abs_of_pos (by positivity : 0 < 2 * ε)]
    exact div_le_div_of_nonneg_right (abs_sub _ _) (by positivity)
  have h2 : (|Ip - Ip_lim| + |Im - Im_lim|) / (2 * ε) ≤
      C_A * (h / ε + (e_p + e_m) / (2 * h * ε)) := by
    have hsum : |Ip - Ip_lim| + |Im - Im_lim| ≤ C_A * (h + e_p / h) + C_A * (h + e_m / h) :=
      add_le_add hp hm
    calc (|Ip - Ip_lim| + |Im - Im_lim|) / (2 * ε)
        ≤ (C_A * (h + e_p / h) + C_A * (h + e_m / h)) / (2 * ε) :=
          div_le_div_of_nonneg_right hsum (by positivity)
      _ = C_A * (h / ε + (e_p + e_m) / (2 * h * ε)) := by
          field_simp [ne_of_gt hh, ne_of_gt hε]; ring
  exact le_trans (abs_add_le _ _) (add_le_add (le_trans h1 h2) hsec)

/-- **Optimal `O(h^{2/3})` Schedule (`finite_probe_completion.md`, eq. 6)**:
    Setting `ε = r` with `r³ = h` (`r > 0`) and `e_p ≤ M * h²`, `e_m ≤ M * h²` yields
    `|T_{h,ε} - DI_g| ≤ (C_A * (1 + M) + C_sec) * r²` (i.e. `O(h^{2/3})`). -/
theorem probe_law_eq23_optimal_rate {r C_A C_sec M e_p e_m Ip Im Ip_lim Im_lim DI_g : ℝ}
    (hr : 0 < r) (hCA : 0 ≤ C_A)
    (hep : e_p ≤ M * (r ^ 3) ^ 2) (hem : e_m ≤ M * (r ^ 3) ^ 2)
    (hp : |Ip - Ip_lim| ≤ C_A * (r ^ 3 + e_p / r ^ 3))
    (hm : |Im - Im_lim| ≤ C_A * (r ^ 3 + e_m / r ^ 3))
    (hsec : |(Ip_lim - Im_lim) / (2 * r) - DI_g| ≤ C_sec * r ^ 2) :
    |(Ip - Im) / (2 * r) - DI_g| ≤ (C_A * (1 + M) + C_sec) * r ^ 2 := by
  have hh : 0 < r ^ 3 := by positivity
  have hbase := probe_law_eq23_centered_bound hh hr hp hm hsec
  have hbound : (e_p + e_m) / (2 * r ^ 3 * r) ≤ M * r ^ 2 := by
    have hsum : e_p + e_m ≤ 2 * M * r ^ 6 := by nlinarith
    have hdiv := div_le_div_of_nonneg_right hsum (by positivity : 0 ≤ 2 * r ^ 3 * r)
    have hsimp : 2 * M * r ^ 6 / (2 * r ^ 3 * r) = M * r ^ 2 := by
      field_simp [ne_of_gt hr]
    linarith
  have hhe : r ^ 3 / r = r ^ 2 := by field_simp [ne_of_gt hr]
  calc |(Ip - Im) / (2 * r) - DI_g|
      ≤ C_A * (r ^ 3 / r + (e_p + e_m) / (2 * r ^ 3 * r)) + C_sec * r ^ 2 := hbase
    _ ≤ C_A * (r ^ 2 + M * r ^ 2) + C_sec * r ^ 2 := by
        rw [hhe]
        linarith [mul_le_mul_of_nonneg_left hbound hCA]
    _ = (C_A * (1 + M) + C_sec) * r ^ 2 := by ring

end D0.GRClosure.ProbeLawRoughStability
