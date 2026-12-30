import D0.Condensed.TwoVerifierReproducibilityDescent
import D0.Condensed.MissingEnergyBianchiClosure

/-!
# Track 37. Causal intervals, timelike rays and clock calibration

Book 07 §§07.54–56 distinguishes finite orders from limiting volume
sampling. The original curve theorem assumes one exact zero. Below we
also use a bound on three observed sequences, with their convergence
and same-field hypotheses explicit. The four-ray obstruction concerns
arbitrary scalar Hessians. The clock results concern the leading errors
of two specified devices. No geodesic or volume sample is supplied here.
-/

namespace D0.Condensed.CausalGeodesicClosure

open CategoryTheory D0.Condensed D0.Condensed.MissingEnergyBianchiClosure

noncomputable section

/-! ### 1. Causal-interval 2-, 3-, and 4-chain inversion (`BOOK_07` §§07.54–07.55) -/

/-- Leading 2-chain deficit `d₂ = (2 R + 6 R_uu) / 315` (`BOOK_07` §07.54). -/
def chainDeficit2 (R Ruu : ℝ) : ℝ := (2 * R + 6 * Ruu) / 315

/-- Leading 3-chain deficit `d₃ = (4 R + 14 R_uu) / 315` (`BOOK_07` §07.54). -/
def chainDeficit3 (R Ruu : ℝ) : ℝ := (4 * R + 14 * Ruu) / 315

/-- Leading 4-chain deficit `d₄ = (28 R + 108 R_uu) / 1485` (`BOOK_07` §07.55). -/
def chainDeficit4 (R Ruu : ℝ) : ℝ := (28 * R + 108 * Ruu) / 1485

/-- Exact inversion of `(d₂, d₃)` recovers `(R, R_uu)`. -/
theorem causal_chain_inversion_exact (R Ruu : ℝ) :
    (2205 * chainDeficit2 R Ruu - 945 * chainDeficit3 R Ruu) / 2 = R ∧
    -315 * chainDeficit2 R Ruu + (315 / 2 : ℝ) * chainDeficit3 R Ruu = Ruu := by
  unfold chainDeficit2 chainDeficit3
  constructor <;> ring

/-- Curvature-free 4-chain consistency identity (`BOOK_07` §07.55):
`70 d₂ - 84 d₃ + 33 d₄ = 0` for every `(R, R_uu)`. -/
theorem causal_four_chain_curvature_elimination (R Ruu : ℝ) :
    70 * chainDeficit2 R Ruu - 84 * chainDeficit3 R Ruu + 33 * chainDeficit4 R Ruu = 0 := by
  unfold chainDeficit2 chainDeficit3 chainDeficit4
  ring

/-- A conditional inconsistency in the exact leading system. The supplied
constant is that of the undivided 225-event numerator. For a duration
other than one it must be divided by the duration squared. A single
finite sample does not refute a stochastic sampling law. -/
theorem non_volume_order_225_fails_four_chain_test
    (d2 d3 d4 : ℝ) (h225 : 70 * d2 - 84 * d3 + 33 * d4 = -(191180 / 8251 : ℝ)) :
    ¬ ∃ R Ruu : ℝ, d2 = chainDeficit2 R Ruu ∧ d3 = chainDeficit3 R Ruu ∧ d4 = chainDeficit4 R Ruu := by
  rintro ⟨R, Ruu, rfl, rfl, rfl⟩
  have hzero := causal_four_chain_curvature_elimination R Ruu
  linarith

/-! ### 2. Weighted field variances & pair-only `B = 3 S_uu - 7 λ` (`BOOK_07` §07.54) -/

/-- Uniform event-weighted variance `v₁ = (1/60 + 1/30) J_uu - (1/30) trJ`. -/
def fieldVar1 (Juu trJ : ℝ) : ℝ := ((1 / 60 : ℝ) + 1 / 30) * Juu - (1 / 30 : ℝ) * trJ

/-- Pair-endpoint-weighted variance `v₂ = (17/420 + 2/105) J_uu - (2/105) trJ`. -/
def fieldVar2 (Juu trJ : ℝ) : ℝ := ((17 / 420 : ℝ) + 2 / 105) * Juu - (2 / 105 : ℝ) * trJ

/-- Exact inversion of `(v₁, v₂)` recovers `(J_uu, tr_g J)`. -/
theorem causal_variance_inversion_exact (Juu trJ : ℝ) :
    (-240 * fieldVar1 Juu trJ + 420 * fieldVar2 Juu trJ) / 13 = Juu ∧
    (-750 * fieldVar1 Juu trJ + 630 * fieldVar2 Juu trJ) / 13 = trJ := by
  unfold fieldVar1 fieldVar2
  constructor <;> ring

/-- **Exact pair-only identity (`BOOK_07` §07.54)**:
`B = (315/2) d₂ + (4410 v₁ - 5670 v₂) / 13` equals `3 S_uu - 7 λ` identically,
where `λ = (-R + 3 trJ) / 4`, `E_uu = R_uu - R/2 - 3 (J_uu - trJ/2)`, and `S_uu = E_uu - λ`. -/
theorem causal_pair_B_exact_identity (R Ruu Juu trJ : ℝ) :
    let lam := (-R + 3 * trJ) / 4
    let Euu := Ruu - R / 2 - 3 * (Juu - trJ / 2)
    let Suu := Euu - lam
    (315 / 2 : ℝ) * chainDeficit2 R Ruu +
      (4410 * fieldVar1 Juu trJ - 5670 * fieldVar2 Juu trJ) / 13 =
      causalPairReading Suu lam := by
  dsimp only [causalPairReading, chainDeficit2, fieldVar1, fieldVar2]
  ring

/-- **Direct bridge to Track 36A (`MissingEnergyBianchiClosure`)**:
On any connected reduced Einstein–two-scalar curve (`S = 0`, `R_* = 0`, `b₋ = 0`),
if the pair-only causal-interval reading `B` vanishes at a single interior point `t0`
(where `S_uu = 0`), then `λ(t) = b0(t) = b15(t) = 0` globally for all `t : ℝ`. -/
theorem causal_pair_B_closes_reduced_bianchi
    (lam Sigma D b0 b15 : ℝ → ℝ) (t0 : ℝ)
    (hlam_diff : Differentiable ℝ lam)
    (hSigma_diff : Differentiable ℝ Sigma)
    (hRstar_zero : ∀ t, 4 * lam t + 3 * (b0 t + b15 t) = 0)
    (hbMinus_zero : ∀ t, b0 t - b15 t = 0)
    (hBianchi : ∀ t, deriv lam t =
      -(3 / 2 : ℝ) * (b0 t + b15 t) * deriv Sigma t - (3 / 2 : ℝ) * (b0 t - b15 t) * deriv D t)
    (hB_t0 : causalPairReading 0 (lam t0) = 0) :
    ∀ t : ℝ, lam t = 0 ∧ b0 t = 0 ∧ b15 t = 0 := by
  have hlam0 : lam t0 = 0 := by
    unfold causalPairReading at hB_t0
    linarith
  exact global_closure_from_one_interior_point lam Sigma D b0 b15 t0
    hlam_diff hSigma_diff hRstar_zero hbMinus_zero hBianchi hlam0

/-! ### 3. Five geodesics for `E₀₀` & `□_g Φ`, and the four-ray no-go (`BOOK_07` §07.56) -/

/-- Minkowski metric `η = diag(1, -1, -1, -1)` in `(+---)` signature (`BOOK_07` §07.56). -/
def etaDiag (a : Fin 4) : ℝ := if a = 0 then 1 else -1

/-- Lorentzian inner product `η(u, v) = u₀ v₀ - u₁ v₁ - u₂ v₂ - u₃ v₃`. -/
def etaInner (u v : Fin 4 → ℝ) : ℝ :=
  u 0 * v 0 - u 1 * v 1 - u 2 * v 2 - u 3 * v 3

/-- The five unit future-directed timelike geodesic tangents of `BOOK_07` §07.56:
`v₀ = (1,0,0,0)`, `v₁..v₄ = (2, x, y, x*y)` for `(x,y) ∈ {(+,+),(+,-),(-,+),(-,-)}`. -/
def fiveGeodesicRay : Fin 5 → (Fin 4 → ℝ)
  | ⟨0, _⟩ => ![1, 0, 0, 0]
  | ⟨1, _⟩ => ![2, 1, 1, 1]
  | ⟨2, _⟩ => ![2, 1, -1, -1]
  | ⟨3, _⟩ => ![2, -1, 1, -1]
  | ⟨4, _⟩ => ![2, -1, -1, 1]

/-- The five contraction weights `w₀ = 5`, `w₁ = w₂ = w₃ = w₄ = -1/4` (`BOOK_07` §07.56). -/
def fiveGeodesicWeight : Fin 5 → ℝ
  | ⟨0, _⟩ => 5
  | ⟨1, _⟩ => -(1 / 4 : ℝ)
  | ⟨2, _⟩ => -(1 / 4 : ℝ)
  | ⟨3, _⟩ => -(1 / 4 : ℝ)
  | ⟨4, _⟩ => -(1 / 4 : ℝ)

/-- All five geodesic rays are unit timelike (`η(vᵢ, vᵢ) = 1`) with boost `vᵢ⁰ ≤ 2`. -/
theorem five_geodesic_vectors_unit_timelike (i : Fin 5) :
    etaInner (fiveGeodesicRay i) (fiveGeodesicRay i) = 1 ∧
    fiveGeodesicRay i 0 ≤ 2 := by
  fin_cases i <;> simp [fiveGeodesicRay, etaInner] <;> norm_num

/-- **Exact inverse-metric resolution (`BOOK_07` §07.56)**:
`∑_{i=0}^4 wᵢ vᵢ(a) vᵢ(b) = η⁻¹_{ab} = diag(1, -1, -1, -1)`. -/
theorem five_geodesic_inverse_metric_identity (a b : Fin 4) :
    ∑ i : Fin 5, fiveGeodesicWeight i * fiveGeodesicRay i a * fiveGeodesicRay i b =
      if a = b then etaDiag a else 0 := by
  fin_cases a <;> fin_cases b <;>
    simp [Fin.sum_univ_five, fiveGeodesicWeight, fiveGeodesicRay, etaDiag] <;> norm_num

/-- **Exact recovery of the Lorentzian trace `tr_η(H)` from 5 directional readings**:
For every $4 \times 4$ matrix `H`,
`∑_{i=0}^4 wᵢ H(vᵢ, vᵢ) = H₀₀ - H₁₁ - H₂₂ - H₃₃ = tr_η(H)`. -/
theorem five_geodesics_recover_metric_trace (H : Matrix (Fin 4) (Fin 4) ℝ) :
    ∑ i : Fin 5, fiveGeodesicWeight i *
        (∑ a : Fin 4, ∑ b : Fin 4, H a b * fiveGeodesicRay i a * fiveGeodesicRay i b) =
      H 0 0 - H 1 1 - H 2 2 - H 3 3 := by
  have hswap :
      ∑ i : Fin 5, fiveGeodesicWeight i *
          (∑ a : Fin 4, ∑ b : Fin 4, H a b * fiveGeodesicRay i a * fiveGeodesicRay i b) =
        ∑ a : Fin 4, ∑ b : Fin 4,
          H a b * (∑ i : Fin 5, fiveGeodesicWeight i * fiveGeodesicRay i a * fiveGeodesicRay i b) := by
    simp only [Finset.mul_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun b _ => ?_
    refine Finset.sum_congr rfl fun i _ => ?_
    ring
  rw [hswap]
  simp only [five_geodesic_inverse_metric_identity, mul_ite, mul_zero,
    Finset.sum_ite_eq, Finset.mem_univ, ↓reduceIte]
  simp [Fin.sum_univ_four, etaDiag]
  ring

/-- **Geometric No-Go (`BOOK_07` §07.56 — "Why five?")**:
No two timelike vectors in `(+---)` signature can be `η`-orthogonal. -/
theorem no_two_orthogonal_timelike_vectors (u v : Fin 4 → ℝ)
    (hu : 0 < etaInner u u) (hv : 0 < etaInner v v) :
    etaInner u v ≠ 0 := by
  intro horth
  unfold etaInner at hu hv horth
  have hcs :
      (u 1 * v 1 + u 2 * v 2 + u 3 * v 3) ^ 2 ≤
        (u 1 ^ 2 + u 2 ^ 2 + u 3 ^ 2) * (v 1 ^ 2 + v 2 ^ 2 + v 3 ^ 2) := by
    nlinarith [sq_nonneg (u 1 * v 2 - u 2 * v 1),
      sq_nonneg (u 1 * v 3 - u 3 * v 1),
      sq_nonneg (u 2 * v 3 - u 3 * v 2)]
  have hu_sq : u 1 ^ 2 + u 2 ^ 2 + u 3 ^ 2 < u 0 ^ 2 := by nlinarith
  have hv_sq : v 1 ^ 2 + v 2 ^ 2 + v 3 ^ 2 < v 0 ^ 2 := by nlinarith
  have hu_nn : 0 ≤ u 1 ^ 2 + u 2 ^ 2 + u 3 ^ 2 := by positivity
  have hv_nn : 0 ≤ v 1 ^ 2 + v 2 ^ 2 + v 3 ^ 2 := by positivity
  have hprod :
      (u 1 ^ 2 + u 2 ^ 2 + u 3 ^ 2) * (v 1 ^ 2 + v 2 ^ 2 + v 3 ^ 2) < u 0 ^ 2 * v 0 ^ 2 := by
    have hv0_pos : 0 < v 0 ^ 2 := lt_of_le_of_lt hv_nn hv_sq
    calc (u 1 ^ 2 + u 2 ^ 2 + u 3 ^ 2) * (v 1 ^ 2 + v 2 ^ 2 + v 3 ^ 2)
        ≤ (u 1 ^ 2 + u 2 ^ 2 + u 3 ^ 2) * v 0 ^ 2 :=
          mul_le_mul_of_nonneg_left (le_of_lt hv_sq) hu_nn
      _ < u 0 ^ 2 * v 0 ^ 2 := mul_lt_mul_of_pos_right hu_sq hv0_pos
  have heq : u 0 * v 0 = u 1 * v 1 + u 2 * v 2 + u 3 * v 3 := by linarith
  have hsq_eq : (u 1 * v 1 + u 2 * v 2 + u 3 * v 3) ^ 2 = u 0 ^ 2 * v 0 ^ 2 := by
    calc (u 1 * v 1 + u 2 * v 2 + u 3 * v 3) ^ 2 = (u 0 * v 0) ^ 2 := by rw [heq]
      _ = u 0 ^ 2 * v 0 ^ 2 := by ring
  linarith

/-- **Sharp Boost-2 Noise Floor (`BOOK_07` §07.56)**:
`H_noise = diag(1, -5/3, -5/3, -5/3)` satisfies `|H_noise(v, v)| ≤ 1` on every unit
timelike vector `v` with `|v⁰| ≤ 2`, yet its Lorentzian trace is `6`.
Hence any boost-≤-2 directional Hessian protocol with per-ray noise `ε` has worst-case
trace uncertainty at least `6 ε`. -/
def boostTwoNoiseMatrix : Matrix (Fin 4) (Fin 4) ℝ :=
  Matrix.diagonal ![1, -(5 / 3 : ℝ), -(5 / 3 : ℝ), -(5 / 3 : ℝ)]

theorem boost_two_hessian_noise_floor (v : Fin 4 → ℝ)
    (hunit : etaInner v v = 1) (hboost : |v 0| ≤ 2) :
    |∑ a : Fin 4, ∑ b : Fin 4, boostTwoNoiseMatrix a b * v a * v b| ≤ 1 ∧
    (boostTwoNoiseMatrix 0 0 - boostTwoNoiseMatrix 1 1 -
      boostTwoNoiseMatrix 2 2 - boostTwoNoiseMatrix 3 3) = 6 := by
  have hquad :
      (∑ a : Fin 4, ∑ b : Fin 4, boostTwoNoiseMatrix a b * v a * v b) =
        v 0 ^ 2 - (5 / 3 : ℝ) * (v 1 ^ 2 + v 2 ^ 2 + v 3 ^ 2) := by
    simp [boostTwoNoiseMatrix, Matrix.diagonal_apply, Fin.sum_univ_four]
    ring
  have hspatial : v 1 ^ 2 + v 2 ^ 2 + v 3 ^ 2 = v 0 ^ 2 - 1 := by
    unfold etaInner at hunit
    linarith
  have hv0_sq_le : v 0 ^ 2 ≤ 4 := by
    have habs := sq_le_sq.mpr (by simpa using hboost : |v 0| ≤ |2|)
    linarith
  have hv0_sq_ge : 1 ≤ v 0 ^ 2 := by
    have hnn : 0 ≤ v 1 ^ 2 + v 2 ^ 2 + v 3 ^ 2 := by positivity
    linarith
  constructor
  · rw [hquad, hspatial, abs_le]
    constructor <;> linarith
  · simp [boostTwoNoiseMatrix]
    norm_num

/-! ### 4. Condensed Two-Verifier `[EffectiveEpi]` Geodesic Descent -/

/-- If the reported functions on any `[EffectiveEpi]` cover `p : S ⟶ T` in `LightProfinite`
agree on the five directional Hessian readings `H_ray : Fin 5 → C(S, ℝ)` along every fibre of `p`,
then the weighted reading `□_g Φ = ∑_{i=0}^4 wᵢ Hᵢ` descends uniquely to a
continuous observable on `T`. -/
theorem two_verifier_effective_epi_geodesic_wave_descent
    {S T : LightProfinite.{0}} (p : S ⟶ T) [EffectiveEpi p]
    (H_ray : Fin 5 → C(S, ℝ))
    (hagree : ∀ i : Fin 5, ∀ s₁ s₂ : S, p s₁ = p s₂ → H_ray i s₁ = H_ray i s₂) :
    ∃! boxPhi : C(T, ℝ), ∀ s : S,
      boxPhi (p s) = ∑ i : Fin 5, fiveGeodesicWeight i * H_ray i s := by
  let obs : C(S, ℝ) :=
    { toFun := fun s => ∑ i : Fin 5, fiveGeodesicWeight i * H_ray i s
      continuous_toFun := by
        refine continuous_finsetSum _ fun i _ => ?_
        exact continuous_const.mul (H_ray i).continuous }
  refine (two_verifier_reproducibility_iff_descent p obs).mp ?_
  intro s₁ s₂ hEq
  change (∑ i : Fin 5, fiveGeodesicWeight i * H_ray i s₁) =
    ∑ i : Fin 5, fiveGeodesicWeight i * H_ray i s₂
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [hagree i s₁ s₂ hEq]


/-! ## What four rays cannot do -/

/-- Four timelike outer products cannot give the inverse metric. -/
theorem four_timelike_resolution_impossible
    (V : Matrix (Fin 4) (Fin 4) ℝ) (w : Fin 4 → ℝ)
    (hv : ∀ i, 0 < etaInner (V i) (V i)) :
    V.transpose * Matrix.diagonal w * V ≠ Matrix.diagonal etaDiag := by
  intro h
  let G := Matrix.diagonal etaDiag
  have hG : G * G = 1 := by
    rw [show G = Matrix.diagonal etaDiag from rfl, Matrix.diagonal_mul_diagonal]
    ext i j
    simp [Matrix.diagonal_apply, Matrix.one_apply, etaDiag]
    split_ifs <;> norm_num
  have hi : (G * V.transpose) * (Matrix.diagonal w * V) = 1 := by
    rw [Matrix.mul_assoc, ← Matrix.mul_assoc V.transpose, h]
    exact hG
  have rev := mul_eq_one_comm.mp hi
  have hrow (j : Fin 4) : w 0 * etaInner (V 0) (V j) = if 0 = j then 1 else 0 := by
    have hh := congrArg (fun M : Matrix (Fin 4) (Fin 4) ℝ => M 0 j) rev
    simp only [G, Matrix.mul_apply, Matrix.transpose_apply,
      Matrix.one_apply, Fin.sum_univ_four] at hh
    simp [etaDiag] at hh
    unfold etaInner
    convert hh using 1
    ring
  have hw : w 0 ≠ 0 := by
    intro hz
    simpa [hz] using hrow 0
  exact mul_ne_zero hw (no_two_orthogonal_timelike_vectors _ _ (hv 0) (hv 1))
    (by simpa using hrow 1)

/-! ## The event witness and the limit from measured inputs -/

/-- The constant is the numerator, before division by the squared duration.
The companion program recomputes the counts from the order. -/
theorem event_order_numerator :
    let f₂ : ℝ := 2520 / (225 * 224)
    let f₃ : ℝ := 5352 / (225 * 224 * 223)
    let f₄ : ℝ := 6019 / (225 * 224 * 223 * 222)
    1 - 20*f₂ = 0 ∧ 1 - 2100*f₃ = 0 ∧
    70*(1-20*f₂) - 84*(1-2100*f₃) + 33*(1-705600*f₄) = -(191180 / 8251 : ℝ) := by
  norm_num

open Filter Topology

/-- The three observed, duration-normalized sequences must converge
on the same field. A zero ensemble mean does not give this bound. -/
theorem pair_limit_forces_zero (R Ruu Juu trJ lam : ℝ)
    (trace : lam = (-R + 3 * trJ) / 4)
    (reduced : Ruu - R / 2 - 3 * (Juu - trJ / 2) = lam)
    (d v w err : ℕ → ℝ)
    (hd : Tendsto d atTop (𝓝 (chainDeficit2 R Ruu)))
    (hv : Tendsto v atTop (𝓝 (fieldVar1 Juu trJ)))
    (hw : Tendsto w atTop (𝓝 (fieldVar2 Juu trJ)))
    (he : Tendsto err atTop (𝓝 0))
    (bound : ∀ n, |315/2 * d n + (4410 * v n - 5670 * w n)/13| ≤ err n) :
    lam = 0 := by
  have lim := (hd.const_mul (315/2)).add
    (((hv.const_mul 4410).sub (hw.const_mul 5670)).div_const 13)
  have hz : Tendsto (fun n => 315/2 * d n + (4410 * v n - 5670 * w n)/13)
      atTop (𝓝 0) := squeeze_zero_norm bound he
  have h := tendsto_nhds_unique lim hz
  rw [causal_pair_B_exact_identity, reduced, ← trace, sub_self] at h
  unfold causalPairReading at h
  linarith

/-- Without the reduced temporal equation the two terms can cancel. -/
theorem pair_zero_with_nonzero_trace :
    let R : ℝ := -3
    let Ruu : ℝ := 1
    (315/2 * chainDeficit2 R Ruu + (4410 * fieldVar1 0 0 - 5670 * fieldVar2 0 0)/13 = 0) ∧
      -R/4 ≠ 0 := by
  norm_num [chainDeficit2, fieldVar1, fieldVar2]

/-! ## What the chord data can determine about clock errors

The two devices have readings t + a t³ + o(t³) for setting the
endpoints and t + b t³ + o(t³) for reporting a direct chord. Here
u and v are the two endpoint radii in units of the labelled radius.
The guide derives the limiting formula from the time expansion.
-/

/-- Limiting sectional reading after cancellation of the quadratic term. -/
def clockSection (u v g K a b : ℝ) : ℝ :=
  let L := u^2 + v^2 + 2*u*v*g
  let M := u^4 + v^4 + u*v*(u^2 + v^2)*g
  K + 6*(a*M - b*L^2)/(u^2*v^2)

theorem split_clock_error (g K a b : ℝ) :
    clockSection 1 1 g K a b = K + 6*(a-4*b)*(2+2*g) + 24*b*(1-g^2) := by
  unfold clockSection
  ring

/-- The same observed data on every equal-radius chord for different
clocks and curvatures. The shift is a constant-curvature tensor. -/
theorem all_equal_radii_indistinguishable (g K a b t : ℝ) :
    clockSection 1 1 g (K-24*t*(1-g^2)) (a+4*t) (b+t) =
      clockSection 1 1 g K a b := by
  rw [split_clock_error, split_clock_error]
  ring

/-- The one relation among the 21 chords. The companion program
verifies its three moment identities on the actual rays. -/
theorem recover_clock_difference {ι : Type*} [Fintype ι]
    (c g K : ι → ℝ) (a b : ℝ)
    (hK : ∑ i, c i * K i = 0)
    (hL : ∑ i, c i * (2+2*g i) = 124)
    (hG : ∑ i, c i * (1-g i^2) = 0) :
    (∑ i, c i * clockSection 1 1 (g i) (K i) a b) / 744 = a - 4*b := by
  have h (i : ι) : c i * clockSection 1 1 (g i) (K i) a b =
      c i * K i + 6*(a-4*b)*(c i * (2+2*g i)) + 24*b*(c i * (1-g i^2)) := by
    rw [split_clock_error]
    ring
  simp_rw [h]
  rw [Finset.sum_add_distrib, Finset.sum_add_distrib, ← Finset.mul_sum, ← Finset.mul_sum,
    hK, hL, hG]
  ring

/-- One additional shape on a single pair separates both cubic errors.
It requires a new observation at each of the two radii. -/
theorem asymmetric_clock_recovery (g K a b : ℝ) :
    let α := a - 4*b
    let y := clockSection 1 1 g K a b
    let z := clockSection 1 (1/2) g K a b
    let recovered := 2/81 * (z-y-(27/2+3*g)*α)
    recovered = b ∧ α + 4*recovered = a ∧
      y - 6*α*(2+2*g) - 24*recovered*(1-g^2) = K := by
  dsimp [clockSection]
  constructor
  · ring
  constructor <;> ring

/-! ## Exact comparison at finite radii in the positive space form

For curvature k > 0 put x = sin(√k t)/√k on the radial device.
The chord device reports 2 sin(√k D/2)/√k. A and B are the radial
cosines. The quadric computation is in the guide. These identities
concern the displayed squared chord after that substitution.
-/

def reportedSquared (k x y A B g : ℝ) : ℝ :=
  2*(1 - A*B)/k + 2*g*x*y

theorem finite_chord_excess {k x y A B : ℝ} (g : ℝ)
    (hk : 0 < k) (hx : A^2 = 1 - k*x^2) (hy : B^2 = 1 - k*y^2) :
    reportedSquared k x y A B g - (x^2 + y^2 + 2*g*x*y) = (A-B)^2/k := by
  unfold reportedSquared
  field_simp
  linarith

/-- The entire symmetric record agrees pointwise, not just to fourth order. -/
theorem equal_radius_record {k x A : ℝ}
    (hk : 0 < k) (hx : A^2 = 1 - k*x^2) (g : ℝ) :
    reportedSquared k x x A A g = 2*(1+g)*x^2 := by
  have h := finite_chord_excess g hk hx hx
  rw [sub_self, zero_pow (by decide : 2 ≠ 0), zero_div] at h
  linarith

/-- One deterministic reader cannot return distinct scalar curvatures
from identical squared chords on this common set of addresses. -/
theorem equal_radius_reader_conflict {ι : Type*} {k : ℝ} (hk : 0 < k)
    (x A g : ι → ℝ) (hx : ∀ i, A i ^ 2 = 1 - k*x i ^ 2)
    (read : (ι → ℝ) → ℝ)
    (flat : read (fun i => 2*(1+g i)*x i^2) = 0) :
    read (fun i => reportedSquared k (x i) (x i) (A i) (A i) (g i)) ≠ 12*k := by
  simp_rw [fun i => equal_radius_record hk (hx i) (g i)]
  rw [flat]
  linarith

/-- Unequal positive radii recover the constant curvature in this family
at finite scale. No second scale is needed for this restricted identity. -/
theorem unequal_radius_recovers_curvature {k x y A B : ℝ} (g : ℝ)
    (hk : 0 < k) (hx : A^2 = 1 - k*x^2) (hy : B^2 = 1 - k*y^2)
    (hne : x^2 ≠ y^2) :
    let d := reportedSquared k x y A B g - (x^2 + y^2 + 2*g*x*y)
    0 < d ∧ 4*d / ((x^2-y^2)^2 + 2*d*(x^2+y^2) + d^2) = k := by
  let d := reportedSquared k x y A B g - (x^2 + y^2 + 2*g*x*y)
  have eq : d = (A-B)^2/k := finite_chord_excess g hk hx hy
  have hd := (eq_div_iff hk.ne').mp eq
  have hAB : A ≠ B := by
    intro h
    rw [h] at hx
    apply hne
    apply mul_left_cancel₀ hk.ne'
    linarith
  have pos : 0 < d := eq.symm ▸ div_pos (sq_pos_of_ne_zero (sub_ne_zero.mpr hAB)) hk
  change 0 < d ∧ 4*d / ((x^2-y^2)^2 + 2*d*(x^2+y^2) + d^2) = k
  refine ⟨pos, (div_eq_iff (by positivity)).mpr ?_⟩
  have h₁ : (A+B)^2 = 4 - 2*k*(x^2+y^2) - k*d := by linarith
  have h₂ : (A-B)*(A+B) = k*(y^2-x^2) := by linarith
  have h₃ : (d*k)*(4 - 2*k*(x^2+y^2) - k*d) = (k*(y^2-x^2))^2 := by
    rw [hd, ← h₁, ← h₂, mul_pow]
  apply mul_left_cancel₀ hk.ne'
  linarith

end

end D0.Condensed.CausalGeodesicClosure
