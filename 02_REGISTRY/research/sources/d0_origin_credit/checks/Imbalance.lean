import PrefixEvidence
import AlarmBudget

/-!
A disagreement of a pair of short-word frequencies pays for a cheaper
long-word reader. The same tree detects every such discrepancy.
-/
noncomputable section
namespace D0.Origin.OneReader
open D0.ScenePrice D0.Bias D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Classical Topology

variable {p r k : ℝ} {d j L : ℕ} {z s : Zone} {u v : Orders (width d j) z}

theorem quiet (h : Scale p r k) (inside : j < d)
    (eq : arriving (width d j) z u = arriving (width d j) z v)
    {a : Packet d (steps L) s} (no : ¬ alarm z L a) :
    (L:ℝ)*|tally r (mark d z u) (steps L) s a - tally r (mark d z v) (steps L) s a| ≤
      2*((j:ℝ)+1)*steps L := by
  rw [diff_count h eq (short inside),← abs_of_nonneg (Nat.cast_nonneg L (α:=ℝ)),← abs_mul]
  have side (u v : Orders (width d j) z)
      (same : arriving (width d j) z u = arriving (width d j) z v) :
      (L:ℝ)*count d z v (steps L) s a <
        2*((j:ℝ)+1)*steps L + (L:ℝ)*count d z u (steps L) s a := by
    exact_mod_cast (show L*count d z v (steps L) s a <
        2*(j+1)*steps L+L*count d z u (steps L) s a from
      lt_of_not_ge fun hit => no ⟨j,inside,u,v,same,hit⟩)
  exact abs_le.mpr (by constructor <;> linarith [side u v eq,side v u eq.symm])

theorem at_most (d : ℕ) (z : Zone) {q : ℕ} (u : Orders q z) (m : ℕ) (s : Zone)
    (a : Packet d m s) : count d z u m s a ≤ m := by
  induction m generalizing s with
  | zero => simp [count]
  | succ m ih =>
    rw [count]
    have := ih _ a.2
    split <;> omega

theorem pointwise (h : Scale p r k) (inside : j < d)
    (eq : arriving (width d j) z u = arriving (width d j) z v)
    (a : Packet d (steps L) s) :
    (L:ℝ)*|tally r (mark d z u) (steps L) s a - tally r (mark d z v) (steps L) s a| ≤
      (steps L:ℝ)*(2*((j:ℝ)+1)+L*(if alarm z L a then 1 else 0)) := by
  split
  · have le : |tally r (mark d z u) (steps L) s a - tally r (mark d z v) (steps L) s a| ≤
        (steps L:ℝ) := by
      rw [diff_count h eq (short inside)]
      have x : (count d z u (steps L) s a:ℝ) ≤ steps L := by exact_mod_cast at_most d z u _ _ a
      have y : (count d z v (steps L) s a:ℝ) ≤ steps L := by exact_mod_cast at_most d z v _ _ a
      exact abs_le.mpr (by
        constructor <;> linarith [Nat.cast_nonneg (α:=ℝ) (count d z u _ _ a),
          Nat.cast_nonneg (α:=ℝ) (count d z v _ _ a)])
    refine (mul_le_mul_of_nonneg_left le (Nat.cast_nonneg L)).trans ?_
    rw [mul_comm (L:ℝ),mul_one]
    exact mul_le_mul_of_nonneg_left (le_add_of_nonneg_left (by positivity)) (by positivity)
  · rename_i no
    rw [mul_zero,add_zero,mul_comm (steps L:ℝ)]
    exact quiet h inside eq no

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {H : HistoryBook μ z}

theorem cost_of_imbalance (h : Scale p r k) (H : HistoryBook μ z) (inside : j < d)
    (hi : 0 < L) (eq : arriving (width d j) z u = arriving (width d j) z v) :
    (L:ℝ)*|H.value (width d j) u - H.value (width d j) v| ≤
      2*((j:ℝ)+1)+L*μ.real (reduced (H.frame d) z L) := by
  let b := H.frame d
  let m := steps L
  let g := fun y => b.read r (mark d z u) m y - b.read r (mark d z v) m y
  let B := 2*((j:ℝ)+1)
  let label := (reduced b z L).indicator (1 : Ω → ℝ)
  have set := measured (H.visible d) z L
  have ind : Integrable label μ := (integrable_const _).indicator set
  have total : (∫ y, label y ∂μ) = μ.real (reduced b z L) := integral_indicator_one set
  have live : b.Published μ := H.visible d
  have x := Stream.read_int h live (mark d z u) m
  have y := Stream.read_int h live (mark d z v) m
  have good : Integrable g μ := x.sub y
  have each (a : Ω) : (L:ℝ)*|g a| ≤ m*(B+L*label a) := by
    have tag : label a = (if alarm z L (b.collect m a) then 1 else 0) := by
      simp only [label,Set.indicator,reduced,Set.mem_setOf_eq,Pi.one_apply,m]
    rw [tag]
    exact pointwise h inside eq (b.collect m a)
  have bound := integral_mono (good.abs.const_mul L)
    (((integrable_const B).add (ind.const_mul L)).const_mul m) each
  rw [integral_const_mul,integral_const_mul,integral_add' (integrable_const B) (ind.const_mul L),
    integral_const,probReal_univ,one_smul,integral_const_mul,total] at bound
  have shrunk := norm_integral_le_integral_norm (μ:=μ) g
  simp only [Real.norm_eq_abs] at shrunk
  have tested := (mul_le_mul_of_nonneg_left shrunk (Nat.cast_nonneg L (α:=ℝ))).trans bound
  have id : (∫ y, g y ∂μ) = m*(H.value (width d j) u - H.value (width d j) v) := by
    unfold g
    rw [integral_sub x y,Stream.linear h live,Stream.linear h live,← mul_sub,
      ← integral_sub (Stream.once h live _) (Stream.once h live _)]
    exact congrArg ((m:ℝ)*·) (contrast h H (short inside) eq)
  have pos : 0 < (m:ℝ) := by unfold m steps; positivity
  rw [id,abs_mul,abs_of_pos pos,mul_left_comm] at tested
  exact le_of_mul_le_mul_left tested pos

#print axioms D0.Origin.OneReader.quiet
#print axioms D0.Origin.OneReader.at_most
#print axioms D0.Origin.OneReader.pointwise
#print axioms D0.Origin.OneReader.cost_of_imbalance
end D0.Origin.OneReader
