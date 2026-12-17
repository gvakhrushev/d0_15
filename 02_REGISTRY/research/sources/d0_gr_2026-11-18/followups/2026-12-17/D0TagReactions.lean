import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Data.Real.StarOrdered
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
A protected control input and the same physical medium on two replicas.
The logarithmic derivative includes the actual finite coefficient of
the paid test. Rank lower bounds concern old distinguishable inputs.
-/

namespace D0TagReactions

open Matrix

theorem constants (p a : ℝ) (gold : p+p^2 = 1) (hp : 0 < p)
    (ha : a^2 = p) (pa : 0 < a) :
    1/2 < 1-2*p^3 ∧ 1/4 < 1-3*p^3 ∧
    2/5 < 4*a*p*p^3 ∧ 4*a*p*p^3 ≤ 2*p^3 ∧ 2/5 < 2*p^3 := by
  have lo : 617/1000 < p := by
    by_contra! h
    nlinarith [mul_nonneg (sub_nonneg.mpr h) (show 0 ≤ 617/1000+p by positivity)]
  have hi : p < 5/8 := by
    by_contra! h
    nlinarith [mul_nonneg (sub_nonneg.mpr h) (show 0 ≤ p+5/8 by positivity)]
  have a0 : 39/50 < a := by
    by_contra! h
    nlinarith [mul_nonneg (sub_nonneg.mpr h) (show 0 ≤ 39/50+a by positivity)]
  have eq : p^3 = 2*p-1 := by linear_combination (p-1)*gold
  have ap : 47/100 < a*p := by nlinarith
  have ap2 : 2*a*p ≤ 1 := by nlinarith [sq_nonneg (a-p)]
  have ph : 23/100 < p^3 := by linarith
  refine ⟨by linarith, by linarith, ?_, ?_, by linarith⟩
  · nlinarith [mul_pos (sub_pos.mpr ap) (sub_pos.mpr ph)]
  · nlinarith [mul_le_mul_of_nonneg_right ap2 (show 0 ≤ p^3 by positivity)]

/-- A returned extra bit permits a pair of the same color. -/
theorem equal_colors (p a : ℝ) (gold : p+p^2 = 1) (hp : 0 < p)
    (ha : a^2 = p) (pa : 0 < a) :
    2/5 < 4*a*p*p^3*(2*a*p) ∧ 4*a*p*p^3*(2*a*p) ≤ 2*p^3 := by
  have lo : 617/1000 < p := by
    by_contra! h
    nlinarith [mul_nonneg (sub_nonneg.mpr h) (show 0 ≤ 617/1000+p by positivity)]
  have e : p^3 = 2*p-1 := by linear_combination (p-1)*gold
  have b : 23/100 < p^3 := by linarith
  have low : 2/5 < 8*(p^3)^2 := by nlinarith
  have ap : 2*a*p ≤ 1 := by nlinarith [sq_nonneg (a-p)]
  constructor
  · rw [show 4*a*p*p^3*(2*a*p) = 8*(p^3)^2 by linear_combination 8*p^5*ha]
    exact low
  · exact le_trans (mul_le_of_le_one_right (by positivity) ap)
      (constants p a gold hp ha pa).2.2.2.1

theorem opposite_scratch (a p u v : ℝ) :
    a*(p*v)+p*(a*v) = (2*a*p)*v ∧
    a*(p*u)+p*(a*u) = (2*a*p)*u := by
  constructor <;> ring

/-- Two equal-mass addresses 01 and 10 subtract the two reflected
columns. The other two addresses contribute only the common scalar. -/
theorem masks (a p η x y : ℝ) (gold : p+p^2 = 1) :
    (p^2+p^4)*x + p^3*η*((a^2-p^2)*x+2*a*p*y) -
        p^3*η*((a^2-p^2)*x-2*a*p*y) =
    (1-2*p^3)*x + (4*a*p*p^3)*η*y := by
  have e := congrArg (fun r : ℝ => r^2) gold
  dsimp at e
  linear_combination x * e

theorem spectrum (p γ η t : ℝ) (hi : 1/4 < 1-3*p^3)
    (pos : 0 < γ) (cap : γ ≤ 2*p^3)
    (knob : |η| ≤ 1/2) (entry : |t| ≤ 1) :
    1/4 < 1-2*p^3+γ*η*t ∧ 1-2*p^3+γ*η*t ≤ 1-p^3 := by
  have e : |γ*η*t| ≤ p^3 := by
    rw [abs_mul, abs_mul, abs_of_pos pos]
    apply le_trans (mul_le_mul_of_nonneg_left entry (by positivity))
    rw [mul_one]
    nlinarith [mul_le_mul_of_nonneg_left knob pos.le]
  obtain ⟨l,r⟩ := abs_le.mp e
  constructor <;> linarith

/-- x has components (a, p u), while y has (a, p v). Both contacts
are counted. This is the full error before any division by success. -/
def pair (p uu vv uv : ℝ) : ℝ :=
  2*p^3*((p+p^2*uu)*(p+p^2*vv)-(p+p^2*uv)^2)

theorem error_split (p uu vv uv : ℝ) :
    pair p uu vv uv = 2*p^6*(uu+vv-2*uv) + 2*p^7*(uu*vv-uv^2) := by
  unfold pair
  ring

theorem detect (p uu vv uv : ℝ) (hp : 0 < p) (cs : uv^2 ≤ uu*vv)
    (gap : p^6*uu ≤ uu+vv-2*uv) :
    2*p^12*uu ≤ pair p uu vv uv := by
  rw [error_split]
  have h := mul_le_mul_of_nonneg_left gap (show 0 ≤ 2*p^6 by positivity)
  have h' := mul_nonneg (show 0 ≤ 2*p^7 by positivity) (sub_nonneg.mpr cs)
  linarith

variable {n k : Type*} [Fintype n] [Fintype k] [DecidableEq n]

/-- The signal sees all complementary reference columns. -/
theorem exposure (P E : Matrix n n ℝ) (D : Matrix n k ℝ)
    (hp : Pᴴ = P) (pp : P*P = P) (slots : D*Dᴴ = 1-E) :
    trace ((P*D)ᴴ*(P*D)) = trace P - trace (P*E) := by
  rw [conjTranspose_mul, hp, ← Matrix.mul_assoc, Matrix.mul_assoc Dᴴ P P, pp,
    trace_mul_cycle, slots, Matrix.sub_mul, Matrix.one_mul, trace_sub, trace_mul_comm E]

theorem old_lower (P E : Matrix n n ℝ) (D : Matrix n k ℝ)
    (hp : Pᴴ = P) (pp : P*P = P) (he : Eᴴ = E) (ee : E*E = E)
    (slots : D*Dᴴ = 1-E) (old : trace E ≤ trace P) :
    trace ((P-E)ᴴ*(P-E)) ≤ 2*trace ((P*D)ᴴ*(P*D)) := by
  rw [exposure P E D hp pp slots, conjTranspose_sub, hp, he,
    Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, pp, ee,
    trace_sub, trace_sub, trace_sub, trace_mul_comm E P]
  linarith

theorem reader_selects (P E : Matrix n n ℝ) (D : Matrix n k ℝ)
    (hp : Pᴴ = P) (pp : P*P = P) (he : Eᴴ = E) (ee : E*E = E)
    (slots : D*Dᴴ = 1-E) (old : trace E ≤ trace P)
    (p : ℝ) (pos : 0 < p) (v c : k → ℝ)
    (cs : ∀ j, c j ^ 2 ≤ ((P*D)ᴴ*(P*D)) j j * v j)
    (gap : ∀ j, p^6 * ((P*D)ᴴ*(P*D)) j j ≤ ((P*D)ᴴ*(P*D)) j j + v j - 2*c j)
    (read : ∀ j, pair p (((P*D)ᴴ*(P*D)) j j) (v j) (c j) = 0) :
    P = E := by
  have le : trace ((P*D)ᴴ*(P*D)) ≤ 0 := by
    apply Finset.sum_nonpos
    intro j _
    have h := detect p _ _ _ pos (cs j) (gap j)
    rw [read] at h
    exact nonpos_of_mul_nonpos_right h (by positivity)
  have h := old_lower P E D hp pp he ee slots old
  exact sub_eq_zero.mp (trace_conjTranspose_mul_self_eq_zero_iff.mp
    (le_antisymm (by linarith) (posSemidef_conjTranspose_mul_self _).trace_nonneg))

noncomputable def fee (z s : ℝ) := -Real.log (1-z+z*s^2)

noncomputable def slope (z s : ℝ) := -(2*z*s)/(1-z+z*s^2)

theorem fee_deriv (z s : ℝ) (pos : 0 < z) (hz : z < 1) :
    HasDerivAt (fee z) (slope z s) s := by
  have ne : 1-z+z*s^2 ≠ 0 := ne_of_gt (by nlinarith [mul_nonneg pos.le (sq_nonneg s)])
  have d : HasDerivAt (fun x : ℝ => 1-z+z*x^2) (2*z*s) s := by
    convert (((hasDerivAt_id' s).pow 2).const_mul z).const_add (1-z) using 1
    ring
  unfold fee slope
  rw [neg_div]
  exact (d.log ne).neg

theorem slope_lower (z s : ℝ) (pos : 0 < z) (hz : z < 1)
    (lo : 1/4 < s) (hi : s ≤ 1) :
    slope z s < -(z/2) := by
  have d : 0 < 1-z+z*s^2 := by nlinarith [mul_nonneg pos.le (sq_nonneg s)]
  have le : 1-z+z*s^2 ≤ 1 := by nlinarith [mul_nonneg pos.le (show 0 ≤ 1-s^2 by nlinarith)]
  rw [slope, div_lt_iff₀ d]
  nlinarith

/-- The single common control acts on every unlabelled passing
column. Its stationarity forces zero exposure even if no exact
reader has been postulated. -/
theorem stationarity_selects (P E : Matrix n n ℝ) (D : Matrix n k ℝ)
    (hp : Pᴴ = P) (pp : P*P = P) (he : Eᴴ = E) (ee : E*E = E)
    (slots : D*Dᴴ = 1-E) (old : trace E ≤ trace P)
    (z m γ h η : ℝ) (pos : 0 < z) (hz : z < 1) (size : 0 < m) (gain : 0 < γ)
    (s : n → ℝ) (sp : ∀ i, 0 ≤ s i) (total : ∑ i, s i = trace ((P*D)ᴴ*(P*D)))
    (lo : ∀ i, 1/4 < h+γ*η*s i) (hi : ∀ i, h+γ*η*s i ≤ 1)
    (stationary : 4*m*γ*(∑ i, slope z (h+γ*η*s i)*s i) = 0) :
    P = E := by
  have nz : 4*m*γ ≠ 0 := by positivity
  have h0 := (mul_eq_zero.mp stationary).resolve_left nz
  have b : ∑ i, slope z (h+γ*η*s i)*s i ≤ ∑ i, -(z/2)*s i :=
    Finset.sum_le_sum fun i _ =>
      mul_le_mul_of_nonneg_right (slope_lower _ _ pos hz (lo i) (hi i)).le (sp i)
  rw [h0, ← Finset.mul_sum, total, neg_mul, le_neg_iff_add_nonpos_left, add_zero] at b
  have small := nonpos_of_mul_nonpos_right b (by positivity)
  have h₁ := old_lower P E D hp pp he ee slots old
  exact sub_eq_zero.mp (trace_conjTranspose_mul_self_eq_zero_iff.mp
    (le_antisymm (by linarith) (posSemidef_conjTranspose_mul_self _).trace_nonneg))

theorem strong_slope (z h : ℝ) (pos : 0 < z) (hz : z < 1)
    (lo : 1/2 < h) (hi : h ≤ 1) : slope z h < -z := by
  have d : 0 < 1-z+z*h^2 := by nlinarith [mul_nonneg pos.le (sq_nonneg h)]
  have le : 1-z+z*h^2 ≤ 1 := by
    nlinarith [mul_nonneg pos.le (show 0 ≤ 1-h^2 by nlinarith)]
  rw [slope, div_lt_iff₀ d]
  nlinarith

/-- g is the entire coefficient of a real off-diagonal rotation
from its incoming and outgoing working transitions. -/
theorem reaction (z m γ h g : ℝ) (pos : 0 < z) (hz : z ≤ 1/4)
    (lo : 1/2 < h) (hi : h ≤ 1) (copies : 2 ≤ m)
    (gain : 2/5 < γ) (bound : |g| ≤ 2*z/(1-z)) :
    ∃ η : ℝ, |η| < 1/2 ∧ g + 8*m*γ*slope z h*η = 0 := by
  let c := 8*m*γ*slope z h
  have sl := strong_slope z h pos (by linarith) lo hi
  have mg : 4/5 < m*γ := by nlinarith
  have c0 : c < -6*z := by
    unfold c
    nlinarith [mul_lt_mul_of_pos_left sl (show 0 < m*γ by linarith),
      mul_lt_mul_of_pos_right mg pos]
  have g0 : |g| < 3*z := by
    apply lt_of_le_of_lt bound
    rw [div_lt_iff₀ (by linarith : 0 < 1-z)]
    nlinarith
  have neg : c < 0 := by linarith
  refine ⟨-g/c, ?_, ?_⟩
  · rw [abs_div, abs_neg, div_lt_iff₀ (abs_pos.mpr neg.ne), abs_of_neg neg]
    linarith
  · change g + c*(-g/c) = 0
    rw [mul_div_cancel₀ _ neg.ne, add_neg_cancel]

omit [DecidableEq n] in
/-- In the common moving frame the tested contrasts vanish on the
reference support. Differentiating this equality keeps the derivative
of the reference axes, including their dependence on the apparatus. -/
theorem moving_frame (P E K dP dE dK : Matrix n n ℝ) (match0 : P = E)
    (zero : dE*K*E + E*dK*E + E*K*dE = 0) :
    dP*K*P + P*dK*P + P*K*dP =
    (dP-dE)*K*P+P*K*(dP-dE) := by
  subst P
  rw [Matrix.sub_mul, Matrix.sub_mul, Matrix.mul_sub]
  rw [show E*dK*E = -(dE*K*E)-(E*K*dE) by
    rw [← eq_sub_iff_add_eq] at zero
    rw [← eq_sub_iff_add_eq'] at zero
    rw [zero]
    abel]
  abel

/-- At the selected cut the costs of all independent laboratory
calibrations are constant in their own variables. Their coefficients
balance every normal direction, leaving the full reference differential. -/
theorem full_form (core : ℝ) (g c η normal dη defect : k → ℝ)
    (balance : ∀ i, g i + c i*η i = 0) (cut : ∀ i, defect i = 0) :
    core + ∑ i, (g i * normal i + c i * (η i*normal i + defect i*dη i)) = core := by
  rw [add_eq_left]
  apply Finset.sum_eq_zero
  intro i _
  rw [cut, zero_mul, add_zero, ← mul_assoc, ← add_mul, balance, zero_mul]

/-- The first contact and the final transfer are fixed in this
particular calibration derivative. Rejected directions contribute
zero eigenvalues to s. Their constant fee is absorbed in C. -/
noncomputable def cost (C z m γ h : ℝ) (s : n → ℝ) (η : ℝ) :=
  C + 4*m*∑ i, fee z (h+γ*η*s i)

omit [DecidableEq n] in
theorem calibration (C z m γ h η : ℝ) (s : n → ℝ) (pos : 0 < z) (hz : z < 1) :
    HasDerivAt (cost C z m γ h s)
      (4*m*γ*(∑ i, slope z (h+γ*η*s i)*s i)) η := by
  have d (i : n) : HasDerivAt (fun y : ℝ => h+γ*y*s i) (γ*s i) η := by
    simpa only [mul_one] using
      ((((hasDerivAt_id' η).const_mul γ).mul_const (s i)).const_add h)
  have e (i : n) : HasDerivAt (fun y : ℝ => fee z (h+γ*y*s i))
      (γ*(slope z (h+γ*η*s i)*s i)) η := by
    rw [show γ*(slope z (h+γ*η*s i)*s i) = slope z (h+γ*η*s i)*(γ*s i) by ring]
    exact (fee_deriv z _ pos hz).comp η (d i)
  have all := HasDerivAt.fun_sum (u := Finset.univ) (fun i _ => e i)
  rw [← Finset.mul_sum] at all
  rw [mul_assoc (4*m)]
  exact (all.const_mul (4*m)).const_add C

theorem from_paid_price (P E : Matrix n n ℝ) (D : Matrix n k ℝ)
    (hp : Pᴴ = P) (pp : P*P = P) (he : Eᴴ = E) (ee : E*E = E)
    (slots : D*Dᴴ = 1-E) (old : trace E ≤ trace P)
    (C z m γ h η : ℝ) (pos : 0 < z) (hz : z < 1) (size : 0 < m) (gain : 0 < γ)
    (s : n → ℝ) (sp : ∀ i, 0 ≤ s i) (total : ∑ i, s i = trace ((P*D)ᴴ*(P*D)))
    (lo : ∀ i, 1/4 < h+γ*η*s i) (hi : ∀ i, h+γ*η*s i ≤ 1)
    (stationary : deriv (cost C z m γ h s) η = 0) :
    P = E := by
  rw [(calibration C z m γ h η s pos hz).deriv] at stationary
  exact stationarity_selects P E D hp pp he ee slots old z m γ h η pos hz size gain
    s sp total lo hi stationary

/-- The defect estimate is linear even in a growing number of rows.
Here g and a count the absolute diagonal and mixed calibration rows,
l is the leaked trace, and u is the sum of absolute mixed entries. -/
theorem trace_budget (m k z l u g a distance : ℝ)
    (size : 1 ≤ m) (rank : k+1 ≤ m) (pos : 0 < z) (hl : 0 ≤ l)
    (ha : 0 ≤ a)
    (diag : (4/5)*m*z*l ≤ g)
    (cross : m*z*u ≤ a+2*m*z*k*l)
    (gap : distance ≤ 2*l + 2*u) :
    z*distance ≤ 5*g+2*a := by
  have mh : 0 < m := by linarith
  have h : 0 ≤ m*z*l := by positivity
  have bound : m*z*distance ≤ m*(5*g+2*a) := by
    have h₁ := mul_le_mul_of_nonneg_left gap (show 0 ≤ m*z by positivity)
    have h₂ := mul_le_mul_of_nonneg_left diag mh.le
    have h₃ := mul_le_mul_of_nonneg_right rank h
    have h₄ := mul_le_mul_of_nonneg_right size ha
    linarith
  apply le_of_mul_le_mul_left _ mh
  rwa [← mul_assoc]

theorem source_budget (M N z distance active source : ℝ)
    (hz : 0 < z) (carry : M ≤ N)
    (hd : 0 ≤ distance)
    (recover : N*z*distance ≤ 5*active)
    (motion : source ≤ 16*z*M*distance) :
    source ≤ 80*active := by
  have b := mul_le_mul_of_nonneg_right carry (show 0 ≤ z*distance by positivity)
  linarith

end D0TagReactions
