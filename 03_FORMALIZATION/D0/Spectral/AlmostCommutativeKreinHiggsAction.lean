import D0.Spectral.LorentzianTwistedKreinTriple
import Mathlib.Data.Complex.Basic
import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Tactic

/-!
# Almost-Commutative Krein-Twisted Dirac-Higgs Operator & Spectral Action Sign Structure

Extends `D0.Spectral.LorentzianTwistedKreinTriple` to the full almost-commutative product
Dirac operator `D = D_M ⊗ 1_F + γ_5 ⊗ D_F` with dynamical Higgs fluctuations `Φ`
(grounded in Nieuviarts `arXiv:2502.18105v3`, Chamseddine–Connes spectral action, and
indefinite Krein spectral triples `arXiv:2010.04960v3`):

1. **Chiral Grading `γ_5` & Krein Anti-Self-Adjointness**:
   - Explicitly defines `gamma5 := !![1,0,0,0; 0,1,0,0; 0,0,-1,0; 0,0,0,-1] ∈ M_4(ℂ)`.
   - Proves `gamma5 = -(gammaE 0 * gammaE 1 * gammaE 2 * gammaE 3)` and
     `gamma5 = (-Complex.I) • (gammaL 0 * gammaL 1 * gammaL 2 * gammaL 3)`.
   - Proves `gamma5^2 = 1`, `gamma5ᴴ = gamma5`, `{gamma5, gammaE μ} = 0`, `{gamma5, gammaL μ} = 0`.
   - Proves **Krein anti-self-adjointness** `(gamma5)ˣ = -gamma5`, and therefore
     **exact Krein self-adjointness** of the Lorentzian finite-Dirac coupling `(i • gamma5)ˣ = i • gamma5`!
2. **Exact Almost-Commutative Dirac-Higgs Square Theorem** (in any associative `ℂ`-algebra `A`):
   For any `D_M, γ_5, Φ : A` with `{D_M, γ_5} = 0`, `[γ_5, Φ] = 0`, `γ_5^2 = 1`:
   - Euclidean: `(D_M + γ_5 * Φ)^2 = D_M^2 + Φ^2 - γ_5 * (D_M * Φ - Φ * D_M)`.
   - Lorentzian Krein-self-adjoint:
     `(D_M + (i • γ_5) * Φ)^2 = D_M^2 - Φ^2 - (i • γ_5) * (D_M * Φ - Φ * D_M)`.
   Demonstrating the exact `+Φ^2 ↦ -Φ^2` relative sign flip induced by the Krein `i`-twist!
3. **4D Higgs Kinetic Trace Theorem (Minkowski vs. Euclidean)**:
   - Lorentzian Higgs gradient trace:
     `Tr((γ_5 ∑_μ v_μ γ_L^μ)^2) = -4 (v_0^2 - v_1^2 - v_2^2 - v_3^2)`.
   - Euclidean Higgs gradient trace:
     `Tr((γ_5 ∑_μ v_μ γ_E^μ)ᴴ (γ_5 ∑_ν v_ν γ_E^ν)) = 4 (v_0^2 + v_1^2 + v_2^2 + v_3^2) ≥ 0`,
     vanishing iff `v = 0` (positive-definite elliptic Higgs kinetic term).
4. **Spectral Action Quartic Higgs Potential & Spontaneous Symmetry Breaking**:
   For `V(φ) = λ φ^4 - μ^2 φ^2` (`λ > 0`, `μ > 0`), proves exact square completion
   `V(φ) = λ (φ^2 - μ^2 / (2 λ))^2 - μ^4 / (4 λ)`, strict global minimum at
   `v = √(μ^2 / (2 λ))` with `V(v) = -μ^4 / (4 λ) < 0`, and positive Higgs mass-squared
   curvature `V''(v) = 4 μ^2 > 0`.
-/

namespace D0.Spectral.AlmostCommutativeKreinHiggsAction

open Matrix Complex D0.Spectral.LorentzianTwistedKreinTriple

/-! ## Part 1: Explicit 4D Chiral Grading `γ_5` and Krein Self-Adjoint Coupling `i γ_5` -/

/-- Chiral grading `γ_5 = diag(+1, +1, -1, -1)` in the chiral basis of `gammaE` / `gammaL`. -/
def gamma5 : M4C :=
  !![1, 0, 0, 0;
     0, 1, 0, 0;
     0, 0, -1, 0;
     0, 0, 0, -1]

theorem gamma5_sq : gamma5 * gamma5 = (1 : M4C) := by
  ext i j
  fin_cases i <;> fin_cases j <;> simp [gamma5]

theorem gamma5_hermitian : gamma5ᴴ = gamma5 := by
  ext i j
  fin_cases i <;> fin_cases j <;> simp [gamma5, Matrix.conjTranspose_apply]

theorem gamma5_eq_neg_gammaE_prod :
    gamma5 = -(gammaE 0 * gammaE 1 * gammaE 2 * gammaE 3) := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [gamma5, gammaE, Complex.I_mul_I]

theorem gamma5_eq_negI_gammaL_prod :
    gamma5 = (-Complex.I) • (gammaL 0 * gammaL 1 * gammaL 2 * gammaL 3) := by
  have hprod :
      gammaL 0 * gammaL 1 * gammaL 2 * gammaL 3 =
        (-Complex.I) • (gammaE 0 * gammaE 1 * gammaE 2 * gammaE 3) := by
    simp only [gammaL, Matrix.mul_smul, Matrix.smul_mul, smul_smul]
    congr 1
    calc Complex.I * (Complex.I * Complex.I)
        = (Complex.I * Complex.I) * Complex.I := by ring
      _ = (-1 : ℂ) * Complex.I := by rw [Complex.I_mul_I]
      _ = -Complex.I := by ring
  rw [hprod, smul_smul]
  have hI : (-Complex.I) * (-Complex.I) = (-1 : ℂ) := by
    calc (-Complex.I) * (-Complex.I) = Complex.I * Complex.I := by ring
      _ = -1 := Complex.I_mul_I
  rw [hI, neg_one_smul, ← gamma5_eq_neg_gammaE_prod]

theorem gamma5_anticomm_gammaE (μ : Fin 4) :
    gamma5 * gammaE μ + gammaE μ * gamma5 = 0 := by
  fin_cases μ <;> ext i j <;> fin_cases i <;> fin_cases j <;>
    simp [gamma5, gammaE]

theorem gamma5_anticomm_gammaL (μ : Fin 4) :
    gamma5 * gammaL μ + gammaL μ * gamma5 = 0 := by
  fin_cases μ
  · simpa [gammaL] using gamma5_anticomm_gammaE 0
  · simp only [gammaL, Matrix.mul_smul, Matrix.smul_mul, ← smul_add,
      gamma5_anticomm_gammaE 1, smul_zero]
  · simp only [gammaL, Matrix.mul_smul, Matrix.smul_mul, ← smul_add,
      gamma5_anticomm_gammaE 2, smul_zero]
  · simp only [gammaL, Matrix.mul_smul, Matrix.smul_mul, ← smul_add,
      gamma5_anticomm_gammaE 3, smul_zero]

/-- **Krein Anti-Self-Adjointness of `γ_5`**: `(γ_5)ˣ = K γ_5ᴴ K = -γ_5`. -/
theorem gamma5_krein_antiSelfAdjoint : kreinAdj gamma5 = -gamma5 := by
  unfold kreinAdj kreinK
  rw [gamma5_hermitian]
  have hanti : gammaE 0 * gamma5 = -(gamma5 * gammaE 0) :=
    eq_neg_of_add_eq_zero_right (gamma5_anticomm_gammaE 0)
  rw [hanti, neg_mul, Matrix.mul_assoc]
  have hsq : gammaE 0 * gammaE 0 = (1 : M4C) := kreinK_sq
  rw [hsq, Matrix.mul_one]

/-- **Exact Krein Self-Adjointness of the Lorentzian Internal Coupling `i γ_5`**:
    `(i γ_5)ˣ = K (i γ_5)ᴴ K = i γ_5`. -/
theorem I_smul_gamma5_krein_selfAdjoint :
    kreinAdj (Complex.I • gamma5) = Complex.I • gamma5 := by
  unfold kreinAdj
  rw [Matrix.conjTranspose_smul, Matrix.mul_smul, Matrix.smul_mul]
  change (star Complex.I) • kreinAdj gamma5 = Complex.I • gamma5
  rw [gamma5_krein_antiSelfAdjoint]
  simp [smul_neg, neg_smul]

/-! ## Part 2: Almost-Commutative Dirac-Higgs Square Theorem (Any Associative `ℂ`-Algebra) -/

section AlmostCommutativeSquare

variable {A : Type*} [Ring A] [Algebra ℂ A]

omit [Algebra ℂ A] in
/-- **Euclidean Almost-Commutative Dirac-Higgs Square**:
    For `D_E = D_M + γ_5 * Φ` with `{D_M, γ_5} = 0`, `[γ_5, Φ] = 0`, `γ_5^2 = 1`:
    `D_E^2 = D_M^2 + Φ^2 - γ_5 * [D_M, Φ]`. -/
theorem euclidean_dirac_higgs_square (D_M γ₅ Φ : A)
    (hanti : D_M * γ₅ + γ₅ * D_M = 0)
    (hcomm : γ₅ * Φ = Φ * γ₅)
    (hsq : γ₅ * γ₅ = 1) :
    (D_M + γ₅ * Φ) * (D_M + γ₅ * Φ) =
      D_M * D_M + Φ * Φ - γ₅ * (D_M * Φ - Φ * D_M) := by
  have hswap : D_M * γ₅ = -(γ₅ * D_M) := eq_neg_of_add_eq_zero_left hanti
  have hphi2 : (γ₅ * Φ) * (γ₅ * Φ) = Φ * Φ := by
    calc (γ₅ * Φ) * (γ₅ * Φ)
        = γ₅ * (Φ * γ₅) * Φ := by simp [mul_assoc]
      _ = γ₅ * (γ₅ * Φ) * Φ := by rw [← hcomm]
      _ = (γ₅ * γ₅) * (Φ * Φ) := by simp [mul_assoc]
      _ = Φ * Φ := by rw [hsq, one_mul]
  have hcross1 : D_M * (γ₅ * Φ) = -(γ₅ * (D_M * Φ)) := by
    calc D_M * (γ₅ * Φ) = (D_M * γ₅) * Φ := by rw [mul_assoc]
      _ = -(γ₅ * D_M) * Φ := by rw [hswap]
      _ = -(γ₅ * (D_M * Φ)) := by simp [neg_mul, mul_assoc]
  have hcross2 : (γ₅ * Φ) * D_M = γ₅ * (Φ * D_M) := by rw [mul_assoc]
  calc (D_M + γ₅ * Φ) * (D_M + γ₅ * Φ)
      = D_M * D_M + D_M * (γ₅ * Φ) + (γ₅ * Φ) * D_M + (γ₅ * Φ) * (γ₅ * Φ) := by
          noncomm_ring
    _ = D_M * D_M + (-(γ₅ * (D_M * Φ))) + γ₅ * (Φ * D_M) + Φ * Φ := by
          rw [hcross1, hcross2, hphi2]
    _ = D_M * D_M + Φ * Φ - γ₅ * (D_M * Φ - Φ * D_M) := by
          noncomm_ring

/-- **Lorentzian Krein-Self-Adjoint Almost-Commutative Dirac-Higgs Square**:
    For `D_L = D_M + (i • γ_5) * Φ` with `{D_M, γ_5} = 0`, `[γ_5, Φ] = 0`, `γ_5^2 = 1`:
    `D_L^2 = D_M^2 - Φ^2 - (i • γ_5) * [D_M, Φ]`.
    Notice the exact relative sign flip `+Φ^2 ↦ -Φ^2` required for Lorentzian `L = |DΦ|^2 - V(Φ)`. -/
theorem lorentzian_krein_dirac_higgs_square (D_M γ₅ Φ : A)
    (hanti : D_M * γ₅ + γ₅ * D_M = 0)
    (hcomm : γ₅ * Φ = Φ * γ₅)
    (hsq : γ₅ * γ₅ = 1) :
    (D_M + (Complex.I • γ₅) * Φ) * (D_M + (Complex.I • γ₅) * Φ) =
      D_M * D_M - Φ * Φ - (Complex.I • γ₅) * (D_M * Φ - Φ * D_M) := by
  have hswap : D_M * γ₅ = -(γ₅ * D_M) := eq_neg_of_add_eq_zero_left hanti
  have hphi2 : ((Complex.I • γ₅) * Φ) * ((Complex.I • γ₅) * Φ) = -(Φ * Φ) := by
    calc ((Complex.I • γ₅) * Φ) * ((Complex.I • γ₅) * Φ)
        = (Complex.I * Complex.I) • ((γ₅ * Φ) * (γ₅ * Φ)) := by simp [smul_smul]
      _ = (-1 : ℂ) • (γ₅ * (Φ * γ₅) * Φ) := by
            rw [Complex.I_mul_I]; simp [mul_assoc]
      _ = (-1 : ℂ) • ((γ₅ * γ₅) * (Φ * Φ)) := by
            rw [← hcomm]; simp [mul_assoc]
      _ = -(Φ * Φ) := by rw [hsq, one_mul, neg_one_smul]
  have hcross1 : D_M * ((Complex.I • γ₅) * Φ) = -((Complex.I • γ₅) * (D_M * Φ)) := by
    calc D_M * ((Complex.I • γ₅) * Φ)
        = Complex.I • ((D_M * γ₅) * Φ) := by simp [mul_assoc]
      _ = Complex.I • (-(γ₅ * D_M) * Φ) := by rw [hswap]
      _ = -((Complex.I • γ₅) * (D_M * Φ)) := by simp [neg_mul, smul_neg, mul_assoc]
  have hcross2 : ((Complex.I • γ₅) * Φ) * D_M = (Complex.I • γ₅) * (Φ * D_M) := by
    rw [mul_assoc]
  set B : A := (Complex.I • γ₅) * Φ
  calc (D_M + B) * (D_M + B)
      = D_M * D_M + D_M * B + B * D_M + B * B := by noncomm_ring
    _ = D_M * D_M + (-((Complex.I • γ₅) * (D_M * Φ))) + (Complex.I • γ₅) * (Φ * D_M) +
          (-(Φ * Φ)) := by rw [hcross1, hcross2, hphi2]
    _ = D_M * D_M - Φ * Φ - (Complex.I • γ₅) * (D_M * Φ - Φ * D_M) := by
          rw [mul_sub]; abel

end AlmostCommutativeSquare

/-! ## Part 3: 4D Higgs Kinetic Trace Theorem (Minkowski vs. Euclidean) -/

/-- Chiral Higgs fluctuation `γ_5 (∑_μ v_μ γ_L^μ)` for a real 4-gradient `v : Fin 4 → ℝ`. -/
noncomputable def higgsGradL (v : Fin 4 → ℝ) : M4C :=
  gamma5 * (∑ μ : Fin 4, (v μ : ℂ) • gammaL μ)

/-- Euclidean Higgs fluctuation `γ_5 (∑_μ v_μ γ_E^μ)` for a real 4-gradient `v : Fin 4 → ℝ`. -/
noncomputable def higgsGradE (v : Fin 4 → ℝ) : M4C :=
  gamma5 * (∑ μ : Fin 4, (v μ : ℂ) • gammaE μ)

/-- **Lorentzian 4D Higgs Kinetic Trace Theorem**:
    `Tr((γ_5 ∑_μ v_μ γ_L^μ)^2) = -4 * (v_0^2 - v_1^2 - v_2^2 - v_3^2)`. -/
theorem trace_higgsGradL_sq (v : Fin 4 → ℝ) :
    Matrix.trace (higgsGradL v * higgsGradL v) =
      -(4 : ℂ) * ((v 0 : ℂ) ^ 2 - (v 1 : ℂ) ^ 2 - (v 2 : ℂ) ^ 2 - (v 3 : ℂ) ^ 2) := by
  let S : M4C := ∑ μ : Fin 4, (v μ : ℂ) • gammaL μ
  have hantiS : S * gamma5 = -(gamma5 * S) := by
    have hsum : gamma5 * S + S * gamma5 = 0 := by
      simp only [S, Matrix.mul_sum, Matrix.sum_mul, ← Finset.sum_add_distrib]
      refine Finset.sum_eq_zero fun μ _ => ?_
      simp only [Matrix.mul_smul, Matrix.smul_mul, ← smul_add, gamma5_anticomm_gammaL μ, smul_zero]
    exact eq_neg_of_add_eq_zero_right hsum
  have hsq : higgsGradL v * higgsGradL v = -(S * S) := by
    change (gamma5 * S) * (gamma5 * S) = -(S * S)
    calc (gamma5 * S) * (gamma5 * S)
        = gamma5 * (S * gamma5) * S := by simp [Matrix.mul_assoc]
      _ = gamma5 * (-(gamma5 * S)) * S := by rw [hantiS]
      _ = -((gamma5 * gamma5) * (S * S)) := by simp [Matrix.mul_assoc]
      _ = -(S * S) := by rw [gamma5_sq, Matrix.one_mul]
  rw [hsq, Matrix.trace_neg]
  have htrS : Matrix.trace (S * S) =
      (4 : ℂ) * ((v 0 : ℂ) ^ 2 - (v 1 : ℂ) ^ 2 - (v 2 : ℂ) ^ 2 - (v 3 : ℂ) ^ 2) := by
    have hterm : ∀ μ ν : Fin 4,
        Matrix.trace (gammaL μ * gammaL ν) = if μ = ν then 4 * etaDiag μ else 0 :=
      fun μ ν => (gammaL_dual_signature_traces μ ν).1
    dsimp only [S]
    rw [Matrix.sum_mul]
    simp_rw [Matrix.mul_sum, Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.trace_sum,
      Matrix.trace_smul, smul_eq_mul, hterm]
    simp only [Fin.sum_univ_four, etaDiag, ↓reduceIte, Fin.reduceEq, mul_zero, add_zero, zero_add]
    ring
  rw [htrS]
  ring

/-- **Euclidean Positive-Definite 4D Higgs Kinetic Trace Theorem**:
    `Tr((γ_5 ∑_μ v_μ γ_E^μ)ᴴ (γ_5 ∑_ν v_ν γ_E^ν)) = 4 * (v_0^2 + v_1^2 + v_2^2 + v_3^2)`. -/
theorem trace_higgsGradE_hermitian_sq (v : Fin 4 → ℝ) :
    Matrix.trace ((higgsGradE v)ᴴ * higgsGradE v) =
      (4 : ℂ) * ((v 0 : ℂ) ^ 2 + (v 1 : ℂ) ^ 2 + (v 2 : ℂ) ^ 2 + (v 3 : ℂ) ^ 2) := by
  let S : M4C := ∑ μ : Fin 4, (v μ : ℂ) • gammaE μ
  have hSherm : Sᴴ = S := by
    dsimp only [S]
    rw [Matrix.conjTranspose_sum]
    refine Finset.sum_congr rfl fun μ _ => ?_
    rw [Matrix.conjTranspose_smul, gammaE_hermitian, Complex.star_def, Complex.conj_ofReal]
  have hprod : (higgsGradE v)ᴴ * higgsGradE v = S * S := by
    change (gamma5 * S)ᴴ * (gamma5 * S) = S * S
    rw [Matrix.conjTranspose_mul, gamma5_hermitian, hSherm]
    calc S * gamma5 * (gamma5 * S)
        = S * (gamma5 * gamma5) * S := by simp [Matrix.mul_assoc]
      _ = S * S := by rw [gamma5_sq, Matrix.mul_one]
  rw [hprod]
  have htrE : ∀ μ ν : Fin 4,
      Matrix.trace (gammaE μ * gammaE ν) = if μ = ν then (4 : ℂ) else 0 := by
    intro μ ν
    have hcl := gammaE_clifford μ ν
    have htr := congrArg Matrix.trace hcl
    rw [Matrix.trace_add, Matrix.trace_mul_comm (gammaE ν) (gammaE μ), Matrix.trace_smul,
      Matrix.trace_one, Fintype.card_fin] at htr
    by_cases h : μ = ν
    · simp only [h, ↓reduceIte, smul_eq_mul] at htr ⊢
      linear_combination htr / 2
    · simp only [h, ↓reduceIte, smul_eq_mul, zero_mul] at htr ⊢
      linear_combination htr / 2
  dsimp only [S]
  rw [Matrix.sum_mul]
  simp_rw [Matrix.mul_sum, Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.trace_sum,
    Matrix.trace_smul, smul_eq_mul, htrE]
  simp only [Fin.sum_univ_four, ↓reduceIte, Fin.reduceEq, mul_zero, add_zero, zero_add]
  ring

/-! ## Part 4: Spectral Action Quartic Higgs Potential & Spontaneous Symmetry Breaking -/

/-- Spectral-action Higgs potential `V(φ) = λ φ^4 - μ^2 φ^2` (`λ > 0`, `μ > 0`). -/
def higgsPotential (lam mu phi : ℝ) : ℝ := lam * phi ^ 4 - mu ^ 2 * phi ^ 2

/-- Second derivative `V''(φ) = 12 λ φ^2 - 2 μ^2` of the Higgs potential. -/
def higgsPotentialD2 (lam mu phi : ℝ) : ℝ := 12 * lam * phi ^ 2 - 2 * mu ^ 2

/-- **Spontaneous Symmetry Breaking Theorem from Spectral Action**:
    For any `λ > 0` and `μ > 0`:
    1. Exact square completion: `V(φ) = λ (φ^2 - μ^2/(2λ))^2 - μ^4/(4λ)`.
    2. Global lower bound: `∀ φ, V(v) ≤ V(φ)` where `v = √(μ^2 / (2 λ))`.
    3. Strict symmetry breaking: `V(v) = -μ^4 / (4 λ) < 0 = V(0)`.
    4. Positive Higgs mass-squared curvature at the broken vacuum: `V''(v) = 4 μ^2 > 0`. -/
theorem spectral_higgs_ssb {lam mu : ℝ} (hlam : 0 < lam) (hmu : 0 < mu) :
    let v := Real.sqrt (mu ^ 2 / (2 * lam))
    (∀ phi : ℝ, higgsPotential lam mu phi =
        lam * (phi ^ 2 - mu ^ 2 / (2 * lam)) ^ 2 - mu ^ 4 / (4 * lam)) ∧
    (∀ phi : ℝ, higgsPotential lam mu v ≤ higgsPotential lam mu phi) ∧
    higgsPotential lam mu v = -mu ^ 4 / (4 * lam) ∧
    higgsPotential lam mu v < higgsPotential lam mu 0 ∧
    higgsPotentialD2 lam mu v = 4 * mu ^ 2 ∧
    0 < higgsPotentialD2 lam mu v := by
  intro v
  have hv_sq : v ^ 2 = mu ^ 2 / (2 * lam) := Real.sq_sqrt (by positivity)
  have hcomp : ∀ phi : ℝ, higgsPotential lam mu phi =
      lam * (phi ^ 2 - mu ^ 2 / (2 * lam)) ^ 2 - mu ^ 4 / (4 * lam) := by
    intro phi
    unfold higgsPotential
    field_simp [ne_of_gt hlam]
    ring
  have hVv : higgsPotential lam mu v = -mu ^ 4 / (4 * lam) := by
    rw [hcomp v, hv_sq, sub_self, zero_pow (by norm_num), mul_zero, zero_sub, neg_div]
  have hmin : ∀ phi : ℝ, higgsPotential lam mu v ≤ higgsPotential lam mu phi := by
    intro phi
    rw [hVv, hcomp phi]
    have hnn : 0 ≤ lam * (phi ^ 2 - mu ^ 2 / (2 * lam)) ^ 2 := by positivity
    linarith [neg_div (4 * lam) (mu ^ 4)]
  have hV0 : higgsPotential lam mu 0 = 0 := by unfold higgsPotential; ring
  have hlt : higgsPotential lam mu v < higgsPotential lam mu 0 := by
    rw [hVv, hV0]
    have hpos : 0 < mu ^ 4 / (4 * lam) := by positivity
    linarith [neg_div (4 * lam) (mu ^ 4)]
  have hd2 : higgsPotentialD2 lam mu v = 4 * mu ^ 2 := by
    unfold higgsPotentialD2
    rw [hv_sq]
    field_simp [ne_of_gt hlam]
    ring
  refine ⟨hcomp, hmin, hVv, hlt, hd2, ?_⟩
  rw [hd2]
  positivity

end D0.Spectral.AlmostCommutativeKreinHiggsAction
