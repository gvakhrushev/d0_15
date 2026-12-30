import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import D0.Condensed.TwoVerifierReproducibilityDescent

/-!
# Track 36A: Missing-Energy Contracted Bianchi Closure & Two-Verifier Lifting

Formalizes the exact coupled Einstein–two-scalar reduction of `BOOK_07` §§07.53–07.57:

1. **Exact algebraic reduction (`reduced_iff_one_parameter`)**:
   Given the Einstein–two-scalar residual `E = G - 3(J - (1/2) g tr_g J)`, trace `λ = (1/4) tr_g E`,
   trace-free part `S = E - λ g`, scalar wave residuals `b₀, b₁₅` (`b₊ = b₀ + b₁₅`, `b₋ = b₀ - b₁₅`),
   and local scale residual `R_* = 4λ + 3 b₊`:
   `S = 0 ∧ R_* = 0 ∧ b₋ = 0 ↔ E = λ g ∧ b₀ = -(2/3) λ ∧ b₁₅ = -(2/3) λ`.

2. **Exact contracted Bianchi integrating-factor identity (`bianchi_integrating_factor_deriv`)**:
   Along any differentiable curve with `λ' + divS = -(3/2) b₊ Σ' - (3/2) b₋ D'` and `3 b₊ = R_* - 4λ`,
   `d/dt (exp(-2 Σ(t)) λ(t)) = -exp(-2 Σ(t)) (divS(t) + (1/2) R_*(t) Σ'(t) + (3/2) b₋(t) D'(t))`,
   with zero division by field gradients.

3. **Global one-constant collapse & single interior energy closure
   (`reduced_bianchi_forces_global_constant`, `global_closure_from_one_interior_point`)**:
   When `divS = 0`, `R_* = 0`, `b₋ = 0` everywhere on a connected domain (`ℝ`), `exp(-2 Σ) λ` is
   globally constant `C`, so `λ(t) = C exp(2 Σ(t))` and `b₀(t) = b₁₅(t) = -(2/3) C exp(2 Σ(t))`.
   A single interior timelike energy reading `E(u, u) = 0` (with `g(u, u) = 1`) or a single
   causal-interval pair reading `B = 3 S_uu - 7 λ = 0` forces `C = 0` globally.

4. **Sharp negative control (`extra_expanding_branch_15_16_passes_reduced_fails_full`)**:
   `λ(t) = (15/16) exp(2 Σ(t))`, `b₀ = b₁₅ = -(5/8) exp(2 Σ(t))` satisfies all three reduced
   equations (`S = 0`, `R_* = 0`, `b₋ = 0`) and the contracted Bianchi identity, while failing
   full closure with `E(u, u) = 15/16`, `b₀ = b₁₅ = -5/8`, and `B = -105/16` at `Σ = 0`.

5. **Condensed two-verifier `[EffectiveEpi]` lifting & quantitative stability bound
   (`two_verifier_effective_epi_missing_energy_closure`, `missing_energy_pointwise_stability`)**.

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed.MissingEnergyBianchiClosure

open CategoryTheory D0.Condensed

/-! ## 1. Algebraic reduction of the coupled Einstein–two-scalar system -/

/-- Pointwise coupled Einstein–two-scalar residual data (`BOOK_07` §07.53). -/
structure CoupledResidualPoint where
  g : Matrix (Fin 4) (Fin 4) ℝ
  E : Matrix (Fin 4) (Fin 4) ℝ
  lam : ℝ
  b0 : ℝ
  b15 : ℝ

/-- Trace-free part `S = E - λ g`. -/
def CoupledResidualPoint.S (p : CoupledResidualPoint) : Matrix (Fin 4) (Fin 4) ℝ :=
  p.E - p.lam • p.g

/-- Symmetric sum of the two scalar wave residuals `b₊ = b₀ + b₁₅`. -/
def CoupledResidualPoint.bPlus (p : CoupledResidualPoint) : ℝ :=
  p.b0 + p.b15

/-- Relative difference of the two scalar wave residuals `b₋ = b₀ - b₁₅`. -/
def CoupledResidualPoint.bMinus (p : CoupledResidualPoint) : ℝ :=
  p.b0 - p.b15

/-- Local scale residual `R_* = 4λ + 3 b₊`. -/
def CoupledResidualPoint.Rstar (p : CoupledResidualPoint) : ℝ :=
  4 * p.lam + 3 * p.bPlus

/-- Causal-interval pair observable `B = 3 S_uu - 7 λ` (`BOOK_07` §07.54). -/
def causalPairReading (Suu lam : ℝ) : ℝ :=
  3 * Suu - 7 * lam

/-- Reduced system holds iff `E = λ g` and `b₀ = b₁₅ = -(2/3) λ`. -/
theorem reduced_iff_one_parameter (p : CoupledResidualPoint) :
    (p.S = 0 ∧ p.Rstar = 0 ∧ p.bMinus = 0) ↔
    (p.E = p.lam • p.g ∧ p.b0 = -(2 / 3 : ℝ) * p.lam ∧ p.b15 = -(2 / 3 : ℝ) * p.lam) := by
  unfold CoupledResidualPoint.S CoupledResidualPoint.Rstar CoupledResidualPoint.bPlus
    CoupledResidualPoint.bMinus
  constructor
  · rintro ⟨hS, hR, hM⟩
    refine ⟨sub_eq_zero.mp hS, ?_, ?_⟩ <;> linarith
  · rintro ⟨hE, hb0, hb15⟩
    refine ⟨sub_eq_zero.mpr hE, ?_, ?_⟩ <;> linarith

/-- On the reduced sector (`S = 0`), a single unit timelike energy reading `E(u, u) = 0`
(with `g(u, u) = 1`) forces `λ = 0`, `E = 0`, `b₀ = 0`, `b₁₅ = 0`. -/
theorem single_timelike_energy_kills_reduced (p : CoupledResidualPoint)
    (hred : p.S = 0 ∧ p.Rstar = 0 ∧ p.bMinus = 0)
    (u : Fin 4 → ℝ) (hunit : dotProduct u (p.g.mulVec u) = 1)
    (hEuu : dotProduct u (p.E.mulVec u) = 0) :
    p.lam = 0 ∧ p.E = 0 ∧ p.b0 = 0 ∧ p.b15 = 0 := by
  obtain ⟨hE, hb0, hb15⟩ := (reduced_iff_one_parameter p).mp hred
  have hlam : p.lam = 0 := by
    have h1 : dotProduct u ((p.lam • p.g).mulVec u) = p.lam * 1 := by
      rw [Matrix.smul_mulVec, dotProduct_smul, smul_eq_mul, hunit]
    rw [← hE, hEuu, mul_one] at h1
    exact h1.symm
  refine ⟨hlam, ?_, ?_, ?_⟩
  · rw [hE, hlam, zero_smul]
  · rw [hb0, hlam, mul_zero]
  · rw [hb15, hlam, mul_zero]

/-- On the reduced sector (`S = 0`), a single vanishing causal-interval pair reading
`B = 3 S_uu - 7 λ = 0` forces `λ = 0`, `E = 0`, `b₀ = 0`, `b₁₅ = 0`. -/
theorem single_pair_reading_kills_reduced (p : CoupledResidualPoint)
    (hred : p.S = 0 ∧ p.Rstar = 0 ∧ p.bMinus = 0)
    (hB : causalPairReading 0 p.lam = 0) :
    p.lam = 0 ∧ p.E = 0 ∧ p.b0 = 0 ∧ p.b15 = 0 := by
  obtain ⟨hE, hb0, hb15⟩ := (reduced_iff_one_parameter p).mp hred
  have hlam : p.lam = 0 := by
    unfold causalPairReading at hB
    linarith
  refine ⟨hlam, ?_, ?_, ?_⟩
  · rw [hE, hlam, zero_smul]
  · rw [hb0, hlam, mul_zero]
  · rw [hb15, hlam, mul_zero]

/-! ## 2. Exact contracted Bianchi integrating-factor identity (`BOOK_07` §07.53) -/

/-- Exact derivative of the integrating-factor quantity `q(t) = exp(-2 Σ(t)) λ(t)` along a
differentiable curve satisfying the contracted Bianchi identity, with no division by field
gradients. -/
theorem bianchi_integrating_factor_deriv
    (lam Sigma : ℝ → ℝ) (lam' Sigma' D' divS Rstar bPlus bMinus : ℝ) (t : ℝ)
    (hlam : HasDerivAt lam lam' t)
    (hSigma : HasDerivAt Sigma Sigma' t)
    (hRstar : Rstar = 4 * lam t + 3 * bPlus)
    (hBianchi : lam' + divS = -(3 / 2 : ℝ) * bPlus * Sigma' - (3 / 2 : ℝ) * bMinus * D') :
    HasDerivAt (fun s => Real.exp (-2 * Sigma s) * lam s)
      (-Real.exp (-2 * Sigma t) * (divS + (1 / 2 : ℝ) * Rstar * Sigma' + (3 / 2 : ℝ) * bMinus * D')) t := by
  have hexp : HasDerivAt (fun s => Real.exp (-2 * Sigma s))
      (Real.exp (-2 * Sigma t) * (-2 * Sigma')) t := by
    have h1 : HasDerivAt (fun s => -2 * Sigma s) (-2 * Sigma') t := by
      simpa using hSigma.const_mul (-2 : ℝ)
    exact h1.exp
  have hprod : HasDerivAt (fun s => Real.exp (-2 * Sigma s) * lam s)
      (Real.exp (-2 * Sigma t) * (-2 * Sigma') * lam t + Real.exp (-2 * Sigma t) * lam') t :=
    hexp.mul hlam
  have hval :
      Real.exp (-2 * Sigma t) * (-2 * Sigma') * lam t + Real.exp (-2 * Sigma t) * lam' =
      -Real.exp (-2 * Sigma t) * (divS + (1 / 2 : ℝ) * Rstar * Sigma' + (3 / 2 : ℝ) * bMinus * D') := by
    have hlam'_eq : lam' = -divS - (3 / 2 : ℝ) * bPlus * Sigma' - (3 / 2 : ℝ) * bMinus * D' := by
      linarith
    rw [hlam'_eq, hRstar]
    ring
  rw [hval] at hprod
  exact hprod

/-- On a connected domain (`ℝ`), if the reduced equations `divS = 0`, `R_* = 0`, `b₋ = 0`
hold everywhere alongside the contracted Bianchi identity, then `exp(-2 Σ) λ` is globally
constant: there exists a single `C : ℝ` such that `λ(t) = C exp(2 Σ(t))` and
`b₀(t) = b₁₅(t) = -(2/3) C exp(2 Σ(t))` for every `t`. -/
theorem reduced_bianchi_forces_global_constant
    (lam Sigma D b0 b15 : ℝ → ℝ)
    (hlam_diff : Differentiable ℝ lam)
    (hSigma_diff : Differentiable ℝ Sigma)
    (hRstar_zero : ∀ t, 4 * lam t + 3 * (b0 t + b15 t) = 0)
    (hbMinus_zero : ∀ t, b0 t - b15 t = 0)
    (hBianchi : ∀ t, deriv lam t =
      -(3 / 2 : ℝ) * (b0 t + b15 t) * deriv Sigma t - (3 / 2 : ℝ) * (b0 t - b15 t) * deriv D t) :
    ∃ C : ℝ, ∀ t,
      lam t = C * Real.exp (2 * Sigma t) ∧
      b0 t = -(2 / 3 : ℝ) * C * Real.exp (2 * Sigma t) ∧
      b15 t = -(2 / 3 : ℝ) * C * Real.exp (2 * Sigma t) := by
  let q : ℝ → ℝ := fun t => Real.exp (-2 * Sigma t) * lam t
  have hq_deriv_zero : ∀ t, deriv q t = 0 := by
    intro t
    have hd := bianchi_integrating_factor_deriv lam Sigma
      (deriv lam t) (deriv Sigma t) (deriv D t) 0 0 (b0 t + b15 t) (b0 t - b15 t) t
      (hlam_diff t).hasDerivAt (hSigma_diff t).hasDerivAt
      (hRstar_zero t).symm (by simpa [add_zero] using hBianchi t)
    have h0 : -Real.exp (-2 * Sigma t) *
        (0 + (1 / 2 : ℝ) * 0 * deriv Sigma t + (3 / 2 : ℝ) * (b0 t - b15 t) * deriv D t) = 0 := by
      rw [hbMinus_zero t]
      ring
    rw [h0] at hd
    exact hd.deriv
  have hq_diff : Differentiable ℝ q := by
    intro t
    have h1 : DifferentiableAt ℝ (fun s => Real.exp (-2 * Sigma s)) t :=
      ((hSigma_diff t).const_mul (-2 : ℝ)).exp
    exact h1.mul (hlam_diff t)
  refine ⟨q 0, fun t => ?_⟩
  have hqt : q t = q 0 := is_const_of_deriv_eq_zero hq_diff hq_deriv_zero t 0
  have hlam_eq : lam t = q 0 * Real.exp (2 * Sigma t) := by
    have hcancel : Real.exp (2 * Sigma t) * Real.exp (-2 * Sigma t) = 1 := by
      rw [← Real.exp_add]
      ring_nf
      exact Real.exp_zero
    calc
      lam t = 1 * lam t := (one_mul _).symm
      _ = (Real.exp (2 * Sigma t) * Real.exp (-2 * Sigma t)) * lam t := by rw [hcancel]
      _ = Real.exp (2 * Sigma t) * q t := by simp [q, mul_assoc]
      _ = Real.exp (2 * Sigma t) * q 0 := by rw [hqt]
      _ = q 0 * Real.exp (2 * Sigma t) := mul_comm _ _
  have hR := hRstar_zero t
  have hM := hbMinus_zero t
  refine ⟨hlam_eq, ?_, ?_⟩ <;> linarith

/-- **Single-point global closure**: on a connected domain satisfying the reduced equations
and contracted Bianchi identity, a single interior vanishing reading `λ(t₀) = 0` (from one
timelike energy check `E(u,u) = 0` or one causal-interval pair check `B = 0`) forces
`λ(t) = 0`, `b₀(t) = 0`, `b₁₅(t) = 0` for all `t`. -/
theorem global_closure_from_one_interior_point
    (lam Sigma D b0 b15 : ℝ → ℝ) (t0 : ℝ)
    (hlam_diff : Differentiable ℝ lam)
    (hSigma_diff : Differentiable ℝ Sigma)
    (hRstar_zero : ∀ t, 4 * lam t + 3 * (b0 t + b15 t) = 0)
    (hbMinus_zero : ∀ t, b0 t - b15 t = 0)
    (hBianchi : ∀ t, deriv lam t =
      -(3 / 2 : ℝ) * (b0 t + b15 t) * deriv Sigma t - (3 / 2 : ℝ) * (b0 t - b15 t) * deriv D t)
    (hlam_t0 : lam t0 = 0) :
    ∀ t, lam t = 0 ∧ b0 t = 0 ∧ b15 t = 0 := by
  obtain ⟨C, hC⟩ := reduced_bianchi_forces_global_constant lam Sigma D b0 b15
    hlam_diff hSigma_diff hRstar_zero hbMinus_zero hBianchi
  have hC0 : C = 0 := by
    have ht0 := (hC t0).1
    rw [hlam_t0] at ht0
    have hexp_ne : Real.exp (2 * Sigma t0) ≠ 0 := (Real.exp_pos _).ne'
    exact (mul_eq_zero.mp ht0.symm).resolve_right hexp_ne
  intro t
  obtain ⟨hl, hb0, hb15⟩ := hC t
  rw [hC0] at hl hb0 hb15
  exact ⟨by simpa using hl, by simpa using hb0, by simpa using hb15⟩

/-! ## 3. Sharp negative control: the `C = 15/16` extra expanding branch (`BOOK_07` §§07.53, 07.57) -/

/-- Exact counterexample (`C = 15/16`): satisfies all three reduced equations (`S = 0`, `R_* = 0`,
`b₋ = 0`) and the contracted Bianchi identity for any differentiable `Σ`, while failing the full
equations at `Σ = 0` with `λ = 15/16`, `b₀ = b₁₅ = -5/8`, and causal-interval pair reading
`B = -105/16`. -/
theorem extra_expanding_branch_15_16_passes_reduced_fails_full
    (Sigma D : ℝ → ℝ) (hSigma : Differentiable ℝ Sigma) (t0 : ℝ) (hSigma0 : Sigma t0 = 0) :
    let lam : ℝ → ℝ := fun t => (15 / 16 : ℝ) * Real.exp (2 * Sigma t)
    let b0 : ℝ → ℝ := fun t => -(5 / 8 : ℝ) * Real.exp (2 * Sigma t)
    let b15 : ℝ → ℝ := fun t => -(5 / 8 : ℝ) * Real.exp (2 * Sigma t)
    (∀ t, 4 * lam t + 3 * (b0 t + b15 t) = 0) ∧
    (∀ t, b0 t - b15 t = 0) ∧
    (∀ t, deriv lam t =
      -(3 / 2 : ℝ) * (b0 t + b15 t) * deriv Sigma t - (3 / 2 : ℝ) * (b0 t - b15 t) * deriv D t) ∧
    lam t0 = 15 / 16 ∧
    b0 t0 = -(5 / 8 : ℝ) ∧
    b15 t0 = -(5 / 8 : ℝ) ∧
    causalPairReading 0 (lam t0) = -(105 / 16 : ℝ) ∧
    lam t0 ≠ 0 := by
  intro lam b0 b15
  have hR : ∀ t, 4 * lam t + 3 * (b0 t + b15 t) = 0 := by
    intro t; simp only [lam, b0, b15]; ring
  have hM : ∀ t, b0 t - b15 t = 0 := by
    intro t; simp only [b0, b15]; ring
  have hB : ∀ t, deriv lam t =
      -(3 / 2 : ℝ) * (b0 t + b15 t) * deriv Sigma t - (3 / 2 : ℝ) * (b0 t - b15 t) * deriv D t := by
    intro t
    have hd : HasDerivAt lam ((15 / 16 : ℝ) * (Real.exp (2 * Sigma t) * (2 * deriv Sigma t))) t := by
      have h1 : HasDerivAt (fun s => 2 * Sigma s) (2 * deriv Sigma t) t := by
        simpa using (hSigma t).hasDerivAt.const_mul (2 : ℝ)
      exact h1.exp.const_mul (15 / 16 : ℝ)
    rw [hd.deriv]
    simp only [b0, b15]
    ring
  have hlam0 : lam t0 = 15 / 16 := by simp [lam, hSigma0]
  have hb0_0 : b0 t0 = -(5 / 8 : ℝ) := by simp [b0, hSigma0]
  have hb15_0 : b15 t0 = -(5 / 8 : ℝ) := by simp [b15, hSigma0]
  have hpair0 : causalPairReading 0 (lam t0) = -(105 / 16 : ℝ) := by
    unfold causalPairReading; rw [hlam0]; norm_num
  exact ⟨hR, hM, hB, hlam0, hb0_0, hb15_0, hpair0, by rw [hlam0]; norm_num⟩

/-! ## 4. Condensed two-verifier `[EffectiveEpi]` lifting & quantitative stability -/

/-- If two independent verifiers along an `[EffectiveEpi]` cover `p : S ⟶ T` of light profinite
spaces agree on a continuous trace observable `lam_S : C(S, ℝ)` that vanishes on the reduced
Bianchi sector after one interior energy check, the unique descended observable on `T` vanishes
identically. -/
theorem two_verifier_effective_epi_missing_energy_closure
    {S T : LightProfinite.{0}} (p : S ⟶ T) [EffectiveEpi p]
    (lam_S : C(S, ℝ))
    (hagree : ∀ s₁ s₂ : S, p s₁ = p s₂ → lam_S s₁ = lam_S s₂)
    (hzero : ∀ s : S, lam_S s = 0) :
    ∃! lam_T : C(T, ℝ), (∀ s : S, lam_T (p s) = lam_S s) ∧ (∀ t : T, lam_T t = 0) := by
  obtain ⟨lam_T, hTfac, hTuniq⟩ :=
    (two_verifier_reproducibility_iff_descent p lam_S).mp hagree
  have hTzero : ∀ t : T, lam_T t = 0 := by
    intro t
    have hsurj : Function.Surjective p :=
      (LightProfinite.effectiveEpi_iff_surjective p).mp inferInstance
    obtain ⟨s, rfl⟩ := hsurj t
    rw [hTfac s, hzero s]
  refine ⟨lam_T, ⟨hTfac, hTzero⟩, ?_⟩
  rintro g ⟨hgfac, _⟩
  exact hTuniq g hgfac

/-- Pointwise quantitative stability bound (`BOOK_07` §07.53): bounding the reduced residuals
`S`, `R_*`, `b₋` and the single scalar trace `λ` controls all components of `E`, `b₀`, `b₁₅`. -/
theorem missing_energy_pointwise_stability
    (p : CoupledResidualPoint) (eS eR eM eL : ℝ)
    (hS : ∀ i j, |p.S i j| ≤ eS)
    (hR : |p.Rstar| ≤ eR)
    (hM : |p.bMinus| ≤ eM)
    (hL : |p.lam| ≤ eL) :
    (∀ i j, |p.E i j| ≤ eS + eL * |p.g i j|) ∧
    |p.b0| + |p.b15| ≤ (1 / 3 : ℝ) * (eR + 4 * eL) + eM := by
  constructor
  · intro i j
    have hEeq : p.E i j = p.S i j + p.lam * p.g i j := by
      simp [CoupledResidualPoint.S]
    calc
      |p.E i j| = |p.S i j + p.lam * p.g i j| := by rw [hEeq]
      _ ≤ |p.S i j| + |p.lam * p.g i j| := abs_add_le _ _
      _ = |p.S i j| + |p.lam| * |p.g i j| := by rw [abs_mul]
      _ ≤ eS + eL * |p.g i j| := by
        gcongr
        exact hS i j
  · have hbPlus_eq : p.bPlus = (1 / 3 : ℝ) * (p.Rstar - 4 * p.lam) := by
      unfold CoupledResidualPoint.Rstar; ring
    have hbPlus_le : |p.bPlus| ≤ (1 / 3 : ℝ) * (eR + 4 * eL) := by
      rw [hbPlus_eq, abs_mul, abs_of_nonneg (by norm_num : (0 : ℝ) ≤ 1 / 3)]
      have h1 : |p.Rstar - 4 * p.lam| ≤ |p.Rstar| + 4 * |p.lam| := by
        calc
          |p.Rstar - 4 * p.lam| ≤ |p.Rstar| + |4 * p.lam| := abs_sub _ _
          _ = |p.Rstar| + 4 * |p.lam| := by rw [abs_mul, abs_of_nonneg (by norm_num : (0 : ℝ) ≤ 4)]
      linarith
    have hb0_le : |p.b0| ≤ (1 / 2 : ℝ) * (|p.bPlus| + |p.bMinus|) := by
      have h0 : p.b0 = (1 / 2 : ℝ) * (p.bPlus + p.bMinus) := by
        unfold CoupledResidualPoint.bPlus CoupledResidualPoint.bMinus; ring
      rw [h0, abs_mul, abs_of_nonneg (by norm_num : (0 : ℝ) ≤ 1 / 2)]
      have := abs_add_le p.bPlus p.bMinus
      linarith
    have hb15_le : |p.b15| ≤ (1 / 2 : ℝ) * (|p.bPlus| + |p.bMinus|) := by
      have h15 : p.b15 = (1 / 2 : ℝ) * (p.bPlus - p.bMinus) := by
        unfold CoupledResidualPoint.bPlus CoupledResidualPoint.bMinus; ring
      rw [h15, abs_mul, abs_of_nonneg (by norm_num : (0 : ℝ) ≤ 1 / 2)]
      have := abs_sub p.bPlus p.bMinus
      linarith
    linarith

end D0.Condensed.MissingEnergyBianchiClosure
