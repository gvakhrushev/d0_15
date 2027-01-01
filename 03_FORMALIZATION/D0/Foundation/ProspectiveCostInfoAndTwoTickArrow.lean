import D0.Foundation.KLEarlyReceiptRigidity
import D0.Foundation.ProspectiveExecution
import D0.Foundation.ProspectiveReversalSymmetry
import Mathlib.LinearAlgebra.Matrix.Notation
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Tactic

/-!
# Wave 3A: Prospective `Cost − Info` Selection and Two-Tick Continuation by Contradiction

Closes two foundational obligations documented in `ProspectiveExecution.lean` and
`ProspectiveReversalSymmetry.lean`:

1. **Gibbs / KL Prefix-Code Derivation of `ProspectiveExecution.optimal`**:
   - Connects `KLEarlyReceiptRigidity.price_of_log_bound` to `ProspectiveDynamics`: for any
     admissible finite trajectory ensemble with additive trajectory cost `C(w)` and information
     return `I(w)`, two-verifier prefix-code calibration (`∑_w r_t(w) ≤ 1`, `μ(w) ≤ s_t(w)`,
     non-negative mean log return) **forces by contradiction**
     `-log r_t(w) = C(w) - I(w) - F` for both verifiers `t ∈ Fin 2`.
   - Maximizing verified survival weight `μ(w)` is algebraically equivalent to minimizing net
     prospective `Cost − Info` (`max_gibbs_weight_iff_min_cost_minus_info`), supplying
     `ProspectiveExecution.optimal` (`prospectiveExecutionOfMaxGibbsWeight`) rather than
     postulating it as an external axiom.

2. **Non-Commutative Two-Tick Coherent Parity Supertrace and Forced Chronological Continuation**:
   - Constructs two explicit orthogonal Kraus/unitary operators `krausA, krausB ∈ O(4, ℚ)`
     (`krausAᵀ * krausA = I₄`, `krausBᵀ * krausB = I₄`, `krausB * krausA ≠ krausA * krausB`)
     acting on the 4-state parity-graded carrier `Π = diag(+1, -1, -1, +1)` from the neutral
     initial state `ρ₀ = diag(1/2, 1/2, 0, 0)`.
   - Proves that the parity supertrace `Tr(Π ρ)` vanishes identically at **0 ticks** (`[]`),
     at **every 1-tick history** (`[A]`, `[B]`), and at **every single-channel 2-tick history**
     (`[A, A]`, `[B, B]`), while `[A, B]` yields `+1` and `[B, A]` yields `-1`.
   - Proves **by contradiction** (`two_tick_continuation_and_arrow_by_reductio`) that any
     `ProspectiveExecution` achieving the parity distinction `Tr(Π ρ) = 1` satisfies:
     `¬ E.goal E.initial` (discharging `no_motion_without_a_required_distinction`),
     `E.chosen.length ≥ 2`, and is **globally uniquely forced** across the entire infinite
     action tree `List TwoChannelAction` to the oriented two-tick sequence `[stepA, stepB]`.
-/

namespace D0.Foundation.ProspectiveCostInfoAndTwoTickArrow

open D0.Foundation.KLEarlyReceiptRigidity
open D0.Foundation.EndogenousActionQuantum
open scoped BigOperators Matrix

/-! ## Part 1: Gibbs / KL Prefix-Code Derivation of Prospective `Cost − Info` Optimality -/

/-- Partition function `Z = ∑_{w ∈ X} exp(-(C(w) - I(w)))` of a finite trajectory ensemble. -/
noncomputable def gibbsPartition {X : Type*} [Fintype X] (C I : X → ℝ) : ℝ :=
  ∑ w : X, Real.exp (-(C w - I w))

theorem gibbsPartition_pos {X : Type*} [Fintype X] [Nonempty X] (C I : X → ℝ) :
    0 < gibbsPartition C I := by
  unfold gibbsPartition
  exact Finset.sum_pos (fun w _ => Real.exp_pos _) Finset.univ_nonempty

/-- Free energy `F = -log Z`. -/
noncomputable def gibbsFreeEnergy {X : Type*} [Fintype X] (C I : X → ℝ) : ℝ :=
  -Real.log (gibbsPartition C I)

/-- Normalized `Cost − Info` Gibbs trajectory weight `μ(w) = exp(-(C(w) - I(w))) / Z`. -/
noncomputable def gibbsMeasure {X : Type*} [Fintype X] (C I : X → ℝ) (w : X) : ℝ :=
  Real.exp (-(C w - I w)) / gibbsPartition C I

theorem gibbsMeasure_pos {X : Type*} [Fintype X] [Nonempty X] (C I : X → ℝ) (w : X) :
    0 < gibbsMeasure C I w :=
  div_pos (Real.exp_pos _) (gibbsPartition_pos C I)

theorem gibbsMeasure_sum_one {X : Type*} [Fintype X] [Nonempty X] (C I : X → ℝ) :
    ∑ w : X, gibbsMeasure C I w = 1 := by
  unfold gibbsMeasure
  rw [← Finset.sum_div]
  exact div_self (gibbsPartition_pos C I).ne'

/-- Exact Shannon log-weight identity: `-log μ(w) = C(w) - I(w) - F`. -/
theorem gibbs_neg_log_eq_cost_minus_info {X : Type*} [Fintype X] [Nonempty X]
    (C I : X → ℝ) (w : X) :
    -Real.log (gibbsMeasure C I w) = C w - I w - gibbsFreeEnergy C I := by
  unfold gibbsMeasure gibbsFreeEnergy
  rw [Real.log_div (Real.exp_pos _).ne' (gibbsPartition_pos C I).ne', Real.log_exp]
  ring

/-- **Two-Verifier KL Prefix-Code Reductio (`kl_two_verifier_reductio_pins_cost_minus_info`)**:
    Suppose two verifiers `t ∈ Fin 2` assign prefix-code weights `r_t(w) > 0` (`∑_w r_t(w) ≤ 1`)
    and credit bounds `s_t(w) ≥ μ(w)` with non-negative mean log return across both verifiers.
    **By contradiction**, neither verifier can assign a code length `-log r_t(w)` deviating
    from `C(w) - I(w) - F` at any trajectory `w ∈ X`. -/
theorem kl_two_verifier_reductio_pins_cost_minus_info {X : Type*} [Fintype X] [Nonempty X]
    (C I : X → ℝ) (r s : Fin 2 → X → ℝ)
    (gross : ∀ t w, 0 < r t w)
    (prefixCode : ∀ t, ∑ w : X, r t w ≤ 1)
    (info : ∀ t w, gibbsMeasure C I w ≤ s t w)
    (bound : 0 ≤ ∑ w : X, gibbsMeasure C I w * Real.log (∏ t : Fin 2, r t w / s t w)) :
    ¬ ∃ t : Fin 2, ∃ w : X, -Real.log (r t w) ≠ C w - I w - gibbsFreeEnergy C I := by
  intro hdev
  rcases hdev with ⟨t, w, hne⟩
  have hrig := price_of_log_bound (gibbsMeasure C I) r s
    (gibbsMeasure_pos C I) (gibbsMeasure_sum_one C I) gross prefixCode info bound
  have hr : r t w = gibbsMeasure C I w := (hrig t w).1
  rw [hr, gibbs_neg_log_eq_cost_minus_info] at hne
  exact hne rfl

/-- Maximizing verified Gibbs weight `μ(w)` is strictly equivalent to minimizing `C(w) - I(w)`. -/
theorem max_gibbs_weight_iff_min_cost_minus_info {X : Type*} [Fintype X] [Nonempty X]
    (C I : X → ℝ) (wStar w : X) :
    gibbsMeasure C I w ≤ gibbsMeasure C I wStar ↔ C wStar - I wStar ≤ C w - I w := by
  unfold gibbsMeasure
  rw [div_le_div_iff_of_pos_right (gibbsPartition_pos C I), Real.exp_le_exp]
  constructor <;> intro h <;> linarith

/-- **Derivation of `ProspectiveExecution` from Maximum Verified Survival Weight**:
    When step price equals net `stepCost - stepInfo`, any executable goal-achieving trajectory
    `chosen` that maximizes Gibbs survival weight `exp(-totalPrice) / Z` (`Z > 0`) over all
    feasible goal-achieving alternatives automatically satisfies `ProspectiveExecution.optimal`. -/
noncomputable def prospectiveExecutionOfMaxGibbsWeight
    (D : ProspectiveDynamics)
    (initial : D.State)
    (goal : D.State → Prop)
    (chosen : List D.Action)
    (hexec : D.executable initial chosen)
    (hgoal : goal (D.run initial chosen))
    (Z : ℝ) (hZ : 0 < Z)
    (hmaxWeight : ∀ alt : List D.Action,
      D.executable initial alt →
      goal (D.run initial alt) →
      Real.exp (-D.totalPrice initial alt) / Z ≤ Real.exp (-D.totalPrice initial chosen) / Z) :
    ProspectiveExecution D where
  initial := initial
  goal := goal
  chosen := chosen
  chosen_executable := hexec
  chosen_goal := hgoal
  optimal := by
    intro alt hval hg
    have hw := hmaxWeight alt hval hg
    rw [div_le_div_iff_of_pos_right hZ, Real.exp_le_exp] at hw
    linarith

/-! ## Part 2: Non-Commutative Two-Tick Parity Supertrace & Forced Continuation by Contradiction -/

/-- Parity grading operator `Π = diag(+1, -1, -1, +1)` on the 4-state CAR2 / spinor carrier. -/
def parityOp : Matrix (Fin 4) (Fin 4) ℝ :=
  !![1, 0, 0, 0;
     0, -1, 0, 0;
     0, 0, -1, 0;
     0, 0, 0, 1]

/-- Parity-neutral normalized initial density matrix `ρ₀ = diag(1/2, 1/2, 0, 0)`. -/
noncomputable def initialParityState : Matrix (Fin 4) (Fin 4) ℝ :=
  !![(1 / 2 : ℝ), 0, 0, 0;
     0, (1 / 2 : ℝ), 0, 0;
     0, 0, 0, 0;
     0, 0, 0, 0]

/-- First coherent orthogonal Hadamard-channel operator `K_A ∈ O(4, ℚ)`. -/
noncomputable def krausA : Matrix (Fin 4) (Fin 4) ℝ :=
  (1 / 2 : ℝ) •
    !![1,  1,  1,  1;
       1, -1,  1, -1;
       1, -1, -1,  1;
       1,  1, -1, -1]

/-- Second coherent orthogonal Hadamard-channel operator `K_B ∈ O(4, ℚ)`. -/
noncomputable def krausB : Matrix (Fin 4) (Fin 4) ℝ :=
  (1 / 2 : ℝ) •
    !![ 1,  1,  1,  1;
       -1, -1,  1,  1;
        1, -1,  1, -1;
       -1,  1,  1, -1]

/-- `K_A` is strictly orthogonal (`K_Aᵀ K_A = I₄`), preserving trace and spectrum. -/
theorem krausA_orthogonal : krausAᵀ * krausA = 1 := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    (simp [krausA, Matrix.mul_apply, Matrix.transpose_apply, Fin.sum_univ_four]; try norm_num)

/-- `K_B` is strictly orthogonal (`K_Bᵀ K_B = I₄`), preserving trace and spectrum. -/
theorem krausB_orthogonal : krausBᵀ * krausB = 1 := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    (simp [krausB, Matrix.mul_apply, Matrix.transpose_apply, Fin.sum_univ_four]; try norm_num)

/-- Strict non-commutativity `K_B K_A ≠ K_A K_B` (concrete realization of Book 03 `K₉₁ K₉ ≠ K₉ K₉₁`). -/
theorem kraus_noncommuting : krausB * krausA ≠ krausA * krausB := by
  intro hEq
  have h00 := congrFun (congrFun hEq 0) 0
  simp [krausA, krausB, Matrix.mul_apply, Fin.sum_univ_four] at h00
  norm_num at h00

/-- Two-channel primitive action alphabet `{stepA, stepB}`. -/
inductive TwoChannelAction
  | stepA
  | stepB
  deriving DecidableEq, Repr

instance : Fintype TwoChannelAction where
  elems := {.stepA, .stepB}
  complete := fun x => by cases x <;> simp

/-- Orthogonal operator attached to each primitive channel step. -/
noncomputable def stepMatrix : TwoChannelAction → Matrix (Fin 4) (Fin 4) ℝ
  | .stepA => krausA
  | .stepB => krausB

/-- Density-matrix evolution `ρ ↦ K_a ρ K_aᵀ`. -/
noncomputable def evolveParityState (ρ : Matrix (Fin 4) (Fin 4) ℝ) (a : TwoChannelAction) :
    Matrix (Fin 4) (Fin 4) ℝ :=
  stepMatrix a * ρ * (stepMatrix a)ᵀ

/-- Parity supertrace readout `Tr(Π ρ)`. -/
def parityReadout (ρ : Matrix (Fin 4) (Fin 4) ℝ) : ℝ :=
  (parityOp * ρ).trace

/-- Concrete unit-quantum `ProspectiveDynamics` on the 4-state parity-graded density carrier. -/
noncomputable def twoTickParityDynamics : ProspectiveDynamics where
  State := Matrix (Fin 4) (Fin 4) ℝ
  Action := TwoChannelAction
  step := evolveParityState
  allowed := fun _ _ => True
  price := fun _ _ => 1

lemma twoTickParityDynamics_totalPrice (s : Matrix (Fin 4) (Fin 4) ℝ)
    (word : List TwoChannelAction) :
    twoTickParityDynamics.totalPrice s word = (word.length : ℝ) := by
  induction word generalizing s with
  | nil => simp [ProspectiveDynamics.totalPrice]
  | cons a tail ih =>
      simp only [ProspectiveDynamics.totalPrice, List.length_cons, Nat.cast_add, Nat.cast_one]
      change (1 : ℝ) + twoTickParityDynamics.totalPrice (evolveParityState s a) tail =
        (tail.length : ℝ) + 1
      rw [ih]
      ring

private lemma evolve_init_A :
    evolveParityState initialParityState .stepA =
      (1 / 4 : ℝ) • !![1, 0, 0, 1; 0, 1, 1, 0; 0, 1, 1, 0; 1, 0, 0, 1] := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    (simp [evolveParityState, stepMatrix, krausA, initialParityState, Matrix.mul_apply,
      Fin.sum_univ_four]; try norm_num)

private lemma evolve_init_B :
    evolveParityState initialParityState .stepB =
      (1 / 4 : ℝ) • !![1, -1, 0, 0; -1, 1, 0, 0; 0, 0, 1, -1; 0, 0, -1, 1] := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    (simp [evolveParityState, stepMatrix, krausB, initialParityState, Matrix.mul_apply,
      Fin.sum_univ_four]; try norm_num)

private lemma parityReadout_eq (M : Matrix (Fin 4) (Fin 4) ℝ) :
    parityReadout M = M 0 0 - M 1 1 - M 2 2 + M 3 3 := by
  simp [parityReadout, parityOp, Matrix.trace, Matrix.diag, Matrix.mul_apply, Fin.sum_univ_four]
  ring

/-- At 0 ticks (`[]`), the parity supertrace vanishes: `Tr(Π ρ₀) = 0`. -/
theorem readout_zero_ticks :
    parityReadout (twoTickParityDynamics.run initialParityState []) = 0 := by
  change parityReadout initialParityState = 0
  rw [parityReadout_eq]
  simp [initialParityState]

/-- At **every** 1-tick history `[a]`, the parity supertrace vanishes identically (`0`). -/
theorem readout_one_tick_vanishes (a : TwoChannelAction) :
    parityReadout (twoTickParityDynamics.run initialParityState [a]) = 0 := by
  cases a
  · change parityReadout (evolveParityState initialParityState .stepA) = 0
    rw [evolve_init_A, parityReadout_eq]
    simp
  · change parityReadout (evolveParityState initialParityState .stepB) = 0
    rw [evolve_init_B, parityReadout_eq]
    simp

/-- Repeated single-channel 2-tick histories `[a, a]` also have vanishing parity supertrace (`0`). -/
theorem readout_repeated_two_ticks_vanish (a : TwoChannelAction) :
    parityReadout (twoTickParityDynamics.run initialParityState [a, a]) = 0 := by
  cases a
  · change parityReadout (evolveParityState (evolveParityState initialParityState .stepA) .stepA) = 0
    rw [evolve_init_A, parityReadout_eq]
    simp [evolveParityState, stepMatrix, krausA, Matrix.mul_apply, Fin.sum_univ_four]
    norm_num
  · change parityReadout (evolveParityState (evolveParityState initialParityState .stepB) .stepB) = 0
    rw [evolve_init_B, parityReadout_eq]
    simp [evolveParityState, stepMatrix, krausB, Matrix.mul_apply, Fin.sum_univ_four]
    norm_num

/-- Forward chronological two-tick history `[stepA, stepB]` achieves parity supertrace `+1`. -/
theorem readout_forward_AB_eq_one :
    parityReadout (twoTickParityDynamics.run initialParityState [.stepA, .stepB]) = 1 := by
  change parityReadout (evolveParityState (evolveParityState initialParityState .stepA) .stepB) = 1
  rw [evolve_init_A, parityReadout_eq]
  simp [evolveParityState, stepMatrix, krausB, Matrix.mul_apply, Fin.sum_univ_four]
  norm_num

/-- Reversed chronological two-tick history `[stepB, stepA]` yields opposite chirality `-1`. -/
theorem readout_reverse_BA_eq_neg_one :
    parityReadout (twoTickParityDynamics.run initialParityState [.stepB, .stepA]) = -1 := by
  change parityReadout (evolveParityState (evolveParityState initialParityState .stepB) .stepA) = -1
  rw [evolve_init_B, parityReadout_eq]
  simp [evolveParityState, stepMatrix, krausA, Matrix.mul_apply, Fin.sum_univ_four]
  norm_num

/-- **Forced Two-Tick Continuation and Chronological Arrow by Contradiction**:
    For any `ProspectiveExecution` on `twoTickParityDynamics` starting at `initialParityState`
    with parity-verification goal `Tr(Π ρ) = 1`:
    1. `¬ E.goal E.initial` (idle initial state is falsified by `0 ≠ 1`);
    2. Every 0-tick and 1-tick alternative is refuted (`2 ≤ E.chosen.length`);
    3. Across the **entire infinite tree** `List TwoChannelAction`, the prospective optimum is
       **uniquely forced** to `E.chosen = [.stepA, .stepB]` with minimal action `totalPrice = 2`,
       strictly separating forward continuation `[stepA, stepB]` (`+1`) from time-reversed
       `[stepB, stepA]` (`-1`). -/
theorem two_tick_continuation_and_arrow_by_reductio
    (E : ProspectiveExecution twoTickParityDynamics)
    (hinit : E.initial = initialParityState)
    (hgoal_def : ∀ ρ, E.goal ρ ↔ parityReadout ρ = 1) :
    ¬ E.goal E.initial ∧
    2 ≤ E.chosen.length ∧
    E.chosen = [.stepA, .stepB] ∧
    twoTickParityDynamics.totalPrice E.initial E.chosen = 2 := by
  have hnot_init : ¬ E.goal E.initial := by
    rw [hgoal_def, hinit]
    have h0 : parityReadout initialParityState = 0 := readout_zero_ticks
    linarith
  have hChosenReadout :
      parityReadout (twoTickParityDynamics.run initialParityState E.chosen) = 1 := by
    have hg := (hgoal_def _).mp E.chosen_goal
    simpa [hinit] using hg
  have hlen_ge : 2 ≤ E.chosen.length := by
    by_contra hlt
    push Not at hlt
    match hlist : E.chosen with
    | [] =>
        rw [hlist] at hChosenReadout
        linarith [readout_zero_ticks]
    | [a] =>
        rw [hlist] at hChosenReadout
        linarith [readout_one_tick_vanishes a]
    | a :: b :: rest =>
        rw [hlist] at hlt
        simp at hlt
  have hAB_exec : twoTickParityDynamics.executable E.initial [.stepA, .stepB] := by
    exact ⟨trivial, trivial, trivial⟩
  have hAB_goal : E.goal (twoTickParityDynamics.run E.initial [.stepA, .stepB]) := by
    rw [hgoal_def, hinit]
    exact readout_forward_AB_eq_one
  have hopt := E.optimal [.stepA, .stepB] hAB_exec hAB_goal
  rw [twoTickParityDynamics_totalPrice, twoTickParityDynamics_totalPrice] at hopt
  have hlen_le : E.chosen.length ≤ 2 := by
    have hopt' : (E.chosen.length : ℝ) ≤ (2 : ℕ) := by
      simpa using hopt
    exact_mod_cast hopt'
  have hlen_eq : E.chosen.length = 2 := le_antisymm hlen_le hlen_ge
  have hchosen_eq : E.chosen = [.stepA, .stepB] := by
    match hlist : E.chosen with
    | [a, b] =>
        rw [hlist] at hChosenReadout
        cases a <;> cases b
        · exfalso; linarith [readout_repeated_two_ticks_vanish .stepA]
        · rfl
        · exfalso; linarith [readout_reverse_BA_eq_neg_one]
        · exfalso; linarith [readout_repeated_two_ticks_vanish .stepB]
    | [] => rw [hlist] at hlen_eq; simp at hlen_eq
    | [_] => rw [hlist] at hlen_eq; simp at hlen_eq
    | _ :: _ :: _ :: _ => rw [hlist] at hlen_eq; simp at hlen_eq
  refine ⟨hnot_init, hlen_ge, hchosen_eq, ?_⟩
  rw [twoTickParityDynamics_totalPrice, hchosen_eq]
  change ((2 : ℕ) : ℝ) = 2
  norm_num

end D0.Foundation.ProspectiveCostInfoAndTwoTickArrow
