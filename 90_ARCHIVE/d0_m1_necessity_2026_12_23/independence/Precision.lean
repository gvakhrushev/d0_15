import Collisions

/-! A one-sided gap in squared transmissions turns finite precision into
an exact tariff, before any heat or determinant is differentiated. -/
namespace D0.Independent
open D0.Foundation.VerifiabilityNecessity
noncomputable section

theorem linear_gap {a w v u r : ℝ} (ha : 0 < a) (hw : 0 < w)
    (hr : r < 1) (bad : a*v ≤ r*w*u) :
    (a*w*(1-r))^2 ≤ (a^2+(r*w)^2)*((w-v)^2+(a-u)^2) := by
  calc
    _ ≤ (a*(w-v) - r*w*(a-u))^2 := by
      apply pow_le_pow_left₀ (mul_nonneg (mul_pos ha hw).le (sub_nonneg.mpr hr.le))
      linarith
    _ ≤ _ := by nlinarith only [sq_nonneg (a*(a-u) + r*w*(w-v))]

namespace Bill
variable (d : Bill)

def floor (r : ℝ) (x : d.X) :=
  let w := d.b * d.μ x
  (d.a*w*(1-r))^2 / (d.a^2 + (r*w)^2)

theorem detect (P : VerificationProtocol) (M : VerificationContract P)
    (read : Option d.X → P.State) (one : Function.Injective read)
    (l : P.Line) (c : P.Catalogue) (r : ℝ) (hr : r < 1)
    (x : d.X) (discount : d.f x^2 ≤ r) :
    d.floor r x ≤ distance P read l c d.birth d.stop := by
  classical
  let w := d.b * d.μ x
  have ha := d.left
  have hw : 0 < w := mul_pos d.right (d.support x)
  have hb := d.right
  have hz := d.positive
  have scale : d.a * d.stop (some x) ≤ r*w*d.stop none := by
    unfold stop early
    rw [← mul_div_assoc, ← mul_div_assoc]
    apply div_le_div_of_nonneg_right _ (by positivity)
    change d.a * (w * d.f x ^ 2) ≤ _
    nlinarith only [mul_le_mul_of_nonneg_left discount (mul_pos ha hw).le]
  have h := linear_gap ha hw hr scale
  rw [square P M read one]
  apply (div_le_iff₀ (by positivity : 0 < d.a^2 + (r*w)^2)).mpr
  rw [mul_comm _ (d.a^2+(r*w)^2)]
  apply h.trans
  apply mul_le_mul_of_nonneg_left _ (by positivity)
  have sub := Finset.sum_le_sum_of_subset_of_nonneg
    (show ({some x, none} : Finset (Option d.X)) ⊆ Finset.univ by simp)
    (f := fun i => (d.birth i - d.stop i)^2) (fun _ _ _ => sq_nonneg _)
  rw [Finset.sum_insert (by simp), Finset.sum_singleton] at sub
  exact sub

theorem precise (P : VerificationProtocol) (M : VerificationContract P)
    (read : Option d.X → P.State) (one : Function.Injective read)
    (l : P.Line) (c : P.Catalogue) (r : ℝ) (pos : 0 < r) (hr : r < 1)
    (gap : ∀ x, d.f x^2 < 1 → d.f x^2 ≤ r)
    (time : d.clock < 1 → d.clock ≤ r)
    (first : ∀ x, distance P read l c d.birth d.stop < d.floor r x)
    (last : d.a*r / (d.a*r+d.b) < d.late) : d.calibrated := by
  have ok := d.no_discount (fun x => le_of_not_gt fun h =>
    not_lt_of_ge (d.detect P M read one l c r hr x (gap x h)) (first x))
  have hz : d.Z = 1 := by simp [Z,d.path_unit ok,d.total]
  have ha := d.left
  have hb := d.right
  have hg : 0 < d.clock := Finset.prod_pos fun t _ => (d.moving t).1
  refine ⟨d.individual (le_antisymm ?_ ?_),ok⟩
  · exact Finset.prod_le_one (fun t _ => (d.moving t).1.le) (fun t _ => (d.moving t).2)
  · by_contra! h
    rw [late,hz,mul_one,div_lt_div_iff₀ (by positivity) (by positivity)] at last
    nlinarith only [last, mul_le_mul_of_nonneg_left (time h) (mul_pos ha hb).le]

end Bill
end
end D0.Independent
