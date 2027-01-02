import D0.Condensed.ExactSchwarzschildDeSitter4D
import D0.Condensed.ExactFLRWCosmologyAndKretschmann4D
import D0.Condensed.CausalIsoperimetryAndEinsteinMaxwell4D
import D0.Geometry.NoncommutativeDiracPropinquity
import D0.Geometry.SpectralTruncationPropinquity
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Tactic

/-!
# Round 20: Exact 4D Geodesics (Photon Sphere `r = 3M`, ISCO `r = 6M`, Binet Perihelion Equation), Jacobi Tidal Geodesic Deviation & Coupled D0 Noncommutative Spectral Convergence + Causal Isoperimetry Bridge

Advances two major fronts simultaneously without hypothesis-packaging:

## Part 1: Exact 4D Equatorial Geodesics, Photon Sphere (`r = 3M`), ISCO (`r = 6M`) & Binet Orbit Equation
Directly from the machine-verified 64-component Christoffel table `kottlerGamma` (`ExactSchwarzschildDeSitter4D`):
- **`kottler_equatorial_geodesic_accel_exact`**: Evaluates `geodesicAccel4 (kottlerGamma f df r (π/2))`
  across all 4 spacetime components, proving exact equatorial-plane invariance (`a = 2` acceleration `= 0`).
- **`kottler_killing_energy_angular_conservation`**: Derives exact Killing conservation of
  energy `d/dλ (f(r) ṫ) = 0` and angular momentum `d/dλ (r² φ̇) = 0` from the `t` and `φ` geodesic equations.
- **`hasDerivAt_kottlerVeff`** & **`hasDerivAt_kottlerVeffDeriv`**: Analytic `HasDerivAt` first and
  second radial derivatives of the exact 4D effective potential `V_eff(r) = f(r) (κ + L²/r²)`.
- **`kottler_photon_sphere_3M`**: For null geodesics (`κ = 0`, `L ≠ 0`, `M > 0`, `r > 0`) on
  Schwarzschild–de Sitter, proves `V_eff'(r) = 0 ↔ r = 3M` (strictly **independent of `Λ`**) and
  `V_eff''(3M) = -2 L² / (81 M⁴) < 0` (uniquely unstable circular photon sphere).
- **`schwarzschild_isco_6M`**: For timelike circular geodesics (`κ = 1`, `Λ = 0`, `M > 0`, `r > 3M`),
  proves `V_eff'(r) = 0 ↔ L² = M r² / (r - 3M)` and on the circular branch
  `V_eff''(r) = 2 M (r - 6M) / (r³ (r - 3M))`, establishing **exact stability iff `r > 6M`** and
  **unique ISCO at `r = 6M`**.
- **`kottler_binet_orbit_equation`**: Derives the exact relativistic Binet equation
  `u'' + u = κ M / L² + 3 M u² - κ Λ / (3 L² u³)` (with exact GR perihelion-advance term `+3 M u²`)
  directly via `HasDerivAt` differentiation of the conserved radial energy equation.

## Part 2: Exact 4D Geodesic Deviation (Jacobi Tidal Equation) From All 256 Riemann Components
Directly from `riemannTensor4` (`spherical_riemann_exact_all256`, Round 18):
- **`kottler_tidal_tensor_exact`**: Evaluates the 4D Jacobi geodesic deviation equation
  `(D² ξ / dτ²)^a = -∑_{b,c,d} R^a_{bcd} u^b ξ^c u^d` for a normalized static observer
  `u = (1/√f, 0, 0, 0)` (`g_{μν} u^μ u^ν = -1`) on Schwarzschild–de Sitter across all 4 components:
  - radial stretching: `(2M / r³ + Λ / 3) ξ¹`,
  - transverse compression: `(-M / r³ + Λ / 3) ξ²` and `(-M / r³ + Λ / 3) ξ³`.
- **`kottler_tidal_trace_eq_Lambda`**: Proves that the spatial tidal trace equals `Λ` identically
  and is **strictly traceless (volume-preserving)** in Schwarzschild vacuum (`Λ = 0`).

## Part 3: End-to-End D0 Noncommutative Spectral Convergence + Twisted Operator-Norm Leibniz + 4D Causal-Collar Isoperimetry Bridge
Directly connects `D0.Geometry.NoncommutativeDiracPropinquity`,
`D0.Geometry.SpectralTruncationPropinquity`, and Round 17 `CausalIsoperimetryAndEinsteinMaxwell4D`:
- **`d0_coupled_causal_isoperimetry_and_nc_spectral_convergence`**: Couples Round 17 4D discrete
  causal-collar isoperimetry (`causal_collar_ratio_tendsto_zero`, ZERO `α < β` assumption) with
  the self-adjoint 4D Clifford–Dirac operator (`dirac4D_selfAdjoint`), true `ℓ²` operator-norm
  noncommutative Leibniz inequality (`diracOpNormLip_leibniz`), `C¹`-approximate order-isomorphism
  Connes state-space Gromov–Hausdorff convergence (`c1_approx_order_iso_gh_convergence`), and
  4D Fejér–Cesàro kernel positivity & `O(1/(N+1))` decay (`fejerKernel4D_nonneg`,
  `fejer_truncation_rate_tendsto_zero`).
- **`d0_twisted_operator_norm_leibniz_and_displacement`**: Bundles Latrémolière's isometric
  twisted operator-norm Leibniz inequality (`twistedOpNormLip_isometric_leibniz`), twist-displacement
  control (`twistedComm_vs_untwisted_bound`), and the volume-independent `ℓ²` operator-norm bound
  on `[D_L, M_f]` (`dirac4D_comm_mulScalar_l2_opNorm_bound`).

Epistemic scope: `GR_closed=false`. External physical acceptance (`0/16` obligations in
`gr_assembly`) remains open.
-/

namespace D0.Condensed.GeodesicDeviationPhotonSphereAndNCPropinquityBridge

open Real Filter Topology
open D0.Condensed.ExactSchwarzschildDeSitter4D
open D0.Condensed.ExactFLRWCosmologyAndKretschmann4D
open D0.Condensed.CausalIsoperimetryAndEinsteinMaxwell4D
open D0.Geometry.NoncommutativeDiracPropinquity
open D0.Geometry.SpectralTruncationPropinquity

/-! ## Part 1: Exact 4D Equatorial Geodesics, Photon Sphere (`r = 3M`), ISCO (`r = 6M`) & Binet Equation -/

/-- Exact 4D geodesic coordinate acceleration `-Γ^a_{μν} u^μ u^ν`. -/
def geodesicAccel4 (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ) (u : Fin 4 → ℝ) (a : Fin 4) : ℝ :=
  -∑ μ : Fin 4, ∑ ν : Fin 4, Γ a μ ν * u μ * u ν

/-- Equatorial 4-velocity `u = (dt, dr, 0, dφ)` in the equatorial plane `θ = π/2`. -/
def eqVel (dt dr dφ : ℝ) (a : Fin 4) : ℝ :=
  if a = 0 then dt
  else if a = 1 then dr
  else if a = 3 then dφ
  else 0

/-- **Exact 4-Component Equatorial Geodesic Acceleration on Static Spherical 4D Metrics**:
    Directly evaluates `-Γ^a_{μν} u^μ u^ν` from `kottlerGamma f df r (π/2)` across all 4 components,
    including exact equatorial-plane invariance (`a = 2` acceleration identically `0`). -/
theorem kottler_equatorial_geodesic_accel_exact
    (f df r dt dr dφ : ℝ) (hf : f ≠ 0) (hr : r ≠ 0) (a : Fin 4) :
    geodesicAccel4 (kottlerGamma f df r (Real.pi / 2)) (eqVel dt dr dφ) a =
      if a = 0 then -(df / f) * dt * dr
      else if a = 1 then -(1 / 2 : ℝ) * f * df * dt ^ 2 + (df / (2 * f)) * dr ^ 2 + r * f * dφ ^ 2
      else if a = 2 then 0
      else -(2 / r) * dr * dφ := by
  fin_cases a <;>
    simp [geodesicAccel4, kottlerGamma, eqVel, Real.sin_pi_div_two, Real.cos_pi_div_two,
      Fin.sum_univ_four] <;>
    (try field_simp [hf, hr]) <;>
    ring

/-- **Exact Killing Energy & Angular Momentum Conservation From the 4D Geodesic Equations**:
    Whenever `(ddt, ddφ)` satisfy the `t` and `φ` geodesic equations on `θ = π/2`,
    - `d/dλ (f(r) ṫ) = f'(r) ṙ ṫ + f(r) ẗ = 0`,
    - `d/dλ (r² φ̇) = 2 r ṙ φ̇ + r² φ̈ = 0`. -/
theorem kottler_killing_energy_angular_conservation
    (f df r dt dr dφ ddt ddφ : ℝ) (hf : f ≠ 0) (hr : r ≠ 0)
    (h0 : ddt = geodesicAccel4 (kottlerGamma f df r (Real.pi / 2)) (eqVel dt dr dφ) 0)
    (h3 : ddφ = geodesicAccel4 (kottlerGamma f df r (Real.pi / 2)) (eqVel dt dr dφ) 3) :
    df * dr * dt + f * ddt = 0 ∧ 2 * r * dr * dφ + r ^ 2 * ddφ = 0 := by
  rw [h0, h3,
      kottler_equatorial_geodesic_accel_exact f df r dt dr dφ hf hr 0,
      kottler_equatorial_geodesic_accel_exact f df r dt dr dφ hf hr 3]
  simp only [Fin.isValue, ↓reduceIte, Fin.reduceEq]
  constructor <;> field_simp [hf, hr] <;> ring

/-- Exact 4D Schwarzschild–de Sitter radial effective potential `V_eff(r) = f(r) (κ + L²/r²)`
    (`κ = 0` for null geodesics, `κ = 1` for timelike geodesics). -/
noncomputable def kottlerVeff (M Λ κ L r : ℝ) : ℝ :=
  kottlerLapse M Λ r * (κ + L ^ 2 / r ^ 2)

/-- Analytic first radial derivative `V_eff'(r)` of the 4D effective potential. -/
noncomputable def kottlerVeffDeriv (M Λ κ L r : ℝ) : ℝ :=
  kottlerLapseDeriv M Λ r * (κ + L ^ 2 / r ^ 2) - kottlerLapse M Λ r * (2 * L ^ 2 / r ^ 3)

/-- Analytic second radial derivative `V_eff''(r)` of the 4D effective potential. -/
noncomputable def kottlerVeffDeriv2 (M Λ κ L r : ℝ) : ℝ :=
  kottlerLapseDeriv2 M Λ r * (κ + L ^ 2 / r ^ 2) -
    4 * kottlerLapseDeriv M Λ r * (L ^ 2 / r ^ 3) +
    kottlerLapse M Λ r * (6 * L ^ 2 / r ^ 4)

theorem hasDerivAt_kottlerVeff (M Λ κ L r : ℝ) (hr : r ≠ 0) :
    HasDerivAt (kottlerVeff M Λ κ L) (kottlerVeffDeriv M Λ κ L r) r := by
  unfold kottlerVeff kottlerVeffDeriv
  have hf := hasDerivAt_kottlerLapse M Λ r hr
  have hg : HasDerivAt (fun x : ℝ => κ + L ^ 2 / x ^ 2) (-(2 * L ^ 2 / r ^ 3)) r := by
    have hinv : HasDerivAt (fun x : ℝ => L ^ 2 / x ^ 2) (-(2 * L ^ 2 / r ^ 3)) r := by
      have h := ((hasDerivAt_pow 2 r).inv (pow_ne_zero 2 hr)).const_mul (L ^ 2)
      convert h using 1
      field_simp [hr]; ring
    convert (hasDerivAt_const r κ).add hinv using 1; ring
  have hmul := hf.mul hg
  convert hmul using 1
  ring

theorem hasDerivAt_kottlerVeffDeriv (M Λ κ L r : ℝ) (hr : r ≠ 0) :
    HasDerivAt (kottlerVeffDeriv M Λ κ L) (kottlerVeffDeriv2 M Λ κ L r) r := by
  unfold kottlerVeffDeriv kottlerVeffDeriv2
  have hf1 := hasDerivAt_kottlerLapse M Λ r hr
  have hf2 := hasDerivAt_kottlerLapseDeriv M Λ r hr
  have hg1 : HasDerivAt (fun x : ℝ => κ + L ^ 2 / x ^ 2) (-(2 * L ^ 2 / r ^ 3)) r := by
    have h := ((hasDerivAt_pow 2 r).inv (pow_ne_zero 2 hr)).const_mul (L ^ 2)
    have h' : HasDerivAt (fun x : ℝ => L ^ 2 / x ^ 2) (-(2 * L ^ 2 / r ^ 3)) r := by
      convert h using 1; field_simp [hr]; ring
    convert (hasDerivAt_const r κ).add h' using 1; ring
  have hg2 : HasDerivAt (fun x : ℝ => 2 * L ^ 2 / x ^ 3) (-(6 * L ^ 2 / r ^ 4)) r := by
    have h := ((hasDerivAt_pow 3 r).inv (pow_ne_zero 3 hr)).const_mul (2 * L ^ 2)
    convert h using 1; field_simp [hr]; ring
  have hsub := (hf2.mul hg1).sub (hf1.mul hg2)
  convert hsub using 1
  ring

/-- **Exact 4D Photon Sphere Uniqueness & Instability (`r = 3M`, Independent of `Λ`)**:
    For ANY mass `M > 0`, ANY cosmological constant `Λ ∈ ℝ`, ANY nonzero angular momentum `L ≠ 0`,
    and ANY radius `r > 0`:
    1. `V_eff'(r) = 2 L² (3M - r) / r⁴` (cosmological constant `Λ` cancels identically!),
    2. `V_eff'(r) = 0 ↔ r = 3M` (unique circular null geodesic radius),
    3. `V_eff''(3M) = -2 L² / (81 M⁴) < 0` (strictly unstable photon sphere). -/
theorem kottler_photon_sphere_3M (M Λ L r : ℝ) (hM : 0 < M) (hL : L ≠ 0) (hr : 0 < r) :
    kottlerVeffDeriv M Λ 0 L r = 2 * L ^ 2 * (3 * M - r) / r ^ 4 ∧
    (kottlerVeffDeriv M Λ 0 L r = 0 ↔ r = 3 * M) ∧
    kottlerVeffDeriv2 M Λ 0 L (3 * M) = -2 * L ^ 2 / (81 * M ^ 4) ∧
    kottlerVeffDeriv2 M Λ 0 L (3 * M) < 0 := by
  have hr0 : r ≠ 0 := ne_of_gt hr
  have hM0 : M ≠ 0 := ne_of_gt hM
  have hd1 : kottlerVeffDeriv M Λ 0 L r = 2 * L ^ 2 * (3 * M - r) / r ^ 4 := by
    unfold kottlerVeffDeriv kottlerLapse kottlerLapseDeriv
    field_simp [hr0]; ring
  have hd2 : kottlerVeffDeriv2 M Λ 0 L (3 * M) = -2 * L ^ 2 / (81 * M ^ 4) := by
    unfold kottlerVeffDeriv2 kottlerLapse kottlerLapseDeriv kottlerLapseDeriv2
    field_simp [hM0]; ring
  refine ⟨hd1, ?_, hd2, ?_⟩
  · rw [hd1, div_eq_zero_iff]
    have hr4 : r ^ 4 ≠ 0 := pow_ne_zero 4 hr0
    have hL2 : 2 * L ^ 2 ≠ 0 := mul_ne_zero (by norm_num) (pow_ne_zero 2 hL)
    simp only [hr4, or_false, mul_eq_zero, hL2, false_or]
    constructor <;> intro h <;> linarith
  · rw [hd2]
    have hpos : 0 < 2 * L ^ 2 / (81 * M ^ 4) := by positivity
    linarith [show -2 * L ^ 2 / (81 * M ^ 4) = -(2 * L ^ 2 / (81 * M ^ 4)) by ring]

/-- **Exact 4D Schwarzschild ISCO Uniqueness (`r = 6M`) & Orbital Stability Threshold**:
    For timelike geodesics (`κ = 1`, `Λ = 0`) around a Schwarzschild black hole (`M > 0`, `r > 3M`):
    1. Circular orbit equilibrium `V_eff'(r) = 0 ↔ L² = M r² / (r - 3M)`,
    2. On any circular orbit (`V_eff'(r) = 0`), `V_eff''(r) = 2 M (r - 6M) / (r³ (r - 3M))`,
    3. Hence circular timelike orbits are:
       - strictly stable (`V_eff''(r) > 0`) iff `r > 6M`,
       - marginally stable (`V_eff''(r) = 0`) uniquely at the **ISCO `r = 6M`**,
       - strictly unstable (`V_eff''(r) < 0`) iff `3M < r < 6M`. -/
theorem schwarzschild_isco_6M (M L r : ℝ) (hM : 0 < M) (hr3 : 3 * M < r) :
    (kottlerVeffDeriv M 0 1 L r = 0 ↔ L ^ 2 = M * r ^ 2 / (r - 3 * M)) ∧
    (kottlerVeffDeriv M 0 1 L r = 0 →
      kottlerVeffDeriv2 M 0 1 L r = 2 * M * (r - 6 * M) / (r ^ 3 * (r - 3 * M)) ∧
      (0 < kottlerVeffDeriv2 M 0 1 L r ↔ 6 * M < r) ∧
      (kottlerVeffDeriv2 M 0 1 L r = 0 ↔ r = 6 * M) ∧
      (kottlerVeffDeriv2 M 0 1 L r < 0 ↔ r < 6 * M)) := by
  have hr : 0 < r := by linarith
  have hr0 : r ≠ 0 := ne_of_gt hr
  have hsub : 0 < r - 3 * M := by linarith
  have hsub0 : r - 3 * M ≠ 0 := ne_of_gt hsub
  have hd1_eq : kottlerVeffDeriv M 0 1 L r = 2 * (M * r ^ 2 - L ^ 2 * (r - 3 * M)) / r ^ 4 := by
    unfold kottlerVeffDeriv kottlerLapse kottlerLapseDeriv
    field_simp [hr0]; ring
  have hiff : kottlerVeffDeriv M 0 1 L r = 0 ↔ L ^ 2 = M * r ^ 2 / (r - 3 * M) := by
    rw [hd1_eq, div_eq_zero_iff]
    have hr4 : r ^ 4 ≠ 0 := pow_ne_zero 4 hr0
    simp only [hr4, or_false, mul_eq_zero, OfNat.ofNat_ne_zero, false_or]
    constructor
    · intro h
      have h1 : L ^ 2 * (r - 3 * M) = M * r ^ 2 := by linarith
      rw [eq_div_iff hsub0]; exact h1
    · intro h
      have h1 : L ^ 2 * (r - 3 * M) = M * r ^ 2 := (eq_div_iff hsub0).mp h
      linarith
  refine ⟨hiff, fun hcirc => ?_⟩
  have hL2 : L ^ 2 = M * r ^ 2 / (r - 3 * M) := hiff.mp hcirc
  have hd2_eq : kottlerVeffDeriv2 M 0 1 L r = 2 * M * (r - 6 * M) / (r ^ 3 * (r - 3 * M)) := by
    unfold kottlerVeffDeriv2 kottlerLapse kottlerLapseDeriv kottlerLapseDeriv2
    rw [hL2]
    have hsub0' : -(M * 3) + r ≠ 0 := by linarith
    field_simp [hr0, hsub0]
    have hinv : (-(M * 3) + r)⁻¹ * (-(M * 3) + r) = 1 := inv_mul_cancel₀ hsub0'
    apply mul_right_cancel₀ hsub0'
    linear_combination (12 * M * r - 36 * M ^ 2) * hinv
  have hden : 0 < r ^ 3 * (r - 3 * M) := mul_pos (pow_pos hr 3) hsub
  refine ⟨hd2_eq, ?_, ?_, ?_⟩
  · rw [hd2_eq, div_pos_iff_of_pos_right hden]
    constructor
    · intro h; nlinarith
    · intro h; nlinarith
  · rw [hd2_eq, div_eq_zero_iff]
    have hden0 : r ^ 3 * (r - 3 * M) ≠ 0 := ne_of_gt hden
    have h2M0 : 2 * M ≠ 0 := by linarith
    simp only [hden0, or_false, mul_eq_zero, h2M0, false_or]
    constructor <;> intro h <;> linarith
  · rw [hd2_eq, div_neg_iff]
    constructor
    · rintro (⟨_, hneg⟩ | ⟨hneg, _⟩)
      · linarith
      · nlinarith
    · intro h
      right
      exact ⟨by nlinarith, hden⟩

/-- Normalized Binet orbit energy invariant for `u(φ) = 1 / r(φ)` on Schwarzschild–de Sitter:
    `E_Binet(u, u') = (u')² + u² - 2 M u³ + (κ / L²)(1 - 2 M u - (Λ/3) / u²) - Λ/3`. -/
noncomputable def binetEnergy (M Λ κ L u du : ℝ) : ℝ :=
  du ^ 2 + u ^ 2 - 2 * M * u ^ 3 + (κ / L ^ 2) * (1 - 2 * M * u - (Λ / 3) / u ^ 2) - Λ / 3

/-- **Exact Relativistic 4D Binet Orbit & Perihelion Equation**:
    Differentiating the conserved Binet energy `E_Binet(u(φ), u'(φ)) = const` via `HasDerivAt`
    proves that any non-circular orbit (`u'(φ) ≠ 0`, `u(φ) ≠ 0`, `L ≠ 0`) satisfies:
    `u''(φ) + u(φ) = κ M / L² + 3 M u(φ)² - κ Λ / (3 L² u(φ)³)`.
    For `κ = 1, Λ = 0`, the `+3 M u²` term is the exact General Relativistic correction to
    Newtonian gravity driving the anomalous perihelion advance; for `κ = 0`, light bending
    `u'' + u = 3 M u²` is strictly independent of `Λ`. -/
theorem kottler_binet_orbit_equation
    (M Λ κ L : ℝ) (u du : ℝ → ℝ) (φ ddu : ℝ)
    (hL : L ≠ 0) (hu0 : u φ ≠ 0)
    (hu : HasDerivAt u (du φ) φ) (hdu : HasDerivAt du ddu φ) :
    HasDerivAt (fun s => binetEnergy M Λ κ L (u s) (du s))
      (2 * du φ * (ddu + u φ - 3 * M * (u φ) ^ 2 - κ * M / L ^ 2 +
        κ * Λ / (3 * L ^ 2 * (u φ) ^ 3))) φ ∧
    (HasDerivAt (fun s => binetEnergy M Λ κ L (u s) (du s)) 0 φ → du φ ≠ 0 →
      ddu + u φ = κ * M / L ^ 2 + 3 * M * (u φ) ^ 2 - κ * Λ / (3 * L ^ 2 * (u φ) ^ 3)) := by
  have h1 : HasDerivAt (fun s => (du s) ^ 2) (2 * du φ ^ (2 - 1) * ddu) φ := hdu.pow 2
  have h2 : HasDerivAt (fun s => (u s) ^ 2) (2 * u φ ^ (2 - 1) * du φ) φ := hu.pow 2
  have h3 : HasDerivAt (fun s => 2 * M * (u s) ^ 3) (2 * M * (3 * u φ ^ (3 - 1) * du φ)) φ :=
    (hu.pow 3).const_mul (2 * M)
  have h4 : HasDerivAt (fun s => (κ / L ^ 2) * (1 - 2 * M * u s - (Λ / 3) / (u s) ^ 2))
      ((κ / L ^ 2) * (0 - 2 * M * du φ -
        (Λ / 3) * (-(2 * u φ ^ (2 - 1) * du φ) / ((u φ) ^ 2) ^ 2))) φ := by
    have hlin := hu.const_mul (2 * M)
    have hinv : HasDerivAt (fun s => (Λ / 3) / (u s) ^ 2)
        ((Λ / 3) * (-(2 * u φ ^ (2 - 1) * du φ) / ((u φ) ^ 2) ^ 2)) φ := by
      have h := ((hu.pow 2).inv (pow_ne_zero 2 hu0)).const_mul (Λ / 3)
      simpa [div_eq_mul_inv] using h
    exact (((hasDerivAt_const φ (1 : ℝ)).sub hlin).sub hinv).const_mul (κ / L ^ 2)
  have htot := (((h1.add h2).sub h3).add h4).sub (hasDerivAt_const φ (Λ / 3))
  have hderiv : HasDerivAt (fun s => binetEnergy M Λ κ L (u s) (du s))
      (2 * du φ * (ddu + u φ - 3 * M * (u φ) ^ 2 - κ * M / L ^ 2 +
        κ * Λ / (3 * L ^ 2 * (u φ) ^ 3))) φ := by
    convert htot using 1
    field_simp [hL, hu0]; ring
  refine ⟨hderiv, fun hzero hdu0 => ?_⟩
  have heq := hderiv.unique hzero
  have hfac : 2 * du φ ≠ 0 := mul_ne_zero (by norm_num) hdu0
  have hinner : ddu + u φ - 3 * M * (u φ) ^ 2 - κ * M / L ^ 2 +
      κ * Λ / (3 * L ^ 2 * (u φ) ^ 3) = 0 := by
    rcases mul_eq_zero.mp heq with h | h
    · exact absurd h hfac
    · exact h
  linarith

/-! ## Part 2: Exact 4D Geodesic Deviation (Jacobi Tidal Equation) From All 256 Riemann Components -/

/-- Exact 4D Jacobi geodesic deviation (tidal acceleration) operator
    `(D² ξ / dτ²)^a = -∑_{b,c,d} R^a_{bcd} u^b ξ^c u^d`. -/
def tidalAccel4 (R : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (u ξ : Fin 4 → ℝ) (a : Fin 4) : ℝ :=
  -∑ b : Fin 4, ∑ c : Fin 4, ∑ d : Fin 4, R a b c d * u b * ξ c * u d

/-- Unit timelike static observer 4-velocity `u = (1 / √f, 0, 0, 0)`. -/
noncomputable def staticObserverVel (f : ℝ) (a : Fin 4) : ℝ :=
  if a = 0 then 1 / Real.sqrt f else 0

/-- Exact timelike normalization `g_{μν} u^μ u^ν = -1` for a static observer with `f > 0`. -/
theorem staticObserverVel_timelike_unit (f r θ : ℝ) (hf : 0 < f) :
    ∑ μ : Fin 4, ∑ ν : Fin 4,
      kottlerMetric f r θ μ ν * staticObserverVel f μ * staticObserverVel f ν = -1 := by
  have hsq : Real.sqrt f ^ 2 = f := Real.sq_sqrt (le_of_lt hf)
  have hsqrt0 : Real.sqrt f ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr hf)
  simp [kottlerMetric, staticObserverVel]
  field_simp [hsqrt0]
  rw [hsq]

/-- **Exact 4D Jacobi Tidal Tensor on Schwarzschild–de Sitter (All 4 Components)**:
    Directly contracts the full 256-component `riemannTensor4` with a normalized static observer
    `u = (1/√f, 0, 0, 0)` and arbitrary deviation vector `ξ : Fin 4 → ℝ`:
    - `a = 0`: `0` (orthogonality to observer 4-velocity),
    - `a = 1`: `(2M / r³ + Λ / 3) ξ¹` (radial tidal stretching / spaghettification),
    - `a = 2`: `(-M / r³ + Λ / 3) ξ²` (transverse `θ` tidal compression + cosmic expansion),
    - `a = 3`: `(-M / r³ + Λ / 3) ξ³` (transverse `φ` tidal compression + cosmic expansion). -/
theorem kottler_tidal_tensor_exact
    (M Λ r θ : ℝ) (hr : r ≠ 0) (hf : 0 < kottlerLapse M Λ r) (hs : Real.sin θ ≠ 0)
    (ξ : Fin 4 → ℝ) (a : Fin 4) :
    let f := kottlerLapse M Λ r
    let df := kottlerLapseDeriv M Λ r
    let ddf := kottlerLapseDeriv2 M Λ r
    let R := riemannTensor4 (kottlerGamma f df r θ) (kottlerDGamma f df ddf r θ)
    tidalAccel4 R (staticObserverVel f) ξ a =
      if a = 0 then 0
      else if a = 1 then (2 * M / r ^ 3 + Λ / 3) * ξ 1
      else if a = 2 then (-M / r ^ 3 + Λ / 3) * ξ 2
      else (-M / r ^ 3 + Λ / 3) * ξ 3 := by
  intro f df ddf R
  have hf0 : f ≠ 0 := ne_of_gt hf
  have hsq : Real.sqrt f ^ 2 = f := Real.sq_sqrt (le_of_lt hf)
  have hsqrt0 : Real.sqrt f ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr hf)
  dsimp only [tidalAccel4, R]
  simp_rw [spherical_riemann_exact_all256 f df ddf r θ hf0 hr hs]
  fin_cases a <;>
    simp [sphericalRiemann, staticObserverVel, Fin.sum_univ_four]
  · have hstep : -(f * ddf / 2 * (Real.sqrt f)⁻¹ * ξ 1 * (Real.sqrt f)⁻¹) = -(ddf / 2) * ξ 1 := by
      field_simp [hsqrt0]
      rw [hsq]; ring
    rw [hstep]
    dsimp only [ddf, kottlerLapseDeriv2]
    field_simp [hr]; ring
  · have hstep : -(f * df / (2 * r) * (Real.sqrt f)⁻¹ * ξ 2 * (Real.sqrt f)⁻¹) = -(df / (2 * r)) * ξ 2 := by
      field_simp [hsqrt0, hr]
      rw [hsq]; ring
    rw [hstep]
    dsimp only [df, kottlerLapseDeriv]
    field_simp [hr]; ring
  · have hstep : -(f * df / (2 * r) * (Real.sqrt f)⁻¹ * ξ 3 * (Real.sqrt f)⁻¹) = -(df / (2 * r)) * ξ 3 := by
      field_simp [hsqrt0, hr]
      rw [hsq]; ring
    rw [hstep]
    dsimp only [df, kottlerLapseDeriv]
    field_simp [hr]; ring

/-- **Exact Tidal Trace Identity (`tr(Tidal) = Λ`) & Volume-Preserving Schwarzschild Vacuum (`Λ = 0`)**:
    Summing the three spatial tidal eigenvalues `(2M/r³ + Λ/3) + (-M/r³ + Λ/3) + (-M/r³ + Λ/3)`
    equals `Λ` identically — and equals `0` in Schwarzschild vacuum (`Λ = 0`), proving that
    pure Weyl vacuum gravity distorts shapes while strictly preserving local 3-volume! -/
theorem kottler_tidal_trace_eq_Lambda
    (M Λ r θ : ℝ) (hr : r ≠ 0) (hf : 0 < kottlerLapse M Λ r) (hs : Real.sin θ ≠ 0) :
    let f := kottlerLapse M Λ r
    let df := kottlerLapseDeriv M Λ r
    let ddf := kottlerLapseDeriv2 M Λ r
    let R := riemannTensor4 (kottlerGamma f df r θ) (kottlerDGamma f df ddf r θ)
    let u := staticObserverVel f
    let e : Fin 4 → Fin 4 → ℝ := fun k i => if i = k then 1 else 0
    (∑ k : Fin 4, tidalAccel4 R u (e k) k) = Λ ∧
    (Λ = 0 → (∑ k : Fin 4, tidalAccel4 R u (e k) k) = 0) := by
  intro f df ddf R u e
  have h0 := kottler_tidal_tensor_exact M Λ r θ hr hf hs (e 0) 0
  have h1 := kottler_tidal_tensor_exact M Λ r θ hr hf hs (e 1) 1
  have h2 := kottler_tidal_tensor_exact M Λ r θ hr hf hs (e 2) 2
  have h3 := kottler_tidal_tensor_exact M Λ r θ hr hf hs (e 3) 3
  have hsum : (∑ k : Fin 4, tidalAccel4 R u (e k) k) = Λ := by
    rw [Fin.sum_univ_four]
    dsimp only [R, u, f, df, ddf] at h0 h1 h2 h3 ⊢
    rw [h0, h1, h2, h3]
    simp only [e, Fin.isValue, ↓reduceIte, Fin.reduceEq, mul_one]
    ring
  exact ⟨hsum, fun hΛ => by rw [hsum, hΛ]⟩

/-! ## Part 3: End-to-End D0 Noncommutative Spectral Convergence + Twisted Operator-Norm Leibniz + 4D Causal-Collar Isoperimetry Bridge -/

/-- **Coupled D0 Bridge: 4D Causal-Collar Isoperimetry + Noncommutative 4D Dirac Operator-Norm
    Leibniz + `C¹`-Approximate Order-Isomorphism Gromov–Hausdorff Convergence**:
    Directly couples Round 17 4D discrete causal-collar isoperimetry (`causal_collar_ratio_tendsto_zero`,
    ZERO `α < β` assumption) with D0's clean noncommutative spectral triple stack
    (`NoncommutativeDiracPropinquity` + `SpectralTruncationPropinquity`):
    1. Exact 4D Hermitian Clifford algebra `{γ_μ, γ_ν} = 2 δ_{μν} I₄` & formal self-adjointness
       of `dirac4D L` on `ℓ²((ZMod L)⁴, ℂ⁴)`,
    2. True `ℓ²` operator-norm noncommutative Leibniz inequality
       `‖[D_L, A ∘ B]‖_op ≤ ‖[D_L, A]‖_op ‖B‖_op + ‖A‖_op ‖[D_L, B]‖_op`,
    3. For ANY sequence of spectral truncations `T_n` of a Lip-normed operator system `S` equipped
       with `C¹`-approximate order isomorphisms `iso n` of defect `ε n → 0`, ANY local causal
       stencil radius `r : ℕ`, ANY Fejér constant `C ≥ 0`, and ANY `δ > 0`, a SINGLE coupled
       threshold `N₀ > 0` above which for ALL `n ≥ N₀`:
       - the 4D discrete causal-collar ratio `< δ` (discharging `hdecay` without `α < β`),
       - the Connes state-space Gromov–Hausdorff correspondence distortion `< δ`,
       - the 4D Fejér–Cesàro kernel is nonnegative and its `O(1/(n+1))` truncation defect `< δ`. -/
theorem d0_coupled_causal_isoperimetry_and_nc_spectral_convergence
    (S : LipSystem) (T : ℕ → LipSystem) (ε : ℕ → ℝ)
    (iso : ∀ n, C1ApproxOrderIso S (T n) (ε n))
    (hε_zero : Tendsto ε atTop (𝓝 0))
    (r : ℕ) (C : ℝ) (hC : 0 ≤ C) (δ : ℝ) (hδ : 0 < δ) :
    (∀ μ ν : Fin 4,
      euclidGamma μ * euclidGamma ν + euclidGamma ν * euclidGamma μ =
        if μ = ν then (2 : ℂ) • (1 : Matrix (Fin 4) (Fin 4) ℂ) else 0) ∧
    (∀ (L : ℕ) [NeZero L] (φ ψ : DiracHilbert L),
      diracInner L φ (dirac4D L ψ) = diracInner L (dirac4D L φ) ψ) ∧
    (∀ (L : ℕ) [NeZero L] (A B : DiracSpace L →L[ℂ] DiracSpace L),
      diracOpNormLip L (A.comp B) ≤
        diracOpNormLip L A * ‖B‖ + ‖A‖ * diracOpNormLip L B) ∧
    (∃ N₀ : ℕ, 0 < N₀ ∧ ∀ n : ℕ, N₀ ≤ n →
      ((boundaryCollar4 n r).card : ℝ) / (Fintype.card (Grid4 n) : ℝ) < δ ∧
      (∀ {φ₁ φ₂ : S.State} {ψ₁ ψ₂ : (T n).State},
        c1Correspondence (iso n) φ₁ ψ₁ → c1Correspondence (iso n) φ₂ ψ₂ →
        |connesDist S φ₁ φ₂ - connesDist (T n) ψ₁ ψ₂| < δ) ∧
      (∀ θ : Fin 4 → ℝ, 0 ≤ fejerKernel4D n θ) ∧
      C / (n + 1 : ℝ) < δ) := by
  refine ⟨euclidGamma_clifford, fun L _ φ ψ => dirac4D_selfAdjoint L φ ψ,
    fun L _ A B => diracOpNormLip_leibniz L A B, ?_⟩
  have hCollar := (Metric.tendsto_atTop.mp (causal_collar_ratio_tendsto_zero r)) δ hδ
  rcases hCollar with ⟨N₁, hN₁⟩
  rcases c1_approx_order_iso_gh_convergence S T ε iso hε_zero δ hδ with ⟨N₂, hN₂⟩
  have hFejer := (Metric.tendsto_atTop.mp (fejer_truncation_rate_tendsto_zero C)) δ hδ
  rcases hFejer with ⟨N₃, hN₃⟩
  refine ⟨max (max (max N₁ N₂) N₃) 1, by omega, fun n hn => ?_⟩
  have hn1 : N₁ ≤ n := le_trans (le_trans (le_trans (le_max_left N₁ N₂) (le_max_left _ N₃)) (le_max_left _ 1)) hn
  have hn2 : N₂ ≤ n := le_trans (le_trans (le_trans (le_max_right N₁ N₂) (le_max_left _ N₃)) (le_max_left _ 1)) hn
  have hn3 : N₃ ≤ n := le_trans (le_trans (le_max_right _ N₃) (le_max_left _ 1)) hn
  have hc : ((boundaryCollar4 n r).card : ℝ) / (Fintype.card (Grid4 n) : ℝ) < δ := by
    have hdist := hN₁ n hn1
    rw [Real.dist_eq, sub_zero, abs_of_nonneg (by positivity)] at hdist
    exact hdist
  have hf : C / (n + 1 : ℝ) < δ := by
    have hdist := hN₃ n hn3
    rw [Real.dist_eq, sub_zero, abs_of_nonneg (by positivity)] at hdist
    exact hdist
  exact ⟨hc, fun h1 h2 => hN₂ n hn2 h1 h2, fun θ => fejerKernel4D_nonneg n θ, hf⟩

/-- **Twisted Operator-Norm Leibniz, Displacement Control & Volume-Independent `ℓ²` Dirac Bound**:
    Bundles Latrémolière's isometric twisted operator-norm Leibniz inequality
    (`twistedOpNormLip_isometric_leibniz`), twist-displacement control
    (`twistedComm_vs_untwisted_bound`), and the volume-independent `ℓ²` operator-norm bound
    `∑ ‖([D_L, M_f] ψ) p‖² ≤ 256 G² ∑ ‖ψ p‖²` (`dirac4D_comm_mulScalar_l2_opNorm_bound`). -/
theorem d0_twisted_operator_norm_leibniz_and_displacement (L : ℕ) [NeZero L] :
    (∀ (σ : (DiracSpace L →L[ℂ] DiracSpace L) → (DiracSpace L →L[ℂ] DiracSpace L)),
      (∀ A B, σ (A.comp B) = (σ A).comp (σ B)) →
      (∀ A, ‖σ A‖ = ‖A‖) →
      ∀ A B : DiracSpace L →L[ℂ] DiracSpace L,
        ‖twistedComm (dirac4DCLM L) σ (A.comp B)‖ ≤
          ‖twistedComm (dirac4DCLM L) σ A‖ * ‖B‖ +
          ‖A‖ * ‖twistedComm (dirac4DCLM L) σ B‖) ∧
    (∀ (σ : (DiracSpace L →L[ℂ] DiracSpace L) → (DiracSpace L →L[ℂ] DiracSpace L))
      (A : DiracSpace L →L[ℂ] DiracSpace L),
        ‖twistedComm (dirac4DCLM L) σ A - ((dirac4DCLM L).comp A - A.comp (dirac4DCLM L))‖ ≤
          ‖σ A - A‖ * ‖dirac4DCLM L‖) ∧
    (∀ (G : ℝ), 0 ≤ G → ∀ (f : Torus4 L → ℂ),
      (∀ (x : Torus4 L) (μ : Fin 4), ‖f (torusShift x μ 1) - f x‖ ≤ G / (L : ℝ)) →
      (∀ (x : Torus4 L) (μ : Fin 4), ‖f (torusShift x μ (-1)) - f x‖ ≤ G / (L : ℝ)) →
      ∀ ψ : DiracHilbert L,
        ∑ p : DiracIdx L,
          ‖dirac4D L (mulScalarOp f ψ) p - mulScalarOp f (dirac4D L ψ) p‖ ^ 2 ≤
          256 * G ^ 2 * ∑ p : DiracIdx L, ‖ψ p‖ ^ 2) :=
  ⟨fun σ hmul hiso A B => twistedOpNormLip_isometric_leibniz (dirac4DCLM L) σ hmul hiso A B,
   fun σ A => twistedComm_vs_untwisted_bound (dirac4DCLM L) σ A,
   fun G hG f hp hn ψ => dirac4D_comm_mulScalar_l2_opNorm_bound L G hG f hp hn ψ⟩

end D0.Condensed.GeodesicDeviationPhotonSphereAndNCPropinquityBridge
