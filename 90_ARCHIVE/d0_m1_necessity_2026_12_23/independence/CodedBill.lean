import ReturnCost
import Schedule

/-! Bind every paid forward and backward edge to the same source.
Fees may vary freely with the contact within a traversal. The same
register addresses are reused through the common code cycle. -/
namespace D0.Independent.CommonCode
open D0.Independent.Fold D0.Independent.Charge
noncomputable section
open scoped Classical
variable {A I D R S X : Type} [Fintype I] [DecidableEq I] [Fintype R] [Fintype S]

def edge (p : Equiv.Perm (Word I)) (dir : Bool) := if dir then p else p.symm

def bill (p : Equiv.Perm (Word I)) (starts : S → Bool) (inner : R → Bool)
    (z : S → Fee I) (j : R → Fee I) :=
  (∑ s, start (edge p (starts s)) (z s)) + ∑ r, interior (edge p (inner r)) (j r)

def total (j : R → Fee I) := ∑ r, rate (j r) (complete I)

theorem measured (c : Setup I D) [Fintype D] {p q : Equiv.Perm (Word I)}
    (h : c.Circuit p) (k : c.Circuit q) (starts : S → Bool)
    (inner : R → Bool) (z : S → Fee I) (j : R → Fee I) :
    bill q starts inner z j - bill p starts inner z j =
      -total j * ((Setup.fixed q).card - ((Setup.fixed p).card:ℝ)) := by
  have f : ∀ s, start (edge q (starts s)) (z s) = start (edge p (starts s)) (z s) :=
    fun _ => whole _ _ _
  simp only [bill,f,add_sub_add_left_eq_sub,total,← Finset.sum_sub_distrib,
    ← Finset.sum_neg_distrib,Finset.sum_mul]
  apply Finset.sum_congr rfl
  intro i _
  cases e : inner i
  · exact c.back h k _
  · exact c.front h k _

variable [Fintype A] [Nonempty I] [Nonempty R]

def offer (j : A → R → Fee I) (k : ℕ) (hk : 0 < k) (lo : ℝ) (pos : 0 < lo)
    (h : ∀ a r x y, x ≠ y → lo ≤ j a r x y) : Tariff A X :=
  exactFee (fun a => k * total (j a))
    (k * (Fintype.card R * ((Fintype.card (wires I):ℝ) * lo))) (by positivity) (by
      intro a
      apply mul_le_mul_of_nonneg_left _ (by positivity)
      have le := Finset.sum_le_sum (s := Finset.univ) fun r _ => low (j a r) lo (h a r)
      simpa [total] using le)

theorem finite (c : Setup I D) [Fintype D] {p q : Equiv.Perm (Word I)}
    (u : c.Circuit p) (v : c.Circuit q) (starts : S → Bool) (inner : R → Bool)
    (z : S → Fee I) (j : A → R → Fee I) (k : ℕ) (hk : 0 < k) (lo : ℝ) (pos : 0 < lo)
    (h : ∀ a r x y, x ≠ y → lo ≤ j a r x y) (a : A) (s t : Finset X)
    (count : (Setup.fixed q).card + k*s.card = (Setup.fixed p).card + k*t.card) :
    bill q starts inner z (j a) - bill p starts inner z (j a) =
      -((offer j k hk lo pos h).amount a t - (offer j k hk lo pos h).amount a s) := by
  have e : ((Setup.fixed q).card:ℝ) + k*s.card = (Setup.fixed p).card + (k:ℝ)*t.card := by
    exact_mod_cast count
  rw [measured c u v]
  simp only [offer,exactFee]
  linear_combination -total (j a) * e

/-- Revealing the traversal restores an arbitrary logical fee exactly. -/
def aware (p : Equiv.Perm (Word I)) (j : Fee I) :=
  ∑ g : wires I, ∑ b, if g.val (p b) = g.val b then (0:ℝ)
    else j (g.val.symm (g.val (p b))) (g.val.symm (g.val b))

omit [Nonempty I] in
theorem lifted (p : Equiv.Perm (Word I)) (j : Fee I) :
    aware p j = Fintype.card (wires I) * ∑ b, if p b = b then (0:ℝ) else j (p b) b := by
  simp [aware]

end
end D0.Independent.CommonCode
