import Interfere

/-!
Construct the auxiliary law using only the paid magnitudes and the
measured terminal masses. Its existence does not assert that the
hidden paths were measured, or that their squares are probabilities.
-/
namespace D0.Independent.Paths
open Finset
open scoped Classical
noncomputable section
variable {H V : Type} [Fintype H]

structure Exposure (H V : Type) [Fintype H] where
  endAt : H → V
  r : H → ℝ
  m : V → ℝ
  live : ∀ w, 0 < r w
  seen : ∀ w, 0 < m (endAt w)
  total : ∑ v ∈ names endAt, m v = 1

namespace Exposure
variable (b : Exposure H V)

def radius (y : V) := ∑ w with b.endAt w = y, b.r w
def share (w : H) := b.m (b.endAt w) * b.r w / b.radius (b.endAt w)

theorem pos (w : H) : 0 < b.radius (b.endAt w) :=
  (b.live w).trans_le (single_le_sum (fun v _ => (b.live v).le)
    (mem_filter.mpr ⟨mem_univ _,rfl⟩))

theorem group (y : V) (hy : y ∈ names b.endAt) :
    ∑ w with b.endAt w = y, b.share w = b.m y := by
  have e (w) (hw : w ∈ univ.filter fun i => b.endAt i = y) :
      b.share w = b.m y * b.r w / b.radius y := by
    rw [share,(mem_filter.mp hw).2]
  rw [sum_congr rfl e,← sum_div,← mul_sum]
  obtain ⟨w,_,rfl⟩ := mem_image.mp hy
  exact mul_div_cancel_right₀ _ (b.pos w).ne'

def flow : Flow H where
  p := b.share
  live w := div_pos (mul_pos (b.seen w) (b.live w)) (b.pos w)
  total := by
    rw [← sum_fiberwise_of_maps_to (fun w _ => used b.endAt w) b.share]
    exact (sum_congr rfl b.group).trans b.total

theorem mass (w : H) : b.flow.m b.endAt w = b.m (b.endAt w) :=
  b.group _ (used _ _)

theorem average (f : V → ℝ) :
    ∑ w, b.flow.p w * f (b.endAt w) = ∑ y ∈ names b.endAt, b.m y * f y := by
  rw [← sum_fiberwise_of_maps_to (fun w _ => used b.endAt w)
    (fun w => b.flow.p w * f (b.endAt w))]
  refine sum_congr rfl fun y hy => ?_
  rw [← b.group y hy,sum_mul]
  refine sum_congr rfl fun w hw => ?_
  change b.share w * f _ = _
  rw [(mem_filter.mp hw).2]

def enough := ∀ w, b.m (b.endAt w) ≤ b.radius (b.endAt w)^2

theorem receiver (ok : b.enough) (w : H) :
    1 * b.flow.p w * b.flow.p w ≤ b.flow.m b.endAt w * (b.r w ^ 2) := by
  rw [one_mul,b.mass]
  change b.share w * b.share w ≤ _
  have y := b.pos w
  have a := b.live w
  have d := b.seen w
  rw [share,← pow_two,div_pow,mul_pow,div_le_iff₀ (by positivity)]
  have e := mul_le_mul_of_nonneg_left (ok w)
    (show 0 ≤ b.m (b.endAt w)*b.r w^2 by positivity)
  linarith only [e]

variable {X : Type} [NormedAddCommGroup X]

theorem triangle (z : H → X) (cap : ∀ w, ‖z w‖ ≤ b.r w)
    (actual : ∀ y ∈ names b.endAt,
      ‖∑ w with b.endAt w = y, z w‖^2 = b.m y) : b.enough := by
  intro w
  rw [← actual _ (used b.endAt w)]
  exact pow_le_pow_left₀ (norm_nonneg _) ((norm_sum_le _ _).trans
    (sum_le_sum (fun i _ => cap i))) _

variable {E B : Type} (h : History b.flow V E B)

theorem allowance (ok : b.enough) (target : h.last = b.endAt)
    (paid : ∀ w, h.raw w = b.r w ^ 2) : h.allowed 1 := by
  intro w
  rw [target,paid]
  exact b.receiver ok w

end Exposure
end
end D0.Independent.Paths
