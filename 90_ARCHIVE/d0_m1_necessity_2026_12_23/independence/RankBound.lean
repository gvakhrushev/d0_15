import RankCapacity
import Ledger

/-! One application of the inequality to every occupied rank.
It does not divide by an individual calibration contrast. -/
namespace D0.Independent.Order
open D0.GRFinish Finset
noncomputable section
variable {r : Reading} (c : Fin r.size → Bool → ℝ)

/-- Upper bound on the value of an undetected displacement after
spending a common price k on a unit of squared disturbance. -/
def room (v k : ℝ) := ∑ i, max (v-k*low c i) 0

theorem protect (nn : ∀ i s, 0 ≤ c i s) (p : Order r) (v k : ℝ) (hk : 0 ≤ k) :
    v * H r ≤ room c v k + k * p.charge c := by
  obtain ⟨D,n,b⟩ := p.subset c nn
  have val : ∑ _ ∈ D, v = v * H r := by simp [n,mul_comm]
  have h : ∑ i ∈ D, (v-k*low c i) ≤ room c v k := by
    refine (sum_le_sum fun i _ => le_max_left (v-k*low c i) 0).trans ?_
    exact sum_le_sum_of_subset_of_nonneg (subset_univ D) (fun i _ _ => le_max_right _ _)
  rw [sum_sub_distrib,val,← mul_sum] at h
  exact (sub_le_iff_le_add.mp h).trans (add_le_add le_rfl (mul_le_mul_of_nonneg_left b hk))

end
end D0.Independent.Order

namespace D0.Independent.Echo.Single
open D0.GRFinish Finset
noncomputable section

structure StageCheck {s : Stage} (p : Response s) where
  row : ∀ i, Probe (p.x i)
  branch : Trial (fun i => (row i).q)
  g : Gate

namespace StageCheck
variable {s : Stage} {p : Response s} (a : StageCheck p)

def value (i : p.I) :=
  p.weight i * ‖p.coordinate i‖ * (a.row i).τ / ((a.row i).q.last.card : ℝ)

def slack (k : ℝ) := ∑ i, Order.room (a.branch.weight i) (a.value i) k

def selected (ε : ℝ) := ∃ u, a.branch.error a.g u ≤ a.g.a^2*a.g.b^2*ε

theorem amount (i : p.I) :
    ‖(-p.weight i*p.x i) • p.coordinate i‖ = a.value i * Order.H (a.row i).q := by
  have positive : (0:ℝ) < (a.row i).q.last.card := by exact_mod_cast (a.row i).last
  rw [norm_smul,Real.norm_eq_abs,abs_mul,abs_neg,abs_of_pos (p.strict i),value]
  have bill := (a.row i).count
  field_simp
  linear_combination p.weight i * ‖p.coordinate i‖ * bill

theorem response (k ε : ℝ) (hk : 0 ≤ k) (cal : a.branch.blank) (paid : a.selected ε) :
    ‖s.normalized‖ ≤ p.tail + a.slack k + k * ε := by
  obtain ⟨u,budget⟩ := paid
  have pos := sq_pos_of_pos a.g.pos
  have scale := mul_pos (lt_of_lt_of_le pos a.g.ordered) pos
  have fee := le_of_mul_le_mul_left (((a.branch.between u a.g cal).1).trans budget) scale
  rw [p.expand,add_assoc]
  refine (norm_add_le _ _).trans (add_le_add le_rfl ((norm_sum_le _ _).trans ?_))
  refine le_trans ?_ (add_le_add le_rfl (mul_le_mul_of_nonneg_left fee hk))
  rw [slack,mul_sum,← sum_add_distrib]
  refine sum_le_sum fun i _ => ?_
  rw [a.amount]
  exact Order.protect _ (a.branch.weight_nonneg i) (u i) _ _ hk

theorem restored (possible : ∀ i, (a.row i).q.possible) (cal : a.branch.blank) (ε : ℝ)
    (nn : 0 ≤ ε) : a.selected ε := by
  obtain ⟨u,ok⟩ := (a.branch.exact_capacity a.g cal).mpr (a.branch.base_ok possible)
  exact ⟨u,ok.trans_le (by positivity)⟩

end StageCheck
end
end D0.Independent.Echo.Single
