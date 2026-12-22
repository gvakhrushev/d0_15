import Mathlib.Data.ZMod.Basic
import Mathlib.Tactic

/-!
# D0-Q8-ANISOTROPY-SELECT-001. Two forms over the binary field

Only the displayed forms are compared. The connection to the signed
multiplication table is checked by `PointedShell.typed_square`. A physical
requirement that every nonzero direction have nontrivial square would
distinguish them. M1 alone supplies no such requirement in this proof.
-/

namespace D0.Foundation.Q8Anisotropy

/-- Split form `q₊(x,y) = x·y` (Arf 0). -/
def qPlus (v : Fin 2 → ZMod 2) : ZMod 2 := v 0 * v 1
/-- Anisotropic form `q₋(x,y) = x² + x·y + y²` (Arf 1). -/
def qMinus (v : Fin 2 → ZMod 2) : ZMod 2 := v 0 * v 0 + v 0 * v 1 + v 1 * v 1

/-- **`q₋` is anisotropic:** no nonzero vector is isotropic (`q₋ v = 1` for every `v ≠ 0`). -/
theorem qMinus_anisotropic : ∀ v : Fin 2 → ZMod 2, v ≠ 0 → qMinus v = 1 := by decide

/-- **`q₊` is split (isotropic):** some nonzero vector is isotropic (`q₊ v = 0`, e.g. `(1,0)`). -/
theorem qPlus_isotropic : ∃ v : Fin 2 → ZMod 2, v ≠ 0 ∧ qPlus v = 0 := by decide

theorem q8_anisotropy_select :
    (∀ v : Fin 2 → ZMod 2, v ≠ 0 → qMinus v = 1) ∧
    (∃ v : Fin 2 → ZMod 2, v ≠ 0 ∧ qPlus v = 0) :=
  ⟨qMinus_anisotropic, qPlus_isotropic⟩

end D0.Foundation.Q8Anisotropy
