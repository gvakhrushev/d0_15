import Windows
import RestoreOld

/-! The two factors in the finite test can vary with the release.
Use the same one-shot rate for the full side record and for the price. -/
namespace D0.Independent.TailTransfer
open Filter Topology
noncomputable section

namespace Blocks
variable {j : ℕ} (b : Blocks j)

theorem observed {v d c r : ℝ} (pos : 0 < r) (large : r ≤ v)
    (rate : 0 ≤ d) (coupled : v ≤ d*(b.mean+1))
    (p : 0 ≤ c) (h : 1 ≤ (j+1:ℝ)*c^2) :
    b.heard ≤ c + d*(4*(j+1:ℝ)+1) / r := by
  by_cases weak : b.heard ≤ c
  · exact weak.trans (le_add_of_nonneg_right (by positivity))
  rw [← sub_le_iff_le_add',le_div_iff₀ pos,mul_comm]
  refine (mul_le_mul_of_nonneg_right (large.trans coupled) (sub_nonneg.mpr (le_of_not_ge weak))).trans ?_
  rw [mul_assoc]
  apply mul_le_mul_of_nonneg_left _ rate
  linarith only [b.count p h,b.unit,p]

end Blocks

variable {S : ℕ → Type} [∀ n, Fintype (S n)] (a : Series S) (v : ℕ → ℝ)

/-- Weight the count of strong signed sites by the same gate threshold
as in the input preparation. A constant multiple is harmless. -/
structure Loading where
  half : ℕ → ℕ
  c : ℕ → ℝ
  rate : ℕ → ℝ
  pos : ∀ k, 0 ≤ v k
  live : ∀ k, 0 ≤ c k
  cost : ∀ k, 0 ≤ rate k
  width : ∀ k, 1 ≤ ((half k:ℝ)+1)*(c k)^2
  small : Summable c
  short : Summable (fun k => rate k * (4*((half k:ℝ)+1)+1))
  blocks : ∀ k, S k → Blocks (half k)
  fits : ∀ k x, (a k).amount x ≤ (blocks k x).heard
  charge : ∀ k x, v k ≤ rate k * ((blocks k x).mean+1)

namespace Loading
variable {a v} (d : Loading a v)

omit [∀ n, Fintype (S n)] in
include d in
theorem criterion : Budget a v := by
  refine ⟨d.pos,fun r hr => ⟨_,d.small.add (d.short.div_const r),?_,?_⟩⟩
  · intro k
    have c := d.live k
    have e := d.cost k
    positivity
  intro k h x
  exact (d.fits k x).trans ((d.blocks k x).observed hr h (d.cost k)
    (d.charge k x) (d.live k) (d.width k))

end Loading
end
end D0.Independent.TailTransfer
