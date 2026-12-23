import D0PhiBalance

/-! Algebraic enumeration of two inputs. This is not an assumption
about the empirical frequency of the two observers' choices. -/
namespace D0.PhiTest
noncomputable section
open scoped Classical

def tell (f : ℕ → Prop) (z : ℕ) : ℝ := if f z then 1 else 0
def yes (n : ℕ) (f : ℕ → Prop) := avg n (tell f)
def mismatch (n : ℕ) (f : ℕ → Prop) := 2 * yes n f * (1 - yes n f)

theorem yes_bounds (n : ℕ) (f : ℕ → Prop) : 0 ≤ yes n f ∧ yes n f ≤ 1 := by
  refine ⟨avg_lower _ _ (fun z _ => ?_),le_trans
    (avg_le _ _ (fun _ => 1) (fun z _ => ?_)) (avg_const _ _).le⟩ <;>
    unfold tell <;> split <;> norm_num

theorem zero_enough (n : ℕ) (f : ℕ → Prop) (eq : f 0) : p^2 ≤ yes (2*n) f := by
  have h : 1 ≤ yes (2*n) f + tailMass (2*n) 2 := by
    rw [yes,tailMass,← avg_add]
    refine avg_lower _ _ fun z hz => ?_
    have u : z = 0 ∨ 2 ≤ z := by unfold can at hz; omega
    rcases u with rfl|le
    · simp [tell,eq,above]
    · simp only [above,if_pos le,tell]; split <;> norm_num
  linarith [geometric_tail (2*n) 1,split]

theorem pair_sum (n : ℕ) (f : ℕ → Prop) :
    mismatch n f = ∑ w : Word n, ∑ v : Word n, weight w * weight v *
      if (f (walk n w) ↔ f (walk n v)) then (0:ℝ) else 1 := by
  let a := fun w : Word n => weight w * tell f (walk n w)
  have calcPair (w v : Word n) :
      weight w * weight v * (if (f (walk n w) ↔ f (walk n v)) then (0:ℝ) else 1) =
      a w * (weight v - a v) + (weight w - a w) * a v := by
    by_cases u : f (walk n w) <;> by_cases t : f (walk n v) <;>
      simp [a,tell,u,t]
  have sumA : ∑ w, a w = yes n f := (actual_average n (tell f)).symm
  rw [mismatch]
  simp only [calcPair,Finset.sum_add_distrib,← Finset.mul_sum,← Finset.sum_mul,
    Finset.sum_sub_distrib,sumA,unit_mass]
  ring

theorem identical_replays (n : ℕ) (f : ℕ → Prop) :
    (∑ w : Word n, weight w *
      if (f (walk n w) ↔ f (walk n w)) then (0:ℝ) else 1) = 0 := by simp

theorem all_answer (n : ℕ) (f : ℕ → Prop) (ok : ∀ z, can n z → f z) :
    mismatch n f = 0 := by
  rw [pair_sum]
  exact Finset.sum_eq_zero fun w _ => Finset.sum_eq_zero fun v _ => by
    simp [ok _ (attainable _ w),ok _ (attainable _ v)]

/-- If the weighted difference is small, at least one of the old
submissions worked at a large displacement. No monotonicity of the
instrument, no fixed value of the common answer and no limit law
for the random walk enter the proof. -/
theorem large_test {n b : ℕ} (f : ℕ → Prop) (eq : f 0) (enough : b ≤ 2*n)
    (small : mismatch (2*n) f < 2 * p^2 * (p^2)^b) :
    ∃ w : Word (2*n), b ≤ walk _ w ∧ f (walk _ w) := by
  by_contra bad
  have upper : tailMass (2*n) b + yes (2*n) f ≤ 1 := by
    rw [tailMass,yes,← avg_add,actual_average,← unit_mass (2*n)]
    apply Finset.sum_le_sum
    intro w _
    refine mul_le_of_le_one_right (positive_weight w).le ?_
    by_cases h : b ≤ walk (2*n) w
    · have h' : ¬f (walk _ w) := fun x => bad ⟨w,h,x⟩
      simp [above,tell,h,h']
    · simp only [above,if_neg h,zero_add,tell]; split <;> norm_num
  have e := escape (2*n) b enough
  exact (not_le_of_gt small) (mul_le_mul
    (mul_le_mul_of_nonneg_left (zero_enough n f eq) (by norm_num))
    (by linarith : (p^2)^b ≤ 1 - yes (2*n) f)
    (by positivity) (by have := (yes_bounds (2*n) f).1; positivity))

theorem unanimous {n : ℕ} (f : ℕ → Prop) (eq : f 0) :
    mismatch (2*n) f = 0 ↔ ∀ w : Word (2*n), f (walk _ w) := by
  constructor
  · intro h w
    have pos : 0 < yes (2*n) f :=
      lt_of_lt_of_le (pow_pos p_pos _) (zero_enough _ f eq)
    have all : yes (2*n) f = 1 := by
      have u := (mul_eq_zero.mp h).resolve_left (ne_of_gt (show 0 < 2 * yes (2*n) f by positivity))
      exact (sub_eq_zero.mp u).symm
    by_contra bad
    have lt : yes (2*n) f < 1 := by
      rw [yes,actual_average,← unit_mass (2*n)]
      apply Finset.sum_lt_sum
      · intro v _
        exact mul_le_of_le_one_right (positive_weight v).le (by unfold tell; split <;> norm_num)
      · exact ⟨w,Finset.mem_univ _,by simpa [tell,bad] using positive_weight w⟩
    exact lt.ne all
  · intro all
    rw [pair_sum]
    exact Finset.sum_eq_zero fun w _ => Finset.sum_eq_zero fun v _ => by
      simp [all w,all v]

end
end D0.PhiTest
