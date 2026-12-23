import Detector
import Menus
import Schedule

/-! Two ways to obtain the fee used by Changes and Series. -/
namespace D0.Independent.Charge
open D0.Independent.Fold
noncomputable section

variable {A D L X : Type} [Fintype A]

def folded (j : A → Word D → ℝ) (k : ℕ) (hk : 0 < k)
    (lo : ℝ) (pos : 0 < lo) (low : ∀ a, lo ≤ j a (blank D)) : Tariff A X :=
  exactFee (fun a => k*j a (blank D)) (k*lo) (by positivity)
    (fun a => mul_le_mul_of_nonneg_left (low a) (by positivity))

theorem use_fold [Fintype D] [Fintype L] (j : A → Word D → ℝ) (k : ℕ) (hk : 0 < k)
    (lo : ℝ) (pos : 0 < lo) (low : ∀ a, lo ≤ j a (blank D)) (a : A)
    (p q : Equiv.Perm (Tape D L)) (l : ℕ)
    (u : idle p) (v : idle q) (bp : errors p) (bq : errors q) (s t : Finset X)
    (count : (fixed q).card + k*s.card = (fixed p).card + k*t.card) :
    twice q (j a) l - twice p (j a) l =
      -(2 * 33 * (2 * (l:ℝ) - 4)) *
        ((folded j k hk lo pos low).amount a t - (folded j k hk lo pos low).amount a s) := by
  rw [logical p q _ l u v bp bq _ _ _ count]
  simp only [folded,exactFee]
  ring

variable {M I C : Type} [Fintype M] [Fintype C] [DecidableEq C]
  [Fintype I] [DecidableEq I] [AddCommGroup X] [Fintype X]

def optionsBound (M C I X : Type) [Fintype M] [Fintype C] [Fintype I] [DecidableEq I] [Fintype X] :=
  (Fintype.card M : ℝ) * (Fintype.card C *
    (Fintype.card X * Real.sqrt (Fintype.card (I → Bool))))

def compiled (l : A → M → Label I X C) (u : I → X)
    (selected : (∑ a, allowance l u a) ≤ Fintype.card A * optionsBound M C I X)
    (slot : A → M) (j : C → ℝ)
    (lo hi : ℝ) (pos : 0 < lo) (low : ∀ r, lo ≤ j r)
    (nn : 0 ≤ hi) (high : ∀ r, |j r| ≤ hi) : Tariff A X where
  rate a := reference (l a (slot a)) j
  amount a := actual u (l a (slot a)) j
  lo := Fintype.card (I → Bool) * lo
  pos := by positivity
  positive a := lower (l a (slot a)) j lo low
  debt a := 2*hi*allowance l u a
  excess := 2*hi*optionsBound M C I X
  nonneg := by unfold optionsBound; positivity
  bound := by
    rw [← Finset.mul_sum]
    linarith only [mul_le_mul_of_nonneg_left selected (show 0 ≤ 2*hi by positivity)]
  test a := both_sides l u a (slot a) j hi nn high

end
end D0.Independent.Charge
