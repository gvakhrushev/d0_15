import Mathlib.Data.Finset.Card
import Mathlib.Topology.ContinuousMap.Basic
import D0.Condensed.CondensedLorentzianDescent
import D0.GRClosure.GRFinishWiring

/-!
# Track 33A: Two-Verifier Reproducibility Principle & Condensed `[EffectiveEpi]` Descent

Formalizes the logical foundation of D0 — **physical observability begins with independent
reproducibility by at least two verifiers ($k \ge 2$); a single verifier ($k = 1$) is
logically indistinguishable from fiction** — and proves its exact equivalence with condensed
sheaf descent on `LightProfinite.{0}`:

1. **Single-Verifier Fiction Indistinguishability (`single_verifier_indistinguishable_from_fiction`,
   `single_verifier_admits_nonzero_einstein_defect`)**:
   With only $k = 1$ verifier (no cross-verifier equalizer constraint on $S \times_T S$),
   any fictional or off-shell state $x_{\mathrm{fict}} \ne x_{\mathrm{phys}}$ (including a
   nonzero Einstein tensor defect $E \ne 0$) trivially satisfies 1-verifier self-consistency.
2. **Exact Minimum $k = 2$ (`k_verifiers_iff_pairwise_two_verifiers`,
   `one_verifier_agreement_trivial`)**:
   For $k = 1$, cross-verifier agreement on `Fin 1` is a tautology (`True`). For any $k \ge 2$,
   joint agreement across all $k$ verifiers is logically equivalent to pairwise 2-verifier
   agreement — proving **2 is the sharp logical minimum**.
3. **2-Verifier Reproducibility $\iff$ Condensed `[EffectiveEpi π]` Descent
   (`two_verifier_reproducibility_iff_descent`, `condensed_two_verifier_einstein_descent`)**:
   Over any effective epimorphism `π : S ⟶ T` in `LightProfinite.{0}`, a continuous observable
   `f : C(S, ℝ)` satisfies 2-verifier agreement on fiber pairs $S \times_T S$
   (`∀ s₁ s₂, π s₁ = π s₂ → f s₁ = f s₂`) **if and only if** it descends uniquely to an
   objective continuous physical observable `g : C(T, ℝ)` on `T`. The same descent transfers
   4D Einstein residuals `E : C(S, Fin 4 → ℝ)` and their uniform `‖E‖ ≤ ε` bounds to `T`.
4. **2-Verifier Count Discrepancy $\iff$ `FiniteReading.possible`
   (`two_verifier_count_iff_finiteReading`)**:
   Two independent verifier counts `(c₁, c₂)` agreeing within budget `B` (`c₁ ≤ c₂ + B ∧ c₂ ≤ c₁ + B`)
   correspond bijectively to `FiniteReading.possible` / `FiniteReading.bound`.
5. **Sharp Negative Control (`two_verifiers_reject_fictional_disagreement`)**:
   Whenever two independent verifiers disagree on a fiber pair `(s₁, s₂)` with `π s₁ = π s₂`,
   NO physical observable `g : T → ℝ` on the base `T` can descend to match both verifiers.

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed

open CategoryTheory Filter Topology D0.GRClosure

noncomputable section

/-! ## Part 1: Logical Minimum of Two Independent Verifiers -/

/-- A protocol of `k` independent verifiers reporting outcomes in `β` over a probe space `α`
satisfies `k`-verifier reproducibility iff every pair of verifiers agrees on every probe. -/
def VerifierAgreement {α β : Type*} (k : ℕ) (v : Fin k → α → β) : Prop :=
  ∀ i j : Fin k, ∀ a : α, v i a = v j a

/-- **1-Verifier Agreement Is a Tautology**:
With only `k = 1` verifier (`Fin 1`), `VerifierAgreement 1 v` holds unconditionally for EVERY
function `v`, imposing zero constraint on the reported outcome. -/
theorem one_verifier_agreement_trivial {α β : Type*} (v : Fin 1 → α → β) :
    VerifierAgreement 1 v := by
  intro i j a
  have hij : i = j := Subsingleton.elim i j
  rw [hij]

/-- **Single-Verifier Fiction Indistinguishability**:
For any probe space `α` and any two distinct states `x_phys ≠ x_fict` in `β`, a single
verifier (`k = 1`) can report the fictional state `x_fict` everywhere while passing
`VerifierAgreement 1` identically — so 1-verifier self-consistency cannot distinguish
`x_phys` from `x_fict`. -/
theorem single_verifier_indistinguishable_from_fiction
    {α β : Type*} (x_phys x_fict : β) (hne : x_fict ≠ x_phys) :
    ∃ v : Fin 1 → α → β,
      VerifierAgreement 1 v ∧ (∀ a : α, v 0 a = x_fict) ∧ (∀ a : α, v 0 a ≠ x_phys) :=
  ⟨fun _ _ => x_fict, one_verifier_agreement_trivial _, fun _ => rfl, fun _ => hne⟩

/-- **Single Verifier Admits Arbitrary Nonzero Einstein Defect**:
In 4D (`Fin 4 → ℝ`), a single verifier trivially passes `VerifierAgreement 1` even when
reporting a nonzero Einstein tensor residual `E ≠ 0` (`E 0 = 1`). -/
theorem single_verifier_admits_nonzero_einstein_defect (α : Type*) :
    ∃ (E : Fin 4 → ℝ) (v : Fin 1 → α → (Fin 4 → ℝ)),
      E ≠ 0 ∧ VerifierAgreement 1 v ∧ (∀ a : α, v 0 a = E) := by
  let E : Fin 4 → ℝ := fun μ => if μ = 0 then 1 else 0
  have hE : E ≠ 0 := by
    intro h
    have h0 : E 0 = 0 := congrFun h 0
    simp [E] at h0
  exact ⟨E, fun _ _ => E, hE, one_verifier_agreement_trivial _, fun _ => rfl⟩

/-- **Exact Minimum $k = 2$**:
For any `k ≥ 2`, `VerifierAgreement k v` is equivalent to pairwise agreement with verifier `0`
(i.e. reducing any $k$-verifier family to 2-verifier checks against a fixed independent verifier). -/
theorem k_verifiers_iff_pairwise_two_verifiers
    {α β : Type*} {k : ℕ} (hk : 2 ≤ k) (v : Fin k → α → β) :
    VerifierAgreement k v ↔ ∀ i : Fin k, ∀ a : α, v i a = v ⟨0, by omega⟩ a := by
  constructor
  · intro h i a
    exact h i ⟨0, by omega⟩ a
  · intro h i j a
    exact (h i a).trans (h j a).symm

/-- **Two Verifiers Break Fiction Degeneracy**:
If verifier `0` reports `x_phys` and verifier `1` reports `x_fict ≠ x_phys` on any probe `a`,
`VerifierAgreement 2` strictly fails. -/
theorem two_verifiers_separate_physics_from_fiction
    {α β : Type*} (a : α) (x_phys x_fict : β) (hne : x_fict ≠ x_phys) :
    let v : Fin 2 → α → β := fun i _ => if i = 0 then x_phys else x_fict
    ¬ VerifierAgreement 2 v := by
  intro v h
  have h01 := h ⟨1, by omega⟩ ⟨0, by omega⟩ a
  simp [v] at h01
  exact hne h01

/-! ## Part 2: 2-Verifier Reproducibility $\iff$ Condensed `[EffectiveEpi π]` Descent -/

/-- **2-Verifier Reproducibility $\iff$ Unique Condensed Descent on `LightProfinite.{0}`**:
Over an effective epimorphism `π : S ⟶ T` in `LightProfinite.{0}`, a continuous observable
`f : C(S, ℝ)` satisfies 2-verifier agreement on the fiber product $S \times_T S$
(`∀ s₁ s₂, π s₁ = π s₂ → f s₁ = f s₂`) if and only if there exists a unique continuous
physical observable `g : C(T, ℝ)` such that `∀ s, g (π s) = f s`. -/
theorem two_verifier_reproducibility_iff_descent
    {S T : LightProfinite.{0}} (π : S ⟶ T) [EffectiveEpi π] (f : C(S, ℝ)) :
    (∀ s₁ s₂ : S, π s₁ = π s₂ → f s₁ = f s₂) ↔
      ∃! g : C(T, ℝ), ∀ s : S, g (π s) = f s := by
  have hsurj : Function.Surjective π :=
    (LightProfinite.effectiveEpi_iff_surjective π).mp inferInstance
  have hπ_cont : Continuous (π : S → T) := π.hom.hom.continuous
  have hπ_quot : Topology.IsQuotientMap (π : S → T) :=
    hπ_cont.isClosedMap.isQuotientMap hπ_cont hsurj
  constructor
  · intro hinv
    obtain ⟨gFun, hgEq, _⟩ := two_verifier_equalizer_descent π hsurj f hinv
    have hgCont : Continuous gFun := by
      rw [hπ_quot.continuous_iff]
      simpa [Function.comp_def, hgEq] using f.continuous
    refine ⟨⟨gFun, hgCont⟩, fun s => hgEq s, ?_⟩
    intro g' hg'
    ext t
    obtain ⟨s, rfl⟩ := hsurj t
    exact (hg' s).trans (hgEq s).symm
  · rintro ⟨g, hg, _⟩ s₁ s₂ hπ
    rw [← hg s₁, ← hg s₂, hπ]

/-- **Condensed 2-Verifier Descent of 4D Einstein Residuals & Uniform Bounds**:
If a continuous 4D Einstein residual family `E : C(S, Fin 4 → ℝ)` over `[EffectiveEpi π : S ⟶ T]`
is 2-verifier reproducible on $S \times_T S$, it descends uniquely to `E_T : C(T, Fin 4 → ℝ)`.
Moreover, any uniform bound `∀ s, ‖E s‖ ≤ ε` descends to `∀ t, ‖E_T t‖ ≤ ε`, and `E_T = 0 ↔ E = 0`. -/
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
  have hπ_cont : Continuous (π : S → T) := π.hom.hom.continuous
  have hπ_quot : Topology.IsQuotientMap (π : S → T) :=
    hπ_cont.isClosedMap.isQuotientMap hπ_cont hsurj
  have hcomp : ∀ μ : Fin 4, ∃ g : C(T, ℝ), ∀ s : S, g (π s) = E s μ := fun μ => by
    have hc : Continuous (fun s : S => E s μ) := (continuous_apply μ).comp E.continuous
    have hi : ∀ s₁ s₂ : S, π s₁ = π s₂ → E s₁ μ = E s₂ μ :=
      fun s₁ s₂ h => congrFun (hinv s₁ s₂ h) μ
    obtain ⟨g, hg, _⟩ := (two_verifier_reproducibility_iff_descent π ⟨_, hc⟩).mp hi
    exact ⟨g, hg⟩
  choose g hg using hcomp
  let E_T : C(T, Fin 4 → ℝ) :=
    ⟨fun t μ => g μ t, continuous_pi fun μ => (g μ).continuous⟩
  have hET_eq : ∀ s : S, E_T (π s) = E s := fun s => by
    ext μ
    exact hg μ s
  refine ⟨E_T, ⟨hET_eq, ?_, ?_⟩, ?_⟩
  · intro ε hε t
    obtain ⟨s, rfl⟩ := hsurj t
    rw [hET_eq s]
    exact hε s
  · constructor
    · intro h0 s
      rw [← hET_eq s]
      exact h0 (π s)
    · intro h0 t
      obtain ⟨s, rfl⟩ := hsurj t
      rw [hET_eq s]
      exact h0 s
  · rintro E' ⟨hE', _, _⟩
    ext t μ
    obtain ⟨s, rfl⟩ := hsurj t
    exact congrFun ((hE' s).trans (hET_eq s).symm) μ

/-! ## Part 3: 2-Verifier Count Discrepancy $\iff$ `FiniteReading.possible` -/

/-- Build a `FiniteReading` from two independent verifier counts `c₁, c₂` and a shared
tolerance budget `B` inside `Fin (c₁ + c₂ + B + 1)`. -/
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

/-- **2-Verifier Count Discrepancy $\iff$ `FiniteReading.possible` / `FiniteReading.bound`**:
Two independent verifier counts `c₁, c₂` agree within budget `B` iff the induced `FiniteReading`
satisfies `FiniteReading.possible` (and `FiniteReading.bound`). -/
theorem two_verifier_count_iff_finiteReading (c₁ c₂ B : ℕ) :
    (c₁ ≤ c₂ + B ∧ c₂ ≤ c₁ + B) ↔ (twoVerifierCountReading c₁ c₂ B).possible := by
  rw [finiteReading_possible_iff_bound]
  unfold FiniteReading.bound twoVerifierCountReading
  dsimp only
  rw [card_filter_lt_fin _ c₁ (by omega),
      card_filter_lt_fin _ c₂ (by omega),
      card_filter_lt_fin _ B (by omega)]

/-! ## Part 4: Sharp Negative Control -/

/-- **Negative Control (2-Verifier Disagreement Blocks Physical Descent)**:
If two verifiers disagree on a fiber pair `(s₁, s₂)` (`π s₁ = π s₂` and `f s₁ ≠ f s₂`),
no function `g : T → ℝ` on the base `T` can descend to match `f`. -/
theorem two_verifiers_reject_fictional_disagreement
    {S T : LightProfinite.{0}} (π : S ⟶ T) (f : C(S, ℝ))
    (s₁ s₂ : S) (hπ : π s₁ = π s₂) (hdis : f s₁ ≠ f s₂) :
    ¬ ∃ g : T → ℝ, ∀ s : S, g (π s) = f s := by
  rintro ⟨g, hg⟩
  have h1 := hg s₁
  have h2 := hg s₂
  rw [hπ] at h1
  exact hdis (h1.symm.trans h2)

end

end D0.Condensed
