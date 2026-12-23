import IntegerFees

/-! A *single* one-step scalar, with actual integer multiplicities.
For zero total count the coefficient map to Z[p] is unimodular.
The height factor in the finite precision statement is essential. -/
namespace D0.Independent.Toll
noncomputable section

def power (i j k : ℤ) : ℝ := i*p^2 + j*p^4 + k*p^6
def reversed (i j k : ℤ) : ℝ := i*other^2 + j*other^4 + k*other^6
def height (i j k : ℤ) : ℝ := |(i:ℝ)| + |(j:ℝ)| + |(k:ℝ)|
def U (i j k : ℤ) := i + 2*j + 5*k
def V (i j k : ℤ) := -i - 3*j - 8*k

theorem powers (x : ℝ) (h : x^2 + x = 1) :
    x^2 = 1-x ∧ x^4 = 2-3*x ∧ x^6 = 5-8*x := by
  refine ⟨by linarith,?_,?_⟩
  · linear_combination (x^2-x+2)*h
  linear_combination (x^4-x^3+2*x^2-3*x+5)*h

theorem value (i j k : ℤ) : power i j k = U i j k + (V i j k : ℝ)*p := by
  obtain ⟨a,b,c⟩ := powers p root
  rw [power,a,b,c]
  unfold U V
  push_cast
  ring

theorem dual (i j k : ℤ) : reversed i j k = U i j k + (V i j k : ℝ)*other := by
  obtain ⟨a,b,c⟩ := powers other (by unfold other; nlinarith only [root])
  rw [reversed,a,b,c]
  unfold U V
  push_cast
  ring

theorem precise {u v : ℤ} (e : (u:ℝ) + (v:ℝ)*p = 0) : u = 0 ∧ v = 0 := by
  by_cases z : v = 0
  · simp [z] at e
    exact ⟨e,z⟩
  exfalso
  apply Real.goldenConj_irrational.neg.ne_rat (-(u:ℚ)/v)
  change p = _
  push_cast
  rw [eq_div_iff (by exact_mod_cast z : (v:ℝ) ≠ 0)]
  linarith

theorem recover_power {i j k : ℤ} (size : i+j+k = 0) (e : power i j k = 0) :
    i = 0 ∧ j = 0 ∧ k = 0 := by
  rw [value] at e
  have h := precise e
  unfold U V at h
  omega

theorem recover_dual {i j k : ℤ} (size : i+j+k = 0) (e : reversed i j k = 0) :
    i = 0 ∧ j = 0 ∧ k = 0 := by
  rw [dual,other] at e
  have h : ((U i j k - V i j k : ℤ):ℝ) + ((-V i j k : ℤ):ℝ)*p = 0 := by
    push_cast
    linarith
  have g := precise h
  unfold U V at g
  omega

theorem same_zero {i j k : ℤ} (size : i+j+k = 0) :
    power i j k = 0 ↔ bill i j k = 0 := by
  constructor
  · intro e
    obtain ⟨rfl,rfl,rfl⟩ := recover_power size e
    simp [bill]
  intro e
  obtain ⟨rfl,rfl,rfl⟩ := signed_counts size e
  simp [power]

theorem integral (i j k : ℤ) :
    power i j k * reversed i j k =
    ((U i j k ^ 2 - U i j k * V i j k - V i j k ^ 2 : ℤ):ℝ) := by
  rw [value,dual,other]
  push_cast
  linear_combination -(V i j k:ℝ)^2*root

theorem size_bound {i j k : ℤ} (s : i+j+k = 0) :
    |reversed i j k| ≤ 8 * height i j k := by
  have e : (i:ℝ) + j + k = 0 := by exact_mod_cast s
  have h : p < 5/8 := by nlinarith only [root,pos]
  have t : reversed i j k = (p-8)*i + (3*p-5)*j + (3+8*p)*k := by
    rw [dual,other]
    unfold U V
    push_cast
    linear_combination 10*e
  rw [t,height,mul_add,mul_add]
  refine (abs_add_le _ _).trans (add_le_add ((abs_add_le _ _).trans (add_le_add ?_ ?_)) ?_) <;>
    rw [abs_mul] <;> apply mul_le_mul_of_nonneg_right _ (abs_nonneg _) <;>
    rw [abs_le] <;> constructor <;> linarith only [h,pos]

theorem resolution {i j k : ℤ} (size : i+j+k = 0) :
    bill i j k = 0 ↔ |power i j k| * (8 * height i j k) < 1 := by
  rw [← same_zero size]
  constructor
  · intro e
    simp [e]
  intro reading
  by_contra ne
  have nz : reversed i j k ≠ 0 := by
    intro e
    obtain ⟨rfl,rfl,rfl⟩ := recover_dual size e
    simp [power] at ne
  have m := (mul_le_mul_of_nonneg_left (size_bound size) (abs_nonneg _)).trans_lt reading
  rw [← abs_mul,integral] at m
  have d := mul_ne_zero ne nz
  rw [integral] at d
  have t : ∀ z : ℤ, (z:ℝ) ≠ 0 → (1:ℝ) ≤ |(z:ℝ)| := by
    intro z h
    have h' : z ≠ 0 := by exact_mod_cast h
    have strict := abs_pos.mpr h'
    have u : (1:ℤ) ≤ |z| := by omega
    exact_mod_cast u
  exact (t _ d).not_gt m

end
end D0.Independent.Toll
