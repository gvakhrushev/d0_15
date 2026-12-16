import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset

/-! A nonzero work fibre survives a sequence of reduced permutations and births.
    Scalar checks for comparing two signed implementations of the same word. -/
namespace D0ForbiddenOutput

section
variable {F : Type} [Field F]

theorem reduced_column {p x y : F} (unit : x^2+p*y^2 = 1)
    (mono : x = 0 ∨ y = 0) :
    (x = 0 ∧ y ≠ 0) ∨ (y = 0 ∧ x ≠ 0) := by
  have h : ¬ (x = 0 ∧ y = 0) := by
    rintro ⟨rfl,rfl⟩
    simp at unit
  rcases mono with hx|hy
  · exact Or.inl ⟨hx, fun hy => h ⟨hx, hy⟩⟩
  · exact Or.inr ⟨hy, fun hx => h ⟨hx, hy⟩⟩

theorem powers_closed {p x y s t : F}
    (h : x = 0 ∨ y = 0) (k : s = 0 ∨ t = 0) :
    x*s-p*y*t = 0 ∨ x*t+y*s = 0 := by
  rcases h with h|h <;> rcases k with k|k <;> simp [h,k]

end

/-- Work spaces may grow. Each row has a parent with an injective spin map. -/
theorem full_support {A : ℕ → Type} {S : Type} [Zero S]
    (v : (k : ℕ) → A k → S)
    (src : (k : ℕ) → A (k+1) → A k)
    (f : (k : ℕ) → A (k+1) → S → S)
    (step : ∀ k i, v (k+1) i = f k i (v k (src k i)))
    (inj : ∀ k i, Function.Injective (f k i))
    (fix : ∀ k i, f k i 0 = 0)
    (born : ∀ i, v 0 i ≠ 0) : ∀ k i, v k i ≠ 0 := by
  intro k
  induction k with
  | zero => exact born
  | succ k ih =>
    intro i h
    exact ih (src k i) (inj k i (by rw [← step, h, fix]))

theorem denominator_gap {p x y : ℝ} (hp : 0 < p) (eq : p+p^2=1)
    (norm : x^2+p*y^2=1) (hx : 0 < x) (hy : 0 < y)
    (bx : x ≤ p) (by' : y ≤ 1) : x=p ∧ y=1 := by
  have h : y^2 ≤ 1 := by nlinarith
  have g := mul_le_mul_of_nonneg_left h hp.le
  have q : x=p := by nlinarith
  have w : y^2 = 1 := by
    rw [q] at norm
    exact mul_left_cancel₀ hp.ne' (by nlinarith : p*y^2=p*1)
  exact ⟨q, by nlinarith⟩

theorem equal_visits (r z v : ℝ) :
    (r+z)/2+(r-z)/2 = r ∧ (1-r+v)/2+(1-r-v)/2 = 1-r ∧
    (r+z)/2-(r-z)/2 = z ∧ (1-r+v)/2-(1-r-v)/2 = v := by
  repeat' constructor
  all_goals ring

theorem conjugate_step (p x y : ℝ) :
    (-p*x-p*y)^2+p*(x-p*y)^2 = (p^2+p)*(x^2+p*y^2) := by ring

theorem visibility_loss {ι : Type} [Fintype ι] (a f g : ι → ℝ)
    (c : ℝ) (h : ∀ i, c * a i ≤ f i - g i) (heat : ℝ) :
    c * ∑ i, a i ≤ (heat + ∑ i, f i) - (heat + ∑ i, g i) := by
  have hh := Finset.sum_le_sum (s := Finset.univ) (fun i _ => h i)
  rw [Finset.sum_sub_distrib, ← Finset.mul_sum] at hh
  linarith

end D0ForbiddenOutput
