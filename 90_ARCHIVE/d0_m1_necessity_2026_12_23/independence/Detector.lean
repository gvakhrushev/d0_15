import Fold

/-!
The price of every actual P to Q exit at (Ск86э.3) on the graph
of encode. Sum on the physical list at the open entrance. Between
joint cuts, count every paying exit once, and subtract exactly those
fixed lists that do not contribute. Reversing the traversal costs the
same. The two separate V's are both in the price.
-/
namespace D0.Independent.Fold
noncomputable section
open scoped Classical
variable {D L : Type} [Fintype D] [Fintype L]

def entry (p : Equiv.Perm (Tape D L)) (j : Word D → ℝ) :=
  ∑ b : Tape D L, ∑ a, if encode D L (p a) = b then 0 else j b.1

theorem open_charge (p : Equiv.Perm (Tape D L)) (j : Word D → ℝ) :
    entry p j = (Fintype.card (Tape D L) - (1:ℝ)) * ∑ b : Tape D L, j b.1 := by
  rw [entry, Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro b _
  refine (Fintype.sum_equiv (p.trans (encode D L)) _ (fun a => if a = b then 0 else j b.1)
    (fun _ => rfl)).trans ?_
  have e : ∀ a : Tape D L, (if a = b then 0 else j b.1) =
      j b.1 - (if a = b then j b.1 else 0) := by
    intro a
    split <;> simp
  simp only [e, Finset.sum_sub_distrib,Finset.sum_const,Finset.card_univ,nsmul_eq_mul,
    Finset.sum_ite_eq',Finset.mem_univ,if_true]
  ring

def turn (p : Equiv.Perm (Tape D L)) (j : Word D → ℝ) :=
  ∑ b, if encode D L (p b) = encode D L b then 0 else j (visible b)

theorem interior (p : Equiv.Perm (Tape D L)) (j : Word D → ℝ) :
    turn p j = (∑ b : Tape D L, j b.1) - ∑ b ∈ fixed p, j (visible b) := by
  have a : ∑ b : Tape D L, j (visible b) = ∑ b : Tape D L, j b.1 :=
    Fintype.sum_equiv (encode D L) _ _ (fun _ => rfl)
  rw [← a,turn,fixed,Finset.sum_filter,← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl fun b _ => ?_
  simp only [compare]
  split <;> simp

theorem reverse (p : Equiv.Perm (Tape D L)) (j : Word D → ℝ) :
    turn p.symm j = turn p j := by
  simp only [turn,compare,both]

/-- l actual steps in one direction. There are l-2 joint-to-joint
contacts, with a full entrance and a full last delivery. -/
def twice (p : Equiv.Perm (Tape D L)) (j : Word D → ℝ) (l : ℕ) :=
  2 * 33 * (entry p j + (l - (2:ℝ))*turn p j +
    entry p.symm j + (l - (2:ℝ))*turn p.symm j)

theorem difference (p q : Equiv.Perm (Tape D L)) (j : Word D → ℝ) (l : ℕ)
    (u : idle p) (v : idle q) (bp : errors p) (bq : errors q) :
    twice q j l - twice p j l =
      -(2 * 33 * (2 * (l:ℝ) - 4)) * j (blank D) * ((fixed q).card - ((fixed p).card:ℝ)) := by
  simp only [twice, open_charge, reverse]
  simp only [interior, fixed_sum p u bp, fixed_sum q v bq]
  ring

/-- Using the actual counts from (Ск26), not an estimate of the
fraction of well-formatted inputs. -/
theorem logical (p q : Equiv.Perm (Tape D L)) (j : Word D → ℝ) (l : ℕ)
    (u : idle p) (v : idle q) (bp : errors p) (bq : errors q)
    (k x y : ℕ)
    (count : (fixed q).card + k*x = (fixed p).card + k*y) :
    twice q j l - twice p j l =
      -(2 * 33 * (2 * (l:ℝ) - 4)) * (k * j (blank D)) * (y - (x : ℝ)) := by
  rw [difference p q j l u v bp bq]
  have h : ((fixed q).card : ℝ) + k*x = (fixed p).card + (k : ℝ)*y := by
    exact_mod_cast count
  have e : ((fixed q).card : ℝ) - (fixed p).card = (k:ℝ)*(y - (x : ℝ)) := by
    linarith only [h]
  rw [e]
  ring

end
end D0.Independent.Fold
