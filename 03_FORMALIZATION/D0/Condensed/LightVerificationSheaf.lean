import Mathlib.Condensed.Light.Basic
import Mathlib.Condensed.Light.Explicit
import Mathlib.Condensed.Light.TopComparison
import D0.Foundation.ContinuumAsInverseLimit

/-!
# D0.Condensed.LightVerificationSheaf

Genuine `Mathlib.Condensed.Light` formalization of D0's finite-stage verification support:

1. `d0ArchiveLightCondSet : LightCondSet.{0}` — packages `D0Continuum = archiveLightProfinite`
   as a genuine light condensed set (a sheaf on `LightProfinite` for the coherent Grothendieck
   topology, satisfying finite-product preservation and the equalizer descent condition).
2. `binaryRecordLightProfinite : LightProfinite.{0}` and `binaryRecordLightCondSet : LightCondSet.{0}` —
   the binary record tower `S_n = (Fin n → Bool)` and its inverse limit `{A, B}^ℕ` as a
   genuine `LightProfinite` object and `LightCondSet`.
3. `FiniteStageObservable` — observables factoring through a finite stage `ArchivePoints N`
   via the continuous stage projection `archiveStageProj N`, proved continuous, closed under
   arbitrary `k`-step stage refinement (`refineBy_eval`), and functorial under pullback along
   continuous maps from any `LightProfinite` test object (`pullback_continuous`).
4. `lightProfinite_effectiveEpi_two_verifier_descent` — bridges D0's two-verifier principle
   directly to Mathlib's `EffectiveEpi` in `LightProfinite`: for any effective epimorphism
   `p : X ⟶ B` in `LightProfinite.{0}`, any readout on `X` invariant on fiber pairs descends
   uniquely to `B`.

Zero `sorry`, zero custom axioms.
-/

namespace D0.Condensed

open CategoryTheory CategoryTheory.Limits D0 D0.Foundation

noncomputable section

/-- The D0 archive continuum `D0Continuum` viewed as a `TopCat.{0}` object. -/
def d0ArchiveTop : TopCat.{0} := TopCat.of D0Continuum

/-- The genuine Mathlib `LightCondSet` represented by `D0Continuum`. -/
def d0ArchiveLightCondSet : LightCondSet.{0} :=
  TopCat.toLightCondSet d0ArchiveTop

/-- `d0ArchiveLightCondSet` satisfies the explicit sheaf condition on `LightProfinite`:
it preserves finite products and satisfies `EqualizerCondition` for all effective epimorphisms
(continuous surjections of light profinite test objects). -/
theorem d0ArchiveLightCondSet_isSheaf :
    Presheaf.IsSheaf (coherentTopology LightProfinite.{0}) d0ArchiveLightCondSet.obj :=
  d0ArchiveLightCondSet.property

/-- Binary finite-stage record space of length `n`: words in `{false, true}^n`. -/
abbrev BinaryStage (n : ℕ) : Type := Fin n → Bool

/-- Truncation projection forgetting the last bit of a length-`(n + 1)` binary record. -/
def binaryTruncate (n : ℕ) (w : BinaryStage (n + 1)) : BinaryStage n :=
  fun i => w i.castSucc

/-- Every finite binary record of length `n` extends to at least one record of length `n + 1`
(surjectivity of the bonding maps). -/
theorem binaryTruncate_surjective (n : ℕ) : Function.Surjective (binaryTruncate n) := by
  intro w
  refine ⟨Fin.snoc w false, ?_⟩
  funext i
  simp [binaryTruncate, Fin.snoc_castSucc]

/-- The binary record tower `{A, B}^n` as a sequential diagram `ℕᵒᵖ ⥤ FintypeCat`. -/
def binaryFintypeDiagram : ℕᵒᵖ ⥤ FintypeCat :=
  Functor.ofOpSequence (X := fun n => FintypeCat.of (BinaryStage n))
    (fun n => FintypeCat.homMk (binaryTruncate n))

/-- The binary Cantor record space `{A, B}^ℕ` as a `LightDiagram`. -/
def binaryLightDiagram : LightDiagram where
  diagram := binaryFintypeDiagram
  cone := limit.cone (binaryFintypeDiagram ⋙ FintypeCat.toProfinite)
  isLimit := limit.isLimit (binaryFintypeDiagram ⋙ FintypeCat.toProfinite)

/-- The binary Cantor record space `{A, B}^ℕ` as a genuine Mathlib `LightProfinite`. -/
def binaryRecordLightProfinite : LightProfinite.{0} :=
  lightDiagramToLightProfinite.obj binaryLightDiagram

/-- The binary Cantor record space packaged as a genuine Mathlib `LightCondSet`. -/
def binaryRecordLightCondSet : LightCondSet.{0} :=
  TopCat.toLightCondSet (TopCat.of binaryRecordLightProfinite)

/-- `binaryRecordLightCondSet` satisfies the coherent Grothendieck sheaf condition. -/
theorem binaryRecordLightCondSet_isSheaf :
    Presheaf.IsSheaf (coherentTopology LightProfinite.{0}) binaryRecordLightCondSet.obj :=
  binaryRecordLightCondSet.property

/-- Continuous projection from `D0Continuum` onto the `n`-th finite archive stage
`ArchivePoints n` (with discrete topology). -/
def archiveStageProj (n : ℕ) : C(D0Continuum, ArchivePoints n) where
  toFun x := (archiveHomeomorph x).val n
  continuous_toFun := by
    have h1 : Continuous (fun s : ArchiveThreads => s.val n) :=
      (continuous_apply n).comp continuous_subtype_val
    exact h1.comp archiveHomeomorph.continuous

/-- Stage projections are strictly compatible with the archive bonding maps:
projecting from `n + 1` to `n` reproduces `archiveStageProj n`. -/
theorem archiveStageProj_compat (n : ℕ) (x : D0Continuum) :
    archiveProjection n (archiveStageProj (n + 1) x) = archiveStageProj n x :=
  (archiveHomeomorph x).property n

/-- A finite-stage admissible observable on `D0Continuum`: a readout into `α` that
factors through a single finite archive stage `N`. -/
structure FiniteStageObservable (α : Type*) where
  stage : ℕ
  readout : ArchivePoints stage → α

namespace FiniteStageObservable

/-- Evaluation of a finite-stage observable on a thread in `D0Continuum`. -/
def eval {α : Type*} (obs : FiniteStageObservable α) (x : D0Continuum) : α :=
  obs.readout (archiveStageProj obs.stage x)

/-- Every finite-stage observable is automatically continuous into any discrete readout
space `α`, hence defines a valid morphism of topological spaces (and a section in `LightCondSet`). -/
theorem continuous_eval {α : Type*} [TopologicalSpace α] [DiscreteTopology α]
    (obs : FiniteStageObservable α) : Continuous obs.eval :=
  continuous_of_discreteTopology.comp (archiveStageProj obs.stage).continuous

/-- Functoriality on `LightProfinite` test objects: pulling back any finite-stage observable
along a continuous test map `g : C(T, D0Continuum)` yields a continuous readout on `T`. -/
theorem pullback_continuous {T : LightProfinite.{0}} {α : Type*}
    [TopologicalSpace α] [DiscreteTopology α]
    (obs : FiniteStageObservable α) (g : C(T, D0Continuum)) :
    Continuous (fun t : T => obs.eval (g t)) :=
  obs.continuous_eval.comp g.continuous

/-- Refinement of a stage-`N` observable to stage `N + 1` via `archiveProjection N`. -/
def refine {α : Type*} (obs : FiniteStageObservable α) : FiniteStageObservable α where
  stage := obs.stage + 1
  readout y := obs.readout (archiveProjection obs.stage y)

/-- Projection compatibility: refining an admissible observable from stage `N` to `N + 1`
preserves its readout on every thread in `D0Continuum`. -/
theorem refine_eval {α : Type*} (obs : FiniteStageObservable α) (x : D0Continuum) :
    obs.refine.eval x = obs.eval x :=
  congrArg obs.readout (archiveStageProj_compat obs.stage x)

/-- Iterated `k`-step stage refinement from `N` to `N + k`. -/
def refineBy {α : Type*} (obs : FiniteStageObservable α) : ℕ → FiniteStageObservable α
  | 0 => obs
  | k + 1 => (obs.refineBy k).refine

/-- Multi-step projection compatibility: refining by any `k : ℕ` steps preserves evaluation
identically on every thread in `D0Continuum`. -/
theorem refineBy_eval {α : Type*} (obs : FiniteStageObservable α) (k : ℕ) (x : D0Continuum) :
    (obs.refineBy k).eval x = obs.eval x := by
  induction k with
  | zero => rfl
  | succ k ih =>
    simpa [refineBy, refine_eval] using ih

end FiniteStageObservable

/-- Two-verifier uniqueness along any surjective cover `p : X → B`:
if two verifiers' readout maps `g₁, g₂ : B → α` agree on every lifted record in `X`,
they are identically equal on `B`. -/
theorem two_verifier_cover_uniqueness {X B α : Type*} (p : X → B) (hp : Function.Surjective p)
    {g₁ g₂ : B → α} (h : ∀ x : X, g₁ (p x) = g₂ (p x)) : g₁ = g₂ := by
  funext b
  obtain ⟨x, rfl⟩ := hp b
  exact h x

/-- Two-verifier equalizer descent (the set-theoretic core of the `LightCondensed`
`EqualizerCondition`): any readout `f : X → α` on a surjective cover `p : X → B`
that is invariant across every overlapping pair `(x₁, x₂)` with `p x₁ = p x₂`
descends uniquely to a readout `g : B → α` with `g ∘ p = f`. -/
theorem two_verifier_equalizer_descent {X B α : Type*} (p : X → B) (hp : Function.Surjective p)
    (f : X → α) (hcompat : ∀ x₁ x₂ : X, p x₁ = p x₂ → f x₁ = f x₂) :
    ∃! g : B → α, ∀ x : X, g (p x) = f x := by
  refine ⟨fun b => f (Classical.choose (hp b)), ?_, ?_⟩
  · intro x
    exact hcompat _ _ (Classical.choose_spec (hp (p x)))
  · intro g hg
    exact two_verifier_cover_uniqueness p hp (fun x => (hg x).trans
      (hcompat _ _ (Classical.choose_spec (hp (p x)))).symm)

/-- Direct bridge to Mathlib's `LightProfinite` Grothendieck site:
for any effective epimorphism `p : X ⟶ B` in `LightProfinite.{0}` (equivalently, any
continuous surjection of sequential profinite spaces), any verification readout on `X`
that agrees across all fiber pairs `(x₁, x₂)` with `p x₁ = p x₂` descends uniquely to `B`. -/
theorem lightProfinite_effectiveEpi_two_verifier_descent
    {X B : LightProfinite.{0}} (p : X ⟶ B) [EffectiveEpi p] {α : Type*}
    (f : X → α) (hcompat : ∀ x₁ x₂ : X, p x₁ = p x₂ → f x₁ = f x₂) :
    ∃! g : B → α, ∀ x : X, g (p x) = f x := by
  have hp : Function.Surjective p := (LightProfinite.effectiveEpi_iff_surjective p).mp inferInstance
  exact two_verifier_equalizer_descent p hp f hcompat

end

end D0.Condensed
