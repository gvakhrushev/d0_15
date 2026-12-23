import Ports

/-! Forget all internal names of a chain of old correspondences.
The only common bit is its orientation. No decoder of a slot is assumed.
The record may use the entire tuple of ranks and the actual output B. -/
namespace D0.Independent
open Order
open scoped Classical BigOperators
noncomputable section

namespace Marks
variable {U : Type} [Fintype U] [DecidableEq U]

abbrev Input (U : Type) := U → Bool × Bool

def sign (x : Input U) : ℝ := ∏ u, spin (x u).1

omit [DecidableEq U] in
theorem unit (x : Input U) : |sign x| = 1 := by
  rw [sign,Finset.abs_prod]
  apply Finset.prod_eq_one
  intro i _
  cases h : (x i).1 <;> norm_num [spin]

def switch (j : U) (x : Input U) : Input U :=
  fun i => if i = j then (!(x j).1,!(x j).2) else x i

omit [Fintype U] in
theorem twice (j : U) : Function.Involutive (switch j) := by
  intro x
  funext i
  by_cases h : i = j <;> simp [switch,h]

theorem odd (j : U) (x : Input U) : sign (switch j x) = - sign x := by
  have h : ∏ i ∈ Finset.univ.erase j, spin (switch j x i).1 =
      ∏ i ∈ Finset.univ.erase j, spin (x i).1 := by
    exact Finset.prod_congr rfl fun i hi => by simp [switch,(Finset.mem_erase.mp hi).1]
  unfold sign
  rw [← Finset.mul_prod_erase _ _ (Finset.mem_univ j),
    ← Finset.mul_prod_erase _ (fun i => spin (x i).1) (Finset.mem_univ j),h]
  simp only [switch,if_true]
  cases (x j).1 <;> simp [spin]

theorem cancel (j : U) (f : Input U → ℝ) (h : ∀ x, f (switch j x) = f x) :
    (𝔼 x, sign x * f x) = 0 := by
  have a := Fintype.expect_equiv (twice j).toPerm
    (fun x => -(sign x * f x)) (fun x => sign x * f x)
    (fun x => by change _ = sign (switch j x) * f (switch j x); rw [odd,h,neg_mul])
  rw [Finset.expect_neg_distrib] at a
  linarith

end Marks

theorem Order.both {q : D0.GRFinish.Reading} (p : Order q) (i : Fin q.size)
    (bad : i ∈ p.blind) (s m : Bool) :
    p.send i (!s) (!m) = p.send i s m := by
  rw [p.blind_iff] at bad
  cases s <;> cases m <;> simp only [Bool.not_false,Bool.not_true,p.opposite]
  all_goals revert bad; cases p.send i false false <;> cases p.send i true false <;> decide

namespace Layout
open Marks
variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x}
  (b : Layout v) (p : v.Plan)

abbrev Start (b : Layout v) := Marks.Input (Fin b.L)
abbrev Result (b : Layout v) := Fin b.L → Bool

structure Listener (b : Layout v) where
  f : b.Draw → b.Result → ℝ
  bounded : ∀ r z, |f r z| ≤ 1

def served (r : b.Draw) (a : b.Start) : b.Result := fun u =>
  let i := b.slot u (r u)
  (p i.1).send i.2 (a u).2 (a u).1

variable (y : b.Listener)

def signalAt (r : b.Draw) := 𝔼 a : b.Start, Marks.sign a * y.f r (b.served p r a)
def coefficient := 𝔼 r : b.Draw, b.signalAt p y r

theorem lost (r : b.Draw) (h : ¬ b.free p r) : b.signalAt p y r = 0 := by
  unfold free at h
  push Not at h
  obtain ⟨j,bad⟩ := h
  apply cancel j (fun a => y.f r (b.served p r a))
  intro a
  apply congr_arg
  funext i
  by_cases e : i = j
  · subst i
    simp only [served,switch,if_true]
    exact Order.both _ _ (Finset.mem_filter.mp bad).2 _ _
  simp [served,switch,e]

theorem range (r : b.Draw) : |b.signalAt p y r| ≤ 1 := by
  have w (a : b.Start) : |Marks.sign a * y.f r (b.served p r a)| ≤ 1 := by
    rw [abs_mul,Marks.unit,one_mul]
    exact y.bounded _ _
  exact abs_le.mpr ⟨Finset.le_expect Finset.univ_nonempty (fun a _ => (abs_le.mp (w a)).1),
    Finset.expect_le Finset.univ_nonempty (fun a _ => (abs_le.mp (w a)).2)⟩

theorem upper : |b.coefficient p y| ≤ b.available p := by
  have w (r : b.Draw) : |b.signalAt p y r| ≤ if b.free p r then 1 else 0 := by
    split
    · exact b.range p y r
    rename_i h
    simp [b.lost p y r h]
  rw [← b.proportion p,coefficient,abs_le,← Finset.expect_neg_distrib]
  exact ⟨Finset.expect_le_expect fun i _ => (abs_le.mp (w i)).1,
    Finset.expect_le_expect fun i _ => (abs_le.mp (w i)).2⟩

end Layout
end
end D0.Independent
