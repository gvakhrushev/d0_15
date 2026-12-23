import D0PhiJoint

/-! The allocator of §7.7у that reduces an existing imbalance on A.
At zero either choice gives absolute imbalance one. Each sign of the
assignment remains available and every actual word keeps its full mass. -/
namespace D0.PhiTest
open D0.M1Test

def fall (z : ℕ) : ℕ := if z = 0 then 1 else z-1

def walk : (n : ℕ) → Word n → ℕ
  | 0, _ => 0
  | n+1, w =>
    let z := walk n (fun i => w i.castSucc)
    if w (Fin.last n) then z+1 else fall z

def can (n z : ℕ) := z ≤ n ∧ z % 2 = n % 2

theorem options {n z : ℕ} (g : can n z) :
    can (n+1) (fall z) ∧ can (n+1) (z+1) := by
  unfold can at *
  unfold fall
  split <;> omega

theorem attainable (n : ℕ) (w : Word n) : can n (walk n w) := by
  induction n with
  | zero => exact ⟨le_refl _,rfl⟩
  | succ n ih =>
    have h := options (ih (fun i => w i.castSucc))
    rw [walk]
    split
    · exact h.2
    · exact h.1

noncomputable section

def weight {n : ℕ} (w : Word n) := ∏ i, letterWeight p (w i)

theorem positive_weight {n : ℕ} (w : Word n) : 0 < weight w := by
  have := p_pos
  exact Finset.prod_pos fun i _ => by unfold letterWeight; split <;> positivity

def avg : ℕ → (ℕ → ℝ) → ℝ
  | 0,f => f 0
  | n+1,f => p * avg n (fun z => f (fall z)) + p^2 * avg n (fun z => f (z+1))

theorem actual_average (n : ℕ) (f : ℕ → ℝ) :
    avg n f = ∑ w : Word n, weight w * f (walk n w) := by
  induction n generalizing f with
  | zero => simp [avg,weight,walk,Word]
  | succ n ih =>
    rw [avg,ih,ih,← Equiv.sum_comp (Fin.snocEquiv (fun _ : Fin (n+1) => Bool)),
      Fintype.sum_prod_type,Fintype.sum_bool,add_comm]
    simp only [Finset.mul_sum]
    congr 1 <;> apply Finset.sum_congr rfl <;> intro w _ <;>
      simp [Fin.snocEquiv,weight,Fin.prod_univ_castSucc,walk,letterWeight] <;> ring

theorem avg_const (n : ℕ) (r : ℝ) : avg n (fun _ => r) = r := by
  induction n with
  | zero => rfl
  | succ n ih => rw [avg,ih,← add_mul,split,one_mul]

theorem unit_mass (n : ℕ) : ∑ w : Word n, weight w = 1 := by
  simpa using (actual_average n (fun _ => 1)).symm.trans (avg_const n 1)

theorem avg_le (n : ℕ) (f g : ℕ → ℝ) (h : ∀ z, can n z → f z ≤ g z) :
    avg n f ≤ avg n g := by
  rw [actual_average,actual_average]
  exact Finset.sum_le_sum fun w _ =>
    mul_le_mul_of_nonneg_left (h _ (attainable _ w)) (positive_weight w).le

theorem avg_add (n : ℕ) (f g : ℕ → ℝ) :
    avg n (fun i => f i + g i) = avg n f + avg n g := by
  simp only [actual_average,mul_add,Finset.sum_add_distrib]

theorem avg_lower (n : ℕ) (f : ℕ → ℝ) {r : ℝ} (h : ∀ z, can n z → r ≤ f z) :
    r ≤ avg n f := (avg_const _ _).symm.le.trans (avg_le n _ f h)

def above (b z : ℕ) : ℝ := if b ≤ z then 1 else 0
def tailMass (n b : ℕ) := avg n (above b)

theorem tail_unit (n b : ℕ) : 0 ≤ tailMass n b ∧ tailMass n b ≤ 1 := by
  refine ⟨avg_lower _ _ (fun z _ => ?_),le_trans
    (avg_le _ _ (fun _ => 1) (fun z _ => ?_)) (avg_const _ _).le⟩ <;>
    unfold above <;> split <;> norm_num

theorem tail_step (n b : ℕ) :
    tailMass (n+1) (b+2) = p * tailMass n (b+3) + p^2 * tailMass n (b+1) := by
  have f (z : ℕ) : above (b+2) (fall z) = above (b+3) z := by
    have : b+2 ≤ fall z ↔ b+3 ≤ z := by unfold fall; split <;> omega
    simp only [above,this]
  have g (z : ℕ) : above (b+2) (z+1) = above (b+1) z := by
    simp only [above,Nat.succ_le_succ_iff]
  simp only [tailMass,avg,f,g]

/-- Uniform geometric upper tail. At an even time the only possible
value smaller than two is exactly zero. -/
theorem geometric_tail (n b : ℕ) : tailMass n (b+1) ≤ p^b := by
  have pos := p_pos
  induction n generalizing b with
  | zero => simp [tailMass,avg,above]; positivity
  | succ n ih =>
    cases b with
    | zero => simpa using (tail_unit (n+1) 1).2
    | succ b =>
      rw [tail_step]
      apply (add_le_add (mul_le_mul_of_nonneg_left (ih (b+2)) pos.le)
        (mul_le_mul_of_nonneg_left (ih b) (sq_nonneg p))).trans
      exact le_of_eq (by
        calc
          _ = p^(b+1) * (p^2+p) := by ring
          _ = _ := by rw [add_comm (p^2),split,mul_one])

/-- A lower tail using only the final b choices of the same allocation. -/
theorem escape (n b : ℕ) (big : b ≤ n) : (p^2)^b ≤ tailMass n b := by
  induction b generalizing n with
  | zero =>
    have h : above 0 = fun _ => 1 := by funext z; simp [above]
    rw [pow_zero,tailMass,h,avg_const]
  | succ b ih =>
    cases n with
    | zero => omega
    | succ n =>
      rw [tailMass,avg,pow_succ']
      have u (z : ℕ) : above (b+1) (z+1) = above b z := by
        simp only [above,Nat.succ_le_succ_iff]
      simp only [u]
      refine (mul_le_mul_of_nonneg_left (ih n (by omega)) (sq_nonneg p)).trans
        (le_add_of_nonneg_left ?_)
      exact mul_nonneg p_pos.le (avg_lower n _ (fun _ _ => by unfold above; split <;> norm_num))

end
end D0.PhiTest
