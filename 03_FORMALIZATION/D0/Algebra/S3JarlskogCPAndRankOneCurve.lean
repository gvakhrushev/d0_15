import D0.Algebra.S3YukawaEmbeddingNoGo
import Mathlib.Data.Complex.Basic
import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Tactic

/-!
# General `2 t κ² = 1` Rank-One Classification Curve & Jarlskog CP-Violation Theorem in `S₃` Yukawa Sectors

Extends `D0.Algebra.S3YukawaEmbeddingNoGo` and `D0.Algebra.Clifford10S3YukawaBridge` in two
independent directions grounded in 2026 literature (`arXiv:2608.29259` & `arXiv:2608.01445`):

1. **Full General Rank-One Classification Curve (`rank_one_iff_two_t_kappa_sq_eq_one`)**:
   In the continuous `S₃`-invariant Yukawa family `L_{t, κ} ⊂ Sym²(1 ⊕ 2)` with
   `M_{t, κ}(c, p, 0) = [[t*c, p, 0], [p, c + κ*p, 0], [0, 0, c - κ*p]]`:
   for any `c ≠ 0`, there exists `p` making `M_{t, κ}(c, p, 0)` rank-1 (both `e₃` and a
   nontrivial vector in `span{e₁, e₂}` annihilated, i.e. `c - κ p = 0` and
   `det([[t c, p], [p, c + κ p]]) = 0`) **if and only if**
   `2 * t * κ² = 1` (`arXiv:2608.29259`, Theorem 1).
   In particular, `t = 2` uniquely selects `κ = ±1/2`, while `κ = 0` (`L_{t, 0}`) never
   lies on the rank-1 curve for any `t`.

2. **Real `S₃` Vacuum CP-Violation No-Go (`real_symmetric_commutator_det_zero`)**:
   For ANY two real symmetric `3 × 3` matrices `A, B : Matrix (Fin 3) (Fin 3) ℝ`
   (such as `H_u = M_u²` and `H_d = M_d²` from any real `S₃` Yukawa vacuum), their
   commutator `C = A * B - B * A` is real skew-symmetric (`Cᵀ = -C`), and EVERY real
   `3 × 3` skew-symmetric matrix has **identically zero determinant** (`det C = 0`).
   Therefore the Jarlskog CP invariant `J` vanishes identically on every real `S₃` vacuum:
   **complex relative phases in the doublet `(p, q)` are strictly necessary for CP violation**.

3. **Constructive Complex `S₃` Vacuum Jarlskog Witness (`complex_hermitian_jarlskog_nonzero`)**:
   When `H_u, H_d : Matrix (Fin 3) (Fin 3) ℂ` are Hermitian matrices with a relative complex
   phase `i` in the off-diagonal Yukawa entries (induced by a complex doublet vacuum in
   `L_{2, 1/2}(ℂ)`), we prove `det(H_u * H_d - H_d * H_u) ≠ 0` explicitly (purely imaginary
   nonzero determinant `-2 * I * ...`), establishing non-vanishing Jarlskog CP violation `J ≠ 0`.
-/

namespace D0.Algebra.S3JarlskogCPAndRankOneCurve

open Matrix D0.Algebra.S3YukawaEmbeddingNoGo

/-! ## Part 1: Full `2 t κ² = 1` Rank-One Classification Curve on `L_{t, κ}` -/

/-- Exact determinant of the upper `2×2` block of `yukawaMat t κ c p 0` and its `e₃` eigenvalue. -/
lemma upper_det_and_e3_eig (t κ c p : ℝ) :
    yukawaMat t κ c p 0 *ᵥ ![0, 0, 1] = (c - κ * p) • ![0, 0, 1] ∧
    (t * c) * (c + κ * p) - p ^ 2 = t * c ^ 2 + t * κ * c * p - p ^ 2 := by
  constructor
  · ext i
    fin_cases i <;>
      (simp [yukawaMat, Matrix.mulVec, dotProduct, Fin.sum_univ_three]; try ring)
  · ring

/-- **General Rank-One Curve Theorem (`arXiv:2608.29259`)**:
    For any `t, κ : ℝ` and nonzero singlet scale `c ≠ 0`, there exists a doublet alignment
    `p : ℝ` such that `yukawaMat t κ c p 0` has exact rank 1 (meaning both the `e₃`
    eigenvalue `c - κ p = 0` and the upper `2×2` determinant `(t c)(c + κ p) - p² = 0`
    vanish simultaneously) **if and only if** `2 * t * κ ^ 2 = 1`. -/
theorem rank_one_iff_two_t_kappa_sq_eq_one {t κ c : ℝ} (hc : c ≠ 0) :
    (∃ p : ℝ, c - κ * p = 0 ∧ (t * c) * (c + κ * p) - p ^ 2 = 0) ↔ 2 * t * κ ^ 2 = 1 := by
  constructor
  · rintro ⟨p, h1, h2⟩
    have hkp : κ * p = c := by linarith
    have hp_ne : p ≠ 0 := by
      intro hp0; rw [hp0, mul_zero] at hkp; exact hc hkp.symm
    have hκ_ne : κ ≠ 0 := by
      intro hκ0; rw [hκ0, zero_mul] at hkp; exact hc hkp.symm
    have h2' : 2 * t * c ^ 2 = p ^ 2 := by
      rw [hkp] at h2
      linarith
    have h3 : (2 * t * κ ^ 2 - 1) * p ^ 2 = 0 := by
      calc (2 * t * κ ^ 2 - 1) * p ^ 2
          = 2 * t * (κ * p) ^ 2 - p ^ 2 := by ring
        _ = 2 * t * c ^ 2 - p ^ 2 := by rw [hkp]
        _ = 0 := by linarith
    rcases mul_eq_zero.mp h3 with hcurve | hp2
    · linarith
    · exact absurd (sq_eq_zero_iff.mp hp2) hp_ne
  · intro hcurve
    have hκ_ne : κ ≠ 0 := by
      intro h0; rw [h0] at hcurve; norm_num at hcurve
    refine ⟨c / κ, ?_, ?_⟩
    · field_simp [hκ_ne]; ring
    · have hkp : κ * (c / κ) = c := mul_div_cancel₀ c hκ_ne
      rw [hkp]
      have hdiv : (c / κ) ^ 2 = c ^ 2 / κ ^ 2 := div_pow c κ 2
      rw [hdiv]
      field_simp [hκ_ne]
      nlinarith

/-- Corollary: `L_{t, 0}` (`κ = 0`) NEVER lies on the rank-1 curve for ANY `t : ℝ`. -/
theorem L_t_zero_never_rank_one (t : ℝ) : 2 * t * (0 : ℝ) ^ 2 ≠ 1 := by
  norm_num

/-! ## Part 2: Exact Real `S₃` Vacuum CP-Violation No-Go (`det [A, B] = 0`) -/

/-- Every real `3 × 3` skew-symmetric matrix has identically zero determinant. -/
theorem skew_symm_fin3_det_zero (C : Matrix (Fin 3) (Fin 3) ℝ) (hC : Cᵀ = -C) :
    C.det = 0 := by
  have hdiag : ∀ i : Fin 3, C i i = 0 := by
    intro i
    have hi := congrFun (congrFun hC i) i
    simp only [Matrix.transpose_apply, Matrix.neg_apply] at hi
    linarith
  have h10 : C 1 0 = -C 0 1 := by
    have h := congrFun (congrFun hC 0) 1
    simpa [Matrix.transpose_apply, Matrix.neg_apply] using h
  have h20 : C 2 0 = -C 0 2 := by
    have h := congrFun (congrFun hC 0) 2
    simpa [Matrix.transpose_apply, Matrix.neg_apply] using h
  have h21 : C 2 1 = -C 1 2 := by
    have h := congrFun (congrFun hC 1) 2
    simpa [Matrix.transpose_apply, Matrix.neg_apply] using h
  rw [Matrix.det_fin_three, hdiag 0, hdiag 1, hdiag 2, h10, h20, h21]
  ring

/-- The commutator of any two real symmetric matrices is skew-symmetric. -/
lemma comm_of_symm_is_skew {n : Type*} [Fintype n] [DecidableEq n]
    (A B : Matrix n n ℝ) (hA : Aᵀ = A) (hB : Bᵀ = B) :
    (A * B - B * A)ᵀ = -(A * B - B * A) := by
  rw [Matrix.transpose_sub, Matrix.transpose_mul, Matrix.transpose_mul, hA, hB]
  abel

/-- **Real `S₃` Vacuum CP-Violation No-Go**:
    For ANY two real symmetric `3 × 3` mass-squared matrices `H_u, H_d` (including ALL
    real vacua in `L_{t, κ}(ℝ)`), the Jarlskog commutator determinant vanishes identically:
    `det (H_u * H_d - H_d * H_u) = 0`.
    Hence non-zero CP violation (`J ≠ 0`) STRICTLY requires complex vacuum phases. -/
theorem real_symmetric_yukawa_zero_jarlskog (Hu Hd : Matrix (Fin 3) (Fin 3) ℝ)
    (hu : Huᵀ = Hu) (hd : Hdᵀ = Hd) :
    (Hu * Hd - Hd * Hu).det = 0 :=
  skew_symm_fin3_det_zero (Hu * Hd - Hd * Hu) (comm_of_symm_is_skew Hu Hd hu hd)

/-! ## Part 3: Constructive Complex Hermitian Jarlskog Witness (`J ≠ 0`) -/

/-- Explicit Hermitian `3 × 3` pair `(H_u, H_d)` with a single complex phase `I` in the
    `(0, 2)` doublet coupling: `H_u` is diagonal with distinct squared masses `(1, 2, 4)`
    and `H_d` has real `(0,1), (1,2)` couplings `1` and complex `(0,2)` coupling `I`. -/
def HuWitness : Matrix (Fin 3) (Fin 3) ℂ :=
  !![1, 0, 0;
     0, 2, 0;
     0, 0, 4]

def HdWitness : Matrix (Fin 3) (Fin 3) ℂ :=
  !![0, 1, Complex.I;
     1, 0, 1;
     -Complex.I, 1, 0]

theorem HuWitness_hermitian : HuWitnessᴴ = HuWitness := by
  ext i j
  fin_cases i <;> fin_cases j <;> simp [HuWitness, Matrix.conjTranspose_apply]

theorem HdWitness_hermitian : HdWitnessᴴ = HdWitness := by
  ext i j
  fin_cases i <;> fin_cases j <;> simp [HdWitness, Matrix.conjTranspose_apply]

/-- **Constructive Nonzero Jarlskog CP-Violation Witness**:
    For the Hermitian pair `(HuWitness, HdWitness)` with complex phase `I`,
    `det [H_u, H_d] = -12 * I ≠ 0`, proving that complex doublet phases strictly escape
    the real-vacuum CP no-go and generate `J ≠ 0`. -/
theorem complex_hermitian_jarlskog_nonzero :
    (HuWitness * HdWitness - HdWitness * HuWitness).det = -(12 : ℂ) * Complex.I ∧
    (HuWitness * HdWitness - HdWitness * HuWitness).det ≠ 0 := by
  have hdet : (HuWitness * HdWitness - HdWitness * HuWitness).det = -(12 : ℂ) * Complex.I := by
    rw [Matrix.det_fin_three]
    simp [HuWitness, HdWitness, Matrix.sub_apply]
    ring
  refine ⟨hdet, ?_⟩
  rw [hdet]
  intro h0
  have him := congrArg Complex.im h0
  simp at him

end D0.Algebra.S3JarlskogCPAndRankOneCurve
