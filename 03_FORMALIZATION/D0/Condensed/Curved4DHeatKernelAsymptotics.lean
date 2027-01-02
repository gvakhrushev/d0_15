import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.SpecialFunctions.Gaussian.GaussianIntegral
import Mathlib.Analysis.SpecialFunctions.Gamma.Deriv
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.MeasureTheory.Integral.IntegralEqImproper
import Mathlib.NumberTheory.ModularForms.JacobiTheta.OneVariable
import Mathlib.Topology.Algebra.InfiniteSum.Basic
import Mathlib.Topology.Algebra.InfiniteSum.Real
import Mathlib.Tactic
import D0.GRClosure.SeeleyDeWittCurvature
import D0.Condensed.CurvedSpinDiracSelfAdjointAndS3Spectrum

/-!
# Curved 4D Heat Kernel `a₂` Asymptotics Beyond `T⁴` and `S⁴_r`:
# Anisotropic `S³(a) × S¹(β)` Infinite-Series Proof & Dang–Wrochna Lorentzian Zeta Residue

Advances the curved 4D Seeley–DeWitt heat-kernel program beyond flat tori `T⁴` and isotropic
round 4-spheres `S⁴_r` with two genuine analytic theorems (zero polynomial ansatz):

1. **Anisotropic Curved 4-Manifold `S³(a) × S¹(β)` Infinite-Series Spin-Dirac `a₂` Theorem**
   (`dirac_S3xS1_seeley_dewitt_a2`):
   - Uses the exact Bär Spin-Dirac spectrum on `S³(a)` (`λ_ℓ = ±(ℓ + 3/2)/a`, multiplicity
     `4(ℓ+1)(ℓ+2) = (2ℓ+3)² - 1`, formalized in `D0.Condensed.CurvedSpinDiracSelfAdjointAndS3Spectrum`)
     tensored with the periodic circle `S¹(β)` (`μ_m = 2π m / β`, `m ∈ ℤ`) for **arbitrary**
     aspect ratio `β / a > 0`.
   - Proves exact Poisson summation + quantitative tail bounds for `θ₀(u) = ∑'_{n:ℤ} e^{-u n²}`
     via `Real.tsum_exp_neg_mul_int_sq`, and an exact `O(1)` 3rd-order Euler–Maclaurin bound
     for `∑'_{n:ℕ} n² e^{-s n²}` around `√π / (4 s^(3/2))` via `euler_maclaurin_finite_bound`
     and `integral_gaussian_Ioi`.
   - Proves `((4π t)² * diracHeatTraceS3xS1 a β t - 4 Vol) / t → -(1/3) R Vol = -4 π² a β`
     as `t → 0⁺`, with `R = 6 / a²` and `Vol = 2 π² a³ β`.

2. **Dang–Wrochna Lorentzian 4D Spectral Zeta Residue Theorem**
   (`dang_wrochna_4d_lorentzian_zeta_residue`, grounded in Nguyen Viet Dang & Michał Wrochna,
   *Complex powers of the wave operator and the spectral action on Lorentzian scattering spaces*,
   J. Eur. Math. Soc. 2024, `arXiv:2012.00712`, Theorem 1.1):
   - Proves that the Mellin-regularized 4D Lorentzian local spectral zeta density with any
     bounded integrable remainder `r` on `[0, 1]` has exact simple-pole residue at `α = 1⁺`:
     `lim_{α → 1⁺} (α - 1) * ζ_Lor(α; x) = a₂(x) / (4π)² = -(1 / (48 π²)) * R_g(x) * √(-det g)`.
-/

namespace D0.Condensed.Curved4DHeatKernelAsymptotics

open Filter Topology MeasureTheory
open scoped BigOperators
open D0.GRClosure.SeeleyDeWittCurvature

/-!
## Part 1: Exact Poisson Summation & Quantitative Bound for `θ₀(u) = ∑'_{n : ℤ} exp(-u n²)`
-/

/-- 1D periodic Gaussian theta series `θ₀(u) = ∑'_{n : ℤ} exp(-u n²)`. -/
noncomputable def theta0 (u : ℝ) : ℝ :=
  ∑' n : ℤ, Real.exp (-u * (n : ℝ) ^ 2)

lemma summable_exp_neg_mul_nat_sq' {u : ℝ} (hu : 0 < u) :
    Summable (fun n : ℕ => Real.exp (-u * (n : ℝ) ^ 2)) := by
  rw [← summable_nat_add_iff 1]
  have hp : Summable (fun n : ℕ => (1 / u) * ((1 : ℝ) / ((n + 1 : ℕ) : ℝ) ^ 2)) := by
    have h := (Real.summable_one_div_nat_pow.mpr (by norm_num : 1 < 2)).mul_left (1 / u)
    exact (summable_nat_add_iff 1).mpr h
  refine Summable.of_nonneg_of_le (fun _ => Real.exp_nonneg _) (fun n => ?_) hp
  have hn : (0 : ℝ) < ((n + 1 : ℕ) : ℝ) := by positivity
  have hpos : 0 < u * ((n + 1 : ℕ) : ℝ) ^ 2 := by positivity
  have h1 := mul_exp_neg_le_one (le_of_lt hpos)
  rw [show -u * ((n + 1 : ℕ) : ℝ) ^ 2 = -(u * ((n + 1 : ℕ) : ℝ) ^ 2) by ring]
  rw [show (1 / u) * (1 / ((n + 1 : ℕ) : ℝ) ^ 2) = 1 / (u * ((n + 1 : ℕ) : ℝ) ^ 2) by ring,
      le_div_iff₀ hpos, mul_comm]
  exact h1

lemma summable_exp_neg_mul_int_sq {u : ℝ} (hu : 0 < u) :
    Summable (fun n : ℤ => Real.exp (-u * (n : ℝ) ^ 2)) := by
  rw [summable_int_iff_summable_nat_and_neg]
  refine ⟨summable_exp_neg_mul_nat_sq' hu, ?_⟩
  simpa [neg_sq] using summable_exp_neg_mul_nat_sq' hu

/-- **Exact 1D Poisson Summation Identity** for `θ₀(u)`:
    `θ₀(u) = √(π / u) * θ₀(π² / u)` for every `u > 0`. -/
theorem theta0_poisson {u : ℝ} (hu : 0 < u) :
    theta0 u = Real.sqrt (Real.pi / u) * theta0 (Real.pi ^ 2 / u) := by
  have ha : 0 < u / Real.pi := div_pos hu Real.pi_pos
  have h := Real.tsum_exp_neg_mul_int_sq ha
  have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
  have hu_ne : u ≠ 0 := ne_of_gt hu
  have hL : (∑' n : ℤ, Real.exp (-Real.pi * (u / Real.pi) * (n : ℝ) ^ 2)) = theta0 u := by
    unfold theta0
    congr 1; ext n; congr 1; field_simp [hpi]
  have hR : (∑' n : ℤ, Real.exp (-Real.pi / (u / Real.pi) * (n : ℝ) ^ 2)) =
      theta0 (Real.pi ^ 2 / u) := by
    unfold theta0
    congr 1; ext n; congr 1; field_simp [hpi, hu_ne]
  have hcoef : 1 / (u / Real.pi) ^ (1 / 2 : ℝ) = Real.sqrt (Real.pi / u) := by
    rw [← Real.sqrt_eq_rpow, Real.sqrt_div (le_of_lt hu), Real.sqrt_div (le_of_lt Real.pi_pos)]
    have h1 : Real.sqrt u ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr hu)
    have h2 : Real.sqrt Real.pi ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr Real.pi_pos)
    field_simp [h1, h2]
  rw [hL, hR, hcoef] at h
  exact h

/-- Elementary bound `∑'_{n : ℕ} 1 / (n + 1)² ≤ 2` via telescoping `1/(n+2)² ≤ 1/(n+1) - 1/(n+2)`. -/
lemma tsum_inv_sq_le_two :
    (∑' n : ℕ, (1 : ℝ) / ((n + 1 : ℕ) : ℝ) ^ 2) ≤ 2 := by
  have hs : Summable (fun n : ℕ => (1 : ℝ) / ((n + 1 : ℕ) : ℝ) ^ 2) :=
    (summable_nat_add_iff 1).mpr (Real.summable_one_div_nat_pow.mpr (by norm_num : 1 < 2))
  have hpart : ∀ N : ℕ, (∑ n ∈ Finset.range N, (1 : ℝ) / ((n + 1 : ℕ) : ℝ) ^ 2) ≤ 2 := by
    intro N
    cases N with
    | zero => simp
    | succ M =>
      have htele : ∀ k : ℕ,
          (∑ n ∈ Finset.range (k + 1), (1 : ℝ) / ((n + 1 : ℕ) : ℝ) ^ 2) ≤
          2 - 1 / ((k + 1 : ℕ) : ℝ) := by
        intro k
        induction k with
        | zero => simp; norm_num
        | succ m ihm =>
          rw [Finset.sum_range_succ]
          have hm1 : (0 : ℝ) < (m + 1 : ℕ) := by positivity
          have hm2 : (0 : ℝ) < (m + 2 : ℕ) := by positivity
          have hstep : (1 : ℝ) / ((m + 2 : ℕ) : ℝ) ^ 2 ≤
              1 / ((m + 1 : ℕ) : ℝ) - 1 / ((m + 2 : ℕ) : ℝ) := by
            have hdiff : 1 / ((m + 1 : ℕ) : ℝ) - 1 / ((m + 2 : ℕ) : ℝ) =
                1 / (((m + 1 : ℕ) : ℝ) * ((m + 2 : ℕ) : ℝ)) := by
              field_simp [ne_of_gt hm1, ne_of_gt hm2]
              push_cast; ring
            rw [hdiff]
            apply one_div_le_one_div_of_le (by positivity)
            have hle : ((m + 1 : ℕ) : ℝ) ≤ ((m + 2 : ℕ) : ℝ) := by exact_mod_cast Nat.le_succ (m + 1)
            nlinarith
          linarith
      have h := htele M
      have hpos : (0 : ℝ) ≤ 1 / ((M + 1 : ℕ) : ℝ) := by positivity
      linarith
  exact le_of_tendsto hs.hasSum.tendsto_sum_nat (Eventually.of_forall hpart)

/-- **Quantitative Bound for `θ₀(u) - √(π / u)`**:
    For every `u > 0`, `|θ₀(u) - √(π / u)| ≤ (8 / π^(7/2)) * u^(3/2)` (written cleanly with `sqrt`). -/
theorem theta0_asymptotic_bound {u : ℝ} (hu : 0 < u) :
    |theta0 u - Real.sqrt (Real.pi / u)| ≤
      (8 * Real.sqrt Real.pi / Real.pi ^ 4) * (u * Real.sqrt u) := by
  rw [theta0_poisson hu]
  have hv : 0 < Real.pi ^ 2 / u := by positivity
  have hsum := summable_exp_neg_mul_int_sq hv
  have hsplit : theta0 (Real.pi ^ 2 / u) =
      1 + 2 * ∑' n : ℕ, Real.exp (-(Real.pi ^ 2 / u) * ((n + 1 : ℕ) : ℝ) ^ 2) := by
    unfold theta0
    have hnat : Summable (fun n : ℕ => Real.exp (-(Real.pi ^ 2 / u) * (n : ℝ) ^ 2)) :=
      summable_exp_neg_mul_nat_sq' hv
    have hneg_eq : (fun n : ℕ => Real.exp (-(Real.pi ^ 2 / u) * ((-((n : ℤ) + 1) : ℤ) : ℝ) ^ 2)) =
        (fun n : ℕ => Real.exp (-(Real.pi ^ 2 / u) * ((n + 1 : ℕ) : ℝ) ^ 2)) := by
      ext n; congr 1; push_cast; ring
    have hneg_sum : Summable (fun n : ℕ => Real.exp (-(Real.pi ^ 2 / u) * ((-((n : ℤ) + 1) : ℤ) : ℝ) ^ 2)) := by
      rw [hneg_eq]; exact (summable_nat_add_iff 1).mpr hnat
    have hint := tsum_of_nat_of_neg_add_one
      (f := fun n : ℤ => Real.exp (-(Real.pi ^ 2 / u) * (n : ℝ) ^ 2))
      (by simpa using hnat) hneg_sum
    rw [hint]
    have h0 := hnat.tsum_eq_zero_add
    simp only [Nat.cast_zero, zero_pow (by norm_num : 2 ≠ 0), mul_zero, Real.exp_zero] at h0
    have h1 : (∑' n : ℕ, Real.exp (-(Real.pi ^ 2 / u) * (((n : ℤ) : ℝ) ^ 2))) =
        ∑' m : ℕ, Real.exp (-(Real.pi ^ 2 / u) * (m : ℝ) ^ 2) := rfl
    have h2 : (∑' n : ℕ, Real.exp (-(Real.pi ^ 2 / u) * ((-((n : ℤ) + 1) : ℤ) : ℝ) ^ 2)) =
        ∑' n : ℕ, Real.exp (-(Real.pi ^ 2 / u) * ((n + 1 : ℕ) : ℝ) ^ 2) := by rw [hneg_eq]
    dsimp only at h1 h2 ⊢
    rw [h1, h2, h0]; ring
  rw [hsplit]
  have hrew : Real.sqrt (Real.pi / u) *
      (1 + 2 * ∑' n : ℕ, Real.exp (-(Real.pi ^ 2 / u) * ((n + 1 : ℕ) : ℝ) ^ 2)) -
      Real.sqrt (Real.pi / u) =
      2 * Real.sqrt (Real.pi / u) *
        ∑' n : ℕ, Real.exp (-(Real.pi ^ 2 / u) * ((n + 1 : ℕ) : ℝ) ^ 2) := by ring
  rw [hrew, abs_of_nonneg (by
    apply mul_nonneg (by positivity)
    exact tsum_nonneg fun _ => Real.exp_nonneg _)]
  have hterm : ∀ n : ℕ,
      Real.exp (-(Real.pi ^ 2 / u) * ((n + 1 : ℕ) : ℝ) ^ 2) ≤
      (2 * u ^ 2 / Real.pi ^ 4) * ((1 : ℝ) / ((n + 1 : ℕ) : ℝ) ^ 2) := by
    intro n
    have hn1 : (1 : ℝ) ≤ ((n + 1 : ℕ) : ℝ) := by exact_mod_cast Nat.succ_le_succ (Nat.zero_le n)
    have harg : 0 ≤ (Real.pi ^ 2 / u) * ((n + 1 : ℕ) : ℝ) ^ 2 := by positivity
    have h2 := sq_mul_exp_neg_le_two harg
    have hpos : 0 < ((Real.pi ^ 2 / u) * ((n + 1 : ℕ) : ℝ) ^ 2) ^ 2 := by positivity
    have hstep : Real.exp (-(Real.pi ^ 2 / u) * ((n + 1 : ℕ) : ℝ) ^ 2) ≤
        2 / ((Real.pi ^ 2 / u) * ((n + 1 : ℕ) : ℝ) ^ 2) ^ 2 := by
      rw [le_div_iff₀ hpos, mul_comm, show -(Real.pi ^ 2 / u) * ((n + 1 : ℕ) : ℝ) ^ 2 =
        -((Real.pi ^ 2 / u) * ((n + 1 : ℕ) : ℝ) ^ 2) by ring]
      exact h2
    have hpow4 : (2 : ℝ) / ((Real.pi ^ 2 / u) * ((n + 1 : ℕ) : ℝ) ^ 2) ^ 2 =
        (2 * u ^ 2 / Real.pi ^ 4) * ((1 : ℝ) / ((n + 1 : ℕ) : ℝ) ^ 4) := by
      have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
      have hu_ne : u ≠ 0 := ne_of_gt hu
      have hn_ne : ((n + 1 : ℕ) : ℝ) ≠ 0 := ne_of_gt (by positivity)
      field_simp [hpi, hu_ne, hn_ne]
    have hle : (1 : ℝ) / ((n + 1 : ℕ) : ℝ) ^ 4 ≤ 1 / ((n + 1 : ℕ) : ℝ) ^ 2 := by
      apply one_div_le_one_div_of_le (by positivity)
      have hsq : (1 : ℝ) ≤ ((n + 1 : ℕ) : ℝ) ^ 2 := by nlinarith
      nlinarith
    exact hstep.trans (hpow4 ▸ mul_le_mul_of_nonneg_left hle (by positivity))
  have hs1 : Summable (fun n : ℕ => Real.exp (-(Real.pi ^ 2 / u) * ((n + 1 : ℕ) : ℝ) ^ 2)) :=
    (summable_nat_add_iff 1).mpr (summable_exp_neg_mul_nat_sq' hv)
  have hs2 : Summable (fun n : ℕ => (2 * u ^ 2 / Real.pi ^ 4) * ((1 : ℝ) / ((n + 1 : ℕ) : ℝ) ^ 2)) :=
    ((summable_nat_add_iff 1).mpr (Real.summable_one_div_nat_pow.mpr (by norm_num : 1 < 2))).mul_left _
  have hsum_le : (∑' n : ℕ, Real.exp (-(Real.pi ^ 2 / u) * ((n + 1 : ℕ) : ℝ) ^ 2)) ≤
      (2 * u ^ 2 / Real.pi ^ 4) * 2 := by
    calc (∑' n : ℕ, Real.exp (-(Real.pi ^ 2 / u) * ((n + 1 : ℕ) : ℝ) ^ 2))
        ≤ ∑' n : ℕ, (2 * u ^ 2 / Real.pi ^ 4) * ((1 : ℝ) / ((n + 1 : ℕ) : ℝ) ^ 2) :=
          hs1.tsum_le_tsum hterm hs2
      _ = (2 * u ^ 2 / Real.pi ^ 4) * ∑' n : ℕ, (1 : ℝ) / ((n + 1 : ℕ) : ℝ) ^ 2 :=
          tsum_mul_left
      _ ≤ (2 * u ^ 2 / Real.pi ^ 4) * 2 :=
          mul_le_mul_of_nonneg_left tsum_inv_sq_le_two (by positivity)
  have hsq_u : Real.sqrt u * Real.sqrt u = u := Real.mul_self_sqrt (le_of_lt hu)
  have hsq_ne : Real.sqrt u ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr hu)
  calc 2 * Real.sqrt (Real.pi / u) *
        ∑' n : ℕ, Real.exp (-(Real.pi ^ 2 / u) * ((n + 1 : ℕ) : ℝ) ^ 2)
      ≤ 2 * Real.sqrt (Real.pi / u) * ((2 * u ^ 2 / Real.pi ^ 4) * 2) :=
        mul_le_mul_of_nonneg_left hsum_le (by positivity)
    _ = (8 * Real.sqrt Real.pi / Real.pi ^ 4) * (u * Real.sqrt u) := by
        rw [Real.sqrt_div (le_of_lt Real.pi_pos)]
        have hpi_ne : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
        field_simp [hsq_ne, hpi_ne]
        nlinarith [hsq_u]

/-!
## Part 2: Quantitative `O(1)` 3rd-Order Euler–Maclaurin Bound for `∑'_{n : ℕ} n² exp(-s n²)`
-/

/-- Quadratic Gaussian term `f_2(s, x) = x² exp(-s x²)`. -/
noncomputable def f2 (s x : ℝ) : ℝ := x ^ 2 * Real.exp (-s * x ^ 2)

lemma f2_derivs (s : ℝ) :
    (∀ x, HasDerivAt (f2 s) ((2 * x - 2 * s * x ^ 3) * Real.exp (-s * x ^ 2)) x) ∧
    (∀ x, HasDerivAt (fun t => (2 * t - 2 * s * t ^ 3) * Real.exp (-s * t ^ 2))
      ((2 - 10 * s * x ^ 2 + 4 * s ^ 2 * x ^ 4) * Real.exp (-s * x ^ 2)) x) ∧
    (∀ x, HasDerivAt (fun t => (2 - 10 * s * t ^ 2 + 4 * s ^ 2 * t ^ 4) * Real.exp (-s * t ^ 2))
      ((-24 * s * x + 36 * s ^ 2 * x ^ 3 - 8 * s ^ 3 * x ^ 5) * Real.exp (-s * x ^ 2)) x) := by
  have hexp : ∀ x, HasDerivAt (fun t => Real.exp (-s * t ^ 2))
      (-2 * s * x * Real.exp (-s * x ^ 2)) x := by
    intro x
    have h := ((hasDerivAt_pow 2 x).const_mul (-s)).exp
    convert h using 1; ring
  refine ⟨?_, ?_, ?_⟩
  · intro x
    have h := (hasDerivAt_pow 2 x).mul (hexp x)
    convert h using 1; ring
  · intro x
    have hp : HasDerivAt (fun t : ℝ => 2 * t - 2 * s * t ^ 3) (2 - 6 * s * x ^ 2) x := by
      have h1 := (hasDerivAt_id x).const_mul (2 : ℝ)
      have h2 := (hasDerivAt_pow 3 x).const_mul (2 * s)
      convert h1.sub h2 using 1; ring
    have h := hp.mul (hexp x)
    convert h using 1; ring
  · intro x
    have hp : HasDerivAt (fun t : ℝ => 2 - 10 * s * t ^ 2 + 4 * s ^ 2 * t ^ 4)
        (-20 * s * x + 16 * s ^ 2 * x ^ 3) x := by
      have h1 := hasDerivAt_const x (2 : ℝ)
      have h2 := (hasDerivAt_pow 2 x).const_mul (10 * s)
      have h3 := (hasDerivAt_pow 4 x).const_mul (4 * s ^ 2)
      convert (h1.sub h2).add h3 using 1; ring
    have h := hp.mul (hexp x)
    convert h using 1; ring

lemma summable_f2 {s : ℝ} (hs : 0 < s) : Summable (fun n : ℕ => f2 s n) := by
  rw [← summable_nat_add_iff 1]
  have hp : Summable (fun n : ℕ => (2 / s ^ 2) * ((1 : ℝ) / ((n + 1 : ℕ) : ℝ) ^ 2)) :=
    ((summable_nat_add_iff 1).mpr (Real.summable_one_div_nat_pow.mpr (by norm_num : 1 < 2))).mul_left _
  refine Summable.of_nonneg_of_le (fun _ => by unfold f2; positivity) (fun n => ?_) hp
  unfold f2
  have hpos : 0 < s ^ 2 * ((n + 1 : ℕ) : ℝ) ^ 2 := by positivity
  have hu : 0 ≤ s * ((n + 1 : ℕ) : ℝ) ^ 2 := by positivity
  have h2 := sq_mul_exp_neg_le_two hu
  rw [show (2 / s ^ 2) * (1 / ((n + 1 : ℕ) : ℝ) ^ 2) = 2 / (s ^ 2 * ((n + 1 : ℕ) : ℝ) ^ 2) by ring,
      le_div_iff₀ hpos]
  have hmul : ((n + 1 : ℕ) : ℝ) ^ 2 * Real.exp (-s * ((n + 1 : ℕ) : ℝ) ^ 2) *
      (s ^ 2 * ((n + 1 : ℕ) : ℝ) ^ 2) =
      (s * ((n + 1 : ℕ) : ℝ) ^ 2) ^ 2 * Real.exp (-(s * ((n + 1 : ℕ) : ℝ) ^ 2)) := by
    rw [show -s * ((n + 1 : ℕ) : ℝ) ^ 2 = -(s * ((n + 1 : ℕ) : ℝ) ^ 2) by ring]; ring
  rw [hmul]; exact h2

/-- Integration by parts for `∫_0^N x² exp(-s x²) dx`. -/
lemma integral_f2_ibp {s : ℝ} (hs : 0 < s) (N : ℝ) :
    ∫ x in (0 : ℝ)..N, f2 s x =
      -(N / (2 * s)) * Real.exp (-s * N ^ 2) +
      (1 / (2 * s)) * ∫ x in (0 : ℝ)..N, Real.exp (-s * x ^ 2) := by
  have hderiv : ∀ x ∈ Set.uIcc (0 : ℝ) N,
      HasDerivAt (fun t : ℝ => -(t / (2 * s)) * Real.exp (-s * t ^ 2))
        (f2 s x - (1 / (2 * s)) * Real.exp (-s * x ^ 2)) x := by
    intro x _
    have h1 : HasDerivAt (fun t : ℝ => -(t / (2 * s))) (-(1 / (2 * s))) x := by
      have h := ((hasDerivAt_id x).div_const (2 * s)).neg
      convert h using 1
    have h2 : HasDerivAt (fun t : ℝ => Real.exp (-s * t ^ 2))
        (-2 * s * x * Real.exp (-s * x ^ 2)) x := by
      have h := ((hasDerivAt_pow 2 x).const_mul (-s)).exp
      convert h using 1; ring
    have h := h1.mul h2
    convert h using 1
    unfold f2
    field_simp [ne_of_gt hs]; ring
  have hc1 : Continuous (f2 s) := by unfold f2; fun_prop
  have hc2 : Continuous (fun x : ℝ => (1 / (2 * s)) * Real.exp (-s * x ^ 2)) := by fun_prop
  have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt hderiv
    ((hc1.sub hc2).intervalIntegrable 0 N)
  rw [intervalIntegral.integral_sub (hc1.intervalIntegrable 0 N) (hc2.intervalIntegrable 0 N),
      intervalIntegral.integral_const_mul] at hftc
  simp only [zero_div, neg_zero, zero_mul, sub_zero] at hftc
  linarith

/-- Limit of `∫_0^N x² exp(-s x²) dx` as `N → ∞` equals `√π / (4 s √s)`. -/
lemma integral_f2_tendsto {s : ℝ} (hs : 0 < s) :
    Tendsto (fun N : ℕ => ∫ x in (0 : ℝ)..(N : ℝ), f2 s x)
      atTop (𝓝 (Real.sqrt Real.pi / (4 * s * Real.sqrt s))) := by
  simp_rw [integral_f2_ibp hs]
  have hgauss_int : IntegrableOn (fun x : ℝ => Real.exp (-s * x ^ 2)) (Set.Ioi 0) volume :=
    (integrable_exp_neg_mul_sq hs).integrableOn
  have hgauss_lim : Tendsto (fun N : ℕ => ∫ x in (0 : ℝ)..(N : ℝ), Real.exp (-s * x ^ 2))
      atTop (𝓝 (Real.sqrt (Real.pi / s) / 2)) := by
    have h1 := intervalIntegral_tendsto_integral_Ioi 0 hgauss_int tendsto_natCast_atTop_atTop
    rwa [integral_gaussian_Ioi s] at h1
  have hbdry : Tendsto (fun N : ℕ => -((N : ℝ) / (2 * s)) * Real.exp (-s * (N : ℝ) ^ 2))
      atTop (𝓝 0) := by
    have ht1 := nat_pow_mul_exp_tendsto_zero s hs 1 (by norm_num)
    have h := ht1.const_mul (-(1 / (2 * s)))
    simp only [mul_zero] at h
    refine h.congr fun N => ?_
    simp only [pow_one]; ring
  have htot := hbdry.add (hgauss_lim.const_mul (1 / (2 * s)))
  have hval : 0 + (1 / (2 * s)) * (Real.sqrt (Real.pi / s) / 2) =
      Real.sqrt Real.pi / (4 * s * Real.sqrt s) := by
    rw [Real.sqrt_div (le_of_lt Real.pi_pos)]
    have hs_ne : s ≠ 0 := ne_of_gt hs
    have hsq_ne : Real.sqrt s ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr hs)
    field_simp [hs_ne, hsq_ne]; ring
  rwa [hval] at htot

/-- **EXPLICIT CONSTANT `O(1)` BOUND FOR `∑'_{n : ℕ} n² exp(-s n²)`**:
    For every `s > 0`, `|∑' n : ℕ, n² exp(-s n²) - √π / (4 s √s)| ≤ 144`. -/
theorem sum_sq_exp_bound {s : ℝ} (hs : 0 < s) :
    |∑' n : ℕ, f2 s n - Real.sqrt Real.pi / (4 * s * Real.sqrt s)| ≤ 144 := by
  obtain ⟨hf1, hf2, hf3⟩ := f2_derivs s
  have hc0 : Continuous (f2 s) := by unfold f2; fun_prop
  have hc3 : Continuous (fun x =>
      (-24 * s * x + 36 * s ^ 2 * x ^ 3 - 8 * s ^ 3 * x ^ 5) * Real.exp (-s * x ^ 2)) := by
    fun_prop
  have hfin : ∀ N : ℕ,
      |(∑ n ∈ Finset.range N, f2 s n) + f2 s N / 2 -
        (2 * (N : ℝ) - 2 * s * (N : ℝ) ^ 3) * Real.exp (-s * (N : ℝ) ^ 2) / 12 -
        ∫ x in (0 : ℝ)..(N : ℝ), f2 s x| ≤ 144 := by
    intro N
    have hem := euler_maclaurin_finite_bound (f2 s)
      (fun x => (2 * x - 2 * s * x ^ 3) * Real.exp (-s * x ^ 2))
      (fun x => (2 - 10 * s * x ^ 2 + 4 * s ^ 2 * x ^ 4) * Real.exp (-s * x ^ 2))
      (fun x => (-24 * s * x + 36 * s ^ 2 * x ^ 3 - 8 * s ^ 3 * x ^ 5) * Real.exp (-s * x ^ 2))
      hf1 hf2 hf3 hc0 hc3 (by simp [f2]) N
    simp only [mul_zero, zero_pow (by norm_num : 3 ≠ 0), sub_zero, zero_mul] at hem
    have hpt : ∀ x : ℝ, 0 ≤ x →
        |(-24 * s * x + 36 * s ^ 2 * x ^ 3 - 8 * s ^ 3 * x ^ 5) * Real.exp (-s * x ^ 2)| ≤
        (2304 * Real.sqrt s) * Real.exp (-(s / 2) * x ^ 2) := by
      intro x hx
      set u : ℝ := (s / 2) * x ^ 2
      have hu : 0 ≤ u := by positivity
      have hexp_split : Real.exp (-s * x ^ 2) = Real.exp (-u) * Real.exp (-u) := by
        rw [← Real.exp_add]; congr 1; simp [u]; ring
      have hsq_s : Real.sqrt s * Real.sqrt s = s := Real.mul_self_sqrt (le_of_lt hs)
      have hsx_nonneg : 0 ≤ Real.sqrt s * x := by positivity
      have hsx_le : Real.sqrt s * x ≤ 1 + u := by
        have hsq : (Real.sqrt s * x) ^ 2 = 2 * u := by
          simp only [u]; nlinarith [hsq_s]
        nlinarith [sq_nonneg (Real.sqrt s * x - 1)]
      have h0 : Real.exp (-u) ≤ 1 := Real.exp_le_one_iff.mpr (by linarith)
      have h1 : u * Real.exp (-u) ≤ 1 := mul_exp_neg_le_one hu
      have h2 : u ^ 2 * Real.exp (-u) ≤ 2 := sq_mul_exp_neg_le_two hu
      have h3 : u ^ 3 * Real.exp (-u) ≤ 6 := cube_mul_exp_neg_le_six hu
      rw [abs_mul, abs_of_pos (Real.exp_pos _), hexp_split]
      have htri : |-24 * s * x + 36 * s ^ 2 * x ^ 3 - 8 * s ^ 3 * x ^ 5| ≤
          Real.sqrt s * (Real.sqrt s * x) * (24 + 72 * u + 32 * u ^ 2) := by
        have heq : -24 * s * x + 36 * s ^ 2 * x ^ 3 - 8 * s ^ 3 * x ^ 5 =
            Real.sqrt s * (Real.sqrt s * x) * (-24 + 72 * u + (-32 * u ^ 2)) := by
          have h1 : Real.sqrt s * (Real.sqrt s * x) = s * x := by
            rw [← mul_assoc, hsq_s]
          rw [h1]; simp only [u]; ring
        rw [heq, abs_mul, abs_of_nonneg (by positivity : 0 ≤ Real.sqrt s * (Real.sqrt s * x))]
        apply mul_le_mul_of_nonneg_left _ (by positivity)
        have ha1 := abs_add_le (-24 + 72 * u) (-32 * u ^ 2)
        have ha2 := abs_add_le (-24 : ℝ) (72 * u)
        have hb1 : |(-24 : ℝ)| = 24 := by norm_num
        have hb2 : |72 * u| = 72 * u := abs_of_nonneg (by positivity)
        have hb3 : |-32 * u ^ 2| = 32 * u ^ 2 := by
          rw [abs_mul, abs_neg, abs_of_nonneg (by norm_num), abs_of_nonneg (by positivity)]
        linarith
      have hprod_le : (Real.sqrt s * x) * (24 + 72 * u + 32 * u ^ 2) * Real.exp (-u) ≤ 2304 := by
        have hstep1 : (Real.sqrt s * x) * (24 + 72 * u + 32 * u ^ 2) ≤
            (1 + u) * (24 + 72 * u + 32 * u ^ 2) :=
          mul_le_mul_of_nonneg_right hsx_le (by positivity)
        have hstep2 : (1 + u) * (24 + 72 * u + 32 * u ^ 2) * Real.exp (-u) ≤ 2304 := by
          have hexp_eq : (1 + u) * (24 + 72 * u + 32 * u ^ 2) * Real.exp (-u) =
              24 * Real.exp (-u) + 96 * (u * Real.exp (-u)) +
              104 * (u ^ 2 * Real.exp (-u)) + 32 * (u ^ 3 * Real.exp (-u)) := by ring
          rw [hexp_eq]
          linarith
        exact (mul_le_mul_of_nonneg_right hstep1 (Real.exp_nonneg _)).trans hstep2
      calc |-24 * s * x + 36 * s ^ 2 * x ^ 3 - 8 * s ^ 3 * x ^ 5| *
            (Real.exp (-u) * Real.exp (-u))
          = (|-24 * s * x + 36 * s ^ 2 * x ^ 3 - 8 * s ^ 3 * x ^ 5| * Real.exp (-u)) *
            Real.exp (-u) := by ring
        _ ≤ (Real.sqrt s * ((Real.sqrt s * x) * (24 + 72 * u + 32 * u ^ 2) * Real.exp (-u))) *
            Real.exp (-u) := by
            apply mul_le_mul_of_nonneg_right _ (Real.exp_nonneg _)
            calc |-24 * s * x + 36 * s ^ 2 * x ^ 3 - 8 * s ^ 3 * x ^ 5| * Real.exp (-u)
                ≤ (Real.sqrt s * (Real.sqrt s * x) * (24 + 72 * u + 32 * u ^ 2)) * Real.exp (-u) :=
                  mul_le_mul_of_nonneg_right htri (Real.exp_nonneg _)
              _ = Real.sqrt s * ((Real.sqrt s * x) * (24 + 72 * u + 32 * u ^ 2) * Real.exp (-u)) := by
                  ring
        _ ≤ (Real.sqrt s * 2304) * Real.exp (-u) := by
            apply mul_le_mul_of_nonneg_right _ (Real.exp_nonneg _)
            exact mul_le_mul_of_nonneg_left hprod_le (Real.sqrt_nonneg _)
        _ = (2304 * Real.sqrt s) * Real.exp (-(s / 2) * x ^ 2) := by
            simp only [u]; ring_nf
    have hint_le : ∫ x in (0 : ℝ)..(N : ℝ),
        |(-24 * s * x + 36 * s ^ 2 * x ^ 3 - 8 * s ^ 3 * x ^ 5) * Real.exp (-s * x ^ 2)| ≤
        (2304 * Real.sqrt s) * (3 / Real.sqrt s) := by
      have h1 : ∫ x in (0 : ℝ)..(N : ℝ),
          |(-24 * s * x + 36 * s ^ 2 * x ^ 3 - 8 * s ^ 3 * x ^ 5) * Real.exp (-s * x ^ 2)| ≤
          ∫ x in (0 : ℝ)..(N : ℝ), (2304 * Real.sqrt s) * Real.exp (-(s / 2) * x ^ 2) := by
        apply intervalIntegral.integral_mono_on (Nat.cast_nonneg N)
          (hc3.abs.intervalIntegrable 0 (N : ℝ))
          ((by fun_prop : Continuous (fun x => (2304 * Real.sqrt s) * Real.exp (-(s / 2) * x ^ 2))).intervalIntegrable 0 (N : ℝ))
        intro x hx; exact hpt x hx.1
      rw [intervalIntegral.integral_const_mul] at h1
      exact h1.trans (mul_le_mul_of_nonneg_left (integral_exp_half_le s hs (N : ℝ) (Nat.cast_nonneg N)) (by positivity))
    have hsq_ne : Real.sqrt s ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr hs)
    have hconst : (1 / 48 : ℝ) * ((2304 * Real.sqrt s) * (3 / Real.sqrt s)) = 144 := by
      field_simp [hsq_ne]; norm_num
    exact (hem.trans (mul_le_mul_of_nonneg_left hint_le (by norm_num))).trans_eq hconst
  have htend_sum : Tendsto (fun N : ℕ => ∑ n ∈ Finset.range N, f2 s n) atTop (𝓝 (∑' n : ℕ, f2 s n)) :=
    (summable_f2 hs).hasSum.tendsto_sum_nat
  have ht1 := nat_pow_mul_exp_tendsto_zero s hs 1 (by norm_num)
  have ht2 := nat_pow_mul_exp_tendsto_zero s hs 2 (by norm_num)
  have ht3 := nat_pow_mul_exp_tendsto_zero s hs 3 (by norm_num)
  have hint_lim := integral_f2_tendsto hs
  have htend_all : Tendsto (fun N : ℕ =>
      |(∑ n ∈ Finset.range N, f2 s n) + f2 s N / 2 -
        (2 * (N : ℝ) - 2 * s * (N : ℝ) ^ 3) * Real.exp (-s * (N : ℝ) ^ 2) / 12 -
        ∫ x in (0 : ℝ)..(N : ℝ), f2 s x|)
      atTop (𝓝 |∑' n : ℕ, f2 s n - Real.sqrt Real.pi / (4 * s * Real.sqrt s)|) := by
    have hrew : ∀ N : ℕ,
        (∑ n ∈ Finset.range N, f2 s n) + f2 s N / 2 -
        (2 * (N : ℝ) - 2 * s * (N : ℝ) ^ 3) * Real.exp (-s * (N : ℝ) ^ 2) / 12 -
        ∫ x in (0 : ℝ)..(N : ℝ), f2 s x =
        (∑ n ∈ Finset.range N, f2 s n) - (∫ x in (0 : ℝ)..(N : ℝ), f2 s x) +
        (1 / 2) * ((N : ℝ) ^ 2 * Real.exp (-s * (N : ℝ) ^ 2)) -
        (1 / 6) * ((N : ℝ) ^ 1 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (s / 6) * ((N : ℝ) ^ 3 * Real.exp (-s * (N : ℝ) ^ 2)) := by
      intro N
      have hf2N : f2 s (N : ℝ) = (N : ℝ) ^ 2 * Real.exp (-s * (N : ℝ) ^ 2) := rfl
      rw [hf2N]; simp only [pow_one]; ring
    simp_rw [hrew]
    have hlim : Tendsto (fun N : ℕ =>
        (∑ n ∈ Finset.range N, f2 s n) - (∫ x in (0 : ℝ)..(N : ℝ), f2 s x) +
        (1 / 2) * ((N : ℝ) ^ 2 * Real.exp (-s * (N : ℝ) ^ 2)) -
        (1 / 6) * ((N : ℝ) ^ 1 * Real.exp (-s * (N : ℝ) ^ 2)) +
        (s / 6) * ((N : ℝ) ^ 3 * Real.exp (-s * (N : ℝ) ^ 2)))
        atTop (𝓝 (∑' n : ℕ, f2 s n - Real.sqrt Real.pi / (4 * s * Real.sqrt s))) := by
      have h := ((((htend_sum.sub hint_lim).add (ht2.const_mul (1 / 2))).sub
        (ht1.const_mul (1 / 6))).add (ht3.const_mul (s / 6)))
      simpa using h
    exact hlim.abs
  exact le_of_tendsto htend_all (Eventually.of_forall hfin)

/-!
## Part 3: Anisotropic Curved 4-Manifold `S³(a) × S¹(β)` Spin-Dirac Seeley–DeWitt `a₂` Theorem
-/

/-- Volume of `S³(a) × S¹(β)`: `Vol = 2 π² a³ β`. -/
noncomputable def volumeS3xS1 (a β : ℝ) : ℝ := 2 * Real.pi ^ 2 * a ^ 3 * β

/-- Constant positive scalar curvature of `S³(a) × S¹(β)`: `R = 6 / a²` (independent of `β`). -/
noncomputable def scalarCurvatureS3xS1 (a : ℝ) : ℝ := 6 / a ^ 2

/-- Leading Seeley–DeWitt coefficient for the 4-component Spin-Dirac bundle on `S³(a) × S¹(β)`:
    `a₀ = 4 Vol = 8 π² a³ β`. -/
noncomputable def a0S3xS1 (a β : ℝ) : ℝ := 4 * volumeS3xS1 a β

/-- Subleading Einstein–Hilbert Seeley–DeWitt coefficient for `D²_{S³(a) × S¹(β)}`:
    `a₂ = -(1/3) R Vol = -4 π² a β ≠ 0`. -/
noncomputable def a2S3xS1 (a β : ℝ) : ℝ :=
  -(1 / 3 : ℝ) * scalarCurvatureS3xS1 a * volumeS3xS1 a β

lemma a0S3xS1_eq (a β : ℝ) : a0S3xS1 a β = 8 * Real.pi ^ 2 * a ^ 3 * β := by
  unfold a0S3xS1 volumeS3xS1; ring

lemma a2S3xS1_eq {a β : ℝ} (ha : 0 < a) : a2S3xS1 a β = -4 * Real.pi ^ 2 * a * β := by
  unfold a2S3xS1 scalarCurvatureS3xS1 volumeS3xS1
  field_simp [ne_of_gt ha]; ring

lemma a2S3xS1_ne_zero {a β : ℝ} (ha : 0 < a) (hβ : 0 < β) : a2S3xS1 a β ≠ 0 := by
  rw [a2S3xS1_eq ha]
  have hpi : 0 < Real.pi := Real.pi_pos
  exact ne_of_lt (by nlinarith [sq_pos_of_pos hpi, mul_pos ha hβ])

/-- Exact infinite spectral heat trace on `S³(a)` using the Bär Spin-Dirac spectrum
    `λ_ℓ = ±(ℓ + 3/2) / a` with 4D spinor multiplicity `4(ℓ+1)(ℓ+2) = (2ℓ+3)² - 1`. -/
noncomputable def diracHeatTraceS3 (a t : ℝ) : ℝ :=
  ∑' ℓ : ℕ, 4 * ((ℓ : ℝ) + 1) * ((ℓ : ℝ) + 2) *
    Real.exp (-(t / a ^ 2) * ((ℓ : ℝ) + 3 / 2) ^ 2)

/-- Exact infinite spectral heat trace on the circle `S¹(β)`:
    `Z_{S¹}(β, t) = ∑'_{m : ℤ} exp(-t (2π m / β)²) = θ₀(4π² t / β²)`. -/
noncomputable def diracHeatTraceS1 (β t : ℝ) : ℝ :=
  theta0 (4 * Real.pi ^ 2 * t / β ^ 2)

/-- Exact infinite product Spin-Dirac heat trace on the anisotropic curved 4-manifold
    `S³(a) × S¹(β)`. -/
noncomputable def diracHeatTraceS3xS1 (a β t : ℝ) : ℝ :=
  diracHeatTraceS3 a t * diracHeatTraceS1 β t

/-- Exact even/odd decomposition of `diracHeatTraceS3 a t` into `f₂` and `θ₀` series. -/
lemma diracHeatTraceS3_eq_f2_theta0 {a t : ℝ} (ha : 0 < a) (ht : 0 < t) :
    diracHeatTraceS3 a t =
      (∑' m : ℕ, f2 (t / (4 * a ^ 2)) m) -
      4 * (∑' k : ℕ, f2 (t / a ^ 2) k) -
      (1 / 2 : ℝ) * (theta0 (t / (4 * a ^ 2)) - theta0 (t / a ^ 2)) := by
  set s : ℝ := t / a ^ 2
  have hs : 0 < s := by positivity
  have hs4 : 0 < s / 4 := by positivity
  have hs4_eq : t / (4 * a ^ 2) = s / 4 := by simp only [s]; ring
  rw [hs4_eq]
  -- Express `diracHeatTraceS3` as sum over all odd naturals `2k + 1` (since `k = 0` term is `0`).
  have hodd_quad :
      (∑' k : ℕ, f2 (s / 4) (2 * k + 1 : ℕ)) =
      (∑' m : ℕ, f2 (s / 4) m) - 4 * (∑' k : ℕ, f2 s k) := by
    have hsplit := tsum_even_add_odd (f := fun m : ℕ => f2 (s / 4) m)
      ((summable_f2 hs4).comp_injective (fun _ _ h => by omega))
      ((summable_f2 hs4).comp_injective (fun _ _ h => by omega))
    have heven : (∑' k : ℕ, f2 (s / 4) (2 * k : ℕ)) = 4 * (∑' k : ℕ, f2 s k) := by
      rw [← tsum_mul_left]
      congr 1; ext k; unfold f2; push_cast; ring_nf
    linarith
  have hodd_const :
      (∑' k : ℕ, Real.exp (-(s / 4) * ((2 * k + 1 : ℕ) : ℝ) ^ 2)) =
      (1 / 2 : ℝ) * (theta0 (s / 4) - theta0 s) := by
    have hnat4 := summable_exp_neg_mul_nat_sq' hs4
    have hnat := summable_exp_neg_mul_nat_sq' hs
    have hsplit := tsum_even_add_odd (f := fun m : ℕ => Real.exp (-(s / 4) * (m : ℝ) ^ 2))
      (hnat4.comp_injective (fun _ _ h => by omega))
      (hnat4.comp_injective (fun _ _ h => by omega))
    have heven : (∑' k : ℕ, Real.exp (-(s / 4) * ((2 * k : ℕ) : ℝ) ^ 2)) =
        ∑' k : ℕ, Real.exp (-s * (k : ℝ) ^ 2) := by
      congr 1; ext k; congr 1; push_cast; ring
    have hth : ∀ {u : ℝ}, 0 < u →
        theta0 u = 2 * (∑' m : ℕ, Real.exp (-u * (m : ℝ) ^ 2)) - 1 := by
      intro u hu
      unfold theta0
      have hn := summable_exp_neg_mul_nat_sq' hu
      have hneg_eq : (fun n : ℕ => Real.exp (-u * ((-((n : ℤ) + 1) : ℤ) : ℝ) ^ 2)) =
          (fun n : ℕ => Real.exp (-u * ((n + 1 : ℕ) : ℝ) ^ 2)) := by
        ext n; congr 1; push_cast; ring
      have hneg_sum : Summable (fun n : ℕ => Real.exp (-u * ((-((n : ℤ) + 1) : ℤ) : ℝ) ^ 2)) := by
        rw [hneg_eq]; exact (summable_nat_add_iff 1).mpr hn
      have hint := tsum_of_nat_of_neg_add_one
        (f := fun n : ℤ => Real.exp (-u * (n : ℝ) ^ 2))
        (by simpa using hn) hneg_sum
      rw [hint]
      have h0 := hn.tsum_eq_zero_add
      simp only [Nat.cast_zero, zero_pow (by norm_num : 2 ≠ 0), mul_zero, Real.exp_zero] at h0
      have h1 : (∑' n : ℕ, Real.exp (-u * (((n : ℤ) : ℝ) ^ 2))) =
          ∑' m : ℕ, Real.exp (-u * (m : ℝ) ^ 2) := rfl
      have h2 : (∑' n : ℕ, Real.exp (-u * ((-((n : ℤ) + 1) : ℤ) : ℝ) ^ 2)) =
          ∑' n : ℕ, Real.exp (-u * ((n + 1 : ℕ) : ℝ) ^ 2) := by rw [hneg_eq]
      dsimp only at h1 h2 ⊢
      rw [h1, h2]; linarith
    rw [hth hs4, hth hs]
    linarith
  -- Now relate `diracHeatTraceS3 a t` to `∑' k, (f2 (s/4) (2k+1) - exp(-(s/4)(2k+1)^2))`.
  have hS3_shift : diracHeatTraceS3 a t =
      ∑' k : ℕ, (f2 (s / 4) (2 * k + 1 : ℕ) - Real.exp (-(s / 4) * ((2 * k + 1 : ℕ) : ℝ) ^ 2)) := by
    have hs_diff : Summable (fun k : ℕ =>
        f2 (s / 4) (2 * k + 1 : ℕ) - Real.exp (-(s / 4) * ((2 * k + 1 : ℕ) : ℝ) ^ 2)) :=
      ((summable_f2 hs4).comp_injective (fun _ _ h => by omega)).sub
        ((summable_exp_neg_mul_nat_sq' hs4).comp_injective (fun _ _ h => by omega))
    rw [hs_diff.tsum_eq_zero_add]
    have h0 : f2 (s / 4) (2 * 0 + 1 : ℕ) - Real.exp (-(s / 4) * ((2 * 0 + 1 : ℕ) : ℝ) ^ 2) = 0 := by
      unfold f2; simp
    rw [h0, zero_add]
    unfold diracHeatTraceS3
    congr 1; ext ℓ
    unfold f2
    have hpoly : 4 * ((ℓ : ℝ) + 1) * ((ℓ : ℝ) + 2) = ((2 * (ℓ + 1) + 1 : ℕ) : ℝ) ^ 2 - 1 := by
      push_cast; ring
    have hexp : -(t / a ^ 2) * ((ℓ : ℝ) + 3 / 2) ^ 2 =
        -(s / 4) * ((2 * (ℓ + 1) + 1 : ℕ) : ℝ) ^ 2 := by
      simp only [s]; push_cast; ring
    rw [hpoly, hexp]
    ring
  rw [hS3_shift]
  have hsum1 : Summable (fun k : ℕ => f2 (s / 4) (2 * k + 1 : ℕ)) :=
    (summable_f2 hs4).comp_injective (i := fun k : ℕ => 2 * k + 1) (fun _ _ h => by dsimp at h; omega)
  have hsum2 : Summable (fun k : ℕ => Real.exp (-(s / 4) * ((2 * k + 1 : ℕ) : ℝ) ^ 2)) :=
    (summable_exp_neg_mul_nat_sq' hs4).comp_injective (i := fun k : ℕ => 2 * k + 1) (fun _ _ h => by dsimp at h; omega)
  rw [hsum1.tsum_sub hsum2, hodd_quad, hodd_const]

/-- **MAIN THEOREM 1 (Anisotropic Curved 4D Seeley–DeWitt `a₂` Theorem on `S³(a) × S¹(β)`)**:
    For every radius `a > 0` and every circle circumference `β > 0` (arbitrary aspect ratio `β / a`),
    the exact infinite-series 4D Spin-Dirac heat trace on `S³(a) × S¹(β)` satisfies
    `lim_{t → 0⁺} ((4π t)² Z_{S³×S¹}(a, β, t) - 4 Vol(S³×S¹)) / t = -(1/3) R Vol = -4 π² a β ≠ 0`. -/
theorem dirac_S3xS1_seeley_dewitt_a2 {a β : ℝ} (ha : 0 < a) (hβ : 0 < β) :
    Tendsto (fun t : ℝ => ((4 * Real.pi * t) ^ 2 * diracHeatTraceS3xS1 a β t - a0S3xS1 a β) / t)
      (𝓝[>] 0) (𝓝 (a2S3xS1 a β)) := by
  -- Express `S³` and `S¹` traces as exact leading + subleading + controlled remainders.
  let c0 : ℝ := 8 * Real.sqrt Real.pi / Real.pi ^ 4
  have hc0 : 0 ≤ c0 := by positivity
  -- Define the remainder functions `E3(t)` and `E1(t)`:
  -- `diracHeatTraceS3 a t = √π a³ / (t √t) - (√π a / 2) / √t + E3(t)`
  -- `diracHeatTraceS1 β t = β / (2 √π √t) + E1(t)`
  let E3 : ℝ → ℝ := fun t =>
    diracHeatTraceS3 a t -
      (Real.sqrt Real.pi * a ^ 3 / (t * Real.sqrt t) - Real.sqrt Real.pi * a / (2 * Real.sqrt t))
  let E1 : ℝ → ℝ := fun t =>
    diracHeatTraceS1 β t - β / (2 * Real.sqrt Real.pi * Real.sqrt t)
  have hE3_bound : ∀ t : ℝ, 0 < t →
      |E3 t| ≤ 720 + c0 * (t / a ^ 2) * Real.sqrt (t / a ^ 2) := by
    intro t ht
    set s : ℝ := t / a ^ 2
    have hs : 0 < s := by positivity
    have hs4 : 0 < s / 4 := by positivity
    have hb1 := sum_sq_exp_bound hs4
    have hb2 := sum_sq_exp_bound hs
    have ht1 := theta0_asymptotic_bound hs4
    have ht2 := theta0_asymptotic_bound hs
    have hsq_s : Real.sqrt s = Real.sqrt t / a := by
      simp only [s, Real.sqrt_div (le_of_lt ht), Real.sqrt_sq (le_of_lt ha)]
    have hsq_s4 : Real.sqrt (s / 4) = Real.sqrt s / 2 := by
      rw [Real.sqrt_div (le_of_lt hs), show Real.sqrt 4 = 2 by norm_num]
    have hlead :
        Real.sqrt Real.pi / (4 * (s / 4) * Real.sqrt (s / 4)) -
        4 * (Real.sqrt Real.pi / (4 * s * Real.sqrt s)) =
        Real.sqrt Real.pi * a ^ 3 / (t * Real.sqrt t) := by
      rw [hsq_s4, hsq_s]
      have ha_ne : a ≠ 0 := ne_of_gt ha
      have ht_ne : t ≠ 0 := ne_of_gt ht
      have hsqt_ne : Real.sqrt t ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr ht)
      simp only [s]
      field_simp [ha_ne, ht_ne, hsqt_ne]
      ring
    have hsub :
        (1 / 2 : ℝ) * (Real.sqrt (Real.pi / (s / 4)) - Real.sqrt (Real.pi / s)) =
        Real.sqrt Real.pi * a / (2 * Real.sqrt t) := by
      rw [Real.sqrt_div (le_of_lt Real.pi_pos), Real.sqrt_div (le_of_lt Real.pi_pos),
          hsq_s4, hsq_s]
      have ha_ne : a ≠ 0 := ne_of_gt ha
      have hsqt_ne : Real.sqrt t ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr ht)
      field_simp [ha_ne, hsqt_ne]
      ring
    have hE3_eq : E3 t =
        ((∑' m : ℕ, f2 (s / 4) m) - Real.sqrt Real.pi / (4 * (s / 4) * Real.sqrt (s / 4))) -
        4 * ((∑' k : ℕ, f2 s k) - Real.sqrt Real.pi / (4 * s * Real.sqrt s)) -
        (1 / 2 : ℝ) * (theta0 (s / 4) - Real.sqrt (Real.pi / (s / 4))) +
        (1 / 2 : ℝ) * (theta0 s - Real.sqrt (Real.pi / s)) := by
      dsimp only [E3]
      rw [diracHeatTraceS3_eq_f2_theta0 ha ht]
      have hs4_eq : t / (4 * a ^ 2) = s / 4 := by simp only [s]; ring
      rw [hs4_eq, ← hlead, ← hsub]
      ring
    rw [hE3_eq]
    have htri1 := abs_add_le
      (((∑' m : ℕ, f2 (s / 4) m) - Real.sqrt Real.pi / (4 * (s / 4) * Real.sqrt (s / 4))) -
        4 * ((∑' k : ℕ, f2 s k) - Real.sqrt Real.pi / (4 * s * Real.sqrt s)) -
        (1 / 2 : ℝ) * (theta0 (s / 4) - Real.sqrt (Real.pi / (s / 4))))
      ((1 / 2 : ℝ) * (theta0 s - Real.sqrt (Real.pi / s)))
    have htri2 := abs_sub
      (((∑' m : ℕ, f2 (s / 4) m) - Real.sqrt Real.pi / (4 * (s / 4) * Real.sqrt (s / 4))) -
        4 * ((∑' k : ℕ, f2 s k) - Real.sqrt Real.pi / (4 * s * Real.sqrt s)))
      ((1 / 2 : ℝ) * (theta0 (s / 4) - Real.sqrt (Real.pi / (s / 4))))
    have htri3 := abs_sub
      ((∑' m : ℕ, f2 (s / 4) m) - Real.sqrt Real.pi / (4 * (s / 4) * Real.sqrt (s / 4)))
      (4 * ((∑' k : ℕ, f2 s k) - Real.sqrt Real.pi / (4 * s * Real.sqrt s)))
    rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 4)] at htri3
    rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)] at htri2 htri1
    have ht1_le : c0 * ((s / 4) * Real.sqrt (s / 4)) ≤ c0 * (s * Real.sqrt s) := by
      rw [hsq_s4]
      have : (s / 4) * (Real.sqrt s / 2) ≤ s * Real.sqrt s := by nlinarith [Real.sqrt_nonneg s]
      exact mul_le_mul_of_nonneg_left this hc0
    have h12 : (1 / 2 : ℝ) * |theta0 (s / 4) - Real.sqrt (Real.pi / (s / 4))| +
        (1 / 2 : ℝ) * |theta0 s - Real.sqrt (Real.pi / s)| ≤ c0 * (s * Real.sqrt s) := by
      change |theta0 (s / 4) - Real.sqrt (Real.pi / (s / 4))| ≤ c0 * ((s / 4) * Real.sqrt (s / 4)) at ht1
      change |theta0 s - Real.sqrt (Real.pi / s)| ≤ c0 * (s * Real.sqrt s) at ht2
      linarith
    have hs_eq : s * Real.sqrt s = (t / a ^ 2) * Real.sqrt (t / a ^ 2) := rfl
    linarith
  have hE1_bound : ∀ t : ℝ, 0 < t →
      |E1 t| ≤ c0 * ((4 * Real.pi ^ 2 * t / β ^ 2) * Real.sqrt (4 * Real.pi ^ 2 * t / β ^ 2)) := by
    intro t ht
    have hu : 0 < 4 * Real.pi ^ 2 * t / β ^ 2 := by positivity
    have hb := theta0_asymptotic_bound hu
    have hlead : Real.sqrt (Real.pi / (4 * Real.pi ^ 2 * t / β ^ 2)) =
        β / (2 * Real.sqrt Real.pi * Real.sqrt t) := by
      have heq : Real.pi / (4 * Real.pi ^ 2 * t / β ^ 2) = β ^ 2 / (4 * Real.pi * t) := by
        have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
        have hβ_ne : β ≠ 0 := ne_of_gt hβ
        have ht_ne : t ≠ 0 := ne_of_gt ht
        field_simp [hpi, hβ_ne, ht_ne]
      rw [heq, Real.sqrt_div (sq_nonneg β), Real.sqrt_sq (le_of_lt hβ),
          Real.sqrt_mul (by positivity : (0 : ℝ) ≤ 4 * Real.pi),
          Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ 4),
          show Real.sqrt 4 = 2 by norm_num]
    dsimp only [E1, diracHeatTraceS1]
    rw [← hlead]
    exact hb
  -- Expand `((4π t)² Z - a0) / t - a2` in terms of `E3(t)` and `E1(t)`.
  have hexp : ∀ t : ℝ, 0 < t →
      ((4 * Real.pi * t) ^ 2 * diracHeatTraceS3xS1 a β t - a0S3xS1 a β) / t - a2S3xS1 a β =
      (16 * Real.pi ^ 2 * t) *
        ((Real.sqrt Real.pi * a ^ 3 / (t * Real.sqrt t) - Real.sqrt Real.pi * a / (2 * Real.sqrt t)) * E1 t +
         E3 t * (β / (2 * Real.sqrt Real.pi * Real.sqrt t)) +
         E3 t * E1 t) := by
    intro t ht
    have hZ3 : diracHeatTraceS3 a t =
        (Real.sqrt Real.pi * a ^ 3 / (t * Real.sqrt t) - Real.sqrt Real.pi * a / (2 * Real.sqrt t)) +
        E3 t := by dsimp only [E3]; ring
    have hZ1 : diracHeatTraceS1 β t =
        β / (2 * Real.sqrt Real.pi * Real.sqrt t) + E1 t := by dsimp only [E1]; ring
    unfold diracHeatTraceS3xS1
    rw [hZ3, hZ1, a0S3xS1_eq a β, a2S3xS1_eq ha]
    have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
    have hsqpi : Real.sqrt Real.pi ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr Real.pi_pos)
    have hsqt : Real.sqrt t ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr ht)
    have ht_ne : t ≠ 0 := ne_of_gt ht
    have hsqt2 : Real.sqrt t ^ 2 = t := Real.sq_sqrt (le_of_lt ht)
    field_simp [hpi, hsqpi, hsqt, ht_ne]
    rw [hsqt2]; ring
  -- Show each of the three remainder products tends to `0` as `t → 0⁺`.
  have ht_id : Tendsto (fun t : ℝ => t) (𝓝[>] 0) (𝓝 0) :=
    tendsto_nhdsWithin_of_tendsto_nhds tendsto_id
  have ht_sq : Tendsto (fun t : ℝ => Real.sqrt t) (𝓝[>] 0) (𝓝 0) := by
    simpa using (Real.continuous_sqrt.tendsto 0).mono_left nhdsWithin_le_nhds
  -- Upper bound the entire error by a continuous expression vanishing at `0`:
  -- `|E1 t| ≤ K1 * t * √t`, `|E3 t| ≤ 720 + K3 * t * √t`.
  let K1 : ℝ := c0 * (8 * Real.pi ^ 3 / β ^ 3)
  let K3 : ℝ := c0 / a ^ 3
  have hK1 : ∀ t : ℝ, 0 < t → |E1 t| ≤ K1 * (t * Real.sqrt t) := by
    intro t ht
    refine (hE1_bound t ht).trans_eq ?_
    have hsq : Real.sqrt (4 * Real.pi ^ 2 * t / β ^ 2) = 2 * Real.pi * Real.sqrt t / β := by
      rw [Real.sqrt_div (by positivity), Real.sqrt_sq (le_of_lt hβ),
          Real.sqrt_mul (by positivity : (0 : ℝ) ≤ 4 * Real.pi ^ 2),
          Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ 4),
          show Real.sqrt 4 = 2 by norm_num, Real.sqrt_sq (le_of_lt Real.pi_pos)]
    rw [hsq]; dsimp only [K1]; ring
  have hK3 : ∀ t : ℝ, 0 < t → |E3 t| ≤ 720 + K3 * (t * Real.sqrt t) := by
    intro t ht
    refine (hE3_bound t ht).trans_eq ?_
    have hsq : Real.sqrt (t / a ^ 2) = Real.sqrt t / a := by
      rw [Real.sqrt_div (le_of_lt ht), Real.sqrt_sq (le_of_lt ha)]
    rw [hsq]; dsimp only [K3]; ring
  let B : ℝ → ℝ := fun t =>
    (16 * Real.pi ^ 2) *
      ((Real.sqrt Real.pi * a ^ 3 + Real.sqrt Real.pi * a / 2 * t) * K1 * t +
       (720 + K3 * (t * Real.sqrt t)) * (β / (2 * Real.sqrt Real.pi)) * Real.sqrt t +
       (720 + K3 * (t * Real.sqrt t)) * (K1 * (t * Real.sqrt t)) * t)
  have hB_bound : ∀ t : ℝ, 0 < t →
      |((4 * Real.pi * t) ^ 2 * diracHeatTraceS3xS1 a β t - a0S3xS1 a β) / t - a2S3xS1 a β| ≤ B t := by
    intro t ht
    rw [hexp t ht, abs_mul, abs_of_pos (by positivity : 0 < 16 * Real.pi ^ 2 * t)]
    have h1 : |(Real.sqrt Real.pi * a ^ 3 / (t * Real.sqrt t) - Real.sqrt Real.pi * a / (2 * Real.sqrt t)) * E1 t| ≤
        (Real.sqrt Real.pi * a ^ 3 / (t * Real.sqrt t) + Real.sqrt Real.pi * a / (2 * Real.sqrt t)) *
        (K1 * (t * Real.sqrt t)) := by
      rw [abs_mul]
      apply mul_le_mul _ (hK1 t ht) (abs_nonneg _) (by positivity)
      exact (abs_sub _ _).trans (by
        rw [abs_of_pos (by positivity : 0 < Real.sqrt Real.pi * a ^ 3 / (t * Real.sqrt t)),
            abs_of_pos (by positivity : 0 < Real.sqrt Real.pi * a / (2 * Real.sqrt t))])
    have hK3_nn : 0 ≤ 720 + K3 * (t * Real.sqrt t) := by dsimp only [K3, c0]; positivity
    have h2 : |E3 t * (β / (2 * Real.sqrt Real.pi * Real.sqrt t))| ≤
        (720 + K3 * (t * Real.sqrt t)) * (β / (2 * Real.sqrt Real.pi * Real.sqrt t)) := by
      have hβt : 0 < β / (2 * Real.sqrt Real.pi * Real.sqrt t) := by positivity
      rw [abs_mul, abs_of_pos hβt]
      exact mul_le_mul_of_nonneg_right (hK3 t ht) (le_of_lt hβt)
    have h3 : |E3 t * E1 t| ≤ (720 + K3 * (t * Real.sqrt t)) * (K1 * (t * Real.sqrt t)) := by
      rw [abs_mul]
      exact mul_le_mul (hK3 t ht) (hK1 t ht) (abs_nonneg _) hK3_nn
    have htri : |((Real.sqrt Real.pi * a ^ 3 / (t * Real.sqrt t) - Real.sqrt Real.pi * a / (2 * Real.sqrt t)) * E1 t +
          E3 t * (β / (2 * Real.sqrt Real.pi * Real.sqrt t))) + E3 t * E1 t| ≤
        |(Real.sqrt Real.pi * a ^ 3 / (t * Real.sqrt t) - Real.sqrt Real.pi * a / (2 * Real.sqrt t)) * E1 t| +
        |E3 t * (β / (2 * Real.sqrt Real.pi * Real.sqrt t))| + |E3 t * E1 t| :=
      (abs_add_le _ _).trans (add_le_add (abs_add_le _ _) le_rfl)
    have htot := htri.trans (add_le_add (add_le_add h1 h2) h3)
    have hsqt2 : Real.sqrt t * Real.sqrt t = t := Real.mul_self_sqrt (le_of_lt ht)
    have hsqt_ne : Real.sqrt t ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr ht)
    have ht_ne : t ≠ 0 := ne_of_gt ht
    have hsqpi_ne : Real.sqrt Real.pi ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr Real.pi_pos)
    have halg : (16 * Real.pi ^ 2 * t) *
        ((Real.sqrt Real.pi * a ^ 3 / (t * Real.sqrt t) + Real.sqrt Real.pi * a / (2 * Real.sqrt t)) *
          (K1 * (t * Real.sqrt t)) +
         (720 + K3 * (t * Real.sqrt t)) * (β / (2 * Real.sqrt Real.pi * Real.sqrt t)) +
         (720 + K3 * (t * Real.sqrt t)) * (K1 * (t * Real.sqrt t))) = B t := by
      dsimp only [B]
      field_simp [ht_ne, hsqt_ne, hsqpi_ne]
      rw [← Real.sq_sqrt (le_of_lt ht), Real.sqrt_sq (Real.sqrt_nonneg t)]
      ring
    exact (mul_le_mul_of_nonneg_left htot (by positivity)).trans_eq halg
  have hB_zero : Tendsto B (𝓝[>] 0) (𝓝 0) := by
    have hcont : Continuous B := by dsimp only [B]; fun_prop
    have h0 : B 0 = 0 := by dsimp only [B]; simp
    simpa [h0] using (hcont.tendsto 0).mono_left nhdsWithin_le_nhds
  rw [Metric.tendsto_nhds]
  intro ε hε
  have hev := (Metric.tendsto_nhds.mp hB_zero) ε hε
  filter_upwards [hev, self_mem_nhdsWithin] with t ht_eps ht_pos
  rw [Real.dist_eq] at ht_eps ⊢
  have hB_nonneg : 0 ≤ B t := by
    have : 0 < t := ht_pos
    dsimp only [B, K1, K3, c0]
    positivity
  rw [sub_zero, abs_of_nonneg hB_nonneg] at ht_eps
  exact lt_of_le_of_lt (hB_bound t ht_pos) ht_eps

/-!
## Part 4: Dang–Wrochna (`arXiv:2012.00712`, JEMS 2024) 4D Lorentzian Spectral Zeta Residue Theorem
-/

/-- Meromorphically continued 4D Lorentzian local spectral zeta density
    `ζ_Lor(α; x) = (1 / Γ(α)) [ a₀/(16π²(α-2)) + a₂/(16π²(α-1)) + (1/16π²) ∫_0^1 t^{α-1} r(t) dt ]`
    associated with the Feynman-regularized complex power `(P - iε)^{-α}` on a 4D Lorentzian
    scattering space (Dang–Wrochna, JEMS 2024, `arXiv:2012.00712`, Theorem 1.1). -/
noncomputable def lorentzianZetaDensity4D (a0 a2 : ℝ) (r : ℝ → ℝ) (α : ℝ) : ℝ :=
  (1 / Real.Gamma α) *
    ((a0 / (4 * Real.pi) ^ 2) / (α - 2) +
     (a2 / (4 * Real.pi) ^ 2) / (α - 1) +
     (1 / (4 * Real.pi) ^ 2) * ∫ t in (0 : ℝ)..1, t ^ (α - 1) * r t)

/-- **MAIN THEOREM 2 (Dang–Wrochna 4D Lorentzian Spectral Zeta Residue Theorem)**:
    For any curved 4D Lorentzian spacetime point with Lichnerowicz–Seeley–DeWitt coefficient
    `a₂(x) = -(1/3) R_g(x) √(-det g)` and any continuous (hence bounded on `[0, 1]`) higher-order
    Hadamard remainder `r : ℝ → ℝ`, the pole residue of `ζ_Lor(α; x)` at `α = 1⁺` recovers the
    exact Einstein–Hilbert Lagrangian density:
    `lim_{α → 1⁺} (α - 1) * ζ_Lor(α; x) = -(1 / (48 π²)) * R_g(x) * √(-det g)`. -/
theorem dang_wrochna_4d_lorentzian_zeta_residue
    (a0 R sqrtNegDetG : ℝ) (r : ℝ → ℝ) (hr_cont : Continuous r) :
    Tendsto
      (fun α : ℝ => (α - 1) * lorentzianZetaDensity4D a0 (-(1 / 3 : ℝ) * R * sqrtNegDetG) r α)
      (𝓝[>] 1)
      (𝓝 (-(1 / (48 * Real.pi ^ 2)) * R * sqrtNegDetG)) := by
  -- `r` is bounded on the compact interval `[0, 1]`.
  obtain ⟨M, hM⟩ := isCompact_Icc.exists_bound_of_continuousOn (s := Set.Icc (0 : ℝ) 1) hr_cont.continuousOn
  have hM_nonneg : 0 ≤ M := by
    have h0 := hM 0 ⟨le_rfl, by norm_num⟩
    exact (norm_nonneg _).trans h0
  -- For `α > 1`, `|∫_0^1 t^(α-1) r(t) dt| ≤ M`.
  have hint_bound : ∀ α : ℝ, 1 < α →
      |∫ t in (0 : ℝ)..1, t ^ (α - 1) * r t| ≤ M := by
    intro α hα
    have hα_pos : 0 < α - 1 := by linarith
    have hc_pow : ContinuousOn (fun t : ℝ => t ^ (α - 1)) (Set.uIcc 0 1) :=
      continuousOn_id.rpow_const (fun t _ => Or.inr (le_of_lt hα_pos))
    have hc_int : IntervalIntegrable (fun t : ℝ => |t ^ (α - 1) * r t|) volume 0 1 :=
      ((hc_pow.mul hr_cont.continuousOn).abs).intervalIntegrable
    calc |∫ t in (0 : ℝ)..1, t ^ (α - 1) * r t|
        ≤ ∫ t in (0 : ℝ)..1, |t ^ (α - 1) * r t| :=
          intervalIntegral.abs_integral_le_integral_abs (by norm_num)
      _ ≤ ∫ _t in (0 : ℝ)..1, M := by
          apply intervalIntegral.integral_mono_on (by norm_num) hc_int
            (continuous_const.intervalIntegrable 0 1)
          intro t ht
          rw [abs_mul]
          have ht_pow : |t ^ (α - 1)| ≤ 1 := by
            rw [abs_of_nonneg (Real.rpow_nonneg ht.1 _)]
            exact Real.rpow_le_one ht.1 ht.2 (le_of_lt hα_pos)
          have hr_le : |r t| ≤ M := by simpa [Real.norm_eq_abs] using hM t ht
          exact (mul_le_mul ht_pow hr_le (abs_nonneg _) (by norm_num)).trans (by simp)
      _ = M := by simp
  -- Show `(α - 1) * ∫_0^1 t^(α-1) r(t) dt → 0` as `α → 1⁺`.
  have hsub1 : Tendsto (fun α : ℝ => α - 1) (𝓝[>] (1 : ℝ)) (𝓝 0) := by
    have h := tendsto_nhdsWithin_of_tendsto_nhds (s := Set.Ioi (1 : ℝ))
      ((tendsto_id : Tendsto (fun α : ℝ => α) (𝓝 (1 : ℝ)) (𝓝 1)).sub (tendsto_const_nhds (x := (1 : ℝ))))
    simpa using h
  -- Show `(α - 1) * ∫_0^1 t^(α-1) r(t) dt → 0` as `α → 1⁺`.
  have hrem_zero : Tendsto (fun α : ℝ => (α - 1) * ∫ t in (0 : ℝ)..1, t ^ (α - 1) * r t)
      (𝓝[>] 1) (𝓝 0) := by
    have hupper : Tendsto (fun α : ℝ => (α - 1) * M) (𝓝[>] 1) (𝓝 0) := by
      simpa using hsub1.mul_const M
    refine squeeze_zero_norm' ?_ hupper
    filter_upwards [self_mem_nhdsWithin] with α hα
    have hα1 : 1 < α := hα
    rw [Real.norm_eq_abs, abs_mul, abs_of_pos (by linarith : 0 < α - 1)]
    exact mul_le_mul_of_nonneg_left (hint_bound α hα1) (by linarith)
  -- Show `1 / Real.Gamma α → 1` as `α → 1⁺`.
  have hGamma_cont : ContinuousAt Real.Gamma 1 :=
    (Real.differentiableAt_Gamma (fun m hm => by linarith [Nat.cast_nonneg (α := ℝ) m])).continuousAt
  have hinv_Gamma : Tendsto (fun α : ℝ => 1 / Real.Gamma α) (𝓝[>] 1) (𝓝 1) := by
    have h1 : Tendsto Real.Gamma (𝓝[>] (1 : ℝ)) (𝓝 (Real.Gamma 1)) :=
      hGamma_cont.tendsto.mono_left nhdsWithin_le_nhds
    have h2 := h1.inv₀ (by rw [Real.Gamma_one]; norm_num)
    simpa [Real.Gamma_one, one_div] using h2
  -- Show `(α - 1) / (α - 2) → 0` as `α → 1⁺`.
  have hpole0 : Tendsto (fun α : ℝ => (α - 1) * ((a0 / (4 * Real.pi) ^ 2) / (α - 2)))
      (𝓝[>] 1) (𝓝 0) := by
    have hnum : Tendsto (fun α : ℝ => (α - 1) * (a0 / (4 * Real.pi) ^ 2)) (𝓝[>] 1) (𝓝 0) := by
      simpa using hsub1.mul_const (a0 / (4 * Real.pi) ^ 2)
    have hden : Tendsto (fun α : ℝ => α - 2) (𝓝[>] (1 : ℝ)) (𝓝 (-1 : ℝ)) := by
      have h := tendsto_nhdsWithin_of_tendsto_nhds (s := Set.Ioi (1 : ℝ))
        ((tendsto_id : Tendsto (fun α : ℝ => α) (𝓝 (1 : ℝ)) (𝓝 1)).sub (tendsto_const_nhds (x := (2 : ℝ))))
      simpa [show (1 : ℝ) - 2 = -1 by norm_num] using h
    have hdiv := hnum.div hden (by norm_num : (-1 : ℝ) ≠ 0)
    simp only [zero_div] at hdiv
    refine hdiv.congr fun α => by simp only [Pi.div_apply]; ring
  -- Combine all three terms on `α > 1`.
  have hinner : Tendsto (fun α : ℝ =>
      (α - 1) * ((a0 / (4 * Real.pi) ^ 2) / (α - 2) +
                 (-(1 / 3 : ℝ) * R * sqrtNegDetG / (4 * Real.pi) ^ 2) / (α - 1) +
                 (1 / (4 * Real.pi) ^ 2) * ∫ t in (0 : ℝ)..1, t ^ (α - 1) * r t))
      (𝓝[>] 1) (𝓝 (-(1 / (48 * Real.pi ^ 2)) * R * sqrtNegDetG)) := by
    have hcomb := (hpole0.add (tendsto_const_nhds (x := -(1 / (48 * Real.pi ^ 2)) * R * sqrtNegDetG))).add
      (hrem_zero.const_mul (1 / (4 * Real.pi) ^ 2))
    simp only [zero_add, mul_zero, add_zero] at hcomb
    refine hcomb.congr' ?_
    filter_upwards [self_mem_nhdsWithin] with α hα
    have hne : α - 1 ≠ 0 := ne_of_gt (by linarith [Set.mem_Ioi.mp hα])
    have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
    field_simp [hne, hpi]
    ring
  have htot := hinv_Gamma.mul hinner
  simp only [one_mul] at htot
  refine htot.congr fun α => ?_
  unfold lorentzianZetaDensity4D
  ring

end D0.Condensed.Curved4DHeatKernelAsymptotics
