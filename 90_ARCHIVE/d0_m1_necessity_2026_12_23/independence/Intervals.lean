import Retained
import Orientation

/-!
Finite blocks can be queried separately. Only Cartesian counting of
already labelled comparisons is used. No physical wire between clocks
and no Markov assumption on the actual universe is needed.
-/
namespace D0.Independent
open D0.GRFinish Filter Topology
noncomputable section

namespace Orientation
variable {q : ℕ → Reading} (p : ∀ n, Order (q n)) (i : ∀ n, Fin (q n).size)

/-- Restoring the omitted version on each name defeats the obstruction. -/
theorem with_version (x y s : ℕ → Bool)
    (obs : ∀ j, seen p i x s j = seen p i y s j) : x = y := by
  funext j
  have h := obs j
  unfold seen at h
  cases a : x j <;> cases b : y j <;> try rfl
  all_goals rw [a,b,Order.opposite] at h; simp at h

end Orientation

namespace Relay

def finite_tests (a : ℕ → ℝ) :=
  ∃ k : ℕ, ∃ b : ℝ, 0 < b ∧ ∀ n : ℕ, b ≤ |∏ j ∈ Finset.range n, a (j+k)|

theorem coherent (a : ℕ → ℝ) : remembers a ↔ finite_tests a := by
  constructor
  · rintro ⟨k,y,nz,b,h⟩
    have e (n) : y 0 = (∏ j ∈ Finset.range n, a (j+k))*y n := by
      induction n with
      | zero => simp
      | succ n ih => rw [Finset.prod_range_succ,mul_assoc,← h,← ih]
    refine ⟨k, |y 0|,abs_pos.mpr nz,fun n => ?_⟩
    rw [e n,abs_mul]
    exact mul_le_of_le_one_right (abs_nonneg _) (b _)
  rintro ⟨k,b,h,low⟩
  let P := fun n => ∏ j ∈ Finset.range n, a (j+k)
  have pos (n) : P n ≠ 0 := abs_pos.mp (h.trans_le (low _))
  have e (n) : P (n+1) = P n * a (n+k) := Finset.prod_range_succ _ _
  refine ⟨k,fun n => b / P n,div_ne_zero h.ne' (pos _),fun n => ?_,fun n => ?_⟩
  · dsimp only
    rw [abs_div,abs_of_pos h,div_le_iff₀ (abs_pos.mpr (pos n)),one_mul]
    exact low n
  dsimp only
  have u : a (n+k) ≠ 0 := by simpa [e, pos] using pos (n+1)
  have v := pos n
  rw [e]
  field_simp

variable {x : ℕ → ℝ} (a : ∀ n, Pool (x n))

/-- For every prescribed list of audit groups there is a suffix on
which the fraction of exactly decidable blocks stays positive. -/
def end_test (p : ∀ n, Order (a n).q) :=
  ∀ z : ∀ n, (a n).Group, finite_tests (fun n => 1 - (p n).loss (z n).val)

theorem exact :
    (∃ p, end_test a p) ↔ possible a := by
  constructor
  · rintro ⟨p,h⟩
    choose z d _ using fun n => (a n).worst (p n)
    apply (criterion a).mpr
    refine necessary (fun n => (a n).bounds.1) ?_ ((coherent _).mpr (h z))
    intro n
    have nonneg := (abs_nonneg _).trans
      ((p n).contract (z n).val ((a n).occupied.trans_eq (z n).property.symm))
    rw [abs_of_nonneg nonneg]
    exact sub_le_sub_left (d n) _
  intro obs
  choose p hp using fun n => (a n).load
  have wire := optimum a p hp ((criterion a).mp obs)
  refine ⟨p,fun z => ?_⟩
  have e (n) := ((a n).sorted_optimal (p n) (hp n) (z n)).2
  simp_rw [← e]
  exact (coherent _).mp ((old_question _).mp (wire z))

theorem all_equal (z : ∀ n, (a n).Group) (p : ∀ n, Order (a n).q) (n : ℕ) :
    (∏ j ∈ Finset.range n, (↑(((z j).val \ (p j).blind).card) : ℝ)) /
      (∏ j ∈ Finset.range n, (↑((z j).val.card) : ℝ)) =
    ∏ j ∈ Finset.range n, (1 - (p j).loss (z j).val) := by
  rw [← Finset.prod_div_distrib]
  apply Finset.prod_congr rfl
  intro j _
  have h : 0 < ((z j).val.card : ℝ) := by
    exact_mod_cast (a j).occupied.trans_eq (z j).property.symm
  have e : (↑(((z j).val \ (p j).blind).card) : ℝ) +
      ((z j).val ∩ (p j).blind).card = (z j).val.card := by
    exact_mod_cast Finset.card_sdiff_add_card_inter (z j).val (p j).blind
  rw [Order.loss,← sub_eq_iff_eq_add.mpr e.symm,sub_div,div_self h.ne']

end Relay
end
end D0.Independent
