import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.Tactic.Linarith

/-! A receiver with no false negative on the old coarse input. The
two sectors may even use different instruments if the missing bit is
dephased. Both the success and failure ports are kept at full power. -/
namespace D0.Independent
open scoped RealInnerProductSpace
noncomputable section

namespace Bright
variable {E : Type} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

theorem sector (a b : E) (s v p : ℝ) (power : ‖a‖ ^ 2 = p) (mix : ⟪a,b⟫ = s*v) :
    (s*v)^2 ≤ p * ‖b‖^2 := by
  rw [← power,← mix,← mul_pow,← sq_abs ⟪a,b⟫]
  exact pow_le_pow_left₀ (abs_nonneg _) (abs_real_inner_le_norm a b) _

/-- A is the full old preparation. B is a single old name. Splitting the
output into the click a,b and the rest e,f must preserve both sector
inner products. In complex spaces take the underlying real inner product. -/
structure Test (E : Type) [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    (s p v : ℝ) where
  a : Bool → E
  b : Bool → E
  e : Bool → E
  f : Bool → E
  first : ‖a true‖^2 + ‖e true‖^2 = p
  second : ‖a false‖^2 + ‖e false‖^2 = 1-p
  firstCross : ⟪a true,b true⟫ + ⟪e true,f true⟫ = s*v
  secondCross : ⟪a false,b false⟫ + ⟪e false,f false⟫ = s*(1-v)
  sure : ‖a true‖^2 + ‖a false‖^2 = 1

namespace Test
variable {s p v : ℝ} (z : Test E s p v)

def click := ‖z.b true‖^2 + ‖z.b false‖^2

theorem none : ∀ i, z.e i = 0 := by
  have w : ‖z.e true‖^2 + ‖z.e false‖^2 = 0 := by
    linarith only [z.sure,z.first,z.second]
  rw [add_eq_zero_iff_of_nonneg (sq_nonneg _) (sq_nonneg _)] at w
  simpa using And.symm w

theorem excess :
    s^2 * (v-p)^2 ≤ p * (1-p) * (z.click - s^2) := by
  have t := z.first
  have u := z.second
  have g := z.firstCross
  have h := z.secondCross
  simp [z.none] at t u g h
  have f := sector _ _ _ _ _ t g
  have k := sector _ _ _ _ _ u h
  have pos : 0 ≤ p := t ▸ sq_nonneg _
  have sub : 0 ≤ 1-p := u ▸ sq_nonneg _
  unfold click
  linarith only [mul_le_mul_of_nonneg_left f sub,mul_le_mul_of_nonneg_left k pos]

theorem marginal (live : s ≠ 0) (old : z.click ≤ s^2) : v = p := by
  have pos : 0 ≤ p := z.first ▸ add_nonneg (sq_nonneg _) (sq_nonneg _)
  have sub : 0 ≤ 1-p := z.second ▸ add_nonneg (sq_nonneg _) (sq_nonneg _)
  have eq := z.excess.trans (mul_nonpos_of_nonneg_of_nonpos
    (mul_nonneg pos sub) (sub_nonpos.mpr old))
  exact sub_eq_zero.mp (sq_eq_zero_iff.mp
    (le_antisymm (nonpos_of_mul_nonpos_right eq (sq_pos_of_ne_zero live)) (sq_nonneg _)))

end Test
end Bright
end
end D0.Independent
