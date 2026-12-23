import Endpoint

/-! The sharp correlation is attained with the same rule on every
release. Even on a blinded tuple there is an answer. -/
namespace D0.Independent
open Order
open scoped Classical BigOperators
noncomputable section

theorem times_self {x : ℝ} (h : |x| = 1) : x*x = 1 := by
  rw [← sq,← sq_abs,h,one_pow]

namespace Layout

variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x}
  (b : Layout v) (p : v.Plan)

def first (r : b.Draw) (u : Fin b.L) :=
  let i := b.slot u (r u)
  (p i.1).send i.2 false false

def decoder : b.Listener where
  f r z := ∏ u, spin (decide (z u ≠ b.first p r u))
  bounded r z := by
    rw [Finset.abs_prod]
    apply Finset.prod_le_one (fun _ _ => abs_nonneg _)
    intro i _
    cases decide (z i ≠ b.first p r i) <;> norm_num [spin]

theorem read {r : b.Draw} (h : b.free p r) (a : b.Start) :
    (b.decoder p).f r (b.served p r a) = Marks.sign a := by
  change (∏ u, spin (decide (b.served p r a u ≠ b.first p r u))) = ∏ u, spin (a u).1
  refine Finset.prod_congr rfl fun u _ => ?_
  let i := b.slot u (r u)
  have ok : i.2 ∉ (p i.1).blind := fun w => h u (Finset.mem_filter.mpr ⟨Finset.mem_univ _,w⟩)
  rw [Order.blind_iff,not_not] at ok
  change spin (decide ((p i.1).send i.2 (a u).2 (a u).1 ≠ (p i.1).send i.2 false false)) =
    spin (a u).1
  cases (a u).1 <;> cases (a u).2 <;> simp [Order.opposite,ok]

theorem optimal : b.coefficient p (b.decoder p) = b.available p := by
  rw [coefficient,← b.proportion]
  apply Finset.expect_congr rfl
  intro r _
  by_cases h : b.free p r
  · rw [if_pos h,signalAt]
    have e (a : b.Start) : Marks.sign a * (b.decoder p).f r (b.served p r a) = 1 := by
      rw [b.read p h]
      exact times_self (Marks.unit a)
    simp_rw [e,Fintype.expect_const]
  rw [if_neg h,b.lost p _ _ h]

theorem variation (y : b.Listener) :
    |b.coefficient p y| * v.load ≤ 1 - |b.coefficient p y| :=
  le_trans (mul_le_mul_of_nonneg_right (b.upper p y) (by unfold Volume.load; positivity))
    ((b.price p).trans (sub_le_sub_left (b.upper p y) _))

end Layout
end
end D0.Independent
