import Mathlib.Condensed.Light.Explicit
import Mathlib.Tactic
import D0.Condensed.LatremoliereBridgePropinquity
import D0.Bridge.GromovHausdorff

/-!
# Track 28B. Probability weights on grids and numerical stage bounds

Research draft. A nonempty grid carries classical probability weights. Evaluation
is a matrix average with the Frobenius norm. A map between grids pushes
any such weights to weights on the second grid. A single choice works
for every observable with the stated bounds.

The record `LatremoliereQuantumPropinquityTarget` allows its two proposition
fields to be chosen by the caller. This instance proves the chosen bounds
only. Every stage uses the same observable records. Distinct indices have
positive numerical distance even though their observable types agree.

The matrix averages do not supply the full scalar state spaces of quantum
metric spaces. No weak-star metricization, admissible tunnel, tunnel extent
or infimum over tunnels is constructed. Neither a quantum propinquity
limit nor `ASSUMP-RIEFFEL-GHP` follows. The family estimates use only the
points of a light profinite space and a common bound on the supplied scales.
-/

namespace D0.Condensed

open Matrix Real Complex Filter Topology

noncomputable section

local instance : NormedRing Mat16 := Matrix.frobeniusNormedRing
local instance : NormedSpace ℂ Mat16 := Matrix.frobeniusNormedSpace

/-! ## Probability weights and matrix averages -/

/-- A probability distribution on the grid of size `L` in each coordinate. -/
structure StageStateSpace (L : ℕ) where
  weight : (Fin 4 → Fin L) → ℝ
  weight_nonneg : ∀ k, 0 ≤ weight k
  sum_weight_eq_one : ∑ k : Fin 4 → Fin L, weight k = 1

/-- Canonical point-mass (Dirac) state concentrated at grid site `k₀`. -/
def diracStageState {L : ℕ} (k₀ : Fin 4 → Fin L) : StageStateSpace L where
  weight k := if k = k₀ then 1 else 0
  weight_nonneg k := by split_ifs <;> norm_num
  sum_weight_eq_one := by simp

/-- Canonical origin state on the `L`-stage grid (for every `L ≥ 1`). -/
def originStageState (L : ℕ) (hL : 0 < L) : StageStateSpace L :=
  diracStageState (fun _ => ⟨0, hL⟩)

/-- No probability weights exist on the empty grid. For positive `L` a
point mass witnesses nonemptiness, including the one-point stage `L = 1`. -/
theorem stageStateSpace_nonempty_iff (L : ℕ) :
    Nonempty (StageStateSpace L) ↔ 0 < L := by
  refine ⟨fun ⟨μ⟩ => ?_, fun h => ⟨originStageState L h⟩⟩
  by_contra! h
  obtain rfl := Nat.eq_zero_of_le_zero h
  letI : IsEmpty (Fin 4 → Fin 0) := ⟨fun k => Fin.elim0 (k 0)⟩
  simpa using μ.sum_weight_eq_one

/-- Matrix average of the samples of `F` under the chosen weights. -/
def stateEval {B : CurvedFiberBundle} (L : ℕ) (μ : StageStateSpace L)
    (F : CurvedFiberObs B) : Mat16 :=
  ∑ k : Fin 4 → Fin L, (μ.weight k : ℂ) • F.toFun (grid4 L k)

/-- A point mass evaluates the observable at its own grid site. -/
theorem stateEval_dirac {B : CurvedFiberBundle} {L : ℕ}
    (k : Fin 4 → Fin L) (F : CurvedFiberObs B) :
    stateEval L (diracStageState k) F = F.toFun (grid4 L k) := by
  simp [stateEval, diracStageState, ite_smul]

/-- Diameter bound on the unit 4-torus `(S¹)⁴ ⊂ ℂ⁴` in the sup metric.
    `dist (torus4Point x) (torus4Point y) ≤ 2` for all `x, y : Fin 4 → ℝ`. -/
theorem torus4Point_dist_le_two (x y : Fin 4 → ℝ) :
    dist (torus4Point x) (torus4Point y) ≤ 2 := by
  rw [dist_pi_le_iff (by norm_num : (0 : ℝ) ≤ 2)]
  intro r
  rw [dist_eq_norm]
  have hx : ‖torus4Point x r‖ = 1 := by
    unfold torus4Point s1Point
    simpa [mul_assoc, mul_comm, mul_left_comm] using
      Complex.norm_exp_ofReal_mul_I (2 * Real.pi * x r)
  have hy : ‖torus4Point y r‖ = 1 := by
    unfold torus4Point s1Point
    simpa [mul_assoc, mul_comm, mul_left_comm] using
      Complex.norm_exp_ofReal_mul_I (2 * Real.pi * y r)
  calc ‖torus4Point x r - torus4Point y r‖
      ≤ ‖torus4Point x r‖ + ‖torus4Point y r‖ := norm_sub_le _ _
    _ = 2 := by rw [hx, hy]; norm_num

private theorem weighted_grid_diff_le {L : ℕ} (μ : StageStateSpace L)
    (f g : (Fin 4 → Fin L) → Mat16) {C : ℝ} (h : ∀ k, ‖f k - g k‖ ≤ C) :
    ‖(∑ k, (μ.weight k : ℂ) • f k) - ∑ k, (μ.weight k : ℂ) • g k‖ ≤ C := by
  rw [← Finset.sum_sub_distrib]
  refine (norm_sum_le _ _).trans ?_
  calc
    _ ≤ ∑ k, μ.weight k * C := by
      apply Finset.sum_le_sum
      intro k _
      rw [← smul_sub, norm_smul, Complex.norm_real, Real.norm_eq_abs,
        abs_of_nonneg (μ.weight_nonneg k)]
      exact mul_le_mul_of_nonneg_left (h k) (μ.weight_nonneg k)
    _ = C := by rw [← Finset.sum_mul, μ.sum_weight_eq_one, one_mul]

private theorem stateEval_sub_const_le {B : CurvedFiberBundle} {L : ℕ}
    (μ : StageStateSpace L) (F : CurvedFiberObs B) (A : Mat16) {C : ℝ}
    (h : ∀ k, ‖F.toFun (grid4 L k) - A‖ ≤ C) :
    ‖stateEval L μ F - A‖ ≤ C := by
  have hsum : ∑ k, (μ.weight k : ℂ) = 1 := by exact_mod_cast μ.sum_weight_eq_one
  simpa only [stateEval, ← Finset.sum_smul, hsum, one_smul] using
    weighted_grid_diff_le μ (fun k => F.toFun (grid4 L k)) (fun _ => A) h

/-- Compare a matrix average to any single sample on its grid. -/
theorem stateEval_sub_point_le {B : CurvedFiberBundle} (L : ℕ) (μ : StageStateSpace L)
    (F : CurvedFiberObs B) (k₀ : Fin 4 → Fin L) :
    ‖stateEval L μ F - F.toFun (grid4 L k₀)‖ ≤ F.horizLip * (B.cMax * 2) := by
  apply stateEval_sub_const_le
  intro k
  let x := fun r => (k r : ℝ) / (L : ℝ)
  let y := fun r => (k₀ r : ℝ) / (L : ℝ)
  exact (F.horiz_bound x y).trans
    (mul_le_mul_of_nonneg_left
      (mul_le_mul_of_nonneg_left (torus4Point_dist_le_two x y) B.cMax_pos.le) F.horiz_nonneg)

/-- Average the pointwise bound again. The two probability weights already
ensure a nonempty grid. No common reference point is needed. -/
theorem stage_state_average_bound {B : CurvedFiberBundle} {L : ℕ}
    (μ ν : StageStateSpace L) (F : CurvedFiberObs B) :
    ‖stateEval L μ F - stateEval L ν F‖ ≤ F.horizLip * (B.cMax * 2) := by
  apply stateEval_sub_const_le
  intro k
  rw [norm_sub_rev]
  exact stateEval_sub_point_le L ν F k

/-- Original, looser factor-four estimate for matrix averages. This bound
uses no supremum over scalar states or Monge–Kantorovich metric. -/
theorem stage_state_monge_kantorovich_bound {B : CurvedFiberBundle} {L : ℕ} (hL : 0 < L)
    (μ ν : StageStateSpace L) (F : CurvedFiberObs B) :
    ‖stateEval L μ F - stateEval L ν F‖ ≤ F.horizLip * (B.cMax * 4) := by
  let ρ := originStageState L hL
  have h := dist_triangle (stateEval L μ F) (stateEval L ρ F) (stateEval L ν F)
  simp only [dist_eq_norm] at h
  refine h.trans ((add_le_add (stage_state_average_bound μ ρ F)
    (stage_state_average_bound ρ ν F)).trans_eq ?_)
  ring

/-! ## Transport a single distribution for all test observables -/

private def pushGridWeights {L M : ℕ} (μ : StageStateSpace L)
    (p : (Fin 4 → Fin L) → Fin 4 → Fin M) : StageStateSpace M where
  weight k := ∑ j, if p j = k then μ.weight j else 0
  weight_nonneg k := Finset.sum_nonneg fun j _ => by
    split_ifs
    · exact μ.weight_nonneg j
    · exact le_rfl
  sum_weight_eq_one := by
    rw [Finset.sum_comm]
    simpa using μ.sum_weight_eq_one

private theorem stateEval_pushGridWeights {L M : ℕ} (μ : StageStateSpace L)
    (p : (Fin 4 → Fin L) → Fin 4 → Fin M) {B : CurvedFiberBundle} (F : CurvedFiberObs B) :
    stateEval M (pushGridWeights μ p) F = ∑ j, (μ.weight j : ℂ) • F.toFun (grid4 M (p j)) := by
  simp only [stateEval, pushGridWeights, Complex.ofReal_sum, Finset.sum_smul]
  rw [Finset.sum_comm]
  simp [ite_smul]

/-- Each grid point has an approximant on the target grid. Push the weights
through that map before choosing `B` or `F`. The error is at most `cMax π / M`. -/
theorem stage_weights_match {L M : ℕ} (μ : StageStateSpace L) (hM : 0 < M) :
    ∃ ν : StageStateSpace M, ∀ (B : CurvedFiberBundle) (F : CurvedFiberObs B),
      F.curvedLipNorm ≤ 1 →
      ‖stateEval L μ F - stateEval M ν F‖ ≤ (curvedStageBridge B M).length := by
  have hgrid : ∀ j : Fin 4 → Fin L, ∃ k : Fin 4 → Fin M,
      dist (grid4 L j) (grid4 M k) ≤ Real.pi / (M : ℝ) :=
    fun j => torus4_grid_hausdorff_reach (fun r => (j r : ℝ) / (L : ℝ)) hM
  choose p hp using hgrid
  refine ⟨pushGridWeights μ p, fun B F hF => ?_⟩
  rw [stateEval_pushGridWeights, curvedStageBridge_length_eq]
  apply weighted_grid_diff_le μ (fun j => F.toFun (grid4 L j)) (fun j => F.toFun (grid4 M (p j)))
  intro j
  have h1 : F.horizLip ≤ 1 := (le_max_left _ _).trans hF
  have h := F.horiz_bound (fun r => (j r : ℝ) / (L : ℝ)) (fun r => (p j r : ℝ) / (M : ℝ))
  exact h.trans ((mul_le_of_le_one_left
    (mul_nonneg B.cMax_pos.le dist_nonneg) h1).trans
    (mul_le_mul_of_nonneg_left (hp j) B.cMax_pos.le))

/-! ## Limits of the two chosen predicates -/

/-- Zero supplied bounds imply constancy and commutation. Products have a
Leibniz upper bound. The converse and a scalar kernel are separate issues. -/
def RieffelLeibnizAndKernel (B : CurvedFiberBundle) : Prop :=
  (∀ F : CurvedFiberObs B, F.curvedLipNorm = 0 →
    (∀ x y : Fin 4 → ℝ, F.toFun (torus4Point x) = F.toFun (torus4Point y)) ∧
    (∀ x : Fin 4 → ℝ, matComm (B.diracFib x) (F.toFun (torus4Point x)) = 0)) ∧
  (∀ F G : CurvedFiberObs B,
    (F.mul G).curvedLipNorm ≤ F.supBound * G.curvedLipNorm + F.curvedLipNorm * G.supBound)

/-- Both clauses follow from the existing estimates for the supplied bounds. -/
theorem rieffelLeibnizAndKernel_proved (B : CurvedFiberBundle) :
    RieffelLeibnizAndKernel B :=
  ⟨fun F h0 => curved_lip_zero_iff F h0, fun F G => curved_fiber_mul_le F G⟩

/-- For an allowed zero Dirac field, every constant matrix can occur with
zero bounds. The chosen predicate alone cannot force scalar matrices. -/
theorem looseScale_constant_kernel (A : Mat16) :
    ∃ F : CurvedFiberObs (looseScale 0), F.toFun = (fun _ => A) ∧ F.curvedLipNorm = 0 := by
  let F : CurvedFiberObs (looseScale 0) :=
    { toFun := fun _ => A
      horizLip := 0
      horiz_nonneg := le_rfl
      horiz_bound := by intros; simp
      commBound := 0
      comm_nonneg := le_rfl
      comm_le := by intros; simp [looseScale, matComm]
      supBound := ‖A‖
      sup_nonneg := norm_nonneg A
      sup_le := fun _ => le_rfl }
  exact ⟨F, rfl, by simp [F, CurvedFiberObs.curvedLipNorm]⟩

/-- Numerical distance on indices. For distinct indices it adds the two
grid error bounds. It depends on `B` only through `B.cMax`. -/
def curvedStagePropinquity (B : CurvedFiberBundle) (m n : ℕ) : ℝ :=
  if m = n then 0
  else ((curvedStageBridge B (10 ^ m)).comp (curvedStageBridge B (10 ^ n))).length

theorem curvedStagePropinquity_nonneg (B : CurvedFiberBundle) (m n : ℕ) :
    0 ≤ curvedStagePropinquity B m n := by
  unfold curvedStagePropinquity
  split_ifs
  · exact le_rfl
  · exact QuantumBridge.length_nonneg _

theorem curvedStagePropinquity_self (B : CurvedFiberBundle) (m : ℕ) :
    curvedStagePropinquity B m m = 0 := by
  simp [curvedStagePropinquity]

theorem curvedStagePropinquity_eq_sum_lengths (B : CurvedFiberBundle) {m n : ℕ} (hne : m ≠ n) :
    curvedStagePropinquity B m n =
      (curvedStageBridge B (10 ^ m)).length + (curvedStageBridge B (10 ^ n)).length := by
  unfold curvedStagePropinquity QuantumBridge.length QuantumBridge.comp curvedStageBridge
  simp only [hne, ↓reduceIte, zero_add]
  have hm : 0 ≤ B.cMax * D0.Geometry.propinquityPolynomialBound Real.pi (10 ^ m) :=
    mul_nonneg (le_of_lt B.cMax_pos)
      (by unfold D0.Geometry.propinquityPolynomialBound; positivity)
  have hn : 0 ≤ B.cMax * D0.Geometry.propinquityPolynomialBound Real.pi (10 ^ n) :=
    mul_nonneg (le_of_lt B.cMax_pos)
      (by unfold D0.Geometry.propinquityPolynomialBound; positivity)
  rw [max_eq_right (add_nonneg hm hn), max_eq_right hm, max_eq_right hn]

theorem curvedStagePropinquity_symm (B : CurvedFiberBundle) (m n : ℕ) :
    curvedStagePropinquity B m n = curvedStagePropinquity B n m := by
  by_cases h : m = n
  · subst h; rfl
  · have h' : n ≠ m := Ne.symm h
    rw [curvedStagePropinquity_eq_sum_lengths B h, curvedStagePropinquity_eq_sum_lengths B h',
      add_comm]

theorem curvedStagePropinquity_triangle (B : CurvedFiberBundle) (m n p : ℕ) :
    curvedStagePropinquity B m p ≤
      curvedStagePropinquity B m n + curvedStagePropinquity B n p := by
  by_cases hmp : m = p
  · subst hmp
    rw [curvedStagePropinquity_self]
    exact add_nonneg (curvedStagePropinquity_nonneg B m n) (curvedStagePropinquity_nonneg B n m)
  · by_cases hmn : m = n
    · subst hmn; simp [curvedStagePropinquity_self]
    · by_cases hnp : n = p
      · subst hnp; simp [curvedStagePropinquity_self]
      · rw [curvedStagePropinquity_eq_sum_lengths B hmp,
            curvedStagePropinquity_eq_sum_lengths B hmn,
            curvedStagePropinquity_eq_sum_lengths B hnp]
        have hnn : 0 ≤ (curvedStageBridge B (10 ^ n)).length := QuantumBridge.length_nonneg _
        linarith

/-- Numerical conditions only. No separation of distinct stages or
comparison with an admissible tunnel is required. -/
def LatremoliereBridgeMetric (B : CurvedFiberBundle) (d : ℕ → ℕ → ℝ) : Prop :=
  (∀ m, d m m = 0) ∧
  (∀ m n, d m n = d n m) ∧
  (∀ m n p, d m p ≤ d m n + d n p) ∧
  (∀ m n, d m n ≤ ((curvedStageBridge B (10 ^ m)).comp (curvedStageBridge B (10 ^ n))).length) ∧
  (∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ m ≥ N, ∀ n ≥ N, d m n < ε)

/-- The proposed predicate even accepts the identically zero distance. -/
theorem latremoliereBridgeMetric_zero (B : CurvedFiberBundle) :
    LatremoliereBridgeMetric B (fun _ _ => 0) :=
  ⟨fun _ => rfl, fun _ _ => rfl, fun _ _ _ => by simp,
    fun _ _ => QuantumBridge.length_nonneg _, fun _ hε => ⟨0, fun _ _ _ _ => hε⟩⟩

/-- The chosen numerical distance does separate distinct indices. -/
theorem curvedStagePropinquity_pos_of_ne (B : CurvedFiberBundle) {m n : ℕ} (hne : m ≠ n) :
    0 < curvedStagePropinquity B m n := by
  rw [curvedStagePropinquity_eq_sum_lengths B hne,
    curvedStageBridge_length_eq, curvedStageBridge_length_eq]
  unfold D0.Geometry.propinquityPolynomialBound
  have hc := B.cMax_pos
  positivity

/-- Explicit stage-`m, n` upper bound for `curvedStagePropinquity B m n`. -/
theorem curvedStagePropinquity_le_cMax_inv (B : CurvedFiberBundle) (m n : ℕ) :
    curvedStagePropinquity B m n ≤
      B.cMax * (Real.pi * (1 / ((10 ^ m : ℕ) : ℝ) + 1 / ((10 ^ n : ℕ) : ℝ))) := by
  by_cases h : m = n
  · subst h
    rw [curvedStagePropinquity_self]
    have hpos : 0 < B.cMax := B.cMax_pos
    have hpi : 0 < Real.pi := Real.pi_pos
    positivity
  · unfold curvedStagePropinquity
    simp only [h, ↓reduceIte]
    exact curvedStageBridge_cauchy_length B (10 ^ m) (10 ^ n)

/-- A single tail works for all supplied bounds below `C`. No topology on
the family of bundles enters this calculation. -/
private theorem curvedStage_uniform_tail (C ε : ℝ) (hε : 0 < ε) :
    ∃ N : ℕ, ∀ B : CurvedFiberBundle, B.cMax ≤ C →
      ∀ m ≥ N, ∀ n ≥ N, curvedStagePropinquity B m n < ε := by
  have htend : Tendsto (fun m : ℕ => (1 / (10 : ℝ)) ^ m) atTop (nhds 0) :=
    tendsto_pow_atTop_nhds_zero_of_lt_one (by norm_num) (by norm_num)
  have hscaled : Tendsto (fun m : ℕ => C * Real.pi * (1 / (10 : ℝ)) ^ m)
      atTop (nhds 0) := by
    simpa using htend.const_mul (C * Real.pi)
  obtain ⟨N, hN⟩ := eventually_atTop.1 (hscaled.eventually (gt_mem_nhds (half_pos hε)))
  refine ⟨N, fun B hB m hm n hn => ?_⟩
  refine (curvedStagePropinquity_le_cMax_inv B m n).trans_lt ?_
  calc
    _ ≤ C * (Real.pi * (1 / ((10 ^ m : ℕ) : ℝ) + 1 / ((10 ^ n : ℕ) : ℝ))) :=
      mul_le_mul_of_nonneg_right hB (by positivity)
    _ = C * Real.pi * (1 / (10 : ℝ)) ^ m + C * Real.pi * (1 / (10 : ℝ)) ^ n := by
      push_cast
      rw [one_div_pow, one_div_pow, mul_add, mul_add, ← mul_assoc, ← mul_assoc]
    _ < ε / 2 + ε / 2 := add_lt_add (hN m hm) (hN n hn)
    _ = ε := add_halves _

/-- Check the chosen numerical conditions for the explicit sequence. -/
theorem latremoliereBridgeMetric_proved (B : CurvedFiberBundle) :
    LatremoliereBridgeMetric B (curvedStagePropinquity B) := by
  refine ⟨curvedStagePropinquity_self B, curvedStagePropinquity_symm B,
    curvedStagePropinquity_triangle B, ?_, ?_⟩
  · intro m n
    unfold curvedStagePropinquity
    split_ifs
    · exact QuantumBridge.length_nonneg _
    · exact le_rfl
  · intro ε hε
    obtain ⟨N, hN⟩ := curvedStage_uniform_tail B.cMax ε hε
    exact ⟨N, hN B le_rfl⟩

private theorem curvedStage_step_bound (B : CurvedFiberBundle) (k : ℕ) :
    curvedStagePropinquity B k (k + 1) ≤
      D0.Bridge.GromovHausdorff.goldenMetricStep (2 * B.cMax * Real.pi) k := by
  rw [curvedStagePropinquity, if_neg (Nat.ne_of_lt (Nat.lt_succ_self k))]
  exact golden_stage_bridge_step_bound B k

/-! ## An instance of the target record with local predicates -/

/-- The two proposition fields are chosen here. Their proofs apply to
this instance only. The record imposes no separation or tunnel axioms of its own. -/
def d0CurvedPropinquityTarget (B : CurvedFiberBundle) :
    D0.Bridge.GromovHausdorff.LatremoliereQuantumPropinquityTarget where
  Stage _ := CurvedFiberObs B
  LipNorm _ F := F.curvedLipNorm
  lip_nonneg _ F := F.curvedLipNorm_nonneg
  isRieffelLipNorm := RieffelLeibnizAndKernel B
  StateSpace n := StageStateSpace (10 ^ n)
  propinquity := curvedStagePropinquity B
  propinquity_nonneg := curvedStagePropinquity_nonneg B
  isActualQuantumPropinquity := LatremoliereBridgeMetric B (curvedStagePropinquity B)
  stage_step_estimate := ⟨2 * B.cMax * Real.pi, curvedStage_step_bound B⟩

/-- The first proposition reduces to the kernel implication and product bound. -/
theorem d0CurvedPropinquityTarget_rieffel (B : CurvedFiberBundle) :
    (d0CurvedPropinquityTarget B).isRieffelLipNorm :=
  rieffelLeibnizAndKernel_proved B

/-- The second proposition reduces to the numerical conditions above. -/
theorem d0CurvedPropinquityTarget_bridgeMetric (B : CurvedFiberBundle) :
    (d0CurvedPropinquityTarget B).isActualQuantumPropinquity :=
  latremoliereBridgeMetric_proved B

/-- Every stage has a point mass since `10^n` is positive. -/
def d0CurvedPropinquityTarget_state_inhabited (B : CurvedFiberBundle) (n : ℕ) :
    (d0CurvedPropinquityTarget B).StateSpace n :=
  originStageState (10 ^ n) (by positivity)

/-- Equal observable types can receive positive numerical distance.
Only the indices and the common upper bound enter the formula. -/
theorem d0CurvedPropinquityTarget_same_stage_pos (B : CurvedFiberBundle)
    {m n : ℕ} (hne : m ≠ n) :
    (d0CurvedPropinquityTarget B).Stage m = (d0CurvedPropinquityTarget B).Stage n ∧
      0 < (d0CurvedPropinquityTarget B).propinquity m n :=
  ⟨rfl, curvedStagePropinquity_pos_of_ne B hne⟩

/-- What the numerical distance controls. In either direction one can
match grid weights before selecting the observable. The error concerns
matrix averages of the same test function on both grids. -/
theorem d0CurvedPropinquityTarget_match (B : CurvedFiberBundle) (m n : ℕ)
    (μ : StageStateSpace (10 ^ m)) :
    ∃ ν : StageStateSpace (10 ^ n), ∀ F : CurvedFiberObs B, F.curvedLipNorm ≤ 1 →
      ‖stateEval (10 ^ m) μ F - stateEval (10 ^ n) ν F‖ ≤
        (d0CurvedPropinquityTarget B).propinquity m n := by
  change ∃ ν : StageStateSpace (10 ^ n), ∀ F : CurvedFiberObs B, F.curvedLipNorm ≤ 1 →
    ‖stateEval (10 ^ m) μ F - stateEval (10 ^ n) ν F‖ ≤ curvedStagePropinquity B m n
  by_cases h : m = n
  · subst n
    exact ⟨μ, fun F _ => by simp [curvedStagePropinquity_self]⟩
  obtain ⟨ν, hν⟩ := stage_weights_match μ (by positivity : 0 < 10 ^ n)
  refine ⟨ν, fun F hF => ?_⟩
  rw [curvedStagePropinquity_eq_sum_lengths B h]
  exact (hν B F hF).trans (le_add_of_nonneg_left (QuantumBridge.length_nonneg _))

/-! ## Point-indexed families -/

/-- An arbitrary function on the points of `T` with a common upper bound.
The record requires no continuity, naturality or sheaf structure. -/
structure CondensedCurvedFiberFamily (T : LightProfinite.{0}) where
  fiber : T → CurvedFiberBundle
  cMaxUniform : ℝ
  cMaxUniform_pos : 0 < cMaxUniform
  cMax_le : ∀ t : T, (fiber t).cMax ≤ cMaxUniform

/-- Uniform Cauchy estimate on the numerical distances between late indices.
The statement names no limit space. -/
theorem condensed_family_uniform_propinquity {T : LightProfinite.{0}}
    (F : CondensedCurvedFiberFamily T) :
    ∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ t : T, ∀ m ≥ N, ∀ n ≥ N,
      curvedStagePropinquity (F.fiber t) m n < ε := by
  intro ε hε
  obtain ⟨N, hN⟩ := curvedStage_uniform_tail F.cMaxUniform ε hε
  exact ⟨N, fun t => hN (F.fiber t) (F.cMax_le t)⟩

/-- Uniform approximation of matrix averages on late grids. The order of
quantifiers allows one target distribution for all test observables. -/
theorem condensed_family_uniform_weight_match {T : LightProfinite.{0}}
    (F : CondensedCurvedFiberFamily T) (ε : ℝ) (hε : 0 < ε) :
    ∃ N : ℕ, ∀ t : T, ∀ m ≥ N, ∀ n ≥ N, ∀ μ : StageStateSpace (10 ^ m),
      ∃ ν : StageStateSpace (10 ^ n), ∀ A : CurvedFiberObs (F.fiber t), A.curvedLipNorm ≤ 1 →
        ‖stateEval (10 ^ m) μ A - stateEval (10 ^ n) ν A‖ < ε := by
  obtain ⟨N, hN⟩ := condensed_family_uniform_propinquity F ε hε
  refine ⟨N, fun t m hm n hn μ => ?_⟩
  obtain ⟨ν, hν⟩ := d0CurvedPropinquityTarget_match (F.fiber t) m n μ
  exact ⟨ν, fun A hA => (hν A hA).trans_lt (hN t m hm n hn)⟩

/-- The common bound gives a uniform estimate on consecutive indices. -/
theorem condensed_family_uniform_golden_step {T : LightProfinite.{0}}
    (F : CondensedCurvedFiberFamily T) (t : T) (k : ℕ) :
    curvedStagePropinquity (F.fiber t) k (k + 1) ≤
      D0.Bridge.GromovHausdorff.goldenMetricStep (2 * F.cMaxUniform * Real.pi) k := by
  refine (curvedStage_step_bound (F.fiber t) k).trans ?_
  unfold D0.Bridge.GromovHausdorff.goldenMetricStep
  exact mul_le_mul_of_nonneg_right
    (mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left (F.cMax_le t) (by norm_num))
      Real.pi_pos.le) (pow_nonneg D0.Geometry.delta0_nonneg k)

/-! ## Unbounded supplied constants -/

/-- At each positive grid size some recorded bound exceeds `ε`. A large
`cMax` need not indicate a large actual error. In `looseScale` the scale
function stays constant even as the allowed upper bounds grow. -/
theorem unbounded_profinite_distortion_breaks_uniform_propinquity
    (T : LightProfinite.{0}) (family : T → CurvedFiberBundle)
    (hunbounded : ∀ M : ℝ, ∃ t : T, M ≤ (family t).cMax)
    (ε : ℝ) (hε : 0 ≤ ε) {L : ℕ} (hL : 0 < L) :
    ∃ t : T, ε < (curvedStageBridge (family t) L).length := by
  obtain ⟨t, ht⟩ := hunbounded ((ε + 1) * (L : ℝ) / Real.pi)
  exact ⟨t, degenerate_metric_bridge_blowup (family t) ε hε hL ht⟩

/-- For this particular numerical distance a common upper bound is also
necessary for a uniform Cauchy estimate. The necessity proof tests the
consecutive pair `N, N+1`. It says nothing about intrinsic quantum distances. -/
theorem uniform_stage_cauchy_iff_bounded {T : LightProfinite.{0}}
    (family : T → CurvedFiberBundle) :
    (∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ t : T, ∀ m ≥ N, ∀ n ≥ N,
      curvedStagePropinquity (family t) m n < ε) ↔
    ∃ C : ℝ, ∀ t : T, (family t).cMax ≤ C := by
  constructor
  · intro hu
    obtain ⟨N, hN⟩ := hu 1 one_pos
    by_contra h
    push Not at h
    obtain ⟨t, ht⟩ := unbounded_profinite_distortion_breaks_uniform_propinquity T family
      (fun M => (h M).imp fun _ ht => ht.le) 1 zero_le_one (by positivity : 0 < 10 ^ N)
    have hpair := hN t N le_rfl (N+1) (Nat.le_succ _)
    rw [curvedStagePropinquity_eq_sum_lengths _ (Nat.ne_of_lt (Nat.lt_succ_self N))] at hpair
    exact (lt_irrefl (1 : ℝ))
      ((ht.trans_le (le_add_of_nonneg_right (QuantumBridge.length_nonneg _))).trans hpair)
  · rintro ⟨C, hC⟩ ε hε
    obtain ⟨N, hN⟩ := curvedStage_uniform_tail C ε hε
    exact ⟨N, fun t => hN (family t) (hC t)⟩

end

end D0.Condensed
