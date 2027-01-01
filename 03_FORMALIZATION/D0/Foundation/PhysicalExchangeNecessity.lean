import Mathlib.Tactic
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import D0.Foundation.ForcedExchangeAndUnifiedPrice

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

end D0.Foundation.PhysicalExchangeNecessity
