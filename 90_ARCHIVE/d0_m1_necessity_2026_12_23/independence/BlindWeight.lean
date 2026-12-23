import RankUse

/-! At precision zero the sufficient norm condition can be computed
from the blind ranks alone. The multiplier below is only used in the
bound. It is never applied as a physical price. -/
namespace D0.Independent.Order
open D0.GRFinish Finset
noncomputable section
open scoped Classical

variable {r : Reading} (c : Fin r.size → Bool → ℝ)
def settle (v : ℝ) := ∑ i, v / low c i

variable (nn : ∀ i s, 0 ≤ c i s) {v : ℝ} (pos : 0 ≤ v)

include nn pos in
theorem settle_nonneg : 0 ≤ settle c v :=
  sum_nonneg fun i _ => div_nonneg pos (le_min (nn i false) (nn i true))

include nn pos in
theorem reaches {k : ℝ} (h : settle c v ≤ k) : room c v k = v * (dark c).card := by
  have each (i : Fin r.size) : max (v-k*low c i) 0 = if low c i = 0 then v else 0 := by
    by_cases eq : low c i = 0
    · simp [eq,max_eq_left pos]
    have l : 0 < low c i := lt_of_le_of_ne (le_min (nn _ _) (nn _ _)) (Ne.symm eq)
    have u : v / low c i ≤ settle c v := single_le_sum
      (f := fun j => v / low c j)
      (fun j _ => div_nonneg pos (le_min (nn _ _) (nn _ _))) (mem_univ i)
    rw [if_neg eq,max_eq_right (sub_nonpos.mpr ((div_le_iff₀ l).mp (u.trans h)))]
  simp only [room,each,← sum_filter,dark,sum_const,nsmul_eq_mul,mul_comm]

include pos in
theorem fixed_cost (k : ℝ) : v * (dark c).card ≤ room c v k := by
  have h : v * (dark c).card = ∑ _ ∈ dark c, v := by simp [mul_comm]
  rw [h]
  have same : ∑ _ ∈ dark c, v = ∑ i ∈ dark c, max (v-k*low c i) 0 :=
    sum_congr rfl fun i hi => by rw [(mem_filter.mp hi).2,mul_zero,sub_zero,max_eq_left pos]
  rw [same]
  exact sum_le_sum_of_subset_of_nonneg (subset_univ _) (fun _ _ _ => le_max_right _ _)

end
end D0.Independent.Order

namespace D0.Independent.Echo.Single
open D0.GRFinish Finset Filter Topology
noncomputable section
namespace StageCheck
variable {s : Stage} {p : Response s} (a : StageCheck p)

def total := ∑ i, Order.settle (a.branch.weight i) (a.value i)
def blind := ∑ i, a.value i * a.branch.capacity i

theorem positive (i : p.I) : 0 ≤ a.value i :=
  div_nonneg (mul_nonneg (mul_nonneg (p.strict _).le (norm_nonneg _)) (a.row i).pos.le)
    (Nat.cast_nonneg _)

theorem nonnegative : 0 ≤ a.total :=
  sum_nonneg fun i _ => Order.settle_nonneg _ (a.branch.weight_nonneg i) (a.positive i)

theorem least : a.slack a.total = a.blind := by
  apply sum_congr rfl
  intro i _
  apply Order.reaches _ (a.branch.weight_nonneg i) (a.positive i)
  exact single_le_sum (f := fun j => Order.settle (a.branch.weight j) (a.value j))
    (fun j _ => Order.settle_nonneg _ (a.branch.weight_nonneg j) (a.positive j)) (mem_univ i)

theorem lower (k : ℝ) : a.blind ≤ a.slack k :=
  sum_le_sum fun i _ => Order.fixed_cost _ (a.positive i) _

end StageCheck

namespace Series
variable {F : Family} {d : Ledger F} (r : Series d) (t : F.Tape)

theorem exact_test (zero : ∀ n, r.ε t n = 0) :
    r.enough t ↔ Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) * (r.test t n).blind)
      atTop (𝓝 0) := by
  constructor
  · rintro ⟨k,_,ok⟩
    simp only [zero,mul_zero,add_zero] at ok
    refine squeeze_zero (fun n => mul_nonneg (by positivity) ?_) (fun n =>
      mul_le_mul_of_nonneg_left ((r.test t n).lower (k n)) (by positivity)) ok
    exact sum_nonneg fun i _ => mul_nonneg ((r.test t n).positive i) (Nat.cast_nonneg _)
  intro h
  refine ⟨fun n => (r.test t n).total,fun n => (r.test t n).nonnegative,?_⟩
  simpa only [zero,mul_zero,add_zero,StageCheck.least] using h

end Series
end
end D0.Independent.Echo.Single
