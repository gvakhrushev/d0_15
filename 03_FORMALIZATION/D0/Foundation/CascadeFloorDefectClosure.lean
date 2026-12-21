import Mathlib.Tactic
import D0.Foundation.CascadeChain

/-!
# D0-CASCADE-FLOOR-DEFECT-CLOSURE-001 — commutators in a moving frame

On the permutation group of three points a commutator can change under
conjugation. Passing to its conjugacy class gives an invariant reading.
The abelian control has only the trivial commutator. The attachment of
a two-cell to a specific cycle is treated in `CascadeTopologicalShellAttachment`.
-/

namespace D0.Foundation

/-- The defect: the commutator element, the exact measure of the order floor's failure. -/
def commDefect {G : Type*} [Group G] (a b : G) : G := a * b * a⁻¹ * b⁻¹

/-- On an abelian carrier every defect is trivial — nothing to measure; invariance below
holds only vacuously. -/
theorem abelian_defect_trivial {G : Type*} [CommGroup G] (a b : G) : commDefect a b = 1 := by
  simp only [commDefect]
  group
  simp

/-- On the order-repair carrier the defect exists: `S₃` has a nontrivial commutator. -/
theorem defect_exists : ∃ a b : Equiv.Perm (Fin 3), commDefect a b ≠ 1 := by
  decide

/-- **`insufficient` — the element-level defect reading is not circulation data.** On the
order-repair carrier the defect as an ELEMENT does not survive the basepoint move: an
explicit conjugation changes it. -/
theorem element_defect_not_invariant :
    ¬ ∀ g a b : Equiv.Perm (Fin 3), g * commDefect a b * g⁻¹ = commDefect a b := by
  decide

/-- **`control` — the CLOSED (class) reading is invariant, generically.** The conjugacy
class of any element survives every basepoint move: circulation is well-defined exactly as
a closed-loop datum. -/
theorem class_defect_invariant {G : Type*} [Group G] (g x : G) :
    ConjClasses.mk (g * x * g⁻¹) = ConjClasses.mk x := by
  rw [ConjClasses.mk_eq_mk_iff_isConj, isConj_iff]
  exact ⟨g⁻¹, by group⟩

/-- The exact "same requirement" instantiated at the class reading of the defects
themselves: the defect's conjugacy class survives the basepoint move (restricted corollary
of `class_defect_invariant`). -/
theorem class_defect_of_commutator_invariant (g a b : Equiv.Perm (Fin 3)) :
    ConjClasses.mk (g * commDefect a b * g⁻¹) = ConjClasses.mk (commDefect a b) :=
  class_defect_invariant g (commDefect a b)

/-- **The floor, in the registered `CascadeStep` shape**: the obligation (invariance of the
circulation datum under the basepoint move) fails for the element reading on the
order-repair carrier and holds for the closed/class reading. -/
def stepDefectClosure : CascadeStep where
  name := "circulation needs closure (defect floor)"
  ObligationBelow := ∀ g a b : Equiv.Perm (Fin 3), g * commDefect a b * g⁻¹ = commDefect a b
  ObligationAbove := ∀ g x : Equiv.Perm (Fin 3),
    ConjClasses.mk (g * x * g⁻¹) = ConjClasses.mk x
  insufficient := element_defect_not_invariant
  control := fun g x => class_defect_invariant g x

/-- **The third interlock link (order repair → defect floor)**: the very carrier that
repairs order memory (i) carries nontrivial defects, (ii) fails the element-level
invariance obligation, and (iii) satisfies the closed/class reading — the repair creates
the object on which the next obligation is asked, fails its open form, and forces the
closed one. -/
theorem chain_linked_order_to_defect_closure :
    OrderEncoded (Equiv.Perm (Fin 3))
      ∧ (∃ a b : Equiv.Perm (Fin 3), commDefect a b ≠ 1)
      ∧ ¬ (∀ g a b : Equiv.Perm (Fin 3), g * commDefect a b * g⁻¹ = commDefect a b)
      ∧ (∀ g x : Equiv.Perm (Fin 3), ConjClasses.mk (g * x * g⁻¹) = ConjClasses.mk x) :=
  ⟨control_orderEncoded, defect_exists, element_defect_not_invariant,
    fun g x => class_defect_invariant g x⟩

/-- **Non-collapse with the degenerate side**: on the abelian carrier the element obligation
holds — but only because every defect is `1` (invariance without content). The floor's bite
is exactly on the carriers where a defect exists. -/
theorem abelian_invariance_is_vacuous {G : Type*} [CommGroup G] :
    (∀ g a b : G, g * commDefect a b * g⁻¹ = commDefect a b)
      ∧ ∀ a b : G, commDefect a b = 1 :=
  ⟨fun g a b => by simp [abelian_defect_trivial], abelian_defect_trivial⟩

/-- The floor is genuine: obligations below and above do not coincide (`step_discriminates`
applied to the registered step). -/
theorem defect_closure_floor_genuine :
    ¬ (stepDefectClosure.ObligationBelow ↔ stepDefectClosure.ObligationAbove) :=
  step_discriminates stepDefectClosure

end D0.Foundation
