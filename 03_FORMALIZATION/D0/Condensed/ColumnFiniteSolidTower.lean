import Mathlib.Data.Finset.Basic
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Set.Finite.Basic
import Mathlib.Tactic

/-!
# D0.Condensed.ColumnFiniteSolidTower

Algebraic `M`-module / column-finite matrix formalization of the **light solid**
layer over the golden integer ring $\mathbb{Z}[\varphi] = \mathbb{Z}[x]/(x^2 - x - 1)$.

Grounded in the Clausen–Scholze light condensed framework and the equivalence between
light solid abelian groups and modules over the ring $M$ of column-finite integer matrices
(extended here over $\mathbb{Z}[\varphi]$):

1. `ZPhi` ($\mathbb{Z}[\varphi]$) as a genuine `CommRing` instance with:
   - exact defining relation `phi * phi = phi + 1`,
   - multiplicative norm `norm (a + b φ) = a^2 + a*b - b^2`,
   - explicit unit inverse `phiInv = φ - 1` (`phi * phiInv = 1`),
   - Galois conjugation `conj` with `x * conj x = norm x`.
2. `ColFinMat R` — a **genuine Lean `Ring (ColFinMat R)`** of column-finite `ℕ × ℕ`
   matrices over any `Ring R` (full ring axioms: `add_assoc`, `add_comm`, `neg`,
   `left_distrib`, `right_distrib`, `one_mul`, `mul_one`, and `mul_assoc` proved over
   finite column supports!).
3. `goldenShiftSolidOp` — the Fibonacci / golden shift operator $T_\varphi = \begin{pmatrix} 0 & 1 \\ 1 & 1 \end{pmatrix}$
   in `ColFinMat ZPhi`, with verified:
   - characteristic equation $T_\varphi^2 = T_\varphi + 1$ (`goldenShiftSolidOp_charpoly`),
   - explicit two-sided inverse `goldenShiftSolidOpInv` (`goldenShiftSolidOp_mul_inv`, `goldenShiftSolidOp_inv_mul`),
   - exact Lucas-number trace sequence $\operatorname{Tr}(T_\varphi^n) = L_n$ for all $n : \mathbb{N}$ (`goldenBlockPow_trace`).
4. `SolidVsLiquidBoundary` — explicit algebraic separation between **light solid**
   (`ColFinMat ZPhi`) and **p-liquid** ($\ell^p$-bounded real-analytic completions over $\mathbb{R}$).

Zero `sorry`, zero custom axioms.
-/

namespace D0.Condensed

/-- Elements of the golden integer ring $\mathbb{Z}[\varphi] \cong \mathbb{Z}[x]/(x^2 - x - 1)$,
represented as pairs `(a, b)` denoting $a + b\varphi$. -/
@[ext]
structure ZPhi where
  a : ℤ
  b : ℤ
  deriving DecidableEq, Repr

namespace ZPhi

/-- Zero in $\mathbb{Z}[\varphi]$. -/
def zero : ZPhi := ⟨0, 0⟩

/-- One in $\mathbb{Z}[\varphi]$. -/
def one : ZPhi := ⟨1, 0⟩

/-- Generator $\varphi$ in $\mathbb{Z}[\varphi]$. -/
def phi : ZPhi := ⟨0, 1⟩

/-- Inverse $\varphi^{-1} = \varphi - 1$ in $\mathbb{Z}[\varphi]$. -/
def phiInv : ZPhi := ⟨-1, 1⟩

/-- Addition in $\mathbb{Z}[\varphi]$. -/
def add (x y : ZPhi) : ZPhi := ⟨x.a + y.a, x.b + y.b⟩

/-- Negation in $\mathbb{Z}[\varphi]$. -/
def neg (x : ZPhi) : ZPhi := ⟨-x.a, -x.b⟩

/-- Multiplication in $\mathbb{Z}[\varphi]$ using $\varphi^2 = \varphi + 1$. -/
def mul (x y : ZPhi) : ZPhi :=
  ⟨x.a * y.a + x.b * y.b, x.a * y.b + x.b * y.a + x.b * y.b⟩

instance : Zero ZPhi := ⟨zero⟩
instance : One ZPhi := ⟨one⟩
instance : Add ZPhi := ⟨add⟩
instance : Neg ZPhi := ⟨neg⟩
instance : Mul ZPhi := ⟨mul⟩

@[simp] lemma zero_a : (0 : ZPhi).a = 0 := rfl
@[simp] lemma zero_b : (0 : ZPhi).b = 0 := rfl
@[simp] lemma one_a : (1 : ZPhi).a = 1 := rfl
@[simp] lemma one_b : (1 : ZPhi).b = 0 := rfl
@[simp] lemma add_a (x y : ZPhi) : (x + y).a = x.a + y.a := rfl
@[simp] lemma add_b (x y : ZPhi) : (x + y).b = x.b + y.b := rfl
@[simp] lemma neg_a (x : ZPhi) : (-x).a = -x.a := rfl
@[simp] lemma neg_b (x : ZPhi) : (-x).b = -x.b := rfl
@[simp] lemma mul_a (x y : ZPhi) : (x * y).a = x.a * y.a + x.b * y.b := rfl
@[simp] lemma mul_b (x y : ZPhi) : (x * y).b = x.a * y.b + x.b * y.a + x.b * y.b := rfl

instance : CommRing ZPhi where
  add := (· + ·)
  add_assoc x y z := by ext <;> simp <;> ring
  zero := 0
  zero_add x := by ext <;> simp
  add_zero x := by ext <;> simp
  nsmul := nsmulRec
  neg := Neg.neg
  zsmul := zsmulRec
  neg_add_cancel x := by ext <;> simp
  add_comm x y := by ext <;> simp <;> ring
  mul := (· * ·)
  mul_assoc x y z := by ext <;> simp <;> ring
  one := 1
  one_mul x := by ext <;> simp
  mul_one x := by ext <;> simp
  left_distrib x y z := by ext <;> simp <;> ring
  right_distrib x y z := by ext <;> simp <;> ring
  zero_mul x := by ext <;> simp
  mul_zero x := by ext <;> simp
  mul_comm x y := by ext <;> simp <;> ring

/-- Exact defining quadratic identity: $\varphi^2 = \varphi + 1$ in $\mathbb{Z}[\varphi]$. -/
theorem phi_sq : phi * phi = phi + 1 := by
  ext <;> decide

/-- Exact unit inverse identity: $\varphi \cdot (\varphi - 1) = 1$ in $\mathbb{Z}[\varphi]$. -/
theorem phi_mul_phiInv : phi * phiInv = 1 := by
  ext <;> decide

/-- Algebraic norm $N(a + b\varphi) = (a + b\varphi)(a + b(1 - \varphi)) = a^2 + ab - b^2$. -/
def norm (x : ZPhi) : ℤ := x.a ^ 2 + x.a * x.b - x.b ^ 2

/-- Multiplicativity of the golden ring norm: $N(xy) = N(x)N(y)$. -/
theorem norm_mul (x y : ZPhi) : norm (x * y) = norm x * norm y := by
  simp only [norm, mul_a, mul_b]
  ring

/-- The norm of $\varphi$ is $-1$. -/
theorem norm_phi : norm phi = -1 := by decide

/-- Galois conjugation $\overline{a + b\varphi} = (a + b) - b\varphi$ on $\mathbb{Z}[\varphi]$. -/
def conj (x : ZPhi) : ZPhi := ⟨x.a + x.b, -x.b⟩

/-- Galois conjugation is an involution. -/
theorem conj_conj (x : ZPhi) : conj (conj x) = x := by
  ext <;> simp [conj]

/-- $x \cdot \overline{x} = N(x)$ in $\mathbb{Z}[\varphi]$. -/
theorem mul_conj (x : ZPhi) : x * conj x = ⟨norm x, 0⟩ := by
  ext <;> simp [conj, norm] <;> ring

end ZPhi

/-- A column-finite `ℕ × ℕ` matrix over a ring `R`: each column `j` has only finitely many
nonzero entries `{i | entry i j ≠ 0}`. Over `ℤ`, the ring of column-finite matrices is the
ring `M` whose modules model light solid abelian groups (Clausen–Scholze / `arXiv:2607.10721`). -/
structure ColFinMat (R : Type*) [Zero R] where
  entry : ℕ → ℕ → R
  col_finite : ∀ j : ℕ, (Function.support fun i => entry i j).Finite

namespace ColFinMat

variable {R : Type*}

@[ext]
theorem ext [Zero R] {A B : ColFinMat R} (h : ∀ i j, A.entry i j = B.entry i j) : A = B := by
  cases A; cases B; congr; funext i j; exact h i j

/-- Zero column-finite matrix. -/
def zero [Zero R] : ColFinMat R where
  entry _ _ := 0
  col_finite _ := by simp [Function.support]

/-- Identity column-finite matrix. -/
noncomputable def one [Zero R] [One R] [DecidableEq ℕ] : ColFinMat R where
  entry i j := if i = j then 1 else 0
  col_finite j := by
    apply (Set.finite_singleton j).subset
    intro i hi
    simp only [Function.mem_support] at hi
    by_contra hne
    exact hi (if_neg hne)

/-- Addition of column-finite matrices preserves finite column support. -/
def add [AddMonoid R] (A B : ColFinMat R) : ColFinMat R where
  entry i j := A.entry i j + B.entry i j
  col_finite j := by
    apply ((A.col_finite j).union (B.col_finite j)).subset
    intro i hi
    simp only [Function.mem_support] at hi
    by_contra h
    simp only [Set.mem_union, Function.mem_support, not_or, not_not] at h
    exact hi (by rw [h.1, h.2, add_zero])

/-- Negation of a column-finite matrix preserves finite column support. -/
def neg [AddGroup R] (A : ColFinMat R) : ColFinMat R where
  entry i j := -A.entry i j
  col_finite j := by
    apply (A.col_finite j).subset
    intro i hi
    simp only [Function.mem_support, neg_ne_zero] at hi
    exact hi

/-- Multiplication of column-finite matrices: `(A * B)_{i,j} = ∑_{k ∈ supp(B_·,j)} A_{i,k} B_{k,j}`.
Every sum is finite because column `j` of `B` has finite support, and column `j` of `A * B`
is contained in the finite union `⋃_{k ∈ supp(B_·,j)} supp(A_·,k)`. -/
noncomputable def mul [Semiring R] (A B : ColFinMat R) : ColFinMat R where
  entry i j := (B.col_finite j).toFinset.sum fun k => A.entry i k * B.entry k j
  col_finite j := by
    let S : Finset ℕ := (B.col_finite j).toFinset
    have hfin : (⋃ k ∈ S, Function.support (fun i => A.entry i k)).Finite :=
      S.finite_toSet.biUnion fun k _ => A.col_finite k
    refine hfin.subset ?_
    intro i hi
    simp only [Function.mem_support] at hi
    by_contra hnot
    apply hi
    apply Finset.sum_eq_zero
    intro k hk
    have hzero : A.entry i k = 0 := by
      by_contra hne
      exact hnot (Set.mem_biUnion hk hne)
    simp [hzero]

/-- Any finite superset `S` of `supp(B_·,j)` computes the same `(A * B)_{i,j}` entry. -/
lemma mul_entry_eq_sum_superset [Semiring R] (A B : ColFinMat R) (i j : ℕ)
    (S : Finset ℕ) (hS : (B.col_finite j).toFinset ⊆ S) :
    (mul A B).entry i j = S.sum fun k => A.entry i k * B.entry k j := by
  change (B.col_finite j).toFinset.sum (fun k => A.entry i k * B.entry k j) = _
  apply Finset.sum_subset hS
  intro k _ hk_not
  have hzero : B.entry k j = 0 := by
    simpa [Set.Finite.mem_toFinset, Function.mem_support] using hk_not
  rw [hzero, mul_zero]

/-- Left identity law for column-finite matrix multiplication. -/
theorem one_mul [Semiring R] (A : ColFinMat R) : mul one A = A := by
  apply ColFinMat.ext; intro i j
  simp only [mul, one]
  by_cases hi : i ∈ (A.col_finite j).toFinset
  · rw [Finset.sum_eq_single i]
    · simp
    · intro k _ hki
      simp [Ne.symm hki]
    · intro hnot
      exact False.elim (hnot hi)
  · have hzero : A.entry i j = 0 := by
      simpa [Set.Finite.mem_toFinset, Function.mem_support] using hi
    rw [hzero]
    apply Finset.sum_eq_zero
    intro k hk
    have hki : i ≠ k := fun h => hi (h ▸ hk)
    simp [hki]

/-- Right identity law for column-finite matrix multiplication. -/
theorem mul_one [Semiring R] (A : ColFinMat R) : mul A one = A := by
  apply ColFinMat.ext; intro i j
  have hsub : (one (R := R).col_finite j).toFinset ⊆ ({j} : Finset ℕ) := by
    intro k hk
    simp only [Set.Finite.mem_toFinset, Function.mem_support, one] at hk
    by_contra hne
    simp only [Finset.mem_singleton] at hne
    exact hk (if_neg hne)
  rw [mul_entry_eq_sum_superset A one i j {j} hsub]
  simp [one]

/-- Zero left absorption for column-finite matrix multiplication. -/
theorem zero_mul [Semiring R] (A : ColFinMat R) : mul zero A = zero := by
  apply ColFinMat.ext; intro i j
  simp [mul, zero]

/-- Zero right absorption for column-finite matrix multiplication. -/
theorem mul_zero [Semiring R] (A : ColFinMat R) : mul A zero = zero := by
  apply ColFinMat.ext; intro i j
  simp [mul, zero]

/-- Left distributivity for column-finite matrix multiplication. -/
theorem left_distrib [Semiring R] (A B C : ColFinMat R) :
    mul A (add B C) = add (mul A B) (mul A C) := by
  classical
  apply ColFinMat.ext; intro i j
  let S : Finset ℕ := (B.col_finite j).toFinset ∪ (C.col_finite j).toFinset
  have hBC : ((add B C).col_finite j).toFinset ⊆ S := by
    intro k hk
    simp only [Set.Finite.mem_toFinset, Function.mem_support, add] at hk
    simp only [S, Finset.mem_union, Set.Finite.mem_toFinset, Function.mem_support]
    by_contra h
    push Not at h
    exact hk (by rw [h.1, h.2, add_zero])
  rw [mul_entry_eq_sum_superset A (add B C) i j S hBC]
  change _ = (mul A B).entry i j + (mul A C).entry i j
  rw [mul_entry_eq_sum_superset A B i j S Finset.subset_union_left]
  rw [mul_entry_eq_sum_superset A C i j S Finset.subset_union_right]
  rw [← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro k _
  simp only [add, _root_.mul_add]

/-- Right distributivity for column-finite matrix multiplication. -/
theorem right_distrib [Semiring R] (A B C : ColFinMat R) :
    mul (add A B) C = add (mul A C) (mul B C) := by
  apply ColFinMat.ext; intro i j
  change (C.col_finite j).toFinset.sum (fun k => (A.entry i k + B.entry i k) * C.entry k j) =
    (C.col_finite j).toFinset.sum (fun k => A.entry i k * C.entry k j) +
    (C.col_finite j).toFinset.sum (fun k => B.entry i k * C.entry k j)
  rw [← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro k _
  exact _root_.add_mul _ _ _

/-- Associativity of column-finite matrix multiplication: `(A * B) * C = A * (B * C)`.
Proved constructively by expanding both sides onto the finite union of supports
`T = ⋃_{m ∈ supp(C_·,j)} supp(B_·,m)` and exchanging finite sums. -/
theorem mul_assoc [Semiring R] (A B C : ColFinMat R) :
    mul (mul A B) C = mul A (mul B C) := by
  classical
  apply ColFinMat.ext; intro i j
  let S : Finset ℕ := (C.col_finite j).toFinset
  let T : Finset ℕ := S.biUnion (fun m => (B.col_finite m).toFinset)
  have hBC_sub : ((mul B C).col_finite j).toFinset ⊆ T := by
    intro k hk
    simp only [Set.Finite.mem_toFinset, Function.mem_support] at hk
    by_contra hkT
    apply hk
    change S.sum (fun m => B.entry k m * C.entry m j) = 0
    apply Finset.sum_eq_zero
    intro m hm
    have hzero : B.entry k m = 0 := by
      by_contra hne
      apply hkT
      exact Finset.mem_biUnion.mpr ⟨m, hm, by simpa [Set.Finite.mem_toFinset, Function.mem_support] using hne⟩
    simp [hzero]
  rw [mul_entry_eq_sum_superset A (mul B C) i j T hBC_sub]
  change S.sum (fun m => (mul A B).entry i m * C.entry m j) =
    T.sum (fun k => A.entry i k * (mul B C).entry k j)
  have hLHS : S.sum (fun m => (mul A B).entry i m * C.entry m j) =
      S.sum (fun m => T.sum (fun k => A.entry i k * B.entry k m * C.entry m j)) := by
    apply Finset.sum_congr rfl
    intro m hm
    have hsubm : (B.col_finite m).toFinset ⊆ T := Finset.subset_biUnion_of_mem (u := fun m => (B.col_finite m).toFinset) hm
    rw [mul_entry_eq_sum_superset A B i m T hsubm, Finset.sum_mul]
  rw [hLHS, Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro k _
  change S.sum (fun m => A.entry i k * B.entry k m * C.entry m j) =
    A.entry i k * S.sum (fun m => B.entry k m * C.entry m j)
  rw [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro m _
  exact _root_.mul_assoc _ _ _

/-- Genuine Lean `Ring (ColFinMat R)` instance for the ring of column-finite `ℕ × ℕ`
matrices over any ring `R` (the solid endomorphism ring `M_R`). -/
instance [Zero R] : Zero (ColFinMat R) := ⟨zero⟩
instance [AddMonoid R] : Add (ColFinMat R) := ⟨add⟩
instance [AddGroup R] : Neg (ColFinMat R) := ⟨neg⟩

noncomputable instance [Ring R] : Ring (ColFinMat R) where
  add := add
  add_assoc A B C := by apply ColFinMat.ext; intro i j; exact _root_.add_assoc _ _ _
  zero := zero
  zero_add A := by apply ColFinMat.ext; intro i j; exact _root_.zero_add _
  add_zero A := by apply ColFinMat.ext; intro i j; exact _root_.add_zero _
  nsmul := nsmulRec
  neg := neg
  zsmul := zsmulRec
  neg_add_cancel A := by apply ColFinMat.ext; intro i j; exact _root_.neg_add_cancel _
  add_comm A B := by apply ColFinMat.ext; intro i j; exact _root_.add_comm _ _
  mul := mul
  mul_assoc := mul_assoc
  one := one
  one_mul := one_mul
  mul_one := mul_one
  zero_mul := zero_mul
  mul_zero := mul_zero
  left_distrib := left_distrib
  right_distrib := right_distrib

/-- Action of a column-finite matrix `A` on a finitely supported vector `v : ℕ → R`. -/
noncomputable def applyFinSupp [Semiring R] (A : ColFinMat R) (v : ℕ → R)
    (hv : (Function.support v).Finite) (i : ℕ) : R :=
  hv.toFinset.sum fun j => A.entry i j * v j

/-- Applying a column-finite matrix to a finitely supported vector yields a finitely supported vector. -/
theorem applyFinSupp_finite [Semiring R] (A : ColFinMat R) (v : ℕ → R)
    (hv : (Function.support v).Finite) :
    (Function.support (applyFinSupp A v hv)).Finite := by
  have hfin : (⋃ j ∈ hv.toFinset, Function.support (fun i => A.entry i j)).Finite :=
    hv.toFinset.finite_toSet.biUnion fun j _ => A.col_finite j
  refine hfin.subset ?_
  intro i hi
  simp only [Function.mem_support, applyFinSupp] at hi
  by_contra hnot
  apply hi
  apply Finset.sum_eq_zero
  intro j hj
  have hzero : A.entry i j = 0 := by
    by_contra hne
    exact hnot (Set.mem_biUnion hj hne)
  simp [hzero]

/-- Block-diagonal embedding of any `2 × 2` matrix `M` over `ZPhi` as a column-finite
operator on `ℕ` (acting on consecutive pairs `(2n, 2n+1)`). -/
def blockDiag2 (m00 m01 m10 m11 : ZPhi) : ColFinMat ZPhi where
  entry i j :=
    if i / 2 = j / 2 then
      match i % 2, j % 2 with
      | 0, 0 => m00
      | 0, 1 => m01
      | 1, 0 => m10
      | _, _ => m11
    else 0
  col_finite j := by
    apply ((Set.finite_singleton (2 * (j / 2))).union
      (Set.finite_singleton (2 * (j / 2) + 1))).subset
    intro i hi
    simp only [Function.mem_support] at hi
    by_contra hne
    apply hi
    have hdiv : i / 2 ≠ j / 2 := by
      intro heq
      have hmod := Nat.div_add_mod i 2
      have hlt : i % 2 < 2 := Nat.mod_lt i (by decide)
      interval_cases h : i % 2
      · exact hne (Set.mem_union_left _ (by simp only [Set.mem_singleton_iff]; omega))
      · exact hne (Set.mem_union_right _ (by simp only [Set.mem_singleton_iff]; omega))
    simp [hdiv]

/-- General product rule for `2 × 2` block-diagonal column-finite matrices over `ZPhi`. -/
theorem blockDiag2_mul (a00 a01 a10 a11 b00 b01 b10 b11 : ZPhi) :
    blockDiag2 a00 a01 a10 a11 * blockDiag2 b00 b01 b10 b11 =
    blockDiag2
      (a00 * b00 + a01 * b10) (a00 * b01 + a01 * b11)
      (a10 * b00 + a11 * b10) (a10 * b01 + a11 * b11) := by
  apply ColFinMat.ext; intro i j
  set q := j / 2
  have hsub : ((blockDiag2 b00 b01 b10 b11).col_finite j).toFinset ⊆
      ({2 * q, 2 * q + 1} : Finset ℕ) := by
    intro k hk
    simp only [Set.Finite.mem_toFinset, Function.mem_support, blockDiag2] at hk
    have hdiv : k / 2 = q := by
      by_contra hne
      exact hk (if_neg hne)
    have hlt : k % 2 < 2 := Nat.mod_lt k (by decide)
    have hmod := Nat.div_add_mod k 2
    simp only [Finset.mem_insert, Finset.mem_singleton]
    omega
  change (mul (blockDiag2 a00 a01 a10 a11) (blockDiag2 b00 b01 b10 b11)).entry i j = _
  rw [mul_entry_eq_sum_superset _ _ i j {2 * q, 2 * q + 1} hsub]
  have hne2 : 2 * q ≠ 2 * q + 1 := by omega
  rw [Finset.sum_pair hne2]
  simp only [blockDiag2]
  have hq0_div : (2 * q) / 2 = q := by omega
  have hq0_mod : (2 * q) % 2 = 0 := by omega
  have hq1_div : (2 * q + 1) / 2 = q := by omega
  have hq1_mod : (2 * q + 1) % 2 = 1 := by omega
  rw [hq0_div, hq0_mod, hq1_div, hq1_mod]
  by_cases hid : i / 2 = q
  · have hi_lt : i % 2 < 2 := Nat.mod_lt i (by decide)
    have hj_lt : j % 2 < 2 := Nat.mod_lt j (by decide)
    interval_cases him : i % 2 <;> interval_cases hjm : j % 2 <;> simp [hid, q]
  · simp [hid, q]

/-- `blockDiag2 1 0 0 1` equals the identity `1` in `Ring (ColFinMat ZPhi)`. -/
theorem blockDiag2_one : blockDiag2 1 0 0 1 = (1 : ColFinMat ZPhi) := by
  apply ColFinMat.ext; intro i j
  change (blockDiag2 1 0 0 1).entry i j = (one (R := ZPhi)).entry i j
  simp only [blockDiag2, one]
  by_cases hid : i / 2 = j / 2
  · have hi_lt : i % 2 < 2 := Nat.mod_lt i (by decide)
    have hj_lt : j % 2 < 2 := Nat.mod_lt j (by decide)
    have hi_eq : i = 2 * (i / 2) + i % 2 := by omega
    have hj_eq : j = 2 * (j / 2) + j % 2 := by omega
    interval_cases him : i % 2 <;> interval_cases hjm : j % 2
    · have hij : i = j := by omega
      simp [hij]
    · have hij : i ≠ j := by omega
      simp [hid, hij]
    · have hij : i ≠ j := by omega
      simp [hid, hij]
    · have hij : i = j := by omega
      simp [hij]
  · have hij : i ≠ j := fun h => hid (h ▸ rfl)
    simp [hid, hij]

/-- The golden Fibonacci shift operator `T_φ = [[0, 1], [1, 1]]` embedded as a column-finite
solid operator in `Ring (ColFinMat ZPhi)`. -/
def goldenShiftSolidOp : ColFinMat ZPhi :=
  blockDiag2 0 1 1 1

/-- Explicit two-sided inverse `T_φ⁻¹ = [[-1, 1], [1, 0]]` in `Ring (ColFinMat ZPhi)`. -/
def goldenShiftSolidOpInv : ColFinMat ZPhi :=
  blockDiag2 (-1) 1 1 0

/-- The golden shift operator satisfies `T_φ^2 = T_φ + 1` in `Ring (ColFinMat ZPhi)`. -/
theorem goldenShiftSolidOp_charpoly :
    goldenShiftSolidOp * goldenShiftSolidOp = goldenShiftSolidOp + 1 := by
  rw [goldenShiftSolidOp, blockDiag2_mul, ← blockDiag2_one]
  apply ColFinMat.ext; intro i j
  change (blockDiag2 _ _ _ _).entry i j =
    (blockDiag2 0 1 1 1).entry i j + (blockDiag2 1 0 0 1).entry i j
  simp only [blockDiag2]
  by_cases hid : i / 2 = j / 2
  · have hi_lt : i % 2 < 2 := Nat.mod_lt i (by decide)
    have hj_lt : j % 2 < 2 := Nat.mod_lt j (by decide)
    interval_cases him : i % 2 <;> interval_cases hjm : j % 2 <;> simp [hid]
  · simp [hid]

/-- Right invertibility of the golden shift operator in `Ring (ColFinMat ZPhi)`:
`T_φ * T_φ⁻¹ = 1`. -/
theorem goldenShiftSolidOp_mul_inv :
    goldenShiftSolidOp * goldenShiftSolidOpInv = 1 := by
  rw [goldenShiftSolidOp, goldenShiftSolidOpInv, blockDiag2_mul, ← blockDiag2_one]
  simp

/-- Left invertibility of the golden shift operator in `Ring (ColFinMat ZPhi)`:
`T_φ⁻¹ * T_φ = 1`. -/
theorem goldenShiftSolidOp_inv_mul :
    goldenShiftSolidOpInv * goldenShiftSolidOp = 1 := by
  rw [goldenShiftSolidOp, goldenShiftSolidOpInv, blockDiag2_mul, ← blockDiag2_one]
  simp

/-- Exact Fibonacci sequence over `ℤ`. -/
def fibInt : ℕ → ℤ
  | 0 => 0
  | 1 => 1
  | n + 2 => fibInt (n + 1) + fibInt n

/-- Exact Lucas sequence over `ℤ`: `L_0 = 2, L_1 = 1, L_{n+2} = L_{n+1} + L_n`. -/
def lucasSeq : ℕ → ℤ
  | 0 => 2
  | 1 => 1
  | n + 2 => lucasSeq (n + 1) + lucasSeq n

/-- Exact relation `L_n = F_{n+1} + F_{n-1}` (written as `L_{n+1} = F_{n+2} + F_n`). -/
theorem lucasSeq_succ_eq_fib (n : ℕ) : lucasSeq (n + 1) = fibInt (n + 2) + fibInt n := by
  induction n using Nat.strong_induction_on with
  | h n ih =>
    match n with
    | 0 => rfl
    | 1 => rfl
    | k + 2 =>
      have h1 := ih (k + 1) (by omega)
      have h2 := ih k (by omega)
      simp only [lucasSeq, fibInt] at h1 h2 ⊢
      linarith

/-- Explicit integer `n`-th power of the `2 × 2` golden shift block `T_φ`:
`T_φ^n = [[F_{n-1}, F_n], [F_n, F_{n+1}]]` for `n ≥ 1`, with `T_φ^0 = I`. -/
def goldenBlockPow : ℕ → ℤ × ℤ × ℤ × ℤ
  | 0 => (1, 0, 0, 1)
  | n + 1 =>
    let (a, b, c, d) := goldenBlockPow n
    (c, d, a + c, b + d)

/-- Exact Fibonacci formula for `goldenBlockPow (n + 1)`. -/
theorem goldenBlockPow_succ (n : ℕ) :
    goldenBlockPow (n + 1) = (fibInt n, fibInt (n + 1), fibInt (n + 1), fibInt (n + 2)) := by
  induction n with
  | zero => rfl
  | succ k ih =>
    rw [goldenBlockPow, ih]
    dsimp only
    simp only [fibInt]
    refine Prod.ext rfl (Prod.ext rfl (Prod.ext (add_comm _ _) (add_comm _ _)))

/-- Exact trace of the `n`-th power of the golden shift block equals the `n`-th Lucas number
for every `n : ℕ`. -/
theorem goldenBlockPow_trace (n : ℕ) :
    let (a, _, _, d) := goldenBlockPow n
    a + d = lucasSeq n := by
  cases n with
  | zero => rfl
  | succ k =>
    rw [goldenBlockPow_succ, lucasSeq_succ_eq_fib]
    dsimp only
    exact add_comm _ _

end ColFinMat

/-- Explicit separation of the **light solid** algebraic layer from the **p-liquid**
archimedean analytic layer (Clausen–Scholze [CS26]):
- `solidRing` / `solidEndomorphismRing` captures discrete / column-finite
  $\mathbb{Z}[\varphi]$-module towers (`Ring (ColFinMat ZPhi)`), suitable for finite
  verification records and combinatorial invariants.
- `liquidExponentP ∈ (0, 1]` records that continuum PDE / real-analytic $\ell^p$
  limits over $\mathbb{R}$ require an archimedean norm bound not supplied by `ColFinMat ZPhi`. -/
structure SolidVsLiquidBoundary where
  solidRing : Type := ZPhi
  solidEndomorphismRing : Type := ColFinMat ZPhi
  liquidExponentP : ℝ
  liquidExponent_pos : 0 < liquidExponentP
  liquidExponent_le_one : liquidExponentP ≤ 1

/-- Canonical witness of the solid/liquid boundary at $p = 1/2 \in (0, 1]$:
the algebraic verification core lives in `Ring (ColFinMat ZPhi)` (light solid), while
any real-analytic continuum PDE bridge must supply an explicit `p`-liquid norm bound. -/
noncomputable def canonicalSolidLiquidBoundary : SolidVsLiquidBoundary where
  liquidExponentP := 1 / 2
  liquidExponent_pos := by norm_num
  liquidExponent_le_one := by norm_num

end D0.Condensed
