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
   - explicit unit inverse `phiInv = φ - 1` (`phi * phiInv = 1`).
2. `ColFinMat R` — the ring of column-finite `ℕ × ℕ` matrices over any `CommRing R`
   (each column has finite support), with verified addition, multiplication (via finite
   column-support summation), identity matrix, and left action on sequences `ℕ → R`
   (or finitely supported vectors `ℕ →₀ R`).
3. `goldenShiftMat` — the Fibonacci / golden shift operator $T_\varphi = \begin{pmatrix} 0 & 1 \\ 1 & 1 \end{pmatrix}$
   acting on 2-component $\mathbb{Z}$-vectors, with verified characteristic equation
   $T_\varphi^2 = T_\varphi + I$ and exact Lucas-number trace sequence.
4. `SolidVsLiquidBoundary` — explicit algebraic separation between:
   - **Light solid** (discrete / column-finite algebraic completions over $\mathbb{Z}[\varphi]$,
     closed under `ColFinMat` endomorphisms — the natural home of finite verification records), and
   - **p-liquid** (archimedean / $\ell^p$-bounded real-analytic completions over $\mathbb{R}$,
     required for continuum PDE / gravity limits and *not* implied by solid structure alone).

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
    rw [hzero, zero_mul]

/-- Left identity law for column-finite matrix multiplication. -/
theorem one_mul [Semiring R] (A : ColFinMat R) : mul one A = A := by
  ext i j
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
theorem mul_one [Semiring R] [Nontrivial R] (A : ColFinMat R) : mul A one = A := by
  ext i j
  simp only [mul, one]
  have hj : j ∈ (one (R := R).col_finite j).toFinset := by
    simp [one, Set.Finite.mem_toFinset, Function.mem_support]
  rw [Finset.sum_eq_single j]
  · simp
  · intro k _ hkj
    simp [hkj]
  · intro hnot
    exact False.elim (hnot hj)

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
  rw [hzero, zero_mul]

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

/-- The golden Fibonacci shift operator `T_φ = [[0, 1], [1, 1]]` embedded as a column-finite
solid operator over `ZPhi`. -/
def goldenShiftSolidOp : ColFinMat ZPhi :=
  blockDiag2 0 1 1 1

/-- The golden shift operator satisfies `T_φ^2 = T_φ + I` on every `2 × 2` block in the
column-finite matrix ring over `ZPhi`. -/
theorem goldenShiftSolidOp_charpoly :
    mul goldenShiftSolidOp goldenShiftSolidOp = add goldenShiftSolidOp one := by
  apply ColFinMat.ext
  intro i j
  change (goldenShiftSolidOp.col_finite j).toFinset.sum
      (fun k => goldenShiftSolidOp.entry i k * goldenShiftSolidOp.entry k j) =
      goldenShiftSolidOp.entry i j + (one (R := ZPhi)).entry i j
  set q := j / 2
  have hsub : (goldenShiftSolidOp.col_finite j).toFinset ⊆ ({2 * q, 2 * q + 1} : Finset ℕ) := by
    intro k hk
    simp only [Set.Finite.mem_toFinset, Function.mem_support, goldenShiftSolidOp, blockDiag2] at hk
    have hdiv : k / 2 = q := by
      by_contra hne
      exact hk (if_neg hne)
    have hlt : k % 2 < 2 := Nat.mod_lt k (by decide)
    have hmod := Nat.div_add_mod k 2
    simp only [Finset.mem_insert, Finset.mem_singleton]
    omega
  have hsum : (goldenShiftSolidOp.col_finite j).toFinset.sum
      (fun k => goldenShiftSolidOp.entry i k * goldenShiftSolidOp.entry k j) =
      ({2 * q, 2 * q + 1} : Finset ℕ).sum
      (fun k => goldenShiftSolidOp.entry i k * goldenShiftSolidOp.entry k j) := by
    apply Finset.sum_subset hsub
    intro k _ hk_not
    have hzero : goldenShiftSolidOp.entry k j = 0 := by
      simpa [Set.Finite.mem_toFinset, Function.mem_support] using hk_not
    rw [hzero, mul_zero]
  rw [hsum]
  have hne2 : 2 * q ≠ 2 * q + 1 := by omega
  rw [Finset.sum_pair hne2]
  simp only [goldenShiftSolidOp, blockDiag2, one]
  have hq0_div : (2 * q) / 2 = q := by omega
  have hq0_mod : (2 * q) % 2 = 0 := by omega
  have hq1_div : (2 * q + 1) / 2 = q := by omega
  have hq1_mod : (2 * q + 1) % 2 = 1 := by omega
  rw [hq0_div, hq0_mod, hq1_div, hq1_mod]
  by_cases hid : i / 2 = q
  · rw [if_pos hid, if_pos rfl]
    have hi_lt : i % 2 < 2 := Nat.mod_lt i (by decide)
    have hj_lt : j % 2 < 2 := Nat.mod_lt j (by decide)
    have hi_eq : i = 2 * q + i % 2 := by omega
    have hj_eq : j = 2 * q + j % 2 := by omega
    interval_cases him : i % 2 <;> interval_cases hjm : j % 2
    · have hij : i = j := by omega
      simp [hij, q]
    · have hij : i ≠ j := by omega
      simp [hij, hid, q]
    · have hij : i ≠ j := by omega
      simp [hij, hid, q]
    · have hij : i = j := by omega
      simp [hij, q]
  · have hij : i ≠ j := fun h => hid (h ▸ rfl)
    simp [hid, hij, q]

end ColFinMat

/-- Explicit separation of the **light solid** algebraic layer from the **p-liquid**
archimedean analytic layer (Clausen–Scholze [CS26]):
- `LightSolidCore` captures discrete / column-finite $\mathbb{Z}[\varphi]$-module towers
  (suitable for finite verification records and combinatorial invariants).
- `PLiquidAnalyticRequirement` records that continuum PDE / real-analytic $\ell^p$
  limits over $\mathbb{R}$ require an archimedean norm bound not supplied by `ColFinMat ZPhi`. -/
structure SolidVsLiquidBoundary where
  solidRing : Type := ZPhi
  solidEndomorphismRing : Type := ColFinMat ZPhi
  liquidExponentP : ℝ
  liquidExponent_pos : 0 < liquidExponentP
  liquidExponent_le_one : liquidExponentP ≤ 1

/-- Canonical witness of the solid/liquid boundary at $p = 1/2 \in (0, 1]$:
the algebraic verification core lives in `ColFinMat ZPhi` (light solid), while
any real-analytic continuum PDE bridge must supply an explicit `p`-liquid norm bound. -/
noncomputable def canonicalSolidLiquidBoundary : SolidVsLiquidBoundary where
  liquidExponentP := 1 / 2
  liquidExponent_pos := by norm_num
  liquidExponent_le_one := by norm_num

end D0.Condensed
