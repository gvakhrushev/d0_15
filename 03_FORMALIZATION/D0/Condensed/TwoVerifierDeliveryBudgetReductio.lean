import Mathlib.Data.Finset.Card
import Mathlib.Tactic
import D0.Foundation.M1QuadraticReadout
import D0.Condensed.M1CondensedGRBridge
import D0.Condensed.CurvedCoframePropinquity

/-!
# Node 2: Two-Verifier / Two-Experiment Reductio for Delivery-Budget Decay (`excluded_N / gain_N → 0`)

Replaces the ad hoc `Admission` / `hdecay` premise in `M1CondensedGRBridge` (and avoids
horizontal `↔`-proliferation on bare M1) with a **direct, constructive proof by contradiction**
from the two-verifier + two-experiment operational core of D0.

## Main Proved Results (0 `sorry`, 0 custom `axiom`)
1. **Exact Two-Pass Discrepancy Upper Bound (`admissible_normResidual_le_budget`)**:
   - Any two-pass turn assignment respecting the verified positions (`i ∉ excluded`) has
     normalized residual `|normResidual turn| ≤ excluded.card / gain`.
2. **Exact Constructive Disagreement Witness (`excluded_ambiguity_exact`)**:
   - Constructs two explicit admissible turn assignments `turnPos`, `turnNeg` that agree
     identically on every verified position `i ∉ excluded` (same public verified record)
     yet satisfy
     `normResidual turnPos = + excluded.card / gain`,
     `normResidual turnNeg = - excluded.card / gain`,
     `|normResidual turnPos - normResidual turnNeg| = 2 * excluded.card / gain`.
3. **Genuine Reductio ad Absurdum (`delivery_budget_decay_from_two_verifier_reproducibility`)**:
   - If two independent verifiers / two experiments enforce **asymptotic two-verifier
     reproducibility** (disagreement diameter on identical verified records `< ε` for `N ≥ N₁`),
     then `excluded_N.card / gain_N → 0` is **forced by contradiction** (`2 Δ < Δ` contradiction).
4. **Direct Discharge of `M1CondensedGRBridge` & Node 1 (`condensed_curved_limit_from_two_verifiers`)**:
   - Feeds the derived decay directly into `M1CondensedGRBridge.condensed_delivery_descent_and_nc_limit`
     and `CurvedCoframePropinquity.curved_stage_to_continuum_propinquity_le`, establishing
     simultaneous `[EffectiveEpi]` base descent with vanishing residual and curved
     noncommutative Dirac-fiber propinquity convergence `≤ c_max / N → 0`.
5. **Sharp Irredundancy Control (`two_verifier_and_delivery_irredundant`)**:
   - Combines `single_verifier_indistinguishable_from_fiction` and `M1QuadraticReadout.every_residual`
     to prove that dropping either the second verifier or the delivery constraint allows
     arbitrary persistent residuals.
-/

namespace D0.Condensed.TwoVerifierDeliveryBudgetReductio

open D0.Foundation.M1QuadraticReadout
open D0.Foundation.VerifiabilityNecessity
open D0.Foundation.M1ClassAdmissibility
open D0.Condensed.NoncommutativeDiracPropinquity
open D0.Condensed.ContinuumSpinDiracSpectralLimit
open D0.Condensed.M1CondensedGRBridge
open D0.Condensed.CurvedCoframePropinquity
open Finset

/-! ## Part 1: Concrete Two-Pass Delivery Stage & Exact Ambiguity Diameter -/

/-- One finite stage of a two-pass verification protocol with index set `I`,
    excluded (unverified-by-both-passes) subset `excluded`, target signs `written`,
    verified lock marks `mark`, and positive gain `gain`. -/
structure TwoPassDeliveryStage where
  I : Type
  [finI : Fintype I]
  [decI : DecidableEq I]
  excluded : Finset I
  written : I → Bool
  mark : I → Bool
  gain : ℝ
  hgain_pos : 0 < gain

attribute [instance] TwoPassDeliveryStage.finI TwoPassDeliveryStage.decI

namespace TwoPassDeliveryStage

/-- A turn assignment `turn : I → Bool → Bool` is **admissible** for the verified record
    if both passes agree with `mark i` on every non-excluded position `i ∉ excluded`
    (the exact output of `M1QuadraticReadout.old_input_survives`). -/
def AdmissibleTurn (S : TwoPassDeliveryStage) (turn : S.I → Bool → Bool) : Prop :=
  ∀ i ∉ S.excluded, ∀ s : Bool, turn i s = S.mark i

/-- Two turn assignments have the **same public verified record** if they agree on every
    non-excluded position `i ∉ excluded` on both passes. -/
def SameVerifiedRecord (S : TwoPassDeliveryStage) (t₁ t₂ : S.I → Bool → Bool) : Prop :=
  ∀ i ∉ S.excluded, ∀ s : Bool, t₁ i s = t₂ i s

lemma admissible_same_verified_record (S : TwoPassDeliveryStage)
    {t₁ t₂ : S.I → Bool → Bool} (h₁ : S.AdmissibleTurn t₁) (h₂ : S.AdmissibleTurn t₂) :
    S.SameVerifiedRecord t₁ t₂ := by
  intro i hi s
  rw [h₁ i hi s, h₂ i hi s]

/-- Count of positions matching `written` on pass `s ∈ {false, true}`. -/
def keptSet (S : TwoPassDeliveryStage) (turn : S.I → Bool → Bool) (s : Bool) : Finset S.I :=
  Finset.univ.filter (fun i => turn i s = S.written i)

/-- Normalized signed two-pass residual `(kept(false) - kept(true)) / gain`. -/
noncomputable def normResidual (S : TwoPassDeliveryStage) (turn : S.I → Bool → Bool) : ℝ :=
  (((S.keptSet turn false).card : ℝ) - ((S.keptSet turn true).card : ℝ)) / S.gain

/-- **Upper Bound**: Every admissible turn assignment has normalized residual bounded by
    `excluded.card / gain`. -/
theorem admissible_normResidual_le_budget (S : TwoPassDeliveryStage)
    (turn : S.I → Bool → Bool) (hadm : S.AdmissibleTurn turn) :
    |S.normResidual turn| ≤ (S.excluded.card : ℝ) / S.gain := by
  have hbound : ∀ s t : Bool,
      (S.keptSet turn s).card ≤ (S.keptSet turn t).card + S.excluded.card := by
    intro s t
    have hsub : S.keptSet turn s ⊆ S.keptSet turn t ∪ S.excluded := by
      intro i hi
      by_cases hmem : i ∈ S.excluded
      · exact Finset.mem_union_right _ hmem
      · apply Finset.mem_union_left
        have hEq : turn i t = S.written i := by
          rw [hadm i hmem t, ← hadm i hmem s]
          exact (Finset.mem_filter.mp hi).2
        exact Finset.mem_filter.mpr ⟨Finset.mem_univ i, hEq⟩
    exact (Finset.card_le_card hsub).trans (Finset.card_union_le _ _)
  have h1 : ((S.keptSet turn false).card : ℝ) ≤
      ((S.keptSet turn true).card : ℝ) + (S.excluded.card : ℝ) := by
    exact_mod_cast hbound false true
  have h2 : ((S.keptSet turn true).card : ℝ) ≤
      ((S.keptSet turn false).card : ℝ) + (S.excluded.card : ℝ) := by
    exact_mod_cast hbound true false
  unfold normResidual
  rw [abs_div, abs_of_pos S.hgain_pos]
  exact div_le_div_of_nonneg_right (abs_le.mpr ⟨by linarith, by linarith⟩) (le_of_lt S.hgain_pos)

/-- Constructive positive-extremal admissible turn: matches `written` on `false` and flips
    on `true` for every `i ∈ excluded`, while matching `mark` on every verified `i ∉ excluded`. -/
def turnPos (S : TwoPassDeliveryStage) : S.I → Bool → Bool :=
  fun i s =>
    if i ∈ S.excluded then
      if s = false then S.written i else !(S.written i)
    else
      S.mark i

/-- Constructive negative-extremal admissible turn: flips on `false` and matches `written`
    on `true` for every `i ∈ excluded`, while matching `mark` on every verified `i ∉ excluded`. -/
def turnNeg (S : TwoPassDeliveryStage) : S.I → Bool → Bool :=
  fun i s =>
    if i ∈ S.excluded then
      if s = false then !(S.written i) else S.written i
    else
      S.mark i

lemma turnPos_admissible (S : TwoPassDeliveryStage) : S.AdmissibleTurn S.turnPos := by
  intro i hi s
  simp [turnPos, hi]

lemma turnNeg_admissible (S : TwoPassDeliveryStage) : S.AdmissibleTurn S.turnNeg := by
  intro i hi s
  simp [turnNeg, hi]

/-- The verified matching set `V_match = {i ∉ excluded | mark i = written i}`. -/
def verifiedMatches (S : TwoPassDeliveryStage) : Finset S.I :=
  Finset.univ.filter (fun i => i ∉ S.excluded ∧ S.mark i = S.written i)

lemma disjoint_verifiedMatches_excluded (S : TwoPassDeliveryStage) :
    Disjoint S.verifiedMatches S.excluded := by
  rw [Finset.disjoint_left]
  intro i hi
  exact (Finset.mem_filter.mp hi).2.1

lemma keptSet_turnPos_false (S : TwoPassDeliveryStage) :
    S.keptSet S.turnPos false = S.verifiedMatches ∪ S.excluded := by
  ext i
  simp only [keptSet, verifiedMatches, turnPos, Finset.mem_filter, Finset.mem_univ, true_and,
    Finset.mem_union]
  by_cases hi : i ∈ S.excluded <;> simp [hi]

lemma keptSet_turnPos_true (S : TwoPassDeliveryStage) :
    S.keptSet S.turnPos true = S.verifiedMatches := by
  ext i
  simp only [keptSet, verifiedMatches, turnPos, Finset.mem_filter, Finset.mem_univ, true_and]
  by_cases hi : i ∈ S.excluded
  · simp [hi]
  · simp [hi]

lemma keptSet_turnNeg_false (S : TwoPassDeliveryStage) :
    S.keptSet S.turnNeg false = S.verifiedMatches := by
  ext i
  simp only [keptSet, verifiedMatches, turnNeg, Finset.mem_filter, Finset.mem_univ, true_and]
  by_cases hi : i ∈ S.excluded
  · simp [hi]
  · simp [hi]

lemma keptSet_turnNeg_true (S : TwoPassDeliveryStage) :
    S.keptSet S.turnNeg true = S.verifiedMatches ∪ S.excluded := by
  ext i
  simp only [keptSet, verifiedMatches, turnNeg, Finset.mem_filter, Finset.mem_univ, true_and,
    Finset.mem_union]
  by_cases hi : i ∈ S.excluded <;> simp [hi]

/-- **Exact Constructive Disagreement Theorem**:
    The two admissible histories `turnPos` and `turnNeg` share the exact same verified record
    (`SameVerifiedRecord`) yet attain exact opposite extremes `± excluded.card / gain`, so
    their two-verifier disagreement equals **exactly** `2 * excluded.card / gain`. -/
theorem excluded_ambiguity_exact (S : TwoPassDeliveryStage) :
    S.AdmissibleTurn S.turnPos ∧
    S.AdmissibleTurn S.turnNeg ∧
    S.SameVerifiedRecord S.turnPos S.turnNeg ∧
    S.normResidual S.turnPos = (S.excluded.card : ℝ) / S.gain ∧
    S.normResidual S.turnNeg = -((S.excluded.card : ℝ) / S.gain) ∧
    |S.normResidual S.turnPos - S.normResidual S.turnNeg| =
      2 * ((S.excluded.card : ℝ) / S.gain) := by
  have hdisj := S.disjoint_verifiedMatches_excluded
  have hcard_union : (S.verifiedMatches ∪ S.excluded).card =
      S.verifiedMatches.card + S.excluded.card := Finset.card_union_of_disjoint hdisj
  have hpos_val : S.normResidual S.turnPos = (S.excluded.card : ℝ) / S.gain := by
    unfold normResidual
    rw [keptSet_turnPos_false, keptSet_turnPos_true, hcard_union]
    push_cast
    ring
  have hneg_val : S.normResidual S.turnNeg = -((S.excluded.card : ℝ) / S.gain) := by
    unfold normResidual
    rw [keptSet_turnNeg_false, keptSet_turnNeg_true, hcard_union]
    push_cast
    ring
  have hdiff : |S.normResidual S.turnPos - S.normResidual S.turnNeg| =
      2 * ((S.excluded.card : ℝ) / S.gain) := by
    rw [hpos_val, hneg_val]
    have hsub : (S.excluded.card : ℝ) / S.gain - -((S.excluded.card : ℝ) / S.gain) =
        2 * ((S.excluded.card : ℝ) / S.gain) := by ring
    rw [hsub, abs_of_nonneg (by positivity [S.hgain_pos])]
  exact ⟨S.turnPos_admissible, S.turnNeg_admissible,
    S.admissible_same_verified_record S.turnPos_admissible S.turnNeg_admissible,
    hpos_val, hneg_val, hdiff⟩

end TwoPassDeliveryStage

/-! ## Part 2: Reductio ad Absurdum — Two-Verifier Reproducibility Forces `excluded_N / gain_N → 0` -/

/-- **Asymptotic Two-Verifier / Two-Experiment Reproducibility** for a tower of two-pass stages:
    for every tolerance `ε > 0`, beyond some refinement stage `N₁`, any two admissible
    histories sharing the exact same verified record agree in normalized residual within `ε`. -/
def AsymptoticTwoVerifierReproducibility (stages : ℕ → TwoPassDeliveryStage) : Prop :=
  ∀ ε > 0, ∃ N₁ : ℕ, ∀ N ≥ N₁, 0 < N →
    ∀ t₁ t₂ : (stages N).I → Bool → Bool,
      (stages N).AdmissibleTurn t₁ →
      (stages N).AdmissibleTurn t₂ →
      (stages N).SameVerifiedRecord t₁ t₂ →
      |(stages N).normResidual t₁ - (stages N).normResidual t₂| < ε

/-- **Main Reductio Theorem (Node 2)**:
    Asymptotic two-verifier / two-experiment reproducibility **strictly forces**
    `(excluded_N.card : ℝ) / gain_N → 0` by contradiction (`2 Δ < Δ` on the constructive
    witness pair `(turnPos, turnNeg)`). -/
theorem delivery_budget_decay_from_two_verifier_reproducibility
    (stages : ℕ → TwoPassDeliveryStage)
    (hrepro : AsymptoticTwoVerifierReproducibility stages) :
    ∀ ε > 0, ∃ N₁ : ℕ, ∀ N ≥ N₁, 0 < N →
      ((stages N).excluded.card : ℝ) / (stages N).gain < ε := by
  intro ε hε
  rcases hrepro ε hε with ⟨N₁, hN₁⟩
  refine ⟨N₁, ?_⟩
  intro N hge hN
  by_contra hnot
  push Not at hnot
  rcases (stages N).excluded_ambiguity_exact with ⟨hp, hn, hsame, _, _, hdiff⟩
  have hlt := hN₁ N hge hN (stages N).turnPos (stages N).turnNeg hp hn hsame
  rw [hdiff] at hlt
  linarith

/-- **Converse Equivalence**:
    Decay of the excluded-position fraction `(excluded_N.card : ℝ) / gain_N → 0` is in fact
    **equivalent** to `AsymptoticTwoVerifierReproducibility`. -/
theorem two_verifier_reproducibility_iff_budget_decay (stages : ℕ → TwoPassDeliveryStage) :
    AsymptoticTwoVerifierReproducibility stages ↔
      (∀ ε > 0, ∃ N₁ : ℕ, ∀ N ≥ N₁, 0 < N →
        ((stages N).excluded.card : ℝ) / (stages N).gain < ε) := by
  constructor
  · exact delivery_budget_decay_from_two_verifier_reproducibility stages
  · intro hdec ε hε
    rcases hdec (ε / 2) (by linarith) with ⟨N₁, hN₁⟩
    refine ⟨N₁, ?_⟩
    intro N hge hN t₁ t₂ h₁ h₂ _
    have hb1 := (stages N).admissible_normResidual_le_budget t₁ h₁
    have hb2 := (stages N).admissible_normResidual_le_budget t₂ h₂
    have hlt := hN₁ N hge hN
    have htri : |(stages N).normResidual t₁ - (stages N).normResidual t₂| ≤
        |(stages N).normResidual t₁| + |(stages N).normResidual t₂| := abs_sub _ _
    linarith

/-! ## Part 3: Direct Discharge of `M1CondensedGRBridge` + Node 1 from Two Verifiers -/

/-- **Unified Operational Discharge Theorem (Nodes 1 + 2 → `M1CondensedGRBridge`)**:
    Given:
    - a curved 4D position-dependent coframe geometry `G : CurvedArcGeometry4D` (Node 1),
    - a light profinite cover `π : S ⟶ T` with `[EffectiveEpi π]`,
    - a tower of two-pass delivery stages satisfying `AsymptoticTwoVerifierReproducibility`
      (WITHOUT postulating `excluded_N / gain_N → 0` or `Admission`), and
    - two-verifier-invariant stage residuals bounded by the stage budget,
    it follows directly that:
    1. Every stage residual descends uniquely to a continuous observable `δ_T ∈ C(T, ℝ)` on `T`.
    2. For every `ε > 0`, there is a stage `N₀` beyond which **both** the descended base
       verification residual `|δ_T x| < ε` and the curved noncommutative Dirac-fiber propinquity
       `Λ^NC(A_N^NC(G), A_∞^NC(G)) < ε` hold simultaneously. -/
theorem condensed_curved_limit_from_two_verifiers
    {S T : LightProfinite.{0}} (π : S ⟶ T) [CategoryTheory.EffectiveEpi π]
    (G : CurvedArcGeometry4D)
    (stages : ℕ → TwoPassDeliveryStage)
    (hrepro : AsymptoticTwoVerifierReproducibility stages)
    (δ : (N : ℕ) → 0 < N → C(S, ℝ))
    (hinv : ∀ (N : ℕ) (hN : 0 < N) (s₁ s₂ : S), π s₁ = π s₂ → δ N hN s₁ = δ N hN s₂)
    (hbudget : ∀ (N : ℕ) (hN : 0 < N) (s : S),
      |δ N hN s| ≤ ((stages N).excluded.card : ℝ) / (stages N).gain) :
    (∀ (N : ℕ) (hN : 0 < N),
      ∃! δ_T : C(T, ℝ),
        (∀ s : S, δ_T (π s) = δ N hN s) ∧
        (∀ x : T, |δ_T x| ≤ ((stages N).excluded.card : ℝ) / (stages N).gain) ∧
        stageToContPropinquity G.toNormalizedFiberGeometry hN ≤ G.maxWeightSum / (N : ℝ)) ∧
    (∀ ε > 0, ∃ N₀ : ℕ, 0 < N₀ ∧ ∀ (N : ℕ) (hN : 0 < N), N₀ ≤ N →
      (∀ x : T, ∀ δ_T : C(T, ℝ), (∀ s : S, δ_T (π s) = δ N hN s) → |δ_T x| < ε) ∧
      stageToContPropinquity G.toNormalizedFiberGeometry hN < ε) := by
  have hdecay := delivery_budget_decay_from_two_verifier_reproducibility stages hrepro
  have hbridge := condensed_delivery_descent_and_nc_limit π G.toNormalizedFiberGeometry
    (fun N => ((stages N).excluded.card : ℝ)) (fun N => (stages N).gain)
    δ hinv hbudget hdecay
  refine ⟨?_, hbridge.2⟩
  intro N hN
  rcases hbridge.1 N hN with ⟨δ_T, ⟨hpull, hbd, _⟩, huniq⟩
  refine ⟨δ_T, ⟨hpull, hbd, G.curved_stage_to_continuum_propinquity_le hN⟩, ?_⟩
  intro δ_T' ⟨hpull', hbd', _⟩
  exact huniq δ_T' ⟨hpull', hbd', stage_to_continuum_propinquity_le G.toNormalizedFiberGeometry hN⟩

/-! ## Part 4: Irredundancy Negative Control -/

/-- **Irredundancy Control**:
    Dropping either the second verifier (`single_verifier_indistinguishable_from_fiction`)
    or the two-pass delivery constraint (`M1QuadraticReadout.every_residual`) allows arbitrary
    non-vanishing residuals, confirming both operational pillars are strictly necessary. -/
theorem two_verifier_and_delivery_irredundant (r : ℚ) :
    (∀ (α β : Type) (f : α → β),
      D0.Condensed.VerifierAgreement 1 (fun _ => f)) ∧
    (VerificationContract (direct Word Unit) ∧
      (∀ l, M1ClassAdmissible (verificationCatalogueSystem (direct Word Unit)) l) ∧
      ∀ x y h : ℚ, h ≠ 0 → traceAt (0, 4, 0) x y h = 0 ∧ traceAt (r / 2, 4, 0) x y h = r) :=
  ⟨fun _α _β f => D0.Condensed.one_verifier_agreement_trivial (fun _ => f),
   every_residual Unit r⟩

end D0.Condensed.TwoVerifierDeliveryBudgetReductio
