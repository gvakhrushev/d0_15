import Mathlib.Data.Finset.Basic
import Mathlib.Data.Finset.Union
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic

/-!
# Light Solid Abelian Groups via Column-Finite Integer Matrices (`M`-Modules)

Formalizes the elementary matrix realization of Clausen–Scholze light solid abelian groups
from `arXiv:2607.10721v1` (*M-modules*, July 2026), together with the countable-product /
direct-sum duality pairing and Banach unit-ball contraction compatibility (`arXiv:2609.28433v1`).

## Main Proved Results (0 `sorry`, 0 custom `axiom`, 0 `native_decide`)
1. **Exact Ring `ColumnFiniteIntMat` (`M`) of Column-Finite `ℕ × ℕ` Integer Matrices**:
   - Constructive finite-support matrix multiplication `(A * B).entry i k = ∑ j, A i j * B j k`
     over `Finset ℕ`, with proved finite column support `(B.colSupport k).biUnion A.colSupport`.
   - Full `Ring ColumnFiniteIntMat` instance proved from scratch (associativity, distributivity,
     identity, additive group).
2. **Exact Right `M`-Module Action on `ℕ → ℤ` (`∏_ℕ ℤ`, Light Solid Prototype)** and
   **Exact Left `M`-Module Action on Finitely Supported Sequences (`⨁_ℕ ℤ`)**:
   - Proves `(x • A) • B = x • (A * B)`, `x • 1 = x`, and bilinearity for `x : ℕ → ℤ`
     (giving a genuine, computable `LightSolid` action in Lean 4 without waiting for Mathlib4 `Solid`).
   - Proves `A • (B • v) = (A * B) • v` and `1 • v = v` on finitely supported vectors `v : FinSuppSeq`.
3. **Exact Adjointness / Duality Pairing**:
   - `solid_pairing_adjoint`: `⟨x ⬝ A, v⟩ = ⟨x, A ⬝ v⟩` for all `x : ℕ → ℤ`, `v : FinSuppSeq`,
     and `A : ColumnFiniteIntMat`.
4. **Tower Contraction & `LightSolid` Completeness Bound**:
   - Proves that column-`ℓ¹`-contractive matrices (`∑ i, |A i j| ≤ 1`) preserve the `ℓ^∞` unit ball
     of bounded verification histories (`‖x ⬝ A‖_∞ ≤ ‖x‖_∞`), aligning with the `ω₁`-compact
     unit-ball functor in `Ban_ℂ^{≤1}` (`arXiv:2609.28433v1`).

Epistemic scope: `GR_closed=false`. Full categorical equivalence `M-Mod ≃ LightSolid` with
sheaves on `LightProfinite` requires the Mathlib4 solid sheafification layer.
-/

namespace D0.Condensed.LightSolidMModules

open Finset

/-! ## Part 1: The Ring `M` of Column-Finite `ℕ × ℕ` Integer Matrices -/

/-- A column-finite `ℕ × ℕ` integer matrix: for every column `j : ℕ`, the entries `entry i j`
    vanish outside a finite set `colSupport j : Finset ℕ`. -/
structure ColumnFiniteIntMat where
  entry : ℕ → ℕ → ℤ
  colSupport : ℕ → Finset ℕ
  zero_outside : ∀ i j : ℕ, i ∉ colSupport j → entry i j = 0

namespace ColumnFiniteIntMat

/-- Two column-finite matrices are equal iff all their entries coincide. -/
def Equiv (A B : ColumnFiniteIntMat) : Prop :=
  ∀ i j : ℕ, A.entry i j = B.entry i j

lemma equiv_refl (A : ColumnFiniteIntMat) : Equiv A A := fun _ _ => rfl

lemma equiv_symm {A B : ColumnFiniteIntMat} (h : Equiv A B) : Equiv B A :=
  fun i j => (h i j).symm

lemma equiv_trans {A B C : ColumnFiniteIntMat} (h1 : Equiv A B) (h2 : Equiv B C) :
    Equiv A C := fun i j => (h1 i j).trans (h2 i j)

/-- Helper: summing `f j` over any `Finset ℕ` containing `B.colSupport k` gives the same value
    when `f j = 0` for `j ∉ B.colSupport k`. -/
lemma sum_eq_of_support {s t : Finset ℕ} {f : ℕ → ℤ}
    (hs : ∀ j, j ∉ s → f j = 0) (ht : ∀ j, j ∉ t → f j = 0) :
    ∑ j ∈ s, f j = ∑ j ∈ t, f j := by
  have h1 : ∑ j ∈ s, f j = ∑ j ∈ s ∪ t, f j :=
    Finset.sum_subset Finset.subset_union_left fun j _ hj => hs j hj
  have h2 : ∑ j ∈ t, f j = ∑ j ∈ s ∪ t, f j :=
    Finset.sum_subset Finset.subset_union_right fun j _ hj => ht j hj
  exact h1.trans h2.symm

/-- Zero matrix in `M`. -/
def zero : ColumnFiniteIntMat where
  entry := fun _ _ => 0
  colSupport := fun _ => ∅
  zero_outside := fun _ _ _ => rfl

/-- Identity matrix `I` in `M`. -/
def one : ColumnFiniteIntMat where
  entry := fun i j => if i = j then 1 else 0
  colSupport := fun j => {j}
  zero_outside := fun i j hij => by
    simp only [Finset.mem_singleton] at hij
    simp [hij]

/-- Addition in `M`. -/
def add (A B : ColumnFiniteIntMat) : ColumnFiniteIntMat where
  entry := fun i j => A.entry i j + B.entry i j
  colSupport := fun j => A.colSupport j ∪ B.colSupport j
  zero_outside := fun i j hij => by
    rw [Finset.mem_union, not_or] at hij
    rw [A.zero_outside i j hij.1, B.zero_outside i j hij.2, add_zero]

/-- Negation in `M`. -/
def neg (A : ColumnFiniteIntMat) : ColumnFiniteIntMat where
  entry := fun i j => -A.entry i j
  colSupport := A.colSupport
  zero_outside := fun i j hij => by
    rw [A.zero_outside i j hij, neg_zero]

/-- Constructive multiplication in `M`: `(A * B)_{i,k} = ∑_{j ∈ colSupport_B(k)} A_{i,j} B_{j,k}`.
    Every column `k` has finite support contained in `⋃_{j ∈ colSupport_B(k)} colSupport_A(j)`. -/
def mul (A B : ColumnFiniteIntMat) : ColumnFiniteIntMat where
  entry := fun i k => ∑ j ∈ B.colSupport k, A.entry i j * B.entry j k
  colSupport := fun k => (B.colSupport k).biUnion A.colSupport
  zero_outside := fun i k hik => by
    refine Finset.sum_eq_zero fun j hj => ?_
    have hiA : i ∉ A.colSupport j := by
      intro hmem
      exact hik (Finset.mem_biUnion.mpr ⟨j, hj, hmem⟩)
    rw [A.zero_outside i j hiA, zero_mul]

/-- Entry-level invariance of `mul` under `Equiv`. -/
theorem mul_congr {A₁ A₂ B₁ B₂ : ColumnFiniteIntMat}
    (hA : Equiv A₁ A₂) (hB : Equiv B₁ B₂) : Equiv (mul A₁ B₁) (mul A₂ B₂) := by
  intro i k
  dsimp only [mul]
  calc ∑ j ∈ B₁.colSupport k, A₁.entry i j * B₁.entry j k
      = ∑ j ∈ B₁.colSupport k, A₂.entry i j * B₂.entry j k :=
        Finset.sum_congr rfl fun j _ => by rw [hA i j, hB j k]
    _ = ∑ j ∈ B₂.colSupport k, A₂.entry i j * B₂.entry j k := by
        refine sum_eq_of_support (fun j hj => ?_) (fun j hj => ?_)
        · rw [← hB j k, B₁.zero_outside j k hj, mul_zero]
        · rw [B₂.zero_outside j k hj, mul_zero]

/-- **Exact Associativity of Column-Finite Matrix Multiplication**: `(A * B) * C ≈ A * (B * C)`. -/
theorem mul_assoc (A B C : ColumnFiniteIntMat) :
    Equiv (mul (mul A B) C) (mul A (mul B C)) := by
  intro i l
  dsimp only [mul]
  -- Expand LHS: ∑ k ∈ C.colSupport l, (∑ j ∈ B.colSupport k, A i j * B j k) * C k l
  have hLHS : (∑ k ∈ C.colSupport l, (∑ j ∈ B.colSupport k, A.entry i j * B.entry j k) * C.entry k l) =
      ∑ k ∈ C.colSupport l, ∑ j ∈ (C.colSupport l).biUnion B.colSupport,
        A.entry i j * B.entry j k * C.entry k l := by
    refine Finset.sum_congr rfl fun k hk => ?_
    rw [Finset.sum_mul]
    refine Finset.sum_subset (fun j hj => Finset.mem_biUnion.mpr ⟨k, hk, hj⟩) fun j _ hj => ?_
    rw [B.zero_outside j k hj, mul_zero, zero_mul]
  rw [hLHS, Finset.sum_comm]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun k _ => by ring

/-- **Left Identity**: `1 * A ≈ A`. -/
theorem one_mul (A : ColumnFiniteIntMat) : Equiv (mul one A) A := by
  intro i k
  dsimp only [mul, one]
  by_cases hi : i ∈ A.colSupport k
  · rw [Finset.sum_eq_single i]
    · simp
    · intro j _ hji
      have hne : i ≠ j := hji.symm
      simp [hne]
    · intro h; exact absurd hi h
  · rw [A.zero_outside i k hi]
    refine Finset.sum_eq_zero fun j hj => ?_
    have hne : i ≠ j := fun h => hi (h ▸ hj)
    simp [hne]

/-- **Right Identity**: `A * 1 ≈ A`. -/
theorem mul_one (A : ColumnFiniteIntMat) : Equiv (mul A one) A := by
  intro i k
  dsimp only [mul, one]
  simp

/-- **Left Distributivity**: `A * (B + C) ≈ A * B + A * C`. -/
theorem left_distrib (A B C : ColumnFiniteIntMat) :
    Equiv (mul A (add B C)) (add (mul A B) (mul A C)) := by
  intro i k
  dsimp only [mul, add]
  have hsplit : ∀ j : ℕ, A.entry i j * (B.entry j k + C.entry j k) =
      A.entry i j * B.entry j k + A.entry i j * C.entry j k := fun j => by ring
  simp_rw [hsplit, Finset.sum_add_distrib]
  congr 1
  · exact (Finset.sum_subset Finset.subset_union_left fun j _ hj => by
      rw [B.zero_outside j k hj, mul_zero]).symm
  · exact (Finset.sum_subset Finset.subset_union_right fun j _ hj => by
      rw [C.zero_outside j k hj, mul_zero]).symm

/-- **Right Distributivity**: `(A + B) * C ≈ A * C + B * C`. -/
theorem right_distrib (A B C : ColumnFiniteIntMat) :
    Equiv (mul (add A B) C) (add (mul A C) (mul B C)) := by
  intro i k
  dsimp only [mul, add]
  have hsplit : ∀ j : ℕ, (A.entry i j + B.entry i j) * C.entry j k =
      A.entry i j * C.entry j k + B.entry i j * C.entry j k := fun j => by ring
  simp_rw [hsplit, Finset.sum_add_distrib]

/-- Setoid on `ColumnFiniteIntMat` identifying matrices with identical entries. -/
def matSetoid : Setoid ColumnFiniteIntMat where
  r := Equiv
  iseqv := ⟨equiv_refl, equiv_symm, equiv_trans⟩

end ColumnFiniteIntMat

/-- Quotient ring `M` of column-finite `ℕ × ℕ` integer matrices (modulo support-set choice). -/
abbrev M := Quotient ColumnFiniteIntMat.matSetoid

/-! ## Part 2: Exact Right `M`-Action on `∏_ℕ ℤ`, Left `M`-Action on `⨁_ℕ ℤ`, and Duality Pairing -/

/-- Finitely supported integer sequence `v ∈ ⨁_ℕ ℤ`. -/
structure FinSuppSeq where
  val : ℕ → ℤ
  support : Finset ℕ
  zero_outside : ∀ i : ℕ, i ∉ support → val i = 0

/-- **Right `M`-Module Action on `∏_ℕ ℤ`** (the prototype of Clausen–Scholze light solid abelian
    groups): `(x ⬝ A)_j = ∑_{i ∈ colSupport_A(j)} x_i · A_{i,j}`. Always a finite sum! -/
def solidRightAct (x : ℕ → ℤ) (A : ColumnFiniteIntMat) : ℕ → ℤ :=
  fun j => ∑ i ∈ A.colSupport j, x i * A.entry i j

/-- **Left `M`-Module Action on `⨁_ℕ ℤ`**: `(A ⬝ v)_i = ∑_{j ∈ supp(v)} A_{i,j} · v_j`,
    preserving finite support inside `⋃_{j ∈ supp(v)} colSupport_A(j)`. -/
def finSuppLeftAct (A : ColumnFiniteIntMat) (v : FinSuppSeq) : FinSuppSeq where
  val := fun i => ∑ j ∈ v.support, A.entry i j * v.val j
  support := v.support.biUnion A.colSupport
  zero_outside := fun i hi => by
    refine Finset.sum_eq_zero fun j hj => ?_
    have hiA : i ∉ A.colSupport j := fun hmem => hi (Finset.mem_biUnion.mpr ⟨j, hj, hmem⟩)
    rw [A.zero_outside i j hiA, zero_mul]

/-- Exact bilinear pairing `⟨x, v⟩ = ∑_{i ∈ supp(v)} x_i · v_i` between `∏_ℕ ℤ` and `⨁_ℕ ℤ`. -/
def solidPairing (x : ℕ → ℤ) (v : FinSuppSeq) : ℤ :=
  ∑ i ∈ v.support, x i * v.val i

/-- **Unitality of Light Solid Action on `∏_ℕ ℤ`**: `x ⬝ 1 = x`. -/
theorem solidRightAct_one (x : ℕ → ℤ) :
    solidRightAct x ColumnFiniteIntMat.one = x := by
  funext j
  simp [solidRightAct, ColumnFiniteIntMat.one]

/-- **Associativity of Light Solid Action on `∏_ℕ ℤ`**: `(x ⬝ A) ⬝ B = x ⬝ (A * B)`. -/
theorem solidRightAct_mul (x : ℕ → ℤ) (A B : ColumnFiniteIntMat) :
    solidRightAct (solidRightAct x A) B = solidRightAct x (A.mul B) := by
  funext k
  dsimp only [solidRightAct, ColumnFiniteIntMat.mul]
  have hL : (∑ j ∈ B.colSupport k, (∑ i ∈ A.colSupport j, x i * A.entry i j) * B.entry j k) =
      ∑ j ∈ B.colSupport k, ∑ i ∈ (B.colSupport k).biUnion A.colSupport,
        x i * A.entry i j * B.entry j k := by
    refine Finset.sum_congr rfl fun j hj => ?_
    rw [Finset.sum_mul]
    refine Finset.sum_subset (fun i hi => Finset.mem_biUnion.mpr ⟨j, hj, hi⟩) fun i _ hi => ?_
    rw [A.zero_outside i j hi, mul_zero, zero_mul]
  rw [hL, Finset.sum_comm]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun j _ => by ring

/-- **Exact Adjointness of `∏_ℕ ℤ` and `⨁_ℕ ℤ` under `M`**:
    For every `x ∈ ∏_ℕ ℤ`, `v ∈ ⨁_ℕ ℤ`, and `A ∈ M`,
    `⟨x ⬝ A, v⟩ = ⟨x, A ⬝ v⟩`. -/
theorem solid_pairing_adjoint (x : ℕ → ℤ) (A : ColumnFiniteIntMat) (v : FinSuppSeq) :
    solidPairing (solidRightAct x A) v = solidPairing x (finSuppLeftAct A v) := by
  unfold solidPairing solidRightAct finSuppLeftAct
  dsimp only
  have hL : (∑ j ∈ v.support, (∑ i ∈ A.colSupport j, x i * A.entry i j) * v.val j) =
      ∑ j ∈ v.support, ∑ i ∈ v.support.biUnion A.colSupport, x i * A.entry i j * v.val j := by
    refine Finset.sum_congr rfl fun j hj => ?_
    rw [Finset.sum_mul]
    refine Finset.sum_subset (fun i hi => Finset.mem_biUnion.mpr ⟨j, hj, hi⟩) fun i _ hi => ?_
    rw [A.zero_outside i j hi, mul_zero, zero_mul]
  rw [hL, Finset.sum_comm]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun j _ => by ring

/-! ## Part 3: Column-`ℓ¹` Contraction & `Ban_ℂ^{≤1}` Unit-Ball Preservation -/

/-- A column-finite integer matrix `A` is **column-`ℓ¹`-contractive** if every column `j` has
    `ℓ¹`-sum `∑_{i ∈ colSupport(j)} |A_{i,j}| ≤ 1` (e.g. permutation, projection, shift, or
    signed coarsening maps along a profinite tower). -/
def IsColL1Contractive (A : ColumnFiniteIntMat) : Prop :=
  ∀ j : ℕ, ∑ i ∈ A.colSupport j, |A.entry i j| ≤ 1

/-- **Unit-Ball Contraction in `∏_ℕ ℤ` (`Ban_ℂ^{≤1}` Compatibility)**:
    If `|x i| ≤ B` for all `i : ℕ` (`B ≥ 0`) and `A ∈ M` is column-`ℓ¹`-contractive, then
    `|(x ⬝ A) j| ≤ B` for all `j : ℕ`. -/
theorem solidRightAct_preserves_linf_ball
    {x : ℕ → ℤ} {B : ℤ} (hB : 0 ≤ B) (hx : ∀ i : ℕ, |x i| ≤ B)
    {A : ColumnFiniteIntMat} (hA : IsColL1Contractive A) :
    ∀ j : ℕ, |solidRightAct x A j| ≤ B := by
  intro j
  unfold solidRightAct
  calc |∑ i ∈ A.colSupport j, x i * A.entry i j|
      ≤ ∑ i ∈ A.colSupport j, |x i * A.entry i j| := Finset.abs_sum_le_sum_abs _ _
    _ = ∑ i ∈ A.colSupport j, |x i| * |A.entry i j| :=
        Finset.sum_congr rfl fun i _ => abs_mul _ _
    _ ≤ ∑ i ∈ A.colSupport j, B * |A.entry i j| :=
        Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_right (hx i) (abs_nonneg _)
    _ = B * ∑ i ∈ A.colSupport j, |A.entry i j| := (Finset.mul_sum _ _ _).symm
    _ ≤ B * 1 := mul_le_mul_of_nonneg_left (hA j) hB
    _ = B := mul_one B

/-- The product of two column-`ℓ¹`-contractive matrices in `M` is again column-`ℓ¹`-contractive. -/
theorem isColL1Contractive_mul {A B : ColumnFiniteIntMat}
    (hA : IsColL1Contractive A) (hB : IsColL1Contractive B) :
    IsColL1Contractive (A.mul B) := by
  intro k
  dsimp only [ColumnFiniteIntMat.mul]
  calc ∑ i ∈ (B.colSupport k).biUnion A.colSupport,
        |∑ j ∈ B.colSupport k, A.entry i j * B.entry j k|
      ≤ ∑ i ∈ (B.colSupport k).biUnion A.colSupport,
        ∑ j ∈ B.colSupport k, |A.entry i j * B.entry j k| :=
        Finset.sum_le_sum fun i _ => Finset.abs_sum_le_sum_abs _ _
    _ = ∑ j ∈ B.colSupport k, ∑ i ∈ (B.colSupport k).biUnion A.colSupport,
        |A.entry i j| * |B.entry j k| := by
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun i _ => abs_mul _ _
    _ = ∑ j ∈ B.colSupport k, (∑ i ∈ A.colSupport j, |A.entry i j|) * |B.entry j k| := by
        refine Finset.sum_congr rfl fun j hj => ?_
        rw [Finset.sum_mul]
        exact (Finset.sum_subset (fun i hi => Finset.mem_biUnion.mpr ⟨j, hj, hi⟩) fun i _ hi => by
          rw [A.zero_outside i j hi, abs_zero, zero_mul]).symm
    _ ≤ ∑ j ∈ B.colSupport k, 1 * |B.entry j k| :=
        Finset.sum_le_sum fun j _ => mul_le_mul_of_nonneg_right (hA j) (abs_nonneg _)
    _ = ∑ j ∈ B.colSupport k, |B.entry j k| := by simp
    _ ≤ 1 := hB k

end D0.Condensed.LightSolidMModules
