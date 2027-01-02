import D0.Geometry.NoncommutativeContinuumTarget

/-!
# Curved 4D Spin-Dirac Continuum Propinquity `C(X_N) ⊗ M_4(ℂ) → C_Lip(T⁴) ⊗ M_4(ℂ)`

Advances `NoncommutativeContinuumTarget.lean` from the flat 4-gamma fiber operator to a
**spatially varying curved 4D spin-Dirac operator**
  `D_e(u) = ∑_{μ=0}^3 e_μ(u) · γ_μ`
for an arbitrary bounded, `torusL1Dist`-Lipschitz curved coframe `e : CurvedCoframe4D` on `T⁴`.

## Main Proved Results (`0 sorry`, `0 custom axiom`, `0 native_decide`)
1. **Exact Quantitative Schur's Lemma on `M_4(ℂ)` (`quantitative_schur_identity`,
   `quantitative_schur_frobNorm_le`)**:
   - Proves the exact algebraic sum-of-squares identity
     `∑_μ ‖[γ_μ, M]‖_F² - 4 ‖M - (Tr M / 4)·I‖_F² = SOS(M) ≥ 0`,
     yielding the sharp constant-1 bound
     `‖M - (Tr M / 4)·I‖_F ≤ max_μ ‖[γ_μ, M]‖_F` for every `M : Matrix (Fin 4) (Fin 4) ℂ`.
   - Deduces the **Rieffel Finite Quantum Diameter Theorem** (`matStage_quantum_diameter_bound`):
     `‖A - c_A · I‖_{∞,F} ≤ 3 · L_N^{NC,ℓ¹}(A)` with `c_A = (1/4) Tr(A(0))`.
2. **Curved 4D Spin-Dirac Quantum Metric Spaces (`discCurvedFullLipNorm`, `contCurvedFullLipNorm`)**:
   - Proves exact discrete and continuum **curved noncommutative Leibniz inequalities**
     (`discCurvedFullLipNorm_leibniz`, `contCurvedFullLipNorm_leibniz`),
   - **Exact curved Rieffel–Schur scalar-kernel axiom** (`contCurvedFullLipNorm_eq_zero_iff_scalar`),
   - **Quantitative continuum coframe perturbation stability** (`contCurvedFullLipNorm_sub_le`):
     `|L_{e₁}^{curved}(B) - L_{e₂}^{curved}(B)| ≤ 16 · δ · ‖B‖_{∞,F}`.
3. **Curvature Commutator Defect & Damped Multilinear Lift (`curvedDampedLift`)**:
   - Proves the exact commutator defect bound when lifting `A ∈ C(X_N) ⊗ M_4(ℂ)` to `T⁴`
     against a spatially varying coframe `e(u)` (`contCurvedCommNorm_liftToCont_defect_bound`):
     `L_{e,∞}^{comm}(liftToCont A) ≤ L_{e,N}^{comm}(A) + (32 e.lip / N) ‖A‖_{∞,F} + (32 e.bound / N) L_{base}(A)`.
   - Combines this with the Rieffel quantum diameter bound to construct the **curvature-damped
     multilinear lift** `curvedDampedLift hN e A` preserving the curved Lip-norm with exact
     constant 1 (`contCurvedFullLipNorm_curvedDampedLift_le`) and cross-stage error
     `≤ L_{e,N}^{curved}(A) · (d_{ℓ¹}(ι_N x, u) + 3 η_N(e))` where
     `η_N(e) = (96 e.lip + 32 e.bound) / N`.
4. **Two-Sided Direct Continuum Convergence in Curved Spin-Dirac Propinquity**:
   - Constructs the admissible curved noncommutative Leibniz tunnel
     `constructCurvedStageToContTunnel hN e ε hε` with extent
     `(1 + 144 e.lip + 48 e.bound) / N + ε / 2`.
   - Proves **two-sided sharp convergence** (`curvedStageToContPropinquity_two_sided`):
       `1 / (4 * (N + 1)) ≤ Λ^{NC}_{D_e}(N, ∞) ≤ (1 + 144 e.lip + 48 e.bound) / N → 0`
     for every bounded Lipschitz curved coframe `e` on `T⁴`!

Epistemic boundary: `GR_closed=false`.
Zero `sorry`, zero custom `axiom`, zero `native_decide`.
-/

namespace D0.Geometry.CurvedDiracContinuumPropinquity

open Complex Matrix Finset
open D0.Geometry.NoncommutativeDiracPropinquity
open D0.Geometry.NoncommutativeMatrixPropinquity
open D0.Geometry.NoncommutativeContinuumConvergence
open D0.Geometry.NoncommutativeContinuumTarget
open D0.Condensed.GenuinePropinquity

noncomputable section

/-! ## Part 1: Exact Quantitative Schur's Lemma & Rieffel Quantum Diameter on `M_4(ℂ)` -/

private lemma complex_norm_sq_eq (z : ℂ) : ‖z‖ ^ 2 = z.re ^ 2 + z.im ^ 2 := by
  rw [Complex.sq_norm, Complex.normSq_apply]; ring

private lemma frobNorm_sq_eq {ι : Type*} [Fintype ι] (M : Matrix ι ι ℂ) :
    frobNorm M ^ 2 = ∑ i : ι, ∑ j : ι, ‖M i j‖ ^ 2 := by
  unfold frobNorm
  exact Real.sq_sqrt (Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _)

/-- **Exact Algebraic Sum-of-Squares Identity for the 4D Euclidean Dirac Commutator**:
    For every `M ∈ M_4(ℂ)`,
      `∑_μ ‖[γ_μ, M]‖_F² - 4 ‖M - (Tr M / 4)·I‖_F²`
    equals an explicit nonnegative sum of 11 squared moduli. -/
theorem quantitative_schur_identity (M : Matrix (Fin 4) (Fin 4) ℂ) :
    (∑ μ : Fin 4, frobNorm (matComm (euclidGamma μ) M) ^ 2) -
      4 * frobNorm (M - ((Matrix.trace M / 4 : ℂ)) • (1 : Matrix (Fin 4) (Fin 4) ℂ)) ^ 2 =
      3 * ‖M 0 0 + M 1 1 - M 2 2 - M 3 3‖ ^ 2 +
      2 * ‖M 0 0 - M 1 1‖ ^ 2 +
      2 * ‖M 2 2 - M 3 3‖ ^ 2 +
      4 * ‖M 0 1‖ ^ 2 + 4 * ‖M 1 0‖ ^ 2 + 4 * ‖M 2 3‖ ^ 2 + 4 * ‖M 3 2‖ ^ 2 +
      4 * ‖M 0 2 + M 3 1‖ ^ 2 +
      4 * ‖M 0 3 - M 2 1‖ ^ 2 +
      4 * ‖M 1 2 - M 3 0‖ ^ 2 +
      4 * ‖M 1 3 + M 2 0‖ ^ 2 := by
  simp only [frobNorm_sq_eq, Fin.sum_univ_four, complex_norm_sq_eq, matComm, euclidGamma,
    Matrix.sub_apply, Matrix.mul_apply, Matrix.smul_apply, Matrix.one_apply, Matrix.trace,
    Matrix.diag, smul_eq_mul, Fin.isValue]
  simp only [Fin.reduceEq, ↓reduceIte, mul_one, mul_zero, zero_mul, add_zero, zero_add,
    sub_zero, neg_mul, mul_neg, neg_neg, one_mul, Complex.add_re, Complex.add_im,
    Complex.sub_re, Complex.sub_im, Complex.neg_re, Complex.neg_im, Complex.mul_re,
    Complex.mul_im, Complex.I_re, Complex.I_im, Complex.div_ofNat_re, Complex.div_ofNat_im]
  ring

/-- **Quantitative Schur's Lemma (Squared Form)**:
    `4 · ‖M - (Tr M / 4)·I‖_F² ≤ ∑_μ ‖[γ_μ, M]‖_F²`. -/
theorem quantitative_schur_frobNorm_sq (M : Matrix (Fin 4) (Fin 4) ℂ) :
    4 * frobNorm (M - ((Matrix.trace M / 4 : ℂ)) • (1 : Matrix (Fin 4) (Fin 4) ℂ)) ^ 2 ≤
      ∑ μ : Fin 4, frobNorm (matComm (euclidGamma μ) M) ^ 2 := by
  have hid := quantitative_schur_identity M
  have hnn : 0 ≤
      3 * ‖M 0 0 + M 1 1 - M 2 2 - M 3 3‖ ^ 2 +
      2 * ‖M 0 0 - M 1 1‖ ^ 2 +
      2 * ‖M 2 2 - M 3 3‖ ^ 2 +
      4 * ‖M 0 1‖ ^ 2 + 4 * ‖M 1 0‖ ^ 2 + 4 * ‖M 2 3‖ ^ 2 + 4 * ‖M 3 2‖ ^ 2 +
      4 * ‖M 0 2 + M 3 1‖ ^ 2 +
      4 * ‖M 0 3 - M 2 1‖ ^ 2 +
      4 * ‖M 1 2 - M 3 0‖ ^ 2 +
      4 * ‖M 1 3 + M 2 0‖ ^ 2 := by positivity
  linarith

/-- **Sharp Constant-1 Quantitative Schur's Lemma**:
    For every `M ∈ M_4(ℂ)`,
      `‖M - (Tr M / 4)·I‖_F ≤ max_{μ ∈ Fin 4} ‖[γ_μ, M]‖_F`. -/
theorem quantitative_schur_frobNorm_le (M : Matrix (Fin 4) (Fin 4) ℂ) :
    frobNorm (M - ((Matrix.trace M / 4 : ℂ)) • (1 : Matrix (Fin 4) (Fin 4) ℂ)) ≤
      Finset.univ.sup' ⟨0, Finset.mem_univ 0⟩ (fun μ : Fin 4 => frobNorm (matComm (euclidGamma μ) M)) := by
  set G := Finset.univ.sup' ⟨0, Finset.mem_univ 0⟩ (fun μ : Fin 4 => frobNorm (matComm (euclidGamma μ) M))
  have hG_nn : 0 ≤ G :=
    (frobNorm_nonneg _).trans
      (Finset.le_sup' (fun μ : Fin 4 => frobNorm (matComm (euclidGamma μ) M)) (Finset.mem_univ 0))
  have hsum_le : ∑ μ : Fin 4, frobNorm (matComm (euclidGamma μ) M) ^ 2 ≤ 4 * G ^ 2 := by
    calc ∑ μ : Fin 4, frobNorm (matComm (euclidGamma μ) M) ^ 2
        ≤ ∑ _μ : Fin 4, G ^ 2 := by
          refine Finset.sum_le_sum fun μ _ => ?_
          have hle : frobNorm (matComm (euclidGamma μ) M) ≤ G :=
            Finset.le_sup' (fun ν : Fin 4 => frobNorm (matComm (euclidGamma ν) M)) (Finset.mem_univ μ)
          exact pow_le_pow_left₀ (frobNorm_nonneg _) hle 2
      _ = 4 * G ^ 2 := by simp
  have hsq : frobNorm (M - ((Matrix.trace M / 4 : ℂ)) • (1 : Matrix (Fin 4) (Fin 4) ℂ)) ^ 2 ≤ G ^ 2 := by
    linarith [quantitative_schur_frobNorm_sq M]
  nlinarith [frobNorm_nonneg (M - ((Matrix.trace M / 4 : ℂ)) • (1 : Matrix (Fin 4) (Fin 4) ℂ))]

private lemma circleDist_le_half {a b : ℝ} (ha0 : 0 ≤ a) (ha1 : a ≤ 1)
    (hb0 : 0 ≤ b) (hb1 : b ≤ 1) : circleDist a b ≤ 1 / 2 := by
  unfold circleDist
  by_cases h : |a - b| ≤ 1 / 2
  · exact (min_le_left _ _).trans h
  · push_neg at h
    exact (min_le_right _ _).trans (by linarith)

lemma torusL1Dist_le_two {u v : Fin 4 → ℝ}
    (hu : ∀ r, 0 ≤ u r ∧ u r ≤ 1) (hv : ∀ r, 0 ≤ v r ∧ v r ≤ 1) :
    torusL1Dist u v ≤ 2 := by
  unfold torusL1Dist
  calc ∑ r : Fin 4, circleDist (u r) (v r)
      ≤ ∑ _r : Fin 4, (1 / 2 : ℝ) :=
        Finset.sum_le_sum fun r _ => circleDist_le_half (hu r).1 (hu r).2 (hv r).1 (hv r).2
    _ = 2 := by simp; norm_num

/-- **Rieffel Finite Quantum Diameter Theorem** on `C(X_N) ⊗ M_4(ℂ)`:
    With `x₀ = 0 ∈ X_N` and `c_A = (1/4) Tr(A x₀)`,
      `‖A - c_A · I‖_{∞,F} ≤ 3 · ncL1FullLipNorm hN A`. -/
theorem matStage_quantum_diameter_bound {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) :
    let x0 : GridSite N := fun _ => ⟨0, hN⟩
    let cA : ℂ := Matrix.trace (A x0) / 4
    matSupFrobNorm hN (fun x => A x - cA • (1 : Matrix (Fin 4) (Fin 4) ℂ)) ≤
      3 * ncL1FullLipNorm hN A := by
  intro x0 cA
  unfold matSupFrobNorm
  rw [Finset.sup'_le_iff]
  intro x _
  have hsplit : A x - cA • (1 : Matrix (Fin 4) (Fin 4) ℂ) =
      (A x - A x0) + (A x0 - cA • (1 : Matrix (Fin 4) (Fin 4) ℂ)) := by abel
  rw [hsplit]
  have h1 : frobNorm (A x - A x0) ≤ 2 * matL1LipNorm hN A := by
    have hlip := frobNorm_sub_le_matL1LipNorm hN A x x0
    have hd := torusL1Dist_le_two (embedGrid_bounds_le N x) (embedGrid_bounds_le N x0)
    nlinarith [matL1LipNorm_nonneg hN A]
  have h2 : frobNorm (A x0 - cA • (1 : Matrix (Fin 4) (Fin 4) ℂ)) ≤ fullGammaLipNorm hN A := by
    refine (quantitative_schur_frobNorm_le (A x0)).trans ?_
    rw [Finset.sup'_le_iff]
    intro μ _
    exact Finset.le_sup' (fun p : GridSite N × Fin 4 =>
      frobNorm (matComm (euclidGamma p.2) (A p.1))) (Finset.mem_univ (x0, μ))
  have hb : matL1LipNorm hN A ≤ ncL1FullLipNorm hN A := le_max_left _ _
  have hg : fullGammaLipNorm hN A ≤ ncL1FullLipNorm hN A := le_max_right _ _
  exact (frobNorm_add_le _ _).trans (by linarith)

/-! ## Part 2: Spatially Varying Curved Coframe `CurvedCoframe4D` & Curved Dirac Lip-Norms -/

/-- A bounded, `torusL1Dist`-Lipschitz spatially varying curved coframe `e : T⁴ → Fin 4 → ℂ`. -/
structure CurvedCoframe4D where
  coeff : Torus4Pt → Fin 4 → ℂ
  bound : ℝ
  bound_nonneg : 0 ≤ bound
  norm_le : ∀ (u : Torus4Pt) (μ : Fin 4), ‖coeff u μ‖ ≤ bound
  lip : ℝ
  lip_nonneg : 0 ≤ lip
  coeff_lip : ∀ (u v : Torus4Pt) (μ : Fin 4),
    ‖coeff u μ - coeff v μ‖ ≤ lip * torusL1Dist u.1 v.1

/-- Pointwise curved 4D spin-Dirac operator `D_e(u) = ∑_μ e_μ(u) · γ_μ`. -/
def curvedDiracAt (e : CurvedCoframe4D) (u : Torus4Pt) : Matrix (Fin 4) (Fin 4) ℂ :=
  ∑ μ : Fin 4, e.coeff u μ • euclidGamma μ

private lemma frobNorm_finset_sum_le {α : Type*} (s : Finset α) (g : α → Matrix (Fin 4) (Fin 4) ℂ) :
    frobNorm (∑ a ∈ s, g a) ≤ ∑ a ∈ s, frobNorm (g a) := by
  induction s using Finset.cons_induction with
  | empty => simp [frobNorm_zero]
  | cons a s' ha ih =>
    rw [Finset.sum_cons, Finset.sum_cons]
    exact (frobNorm_add_le _ _).trans (add_le_add le_rfl ih)

private lemma frobNorm_sub_le_add (P Q : Matrix (Fin 4) (Fin 4) ℂ) :
    frobNorm (P - Q) ≤ frobNorm P + frobNorm Q := by
  have hneg : frobNorm (-Q) = frobNorm Q := by
    unfold frobNorm; congr 1
    refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => by simp
  rw [sub_eq_add_neg]
  exact (frobNorm_add_le P (-Q)).trans (by rw [hneg])

theorem frobNorm_curvedDiracAt_le (e : CurvedCoframe4D) (u : Torus4Pt) :
    frobNorm (curvedDiracAt e u) ≤ 8 * e.bound := by
  unfold curvedDiracAt
  refine (frobNorm_finset_sum_le Finset.univ _).trans ?_
  calc ∑ μ : Fin 4, frobNorm (e.coeff u μ • euclidGamma μ)
      ≤ ∑ _μ : Fin 4, (2 * e.bound) := by
        refine Finset.sum_le_sum fun μ _ => ?_
        rw [frobNorm_smul_complex, frobNorm_euclidGamma]
        linarith [e.norm_le u μ]
    _ = 8 * e.bound := by simp; ring

theorem frobNorm_curvedDiracAt_sub_le (e : CurvedCoframe4D) (u v : Torus4Pt) :
    frobNorm (curvedDiracAt e u - curvedDiracAt e v) ≤ 8 * e.lip * torusL1Dist u.1 v.1 := by
  unfold curvedDiracAt
  rw [← Finset.sum_sub_distrib]
  refine (frobNorm_finset_sum_le Finset.univ _).trans ?_
  calc ∑ μ : Fin 4, frobNorm (e.coeff u μ • euclidGamma μ - e.coeff v μ • euclidGamma μ)
      ≤ ∑ _μ : Fin 4, (2 * (e.lip * torusL1Dist u.1 v.1)) := by
        refine Finset.sum_le_sum fun μ _ => ?_
        rw [← sub_smul, frobNorm_smul_complex, frobNorm_euclidGamma]
        linarith [e.coeff_lip u v μ]
    _ = 8 * e.lip * torusL1Dist u.1 v.1 := by simp; ring

theorem frobNorm_matComm_le (D M : Matrix (Fin 4) (Fin 4) ℂ) :
    frobNorm (matComm D M) ≤ 2 * frobNorm D * frobNorm M := by
  unfold matComm
  refine (frobNorm_sub_le_add _ _).trans ?_
  have h1 := frobNorm_mul_le D M
  have h2 := frobNorm_mul_le M D
  linarith

theorem matComm_curvedDiracAt_scalar (e : CurvedCoframe4D) (u : Torus4Pt) (c : ℂ) :
    matComm (curvedDiracAt e u) (c • (1 : Matrix (Fin 4) (Fin 4) ℂ)) = 0 := by
  unfold matComm
  simp [Matrix.mul_smul, Matrix.smul_mul]

/-- Discrete curved Dirac commutator seminorm on `C(X_N) ⊗ M_4(ℂ)`:
    `sup_{x ∈ X_N} ‖[D_e(ι_N x), A(x)]‖_F`. -/
def discCurvedCommNorm {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D) (A : MatStageAlg N) : ℝ :=
  Finset.univ.sup' ⟨fun _ => ⟨0, hN⟩, Finset.mem_univ _⟩
    (fun x : GridSite N => frobNorm (matComm (curvedDiracAt e (embedPt N x)) (A x)))

theorem discCurvedCommNorm_nonneg {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D) (A : MatStageAlg N) :
    0 ≤ discCurvedCommNorm hN e A :=
  (frobNorm_nonneg _).trans
    (Finset.le_sup' (fun x : GridSite N => frobNorm (matComm (curvedDiracAt e (embedPt N x)) (A x)))
      (Finset.mem_univ (fun _ => ⟨0, hN⟩)))

theorem discCurvedCommNorm_leibniz {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D)
    (A B : MatStageAlg N) :
    discCurvedCommNorm hN e (matMul A B) ≤
      matSupFrobNorm hN A * discCurvedCommNorm hN e B +
      discCurvedCommNorm hN e A * matSupFrobNorm hN B := by
  unfold discCurvedCommNorm
  rw [Finset.sup'_le_iff]
  intro x _
  unfold matMul
  rw [matComm_leibniz_identity]
  have hA := Finset.le_sup' (fun y : GridSite N =>
    frobNorm (matComm (curvedDiracAt e (embedPt N y)) (A y))) (Finset.mem_univ x)
  have hB := Finset.le_sup' (fun y : GridSite N =>
    frobNorm (matComm (curvedDiracAt e (embedPt N y)) (B y))) (Finset.mem_univ x)
  have h1 := (frobNorm_mul_le _ _).trans
    (mul_le_mul hA (frobNorm_le_matSupFrobNorm hN B x) (frobNorm_nonneg _)
      (discCurvedCommNorm_nonneg hN e A))
  have h2 := (frobNorm_mul_le _ _).trans
    (mul_le_mul (frobNorm_le_matSupFrobNorm hN A x) hB (frobNorm_nonneg _)
      (matSupFrobNorm_nonneg hN A))
  exact (frobNorm_add_le _ _).trans (by linarith)

/-- Full discrete curved noncommutative Lip-norm on `C(X_N) ⊗ M_4(ℂ)`. -/
def discCurvedFullLipNorm {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D) (A : MatStageAlg N) : ℝ :=
  max (ncL1FullLipNorm hN A) (discCurvedCommNorm hN e A)

theorem discCurvedFullLipNorm_nonneg {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D)
    (A : MatStageAlg N) : 0 ≤ discCurvedFullLipNorm hN e A :=
  (ncL1FullLipNorm_nonneg hN A).trans (le_max_left _ _)

theorem discCurvedFullLipNorm_leibniz {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D)
    (A B : MatStageAlg N) :
    discCurvedFullLipNorm hN e (matMul A B) ≤
      matSupFrobNorm hN A * discCurvedFullLipNorm hN e B +
      discCurvedFullLipNorm hN e A * matSupFrobNorm hN B := by
  unfold discCurvedFullLipNorm
  refine max_le ?_ ?_
  · exact (ncL1FullLipNorm_leibniz hN A B).trans
      (add_le_add
        (mul_le_mul_of_nonneg_left (le_max_left _ _) (matSupFrobNorm_nonneg hN A))
        (mul_le_mul_of_nonneg_right (le_max_left _ _) (matSupFrobNorm_nonneg hN B)))
  · exact (discCurvedCommNorm_leibniz hN e A B).trans
      (add_le_add
        (mul_le_mul_of_nonneg_left (le_max_right _ _) (matSupFrobNorm_nonneg hN A))
        (mul_le_mul_of_nonneg_right (le_max_right _ _) (matSupFrobNorm_nonneg hN B)))

/-- Continuum curved Dirac commutator seminorm on `C_Lip(T⁴) ⊗ M_4(ℂ)`:
    `sup_{u ∈ T⁴} ‖[D_e(u), B(u)]‖_F`. -/
def contCurvedCommNorm (e : CurvedCoframe4D) (B : ContMatAlg) : ℝ :=
  sInf { G : ℝ | 0 ≤ G ∧ ∀ u : Torus4Pt, frobNorm (matComm (curvedDiracAt e u) (B.val u)) ≤ G }

lemma contCurvedCommNorm_nonempty (e : CurvedCoframe4D) (B : ContMatAlg) :
    { G : ℝ | 0 ≤ G ∧ ∀ u : Torus4Pt,
      frobNorm (matComm (curvedDiracAt e u) (B.val u)) ≤ G }.Nonempty := by
  refine ⟨16 * e.bound * contSupFrobNorm B,
    mul_nonneg (mul_nonneg (by norm_num) e.bound_nonneg) (contSupFrobNorm_nonneg B), fun u => ?_⟩
  have h1 := frobNorm_matComm_le (curvedDiracAt e u) (B.val u)
  have h2 := frobNorm_curvedDiracAt_le e u
  have h3 := frobNorm_le_contSupFrobNorm B u
  nlinarith [frobNorm_nonneg (curvedDiracAt e u), frobNorm_nonneg (B.val u), e.bound_nonneg]

theorem contCurvedCommNorm_nonneg (e : CurvedCoframe4D) (B : ContMatAlg) :
    0 ≤ contCurvedCommNorm e B :=
  Real.sInf_nonneg (by rintro G ⟨hG, _⟩; exact hG)

theorem contCurvedCommNorm_le_of_bound (e : CurvedCoframe4D) (B : ContMatAlg) {G : ℝ} (hG : 0 ≤ G)
    (h : ∀ u : Torus4Pt, frobNorm (matComm (curvedDiracAt e u) (B.val u)) ≤ G) :
    contCurvedCommNorm e B ≤ G :=
  csInf_le ⟨0, by rintro g ⟨hg, _⟩; exact hg⟩ ⟨hG, h⟩

theorem frobNorm_curvedComm_le_contCurvedCommNorm (e : CurvedCoframe4D) (B : ContMatAlg)
    (u : Torus4Pt) :
    frobNorm (matComm (curvedDiracAt e u) (B.val u)) ≤ contCurvedCommNorm e B :=
  le_csInf (contCurvedCommNorm_nonempty e B) (by rintro G ⟨_, hG⟩; exact hG u)

theorem contCurvedCommNorm_leibniz (e : CurvedCoframe4D) (A B : ContMatAlg) :
    contCurvedCommNorm e (contMul A B) ≤
      contSupFrobNorm A * contCurvedCommNorm e B + contCurvedCommNorm e A * contSupFrobNorm B := by
  refine contCurvedCommNorm_le_of_bound e (contMul A B)
    (add_nonneg (mul_nonneg (contSupFrobNorm_nonneg A) (contCurvedCommNorm_nonneg e B))
      (mul_nonneg (contCurvedCommNorm_nonneg e A) (contSupFrobNorm_nonneg B))) fun u => ?_
  change frobNorm (matComm (curvedDiracAt e u) (A.val u * B.val u)) ≤ _
  rw [matComm_leibniz_identity]
  have h1 := (frobNorm_mul_le _ _).trans
    (mul_le_mul (frobNorm_curvedComm_le_contCurvedCommNorm e A u) (frobNorm_le_contSupFrobNorm B u)
      (frobNorm_nonneg _) (contCurvedCommNorm_nonneg e A))
  have h2 := (frobNorm_mul_le _ _).trans
    (mul_le_mul (frobNorm_le_contSupFrobNorm A u) (frobNorm_curvedComm_le_contCurvedCommNorm e B u)
      (frobNorm_nonneg _) (contSupFrobNorm_nonneg A))
  exact (frobNorm_add_le _ _).trans (by linarith)

/-- Full continuum curved noncommutative Lip-norm `L_{e,∞}^{curved}` on `C_Lip(T⁴) ⊗ M_4(ℂ)`. -/
def contCurvedFullLipNorm (e : CurvedCoframe4D) (B : ContMatAlg) : ℝ :=
  max (contFullLipNorm B) (contCurvedCommNorm e B)

theorem contCurvedFullLipNorm_nonneg (e : CurvedCoframe4D) (B : ContMatAlg) :
    0 ≤ contCurvedFullLipNorm e B :=
  (contFullLipNorm_nonneg B).trans (le_max_left _ _)

/-- **Exact Continuum Curved Noncommutative Leibniz Inequality**. -/
theorem contCurvedFullLipNorm_leibniz (e : CurvedCoframe4D) (A B : ContMatAlg) :
    contCurvedFullLipNorm e (contMul A B) ≤
      contSupFrobNorm A * contCurvedFullLipNorm e B +
      contCurvedFullLipNorm e A * contSupFrobNorm B := by
  unfold contCurvedFullLipNorm
  refine max_le ?_ ?_
  · exact (contFullLipNorm_leibniz A B).trans
      (add_le_add
        (mul_le_mul_of_nonneg_left (le_max_left _ _) (contSupFrobNorm_nonneg A))
        (mul_le_mul_of_nonneg_right (le_max_left _ _) (contSupFrobNorm_nonneg B)))
  · exact (contCurvedCommNorm_leibniz e A B).trans
      (add_le_add
        (mul_le_mul_of_nonneg_left (le_max_right _ _) (contSupFrobNorm_nonneg A))
        (mul_le_mul_of_nonneg_right (le_max_right _ _) (contSupFrobNorm_nonneg B)))

/-- **Exact Curved Continuum Rieffel–Schur Scalar-Kernel Axiom**:
    For any curved coframe `e`, `contCurvedFullLipNorm e B = 0 ↔ ∃ c, ∀ u, B u = c • 1`. -/
theorem contCurvedFullLipNorm_eq_zero_iff_scalar (e : CurvedCoframe4D) (B : ContMatAlg) :
    contCurvedFullLipNorm e B = 0 ↔
      ∃ c : ℂ, ∀ u : Torus4Pt, B.val u = c • (1 : Matrix (Fin 4) (Fin 4) ℂ) := by
  constructor
  · intro h0
    have hflat : contFullLipNorm B = 0 :=
      le_antisymm ((le_max_left _ _).trans h0.le) (contFullLipNorm_nonneg B)
    exact (contFullLipNorm_eq_zero_iff_scalar B).mp hflat
  · rintro ⟨c, hc⟩
    apply le_antisymm _ (contCurvedFullLipNorm_nonneg e B)
    refine max_le ((contFullLipNorm_eq_zero_iff_scalar B).mpr ⟨c, hc⟩).le ?_
    refine contCurvedCommNorm_le_of_bound e B le_rfl fun u => ?_
    rw [hc u, matComm_curvedDiracAt_scalar, frobNorm_zero]

/-- **Quantitative Continuum Coframe Perturbation Stability**:
    If `‖e₁.coeff u μ - e₂.coeff u μ‖ ≤ δ` everywhere on `T⁴`, then
      `|contCurvedFullLipNorm e₁ B - contCurvedFullLipNorm e₂ B| ≤ 16 · δ · ‖B‖_{∞,F}`. -/
theorem contCurvedFullLipNorm_sub_le (e₁ e₂ : CurvedCoframe4D) {δ : ℝ} (hδ : 0 ≤ δ)
    (he : ∀ (u : Torus4Pt) (μ : Fin 4), ‖e₁.coeff u μ - e₂.coeff u μ‖ ≤ δ) (B : ContMatAlg) :
    |contCurvedFullLipNorm e₁ B - contCurvedFullLipNorm e₂ B| ≤ 16 * δ * contSupFrobNorm B := by
  have hone : ∀ (a b : CurvedCoframe4D),
      (∀ (u : Torus4Pt) (μ : Fin 4), ‖a.coeff u μ - b.coeff u μ‖ ≤ δ) →
      contCurvedCommNorm a B ≤ contCurvedCommNorm b B + 16 * δ * contSupFrobNorm B := by
    intro a b hab
    refine contCurvedCommNorm_le_of_bound a B
      (add_nonneg (contCurvedCommNorm_nonneg b B)
        (mul_nonneg (mul_nonneg (by norm_num) hδ) (contSupFrobNorm_nonneg B))) fun u => ?_
    have hsplit : matComm (curvedDiracAt a u) (B.val u) =
        matComm (curvedDiracAt b u) (B.val u) +
        matComm (curvedDiracAt a u - curvedDiracAt b u) (B.val u) := by
      unfold matComm; noncomm_ring
    rw [hsplit]
    have hdiff_op : frobNorm (curvedDiracAt a u - curvedDiracAt b u) ≤ 8 * δ := by
      unfold curvedDiracAt
      rw [← Finset.sum_sub_distrib]
      refine (frobNorm_finset_sum_le Finset.univ _).trans ?_
      calc ∑ μ : Fin 4, frobNorm (a.coeff u μ • euclidGamma μ - b.coeff u μ • euclidGamma μ)
          ≤ ∑ _μ : Fin 4, (2 * δ) := by
            refine Finset.sum_le_sum fun μ _ => ?_
            rw [← sub_smul, frobNorm_smul_complex, frobNorm_euclidGamma]
            linarith [hab u μ]
        _ = 8 * δ := by simp; ring
    have hcomm_diff : frobNorm (matComm (curvedDiracAt a u - curvedDiracAt b u) (B.val u)) ≤
        16 * δ * contSupFrobNorm B := by
      have h1 := frobNorm_matComm_le (curvedDiracAt a u - curvedDiracAt b u) (B.val u)
      have h2 := frobNorm_le_contSupFrobNorm B u
      nlinarith [frobNorm_nonneg (curvedDiracAt a u - curvedDiracAt b u), frobNorm_nonneg (B.val u)]
    exact (frobNorm_add_le _ _).trans
      (add_le_add (frobNorm_curvedComm_le_contCurvedCommNorm b B u) hcomm_diff)
  have h12 := hone e₁ e₂ he
  have h21 := hone e₂ e₁ (fun u μ => by rw [norm_sub_rev]; exact he u μ)
  rw [abs_le]
  unfold contCurvedFullLipNorm
  constructor
  · have hle : max (contFullLipNorm B) (contCurvedCommNorm e₂ B) ≤
        max (contFullLipNorm B) (contCurvedCommNorm e₁ B) + 16 * δ * contSupFrobNorm B :=
      max_le (by linarith [le_max_left (contFullLipNorm B) (contCurvedCommNorm e₁ B),
        mul_nonneg (mul_nonneg (by norm_num : (0 : ℝ) ≤ 16) hδ) (contSupFrobNorm_nonneg B)])
        (by linarith [le_max_right (contFullLipNorm B) (contCurvedCommNorm e₁ B)])
    linarith
  · have hle : max (contFullLipNorm B) (contCurvedCommNorm e₁ B) ≤
        max (contFullLipNorm B) (contCurvedCommNorm e₂ B) + 16 * δ * contSupFrobNorm B :=
      max_le (by linarith [le_max_left (contFullLipNorm B) (contCurvedCommNorm e₂ B),
        mul_nonneg (mul_nonneg (by norm_num : (0 : ℝ) ≤ 16) hδ) (contSupFrobNorm_nonneg B)])
        (by linarith [le_max_right (contFullLipNorm B) (contCurvedCommNorm e₂ B)])
    linarith

/-! ## Part 3: Constant-1 Restriction, Curvature Commutator Defect & Damped Lift -/

/-- Exact constant-1 curved restriction `restrictMat : C_Lip(T⁴) ⊗ M_4(ℂ) → C(X_N) ⊗ M_4(ℂ)`. -/
theorem discCurvedFullLipNorm_restrictMat_le {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D)
    (B : ContMatAlg) :
    discCurvedFullLipNorm hN e (restrictMat B) ≤ contCurvedFullLipNorm e B := by
  refine max_le ((ncL1FullLipNorm_restrictMat_le hN B).trans (le_max_left _ _)) ?_
  refine le_trans ?_ (le_max_right _ _)
  unfold discCurvedCommNorm restrictMat
  rw [Finset.sup'_le_iff]
  intro x _
  exact frobNorm_curvedComm_le_contCurvedCommNorm e B (embedPt N x)

/-- **Curvature Commutator Defect Bound for Multilinear Lifting**:
    Lifting `A ∈ C(X_N) ⊗ M_4(ℂ)` via `liftToCont` against a spatially varying curved coframe `e`
    incurs an explicit `O(1/N)` commutator defect governed by `e.lip` and `e.bound`. -/
theorem contCurvedCommNorm_liftToCont_defect_bound {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D)
    (A : MatStageAlg N) :
    contCurvedCommNorm e (liftToCont hN A) ≤
      discCurvedCommNorm hN e A +
      (32 * e.lip / (N : ℝ)) * matSupFrobNorm hN A +
      (32 * e.bound / (N : ℝ)) * matL1LipNorm hN A := by
  have hNr : (0 : ℝ) < (N : ℝ) := by exact_mod_cast hN
  have hR_nn : 0 ≤ discCurvedCommNorm hN e A +
      (32 * e.lip / (N : ℝ)) * matSupFrobNorm hN A +
      (32 * e.bound / (N : ℝ)) * matL1LipNorm hN A :=
    add_nonneg (add_nonneg (discCurvedCommNorm_nonneg hN e A)
      (mul_nonneg (div_nonneg (mul_nonneg (by norm_num) e.lip_nonneg) hNr.le)
        (matSupFrobNorm_nonneg hN A)))
      (mul_nonneg (div_nonneg (mul_nonneg (by norm_num) e.bound_nonneg) hNr.le)
        (matL1LipNorm_nonneg hN A))
  refine contCurvedCommNorm_le_of_bound e (liftToCont hN A) hR_nn fun u => ?_
  obtain ⟨x, hx⟩ := exists_gridSite_close_l1 N hN u.1 u.2
  have hsplit : matComm (curvedDiracAt e u) ((liftToCont hN A).val u) =
      matComm (curvedDiracAt e (embedPt N x)) (A x) +
      matComm (curvedDiracAt e u - curvedDiracAt e (embedPt N x)) (A x) +
      matComm (curvedDiracAt e u) ((liftToCont hN A).val u - A x) := by
    unfold matComm; noncomm_ring
  rw [hsplit]
  have htri := (frobNorm_add_le _ _).trans (add_le_add (frobNorm_add_le _ _) le_rfl)
  have h1 : frobNorm (matComm (curvedDiracAt e (embedPt N x)) (A x)) ≤ discCurvedCommNorm hN e A :=
    Finset.le_sup' (fun y : GridSite N =>
      frobNorm (matComm (curvedDiracAt e (embedPt N y)) (A y))) (Finset.mem_univ x)
  have h2 : frobNorm (matComm (curvedDiracAt e u - curvedDiracAt e (embedPt N x)) (A x)) ≤
      (32 * e.lip / (N : ℝ)) * matSupFrobNorm hN A := by
    have ha := frobNorm_matComm_le (curvedDiracAt e u - curvedDiracAt e (embedPt N x)) (A x)
    have hb := frobNorm_curvedDiracAt_sub_le e u (embedPt N x)
    have hc := frobNorm_le_matSupFrobNorm hN A x
    have hstep : frobNorm (curvedDiracAt e u - curvedDiracAt e (embedPt N x)) ≤
        16 * e.lip / (N : ℝ) := by
      have hmul : 8 * e.lip * torusL1Dist u.1 (embedGrid N x) ≤ 8 * e.lip * (2 / (N : ℝ)) :=
        mul_le_mul_of_nonneg_left hx (mul_nonneg (by norm_num) e.lip_nonneg)
      have hring : 8 * e.lip * (2 / (N : ℝ)) = 16 * e.lip / (N : ℝ) := by ring
      exact hb.trans (by linarith)
    have hstep_nn : 0 ≤ 16 * e.lip / (N : ℝ) :=
      div_nonneg (mul_nonneg (by norm_num) e.lip_nonneg) hNr.le
    have hprod : 2 * frobNorm (curvedDiracAt e u - curvedDiracAt e (embedPt N x)) * frobNorm (A x) ≤
        2 * (16 * e.lip / (N : ℝ)) * matSupFrobNorm hN A :=
      mul_le_mul (mul_le_mul_of_nonneg_left hstep (by norm_num)) hc (frobNorm_nonneg _)
        (mul_nonneg (by norm_num) hstep_nn)
    have hring2 : 2 * (16 * e.lip / (N : ℝ)) * matSupFrobNorm hN A =
        (32 * e.lip / (N : ℝ)) * matSupFrobNorm hN A := by ring
    linarith
  have h3 : frobNorm (matComm (curvedDiracAt e u) ((liftToCont hN A).val u - A x)) ≤
      (32 * e.bound / (N : ℝ)) * matL1LipNorm hN A := by
    have ha := frobNorm_matComm_le (curvedDiracAt e u) ((liftToCont hN A).val u - A x)
    have hb := frobNorm_curvedDiracAt_le e u
    have hc : frobNorm ((liftToCont hN A).val u - A x) ≤ (2 / (N : ℝ)) * matL1LipNorm hN A := by
      change frobNorm (interp4D hN A u.1 - A x) ≤ _
      rw [← interp4D_embedGrid hN A x]
      have hlip := interp4D_lip hN A u.2 (embedGrid_bounds N x)
      have hmul := mul_le_mul_of_nonneg_left hx (matL1LipNorm_nonneg hN A)
      linarith
    have hprod : 2 * frobNorm (curvedDiracAt e u) * frobNorm ((liftToCont hN A).val u - A x) ≤
        2 * (8 * e.bound) * ((2 / (N : ℝ)) * matL1LipNorm hN A) :=
      mul_le_mul (mul_le_mul_of_nonneg_left hb (by norm_num)) hc (frobNorm_nonneg _)
        (mul_nonneg (by norm_num) (mul_nonneg (by norm_num) e.bound_nonneg))
    have hring3 : 2 * (8 * e.bound) * ((2 / (N : ℝ)) * matL1LipNorm hN A) =
        (32 * e.bound / (N : ℝ)) * matL1LipNorm hN A := by ring
    linarith
  linarith

/-- Curvature defect coefficient `η_N(e) = (96 e.lip + 32 e.bound) / N = O(1/N)`. -/
def curvatureDefectCoeff (N : ℕ) (e : CurvedCoframe4D) : ℝ :=
  (96 * e.lip + 32 * e.bound) / (N : ℝ)

lemma curvatureDefectCoeff_nonneg {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D) :
    0 ≤ curvatureDefectCoeff N e := by
  unfold curvatureDefectCoeff
  have hNr : (0 : ℝ) < (N : ℝ) := by exact_mod_cast hN
  exact div_nonneg (add_nonneg (mul_nonneg (by norm_num) e.lip_nonneg)
    (mul_nonneg (by norm_num) e.bound_nonneg)) hNr.le

/-- **Curvature-Damped Multilinear Lift** `C(X_N) ⊗ M_4(ℂ) → C_Lip(T⁴) ⊗ M_4(ℂ)`:
    `B_N(A)(u) := c_A · I + (1 / (1 + η_N(e))) · liftToCont(A - c_A · I)(u)`. -/
def curvedDampedLift {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D) (A : MatStageAlg N) : ContMatAlg :=
  let x0 : GridSite N := fun _ => ⟨0, hN⟩
  let cA : ℂ := Matrix.trace (A x0) / 4
  let Atilde : MatStageAlg N := fun x => A x - cA • (1 : Matrix (Fin 4) (Fin 4) ℂ)
  let s : ℝ := 1 / (1 + curvatureDefectCoeff N e)
  let Btilde : ContMatAlg := liftToCont hN Atilde
  { val := fun u => cA • (1 : Matrix (Fin 4) (Fin 4) ℂ) + ((s : ℂ)) • Btilde.val u
    hasSup := by
      obtain ⟨M, hM_nn, hM⟩ := Btilde.hasSup
      have hs_nn : 0 ≤ s := div_nonneg zero_le_one (by linarith [curvatureDefectCoeff_nonneg hN e])
      refine ⟨2 * ‖cA‖ + s * M, add_nonneg (mul_nonneg (by norm_num) (norm_nonneg cA))
        (mul_nonneg hs_nn hM_nn), fun u => ?_⟩
      refine (frobNorm_add_le _ _).trans ?_
      have h1 : frobNorm (cA • (1 : Matrix (Fin 4) (Fin 4) ℂ)) = 2 * ‖cA‖ := by
        rw [frobNorm_smul_complex]
        have hone : frobNorm (1 : Matrix (Fin 4) (Fin 4) ℂ) = 2 := by
          unfold frobNorm
          have h4 : (∑ i : Fin 4, ∑ j : Fin 4, ‖(1 : Matrix (Fin 4) (Fin 4) ℂ) i j‖ ^ 2) = 4 := by
            simp [Matrix.one_apply, Fin.sum_univ_four]
          rw [h4]; norm_num
        rw [hone]; ring
      rw [h1, frobNorm_smul_real, abs_of_nonneg hs_nn]
      exact add_le_add le_rfl (mul_le_mul_of_nonneg_left (hM u) hs_nn)
    hasLip := by
      obtain ⟨L, hL_nn, hL⟩ := Btilde.hasLip
      have hs_nn : 0 ≤ s := div_nonneg zero_le_one (by linarith [curvatureDefectCoeff_nonneg hN e])
      refine ⟨s * L, mul_nonneg hs_nn hL_nn, fun u v => ?_⟩
      have hsub : (cA • (1 : Matrix (Fin 4) (Fin 4) ℂ) + ((s : ℂ)) • Btilde.val u) -
          (cA • (1 : Matrix (Fin 4) (Fin 4) ℂ) + ((s : ℂ)) • Btilde.val v) =
          ((s : ℂ)) • (Btilde.val u - Btilde.val v) := by
        ext i j; simp; ring
      rw [hsub, frobNorm_smul_real, abs_of_nonneg hs_nn]
      calc s * frobNorm (Btilde.val u - Btilde.val v)
          ≤ s * (L * torusL1Dist u.1 v.1) := mul_le_mul_of_nonneg_left (hL u v) hs_nn
        _ = (s * L) * torusL1Dist u.1 v.1 := by ring }

private lemma ncL1FullLipNorm_sub_scalar {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) (c : ℂ) :
    ncL1FullLipNorm hN (fun x => A x - c • (1 : Matrix (Fin 4) (Fin 4) ℂ)) =
      ncL1FullLipNorm hN A := by
  unfold ncL1FullLipNorm
  congr 1
  · unfold matL1LipNorm matL1GridSlope
    congr 1; funext p
    split_ifs
    · rfl
    · have hsub : (A p.1 - c • (1 : Matrix (Fin 4) (Fin 4) ℂ)) -
          (A p.2 - c • (1 : Matrix (Fin 4) (Fin 4) ℂ)) = A p.1 - A p.2 := by abel
      rw [hsub]
  · unfold fullGammaLipNorm
    congr 1; funext p
    have hcomm : matComm (euclidGamma p.2) (A p.1 - c • (1 : Matrix (Fin 4) (Fin 4) ℂ)) =
        matComm (euclidGamma p.2) (A p.1) := by
      unfold matComm; simp [Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_smul, Matrix.smul_mul]
    rw [hcomm]

private lemma discCurvedCommNorm_sub_scalar {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D)
    (A : MatStageAlg N) (c : ℂ) :
    discCurvedCommNorm hN e (fun x => A x - c • (1 : Matrix (Fin 4) (Fin 4) ℂ)) =
      discCurvedCommNorm hN e A := by
  unfold discCurvedCommNorm
  congr 1; funext x
  have hcomm : matComm (curvedDiracAt e (embedPt N x)) (A x - c • (1 : Matrix (Fin 4) (Fin 4) ℂ)) =
      matComm (curvedDiracAt e (embedPt N x)) (A x) := by
    unfold matComm; simp [Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_smul, Matrix.smul_mul]
  rw [hcomm]

/-- **Exact Constant-1 Curved Lip-Norm Preservation for `curvedDampedLift`**:
    `contCurvedFullLipNorm e (curvedDampedLift hN e A) ≤ discCurvedFullLipNorm hN e A`. -/
theorem contCurvedFullLipNorm_curvedDampedLift_le {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D)
    (A : MatStageAlg N) :
    contCurvedFullLipNorm e (curvedDampedLift hN e A) ≤ discCurvedFullLipNorm hN e A := by
  let x0 : GridSite N := fun _ => ⟨0, hN⟩
  let cA : ℂ := Matrix.trace (A x0) / 4
  let Atilde : MatStageAlg N := fun x => A x - cA • (1 : Matrix (Fin 4) (Fin 4) ℂ)
  let η : ℝ := curvatureDefectCoeff N e
  have hη_nn : 0 ≤ η := curvatureDefectCoeff_nonneg hN e
  let s : ℝ := 1 / (1 + η)
  have hs_pos : 0 < s := div_pos one_pos (by linarith)
  have hs_le_one : s ≤ 1 := (div_le_one (by linarith)).mpr (by linarith)
  have hAtilde_nc : ncL1FullLipNorm hN Atilde = ncL1FullLipNorm hN A :=
    ncL1FullLipNorm_sub_scalar hN A cA
  have hAtilde_comm : discCurvedCommNorm hN e Atilde = discCurvedCommNorm hN e A :=
    discCurvedCommNorm_sub_scalar hN e A cA
  have hAtilde_base : matL1LipNorm hN Atilde ≤ ncL1FullLipNorm hN A := by
    rw [← hAtilde_nc]; exact le_max_left _ _
  have hAtilde_sup : matSupFrobNorm hN Atilde ≤ 3 * ncL1FullLipNorm hN A :=
    matStage_quantum_diameter_bound hN A
  refine max_le ?_ ?_
  · -- Flat part `contFullLipNorm (curvedDampedLift hN e A) ≤ discCurvedFullLipNorm hN e A`
    refine max_le ?_ ?_
    · refine (contBaseLipNorm_le_of_bound (curvedDampedLift hN e A)
        (discCurvedFullLipNorm_nonneg hN e A) fun u v => ?_)
      have hsub : (curvedDampedLift hN e A).val u - (curvedDampedLift hN e A).val v =
          ((s : ℂ)) • ((liftToCont hN Atilde).val u - (liftToCont hN Atilde).val v) := by
        unfold curvedDampedLift; dsimp only; ext i j; simp; ring
      rw [hsub, frobNorm_smul_real, abs_of_pos hs_pos]
      have hlip : frobNorm ((liftToCont hN Atilde).val u - (liftToCont hN Atilde).val v) ≤
          contBaseLipNorm (liftToCont hN Atilde) * torusL1Dist u.1 v.1 :=
        frobNorm_sub_le_contBaseLipNorm (liftToCont hN Atilde) u v
      have hbl : contBaseLipNorm (liftToCont hN Atilde) ≤ discCurvedFullLipNorm hN e A :=
        (le_max_left _ _).trans ((contFullLipNorm_liftToCont_le hN Atilde).trans
          (by rw [hAtilde_nc]; exact le_max_left _ _))
      have hd_nn := torusL1Dist_pt_nonneg u v
      calc s * frobNorm ((liftToCont hN Atilde).val u - (liftToCont hN Atilde).val v)
          ≤ 1 * (discCurvedFullLipNorm hN e A * torusL1Dist u.1 v.1) :=
            mul_le_mul hs_le_one (hlip.trans (mul_le_mul_of_nonneg_right hbl hd_nn))
              (frobNorm_nonneg _) zero_le_one
        _ = discCurvedFullLipNorm hN e A * torusL1Dist u.1 v.1 := one_mul _
    · refine contFullGammaLipNorm_le_of_bound (curvedDampedLift hN e A)
        (discCurvedFullLipNorm_nonneg hN e A) fun u μ => ?_
      have hcomm : matComm (euclidGamma μ) ((curvedDampedLift hN e A).val u) =
          ((s : ℂ)) • matComm (euclidGamma μ) ((liftToCont hN Atilde).val u) := by
        unfold curvedDampedLift matComm; dsimp only
        simp [Matrix.mul_add, Matrix.add_mul, Matrix.mul_smul, Matrix.smul_mul]
        abel
      rw [hcomm, frobNorm_smul_real, abs_of_pos hs_pos]
      have hg : frobNorm (matComm (euclidGamma μ) ((liftToCont hN Atilde).val u)) ≤
          discCurvedFullLipNorm hN e A :=
        (frobNorm_comm_le_contFullGammaLipNorm (liftToCont hN Atilde) u μ).trans
          ((le_max_right _ _).trans ((contFullLipNorm_liftToCont_le hN Atilde).trans
            (by rw [hAtilde_nc]; exact le_max_left _ _)))
      nlinarith [frobNorm_nonneg (matComm (euclidGamma μ) ((liftToCont hN Atilde).val u))]
  · -- Curved commutator part `contCurvedCommNorm e (curvedDampedLift hN e A) ≤ discCurvedFullLipNorm hN e A`
    refine contCurvedCommNorm_le_of_bound e (curvedDampedLift hN e A)
      (discCurvedFullLipNorm_nonneg hN e A) fun u => ?_
    have hcomm : matComm (curvedDiracAt e u) ((curvedDampedLift hN e A).val u) =
        ((s : ℂ)) • matComm (curvedDiracAt e u) ((liftToCont hN Atilde).val u) := by
      unfold curvedDampedLift matComm; dsimp only
      simp [Matrix.mul_add, Matrix.add_mul, Matrix.mul_smul, Matrix.smul_mul]
      abel
    rw [hcomm, frobNorm_smul_real, abs_of_pos hs_pos]
    have hdef := (frobNorm_curvedComm_le_contCurvedCommNorm e (liftToCont hN Atilde) u).trans
      (contCurvedCommNorm_liftToCont_defect_bound hN e Atilde)
    rw [hAtilde_comm] at hdef
    have hNr : (0 : ℝ) < (N : ℝ) := by exact_mod_cast hN
    have hL_ge_nc : ncL1FullLipNorm hN A ≤ discCurvedFullLipNorm hN e A := le_max_left _ _
    have hL_ge_cc : discCurvedCommNorm hN e A ≤ discCurvedFullLipNorm hN e A := le_max_right _ _
    have h1 : (32 * e.lip / (N : ℝ)) * matSupFrobNorm hN Atilde ≤
        (96 * e.lip / (N : ℝ)) * discCurvedFullLipNorm hN e A := by
      have hc_nn : 0 ≤ 32 * e.lip / (N : ℝ) :=
        div_nonneg (mul_nonneg (by norm_num) e.lip_nonneg) hNr.le
      have hmul := mul_le_mul_of_nonneg_left (hAtilde_sup.trans (by linarith)) hc_nn
      have hring : (32 * e.lip / (N : ℝ)) * (3 * discCurvedFullLipNorm hN e A) =
          (96 * e.lip / (N : ℝ)) * discCurvedFullLipNorm hN e A := by ring
      linarith
    have h2 : (32 * e.bound / (N : ℝ)) * matL1LipNorm hN Atilde ≤
        (32 * e.bound / (N : ℝ)) * discCurvedFullLipNorm hN e A :=
      mul_le_mul_of_nonneg_left (hAtilde_base.trans hL_ge_nc)
        (div_nonneg (mul_nonneg (by norm_num) e.bound_nonneg) hNr.le)
    have hbound : frobNorm (matComm (curvedDiracAt e u) ((liftToCont hN Atilde).val u)) ≤
        (1 + η) * discCurvedFullLipNorm hN e A := by
      have hring : discCurvedFullLipNorm hN e A +
          (96 * e.lip / (N : ℝ)) * discCurvedFullLipNorm hN e A +
          (32 * e.bound / (N : ℝ)) * discCurvedFullLipNorm hN e A =
          (1 + η) * discCurvedFullLipNorm hN e A := by
        dsimp only [η, curvatureDefectCoeff]; ring
      linarith
    have hprod := mul_le_mul_of_nonneg_left hbound hs_pos.le
    have hcancel : s * ((1 + η) * discCurvedFullLipNorm hN e A) = discCurvedFullLipNorm hN e A := by
      dsimp only [s]; field_simp [ne_of_gt (show (0 : ℝ) < 1 + η by linarith)]
    linarith

/-- **Cross-Stage Error Bound for `curvedDampedLift`**:
    `‖A x - (curvedDampedLift hN e A)(u)‖_F ≤ discCurvedFullLipNorm hN e A · (d_{ℓ¹}(ι_N x, u) + 3 η_N(e))`. -/
theorem frobNorm_sub_curvedDampedLift_le {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D)
    (A : MatStageAlg N) (x : GridSite N) (u : Torus4Pt) :
    frobNorm (A x - (curvedDampedLift hN e A).val u) ≤
      discCurvedFullLipNorm hN e A * (torusL1Dist (embedGrid N x) u.1 + 3 * curvatureDefectCoeff N e) := by
  let x0 : GridSite N := fun _ => ⟨0, hN⟩
  let cA : ℂ := Matrix.trace (A x0) / 4
  let Atilde : MatStageAlg N := fun y => A y - cA • (1 : Matrix (Fin 4) (Fin 4) ℂ)
  let η : ℝ := curvatureDefectCoeff N e
  have hη_nn : 0 ≤ η := curvatureDefectCoeff_nonneg hN e
  let s : ℝ := 1 / (1 + η)
  have h1s : 1 - s = η / (1 + η) := by
    dsimp only [s]; field_simp [ne_of_gt (show (0 : ℝ) < 1 + η by linarith)]; ring
  have h1s_nn : 0 ≤ 1 - s := by rw [h1s]; exact div_nonneg hη_nn (by linarith)
  have h1s_le : 1 - s ≤ η := by
    rw [h1s]
    exact (div_le_iff₀ (by linarith : (0 : ℝ) < 1 + η)).mpr (by nlinarith)
  have hsplit : A x - (curvedDampedLift hN e A).val u =
      (Atilde x - (liftToCont hN Atilde).val u) +
      (((1 - s : ℝ) : ℂ)) • (liftToCont hN Atilde).val u := by
    unfold curvedDampedLift; dsimp only [Atilde, s]
    ext i j; simp; ring
  rw [hsplit]
  have hAtilde_nc : ncL1FullLipNorm hN Atilde = ncL1FullLipNorm hN A :=
    ncL1FullLipNorm_sub_scalar hN A cA
  have h1 : frobNorm (Atilde x - (liftToCont hN Atilde).val u) ≤
      discCurvedFullLipNorm hN e A * torusL1Dist (embedGrid N x) u.1 := by
    change frobNorm (Atilde x - interp4D hN Atilde u.1) ≤ _
    rw [← interp4D_embedGrid hN Atilde x]
    have hlip := interp4D_lip hN Atilde (embedGrid_bounds N x) u.2
    have hbase : matL1LipNorm hN Atilde ≤ discCurvedFullLipNorm hN e A :=
      (le_max_left _ _).trans (by rw [hAtilde_nc]; exact le_max_left _ _)
    have hd_nn := torusL1Dist_nonneg (embedGrid_bounds_le N x) (torus4Pt_bounds_le u)
    exact hlip.trans (mul_le_mul_of_nonneg_right hbase hd_nn)
  have h2 : frobNorm ((((1 - s : ℝ) : ℂ)) • (liftToCont hN Atilde).val u) ≤
      discCurvedFullLipNorm hN e A * (3 * η) := by
    rw [frobNorm_smul_real, abs_of_nonneg h1s_nn]
    have hBt_le : frobNorm ((liftToCont hN Atilde).val u) ≤ matSupFrobNorm hN Atilde := by
      have hzero : interp4D hN (fun _ => (0 : Matrix (Fin 4) (Fin 4) ℂ)) u.1 = 0 := by
        have h1z : ∀ (v : ℝ), interp1D hN (fun _ => (0 : Matrix (Fin 4) (Fin 4) ℂ)) v = 0 := by
          intro v; unfold interp1D; simp
        unfold interp4D; simp only [h1z]
      change frobNorm (interp4D hN Atilde u.1) ≤ _
      have hsubz : interp4D hN Atilde u.1 = interp4D hN Atilde u.1 -
          interp4D hN (fun _ => (0 : Matrix (Fin 4) (Fin 4) ℂ)) u.1 := by rw [hzero, sub_zero]
      rw [hsubz]
      unfold interp4D
      exact interp1D_sub_le hN _ _ (u.2 0).1 fun k0 =>
        interp1D_sub_le hN _ _ (u.2 1).1 fun k1 =>
          interp1D_sub_le hN _ _ (u.2 2).1 fun k2 =>
            interp1D_sub_le hN _ _ (u.2 3).1 fun k3 => by
              simpa only [sub_zero] using frobNorm_le_matSupFrobNorm hN Atilde
                (fun r => match r with | 0 => k0 | 1 => k1 | 2 => k2 | 3 => k3)
    have hdiam : matSupFrobNorm hN Atilde ≤ 3 * discCurvedFullLipNorm hN e A :=
      (matStage_quantum_diameter_bound hN A).trans (by
        have := le_max_left (ncL1FullLipNorm hN A) (discCurvedCommNorm hN e A)
        linarith)
    have hprod := mul_le_mul h1s_le (hBt_le.trans hdiam) (frobNorm_nonneg _) hη_nn
    linarith
  exact (frobNorm_add_le _ _).trans (by linarith)

/-! ## Part 4: Curved Stage-to-Continuum Leibniz Tunnels & Two-Sided Convergence -/

/-- **Admissible Curved Stage-to-Continuum Noncommutative Leibniz Tunnel** between
    `(C(X_N) ⊗ M_4(ℂ), L_{e,N}^{curved})` and `(C_Lip(T⁴) ⊗ M_4(ℂ), L_{e,∞}^{curved})`. -/
structure AdmissibleCurvedStageToContTunnel {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D) where
  lipD : MatStageAlg N → ContMatAlg → ℝ
  lipD_nonneg : ∀ A B, 0 ≤ lipD A B
  lipD_leibniz : ∀ A1 B1 A2 B2,
    lipD (matMul A1 A2) (contMul B1 B2) ≤
      max (matSupFrobNorm hN A1) (contSupFrobNorm B1) * lipD A2 B2 +
      lipD A1 B1 * max (matSupFrobNorm hN A2) (contSupFrobNorm B2)
  quotient_left_ge : ∀ A B, discCurvedFullLipNorm hN e A ≤ lipD A B
  quotient_right_ge : ∀ A B, contCurvedFullLipNorm e B ≤ lipD A B
  quotient_left_lift : ∀ A : MatStageAlg N, ∃ B : ContMatAlg, lipD A B = discCurvedFullLipNorm hN e A
  quotient_right_lift : ∀ B : ContMatAlg, ∃ A : MatStageAlg N, lipD A B = contCurvedFullLipNorm e B
  extent : ℝ
  extent_nonneg : 0 ≤ extent
  reach_left : ∀ ρ : StageContTunnelState N, ∃ μ : ScalarState N,
    ∀ A B, lipD A B ≤ 1 →
      |stageContTunnelPair ρ A B - stageContTunnelPair (scPullbackLeft μ) A B| ≤ extent
  reach_right : ∀ ρ : StageContTunnelState N, ∃ ν : ContState,
    ∀ A B, lipD A B ≤ 1 →
      |stageContTunnelPair ρ A B - stageContTunnelPair (scPullbackRight ν) A B| ≤ extent

def curvedSharpLip {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D) (δ : ℝ)
    (A : MatStageAlg N) (B : ContMatAlg) : ℝ :=
  max (max (discCurvedFullLipNorm hN e A) (contCurvedFullLipNorm e B)) (scCrossNorm δ A B)

/-- **Constructive Curved Stage-to-Continuum Noncommutative Leibniz Tunnel** with extent
    `(1 + 144 e.lip + 48 e.bound) / N + ε / 2`. -/
def constructCurvedStageToContTunnel {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D)
    (ε : ℝ) (hε : 0 < ε) : AdmissibleCurvedStageToContTunnel hN e :=
  let δ : ℝ := 3 * curvatureDefectCoeff N e + ε
  have hδ : 0 < δ := add_pos_of_nonneg_of_pos
    (mul_nonneg (by norm_num) (curvatureDefectCoeff_nonneg hN e)) hε
  { lipD := curvedSharpLip hN e δ
    lipD_nonneg := fun A B =>
      (discCurvedFullLipNorm_nonneg hN e A).trans ((le_max_left _ _).trans (le_max_left _ _))
    lipD_leibniz := fun A1 B1 A2 B2 => by
      let M1 := max (matSupFrobNorm hN A1) (contSupFrobNorm B1)
      let M2 := max (matSupFrobNorm hN A2) (contSupFrobNorm B2)
      have hM1_nn : 0 ≤ M1 := (matSupFrobNorm_nonneg hN A1).trans (le_max_left _ _)
      have hL1_nn : 0 ≤ curvedSharpLip hN e δ A1 B1 :=
        (discCurvedFullLipNorm_nonneg hN e A1).trans ((le_max_left _ _).trans (le_max_left _ _))
      have hL2_nn : 0 ≤ curvedSharpLip hN e δ A2 B2 :=
        (discCurvedFullLipNorm_nonneg hN e A2).trans ((le_max_left _ _).trans (le_max_left _ _))
      unfold curvedSharpLip
      refine max_le (max_le ?_ ?_) ?_
      · exact (discCurvedFullLipNorm_leibniz hN e A1 A2).trans
          (add_le_add
            (mul_le_mul (le_max_left _ _) ((le_max_left _ _).trans (le_max_left _ _))
              (discCurvedFullLipNorm_nonneg hN e A2) hM1_nn)
            (mul_le_mul ((le_max_left _ _).trans (le_max_left _ _)) (le_max_left _ _)
              (matSupFrobNorm_nonneg hN A2) hL1_nn))
      · exact (contCurvedFullLipNorm_leibniz e B1 B2).trans
          (add_le_add
            (mul_le_mul (le_max_right _ _) ((le_max_right _ _).trans (le_max_left _ _))
              (contCurvedFullLipNorm_nonneg e B2) hM1_nn)
            (mul_le_mul ((le_max_right _ _).trans (le_max_left _ _)) (le_max_right _ _)
              (contSupFrobNorm_nonneg B2) hL1_nn))
      · refine csInf_le ⟨0, by rintro c ⟨hc, _⟩; exact hc⟩
          ⟨add_nonneg (mul_nonneg hM1_nn hL2_nn) (mul_nonneg hL1_nn
            ((matSupFrobNorm_nonneg hN A2).trans (le_max_left _ _))), fun x u => ?_⟩
        unfold matMul contMul
        change frobNorm (A1 x * A2 x - B1.val u * B2.val u) ≤ _
        have hsplit : A1 x * A2 x - B1.val u * B2.val u =
            A1 x * (A2 x - B2.val u) + (A1 x - B1.val u) * B2.val u := by noncomm_ring
        rw [hsplit]
        have hden_nn : 0 ≤ torusL1Dist (embedGrid N x) u.1 + δ :=
          add_nonneg (torusL1Dist_nonneg (embedGrid_bounds_le N x) (torus4Pt_bounds_le u)) hδ.le
        have hc1 : frobNorm (A1 x - B1.val u) ≤
            curvedSharpLip hN e δ A1 B1 * (torusL1Dist (embedGrid N x) u.1 + δ) :=
          (frobNorm_sub_le_scCrossNorm hN hδ A1 B1 x u).trans
            (mul_le_mul_of_nonneg_right (le_max_right _ _) hden_nn)
        have hc2 : frobNorm (A2 x - B2.val u) ≤
            curvedSharpLip hN e δ A2 B2 * (torusL1Dist (embedGrid N x) u.1 + δ) :=
          (frobNorm_sub_le_scCrossNorm hN hδ A2 B2 x u).trans
            (mul_le_mul_of_nonneg_right (le_max_right _ _) hden_nn)
        have h1 : frobNorm (A1 x * (A2 x - B2.val u)) ≤
            M1 * (curvedSharpLip hN e δ A2 B2 * (torusL1Dist (embedGrid N x) u.1 + δ)) :=
          (frobNorm_mul_le _ _).trans
            (mul_le_mul ((frobNorm_le_matSupFrobNorm hN A1 x).trans (le_max_left _ _)) hc2
              (frobNorm_nonneg _) hM1_nn)
        have h2 : frobNorm ((A1 x - B1.val u) * B2.val u) ≤
            (curvedSharpLip hN e δ A1 B1 * (torusL1Dist (embedGrid N x) u.1 + δ)) * M2 :=
          (frobNorm_mul_le _ _).trans
            (mul_le_mul hc1 ((frobNorm_le_contSupFrobNorm B2 u).trans (le_max_right _ _))
              (frobNorm_nonneg _) (mul_nonneg hL1_nn hden_nn))
        exact (frobNorm_add_le _ _).trans (by linarith)
    quotient_left_ge := fun A B => (le_max_left _ _).trans (le_max_left _ _)
    quotient_right_ge := fun A B => (le_max_right _ _).trans (le_max_left _ _)
    quotient_left_lift := fun A => by
      refine ⟨curvedDampedLift hN e A,
        le_antisymm ?_ ((le_max_left _ _).trans (le_max_left _ _))⟩
      unfold curvedSharpLip
      refine max_le (max_le le_rfl (contCurvedFullLipNorm_curvedDampedLift_le hN e A)) ?_
      refine csInf_le ⟨0, by rintro c ⟨hc, _⟩; exact hc⟩
        ⟨discCurvedFullLipNorm_nonneg hN e A, fun x u => ?_⟩
      have hcr := frobNorm_sub_curvedDampedLift_le hN e A x u
      have hL_nn := discCurvedFullLipNorm_nonneg hN e A
      dsimp only [δ]
      nlinarith
    quotient_right_lift := fun B => by
      refine ⟨restrictMat B, le_antisymm ?_ ((le_max_right _ _).trans (le_max_left _ _))⟩
      unfold curvedSharpLip
      refine max_le (max_le (discCurvedFullLipNorm_restrictMat_le hN e B) le_rfl) ?_
      refine csInf_le ⟨0, by rintro c ⟨hc, _⟩; exact hc⟩
        ⟨contCurvedFullLipNorm_nonneg e B, fun x u => ?_⟩
      have hlip := frobNorm_sub_le_contBaseLipNorm B (embedPt N x) u
      have hbase : contBaseLipNorm B ≤ contCurvedFullLipNorm e B :=
        (le_max_left _ _).trans (le_max_left _ _)
      have hd_nn := torusL1Dist_nonneg (embedGrid_bounds_le N x) (torus4Pt_bounds_le u)
      nlinarith [contBaseLipNorm_nonneg B, contCurvedFullLipNorm_nonneg e B]
    extent := (1 + 144 * e.lip + 48 * e.bound) / (N : ℝ) + ε / 2
    extent_nonneg := by
      have hNr : (0 : ℝ) < (N : ℝ) := by exact_mod_cast hN
      have hnum : 0 ≤ 1 + 144 * e.lip + 48 * e.bound := by
        linarith [e.lip_nonneg, e.bound_nonneg]
      positivity
    reach_left := fun ρ => by
      choose p hp using fun u : Torus4Pt => exists_gridSite_close_l1 N hN u.1 u.2
      let μ : ScalarState N :=
        { w := fun x => ρ.w1 x + ∑ u ∈ ρ.supp2, if p u = x then ρ.w2 u else 0
          w_nonneg := fun x => add_nonneg (ρ.w1_nonneg x)
            (Finset.sum_nonneg fun u hu => by split_ifs; exacts [ρ.w2_nonneg u hu, le_rfl])
          sum_w := by rw [Finset.sum_add_distrib, Finset.sum_comm]; simp [ρ.sum_eq_one] }
      refine ⟨μ, fun A B hAB => ?_⟩
      have hdiff : stageContTunnelPair ρ A B - stageContTunnelPair (scPullbackLeft μ) A B =
          ∑ u ∈ ρ.supp2, ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (B.val u - A (p u))).re) := by
        unfold stageContTunnelPair scPullbackLeft
        simp only [μ, Finset.sum_empty, add_zero, add_mul, Finset.sum_add_distrib]
        have hswap : ∑ x : GridSite N, (∑ u ∈ ρ.supp2, if p u = x then ρ.w2 u else 0) *
              ((1 / 4 : ℝ) * (Matrix.trace (A x)).re) =
            ∑ u ∈ ρ.supp2, ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (A (p u))).re) := by
          simp_rw [Finset.sum_mul, ite_mul, zero_mul]; rw [Finset.sum_comm]; simp
        rw [hswap]
        have : (∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re)) +
            (∑ u ∈ ρ.supp2, ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (B.val u)).re)) -
            ((∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re)) +
            ∑ u ∈ ρ.supp2, ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (A (p u))).re)) =
            ∑ u ∈ ρ.supp2, (ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (B.val u)).re) -
              ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (A (p u))).re)) := by
          rw [Finset.sum_sub_distrib]; ring
        rw [this]
        refine Finset.sum_congr rfl fun u _ => ?_
        rw [Matrix.trace_sub, Complex.sub_re]; ring
      rw [hdiff]
      refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
      have hw2_sum : ∑ u ∈ ρ.supp2, ρ.w2 u ≤ 1 := by
        have hw1_nn : 0 ≤ ∑ x : GridSite N, ρ.w1 x := Finset.sum_nonneg fun x _ => ρ.w1_nonneg x
        linarith [ρ.sum_eq_one]
      have hNr : (0 : ℝ) < (N : ℝ) := by exact_mod_cast hN
      have hext_eq : (1 / 2 : ℝ) * (2 / (N : ℝ) + δ) =
          (1 + 144 * e.lip + 48 * e.bound) / (N : ℝ) + ε / 2 := by
        dsimp only [δ, curvatureDefectCoeff]; ring
      have hext_nn : 0 ≤ (1 + 144 * e.lip + 48 * e.bound) / (N : ℝ) + ε / 2 := by
        have hnum : 0 ≤ 1 + 144 * e.lip + 48 * e.bound := by linarith [e.lip_nonneg, e.bound_nonneg]
        positivity
      calc ∑ u ∈ ρ.supp2, |ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (B.val u - A (p u))).re)|
          ≤ ∑ u ∈ ρ.supp2, ρ.w2 u * ((1 + 144 * e.lip + 48 * e.bound) / (N : ℝ) + ε / 2) := by
            refine Finset.sum_le_sum fun u hu => ?_
            rw [abs_mul, abs_of_nonneg (ρ.w2_nonneg u hu)]
            have hcs : scCrossNorm δ A B ≤ 1 := (le_max_right _ _).trans hAB
            have hfrob : frobNorm (B.val u - A (p u)) ≤ 2 / (N : ℝ) + δ := by
              have hsym : frobNorm (B.val u - A (p u)) = frobNorm (A (p u) - B.val u) := by
                unfold frobNorm; congr 1
                refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
                simp [norm_sub_rev]
              rw [hsym]
              have h1 := frobNorm_sub_le_scCrossNorm hN hδ A B (p u) u
              have h2 := hp u
              rw [torusL1Dist_symm] at h2
              have hden_nn : 0 ≤ torusL1Dist (embedGrid N (p u)) u.1 + δ :=
                add_nonneg (torusL1Dist_nonneg (embedGrid_bounds_le N (p u)) (torus4Pt_bounds_le u))
                  hδ.le
              nlinarith
            have htr := (abs_quarter_re_trace_le_half_frobNorm (B.val u - A (p u))).trans
              (by linarith)
            exact mul_le_mul_of_nonneg_left htr (ρ.w2_nonneg u hu)
        _ = (∑ u ∈ ρ.supp2, ρ.w2 u) * ((1 + 144 * e.lip + 48 * e.bound) / (N : ℝ) + ε / 2) := by
            rw [← Finset.sum_mul]
        _ ≤ 1 * ((1 + 144 * e.lip + 48 * e.bound) / (N : ℝ) + ε / 2) :=
            mul_le_mul_of_nonneg_right hw2_sum hext_nn
        _ = (1 + 144 * e.lip + 48 * e.bound) / (N : ℝ) + ε / 2 := one_mul _
    reach_right := fun ρ => by
      let S_grid : Finset Torus4Pt := Finset.univ.image (embedPt N)
      let suppν : Finset Torus4Pt := ρ.supp2 ∪ S_grid
      let wν : Torus4Pt → ℝ := fun u =>
        (if u ∈ ρ.supp2 then ρ.w2 u else 0) +
        ∑ x : GridSite N, if embedPt N x = u then ρ.w1 x else 0
      have hwν_nn : ∀ u ∈ suppν, 0 ≤ wν u := fun u _ =>
        add_nonneg (by split_ifs with h; exacts [ρ.w2_nonneg u h, le_rfl])
          (Finset.sum_nonneg fun x _ => by split_ifs; exacts [ρ.w1_nonneg x, le_rfl])
      have hwν_sum : ∑ u ∈ suppν, wν u = 1 := by
        dsimp only [wν]
        rw [Finset.sum_add_distrib]
        have h1 : ∑ u ∈ suppν, (if u ∈ ρ.supp2 then ρ.w2 u else 0) = ∑ u ∈ ρ.supp2, ρ.w2 u := by
          rw [← Finset.sum_filter]; congr 1; ext u; simp [suppν]
        have h2 : ∑ u ∈ suppν, ∑ x : GridSite N, (if embedPt N x = u then ρ.w1 x else 0) =
            ∑ x : GridSite N, ρ.w1 x := by
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun x _ => ?_
          have hmem : embedPt N x ∈ suppν :=
            Finset.mem_union_right _ (Finset.mem_image.mpr ⟨x, Finset.mem_univ x, rfl⟩)
          simp [hmem]
        rw [h1, h2, add_comm]; exact ρ.sum_eq_one
      let ν : ContState := ⟨suppν, wν, hwν_nn, hwν_sum⟩
      refine ⟨ν, fun A B hAB => ?_⟩
      have hdiff : stageContTunnelPair ρ A B - stageContTunnelPair (scPullbackRight ν) A B =
          ∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x - B.val (embedPt N x))).re) := by
        unfold stageContTunnelPair scPullbackRight
        simp only [ν, zero_mul, Finset.sum_const_zero, zero_add]
        have hsplitν : ∑ u ∈ suppν, wν u * ((1 / 4 : ℝ) * (Matrix.trace (B.val u)).re) =
            (∑ u ∈ ρ.supp2, ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (B.val u)).re)) +
            (∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (B.val (embedPt N x))).re)) := by
          dsimp only [wν]
          simp_rw [add_mul, Finset.sum_add_distrib]
          congr 1
          · simp_rw [ite_mul, zero_mul]; rw [← Finset.sum_filter]; congr 1; ext u; simp [suppν]
          · simp_rw [Finset.sum_mul, ite_mul, zero_mul]
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun x _ => ?_
            have hmem : embedPt N x ∈ suppν :=
              Finset.mem_union_right _ (Finset.mem_image.mpr ⟨x, Finset.mem_univ x, rfl⟩)
            simp [hmem]
        rw [hsplitν]
        have : (∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re)) +
            (∑ u ∈ ρ.supp2, ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (B.val u)).re)) -
            ((∑ u ∈ ρ.supp2, ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (B.val u)).re)) +
            ∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (B.val (embedPt N x))).re)) =
            ∑ x : GridSite N, (ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re) -
              ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (B.val (embedPt N x))).re)) := by
          rw [Finset.sum_sub_distrib]; ring
        rw [this]
        refine Finset.sum_congr rfl fun x _ => ?_
        rw [Matrix.trace_sub, Complex.sub_re]; ring
      rw [hdiff]
      refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
      have hw1_sum : ∑ x : GridSite N, ρ.w1 x ≤ 1 := by
        have hw2_nn : 0 ≤ ∑ u ∈ ρ.supp2, ρ.w2 u := Finset.sum_nonneg fun u hu => ρ.w2_nonneg u hu
        linarith [ρ.sum_eq_one]
      have hNr : (0 : ℝ) < (N : ℝ) := by exact_mod_cast hN
      have hhalf_le : (1 / 2 : ℝ) * δ ≤ (1 + 144 * e.lip + 48 * e.bound) / (N : ℝ) + ε / 2 := by
        dsimp only [δ, curvatureDefectCoeff]
        have h1N : (0 : ℝ) ≤ 1 / (N : ℝ) := by positivity
        have hring : (1 + 144 * e.lip + 48 * e.bound) / (N : ℝ) + ε / 2 -
            (1 / 2 : ℝ) * (3 * ((96 * e.lip + 32 * e.bound) / (N : ℝ)) + ε) = 1 / (N : ℝ) := by ring
        linarith
      calc ∑ x : GridSite N, |ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x - B.val (embedPt N x))).re)|
          ≤ ∑ x : GridSite N, ρ.w1 x * ((1 / 2 : ℝ) * δ) := by
            refine Finset.sum_le_sum fun x _ => ?_
            rw [abs_mul, abs_of_nonneg (ρ.w1_nonneg x)]
            have hcs : scCrossNorm δ A B ≤ 1 := (le_max_right _ _).trans hAB
            have hfrob : frobNorm (A x - B.val (embedPt N x)) ≤ δ := by
              have h1 := frobNorm_sub_le_scCrossNorm hN hδ A B x (embedPt N x)
              have h0 : torusL1Dist (embedGrid N x) (embedPt N x).1 = 0 := torusL1Dist_self _
              rw [h0, zero_add] at h1
              nlinarith
            have htr := (abs_quarter_re_trace_le_half_frobNorm (A x - B.val (embedPt N x))).trans
              (by linarith)
            exact mul_le_mul_of_nonneg_left htr (ρ.w1_nonneg x)
        _ = (∑ x : GridSite N, ρ.w1 x) * ((1 / 2 : ℝ) * δ) := by rw [← Finset.sum_mul]
        _ ≤ 1 * ((1 / 2 : ℝ) * δ) := mul_le_mul_of_nonneg_right hw1_sum (by positivity)
        _ ≤ (1 + 144 * e.lip + 48 * e.bound) / (N : ℝ) + ε / 2 := by rw [one_mul]; exact hhalf_le }

/-- **Curved 4D Spin-Dirac Stage-to-Continuum Quantum Propinquity** `Λ^{NC}_{D_e}(N, ∞)`. -/
def curvedStageToContPropinquity {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D) : ℝ :=
  sInf { r : ℝ | ∃ τ : AdmissibleCurvedStageToContTunnel hN e, r = τ.extent }

theorem curvedStageToContPropinquity_nonneg {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D) :
    0 ≤ curvedStageToContPropinquity hN e :=
  Real.sInf_nonneg (by rintro r ⟨τ, rfl⟩; exact τ.extent_nonneg)

theorem curvedStageToContPropinquity_le_of_tunnel {N : ℕ} {hN : 0 < N} {e : CurvedCoframe4D}
    (τ : AdmissibleCurvedStageToContTunnel hN e) :
    curvedStageToContPropinquity hN e ≤ τ.extent :=
  csInf_le ⟨0, by rintro r ⟨σ, rfl⟩; exact σ.extent_nonneg⟩ ⟨τ, rfl⟩

/-- **Sharp Curved Continuum Upper Bound**:
    `Λ^{NC}_{D_e}(N, ∞) ≤ (1 + 144 e.lip + 48 e.bound) / N` for every `N > 0` and curved coframe `e`! -/
theorem curvedStageToContPropinquity_le {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D) :
    curvedStageToContPropinquity hN e ≤ (1 + 144 * e.lip + 48 * e.bound) / (N : ℝ) := by
  by_contra! h
  let ε := curvedStageToContPropinquity hN e - (1 + 144 * e.lip + 48 * e.bound) / (N : ℝ)
  have hε : 0 < ε := sub_pos.mpr h
  have hle := curvedStageToContPropinquity_le_of_tunnel
    (constructCurvedStageToContTunnel hN e ε hε)
  change curvedStageToContPropinquity hN e ≤
    (1 + 144 * e.lip + 48 * e.bound) / (N : ℝ) + ε / 2 at hle
  dsimp only [ε] at hle
  linarith

/-- **Curved 4D Spin-Dirac Continuum Convergence Theorem**:
    For every bounded Lipschitz curved coframe `e` on `T⁴` and every `ε > 0`, there is `N₀ > 0`
    such that for all `N ≥ N₀`, `Λ^{NC}_{D_e}(N, ∞) < ε`. -/
theorem curvedStageToContPropinquity_tendsto_zero (e : CurvedCoframe4D) :
    ∀ ε > 0, ∃ N₀ : ℕ, 0 < N₀ ∧ ∀ (N : ℕ) (hN : 0 < N), N₀ ≤ N →
      curvedStageToContPropinquity hN e < ε := by
  intro ε hε
  let C : ℝ := 1 + 144 * e.lip + 48 * e.bound
  have hC : 0 < C := by dsimp only [C]; linarith [e.lip_nonneg, e.bound_nonneg]
  obtain ⟨K, hK⟩ := exists_nat_gt (C / ε)
  refine ⟨max K 1, by omega, fun N hN hge => ?_⟩
  have hle := curvedStageToContPropinquity_le hN e
  have hNpos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
  have hNK : (K : ℝ) ≤ (N : ℝ) := Nat.cast_le.mpr (le_trans (le_max_left K 1) hge)
  have h1 : C / (N : ℝ) < ε := by
    rw [div_lt_iff₀ hNpos]
    have hK' : C / ε < (N : ℝ) := lt_of_lt_of_le hK hNK
    have := (div_lt_iff₀ hε).mp hK'
    linarith
  exact lt_of_le_of_lt hle h1

/-- **Strict Non-Degeneracy Lower Bound in Curved Spin-Dirac Geometry**:
    For every finite `N > 0` and every curved coframe `e`,
      `1 / (4 * (N + 1)) ≤ Λ^{NC}_{D_e}(N, ∞)`! -/
theorem curvedStageToContPropinquity_lower_bound {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D) :
    1 / (4 * ((N + 1 : ℕ) : ℝ)) ≤ curvedStageToContPropinquity hN e := by
  let T := constructCurvedStageToContTunnel hN e 1 one_pos
  refine le_csInf ⟨T.extent, T, rfl⟩ ?_
  rintro r ⟨τ, rfl⟩
  have hN1 : 0 < N + 1 := Nat.succ_pos N
  choose v hv using fun x : GridSite (N + 1) =>
    τ.reach_left (scPullbackRight (contPointMass (embedPt (N + 1) x)))
  have h2 : 1 / (2 * ((N + 1 : ℕ) : ℝ)) ≤ 2 * τ.extent := by
    refine fixed_readout_error hN1 (Nat.lt_succ_self N) v (2 * τ.extent) fun f hf => ?_
    let B : ContMatAlg := liftToCont hN1 (scalarMat f)
    have hB_comm : contCurvedCommNorm e B = 0 := by
      apply le_antisymm _ (contCurvedCommNorm_nonneg e B)
      refine contCurvedCommNorm_le_of_bound e B le_rfl fun u => ?_
      have hsc : ∀ x : GridSite (N + 1),
          frobNorm (matComm (curvedDiracAt e u) (scalarMat f x)) ≤ 0 := by
        intro x
        rw [scalarMat, matComm_curvedDiracAt_scalar, frobNorm_zero]
      exact interp4D_comm_le hN1 (curvedDiracAt e u) (scalarMat f) (fun r => (u.2 r).1) hsc
    have hB_lip : contCurvedFullLipNorm e B ≤ 1 := by
      unfold contCurvedFullLipNorm
      rw [hB_comm]
      exact max_le ((contFullLipNorm_liftToCont_le hN1 (scalarMat f)).trans
        ((ncL1FullLipNorm_scalarMat_le hN1 f).trans hf)) zero_le_one
    obtain ⟨A, hA_lip⟩ := τ.quotient_right_lift B
    let g : StageAlg N := fun y => (1 / 2 : ℝ) * (Matrix.trace (A y)).re
    refine ⟨g, fun x => ?_⟩
    have hx := hv x A B (hA_lip.trans_le hB_lip)
    have h1 : stageContTunnelPair (scPullbackRight (contPointMass (embedPt (N + 1) x))) A B =
        (1 / 2 : ℝ) * f x := by
      unfold stageContTunnelPair scPullbackRight contPointMass
      simp only [zero_mul, Finset.sum_const_zero, zero_add, Finset.sum_singleton, ↓reduceIte,
        one_mul]
      change (1 / 4 : ℝ) * (Matrix.trace (interp4D hN1 (scalarMat f) (embedGrid (N + 1) x))).re = _
      rw [interp4D_embedGrid]
      have htr : (Matrix.trace (scalarMat f x)).re = 2 * f x := by
        unfold scalarMat; simp [Matrix.trace, Matrix.diag, Fin.sum_univ_four]; ring
      rw [htr]; ring
    have h2_eq : stageContTunnelPair (scPullbackLeft (v x)) A B = (1 / 2 : ℝ) * statePair (v x) g := by
      unfold stageContTunnelPair scPullbackLeft statePair g
      simp only [Finset.sum_empty, add_zero]
      rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun y _ => by ring
    rw [h1, h2_eq] at hx
    have hhalf : |(1 / 2 : ℝ) * f x - (1 / 2 : ℝ) * statePair (v x) g| =
        (1 / 2 : ℝ) * |f x - statePair (v x) g| := by
      rw [← mul_sub, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
    rw [hhalf] at hx
    linarith
  have hN1_pos : (0 : ℝ) < ((N + 1 : ℕ) : ℝ) := by exact_mod_cast hN1
  have hdiv : 1 / (4 * ((N + 1 : ℕ) : ℝ)) = (1 / (2 * ((N + 1 : ℕ) : ℝ))) / 2 := by
    field_simp; ring
  linarith

/-- **Two-Sided Curved 4D Spin-Dirac Continuum Propinquity Theorem**:
    For every `N > 0` and every bounded Lipschitz curved coframe `e` on `T⁴`:
      `1 / (4 * (N + 1)) ≤ Λ^{NC}_{D_e}(N, ∞) ≤ (1 + 144 e.lip + 48 e.bound) / N`. -/
theorem curvedStageToContPropinquity_two_sided {N : ℕ} (hN : 0 < N) (e : CurvedCoframe4D) :
    1 / (4 * ((N + 1 : ℕ) : ℝ)) ≤ curvedStageToContPropinquity hN e ∧
      curvedStageToContPropinquity hN e ≤ (1 + 144 * e.lip + 48 * e.bound) / (N : ℝ) :=
  ⟨curvedStageToContPropinquity_lower_bound hN e, curvedStageToContPropinquity_le hN e⟩

end

end D0.Geometry.CurvedDiracContinuumPropinquity
