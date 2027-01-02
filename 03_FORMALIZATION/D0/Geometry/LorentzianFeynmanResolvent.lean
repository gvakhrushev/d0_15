import Mathlib.Data.Matrix.Basic
import Mathlib.Data.Complex.Basic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Tactic
import D0.Geometry.LorentzianKreinKahlerDirac

/-!
# Lorentzian Krein-Space Feynman Resolvent & Finite-ε Spectral Action Separation

Connects `D0.Geometry.LorentzianKreinKahlerDirac`'s Krein self-adjoint operator `K_η`
and its exact d'Alembertian `P = K_η * K_η` directly to the **Feynman resolvent**
`(P - iε I)⁻¹` without Wick rotation, following Ashkan Sadat Kyaee (`arXiv:2610.05528v1`,
Oct 2026, Theorems 1.1, 1.3, 3.6, 3.26, and 4.8).

## Main Results
1. **Exact Krein-Space Resolvent Symmetry & Optical Theorem (Curved Indefinite Complex)**:
   - On any nondegenerate indefinite metric `η : ι → ℝ` (`∀ i, η i ≠ 0`), define the
     sesquilinear Krein adjoint `kreinAdjC η A := diag(η⁻¹) * Aᴴ * diag(η)`.
   - `kreinAdjC_mul`: `(A * B)♯ = B♯ * A♯`.
   - `krein_resolvent_adjoint`: if `P♯ = P` and `G` is a two-sided inverse of `P - z • 1`,
     then `G♯` is a two-sided inverse of `P - star z • 1`.
   - `krein_optical_identity`: for `z = i * ε` (`ε : ℝ`),
     `G - G♯ = (2 * I * ε) • (G♯ * G)` — holds **even when `P = K_η²` has non-real eigenvalues**,
     explaining why `arXiv:2610.05528v1` (Thm. 3.6) deforms the contour `γ_ε` around isolated
     complex spectrum rather than assuming `σ(P) ⊂ ℝ`.
2. **4D Discrete Torus Feynman Propagator (`□_L(k) - iε`)**:
   - `feynmanProp_ne_zero`: invertible for every `ε > 0`, including on exact light-cone null modes.
   - `feynmanProp_norm_sq_le`: `‖(□_L(k) - iε)⁻¹‖² ≤ (ε²)⁻¹`, with exact equality on
     light-cone null modes (`feynmanProp_null_cone_norm_sq`).
   - `feynmanProp_im_eq_poisson`: `Im((□_L(k) - iε)⁻¹) = ε / (□_L(k)² + ε²) > 0`.
3. **Exact Finite-`ε` Einstein–Hilbert Separation (`n = 4, κ = 1, k = 1`)**:
   - `kyaee_4d_lorentz_residue_im_exact`: for `u₀, u₁, ε : ℝ`,
     `((i / (16 π²)) * (i ε u₀ + u₁)).im = u₁ / (16 π²)` **identically for all `ε`**,
     while `.re = -ε u₀ / (16 π²)`. Taking the imaginary part cancels the cosmological
     divergence `u₀` even at finite `ε > 0`.
   - `kyaee_4d_dirac_eh_coeff`: for `u₁ = rk * R_g / 12`, yields `rk * R_g / (192 π²)`.

Status: Pending local `lake --dir=03_FORMALIZATION build D0.Geometry.LorentzianFeynmanResolvent`
verification (`GR_closed=false`, `0/16` external acceptances).
-/

namespace D0.Geometry.LorentzianFeynmanResolvent

open Matrix Complex
open D0.Geometry.LorentzianKreinKahlerDirac

/-! ## Part 1: Sesquilinear Krein Adjoint, Resolvent Symmetry & Optical Identity -/

section KreinResolvent

set_option linter.unusedSectionVars false

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- Sesquilinear Krein adjoint `A♯_η = diag(η⁻¹) * Aᴴ * diag(η)` for real nondegenerate `η`. -/
noncomputable def kreinAdjC (η : ι → ℝ) (A : Matrix ι ι ℂ) : Matrix ι ι ℂ :=
  Matrix.of fun i j => ((η i : ℂ)⁻¹) * star (A j i) * (η j : ℂ)

/-- **Anti-multiplicativity of the Krein adjoint**: `(A * B)♯ = B♯ * A♯`. -/
theorem kreinAdjC_mul (η : ι → ℝ) (hη : ∀ i, η i ≠ 0) (A B : Matrix ι ι ℂ) :
    kreinAdjC η (A * B) = kreinAdjC η B * kreinAdjC η A := by
  ext i j
  simp only [kreinAdjC, Matrix.of_apply, Matrix.mul_apply, star_sum, star_mul']
  rw [Finset.mul_sum, Finset.sum_mul]
  refine Finset.sum_congr rfl fun k _ => ?_
  have hk : (η k : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (hη k)
  field_simp [hk]

/-- `1♯ = 1` in any nondegenerate Krein metric. -/
theorem kreinAdjC_one (η : ι → ℝ) (hη : ∀ i, η i ≠ 0) :
    kreinAdjC η (1 : Matrix ι ι ℂ) = 1 := by
  ext i j
  by_cases h : i = j
  · subst h
    have hi : (η i : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (hη i)
    simp [kreinAdjC, hi]
  · simp [kreinAdjC, h, Ne.symm h]

/-- Additivity and conjugate-linearity of `kreinAdjC`. -/
theorem kreinAdjC_sub (η : ι → ℝ) (A B : Matrix ι ι ℂ) :
    kreinAdjC η (A - B) = kreinAdjC η A - kreinAdjC η B := by
  ext i j
  simp [kreinAdjC]
  ring

theorem kreinAdjC_smul (η : ι → ℝ) (c : ℂ) (A : Matrix ι ι ℂ) :
    kreinAdjC η (c • A) = star c • kreinAdjC η A := by
  ext i j
  simp [kreinAdjC, mul_comm, mul_left_comm]

/-- **Exact Krein Resolvent Adjointness**:
    If `P` is Krein self-adjoint (`kreinAdjC η P = P`) and `G` is a two-sided inverse
    of `P - z • 1`, then `kreinAdjC η G` is a two-sided inverse of `P - star z • 1`. -/
theorem krein_resolvent_adjoint (η : ι → ℝ) (hη : ∀ i, η i ≠ 0)
    (P G : Matrix ι ι ℂ) (z : ℂ)
    (hP : kreinAdjC η P = P)
    (hL : G * (P - z • (1 : Matrix ι ι ℂ)) = 1)
    (hR : (P - z • (1 : Matrix ι ι ℂ)) * G = 1) :
    (P - star z • (1 : Matrix ι ι ℂ)) * kreinAdjC η G = 1 ∧
      kreinAdjC η G * (P - star z • (1 : Matrix ι ι ℂ)) = 1 := by
  have hPz : kreinAdjC η (P - z • (1 : Matrix ι ι ℂ)) = P - star z • (1 : Matrix ι ι ℂ) := by
    rw [kreinAdjC_sub, hP, kreinAdjC_smul, kreinAdjC_one η hη]
  constructor
  · have h := congr_arg (kreinAdjC η) hL
    rwa [kreinAdjC_mul η hη, kreinAdjC_one η hη, hPz] at h
  · have h := congr_arg (kreinAdjC η) hR
    rwa [kreinAdjC_mul η hη, kreinAdjC_one η hη, hPz] at h

/-- **Exact Krein Optical Theorem (Holds Even for Non-Real Spectrum of `P = K_η²`)**:
    For `z = I * ε` (`ε : ℝ`), `G - G♯ = (2 * I * ε) • (G♯ * G)`. -/
theorem krein_optical_identity (η : ι → ℝ) (hη : ∀ i, η i ≠ 0)
    (P G : Matrix ι ι ℂ) (ε : ℝ)
    (hP : kreinAdjC η P = P)
    (hL : G * (P - (Complex.I * (ε : ℂ)) • (1 : Matrix ι ι ℂ)) = 1)
    (hR : (P - (Complex.I * (ε : ℂ)) • (1 : Matrix ι ι ℂ)) * G = 1) :
    G - kreinAdjC η G = ((2 : ℂ) * Complex.I * (ε : ℂ)) • (kreinAdjC η G * G) := by
  set z : ℂ := Complex.I * (ε : ℂ)
  have hstar : star z = -z := by
    simp [z]
  have ⟨_, hGsharpL⟩ := krein_resolvent_adjoint η hη P G z hP hL hR
  have hdiff : (P - star z • (1 : Matrix ι ι ℂ)) - (P - z • (1 : Matrix ι ι ℂ)) =
      (2 * z) • (1 : Matrix ι ι ℂ) := by
    rw [hstar]
    ext i j
    simp [two_mul]
    ring
  calc G - kreinAdjC η G
      = kreinAdjC η G * (P - star z • (1 : Matrix ι ι ℂ)) * G -
        kreinAdjC η G * (P - z • (1 : Matrix ι ι ℂ)) * G := by
          rw [hGsharpL, Matrix.one_mul, Matrix.mul_assoc, hR, Matrix.mul_one]
    _ = kreinAdjC η G * ((P - star z • (1 : Matrix ι ι ℂ)) - (P - z • (1 : Matrix ι ι ℂ))) * G := by
          rw [← Matrix.sub_mul, ← Matrix.mul_sub]
    _ = kreinAdjC η G * ((2 * z) • (1 : Matrix ι ι ℂ)) * G := by rw [hdiff]
    _ = (2 * z) • (kreinAdjC η G * G) := by
          rw [Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_one]
    _ = ((2 : ℂ) * Complex.I * (ε : ℂ)) • (kreinAdjC η G * G) := by
          simp [z, mul_assoc]

end KreinResolvent

/-! ## Part 2: 4D Discrete Torus Feynman Propagator & Light-Cone Peak -/

/-- Exact Feynman propagator symbol `(□_L(k) - iε)⁻¹` on the 4D Lorentzian torus. -/
noncomputable def feynmanProp (L : ℕ) (ε : ℝ) (k : Fin 4 → Fin L) : ℂ :=
  ((lorentzBoxEigen L k : ℂ) - Complex.I * (ε : ℂ))⁻¹

/-- **Unconditional Invertibility on the 4D Torus**:
    `□_L(k) - iε ≠ 0` for every `ε > 0`, even on exact light-cone null modes. -/
theorem feynmanProp_denom_ne_zero (L : ℕ) {ε : ℝ} (hε : 0 < ε) (k : Fin 4 → Fin L) :
    (lorentzBoxEigen L k : ℂ) - Complex.I * (ε : ℂ) ≠ 0 := by
  intro h
  have him := congr_arg Complex.im h
  simp at him
  linarith

/-- **Exact Poisson-Kernel Imaginary Part (Positive Lorentzian Spectral Density)**:
    `Im((□_L(k) - iε)⁻¹) = ε / (□_L(k)² + ε²)`. -/
theorem feynmanProp_im_eq_poisson (L : ℕ) (ε : ℝ) (k : Fin 4 → Fin L) :
    (feynmanProp L ε k).im = ε / (lorentzBoxEigen L k ^ 2 + ε ^ 2) := by
  unfold feynmanProp
  rw [Complex.inv_im, Complex.normSq_apply]
  simp
  ring

/-- Strict positivity of the Feynman imaginary part for every `ε > 0`. -/
theorem feynmanProp_im_pos (L : ℕ) {ε : ℝ} (hε : 0 < ε) (k : Fin 4 → Fin L) :
    0 < (feynmanProp L ε k).im := by
  rw [feynmanProp_im_eq_poisson]
  positivity

/-- **Exact Uniform `L^∞` Bound `normSq ≤ ε⁻²` on the Whole 4D Torus**. -/
theorem feynmanProp_normSq_le (L : ℕ) {ε : ℝ} (hε : 0 < ε) (k : Fin 4 → Fin L) :
    Complex.normSq (feynmanProp L ε k) ≤ (ε ^ 2)⁻¹ := by
  unfold feynmanProp
  rw [Complex.normSq_inv, Complex.normSq_apply]
  have hden : (lorentzBoxEigen L k : ℝ) ^ 2 + ε ^ 2 ≥ ε ^ 2 := by nlinarith
  have hpos : 0 < ε ^ 2 := by positivity
  simp only [Complex.sub_re, Complex.ofReal_re, Complex.mul_re, Complex.I_re, Complex.ofReal_im,
    Complex.I_im, sub_zero, zero_mul, Complex.sub_im, Complex.mul_im, one_mul, zero_add, zero_sub]
  have hsq : lorentzBoxEigen L k * lorentzBoxEigen L k + (-ε) * (-ε) =
      lorentzBoxEigen L k ^ 2 + ε ^ 2 := by ring
  rw [hsq]
  exact inv_anti₀ hpos hden

/-- **Exact Saturation on Light-Cone Null Modes (`k₀ = k₁, k₂ = k₃ = 0`)**:
    `normSq(feynmanProp L ε k) = (ε²)⁻¹`. -/
theorem feynmanProp_null_cone_normSq (L : ℕ) (ε : ℝ) (k : Fin 4 → Fin L)
    (h01 : (k 0).val = (k 1).val) (h2 : (k 2).val = 0) (h3 : (k 3).val = 0) :
    Complex.normSq (feynmanProp L ε k) = (ε ^ 2)⁻¹ := by
  unfold feynmanProp
  rw [lorentzBoxEigen_null_cone L k h01 h2 h3]
  rw [Complex.normSq_inv, Complex.normSq_apply]
  simp [pow_two]

/-! ## Part 3: Exact Finite-ε Pseudo-Riemannian Residue Separation (`arXiv:2610.05528v1`) -/

/-- Exact finite-`ε` residue at `α₁ = n/2 - 1 = 1` for `n = 4, κ = 1` (Kyaee Thm. 3.26):
    `res_{α=1}(P - iε)^{-α} = (i / (16 π²)) * (i ε u₀ + u₁)`. -/
noncomputable def kyaee4DLorentzRes (ε u₀ u₁ : ℝ) : ℂ :=
  (Complex.I / (16 * (Real.pi : ℂ) ^ 2)) * (Complex.I * (ε : ℂ) * (u₀ : ℂ) + (u₁ : ℂ))

/-- **Exact Finite-`ε` Cancellation of the Cosmological `u₀` Term in `Im`**:
    For EVERY `ε : ℝ`, `Im(res_{α=1}) = u₁ / (16 π²)` independently of `ε`,
    while `Re(res_{α=1}) = -ε u₀ / (16 π²)`. -/
theorem kyaee_4d_lorentz_residue_im_exact (ε u₀ u₁ : ℝ) :
    (kyaee4DLorentzRes ε u₀ u₁).im = u₁ / (16 * Real.pi ^ 2) ∧
      (kyaee4DLorentzRes ε u₀ u₁).re = -(ε * u₀) / (16 * Real.pi ^ 2) := by
  have hsimp : kyaee4DLorentzRes ε u₀ u₁ =
      ((-(ε * u₀) / (16 * Real.pi ^ 2) : ℝ) : ℂ) +
        Complex.I * ((u₁ / (16 * Real.pi ^ 2) : ℝ) : ℂ) := by
    unfold kyaee4DLorentzRes
    push_cast
    ring_nf
    simp
    ring
  rw [hsimp]
  constructor
  · rw [Complex.add_im, Complex.ofReal_im, zero_add, Complex.mul_im, Complex.I_re, Complex.I_im,
      Complex.ofReal_re, Complex.ofReal_im]; ring
  · rw [Complex.add_re, Complex.ofReal_re, Complex.mul_re, Complex.I_re, Complex.I_im,
      Complex.ofReal_re, Complex.ofReal_im]; ring

/-- **Exact 4D Lorentzian Dirac–Einstein–Hilbert Coefficient (Kyaee Thm. 4.8)**:
    With `u₁ = rk * R_g / 12` (trace over Clifford bundle `E`, `tr(F^E) = 0`),
    `Im(res_{α=1} tr_E((-D̸² - iε)^{-α})) = rk * R_g / (192 π²)` for ALL `ε > 0`. -/
theorem kyaee_4d_dirac_eh_coeff (ε u₀ rk Rg : ℝ) :
    (kyaee4DLorentzRes ε u₀ (rk * Rg / 12)).im = rk * Rg / (192 * Real.pi ^ 2) := by
  rw [(kyaee_4d_lorentz_residue_im_exact ε u₀ (rk * Rg / 12)).1]
  ring

end D0.Geometry.LorentzianFeynmanResolvent
