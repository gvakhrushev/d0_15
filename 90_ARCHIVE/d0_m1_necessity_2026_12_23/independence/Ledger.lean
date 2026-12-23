import Balance

/-! Compare the exact current price with an unrounded joint lattice
source on *all* tapes. Only a summed error is needed. Even a few large
rows are admissible when their total contribution vanishes. -/
namespace D0.Independent
open Filter Topology D0.GRFinish
noncomputable section

namespace Response
variable {s : Stage} (p : Response s)

def discrepancy := ∑ i, p.weight i * |p.x i - p.row i| * ‖p.coordinate i‖

theorem compare : ‖s.normalized - s.pull‖ ≤ p.tail + p.discrepancy := by
  rw [p.expand,p.source,add_sub_assoc,← Finset.sum_sub_distrib]
  apply (norm_add_le _ _).trans
  refine add_le_add le_rfl ((norm_sum_le _ _).trans_eq ?_)
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [← sub_smul (-p.weight i * p.x i) (-p.weight i * p.row i) (p.coordinate i),← mul_sub,norm_smul,Real.norm_eq_abs,abs_mul,abs_neg,abs_of_pos (p.strict i)]

theorem defect {ε : ℝ} (h : ∀ i, |p.x i - p.row i| ≤ ε) :
    p.discrepancy ≤ p.size * ε := by
  rw [size,Finset.sum_mul]
  refine Finset.sum_le_sum fun i _ => ?_
  rw [mul_right_comm]
  exact mul_le_mul_of_nonneg_left (h i) (mul_nonneg (p.strict i).le (norm_nonneg _))

end Response

structure Ledger (F : Family) where
  p : ∀ t n, Response (F.stage t n)
  decays : ∀ t, Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) *
    ((p t n).tail + (p t n).discrepancy)) atTop (𝓝 0)

variable {F : Family}

def Record.ledger (d : Record F) : Ledger F where
  p := d.stage
  decays t := by
    have hn (n) : 0 ≤ (d.stage t n).discrepancy :=
      Finset.sum_nonneg fun i _ => mul_nonneg
        (mul_nonneg ((d.stage t n).strict i).le (abs_nonneg _)) (norm_nonneg _)
    refine squeeze_zero (fun n => mul_nonneg (by positivity)
      (add_nonneg (norm_nonneg _) (hn n))) (fun n => ?_) (d.decay t)
    apply mul_le_mul_of_nonneg_left _ (by positivity)
    refine add_le_add ?_ ((d.stage t n).defect (d.stencil t n))
    have hg := (d.stage t n).positive
    rw [Response.tail,norm_smul,Real.norm_eq_abs,abs_of_pos (inv_pos.mpr hg)]
    exact (inv_mul_le_iff₀ hg).mpr (d.archive t n)

namespace Ledger
variable (d : Ledger F)

include d in
theorem work : F.Work := by
  refine ⟨fun t n => (d.p t n).positive,fun t n => (d.p t n).right,fun t => ?_⟩
  exact squeeze_zero (fun _ => by positivity)
    (fun n => mul_le_mul_of_nonneg_left (d.p t n).compare (by positivity)) (d.decays t)

theorem past (t : F.Tape) : Tendsto (fun n => (d.p t n).tail) atTop (𝓝 0) := by
  apply squeeze_zero (fun n => norm_nonneg (E := (F.stage t n).V →L[ℝ] ℝ) _)
    _ (d.decays t)
  intro n
  have hn : 0 ≤ (d.p t n).discrepancy := Finset.sum_nonneg fun i _ => mul_nonneg
    (mul_nonneg ((d.p t n).strict i).le (abs_nonneg _)) (norm_nonneg _)
  exact (le_add_of_nonneg_right hn).trans
    (le_mul_of_one_le_left (add_nonneg (norm_nonneg _) hn) (le_add_of_nonneg_right (norm_nonneg _)))

end Ledger
end
end D0.Independent
