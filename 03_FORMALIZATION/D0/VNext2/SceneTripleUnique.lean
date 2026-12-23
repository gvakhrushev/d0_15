import D0.Core.WitnessForcing
import D0.Synthesis.ConcretePhysicalDetectorRepresentation
import D0.Foundation.SceneStepParity

/-!
# D0-SCENE-TRIPLE-UNIQUE-001. When a record requires two or four messages

The Lucas argument takes a step-two ladder and the interval as inputs.
The record argument takes a uniquely selectable address, two distinct
positive binary ranks over the same base, and a bound by the number of
primitive profiles in the two-sided observation model. The question argument instead
uses the same observation twice. Asking before storage or after storage
determines the two minimum message counts. Full binary questions also
give a rank bound when errors are allowed. A random preparation known
on both sides changes that bound. Physical use of these cuts is separate.
-/

namespace D0.VNext2.SceneTripleUnique

/-- L₀ = 2 as in the trace law. The formula using F(n-1) only works for n ≥ 1. -/
abbrev lucas := D0.Foundation.SceneStepParity.lucas

theorem lucas_values :
    lucas 4 = 7 ∧ lucas 5 = 11 ∧ lucas 6 = 18 :=
  ⟨by decide, D0.Foundation.SceneStepParity.lucas_five, by decide⟩

theorem lucas_ge_of_six_le {n : ℕ} (hn : 6 ≤ n) : 18 ≤ lucas n :=
  (show 18 ≤ lucas 6 by decide).trans
    (Int.toNat_le_toNat (D0.Dynamics.lucas_mono_from_one (by decide) hn))

theorem lucas_le_of_le_four {n : ℕ} (hn : n ≤ 4) : lucas n ≤ 7 := by
  interval_cases n <;> decide

/-- Among ALL Lucas numbers, only `L₅ = 11` lies in the admissibility
    window `[9,13]`. -/
theorem unique_lucas_in_window {n : ℕ} (hlo : 9 ≤ lucas n) (hhi : lucas n ≤ 13) : n = 5 := by
  by_contra hne
  rcases Nat.lt_or_ge n 5 with h | h
  · have := lucas_le_of_le_four (by omega : n ≤ 4); omega
  · -- n ≥ 5, and n ≠ 5, so n ≥ 6
    have h6 : 6 ≤ n := by omega
    have := lucas_ge_of_six_le h6; omega

/-- **The centred triple**: `{L₅−2, L₅, L₅+2} = {9,11,13}`. -/
theorem centred_triple : (11 - 2, 11, 11 + 2) = (9, 11, 13) := by decide

/-- Uniqueness under the specified ladder, Lucas and window hypotheses. -/
theorem scene_triple_unique
    (z₀ z₁ z₂ n : ℕ)
    (hladder₁ : z₁ = z₀ + 2) (hladder₂ : z₂ = z₁ + 2)
    (hcentre : z₁ = lucas n) (hlo : 9 ≤ z₁) (hhi : z₁ ≤ 13) :
    (z₀, z₁, z₂) = (9, 11, 13) := by
  have hn : n = 5 := unique_lucas_in_window (hcentre ▸ hlo) (hcentre ▸ hhi)
  have hz1 : z₁ = 11 := by rw [hcentre, hn, lucas_values.2.1]
  subst hz1
  have : z₀ = 9 := by omega
  have : z₂ = 13 := by omega
  subst_vars
  rfl

/-- Compatibility instance of the Lucas criterion at level five. -/
theorem scene_triple_realized :
    (9, 11, 13) = (9, 11, 13) :=
  scene_triple_unique 9 11 13 5 (by decide) (by decide) (by decide) (by decide) (by decide)

open D0.Core.WitnessForcing
open D0.Foundation.DetectionCapabilityBoundary
open D0.Foundation.GeneralComparisonGrammar
open D0.Foundation.M1ClassAdmissibility
open D0.Synthesis.ConcretePhysicalDetectorRepresentation
open D0.Synthesis.TypedDetectorPrimitiveExhaustion

/-- Count distinct primitive capability profiles, not the number of Boolean
tables that realize a profile. Histories may vary independently on each side. -/
def RealizedPrimitive (v : GenComparison 3) : Prop :=
  Primitive v ∧ ∃ cmp : Comparison, M1ClassAdmissible concreteDetectorSystem cmp ∧
    capabilityVector cmp = v

/-- Every realized primitive profile is history blind. Both surviving
profiles have concrete representatives. -/
theorem realized_primitive_card : Nat.card {v // RealizedPrimitive v} = 2 := by
  have h : RealizedPrimitive = fun v => Primitive v ∧ v 2 = false := by
    funext v
    apply propext
    constructor
    · rintro ⟨hp, cmp, hc, rfl⟩
      let p : ConcreteAdmissible := ⟨cmp, (concreteClassM1_iff_historyInvariant cmp).mp hc⟩
      refine ⟨hp, ?_⟩
      rcases concrete_primitive_profile_exhaustion p hp with h | h <;>
        change capabilityVector cmp = _ at h <;> rw [h] <;> decide
    · rintro ⟨hp, hh⟩
      refine ⟨hp, ?_⟩
      rcases primitive_historyBlind_classification v hp hh with rfl | rfl
      · exact ⟨membershipComparison, (concreteClassM1_iff_historyInvariant _).mpr
          concrete_controls.1, membership_capability_vector⟩
      · exact ⟨valueComparison, (concreteClassM1_iff_historyInvariant _).mpr
          concrete_controls.2.1, value_capability_vector⟩
  rw [h]
  exact detectorPrimitiveProfile_card

/-- The two extensions count all binary words on their respective ranks.
Neither a prescribed base size nor a numerical window is required. The
separate address, the ranks and the alphabet rule remain model choices. -/
theorem scene_triple_from_record (m r s : ℕ) (ha : HasInvariantAddress m)
    (hr : 0 < r) (hrs : r < s) (hs : s ≤ Nat.card {v // RealizedPrimitive v}) :
    let b := Fintype.card D0.Omega8 + m
    (b, b + 2 ^ r, b + 2 ^ s) = (9, 11, 13) := by
  rw [realized_primitive_card] at hs
  have hm := (invariant_address_iff m).mp ha
  have hr1 : r = 1 := by omega
  have hs2 : s = 2 := by omega
  rw [D0.card_omega8, hm, hr1, hs2]
  decide

/-- The address and both ranks can be realized at once within this model. -/
theorem record_criteria_realized :
    HasInvariantAddress 1 ∧ ∃ r s : ℕ, 0 < r ∧ r < s ∧ s ≤ Nat.card {v // RealizedPrimitive v} :=
  ⟨(invariant_address_iff 1).mpr rfl, 1, 2, by decide, by decide, realized_primitive_card.ge⟩

open D0.Foundation.CurrentDataFactorization

/-- The question includes the reference against which the observation is tested.
The answer is deterministic. No additional signal about the observation
reaches the decoder. -/
def KnownQuestion {H Q : Type} (f : H → Q → Bool) (n : ℕ) : Prop :=
  ∃ (encode : H → Q → Fin n) (read : Fin n → Q → Bool),
    ∀ x q, read (encode x q) q = f x q

/-- Same task when the encoder must finish before the question is chosen. -/
def LateQuestion {H Q : Type} (f : H → Q → Bool) (n : ℕ) : Prop :=
  ∃ (encode : H → Fin n) (read : Fin n → Q → Bool), ∀ x q, read (encode x) q = f x q

/-- With a late choice, the exact minimum counts distinct answer rows.
A single run need not reconstruct the row by asking its questions. -/
theorem after_minimum {H Q : Type} [Finite H] (f : H → Q → Bool) :
    IsLeast {n | LateQuestion f n} (Nat.card (Set.range f)) := by
  classical
  letI := Fintype.ofFinite (Set.range f)
  rw [Nat.card_eq_fintype_card]
  let label := Fintype.equivFin (Set.range f)
  constructor
  · refine ⟨fun x => label ⟨f x, x, rfl⟩, fun i => (label.symm i).val, ?_⟩
    intro x q
    simp
  · rintro n ⟨encode, read, correct⟩
    have sub : Set.range f ⊆ Set.range read := by
      rintro _ ⟨x, rfl⟩
      exact ⟨encode x, funext (correct x)⟩
    have h := Fintype.card_le_of_injective (Set.inclusion sub) (Set.inclusion_injective sub)
    exact h.trans (by simpa using Fintype.card_range_le read)

/-- If even one question can receive both answers, advance knowledge
of the question permits exactly two messages. -/
theorem before_minimum {H Q : Type} (f : H → Q → Bool)
    (h : ∃ x y q, f x q ≠ f y q) : IsLeast {n | KnownQuestion f n} 2 := by
  let bit := Fintype.equivFinOfCardEq (α := Bool) (n := 2) (by decide)
  constructor
  · exact ⟨fun x q => bit (f x q), fun i _ => bit.symm i,
      fun x q => bit.symm_apply_apply (f x q)⟩
  · obtain ⟨x, y, q, hxy⟩ := h
    rintro n ⟨encode, read, correct⟩
    have hne : encode x q ≠ encode y q := by
      intro he
      exact hxy (by rw [← correct x, ← correct y, he])
    have := (encode x q).isLt
    have := (encode y q).isLt
    omega

abbrev Question := ConcreteAdmissible × Observation

def answer (x : Observation) (q : Question) : Bool := q.1.1 x q.2

/-- Exactly the two current entries are recoverable. The two equality
questions give separation. Every admitted question gives the converse. -/
theorem answer_eq_iff (x y : Observation) : answer x = answer y ↔ currentData x = currentData y := by
  constructor
  · intro h
    have hm := congrFun h (⟨membershipComparison, concrete_controls.1⟩, x)
    have hv := congrFun h (⟨valueComparison, concrete_controls.2.1⟩, x)
    simp [answer, membershipComparison] at hm
    simp [answer, valueComparison] at hv
    exact Prod.ext hm.symm hv.symm
  · intro h
    funext q
    exact concrete_admissible_factors_both q.1 x y q.2 q.2 h rfl

/-- For the same preparation and exactly the same questions, change only
the order of choosing a question and writing the message. -/
theorem question_minima :
    IsLeast {n | KnownQuestion answer n} 2 ∧ IsLeast {n | LateQuestion answer n} 4 := by
  constructor
  · apply before_minimum
    exact ⟨⟨false, false, false⟩, ⟨true, false, false⟩,
      (⟨membershipComparison, concrete_controls.1⟩, ⟨true, false, false⟩), by decide⟩
  · let names : Bool × Bool → Set.range answer :=
      fun c => ⟨answer (observationOf c false), _, rfl⟩
    have hb : Function.Bijective names := by
      constructor
      · intro a b h
        exact (answer_eq_iff _ _).mp (congrArg Subtype.val h)
      · rintro ⟨_, x, rfl⟩
        exact ⟨currentData x, Subtype.ext ((answer_eq_iff _ _).mpr rfl)⟩
    have hc : Nat.card (Set.range answer) = 4 := by
      rw [← Nat.card_congr (Equiv.ofBijective names hb), Nat.card_eq_fintype_card]
      decide
    exact hc ▸ after_minimum answer

/-- This application does not assume ranks or a product alphabet.
Its use as a physical scene still needs a minimal message at each cut. -/
theorem scene_triple_from_questions (m r s : ℕ) (ha : HasInvariantAddress m)
    (hr : IsLeast {n | KnownQuestion answer n} r) (hs : IsLeast {n | LateQuestion answer n} s) :
    let b := Fintype.card D0.Omega8 + m
    (b, b + r, b + s) = (9, 11, 13) := by
  rw [D0.card_omega8, (invariant_address_iff m).mp ha,
    hr.unique question_minima.1, hs.unique question_minima.2]

/-- A positive expected signed answer means yes. With stochastic rows P,
read m q is twice the decoder's probability of yes given m,q, minus one.
Allowing arbitrary real scores only strengthens the lower bound. -/
def BeatsChance {H Q M : Type} [Fintype M] (f : H → Q → Bool)
    (P : H → M → ℝ) (read : M → Q → ℝ) : Prop :=
  ∀ x q, let y := ∑ i, P x i * read i q
         if f x q then 0 < y else y < 0

/-- For all binary questions, even a strict advantage forces full row rank.
The sign of a hypothetical dependence specifies the refuting question. -/
theorem all_questions_independent {H Q M : Type} [Fintype H] [Fintype M]
    {f : H → Q → Bool} {P : H → M → ℝ} {read : M → Q → ℝ}
    (available : ∀ s : H → Bool, ∃ q, ∀ x, f x q = s x)
    (h : BeatsChance f P read) : LinearIndependent ℝ P := by
  classical
  apply Fintype.linearIndependent_iff.mpr
  intro w hw x
  by_contra ne
  obtain ⟨q, hq⟩ := available (fun a => decide (0 < w a))
  let score (a : H) := ∑ i, P a i * read i q
  have positive (a : H) (hn : w a ≠ 0) : 0 < w a * score a := by
    have hs := h a q
    change (if f a q then 0 < score a else score a < 0) at hs
    rcases lt_or_gt_of_ne hn with ha | ha
    · exact mul_pos_of_neg_of_neg ha (by simpa [hq, ha.not_gt] using hs)
    · exact mul_pos ha (by simpa [hq, ha] using hs)
  have pos : 0 < ∑ a, w a * score a := by
    apply Finset.sum_pos' _ ⟨x, Finset.mem_univ _, positive x ne⟩
    intro a _
    by_cases hz : w a = 0
    · simp [hz]
    · exact (positive a hz).le
  have hz (i : M) : ∑ a, w a * P a i = 0 := by
    simpa [Finset.sum_apply] using congrFun hw i
  have zero : ∑ a, w a * score a = 0 := by
    simp only [score, Finset.mul_sum, ← mul_assoc]
    rw [Finset.sum_comm]
    simp only [← Finset.sum_mul, hz, zero_mul, Finset.sum_const_zero]
  exact pos.ne' zero

/-- Four messages remain necessary with independent private randomness.
The measured side needs only one fixed history per current pair. -/
theorem late_question_bound {M : Type} [Fintype M]
    {P : Observation → M → ℝ} {read : M → Question → ℝ}
    (h : BeatsChance answer P read) : 4 ≤ Fintype.card M := by
  let x (c : Bool × Bool) := observationOf c false
  have available (s : (Bool × Bool) → Bool) :
      ∃ q, ∀ c, answer (x c) q = s c := by
    let cmp : Comparison := fun a _ => s (currentData a)
    have good : concretePhysicalRepresentation.admissible cmp :=
      (concreteClassM1_iff_historyInvariant cmp).mp (by intro _ _; rfl)
    exact ⟨(⟨cmp, good⟩, x (false, false)), fun _ => rfl⟩
  have h' : BeatsChance (fun c => answer (x c)) (fun c => P (x c)) read := fun c => h (x c)
  have hc := (all_questions_independent available h').fintype_card_le_finrank
  simpa [Module.finrank_pi] using hc

/-- Once a common preparation s is visible on both sides, each s adds
only the nondefault message coordinates. Normalization supplies one
common constant. No bound on the margins or signs of scores is used. -/
theorem shared_question_bound {H Q S M : Type} [Fintype H] [Fintype S] [Fintype M]
    {f : H → Q → Bool} (frequency : S → ℝ)
    (P : H → S → Option M → ℝ) (read : S → Option M → Q → ℝ)
    (available : ∀ s : H → Bool, ∃ q, ∀ x, f x q = s x)
    (one : ∀ x s, ∑ i, P x s i = 1)
    (good : ∀ x q, let y := ∑ s, frequency s * ∑ i, P x s i * read s i q
                   if f x q then 0 < y else y < 0) :
    Fintype.card H ≤ 1 + Fintype.card S * Fintype.card M := by
  let v (x : H) : Option (S × M) → ℝ
    | none => 1
    | some (s, i) => P x s (some i)
  let d : Option (S × M) → Q → ℝ
    | none, q => ∑ s, frequency s * read s none q
    | some (s, i), q => frequency s * (read s (some i) q - read s none q)
  have expand (x : H) (q : Q) (s : S) :
      frequency s * read s none q +
          ∑ i, P x s (some i) * (frequency s * (read s (some i) q - read s none q)) =
        frequency s * ∑ i, P x s i * read s i q := by
    have hs := one x s
    rw [Fintype.sum_option] at hs ⊢
    rw [show P x s none = 1 - ∑ i, P x s (some i) by linarith]
    simp_rw [mul_sub, Finset.sum_sub_distrib]
    have mulsum (a : M → ℝ) :
        ∑ i, P x s (some i) * (frequency s * a i) =
          frequency s * ∑ i, P x s (some i) * a i := by
      rw [Finset.mul_sum]
      exact Finset.sum_congr rfl (fun _ _ => by ring)
    rw [mulsum (fun i => read s (some i) q), ← Finset.sum_mul]
    ring
  have ok : BeatsChance f v d := by
    intro x q
    dsimp only
    rw [Fintype.sum_option, Fintype.sum_prod_type]
    simp only [v, d, one_mul, ← Finset.sum_add_distrib, expand]
    exact good x q
  have hc := (all_questions_independent available ok).fintype_card_le_finrank
  simpa [Module.finrank_pi, Nat.add_comm] using hc

/-- There is a distinct code for the default input and for each pair
(seed, nondefault message). A nondefault message appears on just its seed. -/
def atSeed {S M : Type} [DecidableEq S] (z : Option (S × M)) (s : S) : Option M :=
  match z with
  | none => none
  | some (a, i) => if a = s then some i else none

/-- All the available positions work simultaneously. A decoder with
scores in [-1,1] realizes any prescribed table, scaled by r whenever
r ≤ p / (2 - p) for the least frequent seed of probability p. -/
theorem shared_question_attainment {S M Q : Type} [Fintype S] [DecidableEq S]
    (frequency : S → ℝ) (total : ∑ s, frequency s = 1) (r : ℝ) (nonneg : 0 ≤ r)
    (pos : ∀ s, 0 < frequency s) (bound : ∀ s, 2 * r ≤ frequency s * (1 + r))
    (g : Option (S × M) → Q → ℝ) (unit : ∀ z q, |g z q| ≤ 1) :
    ∃ read : S → Option M → Q → ℝ,
      (∀ s i q, |read s i q| ≤ 1) ∧
      ∀ z q, ∑ s, frequency s * read s (atSeed z s) q = r * g z q := by
  let w (s : S) := r / frequency s
  let d : S → Option M → Q → ℝ
    | _, none, q => r * g none q
    | s, some i, q => w s * g (some (s, i)) q - (w s - r) * g none q
  have small (s : S) : frequency s ≤ 1 :=
    (Finset.single_le_sum (f := frequency) (fun a _ => (pos a).le) (Finset.mem_univ s)).trans total.le
  have rle : r ≤ 1 := by
    have h : (Finset.univ : Finset S).Nonempty := by
      by_contra hempty
      rw [Finset.not_nonempty_iff_eq_empty.mp hempty, Finset.sum_empty] at total
      norm_num at total
    obtain ⟨s, _⟩ := h
    linarith [(bound s).trans (mul_le_of_le_one_left (by linarith : 0 ≤ 1 + r) (small s))]
  have base (q : Q) : |r * g none q| ≤ 1 := by
    rw [abs_mul, abs_of_nonneg nonneg]
    exact (mul_le_of_le_one_right nonneg (unit _ _)).trans rle
  refine ⟨d, ?_, ?_⟩
  · rintro s (_|i) q
    · exact base q
    · have lo : 0 ≤ w s := div_nonneg nonneg (pos s).le
      have hi : 2 * w s ≤ 1 + r := by
        rw [show 2 * w s = 2 * r / frequency s by simp only [w, mul_div_assoc]]
        exact (div_le_iff₀ (pos s)).mpr (by linarith [bound s])
      have hr : r ≤ w s := (le_div_iff₀ (pos s)).mpr
        (mul_le_of_le_one_right nonneg (small s))
      apply (abs_sub _ _).trans
      rw [abs_mul, abs_of_nonneg lo, abs_mul (w s - r), abs_of_nonneg (sub_nonneg.mpr hr)]
      exact (add_le_add (mul_le_of_le_one_right lo (unit _ _))
        (mul_le_of_le_one_right (sub_nonneg.mpr hr) (unit _ _))).trans (by linarith)
  · rintro (_|⟨a,i⟩) q
    · simp only [atSeed, d, ← Finset.sum_mul, total, one_mul]
    · have eq (s : S) :
          frequency s * d s (atSeed (some (a, i)) s) q =
            frequency s * (r * g none q) +
              if a = s then r * (g (some (a, i)) q - g none q) else 0 := by
        by_cases he : a = s
        · subst a
          have h := (pos s).ne'
          simp only [atSeed, if_true, d, w]
          field_simp
          ring
        · simp [atSeed, he, d]
      simp_rw [eq]
      rw [Finset.sum_add_distrib, ← Finset.sum_mul, total]
      simp
      ring

end D0.VNext2.SceneTripleUnique
