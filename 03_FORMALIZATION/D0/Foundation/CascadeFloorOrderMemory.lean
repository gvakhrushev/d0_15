import D0.Claims.Q8DedekindMinimality
import Mathlib.GroupTheory.Commutator.Basic
import Mathlib.GroupTheory.Index
import Mathlib.GroupTheory.Perm.Basic
import Mathlib.GroupTheory.SpecificGroups.Quaternion

/-!
# Operation order and the eight-element bound

Two commuting counters erase order. Both S₃ and Q₈ witness that order can
be encoded. The second test in Book 01 §01.7.1A is normality. A nontrivial
commutator then lies in both cyclic subgroups. The size bound leaves
only the shared square. This yields the two quaternion relations, an
explicit isomorphism and a check against the actual signed-unit table.

The operations and the normality requirement need a physical justification.
-/

namespace D0.Foundation

/-- A reversal changes the result of some pair of operations. -/
def OrderEncoded (G : Type*) [Mul G] : Prop := ∃ a b : G, a * b ≠ b * a

theorem abelian_not_orderEncoded (G : Type*) [CommMonoid G] : ¬ OrderEncoded G := by
  rintro ⟨a, b, hab⟩
  exact hab (mul_comm a b)

theorem torus_insufficient : ¬ OrderEncoded (Multiplicative (ℤ × ℤ)) :=
  abelian_not_orderEncoded _

def s01 : Equiv.Perm (Fin 3) := Equiv.swap 0 1
def s12 : Equiv.Perm (Fin 3) := Equiv.swap 1 2

/-- The two transpositions witness order even below size eight. -/
theorem control_orderEncoded : OrderEncoded (Equiv.Perm (Fin 3)) := by
  refine ⟨s01, s12, ?_⟩
  unfold s01 s12
  decide

theorem control_quaternion_orderEncoded : OrderEncoded (QuaternionGroup 2) := by
  refine ⟨QuaternionGroup.a 1, QuaternionGroup.xa 0, ?_⟩
  decide

theorem repair_must_be_noncommutative (G : Type*) [CommMonoid G] :
    ¬ OrderEncoded G := abelian_not_orderEncoded G

/-- The pair test alone admits several carriers. -/
theorem cascade_floor_order_memory :
    (¬ OrderEncoded (Multiplicative (ℤ × ℤ))) ∧
    OrderEncoded (Equiv.Perm (Fin 3)) ∧
    OrderEncoded (QuaternionGroup 2) ∧
    (∀ G : Type, ∀ _ : CommMonoid G, ¬ OrderEncoded G) :=
  ⟨torus_insufficient, control_orderEncoded, control_quaternion_orderEncoded,
   fun G _ => abelian_not_orderEncoded G⟩

section SmallGroups

open Subgroup
open scoped commutatorElement
variable {G : Type*} [Group G] {x y z : G}

private theorem outside_powers (hxy : x * y ≠ y * x) : y ∉ zpowers x := by
  intro h
  obtain ⟨i, rfl⟩ := mem_zpowers_iff.mp h
  exact hxy ((Commute.refl x).zpow_right i).eq

variable [Finite G]

/-- A nontrivial common power of a noncommuting pair must be their square.
The cyclic subgroup is proper, and its first and last powers cannot be shared. -/
private theorem shared_square (bound : Nat.card G ≤ 8) (hxy : x * y ≠ y * x)
    (hz : z ≠ 1) (hx : z ∈ zpowers x) (hy : z ∈ zpowers y) :
    orderOf x = 4 ∧ z = x^2 := by
  classical
  have hidx : 2 ≤ (zpowers x).index := by
    have nonzero := index_ne_zero_of_finite (H := zpowers x)
    have not_one : (zpowers x).index ≠ 1 := by
      intro e
      apply outside_powers hxy
      rw [index_eq_one.mp e]
      exact mem_top y
    omega
  have hcard : orderOf x * 2 ≤ 8 := by
    rw [← Nat.card_zpowers]
    exact (Nat.mul_le_mul_left _ hidx).trans ((zpowers x).card_mul_index.le.trans bound)
  obtain ⟨i, hi, rfl⟩ := Finset.mem_image.mp (mem_zpowers_iff_mem_range_orderOf.mp hx)
  have lt := Finset.mem_range.mp hi
  have hnot := outside_powers (Ne.symm hxy)
  have lower : 1 < i := by
    by_contra! h
    interval_cases i
    · exact hz (pow_zero _)
    · exact hnot (by simpa using hy)
  have last : i + 1 ≠ orderOf x := by
    intro e
    have inv : x^i = x⁻¹ := by
      apply eq_inv_of_mul_eq_one_left
      rw [← pow_succ, e, pow_orderOf_eq_one]
    exact hnot (inv_mem_iff.mp (inv ▸ hy))
  have : i = 2 := by omega
  exact ⟨by omega, by rw [this]⟩

/-- The two quaternion relations give the eight normal forms xⁱ and yxⁱ. -/
private theorem quaternion_equiv (bound : Nat.card G ≤ 8) (hxy : x * y ≠ y * x)
    (hord : orderOf x = 4) (hsq : y^2 = x^2) (hslide : x * y = y * x⁻¹) :
    Nonempty (QuaternionGroup 2 ≃* G) := by
  let X (i : ZMod (2*2)) := x ^ i.val
  have add (i j) : X (i + j) = X i * X j := by
    unfold X
    rw [ZMod.val_add, ← pow_add]
    exact (show x ^ ((i.val + j.val) % 4) = _ from hord ▸ pow_mod_orderOf x (i.val+j.val))
  have zero : X 0 = 1 := by simp [X]
  have neg (i) : X (-i) = (X i)⁻¹ :=
    eq_inv_of_mul_eq_one_left (by rw [← add, neg_add_cancel, zero])
  have slide (i) : X i * y = y * X (-i) := by
    rw [neg]
    have h : SemiconjBy y (x⁻¹) x := hslide.symm
    simpa [X] using (h.pow_right i.val).eq.symm
  have sq : y * y = X (↑(2 : ℕ)) := by
    rw [← pow_two, hsq]
    rfl
  let f : QuaternionGroup 2 → G
    | .a i => X i
    | .xa i => y * X i
  have mul (u v) : f (u * v) = f u * f v := by
    cases u <;> cases v
    · exact add _ _
    · rename_i i j
      change y * X (j-i) = X i * (y * X j)
      rw [← mul_assoc, slide, mul_assoc, ← add, sub_eq_add_neg, add_comm]
    · change y * X (_+_) = y * X _ * X _
      rw [add, mul_assoc]
    · rename_i i j
      change X (↑(2 : ℕ) + j - i) = (y * X i) * (y * X j)
      rw [mul_assoc, ← mul_assoc (X i), slide, mul_assoc y, ← mul_assoc y y,
        sq, ← add, ← add, sub_eq_add_neg, add_assoc, add_comm j]
  let φ : QuaternionGroup 2 →* G := ⟨⟨f, zero⟩, mul⟩
  have inj : Function.Injective φ := by
    rw [injective_iff_map_eq_one]
    rintro (i|i) hi
    · change x ^ i.val = 1 at hi
      have d := orderOf_dvd_of_pow_eq_one hi
      rw [hord] at d
      have h : i = 0 := (ZMod.val_eq_zero _).mp (by have := i.val_lt; omega)
      rw [h, QuaternionGroup.a_zero]
    · change y * x ^ i.val = 1 at hi
      exfalso
      apply outside_powers hxy
      rw [eq_inv_of_mul_eq_one_left hi]
      exact inv_mem (pow_mem (mem_zpowers x) _)
  exact ⟨MulEquiv.ofBijective φ (inj.bijective_of_nat_card_le
    (by rw [Nat.card_eq_fintype_card (α := QuaternionGroup 2), QuaternionGroup.card]; exact bound))⟩

/-- Book 01 §01.7.1A. For a finite group of size at most eight the extra normality
condition singles out Q₈. It is enough to assume normality of cyclic subgroups. -/
theorem orderEncoded_quaternion_of_normal (bound : Nat.card G ≤ 8)
    (order : OrderEncoded G) (normal : ∀ a : G, (zpowers a).Normal) :
    Nonempty (QuaternionGroup 2 ≃* G) := by
  obtain ⟨x, y, hxy⟩ := order
  letI : (zpowers x).Normal := normal x
  letI : (zpowers y).Normal := normal y
  have hz : ⁅x,y⁆ ≠ 1 := mt commutatorElement_eq_one_iff_mul_comm.mp hxy
  have hx : ⁅x,y⁆ ∈ zpowers x :=
    commutator_le_left _ _ (commutator_mem_commutator (mem_zpowers x) (mem_zpowers y))
  have hy : ⁅x,y⁆ ∈ zpowers y :=
    commutator_le_right _ _ (commutator_mem_commutator (mem_zpowers x) (mem_zpowers y))
  obtain ⟨hx4, hx2⟩ := shared_square bound hxy hz hx hy
  obtain ⟨_, hy2⟩ := shared_square bound (Ne.symm hxy) hz hy hx
  refine quaternion_equiv bound hxy hx4 (hy2.symm.trans hx2) ?_
  calc
    x * y = ⁅x,y⁆ * y * x := by rw [commutatorElement_def]; group
    _ = y^2 * y * x := by rw [hy2]
    _ = y * (x^2 * x) := by rw [← hx2, hy2]; group
    _ = y * x⁻¹ := by
      congr 1
      apply eq_inv_of_mul_eq_one_left
      rw [← pow_succ, ← pow_succ]
      change x^4 = 1
      rw [← hx4, pow_orderOf_eq_one]

/-- In Q₈ conjugation fixes or inverts the element, so every subgroup is normal. -/
theorem quaternion_subgroup_normal (H : Subgroup (QuaternionGroup 2)) : H.Normal := by
  have action (a b : QuaternionGroup 2) : a*b*a⁻¹ = b ∨ a*b*a⁻¹ = b⁻¹ := by
    rcases a with i|i <;> rcases b with j|j <;> fin_cases i <;> fin_cases j <;> decide
  constructor
  intro b hb a
  rcases action a b with h|h
  · rw [h]
    exact hb
  · rw [h]
    exact H.inv_mem hb

end SmallGroups

/-- The presentation uses x = i, y = j, so yx = -k. The signed-unit
table is ordered 1, -1, i, -i, j, -j, k, -k. -/
def quaternionIndex : QuaternionGroup 2 → Fin 8
  | .a i => ![0,2,1,3] ⟨i.val, i.val_lt⟩
  | .xa i => ![4,7,5,6] ⟨i.val, i.val_lt⟩

theorem quaternion_table :
    Function.Bijective quaternionIndex ∧
    ∀ u v, quaternionIndex (u * v) = D0.Claims.Q8.mul (quaternionIndex u) (quaternionIndex v) := by
  constructor
  · apply Function.Injective.bijective_of_nat_card_le
    · rintro (i|i) (j|j) <;> fin_cases i <;> fin_cases j <;> decide
    · rw [Nat.card_fin, Nat.card_eq_fintype_card, QuaternionGroup.card]
  · rintro (i|i) (j|j) <;> fin_cases i <;> fin_cases j <;> decide

end D0.Foundation
