import TwoSweeps

/-! Real-valued functions on the old, equally weighted orientations.
Parity tests are an orthonormal basis for arbitrary posterior means.
No linearity restriction on the recoding or the listener. -/
namespace D0.Independent.Sweep
open scoped Classical BigOperators
noncomputable section

variable {I : Type} [Fintype I]

def pol (x : Bit) : ℝ := if x = 0 then 1 else -1
def wave (a x : Tail I) : ℝ := pol (parity a x)

theorem pol_add (a b : Bit) : pol (a+b) = pol a * pol b := by
  rcases binary a with h|h <;> rcases binary b with k|k <;> rw [h,k] <;>
    simp [pol,twice]

theorem wave_add (a x y : Tail I) : wave a (x+y) = wave a x * wave a y := by
  unfold wave
  rw [parity_right,pol_add]

theorem symmetric (x y : Tail I) : wave x y = wave y x := by
  simp [wave,parity,mul_comm]

theorem wave_avg (x : Tail I) : (𝔼 a, wave a x) = if x = 0 then 1 else 0 := by
  by_cases h : x = 0
  · subst x
    simp [wave,parity,pol]
  rw [if_neg h]
  have e := fair 0 h pol
  simpa [pivot,pol,wave] using e

omit [Fintype I] in
theorem double (x : Tail I) : x+x = 0 := by
  funext i
  exact twice _

omit [Fintype I] in
theorem zero_iff (x y : Tail I) : x+y = 0 ↔ x = y := by
  constructor
  · intro h
    exact add_right_cancel (h.trans (double y).symm)
  rintro rfl
  exact double _

theorem orthogonal (x y : Tail I) :
    (∑ a, wave a x * wave a y) =
    if x = y then (Fintype.card (Tail I):ℝ) else 0 := by
  simp_rw [← wave_add]
  have h := wave_avg (x+y)
  simp only [zero_iff] at h
  rw [Finset.expect_eq_sum_div_card,Finset.card_univ,div_eq_iff] at h
  · rw [h]
    split <;> simp
  positivity

variable (f : Tail I → ℝ)
def coef (a : Tail I) := 𝔼 x, f x * wave a x

theorem recover (y : Tail I) : (∑ a, coef f a * wave a y) = f y := by
  simp only [coef,Finset.expect_mul,mul_assoc]
  rw [← Finset.expect_sum_comm]
  simp_rw [← Finset.mul_sum,orthogonal]
  rw [Finset.expect_eq_sum_div_card,Finset.card_univ]
  simp_rw [mul_ite,mul_zero,Finset.sum_ite_eq',if_pos (Finset.mem_univ _)]
  exact mul_div_cancel_right₀ _ (by positivity)

theorem parseval : (∑ a, coef f a ^ 2) = square f := by
  have eq (a) : coef f a ^ 2 = 𝔼 x, f x * (coef f a * wave a x) := by
    simp_rw [sq,show ∀ x, f x * (coef f a * wave a x) =
        coef f a * (f x * wave a x) from fun _ => by ring,← Finset.mul_expect]
    rfl
  simp_rw [eq]
  rw [← Finset.expect_sum_comm]
  simp_rw [← Finset.mul_sum,recover,← sq,square]

def average (d x : Tail I) := (f x + f (x+d))/2

theorem averaged (d a : Tail I) :
    coef (average f d) a = if parity a d = 0 then coef f a else 0 := by
  have shifted : (𝔼 x, f (x+d)*wave a x) = wave a d * coef f a := by
    rw [coef,Finset.mul_expect]
    refine Fintype.expect_equiv (Equiv.addRight d) _ (fun x => wave a d*(f x *wave a x))
      (fun x => ?_)
    change _ = wave a d*(f (x+d)*wave a (x+d))
    rw [wave_add]
    have u : wave a d * wave a d = 1 := by rw [← wave_add,double]; simp [wave,pol,parity]
    calc
      _ = f (x+d) * wave a x * (wave a d*wave a d) := by rw [u,mul_one]
      _ = _ := by ring
  have eq : coef (average f d) a = (coef f a + wave a d * coef f a)/2 := by
    unfold coef at *
    simp_rw [average,div_mul_eq_mul_div,add_mul,← Finset.expect_div,
      Finset.expect_add_distrib,shifted]
  rw [eq]
  unfold wave pol
  split <;> ring

end
end D0.Independent.Sweep
