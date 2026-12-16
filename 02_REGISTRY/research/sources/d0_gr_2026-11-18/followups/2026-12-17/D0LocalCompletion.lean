import Mathlib

/-!
A common lower bound on the fraction of local completion controls the
product of squared factors. The unscaled coordinate estimate remains
valid when some target factor vanishes.
-/

namespace D0LocalCompletion

open Finset

theorem square_gain {x y v d : ℝ} (hd : 0 < d) (hd1 : d ≤ 1)
    (hx : 0 ≤ x) (hy : x ≤ y) (hv : (1-d)*x + d*y ≤ v) :
    d^2 * (y^2 - x^2) ≤ v^2 - x^2 ∧ d^2 * y^2 ≤ v^2 := by
  have h0 := mul_nonneg (sub_nonneg.mpr hd1) hx
  have hm := pow_le_pow_left₀ (add_nonneg h0 (mul_nonneg hd.le (hx.trans hy))) hv 2
  have hr : 0 ≤ 2*d*((1-d)*x)*(y-x) :=
    mul_nonneg (mul_nonneg (by positivity) h0) (sub_nonneg.mpr hy)
  refine ⟨by linarith only [hm, hr], ?_⟩
  have hdy : d*y ≤ v := (le_add_of_nonneg_left h0).trans hv
  simpa only [mul_pow] using pow_le_pow_left₀ (mul_nonneg hd.le (hx.trans hy)) hdy 2

variable {ι : Type*} {x y v : ι → ℝ} {d ε : ℝ}
    (hd : 0 < d) (hd1 : d ≤ 1)
    (hx : ∀ i, 0 ≤ x i) (hy : ∀ i, x i ≤ y i)
    (hv : ∀ i, (1-d)*x i + d*y i ≤ v i)

include hd hd1 hx hy hv

theorem product_gain (s : Finset ι) :
    d^(2*s.card) * ((∏ i ∈ s, y i ^ 2) - ∏ i ∈ s, x i ^ 2) ≤
      (∏ i ∈ s, v i ^ 2) - ∏ i ∈ s, x i ^ 2 := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | @insert i s hi ih =>
    have hX : 0 ≤ ∏ j ∈ s, x j ^ 2 := prod_nonneg (fun _ _ => sq_nonneg _)
    have hXY : (∏ j ∈ s, x j ^ 2) ≤ ∏ j ∈ s, y j ^ 2 :=
      prod_le_prod (fun _ _ => sq_nonneg _) (fun j _ => pow_le_pow_left₀ (hx j) (hy j) 2)
    obtain ⟨hgap, hmass⟩ := square_gain hd hd1 (hx i) (hy i) (hv i)
    have hD : d^(2*s.card) ≤ 1 := pow_le_one₀ hd.le hd1
    have hpart := mul_le_mul hmass ih
      (mul_nonneg (by positivity) (sub_nonneg.mpr hXY)) (sq_nonneg _)
    have hgap0 := mul_nonneg (sq_nonneg d)
      (sub_nonneg.mpr (pow_le_pow_left₀ (hx i) (hy i) 2))
    have hrest := mul_le_mul_of_nonneg_right
      ((mul_le_of_le_one_left hgap0 hD).trans hgap) hX
    rw [card_insert_of_notMem hi, Nat.mul_add, Nat.mul_one, pow_add,
      prod_insert hi, prod_insert hi, prod_insert hi]
    linarith only [hpart, hrest]

/-- No division by a possibly vanishing product is used here. -/
theorem coordinate_weighted {s : Finset ι} {i : ι} (hi : i ∈ s)
    (hε : (∏ j ∈ s, v j ^ 2) - (∏ j ∈ s, x j ^ 2) ≤ ε) :
    |x i ^ 2 - y i ^ 2| * (d^(2*s.card) * ∏ j ∈ s, y j ^ 2) ≤ y i ^ 2 * ε := by
  classical
  have hrest : (∏ j ∈ s.erase i, x j ^ 2) ≤ ∏ j ∈ s.erase i, y j ^ 2 :=
    prod_le_prod (fun _ _ => sq_nonneg _) (fun j _ => pow_le_pow_left₀ (hx j) (hy j) 2)
  have hcross : y i ^ 2 * (∏ j ∈ s, x j ^ 2) ≤ x i ^ 2 * (∏ j ∈ s, y j ^ 2) := by
    rw [← mul_prod_erase s (fun j => x j ^ 2) hi, ← mul_prod_erase s (fun j => y j ^ 2) hi,
      mul_left_comm (y i ^ 2) (x i ^ 2)]
    exact mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hrest (sq_nonneg _)) (sq_nonneg _)
  have hb := mul_le_mul_of_nonneg_left
    ((product_gain hd hd1 hx hy hv s).trans hε) (sq_nonneg (y i))
  have hc := mul_le_mul_of_nonneg_left hcross (show 0 ≤ d^(2*s.card) by positivity)
  rw [abs_sub_comm, abs_of_nonneg (sub_nonneg.mpr (pow_le_pow_left₀ (hx i) (hy i) 2))]
  linarith only [hb, hc]

/-- Each squared factor has an explicit absolute error bound on positive
target products. The inequality also covers a zero residual. -/
theorem coordinate_bound {s : Finset ι} {i : ι} (hi : i ∈ s)
    (hY : 0 < ∏ j ∈ s, y j ^ 2)
    (hε : (∏ j ∈ s, v j ^ 2) - (∏ j ∈ s, x j ^ 2) ≤ ε) :
    |x i ^ 2 - y i ^ 2| ≤ y i ^ 2 * ε / (d^(2*s.card) * ∏ j ∈ s, y j ^ 2) :=
  (le_div_iff₀ (mul_pos (by positivity) hY)).mpr (coordinate_weighted hd hd1 hx hy hv hi hε)

#print axioms product_gain
#print axioms coordinate_bound

end D0LocalCompletion
