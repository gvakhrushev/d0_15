import Optimum

/-! Simultaneous upper bound and matching nested integer allocation. -/
set_option autoImplicit false
noncomputable section
open Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter
variable {I H Ω : Type}

theorem refine_outer (n : ℕ) (x : ℝ) :
    outer (digit (n+1) x) ≤ 3 * outer (digit n x) := by
  obtain ⟨l,h⟩ := nested n x
  unfold outer
  omega

theorem cap_nested (n : ℕ) (z : I → ℂ) (j : I) :
    cap I (n+1) (record (n+1) z) j ≤ 9 * cap I n (record n z) j := by
  have a := Nat.pow_le_pow_left (refine_outer n (z j).re) 2
  have b := Nat.pow_le_pow_left (refine_outer n (z j).im) 2
  simp only [cap, record]
  rw [mul_pow] at a b
  rw [mul_add]
  exact add_le_add a b

def optimal (I : Type) [Fintype I] [DecidableEq I] : Tickets I := fun n d i =>
  max (allot I n d i) (budget n - ∑ j ∈ univ.erase i, cap I n d j)

theorem budget_pos (n : ℕ) : 0 < budget n := by unfold budget; positivity

theorem next_budget (n : ℕ) : budget (n+1) = 9 * budget n := by
  unfold budget
  ring

theorem max_count (a b : ℕ) {d : ℕ} (pos : 0 < d) :
    ((max a (d-b):ℕ) : ℝ) / d = max ((a:ℝ)/d) (1-(b:ℝ)/d) := by
  have p : (0:ℝ) < d := by exact_mod_cast pos
  rw [Nat.cast_max, ← max_div_div_right p.le]
  by_cases h : b ≤ d
  · rw [Nat.cast_sub h,sub_div,div_self p.ne']
  rw [Nat.sub_eq_zero_of_le (lt_of_not_ge h).le, Nat.cast_zero, zero_div]
  have hb : (d : ℝ) < b := by exact_mod_cast lt_of_not_ge h
  have large := (one_lt_div p).mpr hb
  have nonneg : (0:ℝ) ≤ a/d := by positivity
  rw [max_eq_left nonneg,max_eq_left (by linarith : 1-(b:ℝ)/d ≤ a/d)]

variable [Fintype I] [DecidableEq I]

theorem optimal_formula (n : ℕ) (z : I → ℂ) (i : I) :
    paid (optimal I) n z i = guaranteed n z i := by
  unfold guaranteed paid optimal
  rw [max_count _ _ (budget_pos n),Nat.cast_sum,sum_div]

/-- Nine children of every settled ticket are still available to the
same label. Allocate only fresh tickets to make up each difference. -/
theorem optimal_nested (n : ℕ) (z : I → ℂ) (i : I) :
    9 * optimal I n (record n z) i ≤ optimal I (n+1) (record (n+1) z) i := by
  have small := allot_nested n z i
  have big := sum_le_sum (s := univ.erase i) (fun j _ => cap_nested n z j)
  rw [← mul_sum] at big
  unfold optimal
  rw [next_budget]
  omega

theorem optimal_capacity {z : I → ℂ} (unit : energy univ z = 1) (n : ℕ) :
    ∑ i, optimal I n (record n z) i ≤ budget n := by
  have bound (i : I) : paid (optimal I) n z i ≤ sq (z i) := by
    rw [optimal_formula]
    exact guaranteed_le unit n i
  have cap' := (sum_le_sum (s := univ) (fun i _ => bound i)).trans_eq unit
  unfold paid at cap'
  rw [← sum_div,div_le_iff₀ (by exact_mod_cast budget_pos n : 0 < (budget n : ℝ)),one_mul] at cap'
  exact_mod_cast cap'

theorem optimal_full {z : I → ℂ} (unit : energy univ z = 1) : Full (optimal I) z := by
  intro ε pos
  obtain ⟨n,h⟩ := settle unit ε pos
  refine ⟨n,h.trans (sum_le_sum (fun i _ => ?_))⟩
  rw [optimal_formula]
  exact le_max_left _ _

namespace Device
variable {D : Device I H} {n : ℕ} {s : H} {t p : ℝ}

theorem optimum_supported (law : ∀ w j, D.out w j = ‖D.amp w j‖ ^ 2) :
    D.Honors (optimal I) := by
  intro w n i
  rw [optimal_formula,law]
  exact guaranteed_le (D.unit w) _ _

namespace Protocol
variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  (P : D.Protocol μ) (r : D.Routing t p)

/-- The bound applies to arbitrary common random sources. No assumption
that the actual machine uses a uniform draw or rational probabilities. -/
theorem optimal_bound (G : D.Golden t p)
    (start : P.Finishes r.start) (mid : P.Finishes r.tie)
    (yes : D.out r.start r.a = 1) (order : D.out r.tie r.a ≤ D.out r.tie r.b)
    (cell : InCell n (D.amp s) (D.amp s)) (i : I) :
    μ.real (P.stopped s n ∩ {ω | P.result s ω = i}) ≤ paid (optimal I) n (D.amp s) i := by
  rw [optimal_formula]
  by_contra! high
  obtain ⟨w,eq,low⟩ := G.localControl.refute (le_trans (by decide) r.room)
    (P.square r G start mid yes order) cell high
  exact low.not_ge (P.lower_yes eq i)

end Protocol
end Device
end D0Audit.Splitter
