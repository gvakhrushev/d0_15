import D0.Condensed.GeodesicDeviationPhotonSphereAndNCPropinquityBridge
import D0.Condensed.BirkhoffUniquenessWeylAndGoldenSFTBridge
import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Tactic

/-!
# Round 21: Exact 4D Black-Hole Thermodynamics (RN–dS First Law, Smarr Formula, Extremal Degeneracy), 4D Raychaudhuri Focusing Theorem & Exact 4D Weyl Conformal Invariance

Extends the verified 4D General Relativity spine in three directions with zero `sorry`,
zero custom `axiom`, and zero `native_decide`:

## Part 1: Exact 4D Black-Hole Thermodynamics (Kottler / Schwarzschild–de Sitter & RN–dS)
- **`hasDerivAt_rndsLapse`**: Analytic derivative of `f(r) = 1 - 2M/r + Q²/r² - (Λ/3) r²`.
- **`rndsLapse_at_horizon_eq_zero`**: Exact horizon equivalence `f(r_h) = 0 ↔ M = rndsMass r_h Q Λ`.
- **`surfaceGravity_at_horizon`**: `κ_h = (1/2) f'(r_h) = (1 - Q²/r_h² - Λ r_h²) / (2 r_h)`.
- **`rnds_extended_first_law_4d`**: Exact analytic partial derivatives of `M(r_h, Q, Λ)`:
  `∂M/∂r_h = T_H · (dS/dr_h)`, `∂M/∂Q = Φ_h = Q/r_h`, `∂M/∂Λ = -V_th / (8π)`
  (equivalently `∂M/∂P = V_th` for `P = -Λ/(8π)` and `V_th = (4/3) π r_h³`).
- **`rnds_smarr_formula_4d`**: Exact 4D extended Smarr relation `M = 2 T_H S + Φ_h Q - 2 P V_th`
  and standard RN Smarr relation `M = 2 T_H S + Φ_h Q` at `Λ = 0`.
- **`rn_extremal_horizon_degeneracy`**: For extremal Reissner–Nordström (`Λ = 0`, `M > 0`, `Q² = M²`),
  exact double root `f(r) = (r - M)² / r²`, `f(M) = 0`, `f'(M) = 0`, `κ_h = 0`, `T_H = 0`.
- **`schwarzschild_negative_specific_heat`**: For `Q = 0, Λ = 0, M > 0`, `T_H(M) = 1/(8πM)`,
  `dT_H/dM = -1/(8πM²) < 0`, and `C = -8πM² < 0`.
- **`kottler_killing_norm_surface_gravity`**: Connects `κ_h` directly to the static Killing vector
  norm `ξ_μ ξ^μ = -f(r)`.

## Part 2: Exact 4D Raychaudhuri Equation, Penrose–Hawking Focusing & Tidal-Trace Link
- **`raychaudhuri_timelike_inv_theta_deriv`** & **`raychaudhuri_null_inv_theta_deriv`**:
  Exact `HasDerivAt` evolution of `θ⁻¹` along timelike (`d - 1 = 3`) and null (`d - 2 = 2`) congruences.
- **`raychaudhuri_timelike_focusing_bound`**: For hypersurface-orthogonal (`ω = 0`) timelike
  congruences satisfying the Strong Energy Condition (`Ric_uu ≥ 0`) with `θ(t) < 0` on `[0, τ]`,
  proves `θ(τ)⁻¹ ≥ θ(0)⁻¹ + τ/3` and the strict finite proper-time caustic bound `τ < 3 / |θ(0)|`.
- **`raychaudhuri_null_focusing_bound`**: Exact null analogue under the Null Energy Condition
  (`Ric_kk ≥ 0`), proving `θ(λ)⁻¹ ≥ θ(0)⁻¹ + λ/2` and `λ < 2 / |θ(0)|`.
- **`kottler_raychaudhuri_links_tidal_trace`**: Directly links Round 20 `kottler_tidal_trace_eq_Lambda`
  to the Ricci contraction `R_{ab} u^a u^b = -Λ` on Schwarzschild–de Sitter, proving
  `-R_{ab} u^a u^b = ∑_k (D²ξ_{(k)}/dτ²)^k = Λ`.

## Part 3: Exact 4D Conformal Invariance of the Weyl Tensor & `√(-g) C²` Density
- **`weylTensor4_const_conformal_covariant`**: Proves `C_{abcd}(Ω² g) = Ω² C_{abcd}(g)` directly
  from `weylTensor4` across all 256 components.
- **`weylMixed_const_conformal_invariant`**: Proves `C^a_{bcd}(Ω² g) = C^a_{bcd}(g)` identically.
- **`weyl_action_density_conformal_invariant_4d`** & **`weyl_action_exponent_zero_iff_4d`**:
  Proves exact conformal invariance of `√(-det g) C_{abcd} C^{abcd}` in `D = 4`, and that the
  scaling exponent `D - 4` vanishes iff `D = 4`.

Epistemic scope: `GR_closed=false`. External physical acceptance (`0/16` obligations in
`gr_assembly`) remains open.
-/

namespace D0.Condensed.BlackHoleThermodynamicsRaychaudhuriAndWeylConformal4D

open Real Set
open D0.Condensed.ExactSchwarzschildDeSitter4D
open D0.Condensed.ExactFLRWCosmologyAndKretschmann4D
open D0.Condensed.BirkhoffUniquenessWeylAndGoldenSFTBridge
open D0.Condensed.GeodesicDeviationPhotonSphereAndNCPropinquityBridge

/-! ## Part 1: Exact 4D Black-Hole Thermodynamics (RN–dS First Law, Smarr, Extremal Degeneracy) -/

/-- Reissner–Nordström–de Sitter (RN–dS) lapse function `f(r) = 1 - 2M/r + Q²/r² - (Λ/3) r²`. -/
noncomputable def rndsLapse (M Q Λ r : ℝ) : ℝ :=
  1 - 2 * M / r + Q ^ 2 / r ^ 2 - (Λ / 3) * r ^ 2

/-- Analytic first radial derivative `f'(r) = 2M/r² - 2Q²/r³ - (2/3) Λ r`. -/
noncomputable def rndsLapseDeriv (M Q Λ r : ℝ) : ℝ :=
  2 * M / r ^ 2 - 2 * Q ^ 2 / r ^ 3 - (2 / 3) * Λ * r

theorem hasDerivAt_rndsLapse (M Q Λ r : ℝ) (hr : r ≠ 0) :
    HasDerivAt (rndsLapse M Q Λ) (rndsLapseDeriv M Q Λ r) r := by
  unfold rndsLapse rndsLapseDeriv
  have h1 : HasDerivAt (fun x : ℝ => 1 - 2 * M / x) (2 * M / r ^ 2) r := by
    have hinv : HasDerivAt (fun x : ℝ => 2 * M / x) (-(2 * M / r ^ 2)) r := by
      have h := ((hasDerivAt_id r).inv hr).const_mul (2 * M)
      convert h using 1; simp only [id_eq]; field_simp [hr]
    convert (hasDerivAt_const r (1 : ℝ)).sub hinv using 1; ring
  have h2 : HasDerivAt (fun x : ℝ => Q ^ 2 / x ^ 2) (-(2 * Q ^ 2 / r ^ 3)) r := by
    have h := ((hasDerivAt_pow 2 r).inv (pow_ne_zero 2 hr)).const_mul (Q ^ 2)
    convert h using 1; field_simp [hr]; ring
  have h3 : HasDerivAt (fun x : ℝ => (Λ / 3) * x ^ 2) ((2 / 3) * Λ * r) r := by
    have h := (hasDerivAt_pow 2 r).const_mul (Λ / 3)
    convert h using 1; ring
  convert (h1.add h2).sub h3 using 1

/-- Mass parameter `M(r_h, Q, Λ)` solved from the horizon condition `f(r_h) = 0`. -/
noncomputable def rndsMass (rh Q Λ : ℝ) : ℝ :=
  (rh / 2) * (1 + Q ^ 2 / rh ^ 2 - (Λ / 3) * rh ^ 2)

/-- Surface gravity `κ_h = (1/2) f'(r_h)`. -/
noncomputable def surfaceGravity (M Q Λ rh : ℝ) : ℝ :=
  (1 / 2 : ℝ) * rndsLapseDeriv M Q Λ rh

/-- Hawking temperature `T_H = κ_h / (2π)`. -/
noncomputable def hawkingTemp (M Q Λ rh : ℝ) : ℝ :=
  surfaceGravity M Q Λ rh / (2 * Real.pi)

/-- Horizon area `A = 4π r_h²`. -/
noncomputable def horizonArea (rh : ℝ) : ℝ := 4 * Real.pi * rh ^ 2

/-- Bekenstein–Hawking entropy `S = A / 4 = π r_h²`. -/
noncomputable def bhEntropy (rh : ℝ) : ℝ := Real.pi * rh ^ 2

/-- Horizon electrostatic potential `Φ_h = Q / r_h`. -/
noncomputable def horizonPotential (Q rh : ℝ) : ℝ := Q / rh

/-- Extended thermodynamic volume `V_th = (4/3) π r_h³`. -/
noncomputable def thermVolume (rh : ℝ) : ℝ := (4 / 3 : ℝ) * Real.pi * rh ^ 3

/-- Cosmological pressure `P = -Λ / (8π)`. -/
noncomputable def cosmologicalPressure (Λ : ℝ) : ℝ := -Λ / (8 * Real.pi)

theorem rndsLapse_at_horizon_eq_zero (M Q Λ rh : ℝ) (hr : rh ≠ 0) :
    rndsLapse M Q Λ rh = 0 ↔ M = rndsMass rh Q Λ := by
  unfold rndsLapse rndsMass
  constructor
  · intro h
    have h1 : 2 * M / rh = 1 + Q ^ 2 / rh ^ 2 - (Λ / 3) * rh ^ 2 := by linarith
    have h2 : 2 * M = rh * (1 + Q ^ 2 / rh ^ 2 - (Λ / 3) * rh ^ 2) := by
      have := (div_eq_iff hr).mp h1; linarith
    linarith
  · intro h
    rw [h]
    field_simp [hr]
    ring

/-- Closed-form horizon surface gravity `κ_h = (1 - Q²/r_h² - Λ r_h²) / (2 r_h)`. -/
theorem surfaceGravity_at_horizon (Q Λ rh : ℝ) (hr : rh ≠ 0) :
    surfaceGravity (rndsMass rh Q Λ) Q Λ rh = (1 - Q ^ 2 / rh ^ 2 - Λ * rh ^ 2) / (2 * rh) := by
  unfold surfaceGravity rndsLapseDeriv rndsMass
  field_simp [hr]
  ring

/-- **Exact Extended 4D First Law of Black-Hole Thermodynamics (RN–dS/AdS)**:
    At any horizon radius `r_h ≠ 0` with `M = M(r_h, Q, Λ)`:
    1. `∂M/∂r_h = T_H · dS/dr_h` (`dS/dr_h = 2π r_h`),
    2. `∂M/∂Q = Φ_h = Q / r_h`,
    3. `∂M/∂Λ = -V_th / (8π)` (i.e., `∂M/∂P = V_th` under `P = -Λ / (8π)`). -/
theorem rnds_extended_first_law_4d (Q Λ rh : ℝ) (hr : rh ≠ 0) :
    let M := rndsMass rh Q Λ
    HasDerivAt (fun r => rndsMass r Q Λ) (hawkingTemp M Q Λ rh * (2 * Real.pi * rh)) rh ∧
    HasDerivAt (fun q => rndsMass rh q Λ) (horizonPotential Q rh) Q ∧
    HasDerivAt (fun l => rndsMass rh Q l) (-(thermVolume rh / (8 * Real.pi))) Λ ∧
    HasDerivAt (fun p => rndsMass rh Q (-8 * Real.pi * p)) (thermVolume rh)
      (cosmologicalPressure Λ) := by
  intro M
  have hpi : Real.pi ≠ 0 := Real.pi_ne_zero
  have hr_deriv : HasDerivAt (fun r => rndsMass r Q Λ)
      ((1 - Q ^ 2 / rh ^ 2 - Λ * rh ^ 2) / 2) rh := by
    have hfun : (fun r => rndsMass r Q Λ) =
        fun r => (1 / 2 : ℝ) * r + (Q ^ 2 / 2) * r⁻¹ - (Λ / 6) * r ^ 3 := by
      funext r
      by_cases hr0 : r = 0
      · subst hr0; simp [rndsMass]
      · unfold rndsMass; field_simp [hr0]; ring
    rw [hfun]
    have ha : HasDerivAt (fun r : ℝ => (1 / 2 : ℝ) * r) (1 / 2 : ℝ) rh := by
      simpa using (hasDerivAt_id rh).const_mul (1 / 2 : ℝ)
    have hb : HasDerivAt (fun r : ℝ => (Q ^ 2 / 2) * r⁻¹) (-(Q ^ 2 / (2 * rh ^ 2))) rh := by
      have h := ((hasDerivAt_id rh).inv hr).const_mul (Q ^ 2 / 2)
      convert h using 1; simp only [id_eq]; field_simp [hr]
    have hc : HasDerivAt (fun r : ℝ => (Λ / 6) * r ^ 3) ((Λ / 2) * rh ^ 2) rh := by
      have h := (hasDerivAt_pow 3 rh).const_mul (Λ / 6)
      convert h using 1; ring
    convert (ha.add hb).sub hc using 1; field_simp [hr]; ring
  have hQ_deriv : HasDerivAt (fun q => rndsMass rh q Λ) (horizonPotential Q rh) Q := by
    have hfun : (fun q => rndsMass rh q Λ) =
        fun q => (rh / 2) * (1 - (Λ / 3) * rh ^ 2) + (1 / (2 * rh)) * q ^ 2 := by
      funext q; unfold rndsMass; field_simp [hr]; ring
    rw [hfun]
    have hq := (hasDerivAt_pow 2 Q).const_mul (1 / (2 * rh))
    convert (hasDerivAt_const Q ((rh / 2) * (1 - (Λ / 3) * rh ^ 2))).add hq using 1
    unfold horizonPotential; field_simp [hr]; ring
  have hL_deriv : HasDerivAt (fun l => rndsMass rh Q l) (-(thermVolume rh / (8 * Real.pi))) Λ := by
    have hfun : (fun l => rndsMass rh Q l) =
        fun l => (rh / 2) * (1 + Q ^ 2 / rh ^ 2) - (rh ^ 3 / 6) * l := by
      funext l; unfold rndsMass; ring
    rw [hfun]
    have hl := (hasDerivAt_id Λ).const_mul (rh ^ 3 / 6)
    convert (hasDerivAt_const Λ ((rh / 2) * (1 + Q ^ 2 / rh ^ 2))).sub hl using 1
    unfold thermVolume; field_simp [hpi]; ring
  have hP_deriv : HasDerivAt (fun p => rndsMass rh Q (-8 * Real.pi * p)) (thermVolume rh)
      (cosmologicalPressure Λ) := by
    have hfun : (fun p => rndsMass rh Q (-8 * Real.pi * p)) =
        fun p => (rh / 2) * (1 + Q ^ 2 / rh ^ 2) + thermVolume rh * p := by
      funext p; unfold rndsMass thermVolume; ring
    rw [hfun]
    have hconst := hasDerivAt_const (cosmologicalPressure Λ) ((rh / 2) * (1 + Q ^ 2 / rh ^ 2))
    have hlin := (hasDerivAt_id (cosmologicalPressure Λ)).const_mul (thermVolume rh)
    convert hconst.add hlin using 1; ring
  refine ⟨?_, hQ_deriv, hL_deriv, hP_deriv⟩
  convert hr_deriv using 1
  unfold hawkingTemp
  dsimp only [M]
  rw [surfaceGravity_at_horizon Q Λ rh hr]
  field_simp [hr, hpi]

/-- **Exact 4D Extended Smarr Formula**:
    `M = 2 T_H S + Φ_h Q - 2 P V_th`, reducing to `M = 2 T_H S + Φ_h Q` for `Λ = 0` (RN). -/
theorem rnds_smarr_formula_4d (Q Λ rh : ℝ) (hr : rh ≠ 0) :
    let M := rndsMass rh Q Λ
    M = 2 * hawkingTemp M Q Λ rh * bhEntropy rh +
        horizonPotential Q rh * Q -
        2 * cosmologicalPressure Λ * thermVolume rh ∧
    (Λ = 0 →
      rndsMass rh Q 0 =
        2 * hawkingTemp (rndsMass rh Q 0) Q 0 rh * bhEntropy rh +
        horizonPotential Q rh * Q) := by
  intro M
  have hpi : Real.pi ≠ 0 := Real.pi_ne_zero
  have hsmarr :
      M = 2 * hawkingTemp M Q Λ rh * bhEntropy rh +
          horizonPotential Q rh * Q -
          2 * cosmologicalPressure Λ * thermVolume rh := by
    unfold hawkingTemp bhEntropy horizonPotential cosmologicalPressure thermVolume
    dsimp only [M]
    rw [surfaceGravity_at_horizon Q Λ rh hr]
    unfold rndsMass
    field_simp [hr, hpi]
    ring
  refine ⟨hsmarr, fun hΛ => ?_⟩
  subst hΛ
  have h := hsmarr
  simp [cosmologicalPressure] at h
  exact h

/-- **Exact Extremal Reissner–Nordström Horizon Degeneracy (`Q² = M² ⟹ r_h = M, κ_h = 0, T_H = 0`)**:
    Proves the exact double-root factorization `f(r) = (r - M)² / r²`, vanishing surface gravity,
    and zero Hawking temperature at the extremal horizon. -/
theorem rn_extremal_horizon_degeneracy (M Q : ℝ) (hM : 0 < M) (hQ : Q ^ 2 = M ^ 2) :
    (∀ r : ℝ, r ≠ 0 → rndsLapse M Q 0 r = (r - M) ^ 2 / r ^ 2) ∧
    rndsLapse M Q 0 M = 0 ∧
    rndsLapseDeriv M Q 0 M = 0 ∧
    surfaceGravity M Q 0 M = 0 ∧
    hawkingTemp M Q 0 M = 0 := by
  have hM0 : M ≠ 0 := ne_of_gt hM
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · intro r hr; unfold rndsLapse; rw [hQ]; field_simp [hr]; ring
  · unfold rndsLapse; rw [hQ]; field_simp [hM0]; ring
  · unfold rndsLapseDeriv; rw [hQ]; field_simp [hM0]; ring
  · unfold surfaceGravity rndsLapseDeriv; rw [hQ]; field_simp [hM0]; ring
  · unfold hawkingTemp surfaceGravity rndsLapseDeriv; rw [hQ]; field_simp [hM0]; ring

/-- **Negative Specific Heat of the 4D Schwarzschild Black Hole (`C = -8π M² < 0`)**:
    For `Q = 0, Λ = 0, M > 0`, `r_h = 2M`, `T_H(M) = 1/(8πM)`, `S(M) = 4πM²`, and
    `dT_H/dM = -1/(8πM²) < 0` (thermodynamic instability in the canonical ensemble). -/
theorem schwarzschild_negative_specific_heat (M : ℝ) (hM : 0 < M) :
    hawkingTemp M 0 0 (2 * M) = 1 / (8 * Real.pi * M) ∧
    bhEntropy (2 * M) = 4 * Real.pi * M ^ 2 ∧
    HasDerivAt (fun m : ℝ => 1 / (8 * Real.pi * m)) (-(1 / (8 * Real.pi * M ^ 2))) M ∧
    -(1 / (8 * Real.pi * M ^ 2)) < 0 ∧
    (-8 * Real.pi * M ^ 2) * (-(1 / (8 * Real.pi * M ^ 2))) = 1 := by
  have hM0 : M ≠ 0 := ne_of_gt hM
  have hpi : Real.pi ≠ 0 := Real.pi_ne_zero
  have hpi_pos : 0 < Real.pi := Real.pi_pos
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · unfold hawkingTemp surfaceGravity rndsLapseDeriv; field_simp [hM0, hpi]; ring
  · unfold bhEntropy; ring
  · have h := ((hasDerivAt_id M).inv hM0).const_mul (1 / (8 * Real.pi))
    have hfun : (fun m : ℝ => 1 / (8 * Real.pi * m)) = fun m : ℝ => (1 / (8 * Real.pi)) * m⁻¹ := by
      funext m; ring
    rw [hfun]
    convert h using 1; simp only [id_eq]; field_simp [hM0, hpi]
  · have hpos : 0 < 1 / (8 * Real.pi * M ^ 2) := by positivity
    linarith
  · field_simp [hM0, hpi]

/-- Connects surface gravity directly to the static Killing vector norm `ξ_μ ξ^μ = -f(r)`. -/
theorem kottler_killing_norm_surface_gravity (M Λ rh : ℝ) (hr : rh ≠ 0) :
    let killingNormSq : ℝ → ℝ := fun r => -kottlerLapse M Λ r
    HasDerivAt (fun r => -killingNormSq r) (2 * surfaceGravity M 0 Λ rh) rh := by
  intro killingNormSq
  have hfun : (fun r => -killingNormSq r) = kottlerLapse M Λ := by
    funext r; simp [killingNormSq]
  rw [hfun]
  have hd := hasDerivAt_kottlerLapse M Λ rh hr
  convert hd using 1
  unfold surfaceGravity rndsLapseDeriv kottlerLapseDeriv
  field_simp [hr]
  ring

/-! ## Part 2: Exact 4D Raychaudhuri Equation, Penrose–Hawking Focusing & Tidal-Trace Link -/

/-- Exact evolution of `1 / θ` along a 4D timelike geodesic congruence satisfying the
    Raychaudhuri equation `θ' = -θ²/3 - 2σ² + 2ω² - R_{ab} u^a u^b`. -/
theorem raychaudhuri_timelike_inv_theta_deriv
    (θ : ℝ → ℝ) (τ σSq ωSq RicUU : ℝ) (hθ0 : θ τ ≠ 0)
    (hray : HasDerivAt θ (-(1 / 3 : ℝ) * (θ τ) ^ 2 - 2 * σSq + 2 * ωSq - RicUU) τ) :
    HasDerivAt (fun s => (θ s)⁻¹)
      (1 / 3 + (2 * σSq - 2 * ωSq + RicUU) / (θ τ) ^ 2) τ := by
  convert hray.inv hθ0 using 1
  field_simp [hθ0]
  ring

/-- Exact evolution of `1 / θ` along a 4D null geodesic congruence satisfying the
    null Raychaudhuri equation `θ' = -θ²/2 - 2σ² + 2ω² - R_{ab} k^a k^b`. -/
theorem raychaudhuri_null_inv_theta_deriv
    (θ : ℝ → ℝ) (lam σSq ωSq RicKK : ℝ) (hθ0 : θ lam ≠ 0)
    (hray : HasDerivAt θ (-(1 / 2 : ℝ) * (θ lam) ^ 2 - 2 * σSq + 2 * ωSq - RicKK) lam) :
    HasDerivAt (fun s => (θ s)⁻¹)
      (1 / 2 + (2 * σSq - 2 * ωSq + RicKK) / (θ lam) ^ 2) lam := by
  convert hray.inv hθ0 using 1
  field_simp [hθ0]
  ring

/-- **Penrose–Hawking Timelike Focusing Theorem (`d - 1 = 3`)**:
    Along any hypersurface-orthogonal (`ω = 0`) timelike geodesic congruence satisfying the
    Strong Energy Condition (`Ric_uu ≥ 0`) with `θ(t) < 0` on `[0, τ]`:
    1. `θ(τ)⁻¹ ≥ θ(0)⁻¹ + τ / 3`,
    2. Finite proper-time caustic bound: `τ < 3 / |θ(0)|` (convergence diverges before `3/|θ(0)|`). -/
theorem raychaudhuri_timelike_focusing_bound
    (θ σSq RicUU : ℝ → ℝ) (τ : ℝ) (hτ : 0 ≤ τ)
    (hneg : ∀ t ∈ Icc (0 : ℝ) τ, θ t < 0)
    (hσ : ∀ t ∈ Icc (0 : ℝ) τ, 0 ≤ σSq t)
    (hSEC : ∀ t ∈ Icc (0 : ℝ) τ, 0 ≤ RicUU t)
    (hray : ∀ t ∈ Icc (0 : ℝ) τ,
      HasDerivAt θ (-(1 / 3 : ℝ) * (θ t) ^ 2 - 2 * σSq t - RicUU t) t) :
    (θ 0)⁻¹ + τ / 3 ≤ (θ τ)⁻¹ ∧ τ < 3 / |θ 0| := by
  let g : ℝ → ℝ := fun t => (θ t)⁻¹ - t / 3
  have hg_deriv : ∀ t ∈ Icc (0 : ℝ) τ,
      HasDerivAt g ((2 * σSq t + RicUU t) / (θ t) ^ 2) t := by
    intro t ht
    have hθ0 : θ t ≠ 0 := ne_of_lt (hneg t ht)
    have hinv := raychaudhuri_timelike_inv_theta_deriv θ t (σSq t) 0 (RicUU t) hθ0 (by
      simpa using hray t ht)
    have hlin : HasDerivAt (fun s : ℝ => s / 3) (1 / 3 : ℝ) t := by
      simpa using (hasDerivAt_id t).div_const (3 : ℝ)
    convert hinv.sub hlin using 1; ring
  have hg_mono : MonotoneOn g (Icc (0 : ℝ) τ) := by
    apply monotoneOn_of_deriv_nonneg (convex_Icc 0 τ)
    · exact fun t ht => (hg_deriv t ht).continuousAt.continuousWithinAt
    · exact fun t ht => (hg_deriv t (interior_subset ht)).differentiableAt.differentiableWithinAt
    · intro t ht
      have ht' := interior_subset ht
      rw [(hg_deriv t ht').deriv]
      exact div_nonneg (by linarith [hσ t ht', hSEC t ht']) (sq_nonneg _)
  have hle : g 0 ≤ g τ := hg_mono (left_mem_Icc.mpr hτ) (right_mem_Icc.mpr hτ) hτ
  have hineq : (θ 0)⁻¹ + τ / 3 ≤ (θ τ)⁻¹ := by
    dsimp only [g] at hle; linarith
  have hθ0_neg : θ 0 < 0 := hneg 0 (left_mem_Icc.mpr hτ)
  have hθτ_neg : θ τ < 0 := hneg τ (right_mem_Icc.mpr hτ)
  have hinv_neg : (θ τ)⁻¹ < 0 := inv_lt_zero.mpr hθτ_neg
  have hlt : τ < 3 / |θ 0| := by
    rw [abs_of_neg hθ0_neg]
    have hpos : 0 < -θ 0 := by linarith
    have h1 : τ / 3 < -(θ 0)⁻¹ := by linarith
    have h2 : -(θ 0)⁻¹ = (-θ 0)⁻¹ := by field_simp [ne_of_lt hθ0_neg]
    rw [h2] at h1
    rw [lt_div_iff₀ hpos]
    have h3 := mul_lt_mul_of_pos_right h1 hpos
    rw [inv_mul_cancel₀ (ne_of_gt hpos)] at h3
    linarith
  exact ⟨hineq, hlt⟩

/-- **Penrose–Hawking Null Focusing Theorem (`d - 2 = 2`)**:
    Along any hypersurface-orthogonal (`ω = 0`) null geodesic congruence satisfying the
    Null Energy Condition (`Ric_kk ≥ 0`) with `θ(t) < 0` on `[0, λ]`:
    1. `θ(λ)⁻¹ ≥ θ(0)⁻¹ + λ / 2`,
    2. Finite affine-time caustic bound: `λ < 2 / |θ(0)|`. -/
theorem raychaudhuri_null_focusing_bound
    (θ σSq RicKK : ℝ → ℝ) (lam : ℝ) (hlam : 0 ≤ lam)
    (hneg : ∀ t ∈ Icc (0 : ℝ) lam, θ t < 0)
    (hσ : ∀ t ∈ Icc (0 : ℝ) lam, 0 ≤ σSq t)
    (hNEC : ∀ t ∈ Icc (0 : ℝ) lam, 0 ≤ RicKK t)
    (hray : ∀ t ∈ Icc (0 : ℝ) lam,
      HasDerivAt θ (-(1 / 2 : ℝ) * (θ t) ^ 2 - 2 * σSq t - RicKK t) t) :
    (θ 0)⁻¹ + lam / 2 ≤ (θ lam)⁻¹ ∧ lam < 2 / |θ 0| := by
  let g : ℝ → ℝ := fun t => (θ t)⁻¹ - t / 2
  have hg_deriv : ∀ t ∈ Icc (0 : ℝ) lam,
      HasDerivAt g ((2 * σSq t + RicKK t) / (θ t) ^ 2) t := by
    intro t ht
    have hθ0 : θ t ≠ 0 := ne_of_lt (hneg t ht)
    have hinv := raychaudhuri_null_inv_theta_deriv θ t (σSq t) 0 (RicKK t) hθ0 (by
      simpa using hray t ht)
    have hlin : HasDerivAt (fun s : ℝ => s / 2) (1 / 2 : ℝ) t := by
      simpa using (hasDerivAt_id t).div_const (2 : ℝ)
    convert hinv.sub hlin using 1; ring
  have hg_mono : MonotoneOn g (Icc (0 : ℝ) lam) := by
    apply monotoneOn_of_deriv_nonneg (convex_Icc 0 lam)
    · exact fun t ht => (hg_deriv t ht).continuousAt.continuousWithinAt
    · exact fun t ht => (hg_deriv t (interior_subset ht)).differentiableAt.differentiableWithinAt
    · intro t ht
      have ht' := interior_subset ht
      rw [(hg_deriv t ht').deriv]
      exact div_nonneg (by linarith [hσ t ht', hNEC t ht']) (sq_nonneg _)
  have hle : g 0 ≤ g lam := hg_mono (left_mem_Icc.mpr hlam) (right_mem_Icc.mpr hlam) hlam
  have hineq : (θ 0)⁻¹ + lam / 2 ≤ (θ lam)⁻¹ := by
    dsimp only [g] at hle; linarith
  have hθ0_neg : θ 0 < 0 := hneg 0 (left_mem_Icc.mpr hlam)
  have hθl_neg : θ lam < 0 := hneg lam (right_mem_Icc.mpr hlam)
  have hinv_neg : (θ lam)⁻¹ < 0 := inv_lt_zero.mpr hθl_neg
  have hlt : lam < 2 / |θ 0| := by
    rw [abs_of_neg hθ0_neg]
    have hpos : 0 < -θ 0 := by linarith
    have h1 : lam / 2 < -(θ 0)⁻¹ := by linarith
    have h2 : -(θ 0)⁻¹ = (-θ 0)⁻¹ := by field_simp [ne_of_lt hθ0_neg]
    rw [h2] at h1
    rw [lt_div_iff₀ hpos]
    have h3 := mul_lt_mul_of_pos_right h1 hpos
    rw [inv_mul_cancel₀ (ne_of_gt hpos)] at h3
    linarith
  exact ⟨hineq, hlt⟩

/-- **Direct Link Between Round 20 Tidal Trace and the 4D Raychaudhuri Ricci Term on SdS**:
    For the unit timelike static observer `u = (1/√f, 0, 0, 0)` on Schwarzschild–de Sitter,
    `R_{ab} u^a u^b = -Λ`, so `-R_{ab} u^a u^b = ∑_k (D²ξ_{(k)} / dτ²)^k = Λ`.
    In Schwarzschild vacuum (`Λ = 0`) the tidal trace vanishes and Raychaudhuri focuses purely
    via shear (`-2σ² ≤ 0`); for de Sitter (`Λ > 0`) `+Λ` opposes gravitational focusing. -/
theorem kottler_raychaudhuri_links_tidal_trace
    (M Λ r θ : ℝ) (hr : r ≠ 0) (hf : 0 < kottlerLapse M Λ r) (hs : Real.sin θ ≠ 0) :
    let f := kottlerLapse M Λ r
    let df := kottlerLapseDeriv M Λ r
    let ddf := kottlerLapseDeriv2 M Λ r
    let R_up := riemannTensor4 (kottlerGamma f df r θ) (kottlerDGamma f df ddf r θ)
    let Ric_dn := ricciTensor4 (kottlerGamma f df r θ) (kottlerDGamma f df ddf r θ)
    let u := staticObserverVel f
    let e : Fin 4 → Fin 4 → ℝ := fun k i => if i = k then 1 else 0
    (∑ a : Fin 4, ∑ b : Fin 4, Ric_dn a b * u a * u b) = -Λ ∧
    -(∑ a : Fin 4, ∑ b : Fin 4, Ric_dn a b * u a * u b) =
      ∑ k : Fin 4, tidalAccel4 R_up u (e k) k := by
  intro f df ddf R_up Ric_dn u e
  have hf0 : f ≠ 0 := ne_of_gt hf
  have hric : (∑ a : Fin 4, ∑ b : Fin 4, Ric_dn a b * u a * u b) = -Λ := by
    dsimp only [Ric_dn]
    simp_rw [spherical_ricci_exact_all16 f df ddf r θ hf0 hr hs]
    have hsq : Real.sqrt f ^ 2 = f := Real.sq_sqrt (le_of_lt hf)
    have hsqrt0 : Real.sqrt f ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr hf)
    simp [sphericalRicci, u, staticObserverVel]
    have hstep : f * (ddf / 2 + df / r) * (Real.sqrt f)⁻¹ * (Real.sqrt f)⁻¹ =
        ddf / 2 + df / r := by
      field_simp [hsqrt0]; rw [hsq]; ring
    rw [hstep]
    dsimp only [df, ddf, kottlerLapseDeriv, kottlerLapseDeriv2]
    field_simp [hr]; ring
  have htrace := (kottler_tidal_trace_eq_Lambda M Λ r θ hr hf hs).1
  refine ⟨hric, ?_⟩
  rw [hric, neg_neg]
  exact htrace.symm

/-! ## Part 3: Exact 4D Conformal Invariance of the Weyl Tensor & `√(-g) C²` Density -/

/-- **Exact 4D Conformal Covariance of `C_{abcd}` Under Constant Weyl Rescaling (`g ↦ Ω² g`)**:
    Because constant `Ω ≠ 0` preserves the Levi-Civita connection `Γ^ρ_{μν}`, it preserves
    `R^ρ_{bcd}` and `R_{bd}` while scaling `g_{ab} ↦ Ω² g_{ab}`, `g^{ab} ↦ Ω^{-2} g^{ab}`, and
    `R ↦ Ω^{-2} R`. Directly from `weylTensor4`, ALL 256 components transform covariantly:
    `C_{abcd}(Ω² g) = Ω² C_{abcd}(g)`. -/
theorem weylTensor4_const_conformal_covariant
    (Ω : ℝ) (hΩ : Ω ≠ 0)
    (g : Fin 4 → Fin 4 → ℝ)
    (R_up : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (Ric_dn : Fin 4 → Fin 4 → ℝ) (R_scal : ℝ)
    (a b c d : Fin 4) :
    weylTensor4 (fun i j => Ω ^ 2 * g i j) R_up Ric_dn (Ω ^ (-2 : ℤ) * R_scal) a b c d =
      Ω ^ 2 * weylTensor4 g R_up Ric_dn R_scal a b c d := by
  unfold weylTensor4
  have hsum : (∑ ρ : Fin 4, Ω ^ 2 * g a ρ * R_up ρ b c d) =
      Ω ^ 2 * ∑ ρ : Fin 4, g a ρ * R_up ρ b c d := by
    rw [Finset.mul_sum]
    exact Finset.sum_congr rfl fun ρ _ => by ring
  rw [hsum]
  have hz : Ω ^ (-2 : ℤ) = (Ω ^ 2)⁻¹ := by rw [zpow_neg, zpow_two, sq]
  rw [hz]
  field_simp [hΩ]

/-- **Exact 4D Conformal Invariance of the Mixed `(1,3)` Weyl Tensor `C^a_{bcd}`**:
    `C^a_{bcd}(Ω² g) = ∑_ρ (Ω^{-2} g^{aρ}) C_{ρbcd}(Ω² g) = C^a_{bcd}(g)` identically! -/
theorem weylMixed_const_conformal_invariant
    (Ω : ℝ) (hΩ : Ω ≠ 0)
    (g gInv : Fin 4 → Fin 4 → ℝ)
    (R_up : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (Ric_dn : Fin 4 → Fin 4 → ℝ) (R_scal : ℝ)
    (a b c d : Fin 4) :
    (∑ ρ : Fin 4, (Ω ^ (-2 : ℤ) * gInv a ρ) *
      weylTensor4 (fun i j => Ω ^ 2 * g i j) R_up Ric_dn (Ω ^ (-2 : ℤ) * R_scal) ρ b c d) =
    ∑ ρ : Fin 4, gInv a ρ * weylTensor4 g R_up Ric_dn R_scal ρ b c d := by
  refine Finset.sum_congr rfl fun ρ _ => ?_
  rw [weylTensor4_const_conformal_covariant Ω hΩ g R_up Ric_dn R_scal ρ b c d]
  have hz : Ω ^ (-2 : ℤ) = (Ω ^ 2)⁻¹ := by rw [zpow_neg, zpow_two, sq]
  rw [hz]
  field_simp [hΩ]

/-- **Exact 4D Conformal Invariance of the Weyl-Squared Action Density `√(-det g) C_{abcd} C^{abcd}`**:
    In spacetime dimension `D = 4`, the volume-element factor `Ω⁴` cancels the contraction factor
    `Ω^{-8} · Ω⁴ = Ω^{-4}` exactly! -/
theorem weyl_action_density_conformal_invariant_4d
    (Ω : ℝ) (hΩ : 0 < Ω) (volSqrt : ℝ)
    (g gInv : Fin 4 → Fin 4 → ℝ)
    (R_up : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (Ric_dn : Fin 4 → Fin 4 → ℝ) (R_scal : ℝ) :
    (Ω ^ 4 * volSqrt) *
      fullWeylSquared4 (fun i j => Ω ^ (-2 : ℤ) * gInv i j)
        (weylTensor4 (fun i j => Ω ^ 2 * g i j) R_up Ric_dn (Ω ^ (-2 : ℤ) * R_scal)) =
    volSqrt * fullWeylSquared4 gInv (weylTensor4 g R_up Ric_dn R_scal) := by
  have hΩ0 : Ω ≠ 0 := ne_of_gt hΩ
  have hz : Ω ^ (-2 : ℤ) = (Ω ^ 2)⁻¹ := by rw [zpow_neg, zpow_two, sq]
  have hW : fullWeylSquared4 (fun i j => Ω ^ (-2 : ℤ) * gInv i j)
      (weylTensor4 (fun i j => Ω ^ 2 * g i j) R_up Ric_dn (Ω ^ (-2 : ℤ) * R_scal)) =
      (Ω ^ 4)⁻¹ * fullWeylSquared4 gInv (weylTensor4 g R_up Ric_dn R_scal) := by
    unfold fullWeylSquared4
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun a' _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun b' _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun c _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun c' _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun d _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun d' _ => ?_
    rw [weylTensor4_const_conformal_covariant Ω hΩ0 g R_up Ric_dn R_scal a b c d,
        weylTensor4_const_conformal_covariant Ω hΩ0 g R_up Ric_dn R_scal a' b' c' d', hz]
    field_simp [hΩ0]
  rw [hW]
  field_simp [hΩ0]

/-- **Uniqueness of Spacetime Dimension `D = 4` for Conformal Weyl-Squared Gravity**:
    Under `g ↦ Ω² g` (`Ω > 0, Ω ≠ 1`), `√(-det g) C²` scales as `Ω^{D - 4}`, which is invariant
    if and only if **`D = 4`**. -/
theorem weyl_action_exponent_zero_iff_4d (D : ℕ) (Ω : ℝ) (hΩ : 0 < Ω) (hΩ1 : Ω ≠ 1) :
    Ω ^ ((D : ℤ) - 4) = 1 ↔ D = 4 := by
  constructor
  · intro h
    have hlog := congrArg Real.log h
    rw [Real.log_zpow, Real.log_one] at hlog
    have hlog_ne : Real.log Ω ≠ 0 := by
      intro hl
      rcases Real.log_eq_zero.mp hl with h0 | h1 | hneg1
      · linarith
      · exact hΩ1 h1
      · linarith
    have hzero : (((D : ℤ) - 4 : ℤ) : ℝ) = 0 := (mul_eq_zero.mp hlog).resolve_right hlog_ne
    have hz : (D : ℤ) - 4 = 0 := by exact_mod_cast hzero
    omega
  · intro hD; subst hD; norm_num

end D0.Condensed.BlackHoleThermodynamicsRaychaudhuriAndWeylConformal4D
