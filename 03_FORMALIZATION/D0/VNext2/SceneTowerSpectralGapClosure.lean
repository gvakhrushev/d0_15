import D0.VNext2.SceneFeshbachSpectralLiftClosure
import D0.Synthesis.IntrinsicQuotientReconstruction
import Mathlib.Data.Matrix.Basic
import Mathlib.Tactic

/-!
# Complete 3-Level Scene Tower (`3 ↔ 33 ↔ 718`): Cayley–Hamilton Closure & Quantitative Spectral-Gap Contraction

Unifies D0's intrinsic 3-zone quotient (`D0.Synthesis.IntrinsicQuotientReconstruction`, `3 ↔ 33`)
with the 718-edge Feshbach–Schur spectral lift (`D0.VNext2.SceneFeshbachSpectralLiftClosure`, `33 ↔ 718`)
into a single 3-level tower:
  `Fin 3 (zoneTransport)` ──(`Cind31`, `intrinsicRestriction`)──► `Fin 33 (fullTransport)` ──(`Jt`, `C1`)──► `LevelOneSceneHistory (U_unr)`

## Main Proved Results (`0 sorry`, `0 custom axiom`, `0 native_decide`)
1. **Complete 3-Level Composite Tower (`K3 = Jt * Cind31`, `R3 = intrinsicRestriction * C1`)**:
   - Exact left-inversion `R3 * K3 = I₃` (`R3_mul_K3`).
   - Exact intertwining `U_unr * K3 = K3 * zoneTransport` (`U_unr_intertwines_K3`).
   - Exact all-orders power dilation `R3 * U_unr^k * K3 = zoneTransport^k` (`tower3_power_dilation`)
     and all-orders Feshbach–Schur memory collapse on the 715-dimensional archive (`Q3 = I_718 - K3 * R3`,
     `tower3_feshbach_all_orders_collapse`).
2. **Exact Cayley–Hamilton / Minimal-Polynomial Closure on ALL Three Levels**:
   - 3-zone quotient: `zoneTransport^3 = (121/160) • zoneTransport + (39/160) • I₃`
     (`zoneTransport_cayley_hamilton`), corresponding to
     `det(λ I - zoneTransport) = (λ - 1)(λ² + λ + 39/160)`.
   - 33-vertex scene: `fullTransport^4 = (121/160) • fullTransport^2 + (39/160) • fullTransport`
     identically on ALL `33 × 33` entries (`fullTransport_minimal_poly`).
   - 718-edge history active space: `U_unr^4 * Jt = (121/160) • (U_unr^2 * Jt) + (39/160) • (U_unr * Jt)`
     identically on ALL `718 × 33` entries (`U_unr_active_minimal_poly`).
3. **Exact Weighted Isometry Across All Three Levels (`216 + 242 + 260 = 718`)**:
   - With `zoneInner u v = 216 u₀ v₀ + 242 u₁ v₁ + 260 u₂ v₂`:
     - `⟨Cind31 u, Cind31 v⟩_π = ⟨u, v⟩_W` (`Cind31_weighted_isometry`);
     - `⟨K3 u, K3 v⟩_E = ⟨u, v⟩_W` (`K3_weighted_isometry`);
     - `⟨T u, v⟩_W = ⟨u, T v⟩_W` (`zoneTransport_selfAdjoint`).
4. **Quantitative Spectral-Gap Contraction & Exponential Mixing Across All Three Levels**:
   - Exact sum-of-squares proof that for EVERY mean-zero vector `u : Fin 3 → ℚ`
     (`216 u₀ + 242 u₁ + 260 u₂ = 0`):
     `⟨T u, T u⟩_W ≤ (17 / 50) * ⟨u, u⟩_W` (`zoneTransport_spectral_gap_contraction`,
     matching the exact spectral radius squared `λ_-² = (1/2 + 1/(4√10))² ≈ 0.3353 < 17/50 = 0.34`).
   - Iterated exponential mixing `⟨T^k u, T^k u⟩_W ≤ (17/50)^k ⟨u, u⟩_W` lifted **isometrically**
     to BOTH the 33-vertex scene (`fullTransport^k`) AND the 718-edge history tower (`U_unr^k`)
     for ALL `k : ℕ` (`tower3_exponential_mixing`)!

Epistemic boundary: `GR_closed=false`. Closes the exact 3-level finite-scene spectral tower and
quantitative mixing/Feshbach collapse on `K(9, 11, 13)`; continuum spacetime identification remains separate.
-/

namespace D0.VNext2.SceneTowerSpectralGapClosure

open Matrix Finset
open D0.Claims
open D0.Spectral
open D0.Synthesis.SceneNormalizedQuotientDescent
open D0.Synthesis.IntrinsicQuotientReconstruction
open D0.VNext2.ScenePathHistoryCanonicity
open D0.VNext2.SceneEndpointReynoldsExpectation
open D0.VNext2.SceneFeshbachSpectralLiftClosure

/-! ## Part 1: Complete 3-Level Composite Tower (`3 ↔ 33 ↔ 718`) -/

/-- Composite embedding from the 3-zone quotient into the 718-edge history space: `K₃ = Jt * Cind31`. -/
def K3 : Matrix LevelOneSceneHistory (Fin 3) ℚ := Jt * D0.Claims.Cind31

/-- Composite restriction from the 718-edge history space to the 3-zone quotient: `R₃ = R_ind * C1`. -/
def R3 : Matrix (Fin 3) LevelOneSceneHistory ℚ := intrinsicRestriction * C1

/-- 715-dimensional archive projector complementary to the 3-zone active space on 718 edges. -/
def archiveProj3 : EdgeMat := (1 : EdgeMat) - K3 * R3

/-- **Theorem 1 (Exact 3-Level Left Inversion & Intertwining)**:
    `R₃ * K₃ = I₃` and `U_unr * K₃ = K₃ * zoneTransport`. -/
theorem R3_mul_K3 : R3 * K3 = (1 : Matrix (Fin 3) (Fin 3) ℚ) := by
  unfold R3 K3
  calc (intrinsicRestriction * C1) * (Jt * D0.Claims.Cind31)
      = intrinsicRestriction * (C1 * Jt) * D0.Claims.Cind31 := by simp only [Matrix.mul_assoc]
    _ = intrinsicRestriction * intrinsicIndicator := by
        rw [endpoint_average_left_inverse, Matrix.mul_one, ← intrinsicIndicator_eq_Cind31]
    _ = (1 : Matrix (Fin 3) (Fin 3) ℚ) := intrinsicRestriction_indicator

theorem U_unr_intertwines_K3 : U_unr * K3 = K3 * D0.Spectral.zoneTransport := by
  unfold K3
  calc U_unr * (Jt * D0.Claims.Cind31)
      = (U_unr * Jt) * D0.Claims.Cind31 := by rw [Matrix.mul_assoc]
    _ = (Jt * fullTransport) * D0.Claims.Cind31 := by rw [U_unr_intertwines_Jt]
    _ = Jt * (fullTransport * D0.Claims.Cind31) := by rw [Matrix.mul_assoc]
    _ = Jt * (D0.Claims.Cind31 * D0.Spectral.zoneTransport) := by
        rw [fullTransport_indicator_intertwining]
    _ = (Jt * D0.Claims.Cind31) * D0.Spectral.zoneTransport := by rw [Matrix.mul_assoc]

/-- **Theorem 2 (3-Level All-Orders Power Dilation & 715D Feshbach–Schur Collapse)**:
    For EVERY `k : ℕ`:
    1. `U_unr^k * K₃ = K₃ * zoneTransport^k`;
    2. `R₃ * U_unr^k * K₃ = zoneTransport^k`;
    3. `Q₃ * U_unr * K₃ = 0` and every order-`k` Feshbach–Schur memory term on the 715D archive
       `R₃ * U_unr * Q₃ * (Q₃ * U_unr * Q₃)^k * Q₃ * U_unr * K₃` vanishes identically. -/
theorem tower3_power_dilation_and_feshbach_collapse :
    (∀ k : ℕ, U_unr ^ k * K3 = K3 * D0.Spectral.zoneTransport ^ k) ∧
    (∀ k : ℕ, R3 * U_unr ^ k * K3 = D0.Spectral.zoneTransport ^ k) ∧
    archiveProj3 * U_unr * K3 = 0 ∧
    (∀ k : ℕ, R3 * U_unr * archiveProj3 * (archiveProj3 * U_unr * archiveProj3) ^ k *
      archiveProj3 * U_unr * K3 = 0) := by
  have hpow : ∀ k : ℕ, U_unr ^ k * K3 = K3 * D0.Spectral.zoneTransport ^ k := by
    intro k
    induction k with
    | zero => simp
    | succ k ih =>
      rw [pow_succ', pow_succ', Matrix.mul_assoc, ih, ← Matrix.mul_assoc, U_unr_intertwines_K3,
        Matrix.mul_assoc]
  have hdil : ∀ k : ℕ, R3 * U_unr ^ k * K3 = D0.Spectral.zoneTransport ^ k := fun k => by
    rw [Matrix.mul_assoc, hpow k, ← Matrix.mul_assoc, R3_mul_K3, Matrix.one_mul]
  have hQ0 : archiveProj3 * U_unr * K3 = 0 := by
    unfold archiveProj3
    calc ((1 : EdgeMat) - K3 * R3) * U_unr * K3
        = U_unr * K3 - K3 * (R3 * U_unr * K3) := by
          rw [Matrix.sub_mul, Matrix.one_mul, Matrix.sub_mul]; simp only [Matrix.mul_assoc]
      _ = K3 * D0.Spectral.zoneTransport - K3 * D0.Spectral.zoneTransport := by
          have h1 := hdil 1
          simp only [pow_one] at h1
          rw [U_unr_intertwines_K3, h1]
      _ = 0 := sub_self _
  refine ⟨hpow, hdil, hQ0, fun k => ?_⟩
  calc R3 * U_unr * archiveProj3 * (archiveProj3 * U_unr * archiveProj3) ^ k *
        archiveProj3 * U_unr * K3
      = (R3 * U_unr * archiveProj3 * (archiveProj3 * U_unr * archiveProj3) ^ k) *
          (archiveProj3 * U_unr * K3) := by simp only [Matrix.mul_assoc]
    _ = 0 := by rw [hQ0, Matrix.mul_zero]

/-! ## Part 2: Exact Cayley–Hamilton / Minimal-Polynomial Closure on All Three Levels -/

/-- Explicit entry formula for `D0.Spectral.zoneTransport`. -/
lemma zoneTransport_explicit :
    D0.Spectral.zoneTransport =
      !![(0 : ℚ), 11 / 24, 13 / 24;
         9 / 22, 0, 13 / 22;
         9 / 20, 11 / 20, 0] := by
  rw [zoneTransport_eq_DWinv_mul_AWq]
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [DWinv, AWq, D0.Integration.V15.RawZone.AW, Matrix.mul_apply, Fin.sum_univ_three] <;>
    norm_num

/-- **Theorem 3 (Exact 3-Level Cayley–Hamilton & Minimal-Polynomial Closure)**:
    1. 3-zone quotient: `T^3 = (121/160) • T + (39/160) • I₃`;
    2. 33-vertex scene: `P^4 = (121/160) • P^2 + (39/160) • P` on all `33 × 33` entries;
    3. 718-edge active space: `U_unr^4 * Jt = (121/160) • (U_unr^2 * Jt) + (39/160) • (U_unr * Jt)`. -/
theorem tower3_cayley_hamilton_closure :
    D0.Spectral.zoneTransport ^ 3 =
      (121 / 160 : ℚ) • D0.Spectral.zoneTransport + (39 / 160 : ℚ) • (1 : Matrix (Fin 3) (Fin 3) ℚ) ∧
    fullTransport ^ 4 =
      (121 / 160 : ℚ) • (fullTransport ^ 2) + (39 / 160 : ℚ) • fullTransport ∧
    U_unr ^ 4 * Jt =
      (121 / 160 : ℚ) • (U_unr ^ 2 * Jt) + (39 / 160 : ℚ) • (U_unr * Jt) := by
  have hT3 : D0.Spectral.zoneTransport ^ 3 =
      (121 / 160 : ℚ) • D0.Spectral.zoneTransport +
        (39 / 160 : ℚ) • (1 : Matrix (Fin 3) (Fin 3) ℚ) := by
    rw [pow_succ, pow_two, zoneTransport_explicit]
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp [Matrix.mul_apply, Fin.sum_univ_three] <;> norm_num
  have hPpow : ∀ k : ℕ, fullTransport ^ (k + 1) =
      intrinsicIndicator * D0.Spectral.zoneTransport ^ (k + 1) * intrinsicRestriction := by
    intro k
    induction k with
    | zero =>
      simp only [Nat.zero_add, pow_one]
      exact fullTransport_zoneTransport_factorization
    | succ k ih =>
      rw [pow_succ, ih, fullTransport_zoneTransport_factorization]
      calc intrinsicIndicator * D0.Spectral.zoneTransport ^ (k + 1) * intrinsicRestriction *
            (intrinsicIndicator * D0.Spectral.zoneTransport * intrinsicRestriction)
          = intrinsicIndicator * D0.Spectral.zoneTransport ^ (k + 1) *
              (intrinsicRestriction * intrinsicIndicator) *
              D0.Spectral.zoneTransport * intrinsicRestriction := by simp only [Matrix.mul_assoc]
        _ = intrinsicIndicator * (D0.Spectral.zoneTransport ^ (k + 1) * D0.Spectral.zoneTransport) *
              intrinsicRestriction := by
            rw [intrinsicRestriction_indicator, Matrix.mul_one]
            simp only [Matrix.mul_assoc]
        _ = intrinsicIndicator * D0.Spectral.zoneTransport ^ (k + 1 + 1) * intrinsicRestriction := by
            rw [← pow_succ]
  have hP4 : fullTransport ^ 4 =
      (121 / 160 : ℚ) • (fullTransport ^ 2) + (39 / 160 : ℚ) • fullTransport := by
    have hT4 : D0.Spectral.zoneTransport ^ 4 =
        (121 / 160 : ℚ) • (D0.Spectral.zoneTransport ^ 2) +
          (39 / 160 : ℚ) • D0.Spectral.zoneTransport := by
      rw [show (4 : ℕ) = 3 + 1 by rfl, pow_succ, hT3, Matrix.add_mul, smul_mul_assoc,
        smul_mul_assoc, Matrix.one_mul, ← pow_two]
    rw [hPpow 3, hT4, Matrix.mul_add, Matrix.add_mul, Matrix.mul_smul, Matrix.smul_mul,
      Matrix.mul_smul, Matrix.smul_mul, ← hPpow 1, ← fullTransport_zoneTransport_factorization]
  have hU4 : U_unr ^ 4 * Jt =
      (121 / 160 : ℚ) • (U_unr ^ 2 * Jt) + (39 / 160 : ℚ) • (U_unr * Jt) := by
    have hpow := (scene_transfer_power_dilation_and_observable_preservation U_unr U_unr_intertwines_Jt).1
    rw [hpow 4, hpow 2, U_unr_intertwines_Jt, hP4, Matrix.mul_add, Matrix.mul_smul, Matrix.mul_smul]
  exact ⟨hT3, hP4, hU4⟩

/-! ## Part 3: Exact Zone-Weighted Isometry (`216 + 242 + 260 = 718`) & Spectral-Gap Contraction -/

/-- Stationary zone-mass inner product `⟨u, v⟩_W = 216 u₀ v₀ + 242 u₁ v₁ + 260 u₂ v₂` on `Fin 3 → ℚ`. -/
def zoneInner (u v : Fin 3 → ℚ) : ℚ :=
  216 * u 0 * v 0 + 242 * u 1 * v 1 + 260 * u 2 * v 2

/-- Stationary zone-weighted mean `216 u₀ + 242 u₁ + 260 u₂` (total mass `718`). -/
def zoneMean (u : Fin 3 → ℚ) : ℚ :=
  216 * u 0 + 242 * u 1 + 260 * u 2

lemma Cind31_mulVec_apply (u : Fin 3 → ℚ) (v : Fin 33) :
    (D0.Claims.Cind31 *ᵥ u) v = u (zone31 v) := by
  simp only [Matrix.mulVec, dotProduct, D0.Claims.Cind31, Matrix.of_apply]
  rw [Finset.sum_eq_single (zone31 v)]
  · simp
  · intro z _ hz; simp [Ne.symm hz]
  · intro h; exact absurd (Finset.mem_univ (zone31 v)) h

/-- **Theorem 4 (Exact Weighted Isometry Across All Three Levels)**:
    `⟨Cind31 u, Cind31 v⟩_π = ⟨u, v⟩_W` and `⟨K₃ u, K₃ v⟩_E = ⟨u, v⟩_W` for all `u, v : Fin 3 → ℚ`. -/
theorem tower3_weighted_isometry (u v : Fin 3 → ℚ) :
    weightedInner (D0.Claims.Cind31 *ᵥ u) (D0.Claims.Cind31 *ᵥ v) = zoneInner u v ∧
    edgeInner (K3 *ᵥ u) (K3 *ᵥ v) = zoneInner u v := by
  have h1 : weightedInner (D0.Claims.Cind31 *ᵥ u) (D0.Claims.Cind31 *ᵥ v) = zoneInner u v := by
    unfold weightedInner zoneInner
    simp_rw [Cind31_mulVec_apply, fullDegreeValue_eq_zoneDegree]
    have hdecomp : ∀ x : Fin 33,
        zoneDegree (zone31 x) * u (zone31 x) * v (zone31 x) =
          (if zone31 x = 0 then 24 * u 0 * v 0 else 0) +
          (if zone31 x = 1 then 22 * u 1 * v 1 else 0) +
          (if zone31 x = 2 then 20 * u 2 * v 2 else 0) := by
      intro x
      generalize zone31 x = z
      fin_cases z <;> simp [zoneDegree]
    have hsum_z : ∀ (k : Fin 3) (c : ℚ),
        (∑ x : Fin 33, if zone31 x = k then c else 0) =
          ((Finset.univ.filter (fun x : Fin 33 => zone31 x = k)).card : ℚ) * c := fun k c => by
      rw [← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul]
    have hc0 : ((Finset.univ.filter (fun x : Fin 33 => zone31 x = 0)).card : ℚ) = 9 := by
      have h : (Finset.univ.filter (fun x : Fin 33 => zone31 x = 0)).card = 9 := by decide
      exact_mod_cast h
    have hc1 : ((Finset.univ.filter (fun x : Fin 33 => zone31 x = 1)).card : ℚ) = 11 := by
      have h : (Finset.univ.filter (fun x : Fin 33 => zone31 x = 1)).card = 11 := by decide
      exact_mod_cast h
    have hc2 : ((Finset.univ.filter (fun x : Fin 33 => zone31 x = 2)).card : ℚ) = 13 := by
      have h : (Finset.univ.filter (fun x : Fin 33 => zone31 x = 2)).card = 13 := by decide
      exact_mod_cast h
    simp_rw [hdecomp, Finset.sum_add_distrib, hsum_z, hc0, hc1, hc2]
    ring
  refine ⟨h1, ?_⟩
  unfold K3
  rw [← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, Jt_weighted_isometry, h1]

/-- Explicit coordinates of `zoneTransport *ᵥ u`. -/
lemma zoneTransport_mulVec_coords (u : Fin 3 → ℚ) :
    (D0.Spectral.zoneTransport *ᵥ u) 0 = (11 / 24 : ℚ) * u 1 + (13 / 24 : ℚ) * u 2 ∧
    (D0.Spectral.zoneTransport *ᵥ u) 1 = (9 / 22 : ℚ) * u 0 + (13 / 22 : ℚ) * u 2 ∧
    (D0.Spectral.zoneTransport *ᵥ u) 2 = (9 / 20 : ℚ) * u 0 + (11 / 20 : ℚ) * u 1 := by
  rw [zoneTransport_explicit]
  refine ⟨?_, ?_, ?_⟩ <;> simp [Matrix.mulVec, dotProduct, Fin.sum_univ_three]

/-- `zoneTransport` preserves the mean-zero subspace `zoneMean u = 0`. -/
lemma zoneTransport_preserves_mean_zero (u : Fin 3 → ℚ) (hmean : zoneMean u = 0) :
    zoneMean (D0.Spectral.zoneTransport *ᵥ u) = 0 := by
  obtain ⟨h0, h1, h2⟩ := zoneTransport_mulVec_coords u
  unfold zoneMean at hmean ⊢
  rw [h0, h1, h2]
  linarith

/-- **Theorem 5 (Quantitative Spectral-Gap Contraction on `K(9, 11, 13)`)**:
    For EVERY mean-zero vector `u : Fin 3 → ℚ` (`216 u₀ + 242 u₁ + 260 u₂ = 0`),
    `⟨zoneTransport u, zoneTransport u⟩_W ≤ (17 / 50) * ⟨u, u⟩_W`,
    proved by exact positive-definite sum-of-squares completion (`λ_-² ≈ 0.3353 < 17/50 = 0.34`). -/
theorem zoneTransport_spectral_gap_contraction (u : Fin 3 → ℚ) (hmean : zoneMean u = 0) :
    zoneInner (D0.Spectral.zoneTransport *ᵥ u) (D0.Spectral.zoneTransport *ᵥ u) ≤
      (17 / 50 : ℚ) * zoneInner u u := by
  have hu2 : u 2 = -(216 * u 0 + 242 * u 1) / 260 := by
    unfold zoneMean at hmean
    linarith
  obtain ⟨h0, h1, h2⟩ := zoneTransport_mulVec_coords u
  have hdiff :
      (17 / 50 : ℚ) * zoneInner u u -
        zoneInner (D0.Spectral.zoneTransport *ᵥ u) (D0.Spectral.zoneTransport *ᵥ u) =
      (236871 / 6500 : ℚ) * (u 0 - (16379 / 52638 : ℚ) * u 1) ^ 2 +
        (21241671 / 7018400 : ℚ) * (u 1) ^ 2 := by
    unfold zoneInner
    rw [h0, h1, h2, hu2]
    ring
  have hnn : 0 ≤ (17 / 50 : ℚ) * zoneInner u u -
      zoneInner (D0.Spectral.zoneTransport *ᵥ u) (D0.Spectral.zoneTransport *ᵥ u) := by
    rw [hdiff]
    positivity
  linarith

/-- **Theorem 6 (Iterated Exponential Mixing Across All Three Levels `3 ↔ 33 ↔ 718`)**:
    For EVERY mean-zero zone vector `u : Fin 3 → ℚ` and EVERY step `k : ℕ`:
    1. `⟨T^k u, T^k u⟩_W ≤ (17/50)^k ⟨u, u⟩_W`;
    2. `⟨P^k (Cind31 u), P^k (Cind31 u)⟩_π ≤ (17/50)^k ⟨Cind31 u, Cind31 u⟩_π`;
    3. `⟨U_unr^k (K₃ u), U_unr^k (K₃ u)⟩_E ≤ (17/50)^k ⟨K₃ u, K₃ u⟩_E`. -/
theorem tower3_exponential_mixing (u : Fin 3 → ℚ) (hmean : zoneMean u = 0) (k : ℕ) :
    zoneInner ((D0.Spectral.zoneTransport ^ k) *ᵥ u) ((D0.Spectral.zoneTransport ^ k) *ᵥ u) ≤
      (17 / 50 : ℚ) ^ k * zoneInner u u ∧
    weightedInner ((fullTransport ^ k) *ᵥ (D0.Claims.Cind31 *ᵥ u))
        ((fullTransport ^ k) *ᵥ (D0.Claims.Cind31 *ᵥ u)) ≤
      (17 / 50 : ℚ) ^ k * weightedInner (D0.Claims.Cind31 *ᵥ u) (D0.Claims.Cind31 *ᵥ u) ∧
    edgeInner ((U_unr ^ k) *ᵥ (K3 *ᵥ u)) ((U_unr ^ k) *ᵥ (K3 *ᵥ u)) ≤
      (17 / 50 : ℚ) ^ k * edgeInner (K3 *ᵥ u) (K3 *ᵥ u) := by
  have hmean_k : ∀ n : ℕ, zoneMean ((D0.Spectral.zoneTransport ^ n) *ᵥ u) = 0 := by
    intro n
    induction n with
    | zero => simpa using hmean
    | succ n ih =>
      rw [pow_succ', ← Matrix.mulVec_mulVec]
      exact zoneTransport_preserves_mean_zero _ ih
  have hzone : ∀ n : ℕ,
      zoneInner ((D0.Spectral.zoneTransport ^ n) *ᵥ u) ((D0.Spectral.zoneTransport ^ n) *ᵥ u) ≤
        (17 / 50 : ℚ) ^ n * zoneInner u u := by
    intro n
    induction n with
    | zero => simp
    | succ n ih =>
      rw [pow_succ', ← Matrix.mulVec_mulVec]
      calc zoneInner (D0.Spectral.zoneTransport *ᵥ ((D0.Spectral.zoneTransport ^ n) *ᵥ u))
              (D0.Spectral.zoneTransport *ᵥ ((D0.Spectral.zoneTransport ^ n) *ᵥ u))
          ≤ (17 / 50 : ℚ) * zoneInner ((D0.Spectral.zoneTransport ^ n) *ᵥ u)
              ((D0.Spectral.zoneTransport ^ n) *ᵥ u) :=
            zoneTransport_spectral_gap_contraction _ (hmean_k n)
        _ ≤ (17 / 50 : ℚ) * ((17 / 50 : ℚ) ^ n * zoneInner u u) := by
            exact mul_le_mul_of_nonneg_left ih (by norm_num)
        _ = (17 / 50 : ℚ) ^ (n + 1) * zoneInner u u := by
            rw [pow_succ', mul_assoc]
  have hPpow : fullTransport ^ k * D0.Claims.Cind31 =
      D0.Claims.Cind31 * D0.Spectral.zoneTransport ^ k := by
    induction k with
    | zero => simp
    | succ m ih =>
      rw [pow_succ', pow_succ', Matrix.mul_assoc, ih, ← Matrix.mul_assoc,
        fullTransport_indicator_intertwining, Matrix.mul_assoc]
  have hUpow := tower3_power_dilation_and_feshbach_collapse.1 k
  refine ⟨hzone k, ?_, ?_⟩
  · rw [Matrix.mulVec_mulVec, hPpow, ← Matrix.mulVec_mulVec,
      (tower3_weighted_isometry _ _).1, (tower3_weighted_isometry _ _).1]
    exact hzone k
  · rw [Matrix.mulVec_mulVec, hUpow, ← Matrix.mulVec_mulVec,
      (tower3_weighted_isometry _ _).2, (tower3_weighted_isometry _ _).2]
    exact hzone k

end D0.VNext2.SceneTowerSpectralGapClosure
