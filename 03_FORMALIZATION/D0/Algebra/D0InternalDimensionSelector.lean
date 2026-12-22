import D0.Algebra.SedenionTower

/-!
# Norm composition in the integer Cayley–Dickson tower

The selector ranges over all iterated doubles of ℤ. Its test is multiplicativity
of the sum of squared coordinates for every pair, starting with the octonions.
The first zero divisors persist in every larger double by the left inclusion.
-/

namespace D0.Algebra

open D0.Algebra.CayleyDickson D0.Algebra.SedenionTower

namespace Doubling

/-- The additive lattice records the actual rank. The multiplication need
not be associative. -/
structure Stage where
  A : Type
  [group : AddCommGroup A]
  [free : Module.Free ℤ A]
  [finite : Module.Finite ℤ A]
  mul : A → A → A
  star : A → A
  sq : A → ℤ
  unit : A
  star_zero : star 0 = 0
  mul_zero : ∀ x, mul x 0 = 0
  zero_mul : ∀ x, mul 0 x = 0
  sq_zero : sq 0 = 0
  unital : ∀ x, mul unit x = x ∧ mul x unit = x
  star_unit : star unit = unit

attribute [instance] Stage.group Stage.free Stage.finite

def base : Stage where
  A := ℤ
  mul := zMul
  star := zConj
  sq := fun x => x ^ 2
  unit := 1
  star_zero := rfl
  mul_zero := mul_zero
  zero_mul := zero_mul
  sq_zero := by decide
  unital x := ⟨one_mul x, mul_one x⟩
  star_unit := rfl

def double (S : Stage) : Stage where
  A := CD S.A
  mul := mulCD S.mul S.star
  star := conjCD S.star
  sq := fun x => S.sq x.1 + S.sq x.2
  unit := (S.unit, 0)
  star_zero := by simp [conjCD, S.star_zero]
  mul_zero x := by simp [mulCD, S.star_zero, S.mul_zero, S.zero_mul]
  zero_mul x := by simp [mulCD, S.mul_zero, S.zero_mul]
  sq_zero := by simp [S.sq_zero]
  unital x := by
    simp [mulCD, S.star_zero, S.star_unit, S.zero_mul, S.mul_zero,
      (S.unital _).1, (S.unital _).2]
  star_unit := by simp [conjCD, S.star_unit]

def level : ℕ → Stage
  | 0 => base
  | k + 1 => double (level k)

noncomputable def Stage.rank (S : Stage) := Module.finrank ℤ S.A

theorem level_rank (k : ℕ) : (level k).rank = 2 ^ k := by
  induction k with
  | zero => exact Module.finrank_self ℤ
  | succ k ih =>
    change Module.finrank ℤ ((level k).A × (level k).A) = _
    rw [Module.finrank_prod, ← Stage.rank, ih, pow_succ, mul_two]

def Composes (S : Stage) : Prop := ∀ x y, S.sq (S.mul x y) = S.sq x * S.sq y

/-- The left embedding preserves multiplication and squared length. -/
theorem descends {S : Stage} (h : Composes (double S)) : Composes S := by
  intro x y
  simpa [double, mulCD, S.star_zero, S.sq_zero, S.zero_mul, S.mul_zero] using
    h (x, 0) (y, 0)

def sq₂ (x : ZC) := x.1 ^ 2 + x.2 ^ 2
def sq₄ (x : ZH) := sq₂ x.1 + sq₂ x.2
def sq₈ (x : ZO) := sq₄ x.1 + sq₄ x.2

theorem octonion_composes : Composes (level 3) := by
  change ∀ x y : ZO, sq₈ (zoMul x y) = sq₈ x * sq₈ y
  intro x y
  simp only [sq₈, sq₄, sq₂, zoMul, zhMul, zcMul, zhConj, zcConj, zMul, zConj,
    conjCD, mulCD, Prod.fst_add, Prod.snd_add, Prod.fst_sub, Prod.snd_sub,
    Prod.fst_neg, Prod.snd_neg]
  ring

theorem restrict {m n : ℕ} (h : m ≤ n) (c : Composes (level n)) :
    Composes (level m) := by
  induction h with
  | refl => exact c
  | step _ ih => exact ih (descends c)

/-- The recursively doubled square is positive away from zero. -/
theorem sq_pos (k : ℕ) (x : (level k).A) (hx : x ≠ 0) : 0 < (level k).sq x := by
  induction k with
  | zero =>
    exact sq_pos_of_ne_zero (show (x : ℤ) ≠ (0 : ℤ) from hx)
  | succ k ih =>
    obtain ⟨a, b⟩ := x
    change 0 < (level k).sq a + (level k).sq b
    by_cases ha : a = 0
    · have hb : b ≠ 0 := fun h => hx (Prod.ext ha h)
      rw [ha, (level k).sq_zero, zero_add]
      exact ih b hb
    by_cases hb : b = 0
    · rw [hb, (level k).sq_zero, add_zero]
      exact ih a ha
    exact add_pos (ih a ha) (ih b hb)

def Regular (S : Stage) : Prop :=
  ∀ x y : S.A, x ≠ 0 → y ≠ 0 → S.mul x y ≠ 0

theorem regular_of_composes {k : ℕ} (c : Composes (level k)) : Regular (level k) := by
  intro x y hx hy he
  have hp := mul_pos (sq_pos k x hx) (sq_pos k y hy)
  rw [← c, he, (level k).sq_zero] at hp
  exact lt_irrefl _ hp

/-- A zero product at level four survives in every larger double. -/
theorem regular_bound {k : ℕ} (h : Regular (level k)) : k ≤ 3 := by
  by_contra! hk
  have descend {S : Stage} (hd : Regular (double S)) : Regular S := by
    intro x y hx hy hxy
    apply hd (x, 0) (y, 0) (fun e => hx (congrArg Prod.fst e))
      (fun e => hy (congrArg Prod.fst e))
    simp [double, mulCD, hxy, S.star_zero, S.mul_zero, S.zero_mul]
    rfl
  have atFour : Regular (level 4) := by
    induction hk with
    | refl => exact h
    | step _ ih => exact ih (descend h)
  exact atFour zeroDivisorX zeroDivisorY zeroDivisorX_ne_zero
    zeroDivisorY_ne_zero explicit_sedenion_zero_divisor

/-- The test ranges over every integer double, with no initial list of ranks. -/
theorem composes_iff (k : ℕ) : Composes (level k) ↔ k ≤ 3 :=
  ⟨fun c => regular_bound (regular_of_composes c), fun hk => restrict hk octonion_composes⟩

theorem regular_iff (k : ℕ) : Regular (level k) ↔ Composes (level k) :=
  ⟨fun h => (composes_iff k).mpr (regular_bound h), regular_of_composes⟩

end Doubling

open Doubling

/-- An accepted level must actually compose the quadratic form. -/
structure D0InternalDimension where
  depth : ℕ
  composition : Composes (level depth)

noncomputable def D0InternalDimension.value (d : D0InternalDimension) : ℕ :=
  (level d.depth).rank

def D0AdmissibleDimension (n : ℕ) : Prop := ∃ d : D0InternalDimension, d.value = n

theorem d0_internal_dimension_value (d : D0InternalDimension) :
    d.value = 1 ∨ d.value = 2 ∨ d.value = 4 ∨ d.value = 8 := by
  obtain ⟨k, c⟩ := d
  have hk := (composes_iff k).mp c
  simp only [D0InternalDimension.value, level_rank]
  interval_cases k <;> decide

theorem d0_internal_dimension_value_mem (d : D0InternalDimension) :
    d.value ∈ ({1, 2, 4, 8} : Finset ℕ) := by
  simpa using d0_internal_dimension_value d

theorem d0_admissible_dimension_iff (n : ℕ) :
    D0AdmissibleDimension n ↔ n = 1 ∨ n = 2 ∨ n = 4 ∨ n = 8 := by
  have witness (k : ℕ) (hk : k ≤ 3) : D0AdmissibleDimension (2 ^ k) :=
    ⟨⟨k, (composes_iff k).mpr hk⟩, level_rank k⟩
  constructor
  · rintro ⟨d, rfl⟩
    exact d0_internal_dimension_value d
  · rintro (rfl | rfl | rfl | rfl)
    · exact witness 0 (by decide)
    · exact witness 1 (by decide)
    · exact witness 2 (by decide)
    · exact witness 3 (by decide)

theorem d0_admissible_internal_dimension_iff (n : ℕ) :
    D0AdmissibleDimension n ↔ n ∈ ({1, 2, 4, 8} : Finset ℕ) := by
  simp [d0_admissible_dimension_iff]

/-- In particular the integer octonion product cannot be faithfully represented
by multiplication in any associative matrix ring. -/
theorem octonion_witness_not_associative_matrix_algebra
    {M : Type*} [Semigroup M] (f : ZO → M) (hm : ∀ x y, f (zoMul x y) = f x * f y) :
    ¬ Function.Injective f := by
  intro hi
  apply octonion_basis_nonassociative
  apply hi
  simp only [hm, mul_assoc]

theorem d0_selector_closes_core_internal_dimension (d : D0InternalDimension) :
    Regular (level d.depth) ∧ D0AdmissibleDimension d.value :=
  ⟨regular_of_composes d.composition, d, rfl⟩

/-- The local classification uses no hypothesis about arbitrary real algebras. -/
theorem global_hurwitz_classification_not_core_dependency :
    ∀ k, Composes (level k) ↔ (level k).rank ∈ ({1, 2, 4, 8} : Finset ℕ) := by
  intro k
  rw [← d0_admissible_internal_dimension_iff]
  refine ⟨fun c => ⟨⟨k, c⟩, rfl⟩, ?_⟩
  rintro ⟨⟨m, c⟩, h⟩
  change (level m).rank = _ at h
  rw [level_rank, level_rank] at h
  exact restrict (le_of_not_gt (fun hlt =>
    (Nat.pow_lt_pow_right (by decide : 1 < 2) hlt).ne h)) c

end D0.Algebra
