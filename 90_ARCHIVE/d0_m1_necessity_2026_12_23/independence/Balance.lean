import Tag

/-! The full dual norm, with both signed probes on different occupied
slots. The independent half-unit cube is used only for the converse.
No smoothness of the entries and no census of limiting patches. -/
namespace D0.Independent.Response
open D0.GRFinish
noncomputable section

variable {s : Stage} (p : Response s)

def main := ∑ i, (-p.weight i * p.x i) • p.coordinate i
def tail := ‖s.gain⁻¹ • p.history‖
def mass := ∑ i, p.weight i * |p.x i|
def tests := ∀ i, ‖p.coordinate i‖ ≤ 1
def free := ∀ f : p.I → ℝ, (∀ i, |f i| ≤ 1/2) →
  ∃ v : s.V, ‖v‖ ≤ 1 ∧ ∀ i, p.coordinate i v = f i

theorem up (tested : p.tests) : ‖s.normalized‖ ≤ p.tail + p.mass := by
  rw [p.expand]
  apply (norm_add_le _ _).trans
  refine add_le_add le_rfl ((norm_sum_le _ _).trans (Finset.sum_le_sum fun i _ => ?_))
  rw [norm_smul,Real.norm_eq_abs,abs_mul,abs_neg,abs_of_pos (p.strict i)]
  exact mul_le_of_le_one_right (mul_nonneg (p.strict i).le (abs_nonneg _)) (tested i)

theorem down (allowed : p.free) : p.mass ≤ 2 * (‖s.normalized‖ + p.tail) := by
  let f := fun i => if p.x i < 0 then (1:ℝ)/2 else -(1:ℝ)/2
  have k (i) : |f i| ≤ 1/2 := by unfold f; split <;> norm_num
  obtain ⟨v,unit,assign⟩ := allowed f k
  have eq : p.main v = p.mass / 2 := by
    simp only [main,ContinuousLinearMap.sum_apply,ContinuousLinearMap.smul_apply,
      smul_eq_mul,assign,mass,Finset.sum_div]
    refine Finset.sum_congr rfl fun i _ => ?_
    unfold f
    split
    next h => rw [abs_of_neg h]; ring
    next h => rw [abs_of_nonneg (not_lt.mp h)]; ring
  have b : p.mass / 2 ≤ ‖p.main‖ := by
    rw [← eq]
    exact (le_abs_self _).trans ((p.main.le_opNorm v).trans
      (mul_le_of_le_one_right (norm_nonneg _) unit))
  have h : p.main = s.normalized - s.gain⁻¹ • p.history := by
    rw [p.expand,add_sub_cancel_left,main]
  rw [h] at b
  exact (div_le_iff₀' (by norm_num : (0:ℝ) < 2)).mp (b.trans (norm_sub_le _ _))

variable (a : Volume p.I p.x)

def scale (i : p.I) :=
  p.weight i * (a.probe i).τ * a.base / (a.probe i).q.last.card

theorem total :
    p.mass * a.base = ∑ i, p.scale a i * Order.H (a.probe i).q := by
  rw [mass,Finset.sum_mul]
  refine Finset.sum_congr rfl fun i _ => ?_
  have g : 0 < ((a.probe i).q.last.card:ℝ) := by exact_mod_cast (a.probe i).last
  rw [scale,div_mul_eq_mul_div,eq_div_iff g.ne']
  linear_combination p.weight i * (a.base:ℝ) * (a.probe i).count

theorem upper {c : ℝ} (h : ∀ i, p.scale a i ≤ c) : p.mass ≤ c * a.load := by
  have g : 0 < (a.base:ℝ) := by exact_mod_cast a.occupied
  rw [Volume.load,← mul_div_assoc,le_div_iff₀ g,p.total a,Volume.shifts,
    Nat.cast_sum,Finset.mul_sum]
  exact Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_right (h i) (Nat.cast_nonneg _)

theorem lower {c : ℝ} (h : ∀ i, c ≤ p.scale a i) : c * a.load ≤ p.mass := by
  have g : 0 < (a.base:ℝ) := by exact_mod_cast a.occupied
  rw [Volume.load,← mul_div_assoc,div_le_iff₀ g,p.total a,Volume.shifts,
    Nat.cast_sum,Finset.mul_sum]
  exact Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_right (h i) (Nat.cast_nonneg _)

end
end D0.Independent.Response
