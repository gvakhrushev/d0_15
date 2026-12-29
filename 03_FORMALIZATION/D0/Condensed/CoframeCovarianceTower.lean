import D0.Condensed.LightLiquidFunctor
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.LinearAlgebra.Matrix.Symmetric
import Mathlib.Topology.Algebra.InfiniteSum.Real
import Mathlib.Analysis.SpecialFunctions.Pow.Continuity

/-!
# D0.Condensed.CoframeCovarianceTower

The pullback of the diagonal form with entries (-1, 1, 1, 1) by a
matrix e is symmetric and has determinant -(det e)^2.

Separately, ten real coordinates encode a symmetric four by four matrix.
Truncation of finite strings of these coordinates is surjective. Compatible
sections with a uniform bound on each component glue naturally under
pullback. Symmetry holds for the reconstructed matrices. The tower has
no invertibility or signature hypothesis and can include the zero matrix.

A positive lower bound on the absolute coframe determinant can hold for
all stages of the unrestricted tower. At a test point, a uniform bound on
the unweighted sums of positive powers of the entries forces the entries
to vanish at infinity. The two bounds are then incompatible. A negative
determinant alone does not select between signature conventions.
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

/-- The determinant of the pullback is negative for an invertible coframe. -/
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

/-- Apply scalar gluing to the ten components of a compatible tower.
The bound is uniform in the point, length and component. The naturality
statement is proved below in `coframeCov_gluing_natural`. -/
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

/-! ## Part 5: Determinant estimates and their domain of application -/

/-- **Uniform Lorentzian Non-Degeneracy Lower Bound**:
If a 4D coframe satisfies `c ≤ |det e|` with `0 < c`, then the pulled-back metric satisfies
`det(coframeMetric e) ≤ -(c ^ 2) < 0`. -/
theorem coframeMetric_det_le_neg_sq (e : Matrix (Fin 4) (Fin 4) ℝ) {c : ℝ}
    (hc : 0 < c) (hdet : c ≤ |e.det|) :
    (coframeMetric e).det ≤ -(c ^ 2) ∧ (coframeMetric e).det < 0 := by
  rw [coframeMetric_det]
  have hsq : c ^ 2 ≤ e.det ^ 2 := by
    have h1 : c ^ 2 ≤ |e.det| ^ 2 := sq_le_sq' (by linarith) hdet
    rwa [sq_abs] at h1
  have hc2 : 0 < c ^ 2 := sq_pos_of_pos hc
  exact ⟨by linarith, by linarith⟩

/-- Stagewise reconstruction uses the last slot of each finite section.
It needs no bound on sums over the stages. -/
theorem coframeCov_stage_det {T : LightProfinite.{0}}
    (x : ∀ n, C(T, Fin n → Sym4Vec)) (t : T) (n : ℕ)
    (e : Matrix (Fin 4) (Fin 4) ℝ) {c : ℝ} (hc : 0 < c)
    (hreal : x (n + 1) t (Fin.last n) = vecOfSym4 (coframeMetric e))
    (hdet : c ≤ |e.det|) :
    let g := sym4OfVec (x (n + 1) t (Fin.last n))
    g.IsSymm ∧ g = coframeMetric e ∧ g.det ≤ -(c ^ 2) ∧ g.det < 0 := by
  dsimp only
  rw [hreal, sym4OfVec_vecOfSym4 _ (coframeMetric_isSymm e)]
  exact ⟨coframeMetric_isSymm e, rfl, coframeMetric_det_le_neg_sq e hc hdet⟩

/-- The identity coframe realizes the determinant bound at every stage in
a compatible tower without a bound on the sums of the component powers. -/
theorem coframeCov_constant_example (T : LightProfinite.{0}) :
    ∃ x : ∀ n, C(T, Fin n → Sym4Vec),
      (∀ n, coframeCovTruncHom T n (x (n + 1)) = x n) ∧
      ∀ (t : T) (n : ℕ),
        sym4OfVec (x (n + 1) t (Fin.last n)) = coframeMetric 1 ∧
        (sym4OfVec (x (n + 1) t (Fin.last n))).det = -1 := by
  refine ⟨fun _ => ContinuousMap.const T (fun _ => vecOfSym4 (coframeMetric 1)),
    fun _ => rfl, fun _ _ => ?_⟩
  change sym4OfVec (vecOfSym4 (coframeMetric 1)) = coframeMetric 1 ∧
    (sym4OfVec (vecOfSym4 (coframeMetric 1))).det = -1
  rw [sym4OfVec_vecOfSym4 _ (coframeMetric_isSymm _), coframeMetric_det]
  simp

/-- Conditional stage calculation for the bounded tower. For positive
`p` the hypotheses cannot all hold at a point, as shown below. -/
theorem coframeCov_gluing_lorentzian_nondegenerate (p B c : ℝ) (hB : 0 ≤ B) (hc : 0 < c)
    (T : LightProfinite.{0})
    (x : ∀ n, C(T, Fin n → Sym4Vec))
    (hcompat : ∀ n, coframeCovTruncHom T n (x (n + 1)) = x n)
    (hbound : ∀ (t : T) (N : ℕ) (k : Fin 10), ∑ i : Fin N, |x N t i k| ^ p ≤ B)
    (e : T → ℕ → Matrix (Fin 4) (Fin 4) ℝ)
    (hreal : ∀ (t : T) (n : ℕ), x (n + 1) t (Fin.last n) = vecOfSym4 (coframeMetric (e t n)))
    (hdet : ∀ (t : T) (n : ℕ), c ≤ |(e t n).det|)
    (t : T) (n : ℕ) :
    let g := coframeCov_gluing_matrix p B hB T x hcompat hbound t n
    g.IsSymm ∧ g = coframeMetric (e t n) ∧ g.det ≤ -(c ^ 2) ∧ g.det < 0 := by
  exact coframeCov_stage_det x t n (e t n) hc (hreal t n) (hdet t n)

/-- Symmetry and a uniform negative determinant bound pass to the entrywise limit. -/
theorem lorentzian_limit_det_le_neg_sq
    (A : ℕ → Matrix (Fin 4) (Fin 4) ℝ) (A_lim : Matrix (Fin 4) (Fin 4) ℝ)
    {c : ℝ} (hc : 0 < c)
    (hSymm : ∀ n, (A n).IsSymm)
    (hDet : ∀ n, (A n).det ≤ -(c ^ 2))
    (hLim : ∀ i j, Filter.Tendsto (fun n => A n i j) Filter.atTop (nhds (A_lim i j))) :
    A_lim.IsSymm ∧ A_lim.det ≤ -(c ^ 2) ∧ A_lim.det < 0 := by
  have hSymmLim : A_lim.IsSymm := by
    ext i j
    have h1 : Filter.Tendsto (fun n => A n j i) Filter.atTop (nhds (A_lim j i)) := hLim j i
    have h2 : Filter.Tendsto (fun n => A n i j) Filter.atTop (nhds (A_lim i j)) := hLim i j
    have hEq : (fun n => A n j i) = (fun n => A n i j) := by
      funext n
      have h := congrFun (congrFun (hSymm n).eq i) j
      simpa [Matrix.transpose_apply] using h
    rw [hEq] at h1
    exact tendsto_nhds_unique h1 h2
  have hDetLim : Filter.Tendsto (fun n => (A n).det) Filter.atTop (nhds A_lim.det) := by
    simp only [Matrix.det_apply]
    exact tendsto_finsetSum _ fun σ _ =>
      (tendsto_finsetProd _ fun i _ => hLim (σ i) i).const_smul _
  have hLe : A_lim.det ≤ -(c ^ 2) :=
    le_of_tendsto hDetLim (Filter.Eventually.of_forall hDet)
  have hc2 : 0 < c ^ 2 := sq_pos_of_pos hc
  exact ⟨hSymmLim, hLe, by linarith⟩

/-- At each test point the unweighted bound implies decay for positive powers. -/
theorem LightLiquidSection.tendsto_zero {p : ℝ} (hp : 0 < p) {T : LightProfinite.{0}}
    (u : LightLiquidSection p T) (t : T) :
    Filter.Tendsto (u.toFun t) Filter.atTop (nhds 0) := by
  obtain ⟨B, _, hB⟩ := u.exists_uniform_bound
  have hs : Summable (fun n => |u.toFun t n| ^ p) :=
    summable_of_sum_range_le (fun _ => Real.rpow_nonneg (abs_nonneg _) _) (hB t)
  have h := hs.tendsto_atTop_zero.rpow_const (p := p⁻¹) (Or.inr (by positivity))
  rw [tendsto_zero_iff_abs_tendsto_zero]
  simpa only [Real.rpow_rpow_inv (abs_nonneg _) hp.ne',
    Real.zero_rpow (inv_ne_zero hp.ne'), Function.comp_def] using h

/-- A single test point rules out a stage-independent positive coframe
determinant floor for a compatible, unweighted, positive-power bounded tower. -/
theorem coframeCov_no_uniform_floor {p B c : ℝ} (hp : 0 < p) (hB : 0 ≤ B) (hc : 0 < c)
    {T : LightProfinite.{0}} (t : T) (x : ∀ n, C(T, Fin n → Sym4Vec))
    (hcompat : ∀ n, coframeCovTruncHom T n (x (n + 1)) = x n)
    (hbound : ∀ (s : T) (N : ℕ) (k : Fin 10), ∑ i : Fin N, |x N s i k| ^ p ≤ B)
    (e : ℕ → Matrix (Fin 4) (Fin 4) ℝ)
    (hreal : ∀ n, x (n + 1) t (Fin.last n) = vecOfSym4 (coframeMetric (e n))) :
    ¬ ∀ n, c ≤ |(e n).det| := by
  intro hdet
  have h := lorentzian_limit_det_le_neg_sq
    (coframeCov_gluing_matrix p B hB T x hcompat hbound t) 0 hc
    (coframeCov_gluing_matrix_isSymm p B hB T x hcompat hbound t)
    (fun n => (coframeCov_stage_det x t n (e n) hc (hreal n) (hdet n)).2.2.1)
    (fun i j => LightLiquidSection.tendsto_zero hp
      (coframeCov_gluing p B hB T x hcompat hbound (sym4Index i j)) t)
  simpa [Matrix.det_zero (show Nonempty (Fin 4) from inferInstance)] using h.2.2

end D0.Condensed
