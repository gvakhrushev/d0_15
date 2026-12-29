import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Data.Complex.Basic
import Mathlib.Tactic

/-!
# Track 16: Clifford Algebra Cl(1,3) and Spin(1,3) = SL(2,ℂ) Double Cover of SO⁺(1,3)

Directly targets the algebraic/Lie-theoretic core of `ASSUMP-LORENTZ-MACRO`
(Class A analytic bridge #5 in `02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md`):
1. Explicit Minkowski quadratic form `minkowskiQuad v = v 0 ^ 2 - v 1 ^ 2 - v 2 ^ 2 - v 3 ^ 2`.
2. Explicit Pauli Hermitian map `hermVec : (Fin 4 → ℝ) → Matrix (Fin 2) (Fin 2) ℂ`
   satisfying `(hermVec v)ᴴ = hermVec v` and `det (hermVec v) = (minkowskiQuad v : ℂ)`.
3. Action `sl2cAct A X = A * X * Aᴴ` of `SL(2,ℂ)` preserves Hermiticity, preserves the
   Minkowski quadratic form (`det (sl2cAct A (hermVec v)) = minkowskiQuad v`), and is
   strictly orthochronous (`Tr (sl2cAct A 1) ≥ 2 > 0`).
4. Exact 2-to-1 double-cover kernel theorem (`sl2c_double_cover_kernel`):
   for `A ∈ SL(2,ℂ)`, `∀ v, sl2cAct A (hermVec v) = hermVec v ↔ A = 1 ∨ A = -1`.
5. Concrete 4×4 Dirac–Clifford matrices `gamma0, gamma1, gamma2, gamma3` in `Matrix (Fin 4) (Fin 4) ℂ`
   satisfying the exact Cl(1,3) anticommutation relations `{γ_μ, γ_ν} = 2 η_{μν} I₄`.
-/

namespace D0.GRClosure

open Matrix Complex

/-- Minkowski quadratic form in signature (+,-,-,-). -/
def minkowskiQuad (v : Fin 4 → ℝ) : ℝ :=
  v 0 ^ 2 - v 1 ^ 2 - v 2 ^ 2 - v 3 ^ 2

/-- Minkowski metric diagonal entry η_{μν} in signature (+,-,-,-). -/
def etaDiag (μ ν : Fin 4) : ℂ :=
  if μ = ν then (if μ = 0 then 1 else -1) else 0

/-- Pauli Hermitian matrix associated to a 4-vector `v = (t, x, y, z)`:
    `X(v) = [[t + z, x - i y], [x + i y, t - z]]`. -/
def hermVec (v : Fin 4 → ℝ) : Matrix (Fin 2) (Fin 2) ℂ :=
  !![(v 0 : ℂ) + (v 3 : ℂ), (v 1 : ℂ) - I * (v 2 : ℂ);
     (v 1 : ℂ) + I * (v 2 : ℂ), (v 0 : ℂ) - (v 3 : ℂ)]

/-- `hermVec v` is always Hermitian (`Xᴴ = X`). -/
theorem hermVec_isHermitian (v : Fin 4 → ℝ) : (hermVec v)ᴴ = hermVec v := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    (simp [hermVec, Matrix.conjTranspose_apply, Complex.conj_ofReal, Complex.conj_I]; try ring)

/-- Exact determinant identity: `det (hermVec v) = t² - x² - y² - z²`. -/
theorem hermVec_det (v : Fin 4 → ℝ) :
    (hermVec v).det = (minkowskiQuad v : ℂ) := by
  simp only [hermVec, minkowskiQuad, Matrix.det_fin_two_of]
  push_cast
  ring_nf
  rw [Complex.I_sq]
  ring

/-- Spinor conjugation action `X ↦ A X Aᴴ` on 2×2 complex matrices. -/
noncomputable def sl2cAct (A X : Matrix (Fin 2) (Fin 2) ℂ) : Matrix (Fin 2) (Fin 2) ℂ :=
  A * X * Aᴴ

/-- `sl2cAct A` preserves Hermiticity. -/
theorem sl2cAct_isHermitian (A X : Matrix (Fin 2) (Fin 2) ℂ) (hX : Xᴴ = X) :
    (sl2cAct A X)ᴴ = sl2cAct A X := by
  simp [sl2cAct, Matrix.conjTranspose_mul, hX, Matrix.mul_assoc]

/-- Determinant of `sl2cAct A X` scales by `|det A|²`. -/
theorem sl2cAct_det (A X : Matrix (Fin 2) (Fin 2) ℂ) :
    (sl2cAct A X).det = A.det * (starRingEnd ℂ A.det) * X.det := by
  rw [sl2cAct, Matrix.det_mul, Matrix.det_mul, Matrix.det_conjTranspose, Complex.star_def]
  ring

/-- Every `A ∈ SL(2,ℂ)` preserves the Minkowski quadratic form. -/
theorem sl2c_preserves_minkowski_quad (A : Matrix (Fin 2) (Fin 2) ℂ) (hA : A.det = 1)
    (v : Fin 4 → ℝ) :
    (sl2cAct A (hermVec v)).det = (minkowskiQuad v : ℂ) := by
  rw [sl2cAct_det, hA, map_one, mul_one, one_mul, hermVec_det]

/-- Real trace of `A * 1 * Aᴴ` is the Frobenius norm squared `∑ |A_{ij}|²`. -/
theorem sl2c_trace_one_re (A : Matrix (Fin 2) (Fin 2) ℂ) :
    ((sl2cAct A 1).trace).re =
      (A 0 0).re ^ 2 + (A 0 0).im ^ 2 + (A 0 1).re ^ 2 + (A 0 1).im ^ 2 +
      (A 1 0).re ^ 2 + (A 1 0).im ^ 2 + (A 1 1).re ^ 2 + (A 1 1).im ^ 2 := by
  simp [sl2cAct, Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.conjTranspose_apply,
    Fin.sum_univ_two]
  ring

/-- Orthochronous preservation: for any `A ∈ SL(2,ℂ)`, the time component of
    `A · hermVec(1,0,0,0) · Aᴴ` satisfies `Tr(A Aᴴ) ≥ 2 > 0`, hence `t' ≥ 1 > 0`. -/
theorem sl2c_orthochronous (A : Matrix (Fin 2) (Fin 2) ℂ) (hA : A.det = 1) :
    2 ≤ ((sl2cAct A 1).trace).re := by
  rw [sl2c_trace_one_re]
  have hdet : (A 0 0 * A 1 1 - A 0 1 * A 1 0).re = 1 := by
    have h1 : A.det = A 0 0 * A 1 1 - A 0 1 * A 1 0 := Matrix.det_fin_two A
    rw [← h1, hA]
    simp
  simp only [Complex.sub_re, Complex.mul_re] at hdet
  nlinarith [sq_nonneg ((A 0 0).re - (A 1 1).re),
             sq_nonneg ((A 0 0).im + (A 1 1).im),
             sq_nonneg ((A 0 1).re + (A 1 0).re),
             sq_nonneg ((A 0 1).im - (A 1 0).im)]

/-- Helper: `hermVec` of the four basis vectors `e₀, e₁, e₂, e₃`. -/
private def e0 : Fin 4 → ℝ := ![1, 0, 0, 0]
private def e1 : Fin 4 → ℝ := ![0, 1, 0, 0]
private def e2 : Fin 4 → ℝ := ![0, 0, 1, 0]
private def e3 : Fin 4 → ℝ := ![0, 0, 0, 1]

/-- Exact 2-to-1 double-cover kernel theorem:
    `A ∈ SL(2,ℂ)` acts trivially on all Hermitian 4-vectors if and only if `A = 1` or `A = -1`. -/
theorem sl2c_double_cover_kernel (A : Matrix (Fin 2) (Fin 2) ℂ) (hA : A.det = 1) :
    (∀ v : Fin 4 → ℝ, sl2cAct A (hermVec v) = hermVec v) ↔ (A = 1 ∨ A = -1) := by
  constructor
  · intro hact
    have h0 : sl2cAct A (hermVec e0) = hermVec e0 := hact e0
    have h1 : sl2cAct A (hermVec e1) = hermVec e1 := hact e1
    have h2 : sl2cAct A (hermVec e2) = hermVec e2 := hact e2
    have h3 : sl2cAct A (hermVec e3) = hermVec e3 := hact e3
    -- Note hermVec e0 = 1, so A * Aᴴ = 1
    have hAA : A * Aᴴ = 1 := by
      have he0 : hermVec e0 = 1 := by
        ext i j; fin_cases i <;> fin_cases j <;> simp [hermVec, e0]
      rw [sl2cAct, he0, Matrix.mul_one] at h0
      exact h0
    -- From A * X * Aᴴ = X and A * Aᴴ = 1, we get A * X = X * A for X = hermVec e3, e1, e2
    have hcomm : ∀ v, A * hermVec v = hermVec v * A := by
      intro v
      have hv := hact v
      have hmul : sl2cAct A (hermVec v) * A = hermVec v * A := congrArg (· * A) hv
      have hAhA : Aᴴ * A = 1 := mul_eq_one_comm.mp hAA
      simpa [sl2cAct, Matrix.mul_assoc, hAhA] using hmul
    have hc3 := hcomm e3
    have hc1 := hcomm e1
    have ha01 : A 0 1 = 0 := by
      have h := congrFun (congrFun hc3 0) 1
      simp [Matrix.mul_apply, hermVec, e3, Fin.sum_univ_two] at h
      linear_combination -h / 2
    have ha10 : A 1 0 = 0 := by
      have h := congrFun (congrFun hc3 1) 0
      simp [Matrix.mul_apply, hermVec, e3, Fin.sum_univ_two] at h
      linear_combination h / 2
    have hdiag : A 0 0 = A 1 1 := by
      have h := congrFun (congrFun hc1 0) 1
      simp [Matrix.mul_apply, hermVec, e1, Fin.sum_univ_two, ha01] at h
      exact h
    have hsq : A 0 0 * A 0 0 = 1 := by
      have hd : A.det = A 0 0 * A 1 1 - A 0 1 * A 1 0 := Matrix.det_fin_two A
      rw [hA, ha01, ha10, ← hdiag] at hd
      simpa using hd.symm
    have hpm : A 0 0 = 1 ∨ A 0 0 = -1 := by
      have hfac : (A 0 0 - 1) * (A 0 0 + 1) = 0 := by linear_combination hsq
      rcases mul_eq_zero.mp hfac with h | h
      · left; linear_combination h
      · right; linear_combination h
    rcases hpm with hpos | hneg
    · left
      ext i j
      fin_cases i <;> fin_cases j <;> simp [ha01, ha10, ← hdiag, hpos]
    · right
      ext i j
      fin_cases i <;> fin_cases j <;> simp [ha01, ha10, ← hdiag, hneg]
  · rintro (rfl | rfl) v
    · simp [sl2cAct]
    · simp [sl2cAct]

/-! ### Part 2: Concrete 4×4 Dirac–Clifford Algebra Cl(1,3) -/

/-- Dirac–Clifford matrix γ₀ (Dirac representation). -/
def gamma0 : Matrix (Fin 4) (Fin 4) ℂ :=
  !![1, 0, 0, 0;
     0, 1, 0, 0;
     0, 0, -1, 0;
     0, 0, 0, -1]

/-- Dirac–Clifford matrix γ₁. -/
def gamma1 : Matrix (Fin 4) (Fin 4) ℂ :=
  !![0, 0, 0, 1;
     0, 0, 1, 0;
     0, -1, 0, 0;
     -1, 0, 0, 0]

/-- Dirac–Clifford matrix γ₂. -/
def gamma2 : Matrix (Fin 4) (Fin 4) ℂ :=
  !![0, 0, 0, -I;
     0, 0, I, 0;
     0, I, 0, 0;
     -I, 0, 0, 0]

/-- Dirac–Clifford matrix γ₃. -/
def gamma3 : Matrix (Fin 4) (Fin 4) ℂ :=
  !![0, 0, 1, 0;
     0, 0, 0, -1;
     -1, 0, 0, 0;
     0, 1, 0, 0]

/-- Indexed family of Dirac–Clifford matrices `γ : Fin 4 → M₄(ℂ)`. -/
def diracGamma : Fin 4 → Matrix (Fin 4) (Fin 4) ℂ
  | 0 => gamma0
  | 1 => gamma1
  | 2 => gamma2
  | 3 => gamma3

private lemma gamma_sq_0 : gamma0 * gamma0 + gamma0 * gamma0 = (2 : ℂ) • 1 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [gamma0] <;> norm_num

private lemma gamma_sq_1 : gamma1 * gamma1 + gamma1 * gamma1 = (-2 : ℂ) • 1 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [gamma1] <;> norm_num

private lemma gamma_sq_2 : gamma2 * gamma2 + gamma2 * gamma2 = (-2 : ℂ) • 1 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [gamma2, Complex.I_mul_I] <;> norm_num

private lemma gamma_sq_3 : gamma3 * gamma3 + gamma3 * gamma3 = (-2 : ℂ) • 1 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [gamma3] <;> norm_num

private lemma gamma_01 : gamma0 * gamma1 + gamma1 * gamma0 = 0 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [gamma0, gamma1]

private lemma gamma_02 : gamma0 * gamma2 + gamma2 * gamma0 = 0 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [gamma0, gamma2]

private lemma gamma_03 : gamma0 * gamma3 + gamma3 * gamma0 = 0 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [gamma0, gamma3]

private lemma gamma_12 : gamma1 * gamma2 + gamma2 * gamma1 = 0 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [gamma1, gamma2]

private lemma gamma_13 : gamma1 * gamma3 + gamma3 * gamma1 = 0 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [gamma1, gamma3]

private lemma gamma_23 : gamma2 * gamma3 + gamma3 * gamma2 = 0 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [gamma2, gamma3]

/-- Exact Cl(1,3) anticommutation relation:
    `γ_μ γ_ν + γ_ν γ_μ = 2 η_{μν} I₄` for all `μ, ν ∈ Fin 4`. -/
theorem dirac_clifford_anticomm (μ ν : Fin 4) :
    diracGamma μ * diracGamma ν + diracGamma ν * diracGamma μ =
      (2 * etaDiag μ ν) • (1 : Matrix (Fin 4) (Fin 4) ℂ) := by
  fin_cases μ <;> fin_cases ν
  · simpa [diracGamma, etaDiag] using gamma_sq_0
  · simpa [diracGamma, etaDiag] using gamma_01
  · simpa [diracGamma, etaDiag] using gamma_02
  · simpa [diracGamma, etaDiag] using gamma_03
  · simpa [diracGamma, etaDiag, add_comm] using gamma_01
  · simpa [diracGamma, etaDiag] using gamma_sq_1
  · simpa [diracGamma, etaDiag] using gamma_12
  · simpa [diracGamma, etaDiag] using gamma_13
  · simpa [diracGamma, etaDiag, add_comm] using gamma_02
  · simpa [diracGamma, etaDiag, add_comm] using gamma_12
  · simpa [diracGamma, etaDiag] using gamma_sq_2
  · simpa [diracGamma, etaDiag] using gamma_23
  · simpa [diracGamma, etaDiag, add_comm] using gamma_03
  · simpa [diracGamma, etaDiag, add_comm] using gamma_13
  · simpa [diracGamma, etaDiag, add_comm] using gamma_23
  · simpa [diracGamma, etaDiag] using gamma_sq_3

end D0.GRClosure
