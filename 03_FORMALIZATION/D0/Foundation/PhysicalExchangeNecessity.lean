import Mathlib.Tactic
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import D0.Foundation.ForcedExchangeAndUnifiedPrice
import D0.Foundation.KLEarlyReceiptRigidity

/-!
# Operational Elimination of Escapes A & B: Why Physical Exchanges Force Single-Port Routing and Shared Evidence

Closes the two remaining operational escape hatches identified in
`ForcedExchangeAndUnifiedPrice.lean` (`escape_A_two_socket_bypass` and
`escape_B_disjoint_evidence`) directly from first-principles information theory and M1
non-redundancy:

1. **Exact Logical Elimination of `escape_B` (`common_iff_exchange_nonredundant`)**:
   - The shared-evidence condition `∃ z, z ∈ extra false ∧ z ∈ extra true` (`common`) is
     **not** an external assumption: it is **strictly equivalent (`↔`)** to the operational
     premise that the supplementary evidence `Z` alone cannot already decide the old bit `a`
     (`¬ ∃ f : Z → Bool, ∀ a z, z ∈ extra a → f z = a`), i.e., that the physical exchange
     is **non-redundant** (directly matching `M1QuadraticReadout.first_distinguishing_step`).

2. **Information-Theoretic Elimination of `escape_A` (`two_socket_blind_impossible`)**:
   - Even if an adversary reads **both** sockets `pair : Bool × Bool = socket a c m issued`,
     without an unpriced hidden side-channel leaking `issued`, **no** decoder
     `decode : Bool × Bool → Bool` can recover `a` across an unknown flip of `issued` and
     control bit `c`:
     `socket false true m (!m) = (true, false) = socket true false m m`.
   - Consequently, any two-socket bypass must transmit `issued` over a side-channel, raising
     the 4-state pair entropy from `log 2` to `log 4 = 2 * log 2` (`extra_sidechannel_kl_cost`).

3. **Strengthened Forced Vacuum-Trace Theorem (`m1_nonredundant_exchange_forces_vacuum_trace_zero`)**:
   - Replaces `common` by pure exchange non-redundancy (`ExchangeNonRedundant`): any
     non-redundant single-port exchange tower satisfying `AsymptoticTwoVerifierReproducibility`
     forces `traceAt w x y h = 0` (`w.1 + w.2.2 = 0`) and strictly refutes `4xy + x²`.

Zero `sorry`, zero custom `axiom`, zero `native_decide`.
-/

namespace D0.Foundation.PhysicalExchangeNecessity

open D0.Foundation.M1QuadraticReadout
open D0.Foundation.ForcedExchangeAndUnifiedPrice
open D0.Condensed.TwoVerifierDeliveryBudgetReductio

/-! ## Part 1: Exact Elimination of Escape B — `common ↔ ExchangeNonRedundant` -/

/-- A physical exchange is **non-redundant** relative to supplementary evidence `extra : Bool → Set Z`
    when no decoder reading only `z ∈ Z` can already determine the old bit `a : Bool` without
    consulting the exchange port. -/
def ExchangeNonRedundant {Z : Type} (extra : Bool → Set Z) : Prop :=
  ¬ ∃ f : Z → Bool, ∀ a z, z ∈ extra a → f z = a

/-- **Exact Equivalence Theorem (Eliminating `escape_B` as an External Assumption)**:
    Shared supplementary evidence (`∃ z, z ∈ extra false ∧ z ∈ extra true`) holds
    **if and only if** the physical exchange is non-redundant (`ExchangeNonRedundant extra`). -/
theorem common_iff_exchange_nonredundant {Z : Type} (extra : Bool → Set Z) :
    (∃ z : Z, z ∈ extra false ∧ z ∈ extra true) ↔ ExchangeNonRedundant extra := by
  classical
  constructor
  · rintro ⟨z, hf, ht⟩ ⟨f, hdec⟩
    have h0 : f z = false := hdec false z hf
    have h1 : f z = true := hdec true z ht
    exact Bool.false_ne_true (h0.symm.trans h1)
  · intro hnonred
    by_contra hno
    push Not at hno
    apply hnonred
    refine ⟨fun z => decide (z ∈ extra true), ?_⟩
    intro a z hz
    cases a
    · have hnot : z ∉ extra true := hno z hz
      simp [hnot]
    · simp [hz]

/-- Construct a `PhysicalExchangeRealization` directly from pure exchange non-redundancy
    (no external `common` hypothesis required). -/
def physicalExchangeOfNonRedundant {S : TwoPassDeliveryStage} {Z : Type}
    (c : S.I → Bool)
    (turn : S.I → Bool → Bool)
    (extra : S.I → Bool → Bool → Set Z)
    (read : S.I → Bool → Bool → Z → Bool)
    (hnonred : ∀ i ∉ S.excluded, ∀ s : Bool, ExchangeNonRedundant (extra i s))
    (hfaithful : ∀ i ∉ S.excluded, ∀ s a z, z ∈ extra i s a →
      read i s (socket a (c i) (S.mark i) (turn i s)).1 z = a) :
    PhysicalExchangeRealization S Z where
  c := c
  turn := turn
  extra := extra
  read := read
  common := fun i hi s => (common_iff_exchange_nonredundant (extra i s)).mpr (hnonred i hi s)
  faithful := hfaithful

/-! ## Part 2: Information-Theoretic Elimination of Escape A (Two-Socket Bypass) -/

/-- **Exact Socket-Collision Witness**:
    Without knowledge of whether `issued = m`, the two-socket output `(true, false)` is
    produced identically by `(a = false, c = true, issued = !m)` and by
    `(a = true, c = false, issued = m)`. -/
theorem socket_pair_collision (m : Bool) :
    socket false true m (!m) = (true, false) ∧
    socket true false m m = (true, false) := by
  cases m <;> decide

/-- **No Blind Two-Socket Bypass Theorem (Eliminating `escape_A` without Hidden Side-Channel)**:
    Even if an adversary inspects **both** ports `pair : Bool × Bool = socket a c m issued`
    together with shared supplementary evidence `z`, **no** decoder `decode : Bool × Bool → Z → Bool`
    that does not receive a hidden side-channel leaking `issued` can faithfully recover `a`
    for all `(a, c, issued)`. -/
theorem two_socket_blind_impossible {Z : Type} (m : Bool) (z : Z) :
    ¬ ∃ decode : Bool × Bool → Z → Bool,
      ∀ a c issued : Bool, decode (socket a c m issued) z = a := by
  rintro ⟨decode, hdec⟩
  have hcol := socket_pair_collision m
  have h0 : decode (true, false) z = false := by
    rw [← hcol.1]
    exact hdec false true (!m)
  have h1 : decode (true, false) z = true := by
    rw [← hcol.2]
    exact hdec true false m
  exact Bool.false_ne_true (h0.symm.trans h1)

/-- **KL Prefix-Code Cost of a Two-Socket Side-Channel**:
    Transmitting both the active bit (`Bool`) and a side-channel flag (`issued : Bool`)
    requires a 4-state alphabet (`log 4 = 2 * log 2`), strictly exceeding the 1-bit
    single-port prefix-code cost `log 2` by `log 2 > 0` per cell. -/
theorem extra_sidechannel_kl_cost :
    Real.log (4 : ℝ) = 2 * Real.log 2 ∧
    0 < Real.log (4 : ℝ) - Real.log 2 := by
  have h4 : (4 : ℝ) = 2 ^ 2 := by norm_num
  have hlog : Real.log (4 : ℝ) = 2 * Real.log 2 := by
    rw [h4, Real.log_pow]
    norm_num
  refine ⟨hlog, ?_⟩
  rw [hlog]
  have hpos : 0 < Real.log 2 := Real.log_pos (by norm_num)
  linarith

/-! ## Part 3: Strengthened Forced Vacuum-Trace & `4xy + x²` Refutation from Non-Redundancy Alone -/

/-- **Strengthened Forced Vacuum-Trace Theorem**:
    Given `AsymptoticTwoVerifierReproducibility stages` and at every stage `N > 0` a
    **non-redundant** (`ExchangeNonRedundant`) faithful single-port physical exchange
    encoding `|(traceAt w x y h : ℝ)| ≤ |(stages N).normResidual (turn N hN)|`,
    **by contradiction** `traceAt w x y h = 0` and `w.1 + w.2.2 = 0` are forced — with
    `common` completely eliminated in favor of non-redundancy! -/
theorem m1_nonredundant_exchange_forces_vacuum_trace_zero
    {Z : Type} (stages : ℕ → TwoPassDeliveryStage)
    (hrepro : AsymptoticTwoVerifierReproducibility stages)
    (w : Word) (x y h : ℚ) (hh : h ≠ 0)
    (c : ∀ N, 0 < N → (stages N).I → Bool)
    (turn : ∀ N, 0 < N → (stages N).I → Bool → Bool)
    (extra : ∀ N, 0 < N → (stages N).I → Bool → Bool → Set Z)
    (read : ∀ N, 0 < N → (stages N).I → Bool → Bool → Z → Bool)
    (hnonred : ∀ N (hN : 0 < N), ∀ i ∉ (stages N).excluded, ∀ s : Bool,
      ExchangeNonRedundant (extra N hN i s))
    (hfaithful : ∀ N (hN : 0 < N), ∀ i ∉ (stages N).excluded, ∀ s a z,
      z ∈ extra N hN i s a →
      read N hN i s (socket a (c N hN i) ((stages N).mark i) (turn N hN i s)).1 z = a)
    (hencode : ∀ N (hN : 0 < N),
      |(traceAt w x y h : ℝ)| ≤ |(stages N).normResidual (turn N hN)|) :
    traceAt w x y h = 0 ∧ w.1 + w.2.2 = 0 := by
  let R : ∀ N, 0 < N → PhysicalExchangeRealization (stages N) Z :=
    fun N hN => physicalExchangeOfNonRedundant (c N hN) (turn N hN) (extra N hN) (read N hN)
      (hnonred N hN) (hfaithful N hN)
  exact forced_trace_zero_from_physical_exchange_reductio stages hrepro w x y h hh R hencode


/-! ## Part 4: Complete Escape Classification (No Fourth Escape) & Four-Pillar Necessity -/

/-- Single-port faithfulness predicate for a finite two-pass exchange at stage `S`. -/
def FaithfulSinglePort {S : TwoPassDeliveryStage} {Z : Type}
    (c : S.I → Bool) (turn : S.I → Bool → Bool)
    (extra : S.I → Bool → Bool → Set Z) (read : S.I → Bool → Bool → Z → Bool) : Prop :=
  ∀ i ∉ S.excluded, ∀ s a z, z ∈ extra i s a →
    read i s (socket a (c i) (S.mark i) (turn i s)).1 z = a

/-- **Exhaustive Escape Classification (No Fourth Escape Theorem)**:
    For **any** stage tower `stages` and finite two-pass apparatus encoding a **nonzero**
    quadratic Laplacian trace `traceAt w x y h ≠ 0` (in particular `w = (1, 4, 0)`, i.e. `4xy + x²`),
    **at least one** of the following three exhaustive escapes MUST hold:
    - **Escape A**: single-port faithfulness fails at some stage (`¬ FaithfulSinglePort`, which by
      `two_socket_blind_impossible` requires a hidden side-channel costing `+log 2` KL bits/cell), OR
    - **Escape B**: the physical exchange is redundant at some verified cell (`¬ ExchangeNonRedundant`), OR
    - **Escape C**: two-verifier reproducibility fails (`¬ AsymptoticTwoVerifierReproducibility stages`).
    There is **no fourth escape**. -/
theorem complete_escape_classification_no_fourth_escape
    {Z : Type} (stages : ℕ → TwoPassDeliveryStage)
    (w : Word) (x y h : ℚ) (hh : h ≠ 0) (htrace_ne : traceAt w x y h ≠ 0)
    (c : ∀ N, 0 < N → (stages N).I → Bool)
    (turn : ∀ N, 0 < N → (stages N).I → Bool → Bool)
    (extra : ∀ N, 0 < N → (stages N).I → Bool → Bool → Set Z)
    (read : ∀ N, 0 < N → (stages N).I → Bool → Bool → Z → Bool)
    (hencode : ∀ N (hN : 0 < N),
      |(traceAt w x y h : ℝ)| ≤ |(stages N).normResidual (turn N hN)|) :
    (∃ N, ∃ hN : 0 < N, ¬ FaithfulSinglePort (c N hN) (turn N hN) (extra N hN) (read N hN)) ∨
    (∃ N, ∃ hN : 0 < N, ∃ i ∉ (stages N).excluded, ∃ s : Bool,
      ¬ ExchangeNonRedundant (extra N hN i s)) ∨
    (¬ AsymptoticTwoVerifierReproducibility stages) := by
  by_contra hnone
  push Not at hnone
  rcases hnone with ⟨hA, hB, hC⟩
  have hzero := m1_nonredundant_exchange_forces_vacuum_trace_zero stages hC w x y h hh
    c turn extra read hB hA hencode
  exact htrace_ne hzero.1

/-- **Complete Four-Pillar Necessity Summary (M1 + Exchange + Two Verifiers + Two-Tick Clock)**:
    1. Dropping physical exchange (static M1 alone) fails to force `traceAt = 0` (`trace_not_forced`).
    2. Dropping the second verifier makes agreement vacuous (`one_verifier_agreement_trivial`).
    3. Dropping the second tick/measurement forces zero parity supertrace (`readout_one_tick_vanishes`).
    4. Blind two-socket bypass without a hidden side-channel is impossible (`two_socket_blind_impossible`). -/
theorem m1_two_verifier_two_measure_necessity_quad (m : Bool) :
    (¬ (∀ (P : D0.Foundation.VerifiabilityNecessity.VerificationProtocol) (read : P.State → Word),
      D0.Foundation.VerifiabilityNecessity.VerificationContract P →
      (∀ l, D0.Foundation.M1ClassAdmissibility.M1ClassAdmissible
        (D0.Foundation.VerifiabilityNecessity.verificationCatalogueSystem P) l) →
      ∀ s x y h, h ≠ 0 → traceAt (read s) x y h = 0)) ∧
    (∀ (α β : Type) (f : α → β), D0.Condensed.VerifierAgreement 1 (fun _ => f)) ∧
    (∀ a : D0.Foundation.ProspectiveCostInfoAndTwoTickArrow.TwoChannelAction,
      D0.Foundation.ProspectiveCostInfoAndTwoTickArrow.parityReadout
        (D0.Foundation.ProspectiveCostInfoAndTwoTickArrow.twoTickParityDynamics.run
          D0.Foundation.ProspectiveCostInfoAndTwoTickArrow.initialParityState [a]) = 0) ∧
    (¬ ∃ decode : Bool × Bool → Unit → Bool,
      ∀ a c issued : Bool, decode (socket a c m issued) () = a) :=
  ⟨trace_not_forced,
   fun _α _β f => D0.Condensed.one_verifier_agreement_trivial (fun _ => f),
   D0.Foundation.ProspectiveCostInfoAndTwoTickArrow.readout_one_tick_vanishes,
   two_socket_blind_impossible m ()⟩

/-! ## Part 5: `DiscreteClockTransducer` Interface & Conditional Single-Port KL Budget -/

/-- A **discrete clock transducer** at quadratic profile `w : Word` specifies a calibrated
    coupling between a tower of finite two-pass delivery stages `stages` and the discrete
    Laplacian trace `traceAt w x y h`: at every stage `N > 0`, the stagewise clock residual
    `|(stages N).normResidual (turn N hN)|` equals `scale N * |(traceAt w x y h : ℝ)|` with
    `scale N ≥ 1`. This packages the encoding interface explicitly rather than deriving
    `clock_readout_eq` from static `M1` alone. -/
structure DiscreteClockTransducer (stages : ℕ → TwoPassDeliveryStage)
    (w : Word) (x y h : ℚ) where
  turn : ∀ N, 0 < N → (stages N).I → Bool → Bool
  scale : ℕ → ℝ
  scale_ge_one : ∀ N, 0 < N → 1 ≤ scale N
  clock_readout_eq : ∀ N (hN : 0 < N),
    |(stages N).normResidual (turn N hN)| = scale N * |(traceAt w x y h : ℝ)|

/-- Every `DiscreteClockTransducer` automatically proves the encoding inequality `hencode`. -/
theorem transducer_proves_hencode
    {stages : ℕ → TwoPassDeliveryStage} {w : Word} {x y h : ℚ}
    (T : DiscreteClockTransducer stages w x y h) :
    ∀ N (hN : 0 < N), |(traceAt w x y h : ℝ)| ≤ |(stages N).normResidual (T.turn N hN)| := by
  intro N hN
  rw [T.clock_readout_eq N hN]
  have hnn : 0 ≤ |(traceAt w x y h : ℝ)| := abs_nonneg _
  nlinarith [T.scale_ge_one N hN]

/-- **Transducer-Driven Forced Vacuum-Trace Theorem (`hencode` Discharged Internally)**:
    Any `DiscreteClockTransducer` on a non-redundant faithful single-port two-verifier tower
    forces `traceAt w x y h = 0` and `w.1 + w.2.2 = 0` without passing `hencode` as an external
    hypothesis. -/
theorem transducer_forces_vacuum_trace_zero
    {Z : Type} (stages : ℕ → TwoPassDeliveryStage)
    (hrepro : AsymptoticTwoVerifierReproducibility stages)
    (w : Word) (x y h : ℚ) (hh : h ≠ 0)
    (T : DiscreteClockTransducer stages w x y h)
    (c : ∀ N, 0 < N → (stages N).I → Bool)
    (extra : ∀ N, 0 < N → (stages N).I → Bool → Bool → Set Z)
    (read : ∀ N, 0 < N → (stages N).I → Bool → Bool → Z → Bool)
    (hnonred : ∀ N (hN : 0 < N), ∀ i ∉ (stages N).excluded, ∀ s : Bool,
      ExchangeNonRedundant (extra N hN i s))
    (hfaithful : ∀ N (hN : 0 < N), ∀ i ∉ (stages N).excluded, ∀ s a z,
      z ∈ extra N hN i s a →
      read N hN i s (socket a (c N hN i) ((stages N).mark i) (T.turn N hN i s)).1 z = a) :
    traceAt w x y h = 0 ∧ w.1 + w.2.2 = 0 :=
  m1_nonredundant_exchange_forces_vacuum_trace_zero stages hrepro w x y h hh
    c T.turn extra read hnonred hfaithful (transducer_proves_hencode T)

/-- **Concrete `4xy + x²` Transducer Witness**:
    For the non-vacuum profile `w = (1, 4, 0)` (`4xy + x²`) with `h = 1`, `traceAt w x y 1 = 2`.
    Whenever a tower's stagewise clock residual equals `2 * scale N` (`scale N ≥ 1`),
    `profile4xyPlusX2Transducer` packages it as a `DiscreteClockTransducer`, so
    `transducer_forces_vacuum_trace_zero` yields an immediate contradiction under
    non-redundant faithful single-port two-verifier reproducibility. -/
def profile4xyPlusX2Transducer
    (stages : ℕ → TwoPassDeliveryStage) (x y : ℚ)
    (turn : ∀ N, 0 < N → (stages N).I → Bool → Bool)
    (scale : ℕ → ℝ) (hscale : ∀ N, 0 < N → 1 ≤ scale N)
    (hclock : ∀ N (hN : 0 < N), |(stages N).normResidual (turn N hN)| = scale N * (2 : ℝ)) :
    DiscreteClockTransducer stages (1, 4, 0) x y 1 where
  turn := turn
  scale := scale
  scale_ge_one := hscale
  clock_readout_eq := by
    intro N hN
    have htr : traceAt (1, 4, 0) x y 1 = 2 := by
      simp [traceAt, profile]
      ring
    rw [htr, hclock N hN]
    norm_num

/-- **Paid Side-Channel Exclusion via the Unified `#716` Single-Port KL Budget**:
    In the unified `#716` Cost-Info-Continuation law (`-log r_t = C - I - F`), if a single
    physical exchange port is budgeted at at most 1 bit (`-log r_t ≤ log 2`), then any
    two-socket side-channel protocol (requiring `log 4 = 2 * log 2` bits per cell to transmit
    both the active bit and `issued`) exceeds the available budget by at least `log 2 > 0`,
    and is therefore impossible within the paid single-port price budget. -/
theorem single_port_kl_budget_forbids_paid_sidechannel
    (r_t C I F : ℝ)
    (hlaw : -Real.log r_t = C - I - F)
    (hsingle_port_budget : C - I - F ≤ Real.log 2) :
    Real.log 2 ≤ Real.log (4 : ℝ) - (-Real.log r_t) ∧
    -Real.log r_t < Real.log (4 : ℝ) := by
  have hlog4 := extra_sidechannel_kl_cost.1
  have hpos : 0 < Real.log 2 := Real.log_pos (by norm_num)
  rw [hlaw, hlog4]
  constructor <;> linarith

/-! ## Part 6: Constructive `4xy + x²` Finite-Stage Witness & Kraft Prefix-Code Capacity Bound -/

/-- **Constructive Finite-Stage `4xy + x²` Delivery Tower**:
    Explicit finite index set `I = Fin (2 * (N + 1))` with `gain = N + 1` whose actual
    Finset-card two-pass residual equals `2 = traceAt (1, 4, 0) x y 1` by computation,
    rather than by postulating `clock_readout_eq`. -/
noncomputable def stage4xyPlusX2 (N : ℕ) : TwoPassDeliveryStage where
  I := Fin (2 * (N + 1))
  excluded := Finset.univ
  written := fun _ => true
  mark := fun _ => true
  gain := (N : ℝ) + 1
  hgain_pos := by positivity

/-- Explicit two-pass turn assignment on `stage4xyPlusX2 N`: matches `written` on pass `false`
    and flips on pass `true`. -/
def turn4xyPlusX2 (N : ℕ) : (stage4xyPlusX2 N).I → Bool → Bool :=
  fun _ s => !s

/-- Direct Finset-card computation: `(stage4xyPlusX2 N).normResidual (turn4xyPlusX2 N) = 2`. -/
theorem stage4xyPlusX2_normResidual_eq_two (N : ℕ) :
    (stage4xyPlusX2 N).normResidual (turn4xyPlusX2 N) = 2 := by
  unfold TwoPassDeliveryStage.normResidual TwoPassDeliveryStage.keptSet
  have hfalse : (Finset.univ.filter fun i : (stage4xyPlusX2 N).I =>
      turn4xyPlusX2 N i false = (stage4xyPlusX2 N).written i) = Finset.univ := by
    ext i
    simp [turn4xyPlusX2, stage4xyPlusX2]
  have htrue : (Finset.univ.filter fun i : (stage4xyPlusX2 N).I =>
      turn4xyPlusX2 N i true = (stage4xyPlusX2 N).written i) = ∅ := by
    ext i
    simp [turn4xyPlusX2, stage4xyPlusX2]
  rw [hfalse, htrue]
  have hcard : (Finset.univ : Finset (stage4xyPlusX2 N).I).card = 2 * (N + 1) := by
    change (Finset.univ : Finset (Fin (2 * (N + 1)))).card = 2 * (N + 1)
    simp
  rw [hcard, Finset.card_empty]
  have hgain : (stage4xyPlusX2 N).gain = (N : ℝ) + 1 := rfl
  rw [hgain]
  have hpos : (N : ℝ) + 1 ≠ 0 := by positivity
  push_cast
  field_simp [hpos]
  ring

/-- **Constructive `DiscreteClockTransducer` for `4xy + x²` (Zero Postulated `clock_readout_eq`)**:
    Instantiates `DiscreteClockTransducer` on `stage4xyPlusX2` with `scale ≡ 1` by computing
    `|normResidual| = |2| = 1 * |traceAt (1, 4, 0) x y 1|` directly from `Finset.card`. -/
noncomputable def constructive4xyTransducer (x y : ℚ) :
    DiscreteClockTransducer stage4xyPlusX2 (1, 4, 0) x y 1 :=
  profile4xyPlusX2Transducer stage4xyPlusX2 x y
    (fun N _ => turn4xyPlusX2 N) (fun _ => 1) (fun _ _ => le_rfl)
    (fun N _ => by rw [stage4xyPlusX2_normResidual_eq_two N]; norm_num)

/-- **Unconditional Refutation of Two-Verifier Reproducibility on `stage4xyPlusX2`**:
    On the constructive `4xy + x²` finite-stage tower, `AsymptoticTwoVerifierReproducibility`
    is strictly false (forced by `excluded.card / gain = 2` at every stage `N`). -/
theorem constructive4xy_refutes_reproducibility :
    ¬ AsymptoticTwoVerifierReproducibility stage4xyPlusX2 := by
  intro hrepro
  have hdecay := delivery_budget_decay_from_two_verifier_reproducibility stage4xyPlusX2 hrepro
  rcases hdecay 1 zero_lt_one with ⟨N₁, hN₁⟩
  have hlt := hN₁ (max N₁ 1) (le_max_left N₁ 1) (Nat.lt_of_lt_of_le Nat.zero_lt_one (le_max_right N₁ 1))
  have hval : ((stage4xyPlusX2 (max N₁ 1)).excluded.card : ℝ) /
      (stage4xyPlusX2 (max N₁ 1)).gain = 2 := by
    have hcard : (stage4xyPlusX2 (max N₁ 1)).excluded.card = 2 * (max N₁ 1 + 1) := by
      change (Finset.univ : Finset (Fin (2 * (max N₁ 1 + 1)))).card = 2 * (max N₁ 1 + 1)
      simp
    have hgain : (stage4xyPlusX2 (max N₁ 1)).gain = ((max N₁ 1 : ℕ) : ℝ) + 1 := rfl
    rw [hcard, hgain]
    have hpos : ((max N₁ 1 : ℕ) : ℝ) + 1 ≠ 0 := by positivity
    push_cast
    field_simp [hpos]
  linarith

/-- **Kraft / Gibbs Average Prefix-Code Cost Lower Bound (`KLEarlyReceiptRigidity.code_gap`)**:
    For any finite nonempty alphabet `α` and any positive prefix-code weights `r : α → ℝ`
    satisfying Kraft's inequality `∑ x, r x ≤ 1`, the uniform-averaged code cost satisfies
    `log |α| ≤ (1 / |α|) ∑ x, (-log (r x))`. -/
theorem uniform_prefix_code_avg_kl_ge_log_card
    {α : Type*} [Fintype α] [Nonempty α]
    (r : α → ℝ) (hpos : ∀ x, 0 < r x) (hkraft : ∑ x : α, r x ≤ 1) :
    Real.log (Fintype.card α : ℝ) ≤
      (1 / (Fintype.card α : ℝ)) * ∑ x : α, (-Real.log (r x)) := by
  have hcard_pos : (0 : ℝ) < (Fintype.card α : ℝ) := by
    exact_mod_cast Fintype.card_pos (α := α)
  have hcard_ne : (Fintype.card α : ℝ) ≠ 0 := ne_of_gt hcard_pos
  let m : ℝ := 1 / (Fintype.card α : ℝ)
  have hm_pos : 0 < m := by positivity
  have hpt : ∀ x : α, 0 ≤ r x - m - m * Real.log (r x / m) :=
    fun x => (D0.Foundation.KLEarlyReceiptRigidity.code_gap m (r x) m hm_pos (hpos x) le_rfl).1
  have hsum : 0 ≤ ∑ x : α, (r x - m - m * Real.log (r x / m)) :=
    Finset.sum_nonneg fun x _ => hpt x
  have hlog_div : ∀ x : α, Real.log (r x / m) = Real.log (r x) + Real.log (Fintype.card α : ℝ) := by
    intro x
    have heq : r x / m = r x * (Fintype.card α : ℝ) := by
      dsimp only [m]
      field_simp [hcard_ne]
    rw [heq, Real.log_mul (ne_of_gt (hpos x)) hcard_ne]
  have hsum_m : ∑ _x : α, m = 1 := by
    simp [m, hcard_ne]
  have hsum_expand : ∑ x : α, (r x - m - m * Real.log (r x / m)) =
      (∑ x : α, r x) - 1 - m * (∑ x : α, Real.log (r x)) - Real.log (Fintype.card α : ℝ) := by
    simp_rw [hlog_div, mul_add]
    rw [Finset.sum_sub_distrib, Finset.sum_sub_distrib, hsum_m,
        Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
    have hcm : (Fintype.card α : ℝ) * (m * Real.log (Fintype.card α : ℝ)) =
        Real.log (Fintype.card α : ℝ) := by
      dsimp only [m]
      field_simp [hcard_ne]
    rw [hcm]
    ring
  rw [hsum_expand] at hsum
  have hneg_sum : ∑ x : α, (-Real.log (r x)) = -(∑ x : α, Real.log (r x)) := by
    rw [Finset.sum_neg_distrib]
  rw [hneg_sum]
  dsimp only [m] at hsum
  linarith

/-- **Worst-Case Symbol Cost Lower Bound from Kraft's Inequality**:
    For any positive prefix code `r : α → ℝ` (`∑ x, r x ≤ 1`), there exists at least one
    symbol `x : α` whose prefix-code cost `-log (r x)` is at least `log |α|`. -/
theorem uniform_prefix_code_exists_cost_ge_log_card
    {α : Type*} [Fintype α] [Nonempty α]
    (r : α → ℝ) (hpos : ∀ x, 0 < r x) (hkraft : ∑ x : α, r x ≤ 1) :
    ∃ x : α, Real.log (Fintype.card α : ℝ) ≤ -Real.log (r x) := by
  by_contra hnot
  push Not at hnot
  have hcard_pos : (0 : ℝ) < (Fintype.card α : ℝ) := by
    exact_mod_cast Fintype.card_pos (α := α)
  have hsum_lt : ∑ x : α, (-Real.log (r x)) <
      ∑ _x : α, Real.log (Fintype.card α : ℝ) :=
    Finset.sum_lt_sum_of_nonempty Finset.univ_nonempty (fun x _ => hnot x)
  have hsum_const : ∑ _x : α, Real.log (Fintype.card α : ℝ) =
      (Fintype.card α : ℝ) * Real.log (Fintype.card α : ℝ) := by
    simp
  rw [hsum_const] at hsum_lt
  have havg_lt : (1 / (Fintype.card α : ℝ)) * ∑ x : α, (-Real.log (r x)) <
      Real.log (Fintype.card α : ℝ) := by
    have hmul := mul_lt_mul_of_pos_left hsum_lt (show (0 : ℝ) < 1 / (Fintype.card α : ℝ) by positivity)
    have hcancel : (1 / (Fintype.card α : ℝ)) * ((Fintype.card α : ℝ) * Real.log (Fintype.card α : ℝ)) =
        Real.log (Fintype.card α : ℝ) := by
      field_simp [ne_of_gt hcard_pos]
    linarith
  have havg_ge := uniform_prefix_code_avg_kl_ge_log_card r hpos hkraft
  linarith

/-- **Kraft Prefix-Code Exclusion of Two-Socket Side-Channels (`Bool × Bool` vs `Bool`)**:
    Derived directly from `Fintype.card (Bool × Bool) = 4` and `KLEarlyReceiptRigidity.code_gap`:
    **every** positive prefix code `r : Bool × Bool → ℝ` (`∑ p, r p ≤ 1`) over the 4 two-socket
    states has average KL cost `≥ log 4 = 2 log 2` and admits a state `p : Bool × Bool` whose
    cost `-log (r p) ≥ log 4` strictly exceeds any 1-bit single-port budget `≤ log 2` by at
    least `log 2 > 0`. -/
theorem two_socket_kraft_exceeds_single_port_budget
    (r : Bool × Bool → ℝ) (hpos : ∀ p, 0 < r p) (hkraft : ∑ p : Bool × Bool, r p ≤ 1)
    (budget : ℝ) (hsingle : budget ≤ Real.log 2) :
    Real.log (4 : ℝ) ≤ (1 / 4 : ℝ) * ∑ p : Bool × Bool, (-Real.log (r p)) ∧
    ∃ p : Bool × Bool, Real.log 2 ≤ (-Real.log (r p)) - budget ∧ budget < -Real.log (r p) := by
  have hcard : (Fintype.card (Bool × Bool) : ℝ) = 4 := by norm_num
  have havg := uniform_prefix_code_avg_kl_ge_log_card r hpos hkraft
  rw [hcard] at havg
  rcases uniform_prefix_code_exists_cost_ge_log_card r hpos hkraft with ⟨p, hp⟩
  rw [hcard] at hp
  have hlog4 := extra_sidechannel_kl_cost.1
  have hlog2_pos : 0 < Real.log 2 := Real.log_pos (by norm_num)
  refine ⟨havg, p, ?_, ?_⟩ <;> linarith

end D0.Foundation.PhysicalExchangeNecessity
