import Selection
import Vital

/-! A block is a conditional set of free signs, after fixing all
magnitudes. The integer counter itself is tested. No replacement of
the counter by its derivative in the final comparison. -/
namespace D0.Independent.TailTransfer
open Finset
noncomputable section
open scoped Classical

structure Cube (j : ℕ) where
  score : Finset (Fin (2*j)) → ℝ
  radius : ℝ
  room : 0 < radius
  rise : ∀ x y, x ⊆ y → x ≠ y → score x + 2*radius ≤ score y

namespace Cube
variable {j : ℕ} (a : Cube j)

def inside := univ.filter fun x => -a.radius ≤ a.score x ∧ a.score x < a.radius

theorem card : a.inside.card ≤ j.centralBinom := by
  have gap := D0.Selection.window_count a.score (-a.radius) (2*a.radius)
    (mul_pos (by norm_num) a.room) 1 a.inside (fun x hx => ?_) a.rise
  · simpa only [one_mul,Nat.mul_div_cancel_left _ (by decide : 0 < 2),
      Nat.centralBinom] using gap
  obtain ⟨l,r⟩ := (mem_filter.mp hx).2
  exact ⟨l,by push_cast; linarith only [r]⟩

theorem fraction {c : ℝ} (p : 0 ≤ c) (h : 1 ≤ (j+1:ℝ) * c^2) :
    (a.inside.card:ℝ) ≤ 4^j*c := by
  have q : (a.inside.card:ℝ) ≤ (j.centralBinom:ℝ) := by exact_mod_cast a.card
  apply q.trans
  apply le_of_sq_le_sq _ (by positivity)
  apply le_of_mul_le_mul_left _ (by positivity : 0 < (j+1:ℝ))
  refine (D0.Selection.middle_square j).trans ?_
  rw [mul_pow]
  nlinarith only [mul_le_mul_of_nonneg_left h (sq_nonneg ((4:ℝ)^j))]

end Cube

structure Blocks (j : ℕ) where
  W : Type
  [finite : Fintype W]
  weight : W → ℝ
  nonneg : ∀ w, 0 ≤ weight w
  mass : ∑ w, weight w = 1
  ready : W → ℝ
  mean : ℝ
  positive : 0 ≤ mean
  average : ∑ w, weight w * ready w = mean
  variance : (∑ w, weight w * (ready w-mean)^2) ≤ mean
  hit : W → ℝ
  probability : ∀ w, hit w ∈ Set.Icc (0:ℝ) 1
  signs : ∀ w, 2*(j:ℝ) ≤ ready w → ∃ a : Cube j, 4^j * hit w ≤ a.inside.card

attribute [instance] Blocks.finite
namespace Blocks
variable {j : ℕ} (b : Blocks j)

def heard := ∑ w, b.weight w * b.hit w

theorem unit : b.heard ≤ 1 :=
  le_trans (sum_le_sum fun w _ => mul_le_of_le_one_right
    (b.nonneg w) (b.probability w).2) b.mass.le

theorem live : 0 ≤ b.heard :=
  sum_nonneg fun w _ => mul_nonneg (b.nonneg w) (b.probability w).1

theorem count {c : ℝ} (p : 0 ≤ c) (h : 1 ≤ (j+1:ℝ) * c^2) :
    b.mean * (b.heard - c) ≤ 4 * (j+1:ℝ) := by
  by_cases t : b.mean ≤ 4*(j:ℝ)
  · have v := mul_le_of_le_one_right b.positive
      (show b.heard-c ≤ 1 by linarith only [p,b.unit])
    linarith only [v,t]
  have pos : 0 < b.mean := by linarith [Nat.cast_nonneg (α := ℝ) j]
  have one (w : b.W) :
      b.mean^2 * (b.hit w-c) ≤ 4*(b.ready w-b.mean)^2 := by
    rcases le_total (2*(j:ℝ)) (b.ready w) with e|e
    · obtain ⟨a,q⟩ := b.signs w e
      have d := le_of_mul_le_mul_left (q.trans (a.fraction p h)) (by positivity : 0 < (4:ℝ)^j)
      exact (mul_nonpos_of_nonneg_of_nonpos (sq_nonneg _) (sub_nonpos.mpr d)).trans
        (by positivity)
    have q := mul_le_of_le_one_right (sq_nonneg b.mean)
      (show b.hit w - c ≤ 1 by linarith only [p,(b.probability w).2])
    have u : 0 ≤ b.mean-2*b.ready w := by linarith only [t,e]
    have v : 0 ≤ 3*b.mean-2*b.ready w := by linarith only [pos,u]
    exact q.trans (by nlinarith only [mul_nonneg u v])
  have s := sum_le_sum (s := univ) fun w _ => mul_le_mul_of_nonneg_left (one w) (b.nonneg w)
  simp only [mul_left_comm (b.weight _) (b.mean^2),mul_left_comm (b.weight _) 4] at s
  rw [← mul_sum,← mul_sum] at s
  simp only [mul_sub (b.weight _),sum_sub_distrib,← sum_mul,b.mass,one_mul] at s
  have good : b.mean * (b.heard-c) ≤ 4 := by
    apply le_of_mul_le_mul_left _ pos
    unfold heard
    nlinarith only [s,b.variance]
  linarith only [good,Nat.cast_nonneg (α := ℝ) j]

end Blocks
end
end D0.Independent.TailTransfer
