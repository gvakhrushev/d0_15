import UniqueLaw
import UniformBill

/-!
A finite separation bound for any distribution on the old names,
including zero probabilities. Uses no regularity of a competing policy.
-/
noncomputable section
namespace D0.Origin.Competition
open D0.ScenePrice D0.Bias D0.Bias.EdgeBill D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open D0.Origin.Forecast MeasureTheory Filter
open scoped Topology

variable {p r k : ℝ} {A : Type} [Fintype A]

def excess (p : ℝ) (w c : A → ℝ) := expected w c - Forecast.entropy p w
def distance (w q : A → ℝ) := ∑ e, (Real.sqrt (w e) - Real.sqrt (q e))^2

theorem one_term {x y : ℝ} (hp : 1 < p) (hx : 0 ≤ x) (hy : 0 < y) :
    ((x-y)+(Real.sqrt x - Real.sqrt y)^2)/Real.log p ≤
      x*(-Real.logb p y)+x*Real.logb p x := by
  unfold Real.logb
  rw [← neg_div,mul_div_assoc',mul_div_assoc',← add_div]
  apply (div_le_div_iff_of_pos_right (Real.log_pos hp)).mpr
  rcases hx.eq_or_lt with h|h
  · subst x
    simp [Real.sq_sqrt hy.le]
  have u := Real.sqrt_pos.2 h
  have v := Real.sqrt_pos.2 hy
  have a := Real.log_le_sub_one_of_pos (div_pos v u)
  rw [Real.log_div v.ne' u.ne',Real.log_sqrt hy.le,Real.log_sqrt h.le] at a
  have b := mul_le_mul_of_nonneg_left a h.le
  have prod : x * (Real.sqrt y / Real.sqrt x) = Real.sqrt x * Real.sqrt y := by
    rw [← mul_div_assoc,div_eq_iff u.ne']
    rw [mul_right_comm (Real.sqrt x), ← sq,Real.sq_sqrt h.le]
  rw [mul_sub,mul_sub,prod] at b
  nlinarith [Real.sq_sqrt h.le,Real.sq_sqrt hy.le]

theorem lower {w q c : A → ℝ} (hp : 1 < p) (positive : ∀ e, 0 < q e)
    (total : (∑ e, q e) = 1) (prices : ∀ e, c e = -Real.logb p (q e))
    (law : probability w) :
    distance w q / Real.log p ≤ excess p w c := by
  have bounds (e : A) :
      ((w e - q e)+(Real.sqrt (w e) - Real.sqrt (q e))^2)/Real.log p ≤
        w e*c e+w e*Real.logb p (w e) := by
    rw [prices]
    exact one_term hp (law.1 _) (positive _)
  have sum := Finset.sum_le_sum (s:=Finset.univ) (fun i _ => bounds i)
  rw [← Finset.sum_div,Finset.sum_add_distrib,Finset.sum_sub_distrib,law.2,
    total,sub_self,zero_add,Finset.sum_add_distrib] at sum
  unfold distance excess Forecast.entropy expected
  rw [sub_neg_eq_add]
  exact sum

theorem comparison {w c a : A → ℝ} {b : ℝ} (law : probability w)
    (bound : ∀ e, c e ≤ a e + b) : excess p w c ≤ excess p w a + b := by
  have mul := Finset.sum_le_sum (s:=Finset.univ)
    (fun e _ => mul_le_mul_of_nonneg_left (bound e) (law.1 e))
  simp only [mul_add,Finset.sum_add_distrib,← Finset.sum_mul,law.2,one_mul] at mul
  unfold excess expected
  linarith

#print axioms D0.Origin.Competition.one_term
#print axioms D0.Origin.Competition.lower
#print axioms D0.Origin.Competition.comparison
end D0.Origin.Competition
