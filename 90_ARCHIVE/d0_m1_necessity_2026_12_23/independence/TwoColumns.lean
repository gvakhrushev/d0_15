import BornBit

/-! Any joint apparatus retaining its failures on the two columns.
The complex case uses the real inner product on the same space.
Neither the affirmative nor the negative outcome has to be simple. -/
namespace D0.Independent.Echo.Born
open scoped RealInnerProductSpace
noncomputable section

structure Display where
  H : Type
  [hn : NormedAddCommGroup H]
  [hi : InnerProductSpace ℝ H]
  yes : Bool → H
  no : Bool → H
  size : ∀ a, ‖yes a‖^2+‖no a‖^2=1
  orth : ⟪yes false,yes true⟫+⟪no false,no true⟫=0

attribute [instance] Display.hn Display.hi

namespace Display
variable (o : Display)

theorem cs (x y : o.H) : ⟪x,y⟫^2 ≤ ‖x‖^2*‖y‖^2 := by
  rw [← mul_pow,← sq_abs ⟪x,y⟫]
  exact pow_le_pow_left₀ (abs_nonneg _) (abs_real_inner_le_norm x y) _

def effect : Effect where
  a := ‖o.yes false‖^2
  b := ‖o.yes true‖^2
  k := ⟪o.yes false,o.yes true⟫
  a0 := sq_nonneg _
  a1 := by linarith only [o.size false,sq_nonneg ‖o.no false‖]
  b0 := sq_nonneg _
  b1 := by linarith only [o.size true,sq_nonneg ‖o.no true‖]
  hit := o.cs _ _
  miss := by
    rw [show 1-‖o.yes false‖^2 = ‖o.no false‖^2 by linarith only [o.size false],
        show 1-‖o.yes true‖^2 = ‖o.no true‖^2 by linarith only [o.size true],
        eq_neg_of_add_eq_zero_left o.orth,neg_sq]
    exact o.cs _ _

theorem same (c d : ℝ) :
    ‖c • o.yes false + d • o.yes true‖^2 = o.effect.rate c d := by
  simp only [Effect.rate,effect,norm_add_sq_real,norm_smul,real_inner_smul_left,
    real_inner_smul_right,Real.norm_eq_abs,mul_pow,sq_abs]
  ring

end Display
end
end D0.Independent.Echo.Born
