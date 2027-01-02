import Mathlib.Data.Complex.Basic
import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Tactic

/-!
# Lorentzian Twisted Spectral Triple & `K`-Morphism Signature Change on Krein Space

Formalizes the exact algebraic `K`-morphism signature-change mechanism connecting
Riemannian twisted spectral triples (where the heat-kernel spectral action is positive
definite) to Lorentzian indefinite spectral triples on Krein space, grounded in
G. Nieuviarts (*Emergence of Lorentz symmetry from an almost-commutative twisted spectral
triple*, `arXiv:2502.18105v3`, May 2025) and indefinite real even spectral triples
(`arXiv:2010.04960v3`, Aug 2026):

1. **Explicit 4D Euclidean Dirac Representation (`gammaE 0..3 ∈ M₄(ℂ)`)**:
   Constructs concrete Hermitian `4 × 4` Dirac matrices (`(gammaE μ)ᴴ = gammaE μ`) satisfying
   the exact Euclidean Clifford algebra `{gammaE μ, gammaE ν} = 2 δ_{μν} I₄` and trace
   metric `Tr(gammaE μ * gammaE ν) = 4 δ_{μν}`.
2. **Krein Fundamental Symmetry `K = gammaE 0` & Krein Adjoint `Tˣ = K Tᴴ K`**:
   Proves `K² = I₄`, `Kᴴ = K`, exact involutivity `(Tˣ)ˣ = T`, and exact anti-multiplicativity
   `(A * B)ˣ = Bˣ * Aˣ`.
3. **Lorentzian Signature-Changed Dirac Matrices (`gammaL 0 = gammaE 0`, `gammaL j = i · gammaE j`)**:
   Proves:
   - Exact Minkowski Clifford algebra `{gammaL μ, gammaL ν} = 2 η_{μν} I₄` with
     signature `(+1, -1, -1, -1)` (`etaDiag 0 = 1`, `etaDiag 1 = etaDiag 2 = etaDiag 3 = -1`).
   - **Exact Krein Self-Adjointness**: `(gammaL μ)ˣ = gammaL μ` for ALL `μ ∈ Fin 4`
     (whereas the spatial Euclidean matrices `gammaE j` are Krein anti-self-adjoint).
   - **Dual Signature-Change Trace Theorem**:
     - Lorentzian trace: `Tr(gammaL μ * gammaL ν) = 4 η_{μν}` (indefinite Minkowski metric),
     - Twisted Euclidean trace: `Tr((gammaL μ)ᴴ * gammaL ν) = 4 δ_{μν}` (strictly positive
       definite Riemannian metric controlling heat-kernel ellipticity!).
4. **Twisted Leibniz Rule & Inner-Twist Equivalence**:
   For ANY associative ring `R` and ring endomorphism `ρ : R →+* R`, proves the exact
   twisted derivation Leibniz rule for `[D, a]_ρ := D * a - ρ(a) * D`:
   `[D, a * b]_ρ = [D, a]_ρ * b + ρ(a) * [D, b]_ρ`.
   Specializing to the inner Krein twist `ρ_K(a) = K * a * K` (`K² = 1`), proves
   `K * [D, a]_{ρ_K} = [K * D, a]`, directly bridging twisted Riemannian commutators
   with ordinary Lorentzian commutators.
-/

namespace D0.Spectral.LorentzianTwistedKreinTriple

open Matrix Complex

abbrev M4C := Matrix (Fin 4) (Fin 4) ℂ

/-! ## Part 1: Explicit 4×4 Hermitian Euclidean Dirac Matrices `γ_E^0, γ_E^1, γ_E^2, γ_E^3` -/

/-- Chiral-basis Hermitian Euclidean gamma matrices (`γ_E^μ = (γ_E^μ)†`, `{γ_E^μ, γ_E^ν} = 2 δ^{μν} I₄`). -/
def gammaE : Fin 4 → M4C
  | 0 => !![0, 0, 1, 0;
            0, 0, 0, 1;
            1, 0, 0, 0;
            0, 1, 0, 0]
  | 1 => !![0, 0, 0, -Complex.I;
            0, 0, -Complex.I, 0;
            0, Complex.I, 0, 0;
            Complex.I, 0, 0, 0]
  | 2 => !![0, 0, 0, -1;
            0, 0, 1, 0;
            0, 1, 0, 0;
            -1, 0, 0, 0]
  | 3 => !![0, 0, -Complex.I, 0;
            0, 0, 0, Complex.I;
            Complex.I, 0, 0, 0;
            0, -Complex.I, 0, 0]

/-- Minkowski metric diagonal `η = diag(+1, -1, -1, -1)`. -/
def etaDiag : Fin 4 → ℂ
  | 0 => 1
  | 1 => -1
  | 2 => -1
  | 3 => -1

theorem gammaE_hermitian (μ : Fin 4) : (gammaE μ)ᴴ = gammaE μ := by
  fin_cases μ <;> ext i j <;> fin_cases i <;> fin_cases j <;>
    simp [gammaE, Matrix.conjTranspose_apply]

private lemma gammaE_sq (μ : Fin 4) : gammaE μ * gammaE μ = (1 : M4C) := by
  fin_cases μ <;> ext i j <;> fin_cases i <;> fin_cases j <;>
    simp [gammaE, Complex.I_mul_I]

private lemma gammaE_anticomm_pair {μ ν : Fin 4} (h : μ < ν) :
    gammaE μ * gammaE ν + gammaE ν * gammaE μ = 0 := by
  fin_cases μ <;> fin_cases ν <;> simp_all <;>
    ext i j <;> fin_cases i <;> fin_cases j <;>
    simp [gammaE, Complex.I_mul_I]

theorem gammaE_clifford (μ ν : Fin 4) :
    gammaE μ * gammaE ν + gammaE ν * gammaE μ =
      (if μ = ν then (2 : ℂ) else 0) • (1 : M4C) := by
  rcases lt_trichotomy μ ν with hlt | rfl | hgt
  · have hne : μ ≠ ν := ne_of_lt hlt
    simp only [hne, ↓reduceIte, zero_smul]
    exact gammaE_anticomm_pair hlt
  · simp only [↓reduceIte, gammaE_sq]
    rw [two_smul]
  · have hne : μ ≠ ν := ne_of_gt hgt
    simp only [hne, ↓reduceIte, zero_smul]
    rw [add_comm]
    exact gammaE_anticomm_pair hgt

/-! ## Part 2: Krein Fundamental Symmetry `K = γ_E^0` and Krein Adjoint `Tˣ = K Tᴴ K` -/

def kreinK : M4C := gammaE 0

theorem kreinK_sq : kreinK * kreinK = (1 : M4C) := gammaE_sq 0

theorem kreinK_hermitian : kreinKᴴ = kreinK := gammaE_hermitian 0

/-- Krein adjoint `Tˣ := K Tᴴ K` with respect to the indefinite product `⟨ψ, φ⟩_K = ⟨ψ, K φ⟩`. -/
noncomputable def kreinAdj (T : M4C) : M4C := kreinK * Tᴴ * kreinK

theorem kreinAdj_invol (T : M4C) : kreinAdj (kreinAdj T) = T := by
  unfold kreinAdj
  rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, kreinK_hermitian,
      Matrix.conjTranspose_conjTranspose]
  calc kreinK * (kreinK * (T * kreinK)) * kreinK
      = (kreinK * kreinK) * T * (kreinK * kreinK) := by simp [Matrix.mul_assoc]
    _ = 1 * T * 1 := by rw [kreinK_sq]
    _ = T := by simp

theorem kreinAdj_mul (A B : M4C) : kreinAdj (A * B) = kreinAdj B * kreinAdj A := by
  unfold kreinAdj
  rw [Matrix.conjTranspose_mul]
  calc kreinK * (Bᴴ * Aᴴ) * kreinK
      = kreinK * Bᴴ * (1 * Aᴴ) * kreinK := by simp [Matrix.mul_assoc]
    _ = kreinK * Bᴴ * (kreinK * kreinK * Aᴴ) * kreinK := by rw [kreinK_sq]
    _ = kreinK * Bᴴ * kreinK * (kreinK * Aᴴ * kreinK) := by simp [Matrix.mul_assoc]

/-! ## Part 3: Lorentzian `K`-Morphism Signature Change (`γ_L^0 = γ_E^0`, `γ_L^j = i γ_E^j`) -/

/-- Lorentzian Dirac matrices obtained via the `K`-morphism Wick rotation on spatial indices. -/
def gammaL : Fin 4 → M4C
  | 0 => gammaE 0
  | 1 => Complex.I • gammaE 1
  | 2 => Complex.I • gammaE 2
  | 3 => Complex.I • gammaE 3

private def wickPhase : Fin 4 → ℂ
  | 0 => 1
  | 1 => Complex.I
  | 2 => Complex.I
  | 3 => Complex.I

private lemma gammaL_eq_wickPhase (μ : Fin 4) : gammaL μ = wickPhase μ • gammaE μ := by
  fin_cases μ <;> simp [gammaL, wickPhase]

private lemma wickPhase_sq (μ : Fin 4) : wickPhase μ * wickPhase μ = etaDiag μ := by
  fin_cases μ <;> simp [wickPhase, etaDiag]

/-- **Exact Minkowski Clifford Algebra**: `{γ_L^μ, γ_L^ν} = 2 η^{μν} I₄` with signature `(+,-,-,-)`. -/
theorem gammaL_minkowski_clifford (μ ν : Fin 4) :
    gammaL μ * gammaL ν + gammaL ν * gammaL μ =
      (if μ = ν then (2 : ℂ) * etaDiag μ else 0) • (1 : M4C) := by
  rw [gammaL_eq_wickPhase μ, gammaL_eq_wickPhase ν]
  have hfactor :
      (wickPhase μ • gammaE μ) * (wickPhase ν • gammaE ν) +
      (wickPhase ν • gammaE ν) * (wickPhase μ • gammaE μ) =
      (wickPhase μ * wickPhase ν) • (gammaE μ * gammaE ν + gammaE ν * gammaE μ) := by
    simp only [Matrix.smul_mul, Matrix.mul_smul, smul_smul, smul_add, mul_comm (wickPhase ν)]
  rw [hfactor, gammaE_clifford]
  by_cases h : μ = ν
  · subst h
    simp only [↓reduceIte, smul_smul, wickPhase_sq]
    congr 1
    ring
  · simp [h]

/-- **Exact Krein Self-Adjointness of All 4 Lorentzian Dirac Matrices**:
    `(γ_L^μ)ˣ = K (γ_L^μ)ᴴ K = γ_L^μ` for all `μ ∈ Fin 4`. -/
theorem gammaL_krein_selfAdjoint (μ : Fin 4) : kreinAdj (gammaL μ) = gammaL μ := by
  have hanti : ∀ j : Fin 4, j ≠ 0 → kreinK * gammaE j * kreinK = -gammaE j := by
    intro j hj
    have hcl := gammaE_clifford 0 j
    have hne : (0 : Fin 4) ≠ j := hj.symm
    simp only [hne, ↓reduceIte, zero_smul] at hcl
    have hcomm : kreinK * gammaE j = -(gammaE j * kreinK) := by
      unfold kreinK
      exact eq_neg_of_add_eq_zero_left hcl
    rw [hcomm, neg_mul, Matrix.mul_assoc, kreinK_sq, Matrix.mul_one]
  fin_cases μ
  · unfold kreinAdj gammaL
    change kreinK * kreinKᴴ * kreinK = kreinK
    rw [kreinK_hermitian, kreinK_sq, Matrix.one_mul]
  · unfold kreinAdj gammaL
    rw [Matrix.conjTranspose_smul, gammaE_hermitian 1, Matrix.mul_smul, Matrix.smul_mul,
      hanti 1 (by decide)]
    simp [smul_neg, neg_smul]
  · unfold kreinAdj gammaL
    rw [Matrix.conjTranspose_smul, gammaE_hermitian 2, Matrix.mul_smul, Matrix.smul_mul,
      hanti 2 (by decide)]
    simp [smul_neg, neg_smul]
  · unfold kreinAdj gammaL
    rw [Matrix.conjTranspose_smul, gammaE_hermitian 3, Matrix.mul_smul, Matrix.smul_mul,
      hanti 3 (by decide)]
    simp [smul_neg, neg_smul]

/-- **Dual Signature-Change Trace Theorem**:
    1. Indefinite Lorentzian metric trace: `Tr(γ_L^μ γ_L^ν) = 4 η^{μν}`,
    2. Positive-definite Riemannian trace: `Tr((γ_L^μ)ᴴ γ_L^ν) = 4 δ^{μν}`. -/
theorem gammaL_dual_signature_traces (μ ν : Fin 4) :
    Matrix.trace (gammaL μ * gammaL ν) = (if μ = ν then 4 * etaDiag μ else 0) ∧
    Matrix.trace ((gammaL μ)ᴴ * gammaL ν) = (if μ = ν then (4 : ℂ) else 0) := by
  constructor <;>
  · fin_cases μ <;> fin_cases ν <;>
      simp [gammaL, gammaE, etaDiag, Matrix.trace, Matrix.diag, Matrix.mul_apply,
        Matrix.conjTranspose_apply, Fin.sum_univ_four, Complex.I_mul_I] <;>
      ring

/-! ## Part 4: Twisted Derivation Leibniz Rule & Inner `K`-Twist Equivalence -/

section TwistedCommutator

variable {R : Type*} [Ring R]

/-- Twisted commutator `[D, a]_ρ := D * a - ρ(a) * D` for an endomorphism `ρ : R →+* R`. -/
def twistedComm (ρ : R →+* R) (D a : R) : R := D * a - ρ a * D

/-- **Exact Twisted Leibniz Rule** (Nieuviarts `arXiv:2502.18105v3`, Eq. (2.10)):
    `[D, a * b]_ρ = [D, a]_ρ * b + ρ(a) * [D, b]_ρ`. -/
theorem twistedComm_leibniz (ρ : R →+* R) (D a b : R) :
    twistedComm ρ D (a * b) = twistedComm ρ D a * b + ρ a * twistedComm ρ D b := by
  unfold twistedComm
  rw [map_mul]
  noncomm_ring

/-- **Inner `K`-Twist Equivalence**:
    For any involution `K` (`K * K = 1`), the inner twist `ρ_K(a) = K * a * K` intertwines
    the twisted commutator `[D, a]_{ρ_K}` with the ordinary commutator `[K * D, a]`:
    `K * (D * a - (K * a * K) * D) = (K * D) * a - a * (K * D)`. -/
theorem inner_krein_twist_commutator (K D a : R) (hK : K * K = 1) :
    K * (D * a - (K * a * K) * D) = (K * D) * a - a * (K * D) := by
  rw [mul_sub]
  have h1 : K * (K * a * K * D) = a * (K * D) := by
    calc K * (K * a * K * D)
        = (K * K) * a * (K * D) := by simp [mul_assoc]
      _ = 1 * a * (K * D) := by rw [hK]
      _ = a * (K * D) := by rw [one_mul]
  rw [h1, ← mul_assoc]

end TwistedCommutator

end D0.Spectral.LorentzianTwistedKreinTriple
