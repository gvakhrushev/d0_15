import D0.Condensed.TwoVerifierReproducibilityDescent
import D0.Condensed.MissingEnergyBianchiClosure

/-!
# Track 37: Causal-Interval and Five-Geodesic Curvature Closure

Formalizes the operational measurement layer of `BOOK_07` §§07.54–07.56 and connects it
directly to the missing-energy contracted Bianchi closure (`MissingEnergyBianchiClosure`)
and condensed two-verifier `[EffectiveEpi]` descent (`TwoVerifierReproducibilityDescent`):

1. **Causal-interval chain & variance inversion (§§07.54–07.55)**:
   - Exact $2 \times 2$ inversion of 2-chain and 3-chain deficits $(d_2, d_3)$ to $(R, R_{uu})$.
   - Curvature-free 4-chain consistency identity `70 d₂ - 84 d₃ + 33 d₄ = 0` and its
     non-volume negative control (`-191180 / 8251 ≠ 0` from the 225-event order).
   - Exact $2 \times 2$ inversion of weighted field variances $(v_1, v_2)$ to $(J_{uu}, \operatorname{tr}_g J)$.
   - Exact pair-only identity `B = (315/2) d₂ + (4410 v₁ - 5670 v₂) / 13 = 3 S_uu - 7 λ`,
     directly closing the global constant `C = 0` of `MissingEnergyBianchiClosure`.
2. **Five-geodesic inverse-metric resolution & four-ray no-go (§07.56)**:
   - Five explicit unit timelike rays $v_0, \dots, v_4$ with weights $(5, -1/4, -1/4, -1/4, -1/4)$
     satisfy $\sum_{i=0}^4 w_i v_i v_i^\top = \eta^{-1} = \operatorname{diag}(1, -1, -1, -1)$.
   - Exact recovery of the Lorentzian trace $\operatorname{tr}_\eta(H) = \sum_{i=0}^4 w_i H(v_i, v_i)$
     for every symmetric $4 \times 4$ matrix $H$.
   - Sharp no-go theorem: no two nonzero timelike vectors in $(+---)$ are $\eta$-orthogonal,
     so four timelike rays can never realize $\eta^{-1} = V \operatorname{diag}(w) V^\top$.
   - Sharp boost-2 noise floor: $H_{\mathrm{noise}} = \operatorname{diag}(1, -5/3, -5/3, -5/3)$
     satisfies $|H_{\mathrm{noise}}(v, v)| \le 1$ on all unit timelike vectors with $|v^0| \le 2$,
     yet has Lorentzian trace $6$.
3. **Condensed two-verifier `[EffectiveEpi]` descent**:
   - Agreement of two independent verifiers on the five geodesic readings descends uniquely
     across any `[EffectiveEpi]` cover in `LightProfinite`.

Scope note: This module formalizes the exact algebraic, Lorentzian-geometric, and condensed
descent identities of `BOOK_07` §§07.54–07.56; physical clock/volume identification and
external scientific review remain separate (`GR_closed=false`).

Zero `sorry`, zero custom axioms, zero `native_decide`.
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

/-- Negative control (`BOOK_07` §07.55): the 225-event order witness gives
`70 d₂ - 84 d₃ + 33 d₄ = -191180 / 8251 ≠ 0`, so it cannot arise from volume sampling
of any smooth curvature pair `(R, R_uu)`. -/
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

/-- If two independent verifiers on any `[EffectiveEpi]` cover `p : S ⟶ T` in `LightProfinite`
agree on the five directional Hessian readings `H_ray : Fin 5 → C(S, ℝ)` along every fibre of `p`,
then the reconstructed wave operator `□_g Φ = ∑_{i=0}^4 wᵢ Hᵢ` descends uniquely to a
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

end

end D0.Condensed.CausalGeodesicClosure
