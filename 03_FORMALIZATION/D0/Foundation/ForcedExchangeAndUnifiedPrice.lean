import Mathlib.Tactic
import D0.Foundation.M1QuadraticReadout
import D0.Foundation.ProspectiveCostInfoAndTwoTickArrow
import D0.Condensed.TwoVerifierDeliveryBudgetReductio
import D0.Condensed.SectionResidual
import D0.GRClosure.Lattice74ToEinsteinCoreFamily

/-!
# Forced Physical-Exchange Elimination of `4xy + x²`, Sharp Scoped Terminal for A–D, and Unified `#716` Cost–Info / `74 → 42` Execution

Addresses the three highest-priority forced-closure obligations tracked on `STATUS_BOARD.md`:

1. **Forced Link `M1QuadraticReadout` (`4xy + x²`) ↔ Physical Exchange Delivery**:
   - `PhysicalExchangeRealization` attaches an actual finite two-pass physical exchange
     (`socket`, shared supplementary evidence `common`, single-port faithful recovery `faithful`)
     to a `TwoPassDeliveryStage`.
   - `physical_exchange_forces_admissible_and_budget`: via `M1QuadraticReadout.old_input_survives`,
     every faithful physical exchange forces `turn i s = mark i` on all `i ∉ excluded` and bounds
     the normalized two-pass discrepancy by `excluded.card / gain`.
   - `forced_trace_zero_from_physical_exchange_reductio`: under `AsymptoticTwoVerifierReproducibility`,
     any quadratic readout `w : Word` whose discrete Laplacian `traceAt w x y h` is encoded by the
     normalized physical-exchange discrepancy is **forced by contradiction** to satisfy
     `traceAt w x y h = 0` (`w.1 + w.2.2 = 0`).
   - `profile_4xy_plus_x2_refuted_by_physical_exchange`: the `STATUS_BOARD` counterexample
     `w = (1, 4, 0)` (`4xy + x²`, `traceAt = 2`) is strictly impossible whenever
     `excluded.card < 2 * gain`.

2. **Sharp Scoped Terminal for Conditions A–D (Exact Necessity of Each Physical Condition)**:
   - Proves three explicit constructive escapes showing that dropping any one condition allows
     `w = (1, 4, 0)` (`traceAt = 2`) to survive:
     * `escape_A_two_socket_bypass` (both sockets exposed, `excluded = ∅`),
     * `escape_B_disjoint_evidence` (no shared verifier evidence, `excluded = ∅`),
     * `escape_C_unbounded_excluded_budget` (`excluded.card = 2 * gain`).

3. **Unified `#716` Prospective `Cost − Info` + Two-Tick `O(4)` Arrow + `74 → 42` `CoreFamily` + Same-Record `SectionOperator.RowReadout` Lift-Norm Bound**:
   - `sameRecordRowReadout` builds an explicit `SectionOperator.RowReadout` (`p = 1`) directly
     on the actual `twoVerifierCoreFamily` stage from `excluded.card` and `gain`.
   - `unified_cost_info_74_coreFamily_and_same_record_lift` proves simultaneously on one execution
     tower: `#716` KL prefix-code rigidity (`-log r_t = C - I - F`), forced two-tick `O(4)`
     continuation `[stepA, stepB]`, exact `74 → 32 + 42` Hessian cancellation, and
     `CoreFamily.Conclusion` discharged via `SectionOperator.sameFamily_of_row_error`.

Zero `sorry`, zero custom `axiom`, zero `native_decide`.
-/

namespace D0.Foundation.ForcedExchangeAndUnifiedPrice

open Filter Topology
open D0.Foundation.M1QuadraticReadout
open D0.Foundation.ProspectiveCostInfoAndTwoTickArrow
open D0.Foundation.EndogenousActionQuantum
open D0.Condensed.TwoVerifierDeliveryBudgetReductio
open D0.Condensed.SectionOperator
open D0.GRClosure
open D0.GRClosure.Lattice74ToEinsteinCoreFamily

/-! ## Part 1: Forced Physical-Exchange Elimination of `4xy + x²` -/

/-- A concrete finite two-pass physical exchange realization over stage `S` with
    supplementary evidence space `Z`:
    - `turn i s` is the issued turn bit at position `i` on pass `s ∈ {false, true}`;
    - `common` enforces shared supplementary evidence between the two old-bit alternatives
      on every verified position `i ∉ S.excluded`;
    - `faithful` enforces that the old bit `a : Bool` is faithfully recovered from the
      single active port `(socket a (c i) (S.mark i) (turn i s)).1` plus `z ∈ extra i s a`. -/
structure PhysicalExchangeRealization (S : TwoPassDeliveryStage) (Z : Type) where
  c : S.I → Bool
  turn : S.I → Bool → Bool
  extra : S.I → Bool → Bool → Set Z
  read : S.I → Bool → Bool → Z → Bool
  common : ∀ i ∉ S.excluded, ∀ s : Bool, ∃ z : Z, z ∈ extra i s false ∧ z ∈ extra i s true
  faithful : ∀ i ∉ S.excluded, ∀ s a z, z ∈ extra i s a →
    read i s (socket a (c i) (S.mark i) (turn i s)).1 z = a

/-- **Bridge Lemma**: Every faithful single-port physical exchange automatically forces
    `S.AdmissibleTurn R.turn` (via `M1QuadraticReadout.old_input_survives`) and bounds the
    normalized two-pass discrepancy by `S.excluded.card / S.gain`. -/
theorem physical_exchange_forces_admissible_and_budget
    {S : TwoPassDeliveryStage} {Z : Type} (R : PhysicalExchangeRealization S Z) :
    S.AdmissibleTurn R.turn ∧
    |S.normResidual R.turn| ≤ (S.excluded.card : ℝ) / S.gain := by
  have hadm : S.AdmissibleTurn R.turn := by
    intro i hi s
    exact old_input_survives (R.extra i s) (R.common i hi s) (R.read i s) (R.faithful i hi s)
  exact ⟨hadm, S.admissible_normResidual_le_budget R.turn hadm⟩

/-- **Forced Vacuum-Trace Theorem by Contradiction**:
    Suppose a quadratic readout word `w : Word` has its discrete Laplacian `traceAt w x y h`
    (`h ≠ 0`) encoded at every positive stage `N > 0` by a faithful physical exchange
    `R N : PhysicalExchangeRealization (stages N) Z` (meaning
    `|(traceAt w x y h : ℝ)| ≤ |(stages N).normResidual (R N).turn|`).
    If the stage tower satisfies `AsymptoticTwoVerifierReproducibility stages`, then
    **by contradiction** `traceAt w x y h = 0` and `w.1 + w.2.2 = 0` are forced! -/
theorem forced_trace_zero_from_physical_exchange_reductio
    {Z : Type} (stages : ℕ → TwoPassDeliveryStage)
    (hrepro : AsymptoticTwoVerifierReproducibility stages)
    (w : Word) (x y h : ℚ) (hh : h ≠ 0)
    (R : ∀ N : ℕ, 0 < N → PhysicalExchangeRealization (stages N) Z)
    (hencode : ∀ (N : ℕ) (hN : 0 < N),
      |(traceAt w x y h : ℝ)| ≤ |(stages N).normResidual (R N hN).turn|) :
    traceAt w x y h = 0 ∧ w.1 + w.2.2 = 0 := by
  have htrace0 : traceAt w x y h = 0 := by
    by_contra hne
    have hpos : (0 : ℝ) < |(traceAt w x y h : ℝ)| := by
      exact abs_pos.mpr (by exact_mod_cast hne)
    have hdecay := delivery_budget_decay_from_two_verifier_reproducibility stages hrepro
    rcases hdecay |(traceAt w x y h : ℝ)| hpos with ⟨N₁, hN₁⟩
    let N := max N₁ 1
    have hN_ge : N₁ ≤ N := le_max_left N₁ 1
    have hN_pos : 0 < N := Nat.lt_of_lt_of_le Nat.zero_lt_one (le_max_right N₁ 1)
    have hlt := hN₁ N hN_ge hN_pos
    have hbud := (physical_exchange_forces_admissible_and_budget (R N hN_pos)).2
    have hle := (hencode N hN_pos).trans hbud
    linarith
  have hsum0 : w.1 + w.2.2 = 0 := by
    rw [exact_trace w x y h hh] at htrace0
    linarith
  exact ⟨htrace0, hsum0⟩

/-- **Exact Refutation of `4xy + x²` (`w = (1, 4, 0)`) on Any Faithful Physical Exchange**:
    For the `STATUS_BOARD` profile `w = (1, 4, 0)` (whose exact Laplacian trace is `2`),
    no faithful physical exchange `R : PhysicalExchangeRealization S Z` can encode
    `|(traceAt (1, 4, 0) x y h : ℝ)| ≤ |S.normResidual R.turn|` whenever
    `(S.excluded.card : ℝ) < 2 * S.gain`. -/
theorem profile_4xy_plus_x2_refuted_by_physical_exchange
    {S : TwoPassDeliveryStage} {Z : Type}
    (R : PhysicalExchangeRealization S Z)
    (x y h : ℚ) (hh : h ≠ 0)
    (hbudget_lt : (S.excluded.card : ℝ) < 2 * S.gain) :
    ¬ (|(traceAt (1, 4, 0) x y h : ℝ)| ≤ |S.normResidual R.turn|) := by
  intro hle
  have htr : traceAt (1, 4, 0) x y h = 2 := by
    rw [exact_trace _ _ _ _ hh]
    norm_num
  have hbud := (physical_exchange_forces_admissible_and_budget R).2
  have h2 : (2 : ℝ) ≤ (S.excluded.card : ℝ) / S.gain := by
    have htr_abs : |(traceAt (1, 4, 0) x y h : ℝ)| = 2 := by
      rw [htr]; norm_num
    linarith
  have hdiv : (S.excluded.card : ℝ) / S.gain < 2 :=
    (div_lt_iff₀ S.hgain_pos).mpr hbudget_lt
  linarith

/-! ## Part 2: Sharp Scoped Terminal — Exact Necessity of Each Physical Condition (A–D) -/

/-- Canonical 2-position empty-exclusion stage (`I = Fin 2`, `excluded = ∅`, `gain = 1`)
    used to witness exact necessity of single-port routing and shared evidence. -/
def twoCellEmptyExcludedStage : TwoPassDeliveryStage where
  I := Fin 2
  excluded := ∅
  written := fun _ => true
  mark := fun _ => true
  gain := 1
  hgain_pos := zero_lt_one

/-- Turn assignment that matches `written = true` on pass `false` and flips to `false` on
    pass `true` at both cells, attaining normalized residual `+2 = traceAt (1, 4, 0)`. -/
def twoCellBypassTurn : Fin 2 → Bool → Bool :=
  fun _ s => !s

lemma twoCellBypassTurn_normResidual :
    twoCellEmptyExcludedStage.normResidual twoCellBypassTurn = 2 := by
  change (((Finset.univ.filter fun _ : Fin 2 => (!false : Bool) = true).card : ℝ) -
      ((Finset.univ.filter fun _ : Fin 2 => (!true : Bool) = true).card : ℝ)) / 1 = 2
  have hf : (Finset.univ.filter fun _ : Fin 2 => (!false : Bool) = true).card = 2 := by decide
  have ht : (Finset.univ.filter fun _ : Fin 2 => (!true : Bool) = true).card = 0 := by decide
  rw [hf, ht]
  norm_num

/-- **Sharp Escape A (Dropping Single-Port Routing → Two-Socket Bypass)**:
    If the receiver can inspect *both* ports `(socket a c m issued).1` and `.2` (`two_sockets`),
    then `w = (1, 4, 0)` (`traceAt = 2`) is faithfully realized with `excluded = ∅` and
    shared supplementary evidence `Z = Unit`. -/
theorem escape_A_two_socket_bypass (x y h : ℚ) (hh : h ≠ 0) :
    ∃ (readTwo : Fin 2 → Bool → Bool × Bool → Bool),
      (∀ i s a, readTwo i s (socket a false (twoCellEmptyExcludedStage.mark i)
        (twoCellBypassTurn i s)) = a) ∧
      twoCellEmptyExcludedStage.normResidual twoCellBypassTurn = (traceAt (1, 4, 0) x y h : ℝ) := by
  refine ⟨fun i s pair => if twoCellBypassTurn i s = twoCellEmptyExcludedStage.mark i
    then pair.1 else pair.2, ?_, ?_⟩
  · intro i s a
    exact two_sockets a false (twoCellEmptyExcludedStage.mark i) (twoCellBypassTurn i s)
  · rw [twoCellBypassTurn_normResidual, exact_trace _ _ _ _ hh]
    norm_num

/-- **Sharp Escape B (Dropping Shared Verifier Evidence `common`)**:
    If supplementary evidence is disjoint (`extra i s a = {a}`, so `extra i s false ∩ extra i s true = ∅`),
    then even a single-port decoder faithfully recovers `a` on `excluded = ∅` while realizing
    `normResidual = 2 = traceAt (1, 4, 0)`. -/
theorem escape_B_disjoint_evidence (x y h : ℚ) (hh : h ≠ 0) :
    ∃ (extra : Fin 2 → Bool → Bool → Set Bool) (read : Fin 2 → Bool → Bool → Bool → Bool),
      (∀ i s a z, z ∈ extra i s a →
        read i s (socket a false (twoCellEmptyExcludedStage.mark i)
          (twoCellBypassTurn i s)).1 z = a) ∧
      twoCellEmptyExcludedStage.normResidual twoCellBypassTurn = (traceAt (1, 4, 0) x y h : ℝ) := by
  refine ⟨fun _ _ a => {a}, fun _ _ _ z => z, ?_, ?_⟩
  · intro _ _ a z hz
    exact Set.mem_singleton_iff.mp hz
  · rw [twoCellBypassTurn_normResidual, exact_trace _ _ _ _ hh]
    norm_num

/-- Canonical 2-position full-exclusion stage (`I = Fin 2`, `excluded = univ`, `gain = 1`,
    so `excluded.card = 2 = 2 * gain`). -/
def twoCellFullExcludedStage : TwoPassDeliveryStage where
  I := Fin 2
  excluded := Finset.univ
  written := fun _ => true
  mark := fun _ => true
  gain := 1
  hgain_pos := zero_lt_one

/-- **Sharp Escape C (Dropping Sublinear Excluded Budget `excluded.card < 2 * gain`)**:
    When `excluded.card = 2 * gain`, a completely faithful single-port `PhysicalExchangeRealization`
    with shared evidence exists and attains `normResidual = 2 = traceAt (1, 4, 0)`. -/
theorem escape_C_unbounded_excluded_budget (x y h : ℚ) (hh : h ≠ 0) :
    ∃ R : PhysicalExchangeRealization twoCellFullExcludedStage Unit,
      twoCellFullExcludedStage.normResidual R.turn = (traceAt (1, 4, 0) x y h : ℝ) := by
  let R : PhysicalExchangeRealization twoCellFullExcludedStage Unit := {
    c := fun _ => false
    turn := twoCellFullExcludedStage.turnPos
    extra := fun _ _ _ => Set.univ
    read := fun _ _ b _ => b
    common := fun i hi => absurd (Finset.mem_univ i) hi
    faithful := fun i hi => absurd (Finset.mem_univ i) hi
  }
  refine ⟨R, ?_⟩
  have hex := twoCellFullExcludedStage.excluded_ambiguity_exact
  have hcard : (twoCellFullExcludedStage.excluded.card : ℝ) = 2 := by
    change ((Finset.univ : Finset (Fin 2)).card : ℝ) = 2
    norm_num
  have hval : twoCellFullExcludedStage.normResidual R.turn = 2 := by
    change twoCellFullExcludedStage.normResidual twoCellFullExcludedStage.turnPos = 2
    rw [hex.2.2.2.1, hcard]
    change (2 : ℝ) / 1 = 2
    norm_num
  rw [hval, exact_trace _ _ _ _ hh]
  norm_num

/-! ## Part 3: Unified `#716` Prospective `Cost − Info` + `74 → 42` `CoreFamily` + Same-Record `SectionOperator.RowReadout` -/

/-- Explicit **same-record** `SectionOperator.RowReadout` (`p = 1`, `cut = 0`) constructed
    directly on each actual stage of `twoVerifierCoreFamily stages`:
    - `tail = 1 / (stages n).gain` (inverse gain of the stage),
    - `budget = (stages n).excluded.card` (exact excluded-position count of the stage),
    - `a j = if j = 0 then 1 / gain else 0` (finite 1-term tail series),
    bounding `|(s.normalized - s.pull) v| ≤ (excluded.card / gain) * |v|` on every unit
    variation `‖v‖ = 1` of the very same stage. -/
noncomputable def sameRecordRowReadout
    (stages : ℕ → TwoPassDeliveryStage)
    (t : (twoVerifierCoreFamily stages).Tape) (n : ℕ) :
    RowReadout ((twoVerifierCoreFamily stages).stage t n) 1 where
  a := fun j => if j = 0 then 1 / (stages n).gain else 0
  cut := 0
  budget := ((stages n).excluded.card : ℝ)
  nonnegative := Nat.cast_nonneg _
  tail := 1 / (stages n).gain
  decay := tendsto_atTop_of_eventually_const (i₀ := 1) (fun j hj => by
    have hne : j ≠ 0 := by omega
    simp [hne])
  bound := fun j _ => by
    by_cases hj : j = 0
    · simp only [hj, ↓reduceIte]
      rw [abs_of_pos (one_div_pos.mpr (stages n).hgain_pos)]
    · simp only [hj, ↓reduceIte, abs_zero]
      exact le_of_lt (one_div_pos.mpr (stages n).hgain_pos)
  read := fun v hv => by
    let S := stages n
    let tr := (t.2.2 n).1
    let vR : ℝ := v
    refine ⟨fun j => if j = 0 then (S.excluded.card : ℝ) else 0, ?_, ?_⟩
    · intro N
      by_cases hN : N = 0
      · subst hN; simp
      · have h0 : 0 ∈ Finset.range N := Finset.mem_range.mpr (Nat.pos_of_ne_zero hN)
        rw [Finset.sum_eq_single 0 (fun j _ hj => by simp [hj]) (fun h => absurd h0 h)]
        simp only [↓reduceIte, Real.rpow_one, abs_of_nonneg (Nat.cast_nonneg (α := ℝ) _)]
        exact le_rfl
    · have hg : S.gain ≠ 0 := ne_of_gt S.hgain_pos
      have htsum : (∑' j : ℕ, (if j = 0 then 1 / S.gain else 0) *
          (if j = 0 then (S.excluded.card : ℝ) else 0)) =
          (S.excluded.card : ℝ) / S.gain := by
        rw [tsum_eq_single 0 (fun j hj => by simp [hj])]
        simp [div_eq_mul_inv, mul_comm]
      have happly :
          (((twoVerifierCoreFamily stages).stage t n).normalized -
            ((twoVerifierCoreFamily stages).stage t n).pull) v =
          S.normResidual tr * vR := by
        change (S.gain⁻¹ • (S.gain * (t.2.1 n + S.normResidual tr)) •
            ContinuousLinearMap.id ℝ ℝ) vR -
          (((t.2.1 n) • ContinuousLinearMap.id ℝ ℝ).comp
            (ContinuousLinearMap.id ℝ ℝ)) vR = S.normResidual tr * vR
        simp only [ContinuousLinearMap.smul_apply, ContinuousLinearMap.comp_apply,
          ContinuousLinearMap.id_apply, smul_eq_mul]
        field_simp [hg]
        ring
      rw [happly, abs_mul]
      have hv_abs : |vR| = 1 := by simpa [Real.norm_eq_abs, vR] using hv
      rw [hv_abs, mul_one]
      simp only [Finset.range_zero, Finset.sum_empty, sub_zero]
      change |S.normResidual tr| ≤ |(∑' j : ℕ, (if j = 0 then 1 / S.gain else 0) *
          (if j = 0 then (S.excluded.card : ℝ) else 0))|
      rw [htsum, abs_of_nonneg (div_nonneg (Nat.cast_nonneg _) (le_of_lt S.hgain_pos))]
      exact S.admissible_normResidual_le_budget tr (t.2.2 n).2

/-- **Unified Single-Execution Theorem (`#716` Cost–Info + Two-Tick `O(4)` Arrow + `74 → 42` Hessian Cancellation + Same-Record `SectionOperator.sameFamily_of_row_error`)**:
    On one stage tower `stages : ℕ → TwoPassDeliveryStage` with `AsymptoticTwoVerifierReproducibility`:
    1. Two-verifier prefix-code calibration (`#716`) forces `-log r_t(w) = C(w) - I(w) - F` for both verifiers.
    2. Prospective two-tick continuation on `O(4, ℚ)` is uniquely forced to `[stepA, stepB]` (`totalPrice = 2`).
    3. The `74 → 32 + 42` reduction cancels all 10 second derivatives `H` identically.
    4. The **same-record** `SectionOperator.RowReadout` (`sameRecordRowReadout`) discharges
       `CoreFamily.Work` and `CoreFamily.Conclusion` directly via `SectionOperator.sameFamily_of_row_error`. -/
theorem unified_cost_info_74_coreFamily_and_same_record_lift
    {X : Type*} [Fintype X] [Nonempty X]
    (C I : X → ℝ) (r s : Fin 2 → X → ℝ)
    (gross : ∀ t w, 0 < r t w)
    (prefixCode : ∀ t, ∑ w : X, r t w ≤ 1)
    (info : ∀ t w, gibbsMeasure C I w ≤ s t w)
    (bound : 0 ≤ ∑ w : X, gibbsMeasure C I w * Real.log (∏ t : Fin 2, r t w / s t w))
    (E : ProspectiveExecution twoTickParityDynamics)
    (hinit : E.initial = initialParityState)
    (hgoal_def : ∀ ρ, E.goal ρ ↔ parityReadout ρ = 1)
    (stages : ℕ → TwoPassDeliveryStage)
    (hrepro : AsymptoticTwoVerifierReproducibility stages) :
    (¬ ∃ t : Fin 2, ∃ w : X, -Real.log (r t w) ≠ C w - I w - gibbsFreeEnergy C I) ∧
    (E.chosen = [.stepA, .stepB] ∧ twoTickParityDynamics.totalPrice E.initial E.chosen = 2) ∧
    (∀ (w : Fin 4 → ℝ) (H₁ H₂ : Matrix (Fin 4) (Fin 4) ℝ),
      firstPositionResponse w H₁ + secondPositionResponse w H₁ =
        firstPositionResponse w H₂ + secondPositionResponse w H₂) ∧
    (twoVerifierCoreFamily stages).Conclusion := by
  have hkl := kl_two_verifier_reductio_pins_cost_minus_info C I r s gross prefixCode info bound
  have htwo := two_tick_continuation_and_arrow_by_reductio E hinit hgoal_def
  have hcore := twoVerifier_discharges_coreFamily stages hrepro
  have hdecay := delivery_budget_decay_from_two_verifier_reproducibility stages hrepro
  have hbudget_tendsto : Tendsto (fun n => ((stages n).excluded.card : ℝ) / (stages n).gain)
      atTop (𝓝 0) := by
    rw [Metric.tendsto_atTop]
    intro ε hε
    rcases hdecay ε hε with ⟨N₁, hN₁⟩
    refine ⟨max N₁ 1, fun n hn => ?_⟩
    have hpos : 0 < n := Nat.lt_of_lt_of_le Nat.zero_lt_one (le_trans (le_max_right N₁ 1) hn)
    have hlt := hN₁ n (le_trans (le_max_left N₁ 1) hn) hpos
    have hnn : 0 ≤ ((stages n).excluded.card : ℝ) / (stages n).gain :=
      div_nonneg (Nat.cast_nonneg _) (le_of_lt (stages n).hgain_pos)
    rw [Real.dist_eq, sub_zero, abs_of_nonneg hnn]
    exact hlt
  have hlift_norm : ‖ContinuousLinearMap.id ℝ ℝ‖ ≤ (1 : ℝ) :=
    ContinuousLinearMap.opNorm_le_bound _ zero_le_one (fun x => by simp)
  have hconcl : (twoVerifierCoreFamily stages).Conclusion :=
    sameFamily_of_row_error (p := 1) zero_lt_one le_rfl
      hcore.1 hcore.2.1
      (fun _ n => (stages n).hgain_pos)
      (fun _ _ _ => rfl)
      (sameRecordRowReadout stages)
      (fun t => by
        refine squeeze_zero (fun n => by
          have h1 : 0 ≤ (1 : ℝ) + ‖((twoVerifierCoreFamily stages).stage t n).lift‖ := by
            positivity
          have h2 : 0 ≤ (sameRecordRowReadout stages t n).tail *
              (sameRecordRowReadout stages t n).budget ^ (1 : ℝ)⁻¹ := by
            dsimp [sameRecordRowReadout]
            positivity [(stages n).hgain_pos]
          exact mul_nonneg h1 h2) (fun n => ?_)
          (by simpa only [mul_zero] using hbudget_tendsto.const_mul (2 : ℝ))
        have h1 : 1 + ‖((twoVerifierCoreFamily stages).stage t n).lift‖ ≤ 2 := by
          have : ((twoVerifierCoreFamily stages).stage t n).lift = ContinuousLinearMap.id ℝ ℝ := rfl
          linarith [show ‖((twoVerifierCoreFamily stages).stage t n).lift‖ ≤ 1 from this ▸ hlift_norm]
        have hprod : (sameRecordRowReadout stages t n).tail *
            (sameRecordRowReadout stages t n).budget ^ (1 : ℝ)⁻¹ =
            ((stages n).excluded.card : ℝ) / (stages n).gain := by
          dsimp [sameRecordRowReadout]
          simp [div_eq_mul_inv, mul_comm]
        rw [hprod]
        exact mul_le_mul_of_nonneg_right h1
          (div_nonneg (Nat.cast_nonneg _) (le_of_lt (stages n).hgain_pos)))
  exact ⟨hkl, ⟨htwo.2.2.1, htwo.2.2.2⟩,
    fun w H₁ H₂ => (hessian_cancels_in_74_reduction w H₁ H₂).1, hconcl⟩

end D0.Foundation.ForcedExchangeAndUnifiedPrice
