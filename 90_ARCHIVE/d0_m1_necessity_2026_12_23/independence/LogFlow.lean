import PastFlow

/-! One log inequality for admissible ratios. Equality is the
existing price test of the full clock applied to a single row. -/
namespace D0.Independent.Paths
open Finset D0GRExecution
noncomputable section
open scoped Classical

namespace Flow
variable {H V : Type} [Fintype H] (p : Flow H) {f g : H → ℝ}

def log (f : H → ℝ) := ∑ w, p.p w * Real.log (f w)

structure Fits (f : H → ℝ) : Prop where
  positive : ∀ w, 0 < f w
  limit : ∑ w, p.p w * f w ≤ 1

theorem small (l : ∀ w, 0 < f w) (u : ∀ w, f w ≤ 1) : p.Fits f := by
  refine ⟨l,le_trans ?_ p.total.le⟩
  exact sum_le_sum fun w _ => mul_le_of_le_one_right (p.live w).le (u w)

theorem budget (a : H → V) (r : V → ℝ)
    (pos : ∀ w, 0 < r (a w)) (cap : ∑ i ∈ names a, r i ≤ 1) :
    p.Fits (fun w => r (a w) / p.m a w) := by
  refine ⟨fun w => div_pos (pos w) (p.pos _ _),?_⟩
  simpa only [spread,mul_div_assoc] using (p.all a r).trans_le cap

theorem nonpos (h : p.Fits f) : p.log f ≤ 0 := by
  have a (w : H) : p.p w * Real.log (f w) ≤ p.p w*f w - p.p w := by
    simpa only [mul_sub,mul_one] using
      mul_le_mul_of_nonneg_left (Real.log_le_sub_one_of_pos (h.positive w)) (p.live w).le
  exact (sum_le_sum fun w _ => a w).trans
    (by rw [sum_sub_distrib,p.total]; exact sub_nonpos.mpr h.limit)

theorem one (h : p.Fits f) (q : 0 ≤ p.log f) (w : H) : f w = 1 := by
  have b := price_of_log_bound p.p (fun (_ : Unit) i => p.p i * f i)
    (fun _ => p.p) p.live p.total (fun _ i => mul_pos (p.live _) (h.positive i))
    (fun _ => h.limit) (fun _ _ => le_rfl)
  have e : ∀ i, p.p i * f i / p.p i = f i :=
    fun i => mul_div_cancel_left₀ _ (p.live i).ne'
  have c : p.p w * f w = p.p w :=
    (b (by simpa [e,log] using q) () w).1
  exact mul_left_cancel₀ (p.live w).ne' (by rw [c,mul_one])

theorem add (hf : ∀ w, 0 < f w) (hg : ∀ w, 0 < g w) :
    p.log (fun w => f w*g w) = p.log f + p.log g := by
  rw [log,log,log,← sum_add_distrib]
  exact sum_congr rfl fun w _ => by
    rw [Real.log_mul (hf w).ne' (hg w).ne',mul_add]

theorem subtract (hf : ∀ w, 0 < f w) (hg : ∀ w, 0 < g w) :
    p.log (fun w => f w/g w) = p.log f - p.log g := by
  rw [log,log,log,← sum_sub_distrib]
  exact sum_congr rfl fun w _ => by
    rw [Real.log_div (hf w).ne' (hg w).ne',mul_sub]

end Flow
end
end D0.Independent.Paths
