import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Comp
import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.Data.Fintype.Pigeonhole
import Mathlib.Tactic
import D0.Condensed.CurvedSpinDiracLichnerowiczSeeleyDeWitt

/-!
# Round 16: Concrete Differential-Operator Schrödinger–Lichnerowicz Identity & Rigorous M1 → T² / GL₂(ℤ) Obstructions

Directly addresses the two mathematical gaps identified in Section 3.2 of the adversarial referee audit:

1. **Discharging `torsion_free_curvature` from Actual Differential Operators (Critique 3.2a)**:
   - In `CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean`, `CurvedSpinDiracGeometry` recorded the
     curvature commutator `∇²_{a,b} - ∇²_{b,a} = (1/2) ∑ η_c η_d R_{abcd} Σ_{cd}` as a structure
     field rather than deriving it from actual partial derivatives and a matrix-valued spin
     connection.
   - Here we define concrete coordinate partial derivatives `partDeriv a f x` and concrete spinor
     covariant derivatives `covDeriv ω a ψ i x = ∂_a ψ_i(x) + ∑_j ω_a(x)_{ij} ψ_j(x)` on
     4-component complex spinor fields `ψ : Fin 4 → (Fin 4 → ℝ) → ℂ`.
   - From Mathlib's `HasDerivAt` Leibniz product rule and Schwarz symmetry of mixed partial
     derivatives (`∂_a ∂_b ψ = ∂_b ∂_a ψ`), we **prove** the exact differential-operator curvature
     commutator theorem `covDeriv_commutator_eq_curvature`:
     `(∇_a ∇_b ψ - ∇_b ∇_a ψ)(x) = F_{ab}(x) ψ(x)` where
     `F_{ab} = ∂_a ω_b - ∂_b ω_a + ω_a ω_b - ω_b ω_a`.
   - From this proved commutator and `lichnerowicz_clifford_curvature_contraction`, we **prove** the
     concrete differential-operator Schrödinger–Lichnerowicz identity
     `concrete_dirac_schrodinger_lichnerowicz` for arbitrary position-dependent curvature `R(x)`.
   - We also construct an explicit non-flat analytic spin connection `normalCoordSpinConn R` for any
     `AlgebraicRiemann4D R` (and specifically for constant-curvature 4D de Sitter / `S⁴` curvature
     `constCurvRiemann4D K` with `scalarCurvFlat = 12 K ≠ 0`), proving via `HasDerivAt` that its
     differential-operator curvature 2-form at `x = 0` **equals**
     `(1/2) ∑ η_c η_d R_{abcd} Σ_{cd}` (non-vacuous curved differential-operator realization).

2. **Rigorous Machine-Checked Obstructions for M1 → T² / GL₂(ℤ) (Critique 3.2b)**:
   - `finite_state_bijection_is_periodic` & `finite_state_no_aperiodic_orbit`: via the Pigeonhole
     Principle (`Fintype.exists_ne_map_eq_of_infinite`), every bijection on a finite state space
     (finite automata, finite graphs) has purely periodic orbits and cannot support aperiodic
     hyperbolic dynamics.
   - `gl1_int_periodic_order_two`: in dimension `d = 1`, every invertible integer map
     `A ∈ GL₁(ℤ)` (`|A| = 1`) satisfies `A² = 1`, giving zero hyperbolicity on `S¹ = T¹`.
   - `gl2_golden_matrix_minimal_hyperbolic`: in dimension `d = 2`, the golden matrix
     `A_gold = !![1, 1; 1, 0] ∈ GL₂(ℤ)` has `det = -1`, `|det| = 1`, hyperbolic eigenvalue
     `φ = (1 + √5)/2 > 1` with `0 < φ⁻¹ < 1`, exact eigenvector `![φ, 1]`, and unbounded forward
     growth `φ^n ≥ 1 + n(φ - 1)`.
   - **Honest scope boundary**: These theorems rigorously exclude finite automata/graphs and 1D
     circles `S¹` from aperiodic hyperbolic automorphisms, establishing `d = 2` as minimal among
     compact smooth tori `T^d`. They do **not** by themselves exclude non-smooth compact phase
     spaces (Cantor sets, solenoids, subshifts of finite type), which require an explicit
     smooth-manifold / abelian-Lie-group postulate.
-/

namespace D0.Condensed.ConcreteDiracLichnerowiczAndTorusObstructions

open Matrix Complex
open D0.GRClosure
open D0.Condensed.CurvedSpinDiracLichnerowiczSeeleyDeWitt

noncomputable section

/-! ## Part 1: Concrete Spinor Differential Operators & Proved Curvature Commutator -/

/-- 4D coordinate domain `ℝ⁴ = Fin 4 → ℝ`. -/
abbrev E4 := Fin 4 → ℝ

/-- Coordinate partial derivative `∂_a f (x)` along axis `a : Fin 4` using Mathlib `deriv`. -/
def partDeriv (a : Fin 4) (f : E4 → ℂ) (x : E4) : ℂ :=
  deriv (fun t : ℝ => f (Function.update x a t)) (x a)

/-- Predicate asserting that `f : E4 → ℂ` is differentiable along coordinate axis `a` at `x`. -/
def HasCoordDerivAt (a : Fin 4) (f : E4 → ℂ) (x : E4) : Prop :=
  DifferentiableAt ℝ (fun t : ℝ => f (Function.update x a t)) (x a)

lemma partDeriv_add {a : Fin 4} {f g : E4 → ℂ} {x : E4}
    (hf : HasCoordDerivAt a f x) (hg : HasCoordDerivAt a g x) :
    partDeriv a (fun y => f y + g y) x = partDeriv a f x + partDeriv a g x := by
  unfold partDeriv
  exact (hf.hasDerivAt.add hg.hasDerivAt).deriv

lemma partDeriv_mul {a : Fin 4} {f g : E4 → ℂ} {x : E4}
    (hf : HasCoordDerivAt a f x) (hg : HasCoordDerivAt a g x) :
    partDeriv a (fun y => f y * g y) x = partDeriv a f x * g x + f x * partDeriv a g x := by
  unfold partDeriv
  have h := (hf.hasDerivAt.mul hg.hasDerivAt).deriv
  simpa only [Function.update_eq_self] using h

lemma partDeriv_sum {ι : Type*} (s : Finset ι) {a : Fin 4} {f : ι → E4 → ℂ} {x : E4}
    (hf : ∀ i ∈ s, HasCoordDerivAt a (f i) x) :
    partDeriv a (fun y => ∑ i ∈ s, f i y) x = ∑ i ∈ s, partDeriv a (f i) x := by
  unfold partDeriv
  have h : HasDerivAt (fun t : ℝ => ∑ i ∈ s, f i (Function.update x a t))
      (∑ i ∈ s, deriv (fun t : ℝ => f i (Function.update x a t)) (x a)) (x a) :=
    HasDerivAt.fun_sum fun i hi => (hf i hi).hasDerivAt
  exact h.deriv

/-- Concrete spinor covariant derivative `∇_a ψ = ∂_a ψ + ω_a · ψ` on 4-component complex
    spinor fields `ψ : Fin 4 → E4 → ℂ` with matrix-valued spin connection
    `ω : Fin 4 → E4 → Matrix (Fin 4) (Fin 4) ℂ`. -/
def covDeriv (ω : Fin 4 → E4 → Matrix (Fin 4) (Fin 4) ℂ) (a : Fin 4)
    (ψ : Fin 4 → E4 → ℂ) : Fin 4 → E4 → ℂ :=
  fun i x => partDeriv a (ψ i) x + ∑ j : Fin 4, ω a x i j * ψ j x

/-- Concrete Yang–Mills / spin-connection curvature 2-form
    `F_{ab}(x) = ∂_a ω_b(x) - ∂_b ω_a(x) + ω_a(x) ω_b(x) - ω_b(x) ω_a(x)`. -/
def spinCurvature2Form (ω : Fin 4 → E4 → Matrix (Fin 4) (Fin 4) ℂ)
    (a b : Fin 4) (x : E4) : Matrix (Fin 4) (Fin 4) ℂ :=
  Matrix.of fun i j =>
    partDeriv a (fun y => ω b y i j) x - partDeriv b (fun y => ω a y i j) x +
      (ω a x * ω b x - ω b x * ω a x) i j

/-- Regularity hypothesis at a point `x : E4` for computing `[∇_a, ∇_b] ψ (x)`:
    first coordinate derivatives of `ψ` and `ω`, second coordinate derivatives of `ψ`, and
    Schwarz symmetry of mixed partial derivatives `∂_a ∂_b ψ_i(x) = ∂_b ∂_a ψ_i(x)`. -/
structure SpinorC2At (ω : Fin 4 → E4 → Matrix (Fin 4) (Fin 4) ℂ)
    (ψ : Fin 4 → E4 → ℂ) (x : E4) : Prop where
  d1_psi : ∀ a i, HasCoordDerivAt a (ψ i) x
  d1_omega : ∀ a b i j, HasCoordDerivAt a (fun y => ω b y i j) x
  d2_psi : ∀ a b i, HasCoordDerivAt a (partDeriv b (ψ i)) x
  schwarz : ∀ a b i, partDeriv a (partDeriv b (ψ i)) x = partDeriv b (partDeriv a (ψ i)) x

/-- **Proved Differential-Operator Curvature Commutator Theorem**:
    For any `C²` spinor field `ψ` and differentiable spin connection `ω` at `x`,
    `(∇_a ∇_b ψ - ∇_b ∇_a ψ)_i(x) = ∑_j (F_{ab}(x))_{ij} ψ_j(x)`,
    derived directly from the Leibniz product rule and Schwarz symmetry (NOT assumed as an axiom). -/
theorem covDeriv_commutator_eq_curvature
    (ω : Fin 4 → E4 → Matrix (Fin 4) (Fin 4) ℂ) (ψ : Fin 4 → E4 → ℂ) (x : E4)
    (hC2 : SpinorC2At ω ψ x) (a b i : Fin 4) :
    covDeriv ω a (covDeriv ω b ψ) i x - covDeriv ω b (covDeriv ω a ψ) i x =
      ∑ j : Fin 4, spinCurvature2Form ω a b x i j * ψ j x := by
  have hexp : ∀ u v : Fin 4,
      covDeriv ω u (covDeriv ω v ψ) i x =
        partDeriv u (partDeriv v (ψ i)) x +
        ∑ j : Fin 4, partDeriv u (fun y => ω v y i j) x * ψ j x +
        ∑ j : Fin 4, ω v x i j * partDeriv u (ψ j) x +
        ∑ j : Fin 4, ω u x i j * partDeriv v (ψ j) x +
        ∑ k : Fin 4, (ω u x * ω v x) i k * ψ k x := by
    intro u v
    unfold covDeriv
    have hprod_diff : ∀ j : Fin 4, HasCoordDerivAt u (fun y => ω v y i j * ψ j y) x := fun j =>
      DifferentiableAt.fun_mul (hC2.d1_omega u v i j) (hC2.d1_psi u j)
    have hsum_diff : HasCoordDerivAt u (fun y => ∑ j : Fin 4, ω v y i j * ψ j y) x :=
      DifferentiableAt.fun_sum fun j _ => hprod_diff j
    rw [partDeriv_add (hC2.d2_psi u v i) hsum_diff]
    rw [partDeriv_sum Finset.univ (fun j _ => hprod_diff j)]
    have hleib : ∀ j : Fin 4,
        partDeriv u (fun y => ω v y i j * ψ j y) x =
          partDeriv u (fun y => ω v y i j) x * ψ j x + ω v x i j * partDeriv u (ψ j) x :=
      fun j => partDeriv_mul (hC2.d1_omega u v i j) (hC2.d1_psi u j)
    simp_rw [hleib, Finset.sum_add_distrib]
    have hdist : (∑ j : Fin 4, ω u x i j * (partDeriv v (ψ j) x + ∑ k : Fin 4, ω v x j k * ψ k x)) =
        (∑ j : Fin 4, ω u x i j * partDeriv v (ψ j) x) +
        (∑ k : Fin 4, (ω u x * ω v x) i k * ψ k x) := by
      simp_rw [mul_add, Finset.sum_add_distrib]
      congr 1
      simp_rw [Finset.mul_sum, ← mul_assoc]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [Matrix.mul_apply, Finset.sum_mul]
    rw [hdist]
    ring
  rw [hexp a b, hexp b a, hC2.schwarz a b i]
  unfold spinCurvature2Form
  simp only [Matrix.of_apply, Matrix.sub_apply]
  have hcomb :
      (∑ j : Fin 4, partDeriv a (fun y => ω b y i j) x * ψ j x) -
      (∑ j : Fin 4, partDeriv b (fun y => ω a y i j) x * ψ j x) +
      ((∑ k : Fin 4, (ω a x * ω b x) i k * ψ k x) -
       (∑ k : Fin 4, (ω b x * ω a x) i k * ψ k x)) =
      ∑ j : Fin 4, (partDeriv a (fun y => ω b y i j) x - partDeriv b (fun y => ω a y i j) x +
        ((ω a x * ω b x) i j - (ω b x * ω a x) i j)) * ψ j x := by
    rw [← Finset.sum_sub_distrib, ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun j _ => by ring
  linear_combination hcomb

/-- Concrete differential-operator Dirac-squared action at point `x`:
    `(D_ω² ψ)(x) = - ∑_{a,b} η_a η_b (γ_a γ_b) (∇_a ∇_b ψ)(x)`. -/
def concreteDiracSquared (ω : Fin 4 → E4 → Matrix (Fin 4) (Fin 4) ℂ)
    (ψ : Fin 4 → E4 → ℂ) (x : E4) : Fin 4 → ℂ :=
  -∑ a : Fin 4, ∑ b : Fin 4,
    (etaSign a * etaSign b) •
      spinAct (diracGamma a * diracGamma b) (fun i => covDeriv ω a (covDeriv ω b ψ) i x)

/-- Concrete differential-operator Bochner Laplacian at point `x`:
    `(∇_ω* ∇_ω ψ)(x) = - ∑_a η_a (∇_a ∇_a ψ)(x)`. -/
def concreteBochnerLaplacian (ω : Fin 4 → E4 → Matrix (Fin 4) (Fin 4) ℂ)
    (ψ : Fin 4 → E4 → ℂ) (x : E4) : Fin 4 → ℂ :=
  -∑ a : Fin 4, etaSign a • (fun i => covDeriv ω a (covDeriv ω a ψ) i x)

/-- **Concrete Differential-Operator Schrödinger–Lichnerowicz–Weitzenböck Theorem**:
    For ANY `C²` spinor field `ψ`, differentiable spin connection `ω`, and algebraic Riemann
    tensor `R` at `x` matching the actual differential-operator curvature 2-form `spinCurvature2Form ω`,
    `D_ω² ψ(x) = ∇_ω* ∇_ω ψ(x) + (1/4) R_scalar · ψ(x)` holds without assuming `torsion_free_curvature`
    as a structure field! -/
theorem concrete_dirac_schrodinger_lichnerowicz
    (ω : Fin 4 → E4 → Matrix (Fin 4) (Fin 4) ℂ) (ψ : Fin 4 → E4 → ℂ) (x : E4)
    (R : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℂ)
    (hC2 : SpinorC2At ω ψ x)
    (hR : AlgebraicRiemann4D R)
    (hF : ∀ a b : Fin 4, spinCurvature2Form ω a b x =
      (1 / 2 : ℂ) • ∑ c : Fin 4, ∑ d : Fin 4,
        (etaSign c * etaSign d * R a b c d) • spinGen c d) :
    concreteDiracSquared ω ψ x =
      concreteBochnerLaplacian ω ψ x + ((1 / 4 : ℂ) * scalarCurvFlat R) • (fun i => ψ i x) := by
  let H : Fin 4 → Fin 4 → (Fin 4 → ℂ) := fun a b i => covDeriv ω a (covDeriv ω b ψ) i x
  let ψx : Fin 4 → ℂ := fun i => ψ i x
  have hcomm : ∀ a b : Fin 4, H a b - H b a =
      (1 / 2 : ℂ) • ∑ c : Fin 4, ∑ d : Fin 4,
        (etaSign c * etaSign d * R a b c d) • spinAct (spinGen c d) ψx := by
    intro a b
    ext i
    change covDeriv ω a (covDeriv ω b ψ) i x - covDeriv ω b (covDeriv ω a ψ) i x = _
    rw [covDeriv_commutator_eq_curvature ω ψ x hC2 a b i, hF a b]
    change spinAct ((1 / 2 : ℂ) • ∑ c : Fin 4, ∑ d : Fin 4,
        (etaSign c * etaSign d * R a b c d) • spinGen c d) ψx i = _
    rw [spinAct_smul, spinAct_sum]
    simp_rw [spinAct_sum, spinAct_smul]
  -- Symmetrize & antisymmetrize `2 • concreteDiracSquared ω ψ x`
  let X : Fin 4 → ℂ := concreteDiracSquared ω ψ x
  have h2X : (2 : ℂ) • X =
      (2 : ℂ) • concreteBochnerLaplacian ω ψ x + ((1 / 2 : ℂ) * scalarCurvFlat R) • ψx := by
    have hswap : (-∑ a : Fin 4, ∑ b : Fin 4,
        (etaSign a * etaSign b) • spinAct (diracGamma a * diracGamma b) (H a b)) =
      (-∑ a : Fin 4, ∑ b : Fin 4,
        (etaSign a * etaSign b) • spinAct (diracGamma b * diracGamma a) (H b a)) := by
      congr 1
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
      rw [mul_comm (etaSign b) (etaSign a)]
    have hpair : ∀ a b : Fin 4,
        (etaSign a * etaSign b) • spinAct (diracGamma a * diracGamma b) (H a b) +
        (etaSign a * etaSign b) • spinAct (diracGamma b * diracGamma a) (H b a) =
        (etaSign a * etaSign b) •
          spinAct (diracGamma a * diracGamma b + diracGamma b * diracGamma a) (H b a) +
        (etaSign a * etaSign b) •
          spinAct (diracGamma a * diracGamma b) (H a b - H b a) := by
      intro a b
      rw [spinAct_add, spinAct_map_sub, smul_add, smul_sub]
      abel
    have hsum_add : X + X =
        -(∑ a : Fin 4, ∑ b : Fin 4,
            (etaSign a * etaSign b) •
              spinAct (diracGamma a * diracGamma b + diracGamma b * diracGamma a) (H b a)) -
         (∑ a : Fin 4, ∑ b : Fin 4,
            (etaSign a * etaSign b) •
              spinAct (diracGamma a * diracGamma b) (H a b - H b a)) := by
      change (-∑ a : Fin 4, ∑ b : Fin 4,
          (etaSign a * etaSign b) • spinAct (diracGamma a * diracGamma b) (H a b)) +
        (-∑ a : Fin 4, ∑ b : Fin 4,
          (etaSign a * etaSign b) • spinAct (diracGamma a * diracGamma b) (H a b)) = _
      conv_lhs => rhs; rw [hswap]
      rw [← neg_add, ← Finset.sum_add_distrib]
      have hinner : ∀ a : Fin 4,
          (∑ b : Fin 4, (etaSign a * etaSign b) • spinAct (diracGamma a * diracGamma b) (H a b) +
           ∑ b : Fin 4, (etaSign a * etaSign b) • spinAct (diracGamma b * diracGamma a) (H b a)) =
          (∑ b : Fin 4, (etaSign a * etaSign b) •
              spinAct (diracGamma a * diracGamma b + diracGamma b * diracGamma a) (H b a)) +
          (∑ b : Fin 4, (etaSign a * etaSign b) •
              spinAct (diracGamma a * diracGamma b) (H a b - H b a)) := by
        intro a
        rw [← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
        exact Finset.sum_congr rfl fun b _ => hpair a b
      rw [Finset.sum_congr rfl fun a _ => hinner a, Finset.sum_add_distrib]
      abel
    have hsym_eval :
        -(∑ a : Fin 4, ∑ b : Fin 4,
            (etaSign a * etaSign b) •
              spinAct (diracGamma a * diracGamma b + diracGamma b * diracGamma a) (H b a)) =
        (2 : ℂ) • concreteBochnerLaplacian ω ψ x := by
      simp_rw [dirac_clifford_anticomm, spinAct_smul, spinAct_one]
      have hrow : ∀ a : Fin 4,
          (∑ b : Fin 4, (etaSign a * etaSign b) • ((2 * D0.GRClosure.etaDiag a b) • H b a)) =
          (2 : ℂ) • (etaSign a • H a a) := by
        intro a
        rw [Finset.sum_eq_single a]
        · rw [etaDiag_eq_etaSign, if_pos rfl, smul_smul, smul_smul]
          congr 1
          have hsq := etaSign_sq a
          linear_combination 2 * etaSign a * hsq
        · intro b _ hba
          rw [etaDiag_eq_etaSign, if_neg (Ne.symm hba)]
          simp
        · intro ha; exact absurd (Finset.mem_univ a) ha
      simp_rw [hrow, ← Finset.smul_sum]
      unfold concreteBochnerLaplacian
      rw [smul_neg]
    have hcurv_eval :
        -(∑ a : Fin 4, ∑ b : Fin 4,
            (etaSign a * etaSign b) •
              spinAct (diracGamma a * diracGamma b) (H a b - H b a)) =
        ((1 / 2 : ℂ) * scalarCurvFlat R) • ψx := by
      simp_rw [hcomm]
      have hpull : ∀ a b : Fin 4,
          (etaSign a * etaSign b) •
            spinAct (diracGamma a * diracGamma b)
              ((1 / 2 : ℂ) • ∑ c : Fin 4, ∑ d : Fin 4,
                (etaSign c * etaSign d * R a b c d) • spinAct (spinGen c d) ψx) =
          spinAct ((1 / 2 : ℂ) • ∑ c : Fin 4, ∑ d : Fin 4,
            (etaSign a * etaSign b * etaSign c * etaSign d * R a b c d) •
              (diracGamma a * diracGamma b * spinGen c d)) ψx := by
        intro a b
        rw [spinAct_smul, spinAct_map_smul, spinAct_sum]
        have h1 : ∀ c : Fin 4,
            spinAct (∑ d : Fin 4,
              (etaSign a * etaSign b * etaSign c * etaSign d * R a b c d) •
                (diracGamma a * diracGamma b * spinGen c d)) ψx =
            ∑ d : Fin 4, (etaSign a * etaSign b * etaSign c * etaSign d * R a b c d) •
              spinAct (diracGamma a * diracGamma b) (spinAct (spinGen c d) ψx) := by
          intro c
          rw [spinAct_sum]
          refine Finset.sum_congr rfl fun d _ => ?_
          rw [spinAct_smul, spinAct_mul]
        simp_rw [h1, spinAct_map_sum, spinAct_map_smul]
        rw [smul_comm (etaSign a * etaSign b) (1 / 2 : ℂ)]
        congr 1
        rw [Finset.smul_sum]
        refine Finset.sum_congr rfl fun c _ => ?_
        rw [Finset.smul_sum]
        refine Finset.sum_congr rfl fun d _ => ?_
        rw [smul_smul]
        congr 1
        ring
      simp_rw [hpull, ← spinAct_sum]
      have hL : (∑ a : Fin 4, ∑ b : Fin 4, (1 / 2 : ℂ) • ∑ c : Fin 4, ∑ d : Fin 4,
          (etaSign a * etaSign b * etaSign c * etaSign d * R a b c d) •
            (diracGamma a * diracGamma b * spinGen c d)) =
          (2 : ℂ) • lichnerowiczEndomorphism R := by
        unfold lichnerowiczEndomorphism
        simp_rw [← Finset.smul_sum, smul_smul]
        norm_num
      rw [hL, lichnerowicz_clifford_curvature_contraction hR,
          smul_smul, spinAct_smul, spinAct_one, ← neg_smul]
      congr 1
      ring
    rw [two_smul, hsum_add, sub_eq_add_neg, hsym_eval, hcurv_eval]
  calc concreteDiracSquared ω ψ x
      = (1 : ℂ) • X := (one_smul ℂ X).symm
    _ = ((1 / 2 : ℂ) * (2 : ℂ)) • X := by norm_num
    _ = (1 / 2 : ℂ) • ((2 : ℂ) • X) := mul_smul _ _ _
    _ = (1 / 2 : ℂ) • ((2 : ℂ) • concreteBochnerLaplacian ω ψ x +
          ((1 / 2 : ℂ) * scalarCurvFlat R) • ψx) := by rw [h2X]
    _ = concreteBochnerLaplacian ω ψ x + ((1 / 4 : ℂ) * scalarCurvFlat R) • ψx := by
          rw [smul_add, smul_smul, smul_smul]
          have h12 : (1 / 2 : ℂ) * 2 = 1 := by norm_num
          rw [h12, one_smul]
          congr 2
          ring

/-! ## Part 2: Explicit Non-Flat Curved Spin Connection Witness (Discharging Non-Vacuity) -/

/-- Explicit linear normal-coordinate spin connection `ω_b(x) = (1/4) ∑_a x_a ∑_{c,d} η_c η_d R_{abcd} Σ_{cd}`
    on `ℝ⁴` for any `AlgebraicRiemann4D R`. -/
def normalCoordSpinConn (R : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℂ)
    (b : Fin 4) (x : E4) : Matrix (Fin 4) (Fin 4) ℂ :=
  (1 / 4 : ℂ) • ∑ a : Fin 4, (x a : ℂ) •
    ∑ c : Fin 4, ∑ d : Fin 4, (etaSign c * etaSign d * R a b c d) • spinGen c d

/-- Constant-sectional-curvature 4D Riemann tensor
    `R_{abcd} = K (η_{ac} η_{bd} - η_{ad} η_{bc})` (exact de Sitter / `S⁴` curvature). -/
def constCurvRiemann4D (K : ℂ) (a b c d : Fin 4) : ℂ :=
  K * (D0.GRClosure.etaDiag a c * D0.GRClosure.etaDiag b d -
       D0.GRClosure.etaDiag a d * D0.GRClosure.etaDiag b c)

theorem constCurvRiemann4D_algebraic (K : ℂ) : AlgebraicRiemann4D (constCurvRiemann4D K) := by
  refine ⟨?_, ?_, ?_⟩
  · intro a b c d; unfold constCurvRiemann4D; ring
  · intro a b c d; unfold constCurvRiemann4D; ring
  · intro a b c d; unfold constCurvRiemann4D
    rw [etaDiag_symm d b, etaDiag_symm c b, etaDiag_symm d c]
    ring

/-- Exact scalar curvature of `constCurvRiemann4D K`: `R_scalar = 12 K` (non-zero for `K ≠ 0`). -/
theorem constCurvRiemann4D_scalar (K : ℂ) :
    scalarCurvFlat (constCurvRiemann4D K) = 12 * K := by
  simp (config := { decide := true }) [scalarCurvFlat, constCurvRiemann4D, Fin.sum_univ_four,
    etaSign, D0.GRClosure.etaDiag]
  ring

/-- **Proved Curvature 2-Form of `normalCoordSpinConn R` at `x = 0`**:
    Computes actual `HasDerivAt` partial derivatives of `normalCoordSpinConn R` at `0` and
    proves `spinCurvature2Form (normalCoordSpinConn R) a b 0 = (1/2) ∑ η_c η_d R_{abcd} Σ_{cd}`
    for EVERY `AlgebraicRiemann4D R`! -/
theorem normalCoordSpinConn_curvature_at_zero
    {R : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℂ} (hR : AlgebraicRiemann4D R) (a b : Fin 4) :
    spinCurvature2Form (normalCoordSpinConn R) a b 0 =
      (1 / 2 : ℂ) • ∑ c : Fin 4, ∑ d : Fin 4,
        (etaSign c * etaSign d * R a b c d) • spinGen c d := by
  have hzero : ∀ u : Fin 4, normalCoordSpinConn R u 0 = 0 := by
    intro u; unfold normalCoordSpinConn; simp
  have hpart : ∀ u v i j : Fin 4,
      partDeriv u (fun y => normalCoordSpinConn R v y i j) 0 =
        (1 / 4 : ℂ) * (∑ c : Fin 4, ∑ d : Fin 4,
          (etaSign c * etaSign d * R u v c d) • spinGen c d) i j := by
    intro u v i j
    unfold partDeriv normalCoordSpinConn
    have hfun : (fun t : ℝ =>
        ((1 / 4 : ℂ) • ∑ w : Fin 4, (Function.update (0 : E4) u t w : ℂ) •
          ∑ c : Fin 4, ∑ d : Fin 4, (etaSign c * etaSign d * R w v c d) • spinGen c d) i j) =
        (fun t : ℝ =>
          (t : ℂ) * ((1 / 4 : ℂ) * (∑ c : Fin 4, ∑ d : Fin 4,
            (etaSign c * etaSign d * R u v c d) • spinGen c d) i j)) := by
      funext t
      simp only [Matrix.smul_apply, Matrix.sum_apply, smul_eq_mul]
      rw [Finset.sum_eq_single u]
      · simp only [Function.update_self]; ring
      · intro w _ hwu
        simp [Function.update_of_ne hwu]
      · intro hu; exact absurd (Finset.mem_univ u) hu
    rw [hfun]
    have hd : HasDerivAt (fun t : ℝ =>
        (t : ℂ) * ((1 / 4 : ℂ) * (∑ c : Fin 4, ∑ d : Fin 4,
          (etaSign c * etaSign d * R u v c d) • spinGen c d) i j))
        (1 * ((1 / 4 : ℂ) * (∑ c : Fin 4, ∑ d : Fin 4,
          (etaSign c * etaSign d * R u v c d) • spinGen c d) i j)) 0 :=
      (Complex.ofRealCLM.hasDerivAt).mul_const _
    simpa [one_mul] using hd.deriv
  ext i j
  unfold spinCurvature2Form
  simp only [Matrix.of_apply, hzero, Matrix.zero_mul, sub_self, Matrix.zero_apply, add_zero,
    hpart, Matrix.smul_apply, Matrix.sum_apply, smul_eq_mul]
  have hanti : (∑ c : Fin 4, ∑ d : Fin 4,
      etaSign c * etaSign d * R b a c d * spinGen c d i j) =
      -(∑ c : Fin 4, ∑ d : Fin 4,
      etaSign c * etaSign d * R a b c d * spinGen c d i j) := by
    rw [← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl fun c _ => ?_
    rw [← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl fun d _ => ?_
    rw [hR.antisymm_left a b c d]
    ring
  rw [hanti]
  ring

/-- **End-to-End Curved Non-Flat Differential-Operator Lichnerowicz Witness**:
    For `constCurvRiemann4D K` (`K ≠ 0`, `R_scalar = 12 K ≠ 0`), any `C²` spinor field `ψ` at `0`
    under the concrete spin connection `ω = normalCoordSpinConn (constCurvRiemann4D K)` satisfies
    `D_ω² ψ(0) = ∇_ω* ∇_ω ψ(0) + (3 K) · ψ(0)` with `3 K ≠ 0`! -/
theorem concrete_const_curv_lichnerowicz_at_zero
    (K : ℂ) (ψ : Fin 4 → E4 → ℂ)
    (hC2 : SpinorC2At (normalCoordSpinConn (constCurvRiemann4D K)) ψ 0) :
    concreteDiracSquared (normalCoordSpinConn (constCurvRiemann4D K)) ψ 0 =
      concreteBochnerLaplacian (normalCoordSpinConn (constCurvRiemann4D K)) ψ 0 +
      (3 * K) • (fun i => ψ i 0) := by
  have h := concrete_dirac_schrodinger_lichnerowicz
    (normalCoordSpinConn (constCurvRiemann4D K)) ψ 0 (constCurvRiemann4D K)
    hC2 (constCurvRiemann4D_algebraic K)
    (normalCoordSpinConn_curvature_at_zero (constCurvRiemann4D_algebraic K))
  rw [constCurvRiemann4D_scalar K] at h
  have hcoeff : (1 / 4 : ℂ) * (12 * K) = 3 * K := by ring
  rwa [hcoeff] at h

/-! ## Part 3: Rigorous Lean 4.30 Obstructions for M1 → T² / GL₂(ℤ) (Critique 3.2b) -/

/-- **Finite-State Periodicity Obstruction (Excludes Finite Automata & Finite Graphs)**:
    Every reversible deterministic transition `T : S ≃ S` on ANY finite state space (`Fintype S`)
    has purely periodic orbits: for every state `s : S`, there exists `k > 0` with `T^[k] s = s`. -/
theorem finite_state_bijection_is_periodic {S : Type*} [Fintype S] (T : S ≃ S) (s : S) :
    ∃ k : ℕ, 0 < k ∧ T^[k] s = s := by
  obtain ⟨m, n, hne, heq⟩ := Finite.exists_ne_map_eq_of_infinite (fun k : ℕ => T^[k] s)
  rcases lt_or_gt_of_ne hne with hmn | hnm
  · refine ⟨n - m, Nat.sub_pos_of_lt hmn, ?_⟩
    have hsplit : T^[m] (T^[n - m] s) = T^[m] s := by
      rw [← Function.iterate_add_apply, Nat.add_sub_of_le (le_of_lt hmn), ← heq]
    exact (T.injective.iterate m) hsplit
  · refine ⟨m - n, Nat.sub_pos_of_lt hnm, ?_⟩
    have hsplit : T^[n] (T^[m - n] s) = T^[n] s := by
      rw [← Function.iterate_add_apply, Nat.add_sub_of_le (le_of_lt hnm), heq]
    exact (T.injective.iterate n) hsplit

/-- **Corollary (No Aperiodic Orbit on Any Finite State Space)**:
    No bijection `T : S ≃ S` on a finite state space can admit an injective (aperiodic) forward
    orbit `n ↦ T^[n] s`. -/
theorem finite_state_no_aperiodic_orbit {S : Type*} [Fintype S] (T : S ≃ S) (s : S) :
    ¬ Function.Injective (fun n : ℕ => T^[n] s) := by
  intro hinj
  obtain ⟨k, hkpos, hper⟩ := finite_state_bijection_is_periodic T s
  have h0 : k = 0 := hinj (by simpa using hper)
  omega

/-- **1D Torus (`S¹ = T¹`) Non-Hyperbolicity Obstruction (`GL₁(ℤ)`)**:
    Every invertible integer `1 × 1` matrix `A ∈ GL₁(ℤ)` (`|A| = 1`) satisfies `A² = 1`.
    Hence `S¹` admits NO hyperbolic volume-preserving linear automorphism. -/
theorem gl1_int_periodic_order_two (A : ℤ) (hunit : |A| = 1) :
    A ^ 2 = 1 ∧ (A = 1 ∨ A = -1) := by
  have hcases : A = 1 ∨ A = -1 := abs_eq (by norm_num : (0 : ℤ) ≤ 1) |>.mp hunit
  refine ⟨?_, hcases⟩
  rcases hcases with rfl | rfl <;> norm_num

/-- Golden unimodular `2 × 2` integer matrix `A_gold = [[1, 1], [1, 0]] ∈ GL₂(ℤ)`. -/
def goldenMatrix2 : Matrix (Fin 2) (Fin 2) ℤ := !![1, 1; 1, 0]

/-- Golden ratio `φ = (1 + √5) / 2`. -/
def phiReal : ℝ := (1 + Real.sqrt 5) / 2

/-- **Minimal 2D Hyperbolic Automorphism Theorem (`GL₂(ℤ)` on `T²`)**:
    In dimension `d = 2` (the strictly minimal dimension among compact smooth tori `T^d`),
    `goldenMatrix2` satisfies:
    1. `det = -1` and `|det| = 1` (area-preserving invertible automorphism of `T²`);
    2. `trace = 1`;
    3. `φ² - φ - 1 = 0` with `1 < φ` and `0 < φ⁻¹ < 1` (strictly hyperbolic Anosov spectrum);
    4. Exact eigenvector `A_gold · ![φ, 1] = φ • ![φ, 1]`;
    5. Unbounded forward orbit growth `1 + n (φ - 1) ≤ φ^n` for all `n : ℕ`. -/
theorem gl2_golden_matrix_minimal_hyperbolic :
    goldenMatrix2.det = -1 ∧
    |goldenMatrix2.det| = 1 ∧
    goldenMatrix2.trace = 1 ∧
    phiReal ^ 2 - phiReal - 1 = 0 ∧
    1 < phiReal ∧
    0 < phiReal⁻¹ ∧ phiReal⁻¹ < 1 ∧
    (goldenMatrix2.map (Int.cast : ℤ → ℝ)).mulVec ![phiReal, 1] = phiReal • ![phiReal, 1] ∧
    ∀ n : ℕ, 1 + (n : ℝ) * (phiReal - 1) ≤ phiReal ^ n := by
  have hdet : goldenMatrix2.det = -1 := by
    simp [goldenMatrix2, Matrix.det_fin_two]
  have htr : goldenMatrix2.trace = 1 := by
    simp [goldenMatrix2, Matrix.trace, Matrix.diag]
  have hsq5 : Real.sqrt 5 ^ 2 = 5 := Real.sq_sqrt (by norm_num)
  have hphi_eq : phiReal ^ 2 - phiReal - 1 = 0 := by
    unfold phiReal
    nlinarith [hsq5]
  have hsqrt5_gt1 : (1 : ℝ) < Real.sqrt 5 := by
    have : (1 : ℝ) ^ 2 < 5 := by norm_num
    nlinarith [Real.sqrt_nonneg 5, hsq5]
  have hphi_gt1 : 1 < phiReal := by
    unfold phiReal
    linarith
  have hphi_pos : 0 < phiReal := by linarith
  have hinv_pos : 0 < phiReal⁻¹ := inv_pos.mpr hphi_pos
  have hinv_lt1 : phiReal⁻¹ < 1 := (inv_lt_one_iff₀.mpr (Or.inr hphi_gt1))
  have heig : (goldenMatrix2.map (Int.cast : ℤ → ℝ)).mulVec ![phiReal, 1] =
      phiReal • ![phiReal, 1] := by
    ext i
    fin_cases i
    · simp [goldenMatrix2, Matrix.mulVec, dotProduct]
      linarith [hphi_eq]
    · simp [goldenMatrix2, Matrix.mulVec, dotProduct]
  have hgrowth : ∀ n : ℕ, 1 + (n : ℝ) * (phiReal - 1) ≤ phiReal ^ n := by
    intro n
    induction n with
    | zero => simp
    | succ k ih =>
        push_cast
        have hstep : (1 + (k : ℝ) * (phiReal - 1)) * phiReal ≤ phiReal ^ k * phiReal :=
          mul_le_mul_of_nonneg_right ih (le_of_lt hphi_pos)
        rw [pow_succ]
        have hsq : 0 ≤ (k : ℝ) * (phiReal - 1) ^ 2 :=
          mul_nonneg (Nat.cast_nonneg k) (sq_nonneg (phiReal - 1))
        linarith [hstep, hsq]
  exact ⟨hdet, by rw [hdet]; norm_num, htr, hphi_eq, hphi_gt1, hinv_pos, hinv_lt1, heig, hgrowth⟩

end
end D0.Condensed.ConcreteDiracLichnerowiczAndTorusObstructions
