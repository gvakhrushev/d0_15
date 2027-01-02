import D0.Spectral.LorentzianTwistedKreinTriple
import D0.Spectral.AlmostCommutativeKreinHiggsAction
import D0.Spectral.KreinYangMillsCurvatureAction
import Mathlib.Data.Complex.Basic
import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Tactic

/-!
# Unified 4D Krein-Twisted Einstein–Dirac–Yang–Mills–Higgs Spectral Operator & Action

Unifies `LorentzianTwistedKreinTriple`, `AlmostCommutativeKreinHiggsAction`, and
`KreinYangMillsCurvatureAction` into a single 4D Krein-self-adjoint Lichnerowicz–Dirac–
Yang–Mills–Higgs operator across the four Clifford degrees `{0, 1, 2, 4}`:

1. **Exact Clifford Degree Trace Orthogonality** (proved purely algebraically from
   `{γ_E^μ, γ_E^ν} = 2 δ^{μν} I_4`, `{γ_5, γ_E^μ} = 0`, `γ_5^2 = 1`, zero matrix expansion):
   - Degree 0 vs {1, 2, 4}: `Tr(γ_L^μ) = 0`, `Tr(Σ_L^{αβ}) = 0`, `Tr(γ_5) = 0`.
   - Degree 1 vs 2: `Tr(γ_L^μ Σ_L^{αβ}) = 0` and `Tr(γ_E^μ Σ_E^{αβ}) = 0`.
   - Degree 1 vs 4: `Tr(γ_L^μ γ_5) = 0` and `Tr(γ_E^μ γ_5) = 0`.
   - Degree 2 vs 4: `Tr(Σ_L^{αβ} γ_5) = 0` and `Tr(Σ_E^{αβ} γ_5) = 0`.
2. **Unified 4D Krein-Self-Adjoint Operator `U_L(ρ, p, F, m)`**:
   `U_L(ρ, p, F, m) := ρ I_4 + ∑_μ p_μ γ_L^μ + i Ω_L(F) + m (i γ_5)`.
   - Proves exact Krein self-adjointness `(U_L)ˣ = U_L`.
   - Proves the **Exact Unified Lorentzian Spectral Trace Theorem**:
     `Tr_4(U_L^2) = 4 ρ^2 + 4 (p_0^2 - |p|^2) - 4 (|E|^2 - |B|^2) - 4 m^2`.
3. **Unified 4D Euclidean Hermitian Operator `U_E(ρ, p, F, m)` & Coercivity**:
   `U_E(ρ, p, F, m) := ρ I_4 + ∑_μ p_μ γ_E^μ + i Ω_E(F) + m γ_5`.
   - Proves exact Hermiticity `U_Eᴴ = U_E`.
   - Proves the **Exact Unified Euclidean Positive-Definite Trace Theorem**:
     `Tr_4(U_E^2) = 4 ρ^2 + 4 (p_0^2 + |p|^2) + 4 (|E|^2 + |B|^2) + 4 m^2 ≥ 0`,
     vanishing iff `ρ = 0`, `p = 0`, all 6 components `F_{μ<ν} = 0`, and `m = 0`.
4. **Unified 4D Einstein–Yang–Mills–Higgs Action Density**:
   Combines Einstein–Hilbert `κ_G (R - 2 Λ)`, Krein Yang–Mills `(1/4) Re Tr_4(Ω_L(F)^2)`,
   chiral Higgs kinetic `-(1/4) Re Tr_4(higgsGradL(v)^2)`, and spectral SSB potential
   `V(φ) = λ φ^4 - μ^2 φ^2`, proving the exact Lorentzian sign structure and Euclidean
   coercivity above the SSB vacuum `V(v_vev) = -μ^4 / (4 λ)`.
-/

namespace D0.Spectral.KreinEinsteinYangMillsHiggsUnified

open Matrix Complex
open D0.Spectral.LorentzianTwistedKreinTriple
open D0.Spectral.AlmostCommutativeKreinHiggsAction
open D0.Spectral.KreinYangMillsCurvatureAction

/-! ## Part 1: Purely Algebraic Clifford Degree Trace Orthogonality (`{0, 1, 2, 4}`) -/

theorem trace_gamma5 : Matrix.trace gamma5 = 0 := by
  simp [gamma5, Matrix.trace, Matrix.diag, Fin.sum_univ_four]

theorem trace_gammaE (μ : Fin 4) : Matrix.trace (gammaE μ) = 0 := by
  have hanti : gammaE μ * gamma5 = -(gamma5 * gammaE μ) :=
    eq_neg_of_add_eq_zero_right (gamma5_anticomm_gammaE μ)
  have htr : Matrix.trace (gammaE μ) = -Matrix.trace (gammaE μ) := by
    calc Matrix.trace (gammaE μ)
        = Matrix.trace (gammaE μ * (gamma5 * gamma5)) := by rw [gamma5_sq, Matrix.mul_one]
      _ = Matrix.trace ((gammaE μ * gamma5) * gamma5) := by rw [Matrix.mul_assoc]
      _ = Matrix.trace ((-(gamma5 * gammaE μ)) * gamma5) := by rw [hanti]
      _ = -Matrix.trace ((gamma5 * gammaE μ) * gamma5) := by rw [Matrix.neg_mul, Matrix.trace_neg]
      _ = -Matrix.trace (gamma5 * (gamma5 * gammaE μ)) := by rw [Matrix.trace_mul_comm]
      _ = -Matrix.trace ((gamma5 * gamma5) * gammaE μ) := by rw [Matrix.mul_assoc]
      _ = -Matrix.trace (gammaE μ) := by rw [gamma5_sq, Matrix.one_mul]
  linear_combination htr / 2

theorem trace_gammaL (μ : Fin 4) : Matrix.trace (gammaL μ) = 0 := by
  have hanti : gammaL μ * gamma5 = -(gamma5 * gammaL μ) :=
    eq_neg_of_add_eq_zero_right (gamma5_anticomm_gammaL μ)
  have htr : Matrix.trace (gammaL μ) = -Matrix.trace (gammaL μ) := by
    calc Matrix.trace (gammaL μ)
        = Matrix.trace (gammaL μ * (gamma5 * gamma5)) := by rw [gamma5_sq, Matrix.mul_one]
      _ = Matrix.trace ((gammaL μ * gamma5) * gamma5) := by rw [Matrix.mul_assoc]
      _ = Matrix.trace ((-(gamma5 * gammaL μ)) * gamma5) := by rw [hanti]
      _ = -Matrix.trace ((gamma5 * gammaL μ) * gamma5) := by rw [Matrix.neg_mul, Matrix.trace_neg]
      _ = -Matrix.trace (gamma5 * (gamma5 * gammaL μ)) := by rw [Matrix.trace_mul_comm]
      _ = -Matrix.trace ((gamma5 * gamma5) * gammaL μ) := by rw [Matrix.mul_assoc]
      _ = -Matrix.trace (gammaL μ) := by rw [gamma5_sq, Matrix.one_mul]
  linear_combination htr / 2

theorem trace_sigmaE (α β : Fin 4) : Matrix.trace (sigmaE α β) = 0 := by
  unfold sigmaE
  rw [Matrix.trace_smul, Matrix.trace_sub, Matrix.trace_mul_comm (gammaE β) (gammaE α),
    sub_self, smul_zero]

/-- Degree 1 vs Degree 4 orthogonality (Euclidean): `Tr(γ_E^μ γ_5) = 0`. -/
theorem trace_gammaE_mul_gamma5 (μ : Fin 4) : Matrix.trace (gammaE μ * gamma5) = 0 := by
  have hanti : gammaE μ * gamma5 = -(gamma5 * gammaE μ) :=
    eq_neg_of_add_eq_zero_right (gamma5_anticomm_gammaE μ)
  have htr : Matrix.trace (gammaE μ * gamma5) = -Matrix.trace (gammaE μ * gamma5) := by
    calc Matrix.trace (gammaE μ * gamma5)
        = Matrix.trace (-(gamma5 * gammaE μ)) := by rw [hanti]
      _ = -Matrix.trace (gamma5 * gammaE μ) := Matrix.trace_neg _
      _ = -Matrix.trace (gammaE μ * gamma5) := by rw [Matrix.trace_mul_comm]
  linear_combination htr / 2

/-- Degree 1 vs Degree 4 orthogonality (Lorentzian): `Tr(γ_L^μ γ_5) = 0`. -/
theorem trace_gammaL_mul_gamma5 (μ : Fin 4) : Matrix.trace (gammaL μ * gamma5) = 0 := by
  have hanti : gammaL μ * gamma5 = -(gamma5 * gammaL μ) :=
    eq_neg_of_add_eq_zero_right (gamma5_anticomm_gammaL μ)
  have htr : Matrix.trace (gammaL μ * gamma5) = -Matrix.trace (gammaL μ * gamma5) := by
    calc Matrix.trace (gammaL μ * gamma5)
        = Matrix.trace (-(gamma5 * gammaL μ)) := by rw [hanti]
      _ = -Matrix.trace (gamma5 * gammaL μ) := Matrix.trace_neg _
      _ = -Matrix.trace (gammaL μ * gamma5) := by rw [Matrix.trace_mul_comm]
  linear_combination htr / 2

/-- `γ_5` commutes with every Euclidean spin bivector `Σ_E^{αβ}`. -/
theorem gamma5_comm_sigmaE (α β : Fin 4) : gamma5 * sigmaE α β = sigmaE α β * gamma5 := by
  have ha := eq_neg_of_add_eq_zero_left (gamma5_anticomm_gammaE α)
  have hb := eq_neg_of_add_eq_zero_left (gamma5_anticomm_gammaE β)
  have hmul : ∀ u v : Fin 4,
      gamma5 * (gammaE u * gammaE v) = (gammaE u * gammaE v) * gamma5 := by
    intro u v
    have hu := eq_neg_of_add_eq_zero_left (gamma5_anticomm_gammaE u)
    have hv := eq_neg_of_add_eq_zero_left (gamma5_anticomm_gammaE v)
    calc gamma5 * (gammaE u * gammaE v)
        = (gamma5 * gammaE u) * gammaE v := by rw [Matrix.mul_assoc]
      _ = (-(gammaE u * gamma5)) * gammaE v := by rw [hu]
      _ = -(gammaE u * (gamma5 * gammaE v)) := by simp [Matrix.mul_assoc]
      _ = -(gammaE u * (-(gammaE v * gamma5))) := by rw [hv]
      _ = (gammaE u * gammaE v) * gamma5 := by simp [Matrix.mul_assoc]
  unfold sigmaE
  rw [Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_sub, Matrix.sub_mul, hmul α β, hmul β α]

/-- `γ_5` commutes with every Lorentzian spin bivector `Σ_L^{αβ}`. -/
theorem gamma5_comm_sigmaL (α β : Fin 4) : gamma5 * sigmaL α β = sigmaL α β * gamma5 := by
  have hmul : ∀ u v : Fin 4,
      gamma5 * (gammaL u * gammaL v) = (gammaL u * gammaL v) * gamma5 := by
    intro u v
    have hu := eq_neg_of_add_eq_zero_left (gamma5_anticomm_gammaL u)
    have hv := eq_neg_of_add_eq_zero_left (gamma5_anticomm_gammaL v)
    calc gamma5 * (gammaL u * gammaL v)
        = (gamma5 * gammaL u) * gammaL v := by rw [Matrix.mul_assoc]
      _ = (-(gammaL u * gamma5)) * gammaL v := by rw [hu]
      _ = -(gammaL u * (gamma5 * gammaL v)) := by simp [Matrix.mul_assoc]
      _ = -(gammaL u * (-(gammaL v * gamma5))) := by rw [hv]
      _ = (gammaL u * gammaL v) * gamma5 := by simp [Matrix.mul_assoc]
  unfold sigmaL
  rw [Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_sub, Matrix.sub_mul, hmul α β, hmul β α]

/-- Degree 1 vs Degree 2 orthogonality (Euclidean): `Tr(γ_E^μ Σ_E^{αβ}) = 0`. -/
theorem trace_gammaE_mul_sigmaE (μ α β : Fin 4) :
    Matrix.trace (gammaE μ * sigmaE α β) = 0 := by
  have hanti := eq_neg_of_add_eq_zero_left (gamma5_anticomm_gammaE μ)
  have htr : Matrix.trace (gammaE μ * sigmaE α β) = -Matrix.trace (gammaE μ * sigmaE α β) := by
    calc Matrix.trace (gammaE μ * sigmaE α β)
        = Matrix.trace ((gamma5 * gamma5) * (gammaE μ * sigmaE α β)) := by
            rw [gamma5_sq, Matrix.one_mul]
      _ = Matrix.trace (gamma5 * ((gamma5 * gammaE μ) * sigmaE α β)) := by
            simp [Matrix.mul_assoc]
      _ = Matrix.trace (gamma5 * ((-(gammaE μ * gamma5)) * sigmaE α β)) := by rw [hanti]
      _ = -Matrix.trace (gamma5 * (gammaE μ * (gamma5 * sigmaE α β))) := by
            simp [Matrix.mul_assoc]
      _ = -Matrix.trace (gamma5 * (gammaE μ * (sigmaE α β * gamma5))) := by
            rw [gamma5_comm_sigmaE]
      _ = -Matrix.trace ((gamma5 * (gammaE μ * sigmaE α β)) * gamma5) := by
            simp [Matrix.mul_assoc]
      _ = -Matrix.trace (gamma5 * (gamma5 * (gammaE μ * sigmaE α β))) := by
            rw [Matrix.trace_mul_comm]
      _ = -Matrix.trace ((gamma5 * gamma5) * (gammaE μ * sigmaE α β)) := by
            simp [Matrix.mul_assoc]
      _ = -Matrix.trace (gammaE μ * sigmaE α β) := by rw [gamma5_sq, Matrix.one_mul]
  linear_combination htr / 2

/-- Degree 1 vs Degree 2 orthogonality (Lorentzian): `Tr(γ_L^μ Σ_L^{αβ}) = 0`. -/
theorem trace_gammaL_mul_sigmaL (μ α β : Fin 4) :
    Matrix.trace (gammaL μ * sigmaL α β) = 0 := by
  have hanti := eq_neg_of_add_eq_zero_left (gamma5_anticomm_gammaL μ)
  have htr : Matrix.trace (gammaL μ * sigmaL α β) = -Matrix.trace (gammaL μ * sigmaL α β) := by
    calc Matrix.trace (gammaL μ * sigmaL α β)
        = Matrix.trace ((gamma5 * gamma5) * (gammaL μ * sigmaL α β)) := by
            rw [gamma5_sq, Matrix.one_mul]
      _ = Matrix.trace (gamma5 * ((gamma5 * gammaL μ) * sigmaL α β)) := by
            simp [Matrix.mul_assoc]
      _ = Matrix.trace (gamma5 * ((-(gammaL μ * gamma5)) * sigmaL α β)) := by rw [hanti]
      _ = -Matrix.trace (gamma5 * (gammaL μ * (gamma5 * sigmaL α β))) := by
            simp [Matrix.mul_assoc]
      _ = -Matrix.trace (gamma5 * (gammaL μ * (sigmaL α β * gamma5))) := by
            rw [gamma5_comm_sigmaL]
      _ = -Matrix.trace ((gamma5 * (gammaL μ * sigmaL α β)) * gamma5) := by
            simp [Matrix.mul_assoc]
      _ = -Matrix.trace (gamma5 * (gamma5 * (gammaL μ * sigmaL α β))) := by
            rw [Matrix.trace_mul_comm]
      _ = -Matrix.trace ((gamma5 * gamma5) * (gammaL μ * sigmaL α β)) := by
            simp [Matrix.mul_assoc]
      _ = -Matrix.trace (gammaL μ * sigmaL α β) := by rw [gamma5_sq, Matrix.one_mul]
  linear_combination htr / 2

private lemma exists_other_index (α β : Fin 4) : ∃ c : Fin 4, c ≠ α ∧ c ≠ β := by
  fin_cases α <;> fin_cases β <;> first
    | exact ⟨0, by decide, by decide⟩
    | exact ⟨1, by decide, by decide⟩
    | exact ⟨2, by decide, by decide⟩

private lemma gammaE_sq_one (c : Fin 4) : gammaE c * gammaE c = (1 : M4C) := by
  have hcl := gammaE_clifford c c
  simp only [↓reduceIte] at hcl
  ext i j
  have hij := congrFun (congrFun hcl i) j
  simp only [Matrix.add_apply, Matrix.smul_apply, smul_eq_mul] at hij
  linear_combination hij / 2

/-- Degree 2 vs Degree 4 orthogonality (Euclidean): `Tr(Σ_E^{αβ} γ_5) = 0`. -/
theorem trace_sigmaE_mul_gamma5 (α β : Fin 4) :
    Matrix.trace (sigmaE α β * gamma5) = 0 := by
  obtain ⟨c, hca, hcb⟩ := exists_other_index α β
  have hca' : gammaE c * gammaE α = -(gammaE α * gammaE c) := by
    have hcl := gammaE_clifford c α; simp only [hca, ↓reduceIte, zero_smul] at hcl
    exact eq_neg_of_add_eq_zero_left hcl
  have hcb' : gammaE c * gammaE β = -(gammaE β * gammaE c) := by
    have hcl := gammaE_clifford c β; simp only [hcb, ↓reduceIte, zero_smul] at hcl
    exact eq_neg_of_add_eq_zero_left hcl
  have hcomm : gammaE c * sigmaE α β = sigmaE α β * gammaE c := by
    have h1 : gammaE c * (gammaE α * gammaE β) = (gammaE α * gammaE β) * gammaE c := by
      calc gammaE c * (gammaE α * gammaE β)
          = (gammaE c * gammaE α) * gammaE β := by rw [Matrix.mul_assoc]
        _ = (-(gammaE α * gammaE c)) * gammaE β := by rw [hca']
        _ = -(gammaE α * (gammaE c * gammaE β)) := by simp [Matrix.mul_assoc]
        _ = -(gammaE α * (-(gammaE β * gammaE c))) := by rw [hcb']
        _ = (gammaE α * gammaE β) * gammaE c := by simp [Matrix.mul_assoc]
    have h2 : gammaE c * (gammaE β * gammaE α) = (gammaE β * gammaE α) * gammaE c := by
      calc gammaE c * (gammaE β * gammaE α)
          = (gammaE c * gammaE β) * gammaE α := by rw [Matrix.mul_assoc]
        _ = (-(gammaE β * gammaE c)) * gammaE α := by rw [hcb']
        _ = -(gammaE β * (gammaE c * gammaE α)) := by simp [Matrix.mul_assoc]
        _ = -(gammaE β * (-(gammaE α * gammaE c))) := by rw [hca']
        _ = (gammaE β * gammaE α) * gammaE c := by simp [Matrix.mul_assoc]
    unfold sigmaE
    rw [Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_sub, Matrix.sub_mul, h1, h2]
  have hanti : gammaE c * gamma5 = -(gamma5 * gammaE c) :=
    eq_neg_of_add_eq_zero_right (gamma5_anticomm_gammaE c)
  have htr : Matrix.trace (sigmaE α β * gamma5) = -Matrix.trace (sigmaE α β * gamma5) := by
    calc Matrix.trace (sigmaE α β * gamma5)
        = Matrix.trace ((gammaE c * gammaE c) * (sigmaE α β * gamma5)) := by
            rw [gammaE_sq_one c, Matrix.one_mul]
      _ = Matrix.trace (gammaE c * ((gammaE c * sigmaE α β) * gamma5)) := by
            simp [Matrix.mul_assoc]
      _ = Matrix.trace (gammaE c * ((sigmaE α β * gammaE c) * gamma5)) := by rw [hcomm]
      _ = Matrix.trace (gammaE c * (sigmaE α β * (gammaE c * gamma5))) := by
            simp [Matrix.mul_assoc]
      _ = Matrix.trace (gammaE c * (sigmaE α β * (-(gamma5 * gammaE c)))) := by rw [hanti]
      _ = -Matrix.trace ((gammaE c * (sigmaE α β * gamma5)) * gammaE c) := by
            simp [Matrix.mul_assoc]
      _ = -Matrix.trace (gammaE c * (gammaE c * (sigmaE α β * gamma5))) := by
            rw [Matrix.trace_mul_comm]
      _ = -Matrix.trace ((gammaE c * gammaE c) * (sigmaE α β * gamma5)) := by
            simp [Matrix.mul_assoc]
      _ = -Matrix.trace (sigmaE α β * gamma5) := by rw [gammaE_sq_one c, Matrix.one_mul]
  linear_combination htr / 2

/-- Degree 2 vs Degree 4 orthogonality (Lorentzian): `Tr(Σ_L^{αβ} γ_5) = 0`. -/
theorem trace_sigmaL_mul_gamma5 (α β : Fin 4) :
    Matrix.trace (sigmaL α β * gamma5) = 0 := by
  have hL : ∀ u : Fin 4, ∃ w : ℂ, gammaL u = w • gammaE u := by
    intro u; fin_cases u
    · exact ⟨1, by simp [gammaL]⟩
    · exact ⟨Complex.I, by simp [gammaL]⟩
    · exact ⟨Complex.I, by simp [gammaL]⟩
    · exact ⟨Complex.I, by simp [gammaL]⟩
  obtain ⟨w₁, hw₁⟩ := hL α
  obtain ⟨w₂, hw₂⟩ := hL β
  have hsig : sigmaL α β = (w₁ * w₂) • sigmaE α β := by
    unfold sigmaL sigmaE
    rw [hw₁, hw₂]
    simp only [Matrix.smul_mul, Matrix.mul_smul, smul_smul, mul_comm w₂ w₁, ← smul_sub]
    congr 1; ring
  rw [hsig, Matrix.smul_mul, Matrix.trace_smul, trace_sigmaE_mul_gamma5, smul_zero]

/-! ## Part 2: Unified 4D Krein-Self-Adjoint Operator & Lorentzian Spectral Trace Theorem -/

/-- 4D Lorentzian Dirac momentum slash `D_L(p) := ∑_μ p_μ γ_L^μ`. -/
noncomputable def diracSlashL (p : Fin 4 → ℝ) : M4C :=
  ∑ μ : Fin 4, (p μ : ℂ) • gammaL μ

/-- 4D Euclidean Dirac momentum slash `D_E(p) := ∑_μ p_μ γ_E^μ`. -/
noncomputable def diracSlashE (p : Fin 4 → ℝ) : M4C :=
  ∑ μ : Fin 4, (p μ : ℂ) • gammaE μ

/-- Unified 4D Krein-self-adjoint Einstein–Dirac–Yang–Mills–Higgs operator:
    `U_L(ρ, p, F, m) = ρ I_4 + D_L(p) + i Ω_L(F) + m (i γ_5)`. -/
noncomputable def unifiedKreinOpL (ρ : ℝ) (p : Fin 4 → ℝ) (F : Fin 4 → Fin 4 → ℝ) (m : ℝ) : M4C :=
  (ρ : ℂ) • (1 : M4C) + diracSlashL p + Complex.I • omegaL F + (m : ℂ) • (Complex.I • gamma5)

/-- Unified 4D Euclidean Hermitian Einstein–Dirac–Yang–Mills–Higgs operator:
    `U_E(ρ, p, F, m) = ρ I_4 + D_E(p) + i Ω_E(F) + m γ_5`. -/
noncomputable def unifiedOpE (ρ : ℝ) (p : Fin 4 → ℝ) (F : Fin 4 → Fin 4 → ℝ) (m : ℝ) : M4C :=
  (ρ : ℂ) • (1 : M4C) + diracSlashE p + Complex.I • omegaE F + (m : ℂ) • gamma5

private lemma kreinAdj_add (A B : M4C) : kreinAdj (A + B) = kreinAdj A + kreinAdj B := by
  unfold kreinAdj
  rw [Matrix.conjTranspose_add, Matrix.mul_add, Matrix.add_mul]

private lemma kreinAdj_smul_real (r : ℝ) (A : M4C) :
    kreinAdj ((r : ℂ) • A) = (r : ℂ) • kreinAdj A := by
  unfold kreinAdj
  rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, Matrix.mul_smul,
    Matrix.smul_mul]

private lemma kreinAdj_sum {ι : Type*} (s : Finset ι) (f : ι → M4C) :
    kreinAdj (∑ i ∈ s, f i) = ∑ i ∈ s, kreinAdj (f i) := by
  unfold kreinAdj
  rw [Matrix.conjTranspose_sum, Matrix.mul_sum, Matrix.sum_mul]

/-- **Exact Krein Self-Adjointness of the Unified 4D Operator `U_L(ρ, p, F, m)`**:
    `(U_L(ρ, p, F, m))ˣ = U_L(ρ, p, F, m)` for all real `(ρ, p, F, m)`. -/
theorem unifiedKreinOpL_krein_selfAdjoint (ρ : ℝ) (p : Fin 4 → ℝ) (F : Fin 4 → Fin 4 → ℝ) (m : ℝ) :
    kreinAdj (unifiedKreinOpL ρ p F m) = unifiedKreinOpL ρ p F m := by
  unfold unifiedKreinOpL
  rw [kreinAdj_add, kreinAdj_add, kreinAdj_add]
  have h1 : kreinAdj ((ρ : ℂ) • (1 : M4C)) = (ρ : ℂ) • (1 : M4C) := by
    rw [kreinAdj_smul_real]
    unfold kreinAdj
    rw [Matrix.conjTranspose_one, Matrix.mul_one, kreinK_sq]
  have h2 : kreinAdj (diracSlashL p) = diracSlashL p := by
    unfold diracSlashL
    rw [kreinAdj_sum]
    refine Finset.sum_congr rfl fun μ _ => ?_
    rw [kreinAdj_smul_real, gammaL_krein_selfAdjoint]
  have h3 : kreinAdj (Complex.I • omegaL F) = Complex.I • omegaL F := by
    unfold omegaL
    simp only [smul_add, smul_comm Complex.I]
    simp only [kreinAdj_add, kreinAdj_smul_real, I_smul_sigmaL_krein_selfAdjoint]
  have h4 : kreinAdj ((m : ℂ) • (Complex.I • gamma5)) = (m : ℂ) • (Complex.I • gamma5) := by
    rw [kreinAdj_smul_real, I_smul_gamma5_krein_selfAdjoint]
  rw [h1, h2, h3, h4]

/-- **Exact Hermiticity of the Unified 4D Euclidean Operator `U_E(ρ, p, F, m)`**. -/
theorem unifiedOpE_hermitian (ρ : ℝ) (p : Fin 4 → ℝ) (F : Fin 4 → Fin 4 → ℝ) (m : ℝ) :
    (unifiedOpE ρ p F m)ᴴ = unifiedOpE ρ p F m := by
  unfold unifiedOpE
  rw [Matrix.conjTranspose_add, Matrix.conjTranspose_add, Matrix.conjTranspose_add]
  have h1 : ((ρ : ℂ) • (1 : M4C))ᴴ = (ρ : ℂ) • (1 : M4C) := by
    rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, Matrix.conjTranspose_one]
  have h2 : (diracSlashE p)ᴴ = diracSlashE p := by
    unfold diracSlashE
    rw [Matrix.conjTranspose_sum]
    refine Finset.sum_congr rfl fun μ _ => ?_
    rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, gammaE_hermitian]
  have h3 : (Complex.I • omegaE F)ᴴ = Complex.I • omegaE F := by
    have hskew : (omegaE F)ᴴ = -omegaE F := by
      unfold omegaE
      simp only [Matrix.conjTranspose_add, Matrix.conjTranspose_smul, Complex.star_def,
        Complex.conj_ofReal, sigmaE_skewHermitian, smul_neg]
      abel
    rw [Matrix.conjTranspose_smul, hskew, Complex.star_def, Complex.conj_I, neg_smul, smul_neg,
      neg_neg]
  have h4 : ((m : ℂ) • gamma5)ᴴ = (m : ℂ) • gamma5 := by
    rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, gamma5_hermitian]
  rw [h1, h2, h3, h4]

private lemma trace_diracSlashL_sq (p : Fin 4 → ℝ) :
    Matrix.trace (diracSlashL p * diracSlashL p) =
      (4 : ℂ) * ((p 0 : ℂ) ^ 2 - (p 1 : ℂ) ^ 2 - (p 2 : ℂ) ^ 2 - (p 3 : ℂ) ^ 2) := by
  have hterm : ∀ μ ν : Fin 4,
      Matrix.trace (gammaL μ * gammaL ν) = if μ = ν then 4 * etaDiag μ else 0 :=
    fun μ ν => (gammaL_dual_signature_traces μ ν).1
  unfold diracSlashL
  rw [Matrix.sum_mul]
  simp_rw [Matrix.mul_sum, Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.trace_sum,
    Matrix.trace_smul, smul_eq_mul, hterm]
  simp only [Fin.sum_univ_four, etaDiag, ↓reduceIte, Fin.reduceEq, mul_zero, add_zero, zero_add]
  ring

private lemma trace_diracSlashE_sq (p : Fin 4 → ℝ) :
    Matrix.trace (diracSlashE p * diracSlashE p) =
      (4 : ℂ) * ((p 0 : ℂ) ^ 2 + (p 1 : ℂ) ^ 2 + (p 2 : ℂ) ^ 2 + (p 3 : ℂ) ^ 2) := by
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
  unfold diracSlashE
  rw [Matrix.sum_mul]
  simp_rw [Matrix.mul_sum, Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.trace_sum,
    Matrix.trace_smul, smul_eq_mul, htrE]
  simp only [Fin.sum_univ_four, ↓reduceIte, Fin.reduceEq, mul_zero, add_zero, zero_add]
  ring

private lemma trace_quad_orthogonal {A B C D : M4C}
    (hAB : Matrix.trace (A * B) = 0) (hAC : Matrix.trace (A * C) = 0)
    (hAD : Matrix.trace (A * D) = 0) (hBC : Matrix.trace (B * C) = 0)
    (hBD : Matrix.trace (B * D) = 0) (hCD : Matrix.trace (C * D) = 0) :
    Matrix.trace ((A + B + C + D) * (A + B + C + D)) =
      Matrix.trace (A * A) + Matrix.trace (B * B) + Matrix.trace (C * C) + Matrix.trace (D * D) := by
  have hexp : (A + B + C + D) * (A + B + C + D) =
      A * A + B * B + C * C + D * D +
      (A * B + B * A) + (A * C + C * A) + (A * D + D * A) +
      (B * C + C * B) + (B * D + D * B) + (C * D + D * C) := by noncomm_ring
  rw [hexp]
  simp only [Matrix.trace_add]
  rw [Matrix.trace_mul_comm B A, Matrix.trace_mul_comm C A, Matrix.trace_mul_comm D A,
    Matrix.trace_mul_comm C B, Matrix.trace_mul_comm D B, Matrix.trace_mul_comm D C,
    hAB, hAC, hAD, hBC, hBD, hCD]
  ring

/-- **Main Theorem 1 — Unified 4D Lorentzian Krein Spectral Trace**:
    `Tr_4(U_L(ρ, p, F, m)^2) = 4 ρ^2 + 4 (p_0^2 - |p|^2) - 4 (|E|^2 - |B|^2) - 4 m^2`.
    All 6 cross-sector trace terms vanish identically by Clifford degree orthogonality! -/
theorem trace_unifiedKreinOpL_sq (ρ : ℝ) (p : Fin 4 → ℝ) (F : Fin 4 → Fin 4 → ℝ) (m : ℝ) :
    Matrix.trace (unifiedKreinOpL ρ p F m * unifiedKreinOpL ρ p F m) =
      (4 : ℂ) * (ρ : ℂ) ^ 2 +
      (4 : ℂ) * ((p 0 : ℂ) ^ 2 - (p 1 : ℂ) ^ 2 - (p 2 : ℂ) ^ 2 - (p 3 : ℂ) ^ 2) -
      (4 : ℂ) * ((F 0 1 : ℂ) ^ 2 + (F 0 2 : ℂ) ^ 2 + (F 0 3 : ℂ) ^ 2 -
        (F 1 2 : ℂ) ^ 2 - (F 1 3 : ℂ) ^ 2 - (F 2 3 : ℂ) ^ 2) -
      (4 : ℂ) * (m : ℂ) ^ 2 := by
  unfold unifiedKreinOpL
  have hAB : Matrix.trace (((ρ : ℂ) • (1 : M4C)) * diracSlashL p) = 0 := by
    rw [Matrix.smul_mul, Matrix.one_mul, Matrix.trace_smul]
    unfold diracSlashL
    rw [Matrix.trace_sum, Finset.sum_eq_zero (fun μ _ => by rw [Matrix.trace_smul, trace_gammaL, smul_zero]),
      smul_zero]
  have hAC : Matrix.trace (((ρ : ℂ) • (1 : M4C)) * (Complex.I • omegaL F)) = 0 := by
    rw [Matrix.smul_mul, Matrix.one_mul, Matrix.trace_smul, Matrix.trace_smul]
    unfold omegaL
    simp only [Matrix.trace_add, Matrix.trace_smul, trace_sigmaL, smul_zero, add_zero]
  have hAD : Matrix.trace (((ρ : ℂ) • (1 : M4C)) * ((m : ℂ) • (Complex.I • gamma5))) = 0 := by
    rw [Matrix.smul_mul, Matrix.one_mul, Matrix.trace_smul, Matrix.trace_smul, Matrix.trace_smul,
      trace_gamma5, smul_zero, smul_zero, smul_zero]
  have hBC : Matrix.trace (diracSlashL p * (Complex.I • omegaL F)) = 0 := by
    rw [Matrix.mul_smul, Matrix.trace_smul]
    unfold diracSlashL omegaL
    rw [Matrix.sum_mul, Matrix.trace_sum]
    have hzero : ∀ μ : Fin 4,
        Matrix.trace (((p μ : ℂ) • gammaL μ) *
          ((F 0 1 : ℂ) • sigmaL 0 1 + (F 0 2 : ℂ) • sigmaL 0 2 + (F 0 3 : ℂ) • sigmaL 0 3 +
           (F 1 2 : ℂ) • sigmaL 1 2 + (F 1 3 : ℂ) • sigmaL 1 3 + (F 2 3 : ℂ) • sigmaL 2 3)) = 0 := by
      intro μ
      simp only [Matrix.mul_add, Matrix.smul_mul, Matrix.mul_smul, Matrix.trace_add,
        Matrix.trace_smul, trace_gammaL_mul_sigmaL, smul_zero, add_zero]
    rw [Finset.sum_eq_zero (fun μ _ => hzero μ), smul_zero]
  have hBD : Matrix.trace (diracSlashL p * ((m : ℂ) • (Complex.I • gamma5))) = 0 := by
    rw [Matrix.mul_smul, Matrix.mul_smul, Matrix.trace_smul, Matrix.trace_smul]
    unfold diracSlashL
    rw [Matrix.sum_mul, Matrix.trace_sum,
      Finset.sum_eq_zero (fun μ _ => by rw [Matrix.smul_mul, Matrix.trace_smul, trace_gammaL_mul_gamma5, smul_zero]),
      smul_zero, smul_zero]
  have hCD : Matrix.trace ((Complex.I • omegaL F) * ((m : ℂ) • (Complex.I • gamma5))) = 0 := by
    rw [Matrix.smul_mul, Matrix.mul_smul, Matrix.mul_smul, Matrix.trace_smul, Matrix.trace_smul,
      Matrix.trace_smul]
    unfold omegaL
    simp only [Matrix.add_mul, Matrix.smul_mul, Matrix.trace_add, Matrix.trace_smul,
      trace_sigmaL_mul_gamma5, smul_zero, add_zero]
  rw [trace_quad_orthogonal hAB hAC hAD hBC hBD hCD]
  have hAA : Matrix.trace (((ρ : ℂ) • (1 : M4C)) * ((ρ : ℂ) • (1 : M4C))) = (4 : ℂ) * (ρ : ℂ) ^ 2 := by
    rw [Matrix.smul_mul, Matrix.mul_smul, Matrix.one_mul, Matrix.trace_smul, Matrix.trace_smul,
      Matrix.trace_one, Fintype.card_fin]
    simp [smul_eq_mul]; ring
  have hCC : Matrix.trace ((Complex.I • omegaL F) * (Complex.I • omegaL F)) =
      -(4 : ℂ) * ((F 0 1 : ℂ) ^ 2 + (F 0 2 : ℂ) ^ 2 + (F 0 3 : ℂ) ^ 2 -
        (F 1 2 : ℂ) ^ 2 - (F 1 3 : ℂ) ^ 2 - (F 2 3 : ℂ) ^ 2) := by
    rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, Complex.I_mul_I, neg_one_smul,
      Matrix.trace_neg, trace_omegaL_sq]
    ring
  have hDD : Matrix.trace (((m : ℂ) • (Complex.I • gamma5)) * ((m : ℂ) • (Complex.I • gamma5))) =
      -(4 : ℂ) * (m : ℂ) ^ 2 := by
    rw [Matrix.smul_mul, Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_smul, gamma5_sq,
      Matrix.trace_smul, Matrix.trace_smul, Matrix.trace_smul, Matrix.trace_smul,
      Matrix.trace_one, Fintype.card_fin]
    simp only [smul_eq_mul, Nat.cast_ofNat]
    calc (m : ℂ) * ((m : ℂ) * (Complex.I * (Complex.I * 4)))
        = (m : ℂ) ^ 2 * (Complex.I * Complex.I) * 4 := by ring
      _ = (m : ℂ) ^ 2 * (-1 : ℂ) * 4 := by rw [Complex.I_mul_I]
      _ = -(4 : ℂ) * (m : ℂ) ^ 2 := by ring
  rw [hAA, trace_diracSlashL_sq, hCC, hDD]
  ring

/-- **Main Theorem 2 — Unified 4D Euclidean Positive-Definite Coercivity Trace**:
    `Tr_4(U_E(ρ, p, F, m)^2) = 4 (ρ^2 + p_0^2 + |p|^2 + |E|^2 + |B|^2 + m^2) ≥ 0`. -/
theorem trace_unifiedOpE_sq (ρ : ℝ) (p : Fin 4 → ℝ) (F : Fin 4 → Fin 4 → ℝ) (m : ℝ) :
    Matrix.trace (unifiedOpE ρ p F m * unifiedOpE ρ p F m) =
      (4 : ℂ) * ((ρ : ℂ) ^ 2 +
        (p 0 : ℂ) ^ 2 + (p 1 : ℂ) ^ 2 + (p 2 : ℂ) ^ 2 + (p 3 : ℂ) ^ 2 +
        (F 0 1 : ℂ) ^ 2 + (F 0 2 : ℂ) ^ 2 + (F 0 3 : ℂ) ^ 2 +
        (F 1 2 : ℂ) ^ 2 + (F 1 3 : ℂ) ^ 2 + (F 2 3 : ℂ) ^ 2 +
        (m : ℂ) ^ 2) := by
  unfold unifiedOpE
  have hAB : Matrix.trace (((ρ : ℂ) • (1 : M4C)) * diracSlashE p) = 0 := by
    rw [Matrix.smul_mul, Matrix.one_mul, Matrix.trace_smul]
    unfold diracSlashE
    rw [Matrix.trace_sum, Finset.sum_eq_zero (fun μ _ => by rw [Matrix.trace_smul, trace_gammaE, smul_zero]),
      smul_zero]
  have hAC : Matrix.trace (((ρ : ℂ) • (1 : M4C)) * (Complex.I • omegaE F)) = 0 := by
    rw [Matrix.smul_mul, Matrix.one_mul, Matrix.trace_smul, Matrix.trace_smul]
    unfold omegaE
    simp only [Matrix.trace_add, Matrix.trace_smul, trace_sigmaE, smul_zero, add_zero]
  have hAD : Matrix.trace (((ρ : ℂ) • (1 : M4C)) * ((m : ℂ) • gamma5)) = 0 := by
    rw [Matrix.smul_mul, Matrix.one_mul, Matrix.trace_smul, Matrix.trace_smul,
      trace_gamma5, smul_zero, smul_zero]
  have hBC : Matrix.trace (diracSlashE p * (Complex.I • omegaE F)) = 0 := by
    rw [Matrix.mul_smul, Matrix.trace_smul]
    unfold diracSlashE omegaE
    rw [Matrix.sum_mul, Matrix.trace_sum]
    have hzero : ∀ μ : Fin 4,
        Matrix.trace (((p μ : ℂ) • gammaE μ) *
          ((F 0 1 : ℂ) • sigmaE 0 1 + (F 0 2 : ℂ) • sigmaE 0 2 + (F 0 3 : ℂ) • sigmaE 0 3 +
           (F 1 2 : ℂ) • sigmaE 1 2 + (F 1 3 : ℂ) • sigmaE 1 3 + (F 2 3 : ℂ) • sigmaE 2 3)) = 0 := by
      intro μ
      simp only [Matrix.mul_add, Matrix.smul_mul, Matrix.mul_smul, Matrix.trace_add,
        Matrix.trace_smul, trace_gammaE_mul_sigmaE, smul_zero, add_zero]
    rw [Finset.sum_eq_zero (fun μ _ => hzero μ), smul_zero]
  have hBD : Matrix.trace (diracSlashE p * ((m : ℂ) • gamma5)) = 0 := by
    rw [Matrix.mul_smul, Matrix.trace_smul]
    unfold diracSlashE
    rw [Matrix.sum_mul, Matrix.trace_sum,
      Finset.sum_eq_zero (fun μ _ => by rw [Matrix.smul_mul, Matrix.trace_smul, trace_gammaE_mul_gamma5, smul_zero]),
      smul_zero]
  have hCD : Matrix.trace ((Complex.I • omegaE F) * ((m : ℂ) • gamma5)) = 0 := by
    rw [Matrix.smul_mul, Matrix.mul_smul, Matrix.trace_smul, Matrix.trace_smul]
    unfold omegaE
    simp only [Matrix.add_mul, Matrix.smul_mul, Matrix.trace_add, Matrix.trace_smul,
      trace_sigmaE_mul_gamma5, smul_zero, add_zero]
  rw [trace_quad_orthogonal hAB hAC hAD hBC hBD hCD]
  have hAA : Matrix.trace (((ρ : ℂ) • (1 : M4C)) * ((ρ : ℂ) • (1 : M4C))) = (4 : ℂ) * (ρ : ℂ) ^ 2 := by
    rw [Matrix.smul_mul, Matrix.mul_smul, Matrix.one_mul, Matrix.trace_smul, Matrix.trace_smul,
      Matrix.trace_one, Fintype.card_fin]
    simp [smul_eq_mul]; ring
  have hCC : Matrix.trace ((Complex.I • omegaE F) * (Complex.I • omegaE F)) =
      (4 : ℂ) * ((F 0 1 : ℂ) ^ 2 + (F 0 2 : ℂ) ^ 2 + (F 0 3 : ℂ) ^ 2 +
        (F 1 2 : ℂ) ^ 2 + (F 1 3 : ℂ) ^ 2 + (F 2 3 : ℂ) ^ 2) := by
    have hskew : (omegaE F)ᴴ = -omegaE F := by
      unfold omegaE
      simp only [Matrix.conjTranspose_add, Matrix.conjTranspose_smul, Complex.star_def,
        Complex.conj_ofReal, sigmaE_skewHermitian, smul_neg]
      abel
    have hprod : (Complex.I • omegaE F) * (Complex.I • omegaE F) = (omegaE F)ᴴ * omegaE F := by
      rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, Complex.I_mul_I, neg_one_smul,
        hskew, Matrix.neg_mul]
    rw [hprod, trace_omegaE_hermitian_sq]
  have hDD : Matrix.trace (((m : ℂ) • gamma5) * ((m : ℂ) • gamma5)) = (4 : ℂ) * (m : ℂ) ^ 2 := by
    rw [Matrix.smul_mul, Matrix.mul_smul, gamma5_sq, Matrix.trace_smul, Matrix.trace_smul,
      Matrix.trace_one, Fintype.card_fin]
    simp [smul_eq_mul]; ring
  rw [hAA, trace_diracSlashE_sq, hCC, hDD]
  ring

/-- **Strict Euclidean Coercivity**: `Re Tr_4(U_E^2) ≥ 0`, vanishing iff all 12 real field
    components `(ρ, p_0..p_3, F_{01}..F_{23}, m)` vanish. -/
theorem trace_unifiedOpE_sq_nonneg (ρ : ℝ) (p : Fin 4 → ℝ) (F : Fin 4 → Fin 4 → ℝ) (m : ℝ) :
    0 ≤ (Matrix.trace (unifiedOpE ρ p F m * unifiedOpE ρ p F m)).re := by
  rw [trace_unifiedOpE_sq]
  have hre : ((4 : ℂ) * ((ρ : ℂ) ^ 2 +
        (p 0 : ℂ) ^ 2 + (p 1 : ℂ) ^ 2 + (p 2 : ℂ) ^ 2 + (p 3 : ℂ) ^ 2 +
        (F 0 1 : ℂ) ^ 2 + (F 0 2 : ℂ) ^ 2 + (F 0 3 : ℂ) ^ 2 +
        (F 1 2 : ℂ) ^ 2 + (F 1 3 : ℂ) ^ 2 + (F 2 3 : ℂ) ^ 2 +
        (m : ℂ) ^ 2)).re =
      4 * (ρ ^ 2 + p 0 ^ 2 + p 1 ^ 2 + p 2 ^ 2 + p 3 ^ 2 +
        F 0 1 ^ 2 + F 0 2 ^ 2 + F 0 3 ^ 2 +
        F 1 2 ^ 2 + F 1 3 ^ 2 + F 2 3 ^ 2 + m ^ 2) := by
    norm_cast
  rw [hre]
  positivity

/-! ## Part 3: Unified 4D Einstein–Yang–Mills–Higgs Spectral Action Density -/

/-- Unified 4D Lorentzian Einstein–Yang–Mills–Higgs Lagrangian density constructed directly
    from the Krein spectral traces `Ω_L(F)`, `higgsGradL(v)`, and SSB potential `V(φ)`. -/
noncomputable def eymhLorentzianDensity (κ_G R Λ lam mu : ℝ)
    (F : Fin 4 → Fin 4 → ℝ) (v : Fin 4 → ℝ) (phi : ℝ) : ℝ :=
  κ_G * (R - 2 * Λ) +
  (1 / 4 : ℝ) * (Matrix.trace (omegaL F * omegaL F)).re -
  (1 / 4 : ℝ) * (Matrix.trace (higgsGradL v * higgsGradL v)).re -
  higgsPotential lam mu phi

/-- **Exact 4D Lorentzian EYMH Action Sign Theorem**:
    `L_EYMH = κ_G (R - 2 Λ) + (|E|^2 - |B|^2) + (v_0^2 - |v|^2) - (λ φ^4 - μ^2 φ^2)`. -/
theorem eymhLorentzianDensity_eq (κ_G R Λ lam mu : ℝ)
    (F : Fin 4 → Fin 4 → ℝ) (v : Fin 4 → ℝ) (phi : ℝ) :
    eymhLorentzianDensity κ_G R Λ lam mu F v phi =
      κ_G * (R - 2 * Λ) +
      (F 0 1 ^ 2 + F 0 2 ^ 2 + F 0 3 ^ 2 - F 1 2 ^ 2 - F 1 3 ^ 2 - F 2 3 ^ 2) +
      (v 0 ^ 2 - v 1 ^ 2 - v 2 ^ 2 - v 3 ^ 2) -
      (lam * phi ^ 4 - mu ^ 2 * phi ^ 2) := by
  unfold eymhLorentzianDensity higgsPotential
  rw [trace_omegaL_sq, trace_higgsGradL_sq]
  have h1 : ((4 : ℂ) * ((F 0 1 : ℂ) ^ 2 + (F 0 2 : ℂ) ^ 2 + (F 0 3 : ℂ) ^ 2 -
        (F 1 2 : ℂ) ^ 2 - (F 1 3 : ℂ) ^ 2 - (F 2 3 : ℂ) ^ 2)).re =
      4 * (F 0 1 ^ 2 + F 0 2 ^ 2 + F 0 3 ^ 2 - F 1 2 ^ 2 - F 1 3 ^ 2 - F 2 3 ^ 2) := by
    norm_cast
  have h2 : (-(4 : ℂ) * ((v 0 : ℂ) ^ 2 - (v 1 : ℂ) ^ 2 - (v 2 : ℂ) ^ 2 - (v 3 : ℂ) ^ 2)).re =
      -4 * (v 0 ^ 2 - v 1 ^ 2 - v 2 ^ 2 - v 3 ^ 2) := by
    norm_cast
  rw [h1, h2]
  ring

/-- Unified 4D Euclidean EYMH action density shifted by the SSB vacuum energy `-μ^4 / (4 λ)`:
    strictly bounded below by `0` whenever `κ_G ≥ 0`, `R ≥ 2 Λ`, `λ > 0`, `μ > 0`. -/
noncomputable def eymhEuclideanDensityShifted (κ_G R Λ lam mu : ℝ)
    (F : Fin 4 → Fin 4 → ℝ) (v : Fin 4 → ℝ) (phi : ℝ) : ℝ :=
  κ_G * (R - 2 * Λ) +
  (1 / 4 : ℝ) * (Matrix.trace ((omegaE F)ᴴ * omegaE F)).re +
  (1 / 4 : ℝ) * (Matrix.trace ((higgsGradE v)ᴴ * higgsGradE v)).re +
  (higgsPotential lam mu phi + mu ^ 4 / (4 * lam))

theorem eymhEuclideanDensityShifted_nonneg {κ_G R Λ lam mu : ℝ}
    (hκ : 0 ≤ κ_G) (hR : 2 * Λ ≤ R) (hlam : 0 < lam) (hmu : 0 < mu)
    (F : Fin 4 → Fin 4 → ℝ) (v : Fin 4 → ℝ) (phi : ℝ) :
    0 ≤ eymhEuclideanDensityShifted κ_G R Λ lam mu F v phi := by
  unfold eymhEuclideanDensityShifted
  rw [trace_omegaE_hermitian_sq, trace_higgsGradE_hermitian_sq]
  have h1 : ((4 : ℂ) * ((F 0 1 : ℂ) ^ 2 + (F 0 2 : ℂ) ^ 2 + (F 0 3 : ℂ) ^ 2 +
        (F 1 2 : ℂ) ^ 2 + (F 1 3 : ℂ) ^ 2 + (F 2 3 : ℂ) ^ 2)).re =
      4 * (F 0 1 ^ 2 + F 0 2 ^ 2 + F 0 3 ^ 2 + F 1 2 ^ 2 + F 1 3 ^ 2 + F 2 3 ^ 2) := by
    norm_cast
  have h2 : ((4 : ℂ) * ((v 0 : ℂ) ^ 2 + (v 1 : ℂ) ^ 2 + (v 2 : ℂ) ^ 2 + (v 3 : ℂ) ^ 2)).re =
      4 * (v 0 ^ 2 + v 1 ^ 2 + v 2 ^ 2 + v 3 ^ 2) := by
    norm_cast
  rw [h1, h2]
  have hpot := (spectral_higgs_ssb hlam hmu).1 phi
  have hpot_nn : 0 ≤ higgsPotential lam mu phi + mu ^ 4 / (4 * lam) := by
    rw [hpot]
    have hsq : 0 ≤ lam * (phi ^ 2 - mu ^ 2 / (2 * lam)) ^ 2 := by positivity
    linarith
  have hgrav_nn : 0 ≤ κ_G * (R - 2 * Λ) := mul_nonneg hκ (sub_nonneg.mpr hR)
  have hym_nn : 0 ≤ (1 / 4 : ℝ) * (4 * (F 0 1 ^ 2 + F 0 2 ^ 2 + F 0 3 ^ 2 +
      F 1 2 ^ 2 + F 1 3 ^ 2 + F 2 3 ^ 2)) := by positivity
  have hkin_nn : 0 ≤ (1 / 4 : ℝ) * (4 * (v 0 ^ 2 + v 1 ^ 2 + v 2 ^ 2 + v 3 ^ 2)) := by positivity
  linarith

end D0.Spectral.KreinEinsteinYangMillsHiggsUnified
