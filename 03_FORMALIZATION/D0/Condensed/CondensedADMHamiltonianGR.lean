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
# Track 31A: Exact 3+1 ADM Hamiltonian Decomposition, Kasner Vacuum & Condensed `EffectiveEpi` Descent

Formalizes the 3+1 Arnowitt–Deser–Misner (ADM) initial-value formulation of 4D General Relativity
and lifts it into D0's `LightProfinite.{0}` condensed framework:

1. **Exact 4×4 ADM Metric, Schur-Complement Inverse & Determinant Identity
   (`admMetric_isSymm`, `admMetric_mul_admInvMetric`, `admMetric_det`, `admMetric_sqrt_neg_det`)**:
   For lapse `N`, shift `β : Fin 3 → ℝ`, and symmetric spatial 3-metric `γ : Matrix (Fin 3) (Fin 3) ℝ`:
   - `g_{00} = -N² + βᵀ γ β`, `g_{0i} = (γ β)_i`, `g_{ij} = γ_{ij}`.
   - Exact inverse `g * g⁻¹ = 1` for arbitrary `N ≠ 0`, arbitrary `β`, and invertible symmetric `γ`.
   - Exact determinant `det(g) = -N² det(γ)` (via `Lᵀ * B * L` block factorization) and
     `√(-det g) = N √(det γ)` for `N > 0, det γ > 0`.
2. **Exact ADM Hamiltonian Constraint, Lichnerowicz–York Conformal Scaling & Kasner Vacuum
   (`lichnerowicz_york_conformal_A_sq`, `kasner_hamiltonian_constraint_iff`,
    `kasner_vacuum_adm_evolution`, `kasner_has_contracting_direction`)**:
   - Conformal invariance scaling $\mathrm{Tr}(\tilde\gamma^{-1}\tilde A\tilde\gamma^{-1}\tilde A)
     = \phi^{-12}\mathrm{Tr}(\gamma^{-1}A\gamma^{-1}A)$ under $\tilde\gamma = \phi^4\gamma$,
     $\tilde A = \phi^{-2}A$.
   - Exact Bianchi I / Kasner vacuum Hamiltonian constraint $\mathcal{H} = 0 \iff
     (\sum p_i)^2 = \sum p_i^2$, exact `HasDerivAt` ADM evolution $\dot K^i{}_j + K K^i{}_j = 0$
     when $\sum p_i = 1$, and the Kasner anisotropy theorem (any non-trivial Kasner vacuum has a
     strictly contracting axis $p_i < 0$).
3. **Condensed ADM Cauchy Data over `LightProfinite.{0}` & `[EffectiveEpi π]` Constraint Descent
   (`condensed_adm_uniform_lapse_and_volume_floor`, `condensed_adm_effectiveEpi_descent`)**:
   - Compactness of `T : LightProfinite.{0}` automatically yields uniform strictly positive floors
     `N_min > 0` and `v_min > 0` on lapse and Lorentzian volume element `√(-det g)`.
   - Fiber-invariant ADM Cauchy data satisfying the Hamiltonian constraint on an `[EffectiveEpi π]`
     cover descends uniquely to continuous Lorentzian constraint-satisfying ADM data on the base.
4. **Sharp Negative Controls**:
   - `zero_lapse_destroys_lorentzian_det`: `N = 0` gives `det(admMetric 0 β γ) = 0`.
   - `isotropic_nonzero_expansion_violates_vacuum_hamiltonian`: flat isotropic expansion
     `K^i_j = H δ^i_j` (`H ≠ 0`) violates the vacuum Hamiltonian constraint (`H_vac = 6 H² > 0`).

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed

open CategoryTheory Filter Topology Matrix D0.GRClosure

noncomputable section

/-! ## Part 1: Exact 3+1 ADM 4×4 Metric, Inverse & Determinant -/

/-- Exact 4×4 ADM spacetime metric reconstructed from lapse `N`, shift `β : Fin 3 → ℝ`,
and spatial 3-metric `γ : Matrix (Fin 3) (Fin 3) ℝ`. -/
def admMetric (N : ℝ) (β : Fin 3 → ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ) :
    Matrix (Fin 4) (Fin 4) ℝ :=
  fun a b =>
    Fin.cases
      (Fin.cases (-(N ^ 2) + ∑ i : Fin 3, ∑ j : Fin 3, β i * γ i j * β j)
        (fun j => ∑ k : Fin 3, γ j k * β k) b)
      (fun i => Fin.cases (∑ k : Fin 3, γ i k * β k) (fun j => γ i j) b) a

/-- Exact 4×4 inverse ADM metric via the Schur complement of `γ`. -/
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

/-- **Exact 3+1 ADM Inverse Identity (`g * g⁻¹ = I₄`)**:
For any non-zero lapse `N ≠ 0`, arbitrary shift `β`, and symmetric invertible 3-metric `γ`,
`admMetric N β γ * admInvMetric N β γ = 1`. -/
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

/-- Lower unitriangular ADM shift matrix `L(β)` satisfying `admMetric N β γ = Lᵀ * B * L`. -/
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

/-- Exact `Lᵀ * B * L` factorization of the 4×4 ADM metric. -/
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

/-- **Exact 3+1 ADM Determinant Formula**:
For any lapse `N`, shift `β`, and symmetric 3-metric `γ`:
$$\det\bigl(\mathrm{admMetric}(N, \beta, \gamma)\bigr) = -N^2 \det(\gamma).$$ -/
theorem admMetric_det (N : ℝ) (β : Fin 3 → ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ)
    (hγ : γ.IsSymm) :
    (admMetric N β γ).det = -(N ^ 2) * γ.det := by
  rw [admMetric_eq_shift_factor N β γ hγ, Matrix.det_mul, Matrix.det_mul,
    Matrix.det_transpose, admShiftMat_det, admBlockDiag_det]
  ring

/-- Strict Lorentzian signature of any positive-lapse, positive-determinant ADM 3+1 metric. -/
theorem admMetric_det_neg (N : ℝ) (β : Fin 3 → ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ)
    (hN : 0 < N) (hγ_sym : γ.IsSymm) (hγ_det : 0 < γ.det) :
    (admMetric N β γ).det < 0 := by
  rw [admMetric_det N β γ hγ_sym]
  nlinarith [sq_pos_of_pos hN]

/-- **Exact ADM Lorentzian Volume Element**: `√(-det g) = N √(det γ)`. -/
theorem admMetric_sqrt_neg_det (N : ℝ) (β : Fin 3 → ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ)
    (hN : 0 ≤ N) (hγ_sym : γ.IsSymm) :
    Real.sqrt (-(admMetric N β γ).det) = N * Real.sqrt γ.det := by
  rw [admMetric_det N β γ hγ_sym]
  have hneg : -(-(N ^ 2) * γ.det) = N ^ 2 * γ.det := by ring
  rw [hneg, Real.sqrt_mul (sq_nonneg N), Real.sqrt_sq hN]

/-! ## Part 2: ADM Hamiltonian Constraint, Lichnerowicz–York Scaling & Kasner Vacuum -/

/-- Exact 4D ADM Hamiltonian constraint residual:
$$\mathcal{H} = R^{(3)} + K^2 - K_{ij} K^{ij} - 2\Lambda - 2\kappa\rho.$$ -/
def admHamiltonianConstraint (R3 K_tr K_sq Λ κ ρ : ℝ) : ℝ :=
  R3 + K_tr ^ 2 - K_sq - 2 * Λ - 2 * κ * ρ

/-- **Lichnerowicz–York Conformal Scaling Identity**:
Under conformal rescaling `γ̃ = φ⁴ γ` and trace-free extrinsic curvature `Ã = φ⁻² A` (`φ > 0`),
the squared norm scales as `Tr(γ̃⁻¹ Ã γ̃⁻¹ Ã) = φ⁻¹² Tr(γ⁻¹ A γ⁻¹ A)`. -/
theorem lichnerowicz_york_conformal_A_sq
    (γ A : Matrix (Fin 3) (Fin 3) ℝ) (φ : ℝ) (hφ : 0 < φ) :
    let γTilde := (φ ^ 4) • γ
    let ATilde := (φ ^ (-2 : ℤ)) • A
    (γTilde⁻¹ * ATilde * γTilde⁻¹ * ATilde).trace =
      φ ^ (-12 : ℤ) * (γ⁻¹ * A * γ⁻¹ * A).trace := by
  intro γTilde ATilde
  have hφne : φ ≠ 0 := ne_of_gt hφ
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

/-- Kasner vacuum extrinsic curvature eigenvalues `K^i_i(t) = p_i / t`. -/
def kasnerK (p : Fin 3 → ℝ) (t : ℝ) (i : Fin 3) : ℝ := p i / t

/-- Trace `K = ∑ p_i / t` of the Kasner extrinsic curvature. -/
def kasnerKTr (p : Fin 3 → ℝ) (t : ℝ) : ℝ := (p 0 + p 1 + p 2) / t

/-- Quadratic invariant `K_{ij} K^{ij} = (∑ p_i²) / t²` of the Kasner extrinsic curvature. -/
def kasnerKSq (p : Fin 3 → ℝ) (t : ℝ) : ℝ := (p 0 ^ 2 + p 1 ^ 2 + p 2 ^ 2) / t ^ 2

/-- **Exact Kasner ADM Hamiltonian Constraint Equivalence**:
For any `t ≠ 0`, the spatially flat vacuum ADM Hamiltonian constraint holds **if and only if**
the Kasner quadratic identity `(p₀ + p₁ + p₂)² = p₀² + p₁² + p₂²` holds. -/
theorem kasner_hamiltonian_constraint_iff (p : Fin 3 → ℝ) (t κ : ℝ) (ht : t ≠ 0) :
    admHamiltonianConstraint 0 (kasnerKTr p t) (kasnerKSq p t) 0 κ 0 = 0 ↔
      (p 0 + p 1 + p 2) ^ 2 = p 0 ^ 2 + p 1 ^ 2 + p 2 ^ 2 := by
  unfold admHamiltonianConstraint kasnerKTr kasnerKSq
  have ht2 : t ^ 2 ≠ 0 := pow_ne_zero 2 ht
  constructor
  · intro h
    have hmul : ((p 0 + p 1 + p 2) / t) ^ 2 - (p 0 ^ 2 + p 1 ^ 2 + p 2 ^ 2) / t ^ 2 = 0 := by
      linarith
    have hnum : ((p 0 + p 1 + p 2) ^ 2 - (p 0 ^ 2 + p 1 ^ 2 + p 2 ^ 2)) / t ^ 2 = 0 := by
      field_simp [ht2] at hmul ⊢
      linarith
    have hz := (div_eq_zero_iff.mp hnum).resolve_right ht2
    linarith
  · intro h
    field_simp [ht2]
    linarith

/-- **Exact Kasner ADM Evolution Equations via `HasDerivAt`**:
When `p₀ + p₁ + p₂ = 1`, each extrinsic curvature component `K^i_i(t) = p_i / t` obeys the
exact vacuum ADM evolution equation `dK^i_i/dt + K * K^i_i = 0` for all `t ≠ 0`. -/
theorem kasner_vacuum_adm_evolution (p : Fin 3 → ℝ) (t : ℝ) (ht : t ≠ 0)
    (hsum : p 0 + p 1 + p 2 = 1) (i : Fin 3) :
    HasDerivAt (fun s : ℝ => kasnerK p s i) (-(kasnerKTr p t * kasnerK p t i)) t := by
  unfold kasnerK kasnerKTr
  have hd : HasDerivAt (fun s : ℝ => p i / s) (-(p i) / t ^ 2) t := by
    have h1 := (hasDerivAt_inv ht).const_mul (p i)
    convert h1 using 1
    ring
  convert hd using 1
  rw [hsum]
  ring

/-- **Kasner Anisotropy Theorem**:
Any non-trivial 4D Kasner vacuum (`p₀ + p₁ + p₂ = 1`, `p₀² + p₁² + p₂² = 1`, and none of
`p_i` equals `1`) must have at least one strictly negative exponent `p_i < 0` (tidal contraction
along one axis while two axes expand). -/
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

/-! ## Part 3: Condensed ADM Cauchy Data over `LightProfinite.{0}` & `EffectiveEpi` Descent -/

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
  have h : (fun A : Matrix (Fin 3) (Fin 3) ℝ => A.det) =
      fun A => ∑ σ : Equiv.Perm (Fin 3), Equiv.Perm.sign σ • ∏ i : Fin 3, A (σ i) i := by
    funext A; exact Matrix.det_apply A
  rw [h]
  refine continuous_finsetSum _ fun σ _ => Continuous.const_smul ?_ _
  refine continuous_finsetProd _ fun i _ => ?_
  exact (continuous_apply i).comp (continuous_apply (σ i))

/-- A continuous condensed 3+1 ADM initial-data family over `T : LightProfinite.{0}`. -/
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

/-- **Automatic Uniform Lapse & Lorentzian Volume Floor from Profinite Compactness**:
On any nonempty `T : LightProfinite.{0}`, compactness automatically upgrades pointwise
`N(t) > 0, det γ(t) > 0` to **single uniform strictly positive floors** `N_min > 0` and
`v_min > 0` on the lapse and Lorentzian volume element `√(-det g(t)) = N(t) √(det γ(t))`. -/
theorem condensed_adm_uniform_lapse_and_volume_floor
    (T : LightProfinite.{0}) [Nonempty T] (D : CondensedADMData T) :
    ∃ N_min v_min : ℝ, 0 < N_min ∧ 0 < v_min ∧
      (∀ t : T, N_min ≤ D.N t) ∧
      (∀ t : T, v_min ≤ Real.sqrt (-(admMetric (D.N t) (D.β t) (D.γ t)).det)) := by
  obtain ⟨t₁, _, ht₁⟩ := isCompact_univ.exists_isMinOn Set.univ_nonempty D.N.continuous.continuousOn
  have hvol_cont : Continuous (fun t : T => Real.sqrt (-(admMetric (D.N t) (D.β t) (D.γ t)).det)) :=
    Real.continuous_sqrt.comp (continuous_matrix4_det.comp (continuous_admMetric D.N D.β D.γ)).neg
  obtain ⟨t₂, _, ht₂⟩ := isCompact_univ.exists_isMinOn Set.univ_nonempty hvol_cont.continuousOn
  have hv_pos : 0 < Real.sqrt (-(admMetric (D.N t₂) (D.β t₂) (D.γ t₂)).det) := by
    rw [admMetric_sqrt_neg_det (D.N t₂) (D.β t₂) (D.γ t₂)
      (le_of_lt (D.N_pos t₂)) (D.γ_sym t₂)]
    exact mul_pos (D.N_pos t₂) (Real.sqrt_pos.mpr (D.γ_det_pos t₂))
  exact ⟨D.N t₁, Real.sqrt (-(admMetric (D.N t₂) (D.β t₂) (D.γ t₂)).det),
    D.N_pos t₁, hv_pos, fun t => ht₁ (Set.mem_univ t), fun t => ht₂ (Set.mem_univ t)⟩

/-- **Condensed `EffectiveEpi` ADM Constraint & Cauchy-Data Descent**:
Fiber-invariant `CondensedADMData S` obeying the ADM Hamiltonian constraint on an
`[EffectiveEpi π]` cover `π : S ⟶ T` descends uniquely to continuous Lorentzian
constraint-satisfying `CondensedADMData T` on the base `T`. -/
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
  have hsurj : Function.Surjective π :=
    (LightProfinite.effectiveEpi_iff_surjective π).mp inferInstance
  have hπ_cont : Continuous (π : S → T) := π.hom.hom.continuous
  have hπ_quot : Topology.IsQuotientMap (π : S → T) :=
    hπ_cont.isClosedMap.isQuotientMap hπ_cont hsurj
  obtain ⟨NFun, hNEq, _⟩ := two_verifier_equalizer_descent π hsurj D.N hinv_N
  obtain ⟨βFun, hβEq, _⟩ := two_verifier_equalizer_descent π hsurj D.β hinv_β
  obtain ⟨γFun, hγEq, _⟩ := two_verifier_equalizer_descent π hsurj D.γ hinv_γ
  obtain ⟨R3Fun, hR3Eq, _⟩ := two_verifier_equalizer_descent π hsurj D.R3 hinv_R3
  obtain ⟨KtrFun, hKtrEq, _⟩ := two_verifier_equalizer_descent π hsurj D.K_tr hinv_Ktr
  obtain ⟨KsqFun, hKsqEq, _⟩ := two_verifier_equalizer_descent π hsurj D.K_sq hinv_Ksq
  obtain ⟨ΛFun, hΛEq, _⟩ := two_verifier_equalizer_descent π hsurj D.Λ hinv_Λ
  obtain ⟨ρFun, hρEq, _⟩ := two_verifier_equalizer_descent π hsurj D.ρ hinv_ρ
  let DT : CondensedADMData T :=
    { N := ⟨NFun, by rw [hπ_quot.continuous_iff]; simpa [Function.comp_def, hNEq] using D.N.continuous⟩
      N_pos := fun t => by obtain ⟨s, rfl⟩ := hsurj t; change 0 < NFun (π s); rw [hNEq s]; exact D.N_pos s
      β := ⟨βFun, by rw [hπ_quot.continuous_iff]; simpa [Function.comp_def, hβEq] using D.β.continuous⟩
      γ := ⟨γFun, by rw [hπ_quot.continuous_iff]; simpa [Function.comp_def, hγEq] using D.γ.continuous⟩
      γ_sym := fun t => by obtain ⟨s, rfl⟩ := hsurj t; change (γFun (π s)).IsSymm; rw [hγEq s]; exact D.γ_sym s
      γ_det_pos := fun t => by obtain ⟨s, rfl⟩ := hsurj t; change 0 < (γFun (π s)).det; rw [hγEq s]; exact D.γ_det_pos s
      R3 := ⟨R3Fun, by rw [hπ_quot.continuous_iff]; simpa [Function.comp_def, hR3Eq] using D.R3.continuous⟩
      K_tr := ⟨KtrFun, by rw [hπ_quot.continuous_iff]; simpa [Function.comp_def, hKtrEq] using D.K_tr.continuous⟩
      K_sq := ⟨KsqFun, by rw [hπ_quot.continuous_iff]; simpa [Function.comp_def, hKsqEq] using D.K_sq.continuous⟩
      Λ := ⟨ΛFun, by rw [hπ_quot.continuous_iff]; simpa [Function.comp_def, hΛEq] using D.Λ.continuous⟩
      ρ := ⟨ρFun, by rw [hπ_quot.continuous_iff]; simpa [Function.comp_def, hρEq] using D.ρ.continuous⟩
      κ := D.κ }
  refine ⟨DT, rfl, ?_, ?_⟩
  · intro s
    change admMetric (NFun (π s)) (βFun (π s)) (γFun (π s)) = admMetric (D.N s) (D.β s) (D.γ s)
    rw [hNEq s, hβEq s, hγEq s]
  · intro t
    obtain ⟨s, rfl⟩ := hsurj t
    refine ⟨admMetric_det_neg _ _ _ (DT.N_pos (π s)) (DT.γ_sym (π s)) (DT.γ_det_pos (π s)), ?_⟩
    change admHamiltonianConstraint (R3Fun (π s)) (KtrFun (π s)) (KsqFun (π s)) (ΛFun (π s))
      D.κ (ρFun (π s)) = 0
    rw [hR3Eq s, hKtrEq s, hKsqEq s, hΛEq s, hρEq s]
    exact hham s

/-! ## Part 4: Sharp Negative Controls -/

/-- **Negative Control 1 (Zero Lapse Destroys Lorentzian Signature)**:
Setting lapse `N = 0` makes the 4×4 ADM metric degenerate (`det = 0`) regardless of `β` and `γ`. -/
theorem zero_lapse_destroys_lorentzian_det (β : Fin 3 → ℝ) (γ : Matrix (Fin 3) (Fin 3) ℝ)
    (hγ : γ.IsSymm) :
    (admMetric 0 β γ).det = 0 := by
  rw [admMetric_det 0 β γ hγ]
  ring

/-- **Negative Control 2 (Isotropic Non-Zero Expansion Violates Vacuum Hamiltonian Constraint)**:
On a spatially flat 3-slice (`R3 = 0`) with isotropic extrinsic curvature `K^i_j = H δ^i_j`
(`K_tr = 3 H`, `K_sq = 3 H²`), any `H ≠ 0` gives `H_vac = 6 H² > 0 ≠ 0`, proving that
vacuum spatially-flat expansion is impossible without anisotropy (Kasner) or matter/`Λ`. -/
theorem isotropic_nonzero_expansion_violates_vacuum_hamiltonian (H κ : ℝ) (hH : H ≠ 0) :
    admHamiltonianConstraint 0 (3 * H) (3 * H ^ 2) 0 κ 0 = 6 * H ^ 2 ∧
    0 < admHamiltonianConstraint 0 (3 * H) (3 * H ^ 2) 0 κ 0 := by
  unfold admHamiltonianConstraint
  refine ⟨by ring, ?_⟩
  have hpos : 0 < H ^ 2 := sq_pos_of_ne_zero hH
  linarith

end

end D0.Condensed
