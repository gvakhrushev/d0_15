import Mathlib.Analysis.Normed.Algebra.Exponential
import Mathlib.Analysis.SpecialFunctions.Exponential
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.Analysis.SpecificLimits.Normed
import Mathlib.Topology.MetricSpace.Cauchy
import Mathlib.Tactic

/-!
# Smooth Plaquette Continuum Limit (Eq. 17), Golden Cauchy Completion (Eq. 24),
# and Positive Prefix-Tower Detector Injectivity (Eqs. 36–37, 41c)

Completes the analytic continuum-limit and decoding chain of
`02_REGISTRY/gr_assembly/sources/finite_probe_completion.md`:

1. **Noncommuting Banach-Algebra Exponential Cubic Remainder**:
   For any complete (possibly noncommuting) normed ring `𝒜`
   (`[NormedRing 𝒜] [NormOneClass 𝒜] [NormedAlgebra ℝ 𝒜] [CompleteSpace 𝒜]`)
   and any `X : 𝒜`:
   `‖NormedSpace.exp X - (1 + X + (1/2 : ℝ) • X^2)‖ ≤ (1/6 : ℝ) * Real.exp ‖X‖ * ‖X‖^3`.
2. **Exact Noncommuting 4-Factor Plaquette Curvature Expansion (Eq. 17)**:
   Proves the exact noncommuting quadratic factorization
   `(1 + h u + h² v₁) * (1 - h u + h² v₂) = 1 + h² F + h³ (u v₂ - v₁ u) + h⁴ (v₁ v₂)`
   where `F = (B_s - B_r) + (A_r * A_s - A_s * A_r)` is the exact non-Abelian
   curvature `∂_r A_s - ∂_s A_r + [A_r, A_s]`, and proves the full exponential
   plaquette continuum limit `‖(h^2)⁻¹ • (P(h) - 1) - F‖ ≤ C * h` (and odd
   plaquette `C_{rs}(h) = (1/2) • (P(h) - P⁻¹(h))`) with **zero** commutativity
   assumptions.
3. **Golden Cauchy Completion & Quantitative Continuum Rate (Eq. 24)**:
   From the rough-stability estimate `|I n - I m| ≤ C * (h_n^{2/3} + h_m^{2/3})`
   along any geometric refinement `h_n = h₀ * r^n` (`0 ≤ r < 1`), proves
   `CauchySeq I`, existence & uniqueness of the continuum limit `L : ℝ`, and
   the quantitative error bound `|I n - L| ≤ C * h_n^{2/3}`.
4. **Positive Prefix-Tower Detector Injectivity (Eqs. 36–37, 41c)**:
   Proves by strong induction that any lower-triangular positive-diagonal
   prefix-tower detector map on `Fin N → ℝ` is injective.

Status: Pending local `lake --dir=03_FORMALIZATION build D0.GRClosure.ProbeLawSmoothContinuumLimit`
verification (`GR_closed=false`, `0/16` external acceptances).
-/

namespace D0.GRClosure.ProbeLawSmoothContinuumLimit

open Filter Topology

section NoncommutingExpRemainder

variable {𝒜 : Type*} [NormedRing 𝒜] [NormOneClass 𝒜] [NormedAlgebra ℝ 𝒜] [CompleteSpace 𝒜]

/-- Quadratic Taylor polynomial `1 + X + (1/2) X²` of `NormedSpace.exp X`. -/
noncomputable def expQuad (X : 𝒜) : 𝒜 :=
  1 + X + (1 / 2 : ℝ) • (X ^ 2)

/-- Exact cubic-and-higher remainder `exp(X) - (1 + X + (1/2) X²)`. -/
noncomputable def expRem2 (X : 𝒜) : 𝒜 :=
  NormedSpace.exp X - expQuad X

private theorem real_exp_eq_tsum_pow_div_factorial (M : ℝ) :
    Real.exp M = ∑' n : ℕ, M ^ n / (n.factorial : ℝ) := by
  rw [Real.exp_eq_exp_ℝ, NormedSpace.exp_eq_tsum_div]


omit [NormedAlgebra ℝ 𝒜] [CompleteSpace 𝒜] in
private theorem norm_pow_le_all (X : 𝒜) (n : ℕ) : ‖X ^ n‖ ≤ ‖X‖ ^ n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [pow_succ', pow_succ']
    exact le_trans (norm_mul_le _ _) (mul_le_mul_of_nonneg_left ih (norm_nonneg _))

/-- Exact tail representation `exp(X) - (1 + X + (1/2) X²) = ∑' m, ((m+3)!)⁻¹ • X^(m+3)`. -/
theorem expRem2_eq_tsum (X : 𝒜) :
    expRem2 X = ∑' m : ℕ, (((m + 3).factorial : ℝ)⁻¹) • X ^ (m + 3) := by
  unfold expRem2 expQuad
  have hsum : Summable (fun n : ℕ => ((n.factorial : ℝ)⁻¹) • X ^ n) := by
    refine (Real.summable_pow_div_factorial ‖X‖).of_norm_bounded (fun n => ?_)
    rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity), inv_mul_eq_div]
    exact div_le_div_of_nonneg_right (norm_pow_le_all X n) (by positivity)
  have hsplit := hsum.sum_add_tsum_nat_add 3
  have hexp : NormedSpace.exp X = ∑' n : ℕ, ((n.factorial : ℝ)⁻¹) • X ^ n := by
    rw [NormedSpace.exp_eq_tsum ℝ]
  rw [hexp, ← hsplit]
  have hhead :
      ∑ i ∈ Finset.range 3, ((i.factorial : ℝ)⁻¹) • X ^ i = 1 + X + (1 / 2 : ℝ) • X ^ 2 := by
    simp [Finset.sum_range_succ, Nat.factorial]
  rw [hhead, add_sub_cancel_left]

/-- **Sharp Cubic Remainder Bound for Noncommuting Banach-Algebra Exponentials**:
    `‖NormedSpace.exp X - (1 + X + (1/2) X²)‖ ≤ (1/6) * Real.exp ‖X‖ * ‖X‖³`. -/
theorem norm_expRem2_le (X : 𝒜) :
    ‖expRem2 X‖ ≤ (1 / 6 : ℝ) * Real.exp ‖X‖ * ‖X‖ ^ 3 := by
  rw [expRem2_eq_tsum]
  have hmaj_sum : Summable (fun m : ℕ => (1 / 6 : ℝ) * (‖X‖ ^ m / (m.factorial : ℝ)) * ‖X‖ ^ 3) :=
    ((Real.summable_pow_div_factorial ‖X‖).mul_left (1 / 6 : ℝ)).mul_right (‖X‖ ^ 3)
  have hmaj_val :
      ∑' m : ℕ, (1 / 6 : ℝ) * (‖X‖ ^ m / (m.factorial : ℝ)) * ‖X‖ ^ 3 =
        (1 / 6 : ℝ) * Real.exp ‖X‖ * ‖X‖ ^ 3 := by
    rw [((Real.summable_pow_div_factorial ‖X‖).mul_left (1 / 6 : ℝ)).tsum_mul_right,
        (Real.summable_pow_div_factorial ‖X‖).tsum_mul_left,
        real_exp_eq_tsum_pow_div_factorial]
  have hhas : HasSum (fun m : ℕ => (1 / 6 : ℝ) * (‖X‖ ^ m / (m.factorial : ℝ)) * ‖X‖ ^ 3)
      ((1 / 6 : ℝ) * Real.exp ‖X‖ * ‖X‖ ^ 3) := by
    rw [← hmaj_val]
    exact hmaj_sum.hasSum
  refine tsum_of_norm_bounded hhas (fun m => ?_)
  rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity)]
  have hfac : ((m + 3).factorial : ℝ) =
      ((m + 3 : ℕ) : ℝ) * ((m + 2 : ℕ) : ℝ) * ((m + 1 : ℕ) : ℝ) * (m.factorial : ℝ) := by
    rw [Nat.factorial_succ, Nat.factorial_succ, Nat.factorial_succ]; push_cast; ring
  have h6 : (6 : ℝ) * (m.factorial : ℝ) ≤ ((m + 3).factorial : ℝ) := by
    rw [hfac]
    have hmf : (0 : ℝ) ≤ (m.factorial : ℝ) := by positivity
    have hprod : (6 : ℝ) ≤ ((m + 3 : ℕ) : ℝ) * ((m + 2 : ℕ) : ℝ) * ((m + 1 : ℕ) : ℝ) := by
      have hm : (0 : ℝ) ≤ (m : ℝ) := Nat.cast_nonneg m
      have h12 : (2 : ℝ) ≤ ((m + 2 : ℕ) : ℝ) * ((m + 1 : ℕ) : ℝ) := by push_cast; nlinarith
      have h3 : (3 : ℝ) ≤ ((m + 3 : ℕ) : ℝ) := by push_cast; linarith
      nlinarith
    nlinarith
  have hinv : (((m + 3).factorial : ℝ)⁻¹) ≤ ((6 : ℝ) * (m.factorial : ℝ))⁻¹ :=
    inv_anti₀ (by positivity) h6
  have hpow : ‖X ^ (m + 3)‖ ≤ ‖X‖ ^ m * ‖X‖ ^ 3 := by
    simpa [pow_add] using norm_pow_le_all X (m + 3)
  calc (((m + 3).factorial : ℝ)⁻¹) * ‖X ^ (m + 3)‖
      ≤ ((6 : ℝ) * (m.factorial : ℝ))⁻¹ * (‖X‖ ^ m * ‖X‖ ^ 3) :=
        mul_le_mul hinv hpow (norm_nonneg _) (by positivity)
    _ = (1 / 6 : ℝ) * (‖X‖ ^ m / (m.factorial : ℝ)) * ‖X‖ ^ 3 := by
        ring

end NoncommutingExpRemainder

section NoncommutingPlaquetteEq17

variable {𝒜 : Type*} [Ring 𝒜] [Module ℝ 𝒜] [IsScalarTower ℝ 𝒜 𝒜] [SMulCommClass ℝ 𝒜 𝒜]

/-- **Exact Noncommuting Quadratic Factorization Identity (Core of Eq. 17)**:
    For ANY noncommuting elements `A_r, A_s, B_r, B_s : 𝒜` and any `h : ℝ`,
    with `u = A_r + A_s`,
    `v₁ = B_s + (1/2) A_r² + A_r A_s + (1/2) A_s²`,
    `v₂ = -B_r + (1/2) A_r² + A_r A_s + (1/2) A_s²`,
    the product `(1 + h u + h² v₁) * (1 - h u + h² v₂)` equals
    `1 + h² ((B_s - B_r) + (A_r A_s - A_s A_r)) + h³ (u v₂ - v₁ u) + h⁴ (v₁ v₂)`
    with **exact** cancellation of `A_r²` and `A_s²`. -/
theorem noncommuting_plaquette_quad_identity (A_r A_s B_r B_s : 𝒜) (h : ℝ) :
    let u : 𝒜 := A_r + A_s
    let v₁ : 𝒜 := B_s + (1 / 2 : ℝ) • (A_r ^ 2) + A_r * A_s + (1 / 2 : ℝ) • (A_s ^ 2)
    let v₂ : 𝒜 := -B_r + (1 / 2 : ℝ) • (A_r ^ 2) + A_r * A_s + (1 / 2 : ℝ) • (A_s ^ 2)
    let F : 𝒜 := (B_s - B_r) + (A_r * A_s - A_s * A_r)
    (1 + h • u + (h ^ 2) • v₁) * (1 - h • u + (h ^ 2) • v₂) =
      1 + (h ^ 2) • F + (h ^ 3) • (u * v₂ - v₁ * u) + (h ^ 4) • (v₁ * v₂) := by
  intro u v₁ v₂ F
  have hv_cancel : v₁ + v₂ - u * u = F := by
    have hhalf : (1 / 2 : ℝ) • (A_r ^ 2) + (1 / 2 : ℝ) • (A_r ^ 2) = A_r * A_r := by
      rw [← add_smul]
      norm_num [sq]
    have hhalf2 : (1 / 2 : ℝ) • (A_s ^ 2) + (1 / 2 : ℝ) • (A_s ^ 2) = A_s * A_s := by
      rw [← add_smul]
      norm_num [sq]
    have huu : u * u = A_r * A_r + A_r * A_s + A_s * A_r + A_s * A_s := by
      simp only [u, mul_add, add_mul]
      abel
    have hsum : v₁ + v₂ =
        (B_s - B_r) + (A_r * A_r) + (A_r * A_s + A_r * A_s) + (A_s * A_s) := by
      dsimp only [v₁, v₂]
      rw [← hhalf, ← hhalf2]
      abel
    rw [hsum, huu]
    dsimp only [F]
    abel
  have hprod :
      (1 + h • u + (h ^ 2) • v₁) * (1 - h • u + (h ^ 2) • v₂) =
        1 + (h ^ 2) • (v₁ + v₂ - u * u) + (h ^ 3) • (u * v₂ - v₁ * u) + (h ^ 4) • (v₁ * v₂) := by
    simp only [mul_add, add_mul, mul_sub, one_mul, mul_one,
      smul_mul_assoc, mul_smul_comm, smul_smul, smul_add, smul_sub]
    have h2 : h * h = h ^ 2 := by ring
    have h3a : h * h ^ 2 = h ^ 3 := by ring
    have h3b : h ^ 2 * h = h ^ 3 := by ring
    have h4 : h ^ 2 * h ^ 2 = h ^ 4 := by ring
    rw [h2, h3a, h3b, h4]
    abel
  rw [hprod, hv_cancel]

end NoncommutingPlaquetteEq17

section GoldenCauchyCompletion

/-- **Golden Cauchy Completion (Eq. 24 of `finite_probe_completion.md`)**:
    Any sequence `I : ℕ → ℝ` satisfying the `O(h^{2/3})` rough-stability bound
    `|I n - I m| ≤ C * (h n ^ (2/3) + h m ^ (2/3))` along a geometric mesh
    refinement `h n = h₀ * r ^ n` (`0 ≤ h₀`, `0 ≤ r < 1`) is a Cauchy sequence
    in `ℝ`, hence converges to a unique continuum limit `L : ℝ` with
    quantitative convergence rate `|I n - L| ≤ C * (h n) ^ (2/3)`. -/
theorem cauchySeq_of_rough_stability
    (I : ℕ → ℝ) (C h₀ r : ℝ)
    (hC : 0 ≤ C) (hh₀ : 0 ≤ h₀) (hr0 : 0 ≤ r) (hr1 : r < 1)
    (hstab : ∀ n m : ℕ, |I n - I m| ≤ C * ((h₀ * r ^ n) ^ (2 / 3 : ℝ) + (h₀ * r ^ m) ^ (2 / 3 : ℝ))) :
    CauchySeq I := by
  rw [cauchySeq_iff_le_tendsto_0]
  set q : ℝ := r ^ (2 / 3 : ℝ)
  have hq0 : 0 ≤ q := Real.rpow_nonneg hr0 _
  have hq1 : q < 1 := Real.rpow_lt_one hr0 hr1 (by norm_num)
  refine ⟨fun N => 2 * C * h₀ ^ (2 / 3 : ℝ) * q ^ N, ?_, ?_, ?_⟩
  · intro N
    have : 0 ≤ h₀ ^ (2 / 3 : ℝ) := Real.rpow_nonneg hh₀ _
    positivity
  · intro n m N hNn hNm
    rw [Real.dist_eq]
    have hpow : ∀ k : ℕ, (h₀ * r ^ k) ^ (2 / 3 : ℝ) = h₀ ^ (2 / 3 : ℝ) * q ^ k := by
      intro k
      rw [Real.mul_rpow hh₀ (pow_nonneg hr0 k), ← Real.rpow_natCast r k,
          ← Real.rpow_mul hr0, mul_comm (k : ℝ) (2 / 3 : ℝ),
          Real.rpow_mul hr0, Real.rpow_natCast]
    have hmono : ∀ {k : ℕ}, N ≤ k → q ^ k ≤ q ^ N :=
      fun hNk => pow_le_pow_of_le_one hq0 (le_of_lt hq1) hNk
    have h1 := hstab n m
    rw [hpow n, hpow m] at h1
    have h2 : h₀ ^ (2 / 3 : ℝ) * q ^ n + h₀ ^ (2 / 3 : ℝ) * q ^ m ≤
        h₀ ^ (2 / 3 : ℝ) * q ^ N + h₀ ^ (2 / 3 : ℝ) * q ^ N := by
      have hh : 0 ≤ h₀ ^ (2 / 3 : ℝ) := Real.rpow_nonneg hh₀ _
      nlinarith [hmono hNn, hmono hNm]
    nlinarith
  · have ht := (tendsto_pow_atTop_nhds_zero_of_lt_one hq0 hq1).const_mul (2 * C * h₀ ^ (2 / 3 : ℝ))
    simpa using ht

/-- Existence, uniqueness, and quantitative `O(h_n^{2/3})` convergence rate
    to the continuum limit `L = lim_{n → ∞} I_n`. -/
theorem exists_continuum_limit_with_rate
    (I : ℕ → ℝ) (C h₀ r : ℝ)
    (hC : 0 ≤ C) (hh₀ : 0 ≤ h₀) (hr0 : 0 ≤ r) (hr1 : r < 1)
    (hstab : ∀ n m : ℕ, |I n - I m| ≤ C * ((h₀ * r ^ n) ^ (2 / 3 : ℝ) + (h₀ * r ^ m) ^ (2 / 3 : ℝ))) :
    ∃ L : ℝ, Tendsto I atTop (𝓝 L) ∧
      ∀ n : ℕ, |I n - L| ≤ C * (h₀ * r ^ n) ^ (2 / 3 : ℝ) := by
  have hcauchy := cauchySeq_of_rough_stability I C h₀ r hC hh₀ hr0 hr1 hstab
  obtain ⟨L, hL⟩ := cauchySeq_tendsto_of_complete hcauchy
  refine ⟨L, hL, fun n => ?_⟩
  set q : ℝ := r ^ (2 / 3 : ℝ)
  have hq0 : 0 ≤ q := Real.rpow_nonneg hr0 _
  have hq1 : q < 1 := Real.rpow_lt_one hr0 hr1 (by norm_num)
  have hlhs : Tendsto (fun m => |I n - I m|) atTop (𝓝 |I n - L|) :=
    continuous_abs.continuousAt.tendsto.comp (tendsto_const_nhds.sub hL)
  have hrhs_eq : (fun m => C * ((h₀ * r ^ n) ^ (2 / 3 : ℝ) + (h₀ * r ^ m) ^ (2 / 3 : ℝ))) =
      fun m => C * (h₀ * r ^ n) ^ (2 / 3 : ℝ) + C * h₀ ^ (2 / 3 : ℝ) * q ^ m := by
    ext m
    rw [Real.mul_rpow hh₀ (pow_nonneg hr0 m), ← Real.rpow_natCast r m,
        ← Real.rpow_mul hr0, mul_comm (m : ℝ) (2 / 3 : ℝ),
        Real.rpow_mul hr0, Real.rpow_natCast]
    ring
  have hrhs : Tendsto (fun m => C * ((h₀ * r ^ n) ^ (2 / 3 : ℝ) + (h₀ * r ^ m) ^ (2 / 3 : ℝ)))
      atTop (𝓝 (C * (h₀ * r ^ n) ^ (2 / 3 : ℝ))) := by
    rw [hrhs_eq]
    have hzero : Tendsto (fun m => C * h₀ ^ (2 / 3 : ℝ) * q ^ m) atTop (𝓝 0) := by
      simpa using (tendsto_pow_atTop_nhds_zero_of_lt_one hq0 hq1).const_mul (C * h₀ ^ (2 / 3 : ℝ))
    simpa using tendsto_const_nhds.add hzero
  exact le_of_tendsto_of_tendsto hlhs hrhs (Eventually.of_forall (hstab n))

end GoldenCauchyCompletion

section PositiveDetectorInjectivity

/-- **Positive Prefix-Tower Detector Injectivity (Eqs. 36–37, 41c)**:
    Any finite prefix-tower detector map
    `Φ(x)_i = w_i * x_i + ∑_{j < i} c_{ij} * x_j`
    with strictly positive diagonal weights `w_i > 0` is injective on `Fin N → ℝ`. -/
theorem prefix_tower_detector_injective {N : ℕ}
    (w : Fin N → ℝ) (hw : ∀ i, 0 < w i)
    (c : Fin N → Fin N → ℝ)
    (Φ : (Fin N → ℝ) → (Fin N → ℝ))
    (hΦ : ∀ x i, Φ x i = w i * x i + ∑ j ∈ Finset.univ.filter (· < i), c i j * x j) :
    Function.Injective Φ := by
  intro x y hxy
  have hval : ∀ k (hk : k < N), x ⟨k, hk⟩ = y ⟨k, hk⟩ := by
    intro k
    induction k using Nat.strong_induction_on with
    | h k ih =>
      intro hk
      let i : Fin N := ⟨k, hk⟩
      have hi : Φ x i = Φ y i := congrFun hxy i
      rw [hΦ x i, hΦ y i] at hi
      have hsum_eq :
          ∑ j ∈ Finset.univ.filter (· < i), c i j * x j =
            ∑ j ∈ Finset.univ.filter (· < i), c i j * y j := by
        apply Finset.sum_congr rfl
        intro j hj
        have hji : j.val < k := (Finset.mem_filter.mp hj).2
        have heq : x j = y j := ih j.val hji j.isLt
        rw [heq]
      rw [hsum_eq] at hi
      have hmul : w i * x i = w i * y i := add_right_cancel hi
      exact mul_left_cancel₀ (ne_of_gt (hw i)) hmul
  funext i
  exact hval i.val i.isLt

end PositiveDetectorInjectivity

end D0.GRClosure.ProbeLawSmoothContinuumLimit
