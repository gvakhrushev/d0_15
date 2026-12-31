import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import D0.Condensed.TwoVerifierReproducibilityDescent

/-!
# Track 36A. The missing energy equation along a real parameter

Book 07 §§07.53–54, 07.57 distinguishes three local residual tests from full closure.
This file checks their pointwise algebra and the consequences on ℝ of a supplied scalar
balance. The balance is the restriction of the contracted Bianchi relation in the book
when the geometric hypotheses hold. Here the matrices and scalars are input data.
The metric, trace, wave operators and tensor divergence are not reconstructed.

For the specific exponential with coefficient 15/16 we prove the scalar balance by
differentiation and evaluate the residuals. Its logarithmic specialization uses the
profile from Book 08 §08.52. Geometric realization, the independent field equations
and access to an absolute energy or causal-interval reading remain separate.
-/

namespace D0.Condensed.MissingEnergyBianchiClosure

open CategoryTheory D0.Condensed

/-! ## 1. Pointwise residual algebra -/

/-- Formal residual data. Neither a metric signature nor a trace condition is imposed. -/
structure CoupledResidualPoint where
  g : Matrix (Fin 4) (Fin 4) ℝ
  E : Matrix (Fin 4) (Fin 4) ℝ
  lam : ℝ
  b0 : ℝ
  b15 : ℝ

/-- The difference E − λg is trace-free under the trace convention of Book 07 §07.53. -/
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

/-- The combination in Book 07 §07.54, given the two inputs to the limiting reading. -/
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

/-- Given all three reduced tests, a zero energy reading at a vector with g(u,u) = 1
forces all residuals to vanish at this point. The normalization models the timelike
convention of the book. -/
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

/-- Under the three reduced tests the S contraction is zero. The premise already
inserts this value into the pair reading. A general zero reading can involve cancellation. -/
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

/-! ## 2. Integrating factor for a supplied scalar balance (Book 07 §07.53) -/

/-- Differentiate exp(−2Σ)λ at one parameter value using the given balance hBianchi.
Here divS and D′ are real inputs. No division by a field gradient is required. -/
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

/-- The given balance already omits the divergence term. If the scale and difference
residuals vanish on ℝ, the integrating factor gives one constant along this line.
The coefficient of deriv D vanishes, so D needs no regularity. Comparison between
distinct curves on a spacetime region would require further hypotheses. -/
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

/-- Propagate a supplied zero of λ along the same real line. A pointwise reading
can supply this zero if its residual data agree with the functions here. -/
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

/-! ## 3. Residual control with coefficient 15/16 (Book 07 §07.57) -/

/-- Prescribe E and both scalar residuals at a given value z of Σ. -/
noncomputable def extraBranchPoint (g : Matrix (Fin 4) (Fin 4) ℝ) (z : ℝ) :
    CoupledResidualPoint where
  g := g
  E := ((15 / 16 : ℝ) * Real.exp (2 * z)) • g
  lam := (15 / 16 : ℝ) * Real.exp (2 * z)
  b0 := -(5 / 8 : ℝ) * Real.exp (2 * z)
  b15 := -(5 / 8 : ℝ) * Real.exp (2 * z)

/-- The assigned data pass all three reduced tests and satisfy the scalar Bianchi
balance with zero divergence term. We differentiate the exponential directly.
Both wave residuals are nonzero even at a stationary value of Σ. -/
theorem extra_branch_15_16_reduced_bianchi_at (g : Matrix (Fin 4) (Fin 4) ℝ)
    (Sigma : ℝ → ℝ) (t Sigma' D' : ℝ) (hSigma : HasDerivAt Sigma Sigma' t) :
    let p := extraBranchPoint g (Sigma t)
    (p.S = 0 ∧ p.Rstar = 0 ∧ p.bMinus = 0) ∧
    HasDerivAt (fun s => (extraBranchPoint g (Sigma s)).lam)
      (-(3 / 2 : ℝ) * p.bPlus * Sigma' - (3 / 2 : ℝ) * p.bMinus * D') t ∧
    p.lam ≠ 0 ∧ p.b0 ≠ 0 ∧ p.b15 ≠ 0 := by
  intro p
  have hred : p.S = 0 ∧ p.Rstar = 0 ∧ p.bMinus = 0 := by
    apply (reduced_iff_one_parameter p).mpr
    refine ⟨rfl, ?_, ?_⟩ <;> simp only [p, extraBranchPoint] <;> ring
  have hne : p.b0 ≠ 0 := mul_ne_zero (by norm_num) (Real.exp_pos _).ne'
  refine ⟨hred, ?_, mul_ne_zero (by norm_num) (Real.exp_pos _).ne', hne, hne⟩
  have hd : HasDerivAt (fun s => (extraBranchPoint g (Sigma s)).lam)
      ((15 / 16 : ℝ) * (Real.exp (2 * Sigma t) * (2 * Sigma'))) t :=
    (hSigma.const_mul (2 : ℝ)).exp.const_mul (15 / 16 : ℝ)
  convert hd using 1
  simp only [p, CoupledResidualPoint.bPlus, CoupledResidualPoint.bMinus, extraBranchPoint]
  ring

/-- At Σ = 0, contract the assigned matrices with the same normalized vector for
the energy and for the S term in the pair reading. -/
theorem extra_branch_15_16_unit_readings (g : Matrix (Fin 4) (Fin 4) ℝ)
    (u : Fin 4 → ℝ) (hu : dotProduct u (g.mulVec u) = 1) :
    let p := extraBranchPoint g 0
    dotProduct u (p.E.mulVec u) = 15 / 16 ∧
    causalPairReading (dotProduct u (p.S.mulVec u)) p.lam = -(105 / 16 : ℝ) := by
  intro p
  have hS : p.S = 0 := sub_self _
  rw [hS]
  norm_num [p, extraBranchPoint, Matrix.smul_mulVec, dotProduct_smul, smul_eq_mul, hu,
    causalPairReading]

/-- In Book 08 §08.52 the sum of the scalar fields is −log t and the difference
is constant. Only the positive time profile is used, with no extension through t = 0. -/
theorem extra_branch_15_16_log_profile (g : Matrix (Fin 4) (Fin 4) ℝ)
    (t : ℝ) (ht : 0 < t) :
    let p := extraBranchPoint g (-Real.log t)
    (p.S = 0 ∧ p.Rstar = 0 ∧ p.bMinus = 0) ∧
    HasDerivAt (fun s => (extraBranchPoint g (-Real.log s)).lam)
      (-(3 / 2 : ℝ) * p.bPlus * (-(t⁻¹)) - (3 / 2 : ℝ) * p.bMinus * 0) t ∧
    p.lam = 15 / (16 * t ^ 2) ∧ p.b0 = -(5 / (8 * t ^ 2)) ∧ p.b15 = -(5 / (8 * t ^ 2)) := by
  intro p
  have hp := extra_branch_15_16_reduced_bianchi_at g (fun s => -Real.log s) t (-(t⁻¹)) 0
    (Real.hasDerivAt_log ht.ne').neg
  have hexp : Real.exp (2 * -Real.log t) = (t ^ 2)⁻¹ := by
    rw [mul_neg, Real.exp_neg, two_mul, Real.exp_add, Real.exp_log ht, sq]
  refine ⟨hp.1, hp.2.1, ?_, ?_, ?_⟩ <;>
    simp only [p, extraBranchPoint, hexp, div_eq_mul_inv, mul_inv_rev] <;> ring

/-- Scalar formulation for any differentiable Σ on ℝ with a chosen zero. The name
refers to the motivating example. Expansion is not a hypothesis on this curve. -/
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
  have hp (t : ℝ) := extra_branch_15_16_reduced_bianchi_at 0 Sigma t
    (deriv Sigma t) (deriv D t) (hSigma t).hasDerivAt
  have hR : ∀ t, 4 * lam t + 3 * (b0 t + b15 t) = 0 := fun t => (hp t).1.2.1
  have hM : ∀ t, b0 t - b15 t = 0 := fun t => (hp t).1.2.2
  have hB : ∀ t, deriv lam t =
      -(3 / 2 : ℝ) * (b0 t + b15 t) * deriv Sigma t - (3 / 2 : ℝ) * (b0 t - b15 t) * deriv D t :=
    fun t => (hp t).2.1.deriv
  have hlam0 : lam t0 = 15 / 16 := by simp [lam, hSigma0]
  have hb0_0 : b0 t0 = -(5 / 8 : ℝ) := by simp [b0, hSigma0]
  have hb15_0 : b15 t0 = -(5 / 8 : ℝ) := by simp [b15, hSigma0]
  have hpair0 : causalPairReading 0 (lam t0) = -(105 / 16 : ℝ) := by
    unfold causalPairReading; rw [hlam0]; norm_num
  exact ⟨hR, hM, hB, hlam0, hb0_0, hb15_0, hpair0, by rw [hlam0]; norm_num⟩

/-! ## 4. Descent of a zero observable and pointwise bounds -/

/-- Apply the descent interface to an observable assumed zero on the entire cover.
This already gives agreement on fibres. For the stated uniqueness among zero maps
the cover hypothesis is also dispensable. No link to a particular curve is assumed. -/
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

/-- A bound on λ at this point, together with bounds on the reduced residuals,
controls E and the two scalar residuals here. No error propagation is asserted. -/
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
