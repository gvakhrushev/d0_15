import CreditFlow
import PointerFlow

/-!
Terminal events are enough to back the two credits of each step.
The entries are the *actual cells*, one per pair of labels. Multiple
paths through intermediate cells can interfere. The final sum is taken
before squaring its norm.
-/
namespace D0.Independent.Paths
open Finset
open scoped Classical
noncomputable section
variable {H V E B X : Type} [Fintype H]

/-- No information bound on an unobserved conditional path is
required to construct a Paid step. -/
def Step.charge (b : Exposure H V) (c : Step H V E B)
    (r : E → ℝ) (s u : V → ℝ) (live : ∀ w, 0 < r (c.edge w))
    (count : ∑ e ∈ names c.edge, r e ≤ 1)
    (first : Claim b c.input s) (last : Claim b c.output u) :
    Paid b.flow V E B where
  toStep := c
  r := r
  s := s
  u := u
  gross := live
  code := count
  start := first.covers
  finish := last.covers

namespace Exposure
variable (b : Exposure H V) (h : History b.flow V E B)

structure Cells where
  target : h.last = b.endAt
  paid : ∀ w, h.raw w = b.r w ^ 2
  claims : ∀ i < h.length, Claim b (h.atStep i).input (h.atStep i).s
  unique : ∀ i < h.length, ∀ v w,
    (h.atStep i).input v = (h.atStep i).input w →
    (h.atStep i).output v = (h.atStep i).output w →
    (h.atStep i).edge v = (h.atStep i).edge w

namespace Cells
variable {b h} (c : b.Cells h)
include c

theorem recover (ok : h.allowed 1) (i : ℕ) (hi : i ≤ h.length) {v w : H}
    (eq : b.endAt v = b.endAt w) :
    (h.atStep i).input v = (h.atStep i).input w := by
  rcases hi.eq_or_lt with e|e
  · subst i
    change h.last v = h.last w
    rwa [c.target]
  exact (c.claims i e).decides (h.pair ok i e).first eq

theorem allBefore (ok : h.allowed 1) (i : ℕ) (hi : i ≤ h.length) {v w : H}
    (eq : b.endAt v = b.endAt w) :
    (h.atStep i).past v = (h.atStep i).past w := by
  induction i with
  | zero => exact (h.openAt _ _).mpr (c.recover ok 0 hi eq)
  | succ i ih =>
    have k : i < h.length := hi
    have z := c.recover ok (i+1) hi eq
    rw [h.next i k] at z
    exact (h.extend i k _ _).mpr
      (Prod.ext (ih k.le) (c.unique i k _ _ (c.recover ok i k.le eq) z))

variable [NormedAddCommGroup X]
theorem issue (a : H → X) (cap : ∀ w, ‖a w‖ ≤ b.r w)
    (read : ∀ y ∈ names b.endAt, ‖∑ w with b.endAt w = y, a w‖^2 = b.m y) :
    h.issued 1 := by
  have q := b.allowance h (b.triangle a cap read) c.target c.paid
  refine h.separated q (fun _ _ e => h.complete (c.allBefore q _ le_rfl ?_))
  rwa [c.target] at e

theorem clock (a : H → X) (cap : ∀ w, ‖a w‖ ≤ b.r w)
    (read : ∀ y ∈ names b.endAt, ‖∑ w with b.endAt w = y, a w‖^2 = b.m y)
    (i : ℕ) (hi : i < h.length) :
    (∀ v w, (h.atStep i).output v = (h.atStep i).output w →
      (h.atStep i).input v = (h.atStep i).input w) ∧
    ∀ w, (h.atStep i).power w = b.flow.m (h.atStep i).output w / b.flow.m (h.atStep i).input w := by
  have t := h.closed (c.issue a cap read) i hi
  exact ⟨fun _ _ e => ((h.atStep i).determined t e).2,(h.atStep i).actual t⟩

end Cells
end Exposure
end
end D0.Independent.Paths
