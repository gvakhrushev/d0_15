import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.LinearAlgebra.Matrix.Block
import Mathlib.LinearAlgebra.Matrix.NonsingularInverse
import D0.Condensed.CondensedLorentzianDescent
import D0.Condensed.CondensedSpectralActionGravity

/-!
# Track 31A. ADM matrices, a scalar constraint and continuous descent

The matrix identities use a lapse, a shift and a spatial block. Positive determinant
of the symmetric spatial block does not imply positive definiteness. For example,
diag(-1,-1,1) has determinant one. The determinant sign of the four-dimensional
matrix therefore does not certify that the supplied slice is spacelike.

We prescribe a scalar Hamiltonian residual and study a diagonal Kasner ansatz.
The family carries scalar inputs R3, K_tr and K_sq independently of the metric.
Descent preserves these data and the scalar equation. This does not construct
a curvature tensor, derive the constraints from field equations, impose the
momentum constraints or solve the ADM initial-value problem.
-/

namespace D0.Condensed

open CategoryTheory Matrix

noncomputable section

/-! ## Block matrices and their determinants -/

/-- ADM matrix with lower block γ and both mixed blocks built from γβ. -/
def admMetric (N : ℝ) (β : Fin 3 → ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ) :
    Matrix (Fin 4) (Fin 4) ℝ :=
  fun a b =>
    Fin.cases
      (Fin.cases (-(N ^ 2) + ∑ i : Fin 3, ∑ j : Fin 3, β i * γ i j * β j)
        (fun j => ∑ k : Fin 3, γ j k * β k) b)
      (fun i => Fin.cases (∑ k : Fin 3, γ i k * β k) (fun j => γ i j) b) a

/-- Candidate inverse, using totalized division and matrix inversion. -/
def admInvMetric (N : ℝ) (β : Fin 3 → ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ) :
    Matrix (Fin 4) (Fin 4) ℝ :=
  fun a b =>
    Fin.cases
      (Fin.cases (-1 / (N ^ 2)) (fun j => β j / (N ^ 2)) b)
      (fun i => Fin.cases (β i / (N ^ 2)) (fun j => γ⁻¹ i j - β i * β j / (N ^ 2)) b) a

/-- The 4×4 ADM metric is symmetric whenever the spatial 3-metric `γ` is symmetric. -/
theorem admMetric_isSymm (N : ℝ) (β : Fin 3 → ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ)
    (hγ : γ.IsSymm) : (admMetric N β γ).IsSymm := by
  ext a b
  refine Fin.cases ?_ (fun i => ?_) a <;> refine Fin.cases ?_ (fun j => ?_) b
  · simp [admMetric]
  · simp [admMetric]
  · simp [admMetric]
  · simp only [Matrix.transpose_apply, admMetric, Fin.cases_succ]
    exact congrFun (congrFun hγ.eq i) j

/-- The 4×4 inverse ADM metric is symmetric whenever `γ` is symmetric. -/
theorem admInvMetric_isSymm (N : ℝ) (β : Fin 3 → ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ)
    (hγ : γ.IsSymm) : (admInvMetric N β γ).IsSymm := by
  have hinv : γ⁻¹.IsSymm := inv_isSymm_of_isSymm γ hγ
  ext a b
  refine Fin.cases ?_ (fun i => ?_) a <;> refine Fin.cases ?_ (fun j => ?_) b
  · simp [admInvMetric]
  · simp [admInvMetric]
  · simp [admInvMetric]
  · simp only [Matrix.transpose_apply, admInvMetric, Fin.cases_succ]
    have hij : γ⁻¹ j i = γ⁻¹ i j := congrFun (congrFun hinv.eq i) j
    rw [hij]
    ring

/-- The inverse formula holds for symmetric invertible γ and nonzero lapse. -/
theorem admMetric_mul_admInvMetric (N : ℝ) (β : Fin 3 → ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ)
    (hN : N ≠ 0) (hγ_sym : γ.IsSymm) (hγ_det : γ.det ≠ 0) :
    admMetric N β γ * admInvMetric N β γ = 1 := by
  have hunit : IsUnit γ.det := isUnit_iff_ne_zero.mpr hγ_det
  have hmul : γ * γ⁻¹ = 1 := Matrix.mul_nonsing_inv γ hunit
  have hγinv : ∀ i j : Fin 3, ∑ k : Fin 3, γ i k * γ⁻¹ k j = (1 : Matrix (Fin 3) (Fin 3) ℝ) i j :=
    fun i j => congrFun (congrFun hmul i) j
  have hN2 : N ^ 2 ≠ 0 := pow_ne_zero 2 hN
  ext a b
  refine Fin.cases ?_ (fun i => ?_) a <;> refine Fin.cases ?_ (fun j => ?_) b
  · -- (0, 0) entry
    rw [Matrix.mul_apply, Fin.sum_univ_succ]
    simp only [admMetric, admInvMetric, Fin.cases_zero, Fin.cases_succ, Matrix.one_apply_eq]
    have hsum :
        (∑ k : Fin 3, (∑ l : Fin 3, γ k l * β l) * (β k / N ^ 2)) =
        (∑ i : Fin 3, ∑ j : Fin 3, β i * γ i j * β j) / N ^ 2 := by
      rw [Finset.sum_div]
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [Finset.sum_div, Finset.sum_mul]
      refine Finset.sum_congr rfl fun l _ => ?_
      ring
    rw [hsum]
    field_simp [hN2]
    ring
  · -- (0, j+1) entry
    rw [Matrix.mul_apply, Fin.sum_univ_succ]
    simp only [admMetric, admInvMetric, Fin.cases_zero, Fin.cases_succ,
      Matrix.one_apply_ne (Fin.succ_ne_zero j).symm]
    have hsum :
        (∑ k : Fin 3, (∑ l : Fin 3, γ k l * β l) * (γ⁻¹ k j - β k * β j / N ^ 2)) =
        β j - (∑ i : Fin 3, ∑ l : Fin 3, β i * γ i l * β l) * β j / N ^ 2 := by
      have hsplit :
          (∑ k : Fin 3, (∑ l : Fin 3, γ k l * β l) * (γ⁻¹ k j - β k * β j / N ^ 2)) =
          (∑ k : Fin 3, (∑ l : Fin 3, γ k l * β l) * γ⁻¹ k j) -
          (∑ k : Fin 3, (∑ l : Fin 3, γ k l * β l) * (β k * β j / N ^ 2)) := by
        rw [← Finset.sum_sub_distrib]
        refine Finset.sum_congr rfl fun k _ => by ring
      rw [hsplit]
      have h1 : (∑ k : Fin 3, (∑ l : Fin 3, γ k l * β l) * γ⁻¹ k j) = β j := by
        calc
          (∑ k : Fin 3, (∑ l : Fin 3, γ k l * β l) * γ⁻¹ k j)
              = ∑ k : Fin 3, ∑ l : Fin 3, (γ l k * γ⁻¹ k j) * β l := by
                refine Finset.sum_congr rfl fun k _ => ?_
                rw [Finset.sum_mul]
                refine Finset.sum_congr rfl fun l _ => ?_
                have hkl : γ k l = γ l k := congrFun (congrFun hγ_sym.eq l) k
                rw [hkl]; ring
          _ = ∑ l : Fin 3, (∑ k : Fin 3, γ l k * γ⁻¹ k j) * β l := by
                rw [Finset.sum_comm]
                refine Finset.sum_congr rfl fun l _ => by rw [Finset.sum_mul]
          _ = ∑ l : Fin 3, (1 : Matrix (Fin 3) (Fin 3) ℝ) l j * β l := by
                refine Finset.sum_congr rfl fun l _ => by rw [hγinv l j]
          _ = β j := by simp [Matrix.one_apply]
      have h2 :
          (∑ k : Fin 3, (∑ l : Fin 3, γ k l * β l) * (β k * β j / N ^ 2)) =
          (∑ i : Fin 3, ∑ l : Fin 3, β i * γ i l * β l) * β j / N ^ 2 := by
        rw [Finset.sum_mul, Finset.sum_div]
        refine Finset.sum_congr rfl fun k _ => ?_
        rw [Finset.sum_mul, Finset.sum_mul, Finset.sum_div]
        refine Finset.sum_congr rfl fun l _ => by ring
      rw [h1, h2]
    rw [hsum]
    field_simp [hN2]
    ring
  · -- (i+1, 0) entry
    rw [Matrix.mul_apply, Fin.sum_univ_succ]
    simp only [admMetric, admInvMetric, Fin.cases_zero, Fin.cases_succ,
      Matrix.one_apply_ne (Fin.succ_ne_zero i)]
    have hsum :
        (∑ k : Fin 3, γ i k * (β k / N ^ 2)) = (∑ k : Fin 3, γ i k * β k) / N ^ 2 := by
      rw [Finset.sum_div]
      refine Finset.sum_congr rfl fun k _ => by ring
    rw [hsum]
    field_simp [hN2]
    ring
  · -- (i+1, j+1) entry
    rw [Matrix.mul_apply, Fin.sum_univ_succ]
    simp only [admMetric, admInvMetric, Fin.cases_zero, Fin.cases_succ]
    have h1 : (1 : Matrix (Fin 4) (Fin 4) ℝ) i.succ j.succ =
        (1 : Matrix (Fin 3) (Fin 3) ℝ) i j := by
      simp [Matrix.one_apply, Fin.succ_inj]
    rw [h1]
    have hsplit :
        (∑ k : Fin 3, γ i k * (γ⁻¹ k j - β k * β j / N ^ 2)) =
        (∑ k : Fin 3, γ i k * γ⁻¹ k j) - (∑ k : Fin 3, γ i k * β k) * (β j / N ^ 2) := by
      have hsub :
          (∑ k : Fin 3, γ i k * (γ⁻¹ k j - β k * β j / N ^ 2)) =
          (∑ k : Fin 3, γ i k * γ⁻¹ k j) - ∑ k : Fin 3, γ i k * (β k * β j / N ^ 2) := by
        rw [← Finset.sum_sub_distrib]
        refine Finset.sum_congr rfl fun k _ => by ring
      rw [hsub]
      congr 1
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun k _ => by ring
    rw [hsplit, hγinv i j]
    ring

/-- Unit lower triangular change of variables implementing the shift. -/
def admShiftMat (β : Fin 3 → ℝ) : Matrix (Fin 4) (Fin 4) ℝ :=
  fun a b =>
    Fin.cases
      (Fin.cases (1 : ℝ) (fun _ => (0 : ℝ)) b)
      (fun i => Fin.cases (β i) (fun j => (1 : Matrix (Fin 3) (Fin 3) ℝ) i j) b) a

/-- Block-diagonal ADM core matrix `diag(-N², γ)`. -/
def admBlockDiag (N : ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ) : Matrix (Fin 4) (Fin 4) ℝ :=
  fun a b =>
    Fin.cases
      (Fin.cases (-(N ^ 2)) (fun _ => (0 : ℝ)) b)
      (fun i => Fin.cases (0 : ℝ) (fun j => γ i j) b) a

/-- Congruence with the block diagonal matrix for symmetric γ. -/
lemma admMetric_eq_shift_factor (N : ℝ) (β : Fin 3 → ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ)
    (hγ : γ.IsSymm) :
    admMetric N β γ = (admShiftMat β)ᵀ * admBlockDiag N γ * admShiftMat β := by
  ext a b
  refine Fin.cases ?_ (fun i => ?_) a <;> refine Fin.cases ?_ (fun j => ?_) b
  · simp [admMetric, admShiftMat, admBlockDiag, Matrix.mul_apply, Fin.sum_univ_succ, mul_assoc]
    ring
  · simp only [admMetric, admShiftMat, admBlockDiag, Matrix.mul_apply, Matrix.transpose_apply,
      Fin.sum_univ_succ, Fin.cases_zero, Fin.cases_succ, mul_zero, zero_add, one_mul]
    have hinner :
        (∑ x : Fin 3, (∑ y : Fin 3, β y * γ y x) * (1 : Matrix (Fin 3) (Fin 3) ℝ) x j) =
        ∑ y : Fin 3, γ j y * β y := by
      simp only [Matrix.one_apply, mul_ite, mul_one, mul_zero, Finset.sum_ite_eq',
        Finset.mem_univ, if_true]
      refine Finset.sum_congr rfl fun y _ => ?_
      have hyj : γ y j = γ j y := congrFun (congrFun hγ.eq j) y
      rw [hyj, mul_comm]
    exact hinner.symm
  · simp [admMetric, admShiftMat, admBlockDiag, Matrix.mul_apply, Fin.sum_univ_succ,
      Matrix.one_apply]
  · simp [admMetric, admShiftMat, admBlockDiag, Matrix.mul_apply, Fin.sum_univ_succ,
      Matrix.one_apply]

/-- `det (admShiftMat β) = 1` (lower unitriangular). -/
lemma admShiftMat_det (β : Fin 3 → ℝ) : (admShiftMat β).det = 1 := by
  rw [Matrix.det_succ_row_zero, Fin.sum_univ_succ]
  have htail :
      (∑ j : Fin 3, (-1 : ℝ) ^ (j.succ : ℕ) * admShiftMat β 0 j.succ *
        ((admShiftMat β).submatrix Fin.succ j.succ.succAbove).det) = 0 := by
    refine Finset.sum_eq_zero fun j _ => ?_
    simp [admShiftMat]
  rw [htail, add_zero]
  have hsub : (admShiftMat β).submatrix Fin.succ (Fin.succAbove 0) = 1 := by
    ext i j
    simp [admShiftMat, Fin.succAbove_zero]
  rw [hsub, Matrix.det_one]
  simp [admShiftMat]

/-- `det (admBlockDiag N γ) = -(N^2) * det γ`. -/
lemma admBlockDiag_det (N : ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ) :
    (admBlockDiag N γ).det = -(N ^ 2) * γ.det := by
  rw [Matrix.det_succ_row_zero]
  rw [Fin.sum_univ_succ]
  have htail :
      (∑ j : Fin 3, (-1 : ℝ) ^ (j.succ : ℕ) * admBlockDiag N γ 0 j.succ *
        ((admBlockDiag N γ).submatrix Fin.succ j.succ.succAbove).det) = 0 := by
    refine Finset.sum_eq_zero fun j _ => ?_
    simp [admBlockDiag]
  rw [htail, add_zero]
  have hsub : (admBlockDiag N γ).submatrix Fin.succ (Fin.succAbove 0) = γ := by
    ext i j
    simp [admBlockDiag, Fin.succAbove_zero]
  rw [hsub]
  simp [admBlockDiag]

/-- Eliminate the shift in the first column. No symmetry or invertibility
of the spatial block is needed for the determinant. -/
theorem admMetric_det_general (N : ℝ) (β : Fin 3 → ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ) :
    (admMetric N β γ).det = -(N ^ 2) * γ.det := by
  let M := admMetric N β γ * admShiftMat (-β)
  have h00 : M 0 0 = -(N ^ 2) := by
    have hs : (∑ i : Fin 3, (∑ j : Fin 3, γ i j * β j) * β i) =
        ∑ i : Fin 3, ∑ j : Fin 3, β i * γ i j * β j := by
      refine Finset.sum_congr rfl fun i _ => ?_
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun j _ => by ring
    unfold M
    rw [Matrix.mul_apply, Fin.sum_univ_succ]
    simp [admMetric, admShiftMat, hs]
  have hcol (i : Fin 3) : M i.succ 0 = 0 := by
    unfold M
    rw [Matrix.mul_apply, Fin.sum_univ_succ]
    simp [admMetric, admShiftMat]
  have hsub : M.submatrix Fin.succ Fin.succ = γ := by
    ext i j
    simp [M, Matrix.mul_apply, Fin.sum_univ_succ, admMetric, admShiftMat, Matrix.one_apply]
  have hdet : M.det = (admMetric N β γ).det := by
    unfold M
    rw [Matrix.det_mul, admShiftMat_det, mul_one]
  rw [← hdet, Matrix.det_succ_column_zero, Fin.sum_univ_succ]
  simp [h00, hcol, hsub]

/-- Specialization of the determinant formula to symmetric γ. -/
theorem admMetric_det (N : ℝ) (β : Fin 3 → ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ)
    (hγ : γ.IsSymm) :
    (admMetric N β γ).det = -(N ^ 2) * γ.det := by
  rw [admMetric_eq_shift_factor N β γ hγ, Matrix.det_mul, Matrix.det_mul,
    Matrix.det_transpose, admShiftMat_det, admBlockDiag_det]
  ring

/-- The sign depends only on the nonvanishing of the lapse and the sign of det γ. -/
theorem admMetric_det_neg_iff (N : ℝ) (β : Fin 3 → ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ) :
    (admMetric N β γ).det < 0 ↔ N ≠ 0 ∧ 0 < γ.det := by
  rw [admMetric_det_general, neg_mul, neg_lt_zero]
  constructor
  · intro h
    have hN : N ≠ 0 := by rintro rfl; simp at h
    exact ⟨hN, pos_of_mul_pos_right h (sq_nonneg N)⟩
  · rintro ⟨hN, hγ⟩
    exact mul_pos (sq_pos_of_ne_zero hN) hγ

/-- Positive lapse and positive spatial determinant give a negative determinant. -/
theorem admMetric_det_neg (N : ℝ) (β : Fin 3 → ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ)
    (hN : 0 < N) (hγ_sym : γ.IsSymm) (hγ_det : 0 < γ.det) :
    (admMetric N β γ).det < 0 := by
  rw [admMetric_det N β γ hγ_sym]
  exact mul_neg_of_neg_of_pos (neg_neg_of_pos (sq_pos_of_pos hN)) hγ_det

/-- With real square roots the formula extends to arbitrary lapse and γ. -/
theorem admMetric_sqrt_neg_det_abs (N : ℝ) (β : Fin 3 → ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ) :
    Real.sqrt (-(admMetric N β γ).det) = |N| * Real.sqrt γ.det := by
  rw [admMetric_det_general, neg_mul, neg_neg, Real.sqrt_mul (sq_nonneg N), Real.sqrt_sq_eq_abs]

/-- For nonnegative lapse the absolute value may be omitted. -/
theorem admMetric_sqrt_neg_det (N : ℝ) (β : Fin 3 → ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ)
    (hN : 0 ≤ N) (hγ_sym : γ.IsSymm) :
    Real.sqrt (-(admMetric N β γ).det) = N * Real.sqrt γ.det := by
  rw [admMetric_det N β γ hγ_sym, neg_mul, neg_neg, Real.sqrt_mul (sq_nonneg N), Real.sqrt_sq hN]

/-! ## The scalar constraint and a diagonal ansatz -/

/-- Prescribed ADM scalar residual as a function of six real inputs. -/
def admHamiltonianConstraint (R3 K_tr K_sq Λ κ ρ : ℝ) : ℝ :=
  R3 + K_tr ^ 2 - K_sq - 2 * Λ - 2 * κ * ρ

/-- Algebraic rescaling for arbitrary γ and A, with no trace or symmetry
condition. At φ = 0 the totalized inverses give zero on both sides. That
case is not an invertible conformal transformation. -/
theorem conformal_trace_scaling
    (γ A : Matrix (Fin 3) (Fin 3) ℝ) (φ : ℝ) :
    let γTilde := (φ ^ 4) • γ
    let ATilde := (φ ^ (-2 : ℤ)) • A
    (γTilde⁻¹ * ATilde * γTilde⁻¹ * ATilde).trace =
      φ ^ (-12 : ℤ) * (γ⁻¹ * A * γ⁻¹ * A).trace := by
  intro γTilde ATilde
  by_cases hφne : φ = 0
  · subst φ
    norm_num [γTilde, ATilde]

  have hφ4ne : φ ^ 4 ≠ 0 := pow_ne_zero 4 hφne
  have hinv_smul : γTilde⁻¹ = (φ ^ 4)⁻¹ • γ⁻¹ := by
    simp only [γTilde]
    rw [Matrix.inv_def, Matrix.inv_def, Matrix.det_smul, Fintype.card_fin,
      Matrix.adjugate_smul, Fintype.card_fin]
    ext i j
    simp only [Matrix.smul_apply, smul_eq_mul, Ring.inverse_eq_inv']
    field_simp [hφ4ne]
    ring
  rw [hinv_smul]
  simp only [ATilde, Matrix.smul_mul, Matrix.mul_smul, Matrix.trace_smul, smul_eq_mul]
  have hpow : φ ^ (-2 : ℤ) * ((φ ^ 4)⁻¹ * (φ ^ (-2 : ℤ) * (φ ^ 4)⁻¹)) = φ ^ (-12 : ℤ) := by
    rw [zpow_neg, zpow_neg, zpow_ofNat, zpow_ofNat]
    field_simp [hφne]
  calc
    φ ^ (-2 : ℤ) * ((φ ^ 4)⁻¹ * (φ ^ (-2 : ℤ) * ((φ ^ 4)⁻¹ * (γ⁻¹ * A * γ⁻¹ * A).trace)))
        = (φ ^ (-2 : ℤ) * ((φ ^ 4)⁻¹ * (φ ^ (-2 : ℤ) * (φ ^ 4)⁻¹))) *
          (γ⁻¹ * A * γ⁻¹ * A).trace := by ring
    _ = φ ^ (-12 : ℤ) * (γ⁻¹ * A * γ⁻¹ * A).trace := by rw [hpow]

/-- Positive-scale version of the algebraic trace identity. -/
theorem lichnerowicz_york_conformal_A_sq
    (γ A : Matrix (Fin 3) (Fin 3) ℝ) (φ : ℝ) (hφ : 0 < φ) :
    let γTilde := (φ ^ 4) • γ
    let ATilde := (φ ^ (-2 : ℤ)) • A
    (γTilde⁻¹ * ATilde * γTilde⁻¹ * ATilde).trace =
      φ ^ (-12 : ℤ) * (γ⁻¹ * A * γ⁻¹ * A).trace := by
  simpa only [abs_of_pos hφ] using conformal_trace_scaling γ A |φ|

/-- Diagonal ansatz with the convention Kᵢ = pᵢ / t. -/
def kasnerK (p : Fin 3 → ℝ) (t : ℝ) (i : Fin 3) : ℝ := p i / t

/-- Sum of the three diagonal entries. -/
def kasnerKTr (p : Fin 3 → ℝ) (t : ℝ) : ℝ := (p 0 + p 1 + p 2) / t

/-- Sum of the squares of the three diagonal entries. -/
def kasnerKSq (p : Fin 3 → ℝ) (t : ℝ) : ℝ := (p 0 ^ 2 + p 1 ^ 2 + p 2 ^ 2) / t ^ 2

/-- At nonzero time the flat vacuum scalar constraint gives the quadratic
relation alone. At t = 0 totalized division makes the residual zero for every p. -/
theorem kasner_hamiltonian_constraint_iff (p : Fin 3 → ℝ) (t κ : ℝ) (ht : t ≠ 0) :
    admHamiltonianConstraint 0 (kasnerKTr p t) (kasnerKSq p t) 0 κ 0 = 0 ↔
      (p 0 + p 1 + p 2) ^ 2 = p 0 ^ 2 + p 1 ^ 2 + p 2 ^ 2 := by
  simp only [admHamiltonianConstraint, kasnerKTr, kasnerKSq, mul_zero,
    zero_add, sub_zero, div_pow, ← sub_div, div_eq_zero_iff, pow_ne_zero 2 ht,
    or_false, sub_eq_zero]

/-- For a single component, the sum condition can be omitted exactly when
that component vanishes. -/
theorem kasner_component_evolution_iff (p : Fin 3 → ℝ) (t : ℝ) (ht : t ≠ 0) (i : Fin 3) :
    HasDerivAt (fun s : ℝ => kasnerK p s i) (-(kasnerKTr p t * kasnerK p t i)) t ↔
      p i = 0 ∨ p 0 + p 1 + p 2 = 1 := by
  unfold kasnerK kasnerKTr
  have hd : HasDerivAt (fun s : ℝ => p i / s) (-(p i) / t ^ 2) t := by
    convert (hasDerivAt_inv ht).const_mul (p i) using 1
    ring
  constructor
  · intro h
    have heq := h.unique hd
    field_simp at heq
    rw [← sub_eq_zero (a := p 0 + p 1 + p 2), ← mul_eq_zero]
    linarith
  · intro h
    convert hd using 1
    rcases h with hi | hsum
    · simp [hi]
    · rw [hsum]
      ring

/-- The sum condition suffices for the component ODE at nonzero time.
This computation uses no quadratic constraint. -/
theorem kasner_vacuum_adm_evolution (p : Fin 3 → ℝ) (t : ℝ) (ht : t ≠ 0)
    (hsum : p 0 + p 1 + p 2 = 1) (i : Fin 3) :
    HasDerivAt (fun s : ℝ => kasnerK p s i) (-(kasnerKTr p t * kasnerK p t i)) t := by
  exact (kasner_component_evolution_iff p t ht i).mpr (Or.inr hsum)

/-- The two Kasner identities force a negative exponent after excluding
permutations of (1,0,0). This sign test does not compute tidal forces. -/
theorem kasner_has_contracting_direction (p : Fin 3 → ℝ)
    (hsum : p 0 + p 1 + p 2 = 1)
    (hsq : p 0 ^ 2 + p 1 ^ 2 + p 2 ^ 2 = 1)
    (hnontriv : ∀ i : Fin 3, p i ≠ 1) :
    ∃ i : Fin 3, p i < 0 := by
  by_contra hall
  push Not at hall
  have h0 : 0 ≤ p 0 := hall 0
  have h1 : 0 ≤ p 1 := hall 1
  have h2 : 0 ≤ p 2 := hall 2
  have hcross : p 0 * p 1 + p 1 * p 2 + p 2 * p 0 = 0 := by nlinarith
  have hp01 : p 0 * p 1 = 0 := by nlinarith [mul_nonneg h0 h1, mul_nonneg h1 h2, mul_nonneg h2 h0]
  have hp12 : p 1 * p 2 = 0 := by nlinarith [mul_nonneg h0 h1, mul_nonneg h1 h2, mul_nonneg h2 h0]
  have hp20 : p 2 * p 0 = 0 := by nlinarith [mul_nonneg h0 h1, mul_nonneg h1 h2, mul_nonneg h2 h0]
  rcases mul_eq_zero.mp hp01 with h0z | h1z
  · rcases mul_eq_zero.mp hp12 with h1z' | h2z
    · exact hnontriv 2 (by linarith)
    · exact hnontriv 1 (by linarith)
  · rcases mul_eq_zero.mp hp20 with h2z | h0z
    · exact hnontriv 0 (by linarith)
    · exact hnontriv 2 (by linarith)

/-! ## Compact bounds and continuous descent -/

/-- Continuity of `admMetric` in `(N, β, γ)`. -/
theorem continuous_admMetric
    {X : Type*} [TopologicalSpace X]
    (N : C(X, ℝ)) (β : C(X, Fin 3 → ℝ)) (γ : C(X, Matrix (Fin 3) (Fin 3) ℝ)) :
    Continuous (fun x : X => admMetric (N x) (β x) (γ x)) := by
  refine continuous_pi fun a => continuous_pi fun b => ?_
  refine Fin.cases ?_ (fun i => ?_) a <;> refine Fin.cases ?_ (fun j => ?_) b
  · simp only [admMetric, Fin.cases_zero]
    refine (N.continuous.pow 2).neg.add ?_
    refine continuous_finsetSum _ fun i _ => continuous_finsetSum _ fun j _ => ?_
    have hβi : Continuous (fun x => β x i) := (continuous_apply i).comp β.continuous
    have hβj : Continuous (fun x => β x j) := (continuous_apply j).comp β.continuous
    have hγij : Continuous (fun x => γ x i j) :=
      (continuous_apply j).comp ((continuous_apply i).comp γ.continuous)
    exact (hβi.mul hγij).mul hβj
  · simp only [admMetric, Fin.cases_zero, Fin.cases_succ]
    refine continuous_finsetSum _ fun k _ => ?_
    have hγjk : Continuous (fun x => γ x j k) :=
      (continuous_apply k).comp ((continuous_apply j).comp γ.continuous)
    have hβk : Continuous (fun x => β x k) := (continuous_apply k).comp β.continuous
    exact hγjk.mul hβk
  · simp only [admMetric, Fin.cases_zero, Fin.cases_succ]
    refine continuous_finsetSum _ fun k _ => ?_
    have hγik : Continuous (fun x => γ x i k) :=
      (continuous_apply k).comp ((continuous_apply i).comp γ.continuous)
    have hβk : Continuous (fun x => β x k) := (continuous_apply k).comp β.continuous
    exact hγik.mul hβk
  · simp only [admMetric, Fin.cases_succ]
    exact (continuous_apply j).comp ((continuous_apply i).comp γ.continuous)

/-- Continuity of `Matrix.det` on `3 × 3` real matrices. -/
lemma continuous_matrix3_det :
    Continuous (fun A : Matrix (Fin 3) (Fin 3) ℝ => A.det) := by
  exact continuous_id.matrix_det

/-- Continuous matrix parameters and scalar data. The symbols K_tr and K_sq
are real inputs without a common tensor or an assumed sign for K_sq. -/
structure CondensedADMData (T : LightProfinite.{0}) where
  N : C(T, ℝ)
  N_pos : ∀ t : T, 0 < N t
  β : C(T, Fin 3 → ℝ)
  γ : C(T, Matrix (Fin 3) (Fin 3) ℝ)
  γ_sym : ∀ t : T, (γ t).IsSymm
  γ_det_pos : ∀ t : T, 0 < (γ t).det
  R3 : C(T, ℝ)
  K_tr : C(T, ℝ)
  K_sq : C(T, ℝ)
  Λ : C(T, ℝ)
  ρ : C(T, ℝ)
  κ : ℝ

/-- Compactness bounds the positive lapse and the volume factor uniformly.
The shift can be arbitrary and the parameter space may be empty. -/
theorem adm_uniform_lapse_and_volume_floor_of_compact
    {X : Type*} [TopologicalSpace X] [CompactSpace X]
    (N : C(X, ℝ)) (hN : ∀ x, 0 < N x) (β : X → Fin 3 → ℝ)
    (γ : C(X, Matrix (Fin 3) (Fin 3) ℝ)) (hγ : ∀ x, 0 < (γ x).det) :
    ∃ N_min v_min : ℝ, 0 < N_min ∧ 0 < v_min ∧
      (∀ x : X, N_min ≤ N x) ∧
      (∀ x : X, v_min ≤ Real.sqrt (-(admMetric (N x) (β x) (γ x)).det)) := by
  obtain ⟨n, hn, hle⟩ := isCompact_univ.exists_forall_le' N.continuous.continuousOn
    (fun x _ => hN x)
  have hv : Continuous (fun x => N x * Real.sqrt (γ x).det) :=
    N.continuous.mul (Real.continuous_sqrt.comp (continuous_matrix3_det.comp γ.continuous))
  obtain ⟨v, hvpos, hbound⟩ := isCompact_univ.exists_forall_le' hv.continuousOn
    (fun x _ => mul_pos (hN x) (Real.sqrt_pos.mpr (hγ x)))
  refine ⟨n, v, hn, hvpos, fun x => hle x (Set.mem_univ x), fun x => ?_⟩
  rw [admMetric_sqrt_neg_det_abs, abs_of_pos (hN x)]
  exact hbound x (Set.mem_univ x)

/-- Original specialization to a nonempty parameter space. -/
theorem condensed_adm_uniform_lapse_and_volume_floor
    (T : LightProfinite.{0}) [Nonempty T] (D : CondensedADMData T) :
    ∃ N_min v_min : ℝ, 0 < N_min ∧ 0 < v_min ∧
      (∀ t : T, N_min ≤ D.N t) ∧
      (∀ t : T, v_min ≤ Real.sqrt (-(admMetric (D.N t) (D.β t) (D.γ t)).det)) := by
  exact adm_uniform_lapse_and_volume_floor_of_compact D.N D.N_pos D.β D.γ D.γ_det_pos

/-- Descent of all eight continuous fields and the constant κ. The constraint
determines R3 from the other scalar fields, even at κ = 0. The readout of ρ
still requires fibre invariance when κ = 0. -/
theorem condensed_adm_data_descent
    {S T : LightProfinite.{0}} (π : S ⟶ T) [EffectiveEpi π]
    (D : CondensedADMData S)
    (hinv_N : ∀ s₁ s₂ : S, π s₁ = π s₂ → D.N s₁ = D.N s₂)
    (hinv_β : ∀ s₁ s₂ : S, π s₁ = π s₂ → D.β s₁ = D.β s₂)
    (hinv_γ : ∀ s₁ s₂ : S, π s₁ = π s₂ → D.γ s₁ = D.γ s₂)
    (hinv_Ktr : ∀ s₁ s₂ : S, π s₁ = π s₂ → D.K_tr s₁ = D.K_tr s₂)
    (hinv_Ksq : ∀ s₁ s₂ : S, π s₁ = π s₂ → D.K_sq s₁ = D.K_sq s₂)
    (hinv_Λ : ∀ s₁ s₂ : S, π s₁ = π s₂ → D.Λ s₁ = D.Λ s₂)
    (hinv_ρ : ∀ s₁ s₂ : S, π s₁ = π s₂ → D.ρ s₁ = D.ρ s₂)
    (hham : ∀ s : S, admHamiltonianConstraint (D.R3 s) (D.K_tr s) (D.K_sq s) (D.Λ s) D.κ (D.ρ s) = 0) :
    ∃! DT : CondensedADMData T,
      DT.κ = D.κ ∧
      (∀ s : S,
        DT.N (π s) = D.N s ∧ DT.β (π s) = D.β s ∧ DT.γ (π s) = D.γ s ∧
        DT.R3 (π s) = D.R3 s ∧ DT.K_tr (π s) = D.K_tr s ∧ DT.K_sq (π s) = D.K_sq s ∧
        DT.Λ (π s) = D.Λ s ∧ DT.ρ (π s) = D.ρ s) ∧
      (∀ t : T,
        (admMetric (DT.N t) (DT.β t) (DT.γ t)).det < 0 ∧
        admHamiltonianConstraint (DT.R3 t) (DT.K_tr t) (DT.K_sq t) (DT.Λ t) DT.κ (DT.ρ t) = 0) := by
  have hinv_R3 : ∀ a b : S, π a = π b → D.R3 a = D.R3 b := by
    intro a b h
    have ha := hham a
    have hb := hham b
    rw [hinv_Ktr a b h, hinv_Ksq a b h, hinv_Λ a b h, hinv_ρ a b h] at ha
    unfold admHamiltonianConstraint at ha hb
    linarith
  have hsurj : Function.Surjective π :=
    (LightProfinite.effectiveEpi_iff_surjective π).mp inferInstance
  have hπ_cont : Continuous (π : S → T) := π.hom.hom.continuous
  obtain ⟨NT, hNEq, uN⟩ :=
    (Records.continuous_readout_iff (π : S → T) hπ_cont hsurj D.N D.N.continuous).mp hinv_N
  obtain ⟨βT, hβEq, uβ⟩ :=
    (Records.continuous_readout_iff (π : S → T) hπ_cont hsurj D.β D.β.continuous).mp hinv_β
  obtain ⟨γT, hγEq, uγ⟩ :=
    (Records.continuous_readout_iff (π : S → T) hπ_cont hsurj D.γ D.γ.continuous).mp hinv_γ
  obtain ⟨R3T, hR3Eq, uR3⟩ :=
    (Records.continuous_readout_iff (π : S → T) hπ_cont hsurj D.R3 D.R3.continuous).mp hinv_R3
  obtain ⟨KtrT, hKtrEq, uKtr⟩ :=
    (Records.continuous_readout_iff (π : S → T) hπ_cont hsurj D.K_tr D.K_tr.continuous).mp hinv_Ktr
  obtain ⟨KsqT, hKsqEq, uKsq⟩ :=
    (Records.continuous_readout_iff (π : S → T) hπ_cont hsurj D.K_sq D.K_sq.continuous).mp hinv_Ksq
  obtain ⟨ΛT, hΛEq, uΛ⟩ :=
    (Records.continuous_readout_iff (π : S → T) hπ_cont hsurj D.Λ D.Λ.continuous).mp hinv_Λ
  obtain ⟨ρT, hρEq, uρ⟩ :=
    (Records.continuous_readout_iff (π : S → T) hπ_cont hsurj D.ρ D.ρ.continuous).mp hinv_ρ
  let DT : CondensedADMData T :=
    { N := NT
      N_pos := fun t => by
        obtain ⟨s, rfl⟩ := hsurj t
        rw [hNEq s]
        exact D.N_pos s
      β := βT
      γ := γT
      γ_sym := fun t => by
        obtain ⟨s, rfl⟩ := hsurj t
        rw [hγEq s]
        exact D.γ_sym s
      γ_det_pos := fun t => by
        obtain ⟨s, rfl⟩ := hsurj t
        rw [hγEq s]
        exact D.γ_det_pos s
      R3 := R3T
      K_tr := KtrT
      K_sq := KsqT
      Λ := ΛT
      ρ := ρT
      κ := D.κ }
  refine ⟨DT, ⟨rfl, fun s => ⟨hNEq s, hβEq s, hγEq s, hR3Eq s,
    hKtrEq s, hKsqEq s, hΛEq s, hρEq s⟩, ?_⟩, ?_⟩
  · intro t
    obtain ⟨s, rfl⟩ := hsurj t
    refine ⟨admMetric_det_neg _ _ _ (DT.N_pos (π s)) (DT.γ_sym (π s)) (DT.γ_det_pos (π s)), ?_⟩
    change admHamiltonianConstraint (R3T (π s)) (KtrT (π s)) (KsqT (π s)) (ΛT (π s))
      D.κ (ρT (π s)) = 0
    rw [hR3Eq s, hKtrEq s, hKsqEq s, hΛEq s, hρEq s]
    exact hham s
  · rintro ⟨N, hpos, β, γ, hsym, hdet, R3, Ktr, Ksq, Λ, ρ, κ⟩ ⟨hκ, heq, _⟩
    change κ = D.κ at hκ
    have hN := uN N fun s => (heq s).1
    have hβ := uβ β fun s => (heq s).2.1
    have hγ := uγ γ fun s => (heq s).2.2.1
    have hR3 := uR3 R3 fun s => (heq s).2.2.2.1
    have hKtr := uKtr Ktr fun s => (heq s).2.2.2.2.1
    have hKsq := uKsq Ksq fun s => (heq s).2.2.2.2.2.1
    have hΛ := uΛ Λ fun s => (heq s).2.2.2.2.2.2.1
    have hρ := uρ ρ fun s => (heq s).2.2.2.2.2.2.2
    subst N β γ R3 Ktr Ksq Λ ρ κ
    rfl

/-- Compatibility statement retaining only κ, the metric on the cover and
the base constraint. The full descent above needs no independent R3 invariance. -/
theorem condensed_adm_effectiveEpi_descent
    {S T : LightProfinite.{0}} (π : S ⟶ T) [EffectiveEpi π]
    (D : CondensedADMData S)
    (hinv_N : ∀ s₁ s₂ : S, π s₁ = π s₂ → D.N s₁ = D.N s₂)
    (hinv_β : ∀ s₁ s₂ : S, π s₁ = π s₂ → D.β s₁ = D.β s₂)
    (hinv_γ : ∀ s₁ s₂ : S, π s₁ = π s₂ → D.γ s₁ = D.γ s₂)
    (hinv_R3 : ∀ s₁ s₂ : S, π s₁ = π s₂ → D.R3 s₁ = D.R3 s₂)
    (hinv_Ktr : ∀ s₁ s₂ : S, π s₁ = π s₂ → D.K_tr s₁ = D.K_tr s₂)
    (hinv_Ksq : ∀ s₁ s₂ : S, π s₁ = π s₂ → D.K_sq s₁ = D.K_sq s₂)
    (hinv_Λ : ∀ s₁ s₂ : S, π s₁ = π s₂ → D.Λ s₁ = D.Λ s₂)
    (hinv_ρ : ∀ s₁ s₂ : S, π s₁ = π s₂ → D.ρ s₁ = D.ρ s₂)
    (hham : ∀ s : S, admHamiltonianConstraint (D.R3 s) (D.K_tr s) (D.K_sq s) (D.Λ s) D.κ (D.ρ s) = 0) :
    ∃ DT : CondensedADMData T,
      DT.κ = D.κ ∧
      (∀ s : S,
        admMetric (DT.N (π s)) (DT.β (π s)) (DT.γ (π s)) =
          admMetric (D.N s) (D.β s) (D.γ s)) ∧
      (∀ t : T,
        (admMetric (DT.N t) (DT.β t) (DT.γ t)).det < 0 ∧
        admHamiltonianConstraint (DT.R3 t) (DT.K_tr t) (DT.K_sq t) (DT.Λ t) DT.κ (DT.ρ t) = 0) := by
  have _ := hinv_R3
  obtain ⟨DT, ⟨hκ, hdata, hconstr⟩, _⟩ :=
    condensed_adm_data_descent π D hinv_N hinv_β hinv_γ hinv_Ktr hinv_Ksq hinv_Λ hinv_ρ hham
  refine ⟨DT, hκ, ?_, hconstr⟩
  intro s
  obtain ⟨hN, hβ, hγ, _⟩ := hdata s
  rw [hN, hβ, hγ]

/-! ## Degenerate lapse and isotropic data -/

/-- Zero lapse makes the determinant vanish. -/
theorem zero_lapse_destroys_lorentzian_det (β : Fin 3 → ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ)
    (hγ : γ.IsSymm) :
    (admMetric 0 β γ).det = 0 := by
  rw [admMetric_det 0 β γ hγ]
  ring

/-- For isotropic data with R3 = Λ = ρ = 0, nonzero H gives a positive residual. -/
theorem isotropic_nonzero_expansion_violates_vacuum_hamiltonian (H κ : ℝ) (hH : H ≠ 0) :
    admHamiltonianConstraint 0 (3 * H) (3 * H ^ 2) 0 κ 0 = 6 * H ^ 2 ∧
    0 < admHamiltonianConstraint 0 (3 * H) (3 * H ^ 2) 0 κ 0 := by
  unfold admHamiltonianConstraint
  refine ⟨by ring, ?_⟩
  have hpos : 0 < H ^ 2 := sq_pos_of_ne_zero hH
  linarith

end

end D0.Condensed
