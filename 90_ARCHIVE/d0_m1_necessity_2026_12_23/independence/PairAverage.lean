import WordFinish

/-! A hidden choice averages two possible posterior means. The
preparation is allowed to move the old bit to any occupied register
before the last independent choice of a comparison. -/
namespace D0.Independent.Sweep
open scoped BigOperators
noncomputable section

variable {Y : Type} [AddCommGroup Y] [Fintype Y] (f g : Y → ℝ)

def square := 𝔼 i, f i ^ 2
def energy := (square f + square g)/2
def pair (d : Y) := 𝔼 i, ((f i + g (i+d))/2)^2

theorem nonneg : 0 ≤ energy f g := by
  have h (p : Y → ℝ) : 0 ≤ square p :=
    Finset.le_expect Finset.univ_nonempty fun _ _ => sq_nonneg _
  exact div_nonneg (add_nonneg (h _) (h _)) (by norm_num)

theorem moved (d : Y) : (𝔼 i, f (i+d)^2) = square f :=
  Fintype.expect_equiv (Equiv.addRight d) _ (fun i => f i ^ 2) (fun _ => rfl)

theorem aligned (d : Y) : pair f g d ≤ energy f g := by
  unfold pair
  have h (i : Y) : ((f i + g (i+d))/2)^2 ≤ (f i ^ 2 + g (i+d)^2)/2 := by
    linarith [sq_nonneg (f i - g (i+d))]
  have q := Finset.expect_le_expect (s := Finset.univ) (fun i _ => h i)
  rw [← Finset.expect_div,Finset.expect_add_distrib,moved] at q
  exact q

theorem across (d : Y) (zero : (𝔼 x, f x) + (𝔼 x, g x) = 0) :
    (𝔼 v, pair f g (d+v)) = (energy f g - (𝔼 x, f x)^2)/2 := by
  have tr (i : Y) : (𝔼 v, f i * g (i+(d+v))) = f i * (𝔼 y, g y) := by
    rw [Finset.mul_expect]
    exact Fintype.expect_equiv (Equiv.addLeft (i+d)) _ (fun v => f i*g v)
      (fun v => by simp)
  have c : (𝔼 v, 𝔼 i, f i * g (i+(d+v))) = - (𝔼 x, f x)^2 := by
    rw [Finset.expect_comm]
    simp_rw [tr,← Finset.expect_mul]
    rw [show (𝔼 x, g x) = -(𝔼 x, f x) by linarith only [zero]]
    ring
  have e (i v : Y) : ((f i + g (i+(d+v)))/2)^2 =
      (f i ^ 2 + g (i+(d+v))^2 + 2*(f i*g (i+(d+v))))/4 := by ring
  simp_rw [pair,e,← Finset.expect_div,Finset.expect_add_distrib,moved,
    ← Finset.mul_expect,Fintype.expect_const,c]
  unfold energy square
  ring

end
end D0.Independent.Sweep
