import Bright
import OneReturn

/-! Test an old root response instead of a letter. On a single signed
old name, any flip eats into the probability that the other letter
disagrees with that name. The rate for the common input is used once. -/
namespace D0.Independent
open Filter Topology D0.GRFinish Finset
noncomputable section

variable {F : Family} {d : Record F} {t : F.Tape} {c : Track d t} {n : ℕ}

namespace Track.Address
variable (a : Address c n)

def other (x : a.words.X) :=
  ((a.words.hit x).execute a.order a.words.old (a.words.fresh x)).2

theorem account (x : a.words.X) :
    bit (a.other x != a.words.old) + bit (a.words.current a.order x != a.words.old) =
      bit (a.words.fresh x != a.words.old) := by
  rw [other,Block.current,Hit.route]
  unfold D0GRExecution.pass_pair
  split <;> simp [bit]

def bill (m : a.words.X → ℝ) (g : a.words.X → Bool) :=
  ∑ x, m x * bit (g x != a.words.old)

theorem balance (m : a.words.X → ℝ) :
    a.bill m a.other + a.bill m (a.words.current a.order) = a.bill m a.words.fresh := by
  simp only [bill,← sum_add_distrib,← mul_add,a.account]

theorem safe (m : a.words.X → ℝ) (pos : ∀ x, 0 < m x)
    (same : a.bill m a.other = a.bill m a.words.fresh) : a.answered := by
  have none : a.bill m (a.words.current a.order) = 0 := by
    linarith only [a.balance m,same]
  rw [bill,sum_eq_zero_iff_of_nonneg fun x _ =>
    mul_nonneg (pos x).le (by unfold bit; split <;> norm_num)] at none
  refine (Mark.iff_constant _ _).mpr ⟨a.words.old,fun x => ?_⟩
  simpa [bit,(pos x).ne'] using none x (mem_univ _)

/-- The common input is calibrated on the hidden side by its original
fresh marginal. The old name is conditional on a complete old input and
the new letters are unmarked. No constraint on any other signed input. -/
structure Root where
  E : Type
  [normed : NormedAddCommGroup E]
  [inner : InnerProductSpace ℝ E]
  m : a.words.X → ℝ
  live : ∀ x, 0 < m x
  amp : ℝ
  overlap : amp ≠ 0
  test : Bright.Test E amp (a.bill m a.words.fresh) (a.bill m a.other)

attribute [instance] Root.normed Root.inner

theorem margin (r : a.Root) :
    r.amp^2 * a.bill r.m (a.words.current a.order)^2 ≤
      a.bill r.m a.words.fresh * (1 - a.bill r.m a.words.fresh) *
        (r.test.click - r.amp^2) := by
  have eq : a.bill r.m a.other - a.bill r.m a.words.fresh =
      - a.bill r.m (a.words.current a.order) := by linarith only [a.balance r.m]
  have b := r.test.excess
  rwa [eq,neg_sq] at b

theorem old (r : a.Root) (safe : r.test.click ≤ r.amp^2) : a.answered :=
  a.safe r.m r.live (r.test.marginal r.overlap safe)

end Track.Address

namespace Track.Releases
variable (u : Track.Releases c)

def root := ∃ᶠ k in atTop, ∃ i, ∃ r : (u.address k i).Root, r.test.click ≤ r.amp^2

theorem root_return (h : u.root) : u.returns := by
  refine h.mono ?_
  rintro k ⟨i,r,w⟩
  exact ⟨i,(u.address k i).old r w⟩

theorem on_shell (h : u.root) : F.stationary t := u.stationary (u.root_return h)

theorem excess (z : c.Z) (bad : c.value z ≠ 0) :
    ∀ᶠ k in atTop, ∀ i, ∀ r : (u.address k i).Root, r.amp^2 < r.test.click := by
  refine (u.eventual_failure z bad).mono fun k late i r => lt_of_not_ge ?_
  exact fun w => late i ((u.address k i).old r w)

end Track.Releases
end
end D0.Independent
