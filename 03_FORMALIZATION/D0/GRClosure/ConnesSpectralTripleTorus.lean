import D0.GRClosure.CliffordSpinLorentz
import D0.Bridge.ConnesReconstructionBridge
import D0.Condensed.TorusSpectralPropinquity
import Mathlib.Analysis.Matrix.Normed
import Mathlib.Tactic

/-!
# Finite grading matrices and an algebraic first-order identity

Research draft. The matrices use the signature of `CliffordSpinLorentz`.
The identity for spinors follows from the product rule. The two-point example
at the end shows that these hypotheses admit zero derivations on nonconstant
functions. The separate grid estimate concerns an already specified metric.
A represented algebra, analytic Dirac operator and proof of metric recovery
would still be needed for spectral reconstruction on a torus.
 -/

namespace D0.GRClosure

open Matrix Complex Real
noncomputable section

/-- 4×4 matrix commutator `[A, B] = A * B - B * A`. -/
def mat4Comm (A B : Matrix (Fin 4) (Fin 4) ℂ) : Matrix (Fin 4) (Fin 4) ℂ :=
  A * B - B * A

/-! ### Chirality matrix -/

/-- 4D chirality grading operator `γ₅ = i γ₀ γ₁ γ₂ γ₃`. -/
def gamma5 : Matrix (Fin 4) (Fin 4) ℂ :=
  I • (gamma0 * gamma1 * gamma2 * gamma3)

/-- Involutive even grading: `γ₅² = I₄`. -/
theorem gamma5_sq : gamma5 * gamma5 = 1 := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [gamma5, gamma0, gamma1, gamma2, gamma3, Matrix.mul_apply, Fin.sum_univ_four,
      Complex.I_mul_I]

/-- `γ₅` has zero trace (balanced left- and right-handed spinor sectors). -/
theorem gamma5_trace_zero : gamma5.trace = 0 := by
  simp [gamma5, gamma0, gamma1, gamma2, gamma3, Matrix.trace, Matrix.diag, Fin.sum_univ_four]

private lemma gamma5_anticomm_0 : gamma5 * gamma0 + gamma0 * gamma5 = 0 := by
  ext i j; fin_cases i <;> fin_cases j <;>
    simp [gamma5, gamma0, gamma1, gamma2, gamma3, Complex.I_mul_I]

private lemma gamma5_anticomm_1 : gamma5 * gamma1 + gamma1 * gamma5 = 0 := by
  ext i j; fin_cases i <;> fin_cases j <;>
    simp [gamma5, gamma0, gamma1, gamma2, gamma3, Complex.I_mul_I]

private lemma gamma5_anticomm_2 : gamma5 * gamma2 + gamma2 * gamma5 = 0 := by
  ext i j; fin_cases i <;> fin_cases j <;>
    simp [gamma5, gamma0, gamma1, gamma2, gamma3, Complex.I_mul_I]

private lemma gamma5_anticomm_3 : gamma5 * gamma3 + gamma3 * gamma5 = 0 := by
  ext i j; fin_cases i <;> fin_cases j <;>
    simp [gamma5, gamma0, gamma1, gamma2, gamma3, Complex.I_mul_I]

/-- Connes oddness axiom: `γ₅` anticommutes with every Dirac–Clifford generator `γ_μ`. -/
theorem gamma5_anticomm_diracGamma (μ : Fin 4) :
    gamma5 * diracGamma μ + diracGamma μ * gamma5 = 0 := by
  fin_cases μ
  · exact gamma5_anticomm_0
  · exact gamma5_anticomm_1
  · exact gamma5_anticomm_2
  · exact gamma5_anticomm_3

/-- Connes evenness axiom: `γ₅` commutes with every scalar multiplication `a • I₄`. -/
theorem gamma5_comm_scalar (a : ℂ) :
    mat4Comm gamma5 (a • (1 : Matrix (Fin 4) (Fin 4) ℂ)) = 0 := by
  unfold mat4Comm
  simp

/-! ### Part 2: First-Order Differential Dirac Operator & Connes First-Order Axiom -/

/-- Pointwise Clifford symbol of the commutator `[D, a] = ∑_μ (∂_μ a) γ_μ`. -/
def diracCommSymbol (da : Fin 4 → ℂ) : Matrix (Fin 4) (Fin 4) ℂ :=
  ∑ μ : Fin 4, da μ • diracGamma μ

/-- The Dirac commutator symbol anticommutes with the chirality grading `γ₅`. -/
theorem gamma5_anticomm_diracCommSymbol (da : Fin 4 → ℂ) :
    gamma5 * diracCommSymbol da + diracCommSymbol da * gamma5 = 0 := by
  unfold diracCommSymbol
  rw [Matrix.mul_sum, Matrix.sum_mul, ← Finset.sum_add_distrib]
  apply Finset.sum_eq_zero
  intro μ _
  rw [Matrix.mul_smul, Matrix.smul_mul, ← smul_add, gamma5_anticomm_diracGamma μ, smul_zero]

/-- Pointwise Connes first-order condition: `[diracCommSymbol da, b • I₄] = 0`. -/
theorem diracCommSymbol_comm_scalar (da : Fin 4 → ℂ) (b : ℂ) :
    mat4Comm (diracCommSymbol da) (b • (1 : Matrix (Fin 4) (Fin 4) ℂ)) = 0 := by
  unfold mat4Comm
  simp

/-- Four additive maps with the product rule on a commutative complex algebra. -/
structure DiffAlg4 where
  Carrier : Type
  [commRing : CommRing Carrier]
  [alg : Algebra ℂ Carrier]
  deriv : Fin 4 → Carrier → Carrier
  deriv_add : ∀ μ f g, deriv μ (f + g) = deriv μ f + deriv μ g
  deriv_mul : ∀ μ f g, deriv μ (f * g) = deriv μ f * g + f * deriv μ g

attribute [instance] DiffAlg4.commRing DiffAlg4.alg

/-- Action of the 4D Dirac operator `D = ∑_μ γ_μ ∂_μ` on a 4-component spinor
    `ψ : Fin 4 → A.Carrier`. -/
def diracOp (A : DiffAlg4) (ψ : Fin 4 → A.Carrier) : Fin 4 → A.Carrier :=
  fun i => ∑ μ : Fin 4, ∑ j : Fin 4, (diracGamma μ i j) • A.deriv μ (ψ j)

/-- Pointwise multiplication of a spinor `ψ` by a scalar `a ∈ A.Carrier`. -/
def spinorMul (A : DiffAlg4) (a : A.Carrier) (ψ : Fin 4 → A.Carrier) : Fin 4 → A.Carrier :=
  fun i => a * ψ i

/-- Commutator `[D, a] ψ = D(a ψ) - a D(ψ)`. -/
def diracComm (A : DiffAlg4) (a : A.Carrier) (ψ : Fin 4 → A.Carrier) : Fin 4 → A.Carrier :=
  fun i => diracOp A (spinorMul A a ψ) i - spinorMul A a (diracOp A ψ) i

/-- Exact 0-th order reduction: `[D, a] ψ` equals the purely algebraic multiplication
    `(∑_μ (∂_μ a) γ_μ) ψ` with no derivatives acting on `ψ`. -/
theorem dirac_commutator_is_zeroth_order (A : DiffAlg4) (a : A.Carrier)
    (ψ : Fin 4 → A.Carrier) (i : Fin 4) :
    diracComm A a ψ i =
      ∑ μ : Fin 4, ∑ j : Fin 4, (diracGamma μ i j) • (A.deriv μ a * ψ j) := by
  unfold diracComm diracOp spinorMul
  have h1 : ∀ μ j, (diracGamma μ i j) • A.deriv μ (a * ψ j) =
      (diracGamma μ i j) • (A.deriv μ a * ψ j) +
      a * ((diracGamma μ i j) • A.deriv μ (ψ j)) := by
    intro μ j
    rw [A.deriv_mul, smul_add, Algebra.mul_smul_comm]
  simp_rw [h1, Finset.sum_add_distrib, Finset.mul_sum]
  ring

/-- **Connes First-Order Condition (Exact Operator Theorem)**:
    For every `a, b ∈ A.Carrier` and every spinor `ψ`, `[[D, a], b] ψ = 0`. -/
theorem connes_first_order_exact (A : DiffAlg4) (a b : A.Carrier)
    (ψ : Fin 4 → A.Carrier) :
    (fun i => diracComm A a (spinorMul A b ψ) i - spinorMul A b (diracComm A a ψ) i) = 0 := by
  ext i
  rw [dirac_commutator_is_zeroth_order, spinorMul, dirac_commutator_is_zeroth_order]
  simp only [Pi.zero_apply, spinorMul, Finset.mul_sum]
  have hterm : ∀ μ j, (diracGamma μ i j) • (A.deriv μ a * (b * ψ j)) =
      b * ((diracGamma μ i j) • (A.deriv μ a * ψ j)) := by
    intro μ j
    rw [Algebra.mul_smul_comm]
    congr 1
    ring
  simp_rw [hterm]
  exact sub_self _

/-! ### Frobenius bound for the finite symbol -/

local instance : NormedRing (Matrix (Fin 4) (Fin 4) ℂ) := Matrix.frobeniusNormedRing
local instance : NormedSpace ℂ (Matrix (Fin 4) (Fin 4) ℂ) := Matrix.frobeniusNormedSpace

/-- The bound concerns the symbol for a supplied tuple of four coefficients. -/
theorem norm_diracCommSymbol_le (da : Fin 4 → ℂ) (M : ℝ)
    (hM : ∀ μ : Fin 4, ‖da μ‖ ≤ M) :
    ‖diracCommSymbol da‖ ≤ M * ∑ μ : Fin 4, ‖diracGamma μ‖ := by
  unfold diracCommSymbol
  calc ‖∑ μ : Fin 4, da μ • diracGamma μ‖
      ≤ ∑ μ : Fin 4, ‖da μ • diracGamma μ‖ := norm_sum_le _ _
    _ = ∑ μ : Fin 4, ‖da μ‖ * ‖diracGamma μ‖ := by
        apply Finset.sum_congr rfl
        intro μ _
        exact norm_smul (da μ) (diracGamma μ)
    _ ≤ ∑ μ : Fin 4, M * ‖diracGamma μ‖ := by
        apply Finset.sum_le_sum
        intro μ _
        exact mul_le_mul_of_nonneg_right (hM μ) (norm_nonneg _)
    _ = M * ∑ μ : Fin 4, ‖diracGamma μ‖ := (Finset.mul_sum _ _ _).symm

/-! ### Substitution of two local propositions into a conditional interface -/

/-- The local name refers only to the five propositions written below. -/
def Torus4SpectralTripleAxioms : Prop :=
  (gamma5 * gamma5 = 1) ∧
  (gamma5.trace = 0) ∧
  (∀ μ : Fin 4, gamma5 * diracGamma μ + diracGamma μ * gamma5 = 0) ∧
  (∀ (A : DiffAlg4) (a b : A.Carrier) (ψ : Fin 4 → A.Carrier),
    (fun i => diracComm A a (spinorMul A b ψ) i - spinorMul A b (diracComm A a ψ) i) = 0) ∧
  (∀ (da : Fin 4 → ℂ) (M : ℝ), (∀ μ, ‖da μ‖ ≤ M) →
    ‖diracCommSymbol da‖ ≤ M * ∑ μ : Fin 4, ‖diracGamma μ‖)

theorem torus4SpectralTripleAxioms_proved : Torus4SpectralTripleAxioms :=
  ⟨gamma5_sq, gamma5_trace_zero, gamma5_anticomm_diracGamma,
   connes_first_order_exact, norm_diracCommSymbol_le⟩

/-- Constancy at zero supplied bound and the ambient grid estimate. -/
def Torus4MetricCompatibility : Prop :=
  (∀ (f : D0.Condensed.TorusLipFn),
    f.lipConst = 0 → ∀ x y : Fin 4 → ℝ, f.toFun (D0.Condensed.torus4Point x) =
      f.toFun (D0.Condensed.torus4Point y)) ∧
  (∀ (x : Fin 4 → ℝ) (L : ℕ), 0 < L →
    ∃ k : Fin 4 → Fin L, dist (D0.Condensed.torus4Point x) (D0.Condensed.grid4 L k) ≤
      Real.pi / (L : ℝ))

theorem torus4MetricCompatibility_proved : Torus4MetricCompatibility :=
  ⟨fun f h0 => D0.Condensed.const_of_lip_zero f h0,
   fun x _ hL => D0.Condensed.torus4_grid_hausdorff_reach x hL⟩

/-- Both propositions and both proofs are supplied here. -/
def connesReconstruction_torus4_witness : D0.Bridge.ConnesReconstruction where
  d0FiniteSpectralTriple := Torus4SpectralTripleAxioms
  metricEqualsSpectrum := Torus4MetricCompatibility
  d0Witness := torus4SpectralTripleAxioms_proved
  cited := torus4MetricCompatibility_proved

theorem connesReconstruction_torus4_closed :
    Torus4SpectralTripleAxioms ∧ Torus4MetricCompatibility :=
  D0.Bridge.connes_reconstruction_conditional connesReconstruction_torus4_witness

/-! ### Double commutator for an assumed second-order product rule -/

/-- A second-order differential operator `Δ` on a commutative ring (e.g. the Laplacian `∂²`)
    satisfying the second-order Leibniz identity `Δ(a·b) = (Δ a)b + 2(∂a)(∂b) + a(Δ b)`. -/
structure SecondOrderOp (R : Type*) [CommRing R] where
  deriv : R → R
  lap : R → R
  deriv_one : deriv 1 = 0
  lap_one : lap 1 = 0
  lap_mul : ∀ a b : R, lap (a * b) = lap a * b + 2 * deriv a * deriv b + a * lap b

/-- Double commutator `[[Δ, a], b](1)` for a second-order operator `Δ`. -/
def doubleCommAtOne {R : Type*} [CommRing R] (O : SecondOrderOp R) (a b : R) : R :=
  (O.lap (a * (b * 1)) - a * O.lap (b * 1)) - b * (O.lap (a * 1) - a * O.lap 1)

/-- Exact identity: for any second-order operator `Δ`, `[[Δ, a], b](1) = 2 (∂a)(∂b)`. -/
theorem second_order_doubleComm_eq {R : Type*} [CommRing R] (O : SecondOrderOp R) (a b : R) :
    doubleCommAtOne O a b = 2 * O.deriv a * O.deriv b := by
  unfold doubleCommAtOne
  rw [mul_one, mul_one, O.lap_mul a b, O.lap_one]
  ring

/-- The defect is nonzero when both specified derivative values are nonzero. -/
theorem second_order_violates_connes_first_order (O : SecondOrderOp ℂ) (a b : ℂ)
    (ha : O.deriv a ≠ 0) (hb : O.deriv b ≠ 0) :
    doubleCommAtOne O a b ≠ 0 := by
  rw [second_order_doubleComm_eq]
  have h2 : (2 : ℂ) ≠ 0 := by norm_num
  exact mul_ne_zero (mul_ne_zero h2 ha) hb

/-! ### A first-order example that loses the distinction between two points -/

/-- Functions on two points with all four derivations set to zero. -/
def silentDiffAlg : DiffAlg4 where
  Carrier := Fin 2 → ℂ
  deriv := fun _ _ => 0
  deriv_add := by intros; simp
  deriv_mul := by intros; simp

/-- The observable separates the points, yet its commutator vanishes on every spinor. -/
theorem nonconstant_zero_commutator :
    ∃ a : Fin 2 → ℂ, a 0 ≠ a 1 ∧
      ∀ ψ : Fin 4 → silentDiffAlg.Carrier, diracComm silentDiffAlg a ψ = 0 := by
  refine ⟨fun j => if j = 0 then 0 else 1, by simp, ?_⟩
  intro ψ
  funext i
  rw [dirac_commutator_is_zeroth_order]
  have hd (μ : Fin 4) (a : silentDiffAlg.Carrier) : silentDiffAlg.deriv μ a = 0 := rfl
  apply Finset.sum_eq_zero
  intro μ _
  apply Finset.sum_eq_zero
  intro j _
  rw [hd, zero_mul, smul_zero]

end

end D0.GRClosure
