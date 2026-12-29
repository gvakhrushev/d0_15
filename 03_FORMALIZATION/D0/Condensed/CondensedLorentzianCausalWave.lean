import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Comp
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import D0.Condensed.CondensedLorentzianDescent
import D0.Condensed.CondensedLiquidCompleteness

/-!
# Track 30B: Condensed Hyperbolic Spin-2 Gravitational Waves, Local Energy Conservation & Causal Domain of Dependence

Replaces static/stub spin-2 checks with genuine hyperbolic PDE analysis in Lean 4.30.0
(`HasDerivAt`, `is_const_of_deriv_eq_zero`) coupled directly to D0's `LightProfinite.{0}`
and `PLiquidSeq p` condensed apparatus:

1. **Exact 4D Transverse-Traceless Linearized Gravitational Waves (`ttGravitationalWave`)**:
   Constructs the 2-polarization TT metric perturbation `h_+(t,z), h_×(t,z)` propagating
   along the null wavevector `k = (1, 0, 0, 1)`, proving symmetry (`ttGravitationalWave_isSymm`),
   Lorentzian tracelessness `Tr(η * h) = 0` (`ttGravitationalWave_traceless`), transversality
   `h * η * k = 0` (`ttGravitationalWave_transverse`), and exact d'Alembert wave equation
   `∂_t² h = c² ∂_z² h` (`dalembert_solves_waveEq`).
2. **Exact Local Energy-Momentum Conservation & Dominant Energy Condition**:
   Proves via `HasDerivAt` that any first-order hyperbolic wave system (`∂_t u_t = c² ∂_z u_z`,
   `∂_t u_z = ∂_z u_t`) satisfies exact local energy conservation
   $$\partial_t \mathcal{E}_c + \partial_z \mathcal{S}_c = 0,$$
   the dominant energy condition `|S_GW| ≤ c * E_GW` (`gw_tt_dominant_energy_condition`),
   and sharp null saturation `|S_c| = c * E_c ↔ u_t = c u_z ∨ u_t = -c u_z`
   (`wave_null_flux_saturation_iff`).
3. **Exact Finite Speed of Propagation / Causal Domain of Dependence
   (`dalembert_causal_domain_of_dependence`)**:
   Proves constructively via `is_const_of_deriv_eq_zero` on the convex initial interval
   `[z₀ - c T, z₀ + c T]` that zero initial data `(u(0,z) = 0, ∂_t u(0,z) = 0)` on
   `[z₀ - c T, z₀ + c T]` forces `u(t,z) = 0` identically throughout the entire backward
   causal cone `0 ≤ t ≤ T`, `|z - z₀| ≤ c (T - t)`.
4. **Condensed `LightProfinite.{0}` Uniform Causal Light Cone & `p`-Liquid TT Stability**:
   - `condensed_wave_uniform_causal_cone`: compactness of `T : LightProfinite.{0}` automatically
     upgrades a continuous wave speed `c : C(T, ℝ)` (`c t > 0`) to uniform bounds
     `0 < c_min ≤ c t ≤ c_max`, guaranteeing a single global causal domain of dependence
     `|z - z₀| ≤ c_max (T_end - t)` across all profinite fibers.
   - `pLiquid_tt_wave_limit_preserves_gauge`: a `p`-liquid Cauchy sequence of TT amplitudes
     in `PLiquidSeq p` (`0 < p ≤ 1`) converges to a unique `p`-liquid limit whose induced
     4D perturbation strictly preserves symmetry, tracelessness, and transversality.
5. **Two Sharp Negative Controls**:
   - `euclidean_laplace_breaks_causality`: changing Lorentzian `-∂_t² + ∂_z² = 0` to
     Euclidean `∂_t² + ∂_z² = 0` admits `u(t,z) = sinh(k t) sin(k z)` with `u(0,z) = 0`
     everywhere yet unbounded exponential growth as `t → ∞` (Hadamard ill-posedness).
   - `superluminal_signal_violates_causal_flux_bound`: a signal moving at speed `v > c > 0`
     has `|S_v| = v E_v > c E_v`, strictly violating the causal flux bound `|S| ≤ c E`.

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed

open CategoryTheory Filter Topology Matrix D0.GRClosure

noncomputable section

/-! ## Part 1: Exact 4D Transverse-Traceless Linearized Gravitational Waves -/

/-- The 4D transverse-traceless (TT) linearized gravitational wave perturbation matrix
for polarizations `(hp, hx)` propagating along the `z`-axis (`x³`). -/
def ttGravitationalWave (hp hx : ℝ) : Matrix (Fin 4) (Fin 4) ℝ :=
  Matrix.of fun i j =>
    match i.val, j.val with
    | 1, 1 => hp
    | 1, 2 => hx
    | 2, 1 => hx
    | 2, 2 => -hp
    | _, _ => 0

/-- Null propagation wavevector `k = (1, 0, 0, 1)` along the `z`-axis. -/
def nullWaveVectorZ : Fin 4 → ℝ
  | ⟨0, _⟩ => 1
  | ⟨1, _⟩ => 0
  | ⟨2, _⟩ => 0
  | ⟨3, _⟩ => 1

/-- `k = (1, 0, 0, 1)` is strictly null under `minkowski4`: `∑ μ, k_μ (η k)_μ = 0`. -/
theorem nullWaveVectorZ_is_null :
    ∑ i : Fin 4, nullWaveVectorZ i * (minkowski4.mulVec nullWaveVectorZ i) = 0 := by
  simp [Fin.sum_univ_four, nullWaveVectorZ, minkowski4, minkowskiDiag, Matrix.mulVec, dotProduct]

/-- Every 4D TT gravitational wave perturbation is symmetric. -/
theorem ttGravitationalWave_isSymm (hp hx : ℝ) :
    (ttGravitationalWave hp hx).IsSymm := by
  ext i j
  fin_cases i <;> fin_cases j <;> simp [ttGravitationalWave]

/-- Every 4D TT gravitational wave perturbation is Lorentzian-traceless: `Tr(η * h) = 0`. -/
theorem ttGravitationalWave_traceless (hp hx : ℝ) :
    (minkowski4 * ttGravitationalWave hp hx).trace = 0 := by
  simp [Matrix.trace, Matrix.diag, Matrix.mul_apply, Fin.sum_univ_four,
    minkowski4, minkowskiDiag, ttGravitationalWave]

/-- Every 4D TT gravitational wave perturbation is transverse to `k = (1, 0, 0, 1)`:
`h * (η * k) = 0`. -/
theorem ttGravitationalWave_transverse (hp hx : ℝ) :
    (ttGravitationalWave hp hx).mulVec (minkowski4.mulVec nullWaveVectorZ) = 0 := by
  ext i
  fin_cases i <;>
    simp [Matrix.mulVec, dotProduct, Fin.sum_univ_four,
      ttGravitationalWave, minkowski4, minkowskiDiag, nullWaveVectorZ]

/-! ## Part 2: Exact Local Energy-Momentum Conservation & Dominant Energy Condition -/

/-- Local 1+1D wave energy density `E_c(u_t, u_z) = (1/2) (u_t² + c² u_z²)`. -/
def waveEnergyDensity (c ut uz : ℝ) : ℝ :=
  (1 / 2 : ℝ) * (ut ^ 2 + c ^ 2 * uz ^ 2)

/-- Local 1+1D wave energy flux `S_c(u_t, u_z) = -c² u_t u_z`. -/
def waveEnergyFlux (c ut uz : ℝ) : ℝ :=
  -(c ^ 2 * ut * uz)

/-- Total 2-polarization TT gravitational-wave energy density. -/
def gwEnergyDensity (c hpt hpz hxt hxz : ℝ) : ℝ :=
  waveEnergyDensity c hpt hpz + waveEnergyDensity c hxt hxz

/-- Total 2-polarization TT gravitational-wave energy flux. -/
def gwEnergyFlux (c hpt hpz hxt hxz : ℝ) : ℝ :=
  waveEnergyFlux c hpt hpz + waveEnergyFlux c hxt hxz

/-- **Exact Local Energy-Momentum Conservation (`∂_t E + ∂_z S = 0`)**:
For any hyperbolic wave field `(ut, uz)` at `(t, z)` satisfying the first-order system
`∂_t ut = c² ∂_z uz` and `∂_t uz = ∂_z ut` (equivalently `∂_t² u = c² ∂_z² u` with
mixed-partial symmetry), the local energy density and flux satisfy exact conservation:
$$\partial_t \mathcal{E}_c(t, z) + \partial_z \mathcal{S}_c(t, z) = 0.$$ -/
theorem wave_local_energy_conservation
    (c t z : ℝ) (ut uz : ℝ → ℝ → ℝ)
    (utt uzz utz : ℝ)
    (hut_t : HasDerivAt (fun τ => ut τ z) utt t)
    (huz_t : HasDerivAt (fun τ => uz τ z) utz t)
    (hut_z : HasDerivAt (fun ξ => ut t ξ) utz z)
    (huz_z : HasDerivAt (fun ξ => uz t ξ) uzz z)
    (hwave : utt = c ^ 2 * uzz) :
    deriv (fun τ => waveEnergyDensity c (ut τ z) (uz τ z)) t +
      deriv (fun ξ => waveEnergyFlux c (ut t ξ) (uz t ξ)) z = 0 := by
  have hEt : HasDerivAt (fun τ => waveEnergyDensity c (ut τ z) (uz τ z))
      (ut t z * utt + c ^ 2 * uz t z * utz) t := by
    unfold waveEnergyDensity
    have h1 : HasDerivAt (fun τ => (ut τ z) ^ 2) (2 * ut t z * utt) t := by
      simpa [pow_two, mul_assoc, mul_comm, mul_left_comm] using hut_t.pow 2
    have h2 : HasDerivAt (fun τ => c ^ 2 * (uz τ z) ^ 2)
        (c ^ 2 * (2 * uz t z * utz)) t := by
      have hsq : HasDerivAt (fun τ => (uz τ z) ^ 2) (2 * uz t z * utz) t := by
        simpa [pow_two, mul_assoc, mul_comm, mul_left_comm] using huz_t.pow 2
      exact hsq.const_mul (c ^ 2)
    have hsum := (h1.add h2).const_mul (1 / 2 : ℝ)
    convert hsum using 1
    ring
  have hSz : HasDerivAt (fun ξ => waveEnergyFlux c (ut t ξ) (uz t ξ))
      (-(c ^ 2 * (utz * uz t z + ut t z * uzz))) z := by
    unfold waveEnergyFlux
    have hmul : HasDerivAt (fun ξ => ut t ξ * uz t ξ)
        (utz * uz t z + ut t z * uzz) z := hut_z.mul huz_z
    have hcm := (hmul.const_mul (c ^ 2)).neg
    have hfun : (fun ξ => -(c ^ 2 * ut t ξ * uz t ξ)) = -fun y => c ^ 2 * (ut t y * uz t y) := by
      funext ξ
      simp only [Pi.neg_apply]
      ring
    rw [hfun]
    exact hcm
  rw [hEt.deriv, hSz.deriv, hwave]
  ring

/-- Single-mode dominant energy condition: `|S_c(ut, uz)| ≤ c * E_c(ut, uz)` for `c ≥ 0`. -/
theorem wave_dominant_energy_condition (c ut uz : ℝ) (hc : 0 ≤ c) :
    |waveEnergyFlux c ut uz| ≤ c * waveEnergyDensity c ut uz := by
  unfold waveEnergyFlux waveEnergyDensity
  rw [abs_le]
  constructor
  · have hsq : 0 ≤ (ut - c * uz) ^ 2 := sq_nonneg _
    have hmul : 0 ≤ c * (ut - c * uz) ^ 2 := mul_nonneg hc hsq
    nlinarith
  · have hsq : 0 ≤ (ut + c * uz) ^ 2 := sq_nonneg _
    have hmul : 0 ≤ c * (ut + c * uz) ^ 2 := mul_nonneg hc hsq
    nlinarith

/-- **Dominant Energy Condition for 2-Polarization 4D TT Gravitational Waves**:
`|S_GW| ≤ c * E_GW` for all polarization derivatives and `c ≥ 0`. -/
theorem gw_tt_dominant_energy_condition (c hpt hpz hxt hxz : ℝ) (hc : 0 ≤ c) :
    |gwEnergyFlux c hpt hpz hxt hxz| ≤ c * gwEnergyDensity c hpt hpz hxt hxz := by
  unfold gwEnergyFlux gwEnergyDensity
  have h1 := wave_dominant_energy_condition c hpt hpz hc
  have h2 := wave_dominant_energy_condition c hxt hxz hc
  calc
    |waveEnergyFlux c hpt hpz + waveEnergyFlux c hxt hxz|
        ≤ |waveEnergyFlux c hpt hpz| + |waveEnergyFlux c hxt hxz| := abs_add_le _ _
    _ ≤ c * waveEnergyDensity c hpt hpz + c * waveEnergyDensity c hxt hxz := add_le_add h1 h2
    _ = c * (waveEnergyDensity c hpt hpz + waveEnergyDensity c hxt hxz) := by ring

/-- **Null Flux Saturation Characterization**:
For `c > 0`, the causal flux bound saturates (`|S_c| = c * E_c`) **if and only if** the wave
is purely null (`ut = c * uz` or `ut = -(c * uz)`). -/
theorem wave_null_flux_saturation_iff (c ut uz : ℝ) (hc : 0 < c) :
    |waveEnergyFlux c ut uz| = c * waveEnergyDensity c ut uz ↔
      ut = c * uz ∨ ut = -(c * uz) := by
  unfold waveEnergyFlux waveEnergyDensity
  constructor
  · intro heq
    have hsq_eq : (-(c ^ 2 * ut * uz)) ^ 2 = (c * ((1 / 2 : ℝ) * (ut ^ 2 + c ^ 2 * uz ^ 2))) ^ 2 := by
      have h1 : |-(c ^ 2 * ut * uz)| ^ 2 = (c * ((1 / 2 : ℝ) * (ut ^ 2 + c ^ 2 * uz ^ 2))) ^ 2 :=
        congrArg (· ^ 2) heq
      rw [sq_abs] at h1
      exact h1
    have hfac : c ^ 2 * (ut - c * uz) ^ 2 * (ut + c * uz) ^ 2 = 0 := by
      nlinarith [hsq_eq]
    have hc2 : c ^ 2 ≠ 0 := ne_of_gt (sq_pos_of_pos hc)
    have hprod : (ut - c * uz) ^ 2 * (ut + c * uz) ^ 2 = 0 := by
      have h1 : c ^ 2 * ((ut - c * uz) ^ 2 * (ut + c * uz) ^ 2) = 0 := by linarith
      exact (mul_eq_zero.mp h1).resolve_left hc2
    rcases mul_eq_zero.mp hprod with hminus | hplus
    · left; linarith [sq_eq_zero_iff.mp hminus]
    · right; linarith [sq_eq_zero_iff.mp hplus]
  · rintro (rfl | rfl)
    · have hnonneg : 0 ≤ c ^ 3 * uz ^ 2 := mul_nonneg (pow_nonneg (le_of_lt hc) 3) (sq_nonneg uz)
      have h1 : -(c ^ 2 * (c * uz) * uz) = -(c ^ 3 * uz ^ 2) := by ring
      rw [h1, abs_neg, abs_of_nonneg hnonneg]
      ring
    · have hnonneg : 0 ≤ c ^ 3 * uz ^ 2 := mul_nonneg (pow_nonneg (le_of_lt hc) 3) (sq_nonneg uz)
      have h1 : -(c ^ 2 * -(c * uz) * uz) = c ^ 3 * uz ^ 2 := by ring
      rw [h1, abs_of_nonneg hnonneg]
      ring

/-! ## Part 3: Exact d'Alembert Wave Equation & Causal Domain of Dependence -/

/-- Exact d'Alembert wave solution `u(t, z) = f(z - c t) + g(z + c t)`. -/
def dalembertWave (c : ℝ) (f g : ℝ → ℝ) (t z : ℝ) : ℝ :=
  f (z - c * t) + g (z + c * t)

/-- **Exact d'Alembert Solution of `∂_t² u = c² ∂_z² u`**:
For any twice-differentiable `f, g : ℝ → ℝ` (`HasDerivAt f f'`, `HasDerivAt f' f''`, etc.),
`u(t, z) = f(z - c t) + g(z + c t)` satisfies `∂_t² u(t, z) = c² ∂_z² u(t, z)`. -/
theorem dalembert_solves_waveEq
    (c t z : ℝ) (f f' f'' g g' g'' : ℝ → ℝ)
    (hf : ∀ x, HasDerivAt f (f' x) x)
    (hf' : ∀ x, HasDerivAt f' (f'' x) x)
    (hg : ∀ x, HasDerivAt g (g' x) x)
    (hg' : ∀ x, HasDerivAt g' (g'' x) x) :
    deriv (fun τ => deriv (fun s => dalembertWave c f g s z) τ) t =
      c ^ 2 * deriv (fun ξ => deriv (fun y => dalembertWave c f g t y) ξ) z := by
  have hut : ∀ τ, deriv (fun s => dalembertWave c f g s z) τ =
      -c * f' (z - c * τ) + c * g' (z + c * τ) := by
    intro τ
    have h1 : HasDerivAt (fun s => z - c * s) (-c) τ := by
      have hm : HasDerivAt (fun s => c * s) c τ := by
        simpa using (hasDerivAt_id τ).const_mul c
      simpa using hm.const_sub z
    have h2 : HasDerivAt (fun s => z + c * s) c τ := by
      have hm : HasDerivAt (fun s => c * s) c τ := by
        simpa using (hasDerivAt_id τ).const_mul c
      simpa using hm.const_add z
    have hd := ((hf (z - c * τ)).comp τ h1).add ((hg (z + c * τ)).comp τ h2)
    simpa [dalembertWave, mul_comm, mul_left_comm, mul_assoc] using hd.deriv
  have huz : ∀ ξ, deriv (fun y => dalembertWave c f g t y) ξ =
      f' (ξ - c * t) + g' (ξ + c * t) := by
    intro ξ
    have h1 : HasDerivAt (fun y => y - c * t) 1 ξ := by
      simpa using (hasDerivAt_id ξ).sub_const (c * t)
    have h2 : HasDerivAt (fun y => y + c * t) 1 ξ := by
      simpa using (hasDerivAt_id ξ).add_const (c * t)
    have hd := ((hf (ξ - c * t)).comp ξ h1).add ((hg (ξ + c * t)).comp ξ h2)
    simpa [dalembertWave] using hd.deriv
  have hutt : deriv (fun τ => deriv (fun s => dalembertWave c f g s z) τ) t =
      c ^ 2 * f'' (z - c * t) + c ^ 2 * g'' (z + c * t) := by
    simp_rw [hut]
    have h1 : HasDerivAt (fun τ => z - c * τ) (-c) t := by
      have hm : HasDerivAt (fun τ => c * τ) c t := by
        simpa using (hasDerivAt_id t).const_mul c
      simpa using hm.const_sub z
    have h2 : HasDerivAt (fun τ => z + c * τ) c t := by
      have hm : HasDerivAt (fun τ => c * τ) c t := by
        simpa using (hasDerivAt_id t).const_mul c
      simpa using hm.const_add z
    have hd1 := ((hf' (z - c * t)).comp t h1).const_mul (-c)
    have hd2 := ((hg' (z + c * t)).comp t h2).const_mul c
    have hd := hd1.add hd2
    convert hd.deriv using 1
    ring
  have huzz : deriv (fun ξ => deriv (fun y => dalembertWave c f g t y) ξ) z =
      f'' (z - c * t) + g'' (z + c * t) := by
    simp_rw [huz]
    have h1 : HasDerivAt (fun ξ => ξ - c * t) 1 z := by
      simpa using (hasDerivAt_id z).sub_const (c * t)
    have h2 : HasDerivAt (fun ξ => ξ + c * t) 1 z := by
      simpa using (hasDerivAt_id z).add_const (c * t)
    have hd := ((hf' (z - c * t)).comp z h1).add ((hg' (z + c * t)).comp z h2)
    simpa using hd.deriv
  rw [hutt, huzz]
  ring

/-- **Exact Finite Speed of Propagation / Causal Domain of Dependence**:
Let `c > 0`, `T ≥ 0`, `z₀ ∈ ℝ`, and `u(t, z) = f(z - c t) + g(z + c t)` with differentiable
`f, g : ℝ → ℝ`. If the initial data vanish on `[z₀ - c T, z₀ + c T]`:
- `∀ x ∈ [z₀ - c T, z₀ + c T], u(0, x) = 0`
- `∀ x ∈ [z₀ - c T, z₀ + c T], ∂_t u(0, x) = 0`
then `u(t, z) = 0` **identically** at every point `(t, z)` in the backward causal cone
`0 ≤ t ≤ T`, `|z - z₀| ≤ c (T - t)`. -/
theorem dalembert_causal_domain_of_dependence
    (c T z₀ : ℝ) (hc : 0 < c) (hT : 0 ≤ T)
    (f g : ℝ → ℝ) (hf : Differentiable ℝ f) (hg : Differentiable ℝ g)
    (hinit0 : ∀ x ∈ Set.Icc (z₀ - c * T) (z₀ + c * T), dalembertWave c f g 0 x = 0)
    (hinit1 : ∀ x ∈ Set.Icc (z₀ - c * T) (z₀ + c * T),
      deriv (fun τ => dalembertWave c f g τ x) 0 = 0) :
    ∀ (t z : ℝ), 0 ≤ t → t ≤ T → |z - z₀| ≤ c * (T - t) →
      dalembertWave c f g t z = 0 := by
  let I : Set ℝ := Set.Icc (z₀ - c * T) (z₀ + c * T)
  have hI_conv : Convex ℝ I := convex_Icc _ _
  have hz₀_mem : z₀ ∈ I := ⟨by nlinarith, by nlinarith⟩
  have hfg_sum : ∀ x ∈ I, f x + g x = 0 := by
    intro x hx
    simpa [dalembertWave] using hinit0 x hx
  have hderiv_ut0 : ∀ x : ℝ,
      deriv (fun τ => dalembertWave c f g τ x) 0 =
        -c * deriv f x + c * deriv g x := by
    intro x
    have h1 : HasDerivAt (fun τ => x - c * τ) (-c) 0 := by
      have hm : HasDerivAt (fun τ => c * τ) c 0 := by
        simpa using (hasDerivAt_id (0 : ℝ)).const_mul c
      simpa using hm.const_sub x
    have h2 : HasDerivAt (fun τ => x + c * τ) c 0 := by
      have hm : HasDerivAt (fun τ => c * τ) c 0 := by
        simpa using (hasDerivAt_id (0 : ℝ)).const_mul c
      simpa using hm.const_add x
    have hfc : HasDerivAt (fun τ => f (x - c * τ)) (deriv f x * (-c)) 0 := by
      have hfx : HasDerivAt f (deriv f (x - c * 0)) (x - c * 0) := (hf (x - c * 0)).hasDerivAt
      have hcomp := hfx.comp (0 : ℝ) h1
      simpa using hcomp
    have hgc : HasDerivAt (fun τ => g (x + c * τ)) (deriv g x * c) 0 := by
      have hgx : HasDerivAt g (deriv g (x + c * 0)) (x + c * 0) := (hg (x + c * 0)).hasDerivAt
      have hcomp := hgx.comp (0 : ℝ) h2
      simpa using hcomp
    have hd := hfc.add hgc
    simpa [dalembertWave, mul_comm, mul_left_comm, mul_assoc] using hd.deriv
  have hfg_diff_deriv : ∀ x ∈ I, deriv f x = deriv g x := by
    intro x hx
    have h0 := hinit1 x hx
    rw [hderiv_ut0 x] at h0
    have hcne : c ≠ 0 := ne_of_gt hc
    have hsub : c * (deriv g x - deriv f x) = 0 := by linarith
    have hgd := (mul_eq_zero.mp hsub).resolve_left hcne
    linarith
  have hfg_diff_const : ∀ x ∈ I, f x - g x = f z₀ - g z₀ := by
    let D : ℝ → ℝ := fun y => f y - g y
    have hD_diff : Differentiable ℝ D := hf.sub hg
    have hD_cont : Continuous D := hD_diff.continuous
    have hD_deriv0 : ∀ y ∈ I, deriv D y = 0 := by
      intro y hy
      have hd : HasDerivAt D (deriv f y - deriv g y) y :=
        (hf y).hasDerivAt.sub (hg y).hasDerivAt
      rw [hd.deriv, hfg_diff_deriv y hy, sub_self]
    intro x hx
    rcases lt_trichotomy x z₀ with hlt | rfl | hgt
    · obtain ⟨ξ, hξ_mem, hξ_eq⟩ := exists_deriv_eq_slope D hlt
        hD_cont.continuousOn hD_diff.differentiableOn
      have hξI : ξ ∈ I := ⟨le_trans hx.1 (le_of_lt hξ_mem.1), le_trans (le_of_lt hξ_mem.2) hz₀_mem.2⟩
      rw [hD_deriv0 ξ hξI] at hξ_eq
      have hne : z₀ - x ≠ 0 := sub_ne_zero.mpr (ne_of_gt hlt)
      have hnum : D z₀ - D x = 0 := (div_eq_zero_iff.mp hξ_eq.symm).resolve_right hne
      exact (sub_eq_zero.mp hnum).symm
    · rfl
    · obtain ⟨ξ, hξ_mem, hξ_eq⟩ := exists_deriv_eq_slope D hgt
        hD_cont.continuousOn hD_diff.differentiableOn
      have hξI : ξ ∈ I := ⟨le_trans hz₀_mem.1 (le_of_lt hξ_mem.1), le_trans (le_of_lt hξ_mem.2) hx.2⟩
      rw [hD_deriv0 ξ hξI] at hξ_eq
      have hne : x - z₀ ≠ 0 := sub_ne_zero.mpr (ne_of_gt hgt)
      have hnum : D x - D z₀ = 0 := (div_eq_zero_iff.mp hξ_eq.symm).resolve_right hne
      exact sub_eq_zero.mp hnum
  have hf_const : ∀ x ∈ I, f x = f z₀ := by
    intro x hx
    have hs := hfg_sum x hx
    have hs0 := hfg_sum z₀ hz₀_mem
    have hd := hfg_diff_const x hx
    linarith
  have hg_const : ∀ x ∈ I, g x = g z₀ := by
    intro x hx
    have hs := hfg_sum x hx
    have hs0 := hfg_sum z₀ hz₀_mem
    have hd := hfg_diff_const x hx
    linarith
  intro t z ht0 htT hcone
  have hdist : -(c * (T - t)) ≤ z - z₀ ∧ z - z₀ ≤ c * (T - t) := abs_le.mp hcone
  have hminus_mem : z - c * t ∈ I := by
    constructor <;> nlinarith
  have hplus_mem : z + c * t ∈ I := by
    constructor <;> nlinarith
  unfold dalembertWave
  rw [hf_const (z - c * t) hminus_mem, hg_const (z + c * t) hplus_mem]
  exact hfg_sum z₀ hz₀_mem

/-! ## Part 4: Condensed `LightProfinite.{0}` Uniform Causal Light Cone & `p`-Liquid TT Stability -/

/-- A continuous condensed family of causal wave speeds `c : C(T, ℝ)` (`c t > 0`) over
a light profinite test space `T : LightProfinite.{0}`. -/
structure CondensedCausalWaveFamily (T : LightProfinite.{0}) where
  speed : C(T, ℝ)
  speed_pos : ∀ t : T, 0 < speed t

/-- **Automatic Uniform Causal Light Cone from Profinite Compactness**:
On any nonempty `T : LightProfinite.{0}`, compactness of `T` automatically upgrades
pointwise positivity `c(t) > 0` to **uniform positive bounds** `0 < c_min ≤ c(t) ≤ c_max`
across all fibers `t : T`. Consequently, a single global initial-data ball
`[z₀ - c_max T_end, z₀ + c_max T_end]` controls the backward causal cone of **every**
fiber simultaneously! -/
theorem condensed_wave_uniform_causal_cone
    (T : LightProfinite.{0}) [Nonempty T] (W : CondensedCausalWaveFamily T) :
    ∃ cMin cMax : ℝ, 0 < cMin ∧ cMin ≤ cMax ∧
      (∀ t : T, cMin ≤ W.speed t ∧ W.speed t ≤ cMax) ∧
      (∀ (t : T) (T_end z₀ τ z : ℝ),
        0 ≤ τ → τ ≤ T_end → |z - z₀| ≤ W.speed t * (T_end - τ) →
        z - W.speed t * τ ∈ Set.Icc (z₀ - cMax * T_end) (z₀ + cMax * T_end) ∧
        z + W.speed t * τ ∈ Set.Icc (z₀ - cMax * T_end) (z₀ + cMax * T_end)) := by
  obtain ⟨tMin, _, htMin⟩ :=
    isCompact_univ.exists_isMinOn Set.univ_nonempty W.speed.continuous.continuousOn
  obtain ⟨tMax, _, htMax⟩ :=
    isCompact_univ.exists_isMaxOn Set.univ_nonempty W.speed.continuous.continuousOn
  let cMin : ℝ := W.speed tMin
  let cMax : ℝ := W.speed tMax
  have hcMin_pos : 0 < cMin := W.speed_pos tMin
  have hbounds : ∀ t : T, cMin ≤ W.speed t ∧ W.speed t ≤ cMax :=
    fun t => ⟨htMin (Set.mem_univ t), htMax (Set.mem_univ t)⟩
  have hle : cMin ≤ cMax := (hbounds tMin).2
  refine ⟨cMin, cMax, hcMin_pos, hle, hbounds, ?_⟩
  intro t T_end z₀ τ z hτ0 hτT hcone
  have hct : W.speed t ≤ cMax := (hbounds t).2
  have hct_pos : 0 < W.speed t := W.speed_pos t
  have hdist := abs_le.mp hcone
  have hT_nonneg : 0 ≤ T_end := le_trans hτ0 hτT
  constructor
  · constructor <;> nlinarith
  · constructor <;> nlinarith

/-- **`p`-Liquid TT Gravitational-Wave Superposition Completeness & Gauge Preservation**:
Any Cauchy sequence of `p`-liquid polarization amplitudes `(hp_k, hx_k)` in `PLiquidSeq p`
(`0 < p ≤ 1`) converges to a unique `p`-liquid limit `(hp_∞, hx_∞)` whose induced 4D
perturbation `ttGravitationalWave (hp_∞.val n) (hx_∞.val n)` strictly preserves symmetry,
Lorentzian tracelessness, and transversality at every mode `n`. -/
theorem pLiquid_tt_wave_limit_preserves_gauge
    (p : ℝ) (hp : 0 < p) (hp1 : p ≤ 1)
    (hplus hcross : ℕ → PLiquidSeq p)
    (hcauchy_p : IsPLiquidCauchy hplus)
    (hcauchy_x : IsPLiquidCauchy hcross) :
    ∃ (hpLim hxLim : PLiquidSeq p),
      (∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ m ≥ N, pLiquidDist (hplus m) hpLim < ε) ∧
      (∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ m ≥ N, pLiquidDist (hcross m) hxLim < ε) ∧
      ∀ n : ℕ,
        let H := ttGravitationalWave (hpLim.seq n) (hxLim.seq n)
        H.IsSymm ∧ (minkowski4 * H).trace = 0 ∧
        H.mulVec (minkowski4.mulVec nullWaveVectorZ) = 0 := by
  obtain ⟨hpLim, hLimP⟩ := pLiquid_cauchy_converges hp hp1 hplus hcauchy_p
  obtain ⟨hxLim, hLimX⟩ := pLiquid_cauchy_converges hp hp1 hcross hcauchy_x
  refine ⟨hpLim, hxLim, hLimP, hLimX, fun n => ?_⟩
  exact ⟨ttGravitationalWave_isSymm _ _,
    ttGravitationalWave_traceless _ _,
    ttGravitationalWave_transverse _ _⟩

/-! ## Part 5: Sharp Negative Controls -/

/-- **Negative Control 1 (Euclidean / Elliptic Signature Breaks Hyperbolic Causality)**:
Replacing the Lorentzian wave operator `-∂_t² + ∂_z² = 0` with the Euclidean Laplacian
`∂_t² + ∂_z² = 0` admits the exact harmonic mode `u(t, z) = sinh(k t) sin(k z)` (`k > 0`),
which satisfies `∂_t² u + ∂_z² u = 0` everywhere, vanishes identically at `t = 0`
(`u(0, z) = 0`), yet grows exponentially without bound (`u(t, π/(2k)) = sinh(k t) → ∞`) —
demonstrating Hadamard ill-posedness of the Cauchy problem in Euclidean signature. -/
theorem euclidean_laplace_breaks_causality (k : ℝ) (hk : 0 < k) :
    let u : ℝ → ℝ → ℝ := fun t z => Real.sinh (k * t) * Real.sin (k * z)
    (∀ z : ℝ, u 0 z = 0) ∧
    (∀ t z : ℝ,
      deriv (fun τ => deriv (fun s => u s z) τ) t +
        deriv (fun ξ => deriv (fun y => u t y) ξ) z = 0) ∧
    (∀ M : ℝ, ∃ t : ℝ, 0 < t ∧ M < u t (Real.pi / (2 * k))) := by
  intro u
  refine ⟨fun z => by simp [u], ?_, ?_⟩
  · intro t z
    have hut : ∀ τ, deriv (fun s => u s z) τ = k * Real.cosh (k * τ) * Real.sin (k * z) := by
      intro τ
      have hfun : (fun s => u s z) = fun s =>
          ((Real.exp (k * s) - Real.exp (-(k * s))) / 2) * Real.sin (k * z) := by
        funext s; simp [u, Real.sinh_eq]
      rw [hfun]
      have h1 : HasDerivAt (fun s => k * s) k τ := by
        simpa using (hasDerivAt_id τ).const_mul k
      have h2 : HasDerivAt (fun s => -(k * s)) (-k) τ := h1.neg
      have he1 := (Real.hasDerivAt_exp (k * τ)).comp τ h1
      have he2 := (Real.hasDerivAt_exp (-(k * τ))).comp τ h2
      have hd := ((he1.sub he2).div_const 2).mul_const (Real.sin (k * z))
      convert hd.deriv using 1
      rw [Real.cosh_eq]
      ring
    have hutt : deriv (fun τ => deriv (fun s => u s z) τ) t =
        k ^ 2 * Real.sinh (k * t) * Real.sin (k * z) := by
      simp_rw [hut]
      have hfun : (fun τ => k * Real.cosh (k * τ) * Real.sin (k * z)) = fun τ =>
          k * ((Real.exp (k * τ) + Real.exp (-(k * τ))) / 2) * Real.sin (k * z) := by
        funext τ; simp [Real.cosh_eq]
      rw [hfun]
      have h1 : HasDerivAt (fun τ => k * τ) k t := by
        simpa using (hasDerivAt_id t).const_mul k
      have h2 : HasDerivAt (fun τ => -(k * τ)) (-k) t := h1.neg
      have he1 := (Real.hasDerivAt_exp (k * t)).comp t h1
      have he2 := (Real.hasDerivAt_exp (-(k * t))).comp t h2
      have hd := (((he1.add he2).div_const 2).const_mul k).mul_const (Real.sin (k * z))
      convert hd.deriv using 1
      rw [Real.sinh_eq]
      ring
    have huz : ∀ ξ, deriv (fun y => u t y) ξ = k * Real.sinh (k * t) * Real.cos (k * ξ) := by
      intro ξ
      have h1 : HasDerivAt (fun y => k * y) k ξ := by
        simpa using (hasDerivAt_id ξ).const_mul k
      have h2 := ((Real.hasDerivAt_sin (k * ξ)).comp ξ h1).const_mul (Real.sinh (k * t))
      simpa [u, mul_comm, mul_left_comm, mul_assoc] using h2.deriv
    have huzz : deriv (fun ξ => deriv (fun y => u t y) ξ) z =
        -(k ^ 2 * Real.sinh (k * t) * Real.sin (k * z)) := by
      simp_rw [huz]
      have h1 : HasDerivAt (fun ξ => k * ξ) k z := by
        simpa using (hasDerivAt_id z).const_mul k
      have h2 := ((Real.hasDerivAt_cos (k * z)).comp z h1).const_mul (k * Real.sinh (k * t))
      convert h2.deriv using 1
      ring
    rw [hutt, huzz]
    ring
  · intro M
    let t : ℝ := (Real.log (max (2 * M + 2) 2) + 1) / k
    have hlog_pos : 0 < Real.log (max (2 * M + 2) 2) + 1 := by
      have hge1 : (1 : ℝ) ≤ max (2 * M + 2) 2 := by
        have : (2 : ℝ) ≤ max (2 * M + 2) 2 := le_max_right _ _
        linarith
      have hlog0 : 0 ≤ Real.log (max (2 * M + 2) 2) := Real.log_nonneg hge1
      linarith
    have ht_pos : 0 < t := div_pos hlog_pos hk
    refine ⟨t, ht_pos, ?_⟩
    have hsin : Real.sin (k * (Real.pi / (2 * k))) = 1 := by
      have harg : k * (Real.pi / (2 * k)) = Real.pi / 2 := by
        field_simp [ne_of_gt hk]
      rw [harg, Real.sin_pi_div_two]
    change M < Real.sinh (k * t) * Real.sin (k * (Real.pi / (2 * k)))
    rw [hsin, mul_one, Real.sinh_eq]
    have hkt : k * t = Real.log (max (2 * M + 2) 2) + 1 := by
      simp only [t]
      field_simp [ne_of_gt hk]
    rw [hkt]
    have hexp_pos : Real.exp (Real.log (max (2 * M + 2) 2) + 1) > max (2 * M + 2) 2 := by
      rw [Real.exp_add, Real.exp_log (by linarith [le_max_right (2 * M + 2) (2 : ℝ)])]
      have he1 : (1 : ℝ) < Real.exp 1 := Real.one_lt_exp_iff.mpr zero_lt_one
      have hmax_pos : 0 < max (2 * M + 2) 2 := by linarith [le_max_right (2 * M + 2) (2 : ℝ)]
      nlinarith
    have hexp_neg : Real.exp (-(Real.log (max (2 * M + 2) 2) + 1)) < 1 :=
      Real.exp_lt_one_iff.mpr (by linarith)
    have hM_le : 2 * M + 2 ≤ max (2 * M + 2) 2 := le_max_left _ _
    linarith

/-- **Negative Control 2 (Superluminal Signal Violates the Causal Flux Bound `|S| ≤ c E`)**:
A right-moving signal propagating at superluminal speed `v > c > 0` (`ut = -v * uz`, `uz ≠ 0`)
has energy-flux magnitude `|S_v| = v * E_v` strictly exceeding the causal light-cone ceiling
`c * E_v`. -/
theorem superluminal_signal_violates_causal_flux_bound
    (c v uz : ℝ) (hc : 0 < c) (hvc : c < v) (huz : uz ≠ 0) :
    let ut : ℝ := -(v * uz)
    c * waveEnergyDensity v ut uz < |waveEnergyFlux v ut uz| := by
  intro ut
  have hv : 0 < v := lt_trans hc hvc
  have hsat : |waveEnergyFlux v ut uz| = v * waveEnergyDensity v ut uz :=
    (wave_null_flux_saturation_iff v ut uz hv).mpr (Or.inr rfl)
  rw [hsat]
  have hE_pos : 0 < waveEnergyDensity v ut uz := by
    unfold waveEnergyDensity
    have huz2 : 0 < uz ^ 2 := sq_pos_of_ne_zero huz
    have hv2 : 0 < v ^ 2 := sq_pos_of_pos hv
    nlinarith [sq_nonneg ut]
  exact mul_lt_mul_of_pos_right hvc hE_pos

end

end D0.Condensed
