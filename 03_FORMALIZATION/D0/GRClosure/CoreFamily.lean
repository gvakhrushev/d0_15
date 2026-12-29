import Mathlib.Analysis.Normed.Operator.Basic
import Mathlib.Topology.Algebra.Order.LiminfLimsup
import Mathlib.Order.Filter.AtTopBot.Basic
import Mathlib.Tactic.Positivity

/-!
# Parameterized Core Family and Apparatus-Invariance Transport

Generalizes `D0.GRFinish.Family` (which fixes `Fin 42` equations and `Fin 74` probes)
to arbitrary equation and probe index types `EqIdx` and `ProbeIdx`, and formalizes
`FamilyMorphism` transporting `small`, `stationary`, and `Conclusion` across apparatus
families (Phase 5 certificate `vp_core_gr_family_transport.py`).
-/

namespace D0.GRClosure

open Filter Topology

/-- Linearized readout and lift stage at a given refinement depth.
Matches `D0.GRFinish.Stage` field-for-field. -/
structure Stage where
  V : Type
  W : Type
  [nv : NormedAddCommGroup V]
  [mv : NormedSpace ℝ V]
  [nw : NormedAddCommGroup W]
  [mw : NormedSpace ℝ W]
  paid : V →L[ℝ] ℝ
  source : W →L[ℝ] ℝ
  gain : ℝ
  project : V →L[ℝ] W
  lift : W →L[ℝ] V

attribute [instance] Stage.nv Stage.mv Stage.nw Stage.mw

noncomputable def Stage.normalized (s : Stage) : s.V →L[ℝ] ℝ :=
  s.gain⁻¹ • s.paid

noncomputable def Stage.pull (s : Stage) : s.V →L[ℝ] ℝ :=
  s.source.comp s.project

/-- Parameterized family of refining histories, generalizing `D0.GRFinish.Family`
(`EqIdx = Fin 42`, `ProbeIdx = Fin 74`) to arbitrary Einstein–Yang–Mills or multi-field sectors. -/
structure CoreFamily (EqIdx ProbeIdx : Type) where
  Tape : Type
  Field : Type
  Reading : Type
  readingPossible : Reading → Prop
  readingBound : Reading → Prop
  readingEquiv : ∀ q, readingPossible q ↔ readingBound q
  issued : Tape → Prop
  liftCandidate : Tape → Prop
  tends : Tape → Field → Prop
  curved : Field → Prop
  equation : Field → EqIdx → Prop
  extraCopies : Tape → ℕ → ℕ
  question : ∀ t n, Fin (extraCopies t n + 1) → ProbeIdx → Bool → Reading
  stage : Tape → ℕ → Stage

namespace CoreFamily

variable {EqIdx ProbeIdx : Type} (F : CoreFamily EqIdx ProbeIdx)

def solves (x : F.Field) : Prop :=
  ∀ i, F.equation x i

def tests (t : F.Tape) (p : F.Reading → Prop) : Prop :=
  ∀ n c i sign, p (F.question t n c i sign)

theorem capacity (t : F.Tape) :
    F.tests t F.readingPossible ↔ F.tests t F.readingBound := by
  constructor <;> intro h n c i sign
  · exact (F.readingEquiv _).mp (h n c i sign)
  · exact (F.readingEquiv _).mpr (h n c i sign)

/-- Residual weighted by `1 + ‖lift‖` so it cannot be hidden by a growing right-inverse. -/
def small (t : F.Tape) (u : ∀ n, (F.stage t n).V →L[ℝ] ℝ) : Prop :=
  Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) * ‖u n‖) atTop (𝓝 0)

def stationary (t : F.Tape) : Prop :=
  F.small t (fun n => (F.stage t n).normalized)

structure Limits : Prop where
  inhabited : ∃ x, F.curved x ∧ F.solves x
  offShell : ∃ t x, F.tends t x ∧ ¬ F.solves x
  count : ∀ t, F.tests t F.readingBound → F.small t (fun n => (F.stage t n).pull)
  forward : ∀ t x, F.tends t x →
    Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x
  backward : ∀ x, F.solves x →
    ∃ t, F.liftCandidate t ∧ F.tends t x ∧ F.tests t F.readingBound

structure Admission : Prop where
  required : ∀ t, F.issued t → F.tests t F.readingPossible
  allowed : ∀ t, F.liftCandidate t → F.tests t F.readingPossible → F.issued t

structure Work : Prop where
  positive : ∀ t n, 0 < (F.stage t n).gain
  right : ∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project
  residual : ∀ t, F.small t (fun n => (F.stage t n).normalized - (F.stage t n).pull)

theorem transfer (work : F.Work) (t : F.Tape) :
    F.stationary t ↔ F.small t (fun n => (F.stage t n).pull) := by
  have err := work.residual t
  constructor <;> intro h <;> unfold stationary small at * <;>
    refine squeeze_zero (fun n => by positivity) (fun n => ?_)
      (by simpa only [add_zero] using h.add err)
  · rw [← mul_add]
    exact mul_le_mul_of_nonneg_left (norm_le_norm_add_norm_sub _ _) (by positivity)
  · rw [← mul_add]
    exact mul_le_mul_of_nonneg_left (norm_le_norm_add_norm_sub' _ _) (by positivity)

theorem recoverSource (work : F.Work) (t : F.Tape) (h : F.stationary t) :
    Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) := by
  refine squeeze_zero (fun _ => norm_nonneg _) (fun n => ?_) ((F.transfer work t).mp h)
  let s := F.stage t n
  have right : s.pull.comp s.lift = s.source :=
    ContinuousLinearMap.ext fun x => congrArg s.source (work.right t n x)
  calc
    ‖s.source‖ = ‖s.pull.comp s.lift‖ := congrArg norm right.symm
    _ ≤ ‖s.pull‖ * ‖s.lift‖ := s.pull.opNorm_comp_le s.lift
    _ ≤ (1 + ‖s.lift‖) * ‖s.pull‖ := by
      rw [mul_comm]
      exact mul_le_mul_of_nonneg_right (by simp) (norm_nonneg _)

def Conclusion : Prop :=
  (∀ t n, 0 < (F.stage t n).gain) ∧
  (∀ t, F.issued t → F.stationary t) ∧
  (∃ t x, F.tends t x ∧ ¬ F.solves x ∧ ¬ F.stationary t) ∧
  (∃ t x, F.issued t ∧ F.tends t x ∧ F.curved x ∧ F.solves x) ∧
  ∀ x, F.solves x ↔ ∃ t, F.issued t ∧ F.tends t x ∧ F.stationary t

/-- Generalized `sameFamily` closure theorem for arbitrary `(EqIdx, ProbeIdx)`. -/
theorem sameFamily (limits : F.Limits) (admission : F.Admission) (work : F.Work) :
    F.Conclusion := by
  have paid (t : F.Tape) (h : F.issued t) : F.stationary t :=
    (F.transfer work t).mpr (limits.count t ((F.capacity t).mp (admission.required t h)))
  have lift (x : F.Field) (h : F.solves x) : ∃ t, F.issued t ∧ F.tends t x := by
    obtain ⟨t, candidate, tends, count⟩ := limits.backward x h
    exact ⟨t, admission.allowed t candidate ((F.capacity t).mpr count), tends⟩
  refine ⟨work.positive, paid, ?_, ?_, fun x => ⟨?_, ?_⟩⟩
  · obtain ⟨t, x, tends, fails⟩ := limits.offShell
    exact ⟨t, x, tends, fails, fun h => fails (limits.forward t x tends (F.recoverSource work t h))⟩
  · obtain ⟨x, curved, sol⟩ := limits.inhabited
    obtain ⟨t, issued, tends⟩ := lift x sol
    exact ⟨t, x, issued, tends, curved, sol⟩
  · intro sol
    obtain ⟨t, issued, tends⟩ := lift x sol
    exact ⟨t, issued, tends, paid t issued⟩
  · rintro ⟨t, _, tends, stat⟩
    exact limits.forward t x tends (F.recoverSource work t stat)

end CoreFamily

/-- Apparatus-invariance morphism transporting GR closure between two `CoreFamily` instances
with uniform two-sided operator-norm equivalence constant `C ≥ 1`. -/
structure FamilyMorphism {E₁ P₁ E₂ P₂ : Type}
    (F₁ : CoreFamily E₁ P₁) (F₂ : CoreFamily E₂ P₂) where
  mapTape : F₁.Tape → F₂.Tape
  invTape : F₂.Tape → F₁.Tape
  mapField : F₁.Field → F₂.Field
  invField : F₂.Field → F₁.Field
  leftInvTape : Function.LeftInverse invTape mapTape
  rightInvTape : Function.RightInverse invTape mapTape
  leftInvField : Function.LeftInverse invField mapField
  rightInvField : Function.RightInverse invField mapField
  C : ℝ
  hC : 1 ≤ C
  preservesGainPos : ∀ t n, 0 < (F₁.stage t n).gain ↔ 0 < (F₂.stage (mapTape t) n).gain
  preservesIssued : ∀ t, F₁.issued t ↔ F₂.issued (mapTape t)
  preservesTends : ∀ t x, F₁.tends t x ↔ F₂.tends (mapTape t) (mapField x)
  preservesCurved : ∀ x, F₁.curved x ↔ F₂.curved (mapField x)
  preservesSolves : ∀ x, F₁.solves x ↔ F₂.solves (mapField x)
  upperBound : ∀ t n,
    (1 + ‖(F₂.stage (mapTape t) n).lift‖) * ‖(F₂.stage (mapTape t) n).normalized‖ ≤
      C * ((1 + ‖(F₁.stage t n).lift‖) * ‖(F₁.stage t n).normalized‖)
  lowerBound : ∀ t n,
    (1 + ‖(F₁.stage t n).lift‖) * ‖(F₁.stage t n).normalized‖ ≤
      C * ((1 + ‖(F₂.stage (mapTape t) n).lift‖) * ‖(F₂.stage (mapTape t) n).normalized‖)

namespace FamilyMorphism

variable {E₁ P₁ E₂ P₂ : Type}
  {F₁ : CoreFamily E₁ P₁} {F₂ : CoreFamily E₂ P₂}

theorem transportStationary (Φ : FamilyMorphism F₁ F₂) (t : F₁.Tape) :
    F₁.stationary t ↔ F₂.stationary (Φ.mapTape t) := by
  constructor
  · intro h
    unfold CoreFamily.stationary CoreFamily.small at *
    refine squeeze_zero (fun n => by positivity) (fun n => Φ.upperBound t n) ?_
    simpa only [mul_zero] using h.const_mul Φ.C
  · intro h
    unfold CoreFamily.stationary CoreFamily.small at *
    refine squeeze_zero (fun n => by positivity) (fun n => Φ.lowerBound t n) ?_
    simpa only [mul_zero] using h.const_mul Φ.C

/-- Apparatus-invariance theorem: if `F₁` satisfies `Conclusion`, then any isomorphic
apparatus family `F₂` linked by `FamilyMorphism F₁ F₂` satisfies `Conclusion`. -/
theorem transportConclusion (Φ : FamilyMorphism F₁ F₂) (h₁ : F₁.Conclusion) :
    F₂.Conclusion := by
  obtain ⟨hpos, hpaid, hoff, hcurv, hiff⟩ := h₁
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · intro t₂ n
    have ht : Φ.mapTape (Φ.invTape t₂) = t₂ := Φ.rightInvTape t₂
    rw [← ht]
    exact (Φ.preservesGainPos (Φ.invTape t₂) n).mp (hpos (Φ.invTape t₂) n)
  · intro t₂ hiss₂
    have ht : Φ.mapTape (Φ.invTape t₂) = t₂ := Φ.rightInvTape t₂
    rw [← ht] at hiss₂ ⊢
    exact (Φ.transportStationary (Φ.invTape t₂)).mp
      (hpaid (Φ.invTape t₂) ((Φ.preservesIssued (Φ.invTape t₂)).mpr hiss₂))
  · obtain ⟨t₁, x₁, htends, hnsol, hnstat⟩ := hoff
    refine ⟨Φ.mapTape t₁, Φ.mapField x₁,
      (Φ.preservesTends t₁ x₁).mp htends,
      fun hs => hnsol ((Φ.preservesSolves x₁).mpr hs),
      fun hst => hnstat ((Φ.transportStationary t₁).mpr hst)⟩
  · obtain ⟨t₁, x₁, hiss, htends, hcur, hsol⟩ := hcurv
    exact ⟨Φ.mapTape t₁, Φ.mapField x₁,
      (Φ.preservesIssued t₁).mp hiss,
      (Φ.preservesTends t₁ x₁).mp htends,
      (Φ.preservesCurved x₁).mp hcur,
      (Φ.preservesSolves x₁).mp hsol⟩
  · intro x₂
    have hx : Φ.mapField (Φ.invField x₂) = x₂ := Φ.rightInvField x₂
    rw [← hx]
    constructor
    · intro hsol₂
      obtain ⟨t₁, hiss, htends, hstat⟩ := (hiff (Φ.invField x₂)).mp
        ((Φ.preservesSolves (Φ.invField x₂)).mpr hsol₂)
      exact ⟨Φ.mapTape t₁, (Φ.preservesIssued t₁).mp hiss,
        (Φ.preservesTends t₁ (Φ.invField x₂)).mp htends,
        (Φ.transportStationary t₁).mp hstat⟩
    · rintro ⟨t₂, hiss₂, htends₂, hstat₂⟩
      have ht : Φ.mapTape (Φ.invTape t₂) = t₂ := Φ.rightInvTape t₂
      rw [← ht] at hiss₂ htends₂ hstat₂
      have hsol₁ : F₁.solves (Φ.invField x₂) := (hiff (Φ.invField x₂)).mpr
        ⟨Φ.invTape t₂,
          (Φ.preservesIssued (Φ.invTape t₂)).mpr hiss₂,
          (Φ.preservesTends (Φ.invTape t₂) (Φ.invField x₂)).mpr htends₂,
          (Φ.transportStationary (Φ.invTape t₂)).mpr hstat₂⟩
      exact (Φ.preservesSolves (Φ.invField x₂)).mp hsol₁

end FamilyMorphism

end D0.GRClosure
