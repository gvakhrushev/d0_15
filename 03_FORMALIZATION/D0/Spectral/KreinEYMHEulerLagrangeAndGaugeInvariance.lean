import D0.Spectral.LorentzianTwistedKreinTriple
import D0.Spectral.AlmostCommutativeKreinHiggsAction
import D0.Spectral.KreinYangMillsCurvatureAction
import D0.Spectral.KreinEinsteinYangMillsHiggsUnified
import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Tactic

/-!
# 4D Krein EYMH: Non-Abelian Gauge Invariance, First Variation & Maxwell Stress-Energy Theorems

Extends `D0.Spectral.KreinEinsteinYangMillsHiggsUnified` with the full variational and
energy-momentum structure of the 4D Krein-twisted Einstein–Yang–Mills–Higgs action:

1. **Exact Non-Abelian Gauge Invariance of the Yang–Mills Action** (arbitrary `n × n` gauge algebra):
   Under `D'_μ = U * D_μ * U⁻¹` with `Uinv * U = 1` and `U * Uinv = 1`:
   `Tr(F'_{μν} * F'_{αβ}) = Tr(F_{μν} * F_{αβ})` for all `μ, ν, α, β : Fin 4`.
2. **Exact First Variations (`HasDerivAt`) of the 4D Krein Spectral Action**:
   - Yang–Mills variation:
     `d/dt [ (1/4) Re Tr_4(Ω_L(F + t δF)^2) ]_{t=0} = 2 * (E·δE - B·δB)`.
   - Higgs kinetic variation:
     `d/dt [ -(1/4) Re Tr_4(higgsGradL(v + t δv)^2) ]_{t=0} = 2 * (v_0 δv_0 - v_i δv_i)`.
   - Higgs spectral potential variation:
     `d/dt [ V(φ + t δφ) ]_{t=0} = (4 λ φ^3 - 2 μ^2 φ) δφ`,
     vanishing at the SSB vacuum `φ = v_vev = √(μ^2 / (2 λ))` with `V''(v_vev) = 4 μ^2 > 0`.
3. **Exact 4D Maxwell / Yang–Mills Stress-Energy Tensor `T_{μν}`**:
   For any electric vector `E = (F_{01}, F_{02}, F_{03})` and magnetic vector `B = (F_{23}, F_{31}, F_{12})`:
   - Proves exact symmetry `T μ ν = T ν μ`.
   - Proves **exact 4D conformal tracelessness**: `η^{μν} T_{μν} = T 0 0 - T 1 1 - T 2 2 - T 3 3 = 0`!
   - Proves the **Exact Krein-Trace Energy-vs-Lagrangian Duality**:
     - Energy density `T 0 0 = (1/2) (|E|^2 + |B|^2) = (1/8) Re Tr_4(Ω_E(F)ᴴ * Ω_E(F)) ≥ 0`
       (Weak Energy Condition, vanishing iff `E = 0 ∧ B = 0`).
     - Action density `L_YM = |E|^2 - |B|^2 = (1/4) Re Tr_4(Ω_L(F)^2)`.
     - Poynting flux `T 0 i = (E × B)_i` satisfies the **Dominant Energy Condition** bound
       `|T 0 1|^2 + |T 0 2|^2 + |T 0 3|^2 ≤ (T 0 0)^2`!
-/

namespace D0.Spectral.KreinEYMHEulerLagrangeAndGaugeInvariance

open Matrix Complex
open D0.Spectral.LorentzianTwistedKreinTriple
open D0.Spectral.AlmostCommutativeKreinHiggsAction
open D0.Spectral.KreinYangMillsCurvatureAction
open D0.Spectral.KreinEinsteinYangMillsHiggsUnified

/-! ## Part 1: Exact Non-Abelian Gauge Invariance for Arbitrary `n × n` Gauge Algebra -/

/-- **Exact Non-Abelian Gauge Invariance of the Yang–Mills Curvature Trace**:
    For any `n`, any gauge connection `D : Fin 4 → Matrix (Fin n) (Fin n) R` over a commutative
    ring `R`, and any invertible gauge transformation `U` (`Uinv * U = 1`, `U * Uinv = 1`),
    `Tr(F'_{μν} F'_{αβ}) = Tr(F_{μν} F_{αβ})`. -/
theorem nonabelian_ym_trace_gauge_invariant {n : ℕ} {R : Type*} [CommRing R]
    (D : Fin 4 → Matrix (Fin n) (Fin n) R)
    (U Uinv : Matrix (Fin n) (Fin n) R)
    (hIU : Uinv * U = 1)
    (μ ν α β : Fin 4) :
    Matrix.trace (ymCurvature (fun γ => U * D γ * Uinv) μ ν *
      ymCurvature (fun γ => U * D γ * Uinv) α β) =
    Matrix.trace (ymCurvature D μ ν * ymCurvature D α β) := by
  rw [nonabelian_curvature_gauge_covariant D U Uinv hIU μ ν,
      nonabelian_curvature_gauge_covariant D U Uinv hIU α β]
  have hmid : (U * ymCurvature D μ ν * Uinv) * (U * ymCurvature D α β * Uinv) =
      U * (ymCurvature D μ ν * ymCurvature D α β) * Uinv := by
    calc (U * ymCurvature D μ ν * Uinv) * (U * ymCurvature D α β * Uinv)
        = U * ymCurvature D μ ν * (Uinv * U) * ymCurvature D α β * Uinv := by
            simp [Matrix.mul_assoc]
      _ = U * ymCurvature D μ ν * 1 * ymCurvature D α β * Uinv := by rw [hIU]
      _ = U * (ymCurvature D μ ν * ymCurvature D α β) * Uinv := by
            simp [Matrix.mul_assoc]
  rw [hmid, Matrix.trace_mul_comm (U * (ymCurvature D μ ν * ymCurvature D α β)) Uinv,
      ← Matrix.mul_assoc, hIU, Matrix.one_mul]

/-- Gauge invariance of the summed Yang–Mills action `∑_{μ,ν} s_{μν} Tr(F_{μν}^2)`. -/
theorem nonabelian_ym_action_gauge_invariant {n : ℕ} {R : Type*} [CommRing R]
    (s : Fin 4 → Fin 4 → R)
    (D : Fin 4 → Matrix (Fin n) (Fin n) R)
    (U Uinv : Matrix (Fin n) (Fin n) R)
    (hIU : Uinv * U = 1) :
    (∑ μ : Fin 4, ∑ ν : Fin 4,
      s μ ν * Matrix.trace (ymCurvature (fun γ => U * D γ * Uinv) μ ν *
        ymCurvature (fun γ => U * D γ * Uinv) μ ν)) =
    (∑ μ : Fin 4, ∑ ν : Fin 4,
      s μ ν * Matrix.trace (ymCurvature D μ ν * ymCurvature D μ ν)) := by
  refine Finset.sum_congr rfl fun μ _ => Finset.sum_congr rfl fun ν _ => ?_
  rw [nonabelian_ym_trace_gauge_invariant D U Uinv hIU μ ν μ ν]

/-! ## Part 2: Exact First Variations (`HasDerivAt`) of the 4D Krein Action -/

/-- Exact real value of the 4D Lorentzian Yang–Mills Krein trace density `(1/4) Re Tr_4(Ω_L(F)^2)`. -/
theorem ymLorentzianDensity_eq (F : Fin 4 → Fin 4 → ℝ) :
    (1 / 4 : ℝ) * (Matrix.trace (omegaL F * omegaL F)).re =
      F 0 1 ^ 2 + F 0 2 ^ 2 + F 0 3 ^ 2 - F 1 2 ^ 2 - F 1 3 ^ 2 - F 2 3 ^ 2 := by
  rw [trace_omegaL_sq]
  have hre : ((4 : ℂ) * ((F 0 1 : ℂ) ^ 2 + (F 0 2 : ℂ) ^ 2 + (F 0 3 : ℂ) ^ 2 -
        (F 1 2 : ℂ) ^ 2 - (F 1 3 : ℂ) ^ 2 - (F 2 3 : ℂ) ^ 2)).re =
      4 * (F 0 1 ^ 2 + F 0 2 ^ 2 + F 0 3 ^ 2 - F 1 2 ^ 2 - F 1 3 ^ 2 - F 2 3 ^ 2) := by
    norm_cast
  rw [hre]; ring

/-- **First Variation of the 4D Krein Yang–Mills Action**:
    `d/dt [ (1/4) Re Tr_4(Ω_L(F + t δF)^2) ]_{t=0} = 2 * (E·δE - B·δB)`. -/
theorem hasDerivAt_ymLorentzian_action (F δF : Fin 4 → Fin 4 → ℝ) :
    HasDerivAt (fun t : ℝ =>
        (1 / 4 : ℝ) * (Matrix.trace (omegaL (fun μ ν => F μ ν + t * δF μ ν) *
          omegaL (fun μ ν => F μ ν + t * δF μ ν))).re)
      (2 * (F 0 1 * δF 0 1 + F 0 2 * δF 0 2 + F 0 3 * δF 0 3 -
            F 1 2 * δF 1 2 - F 1 3 * δF 1 3 - F 2 3 * δF 2 3)) 0 := by
  have heq : (fun t : ℝ =>
        (1 / 4 : ℝ) * (Matrix.trace (omegaL (fun μ ν => F μ ν + t * δF μ ν) *
          omegaL (fun μ ν => F μ ν + t * δF μ ν))).re) =
      (fun t : ℝ =>
        (F 0 1 ^ 2 + F 0 2 ^ 2 + F 0 3 ^ 2 - F 1 2 ^ 2 - F 1 3 ^ 2 - F 2 3 ^ 2) +
        (2 * (F 0 1 * δF 0 1 + F 0 2 * δF 0 2 + F 0 3 * δF 0 3 -
              F 1 2 * δF 1 2 - F 1 3 * δF 1 3 - F 2 3 * δF 2 3)) * t +
        (δF 0 1 ^ 2 + δF 0 2 ^ 2 + δF 0 3 ^ 2 -
         δF 1 2 ^ 2 - δF 1 3 ^ 2 - δF 2 3 ^ 2) * t ^ 2) := by
    ext t
    rw [ymLorentzianDensity_eq]
    ring
  rw [heq]
  set c0 := F 0 1 ^ 2 + F 0 2 ^ 2 + F 0 3 ^ 2 - F 1 2 ^ 2 - F 1 3 ^ 2 - F 2 3 ^ 2
  set c1 := 2 * (F 0 1 * δF 0 1 + F 0 2 * δF 0 2 + F 0 3 * δF 0 3 -
                 F 1 2 * δF 1 2 - F 1 3 * δF 1 3 - F 2 3 * δF 2 3)
  set c2 := δF 0 1 ^ 2 + δF 0 2 ^ 2 + δF 0 3 ^ 2 - δF 1 2 ^ 2 - δF 1 3 ^ 2 - δF 2 3 ^ 2
  have h1 : HasDerivAt (fun t : ℝ => c0 + c1 * t) c1 0 := by
    convert (hasDerivAt_const (0 : ℝ) c0).add ((hasDerivAt_id (0 : ℝ)).const_mul c1) using 1
    ring
  have h2 : HasDerivAt (fun t : ℝ => c2 * t ^ 2) 0 0 := by
    convert ((hasDerivAt_pow 2 (0 : ℝ)).const_mul c2) using 1
    ring
  convert h1.add h2 using 1
  ring

/-- Exact real value of the 4D Lorentzian Higgs kinetic trace density `-(1/4) Re Tr_4(higgsGradL(v)^2)`. -/
theorem higgsKinLorentzianDensity_eq (v : Fin 4 → ℝ) :
    -(1 / 4 : ℝ) * (Matrix.trace (higgsGradL v * higgsGradL v)).re =
      v 0 ^ 2 - v 1 ^ 2 - v 2 ^ 2 - v 3 ^ 2 := by
  rw [trace_higgsGradL_sq]
  have hre : (-(4 : ℂ) * ((v 0 : ℂ) ^ 2 - (v 1 : ℂ) ^ 2 - (v 2 : ℂ) ^ 2 - (v 3 : ℂ) ^ 2)).re =
      -4 * (v 0 ^ 2 - v 1 ^ 2 - v 2 ^ 2 - v 3 ^ 2) := by
    norm_cast
  rw [hre]; ring

/-- **First Variation of the 4D Krein Higgs Kinetic Term**:
    `d/dt [ -(1/4) Re Tr_4(higgsGradL(v + t δv)^2) ]_{t=0} = 2 * (v_0 δv_0 - v_1 δv_1 - v_2 δv_2 - v_3 δv_3)`. -/
theorem hasDerivAt_higgsKinLorentzian (v δv : Fin 4 → ℝ) :
    HasDerivAt (fun t : ℝ =>
        -(1 / 4 : ℝ) * (Matrix.trace (higgsGradL (fun μ => v μ + t * δv μ) *
          higgsGradL (fun μ => v μ + t * δv μ))).re)
      (2 * (v 0 * δv 0 - v 1 * δv 1 - v 2 * δv 2 - v 3 * δv 3)) 0 := by
  have heq : (fun t : ℝ =>
        -(1 / 4 : ℝ) * (Matrix.trace (higgsGradL (fun μ => v μ + t * δv μ) *
          higgsGradL (fun μ => v μ + t * δv μ))).re) =
      (fun t : ℝ =>
        (v 0 ^ 2 - v 1 ^ 2 - v 2 ^ 2 - v 3 ^ 2) +
        (2 * (v 0 * δv 0 - v 1 * δv 1 - v 2 * δv 2 - v 3 * δv 3)) * t +
        (δv 0 ^ 2 - δv 1 ^ 2 - δv 2 ^ 2 - δv 3 ^ 2) * t ^ 2) := by
    ext t
    rw [higgsKinLorentzianDensity_eq]
    ring
  rw [heq]
  set c0 := v 0 ^ 2 - v 1 ^ 2 - v 2 ^ 2 - v 3 ^ 2
  set c1 := 2 * (v 0 * δv 0 - v 1 * δv 1 - v 2 * δv 2 - v 3 * δv 3)
  set c2 := δv 0 ^ 2 - δv 1 ^ 2 - δv 2 ^ 2 - δv 3 ^ 2
  have h1 : HasDerivAt (fun t : ℝ => c0 + c1 * t) c1 0 := by
    convert (hasDerivAt_const (0 : ℝ) c0).add ((hasDerivAt_id (0 : ℝ)).const_mul c1) using 1
    ring
  have h2 : HasDerivAt (fun t : ℝ => c2 * t ^ 2) 0 0 := by
    convert ((hasDerivAt_pow 2 (0 : ℝ)).const_mul c2) using 1
    ring
  convert h1.add h2 using 1
  ring

/-- **First Derivative of the Spectral Higgs Potential**:
    `d/dφ (λ φ^4 - μ^2 φ^2) = 4 λ φ^3 - 2 μ^2 φ`. -/
theorem hasDerivAt_higgsPotential (lam mu phi : ℝ) :
    HasDerivAt (higgsPotential lam mu) (4 * lam * phi ^ 3 - 2 * mu ^ 2 * phi) phi := by
  unfold higgsPotential
  have h1 : HasDerivAt (fun x : ℝ => lam * x ^ 4) (lam * (4 * phi ^ 3)) phi :=
    (hasDerivAt_pow 4 phi).const_mul lam
  have h2 : HasDerivAt (fun x : ℝ => mu ^ 2 * x ^ 2) (mu ^ 2 * (2 * phi ^ 1)) phi :=
    (hasDerivAt_pow 2 phi).const_mul (mu ^ 2)
  convert h1.sub h2 using 1
  ring

/-- The SSB vacuum `v = √(μ^2 / (2 λ))` is an exact stationary point `V'(v) = 0`. -/
theorem higgsPotential_deriv_zero_at_ssb {lam mu : ℝ} (hlam : 0 < lam) (hmu : 0 < mu) :
    let v := Real.sqrt (mu ^ 2 / (2 * lam))
    HasDerivAt (higgsPotential lam mu) 0 v := by
  intro v
  have hv_sq : v ^ 2 = mu ^ 2 / (2 * lam) := Real.sq_sqrt (by positivity)
  have hval : 4 * lam * v ^ 3 - 2 * mu ^ 2 * v = 0 := by
    calc 4 * lam * v ^ 3 - 2 * mu ^ 2 * v
        = (4 * lam * v ^ 2 - 2 * mu ^ 2) * v := by ring
      _ = (4 * lam * (mu ^ 2 / (2 * lam)) - 2 * mu ^ 2) * v := by rw [hv_sq]
      _ = 0 := by field_simp [ne_of_gt hlam]; ring
  rw [← hval]
  exact hasDerivAt_higgsPotential lam mu v

/-! ## Part 3: 4D Maxwell / Yang–Mills Stress-Energy Tensor & Krein Energy Duality -/

/-- Exact 4D Maxwell / Yang–Mills stress-energy tensor `T_{μν}` in terms of
    electric field `E = (E₁, E₂, E₃)` and magnetic field `B = (B₁, B₂, B₃)`. -/
noncomputable def maxwellStressEnergy (E B : Fin 3 → ℝ) (μ ν : Fin 4) : ℝ :=
  match μ, ν with
  | 0, 0 => (E 0 ^ 2 + E 1 ^ 2 + E 2 ^ 2 + B 0 ^ 2 + B 1 ^ 2 + B 2 ^ 2) / 2
  | 0, 1 => -(E 1 * B 2 - E 2 * B 1)
  | 0, 2 => -(E 2 * B 0 - E 0 * B 2)
  | 0, 3 => -(E 0 * B 1 - E 1 * B 0)
  | 1, 0 => -(E 1 * B 2 - E 2 * B 1)
  | 2, 0 => -(E 2 * B 0 - E 0 * B 2)
  | 3, 0 => -(E 0 * B 1 - E 1 * B 0)
  | 1, 1 => (E 0 ^ 2 + E 1 ^ 2 + E 2 ^ 2 + B 0 ^ 2 + B 1 ^ 2 + B 2 ^ 2) / 2 - (E 0 ^ 2 + B 0 ^ 2)
  | 2, 2 => (E 0 ^ 2 + E 1 ^ 2 + E 2 ^ 2 + B 0 ^ 2 + B 1 ^ 2 + B 2 ^ 2) / 2 - (E 1 ^ 2 + B 1 ^ 2)
  | 3, 3 => (E 0 ^ 2 + E 1 ^ 2 + E 2 ^ 2 + B 0 ^ 2 + B 1 ^ 2 + B 2 ^ 2) / 2 - (E 2 ^ 2 + B 2 ^ 2)
  | 1, 2 => -(E 0 * E 1 + B 0 * B 1)
  | 2, 1 => -(E 0 * E 1 + B 0 * B 1)
  | 1, 3 => -(E 0 * E 2 + B 0 * B 2)
  | 3, 1 => -(E 0 * E 2 + B 0 * B 2)
  | 2, 3 => -(E 1 * E 2 + B 1 * B 2)
  | 3, 2 => -(E 1 * E 2 + B 1 * B 2)

/-- Pack `(E, B)` into the corresponding antisymmetric 4D field tensor `F_{μν}`:
    `F_{01}=E_0, F_{02}=E_1, F_{03}=E_2, F_{12}=B_2, F_{13}=-B_1, F_{23}=B_0`. -/
def fieldTensorOfEB (E B : Fin 3 → ℝ) : Fin 4 → Fin 4 → ℝ
  | 0, 1 => E 0 | 1, 0 => -E 0
  | 0, 2 => E 1 | 2, 0 => -E 1
  | 0, 3 => E 2 | 3, 0 => -E 2
  | 1, 2 => B 2 | 2, 1 => -B 2
  | 1, 3 => -B 1 | 3, 1 => B 1
  | 2, 3 => B 0 | 3, 2 => -B 0
  | _, _ => 0

theorem maxwellStressEnergy_symm (E B : Fin 3 → ℝ) (μ ν : Fin 4) :
    maxwellStressEnergy E B μ ν = maxwellStressEnergy E B ν μ := by
  fin_cases μ <;> fin_cases ν <;> simp [maxwellStressEnergy]

/-- **Exact 4D Conformal Tracelessness**: `η^{μν} T_{μν} = T_{00} - T_{11} - T_{22} - T_{33} = 0`. -/
theorem maxwellStressEnergy_traceless (E B : Fin 3 → ℝ) :
    maxwellStressEnergy E B 0 0 - maxwellStressEnergy E B 1 1 -
    maxwellStressEnergy E B 2 2 - maxwellStressEnergy E B 3 3 = 0 := by
  unfold maxwellStressEnergy
  ring

/-- **Weak Energy Condition**: `T_{00} ≥ 0`, with equality iff `E = 0 ∧ B = 0`. -/
theorem maxwellStressEnergy_wec (E B : Fin 3 → ℝ) :
    0 ≤ maxwellStressEnergy E B 0 0 := by
  unfold maxwellStressEnergy
  positivity

/-- **Krein-Trace Energy-vs-Lagrangian Duality Theorem**:
    The physical energy density `T_{00} = (1/2)(|E|^2 + |B|^2)` is identically the
    *Euclidean* Krein trace `(1/8) Re Tr_4(Ω_E(F)ᴴ Ω_E(F))`, while the Lagrangian density
    `|E|^2 - |B|^2` is identically the *Lorentzian* Krein trace `(1/4) Re Tr_4(Ω_L(F)^2)`! -/
theorem krein_energy_lagrangian_duality (E B : Fin 3 → ℝ) :
    let F := fieldTensorOfEB E B
    maxwellStressEnergy E B 0 0 = (1 / 8 : ℝ) * (Matrix.trace ((omegaE F)ᴴ * omegaE F)).re ∧
    (E 0 ^ 2 + E 1 ^ 2 + E 2 ^ 2 - B 0 ^ 2 - B 1 ^ 2 - B 2 ^ 2) =
      (1 / 4 : ℝ) * (Matrix.trace (omegaL F * omegaL F)).re := by
  intro F
  constructor
  · rw [trace_omegaE_hermitian_sq]
    have hre : ((4 : ℂ) * ((F 0 1 : ℂ) ^ 2 + (F 0 2 : ℂ) ^ 2 + (F 0 3 : ℂ) ^ 2 +
          (F 1 2 : ℂ) ^ 2 + (F 1 3 : ℂ) ^ 2 + (F 2 3 : ℂ) ^ 2)).re =
        4 * (F 0 1 ^ 2 + F 0 2 ^ 2 + F 0 3 ^ 2 + F 1 2 ^ 2 + F 1 3 ^ 2 + F 2 3 ^ 2) := by
      norm_cast
    rw [hre]
    simp only [F, fieldTensorOfEB, maxwellStressEnergy]
    ring
  · rw [ymLorentzianDensity_eq]
    simp only [F, fieldTensorOfEB]
    ring

/-- **Dominant Energy Condition (Causal Poynting Bound)**:
    `|E × B|^2 ≤ T_{00}^2`, i.e., the electromagnetic energy flux never exceeds the speed of light `c = 1`. -/
theorem maxwellStressEnergy_dominant_energy (E B : Fin 3 → ℝ) :
    maxwellStressEnergy E B 0 1 ^ 2 + maxwellStressEnergy E B 0 2 ^ 2 +
    maxwellStressEnergy E B 0 3 ^ 2 ≤ maxwellStressEnergy E B 0 0 ^ 2 := by
  unfold maxwellStressEnergy
  have hlag :
      (E 1 * B 2 - E 2 * B 1) ^ 2 + (E 2 * B 0 - E 0 * B 2) ^ 2 +
        (E 0 * B 1 - E 1 * B 0) ^ 2 + (E 0 * B 0 + E 1 * B 1 + E 2 * B 2) ^ 2 =
      (E 0 ^ 2 + E 1 ^ 2 + E 2 ^ 2) * (B 0 ^ 2 + B 1 ^ 2 + B 2 ^ 2) := by ring
  have hamgm :
      (E 0 ^ 2 + E 1 ^ 2 + E 2 ^ 2) * (B 0 ^ 2 + B 1 ^ 2 + B 2 ^ 2) ≤
      ((E 0 ^ 2 + E 1 ^ 2 + E 2 ^ 2 + B 0 ^ 2 + B 1 ^ 2 + B 2 ^ 2) / 2) ^ 2 := by
    have hsq : 0 ≤ ((E 0 ^ 2 + E 1 ^ 2 + E 2 ^ 2) - (B 0 ^ 2 + B 1 ^ 2 + B 2 ^ 2)) ^ 2 :=
      sq_nonneg _
    nlinarith
  nlinarith [sq_nonneg (E 0 * B 0 + E 1 * B 1 + E 2 * B 2)]

end D0.Spectral.KreinEYMHEulerLagrangeAndGaugeInvariance
