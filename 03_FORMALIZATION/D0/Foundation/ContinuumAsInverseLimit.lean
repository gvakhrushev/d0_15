import D0.Geometry.ArchiveLightProfinite
import Mathlib.CategoryTheory.CofilteredSystem
import Mathlib.Topology.Connected.TotallyDisconnected

/-!
# D0-CONTINUUM-INVLIM-001

The categorical archive and the compatible sequences agree at every
coordinate and carry the same topology. This is a statement about the
specified tower of records. A continuum of physical fields needs its
own map to the observables.
-/

namespace D0.Foundation

open D0 CategoryTheory CategoryTheory.Limits

noncomputable section

def D0Continuum : LightProfinite := archiveLightProfinite

theorem continuum_is_nonempty_inverse_limit :
    DefinesProfiniteObject archiveProfiniteSystem :=
  archive_tower_defines_profinite_object

/-- Historical name. This result supplies one compatible sequence. -/
theorem continuum_no_actual_infinity :
    Nonempty (InverseLimit archiveProfiniteSystem) :=
  inverseLimit_nonempty archiveProfiniteSystem archivePoints_nonempty

theorem d0Continuum_eq : D0Continuum = archiveLightProfinite := rfl

/-- The old inverse limit with its subspace topology from the product
of finite discrete levels. -/
abbrev ArchiveThreads :=
  {s : ∀ n, ArchivePoints n // ∀ n, archiveProjection n (s (n+1)) = s n}

private abbrev underlyingTower :=
  (archiveFintypeDiagram ⋙ FintypeCat.toProfinite) ⋙ forget Profinite

private lemma map_succ (n : ℕ) (x : ArchivePoints (n+1)) :
    underlyingTower.map (homOfLE (n.le_add_right 1)).op x = archiveProjection n x := by
  change archiveFintypeDiagram.map (homOfLE (n.le_add_right 1)).op x = _
  rw [archiveFintypeDiagram_succ]
  rfl

/-- Compatibility on adjacent levels suffices for all transition maps. -/
private def threadSection (s : ArchiveThreads) : underlyingTower.sections := by
  let t : (Functor.const ℕᵒᵖ).obj Unit ⟶ underlyingTower :=
    NatTrans.ofOpSequence (fun n => ↾fun _ => s.val n) (by
      intro n
      ext
      exact ((map_succ n _).trans (s.property n)).symm)
  refine ⟨fun j => s.val j.unop, ?_⟩
  intro i j f
  exact (ConcreteCategory.congr_hom (t.naturality f) ()).symm

private def threadEquiv : underlyingTower.sections ≃ ArchiveThreads where
  toFun s := ⟨fun n => s.val (Opposite.op n), fun n =>
    (map_succ n _).symm.trans (s.property (homOfLE (n.le_add_right 1)).op)⟩
  invFun := threadSection
  left_inv _ := rfl
  right_inv _ := rfl

def archiveEquiv : D0Continuum ≃ ArchiveThreads :=
  (Types.isLimitEquivSections
    (isLimitOfPreserves (forget Profinite) archiveLightDiagram.isLimit)).trans threadEquiv

theorem archiveEquiv_continuous : Continuous archiveEquiv := by
  apply Continuous.subtype_mk
  apply continuous_pi (A := ArchivePoints)
  intro n
  exact (archiveLightDiagram.cone.π.app (Opposite.op n)).hom.hom.continuous

def archiveHomeomorph : D0Continuum ≃ₜ ArchiveThreads :=
  archiveEquiv_continuous.homeoOfEquivCompactToT2

theorem archive_coordinate (x : D0Continuum) (n : ℕ) :
    (archiveHomeomorph x).val n = archiveLightDiagram.cone.π.app (Opposite.op n) x := rfl

private theorem tower_surj {i j : ℕᵒᵖ} (f : i ⟶ j) :
    Function.Surjective (underlyingTower.map f) := by
  obtain ⟨m⟩ := i
  obtain ⟨n⟩ := j
  have h : n ≤ m := leOfHom f.unop
  induction h with
  | refl =>
    rw [Subsingleton.elim f (𝟙 _), underlyingTower.map_id]
    exact Function.surjective_id
  | @step k _ ih =>
    let a := (homOfLE (k.le_add_right 1)).op
    let b : Opposite.op k ⟶ Opposite.op n := (homOfLE (by assumption)).op
    rw [Subsingleton.elim f (a ≫ b), Functor.map_comp]
    apply Function.Surjective.comp (ih b)
    intro y
    obtain ⟨x, hx⟩ := archive_projection_surjective k y
    exact ⟨x, (map_succ k x).trans hx⟩

/-- No finite observation is lost on passing to complete records. -/
theorem archive_coordinate_surjective (n : ℕ) :
    Function.Surjective (fun x : D0Continuum => (archiveHomeomorph x).val n) := by
  haveI : ∀ j, Nonempty (underlyingTower.obj j) := fun j => archivePoints_nonempty j.unop
  haveI : ∀ j, Finite (underlyingTower.obj j) := fun j =>
    inferInstanceAs (Finite (ArchivePoints j.unop))
  intro y
  obtain ⟨s, hs⟩ := underlyingTower.eval_section_surjective_of_surjective
    (@tower_surj) (Opposite.op n) y
  exact ⟨archiveHomeomorph.symm (threadEquiv s), by
    dsimp only
    rw [archiveHomeomorph.apply_symm_apply]
    exact hs⟩

theorem archive_nontrivial : Nontrivial D0Continuum := by
  haveI : Nontrivial (ArchivePoints 0) := inferInstanceAs (Nontrivial (Fin 16))
  exact (archive_coordinate_surjective 0).nontrivial

end

end D0.Foundation
