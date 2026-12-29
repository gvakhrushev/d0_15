import D0.Condensed.LightVerificationSheaf
import D0.Foundation.TheoryTransfer
import Mathlib.Topology.Category.Profinite.CofilteredLimit

/-!
# Reading from evidence on the actual archive

An admissible question must be constant on histories that the second observer
cannot distinguish. Only the image of the data map is needed. A whole menu
has a *single* finite stage under precisely the additional conditions below.
-/

namespace D0.Condensed.Records

open D0.Foundation D0.Foundation.EmpiricalTheoryFactorization
open D0.Foundation.VerifiabilityNecessity D0.Foundation.VerificationCore
open Function

noncomputable section

section Descent

variable {X Y Z : Type*} [TopologicalSpace X] [TopologicalSpace Y]
  [TopologicalSpace Z] [CompactSpace X] [T2Space Y]

/-- Descent on the available data. The set-level equalizer supplies the unique
function. Compactness and separation of the *data* make it continuous. -/
theorem continuous_readout_iff (d : X → Y) (hd : Continuous d) (hs : Surjective d)
    (f : X → Z) (hf : Continuous f) :
    (∀ x x', d x = d x' → f x = f x') ↔ ∃! g : C(Y, Z), ∀ x, g (d x) = f x := by
  constructor
  · intro h
    obtain ⟨g, hg, hu⟩ := two_verifier_equalizer_descent d hs f h
    have hc : Continuous g := by
      apply (hd.isClosedMap.isQuotientMap hd hs).continuous_iff.mpr
      rw [show g ∘ d = f from funext hg]
      exact hf
    exact ⟨⟨g, hc⟩, hg, fun k hk => ContinuousMap.ext (congrFun (hu k hk))⟩
  · rintro ⟨g, hg, _⟩ x x' h
    rw [← hg x, ← hg x', h]

/-- All required answers descend together, with the product topology. -/
theorem continuous_family_iff {I : Type*} (d : X → Y) (hd : Continuous d)
    (hs : Surjective d) (f : X → I → Z) (hf : ∀ i, Continuous fun x => f x i) :
    (∀ x x', d x = d x' → ∀ i, f x i = f x' i) ↔
      ∃! g : C(Y, I → Z), ∀ x, g (d x) = f x := by
  rw [← continuous_readout_iff d hd hs f (continuous_pi hf)]
  exact ⟨fun H x y h => funext (H x y h), fun H x y h => congrFun (H x y h)⟩

/-- The least refinement retaining both the original data and the required
profile. Any other continuous surjection retaining them factors uniquely. -/
theorem minimal_refinement {B : Type*} [TopologicalSpace B]
    (d : X → B) (hd : Continuous d) (f : X → Z) (hf : Continuous f)
    (u : X → Y) (hu : Continuous u) (hs : Surjective u)
    (keeps : ∀ x x', u x = u x' → d x = d x' ∧ f x = f x') :
    ∃! g : C(Y, Set.range fun x => (d x, f x)),
      ∀ x, g (u x) = ⟨(d x, f x), x, rfl⟩ := by
  let a : X → Set.range (fun x => (d x, f x)) := fun x => ⟨_, x, rfl⟩
  apply (continuous_readout_iff u hu hs a ((hd.prodMk hf).subtype_mk _)).mp
  intro x y h
  exact Subtype.ext (Prod.ext (keeps x y h).1 (keeps x y h).2)

end Descent

variable {Z I : Type*}

/-- A decoder on the *specified* archive, with its actual residue projections. -/
def ReadsAt (n : ℕ) (f : D0Continuum → Z) : Prop :=
  ∃ g : ArchivePoints n → Z, ∀ x, g (archiveStageProj n x) = f x

def CommonStage (f : D0Continuum → Z) : Prop := ∃ n, ReadsAt n f

theorem ReadsAt.mono {n m : ℕ} {f : D0Continuum → Z} (hf : ReadsAt n f)
    (hnm : n ≤ m) : ReadsAt m f := by
  induction hnm with
  | refl => exact hf
  | @step k _ ih =>
    obtain ⟨g, hg⟩ := ih
    exact ⟨g ∘ archiveProjection k, fun x => by
      rw [comp_apply, archiveStageProj_compat]; exact hg x⟩

theorem ReadsAt.unique {n : ℕ} {f : D0Continuum → Z} {g k : ArchivePoints n → Z}
    (hg : ∀ x, g (archiveStageProj n x) = f x)
    (hk : ∀ x, k (archiveStageProj n x) = f x) : g = k :=
  two_verifier_cover_uniqueness (archiveStageProj n) (archive_coordinate_surjective n)
    (fun x => (hg x).trans (hk x).symm)

/-- Specialize the cofiltered-limit theorem to the original light diagram.
The existential stage is an archive coordinate, not an arbitrary partition. -/
theorem archive_stage_of_local {f : D0Continuum → Z} (hf : IsLocallyConstant f) :
    CommonStage f := by
  obtain ⟨⟨n⟩, g, e⟩ := Profinite.exists_locallyConstant archiveLightDiagram.cone
    archiveLightDiagram.isLimit (α := Z) ⟨f, hf⟩
  refine ⟨n, fun a => g a, fun x => ?_⟩
  exact (DFunLike.congr_fun e x).symm

theorem archive_stage [TopologicalSpace Z] [DiscreteTopology Z] {f : D0Continuum → Z}
    (hf : Continuous f) : CommonStage f :=
  archive_stage_of_local ((IsLocallyConstant.iff_continuous f).mpr hf)

theorem CommonStage.local_read {f : D0Continuum → Z} (h : CommonStage f) :
    IsLocallyConstant f := by
  obtain ⟨n, g, hg⟩ := h
  rw [← show g ∘ archiveStageProj n = f from funext hg]
  exact (IsLocallyConstant.of_discrete g).comp_continuous (archiveStageProj n).continuous

/-- A fixed finite menu has a common stage and all larger stages work. -/
theorem finite_menu [TopologicalSpace Z] [DiscreteTopology Z]
    (P : D0Continuum → I → Z) (hf : ∀ i, Continuous fun x => P x i) (s : Finset I) :
    ∃ n, ∀ m ≥ n, ReadsAt m (fun x (i : s) => P x i.val) := by
  obtain ⟨n, hn⟩ := archive_stage (f := fun x (i : s) => P x i.val)
    (continuous_pi fun i => hf i.val)
  exact ⟨n, fun _ h => hn.mono h⟩

def SeparatingMenu (P : D0Continuum → I → Z) : Prop :=
  ∃ s : Finset I, ∀ x y, (∀ i ∈ s, P x i = P y i) → P x = P y

open scoped Classical in
def verdict (P : D0Continuum → Z) (p : D0Continuum × D0Continuum) : Bool :=
  decide (P p.1 = P p.2)

@[simp] theorem verdict_true (P : D0Continuum → Z) (x y : D0Continuum) :
    verdict P (x, y) = true ↔ P x = P y := by simp [verdict]

theorem finite_separating {P : D0Continuum → I → Z} (h : (Set.range P).Finite) :
    SeparatingMenu P := by
  classical
  letI := h.fintype
  let D := {p : Set.range P × Set.range P // p.1 ≠ p.2}
  have witness (p : D) : ∃ i, p.val.1.val i ≠ p.val.2.val i := by
    by_contra! hn
    exact p.property (Subtype.ext (funext hn))
  choose i hi using witness
  refine ⟨(Set.finite_range i).toFinset, fun x y he => ?_⟩
  by_contra ne
  let p : D := ⟨(⟨P x, x, rfl⟩, ⟨P y, y, rfl⟩), fun h => ne (congrArg Subtype.val h)⟩
  exact hi p (he (i p) (by simp only [Set.Finite.mem_toFinset]; exact ⟨p, rfl⟩))

theorem SeparatingMenu.common [TopologicalSpace Z] [DiscreteTopology Z]
    {P : D0Continuum → I → Z} (h : SeparatingMenu P)
    (hf : ∀ i, Continuous fun x => P x i) : CommonStage P := by
  obtain ⟨s, hs⟩ := h
  obtain ⟨n, hn⟩ := finite_menu P hf s
  obtain ⟨g, hg⟩ := hn n le_rfl
  obtain ⟨d, hd, _⟩ := two_verifier_equalizer_descent (archiveStageProj n)
    (archive_coordinate_surjective n) P (by
      intro x y e
      apply hs x y
      intro i hi
      have eq := (hg x).symm.trans ((congrArg g e).trans (hg y))
      exact congrFun eq ⟨i, hi⟩)
  exact ⟨n, d, hd⟩

theorem CommonStage.continuous_verdict {P : D0Continuum → Z} (h : CommonStage P) :
    Continuous (verdict P) := by
  classical
  have hp := h.local_read
  have ha := hp.comp_continuous (continuous_fst (Y := D0Continuum))
  have hb := hp.comp_continuous (continuous_snd (X := D0Continuum))
  exact ((ha.prodMk hb).comp (fun p => decide (p.1 = p.2))).continuous

theorem finite_of_verdict {P : D0Continuum → Z} (h : Continuous (verdict P)) :
    (Set.range P).Finite := by
  apply IsLocallyConstant.range_finite
  apply IsLocallyConstant.iff_isOpen_fiber_apply.mpr
  intro x
  have hc : Continuous (fun y => verdict P (y, x)) :=
    h.comp (continuous_id.prodMk continuous_const)
  rw [show P ⁻¹' {P x} = (fun y => verdict P (y, x)) ⁻¹' {true}
    from Set.ext fun y => (verdict_true P y x).symm]
  exact (isOpen_discrete ({true} : Set Bool)).preimage hc

/-- Equivalence of the four uniform memory criteria. Each individual test is
continuous and discrete-valued. There is no finiteness assumption on I or Z. -/
theorem profile_criteria [TopologicalSpace Z] [DiscreteTopology Z]
    (P : D0Continuum → I → Z) (hf : ∀ i, Continuous fun x => P x i) :
    (CommonStage P ↔ (Set.range P).Finite) ∧
    (CommonStage P ↔ SeparatingMenu P) ∧
    (CommonStage P ↔ Continuous (verdict P)) := by
  have h1 : CommonStage P ↔ (Set.range P).Finite :=
    ⟨fun h => h.local_read.range_finite, fun h => (finite_separating h).common hf⟩
  exact ⟨h1, ⟨fun h => finite_separating (h1.mp h), fun h => h.common hf⟩,
    ⟨CommonStage.continuous_verdict, fun h => h1.mpr (finite_of_verdict h)⟩⟩

/-- The index is a whole program and its terminal test, including the empty word. -/
def answers (F : FutureExecution) (prep : D0Continuum → F.State)
    (x : D0Continuum) (i : List F.Action × F.Test) := F.profile (prep x) i.1 i.2

theorem future_criteria (F : FutureExecution) [TopologicalSpace F.Outcome]
    [DiscreteTopology F.Outcome] (prep : D0Continuum → F.State)
    (reads : ∀ w t, Continuous fun x => F.profile (prep x) w t) :
    let P := answers F prep
    (CommonStage P ↔ (Set.range P).Finite) ∧
    (CommonStage P ↔ SeparatingMenu P) ∧
    (CommonStage P ↔ Continuous (verdict P)) :=
  profile_criteria (answers F prep) fun i => reads i.1 i.2

/-- The link to a verified protocol retains its representation hypothesis. -/
theorem verified_answers_iff {F : FutureExecution}
    (E : TheoryVerification F.futureEmpiricalTheory) (prep : D0Continuum → F.State)
    (x y : D0Continuum) :
    representedRecord E (prep x) = representedRecord E (prep y) ↔
      answers F prep x = answers F prep y := by
  rw [representedRecord_eq_iff]
  exact ⟨fun h => funext fun i => congrFun (congrFun h i.1) i.2,
    fun h => funext fun w => funext fun t => congrFun h (w, t)⟩

end
end D0.Condensed.Records
