import GoldenFlow
import Schedule

/-! An occupied work list may be fully rearranged at each step.
Neither its permutation nor the price of a single entry is an input to
the rigidity argument. The signed determinant uses one representative
per contact and detector. -/
namespace D0.Independent.Paths
noncomputable section
open scoped Classical
open Finset
variable {H V E B : Type} [Fintype H] {f : Flow H}

theorem Paid.width (c : Paid f V E B) (k : c.Calibrated)
    (size : (names c.output).card ≤ (names c.input).card) (w : H) :
    c.power w = 1 := by
  have rev : Set.InjOn c.target ↑(names c.edge) := by
    intro x hx y hy e
    obtain ⟨v,_,rfl⟩ := mem_image.mp hx
    obtain ⟨u,_,rfl⟩ := mem_image.mp hy
    exact (c.determined k (v := v) (w := u) e).1
  have s : ((names c.edge).image c.target).card ≤ ((names c.edge).image c.source).card := by
    simp only [names,image_image]
    exact size
  rw [card_image_of_injOn rev] at s
  have t := card_image_iff.mp (le_antisymm card_image_le s)
  apply c.motion k w
  intro v hv
  exact congrArg c.target (t (used _ v) (used _ w) hv)

structure Contact where
  H : Type
  [finite : Fintype H]
  V : Type
  E : Type
  B : Type
  f : Flow H
  h : History f V E B
  seen : h.issued 1
  tick : ℕ
  openAt : tick < h.length
  work : (names (h.atStep tick).output).card ≤ (names (h.atStep tick).input).card
  w : H

attribute [instance] Contact.finite

namespace Contact
variable (t : Contact)

def power := (t.h.atStep t.tick).power t.w

theorem one : t.power = 1 :=
  (t.h.atStep t.tick).width (t.h.closed t.seen t.tick t.openAt) t.work t.w

end Contact

structure Expense where
  common : ℝ
  S : Type
  [occupied : Fintype S]
  atWork : S → Contact

attribute [instance] Expense.occupied

namespace Expense
variable (a b : Expense)

def amount (j : ℝ → ℝ) := a.common + ∑ w, j (a.atWork w).power

theorem total (j : ℝ → ℝ) :
    a.amount j = a.common + Fintype.card a.S * j 1 := by
  simp [amount,Contact.one]

open D0.Independent.Charge

theorem change {X A : Type} [Fintype A] (j : ℝ → ℝ) (live : 0 < j 1)
    (i : A) (s t : Finset X) (k : ℕ)
    (count : Fintype.card b.S + k*t.card = Fintype.card a.S + k*s.card)
    (rise : ℝ) :
    rise + (b.amount j - a.amount j) = rise + (b.common - a.common) -
      k * (((exactFee (fun _ : A => j 1) _ live (fun _ => le_rfl)).amount i t) -
        ((exactFee (fun _ : A => j 1) _ live (fun _ => le_rfl)).amount i s)) := by
  have eq : (Fintype.card b.S:ℝ) + k*(t.card:ℝ) = Fintype.card a.S + k*(s.card:ℝ) :=
    by exact_mod_cast count
  simp only [total,exactFee]
  linear_combination j 1 * eq

end Expense
end
end D0.Independent.Paths
