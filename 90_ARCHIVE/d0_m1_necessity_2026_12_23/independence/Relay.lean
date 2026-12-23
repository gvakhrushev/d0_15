import Minimax

/-! A compatible test on two letters is a bounded difference of response
probabilities. Nonzero at any issue suffices. No uniform survival factor is
assumed, and no chosen microscopic answer has to be repeated exactly. -/
namespace D0.Independent.Relay
open Filter Topology
noncomputable section

/-- The sign can be changed on arrival. The probabilities can be chosen
symmetrically as (1+y)/2 and (1-y)/2. Only a sufficiently late cut counts. -/
def remembers (a : ℕ → ℝ) :=
  ∃ k : ℕ, ∃ y : ℕ → ℝ, y 0 ≠ 0 ∧ (∀ n, |y n| ≤ 1) ∧
    ∀ n, y n = a (n+k) * y (n+1)

/-- No ordinary two-input stochastic readout can have a larger difference.
a is the signed difference of the two rows of the binary transition. -/
def pull (a : ℝ) (f : Bool → ℝ) (b : Bool) :=
  ((1+a)*f b + (1-a)*f (!b))/2

theorem difference (a : ℝ) (f : Bool → ℝ) :
    pull a f false - pull a f true = a*(f false - f true) := by
  simp [pull]
  ring

def test (a : ℕ → ℝ) :=
  ∃ k : ℕ, ∃ f : ℕ → Bool → ℝ, f 0 false ≠ f 0 true ∧
    (∀ n i, f n i ∈ Set.Icc (0 : ℝ) 1) ∧
    ∀ n i, f n i = pull (a (n+k)) (f (n+1)) i

theorem old_question (a : ℕ → ℝ) : test a ↔ remembers a := by
  constructor
  · rintro ⟨k,f,ne,p,h⟩
    refine ⟨k,fun n => f n false - f n true,sub_ne_zero.mpr ne,fun n => ?_,fun n => ?_⟩
    · exact abs_le.mpr ⟨by linarith [(p n false).1,(p n true).2],
        by linarith [(p n false).2,(p n true).1]⟩
    · dsimp only
      rw [h n false,h n true,difference]
  · rintro ⟨k,y,ne,p,h⟩
    refine ⟨k,fun n i => (1+(if i then -1 else 1)*y n)/2,?_,fun n i => ?_,fun n i => ?_⟩
    · simp only [Bool.false_eq_true,if_false,if_true]
      intro eq
      exact ne (by linarith)
    · rw [Set.mem_Icc]
      obtain ⟨l,r⟩ := abs_le.mp (p n)
      cases i <;> simp only [Bool.false_eq_true,if_false,if_true] <;>
        constructor <;> linarith
    · dsimp only
      rw [h n]
      cases i <;> simp [pull] <;> ring

theorem necessary {a d : ℕ → ℝ} (nn : ∀ i, 0 ≤ d i)
    (hit : ∀ i, |a i| ≤ 1 - d i) (r : remembers a) : Summable d := by
  obtain ⟨k,y,ne,b,h⟩ := r
  have pos := abs_pos.mpr ne
  have step (n) : |y n| ≤ (1-d (n+k))*|y (n+1)| := by
    rw [h n,abs_mul]
    exact mul_le_mul_of_nonneg_right (hit _) (abs_nonneg _)
  have start (n) : |y 0| ≤ |y n| := by
    induction n with
    | zero => exact le_rfl
    | succ n ih =>
      apply ih.trans (le_trans (step n) _)
      nlinarith only [mul_nonneg (nn (n+k)) (abs_nonneg (y (n+1)))]
  have total (n) : |y 0| * (∑ j ∈ Finset.range n, d (j+k)) ≤ |y n| - |y 0| := by
    induction n with
    | zero => simp
    | succ n ih =>
      rw [Finset.sum_range_succ,mul_add]
      linarith [step n,mul_le_mul_of_nonneg_right (start (n+1)) (nn (n+k))]
  apply (summable_nat_add_iff k).mp
  apply summable_of_sum_range_le (fun i => nn (i+k)) (c := 1/|y 0|)
  intro n
  apply (le_div_iff₀ pos).mpr
  dsimp
  rw [mul_comm]
  linarith [total n,b n]

/-- One tail works for every schedule that respects the same loss budget.
Each threshold is obtained from the sequence, never fixed in advance. -/
theorem enough {a d : ℕ → ℝ} (nn : ∀ i, 0 ≤ d i)
    (safe : ∀ i, 1 - d i ≤ a i) (sum : Summable d) : remembers a := by
  obtain ⟨k,hk⟩ := ((tendsto_sum_nat_add d).eventually
    (gt_mem_nhds (show (0:ℝ) < 1/2 by norm_num))).exists
  have s := (summable_nat_add_iff k).mpr sum
  have tail (n : ℕ) : (∑ j ∈ Finset.range n, d (j+k)) ≤ 1/2 :=
    (s.sum_le_tsum _ (fun _ _ => nn _)).trans hk.le
  let P := fun n => ∏ j ∈ Finset.range n, a (j+k)
  have next (n) : P (n+1) = P n * a (n+k) := Finset.prod_range_succ _ _
  have base (n) : 1 - (∑ j ∈ Finset.range n, d (j+k)) ≤ P n := by
    induction n with
    | zero => simp [P]
    | succ n ih =>
      rw [Finset.sum_range_succ, next]
      have d0 := nn (n+k)
      have t := tail (n+1)
      rw [Finset.sum_range_succ] at t
      have z : 0 ≤ (∑ j ∈ Finset.range n, d (j+k)) :=
        Finset.sum_nonneg fun j _ => nn (j+k)
      have b : 0 ≤ a (n+k) := by linarith [safe (n+k)]
      have b' : 0 ≤ 1 - ∑ j ∈ Finset.range n, d (j+k) := by linarith
      nlinarith only [mul_le_mul_of_nonneg_right ih b,
        mul_le_mul_of_nonneg_left (safe (n+k)) b',mul_nonneg z d0]
  have bound (n) : 1/2 ≤ P n := by linarith [base n,tail n]
  have pos (n) : 0 < P n := by linarith [bound n]
  refine ⟨k,fun n => (1/2)/P n,by norm_num [P],fun n => ?_,fun n => ?_⟩
  · rw [abs_of_pos (div_pos (by norm_num) (pos n)),div_le_iff₀ (pos n),one_mul]
    exact bound n
  · have z : a (n+k) ≠ 0 := by
      intro e
      have w := pos (n+1)
      rw [next,e,mul_zero] at w
      exact lt_irrefl _ w
    have t := (pos n).ne'
    dsimp only
    rw [next]
    field_simp

end
end D0.Independent.Relay
