import D0.Condensed.CoframeCovarianceTower
import D0.Condensed.MeasureKernelEquiv
import Mathlib.Topology.Instances.Matrix

/-!
# Reconstructing one metric from the ten streams of differences

The stage index counts successive increments on the same carrier. Each
stage is read directly from the finite input. The scalar measure of the
remaining clopen cell gives the same reading. The bound is on increments.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric

open CategoryTheory Matrix SectionOperator MeasureKernel Filter Topology

abbrev Mat := Matrix (Fin 4) (Fin 4) ℝ

/-- The inputs to the existing gluing, without a convergence, determinant
or realization field. The scalar B is common to the ten separate tests. -/
structure Data (p B : ℝ) (T : LightProfinite.{0}) where
  nonneg : 0 ≤ B
  x : ∀ n : ℕ, C(T, Fin n → Sym4Vec)
  compat : ∀ n, coframeCovTruncHom T n (x (n+1)) = x n
  bound : ∀ (t : T) (n : ℕ) (c : Fin 10), ∑ i : Fin n, |x n t i c| ^ p ≤ B

namespace Data

variable {p B : ℝ} {S T : LightProfinite.{0}} (u : Data p B T)

def stream (c : Fin 10) : LightLiquidSection p T :=
  coframeCov_gluing p B u.nonneg T u.x u.compat u.bound c

def inc (t : T) (i : ℕ) : Mat :=
  coframeCov_gluing_matrix p B u.nonneg T u.x u.compat u.bound t i

def stage (n : ℕ) (t : T) : Mat :=
  minkowski4 + ∑ i ∈ Finset.range n, u.inc t i

def endpoint (t : T) : Mat :=
  fun a b => minkowski4 a b + ∑' i, u.inc t i a b

theorem inc_apply (t : T) (i : ℕ) (a b : Fin 4) :
    u.inc t i a b = (u.stream (sym4Index a b)).toFun t i := rfl

theorem stream_eval (t : T) (n : ℕ) (i : Fin n) (c : Fin 10) :
    (u.stream c).toFun t i = u.x n t i c := by
  exact glue_eval u.nonneg (fun m => coframeCovComponent T m c (u.x m))
    (fun m => by
      ext s k
      exact congrFun (congrFun (congrFun (congrArg DFunLike.coe (u.compat m)) s) k) c)
    (fun s m => u.bound s m c) t n i

theorem stream_bound (t : T) (c : Fin 10) : Bound p B ((u.stream c).toFun t) := by
  intro n
  rw [← Fin.sum_univ_eq_sum_range (fun i => |(u.stream c).toFun t i| ^ p)]
  simp_rw [u.stream_eval]
  exact u.bound t n c

theorem stage_apply (n : ℕ) (t : T) (a b : Fin 4) :
    u.stage n t a b = minkowski4 a b + ∑ i ∈ Finset.range n, u.inc t i a b := by
  rw [stage, add_apply, Matrix.sum_apply]

theorem inc_eval (t : T) (n : ℕ) (i : Fin n) :
    u.inc t i = sym4OfVec (u.x n t i) := by
  ext a b
  exact u.stream_eval t n i (sym4Index a b)

/-- Reading a stage does not require selecting an infinite completion. -/
theorem finite_read (n : ℕ) (t : T) :
    u.stage n t = minkowski4 + ∑ i : Fin n, sym4OfVec (u.x n t i) := by
  rw [stage, ← Fin.sum_univ_eq_sum_range (u.inc t)]
  simp_rw [u.inc_eval t n]

/-- The zero-mass tower stores exactly the negative of the accumulated
change in its last clopen cell. This holds at every finite resolution. -/
theorem measure_read (hp : 0 < p) (h1 : p ≤ 1) (n : ℕ) (t : T) (a b : Fin 4) :
    u.stage n t a b = minkowski4 a b -
      (pack hp h1 (u.stream (sym4Index a b))).val.star n t := by
  rw [u.stage_apply, pack_star, sub_neg_eq_add]
  rfl

theorem inc_symm (t : T) (i : ℕ) : (u.inc t i).IsSymm :=
  coframeCov_gluing_matrix_isSymm p B u.nonneg T u.x u.compat u.bound t i

theorem stage_symm (n : ℕ) (t : T) : (u.stage n t).IsSymm := by
  ext a b
  rw [transpose_apply, u.stage_apply, u.stage_apply, minkowski4_isSymm.apply a b]
  exact congrArg (_ + ·) (Finset.sum_congr rfl fun i _ => (u.inc_symm t i).apply a b)

theorem endpoint_symm (t : T) : (u.endpoint t).IsSymm := by
  ext a b
  rw [transpose_apply]
  unfold endpoint
  rw [minkowski4_isSymm.apply a b]
  exact congrArg (_ + ·) (tsum_congr fun i => (u.inc_symm t i).apply a b)

theorem continuous_stage (n : ℕ) : Continuous (u.stage n) := by
  apply continuous_matrix
  intro a b
  simp_rw [u.stage_apply, u.inc_apply]
  exact continuous_const.add (continuous_finsetSum _ fun i _ =>
    (continuous_apply i).comp (u.stream _).continuous_toFun)

def pull (g : S ⟶ T) : Data p B S where
  nonneg := u.nonneg
  x n := (u.x n).comp g.hom.hom
  compat n := by
    ext s i c
    exact congrFun (congrFun (congrFun (congrArg DFunLike.coe (u.compat n)) (g s)) i) c
  bound s n c := u.bound (g s) n c

theorem pull_stream (g : S ⟶ T) (c : Fin 10) :
    (u.pull g).stream c = LightLiquidSection.pullback g (u.stream c) :=
  (coframeCov_gluing_natural p B u.nonneg g u.x u.compat u.bound c).symm

theorem pull_inc (g : S ⟶ T) (s : S) (i : ℕ) : (u.pull g).inc s i = u.inc (g s) i := by
  ext a b
  rw [inc_apply, u.pull_stream]
  rfl

theorem pull_stage (g : S ⟶ T) (n : ℕ) (s : S) : (u.pull g).stage n s = u.stage n (g s) := by
  simp only [stage, u.pull_inc]

theorem pull_endpoint (g : S ⟶ T) (s : S) : (u.pull g).endpoint s = u.endpoint (g s) := by
  ext a b
  exact congrArg (minkowski4 a b + ·) (tsum_congr fun i =>
    congrArg (fun A : Mat => A a b) (u.pull_inc g s i))

/-- A symmetric source is recovered from its successive differences.
The input at the last slot suffices because compatibility was checked. -/
theorem telescope (t : T) (G : ℕ → Mat) (h0 : G 0 = minkowski4)
    (hs : ∀ i, (G i).IsSymm)
    (hx : ∀ i, u.x (i+1) t (Fin.last i) = vecOfSym4 (G (i+1) - G i)) (n : ℕ) :
    u.stage n t = G n := by
  have h (i : ℕ) : u.inc t i = G (i+1) - G i := by
    change sym4OfVec (u.x (i+1) t (Fin.last i)) = _
    rw [hx, sym4OfVec_vecOfSym4 _ ((hs _).sub (hs _))]
  simp only [stage, h, Finset.sum_range_sub, h0, add_sub_cancel]

/-- Construct all finite slices of actual streams, including adversarial
continuations. This uses exactly the same input type as the reconstruction. -/
def ofStreams (hB : 0 ≤ B) (f : T → ℕ → Sym4Vec)
    (hc : ∀ i c, Continuous (fun t => f t i c))
    (hb : ∀ t c, Bound p B (fun i => f t i c)) : Data p B T where
  nonneg := hB
  x n := ⟨fun t i => f t i, continuous_pi fun i => continuous_pi (hc i)⟩
  compat _ := rfl
  bound t n c := by
    change ∑ i : Fin n, |f t i c| ^ p ≤ B
    rw [Fin.sum_univ_eq_sum_range (fun i => |f t i c| ^ p)]
    exact hb t c n

end Data

end D0.Condensed.IncrementMetric
