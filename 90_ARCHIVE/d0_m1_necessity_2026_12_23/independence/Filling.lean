import SweepFinish

/-! A signed empirical difference is measured relative to a uniform
enumeration. The actual two preparations need not be uniform.
Bounds for arbitrary stochastic changes of registers, including growth. -/
namespace D0.Independent.Sweep
open scoped BigOperators
noncomputable section

variable {X Y : Type} [Fintype X] [Fintype Y] [Nonempty Y] (A : Guess.Law X Y)
  (f : X → ℝ)

def push (y : Y) := (Fintype.card Y:ℝ) * 𝔼 x, A.p x y*f x

theorem total : (𝔼 y, push A f y) = 𝔼 x, f x := by
  simp_rw [push,← Finset.mul_expect]
  rw [Finset.expect_comm]
  have k (x) : (𝔼 y, A.p x y * f x) = f x / (Fintype.card Y:ℝ) := by
    rw [← Finset.expect_mul,Finset.expect_eq_sum_div_card,A.unit,Finset.card_univ]
    ring
  simp_rw [k,← Finset.expect_div]
  field_simp

omit [Nonempty Y] in
theorem pos (y : Y) (h : ∀ x, 0 ≤ f x) : 0 ≤ push A f y := by
  unfold push
  apply mul_nonneg (by positivity)
  by_cases d : Nonempty X
  · exact Finset.le_expect Finset.univ_nonempty fun x _ => mul_nonneg (A.pos _ _) (h x)
  haveI : IsEmpty X := not_nonempty_iff.mp d
  simp [Finset.expect_eq_sum_div_card]

omit [Nonempty Y] in
theorem expand (B t : ℝ) (y : Y) :
    push A (fun x => (B*f x-t)^2) y =
    B^2 * push A (fun x => f x ^ 2) y - 2*B*t * push A f y +
      t^2 * push A (fun _ => 1) y := by
  have r (x) : A.p x y * (B*f x-t)^2 =
      B^2*(A.p x y*f x^2) - 2*B*t*(A.p x y*f x) + t^2*(A.p x y*1) := by ring
  simp_rw [push,r,Finset.expect_add_distrib,Finset.expect_sub_distrib,← Finset.mul_expect]
  ring

theorem amplification {B : ℝ} (b : 0 < B) (h : ∀ y, push A (fun _ => 1) y ≤ B) :
    (𝔼 y, push A f y ^ 2) ≤ B * (𝔼 x, f x ^ 2) := by
  have bound (y) : push A f y ^ 2 ≤ B*push A (fun x => f x ^ 2) y := by
    let t := push A f y
    have u := pos A (fun x => (B*f x-t)^2) y (fun _ => sq_nonneg _)
    rw [expand] at u
    have g := mul_le_mul_of_nonneg_left (h y) (sq_nonneg t)
    refine le_of_mul_le_mul_left ?_ b
    dsimp only [t] at u g
    linarith only [u,g]
  have v := Finset.expect_le_expect (s := Finset.univ) fun y _ => bound y
  rw [← Finset.mul_expect,total] at v
  exact v

end
end D0.Independent.Sweep
