import Mathlib.Tactic
import D0.Foundation.CascadeChain
import D0.Foundation.CascadeFloorOrientationParity
import D0.Foundation.CascadeInterlockScale
import D0.Foundation.CascadeFloorDefectClosure
import D0.Foundation.CascadeFloorShellClosure
import D0.Foundation.CascadeTerminalCount

/-!
# D0-CASCADE-CARRIED-ASSEMBLY-001 — collection of six tests

`carriedFloorsExtended` adds commutator and shell comparisons to the four
tests of `CascadeChain`. The orientation test is separate. The three-point
count concerns the chosen reflection closure. For the later comparison
with a constructed repair scene see `CascadeFullForcingSynthesis`.
-/

namespace D0.Foundation

open D0.Geometry

/-- The extended carried-floor list: the scaffold's four floors plus the two floors added
2026-08-09 (defect-closure, shell-closure), in the scaffold's order with the new floors
inserted at their prose positions (defect after order memory; shell after closure; link 2's
5→6→6→7 adjacency stays owned at the scaffold's own `carriedFloors`, where order-memory and
scale ARE adjacent). -/
def carriedFloorsExtended : List CascadeStep :=
  [stepComparison, stepOneLoop, stepOrderMemory, stepDefectClosure,
   stepShellClosure, stepScaleRatio]

/-- **Every carried floor is genuine** — the obligation below and above never coincide, for
all six floors, by the scaffold's own discriminator. -/
theorem extended_floors_are_genuine :
    ∀ s ∈ carriedFloorsExtended, ¬ (s.ObligationBelow ↔ s.ObligationAbove) :=
  fun s _ => step_discriminates s

/-- **The carried cascade, in one theorem.** Six genuine chain floors + the address-ladder
floor as a separate conjunct; the four links (each at its registered grade); the terminal
count leg. Every conjunct is cited from its minted module; the umbrella stays OPEN. -/
theorem cascade_carried_assembly :
    (∀ s ∈ carriedFloorsExtended, ¬ (s.ObligationBelow ↔ s.ObligationAbove))
      ∧ ((runTwo h₁ (0, 0) ≠ runTwo h₂ (0, 0))
          ∧ ¬ OrderEncoded (Multiplicative (ℤ × ℤ)))
      ∧ (OrderEncoded (Equiv.Perm (Fin 3))
          ∧ OrderEncoded (QuaternionGroup 2)
          ∧ (∀ r : ℝ, carrierRealizedRatio (Equiv.Perm (Fin 3)) r → ¬ NonCaptured r)
          ∧ (∀ r : ℝ, carrierRealizedRatio (QuaternionGroup 2) r → ¬ NonCaptured r))
      ∧ (OrderEncoded (Equiv.Perm (Fin 3))
          ∧ (∃ a b : Equiv.Perm (Fin 3), commDefect a b ≠ 1)
          ∧ ¬ (∀ g a b : Equiv.Perm (Fin 3), g * commDefect a b * g⁻¹ = commDefect a b)
          ∧ (∀ g x : Equiv.Perm (Fin 3),
              ConjClasses.mk (g * x * g⁻¹) = ConjClasses.mk x))
      ∧ ((¬ ∀ T : TorusParameter, ∀ x ∈ ({T.inner, T.core} : Set ℚ),
            shellReflection T x ∈ ({T.inner, T.core} : Set ℚ))
          ∧ (∀ T : TorusParameter, ∀ x ∈ ({T.inner, T.core, T.outer} : Set ℚ),
              shellReflection T x ∈ ({T.inner, T.core, T.outer} : Set ℚ))
          ∧ (∀ x : ℝ, 0 < x → (x = 1 + 1 / x ↔ x = Real.goldenRatio))
          ∧ NonCaptured ((1 + Real.sqrt 5) / 2))
      ∧ (∀ T : TorusParameter,
          ({T.inner, T.core} : Finset ℚ).card = 2
            ∧ (∀ S : Set ℚ, ({T.inner, T.core} : Set ℚ) ⊆ S →
                (∀ x ∈ S, shellReflection T x ∈ S) →
                ({T.inner, T.core, T.outer} : Set ℚ) ⊆ S)
            ∧ ({T.inner, T.core, T.outer} : Finset ℚ).card = 3
            ∧ (∀ x ∈ ({T.inner, T.core, T.outer} : Set ℚ),
                shellReflection T x ∈ ({T.inner, T.core, T.outer} : Set ℚ))
            ∧ Fintype.card TorusShell = 3)
      ∧ ¬ (CascadeFloorOrientationParity.stepOrientationParity.ObligationBelow ↔ CascadeFloorOrientationParity.stepOrientationParity.ObligationAbove) :=
  ⟨extended_floors_are_genuine,
    chain_linked_four_five_to_five_six,
    chain_linked_five_six_to_six_seven,
    chain_linked_order_to_defect_closure,
    chain_linked_closure_to_shell,
    cascade_terminal_count,
    step_discriminates CascadeFloorOrientationParity.stepOrientationParity⟩

end D0.Foundation
