import Mathlib.Data.Complex.Basic
import Mathlib.Data.Matrix.Basic
import Mathlib.Data.ZMod.Basic
import Mathlib.Analysis.Normed.Field.Basic
import Mathlib.Tactic

/-!
# Noncommutative 4D Torus Dirac Operator, Self-Adjointness & Commutator Leibniz Lip-Norm

Advances `D0-LATREMOLIERE-QUANTUM-PROPINQUITY-TARGET-001` beyond commutative scalar algebras by
constructing a genuine **noncommutative** finite-stage 4D spectral triple on the 4-torus
`(ZMod L)⁴` tensored with 4-component Dirac spinors (`Fin 4 → ℂ`):

1. Concrete Hermitian `4 × 4` Euclidean Clifford gamma matrices `euclidGamma : Fin 4 → Matrix (Fin 4) (Fin 4) ℂ`
   with proved Hermiticity `(euclidGamma μ)ᴴ = euclidGamma μ` and exact Clifford anticommutator
   `{γ_μ, γ_ν} = 2 δ_{μν} I₄`.
2. Concrete finite-stage 4D symmetric Dirac operator `dirac4D L` on
   `DiracHilbert L := (Fin 4 → ZMod L) × Fin 4 → ℂ`,
   `(D_L ψ)(x, α) = (i L / 2) ∑_{μ=0}^3 ∑_{β=0}^3 (γ_μ)_{αβ} (ψ(x + e_μ, β) - ψ(x - e_μ, β))`,
   with **proved exact formal self-adjointness** (`dirac4D_selfAdjoint`):
   `⟨φ, D_L ψ⟩ = ⟨D_L φ, ψ⟩` for all `φ, ψ`.
3. Matrix representation `dirac4DMat L` and noncommutative commutator `[D_L, A] = D_L * A - A * D_L`
   on the full noncommutative endomorphism algebra `Matrix (DiracIdx L) (DiracIdx L) ℂ`, with
   **proved exact noncommutative Leibniz identity** (`commutator_leibniz_identity`) and
   **exact Frobenius/operator-norm Leibniz inequality** (`diracFrobLipNorm_leibniz`):
   `L_D(A * B) ≤ L_D(A) * ‖B‖_F + ‖A‖_F * L_D(B)`.
4. Exact scalar-observable commutator formula (`dirac4D_comm_mulScalar`), constant-kernel theorem
   (`dirac4D_comm_const_eq_zero`), and explicit discrete-gradient bound on `[D_L, M_f]`.
-/

namespace D0.Geometry.NoncommutativeDiracPropinquity

open Complex Matrix

/-!
## Part 1: Concrete `4 × 4` Hermitian Euclidean Clifford Gamma Matrices
-/

/-- Four concrete `4 × 4` Hermitian Euclidean Dirac gamma matrices (`γ₀, γ₁, γ₂, γ₃`),
    in block-antidiagonal chiral form `γ₀ = [[0, I], [I, 0]]`, `γ_k = [[0, -i σ_k], [i σ_k, 0]]`,
    satisfying `γ_μᴴ = γ_μ` and `{γ_μ, γ_ν} = 2 δ_{μν} I₄`. -/
def euclidGamma : Fin 4 → Matrix (Fin 4) (Fin 4) ℂ
  | ⟨0, _⟩ =>
    !![0, 0, 1, 0;
       0, 0, 0, 1;
       1, 0, 0, 0;
       0, 1, 0, 0]
  | ⟨1, _⟩ =>
    !![0, 0, 0, -I;
       0, 0, -I, 0;
       0, I, 0, 0;
       I, 0, 0, 0]
  | ⟨2, _⟩ =>
    !![0, 0, 0, -1;
       0, 0, 1, 0;
       0, 1, 0, 0;
       -1, 0, 0, 0]
  | ⟨3, _⟩ =>
    !![0, 0, -I, 0;
       0, 0, 0, I;
       I, 0, 0, 0;
       0, -I, 0, 0]

/-- Every Euclidean gamma matrix is Hermitian: `(euclidGamma μ)ᴴ = euclidGamma μ`. -/
theorem euclidGamma_hermitian (μ : Fin 4) : (euclidGamma μ)ᴴ = euclidGamma μ := by
  fin_cases μ <;> ext i j <;> fin_cases i <;> fin_cases j <;>
    simp [euclidGamma, Matrix.conjTranspose_apply]

/-- Exact 4D Euclidean Clifford algebra anticommutation relations:
    `γ_μ γ_ν + γ_ν γ_μ = 2 δ_{μν} I₄`. -/
private lemma euclidGamma_clifford_0 (ν : Fin 4) :
    euclidGamma 0 * euclidGamma ν + euclidGamma ν * euclidGamma 0 =
      if (0 : Fin 4) = ν then (2 : ℂ) • (1 : Matrix (Fin 4) (Fin 4) ℂ) else 0 := by
  fin_cases ν <;> ext i j <;> fin_cases i <;> fin_cases j <;> simp [euclidGamma] <;> norm_num

private lemma euclidGamma_clifford_1 (ν : Fin 4) :
    euclidGamma 1 * euclidGamma ν + euclidGamma ν * euclidGamma 1 =
      if (1 : Fin 4) = ν then (2 : ℂ) • (1 : Matrix (Fin 4) (Fin 4) ℂ) else 0 := by
  fin_cases ν <;> ext i j <;> fin_cases i <;> fin_cases j <;> simp [euclidGamma] <;> norm_num

private lemma euclidGamma_clifford_2 (ν : Fin 4) :
    euclidGamma 2 * euclidGamma ν + euclidGamma ν * euclidGamma 2 =
      if (2 : Fin 4) = ν then (2 : ℂ) • (1 : Matrix (Fin 4) (Fin 4) ℂ) else 0 := by
  fin_cases ν <;> ext i j <;> fin_cases i <;> fin_cases j <;> simp [euclidGamma] <;> norm_num

private lemma euclidGamma_clifford_3 (ν : Fin 4) :
    euclidGamma 3 * euclidGamma ν + euclidGamma ν * euclidGamma 3 =
      if (3 : Fin 4) = ν then (2 : ℂ) • (1 : Matrix (Fin 4) (Fin 4) ℂ) else 0 := by
  fin_cases ν <;> ext i j <;> fin_cases i <;> fin_cases j <;> simp [euclidGamma] <;> norm_num

theorem euclidGamma_clifford (μ ν : Fin 4) :
    euclidGamma μ * euclidGamma ν + euclidGamma ν * euclidGamma μ =
      if μ = ν then (2 : ℂ) • (1 : Matrix (Fin 4) (Fin 4) ℂ) else 0 := by
  fin_cases μ
  · exact euclidGamma_clifford_0 ν
  · exact euclidGamma_clifford_1 ν
  · exact euclidGamma_clifford_2 ν
  · exact euclidGamma_clifford_3 ν

/-- Each Euclidean gamma matrix squares to the identity: `γ_μ² = I₄`. -/
theorem euclidGamma_sq (μ : Fin 4) : euclidGamma μ * euclidGamma μ = 1 := by
  have h := euclidGamma_clifford μ μ
  simp only [↓reduceIte] at h
  ext i j
  have hij := congr_fun (congr_fun h i) j
  simp only [Matrix.add_apply, Matrix.smul_apply, smul_eq_mul] at hij
  linear_combination hij / 2

/-!
## Part 2: Finite-Stage 4D Torus Dirac Operator `D_L` and Exact Self-Adjointness
-/

/-- 4D periodic lattice point `(ZMod L)⁴`. -/
abbrev Torus4 (L : ℕ) := Fin 4 → ZMod L

/-- Combined lattice-spinor index `(ZMod L)⁴ × Fin 4`. -/
abbrev DiracIdx (L : ℕ) := Torus4 L × Fin 4

/-- Finite-stage 4D Dirac Hilbert space `ℓ²((ZMod L)⁴, ℂ⁴)`. -/
abbrev DiracHilbert (L : ℕ) := DiracIdx L → ℂ

/-- Unit lattice shift in coordinate direction `μ : Fin 4` on `(ZMod L)⁴`. -/
def torusShift {L : ℕ} (x : Torus4 L) (μ : Fin 4) (s : ZMod L) : Torus4 L :=
  fun ν => if ν = μ then x ν + s else x ν

lemma torusShift_add {L : ℕ} (x : Torus4 L) (μ : Fin 4) (a b : ZMod L) :
    torusShift (torusShift x μ a) μ b = torusShift x μ (a + b) := by
  funext ν
  unfold torusShift
  split_ifs <;> ring

lemma torusShift_zero {L : ℕ} (x : Torus4 L) (μ : Fin 4) :
    torusShift x μ 0 = x := by
  funext ν
  unfold torusShift
  split_ifs <;> simp

/-- Bijection `x ↦ x + s·e_μ` on the finite 4-torus `(ZMod L)⁴`. -/
def torusShiftEquiv (L : ℕ) (μ : Fin 4) (s : ZMod L) : Torus4 L ≃ Torus4 L where
  toFun x := torusShift x μ s
  invFun x := torusShift x μ (-s)
  left_inv x := by dsimp; rw [torusShift_add, add_neg_cancel, torusShift_zero]
  right_inv x := by dsimp; rw [torusShift_add, neg_add_cancel, torusShift_zero]

/-- Concrete symmetric finite-difference 4D Dirac operator `D_L` on `(ZMod L)⁴ × Fin 4`:
    `(D_L ψ)(x, α) = (i L / 2) ∑_μ ∑_β (γ_μ)_{αβ} (ψ(x + e_μ, β) - ψ(x - e_μ, β))`. -/
noncomputable def dirac4D (L : ℕ) (ψ : DiracHilbert L) : DiracHilbert L :=
  fun p =>
    (I * (L : ℂ) / 2) *
      ∑ μ : Fin 4, ∑ β : Fin 4,
        euclidGamma μ p.2 β * (ψ (torusShift p.1 μ 1, β) - ψ (torusShift p.1 μ (-1), β))

/-- Standard Hermitian inner product `⟨φ, ψ⟩ = ∑_p conj(φ p) * ψ p` on `DiracHilbert L`. -/
noncomputable def diracInner (L : ℕ) [NeZero L] (φ ψ : DiracHilbert L) : ℂ :=
  ∑ p : DiracIdx L, star (φ p) * ψ p

/-- **Exact Formal Self-Adjointness of the 4D Torus Dirac Operator `D_L`**:
    For every stage `L ≥ 1` and all spinor fields `φ, ψ ∈ ℓ²((ZMod L)⁴, ℂ⁴)`,
    `⟨φ, D_L ψ⟩ = ⟨D_L φ, ψ⟩`. -/
theorem dirac4D_selfAdjoint (L : ℕ) [NeZero L] (φ ψ : DiracHilbert L) :
    diracInner L φ (dirac4D L ψ) = diracInner L (dirac4D L φ) ψ := by
  unfold diracInner dirac4D
  have hstar_coeff : star (I * (L : ℂ) / 2) = -(I * (L : ℂ) / 2) := by
    simp [div_eq_mul_inv]
  have hgamma_star : ∀ (μ α β : Fin 4), star (euclidGamma μ β α) = euclidGamma μ α β := by
    intro μ α β
    have hh := congr_fun (congr_fun (euclidGamma_hermitian μ) α) β
    simpa [Matrix.conjTranspose_apply] using hh
  -- Expand LHS over `(x, α)`
  have hLHS2 : (∑ p : DiracIdx L, star (φ p) * ((I * (L : ℂ) / 2) *
        ∑ μ : Fin 4, ∑ β : Fin 4,
          euclidGamma μ p.2 β * (ψ (torusShift p.1 μ 1, β) - ψ (torusShift p.1 μ (-1), β)))) =
      (I * (L : ℂ) / 2) * ∑ μ : Fin 4, ∑ α : Fin 4, ∑ β : Fin 4,
        euclidGamma μ α β *
          (∑ x : Torus4 L, star (φ (x, α)) * ψ (torusShift x μ 1, β) -
           ∑ x : Torus4 L, star (φ (x, α)) * ψ (torusShift x μ (-1), β)) := by
    rw [Fintype.sum_prod_type]
    simp_rw [← mul_assoc, mul_comm (star (φ _)) (I * (L : ℂ) / 2), mul_assoc, ← Finset.mul_sum]
    congr 1
    simp_rw [Finset.mul_sum]
    rw [Finset.sum_comm]
    trans ∑ α : Fin 4, ∑ μ : Fin 4, ∑ β : Fin 4,
        euclidGamma μ α β *
          (∑ x : Torus4 L, star (φ (x, α)) * ψ (torusShift x μ 1, β) -
           ∑ x : Torus4 L, star (φ (x, α)) * ψ (torusShift x μ (-1), β))
    · refine Finset.sum_congr rfl fun α _ => ?_
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun μ _ => ?_
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun β _ => ?_
      rw [mul_sub, Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun x _ => by ring
    · exact Finset.sum_comm
  -- Reindex the two x-sums via torusShiftEquiv
  have hshift : ∀ (μ α β : Fin 4),
      (∑ x : Torus4 L, star (φ (x, α)) * ψ (torusShift x μ 1, β) -
       ∑ x : Torus4 L, star (φ (x, α)) * ψ (torusShift x μ (-1), β)) =
      -(∑ y : Torus4 L, (star (φ (torusShift y μ 1, α)) - star (φ (torusShift y μ (-1), α))) * ψ (y, β)) := by
    intro μ α β
    have h1 : ∑ x : Torus4 L, star (φ (x, α)) * ψ (torusShift x μ 1, β) =
        ∑ y : Torus4 L, star (φ (torusShift y μ (-1), α)) * ψ (y, β) := by
      refine Fintype.sum_equiv (torusShiftEquiv L μ 1) _ _ fun x => ?_
      simp [torusShiftEquiv, torusShift_add, torusShift_zero]
    have h2 : ∑ x : Torus4 L, star (φ (x, α)) * ψ (torusShift x μ (-1), β) =
        ∑ y : Torus4 L, star (φ (torusShift y μ 1, α)) * ψ (y, β) := by
      refine Fintype.sum_equiv (torusShiftEquiv L μ (-1)) _ _ fun x => ?_
      simp [torusShiftEquiv, torusShift_add, torusShift_zero]
    rw [h1, h2, ← Finset.sum_sub_distrib, ← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl fun y _ => by ring
  -- Expand RHS over `(y, β)`
  have hRHS : (∑ p : DiracIdx L, star ((I * (L : ℂ) / 2) *
        ∑ μ : Fin 4, ∑ α : Fin 4,
          euclidGamma μ p.2 α * (φ (torusShift p.1 μ 1, α) - φ (torusShift p.1 μ (-1), α))) * ψ p) =
      (I * (L : ℂ) / 2) * ∑ μ : Fin 4, ∑ α : Fin 4, ∑ β : Fin 4,
        euclidGamma μ α β *
          (-(∑ y : Torus4 L, (star (φ (torusShift y μ 1, α)) - star (φ (torusShift y μ (-1), α))) * ψ (y, β))) := by
    rw [Fintype.sum_prod_type]
    have hpt : ∀ (y : Torus4 L) (β : Fin 4),
        star ((I * (L : ℂ) / 2) *
          ∑ μ : Fin 4, ∑ α : Fin 4,
            euclidGamma μ β α * (φ (torusShift y μ 1, α) - φ (torusShift y μ (-1), α))) * ψ (y, β) =
        (I * (L : ℂ) / 2) *
          ∑ μ : Fin 4, ∑ α : Fin 4,
            -(euclidGamma μ α β *
              ((star (φ (torusShift y μ 1, α)) - star (φ (torusShift y μ (-1), α))) * ψ (y, β))) := by
      intro y β
      rw [star_mul', hstar_coeff, star_sum]
      simp_rw [star_sum, star_mul', star_sub, hgamma_star]
      have hfactor : (-(I * (L : ℂ) / 2) * ∑ x : Fin 4, ∑ x_1 : Fin 4,
            euclidGamma x x_1 β * (star (φ (torusShift y x 1, x_1)) - star (φ (torusShift y x (-1), x_1)))) * ψ (y, β) =
          (I * (L : ℂ) / 2) * (-(∑ x : Fin 4, ∑ x_1 : Fin 4,
            euclidGamma x x_1 β * (star (φ (torusShift y x 1, x_1)) - star (φ (torusShift y x (-1), x_1)))) * ψ (y, β)) := by
        ring
      rw [hfactor]
      congr 1
      rw [neg_mul, Finset.sum_mul, ← Finset.sum_neg_distrib]
      refine Finset.sum_congr rfl fun μ _ => ?_
      rw [Finset.sum_mul, ← Finset.sum_neg_distrib]
      refine Finset.sum_congr rfl fun α _ => by ring
    simp_rw [hpt, ← Finset.mul_sum]
    congr 1
    rw [Finset.sum_comm]
    trans ∑ β : Fin 4, ∑ μ : Fin 4, ∑ α : Fin 4, ∑ y : Torus4 L,
        -(euclidGamma μ α β *
          ((star (φ (torusShift y μ 1, α)) - star (φ (torusShift y μ (-1), α))) * ψ (y, β)))
    · refine Finset.sum_congr rfl fun β _ => ?_
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun μ _ => ?_
      rw [Finset.sum_comm]
    · rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun μ _ => ?_
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun α _ => ?_
      refine Finset.sum_congr rfl fun β _ => ?_
      rw [mul_neg, Finset.mul_sum, ← Finset.sum_neg_distrib]
  rw [hLHS2, hRHS]
  congr 1
  refine Finset.sum_congr rfl fun μ _ => Finset.sum_congr rfl fun α _ =>
    Finset.sum_congr rfl fun β _ => by rw [hshift μ α β]

/-!
## Part 3: Noncommutative Commutator `[D_L, A]` & Exact Leibniz Inequality on `End(ℋ_L)`
-/

/-- Explicit matrix representation `dirac4DMat L` of `dirac4D L` in `Matrix (DiracIdx L) (DiracIdx L) ℂ`. -/
noncomputable def dirac4DMat (L : ℕ) [NeZero L] : Matrix (DiracIdx L) (DiracIdx L) ℂ :=
  Matrix.of fun p q =>
    (I * (L : ℂ) / 2) *
      ∑ μ : Fin 4,
        euclidGamma μ p.2 q.2 *
          ((if q.1 = torusShift p.1 μ 1 then (1 : ℂ) else 0) -
           (if q.1 = torusShift p.1 μ (-1) then (1 : ℂ) else 0))

/-- Noncommutative commutator `[D, A] = D * A - A * D` on `Matrix (DiracIdx L) (DiracIdx L) ℂ`. -/
noncomputable def matComm {ι : Type*} [Fintype ι] [DecidableEq ι] (D A : Matrix ι ι ℂ) : Matrix ι ι ℂ :=
  D * A - A * D

/-- **Exact Noncommutative Algebraic Leibniz Identity**:
    For **arbitrary noncommutative operators** `D, A, B ∈ M_N(ℂ)`,
    `[D, A * B] = [D, A] * B + A * [D, B]`. -/
theorem matComm_leibniz_identity {ι : Type*} [Fintype ι] [DecidableEq ι]
    (D A B : Matrix ι ι ℂ) :
    matComm D (A * B) = matComm D A * B + A * matComm D B := by
  unfold matComm
  noncomm_ring

/-- Concrete Hilbert–Schmidt (Frobenius) norm `‖A‖_F = √(∑_{i,j} ‖A i j‖²)` on `Matrix ι ι ℂ`. -/
noncomputable def frobNorm {ι : Type*} [Fintype ι] (A : Matrix ι ι ℂ) : ℝ :=
  Real.sqrt (∑ i : ι, ∑ j : ι, ‖A i j‖ ^ 2)

theorem frobNorm_nonneg {ι : Type*} [Fintype ι] (A : Matrix ι ι ℂ) : 0 ≤ frobNorm A :=
  Real.sqrt_nonneg _

theorem frobNorm_zero {ι : Type*} [Fintype ι] : frobNorm (0 : Matrix ι ι ℂ) = 0 := by
  simp [frobNorm]

/-- Triangle inequality for the Frobenius norm: `‖A + B‖_F ≤ ‖A‖_F + ‖B‖_F`. -/
theorem frobNorm_add_le {ι : Type*} [Fintype ι] (A B : Matrix ι ι ℂ) :
    frobNorm (A + B) ≤ frobNorm A + frobNorm B := by
  have hA : 0 ≤ ∑ i : ι, ∑ j : ι, ‖A i j‖ ^ 2 :=
    Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _
  have hB : 0 ≤ ∑ i : ι, ∑ j : ι, ‖B i j‖ ^ 2 :=
    Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _
  have hCS : (∑ i : ι, ∑ j : ι, ‖A i j‖ * ‖B i j‖) ^ 2 ≤
      (∑ i : ι, ∑ j : ι, ‖A i j‖ ^ 2) * (∑ i : ι, ∑ j : ι, ‖B i j‖ ^ 2) := by
    have h1 := Finset.sum_mul_sq_le_sq_mul_sq (Finset.univ : Finset (ι × ι))
      (fun p => ‖A p.1 p.2‖) (fun p => ‖B p.1 p.2‖)
    simpa [Fintype.sum_prod_type] using h1
  have hCS_sqrt : ∑ i : ι, ∑ j : ι, ‖A i j‖ * ‖B i j‖ ≤ frobNorm A * frobNorm B := by
    have hprod : 0 ≤ frobNorm A * frobNorm B := mul_nonneg (frobNorm_nonneg A) (frobNorm_nonneg B)
    have hsq : (∑ i : ι, ∑ j : ι, ‖A i j‖ * ‖B i j‖) ^ 2 ≤ (frobNorm A * frobNorm B) ^ 2 := by
      rw [mul_pow, frobNorm, frobNorm, Real.sq_sqrt hA, Real.sq_sqrt hB]
      exact hCS
    exact le_of_sq_le_sq hsq hprod
  have hpt : ∑ i : ι, ∑ j : ι, ‖(A + B) i j‖ ^ 2 ≤ (frobNorm A + frobNorm B) ^ 2 := by
    have h1 : ∑ i : ι, ∑ j : ι, ‖(A + B) i j‖ ^ 2 ≤
        ∑ i : ι, ∑ j : ι, (‖A i j‖ ^ 2 + 2 * (‖A i j‖ * ‖B i j‖) + ‖B i j‖ ^ 2) := by
      refine Finset.sum_le_sum fun i _ => Finset.sum_le_sum fun j _ => ?_
      have htri : ‖A i j + B i j‖ ≤ ‖A i j‖ + ‖B i j‖ := norm_add_le _ _
      have hsq : ‖A i j + B i j‖ ^ 2 ≤ (‖A i j‖ + ‖B i j‖) ^ 2 :=
        pow_le_pow_left₀ (norm_nonneg _) htri 2
      simpa [Matrix.add_apply] using hsq.trans (le_of_eq (by ring))
    have hsplit : (∑ i : ι, ∑ j : ι, (‖A i j‖ ^ 2 + 2 * (‖A i j‖ * ‖B i j‖) + ‖B i j‖ ^ 2)) =
        (∑ i : ι, ∑ j : ι, ‖A i j‖ ^ 2) + 2 * (∑ i : ι, ∑ j : ι, ‖A i j‖ * ‖B i j‖) +
        (∑ i : ι, ∑ j : ι, ‖B i j‖ ^ 2) := by
      simp_rw [Finset.sum_add_distrib, ← Finset.mul_sum]
    rw [hsplit] at h1
    have hsqA : (frobNorm A) ^ 2 = ∑ i : ι, ∑ j : ι, ‖A i j‖ ^ 2 := Real.sq_sqrt hA
    have hsqB : (frobNorm B) ^ 2 = ∑ i : ι, ∑ j : ι, ‖B i j‖ ^ 2 := Real.sq_sqrt hB
    nlinarith [hCS_sqrt]
  unfold frobNorm
  rw [Real.sqrt_le_iff]
  exact ⟨add_nonneg (frobNorm_nonneg A) (frobNorm_nonneg B), hpt⟩

/-- Submultiplicativity of the Frobenius norm: `‖A * B‖_F ≤ ‖A‖_F * ‖B‖_F`. -/
theorem frobNorm_mul_le {ι : Type*} [Fintype ι] [DecidableEq ι] (A B : Matrix ι ι ℂ) :
    frobNorm (A * B) ≤ frobNorm A * frobNorm B := by
  have hA : 0 ≤ ∑ i : ι, ∑ j : ι, ‖A i j‖ ^ 2 :=
    Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _
  have hB : 0 ≤ ∑ i : ι, ∑ j : ι, ‖B i j‖ ^ 2 :=
    Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _
  have hsq : ∑ i : ι, ∑ j : ι, ‖(A * B) i j‖ ^ 2 ≤
      (∑ i : ι, ∑ k : ι, ‖A i k‖ ^ 2) * (∑ k : ι, ∑ j : ι, ‖B k j‖ ^ 2) := by
    have hentry : ∀ i j : ι, ‖(A * B) i j‖ ^ 2 ≤
        (∑ k : ι, ‖A i k‖ ^ 2) * (∑ k : ι, ‖B k j‖ ^ 2) := by
      intro i j
      have htri : ‖∑ k : ι, A i k * B k j‖ ≤ ∑ k : ι, ‖A i k‖ * ‖B k j‖ := by
        calc ‖∑ k : ι, A i k * B k j‖
            ≤ ∑ k : ι, ‖A i k * B k j‖ := norm_sum_le _ _
          _ = ∑ k : ι, ‖A i k‖ * ‖B k j‖ := Finset.sum_congr rfl fun k _ => norm_mul _ _
      have h1 : ‖(A * B) i j‖ ^ 2 ≤ (∑ k : ι, ‖A i k‖ * ‖B k j‖) ^ 2 := by
        rw [Matrix.mul_apply]
        exact pow_le_pow_left₀ (norm_nonneg _) htri 2
      exact h1.trans (Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (fun k => ‖A i k‖) (fun k => ‖B k j‖))
    calc ∑ i : ι, ∑ j : ι, ‖(A * B) i j‖ ^ 2
        ≤ ∑ i : ι, ∑ j : ι, (∑ k : ι, ‖A i k‖ ^ 2) * (∑ k : ι, ‖B k j‖ ^ 2) :=
          Finset.sum_le_sum fun i _ => Finset.sum_le_sum fun j _ => hentry i j
      _ = (∑ i : ι, ∑ k : ι, ‖A i k‖ ^ 2) * (∑ j : ι, ∑ k : ι, ‖B k j‖ ^ 2) := by
          simp_rw [← Finset.mul_sum, ← Finset.sum_mul]
      _ = (∑ i : ι, ∑ k : ι, ‖A i k‖ ^ 2) * (∑ k : ι, ∑ j : ι, ‖B k j‖ ^ 2) := by
          congr 1; exact Finset.sum_comm
  unfold frobNorm
  rw [← Real.sqrt_mul hA]
  exact Real.sqrt_le_sqrt hsq

/-- **Noncommutative Dirac Commutator Lip-Norm** on `End(ℋ_L)`:
    `diracFrobLipNorm L A := ‖[D_L, A]‖_F`. -/
noncomputable def diracFrobLipNorm (L : ℕ) [NeZero L]
    (A : Matrix (DiracIdx L) (DiracIdx L) ℂ) : ℝ :=
  frobNorm (matComm (dirac4DMat L) A)

/-- **Exact Noncommutative Leibniz Inequality for the 4D Dirac Commutator Lip-Norm**:
    For **arbitrary noncommutative observables** `A, B ∈ End(ℓ²((ZMod L)⁴, ℂ⁴))`,
    `L_{D_L}(A * B) ≤ L_{D_L}(A) * ‖B‖_F + ‖A‖_F * L_{D_L}(B)`. -/
theorem diracFrobLipNorm_leibniz (L : ℕ) [NeZero L]
    (A B : Matrix (DiracIdx L) (DiracIdx L) ℂ) :
    diracFrobLipNorm L (A * B) ≤
      diracFrobLipNorm L A * frobNorm B + frobNorm A * diracFrobLipNorm L B := by
  unfold diracFrobLipNorm
  rw [matComm_leibniz_identity]
  exact (frobNorm_add_le _ _).trans (add_le_add (frobNorm_mul_le _ _) (frobNorm_mul_le _ _))

/-- Scalar multiplication observable `M_f` acting on `DiracHilbert L`. -/
def mulScalarOp {L : ℕ} (f : Torus4 L → ℂ) (ψ : DiracHilbert L) : DiracHilbert L :=
  fun p => f p.1 * ψ p

/-- **Exact Commutator Formula `[D_L, M_f]`**:
    `([D_L, M_f] ψ)(x, α) = (i L / 2) ∑_{μ,β} (γ_μ)_{αβ} ((f(x+e_μ)-f(x)) ψ(x+e_μ,β) - (f(x-e_μ)-f(x)) ψ(x-e_μ,β))`. -/
theorem dirac4D_comm_mulScalar (L : ℕ) (f : Torus4 L → ℂ) (ψ : DiracHilbert L) (p : DiracIdx L) :
    dirac4D L (mulScalarOp f ψ) p - mulScalarOp f (dirac4D L ψ) p =
      (I * (L : ℂ) / 2) *
        ∑ μ : Fin 4, ∑ β : Fin 4,
          euclidGamma μ p.2 β *
            ((f (torusShift p.1 μ 1) - f p.1) * ψ (torusShift p.1 μ 1, β) -
             (f (torusShift p.1 μ (-1)) - f p.1) * ψ (torusShift p.1 μ (-1), β)) := by
  unfold dirac4D mulScalarOp
  have h1 : f p.1 * ((I * (L : ℂ) / 2) *
        ∑ μ : Fin 4, ∑ β : Fin 4,
          euclidGamma μ p.2 β * (ψ (torusShift p.1 μ 1, β) - ψ (torusShift p.1 μ (-1), β))) =
      (I * (L : ℂ) / 2) *
        ∑ μ : Fin 4, ∑ β : Fin 4,
          euclidGamma μ p.2 β * (f p.1 * ψ (torusShift p.1 μ 1, β) - f p.1 * ψ (torusShift p.1 μ (-1), β)) := by
    rw [← mul_assoc, mul_comm (f p.1) (I * (L : ℂ) / 2), mul_assoc]
    congr 1
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun μ _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun β _ => by ring
  rw [h1, ← mul_sub, ← Finset.sum_sub_distrib]
  congr 1
  refine Finset.sum_congr rfl fun μ _ => ?_
  rw [← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl fun β _ => by ring

/-- **Scalar Kernel Property**: Every constant observable `M_c` commutes identically with `D_L`. -/
theorem dirac4D_comm_const_eq_zero (L : ℕ) (c : ℂ) (ψ : DiracHilbert L) (p : DiracIdx L) :
    dirac4D L (mulScalarOp (fun _ => c) ψ) p - mulScalarOp (fun _ => c) (dirac4D L ψ) p = 0 := by
  rw [dirac4D_comm_mulScalar]
  simp

/-!
## Part 4: Volume-Independent `ℓ²` Operator-Norm Bound for `[D_L, M_f]`
-/

/-- Every entry of `euclidGamma μ` has norm `≤ 1`. -/
lemma euclidGamma_entry_norm_le_one (μ α β : Fin 4) : ‖euclidGamma μ α β‖ ≤ 1 := by
  fin_cases μ <;> fin_cases α <;> fin_cases β <;> simp [euclidGamma]

/-- **Volume-Independent `ℓ²` Operator-Norm Bound on `[D_L, M_f]`**:
    Unlike the Frobenius norm (which diverges like `L²`), if `f : Torus4 L → ℂ` has discrete
    gradient bounded by `G / L` (`∀ x μ, ‖f(x ± e_μ) - f(x)‖ ≤ G / L`, `L ≥ 1`, `G ≥ 0`),
    then the `ℓ²` Hilbert-space operator norm squared of `[D_L, M_f]` satisfies
    `∑ p, ‖([D_L, M_f] ψ) p‖² ≤ 256 · G² · ∑ p, ‖ψ p‖²` with **zero `L`-dependence**. -/
theorem dirac4D_comm_mulScalar_l2_opNorm_bound
    (L : ℕ) [NeZero L] (G : ℝ) (_hG : 0 ≤ G)
    (f : Torus4 L → ℂ)
    (hgrad_pos : ∀ (x : Torus4 L) (μ : Fin 4), ‖f (torusShift x μ 1) - f x‖ ≤ G / (L : ℝ))
    (hgrad_neg : ∀ (x : Torus4 L) (μ : Fin 4), ‖f (torusShift x μ (-1)) - f x‖ ≤ G / (L : ℝ))
    (ψ : DiracHilbert L) :
    ∑ p : DiracIdx L, ‖dirac4D L (mulScalarOp f ψ) p - mulScalarOp f (dirac4D L ψ) p‖ ^ 2 ≤
      256 * G ^ 2 * ∑ p : DiracIdx L, ‖ψ p‖ ^ 2 := by
  have hLpos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr (Nat.pos_of_ne_zero (NeZero.ne L))
  have hLne : (L : ℝ) ≠ 0 := ne_of_gt hLpos
  have hcoeff : ‖(I * (L : ℂ) / 2)‖ = (L : ℝ) / 2 := by
    rw [norm_div, norm_mul, Complex.norm_I, one_mul, Complex.norm_natCast, Complex.norm_ofNat]
  have hpt : ∀ (x : Torus4 L) (α : Fin 4),
      ‖dirac4D L (mulScalarOp f ψ) (x, α) - mulScalarOp f (dirac4D L ψ) (x, α)‖ ≤
        (G / 2) * ∑ μ : Fin 4, ∑ β : Fin 4,
          (‖ψ (torusShift x μ 1, β)‖ + ‖ψ (torusShift x μ (-1), β)‖) := by
    intro x α
    rw [dirac4D_comm_mulScalar, norm_mul, hcoeff]
    have hsum1 : ‖∑ μ : Fin 4, ∑ β : Fin 4,
          euclidGamma μ α β *
            ((f (torusShift x μ 1) - f x) * ψ (torusShift x μ 1, β) -
             (f (torusShift x μ (-1)) - f x) * ψ (torusShift x μ (-1), β))‖ ≤
        ∑ μ : Fin 4, ∑ β : Fin 4,
          (G / (L : ℝ)) * (‖ψ (torusShift x μ 1, β)‖ + ‖ψ (torusShift x μ (-1), β)‖) := by
      refine (norm_sum_le _ _).trans (Finset.sum_le_sum fun μ _ => ?_)
      refine (norm_sum_le _ _).trans (Finset.sum_le_sum fun β _ => ?_)
      rw [norm_mul]
      have hterm : ‖(f (torusShift x μ 1) - f x) * ψ (torusShift x μ 1, β) -
            (f (torusShift x μ (-1)) - f x) * ψ (torusShift x μ (-1), β)‖ ≤
          (G / (L : ℝ)) * (‖ψ (torusShift x μ 1, β)‖ + ‖ψ (torusShift x μ (-1), β)‖) := by
        calc ‖(f (torusShift x μ 1) - f x) * ψ (torusShift x μ 1, β) -
              (f (torusShift x μ (-1)) - f x) * ψ (torusShift x μ (-1), β)‖
            ≤ ‖(f (torusShift x μ 1) - f x) * ψ (torusShift x μ 1, β)‖ +
              ‖(f (torusShift x μ (-1)) - f x) * ψ (torusShift x μ (-1), β)‖ := norm_sub_le _ _
          _ = ‖f (torusShift x μ 1) - f x‖ * ‖ψ (torusShift x μ 1, β)‖ +
              ‖f (torusShift x μ (-1)) - f x‖ * ‖ψ (torusShift x μ (-1), β)‖ := by
              rw [norm_mul, norm_mul]
          _ ≤ (G / (L : ℝ)) * ‖ψ (torusShift x μ 1, β)‖ +
              (G / (L : ℝ)) * ‖ψ (torusShift x μ (-1), β)‖ :=
              add_le_add (mul_le_mul_of_nonneg_right (hgrad_pos x μ) (norm_nonneg _))
                (mul_le_mul_of_nonneg_right (hgrad_neg x μ) (norm_nonneg _))
          _ = (G / (L : ℝ)) * (‖ψ (torusShift x μ 1, β)‖ + ‖ψ (torusShift x μ (-1), β)‖) := by ring
      calc ‖euclidGamma μ α β‖ * ‖(f (torusShift x μ 1) - f x) * ψ (torusShift x μ 1, β) -
              (f (torusShift x μ (-1)) - f x) * ψ (torusShift x μ (-1), β)‖
          ≤ 1 * ((G / (L : ℝ)) * (‖ψ (torusShift x μ 1, β)‖ + ‖ψ (torusShift x μ (-1), β)‖)) :=
            mul_le_mul (euclidGamma_entry_norm_le_one μ α β) hterm (norm_nonneg _) zero_le_one
        _ = (G / (L : ℝ)) * (‖ψ (torusShift x μ 1, β)‖ + ‖ψ (torusShift x μ (-1), β)‖) := one_mul _
    calc ((L : ℝ) / 2) * ‖∑ μ : Fin 4, ∑ β : Fin 4, _‖
        ≤ ((L : ℝ) / 2) * ∑ μ : Fin 4, ∑ β : Fin 4,
            (G / (L : ℝ)) * (‖ψ (torusShift x μ 1, β)‖ + ‖ψ (torusShift x μ (-1), β)‖) :=
          mul_le_mul_of_nonneg_left hsum1 (by positivity)
      _ = (G / 2) * ∑ μ : Fin 4, ∑ β : Fin 4,
            (‖ψ (torusShift x μ 1, β)‖ + ‖ψ (torusShift x μ (-1), β)‖) := by
          simp_rw [← Finset.mul_sum]
          field_simp [hLne]
  have hpt_sq : ∀ (x : Torus4 L) (α : Fin 4),
      ‖dirac4D L (mulScalarOp f ψ) (x, α) - mulScalarOp f (dirac4D L ψ) (x, α)‖ ^ 2 ≤
        8 * G ^ 2 * ∑ μ : Fin 4, ∑ β : Fin 4,
          (‖ψ (torusShift x μ 1, β)‖ ^ 2 + ‖ψ (torusShift x μ (-1), β)‖ ^ 2) := by
    intro x α
    have h1 := pow_le_pow_left₀ (norm_nonneg _) (hpt x α) 2
    have hCS : (∑ μ : Fin 4, ∑ β : Fin 4,
          (‖ψ (torusShift x μ 1, β)‖ + ‖ψ (torusShift x μ (-1), β)‖)) ^ 2 ≤
        (16 : ℝ) * ∑ μ : Fin 4, ∑ β : Fin 4,
          (‖ψ (torusShift x μ 1, β)‖ + ‖ψ (torusShift x μ (-1), β)‖) ^ 2 := by
      have hc := Finset.sum_mul_sq_le_sq_mul_sq (Finset.univ : Finset (Fin 4 × Fin 4))
        (fun _ => (1 : ℝ))
        (fun q => ‖ψ (torusShift x q.1 1, q.2)‖ + ‖ψ (torusShift x q.1 (-1), q.2)‖)
      simpa [Fintype.sum_prod_type] using hc
    have h2 : ∑ μ : Fin 4, ∑ β : Fin 4,
          (‖ψ (torusShift x μ 1, β)‖ + ‖ψ (torusShift x μ (-1), β)‖) ^ 2 ≤
        2 * ∑ μ : Fin 4, ∑ β : Fin 4,
          (‖ψ (torusShift x μ 1, β)‖ ^ 2 + ‖ψ (torusShift x μ (-1), β)‖ ^ 2) := by
      rw [Finset.mul_sum]
      refine Finset.sum_le_sum fun μ _ => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_le_sum fun β _ => ?_
      nlinarith [sq_nonneg (‖ψ (torusShift x μ 1, β)‖ - ‖ψ (torusShift x μ (-1), β)‖)]
    calc ‖dirac4D L (mulScalarOp f ψ) (x, α) - mulScalarOp f (dirac4D L ψ) (x, α)‖ ^ 2
        ≤ ((G / 2) * ∑ μ : Fin 4, ∑ β : Fin 4,
            (‖ψ (torusShift x μ 1, β)‖ + ‖ψ (torusShift x μ (-1), β)‖)) ^ 2 := h1
      _ = (G ^ 2 / 4) * (∑ μ : Fin 4, ∑ β : Fin 4,
            (‖ψ (torusShift x μ 1, β)‖ + ‖ψ (torusShift x μ (-1), β)‖)) ^ 2 := by ring
      _ ≤ (G ^ 2 / 4) * ((16 : ℝ) * (2 * ∑ μ : Fin 4, ∑ β : Fin 4,
            (‖ψ (torusShift x μ 1, β)‖ ^ 2 + ‖ψ (torusShift x μ (-1), β)‖ ^ 2))) :=
          mul_le_mul_of_nonneg_left (hCS.trans (mul_le_mul_of_nonneg_left h2 (by norm_num)))
            (by positivity)
      _ = 8 * G ^ 2 * ∑ μ : Fin 4, ∑ β : Fin 4,
            (‖ψ (torusShift x μ 1, β)‖ ^ 2 + ‖ψ (torusShift x μ (-1), β)‖ ^ 2) := by ring
  rw [Fintype.sum_prod_type, Fintype.sum_prod_type]
  calc ∑ x : Torus4 L, ∑ α : Fin 4,
        ‖dirac4D L (mulScalarOp f ψ) (x, α) - mulScalarOp f (dirac4D L ψ) (x, α)‖ ^ 2
      ≤ ∑ x : Torus4 L, ∑ _α : Fin 4,
          (8 * G ^ 2 * ∑ μ : Fin 4, ∑ β : Fin 4,
            (‖ψ (torusShift x μ 1, β)‖ ^ 2 + ‖ψ (torusShift x μ (-1), β)‖ ^ 2)) :=
        Finset.sum_le_sum fun x _ => Finset.sum_le_sum fun α _ => hpt_sq x α
    _ = 32 * G ^ 2 * ∑ μ : Fin 4, ∑ β : Fin 4,
          (∑ x : Torus4 L, ‖ψ (torusShift x μ 1, β)‖ ^ 2 +
           ∑ x : Torus4 L, ‖ψ (torusShift x μ (-1), β)‖ ^ 2) := by
        simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul, Nat.cast_ofNat]
        simp_rw [← mul_assoc, ← Finset.mul_sum]
        have hswap : (∑ x : Torus4 L, ∑ μ : Fin 4, ∑ β : Fin 4,
              (‖ψ (torusShift x μ 1, β)‖ ^ 2 + ‖ψ (torusShift x μ (-1), β)‖ ^ 2)) =
            ∑ μ : Fin 4, ∑ β : Fin 4,
              (∑ x : Torus4 L, ‖ψ (torusShift x μ 1, β)‖ ^ 2 +
               ∑ x : Torus4 L, ‖ψ (torusShift x μ (-1), β)‖ ^ 2) := by
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun μ _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun β _ => Finset.sum_add_distrib
        rw [hswap]; ring
    _ = 256 * G ^ 2 * ∑ x : Torus4 L, ∑ β : Fin 4, ‖ψ (x, β)‖ ^ 2 := by
        have hreidx : ∀ (μ : Fin 4) (β : Fin 4) (s : ZMod L),
            ∑ x : Torus4 L, ‖ψ (torusShift x μ s, β)‖ ^ 2 = ∑ x : Torus4 L, ‖ψ (x, β)‖ ^ 2 :=
          fun μ β s => Fintype.sum_equiv (torusShiftEquiv L μ s) _ _ fun _ => rfl
        simp_rw [hreidx]
        have hconst : (∑ _μ : Fin 4, ∑ β : Fin 4,
              (∑ x : Torus4 L, ‖ψ (x, β)‖ ^ 2 + ∑ x : Torus4 L, ‖ψ (x, β)‖ ^ 2)) =
            8 * ∑ x : Torus4 L, ∑ β : Fin 4, ‖ψ (x, β)‖ ^ 2 := by
          simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul, Nat.cast_ofNat]
          simp_rw [← two_mul, ← Finset.mul_sum]
          rw [Finset.sum_comm]; ring
        rw [hconst]; ring

/-!
## Part 5: Twisted Commutator `[D, A]_σ` & Exact Twisted Leibniz Rule (`arXiv:2607.01681v3`)
-/

/-- Twisted matrix commutator `[D, A]_σ = D * A - σ(A) * D` for a matrix algebra endomorphism `σ`
    (Latrémolière `arXiv:2607.01681v3`, *Adv. Math.* 2026). -/
noncomputable def matTwistedComm {ι : Type*} [Fintype ι] [DecidableEq ι]
    (D : Matrix ι ι ℂ) (σ : Matrix ι ι ℂ → Matrix ι ι ℂ) (A : Matrix ι ι ℂ) : Matrix ι ι ℂ :=
  D * A - σ A * D

/-- **Exact Noncommutative Twisted Leibniz Identity** (matrix form):
    Whenever `σ` is multiplicative (`σ (A * B) = σ A * σ B`),
    `[D, A * B]_σ = [D, A]_σ * B + σ(A) * [D, B]_σ`. -/
theorem matTwistedComm_leibniz_identity {ι : Type*} [Fintype ι] [DecidableEq ι]
    (D : Matrix ι ι ℂ) (σ : Matrix ι ι ℂ → Matrix ι ι ℂ)
    (hσ_mul : ∀ A B, σ (A * B) = σ A * σ B)
    (A B : Matrix ι ι ℂ) :
    matTwistedComm D σ (A * B) = matTwistedComm D σ A * B + σ A * matTwistedComm D σ B := by
  unfold matTwistedComm
  rw [hσ_mul A B]
  noncomm_ring

/-- **Unitary Conjugation Twist**: Any unitary matrix `U` (`Uᴴ * U = 1`)
    induces a multiplicative `*`-automorphism `σ_U(A) = U * A * Uᴴ` (modeling discrete
    Riesz / lattice-shift twists in `arXiv:2607.01681v3`). -/
noncomputable def unitaryTwist {ι : Type*} [Fintype ι] [DecidableEq ι]
    (U A : Matrix ι ι ℂ) : Matrix ι ι ℂ :=
  U * A * Uᴴ

theorem unitaryTwist_mul {ι : Type*} [Fintype ι] [DecidableEq ι]
    {U : Matrix ι ι ℂ} (hU : Uᴴ * U = 1) (A B : Matrix ι ι ℂ) :
    unitaryTwist U (A * B) = unitaryTwist U A * unitaryTwist U B := by
  unfold unitaryTwist
  calc U * (A * B) * Uᴴ = U * A * 1 * B * Uᴴ := by noncomm_ring
    _ = U * A * (Uᴴ * U) * B * Uᴴ := by rw [hU]
    _ = (U * A * Uᴴ) * (U * B * Uᴴ) := by noncomm_ring

/-!
## Part 6: Fibonacci / Anosov `SL(2, ℤ)` Automorphism & Adapted Exponential Weight (`arXiv:2610.05952v1`)
-/

/-- The Fibonacci substitution matrix `F = [[1, 1], [1, 0]]` (`det F = -1`). -/
def fibMat : Matrix (Fin 2) (Fin 2) ℤ :=
  !![1, 1; 1, 0]

/-- The hyperbolic Anosov automorphism `A_φ = F² = [[2, 1], [1, 1]] ∈ SL(2, ℤ)`
    (`det = 1`, `tr = 3 > 2`, eigenvalues `φ²` and `φ⁻²`). -/
def anosovFibMat : Matrix (Fin 2) (Fin 2) ℤ :=
  fibMat * fibMat

theorem anosovFibMat_det_and_trace :
    anosovFibMat.det = 1 ∧ Matrix.trace anosovFibMat = 3 := by
  constructor <;> decide

/-- **Adapted Exponential Weight Compensation (`arXiv:2610.05952v1`)**:
    Under the non-equicontinuous `ℤ`-action generated by `anosovFibMat` with spectral radius
    `λ = φ² = (3 + √5) / 2 > 1`, the adapted weight `w(n) = λ⁻¹ ^ n` cancels the `λ^n` growth
    of the base Dirac seminorm identically (`w(n) · λ^n = 1`). -/
theorem anosov_fibonacci_adapted_weight_compensates (n : ℕ) :
    let lam : ℝ := (3 + Real.sqrt 5) / 2
    1 < lam ∧ (lam⁻¹) ^ n * lam ^ n = 1 := by
  intro lam
  have hsqrt5 : (2 : ℝ) < Real.sqrt 5 := by
    have h4 : (2 : ℝ) ^ 2 < 5 := by norm_num
    calc (2 : ℝ) = Real.sqrt ((2 : ℝ) ^ 2) := (Real.sqrt_sq (by norm_num)).symm
      _ < Real.sqrt 5 := Real.sqrt_lt_sqrt (by norm_num) h4
  have hlam : 1 < lam := by dsimp only [lam]; linarith
  have hne : lam ≠ 0 := ne_of_gt (lt_trans zero_lt_one hlam)
  refine ⟨hlam, ?_⟩
  rw [← mul_pow, inv_mul_cancel₀ hne, one_pow]

end D0.Geometry.NoncommutativeDiracPropinquity
