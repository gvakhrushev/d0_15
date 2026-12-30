import Mathlib.Data.Finset.Card
import Mathlib.Topology.ContinuousMap.Basic
import D0.Condensed.RecordProfile
import D0.GRClosure.GRFinishWiring

/-!
# Track 33A. Agreement of reports, descent and a count budget

Pairwise equality checks the supplied functions on the same probes. A disagreement
is possible precisely when there are at least two indices, an available probe
and two distinct values. Any number of indices can repeat the same alternative to a reference value.
No premise here models independence, calibration or a physical ground truth.

To apply agreement to descent we explicitly take probes to be pairs in a fibre
and evaluate one supplied readout at the two lifts. A four-component function is
arbitrary data, with no equation relating it to a metric or an Einstein tensor.

The last construction encodes three natural numbers as cardinalities. Its budget
criterion uses the deficit model in D0.GRClosure.FiniteReading. The counts and
budget are inputs. The criterion does not verify their provenance.
-/

namespace D0.Condensed

open CategoryTheory D0.GRClosure

noncomputable section

/-! ## Equality on every probe -/

/-- Every pair of indexed reports agrees on each probe. -/
def VerifierAgreement {α β : Type*} (k : ℕ) (v : Fin k → α → β) : Prop :=
  ∀ i j : Fin k, ∀ a : α, v i a = v j a

/-- Sharp threshold for a disagreement to be possible. Empty probes or
a subsingleton output make agreement automatic, even at large k. -/
theorem verifier_disagreement_possible_iff (α β : Type*) (k : ℕ) :
    (∃ v : Fin k → α → β, ¬ VerifierAgreement k v) ↔
      2 ≤ k ∧ Nonempty α ∧ Nontrivial β := by
  constructor
  · rintro ⟨v, hv⟩
    unfold VerifierAgreement at hv
    push Not at hv
    obtain ⟨i, j, a, hneq⟩ := hv
    have hne : i.val ≠ j.val := fun he => hneq (by rw [Fin.ext he])
    exact ⟨by omega, ⟨a⟩, ⟨⟨_, _, hneq⟩⟩⟩
  · rintro ⟨hk, ⟨a⟩, ⟨x, y, hxy⟩⟩
    refine ⟨fun i _ => if i.val = 0 then x else y, ?_⟩
    intro h
    exact hxy (by simpa using h ⟨0, by omega⟩ ⟨1, hk⟩ a)

/-- A single report always agrees with itself. -/
theorem one_verifier_agreement_trivial {α β : Type*} (v : Fin 1 → α → β) :
    VerifierAgreement 1 v := by
  intro i j a
  have hij : i = j := Subsingleton.elim i j
  rw [hij]

/-- Repeating the same alternative passes every equality check, for any k.
The probe and index quantifiers may also be empty. -/
theorem verifier_agreement_shared_alternative
    {α β : Type*} (k : ℕ) (x y : β) (hne : y ≠ x) :
    ∃ v : Fin k → α → β,
      VerifierAgreement k v ∧ ∀ i a, v i a = y ∧ v i a ≠ x :=
  ⟨fun _ _ => y, fun _ _ _ => rfl, fun _ _ => ⟨rfl, hne⟩⟩

/-- A single report can return a prescribed alternative on every probe. -/
theorem single_verifier_indistinguishable_from_fiction
    {α β : Type*} (x_phys x_fict : β) (hne : x_fict ≠ x_phys) :
    ∃ v : Fin 1 → α → β,
      VerifierAgreement 1 v ∧ (∀ a : α, v 0 a = x_fict) ∧ (∀ a : α, v 0 a ≠ x_phys) := by
  obtain ⟨v, hv, h⟩ := verifier_agreement_shared_alternative (α := α) 1 x_phys x_fict hne
  exact ⟨v, hv, fun a => (h 0 a).1, fun a => (h 0 a).2⟩

/-- The first coordinate vector gives a nonzero report. -/
theorem single_verifier_admits_nonzero_einstein_defect (α : Type*) :
    ∃ (E : Fin 4 → ℝ) (v : Fin 1 → α → (Fin 4 → ℝ)),
      E ≠ 0 ∧ VerifierAgreement 1 v ∧ (∀ a : α, v 0 a = E) := by
  let E : Fin 4 → ℝ := fun μ => if μ = 0 then 1 else 0
  have hE : E ≠ 0 := by
    intro h
    have h0 : E 0 = 0 := congrFun h 0
    simp [E] at h0
  exact ⟨E, fun _ _ => E, hE, one_verifier_agreement_trivial _, fun _ => rfl⟩

/-- A single chosen reference suffices whenever an index is available. -/
theorem verifier_agreement_iff_reference
    {α β : Type*} {k : ℕ} (v : Fin k → α → β) (j : Fin k) :
    VerifierAgreement k v ↔ ∀ i a, v i a = v j a :=
  ⟨fun h i a => h i j a, fun h i l a => (h i a).trans (h l a).symm⟩

/-- The original specialization with index zero as reference. -/
theorem k_verifiers_iff_pairwise_two_verifiers
    {α β : Type*} {k : ℕ} (hk : 2 ≤ k) (v : Fin k → α → β) :
    VerifierAgreement k v ↔ ∀ i : Fin k, ∀ a : α, v i a = v ⟨0, by omega⟩ a := by
  exact verifier_agreement_iff_reference v ⟨0, by omega⟩

/-- Two prescribed distinct reports fail agreement on an available probe.
The test cannot decide which report is correct. -/
theorem two_verifiers_separate_physics_from_fiction
    {α β : Type*} (a : α) (x_phys x_fict : β) (hne : x_fict ≠ x_phys) :
    let v : Fin 2 → α → β := fun i _ => if i = 0 then x_phys else x_fict
    ¬ VerifierAgreement 2 v := by
  intro v h
  have h01 := h ⟨1, by omega⟩ ⟨0, by omega⟩ a
  simp [v] at h01
  exact hne h01

/-! ## Comparing two lifts of one record -/

/-- The two reports evaluate one function on the two entries of a fibre pair. -/
def fibrePairReports {S T Z : Type*} (π : S → T) (f : S → Z) :
    Fin 2 → {p : S × S // π p.1 = π p.2} → Z :=
  fun i p => if i = 0 then f p.val.1 else f p.val.2

/-- The explicit choice of probes identifies report agreement with fibre constancy. -/
theorem fibre_pair_agreement_iff {S T Z : Type*} (π : S → T) (f : S → Z) :
    VerifierAgreement 2 (fibrePairReports π f) ↔
      ∀ x y : S, π x = π y → f x = f y := by
  constructor
  · intro h x y he
    simpa [fibrePairReports] using h 0 1 ⟨(x, y), he⟩
  · intro h i j p
    simp only [fibrePairReports, h p.val.1 p.val.2 p.property, ite_self]

/-- Fibre-pair tests characterize continuous descent to the base. -/
theorem fibre_pair_agreement_iff_descent
    {S T : LightProfinite.{0}} {Z : Type*} [TopologicalSpace Z]
    (π : S ⟶ T) [EffectiveEpi π] (f : C(S, Z)) :
    VerifierAgreement 2 (fibrePairReports (π : S → T) f) ↔
      ∃! g : C(T, Z), ∀ s : S, g (π s) = f s := by
  rw [fibre_pair_agreement_iff]
  exact Records.continuous_readout_iff (π : S → T) π.hom.hom.continuous
    ((LightProfinite.effectiveEpi_iff_surjective π).mp inferInstance) f f.continuous

/-- Continuous real readouts descend precisely when constant on fibres. -/
theorem two_verifier_reproducibility_iff_descent
    {S T : LightProfinite.{0}} (π : S ⟶ T) [EffectiveEpi π] (f : C(S, ℝ)) :
    (∀ s₁ s₂ : S, π s₁ = π s₂ → f s₁ = f s₂) ↔
      ∃! g : C(T, ℝ), ∀ s : S, g (π s) = f s := by
  exact (fibre_pair_agreement_iff (π : S → T) f).symm.trans
    (fibre_pair_agreement_iff_descent π f)

/-- A supplied continuous four-vector descends with all of its uniform norm
bounds. The descended vector vanishes everywhere exactly when the original does. -/
theorem condensed_two_verifier_einstein_descent
    {S T : LightProfinite.{0}} (π : S ⟶ T) [EffectiveEpi π]
    (E : C(S, Fin 4 → ℝ))
    (hinv : ∀ s₁ s₂ : S, π s₁ = π s₂ → E s₁ = E s₂) :
    ∃! E_T : C(T, Fin 4 → ℝ),
      (∀ s : S, E_T (π s) = E s) ∧
      (∀ ε : ℝ, (∀ s : S, ‖E s‖ ≤ ε) → ∀ t : T, ‖E_T t‖ ≤ ε) ∧
      ((∀ t : T, E_T t = 0) ↔ (∀ s : S, E s = 0)) := by
  have hsurj : Function.Surjective π :=
    (LightProfinite.effectiveEpi_iff_surjective π).mp inferInstance
  obtain ⟨E_T, hET, hu⟩ := (fibre_pair_agreement_iff_descent π E).mp
    ((fibre_pair_agreement_iff (π : S → T) E).mpr hinv)
  have hprop (P : (Fin 4 → ℝ) → Prop) : (∀ t : T, P (E_T t)) ↔ ∀ s : S, P (E s) := by
    rw [hsurj.forall]
    simp only [hET]
  exact ⟨E_T, ⟨hET, fun ε => (hprop fun x => ‖x‖ ≤ ε).mpr, hprop (· = 0)⟩,
    fun E' h => hu E' h.1⟩

/-! ## Cardinalities and tolerance -/

/-- Encode two counts and a budget by three initial segments of the same finite set. -/
def twoVerifierCountReading (c₁ c₂ B : ℕ) : FiniteReading where
  size := c₁ + c₂ + B + 1
  left := Finset.univ.filter (fun k : Fin (c₁ + c₂ + B + 1) => k.val < c₁)
  right := Finset.univ.filter (fun k : Fin (c₁ + c₂ + B + 1) => k.val < c₂)
  last := Finset.univ.filter (fun k : Fin (c₁ + c₂ + B + 1) => k.val < B)

private lemma card_filter_lt_fin (N m : ℕ) (hm : m ≤ N) :
    (Finset.univ.filter (fun k : Fin N => k.val < m)).card = m := by
  have heq : (Finset.univ.filter (fun k : Fin N => k.val < m)).image Fin.val = Finset.range m := by
    ext x
    simp only [Finset.mem_image, Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_range]
    constructor
    · rintro ⟨k, hk, rfl⟩; exact hk
    · intro hx; exact ⟨⟨x, lt_of_lt_of_le hx hm⟩, hx, rfl⟩
  calc (Finset.univ.filter (fun k : Fin N => k.val < m)).card
      = ((Finset.univ.filter (fun k : Fin N => k.val < m)).image Fin.val).card :=
          (Finset.card_image_of_injective _ Fin.val_injective).symm
    _ = (Finset.range m).card := congrArg Finset.card heq
    _ = m := Finset.card_range m

/-- The encoded reading is possible precisely within the prescribed budget.
This relates propositions and does not assert a bijection of realizations. -/
theorem two_verifier_count_iff_finiteReading (c₁ c₂ B : ℕ) :
    (c₁ ≤ c₂ + B ∧ c₂ ≤ c₁ + B) ↔ (twoVerifierCountReading c₁ c₂ B).possible := by
  rw [finiteReading_possible_iff_bound]
  unfold FiniteReading.bound twoVerifierCountReading
  dsimp only
  rw [card_filter_lt_fin _ c₁ (by omega),
      card_filter_lt_fin _ c₂ (by omega),
      card_filter_lt_fin _ B (by omega)]

/-- Exactly zero budget forces equality for every possible encoded reading.
At any positive budget even the counts 1 and 0 pass. -/
theorem two_verifier_budget_forces_equality_iff (B : ℕ) :
    (∀ c₁ c₂ : ℕ, (twoVerifierCountReading c₁ c₂ B).possible → c₁ = c₂) ↔ B = 0 := by
  constructor
  · intro h
    by_contra hB
    exact Nat.one_ne_zero (h 1 0 ((two_verifier_count_iff_finiteReading 1 0 B).mp (by omega)))
  · rintro rfl c₁ c₂ h
    rw [← two_verifier_count_iff_finiteReading] at h
    omega

/-! ## Failure of factorization -/

/-- The obstruction needs neither continuity nor surjectivity. -/
theorem no_factor_of_fibre_disagreement {S T Z : Type*} (π : S → T) (f : S → Z)
    (x y : S) (he : π x = π y) (hd : f x ≠ f y) :
    ¬ ∃ g : T → Z, ∀ s : S, g (π s) = f s := by
  rintro ⟨g, hg⟩
  exact hd (by rw [← hg x, ← hg y, he])

/-- A single conflicting pair on a fibre rules out every factorization. -/
theorem two_verifiers_reject_fictional_disagreement
    {S T : LightProfinite.{0}} (π : S ⟶ T) (f : C(S, ℝ))
    (s₁ s₂ : S) (hπ : π s₁ = π s₂) (hdis : f s₁ ≠ f s₂) :
    ¬ ∃ g : T → ℝ, ∀ s : S, g (π s) = f s := by
  exact no_factor_of_fibre_disagreement (π : S → T) f s₁ s₂ hπ hdis

end

end D0.Condensed
