import Mathlib.Algebra.Quaternion
import Mathlib.Data.Fintype.Card
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Tactic.Ring

/-!
# Quaternion 4×4 Price-Determinant Identity (`D0.Foundation`)

Formalizes the exact integer-quaternion determinant folding theorem (`price_determinant`)
that collapses the 4-holder `Q₈` order-matching sum into a single `4 × 4` determinant over `ℤ`
(promoted and cleaned from `D0GRExecution.lean`).

## Main Proved Results (0 `sorry`, 0 custom `axiom`)
1. **Single-Quadruple Quaternion-to-Determinant Identity (`two_old_orders`)**:
   - For any `a, c, d, b : Quaternion ℤ`,
     `Re(b* · (c a* d - d a* c)) = 2 · det(oldRows(a, c, d, b))`.
2. **Arbitrary Multi-Address Multilinear Folding (`all_issued_orders`)**:
   - Summing `orderDifference` over four arbitrary finite index sets `I, J, K, L`
     equals `2 · det(oldRows(∑ a_i, ∑ c_j, ∑ d_k, ∑ b_l))`.
3. **Exact `Q₈` Unit Sign Table & Matching Law (`issuedSign`, `match_is_order`)**:
   - The 8 quaternion units `±1, ±i, ±j, ±k` are pairwise distinct, closed under
     conjugation and multiplication, and satisfy `orderDifference = 2 · oldMatch`.
4. **Exact 4×4 Price-Determinant Theorem (`price_determinant`)**:
   - `∑_{i,j,k,l} oldMatch(a_i, c_j, d_k, b_l) = det(oldRows(∑ a_i, ∑ c_j, ∑ d_k, ∑ b_l))`.
-/

namespace D0.Foundation.QuaternionPriceDeterminant

open Matrix

/-- Oriented commutator pairing `Re(b* · (c a* d - d a* c))` over integer quaternions `ℍ(ℤ)`. -/
def orderDifference (a c d b : Quaternion ℤ) : ℤ :=
  (star b * (c * star a * d - d * star a * c)).re

/-- `4 × 4` integer matrix stacking the `(re, imI, imJ, imK)` components of `(a, c, d, b)`. -/
def oldRows (a c d b : Quaternion ℤ) : Matrix (Fin 4) (Fin 4) ℤ :=
  !![a.re, a.imI, a.imJ, a.imK;
     c.re, c.imI, c.imJ, c.imK;
     d.re, d.imI, d.imJ, d.imK;
     b.re, b.imI, b.imJ, b.imK]

set_option maxHeartbeats 1000000 in
/-- Exact polynomial identity equating the quaternion order commutator to twice the `4 × 4` determinant. -/
theorem two_old_orders (a c d b : Quaternion ℤ) :
    orderDifference a c d b = 2 * (oldRows a c d b).det := by
  rw [det_succ_row_zero, Fin.sum_univ_four]
  simp only [det_fin_three, submatrix_apply]
  simp [orderDifference, Quaternion.re_mul, Quaternion.imI_mul,
    Quaternion.imJ_mul, Quaternion.imK_mul, oldRows, Fin.succAbove]
  ring

theorem re_of_old_sum {J : Type*} (s : Finset J) (w : J → Quaternion ℤ) :
    (∑ i ∈ s, w i).re = ∑ i ∈ s, (w i).re := by
  classical
  induction s using Finset.induction_on with
  | empty => rw [Finset.sum_empty, Finset.sum_empty]; rfl
  | insert i s h ih =>
    rw [Finset.sum_insert h, Finset.sum_insert h, Quaternion.re_add, ih]

/-- Multilinear folding of `orderDifference` across four arbitrary finite address families. -/
theorem all_issued_orders {I J K L : Type*} [Fintype I] [Fintype J] [Fintype K] [Fintype L]
    (a : I → Quaternion ℤ) (c : J → Quaternion ℤ)
    (d : K → Quaternion ℤ) (b : L → Quaternion ℤ) :
    (∑ i, ∑ j, ∑ k, ∑ l, orderDifference (a i) (c j) (d k) (b l)) =
      2 * (oldRows (∑ i, a i) (∑ j, c j) (∑ k, d k) (∑ l, b l)).det := by
  have ha (u v w : Quaternion ℤ) :
      orderDifference (∑ i, a i) u v w = ∑ i, orderDifference (a i) u v w := by
    simp only [orderDifference, star_sum, Finset.mul_sum, Finset.sum_mul, mul_sub,
      Quaternion.re_sub, re_of_old_sum, Finset.sum_sub_distrib]
  have hc (u v w : Quaternion ℤ) :
      orderDifference u (∑ j, c j) v w = ∑ j, orderDifference u (c j) v w := by
    simp only [orderDifference, Finset.mul_sum, Finset.sum_mul, mul_sub,
      Quaternion.re_sub, re_of_old_sum, Finset.sum_sub_distrib]
  have hd (u v w : Quaternion ℤ) :
      orderDifference u v (∑ k, d k) w = ∑ k, orderDifference u v (d k) w := by
    simp only [orderDifference, Finset.mul_sum, Finset.sum_mul, mul_sub,
      Quaternion.re_sub, re_of_old_sum, Finset.sum_sub_distrib]
  have hb (u v w : Quaternion ℤ) :
      orderDifference u v w (∑ l, b l) = ∑ l, orderDifference u v w (b l) := by
    simp only [orderDifference, star_sum, Finset.sum_mul, re_of_old_sum]
  rw [← two_old_orders, ha]
  simp_rw [hc, hd, hb]

local instance : DecidableEq (Quaternion ℤ) := fun x y =>
  decidable_of_iff (x.re = y.re ∧ x.imI = y.imI ∧ x.imJ = y.imJ ∧ x.imK = y.imK)
    QuaternionAlgebra.ext_iff.symm

/-- The 8 integer quaternion units of `Q₈`: `{+1, +j, +k, +i, -1, -j, -k, -i}`. -/
def issuedSign : Fin 8 → Quaternion ℤ :=
  ![⟨1, 0, 0, 0⟩, ⟨0, 0, 1, 0⟩, ⟨0, 0, 0, 1⟩, ⟨0, 1, 0, 0⟩,
    ⟨-1, 0, 0, 0⟩, ⟨0, 0, -1, 0⟩, ⟨0, 0, 0, -1⟩, ⟨0, -1, 0, 0⟩]

theorem issuedSign_injective : Function.Injective issuedSign := by
  intro i j h
  revert i j h
  decide

set_option maxHeartbeats 900000 in
theorem on_old_pair : ∀ i j : Fin 8,
    (star (issuedSign i) * issuedSign j).re =
      (if issuedSign i = issuedSign j then 1 else 0) -
      (if -issuedSign i = issuedSign j then 1 else 0) := by decide

theorem old_inverse : ∀ i : Fin 8, (star (issuedSign i) * issuedSign i = 1) ∧
    ∃ j : Fin 8, star (issuedSign i) = issuedSign j := by decide

set_option maxHeartbeats 1500000 in
theorem old_product : ∀ i j : Fin 8,
    (∃ k : Fin 8, issuedSign i * issuedSign j = issuedSign k) ∧
    (issuedSign j * issuedSign i = issuedSign i * issuedSign j ∨
     issuedSign j * issuedSign i = -(issuedSign i * issuedSign j)) := by decide

theorem actual_pair (i j k : Fin 8) :
    ∃ r : Fin 8,
      issuedSign j * star (issuedSign i) * issuedSign k = issuedSign r ∧
        (issuedSign k * star (issuedSign i) * issuedSign j = issuedSign r ∨
         issuedSign k * star (issuedSign i) * issuedSign j = -issuedSign r) := by
  obtain ⟨unit, l, hl⟩ := old_inverse i
  obtain ⟨x, hx⟩ := (old_product j l).1
  obtain ⟨y, hy⟩ := (old_product k l).1
  rw [← hl] at hx hy
  obtain ⟨r, hr⟩ := (old_product x k).1
  have perm := (old_product x y).2
  rw [hx, hy, hr]
  refine ⟨r, rfl, ?_⟩
  have h₁ : issuedSign x * issuedSign i = issuedSign j := by
    rw [← hx, mul_assoc, unit, mul_one]
  have h₂ : issuedSign y * issuedSign i = issuedSign k := by
    rw [← hy, mul_assoc, unit, mul_one]
  rcases perm with p | p
  · exact Or.inl (by rw [← h₁, ← mul_assoc, p, mul_assoc, h₂, hr])
  · exact Or.inr (by rw [← h₁, ← mul_assoc, p, neg_mul, mul_assoc, h₂, hr])

/-- Discrete signed matching observable `∈ {-1, 0, +1}` for two non-commuting return orders. -/
def oldMatch (a c d b : Quaternion ℤ) : ℤ :=
  let u := c * star a * d
  let v := d * star a * c
  if u = v then 0 else (if b = u then 1 else 0) - (if -b = u then 1 else 0)

theorem match_is_order (i j k l : Fin 8) :
    orderDifference (issuedSign i) (issuedSign j) (issuedSign k) (issuedSign l) =
      2 * oldMatch (issuedSign i) (issuedSign j) (issuedSign k) (issuedSign l) := by
  obtain ⟨r, first, second⟩ := actual_pair i j k
  unfold orderDifference oldMatch
  dsimp only
  rw [first]
  by_cases heq : issuedSign r = issuedSign k * star (issuedSign i) * issuedSign j
  · rw [if_pos heq, heq, sub_self, mul_zero, mul_zero]
    rfl
  · have h := second.resolve_left (Ne.symm heq)
    rw [if_neg heq, h, sub_neg_eq_add, mul_add, Quaternion.re_add, on_old_pair, two_mul]

/-- **Exact 4×4 Price-Determinant Identity**:
    The quadruple sum of discrete `Q₈` order-matching counts collapses identically to the
    `4 × 4` determinant of the summed quaternion component rows. -/
theorem price_determinant {I J K L : Type*} [Fintype I] [Fintype J] [Fintype K] [Fintype L]
    (a : I → Fin 8) (c : J → Fin 8) (d : K → Fin 8) (b : L → Fin 8) :
    (∑ i, ∑ j, ∑ k, ∑ l,
      oldMatch (issuedSign (a i)) (issuedSign (c j)) (issuedSign (d k)) (issuedSign (b l))) =
      (oldRows (∑ i, issuedSign (a i)) (∑ j, issuedSign (c j))
        (∑ k, issuedSign (d k)) (∑ l, issuedSign (b l))).det := by
  have h := all_issued_orders (fun i => issuedSign (a i)) (fun j => issuedSign (c j))
    (fun k => issuedSign (d k)) (fun l => issuedSign (b l))
  simp only [match_is_order, ← Finset.mul_sum] at h
  exact mul_left_cancel₀ (by decide : (2 : ℤ) ≠ 0) h

end D0.Foundation.QuaternionPriceDeterminant
