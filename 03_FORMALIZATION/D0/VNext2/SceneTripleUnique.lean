import D0.Core.WitnessForcing
import D0.Synthesis.ConcretePhysicalDetectorRepresentation
import D0.Foundation.SceneStepParity

/-!
# D0-SCENE-TRIPLE-UNIQUE-001. Two conditional criteria for zone sizes

The Lucas argument takes a step-two ladder and the interval as inputs.
The record argument takes a uniquely selectable address, two distinct
positive binary ranks over the same base, and a bound by the number of
primitive profiles in the two-sided observation model. It derives the
interval. The two criteria need not describe the same physical process.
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

end D0.VNext2.SceneTripleUnique
