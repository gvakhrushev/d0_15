import Mathlib.MeasureTheory.Integral.IntervalIntegral.Basic
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Analysis.SpecialFunctions.Integrals.Basic
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Analysis.SpecificLimits.Normed
import Mathlib.Topology.Algebra.InfiniteSum.Order
import D0.Condensed.InhomogeneousHeatKernelParametrix
import Mathlib.Tactic

/-!
# Global Duhamel–Volterra Heat-Kernel Iteration & `a₂(x₀)` Remainder Closure

Closes the Volterra/Neumann convergence gap left open in
`D0.Condensed.InhomogeneousHeatKernelParametrix`: converts a local heat-kernel parametrix `H_k`
with defect `R` satisfying `|R(t)| ≤ C * t^m` on `[0, T]` into the convergent global
Neumann–Volterra resolvent series and derives the exact `O(t^{m+1})` global Duhamel remainder
bound directly from Mathlib's `intervalIntegral` and `Real.summable_pow_div_factorial`.

## Main Results
1. **`volterraConv` & `volterraPow`**: iterated Volterra time-convolution
   `(f * g)(t) = ∫ s in 0..t, f(t - s) g(s)`.
2. **`volterraPow_abs_bound`**: for any continuous `R : ℝ → ℝ` with `|R t| ≤ C * t^m` on `[0, T]`
   (`C ≥ 0`, `m : ℕ`), every iterated convolution power satisfies
   `|volterraPow R n t| ≤ (C * t^m) * (C * t^{m+1})^n / n!` on `[0, T]`.
3. **`volterraResolvent_summable_and_bound`**: the alternating Neumann–Volterra series
   `Φ(t) = ∑' n, (-1)^n * volterraPow R n t` converges absolutely for all `t ∈ [0, T]` and obeys
   `|Φ(t)| ≤ (C * t^m) * Real.exp (C * t^{m+1})`.
4. **`duhamel_global_remainder_bound`**: for any bounded scaled parametrix `|H(s)| ≤ M` on `[0, T]`
   and any `O(t^m)` defect `R`, the global Duhamel correction `∫ s in 0..t, H(t - s) Φ(s)` obeys
   `|rem(t)| ≤ (M * C * Real.exp (C * T^{m+1})) * t^{m+1}` on `[0, T]`.
5. **`global_duhamel_spin_dirac_a2_limit`**: specializes `m = 1` and directly discharges the `hrem`
   hypothesis of `InhomogeneousHeatKernelParametrix.inhomogeneous_spin_dirac_a2_asymptotic_limit`,
   proving `lim_{t → 0⁺} ((4πt)² K_diag(t; x₀) - 4) / t = -(1/3) R(x₀)`.

Epistemic scope: `GR_closed=false`. Spatial integration over a general curved compact 4-manifold
enters through the scalar envelope bounds `M` (parametrix kernel bound) and `C` (defect bound);
all time-domain Volterra iteration, factorial decay, series convergence, and small-time limits
are proved without axioms or `sorry`.
-/

namespace D0.Condensed.DuhamelVolterraHeatKernel

open MeasureTheory intervalIntegral Filter Topology Set Real
open D0.Condensed.InhomogeneousHeatKernelParametrix

/-! ## Part 1: Volterra Time-Convolution & Continuity -/

/-- Volterra time-convolution `(f * g)(t) = ∫ s in 0..t, f (t - s) * g s`. -/
noncomputable def volterraConv (f g : ℝ → ℝ) (t : ℝ) : ℝ :=
  ∫ s in (0 : ℝ)..t, f (t - s) * g s

/-- Iterated Volterra convolution power: `volterraPow R 0 = R` and
    `volterraPow R (n + 1) = volterraConv R (volterraPow R n)`. -/
noncomputable def volterraPow (R : ℝ → ℝ) : ℕ → ℝ → ℝ
  | 0 => R
  | n + 1 => volterraConv R (volterraPow R n)

/-- Continuity of `volterraConv f g` when `f` and `g` are continuous on `ℝ`. -/
theorem continuous_volterraConv {f g : ℝ → ℝ} (hf : Continuous f) (hg : Continuous g) :
    Continuous (volterraConv f g) := by
  unfold volterraConv
  have hf_joint : Continuous (fun p : ℝ × ℝ => f (p.1 - p.2) * g p.2) :=
    (hf.comp (continuous_fst.sub continuous_snd)).mul (hg.comp continuous_snd)
  exact intervalIntegral.continuous_parametric_intervalIntegral_of_continuous hf_joint continuous_id

/-- Every iterated Volterra convolution power of a continuous function is continuous. -/
theorem continuous_volterraPow {R : ℝ → ℝ} (hR : Continuous R) :
    ∀ n : ℕ, Continuous (volterraPow R n)
  | 0 => hR
  | n + 1 => continuous_volterraConv hR (continuous_volterraPow hR n)

/-! ## Part 2: Exact Inductive Factorial Bound on Iterated Convolution Powers -/

/-- **Inductive Factorial Bound for Volterra Convolution Powers**:
    If `R : ℝ → ℝ` is continuous and satisfies `|R t| ≤ C * t^m` for all `t ∈ [0, T]`
    (`C ≥ 0`, `m : ℕ`), then for every `n : ℕ` and every `t ∈ [0, T]`:
    `|volterraPow R n t| ≤ (C * t^m) * (C * t^{m+1})^n / n!`. -/
theorem volterraPow_abs_bound {R : ℝ → ℝ} {C T : ℝ} {m : ℕ}
    (hC : 0 ≤ C) (hR_cont : Continuous R)
    (hR_bound : ∀ t ∈ Icc 0 T, |R t| ≤ C * t ^ m) :
    ∀ (n : ℕ) (t : ℝ), t ∈ Icc 0 T →
      |volterraPow R n t| ≤ (C * t ^ m) * (C * t ^ (m + 1)) ^ n / (Nat.factorial n : ℝ) := by
  intro n
  induction n with
  | zero =>
    intro t ht
    simp only [volterraPow, pow_zero, mul_one, Nat.factorial_zero, Nat.cast_one, div_one]
    exact hR_bound t ht
  | succ n ih =>
    intro t ht
    have ht0 : 0 ≤ t := ht.1
    have htT : t ≤ T := ht.2
    unfold volterraPow volterraConv
    have hstep1 :
        |∫ s in (0 : ℝ)..t, R (t - s) * volterraPow R n s| ≤
          ∫ s in (0 : ℝ)..t, |R (t - s) * volterraPow R n s| := by
      exact intervalIntegral.abs_integral_le_integral_abs ht0
    have hint_lhs : IntervalIntegrable
        (fun s : ℝ => |R (t - s) * volterraPow R n s|) volume 0 t := by
      have hc : Continuous (fun s : ℝ => |R (t - s) * volterraPow R n s|) :=
        ((hR_cont.comp (continuous_const.sub continuous_id)).mul
          (continuous_volterraPow hR_cont n)).abs
      exact hc.intervalIntegrable 0 t
    have hpoint : ∀ s ∈ Icc (0 : ℝ) t,
        |R (t - s) * volterraPow R n s| ≤
          (C ^ (n + 2) * t ^ (m * (n + 2)) / (Nat.factorial n : ℝ)) * s ^ n := by
      intro s hs
      have hs0 : 0 ≤ s := hs.1
      have hst : s ≤ t := hs.2
      have hts_mem : t - s ∈ Icc 0 T := ⟨by linarith, by linarith⟩
      have hs_mem : s ∈ Icc 0 T := ⟨hs0, le_trans hst htT⟩
      have hbR : |R (t - s)| ≤ C * t ^ m := by
        calc |R (t - s)| ≤ C * (t - s) ^ m := hR_bound (t - s) hts_mem
          _ ≤ C * t ^ m := by
            apply mul_le_mul_of_nonneg_left _ hC
            exact pow_le_pow_left₀ (by linarith) (by linarith) m
      have hbP : |volterraPow R n s| ≤
          (C * t ^ m) * (C * t ^ m) ^ n * s ^ n / (Nat.factorial n : ℝ) := by
        have h1 := ih s hs_mem
        have hsm : s ^ m ≤ t ^ m := pow_le_pow_left₀ hs0 hst m
        have hfac_pos : (0 : ℝ) < (Nat.factorial n : ℝ) := Nat.cast_pos.mpr (Nat.factorial_pos n)
        have hrew : (C * s ^ m) * (C * s ^ (m + 1)) ^ n =
            (C * s ^ m) * (C * s ^ m) ^ n * s ^ n := by
          rw [pow_succ, mul_pow, mul_pow, mul_pow]
          ring
        rw [hrew] at h1
        refine h1.trans (div_le_div_of_nonneg_right ?_ hfac_pos.le)
        apply mul_le_mul_of_nonneg_right _ (pow_nonneg hs0 n)
        exact mul_le_mul
          (mul_le_mul_of_nonneg_left hsm hC)
          (pow_le_pow_left₀ (mul_nonneg hC (pow_nonneg hs0 m))
            (mul_le_mul_of_nonneg_left hsm hC) n)
          (pow_nonneg (mul_nonneg hC (pow_nonneg hs0 m)) n)
          (mul_nonneg hC (pow_nonneg ht0 m))
      calc |R (t - s) * volterraPow R n s|
          = |R (t - s)| * |volterraPow R n s| := abs_mul _ _
        _ ≤ (C * t ^ m) * ((C * t ^ m) * (C * t ^ m) ^ n * s ^ n / (Nat.factorial n : ℝ)) :=
            mul_le_mul hbR hbP (abs_nonneg _) (mul_nonneg hC (pow_nonneg ht0 m))
        _ = (C ^ (n + 2) * t ^ (m * (n + 2)) / (Nat.factorial n : ℝ)) * s ^ n := by
            rw [mul_pow, ← pow_mul]
            ring_nf
    let A : ℝ := C ^ (n + 2) * t ^ (m * (n + 2)) / (Nat.factorial n : ℝ)
    have hint_rhs : IntervalIntegrable (fun s : ℝ => A * s ^ n) volume 0 t :=
      ((continuous_const.mul (continuous_pow n))).intervalIntegrable 0 t
    have hstep2 :
        ∫ s in (0 : ℝ)..t, |R (t - s) * volterraPow R n s| ≤
          ∫ s in (0 : ℝ)..t, A * s ^ n := by
      exact intervalIntegral.integral_mono_on ht0 hint_lhs hint_rhs hpoint
    have hpow_int : ∫ s in (0 : ℝ)..t, A * s ^ n = A * (t ^ (n + 1) / ((n : ℝ) + 1)) := by
      rw [intervalIntegral.integral_const_mul, integral_pow]
      simp [zero_pow (Nat.succ_ne_zero n)]
    calc |∫ s in (0 : ℝ)..t, R (t - s) * volterraPow R n s|
        ≤ ∫ s in (0 : ℝ)..t, A * s ^ n := hstep1.trans hstep2
      _ = A * (t ^ (n + 1) / ((n : ℝ) + 1)) := hpow_int
      _ = (C * t ^ m) * (C * t ^ (m + 1)) ^ (n + 1) / (Nat.factorial (n + 1) : ℝ) := by
          dsimp only [A]
          rw [Nat.factorial_succ, Nat.cast_mul]
          have hn1 : ((n : ℝ) + 1) ≠ 0 := by positivity
          have hfac : (Nat.factorial n : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.factorial_ne_zero n)
          rw [show ((n + 1 : ℕ) : ℝ) = (n : ℝ) + 1 by push_cast; ring]
          rw [mul_pow, ← pow_mul]
          field_simp [hn1, hfac]
          ring_nf

/-! ## Part 3: Convergence & Exponential Bound of the Neumann–Volterra Resolvent Series -/

/-- Alternating Neumann–Volterra resolvent kernel
    `Φ(t) = ∑' n, (-1)^n * volterraPow R n t`. -/
noncomputable def volterraResolvent (R : ℝ → ℝ) (t : ℝ) : ℝ :=
  ∑' n : ℕ, (-1 : ℝ) ^ n * volterraPow R n t

/-- **Absolute Convergence & Exponential Envelope of the Neumann–Volterra Resolvent**:
    For every `t ∈ [0, T]`, the alternating series defining `volterraResolvent R t` is
    absolutely summable and satisfies `|volterraResolvent R t| ≤ (C * t^m) * exp(C * t^{m+1})`. -/
theorem volterraResolvent_summable_and_bound {R : ℝ → ℝ} {C T : ℝ} {m : ℕ}
    (hC : 0 ≤ C) (hR_cont : Continuous R)
    (hR_bound : ∀ t ∈ Icc 0 T, |R t| ≤ C * t ^ m)
    {t : ℝ} (ht : t ∈ Icc 0 T) :
    Summable (fun n : ℕ => (-1 : ℝ) ^ n * volterraPow R n t) ∧
    |volterraResolvent R t| ≤ (C * t ^ m) * Real.exp (C * t ^ (m + 1)) := by
  let x : ℝ := C * t ^ (m + 1)
  have hmaj_summable : Summable (fun n : ℕ => (C * t ^ m) * (x ^ n / (Nat.factorial n : ℝ))) :=
    (Real.summable_pow_div_factorial x).mul_left (C * t ^ m)
  have hterm_bound : ∀ n : ℕ,
      |(-1 : ℝ) ^ n * volterraPow R n t| ≤ (C * t ^ m) * (x ^ n / (Nat.factorial n : ℝ)) := by
    intro n
    have h1 : |(-1 : ℝ) ^ n| = 1 := by simp
    rw [abs_mul, h1, one_mul, ← mul_div_assoc]
    exact volterraPow_abs_bound hC hR_cont hR_bound n t ht
  have habs_summable : Summable (fun n : ℕ => |(-1 : ℝ) ^ n * volterraPow R n t|) :=
    Summable.of_nonneg_of_le (fun _ => abs_nonneg _) hterm_bound hmaj_summable
  have hsummable : Summable (fun n : ℕ => (-1 : ℝ) ^ n * volterraPow R n t) :=
    habs_summable.of_abs
  refine ⟨hsummable, ?_⟩
  unfold volterraResolvent
  have hexp_eq : ∑' n : ℕ, (C * t ^ m) * (x ^ n / (Nat.factorial n : ℝ)) =
      (C * t ^ m) * Real.exp x := by
    rw [tsum_mul_left, Real.exp_eq_exp_ℝ, NormedSpace.exp_eq_tsum_div]
  calc |∑' n : ℕ, (-1 : ℝ) ^ n * volterraPow R n t|
      ≤ ∑' n : ℕ, |(-1 : ℝ) ^ n * volterraPow R n t| := by
        have hn : Summable (fun n : ℕ => ‖(-1 : ℝ) ^ n * volterraPow R n t‖) := by
          simpa only [Real.norm_eq_abs] using habs_summable
        have h := norm_tsum_le_tsum_norm hn
        simpa only [Real.norm_eq_abs] using h
    _ ≤ ∑' n : ℕ, (C * t ^ m) * (x ^ n / (Nat.factorial n : ℝ)) :=
        Summable.tsum_le_tsum hterm_bound habs_summable hmaj_summable
    _ = (C * t ^ m) * Real.exp x := hexp_eq

/-! ## Part 4: Global `O(t^{m+1})` Duhamel Remainder & Discharge of `a₂(x₀)` Limit -/

/-- **Global Duhamel Remainder Bound (`O(t^{m+1})`)**:
    Given a bounded scaled parametrix `|H(s)| ≤ M` on `[0, T]` and an integrable resolvent `Φ`
    obeying `|Φ(s)| ≤ (C * s^m) * exp(C * T^{m+1})` on `[0, T]`, the Duhamel remainder
    `rem(t) = ∫ s in 0..t, H (t - s) * Φ s` obeys
    `|rem(t)| ≤ (M * C * Real.exp (C * T^{m+1})) * t^{m+1}` for every `t ∈ [0, T]`. -/
theorem duhamel_global_remainder_bound {H Φ : ℝ → ℝ} {M C T : ℝ} {m : ℕ}
    (hM : 0 ≤ M) (hC : 0 ≤ C)
    (hH_bound : ∀ s ∈ Icc 0 T, |H s| ≤ M)
    (hΦ_bound : ∀ s ∈ Icc 0 T, |Φ s| ≤ (C * s ^ m) * Real.exp (C * T ^ (m + 1)))
    (hint : ∀ t ∈ Icc 0 T, IntervalIntegrable (fun s : ℝ => |H (t - s) * Φ s|) volume 0 t)
    {t : ℝ} (ht : t ∈ Icc 0 T) :
    |volterraConv H Φ t| ≤ (M * C * Real.exp (C * T ^ (m + 1))) * t ^ (m + 1) := by
  have ht0 : 0 ≤ t := ht.1
  have htT : t ≤ T := ht.2
  unfold volterraConv
  have h1 : |∫ s in (0 : ℝ)..t, H (t - s) * Φ s| ≤
      ∫ s in (0 : ℝ)..t, |H (t - s) * Φ s| :=
    intervalIntegral.abs_integral_le_integral_abs ht0
  let B : ℝ := M * C * Real.exp (C * T ^ (m + 1))
  have hB_nonneg : 0 ≤ B := by positivity
  have hpt : ∀ s ∈ Icc (0 : ℝ) t, |H (t - s) * Φ s| ≤ B * t ^ m := by
    intro s hs
    have hs_mem : s ∈ Icc 0 T := ⟨hs.1, le_trans hs.2 htT⟩
    have hts_mem : t - s ∈ Icc 0 T := ⟨by linarith [hs.2], by linarith [hs.1]⟩
    have hsm : s ^ m ≤ t ^ m := pow_le_pow_left₀ hs.1 hs.2 m
    calc |H (t - s) * Φ s|
        = |H (t - s)| * |Φ s| := abs_mul _ _
      _ ≤ M * ((C * s ^ m) * Real.exp (C * T ^ (m + 1))) :=
          mul_le_mul (hH_bound (t - s) hts_mem) (hΦ_bound s hs_mem) (abs_nonneg _) hM
      _ = B * s ^ m := by dsimp only [B]; ring
      _ ≤ B * t ^ m := mul_le_mul_of_nonneg_left hsm hB_nonneg
  have h2 : ∫ s in (0 : ℝ)..t, |H (t - s) * Φ s| ≤ ∫ _ in (0 : ℝ)..t, B * t ^ m :=
    intervalIntegral.integral_mono_on ht0 (hint t ht) _root_.intervalIntegrable_const hpt
  have hconst : ∫ _ in (0 : ℝ)..t, B * t ^ m = B * t ^ (m + 1) := by
    rw [intervalIntegral.integral_const, sub_zero, smul_eq_mul, pow_succ]
    ring
  exact (h1.trans h2).trans_eq hconst

/-- **End-to-End Inhomogeneous 4D Spin-Dirac `a₂(x₀) = -(1/3) R(x₀)` Limit With Global Duhamel Remainder**:
    Specializes `m = 1` (`|R_defect(t)| ≤ C t` on `[0, t₀]`) and feeds the proved global
    Duhamel–Volterra remainder bound directly into
    `InhomogeneousHeatKernelParametrix.inhomogeneous_spin_dirac_a2_asymptotic_limit`. -/
theorem global_duhamel_spin_dirac_a2_limit (R_x₀ M C t₀ : ℝ)
    (ht₀ : 0 < t₀) (hM : 0 ≤ M) (hC : 0 ≤ C)
    (H R_defect : ℝ → ℝ)
    (hR_cont : Continuous R_defect)
    (hH_bound : ∀ s ∈ Icc 0 t₀, |H s| ≤ M)
    (hR_bound : ∀ s ∈ Icc 0 t₀, |R_defect s| ≤ C * s)
    (hint : ∀ t ∈ Icc 0 t₀,
      IntervalIntegrable (fun s : ℝ => |H (t - s) * volterraResolvent R_defect s|) volume 0 t) :
    Tendsto
      (fun t : ℝ =>
        let rem := volterraConv H (volterraResolvent R_defect) t
        let K_diag := (4 * Real.pi * t) ^ (-2 : ℤ) * (4 + t * (-(1 / 3 : ℝ) * R_x₀) + rem)
        ((4 * Real.pi * t) ^ 2 * K_diag - 4) / t)
      (nhdsWithin 0 (Ioi 0)) (nhds (-(1 / 3 : ℝ) * R_x₀)) := by
  let C_rem : ℝ := M * C * Real.exp (C * t₀ ^ 2)
  have hΦ_bound : ∀ s ∈ Icc 0 t₀,
      |volterraResolvent R_defect s| ≤ (C * s ^ 1) * Real.exp (C * t₀ ^ (1 + 1)) := by
    intro s hs
    have h1 := (volterraResolvent_summable_and_bound (m := 1) hC hR_cont
      (fun u hu => by simpa using hR_bound u hu) hs).2
    have hexp_le : Real.exp (C * s ^ (1 + 1)) ≤ Real.exp (C * t₀ ^ (1 + 1)) :=
      Real.exp_le_exp.mpr
        (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hs.1 hs.2 (1 + 1)) hC)
    exact h1.trans (mul_le_mul_of_nonneg_left hexp_le (mul_nonneg hC (pow_nonneg hs.1 1)))
  have hrem_bound : ∀ t : ℝ, 0 < t → t ≤ t₀ →
      |volterraConv H (volterraResolvent R_defect) t| ≤ C_rem * t ^ 2 := by
    intro t ht_pos ht_le
    have h := duhamel_global_remainder_bound (m := 1) hM hC hH_bound hΦ_bound hint
      ⟨le_of_lt ht_pos, ht_le⟩
    simpa [C_rem, show (1 + 1 : ℕ) = 2 by norm_num] using h
  exact inhomogeneous_spin_dirac_a2_asymptotic_limit R_x₀ C_rem t₀ ht₀
    (volterraConv H (volterraResolvent R_defect)) hrem_bound

end D0.Condensed.DuhamelVolterraHeatKernel
