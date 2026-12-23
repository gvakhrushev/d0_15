import Mathlib.NumberTheory.Real.GoldenRatio
import GRFinish

/-! The three *actual* feedback eigenvalues. A real equality at integer
multiplicities has an exact certificate with no numerical logarithms. -/
namespace D0.Independent.Toll
noncomputable section

def p : ℝ := -Real.goldenConj
def other : ℝ := -1 - p
def scale : ℝ := 1048576
def num (r : ℝ) (k : ℕ) := scale - r^(2*k)
def J (k : ℕ) := -Real.log (1 - (2:ℝ)^(-(20:ℤ)) * p^(2*k))

theorem pos : 0 < p := neg_pos.mpr Real.goldenConj_neg
theorem short : p < 1 := by unfold p; linarith [Real.neg_one_lt_goldenConj]
theorem root : p^2 + p = 1 := by unfold p; nlinarith only [Real.goldenConj_sq]

theorem positive (k : ℕ) : 0 < num p k := by
  have hp := pow_le_one₀ pos.le short.le (n := 2*k)
  unfold num scale
  linarith

theorem amount (k : ℕ) : J k = Real.log scale - Real.log (num p k) := by
  have h : 1 - (2:ℝ)^(-(20:ℤ)) * p^(2*k) = num p k / scale := by
    unfold num scale
    norm_num
    ring
  rw [J,h,Real.log_div (positive k).ne' (by unfold scale; norm_num)]
  ring

def pair (x y : ℝ) := ∃ a b : ℤ, x = a + b*p ∧ y = a + b*other

theorem pair.unique {x y z : ℝ} (a : pair x y) (b : pair x z) : y = z := by
  obtain ⟨i,j,rfl,rfl⟩ := a
  obtain ⟨k,l,h,rfl⟩ := b
  have e : j = l := by
    by_contra ne
    have d : (j:ℝ) - l ≠ 0 := sub_ne_zero.mpr (by exact_mod_cast ne)
    apply Real.goldenConj_irrational.neg.ne_rat (((k:ℚ)-i)/(j-l))
    change p = _
    push_cast
    rw [eq_div_iff d]
    linarith
  rw [e] at h ⊢
  linarith

theorem pair.mul {x y u v : ℝ} (a : pair x y) (b : pair u v) : pair (x*u) (y*v) := by
  obtain ⟨i,j,rfl,rfl⟩ := a
  obtain ⟨k,l,rfl,rfl⟩ := b
  refine ⟨i*k+j*l, i*l+j*k-j*l,?_,?_⟩
  · push_cast
    linear_combination (j:ℝ)*l*root
  · push_cast
    unfold other
    linear_combination (j:ℝ)*l*root

theorem pair.pow {x y : ℝ} (h : pair x y) (n : ℕ) : pair (x^n) (y^n) := by
  induction n with
  | zero => exact ⟨1,0,by simp⟩
  | succ n ih => simpa only [pow_succ] using ih.mul h

theorem numerator (k : ℕ) : pair (num p k) (num other k) := by
  have e : pair p other := ⟨0,1,by simp⟩
  obtain ⟨a,b,h,i⟩ := e.pow (2*k)
  refine ⟨1048576-a,-b,?_,?_⟩ <;> unfold num scale <;> push_cast
  · rw [h]
    ring
  · rw [i]
    ring

def A : ℕ := 1099508482049
def B : ℕ := 1099504287745
def C : ℕ := 1099492753409

theorem normOne : num p 1 * num other 1 = (A:ℝ) := by
  unfold num other scale A
  push_cast
  linear_combination (p^2+p+1-2097152) * root

theorem normTwo : num p 2 * num other 2 = (B:ℝ) := by
  unfold num other scale B
  push_cast
  linear_combination ((p^2+p)^3+(p^2+p)^2+(p^2+p)+1-1048576*(2*(p^2+p)+6)) * root

theorem normThree : num p 3 * num other 3 = (C:ℝ) := by
  unfold num other scale C
  push_cast
  linear_combination ((p^2+p)^5+(p^2+p)^4+(p^2+p)^3+(p^2+p)^2+(p^2+p)+1-
    1048576*(2*(p^2+p)^2+11*(p^2+p)+17)) * root

end
end D0.Independent.Toll
