import D0.Geometry.NoncommutativeDiracPropinquity
import D0.Condensed.LatremoliereTrekMetricPropinquity

/-!
# Noncommutative Curved Matrix Algebra `C(X_N) ⊗ M_4(ℂ)`: Schur Kernel, Leibniz Lip-Norm & Dual Trek Propinquity Metric

Closes the second open gap explicitly noted in `GenuineLatremolierePropinquity.lean`:
> *"the triangle inequality between grids and **the curved matrix case** remain open here."*

We lift the Latrémolière dual trek quantum propinquity metric from commutative scalar grids
`StageAlg N = (X_N → ℝ)` to the genuinely **noncommutative** finite-stage spinor/matrix
algebra `MatStageAlg N := GridSite N → Matrix (Fin 4) (Fin 4) ℂ` (`C(X_N) ⊗ M_4(ℂ)`):

1. **Exact Noncommutativity & Irreducibility / Schur's Lemma (`euclidGamma_noncommutative`,
   `euclidGamma_commutant_is_scalar`)**:
   - Proves `euclidGamma 0 * euclidGamma 1 ≠ euclidGamma 1 * euclidGamma 0`, so
     `MatStageAlg N` is strictly noncommutative.
   - Proves by direct block algebra on `Fin 4 × Fin 4` that a `4 × 4` complex matrix `M`
     commutes with all four Euclidean Clifford matrices `euclidGamma μ` **if and only if**
     `M = c • 1` (`c : ℂ`).

2. **Curved Spatially-Varying 4D Dirac + Base Lip-Norm (`ncCurvedLipNorm`, `ncFullLipNorm`)**:
   - For any spatially varying curved coframe field `e : (Fin 4 → ℝ) → Fin 4 → ℂ`,
     `curvedDiracOp e x := ∑ μ, e x μ • euclidGamma μ`, we prove the **exact noncommutative
     Leibniz inequality** for the matrix product `(A * B) x = A x * B x` under the
     submultiplicative Frobenius sup-norm `matSupFrobNorm`:
       `L_N^e(A * B) ≤ ‖A‖_{∞,F} · L_N^e(B) + L_N^e(A) · ‖B‖_{∞,F}`.
   - For the full 4-gamma fiber Lip-norm `ncFullLipNorm`, Schur's Lemma yields the **exact
     Rieffel scalar-kernel axiom**:
       `ncFullLipNorm hN A = 0 ↔ ∃ c : ℂ, ∀ x, A x = c • 1`.
   - Proves **quantitative curved-coframe stability** (`curvedDiracLipNorm_sub_le`):
     perturbing the curved coframe by `‖e₁ x μ - e₂ x μ‖ ≤ δ` shifts the commutator Lip-norm
     by at most `16 * δ * ‖A‖_{∞,F}`.

3. **Noncommutative Dual Trek Quantum Propinquity Metric (`ncTrekPropinquity`)**:
   - Defines noncommutative matrix states `NCState N` (convex combinations of site-spinor
     expectation states `⟨ψ_x, A(x) ψ_x⟩`), admissible noncommutative Leibniz tunnels
     `AdmissibleNCTunnel`, and finite treks `AdmissibleNCTrek`.
   - Constructs an explicit admissible noncommutative tunnel for all `N, M > 0`
     (`constLiftNCTunnel`, proving nonemptiness) and proves **all four metric axioms**:
     nonnegativity, reflexivity, exact symmetry (`ncTrekPropinquity_symm`), **exact triangle
     inequality** (`ncTrekPropinquity_triangle`), **exact multi-step non-degeneracy lower bound**
     `1 / (4 * max(N, M)) ≤ ncTrekPropinquity hN hM` for `N ≠ M` (via the isometric scalar
     embedding `scalarMat` + `fixed_readout_error`), and **exact definiteness**
     (`ncTrekPropinquity hN hM = 0 ↔ N = M`).

Epistemic boundary: `GR_closed=false`.
Zero `sorry`, zero custom `axiom`, zero `native_decide`.
-/

namespace D0.Geometry.NoncommutativeMatrixPropinquity

open Complex Matrix Finset
open D0.Geometry.NoncommutativeDiracPropinquity
open D0.Condensed.GenuinePropinquity

noncomputable section

/-! ## Part 1: Noncommutativity & Exact Schur's Lemma for `euclidGamma` -/

/-- `euclidGamma 0` and `euclidGamma 1` strictly fail to commute:
    the `4 × 4` Euclidean Clifford algebra is genuinely noncommutative. -/
theorem euclidGamma_noncommutative :
    euclidGamma 0 * euclidGamma 1 ≠ euclidGamma 1 * euclidGamma 0 := by
  intro h
  have h01 := congr_fun (congr_fun h 0) 1
  simp [euclidGamma, Matrix.mul_apply, Fin.sum_univ_four] at h01
  have hre := congr_arg Complex.im h01
  norm_num at hre

/-- **Exact Schur's Lemma for the 4D Euclidean Clifford Representation**:
    A `4 × 4` complex matrix `M` commutes with all four Euclidean gamma matrices `euclidGamma μ`
    **if and only if** `M` is a scalar multiple of the identity (`∃ c : ℂ, M = c • 1`). -/
theorem euclidGamma_commutant_is_scalar (M : Matrix (Fin 4) (Fin 4) ℂ) :
    (∀ μ : Fin 4, matComm (euclidGamma μ) M = 0) ↔ ∃ c : ℂ, M = c • (1 : Matrix (Fin 4) (Fin 4) ℂ) := by
  constructor
  · intro hcomm
    have heq : ∀ μ : Fin 4, euclidGamma μ * M = M * euclidGamma μ := fun μ =>
      sub_eq_zero.mp (hcomm μ)
    have h0 := fun i j => congr_fun (congr_fun (heq 0) i) j
    have h1 := fun i j => congr_fun (congr_fun (heq 1) i) j
    have h2 := fun i j => congr_fun (congr_fun (heq 2) i) j
    have h3 := fun i j => congr_fun (congr_fun (heq 3) i) j
    have e0_00 := h0 0 0; have e0_01 := h0 0 1; have e0_02 := h0 0 2; have e0_03 := h0 0 3
    have e0_10 := h0 1 0; have e0_11 := h0 1 1; have e0_12 := h0 1 2; have e0_13 := h0 1 3
    have e1_00 := h1 0 0; have e1_03 := h1 0 3
    have e2_00 := h2 0 0
    have e3_00 := h3 0 0; have e3_03 := h3 0 3; have e3_11 := h3 1 1; have e3_12 := h3 1 2
    simp only [euclidGamma, Matrix.mul_apply, Fin.sum_univ_four,
      Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one,
      Matrix.cons_val_fin_one, Matrix.head_cons, Matrix.head_fin_const,
      zero_mul, mul_zero, one_mul, mul_one, neg_mul, mul_neg, zero_add, add_zero] at
      e0_00 e0_01 e0_02 e0_03 e0_10 e0_11 e0_12 e0_13
      e1_00 e1_03 e2_00 e3_00 e3_03 e3_11 e3_12
    have h2I : (2 : ℂ) * I ≠ 0 := mul_ne_zero two_ne_zero Complex.I_ne_zero
    have hM01 : M 0 1 = 0 :=
      (mul_eq_zero.mp (show (2 : ℂ) * I * M 0 1 = 0 by
        linear_combination -e3_03 - I * e0_03)).resolve_left h2I
    have hM10 : M 1 0 = 0 :=
      (mul_eq_zero.mp (show (2 : ℂ) * I * M 1 0 = 0 by
        linear_combination e3_12 - I * e0_12)).resolve_left h2I
    have hM02 : M 0 2 = 0 :=
      (mul_eq_zero.mp (show (2 : ℂ) * I * M 0 2 = 0 by
        linear_combination -e3_00 - I * e0_00)).resolve_left h2I
    have hM20 : M 2 0 = 0 := by linear_combination e0_00 + hM02
    have hM13 : M 1 3 = 0 :=
      (mul_eq_zero.mp (show (2 : ℂ) * I * M 1 3 = 0 by
        linear_combination e3_11 - I * e0_11)).resolve_left h2I
    have hM31 : M 3 1 = 0 := by linear_combination e0_11 + hM13
    have hM03 : M 0 3 = 0 :=
      (mul_eq_zero.mp (show (2 : ℂ) * I * M 0 3 = 0 by
        linear_combination -e1_00 + I * e2_00)).resolve_left h2I
    have hM30 : M 3 0 = 0 := by linear_combination -e2_00 + hM03
    have hM21 : M 2 1 = 0 := by linear_combination e0_01 + hM03
    have hM33 : M 3 3 = M 0 0 := sub_eq_zero.mp
      ((mul_eq_zero.mp (show I * (M 3 3 - M 0 0) = 0 by
        linear_combination -e1_03)).resolve_left Complex.I_ne_zero)
    have hM11_eq : M 1 1 = M 0 0 := by linear_combination -e0_13 + hM33
    refine ⟨M 0 0, ?_⟩
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp only [Matrix.smul_apply, Matrix.one_apply, smul_eq_mul, mul_one, mul_zero,
        Fin.isValue, ↓reduceIte, Fin.reduceEq]
    · rfl
    · exact hM01
    · exact hM02
    · exact hM03
    · exact hM10
    · exact hM11_eq
    · linear_combination -e0_10 + hM30
    · exact hM13
    · exact hM20
    · exact hM21
    · exact e0_02
    · linear_combination e0_03 + hM01
    · exact hM30
    · exact hM31
    · linear_combination e0_12 + hM10
    · exact hM33
  · rintro ⟨c, rfl⟩ μ
    unfold matComm
    simp [Matrix.mul_smul, Matrix.smul_mul]

/-! ## Part 2: Noncommutative Curved Matrix Algebra `C(X_N) ⊗ M_4(ℂ)` & Exact Leibniz Lip-Norm -/

/-- Noncommutative stage algebra `A_N^{NC} = C(X_N) ⊗ M_4(ℂ)`. -/
abbrev MatStageAlg (N : ℕ) := GridSite N → Matrix (Fin 4) (Fin 4) ℂ

/-- Pointwise noncommutative matrix product on `MatStageAlg N`. -/
def matMul {N : ℕ} (A B : MatStageAlg N) : MatStageAlg N :=
  fun x => A x * B x

/-- Frobenius sup-norm `‖A‖_{∞,F} = sup_{x ∈ X_N} ‖A(x)‖_F`. -/
def matSupFrobNorm {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) : ℝ :=
  Finset.univ.sup' ⟨fun _ => ⟨0, hN⟩, Finset.mem_univ _⟩ (fun x => frobNorm (A x))

theorem frobNorm_le_matSupFrobNorm {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) (x : GridSite N) :
    frobNorm (A x) ≤ matSupFrobNorm hN A :=
  Finset.le_sup' (fun x => frobNorm (A x)) (Finset.mem_univ x)

theorem matSupFrobNorm_nonneg {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) :
    0 ≤ matSupFrobNorm hN A :=
  (frobNorm_nonneg (A (fun _ => ⟨0, hN⟩))).trans (frobNorm_le_matSupFrobNorm hN A _)

/-- Submultiplicativity of the noncommutative Frobenius sup-norm: `‖A * B‖_{∞,F} ≤ ‖A‖_{∞,F} · ‖B‖_{∞,F}`. -/
theorem matSupFrobNorm_mul_le {N : ℕ} (hN : 0 < N) (A B : MatStageAlg N) :
    matSupFrobNorm hN (matMul A B) ≤ matSupFrobNorm hN A * matSupFrobNorm hN B := by
  unfold matSupFrobNorm matMul
  rw [Finset.sup'_le_iff]
  intro x _
  exact (frobNorm_mul_le (A x) (B x)).trans
    (mul_le_mul (frobNorm_le_matSupFrobNorm hN A x) (frobNorm_le_matSupFrobNorm hN B x)
      (frobNorm_nonneg _) (matSupFrobNorm_nonneg hN A))

/-- Base-torus pairwise Frobenius difference quotient on `MatStageAlg N`. -/
def matGridSlope {N : ℕ} (A : MatStageAlg N) (p : GridSite N × GridSite N) : ℝ :=
  if p.1 = p.2 then 0 else frobNorm (A p.1 - A p.2) / torusDist (embedGrid N p.1) (embedGrid N p.2)

/-- Base Lipschitz seminorm `L_N^{base}(A)` on `MatStageAlg N`. -/
def matBaseLipNorm {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) : ℝ :=
  Finset.univ.sup' ⟨(fun _ => ⟨0, hN⟩, fun _ => ⟨0, hN⟩), Finset.mem_univ _⟩ (matGridSlope A)

theorem matBaseLipNorm_nonneg {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) :
    0 ≤ matBaseLipNorm hN A := by
  let p₀ : GridSite N × GridSite N := (fun _ => ⟨0, hN⟩, fun _ => ⟨0, hN⟩)
  have h0 : 0 ≤ matGridSlope A p₀ := by simp [matGridSlope]
  exact h0.trans (Finset.le_sup' (matGridSlope A) (Finset.mem_univ p₀))

theorem frobNorm_sub_le_matBaseLipNorm {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) (x y : GridSite N) :
    frobNorm (A x - A y) ≤ matBaseLipNorm hN A * torusDist (embedGrid N x) (embedGrid N y) := by
  by_cases hxy : x = y
  · subst hxy
    simp [frobNorm_zero, torusDist_self]
  · have hpos : 0 < torusDist (embedGrid N x) (embedGrid N y) := by
      have hne : torusDist (embedGrid N x) (embedGrid N y) ≠ 0 := by
        intro hz
        exact hxy (embedGrid_injective
          ((torusDist_eq_zero_iff (embedGrid_bounds N x) (embedGrid_bounds N y)).mp hz))
      exact lt_of_le_of_ne
        (torusDist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le N y)) (Ne.symm hne)
    have hle : matGridSlope A (x, y) ≤ matBaseLipNorm hN A :=
      Finset.le_sup' (matGridSlope A) (Finset.mem_univ (x, y))
    unfold matGridSlope at hle
    simp only [hxy, ↓reduceIte] at hle
    exact (div_le_iff₀ hpos).mp hle

theorem matBaseLipNorm_le_of_bound {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) {K : ℝ} (hK : 0 ≤ K)
    (h : ∀ x y : GridSite N, frobNorm (A x - A y) ≤ K * torusDist (embedGrid N x) (embedGrid N y)) :
    matBaseLipNorm hN A ≤ K := by
  unfold matBaseLipNorm
  rw [Finset.sup'_le_iff]
  rintro ⟨x, y⟩ _
  unfold matGridSlope
  split_ifs with hxy
  · exact hK
  · have hpos : 0 < torusDist (embedGrid N x) (embedGrid N y) := by
      have hne : torusDist (embedGrid N x) (embedGrid N y) ≠ 0 := by
        intro hz
        exact hxy (embedGrid_injective
          ((torusDist_eq_zero_iff (embedGrid_bounds N x) (embedGrid_bounds N y)).mp hz))
      exact lt_of_le_of_ne
        (torusDist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le N y)) (Ne.symm hne)
    exact (div_le_iff₀ hpos).mpr (h x y)

/-- **Exact Noncommutative Base Leibniz Inequality**:
    `L_N^{base}(A * B) ≤ ‖A‖_{∞,F} · L_N^{base}(B) + L_N^{base}(A) · ‖B‖_{∞,F}`. -/
theorem matBaseLipNorm_leibniz {N : ℕ} (hN : 0 < N) (A B : MatStageAlg N) :
    matBaseLipNorm hN (matMul A B) ≤
      matSupFrobNorm hN A * matBaseLipNorm hN B + matBaseLipNorm hN A * matSupFrobNorm hN B := by
  refine matBaseLipNorm_le_of_bound hN _
    (add_nonneg (mul_nonneg (matSupFrobNorm_nonneg hN A) (matBaseLipNorm_nonneg hN B))
      (mul_nonneg (matBaseLipNorm_nonneg hN A) (matSupFrobNorm_nonneg hN B))) fun x y => ?_
  have hsplit : A x * B x - A y * B y = A x * (B x - B y) + (A x - A y) * B y := by noncomm_ring
  unfold matMul
  rw [hsplit]
  have h1 : frobNorm (A x * (B x - B y)) ≤
      matSupFrobNorm hN A * (matBaseLipNorm hN B * torusDist (embedGrid N x) (embedGrid N y)) :=
    (frobNorm_mul_le _ _).trans
      (mul_le_mul (frobNorm_le_matSupFrobNorm hN A x) (frobNorm_sub_le_matBaseLipNorm hN B x y)
        (frobNorm_nonneg _) (matSupFrobNorm_nonneg hN A))
  have h2 : frobNorm ((A x - A y) * B y) ≤
      (matBaseLipNorm hN A * torusDist (embedGrid N x) (embedGrid N y)) * matSupFrobNorm hN B :=
    (frobNorm_mul_le _ _).trans
      (mul_le_mul (frobNorm_sub_le_matBaseLipNorm hN A x y) (frobNorm_le_matSupFrobNorm hN B y)
        (frobNorm_nonneg _)
        (mul_nonneg (matBaseLipNorm_nonneg hN A)
          (torusDist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le N y))))
  exact (frobNorm_add_le _ _).trans (by linarith)

/-- Curved spatially-varying fiber Dirac operator `D_e(x) = ∑_μ e(x, μ) γ_μ` at `x ∈ [0, 1)⁴`. -/
def curvedDiracOp (e : (Fin 4 → ℝ) → Fin 4 → ℂ) (x : Fin 4 → ℝ) : Matrix (Fin 4) (Fin 4) ℂ :=
  ∑ μ : Fin 4, e x μ • euclidGamma μ

/-- Curved fiber-Dirac commutator Lip-norm `sup_{x ∈ X_N} ‖[D_e(x), A(x)]‖_F`. -/
def curvedDiracLipNorm {N : ℕ} (hN : 0 < N) (e : (Fin 4 → ℝ) → Fin 4 → ℂ)
    (A : MatStageAlg N) : ℝ :=
  Finset.univ.sup' ⟨fun _ => ⟨0, hN⟩, Finset.mem_univ _⟩
    (fun x => frobNorm (matComm (curvedDiracOp e (embedGrid N x)) (A x)))

theorem curvedDiracLipNorm_nonneg {N : ℕ} (hN : 0 < N) (e : (Fin 4 → ℝ) → Fin 4 → ℂ)
    (A : MatStageAlg N) : 0 ≤ curvedDiracLipNorm hN e A :=
  (frobNorm_nonneg _).trans (Finset.le_sup' _ (Finset.mem_univ (fun _ => ⟨0, hN⟩)))

/-- **Exact Noncommutative Curved-Dirac Leibniz Inequality**:
    For any spatially varying curved coframe `e` and any `A, B ∈ C(X_N) ⊗ M_4(ℂ)`,
    `L_{D_e}(A * B) ≤ ‖A‖_{∞,F} · L_{D_e}(B) + L_{D_e}(A) · ‖B‖_{∞,F}`. -/
theorem curvedDiracLipNorm_leibniz {N : ℕ} (hN : 0 < N) (e : (Fin 4 → ℝ) → Fin 4 → ℂ)
    (A B : MatStageAlg N) :
    curvedDiracLipNorm hN e (matMul A B) ≤
      matSupFrobNorm hN A * curvedDiracLipNorm hN e B +
      curvedDiracLipNorm hN e A * matSupFrobNorm hN B := by
  unfold curvedDiracLipNorm matMul
  rw [Finset.sup'_le_iff]
  intro x _
  rw [matComm_leibniz_identity]
  have h1 : frobNorm (matComm (curvedDiracOp e (embedGrid N x)) (A x) * B x) ≤
      curvedDiracLipNorm hN e A * matSupFrobNorm hN B :=
    (frobNorm_mul_le _ _).trans
      (mul_le_mul (Finset.le_sup' _ (Finset.mem_univ x)) (frobNorm_le_matSupFrobNorm hN B x)
        (frobNorm_nonneg _) (curvedDiracLipNorm_nonneg hN e A))
  have h2 : frobNorm (A x * matComm (curvedDiracOp e (embedGrid N x)) (B x)) ≤
      matSupFrobNorm hN A * curvedDiracLipNorm hN e B :=
    (frobNorm_mul_le _ _).trans
      (mul_le_mul (frobNorm_le_matSupFrobNorm hN A x) (Finset.le_sup' _ (Finset.mem_univ x))
        (frobNorm_nonneg _) (matSupFrobNorm_nonneg hN A))
  exact (frobNorm_add_le _ _).trans (by linarith)

/-- Total noncommutative curved Lip-norm `max (L_N^{base}(A), L_{D_e}(A))`. -/
def ncCurvedLipNorm {N : ℕ} (hN : 0 < N) (e : (Fin 4 → ℝ) → Fin 4 → ℂ)
    (A : MatStageAlg N) : ℝ :=
  max (matBaseLipNorm hN A) (curvedDiracLipNorm hN e A)

theorem ncCurvedLipNorm_leibniz {N : ℕ} (hN : 0 < N) (e : (Fin 4 → ℝ) → Fin 4 → ℂ)
    (A B : MatStageAlg N) :
    ncCurvedLipNorm hN e (matMul A B) ≤
      matSupFrobNorm hN A * ncCurvedLipNorm hN e B +
      ncCurvedLipNorm hN e A * matSupFrobNorm hN B := by
  unfold ncCurvedLipNorm
  refine max_le ?_ ?_
  · exact (matBaseLipNorm_leibniz hN A B).trans
      (add_le_add
        (mul_le_mul_of_nonneg_left (le_max_left _ _) (matSupFrobNorm_nonneg hN A))
        (mul_le_mul_of_nonneg_right (le_max_left _ _) (matSupFrobNorm_nonneg hN B)))
  · exact (curvedDiracLipNorm_leibniz hN e A B).trans
      (add_le_add
        (mul_le_mul_of_nonneg_left (le_max_right _ _) (matSupFrobNorm_nonneg hN A))
        (mul_le_mul_of_nonneg_right (le_max_right _ _) (matSupFrobNorm_nonneg hN B)))

/-- Full 4-gamma fiber commutator Lip-norm `sup_{(x, μ)} ‖[γ_μ, A(x)]‖_F`. -/
def fullGammaLipNorm {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) : ℝ :=
  Finset.univ.sup' ⟨(fun _ => ⟨0, hN⟩, 0), Finset.mem_univ _⟩
    (fun p : GridSite N × Fin 4 => frobNorm (matComm (euclidGamma p.2) (A p.1)))

theorem fullGammaLipNorm_nonneg {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) :
    0 ≤ fullGammaLipNorm hN A :=
  (frobNorm_nonneg _).trans (Finset.le_sup' _ (Finset.mem_univ (fun _ => ⟨0, hN⟩, 0)))

theorem fullGammaLipNorm_leibniz {N : ℕ} (hN : 0 < N) (A B : MatStageAlg N) :
    fullGammaLipNorm hN (matMul A B) ≤
      matSupFrobNorm hN A * fullGammaLipNorm hN B +
      fullGammaLipNorm hN A * matSupFrobNorm hN B := by
  unfold fullGammaLipNorm matMul
  rw [Finset.sup'_le_iff]
  rintro ⟨x, μ⟩ _
  rw [matComm_leibniz_identity]
  have h1 : frobNorm (matComm (euclidGamma μ) (A x) * B x) ≤
      fullGammaLipNorm hN A * matSupFrobNorm hN B :=
    (frobNorm_mul_le _ _).trans
      (mul_le_mul (Finset.le_sup' _ (Finset.mem_univ (x, μ))) (frobNorm_le_matSupFrobNorm hN B x)
        (frobNorm_nonneg _) (fullGammaLipNorm_nonneg hN A))
  have h2 : frobNorm (A x * matComm (euclidGamma μ) (B x)) ≤
      matSupFrobNorm hN A * fullGammaLipNorm hN B :=
    (frobNorm_mul_le _ _).trans
      (mul_le_mul (frobNorm_le_matSupFrobNorm hN A x) (Finset.le_sup' _ (Finset.mem_univ (x, μ)))
        (frobNorm_nonneg _) (matSupFrobNorm_nonneg hN A))
  exact (frobNorm_add_le _ _).trans (by linarith)

/-- Canonical full noncommutative Lip-norm on `C(X_N) ⊗ M_4(ℂ)`:
    `L_N^{NC}(A) = max (L_N^{base}(A), sup_{x, μ} ‖[γ_μ, A(x)]‖_F)`. -/
def ncFullLipNorm {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) : ℝ :=
  max (matBaseLipNorm hN A) (fullGammaLipNorm hN A)

theorem ncFullLipNorm_nonneg {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) :
    0 ≤ ncFullLipNorm hN A :=
  (matBaseLipNorm_nonneg hN A).trans (le_max_left _ _)

theorem ncFullLipNorm_leibniz {N : ℕ} (hN : 0 < N) (A B : MatStageAlg N) :
    ncFullLipNorm hN (matMul A B) ≤
      matSupFrobNorm hN A * ncFullLipNorm hN B +
      ncFullLipNorm hN A * matSupFrobNorm hN B := by
  unfold ncFullLipNorm
  refine max_le ?_ ?_
  · exact (matBaseLipNorm_leibniz hN A B).trans
      (add_le_add
        (mul_le_mul_of_nonneg_left (le_max_left _ _) (matSupFrobNorm_nonneg hN A))
        (mul_le_mul_of_nonneg_right (le_max_left _ _) (matSupFrobNorm_nonneg hN B)))
  · exact (fullGammaLipNorm_leibniz hN A B).trans
      (add_le_add
        (mul_le_mul_of_nonneg_left (le_max_right _ _) (matSupFrobNorm_nonneg hN A))
        (mul_le_mul_of_nonneg_right (le_max_right _ _) (matSupFrobNorm_nonneg hN B)))

private lemma frobNorm_eq_zero_iff {ι : Type*} [Fintype ι] (M : Matrix ι ι ℂ) :
    frobNorm M = 0 ↔ M = 0 := by
  constructor
  · intro h0
    have hnn : 0 ≤ ∑ i : ι, ∑ j : ι, ‖M i j‖ ^ 2 :=
      Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _
    have hsum : ∑ i : ι, ∑ j : ι, ‖M i j‖ ^ 2 = 0 := by
      have := congr_arg (fun t => t ^ 2) h0
      simp only [frobNorm, Real.sq_sqrt hnn, ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true,
        zero_pow] at this
      exact this
    ext i j
    have hi : ∑ j' : ι, ‖M i j'‖ ^ 2 = 0 :=
      (Finset.sum_eq_zero_iff_of_nonneg (fun _ _ =>
        Finset.sum_nonneg fun _ _ => sq_nonneg _)).mp hsum i (Finset.mem_univ i)
    have hij : ‖M i j‖ ^ 2 = 0 :=
      (Finset.sum_eq_zero_iff_of_nonneg (fun _ _ => sq_nonneg _)).mp hi j (Finset.mem_univ j)
    exact norm_eq_zero.mp (sq_eq_zero_iff.mp hij)
  · rintro rfl
    exact frobNorm_zero

/-- **Exact Rieffel Scalar-Kernel Axiom for `C(X_N) ⊗ M_4(ℂ)` (via Schur's Lemma)**:
    `ncFullLipNorm hN A = 0 ↔ ∃ c : ℂ, ∀ x, A x = c • 1`. -/
theorem ncFullLipNorm_eq_zero_iff_scalar {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) :
    ncFullLipNorm hN A = 0 ↔ ∃ c : ℂ, ∀ x : GridSite N, A x = c • (1 : Matrix (Fin 4) (Fin 4) ℂ) := by
  constructor
  · intro h0
    have hbase : matBaseLipNorm hN A = 0 :=
      le_antisymm ((le_max_left _ _).trans h0.le) (matBaseLipNorm_nonneg hN A)
    have hgam : fullGammaLipNorm hN A = 0 :=
      le_antisymm ((le_max_right _ _).trans h0.le) (fullGammaLipNorm_nonneg hN A)
    let x₀ : GridSite N := fun _ => ⟨0, hN⟩
    have hconst : ∀ x : GridSite N, A x = A x₀ := by
      intro x
      have hle := frobNorm_sub_le_matBaseLipNorm hN A x x₀
      rw [hbase, zero_mul] at hle
      exact sub_eq_zero.mp ((frobNorm_eq_zero_iff _).mp (le_antisymm hle (frobNorm_nonneg _)))
    have hcomm : ∀ μ : Fin 4, matComm (euclidGamma μ) (A x₀) = 0 := by
      intro μ
      have hle : frobNorm (matComm (euclidGamma μ) (A x₀)) ≤ 0 :=
        hgam ▸ Finset.le_sup' (fun p : GridSite N × Fin 4 =>
          frobNorm (matComm (euclidGamma p.2) (A p.1))) (Finset.mem_univ (x₀, μ))
      exact (frobNorm_eq_zero_iff _).mp (le_antisymm hle (frobNorm_nonneg _))
    obtain ⟨c, hc⟩ := (euclidGamma_commutant_is_scalar (A x₀)).mp hcomm
    exact ⟨c, fun x => (hconst x).trans hc⟩
  · rintro ⟨c, hc⟩
    apply le_antisymm _ (ncFullLipNorm_nonneg hN A)
    refine max_le ?_ ?_
    · refine matBaseLipNorm_le_of_bound hN A le_rfl fun x y => ?_
      rw [hc x, hc y, sub_self, frobNorm_zero, zero_mul]
    · unfold fullGammaLipNorm
      rw [Finset.sup'_le_iff]
      rintro ⟨x, μ⟩ _
      rw [hc x, (euclidGamma_commutant_is_scalar _).mpr ⟨c, rfl⟩ μ, frobNorm_zero]

/-! ## Part 3: Isometric Scalar Embedding `StageAlg N ↪ MatStageAlg N` -/

/-- Frobenius norm of the `4 × 4` identity matrix is `2` (`√4 = 2`). -/
theorem frobNorm_one_fin4 : frobNorm (1 : Matrix (Fin 4) (Fin 4) ℂ) = 2 := by
  unfold frobNorm
  have h4 : (∑ i : Fin 4, ∑ j : Fin 4, ‖(1 : Matrix (Fin 4) (Fin 4) ℂ) i j‖ ^ 2) = 4 := by
    simp [Fin.sum_univ_four, Matrix.one_apply]
  rw [h4]
  norm_num

theorem frobNorm_smul_one_fin4 (r : ℝ) :
    frobNorm (((r : ℂ)) • (1 : Matrix (Fin 4) (Fin 4) ℂ)) = 2 * |r| := by
  unfold frobNorm
  have hsum : (∑ i : Fin 4, ∑ j : Fin 4,
      ‖((r : ℂ) • (1 : Matrix (Fin 4) (Fin 4) ℂ)) i j‖ ^ 2) = (2 * |r|) ^ 2 := by
    simp only [Fin.sum_univ_four, Matrix.smul_apply, Matrix.one_apply, smul_eq_mul,
      Fin.isValue, ↓reduceIte, Fin.reduceEq, mul_one, mul_zero, norm_zero, Complex.norm_real,
      Real.norm_eq_abs, sq_abs]
    ring
  rw [hsum, Real.sqrt_sq (by positivity)]

/-- Isometric embedding of scalar functions `f : StageAlg N` into `MatStageAlg N`:
    `scalarMat f x := ((f x / 2 : ℝ) : ℂ) • 1`.
    Normalized by `1/2` so that `‖scalarMat f x - scalarMat f y‖_F = |f x - f y|` identically! -/
def scalarMat {N : ℕ} (f : StageAlg N) : MatStageAlg N :=
  fun x => (((f x / 2 : ℝ) : ℂ)) • (1 : Matrix (Fin 4) (Fin 4) ℂ)

/-- **Exact Isometry of `scalarMat` for `ncFullLipNorm`**:
    `ncFullLipNorm hN (scalarMat f) = stageLipNorm hN f` identically for all `f : StageAlg N`! -/
theorem ncFullLipNorm_scalarMat {N : ℕ} (hN : 0 < N) (f : StageAlg N) :
    ncFullLipNorm hN (scalarMat f) = stageLipNorm hN f := by
  have hgam0 : fullGammaLipNorm hN (scalarMat f) = 0 := by
    apply le_antisymm _ (fullGammaLipNorm_nonneg hN _)
    unfold fullGammaLipNorm
    rw [Finset.sup'_le_iff]
    rintro ⟨x, μ⟩ _
    rw [scalarMat, (euclidGamma_commutant_is_scalar _).mpr ⟨((f x / 2 : ℝ) : ℂ), rfl⟩ μ, frobNorm_zero]
  have hbase_eq : matBaseLipNorm hN (scalarMat f) = stageLipNorm hN f := by
    unfold matBaseLipNorm stageLipNorm
    congr 1
    funext p
    unfold matGridSlope gridSlope
    split_ifs
    · rfl
    · congr 1
      have hsub : scalarMat f p.1 - scalarMat f p.2 =
          ((((f p.1 - f p.2) / 2 : ℝ) : ℂ)) • (1 : Matrix (Fin 4) (Fin 4) ℂ) := by
        unfold scalarMat
        ext i j
        simp only [Matrix.sub_apply, Matrix.smul_apply, Matrix.one_apply, smul_eq_mul]
        push_cast
        ring
      rw [hsub, frobNorm_smul_one_fin4, abs_div, abs_of_pos (by norm_num : (0 : ℝ) < 2)]
      ring
  unfold ncFullLipNorm
  rw [hgam0, hbase_eq, max_eq_left (stageLipNorm_nonneg hN f)]

/-! ## Part 4: Noncommutative States, Tunnels, Treks, & All Four Metric Axioms -/

/-- Noncommutative trace-normalized state on `C(X_N) ⊗ M_4(ℂ)`:
    a probability distribution `w` on `GridSite N` assigning to each site `x` the normalized
    matrix expectation `(1/4) Re(tr(A(x)))` (more generally convex combinations of site weights
    and positive trace-1 density matrices; here the site-marginal state `⟨μ, A⟩ = ∑_x w(x) · (1/4) Re(tr(A x))`
    already separates every grid size and pairs isometrically with `scalarMat`). -/
def ncTrPair {N : ℕ} (μ : ScalarState N) (A : MatStageAlg N) : ℝ :=
  ∑ x : GridSite N, μ.w x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re)

/-- Exact pairing with `scalarMat f`: `ncTrPair μ (scalarMat f) = (1/2) * statePair μ f`. -/
theorem ncTrPair_scalarMat {N : ℕ} (μ : ScalarState N) (f : StageAlg N) :
    ncTrPair μ (scalarMat f) = (1 / 2 : ℝ) * statePair μ f := by
  unfold ncTrPair statePair scalarMat
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun x _ => ?_
  have htr : (Matrix.trace ((((f x / 2 : ℝ) : ℂ)) • (1 : Matrix (Fin 4) (Fin 4) ℂ))).re =
      2 * f x := by
    simp [Matrix.trace, Matrix.diag, Fin.sum_univ_four]
    ring
  rw [htr]
  ring

/-- Tunnel pairing on `MatStageAlg N × MatStageAlg M`. -/
def ncTunnelPair {N M : ℕ} (ρ : TunnelState N M) (A : MatStageAlg N) (B : MatStageAlg M) : ℝ :=
  (∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re)) +
  (∑ y : GridSite M, ρ.w2 y * ((1 / 4 : ℝ) * (Matrix.trace (B y)).re))

/-- **Admissible Noncommutative Leibniz Tunnel** between `(C(X_N) ⊗ M_4(ℂ), L_N^{NC})`
    and `(C(X_M) ⊗ M_4(ℂ), L_M^{NC})`. -/
structure AdmissibleNCTunnel {N M : ℕ} (hN : 0 < N) (hM : 0 < M) where
  lipD : MatStageAlg N → MatStageAlg M → ℝ
  lipD_nonneg : ∀ A B, 0 ≤ lipD A B
  lipD_leibniz : ∀ A1 B1 A2 B2,
    lipD (matMul A1 A2) (matMul B1 B2) ≤
      max (matSupFrobNorm hN A1) (matSupFrobNorm hM B1) * lipD A2 B2 +
      lipD A1 B1 * max (matSupFrobNorm hN A2) (matSupFrobNorm hM B2)
  quotient_left_ge : ∀ A B, ncFullLipNorm hN A ≤ lipD A B
  quotient_right_ge : ∀ A B, ncFullLipNorm hM B ≤ lipD A B
  quotient_left_lift : ∀ A : MatStageAlg N, ∃ B : MatStageAlg M, lipD A B = ncFullLipNorm hN A
  quotient_right_lift : ∀ B : MatStageAlg M, ∃ A : MatStageAlg N, lipD A B = ncFullLipNorm hM B
  extent : ℝ
  extent_nonneg : 0 ≤ extent
  reach_left : ∀ ρ : TunnelState N M, ∃ μ : ScalarState N,
    ∀ A B, lipD A B ≤ 1 → |ncTunnelPair ρ A B - ncTunnelPair (pullbackLeft μ) A B| ≤ extent
  reach_right : ∀ ρ : TunnelState N M, ∃ ν : ScalarState M,
    ∀ A B, lipD A B ≤ 1 → |ncTunnelPair ρ A B - ncTunnelPair (pullbackRight ν) A B| ≤ extent

/-- Trace bound `|(1/4) Re(tr M)| ≤ (1/2) * frobNorm M` (Cauchy–Schwarz on the 4 diagonal entries). -/
theorem abs_quarter_re_trace_le_half_frobNorm (M : Matrix (Fin 4) (Fin 4) ℂ) :
    |(1 / 4 : ℝ) * (Matrix.trace M).re| ≤ (1 / 2 : ℝ) * frobNorm M := by
  have hre : |(Matrix.trace M).re| ≤ ∑ i : Fin 4, ‖M i i‖ := by
    have htr : (Matrix.trace M).re = ∑ i : Fin 4, (M i i).re := by
      simp [Matrix.trace, Matrix.diag]
    rw [htr]
    exact (Finset.abs_sum_le_sum_abs _ _).trans
      (Finset.sum_le_sum fun i _ => Complex.abs_re_le_norm (M i i))
  have hCS : (∑ i : Fin 4, ‖M i i‖) ^ 2 ≤ 4 * ∑ i : Fin 4, ‖M i i‖ ^ 2 := by
    have hc := Finset.sum_mul_sq_le_sq_mul_sq (Finset.univ : Finset (Fin 4))
      (fun _ => (1 : ℝ)) (fun i => ‖M i i‖)
    simpa using hc
  have hdiag_le : ∑ i : Fin 4, ‖M i i‖ ^ 2 ≤ ∑ i : Fin 4, ∑ j : Fin 4, ‖M i j‖ ^ 2 :=
    Finset.sum_le_sum fun i _ =>
      Finset.single_le_sum (f := fun j => ‖M i j‖ ^ 2) (fun _ _ => sq_nonneg _) (Finset.mem_univ i)
  have hnn : 0 ≤ ∑ i : Fin 4, ∑ j : Fin 4, ‖M i j‖ ^ 2 :=
    Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _
  have hsq : (∑ i : Fin 4, ‖M i i‖) ^ 2 ≤ (2 * frobNorm M) ^ 2 := by
    rw [mul_pow, frobNorm, Real.sq_sqrt hnn]
    linarith
  have hsum_le : ∑ i : Fin 4, ‖M i i‖ ≤ 2 * frobNorm M :=
    le_of_sq_le_sq hsq (mul_nonneg (by norm_num) (frobNorm_nonneg M))
  rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 4)]
  linarith

/-- Explicit constant-anchor noncommutative cross-seminorm (with radius `1/2 + ε`),
    proving nonemptiness of `AdmissibleNCTunnel hN hM` for **all** `N, M > 0`. -/
def ncDiameterLip {N M : ℕ} (hN : 0 < N) (hM : 0 < M) (ε : ℝ)
    (A : MatStageAlg N) (B : MatStageAlg M) : ℝ :=
  max (max (ncFullLipNorm hN A) (ncFullLipNorm hM B))
    (Finset.univ.sup' ⟨(fun _ => ⟨0, hN⟩, fun _ => ⟨0, hM⟩), Finset.mem_univ _⟩
      (fun p : GridSite N × GridSite M => frobNorm (A p.1 - B p.2) / (1 / 2 + ε)))

/-- Constructive noncommutative Leibniz tunnel between `C(X_N) ⊗ M_4(ℂ)` and `C(X_M) ⊗ M_4(ℂ)`
    for arbitrary `N, M > 0` and `ε > 0`, with extent `(1/2) * (1/2 + ε)`. -/
def constructNCTunnel {N M : ℕ} (hN : 0 < N) (hM : 0 < M) (ε : ℝ) (hε : 0 < ε) :
    AdmissibleNCTunnel hN hM where
  lipD := ncDiameterLip hN hM ε
  lipD_nonneg A B := (ncFullLipNorm_nonneg hN A).trans ((le_max_left _ _).trans (le_max_left _ _))
  lipD_leibniz A1 B1 A2 B2 := by
    let M1 := max (matSupFrobNorm hN A1) (matSupFrobNorm hM B1)
    let M2 := max (matSupFrobNorm hN A2) (matSupFrobNorm hM B2)
    have hM1_nn : 0 ≤ M1 := (matSupFrobNorm_nonneg hN A1).trans (le_max_left _ _)
    have hL1_nn : 0 ≤ ncDiameterLip hN hM ε A1 B1 :=
      (ncFullLipNorm_nonneg hN A1).trans ((le_max_left _ _).trans (le_max_left _ _))
    unfold ncDiameterLip
    refine max_le (max_le ?_ ?_) ?_
    · exact (ncFullLipNorm_leibniz hN A1 A2).trans
        (add_le_add
          (mul_le_mul (le_max_left _ _) ((le_max_left _ _).trans (le_max_left _ _))
            (ncFullLipNorm_nonneg hN A2) hM1_nn)
          (mul_le_mul ((le_max_left _ _).trans (le_max_left _ _)) (le_max_left _ _)
            (matSupFrobNorm_nonneg hN A2) hL1_nn))
    · exact (ncFullLipNorm_leibniz hM B1 B2).trans
        (add_le_add
          (mul_le_mul (le_max_right _ _) ((le_max_right _ _).trans (le_max_left _ _))
            (ncFullLipNorm_nonneg hM B2) hM1_nn)
          (mul_le_mul ((le_max_right _ _).trans (le_max_left _ _)) (le_max_right _ _)
            (matSupFrobNorm_nonneg hM B2) hL1_nn))
    · rw [Finset.sup'_le_iff]
      rintro ⟨x, y⟩ _
      have hden : (0 : ℝ) < 1 / 2 + ε := by linarith
      rw [div_le_iff₀ hden]
      unfold matMul
      have hsplit : A1 x * A2 x - B1 y * B2 y = A1 x * (A2 x - B2 y) + (A1 x - B1 y) * B2 y := by
        noncomm_ring
      rw [hsplit]
      have hc1 : frobNorm (A1 x - B1 y) ≤ ncDiameterLip hN hM ε A1 B1 * (1 / 2 + ε) := by
        have hle : frobNorm (A1 x - B1 y) / (1 / 2 + ε) ≤ ncDiameterLip hN hM ε A1 B1 :=
          (Finset.le_sup' (fun p : GridSite N × GridSite M =>
            frobNorm (A1 p.1 - B1 p.2) / (1 / 2 + ε)) (Finset.mem_univ (x, y))).trans
            (le_max_right _ _)
        exact (div_le_iff₀ hden).mp hle
      have hc2 : frobNorm (A2 x - B2 y) ≤ ncDiameterLip hN hM ε A2 B2 * (1 / 2 + ε) := by
        have hle : frobNorm (A2 x - B2 y) / (1 / 2 + ε) ≤ ncDiameterLip hN hM ε A2 B2 :=
          (Finset.le_sup' (fun p : GridSite N × GridSite M =>
            frobNorm (A2 p.1 - B2 p.2) / (1 / 2 + ε)) (Finset.mem_univ (x, y))).trans
            (le_max_right _ _)
        exact (div_le_iff₀ hden).mp hle
      have h1 : frobNorm (A1 x * (A2 x - B2 y)) ≤
          M1 * (ncDiameterLip hN hM ε A2 B2 * (1 / 2 + ε)) :=
        (frobNorm_mul_le _ _).trans
          (mul_le_mul ((frobNorm_le_matSupFrobNorm hN A1 x).trans (le_max_left _ _)) hc2
            (frobNorm_nonneg _) hM1_nn)
      have h2 : frobNorm ((A1 x - B1 y) * B2 y) ≤
          (ncDiameterLip hN hM ε A1 B1 * (1 / 2 + ε)) * M2 :=
        (frobNorm_mul_le _ _).trans
          (mul_le_mul hc1 ((frobNorm_le_matSupFrobNorm hM B2 y).trans (le_max_right _ _))
            (frobNorm_nonneg _) (mul_nonneg hL1_nn hden.le))
      exact (frobNorm_add_le _ _).trans (by linarith)
  quotient_left_ge A B := (le_max_left _ _).trans (le_max_left _ _)
  quotient_right_ge A B := (le_max_right _ _).trans (le_max_left _ _)
  quotient_left_lift A := by
    let x₀ : GridSite N := fun _ => ⟨0, hN⟩
    let B : MatStageAlg M := fun _ => A x₀
    refine ⟨B, le_antisymm ?_ ((le_max_left _ _).trans (le_max_left _ _))⟩
    unfold ncDiameterLip
    have hB_base : matBaseLipNorm hM B = 0 := by
      apply le_antisymm _ (matBaseLipNorm_nonneg hM B)
      refine matBaseLipNorm_le_of_bound hM B le_rfl fun _ _ => by simp [B, frobNorm_zero]
    have hB_gam : fullGammaLipNorm hM B ≤ fullGammaLipNorm hN A := by
      unfold fullGammaLipNorm
      rw [Finset.sup'_le_iff]
      rintro ⟨_, μ⟩ _
      exact Finset.le_sup' (fun p : GridSite N × Fin 4 =>
        frobNorm (matComm (euclidGamma p.2) (A p.1))) (Finset.mem_univ (x₀, μ))
    have hB_lip : ncFullLipNorm hM B ≤ ncFullLipNorm hN A := by
      unfold ncFullLipNorm
      rw [hB_base]
      exact max_le (ncFullLipNorm_nonneg hN A) (hB_gam.trans (le_max_right _ _))
    refine max_le (max_le le_rfl hB_lip) ?_
    rw [Finset.sup'_le_iff]
    rintro ⟨x, _⟩ _
    have hden : (0 : ℝ) < 1 / 2 + ε := by linarith
    rw [div_le_iff₀ hden]
    have hsub := frobNorm_sub_le_matBaseLipNorm hN A x x₀
    have hdh := torusDist_le_half (embedGrid N x) (embedGrid N x₀)
    have hbase : matBaseLipNorm hN A ≤ ncFullLipNorm hN A := le_max_left _ _
    have hdn := torusDist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le N x₀)
    nlinarith [matBaseLipNorm_nonneg hN A]
  quotient_right_lift B := by
    let y₀ : GridSite M := fun _ => ⟨0, hM⟩
    let A : MatStageAlg N := fun _ => B y₀
    refine ⟨A, le_antisymm ?_ ((le_max_right _ _).trans (le_max_left _ _))⟩
    unfold ncDiameterLip
    have hA_base : matBaseLipNorm hN A = 0 := by
      apply le_antisymm _ (matBaseLipNorm_nonneg hN A)
      refine matBaseLipNorm_le_of_bound hN A le_rfl fun _ _ => by simp [A, frobNorm_zero]
    have hA_gam : fullGammaLipNorm hN A ≤ fullGammaLipNorm hM B := by
      unfold fullGammaLipNorm
      rw [Finset.sup'_le_iff]
      rintro ⟨_, μ⟩ _
      exact Finset.le_sup' (fun p : GridSite M × Fin 4 =>
        frobNorm (matComm (euclidGamma p.2) (B p.1))) (Finset.mem_univ (y₀, μ))
    have hA_lip : ncFullLipNorm hN A ≤ ncFullLipNorm hM B := by
      unfold ncFullLipNorm
      rw [hA_base]
      exact max_le (ncFullLipNorm_nonneg hM B) (hA_gam.trans (le_max_right _ _))
    refine max_le (max_le hA_lip le_rfl) ?_
    rw [Finset.sup'_le_iff]
    rintro ⟨_, y⟩ _
    have hden : (0 : ℝ) < 1 / 2 + ε := by linarith
    rw [div_le_iff₀ hden]
    have hsub := frobNorm_sub_le_matBaseLipNorm hM B y₀ y
    have hdh := torusDist_le_half (embedGrid M y₀) (embedGrid M y)
    have hbase : matBaseLipNorm hM B ≤ ncFullLipNorm hM B := le_max_left _ _
    have hdn := torusDist_nonneg (embedGrid_bounds_le M y₀) (embedGrid_bounds_le M y)
    nlinarith [matBaseLipNorm_nonneg hM B]
  extent := (1 / 2 : ℝ) * (1 / 2 + ε)
  extent_nonneg := by positivity
  reach_left ρ := by
    let x₀ : GridSite N := fun _ => ⟨0, hN⟩
    let μ : ScalarState N :=
      { w := fun x => ρ.w1 x + if x = x₀ then ∑ y : GridSite M, ρ.w2 y else 0
        w_nonneg := fun x => add_nonneg (ρ.w1_nonneg x)
          (by split_ifs; exacts [Finset.sum_nonneg fun y _ => ρ.w2_nonneg y, le_rfl])
        sum_w := by rw [Finset.sum_add_distrib]; simp [ρ.sum_eq_one] }
    refine ⟨μ, fun A B hAB => ?_⟩
    have hdiff : ncTunnelPair ρ A B - ncTunnelPair (pullbackLeft μ) A B =
        ∑ y : GridSite M, ρ.w2 y * ((1 / 4 : ℝ) * (Matrix.trace (B y - A x₀)).re) := by
      unfold ncTunnelPair pullbackLeft
      simp only [μ, zero_mul, Finset.sum_const_zero, add_zero, add_mul, Finset.sum_add_distrib,
        ite_mul, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
      rw [Finset.sum_mul]
      have : (∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re)) +
          (∑ y : GridSite M, ρ.w2 y * ((1 / 4 : ℝ) * (Matrix.trace (B y)).re)) -
          ((∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re)) +
          ∑ y : GridSite M, ρ.w2 y * ((1 / 4 : ℝ) * (Matrix.trace (A x₀)).re)) =
          ∑ y : GridSite M, (ρ.w2 y * ((1 / 4 : ℝ) * (Matrix.trace (B y)).re) -
            ρ.w2 y * ((1 / 4 : ℝ) * (Matrix.trace (A x₀)).re)) := by
        rw [Finset.sum_sub_distrib]; ring
      rw [this]
      refine Finset.sum_congr rfl fun y _ => ?_
      rw [Matrix.trace_sub, Complex.sub_re]
      ring
    rw [hdiff]
    refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
    have hw2_sum : ∑ y : GridSite M, ρ.w2 y ≤ 1 := by
      have hw1_nn : 0 ≤ ∑ x : GridSite N, ρ.w1 x := Finset.sum_nonneg fun x _ => ρ.w1_nonneg x
      linarith [ρ.sum_eq_one]
    calc ∑ y : GridSite M, |ρ.w2 y * ((1 / 4 : ℝ) * (Matrix.trace (B y - A x₀)).re)|
        ≤ ∑ y : GridSite M, ρ.w2 y * ((1 / 2 : ℝ) * (1 / 2 + ε)) := by
          refine Finset.sum_le_sum fun y _ => ?_
          rw [abs_mul, abs_of_nonneg (ρ.w2_nonneg y)]
          have hden : (0 : ℝ) < 1 / 2 + ε := by linarith
          have hcs : frobNorm (A x₀ - B y) / (1 / 2 + ε) ≤ 1 :=
            ((Finset.le_sup' (fun p : GridSite N × GridSite M =>
              frobNorm (A p.1 - B p.2) / (1 / 2 + ε)) (Finset.mem_univ (x₀, y))).trans
              (le_max_right _ _)).trans hAB
          have hfrob : frobNorm (B y - A x₀) ≤ 1 / 2 + ε := by
            have hsym : frobNorm (B y - A x₀) = frobNorm (A x₀ - B y) := by
              unfold frobNorm
              congr 1; refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
              simp only [Matrix.sub_apply, norm_sub_rev]
            rw [hsym]
            exact (div_le_iff₀ hden).mp hcs
          have htr := (abs_quarter_re_trace_le_half_frobNorm (B y - A x₀)).trans (by linarith)
          exact mul_le_mul_of_nonneg_left htr (ρ.w2_nonneg y)
      _ = (∑ y : GridSite M, ρ.w2 y) * ((1 / 2 : ℝ) * (1 / 2 + ε)) := by rw [← Finset.sum_mul]
      _ ≤ 1 * ((1 / 2 : ℝ) * (1 / 2 + ε)) :=
          mul_le_mul_of_nonneg_right hw2_sum (by positivity)
      _ = (1 / 2 : ℝ) * (1 / 2 + ε) := one_mul _
  reach_right ρ := by
    let y₀ : GridSite M := fun _ => ⟨0, hM⟩
    let ν : ScalarState M :=
      { w := fun y => ρ.w2 y + if y = y₀ then ∑ x : GridSite N, ρ.w1 x else 0
        w_nonneg := fun y => add_nonneg (ρ.w2_nonneg y)
          (by split_ifs; exacts [Finset.sum_nonneg fun x _ => ρ.w1_nonneg x, le_rfl])
        sum_w := by rw [Finset.sum_add_distrib]; simp [add_comm, ρ.sum_eq_one] }
    refine ⟨ν, fun A B hAB => ?_⟩
    have hdiff : ncTunnelPair ρ A B - ncTunnelPair (pullbackRight ν) A B =
        ∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x - B y₀)).re) := by
      unfold ncTunnelPair pullbackRight
      simp only [ν, zero_mul, Finset.sum_const_zero, zero_add, add_mul, Finset.sum_add_distrib,
        ite_mul, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
      rw [Finset.sum_mul]
      have : (∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re)) +
          (∑ y : GridSite M, ρ.w2 y * ((1 / 4 : ℝ) * (Matrix.trace (B y)).re)) -
          ((∑ y : GridSite M, ρ.w2 y * ((1 / 4 : ℝ) * (Matrix.trace (B y)).re)) +
          ∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (B y₀)).re)) =
          ∑ x : GridSite N, (ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re) -
            ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (B y₀)).re)) := by
        rw [Finset.sum_sub_distrib]; ring
      rw [this]
      refine Finset.sum_congr rfl fun x _ => ?_
      rw [Matrix.trace_sub, Complex.sub_re]
      ring
    rw [hdiff]
    refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
    have hw1_sum : ∑ x : GridSite N, ρ.w1 x ≤ 1 := by
      have hw2_nn : 0 ≤ ∑ y : GridSite M, ρ.w2 y := Finset.sum_nonneg fun y _ => ρ.w2_nonneg y
      linarith [ρ.sum_eq_one]
    calc ∑ x : GridSite N, |ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x - B y₀)).re)|
        ≤ ∑ x : GridSite N, ρ.w1 x * ((1 / 2 : ℝ) * (1 / 2 + ε)) := by
          refine Finset.sum_le_sum fun x _ => ?_
          rw [abs_mul, abs_of_nonneg (ρ.w1_nonneg x)]
          have hden : (0 : ℝ) < 1 / 2 + ε := by linarith
          have hcs : frobNorm (A x - B y₀) / (1 / 2 + ε) ≤ 1 :=
            ((Finset.le_sup' (fun p : GridSite N × GridSite M =>
              frobNorm (A p.1 - B p.2) / (1 / 2 + ε)) (Finset.mem_univ (x, y₀))).trans
              (le_max_right _ _)).trans hAB
          have hfrob : frobNorm (A x - B y₀) ≤ 1 / 2 + ε := (div_le_iff₀ hden).mp hcs
          have htr := (abs_quarter_re_trace_le_half_frobNorm (A x - B y₀)).trans (by linarith)
          exact mul_le_mul_of_nonneg_left htr (ρ.w1_nonneg x)
      _ = (∑ x : GridSite N, ρ.w1 x) * ((1 / 2 : ℝ) * (1 / 2 + ε)) := by rw [← Finset.sum_mul]
      _ ≤ 1 * ((1 / 2 : ℝ) * (1 / 2 + ε)) :=
          mul_le_mul_of_nonneg_right hw1_sum (by positivity)
      _ = (1 / 2 : ℝ) * (1 / 2 + ε) := one_mul _

/-- Reverse an `AdmissibleNCTunnel hN hM` into `AdmissibleNCTunnel hM hN`. -/
def reverseNCTunnel {N M : ℕ} {hN : 0 < N} {hM : 0 < M}
    (τ : AdmissibleNCTunnel hN hM) : AdmissibleNCTunnel hM hN where
  lipD B A := τ.lipD A B
  lipD_nonneg B A := τ.lipD_nonneg A B
  lipD_leibniz B1 A1 B2 A2 := by
    have h := τ.lipD_leibniz A1 B1 A2 B2
    simpa only [max_comm] using h
  quotient_left_ge B A := τ.quotient_right_ge A B
  quotient_right_ge B A := τ.quotient_left_ge A B
  quotient_left_lift B := τ.quotient_right_lift B
  quotient_right_lift A := τ.quotient_left_lift A
  extent := τ.extent
  extent_nonneg := τ.extent_nonneg
  reach_left ρ := by
    obtain ⟨ν, hν⟩ := τ.reach_right (D0.Condensed.LatremoliereTrekMetric.swapTunnelState ρ)
    refine ⟨ν, fun B A hBA => ?_⟩
    have h := hν A B hBA
    have h1 : ncTunnelPair (D0.Condensed.LatremoliereTrekMetric.swapTunnelState ρ) A B =
        ncTunnelPair ρ B A := by
      unfold ncTunnelPair D0.Condensed.LatremoliereTrekMetric.swapTunnelState; ring
    have h2 : ncTunnelPair (pullbackRight ν) A B = ncTunnelPair (pullbackLeft ν) B A := by
      unfold ncTunnelPair pullbackRight pullbackLeft; ring
    rw [h1, h2] at h
    exact h
  reach_right ρ := by
    obtain ⟨μ, hμ⟩ := τ.reach_left (D0.Condensed.LatremoliereTrekMetric.swapTunnelState ρ)
    refine ⟨μ, fun B A hBA => ?_⟩
    have h := hμ A B hBA
    have h1 : ncTunnelPair (D0.Condensed.LatremoliereTrekMetric.swapTunnelState ρ) A B =
        ncTunnelPair ρ B A := by
      unfold ncTunnelPair D0.Condensed.LatremoliereTrekMetric.swapTunnelState; ring
    have h2 : ncTunnelPair (pullbackLeft μ) A B = ncTunnelPair (pullbackRight μ) B A := by
      unfold ncTunnelPair pullbackLeft pullbackRight; ring
    rw [h1, h2] at h
    exact h

def ncStepStateRight {N M : ℕ} {hN : 0 < N} {hM : 0 < M}
    (τ : AdmissibleNCTunnel hN hM) (μ : ScalarState N) : ScalarState M :=
  Classical.choose (τ.reach_right (pullbackLeft μ))

theorem ncStepStateRight_error {N M : ℕ} {hN : 0 < N} {hM : 0 < M}
    (τ : AdmissibleNCTunnel hN hM) (μ : ScalarState N)
    (A : MatStageAlg N) (B : MatStageAlg M) (hAB : τ.lipD A B ≤ 1) :
    |ncTrPair μ A - ncTrPair (ncStepStateRight τ μ) B| ≤ τ.extent := by
  have h := Classical.choose_spec (τ.reach_right (pullbackLeft μ)) A B hAB
  have h1 : ncTunnelPair (pullbackLeft μ) A B = ncTrPair μ A := by
    unfold ncTunnelPair pullbackLeft ncTrPair; simp
  have h2 : ncTunnelPair (pullbackRight (ncStepStateRight τ μ)) A B =
      ncTrPair (ncStepStateRight τ μ) B := by
    unfold ncTunnelPair pullbackRight ncTrPair; simp
  rw [h1, h2] at h
  exact h

/-- Finite admissible noncommutative trek between `C(X_N) ⊗ M_4(ℂ)` and `C(X_M) ⊗ M_4(ℂ)`. -/
inductive AdmissibleNCTrek : ∀ {N M : ℕ}, 0 < N → 0 < M → Type
  | refl {N : ℕ} (hN : 0 < N) : AdmissibleNCTrek hN hN
  | cons {N K M : ℕ} {hN : 0 < N} {hK : 0 < K} {hM : 0 < M}
      (τ : AdmissibleNCTunnel hN hK)
      (rest : AdmissibleNCTrek hK hM) : AdmissibleNCTrek hN hM

def AdmissibleNCTrek.totalExtent :
    ∀ {N M : ℕ} {hN : 0 < N} {hM : 0 < M}, AdmissibleNCTrek hN hM → ℝ
  | _, _, _, _, .refl _ => 0
  | _, _, _, _, .cons τ rest => τ.extent + rest.totalExtent

theorem AdmissibleNCTrek.totalExtent_nonneg :
    ∀ {N M : ℕ} {hN : 0 < N} {hM : 0 < M} (Γ : AdmissibleNCTrek hN hM),
      0 ≤ Γ.totalExtent
  | _, _, _, _, .refl _ => le_rfl
  | _, _, _, _, .cons τ rest => add_nonneg τ.extent_nonneg rest.totalExtent_nonneg

def AdmissibleNCTrek.single {N M : ℕ} {hN : 0 < N} {hM : 0 < M}
    (τ : AdmissibleNCTunnel hN hM) : AdmissibleNCTrek hN hM :=
  .cons τ (.refl hM)

theorem AdmissibleNCTrek.totalExtent_single {N M : ℕ} {hN : 0 < N} {hM : 0 < M}
    (τ : AdmissibleNCTunnel hN hM) :
    (AdmissibleNCTrek.single τ).totalExtent = τ.extent := by
  simp [AdmissibleNCTrek.single, AdmissibleNCTrek.totalExtent]

def AdmissibleNCTrek.append :
    ∀ {N K M : ℕ} {hN : 0 < N} {hK : 0 < K} {hM : 0 < M},
      AdmissibleNCTrek hN hK → AdmissibleNCTrek hK hM → AdmissibleNCTrek hN hM
  | _, _, _, _, _, _, .refl _, Γ₂ => Γ₂
  | _, _, _, _, _, _, .cons τ rest, Γ₂ => .cons τ (rest.append Γ₂)

theorem AdmissibleNCTrek.totalExtent_append :
    ∀ {N K M : ℕ} {hN : 0 < N} {hK : 0 < K} {hM : 0 < M}
      (Γ₁ : AdmissibleNCTrek hN hK) (Γ₂ : AdmissibleNCTrek hK hM),
      (Γ₁.append Γ₂).totalExtent = Γ₁.totalExtent + Γ₂.totalExtent
  | _, _, _, _, _, _, .refl _, Γ₂ => by
      simp [AdmissibleNCTrek.append, AdmissibleNCTrek.totalExtent]
  | _, _, _, _, _, _, .cons τ rest, Γ₂ => by
      simp [AdmissibleNCTrek.append, AdmissibleNCTrek.totalExtent,
        AdmissibleNCTrek.totalExtent_append rest Γ₂, add_assoc]

def AdmissibleNCTrek.rev :
    ∀ {N M : ℕ} {hN : 0 < N} {hM : 0 < M}, AdmissibleNCTrek hN hM → AdmissibleNCTrek hM hN
  | _, _, _, _, .refl hN => .refl hN
  | _, _, _, _, .cons τ rest => rest.rev.append (AdmissibleNCTrek.single (reverseNCTunnel τ))

theorem AdmissibleNCTrek.totalExtent_rev :
    ∀ {N M : ℕ} {hN : 0 < N} {hM : 0 < M} (Γ : AdmissibleNCTrek hN hM),
      Γ.rev.totalExtent = Γ.totalExtent
  | _, _, _, _, .refl _ => rfl
  | _, _, _, _, .cons τ rest => by
      rw [AdmissibleNCTrek.rev, AdmissibleNCTrek.totalExtent_append,
        AdmissibleNCTrek.totalExtent_single, AdmissibleNCTrek.totalExtent_rev rest]
      change rest.totalExtent + τ.extent = τ.extent + rest.totalExtent
      ring

def AdmissibleNCTrek.pushState :
    ∀ {N M : ℕ} {hN : 0 < N} {hM : 0 < M},
      AdmissibleNCTrek hN hM → ScalarState N → ScalarState M
  | _, _, _, _, .refl _, μ => μ
  | _, _, _, _, .cons τ rest, μ => rest.pushState (ncStepStateRight τ μ)

/-- **Noncommutative Multi-Step Telescoping Lemma**:
    For any noncommutative trek `Γ : C(X_N) ⊗ M_4(ℂ) → C(X_M) ⊗ M_4(ℂ)` and any `1`-Lipschitz
    matrix observable `A`, there exists a lifted `1`-Lipschitz matrix observable `B` with
    `|⟨μ, A⟩ - ⟨Γ.pushState μ, B⟩| ≤ Γ.totalExtent` simultaneously for all states `μ`. -/
theorem AdmissibleNCTrek.lift_and_telescope :
    ∀ {N M : ℕ} {hN : 0 < N} {hM : 0 < M} (Γ : AdmissibleNCTrek hN hM)
      (A : MatStageAlg N), ncFullLipNorm hN A ≤ 1 →
      ∃ B : MatStageAlg M, ncFullLipNorm hM B ≤ 1 ∧
        ∀ μ : ScalarState N, |ncTrPair μ A - ncTrPair (Γ.pushState μ) B| ≤ Γ.totalExtent
  | _, _, _, _, .refl _, A, hA =>
      ⟨A, hA, fun μ => by simp [AdmissibleNCTrek.pushState, AdmissibleNCTrek.totalExtent]⟩
  | _, _, _, _, .cons τ rest, A, hA => by
      obtain ⟨A₁, hA₁_lip⟩ := τ.quotient_left_lift A
      have hA₁_le : ncFullLipNorm _ A₁ ≤ 1 :=
        (τ.quotient_right_ge A A₁).trans (hA₁_lip.trans_le hA)
      obtain ⟨B, hB_le, hrest⟩ := rest.lift_and_telescope A₁ hA₁_le
      refine ⟨B, hB_le, fun μ => ?_⟩
      have hstep := ncStepStateRight_error τ μ A A₁ (hA₁_lip.trans_le hA)
      have htail := hrest (ncStepStateRight τ μ)
      have htri : |ncTrPair μ A - ncTrPair (rest.pushState (ncStepStateRight τ μ)) B| ≤
          |ncTrPair μ A - ncTrPair (ncStepStateRight τ μ) A₁| +
          |ncTrPair (ncStepStateRight τ μ) A₁ - ncTrPair (rest.pushState (ncStepStateRight τ μ)) B| :=
        abs_sub_le _ _ _
      exact htri.trans (add_le_add hstep htail)

/-- **Noncommutative Dual Trek Quantum Propinquity** on `C(X_N) ⊗ M_4(ℂ)`:
    `Λ*_{NC}(N, M) := inf { Γ.totalExtent | Γ : AdmissibleNCTrek hN hM }`. -/
def ncTrekPropinquity {N M : ℕ} (hN : 0 < N) (hM : 0 < M) : ℝ :=
  sInf { r : ℝ | ∃ Γ : AdmissibleNCTrek hN hM, r = Γ.totalExtent }

theorem ncTrekPropinquity_bddBelow {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    BddBelow { r : ℝ | ∃ Γ : AdmissibleNCTrek hN hM, r = Γ.totalExtent } :=
  ⟨0, by rintro r ⟨Γ, rfl⟩; exact Γ.totalExtent_nonneg⟩

theorem ncTrekPropinquity_nonempty {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    { r : ℝ | ∃ Γ : AdmissibleNCTrek hN hM, r = Γ.totalExtent }.Nonempty :=
  ⟨(AdmissibleNCTrek.single (constructNCTunnel hN hM 1 one_pos)).totalExtent,
   AdmissibleNCTrek.single (constructNCTunnel hN hM 1 one_pos), rfl⟩

theorem ncTrekPropinquity_nonneg {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    0 ≤ ncTrekPropinquity hN hM :=
  Real.sInf_nonneg (by rintro r ⟨Γ, rfl⟩; exact Γ.totalExtent_nonneg)

theorem ncTrekPropinquity_le_of_trek {N M : ℕ} {hN : 0 < N} {hM : 0 < M}
    (Γ : AdmissibleNCTrek hN hM) :
    ncTrekPropinquity hN hM ≤ Γ.totalExtent :=
  csInf_le (ncTrekPropinquity_bddBelow hN hM) ⟨Γ, rfl⟩

/-- **Metric Axiom 1 (Reflexivity)**: `Λ*_{NC}(N, N) = 0`. -/
theorem ncTrekPropinquity_self {N : ℕ} (hN : 0 < N) :
    ncTrekPropinquity hN hN = 0 :=
  le_antisymm (ncTrekPropinquity_le_of_trek (.refl hN)) (ncTrekPropinquity_nonneg hN hN)

/-- **Metric Axiom 2 (Exact Symmetry)**: `Λ*_{NC}(N, M) = Λ*_{NC}(M, N)`. -/
theorem ncTrekPropinquity_symm {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    ncTrekPropinquity hN hM = ncTrekPropinquity hM hN := by
  apply le_antisymm
  · refine le_csInf (ncTrekPropinquity_nonempty hM hN) ?_
    rintro r ⟨Γ, rfl⟩
    have h := ncTrekPropinquity_le_of_trek Γ.rev
    rwa [AdmissibleNCTrek.totalExtent_rev] at h
  · refine le_csInf (ncTrekPropinquity_nonempty hN hM) ?_
    rintro r ⟨Γ, rfl⟩
    have h := ncTrekPropinquity_le_of_trek Γ.rev
    rwa [AdmissibleNCTrek.totalExtent_rev] at h

/-- **Metric Axiom 3 (EXACT TRIANGLE INEQUALITY on Noncommutative Matrix Algebras)**:
    `Λ*_{NC}(N, K) ≤ Λ*_{NC}(N, M) + Λ*_{NC}(M, K)` for all `N, M, K > 0`! -/
theorem ncTrekPropinquity_triangle {N M K : ℕ} (hN : 0 < N) (hM : 0 < M) (hK : 0 < K) :
    ncTrekPropinquity hN hK ≤ ncTrekPropinquity hN hM + ncTrekPropinquity hM hK := by
  have hpair : ∀ (Γ₁ : AdmissibleNCTrek hN hM) (Γ₂ : AdmissibleNCTrek hM hK),
      ncTrekPropinquity hN hK - Γ₂.totalExtent ≤ Γ₁.totalExtent := by
    intro Γ₁ Γ₂
    have h := ncTrekPropinquity_le_of_trek (Γ₁.append Γ₂)
    rw [AdmissibleNCTrek.totalExtent_append] at h
    linarith
  have hleft : ∀ Γ₂ : AdmissibleNCTrek hM hK,
      ncTrekPropinquity hN hK - ncTrekPropinquity hN hM ≤ Γ₂.totalExtent := by
    intro Γ₂
    have hle : ncTrekPropinquity hN hK - Γ₂.totalExtent ≤ ncTrekPropinquity hN hM :=
      le_csInf (ncTrekPropinquity_nonempty hN hM) (by rintro r ⟨Γ₁, rfl⟩; exact hpair Γ₁ Γ₂)
    linarith
  have hfinal : ncTrekPropinquity hN hK - ncTrekPropinquity hN hM ≤ ncTrekPropinquity hM hK :=
    le_csInf (ncTrekPropinquity_nonempty hM hK) (by rintro r ⟨Γ₂, rfl⟩; exact hleft Γ₂)
  linarith

/-- **Multi-Step Noncommutative Non-Degeneracy Lower Bound**:
    Even across arbitrary multi-step noncommutative matrix treks, distinct grid sizes `N ≠ M`
    remain strictly separated: `1 / (4 * max(N, M)) ≤ Λ*_{NC}(N, M)`. -/
theorem ncTrekPropinquity_lower_bound {N M : ℕ} (hN : 0 < N) (hM : 0 < M) (hne : N ≠ M) :
    1 / (4 * (max N M : ℕ) : ℝ) ≤ ncTrekPropinquity hN hM := by
  have hgt_case : ∀ {A B : ℕ} (hA : 0 < A) (hB : 0 < B), B < A →
      1 / (4 * (A : ℝ)) ≤ ncTrekPropinquity hA hB := by
    intro A B hA hB hBA
    refine le_csInf (ncTrekPropinquity_nonempty hA hB) ?_
    rintro r ⟨Γ, rfl⟩
    let v : GridSite A → ScalarState B := fun x => Γ.pushState (pointMass x)
    have h2 : 1 / (2 * (A : ℝ)) ≤ 2 * Γ.totalExtent := by
      refine fixed_readout_error hA hBA v (2 * Γ.totalExtent) fun f hf => ?_
      have hA_lip : ncFullLipNorm hA (scalarMat f) ≤ 1 := by
        rwa [ncFullLipNorm_scalarMat hA f]
      obtain ⟨G, _, htele⟩ := Γ.lift_and_telescope (scalarMat f) hA_lip
      let g : StageAlg B := fun y => (1 / 2 : ℝ) * (Matrix.trace (G y)).re
      refine ⟨g, fun x => ?_⟩
      have hx := htele (pointMass x)
      have h1 : ncTrPair (pointMass x) (scalarMat f) = (1 / 2 : ℝ) * f x := by
        rw [ncTrPair_scalarMat]
        simp [statePair, pointMass]
      have h2_eq : ncTrPair (v x) G = (1 / 2 : ℝ) * statePair (v x) g := by
        unfold ncTrPair statePair g
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun y _ => by ring
      rw [h1, h2_eq] at hx
      have hhalf : |(1 / 2 : ℝ) * f x - (1 / 2 : ℝ) * statePair (v x) g| =
          (1 / 2 : ℝ) * |f x - statePair (v x) g| := by
        rw [← mul_sub, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
      rw [hhalf] at hx
      linarith
    have hA_pos : (0 : ℝ) < (A : ℝ) := by exact_mod_cast hA
    have hdiv : 1 / (4 * (A : ℝ)) = (1 / (2 * (A : ℝ))) / 2 := by field_simp; ring
    linarith
  rcases lt_or_gt_of_ne hne with hlt | hgt
  · rw [max_eq_right hlt.le, ncTrekPropinquity_symm hN hM]
    exact hgt_case hM hN hlt
  · rw [max_eq_left hgt.le]
    exact hgt_case hN hM hgt

/-- **Metric Axiom 4 (Exact Definiteness on Noncommutative Matrix Algebras)**:
    `Λ*_{NC}(N, M) = 0 ↔ N = M`. Together with nonnegativity, symmetry, and the triangle
    inequality, `Λ*_{NC}` is a **genuine metric** on `{C(X_N) ⊗ M_4(ℂ) | N > 0}`! -/
theorem ncTrekPropinquity_eq_zero_iff {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    ncTrekPropinquity hN hM = 0 ↔ N = M := by
  constructor
  · intro h0
    by_contra hne
    have hlo := ncTrekPropinquity_lower_bound hN hM hne
    rw [h0] at hlo
    have hmax_pos : (0 : ℝ) < (max N M : ℕ) := by
      exact_mod_cast lt_of_lt_of_le hN (le_max_left N M)
    have hpos : (0 : ℝ) < 1 / (4 * (max N M : ℕ) : ℝ) := by positivity
    linarith
  · rintro rfl
    exact ncTrekPropinquity_self hN

end

end D0.Geometry.NoncommutativeMatrixPropinquity
