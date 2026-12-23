import Peak

/-! A single binary statistic. Early trial: ask for the long
branch. Late trial: ask for the short receipt or the designated
letter of the long branch. A fresh golden choice selects the
question and is not available for programming the tariff. -/
namespace D0.Independent.Echo.Born
noncomputable section

def score (a b z g y : ℝ) :=
  a * (b*z/(a+b*z)) + b * ((a*g+b*y)/(a*g+b*z))

def target (a b r : ℝ) := a*b + b*(a+b*r)

variable (a b r z g y : ℝ)

theorem ideal (unit : a+b=1) : score a b 1 1 r = target a b r := by
  simp [score,target,unit]

theorem margin (unit : a+b=1) (gold : a^2=b) :
    a*a - b*(a+b*r) = b^2*(1-r) := by
  linear_combination gold - b*unit

theorem simpler (unit : a+b=1) (gold : a^2=b) :
    target a b r = a - b^2*(1-r) := by
  unfold target
  linear_combination (a+b)*unit - gold

variable (pa : 0 < a) (pb : 0 < b) (pz : 0 < z) (pg : 0 < g)

include pa pb pz pg in
theorem split (unit : a+b=1) (gold : a^2=b) :
    target a b r - score a b z g y =
      (b^3*(1-r)*(1-z)+b^2*(r-y))/(a+b*z) +
      a*b^2*(1-g)*(z-y)/((a+b*z)*(a*g+b*z)) := by
  have dz : 0 < a+b*z := by positivity
  have dg : 0 < a*g+b*z := by positivity
  have first : target a b r - score a b z 1 y =
     (b^3*(1-r)*(1-z)+b^2*(r-y))/(a+b*z) := by
    rw [score,target,mul_one]
    field_simp
    linear_combination (a+b*r+a*z)*unit + (1-z)*(margin a b r unit gold)
  have last : score a b z 1 y - score a b z g y =
      a*b^2*(1-g)*(z-y)/((a+b*z)*(a*g+b*z)) := by
    rw [score,score,mul_one]
    field_simp
    ring
  linarith only [first,last]

include pa pb pz pg in
theorem price (unit : a+b=1) (gold : a^2=b) (small : r < 1)
    (paths : z ≤ 1) (clock : g ≤ 1) (count : y ≤ z) (truth : y ≤ r) :
    target a b r ≤ score a b z g y ↔ z=1 ∧ g=1 ∧ y=r := by
  constructor
  · intro h
    have one := sub_pos.mpr small
    have two := sub_nonneg.mpr paths
    have three := sub_nonneg.mpr clock
    have four := sub_nonneg.mpr count
    have five := sub_nonneg.mpr truth
    have dz : 0 < a+b*z := by positivity
    have dg : 0 < a*g+b*z := by positivity
    have bad := sub_nonpos.mpr h
    rw [split a b r z g y pa pb pz pg unit gold] at bad
    have k := le_trans (le_add_of_nonneg_right (show
        0 ≤ a*b^2*(1-g)*(z-y)/((a+b*z)*(a*g+b*z)) by positivity)) bad
    rw [div_le_iff₀ dz,zero_mul] at k
    have zero : b^3*(1-r)*(1-z) ≤ 0 :=
      le_trans (le_add_of_nonneg_right (by positivity)) k
    have zz : z=1 := by
      have l := le_of_mul_le_mul_left
        (zero.trans_eq (mul_zero (b^3*(1-r))).symm) (by positivity)
      linarith only [l,paths]
    have rr : y=r := by
      rw [zz] at k
      simp only [sub_self,mul_zero,zero_add] at k
      have l := le_of_mul_le_mul_left (k.trans_eq (mul_zero (b^2)).symm) (by positivity)
      linarith only [l,truth]
    refine ⟨zz,le_antisymm clock ?_,rr⟩
    by_contra! low
    have lift : 0 < z-y := by rw [zz,rr]; exact one
    have tax := sub_pos.mpr low
    exact bad.not_gt (add_pos_of_nonneg_of_pos (by positivity) (by positivity))
  rintro ⟨rfl,rfl,rfl⟩
  exact (ideal _ _ _ unit).symm.le

end
end D0.Independent.Echo.Born
