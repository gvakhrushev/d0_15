import ReadAlong

/-!
A sign may be chosen to test either direction of a bias. The
exponential is an auxiliary function for counting bad orders. It is
neither a physical tariff nor an imposed law of motion.
-/
noncomputable section
namespace D0.Origin.Sequence.Plan
open D0.ScenePrice D0.Bias D0.Stationary MeasureTheory Filter

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {s : Zone} {H : HistoryBook μ s} {p r k t : ℝ}
  (m : Plan s)

theorem inequality {w : ℝ} (small : |t| ≤ 1) (bound : |w| ≤ 1) :
    Real.exp (t*w) ≤ 1+t*w+t^2 := by
  have a : |t*w| ≤ |t| := by rw [abs_mul]; exact mul_le_of_le_one_right (abs_nonneg _) bound
  have sq := pow_le_pow_left₀ (abs_nonneg _) a 2
  rw [sq_abs,sq_abs] at sq
  linarith [(abs_le.mp (Real.abs_exp_sub_one_sub_id_le (a.trans small))).2]

theorem moment (h : Scale p r k) (small : |t| ≤ 1) (d : ℕ) (u : Orders d s) :
    ∑ e, weight r 1 (arriving d s u) e * Real.exp (t*(m.out d u e - m.expect r d u)) ≤
      Real.exp (t^2) := by
  let q := weight r 1 (arriving d s u)
  let g (e : Orders 1 (arriving d s u)) := m.out d u e - m.expect r d u
  refine le_trans (b:=∑ e, q e * (1+t*g e+t^2)) (Finset.sum_le_sum fun e _ =>
    mul_le_mul_of_nonneg_left (inequality small (m.deviation h d u e)) (weight_pos h _ _ _).le) ?_
  have all : ∑ e, q e = 1 := weight_sum h _ _
  have zero : ∑ e, q e * g e = 0 := m.centered h d u
  simp only [mul_add,mul_one,Finset.sum_add_distrib,← Finset.sum_mul,mul_left_comm (q _) t,
    ← Finset.mul_sum,all,zero]
  linarith [Real.add_one_le_exp (t^2)]

def factor (r t : ℝ) : Process s :=
  fun d u => Real.exp (t*m.difference r d u - t^2*m.calls d u)

theorem enough (h : Scale p r k) (small : |t| ≤ 1) : funded r (m.factor r t) := by
  refine ⟨fun _ _ => (Real.exp_pos _).le,fun d u => ?_⟩
  by_cases on : m.choose d u
  · have update (e : Orders 1 (arriving d s u)) :
        m.factor r t (d+1) (attach d s u e) =
        Real.exp (t*(m.out d u e - m.expect r d u)) *
          (Real.exp (t*m.difference r d u - t^2*m.calls d u) / Real.exp (t^2)) := by
      unfold factor
      rw [m.update,if_pos on,← Real.exp_sub,← Real.exp_add]
      unfold calls
      rw [push,if_pos on]
      congr 1
      ring
    simp_rw [update,← mul_assoc]
    rw [← Finset.sum_mul]
    refine (mul_le_mul_of_nonneg_right (m.moment h small d u) (by positivity)).trans ?_
    rw [mul_div_cancel₀ _ (Real.exp_pos _).ne']
    exact le_rfl
  · have update (e : Orders 1 (arriving d s u)) :
        m.factor r t (d+1) (attach d s u e) = m.factor r t d u := by
      unfold factor calls
      rw [m.update,push,if_neg on,if_neg on,add_zero,add_zero]
    simp_rw [update]
    rw [← Finset.sum_mul,weight_sum h,one_mul]

def exceeded (H : HistoryBook μ s) (r t B : ℝ) (d : ℕ) (u : Orders d s) :=
  {y | y ∈ (H.frame d).named s u ∧ ∃ j ≥ d, ∃ w, y ∈ (H.frame j).named s w ∧
    B ≤ t*(m.difference r j w - m.difference r d u) - t^2*(m.calls j w - m.calls d u)}

theorem optional (h : Scale p r k) (fair : H.Fair) (small : |t| ≤ 1)
    (B : ℝ) (d : ℕ) (u : Orders d s) :
    Real.exp B * μ.real (m.exceeded H r t B d u) ≤ H.value d u := by
  have pos : 0 < m.factor r t d u := Real.exp_pos _
  have sub : m.exceeded H r t B d u ⊆
      ever H (m.factor r t) (Real.exp B * m.factor r t d u) d u := by
    rintro y ⟨hit,j,lo,w,seen,win⟩
    refine ⟨hit,j,lo,w,seen,?_⟩
    unfold factor
    rw [← Real.exp_add,Real.exp_le_exp]
    linarith
  apply le_of_mul_le_mul_right _ pos
  rw [mul_right_comm]
  have level := mul_pos (Real.exp_pos B) pos
  exact (mul_le_mul_of_nonneg_left (measureReal_mono sub) level.le).trans
    (maximal h fair (m.enough h small) level d u)

#print axioms D0.Origin.Sequence.Plan.inequality
#print axioms D0.Origin.Sequence.Plan.moment
#print axioms D0.Origin.Sequence.Plan.enough
#print axioms D0.Origin.Sequence.Plan.optional
end D0.Origin.Sequence.Plan
