import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Notation
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Data.ZMod.Basic
import Mathlib.Tactic

/-!
# D0-BRANCH-SYMPLECTIC-FORCING-001

Over 𝔽₂ an alternating 2 × 2 form has one free entry a and determinant
−a² = a. Applying this to memory requires a two-dimensional quotient
with a nonzero alternating commutator. The calculation alone specifies
neither an extension nor a physical memory object.
-/

namespace D0.Foundation.BranchSymplecticForcing

open Matrix

/-- Matrix in a chosen basis of the binary plane. -/
def altForm (a : ZMod 2) : Matrix (Fin 2) (Fin 2) (ZMod 2) := !![0, a; a, 0]

theorem altForm_det : ∀ a : ZMod 2, (altForm a).det = a := by decide

theorem nonzero_alt_nondegenerate (a : ZMod 2) (h : a ≠ 0) : (altForm a).det ≠ 0 := by
  rw [altForm_det]; exact h

theorem zero_alt_degenerate : (altForm 0).det = 0 := by decide

theorem branch_symplectic_forcing :
    (altForm 1).det = 1 ∧ (altForm 0).det = 0 ∧ ∀ a : ZMod 2, a ≠ 0 → (altForm a).det ≠ 0 := by
  refine ⟨by decide, by decide, ?_⟩
  intro a h; rw [altForm_det]; exact h

end D0.Foundation.BranchSymplecticForcing
