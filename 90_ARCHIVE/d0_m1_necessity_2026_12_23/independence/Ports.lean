import TrialFinish
import Mathlib.Algebra.BigOperators.Expect

/-! One uniformly presented old position at each setting.
No permutation of an old list. Products here count comparison tuples,
not extra paid commands on the original apparatus. -/
namespace D0.Independent
open scoped BigOperators Classical
noncomputable section

variable {U R : Type} [Fintype U] [Fintype R]

theorem product_average [DecidableEq U] (f : U → R → ℝ) :
    (𝔼 r : U → R, ∏ u, f u (r u)) = ∏ u, 𝔼 j, f u j := by
  simp_rw [Finset.expect_eq_sum_div_card,Finset.card_univ]
  rw [Finset.prod_div_distrib,Fintype.prod_sum]
  simp

omit [Fintype U] in
theorem span_bounds (a : U → ℝ) (h : ∀ u, 0 ≤ a u ∧ a u ≤ 1) (s : Finset U) :
    let c := ∏ i ∈ s, (1 - a i)
    let d := ∑ i ∈ s, a i
    0 ≤ c ∧ c ≤ 1 ∧ 1-c ≤ d ∧ c*d ≤ 1-c := by
  induction s using Finset.induction_on with
  | empty => simp
  | @insert i t hi ih =>
    rw [Finset.prod_insert hi,Finset.sum_insert hi]
    let c := ∏ j ∈ t, (1 - a j)
    let d := ∑ j ∈ t, a j
    change 0 ≤ c ∧ c ≤ 1 ∧ 1-c ≤ d ∧ c*d ≤ 1-c at ih
    change 0 ≤ (1-a i)*c ∧ (1-a i)*c ≤ 1 ∧
      1-(1-a i)*c ≤ a i + d ∧ (1-a i)*c * (a i + d) ≤ 1-(1-a i)*c
    obtain ⟨z,b,w,j⟩ := ih
    obtain ⟨x,y⟩ := h i
    have pos := mul_nonneg (sub_nonneg.mpr y) z
    have top : (1-a i)*c ≤ c := mul_le_of_le_one_left z (sub_le_self _ x)
    have l : 0 ≤ d := (sub_nonneg.mpr b).trans w
    refine ⟨pos,top.trans b,by nlinarith,?_⟩
    apply le_trans (mul_le_mul_of_nonneg_right top (add_nonneg x l))
    linarith

namespace Layout
variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x}
  (b : Layout v) (p : v.Plan)

abbrev Draw (b : Layout v) := Fin b.L → Fin v.base
def slot (u : Fin b.L) (i : Fin v.base) := b.order.symm (u,i)
def bad (u : Fin b.L) (i : Fin v.base) : ℝ :=
  if b.slot u i ∈ v.blind p then 1 else 0
def rate (u : Fin b.L) := 𝔼 i, b.bad p u i
def free (r : b.Draw) := ∀ u, b.slot u (r u) ∉ v.blind p
def available := ∏ u, (1 - b.rate p u)

theorem takes : Nonempty b.Draw := ⟨fun _ => ⟨0,v.occupied⟩⟩

theorem settings : Nonempty (Fin b.L) := by
  have k : 0 < Fintype.card v.Slot := v.occupied.trans_le v.room
  rw [Fintype.card_congr b.order,Fintype.card_prod] at k
  exact Fintype.card_pos_iff.mp (Nat.pos_of_mul_pos_right k)

theorem total : ∑ u, b.rate p u = ((v.blind p).card:ℝ) / v.base := by
  let a := fun i : v.Slot => if i ∈ v.blind p then (1:ℝ) else 0
  have h := Fintype.sum_equiv b.order.symm
    (fun w => b.bad p w.1 w.2) a (fun _ => rfl)
  rw [Fintype.sum_prod_type] at h
  simp only [a,Finset.sum_boole,Finset.filter_mem_eq_inter,Finset.univ_inter] at h
  simp only [rate,Finset.expect_eq_sum_div_card,Finset.card_univ,Fintype.card_fin]
  rw [← Finset.sum_div,h]

theorem proportion :
    (𝔼 r : b.Draw, if b.free p r then (1:ℝ) else 0) = b.available p := by
  letI : Nonempty (Fin v.base) := ⟨⟨0,v.occupied⟩⟩
  have eq (r : b.Draw) :
      (if b.free p r then (1:ℝ) else 0) = ∏ u, (1-b.bad p u (r u)) := by
    by_cases h : b.free p r
    · rw [if_pos h]
      exact (Finset.prod_eq_one (fun u _ => by simp [bad,h u])).symm
    rw [if_neg h]
    unfold free at h
    push Not at h
    obtain ⟨u,d⟩ := h
    exact (Finset.prod_eq_zero (Finset.mem_univ u) (by simp [bad,d])).symm
  simp_rw [eq]
  refine (product_average (fun u i => 1 - b.bad p u i)).trans ?_
  simp [Finset.expect_sub_distrib,available,rate]

theorem limits :
    let c := b.available p
    let d := ((v.blind p).card:ℝ) / v.base
    0 ≤ c ∧ c ≤ 1 ∧ 1-c ≤ d ∧ c*d ≤ 1-c := by
  letI : Nonempty (Fin v.base) := ⟨⟨0,v.occupied⟩⟩
  have good (i) : 0 ≤ b.rate p i ∧ b.rate p i ≤ 1 := by
    constructor
    · exact Finset.le_expect Finset.univ_nonempty fun _ _ => by unfold bad; split <;> norm_num
    exact Finset.expect_le Finset.univ_nonempty fun _ _ => by unfold bad; split <;> norm_num
  have w := span_bounds _ good Finset.univ
  rw [b.total] at w
  exact w

theorem price : b.available p * v.load ≤ 1-b.available p := by
  refine le_trans ?_ (b.limits p).2.2.2
  exact mul_le_mul_of_nonneg_left
    (div_le_div_of_nonneg_right (Nat.cast_le.mpr (v.necessary p)) (Nat.cast_nonneg _))
    (b.limits p).1

theorem cover (h : ∀ i, (v.probe i).sorted (p i)) : 1-b.available p ≤ v.load := by
  simpa only [v.exact _ h] using (b.limits p).2.2.1

end Layout
end
end D0.Independent
