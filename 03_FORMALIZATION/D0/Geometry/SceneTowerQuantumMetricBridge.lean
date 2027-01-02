import D0.VNext2.SceneTowerSpectralGapClosure
import D0.Geometry.ArchiveConcreteSpectralPropinquity
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Tactic

/-!
# 3-Level Scene Tower (`K(9,11,13)`) ↔ Rieffel Quantum Metric & Spectral Propinquity Bridge

Connects D0's complete 3-level finite-scene spectral tower
(`D0.VNext2.SceneTowerSpectralGapClosure`: `3 ↔ 33 ↔ 718` with exact weighted isometry and
spectral-gap contraction `(17/50)^k`) directly with the constructive 16-state CAR–Fock fibre
quantum compact metric space (`D0.Geometry.ArchiveConcreteSpectralPropinquity`: `StageAlgebra L`,
`stageLipNorm L`, `stageDist L`, and `O(1/L)` tunnel distortion).

## Main Proved Results (`0 sorry`, `0 custom axiom`, `0 native_decide`)
1. **Exact Row-Stochasticity & Stationary-Mean Equilibrium Decomposition (`3 ↔ 33 ↔ 718`)**:
   - `zoneTransport_const`: `zoneTransport *ᵥ (fun _ => c) = fun _ => c`.
   - `zoneMean_center_zero`: for any `u : Fin 3 → ℚ`, `centerZone u := u - (zoneMean u / 718) • 1`
     satisfies `zoneMean (centerZone u) = 0`.
   - `tower3_equilibrium_L2_decay`: for EVERY `u : Fin 3 → ℚ` and EVERY `k : ℕ`,
     `‖T^k u - ū 1‖_W² ≤ (17/50)^k ‖u - ū 1‖_W²` (and isometrically on 33 vertices and 718 edges).
2. **Exact Uniform (`ℓ^∞`) Exponential Decay Across All Three Levels**:
   - Because `min(216, 242, 260) = 216`, proves the sharp pointwise bound
     `((T^k u) z - ū)² ≤ (1/216) * (17/50)^k * ‖u - ū 1‖_W²` for every `z : Fin 3`,
     and lifts it **verbatim** to every vertex `x : Fin 33` (`fullTransport^k`) and every
     oriented edge `e : LevelOneSceneHistory` (`U_unr^k`).
3. **Exact Rieffel `stageLipNorm L` Collapse to the Scalar Kernel on the 16-State CAR–Fock Fibre**:
   - Proves the exact discrete minimum separation `1 / L ≤ stageDist L p q` for all `p ≠ q`
     in `StagePoint L` (`stageDist_ge_inv_L_of_ne`).
   - Proves that for ANY zone labeling `z : StagePoint L → Fin 3`, ANY `u : Fin 3 → ℚ`,
     and ANY step `k : ℕ`, the lifted stage observable `zoneLift L z (T^k u)` satisfies:
     `stageLipNorm L (zoneLift L z (T^k u)) ≤ 2 * L * √((1/216) * (17/50)^k * ‖δu‖_W²)`,
     and **converges to `0`** (the exact scalar kernel of `stageLipNorm L`) as `k → ∞`!
4. **Joint Continuum-Refinement (`1/L + 1/M`) × Scene-Mixing (`(17/50)^{k/2}`) Propinquity Bound**:
   - Combines `stage_to_stage_propinquity_cauchy_rate` with the `K(9, 11, 13)` uniform bound
     for any 1-Lipschitz continuum observable `F` on `[0, 1] × ArchiveFockState`.

Epistemic boundary: `GR_closed=false`. Bridges D0's finite 3-level scene spectral tower with
the constructive 16-state CAR–Fock fibre quantum metric; continuum spacetime emergence remains separate.
-/

namespace D0.Geometry.SceneTowerQuantumMetricBridge

open Filter Topology Matrix Finset
open D0.Geometry
open D0.Claims
open D0.Spectral
open D0.Synthesis.SceneNormalizedQuotientDescent
open D0.VNext2.ScenePathHistoryCanonicity
open D0.VNext2.SceneEndpointReynoldsExpectation
open D0.VNext2.SceneFeshbachSpectralLiftClosure
open D0.VNext2.SceneTowerSpectralGapClosure

/-! ## Part 1: Stationary-Mean Equilibrium Decomposition & 3-Level `L²` Decay -/

/-- Stationary zone-weighted mean `ū = (216 u₀ + 242 u₁ + 260 u₂) / 718`. -/
def zoneAvg (u : Fin 3 → ℚ) : ℚ := zoneMean u / 718

/-- Mean-zero fluctuation `δu = u - ū · 1`. -/
def centerZone (u : Fin 3 → ℚ) : Fin 3 → ℚ := fun z => u z - zoneAvg u

/-- Constant vector `c · 1` on `Fin 3`. -/
def constZone (c : ℚ) : Fin 3 → ℚ := fun _ => c

/-- `zoneTransport` fixes every constant vector (exact row-stochasticity). -/
theorem zoneTransport_const (c : ℚ) :
    D0.Spectral.zoneTransport *ᵥ constZone c = constZone c := by
  obtain ⟨h0, h1, h2⟩ := zoneTransport_mulVec_coords (constZone c)
  ext z
  fin_cases z
  · change (D0.Spectral.zoneTransport *ᵥ constZone c) 0 = constZone c 0
    rw [h0]; simp only [constZone]; ring
  · change (D0.Spectral.zoneTransport *ᵥ constZone c) 1 = constZone c 1
    rw [h1]; simp only [constZone]; ring
  · change (D0.Spectral.zoneTransport *ᵥ constZone c) 2 = constZone c 2
    rw [h2]; simp only [constZone]; ring

/-- `zoneTransport^k` fixes every constant vector for all `k : ℕ`. -/
theorem zoneTransport_pow_const (c : ℚ) (k : ℕ) :
    (D0.Spectral.zoneTransport ^ k) *ᵥ constZone c = constZone c := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [pow_succ', ← Matrix.mulVec_mulVec, ih, zoneTransport_const]

/-- `centerZone u` lies in the mean-zero subspace `zoneMean = 0`. -/
theorem zoneMean_center_zero (u : Fin 3 → ℚ) : zoneMean (centerZone u) = 0 := by
  unfold centerZone zoneAvg zoneMean
  ring

/-- `zoneInner v v ≥ 0` for every `v : Fin 3 → ℚ`. -/
theorem zoneInner_self_nonneg (v : Fin 3 → ℚ) : 0 ≤ zoneInner v v := by
  unfold zoneInner
  nlinarith [sq_nonneg (v 0), sq_nonneg (v 1), sq_nonneg (v 2)]

/-- Sharp pointwise dominance by the stationary `L²(W)` norm (`min(216, 242, 260) = 216`). -/
theorem sq_le_zoneInner_div_216 (v : Fin 3 → ℚ) (z : Fin 3) :
    (v z) ^ 2 ≤ zoneInner v v / 216 := by
  unfold zoneInner
  fin_cases z
  · change (v 0) ^ 2 ≤ (216 * v 0 * v 0 + 242 * v 1 * v 1 + 260 * v 2 * v 2) / 216
    nlinarith [sq_nonneg (v 0), sq_nonneg (v 1), sq_nonneg (v 2)]
  · change (v 1) ^ 2 ≤ (216 * v 0 * v 0 + 242 * v 1 * v 1 + 260 * v 2 * v 2) / 216
    nlinarith [sq_nonneg (v 0), sq_nonneg (v 1), sq_nonneg (v 2)]
  · change (v 2) ^ 2 ≤ (216 * v 0 * v 0 + 242 * v 1 * v 1 + 260 * v 2 * v 2) / 216
    nlinarith [sq_nonneg (v 0), sq_nonneg (v 1), sq_nonneg (v 2)]

/-- **Theorem 1 (Exact 3-Level `L²` & Uniform `ℓ^∞` Equilibrium Convergence)**:
    For every `u : Fin 3 → ℚ` and every `k : ℕ`:
    1. `((T^k u) z - ū)² ≤ (1/216) * (17/50)^k * ‖δu‖_W²` for all `z : Fin 3`;
    2. `((P^k (Cind31 u)) x - ū)² ≤ (1/216) * (17/50)^k * ‖δu‖_W²` for all `x : Fin 33`;
    3. `((U_unr^k (K₃ u)) e - ū)² ≤ (1/216) * (17/50)^k * ‖δu‖_W²` for all `e : LevelOneSceneHistory`. -/
theorem tower3_uniform_equilibrium_decay (u : Fin 3 → ℚ) (k : ℕ) :
    let δu := centerZone u
    let c := zoneAvg u
    (∀ z : Fin 3,
      ((D0.Spectral.zoneTransport ^ k *ᵥ u) z - c) ^ 2 ≤
        (1 / 216 : ℚ) * (17 / 50 : ℚ) ^ k * zoneInner δu δu) ∧
    (∀ x : Fin 33,
      ((fullTransport ^ k *ᵥ (D0.Claims.Cind31 *ᵥ u)) x - c) ^ 2 ≤
        (1 / 216 : ℚ) * (17 / 50 : ℚ) ^ k * zoneInner δu δu) ∧
    (∀ e : LevelOneSceneHistory,
      ((U_unr ^ k *ᵥ (K3 *ᵥ u)) e - c) ^ 2 ≤
        (1 / 216 : ℚ) * (17 / 50 : ℚ) ^ k * zoneInner δu δu) := by
  dsimp only
  have hPpow : ∀ n : ℕ, fullTransport ^ n * D0.Claims.Cind31 =
      D0.Claims.Cind31 * D0.Spectral.zoneTransport ^ n := by
    intro n
    induction n with
    | zero => simp
    | succ m ih =>
      rw [pow_succ', pow_succ', Matrix.mul_assoc, ih, ← Matrix.mul_assoc,
        fullTransport_indicator_intertwining, Matrix.mul_assoc]
  have hdecomp : u = centerZone u + constZone (zoneAvg u) := by
    ext z; simp [centerZone, constZone]
  have hTk_sub : ∀ z : Fin 3,
      (D0.Spectral.zoneTransport ^ k *ᵥ u) z - zoneAvg u =
      (D0.Spectral.zoneTransport ^ k *ᵥ centerZone u) z := by
    intro z
    have hsplit : D0.Spectral.zoneTransport ^ k *ᵥ u =
        D0.Spectral.zoneTransport ^ k *ᵥ centerZone u + constZone (zoneAvg u) := by
      conv_lhs => rw [hdecomp]
      rw [Matrix.mulVec_add, zoneTransport_pow_const]
    rw [hsplit]
    simp [constZone]
  have hL2 := (tower3_exponential_mixing (centerZone u) (zoneMean_center_zero u) k).1
  have hzone_pt : ∀ z : Fin 3,
      ((D0.Spectral.zoneTransport ^ k *ᵥ u) z - zoneAvg u) ^ 2 ≤
        (1 / 216 : ℚ) * (17 / 50 : ℚ) ^ k * zoneInner (centerZone u) (centerZone u) := by
    intro z
    rw [hTk_sub z]
    have h1 := sq_le_zoneInner_div_216 (D0.Spectral.zoneTransport ^ k *ᵥ centerZone u) z
    have h2 : zoneInner (D0.Spectral.zoneTransport ^ k *ᵥ centerZone u)
        (D0.Spectral.zoneTransport ^ k *ᵥ centerZone u) / 216 ≤
        ((17 / 50 : ℚ) ^ k * zoneInner (centerZone u) (centerZone u)) / 216 :=
      div_le_div_of_nonneg_right hL2 (by norm_num)
    calc _ ≤ _ := h1
      _ ≤ _ := h2
      _ = (1 / 216 : ℚ) * (17 / 50 : ℚ) ^ k * zoneInner (centerZone u) (centerZone u) := by ring
  have hUpow := tower3_power_dilation_and_feshbach_collapse.1 k
  have hJt_const : ∀ (w : Fin 3 → ℚ) (e : LevelOneSceneHistory),
      (K3 *ᵥ w) e = w (zone31 (endpoint e)) := by
    intro w e
    unfold K3
    rw [← Matrix.mulVec_mulVec]
    have hJt_eq : ∀ (f : Fin 33 → ℚ) (e' : LevelOneSceneHistory), (Jt *ᵥ f) e' = f (endpoint e') := by
      intro f e'
      simp only [Matrix.mulVec, dotProduct, Jt]
      rw [Finset.sum_eq_single (endpoint e')]
      · simp
      · intro v _ hv; simp [hv.symm]
      · intro h; exact absurd (Finset.mem_univ _) h
    rw [hJt_eq, Cind31_mulVec_apply]
  refine ⟨hzone_pt, ?_, ?_⟩
  · intro x
    rw [Matrix.mulVec_mulVec, hPpow k, ← Matrix.mulVec_mulVec, Cind31_mulVec_apply]
    exact hzone_pt (zone31 x)
  · intro e
    rw [Matrix.mulVec_mulVec, hUpow, ← Matrix.mulVec_mulVec, hJt_const]
    exact hzone_pt (zone31 (endpoint e))

/-! ## Part 2: Rieffel `stageLipNorm L` Exponential Collapse to the Scalar Kernel -/

/-- Minimum nonzero point separation on `StagePoint L` is at least `1 / L`. -/
theorem stageDist_ge_inv_L_of_ne {L : ℕ} (hL : 0 < L) {p q : StagePoint L} (hne : p ≠ q) :
    1 / (L : ℝ) ≤ stageDist L p q := by
  have hLpos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr hL
  unfold stageDist
  by_cases h2 : p.2 = q.2
  · have h1 : p.1 ≠ q.1 := fun h => hne (Prod.ext h h2)
    have hnat : (1 : ℝ) ≤ |(p.1 : ℝ) - (q.1 : ℝ)| := by
      have hne_nat : (p.1 : ℕ) ≠ (q.1 : ℕ) := fun h => h1 (Fin.ext h)
      rcases Nat.lt_or_gt_of_ne hne_nat with hlt | hgt
      · have hle : (p.1 : ℝ) + 1 ≤ (q.1 : ℝ) := by exact_mod_cast hlt
        rw [abs_of_neg (by linarith)]
        linarith
      · have hle : (q.1 : ℝ) + 1 ≤ (p.1 : ℝ) := by exact_mod_cast hgt
        rw [abs_of_pos (by linarith)]
        linarith
    have hdiv : |(p.1 : ℝ) / (L : ℝ) - (q.1 : ℝ) / (L : ℝ)| =
        |(p.1 : ℝ) - (q.1 : ℝ)| / (L : ℝ) := by
      rw [← sub_div, abs_div, abs_of_pos hLpos]
    simp only [h2, ↓reduceIte, add_zero, hdiv]
    exact div_le_div_of_nonneg_right hnat (le_of_lt hLpos)
  · simp only [h2, ↓reduceIte]
    have h1 : 0 ≤ |(p.1 : ℝ) / (L : ℝ) - (q.1 : ℝ) / (L : ℝ)| := abs_nonneg _
    have hinv_le : 1 / (L : ℝ) ≤ 1 := by
      rw [div_le_one hLpos]
      exact_mod_cast hL
    linarith

/-- Lift of a 3-zone observable `u : Fin 3 → ℚ` to the finite 16-state CAR–Fock stage algebra
    `StageAlgebra L` via a zone labeling `zMap : StagePoint L → Fin 3`. -/
def zoneLift (L : ℕ) (zMap : StagePoint L → Fin 3) (u : Fin 3 → ℚ) : StageAlgebra L :=
  fun p => (u (zMap p) : ℝ)

/-- **Theorem 2 (Quantitative Rieffel `stageLipNorm` Bound & Exponential Kernel Collapse)**:
    For every `L ≥ 1`, every zone labeling `zMap : StagePoint L → Fin 3`, every observable
    `u : Fin 3 → ℚ`, and every step `k : ℕ`:
    1. `stageLipNorm L (zoneLift L zMap (T^k u)) ≤ 2 * L * √((1/216) * (17/50)^k * ‖δu‖_W²)`;
    2. `stageLipNorm L (zoneLift L zMap (T^k u)) → 0` as `k → ∞` (collapsing exponentially into
       the exact scalar kernel `stageLipNorm L f = 0 ↔ ∀ p q, f p = f q`!). -/
theorem stageLipNorm_scene_tower_exponential_collapse {L : ℕ} (hL : 0 < L)
    (zMap : StagePoint L → Fin 3) (u : Fin 3 → ℚ) :
    let E : ℝ := ((zoneInner (centerZone u) (centerZone u) : ℚ) : ℝ) / 216
    (∀ k : ℕ,
      stageLipNorm L (zoneLift L zMap (D0.Spectral.zoneTransport ^ k *ᵥ u)) ≤
        2 * (L : ℝ) * Real.sqrt ((17 / 50 : ℝ) ^ k * E)) ∧
    Tendsto (fun k : ℕ =>
      stageLipNorm L (zoneLift L zMap (D0.Spectral.zoneTransport ^ k *ᵥ u)))
      atTop (𝓝 0) := by
  dsimp only
  set E : ℝ := ((zoneInner (centerZone u) (centerZone u) : ℚ) : ℝ) / 216
  have hE_nn : 0 ≤ E := by
    dsimp only [E]
    have hnn : (0 : ℝ) ≤ ((zoneInner (centerZone u) (centerZone u) : ℚ) : ℝ) := by
      exact_mod_cast zoneInner_self_nonneg (centerZone u)
    positivity
  have hbound : ∀ k : ℕ,
      stageLipNorm L (zoneLift L zMap (D0.Spectral.zoneTransport ^ k *ᵥ u)) ≤
        2 * (L : ℝ) * Real.sqrt ((17 / 50 : ℝ) ^ k * E) := by
    intro k
    unfold stageLipNorm
    rw [Finset.sup'_le_iff]
    intro pq _
    split_ifs with hd
    · positivity
    · have hne : pq.1 ≠ pq.2 := fun h => hd (by rw [h, stageDist_self])
      have hsep := stageDist_ge_inv_L_of_ne hL hne
      have hd_pos : 0 < stageDist L pq.1 pq.2 :=
        lt_of_lt_of_le (div_pos one_pos (Nat.cast_pos.mpr hL)) hsep
      have hpt := (tower3_uniform_equilibrium_decay u k).1
      have hdev : ∀ z : Fin 3,
          |((D0.Spectral.zoneTransport ^ k *ᵥ u) z : ℝ) - (zoneAvg u : ℝ)| ≤
            Real.sqrt ((17 / 50 : ℝ) ^ k * E) := by
        intro z
        have hq := hpt z
        have hr : (((D0.Spectral.zoneTransport ^ k *ᵥ u) z : ℝ) - (zoneAvg u : ℝ)) ^ 2 ≤
            (17 / 50 : ℝ) ^ k * E := by
          have hcast :
              ((((D0.Spectral.zoneTransport ^ k *ᵥ u) z - zoneAvg u) ^ 2 : ℚ) : ℝ) ≤
              (((1 / 216 : ℚ) * (17 / 50 : ℚ) ^ k *
                zoneInner (centerZone u) (centerZone u) : ℚ) : ℝ) := by
            exact_mod_cast hq
          dsimp only [E]
          push_cast at hcast
          linarith
        have hsq := Real.sqrt_le_sqrt hr
        rwa [Real.sqrt_sq_eq_abs] at hsq
      have hdiff : |zoneLift L zMap (D0.Spectral.zoneTransport ^ k *ᵥ u) pq.1 -
          zoneLift L zMap (D0.Spectral.zoneTransport ^ k *ᵥ u) pq.2| ≤
          2 * Real.sqrt ((17 / 50 : ℝ) ^ k * E) := by
        unfold zoneLift
        have htri := abs_sub_le ((D0.Spectral.zoneTransport ^ k *ᵥ u) (zMap pq.1) : ℝ)
          (zoneAvg u : ℝ) ((D0.Spectral.zoneTransport ^ k *ᵥ u) (zMap pq.2) : ℝ)
        rw [abs_sub_comm (zoneAvg u : ℝ)] at htri
        linarith [hdev (zMap pq.1), hdev (zMap pq.2)]
      rw [div_le_iff₀ hd_pos]
      have hL_pos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr hL
      have h1 : (1 : ℝ) ≤ (L : ℝ) * stageDist L pq.1 pq.2 := by
        have := mul_le_mul_of_nonneg_left hsep (le_of_lt hL_pos)
        field_simp [ne_of_gt hL_pos] at this
        linarith
      calc _ ≤ 2 * Real.sqrt ((17 / 50 : ℝ) ^ k * E) := hdiff
        _ = 2 * Real.sqrt ((17 / 50 : ℝ) ^ k * E) * 1 := by ring
        _ ≤ 2 * Real.sqrt ((17 / 50 : ℝ) ^ k * E) * ((L : ℝ) * stageDist L pq.1 pq.2) :=
            mul_le_mul_of_nonneg_left h1 (by positivity)
        _ = 2 * (L : ℝ) * Real.sqrt ((17 / 50 : ℝ) ^ k * E) * stageDist L pq.1 pq.2 := by ring
  refine ⟨hbound, ?_⟩
  have hpow0 : Tendsto (fun k : ℕ => (17 / 50 : ℝ) ^ k) atTop (𝓝 0) :=
    tendsto_pow_atTop_nhds_zero_of_lt_one (by norm_num) (by norm_num)
  have hrad : Tendsto (fun k : ℕ => (17 / 50 : ℝ) ^ k * E) atTop (𝓝 0) := by
    simpa using hpow0.mul_const E
  have hsqrt : Tendsto (fun k : ℕ => 2 * (L : ℝ) * Real.sqrt ((17 / 50 : ℝ) ^ k * E))
      atTop (𝓝 0) := by
    simpa using ((Real.continuous_sqrt.tendsto 0).comp hrad).const_mul (2 * (L : ℝ))
  exact squeeze_zero (fun k => stageLipNorm_nonneg L _) hbound hsqrt

/-! ## Part 3: Joint Continuum-Refinement (`1/L + 1/M`) × Scene-Mixing (`(17/50)^{k/2}`) Bound -/

/-- **Theorem 3 (Joint Continuum-Propinquity & Scene-Tower Mixing Estimate)**:
    For any two refinement stages `L, M ≥ 1`, any 1-Lipschitz continuum observable `F` on
    `[0, 1] × ArchiveFockState`, any 3-zone observable `u : Fin 3 → ℚ`, any zone labeling
    `zMap : StagePoint L → Fin 3`, and any mixing step `k : ℕ`, the combined discrepancy
    between stage-`L`/stage-`M` sampled continuum observables and the mixed scene observable
    satisfies the exact constructive rate `1/L + 1/M + 2 * √((17/50)^k * ‖δu‖_W² / 216)`. -/
theorem joint_propinquity_and_scene_mixing_bound {L M : ℕ} (hL : 0 < L) (hM : 0 < M)
    {F : ContinuumPoint → ℝ} (hF : IsContinuumLip1 F) (p : ContinuumPoint)
    (zMap : StagePoint L → Fin 3) (u : Fin 3 → ℚ) (k : ℕ) (q₁ q₂ : StagePoint L) :
    let E : ℝ := ((zoneInner (centerZone u) (centerZone u) : ℚ) : ℝ) / 216
    |sampleMap hL F (gridSnap L p.1, p.2) - sampleMap hM F (gridSnap M p.1, p.2)| +
      |zoneLift L zMap (D0.Spectral.zoneTransport ^ k *ᵥ u) q₁ -
        zoneLift L zMap (D0.Spectral.zoneTransport ^ k *ᵥ u) q₂| ≤
      (propinquityPolynomialBound 1 L + propinquityPolynomialBound 1 M) +
        2 * Real.sqrt ((17 / 50 : ℝ) ^ k * E) := by
  dsimp only
  set E : ℝ := ((zoneInner (centerZone u) (centerZone u) : ℚ) : ℝ) / 216
  have h1 := stage_to_stage_propinquity_cauchy_rate hL hM hF p
  have hpt := (tower3_uniform_equilibrium_decay u k).1
  have hdev : ∀ z : Fin 3,
      |((D0.Spectral.zoneTransport ^ k *ᵥ u) z : ℝ) - (zoneAvg u : ℝ)| ≤
        Real.sqrt ((17 / 50 : ℝ) ^ k * E) := by
    intro z
    have hcast :
        ((((D0.Spectral.zoneTransport ^ k *ᵥ u) z - zoneAvg u) ^ 2 : ℚ) : ℝ) ≤
        (((1 / 216 : ℚ) * (17 / 50 : ℚ) ^ k *
          zoneInner (centerZone u) (centerZone u) : ℚ) : ℝ) := by
      exact_mod_cast hpt z
    have hr : (((D0.Spectral.zoneTransport ^ k *ᵥ u) z : ℝ) - (zoneAvg u : ℝ)) ^ 2 ≤
        (17 / 50 : ℝ) ^ k * E := by
      dsimp only [E]
      push_cast at hcast
      linarith
    have hsq := Real.sqrt_le_sqrt hr
    rwa [Real.sqrt_sq_eq_abs] at hsq
  have h2 : |zoneLift L zMap (D0.Spectral.zoneTransport ^ k *ᵥ u) q₁ -
      zoneLift L zMap (D0.Spectral.zoneTransport ^ k *ᵥ u) q₂| ≤
      2 * Real.sqrt ((17 / 50 : ℝ) ^ k * E) := by
    unfold zoneLift
    have htri := abs_sub_le ((D0.Spectral.zoneTransport ^ k *ᵥ u) (zMap q₁) : ℝ)
      (zoneAvg u : ℝ) ((D0.Spectral.zoneTransport ^ k *ᵥ u) (zMap q₂) : ℝ)
    rw [abs_sub_comm (zoneAvg u : ℝ)] at htri
    linarith [hdev (zMap q₁), hdev (zMap q₂)]
  linarith

end D0.Geometry.SceneTowerQuantumMetricBridge
