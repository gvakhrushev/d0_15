import Allot

/-! An information credit backed by a test on the terminal record.
The test need not decide the old name. It may include false positives.
In the equality case all those extras disappear. -/
namespace D0.Independent.Paths
open Finset
open scoped Classical
noncomputable section

variable {H V I : Type} [Fintype H] {b : Exposure H V}

structure Claim (b : Exposure H V) (label : H → I) (credit : I → ℝ) where
  accepts : I → V → ℝ
  nonneg : ∀ i w, 0 ≤ accepts i (b.endAt w)
  valid : ∀ w, 1 ≤ accepts (label w) (b.endAt w)
  volume : ∀ w, ∑ y ∈ names b.endAt, b.m y * accepts (label w) y ≤ credit (label w)

namespace Claim
variable {label : H → I} {credit : I → ℝ} (c : Claim b label credit)

def trueAt (i : I) (w : H) := if label w = i then b.flow.p w else 0

theorem trueSum (i : I) :
    ∑ w, trueAt (b := b) (label := label) i w = b.flow.atName label i := by
  rw [Flow.atName,sum_filter]
  rfl

theorem lower (i : I) (w : H) :
    trueAt (b := b) (label := label) i w ≤ b.flow.p w * c.accepts i (b.endAt w) := by
  unfold trueAt
  split
  next h =>
    rw [← h]
    exact le_mul_of_one_le_right (b.flow.live _).le (c.valid w)
  exact mul_nonneg (b.flow.live _).le (c.nonneg _ _)

theorem charged (w : H) :
    ∑ v, b.flow.p v * c.accepts (label w) (b.endAt v) ≤ credit (label w) :=
  (b.average (c.accepts _)).trans_le (c.volume w)

include c in
theorem covers (w : H) : b.flow.m label w ≤ credit (label w) :=
  ((trueSum (b := b) (label := label) (label w)).symm.trans_le
    (sum_le_sum (fun v _ => c.lower _ v))).trans (c.charged w)

theorem sharp (w : H) (h : credit (label w) = b.flow.m label w) (v : H) :
    c.accepts (label w) (b.endAt v) = if label v = label w then 1 else 0 := by
  have k := c.charged w
  have eq := (sum_eq_sum_iff_of_le (s := univ) (fun x _ => c.lower (label w) x)).mp
    (le_antisymm (sum_le_sum fun x _ => c.lower (label w) x)
      (k.trans_eq (h.trans (trueSum (b := b) (label := label) _).symm))) v (mem_univ v)
  apply mul_left_cancel₀ (b.flow.live v).ne'
  rw [← eq,trueAt]
  split <;> simp

include c in
theorem decides (eq : ∀ w, credit (label w) = b.flow.m label w)
    {v w : H} (same : b.endAt v = b.endAt w) : label v = label w := by
  have t := c.sharp w (eq w) v
  by_contra ne
  rw [same,if_neg ne] at t
  linarith only [t,c.valid w]

end Claim
end
end D0.Independent.Paths
