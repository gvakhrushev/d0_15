import D0.Condensed.LightLiquidFunctor
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.LinearAlgebra.Matrix.Symmetric

/-!
# 4D Lorentzian Coframe Covariance Tower & Functorial `lim¹ = 0` (`D0.Condensed.CoframeCovarianceTower`)

Advances `ASSUMP-SMOOTH-COVARIANCE` from abstract scalar sequences (`D0.Condensed.LightLiquidFunctor`)
to **concrete 4D symmetric Lorentzian coframe covariance towers** over every `T : LightProfinite.{0}`:

1. **4D Minkowski Metric `minkowski4` & Coframe Pullback `coframeMetric e = eᵀ * η₄ * e`**:
   - `minkowski4_isSymm`: `η₄ = diag(-1, 1, 1, 1)` is symmetric,
   - `minkowski4_det`: `det η₄ = -1`,
   - `coframeMetric_isSymm`: `eᵀ * η₄ * e` is symmetric for every 4D coframe `e : Matrix (Fin 4) (Fin 4) ℝ`,
   - `coframeMetric_det`: `det (eᵀ * η₄ * e) = -(det e)^2`,
   - `coframeMetric_det_neg`: for every invertible 4D coframe (`det e ≠ 0`), `det (coframeMetric e) < 0`
     (exact Lorentzian non-degeneracy preservation),
   - **Negative Control (`coframeMetric_singular_det_zero`)**: if `det e = 0`, then `det (coframeMetric e) = 0`.
2. **Exact 10-Component Symmetric Tensor Coordinate Isomorphism (`Sym4Vec := Fin 10 → ℝ`)**:
   Explicit linear maps `sym4OfVec : Sym4Vec → Matrix (Fin 4) (Fin 4) ℝ` and
   `vecOfSym4 : Matrix (Fin 4) (Fin 4) ℝ → Sym4Vec` with:
   - `sym4OfVec_isSymm`: every image is a symmetric `4 × 4` matrix,
   - `vecOfSym4_sym4OfVec`: exact left-inverse on `Fin 10 → ℝ`,
   - `sym4OfVec_vecOfSym4`: exact reconstruction on every symmetric `4 × 4` matrix.
3. **Projective Tower of 4D Symmetric Coframe Covariance Sections (`coframeCovTower T`)**:
   For every `T : LightProfinite.{0}`, defines the projective tower
   `n ↦ C(T, Fin n → Sym4Vec)` with surjective truncation bonding maps `coframeCovTruncHom T n`,
   and proves **`coframeCovTower_lim1_vanishes`** (`lim¹ = 0` via `mittagLeffler_lim1_vanishes`).
4. **Functorial `p`-Liquid Metric Gluing (`coframeCov_gluing`)**:
   Every compatible uniformly `p`-liquid tower of 4D symmetric coframe covariance sections over
   `T : LightProfinite.{0}` glues uniquely to a 10-component `LightLiquidSection p T` tuple
   (equivalently a continuous symmetric `4 × 4` metric-covariance sequence `T → ℕ → Matrix (Fin 4) (Fin 4) ℝ`)
   that commutes strictly with pullback along every morphism `g : S ⟶ T` in `LightProfinite.{0}`.

Zero `sorry`, zero custom axioms.
-/

namespace D0.Condensed

open CategoryTheory Matrix

/-! ## Part 1: 4D Minkowski Metric & Lorentzian Coframe Pullback -/

/-- The 4D Minkowski signature vector `(-1, 1, 1, 1)`. -/
def minkowskiDiag : Fin 4 → ℝ :=
  ![-1, 1, 1, 1]

/-- The 4D Minkowski metric `η₄ = diag(-1, 1, 1, 1)`. -/
def minkowski4 : Matrix (Fin 4) (Fin 4) ℝ :=
  Matrix.diagonal minkowskiDiag

theorem minkowski4_isSymm : minkowski4.IsSymm :=
  Matrix.isSymm_diagonal minkowskiDiag

theorem minkowski4_det : minkowski4.det = -1 := by
  unfold minkowski4
  rw [Matrix.det_diagonal]
  simp [Fin.prod_univ_four, minkowskiDiag]

/-- Lorentzian metric pulled back by a 4D coframe `e : Matrix (Fin 4) (Fin 4) ℝ`:
`g(e) = eᵀ * η₄ * e`. -/
def coframeMetric (e : Matrix (Fin 4) (Fin 4) ℝ) : Matrix (Fin 4) (Fin 4) ℝ :=
  eᵀ * minkowski4 * e

theorem coframeMetric_isSymm (e : Matrix (Fin 4) (Fin 4) ℝ) :
    (coframeMetric e).IsSymm := by
  unfold coframeMetric Matrix.IsSymm
  rw [Matrix.transpose_mul, Matrix.transpose_mul, Matrix.transpose_transpose,
    minkowski4_isSymm.eq, Matrix.mul_assoc]

theorem coframeMetric_det (e : Matrix (Fin 4) (Fin 4) ℝ) :
    (coframeMetric e).det = -(e.det ^ 2) := by
  unfold coframeMetric
  rw [Matrix.det_mul, Matrix.det_mul, Matrix.det_transpose, minkowski4_det]
  ring

/-- **Lorentzian Non-Degeneracy Preservation**:
Every invertible 4D coframe (`e.det ≠ 0`) pulls back `η₄` to a strictly negative-determinant
symmetric Lorentzian metric (`det g(e) < 0`). -/
theorem coframeMetric_det_neg (e : Matrix (Fin 4) (Fin 4) ℝ) (he : e.det ≠ 0) :
    (coframeMetric e).det < 0 := by
  rw [coframeMetric_det]
  have hsq : 0 < e.det ^ 2 := sq_pos_of_ne_zero he
  linarith

/-- **Negative Control (Singular Coframe Collapse)**:
If a 4D coframe degenerates (`e.det = 0`), the pulled-back metric is singular (`det g(e) = 0`). -/
theorem coframeMetric_singular_det_zero (e : Matrix (Fin 4) (Fin 4) ℝ) (he : e.det = 0) :
    (coframeMetric e).det = 0 := by
  rw [coframeMetric_det, he]
  norm_num

/-! ## Part 2: Exact 10-Component Symmetric `4 × 4` Coordinate Isomorphism -/

/-- The 10 independent real components of a symmetric `4 × 4` tensor
ordered as `(00, 01, 02, 03, 11, 12, 13, 22, 23, 33)`. -/
abbrev Sym4Vec : Type := Fin 10 → ℝ

/-- Map an unordered index pair `(i, j) : Fin 4 × Fin 4` to its slot in `Fin 10`. -/
def sym4Index (i j : Fin 4) : Fin 10 :=
  match i.val, j.val with
  | 0, 0 => 0
  | 0, 1 | 1, 0 => 1
  | 0, 2 | 2, 0 => 2
  | 0, 3 | 3, 0 => 3
  | 1, 1 => 4
  | 1, 2 | 2, 1 => 5
  | 1, 3 | 3, 1 => 6
  | 2, 2 => 7
  | 2, 3 | 3, 2 => 8
  | _, _ => 9

theorem sym4Index_symm (i j : Fin 4) : sym4Index i j = sym4Index j i := by
  fin_cases i <;> fin_cases j <;> rfl

/-- Reconstruct a symmetric `4 × 4` matrix from its 10 independent components. -/
def sym4OfVec (v : Sym4Vec) : Matrix (Fin 4) (Fin 4) ℝ :=
  fun i j => v (sym4Index i j)

/-- Extract the 10 upper-triangular components of a `4 × 4` matrix. -/
def vecOfSym4 (A : Matrix (Fin 4) (Fin 4) ℝ) : Sym4Vec :=
  ![A 0 0, A 0 1, A 0 2, A 0 3, A 1 1, A 1 2, A 1 3, A 2 2, A 2 3, A 3 3]

theorem sym4OfVec_isSymm (v : Sym4Vec) : (sym4OfVec v).IsSymm := by
  ext i j
  change v (sym4Index j i) = v (sym4Index i j)
  rw [sym4Index_symm]

theorem vecOfSym4_sym4OfVec (v : Sym4Vec) : vecOfSym4 (sym4OfVec v) = v := by
  funext k
  fin_cases k <;> rfl

theorem sym4OfVec_vecOfSym4 (A : Matrix (Fin 4) (Fin 4) ℝ) (hA : A.IsSymm) :
    sym4OfVec (vecOfSym4 A) = A := by
  ext i j
  have hsym : ∀ a b : Fin 4, A a b = A b a := fun a b => by
    have := congrFun (congrFun hA.eq b) a
    simpa [Matrix.transpose_apply] using this
  fin_cases i <;> fin_cases j <;>
    simp only [sym4OfVec, vecOfSym4, sym4Index, Matrix.cons_val_zero, Matrix.cons_val_one,
      Matrix.cons_val, Fin.isValue] <;>
    first | rfl | exact hsym _ _

/-! ## Part 3: Projective Tower of 4D Symmetric Coframe Covariance Sections (`lim¹ = 0`) -/

/-- Continuous finite-stage truncation homomorphism on 4D symmetric covariance sections
`C(T, Fin (n + 1) → Sym4Vec) →+ C(T, Fin n → Sym4Vec)`. -/
def coframeCovTruncHom (T : LightProfinite.{0}) (n : ℕ) :
    C(T, Fin (n + 1) → Sym4Vec) →+ C(T, Fin n → Sym4Vec) where
  toFun f :=
    { toFun := fun t i => f t i.castSucc
      continuous_toFun := continuous_pi fun i =>
        (continuous_apply i.castSucc).comp f.continuous }
  map_zero' := by ext t i c; rfl
  map_add' _ _ := by ext t i c; rfl

/-- Every finite-stage 4D covariance truncation map `coframeCovTruncHom T n` is surjective
(extending by the continuous zero symmetric tensor in the last stage). -/
theorem coframeCovTruncHom_surjective (T : LightProfinite.{0}) (n : ℕ) :
    Function.Surjective (coframeCovTruncHom T n) := by
  intro f
  refine ⟨{
    toFun := fun t => Fin.snoc (f t) (0 : Sym4Vec)
    continuous_toFun := continuous_pi fun i => by
      refine Fin.lastCases ?_ ?_ i
      · simpa only [Fin.snoc_last] using continuous_const
      · intro j
        simpa only [Fin.snoc_castSucc] using (continuous_apply j).comp f.continuous
  }, ?_⟩
  ext t i c
  simp [coframeCovTruncHom, Fin.snoc_castSucc]

/-- Projective tower `n ↦ C(T, Fin n → Sym4Vec)` of 4D symmetric coframe covariance sections
over any `T : LightProfinite.{0}`. -/
def coframeCovTower (T : LightProfinite.{0}) : ProjectiveGroupTower where
  G n := C(T, Fin n → Sym4Vec)
  π := coframeCovTruncHom T

/-- **Functorial Mittag–Leffler `lim¹ = 0` for 4D Symmetric Coframe Covariance Towers**:
For every `T : LightProfinite.{0}`, `coframeCovTower T` has surjective Milnor shift
(`lim¹ = 0`). -/
theorem coframeCovTower_lim1_vanishes (T : LightProfinite.{0}) :
    Function.Surjective (coframeCovTower T).milnorShift :=
  (coframeCovTower T).mittagLeffler_lim1_vanishes (coframeCovTruncHom_surjective T)

/-! ## Part 4: Functorial `p`-Liquid 4D Coframe Covariance Gluing -/

/-- Extract the `c`-th scalar component (`c : Fin 10`) of a continuous 4D covariance section. -/
def coframeCovComponent (T : LightProfinite.{0}) (n : ℕ) (c : Fin 10)
    (f : C(T, Fin n → Sym4Vec)) : C(T, Fin n → ℝ) where
  toFun t i := f t i c
  continuous_toFun := continuous_pi fun i =>
    (continuous_apply c).comp ((continuous_apply i).comp f.continuous)

/-- **Functorial `p`-Liquid 4D Coframe Covariance Gluing Theorem**:
Any compatible tower `x : ∀ n, C(T, Fin n → Sym4Vec)` with a uniform per-component
`p`-liquid bound `B ≥ 0` glues to a 10-tuple of `LightLiquidSection p T` (equivalently
symmetric `4 × 4` Lorentzian/covariance tensors at every stage `n : ℕ` and point `t : T`),
commuting strictly with pullback along every morphism `g : S ⟶ T` in `LightProfinite.{0}`. -/
noncomputable def coframeCov_gluing (p B : ℝ) (hB : 0 ≤ B)
    (T : LightProfinite.{0})
    (x : ∀ n, C(T, Fin n → Sym4Vec))
    (hcompat : ∀ n, coframeCovTruncHom T n (x (n + 1)) = x n)
    (hbound : ∀ (t : T) (N : ℕ) (c : Fin 10), ∑ i : Fin N, |x N t i c| ^ p ≤ B) :
    Fin 10 → LightLiquidSection p T :=
  fun c =>
    lightLiquid_functorial_gluing p B hB T
      (fun n => coframeCovComponent T n c (x n))
      (fun n => by
        ext t i
        exact congrFun (congrFun (congrFun (congrArg DFunLike.coe (hcompat n)) t) i) c)
      (fun t N => hbound t N c)

/-- Reconstructed global symmetric `4 × 4` covariance matrix at point `t : T` and stage `n : ℕ`
from `coframeCov_gluing`, guaranteed symmetric (`IsSymm`). -/
noncomputable def coframeCov_gluing_matrix (p B : ℝ) (hB : 0 ≤ B)
    (T : LightProfinite.{0})
    (x : ∀ n, C(T, Fin n → Sym4Vec))
    (hcompat : ∀ n, coframeCovTruncHom T n (x (n + 1)) = x n)
    (hbound : ∀ (t : T) (N : ℕ) (c : Fin 10), ∑ i : Fin N, |x N t i c| ^ p ≤ B)
    (t : T) (n : ℕ) : Matrix (Fin 4) (Fin 4) ℝ :=
  sym4OfVec (fun c => (coframeCov_gluing p B hB T x hcompat hbound c).toFun t n)

theorem coframeCov_gluing_matrix_isSymm (p B : ℝ) (hB : 0 ≤ B)
    (T : LightProfinite.{0})
    (x : ∀ n, C(T, Fin n → Sym4Vec))
    (hcompat : ∀ n, coframeCovTruncHom T n (x (n + 1)) = x n)
    (hbound : ∀ (t : T) (N : ℕ) (c : Fin 10), ∑ i : Fin N, |x N t i c| ^ p ≤ B)
    (t : T) (n : ℕ) :
    (coframeCov_gluing_matrix p B hB T x hcompat hbound t n).IsSymm :=
  sym4OfVec_isSymm _

/-- Strict naturality of `coframeCov_gluing` under pullback along every `g : S ⟶ T`
in `LightProfinite.{0}`. -/
theorem coframeCov_gluing_natural (p B : ℝ) (hB : 0 ≤ B)
    {S T : LightProfinite.{0}} (g : S ⟶ T)
    (x : ∀ n, C(T, Fin n → Sym4Vec))
    (hcompat : ∀ n, coframeCovTruncHom T n (x (n + 1)) = x n)
    (hbound : ∀ (t : T) (N : ℕ) (c : Fin 10), ∑ i : Fin N, |x N t i c| ^ p ≤ B)
    (c : Fin 10) :
    LightLiquidSection.pullback g (coframeCov_gluing p B hB T x hcompat hbound c) =
    coframeCov_gluing p B hB S
      (fun n => (x n).comp g.hom.hom)
      (fun n => by
        ext s i k
        exact congrFun (congrFun (congrFun (congrArg DFunLike.coe (hcompat n)) (g s)) i) k)
      (fun s N k => hbound (g s) N k) c := by
  ext s n; rfl

end D0.Condensed
