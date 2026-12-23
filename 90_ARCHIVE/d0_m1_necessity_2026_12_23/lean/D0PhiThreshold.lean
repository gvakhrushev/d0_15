import D0PhiRobust

/-! Exact limiting raw disagreement when the instrument eventually
serves exactly 0,2,...,2m at even lengths. This also tests the
strictness of the bound 2 p^5. No normal approximation is needed. -/
namespace D0.PhiTest
open Filter Topology
noncomputable section

def rootP := Real.sqrt p
def contraction := 2*p*rootP

theorem contraction_lt : 0 < contraction ∧ contraction < 1 := by
  have pos := p_pos
  have e : 0 < rootP := Real.sqrt_pos.mpr pos
  have a : contraction^2 = 4*p^3 := by
    rw [contraction,mul_pow,rootP,Real.sq_sqrt pos.le]
    ring
  have b : 0 < contraction := by unfold contraction; positivity
  exact ⟨b,by nlinarith [gold_decay]⟩

theorem deficit (n b : ℕ) (same : (b+1)%2 = n%2) :
    p^b - tailMass n (b+1) ≤ rootP^b * contraction^n := by
  have pos := p_pos
  have d : rootP^2 = p := Real.sq_sqrt pos.le
  have e : 0 < rootP := Real.sqrt_pos.mpr pos
  induction n generalizing b with
  | zero =>
    rw [pow_zero,mul_one]
    have le : p ≤ rootP := by nlinarith [p_bounds.2]
    exact (sub_le_self _ (tail_unit 0 _).1).trans (pow_le_pow_left₀ pos.le le _)
  | succ n ih =>
    cases b with
    | zero =>
      have full : 1 ≤ tailMass (n+1) 1 := by
        apply avg_lower
        intro z hit
        have one : 1 ≤ z := by unfold can at hit; omega
        simp [above,one]
      have h := contraction_lt.1
      rw [pow_zero,pow_zero,one_mul]
      exact (sub_nonpos.mpr full).trans (by positivity)
    | succ b =>
      rw [tail_step]
      calc
        _ = p * (p^(b+2)-tailMass n (b+3)) + p^2 * (p^b-tailMass n (b+1)) := by
          linear_combination -(p^(b+1)) * split
        _ ≤ p * (rootP^(b+2)*contraction^n) + p^2 * (rootP^b*contraction^n) :=
          add_le_add (mul_le_mul_of_nonneg_left (ih (b+2) (by omega)) pos.le)
            (mul_le_mul_of_nonneg_left (ih b (by omega)) (sq_nonneg p))
        _ = rootP^(b+1)*contraction^(n+1) := by
          rw [pow_succ contraction,show contraction = 2*p*rootP from rfl]
          linear_combination -(p * rootP^b * (2*p*rootP)^n) * d

theorem exact_tail (m : ℕ) :
    Tendsto (fun n => tailMass (2*n) (2*m+2)) atTop (𝓝 (p^(2*m+1))) := by
  have hi := (tendsto_pow_atTop_nhds_zero_of_lt_one contraction_lt.1.le
    contraction_lt.2).comp (tendsto_atTop_mono (fun n => show n ≤ 2*n by omega) tendsto_id)
  have low := (tendsto_const_nhds (x := p^(2*m+1))).sub (hi.const_mul (rootP^(2*m+1)))
  rw [mul_zero,sub_zero] at low
  exact tendsto_of_tendsto_of_tendsto_of_le_of_le low tendsto_const_nhds
    (fun n => sub_le_comm.mp (deficit (2*n) (2*m+1) (by omega)))
    (fun n => geometric_tail (2*n) (2*m+1))

def untilStep (m z : ℕ) := z ≤ 2*m

theorem feedback_limit (m : ℕ) :
    Tendsto (fun n => yes (2*n) (untilStep m)) atTop (𝓝 (1-p^(2*m+1))) := by
  apply (tendsto_const_nhds.sub (exact_tail m)).congr'
  apply Eventually.of_forall
  intro n
  have all : yes (2*n) (untilStep m) + tailMass (2*n) (2*m+2) = 1 := by
    rw [yes,tailMass,← avg_add,actual_average,← unit_mass (2*n)]
    apply Finset.sum_congr rfl
    intro w _
    have h : ¬ walk (2*n) w ≤ 2*m ↔ 2*m+2 ≤ walk (2*n) w := by
      have b := (attainable _ w).2
      omega
    by_cases a : walk (2*n) w ≤ 2*m
    · simp [tell,untilStep,above,a,mt h.mpr (not_not.mpr a)]
    · simp [tell,untilStep,above,a,h.mp a]
  exact sub_eq_of_eq_add all.symm

theorem fixed_limit (m : ℕ) :
    Tendsto (fun n => fixedYes (2*n) (untilStep m)) atTop (𝓝 0) := by
  have pos := p_pos
  have limit := (tendsto_pow_atTop_nhds_zero_of_lt_one (by positivity) gold_decay).comp
    (tendsto_atTop_mono (fun n => show n ≤ 2*n by omega) tendsto_id)
  have f := (limit.div_const (p^(2*m))).sqrt
  rw [zero_div,Real.sqrt_zero] at f
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le tendsto_const_nhds f ?_ ?_
  · intro n
    exact Finset.sum_nonneg fun w _ => mul_nonneg (positive_weight w).le
      (by unfold tell; split <;> norm_num)
  · intro n
    apply Real.le_sqrt_of_sq_le
    exact (le_div_iff₀ (by positivity : 0 < p^(2*m))).mpr
      (fixed_small (2*n) (2*m) _ (fun _ h => h))

theorem swap_upper (n : ℕ) (f : ℕ → Prop) :
    swapMass n f ≤ 2 * p^3 * (yes n f + fixedYes n f) := by
  have pos := p_pos
  apply mul_le_mul_of_nonneg_left _ (by positivity : (0:ℝ) ≤ 2*p^3)
  rw [fixedYes,yes,actual_average,← Finset.sum_add_distrib]
  apply Finset.sum_le_sum
  intro w _
  rw [← mul_add]
  refine mul_le_mul_of_nonneg_left ?_ (positive_weight w).le
  by_cases a : f (plain w) <;> by_cases b : f (walk _ w) <;> simp [a,b,tell]

theorem exchange_value (m : ℕ) :
    Tendsto (fun n => swapMass (2*n) (untilStep m)) atTop (𝓝 (2*p^3 * (1-p^(2*m+1)))) := by
  have low := ((feedback_limit m).sub (fixed_limit m)).const_mul (2*p^3)
  have high := ((feedback_limit m).add (fixed_limit m)).const_mul (2*p^3)
  rw [sub_zero] at low
  rw [add_zero] at high
  exact tendsto_of_tendsto_of_tendsto_of_le_of_le low high
    (fun _ => swap_lower _ _) (fun _ => swap_upper _ _)

theorem tight :
    Tendsto (fun n => swapMass (2*n) (untilStep 0)) atTop (𝓝 (2*p^5)) := by
  have h : 1 - p = p^2 := by linarith [split]
  convert exchange_value 0 using 2
  rw [show 2*0+1 = (1:ℕ) by decide,pow_one,h]
  ring

end
end D0.PhiTest
