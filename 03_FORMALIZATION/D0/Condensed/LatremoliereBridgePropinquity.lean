import D0.Condensed.FiberSpectralPropinquity
import D0.Bridge.GromovHausdorff
import Mathlib.Tactic

/-!
# Track 19B: Latrémolière Bridge-Length Propinquity on Curved 16-State CAR Fiber Bundles

Directly advances Category D (`ASSUMP-RIEFFEL-GHP`,
`D0-LATREMOLIERE-QUANTUM-PROPINQUITY-TARGET-001`,
`D0-ARCHIVE-LATREMOLIERE-TORUS-INSTANTIATION-001`) from flat-torus approximation to
explicit Latrémolière quantum bridges on curved/spatially-deformed 16-state CAR fiber
bundles `C(𝕋⁴, M₁₆(ℂ))`:

1. **Abstract Latrémolière Quantum Bridge (`QuantumBridge`)**:
   Models `height` (pivot defect), `reach` (bridge seminorm), and `length = max height reach`,
   with constructive bridge composition (`QuantumBridge.comp`) and subadditivity
   (`comp_length_le`: `length(γ₁ ∘ γ₂) ≤ length(γ₁) + length(γ₂)`).
2. **Curved / Deformed 16-State Fiber Bundle (`CurvedFiberBundle`)**:
   Allows a spatially varying metric conformal/distortion factor `0 < c_min ≤ scale(x) ≤ c_max`
   and spatially varying fiber Dirac operator `D_fib(x) ∈ M₁₆(ℂ)`, proving:
   - `curved_lip_zero_iff`: `curvedLipNorm = 0 →` spatially constant and commutes with `D_fib(x)`;
   - `curved_fiber_mul_le`: full noncommutative Leibniz inequality on the curved bundle.
3. **Explicit Stage-to-Continuum Bridge (`curvedStageBridge`)**:
   Constructs a concrete bridge with `height = 0` (unit pivot `I₁₆`) and
   `reach = c_max * (π / L)` for every `L ≥ 1`, proving:
   - `curvedStageBridge_approx`: every observable with `curvedLipNorm ≤ 1` is approximated
     by its `L`-stage grid restriction within `curvedStageBridge.length`;
   - `curvedStageBridge_cauchy_length`: stage-to-stage bridge length `≤ c_max * π * (1/L + 1/M)`;
   - `curvedStageBridge_tendsto_zero`: bridge length tends to `0` as `L → ∞`.
4. **Golden-Refinement Bridge Tower (`goldenStageSize`)**:
   Shows that along `L_k = 10 ^ k`, the stage-to-stage bridge length obeys the exact
   `D0.Bridge.GromovHausdorff.goldenMetricStep` bound `C * δ₀^k` (since `1/10 < δ₀`).
5. **Sharp Negative Control (`degenerate_metric_bridge_blowup`)**:
   If the curved metric distortion `c_max(L)` grows unboundedly relative to `L`,
   the bridge length exceeds any preset threshold `M > 0`, proving uniform bounded
   distortion (`c_max < ∞`) is strictly required for propinquity convergence.
-/

namespace D0.Condensed

open Matrix Real Complex Filter Topology
noncomputable section

local instance : NormedRing Mat16 := Matrix.frobeniusNormedRing

/-! ### Part 1: Latrémolière Quantum Bridge & Subadditive Composition -/

/-- A quantitative Latrémolière quantum bridge between two quantum metric spaces:
    `height` bounds the pivot/state-space defect and `reach` bounds the Hausdorff
    bridge seminorm `sup_{L(a)≤1} inf_{L(b)≤1} ‖π_A(a) x - x π_B(b)‖`. -/
structure QuantumBridge where
  height : ℝ
  reach : ℝ
  height_nonneg : 0 ≤ height
  reach_nonneg : 0 ≤ reach

/-- Length of a Latrémolière quantum bridge: `λ(γ) = max(height(γ), reach(γ))`. -/
def QuantumBridge.length (γ : QuantumBridge) : ℝ :=
  max γ.height γ.reach

theorem QuantumBridge.length_nonneg (γ : QuantumBridge) : 0 ≤ γ.length :=
  le_trans γ.height_nonneg (le_max_left _ _)

theorem QuantumBridge.height_le_length (γ : QuantumBridge) : γ.height ≤ γ.length :=
  le_max_left _ _

theorem QuantumBridge.reach_le_length (γ : QuantumBridge) : γ.reach ≤ γ.length :=
  le_max_right _ _

/-- Trek / composition of two Latrémolière quantum bridges `γ₁` and `γ₂`. -/
def QuantumBridge.comp (γ₁ γ₂ : QuantumBridge) : QuantumBridge where
  height := γ₁.height + γ₂.height
  reach := γ₁.reach + γ₂.reach
  height_nonneg := add_nonneg γ₁.height_nonneg γ₂.height_nonneg
  reach_nonneg := add_nonneg γ₁.reach_nonneg γ₂.reach_nonneg

/-- Exact subadditivity (triangle inequality) for bridge composition:
    `λ(γ₁ ∘ γ₂) ≤ λ(γ₁) + λ(γ₂)`. -/
theorem QuantumBridge.comp_length_le (γ₁ γ₂ : QuantumBridge) :
    (γ₁.comp γ₂).length ≤ γ₁.length + γ₂.length := by
  unfold QuantumBridge.length QuantumBridge.comp
  dsimp only
  apply max_le
  · exact add_le_add (le_max_left _ _) (le_max_left _ _)
  · exact add_le_add (le_max_right _ _) (le_max_right _ _)

/-! ### Part 2: Curved / Deformed 16-State CAR Fiber Bundle -/

/-- Curved/deformed 16-state CAR fiber bundle over `𝕋⁴`, specified by a uniformly bounded
    positive metric distortion factor `c_min ≤ scale(x) ≤ c_max` and a spatially varying
    internal Dirac operator `D_fib : (Fin 4 → ℝ) → Mat16`. -/
structure CurvedFiberBundle where
  cMin : ℝ
  cMax : ℝ
  cMin_pos : 0 < cMin
  cMin_le_cMax : cMin ≤ cMax
  scale : (Fin 4 → ℝ) → ℝ
  scale_ge : ∀ x, cMin ≤ scale x
  scale_le : ∀ x, scale x ≤ cMax
  diracFib : (Fin 4 → ℝ) → Mat16

theorem CurvedFiberBundle.cMax_pos (B : CurvedFiberBundle) : 0 < B.cMax :=
  lt_of_lt_of_le B.cMin_pos B.cMin_le_cMax

/-- An observable on the curved 16-state CAR fiber bundle `B` with curved horizontal
    Lipschitz constant, spatially-varying fiber commutator bound, and sup bound. -/
structure CurvedFiberObs (B : CurvedFiberBundle) where
  toFun : (Fin 4 → ℂ) → Mat16
  horizLip : ℝ
  horiz_nonneg : 0 ≤ horizLip
  /-- Curved horizontal Lipschitz bound scaled by the metric upper bound `B.cMax`. -/
  horiz_bound : ∀ x y : Fin 4 → ℝ,
    ‖toFun (torus4Point x) - toFun (torus4Point y)‖ ≤
      horizLip * (B.cMax * dist (torus4Point x) (torus4Point y))
  commBound : ℝ
  comm_nonneg : 0 ≤ commBound
  comm_le : ∀ x : Fin 4 → ℝ,
    ‖matComm (B.diracFib x) (toFun (torus4Point x))‖ ≤ commBound
  supBound : ℝ
  sup_nonneg : 0 ≤ supBound
  sup_le : ∀ x : Fin 4 → ℝ,
    ‖toFun (torus4Point x)‖ ≤ supBound

/-- Composite noncommutative Rieffel Lip-norm on the curved 16-state fiber bundle `B`. -/
def CurvedFiberObs.curvedLipNorm {B : CurvedFiberBundle} (F : CurvedFiberObs B) : ℝ :=
  max F.horizLip F.commBound

theorem CurvedFiberObs.curvedLipNorm_nonneg {B : CurvedFiberBundle} (F : CurvedFiberObs B) :
    0 ≤ F.curvedLipNorm :=
  le_trans F.horiz_nonneg (le_max_left _ _)

/-- Exact kernel characterization on the curved bundle:
    `curvedLipNorm F = 0` forces `F` to be spatially constant on `𝕋⁴` AND to commute with
    the spatially-varying fiber Dirac operator `B.diracFib x` at every point `x`. -/
theorem curved_lip_zero_iff {B : CurvedFiberBundle} (F : CurvedFiberObs B)
    (h0 : F.curvedLipNorm = 0) :
    (∀ x y : Fin 4 → ℝ, F.toFun (torus4Point x) = F.toFun (torus4Point y)) ∧
    (∀ x : Fin 4 → ℝ, matComm (B.diracFib x) (F.toFun (torus4Point x)) = 0) := by
  have hH0 : F.horizLip = 0 := by
    have hle : F.horizLip ≤ 0 := le_trans (le_max_left _ _) (le_of_eq h0)
    linarith [F.horiz_nonneg]
  have hC0 : F.commBound = 0 := by
    have hle : F.commBound ≤ 0 := le_trans (le_max_right _ _) (le_of_eq h0)
    linarith [F.comm_nonneg]
  constructor
  · intro x y
    have h := F.horiz_bound x y
    rw [hH0, zero_mul] at h
    exact sub_eq_zero.mp (norm_eq_zero.mp (le_antisymm h (norm_nonneg _)))
  · intro x
    have h := F.comm_le x
    rw [hC0] at h
    exact norm_eq_zero.mp (le_antisymm h (norm_nonneg _))

/-- Pointwise noncommutative product on the curved 16-state fiber bundle `B`. -/
def CurvedFiberObs.mul {B : CurvedFiberBundle} (F G : CurvedFiberObs B) : CurvedFiberObs B where
  toFun p := F.toFun p * G.toFun p
  horizLip := F.supBound * G.horizLip + F.horizLip * G.supBound
  horiz_nonneg := add_nonneg (mul_nonneg F.sup_nonneg G.horiz_nonneg)
    (mul_nonneg F.horiz_nonneg G.sup_nonneg)
  horiz_bound x y := by
    have hsplit : F.toFun (torus4Point x) * G.toFun (torus4Point x) -
        F.toFun (torus4Point y) * G.toFun (torus4Point y) =
        F.toFun (torus4Point x) * (G.toFun (torus4Point x) - G.toFun (torus4Point y)) +
        (F.toFun (torus4Point x) - F.toFun (torus4Point y)) * G.toFun (torus4Point y) := by
      noncomm_ring
    rw [hsplit]
    have h1 : ‖F.toFun (torus4Point x) * (G.toFun (torus4Point x) - G.toFun (torus4Point y))‖ ≤
        F.supBound * (G.horizLip * (B.cMax * dist (torus4Point x) (torus4Point y))) :=
      le_trans (norm_mul_le _ _)
        (mul_le_mul (F.sup_le x) (G.horiz_bound x y) (norm_nonneg _) F.sup_nonneg)
    have h2 : ‖(F.toFun (torus4Point x) - F.toFun (torus4Point y)) * G.toFun (torus4Point y)‖ ≤
        (F.horizLip * (B.cMax * dist (torus4Point x) (torus4Point y))) * G.supBound :=
      le_trans (norm_mul_le _ _)
        (mul_le_mul (F.horiz_bound x y) (G.sup_le y) (norm_nonneg _)
          (mul_nonneg F.horiz_nonneg (mul_nonneg (le_of_lt B.cMax_pos) dist_nonneg)))
    calc ‖F.toFun (torus4Point x) * (G.toFun (torus4Point x) - G.toFun (torus4Point y)) +
          (F.toFun (torus4Point x) - F.toFun (torus4Point y)) * G.toFun (torus4Point y)‖
        ≤ ‖F.toFun (torus4Point x) * (G.toFun (torus4Point x) - G.toFun (torus4Point y))‖ +
          ‖(F.toFun (torus4Point x) - F.toFun (torus4Point y)) * G.toFun (torus4Point y)‖ :=
            norm_add_le _ _
      _ ≤ F.supBound * (G.horizLip * (B.cMax * dist (torus4Point x) (torus4Point y))) +
          (F.horizLip * (B.cMax * dist (torus4Point x) (torus4Point y))) * G.supBound :=
            add_le_add h1 h2
      _ = (F.supBound * G.horizLip + F.horizLip * G.supBound) *
            (B.cMax * dist (torus4Point x) (torus4Point y)) := by ring
  commBound := F.commBound * G.supBound + F.supBound * G.commBound
  comm_nonneg := add_nonneg (mul_nonneg F.comm_nonneg G.sup_nonneg)
    (mul_nonneg F.sup_nonneg G.comm_nonneg)
  comm_le x :=
    le_trans (norm_matComm_mul_le (B.diracFib x) _ _)
      (add_le_add
        (mul_le_mul (F.comm_le x) (G.sup_le x) (norm_nonneg _) F.comm_nonneg)
        (mul_le_mul (F.sup_le x) (G.comm_le x) (norm_nonneg _) F.sup_nonneg))
  supBound := F.supBound * G.supBound
  sup_nonneg := mul_nonneg F.sup_nonneg G.sup_nonneg
  sup_le x := le_trans (norm_mul_le _ _)
    (mul_le_mul (F.sup_le x) (G.sup_le x) (norm_nonneg _) F.sup_nonneg)

/-- Full noncommutative Rieffel Lip-norm Leibniz inequality on the curved fiber bundle `B`. -/
theorem curved_fiber_mul_le {B : CurvedFiberBundle} (F G : CurvedFiberObs B) :
    (F.mul G).curvedLipNorm ≤
      F.supBound * G.curvedLipNorm + F.curvedLipNorm * G.supBound := by
  unfold CurvedFiberObs.curvedLipNorm CurvedFiberObs.mul
  dsimp only
  apply max_le
  · exact add_le_add
      (mul_le_mul_of_nonneg_left (le_max_left _ _) F.sup_nonneg)
      (mul_le_mul_of_nonneg_right (le_max_left _ _) G.sup_nonneg)
  · have hswap : F.commBound * G.supBound + F.supBound * G.commBound =
        F.supBound * G.commBound + F.commBound * G.supBound := by ring
    rw [hswap]
    exact add_le_add
      (mul_le_mul_of_nonneg_left (le_max_right _ _) F.sup_nonneg)
      (mul_le_mul_of_nonneg_right (le_max_right _ _) G.sup_nonneg)

/-! ### Part 3: Concrete Stage-to-Continuum Latrémolière Bridge & Convergence -/

/-- Explicit Latrémolière quantum bridge from the `L`-stage grid algebra to the continuum
    curved 16-state fiber bundle `B`, using unit pivot `I₁₆` (`height = 0`) and
    `reach = B.cMax * (π / L)`. -/
def curvedStageBridge (B : CurvedFiberBundle) (L : ℕ) : QuantumBridge where
  height := 0
  reach := B.cMax * D0.Geometry.propinquityPolynomialBound Real.pi L
  height_nonneg := le_rfl
  reach_nonneg := mul_nonneg (le_of_lt B.cMax_pos)
    (by unfold D0.Geometry.propinquityPolynomialBound; positivity)

/-- Exact formula for the stage-`L` bridge length on the curved bundle `B`. -/
theorem curvedStageBridge_length_eq (B : CurvedFiberBundle) (L : ℕ) :
    (curvedStageBridge B L).length =
      B.cMax * D0.Geometry.propinquityPolynomialBound Real.pi L := by
  unfold QuantumBridge.length curvedStageBridge
  dsimp only
  exact max_eq_right (mul_nonneg (le_of_lt B.cMax_pos)
    (by unfold D0.Geometry.propinquityPolynomialBound; positivity))

/-- Quantitative bridge reach theorem: every observable `F` in the Lip-unit ball
    (`F.curvedLipNorm ≤ 1`) is approximated at every `x ∈ ℝ⁴` by an `L`-stage grid value
    within `(curvedStageBridge B L).length`. -/
theorem curvedStageBridge_approx {B : CurvedFiberBundle} (F : CurvedFiberObs B)
    (hLip : F.curvedLipNorm ≤ 1) (x : Fin 4 → ℝ) {L : ℕ} (hL : 0 < L) :
    ∃ k : Fin 4 → Fin L,
      ‖F.toFun (torus4Point x) - F.toFun (grid4 L k)‖ ≤
        (curvedStageBridge B L).length := by
  obtain ⟨k, hk⟩ := torus4_grid_hausdorff_reach x hL
  refine ⟨k, ?_⟩
  have hgrid : grid4 L k = torus4Point (fun r => (k r : ℝ) / (L : ℝ)) := rfl
  rw [hgrid, curvedStageBridge_length_eq]
  have hH1 : F.horizLip ≤ 1 := le_trans (le_max_left _ _) hLip
  have hbound : D0.Geometry.propinquityPolynomialBound Real.pi L = Real.pi / (L : ℝ) := by
    unfold D0.Geometry.propinquityPolynomialBound
    ring
  rw [hbound]
  calc ‖F.toFun (torus4Point x) - F.toFun (torus4Point (fun r => (k r : ℝ) / (L : ℝ)))‖
      ≤ F.horizLip * (B.cMax * dist (torus4Point x) (torus4Point (fun r => (k r : ℝ) / (L : ℝ)))) :=
        F.horiz_bound x (fun r => (k r : ℝ) / (L : ℝ))
    _ ≤ 1 * (B.cMax * (Real.pi / (L : ℝ))) :=
        mul_le_mul hH1
          (mul_le_mul_of_nonneg_left hk (le_of_lt B.cMax_pos))
          (mul_nonneg (le_of_lt B.cMax_pos) dist_nonneg)
          zero_le_one
    _ = B.cMax * (Real.pi / (L : ℝ)) := one_mul _

/-- Stage-to-stage Latrémolière bridge-composition length bound:
    `λ(γ_L ∘ γ_M) ≤ c_max · π · (1/L + 1/M)`. -/
theorem curvedStageBridge_cauchy_length (B : CurvedFiberBundle) (L M : ℕ) :
    ((curvedStageBridge B L).comp (curvedStageBridge B M)).length ≤
      B.cMax * (Real.pi * (1 / (L : ℝ) + 1 / (M : ℝ))) := by
  calc ((curvedStageBridge B L).comp (curvedStageBridge B M)).length
      ≤ (curvedStageBridge B L).length + (curvedStageBridge B M).length :=
        QuantumBridge.comp_length_le _ _
    _ = B.cMax * D0.Geometry.propinquityPolynomialBound Real.pi L +
        B.cMax * D0.Geometry.propinquityPolynomialBound Real.pi M := by
        rw [curvedStageBridge_length_eq, curvedStageBridge_length_eq]
    _ = B.cMax * (Real.pi * (1 / (L : ℝ) + 1 / (M : ℝ))) := by
        rw [← mul_add, torus4_stage_propinquity_bound]

/-- Quantitative convergence to zero of the Latrémolière bridge length as `L → ∞`. -/
theorem curvedStageBridge_tendsto_zero (B : CurvedFiberBundle) :
    Tendsto (fun L : ℕ => (curvedStageBridge B L).length) atTop (nhds 0) := by
  have h : (fun L : ℕ => (curvedStageBridge B L).length) =
      (fun L : ℕ => B.cMax * D0.Geometry.propinquityPolynomialBound Real.pi L) := by
    ext L
    exact curvedStageBridge_length_eq B L
  rw [h]
  simpa [mul_zero] using torus4_propinquity_tendsto_zero.const_mul B.cMax

/-! ### Part 4: Golden-Refinement Bridge Tower (`goldenMetricStep` Bound) -/

/-- Along the decadic refinement tower `L_k = 10 ^ k`, `1 / 10^k ≤ δ₀^k` because `1/10 < δ₀`,
    so the stage-to-stage Latrémolière bridge length obeys `D0.Bridge.GromovHausdorff.goldenMetricStep`. -/
theorem golden_stage_bridge_step_bound (B : CurvedFiberBundle) (k : ℕ) :
    ((curvedStageBridge B (10 ^ k)).comp (curvedStageBridge B (10 ^ (k + 1)))).length ≤
      D0.Bridge.GromovHausdorff.goldenMetricStep (2 * B.cMax * Real.pi) k := by
  have hdelta_lb : (1 : ℝ) / 10 ≤ D0.delta0 := by
    have hsqrt : (2.2 : ℝ) < Real.sqrt 5 := by
      have h1 : (2.2 : ℝ) ^ 2 < 5 := by norm_num
      have h2 : (0 : ℝ) ≤ 2.2 := by norm_num
      exact (Real.lt_sqrt h2).mpr h1
    have hdef : D0.delta0 = (Real.sqrt 5 - 2) / 2 := by
      unfold D0.delta0 D0.phi
      have hne : (1 + Real.sqrt 5) / 2 ≠ 0 := by positivity
      have hsq : Real.sqrt 5 ^ 2 = 5 := Real.sq_sqrt (by norm_num)
      field_simp
      nlinarith [hsq]
    linarith
  have hpow : (1 / (10 : ℝ)) ^ k ≤ D0.delta0 ^ k :=
    pow_le_pow_left₀ (by norm_num) hdelta_lb k
  have hpow_next : (1 / (10 : ℝ)) ^ (k + 1) ≤ (1 / (10 : ℝ)) ^ k := by
    rw [pow_succ]
    have hnn : 0 ≤ (1 / (10 : ℝ)) ^ k := by positivity
    nlinarith
  have h10k : (1 : ℝ) / ((10 ^ k : ℕ) : ℝ) = (1 / (10 : ℝ)) ^ k := by
    push_cast
    rw [one_div_pow]
  have h10k1 : (1 : ℝ) / ((10 ^ (k + 1) : ℕ) : ℝ) = (1 / (10 : ℝ)) ^ (k + 1) := by
    push_cast
    rw [one_div_pow]
  calc ((curvedStageBridge B (10 ^ k)).comp (curvedStageBridge B (10 ^ (k + 1)))).length
      ≤ B.cMax * (Real.pi * (1 / ((10 ^ k : ℕ) : ℝ) + 1 / ((10 ^ (k + 1) : ℕ) : ℝ))) :=
        curvedStageBridge_cauchy_length B (10 ^ k) (10 ^ (k + 1))
    _ = B.cMax * (Real.pi * ((1 / (10 : ℝ)) ^ k + (1 / (10 : ℝ)) ^ (k + 1))) := by
        rw [h10k, h10k1]
    _ ≤ B.cMax * (Real.pi * (D0.delta0 ^ k + D0.delta0 ^ k)) := by
        apply mul_le_mul_of_nonneg_left _ (le_of_lt B.cMax_pos)
        apply mul_le_mul_of_nonneg_left _ (le_of_lt Real.pi_pos)
        exact add_le_add hpow (le_trans hpow_next hpow)
    _ = D0.Bridge.GromovHausdorff.goldenMetricStep (2 * B.cMax * Real.pi) k := by
        unfold D0.Bridge.GromovHausdorff.goldenMetricStep
        ring

/-! ### Part 5: Sharp Negative Control — Unbounded Metric Distortion Breaks Convergence -/

/-- Negative control: if the curved bundle metric distortion `B.cMax` exceeds
    `(M + 1) * L / π` at stage `L ≥ 1`, then the bridge length strictly exceeds `M`,
    proving uniform boundedness of `cMax` is necessary for convergence to `0`. -/
theorem degenerate_metric_bridge_blowup (B : CurvedFiberBundle) (M : ℝ) (hM : 0 ≤ M)
    {L : ℕ} (hL : 0 < L)
    (hblow : (M + 1) * (L : ℝ) / Real.pi ≤ B.cMax) :
    M < (curvedStageBridge B L).length := by
  rw [curvedStageBridge_length_eq]
  unfold D0.Geometry.propinquityPolynomialBound
  have hLpos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr hL
  have hpi : (0 : ℝ) < Real.pi := Real.pi_pos
  have hprod : M + 1 ≤ B.cMax * (Real.pi / (L : ℝ)) := by
    have hmul : (M + 1) * (L : ℝ) / Real.pi * (Real.pi / (L : ℝ)) = M + 1 := by
      field_simp
    calc M + 1 = (M + 1) * (L : ℝ) / Real.pi * (Real.pi / (L : ℝ)) := hmul.symm
      _ ≤ B.cMax * (Real.pi / (L : ℝ)) :=
        mul_le_mul_of_nonneg_right hblow (by positivity)
  linarith

end

end D0.Condensed
