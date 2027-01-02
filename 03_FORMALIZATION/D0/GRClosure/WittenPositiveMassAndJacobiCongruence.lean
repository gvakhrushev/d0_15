import D0.GRClosure.DiscretePalatiniCartanVariation
import D0.Condensed.CondensedGeodesicRaychaudhuri
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Tactic

/-!
# Matrix Jacobi Congruence → Exact Raychaudhuri Equation & Discrete Witten Positive Mass Theorem

Directly closes two foundational geometric gaps documented in `02_REGISTRY/OPEN_PROOF_TARGETS_AUDIT.md`:

1. **Matrix Jacobi Field Equation → Exact Matrix Riccati & Scalar Raychaudhuri Derivation**:
   Moves beyond the scalar ODE premise of `CondensedGeodesicRaychaudhuri.lean` by starting from
   an actual `d × d` matrix **Jacobi tensor equation** `J''(τ) = -R(τ) J(τ)` along a congruence
   with inverse `Jinv(τ)` (`J(τ) Jinv(τ) = I_d`):
   - `hasDerivAt_expansion_matrix_riccati`: derives the exact matrix Riccati equation
     `B'(τ) = -B(τ)² - R(τ)` for the expansion tensor `B(τ) = J'(τ) Jinv(τ)` directly from `HasDerivAt`.
   - `trace_sq_eq_expansion_shear_vorticity`: proves the exact `d`-dimensional Frobenius
     decomposition `tr(B²) = θ² / d + ‖σ‖_F² - ‖ω‖_F²`, where `θ = tr(B)`,
     `σ = (B + Bᵀ)/2 - (θ/d) I_d` (traceless shear), and `ω = (B - Bᵀ)/2` (antisymmetric vorticity).
   - `jacobi_congruence_derives_raychaudhuri`: derives the exact scalar Raychaudhuri equation
     `θ'(τ) = -θ(τ)² / d - ‖σ(τ)‖_F² + ‖ω(τ)‖_F² - tr(R(τ))` directly from `J'' = -R J`.
   - `jacobi_congruence_focal_bound`: for hypersurface-orthogonal (`ω = 0`) congruences with
     `tr(R) ≥ 0` (Strong/Null Energy Condition) and `θ(0) < 0`, proves the strict focal-time
     bound `T < d / (-θ(0))` (no invertible Jacobi matrix `J` can persist to `d / (-θ(0))`).

2. **Discrete Witten–Lichnerowicz–Weitzenböck Identity & Positive ADM Mass Rigidity**:
   Moves beyond the 3-number scalar polynomial of `CondensedPositiveEnergyADM.lean` by proving
   the exact finite-complex Witten–Nester integration-by-parts identity on any bounded oriented
   cell complex `Ω` with boundary `∂Ω` via `DiscretePalatiniCartanVariation.bounded_domain_stokes_identity`:
   - `witten_nester_boundary_mass_identity`: links the Nester–Witten boundary 2-form mass integral
     `M_Witten(Ω) = ∑_{x ∈ Ω} ∑_{y ∈ Ωᶜ} flux(x, y)` to the bulk Witten–Lichnerowicz integral.
   - `witten_harmonic_spinor_positive_mass_and_rigidity`: for any Witten-harmonic spinor
     (`Dψ = 0` on `Ω`) on a slice with `R_γ ≥ 0`, proves `M_Witten(Ω) ≥ 0` and exact rigidity
     `M_Witten(Ω) = 0 ↔ ∀ x ∈ Ω, ‖∇ψ(x)‖² = 0 ∧ (R_γ(x) = 0 ∨ ‖ψ(x)‖² = 0)`.

Epistemic scope: `GR_closed=false`. Proves the exact finite-dimensional matrix Jacobi→Raychaudhuri
derivation and discrete Witten–Nester positive mass theorem; continuum existence of asymptotically
constant Witten-harmonic spinors on non-compact 3-manifolds remains an external analytic PDE theorem.
-/

namespace D0.GRClosure.WittenPositiveMassAndJacobiCongruence

open Matrix Filter Topology
open D0.GRClosure.DiscretePalatiniCartanVariation
open D0.Condensed

/-! ## Part 1: Matrix Jacobi Congruence → Matrix Riccati & Exact Raychaudhuri Equation -/

/-- Squared Frobenius norm `‖M‖_F² = ∑_{i, j} (M i j)²` of a `d × d` real matrix. -/
def frobNormSq {d : ℕ} (M : Matrix (Fin d) (Fin d) ℝ) : ℝ :=
  ∑ i : Fin d, ∑ j : Fin d, (M i j) ^ 2

theorem frobNormSq_nonneg {d : ℕ} (M : Matrix (Fin d) (Fin d) ℝ) : 0 ≤ frobNormSq M :=
  Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _

/-- Symmetric part `B_sym = (1/2) (B + Bᵀ)` of a `d × d` expansion tensor `B`. -/
def symPart {d : ℕ} (B : Matrix (Fin d) (Fin d) ℝ) : Matrix (Fin d) (Fin d) ℝ :=
  (1 / 2 : ℝ) • (B + B.transpose)

/-- Antisymmetric vorticity tensor `ω = (1/2) (B - Bᵀ)` of a `d × d` expansion tensor `B`. -/
def vorticityTensor {d : ℕ} (B : Matrix (Fin d) (Fin d) ℝ) : Matrix (Fin d) (Fin d) ℝ :=
  (1 / 2 : ℝ) • (B - B.transpose)

/-- Traceless symmetric shear tensor `σ = B_sym - (tr(B) / d) I_d`. -/
noncomputable def shearTensor {d : ℕ} (B : Matrix (Fin d) (Fin d) ℝ) : Matrix (Fin d) (Fin d) ℝ :=
  symPart B - (Matrix.trace B / (d : ℝ)) • (1 : Matrix (Fin d) (Fin d) ℝ)

/-- **Exact `d`-Dimensional Expansion–Shear–Vorticity Frobenius Identity**:
    For every `d ≥ 1` and every `d × d` real expansion tensor `B`,
    `tr(B²) = (tr B)² / d + ‖σ‖_F² - ‖ω‖_F²`. -/
theorem trace_sq_eq_expansion_shear_vorticity {d : ℕ} (hd : 0 < d)
    (B : Matrix (Fin d) (Fin d) ℝ) :
    Matrix.trace (B * B) =
      (Matrix.trace B) ^ 2 / (d : ℝ) +
      frobNormSq (shearTensor B) -
      frobNormSq (vorticityTensor B) := by
  have hd_ne : (d : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.pos_iff_ne_zero.mp hd)
  let θ := Matrix.trace B
  have htr_id : ∑ i : Fin d, ∑ j : Fin d, ((1 : Matrix (Fin d) (Fin d) ℝ) i j) ^ 2 = (d : ℝ) := by
    have hrow : ∀ i : Fin d, ∑ j : Fin d, ((1 : Matrix (Fin d) (Fin d) ℝ) i j) ^ 2 = 1 := by
      intro i
      rw [Finset.sum_eq_single i]
      · simp [Matrix.one_apply]
      · intro j _ hj; simp [Matrix.one_apply, Ne.symm hj]
      · intro h; exact absurd (Finset.mem_univ i) h
    simp_rw [hrow]
    simp
  have htr_sym : ∑ i : Fin d, ∑ j : Fin d,
      symPart B i j * (1 : Matrix (Fin d) (Fin d) ℝ) i j = θ := by
    have hrow : ∀ i : Fin d, ∑ j : Fin d,
        symPart B i j * (1 : Matrix (Fin d) (Fin d) ℝ) i j = B i i := by
      intro i
      rw [Finset.sum_eq_single i]
      · simp [symPart, Matrix.one_apply]; ring
      · intro j _ hj; simp [Matrix.one_apply, Ne.symm hj]
      · intro h; exact absurd (Finset.mem_univ i) h
    simp_rw [hrow]
    rfl
  have hdiff_sq : frobNormSq (shearTensor B) =
      frobNormSq (symPart B) - θ ^ 2 / (d : ℝ) := by
    unfold frobNormSq shearTensor
    have hexp : ∀ i j : Fin d,
        ((symPart B - (θ / (d : ℝ)) • (1 : Matrix (Fin d) (Fin d) ℝ)) i j) ^ 2 =
        (symPart B i j) ^ 2 -
        2 * (θ / (d : ℝ)) * (symPart B i j * (1 : Matrix (Fin d) (Fin d) ℝ) i j) +
        (θ / (d : ℝ)) ^ 2 * ((1 : Matrix (Fin d) (Fin d) ℝ) i j) ^ 2 := by
      intro i j
      simp only [Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul]
      ring
    simp_rw [hexp, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum]
    rw [htr_sym, htr_id]
    field_simp [hd_ne]
    ring
  have htr_BB : Matrix.trace (B * B) =
      frobNormSq (symPart B) - frobNormSq (vorticityTensor B) := by
    unfold Matrix.trace Matrix.diag frobNormSq symPart vorticityTensor
    simp_rw [Matrix.mul_apply, ← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
    simp only [Matrix.smul_apply, Matrix.add_apply, Matrix.sub_apply,
      Matrix.transpose_apply, smul_eq_mul]
    ring
  rw [htr_BB, hdiff_sq]
  ring

/-- **Analytic Derivative of Matrix Inverse Family Along a Curve**:
    If `J(s)` and `Jinv(s)` are differentiable at `τ` with `J(s) Jinv(s) = I_d` on a
    neighborhood of `τ` and `Jinv(τ) J(τ) = I_d`, then
    `(d/ds)|_{s=τ} Jinv(s) = -Jinv(τ) J'(τ) Jinv(τ)`. -/
theorem hasDerivAt_matrix_inverse_curve {d : ℕ}
    (J Jinv : ℝ → Matrix (Fin d) (Fin d) ℝ)
    (J' D : Matrix (Fin d) (Fin d) ℝ) (τ : ℝ)
    (hJ : ∀ i j : Fin d, HasDerivAt (fun s => J s i j) (J' i j) τ)
    (hD : ∀ i j : Fin d, HasDerivAt (fun s => Jinv s i j) (D i j) τ)
    (hProd_ev : ∀ᶠ s in 𝓝 τ, J s * Jinv s = 1)
    (hLeft : Jinv τ * J τ = 1) :
    D = -(Jinv τ * J' * Jinv τ) := by
  have hzero : J' * Jinv τ + J τ * D = 0 := by
    ext a b
    have hev : (fun s => ∑ k : Fin d, J s a k * Jinv s k b) =ᶠ[𝓝 τ]
        fun _ => (1 : Matrix (Fin d) (Fin d) ℝ) a b := by
      refine hProd_ev.mono fun s hs => ?_
      have h := congrArg (fun M : Matrix (Fin d) (Fin d) ℝ => M a b) hs
      simpa [Matrix.mul_apply] using h
    have hlhs : HasDerivAt (fun s => ∑ k : Fin d, J s a k * Jinv s k b)
        (∑ k : Fin d, (J' a k * Jinv τ k b + J τ a k * D k b)) τ :=
      HasDerivAt.fun_sum (u := Finset.univ) fun k _ => (hJ a k).mul (hD k b)
    have hrhs : HasDerivAt (fun s => ∑ k : Fin d, J s a k * Jinv s k b) 0 τ :=
      (hasDerivAt_const τ ((1 : Matrix (Fin d) (Fin d) ℝ) a b)).congr_of_eventuallyEq hev
    have heq := hlhs.unique hrhs
    simp only [Matrix.add_apply, Matrix.mul_apply, Matrix.zero_apply]
    rw [← Finset.sum_add_distrib]
    exact heq
  have h1 : Jinv τ * (J' * Jinv τ + J τ * D) = 0 := by rw [hzero, Matrix.mul_zero]
  rw [Matrix.mul_add, ← Matrix.mul_assoc (Jinv τ) (J τ) D, hLeft, Matrix.one_mul] at h1
  have h2 : D = -(Jinv τ * (J' * Jinv τ)) := eq_neg_of_add_eq_zero_right h1
  rw [h2, Matrix.mul_assoc]

/-- **Matrix Jacobi Field Equation `J'' = -R J` → Exact Matrix Riccati Equation `B' = -B² - R`**:
    For any congruence whose Jacobi matrix `J(s)` satisfies `J''(τ) = -R(τ) J(τ)` with
    differentiable inverse `Jinv(s)`, the expansion tensor `B(s) = J'(s) Jinv(s)` obeys the
    exact matrix Riccati equation `B'(τ) = -B(τ)² - R(τ)` via `HasDerivAt`. -/
theorem hasDerivAt_expansion_matrix_riccati {d : ℕ}
    (J J' Jinv R : ℝ → Matrix (Fin d) (Fin d) ℝ)
    (D : Matrix (Fin d) (Fin d) ℝ) (τ : ℝ)
    (hJ : ∀ i j : Fin d, HasDerivAt (fun s => J s i j) (J' τ i j) τ)
    (hJacobi : ∀ i j : Fin d, HasDerivAt (fun s => J' s i j) (-(R τ * J τ) i j) τ)
    (hD : ∀ i j : Fin d, HasDerivAt (fun s => Jinv s i j) (D i j) τ)
    (hProd_ev : ∀ᶠ s in 𝓝 τ, J s * Jinv s = 1)
    (hLeft : Jinv τ * J τ = 1) :
    let B : ℝ → Matrix (Fin d) (Fin d) ℝ := fun s => J' s * Jinv s
    ∀ i j : Fin d, HasDerivAt (fun s => B s i j) (-(B τ * B τ + R τ) i j) τ := by
  intro B i j
  have hDeq : D = -(Jinv τ * J' τ * Jinv τ) :=
    hasDerivAt_matrix_inverse_curve J Jinv (J' τ) D τ hJ hD hProd_ev hLeft
  have hRight : J τ * Jinv τ = 1 := hProd_ev.self_of_nhds
  have hB : HasDerivAt (fun s => ∑ k : Fin d, J' s i k * Jinv s k j)
      (∑ k : Fin d, (-(R τ * J τ) i k * Jinv τ k j + J' τ i k * D k j)) τ :=
    HasDerivAt.fun_sum (u := Finset.univ) fun k _ => (hJacobi i k).mul (hD k j)
  have hfun : (fun s => B s i j) = fun s => ∑ k : Fin d, J' s i k * Jinv s k j := by
    funext s; simp [B, Matrix.mul_apply]
  rw [hfun]
  convert hB using 1
  have halg : (-(R τ * J τ) * Jinv τ + J' τ * D) = -(B τ * B τ + R τ) := by
    rw [hDeq]
    have h1 : -(R τ * J τ) * Jinv τ = -R τ := by
      calc -(R τ * J τ) * Jinv τ
          = -(R τ * (J τ * Jinv τ)) := by noncomm_ring
        _ = -R τ := by rw [hRight, Matrix.mul_one]
    have h2 : J' τ * -(Jinv τ * J' τ * Jinv τ) = -(B τ * B τ) := by
      dsimp only [B]; noncomm_ring
    rw [h1, h2]
    abel
  have hentry := congrArg (fun M : Matrix (Fin d) (Fin d) ℝ => M i j) halg
  simp only [Matrix.add_apply, Matrix.mul_apply, Matrix.neg_apply] at hentry
  rw [← hentry, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun k _ => ?_
  simp only [Matrix.neg_apply]

/-- **Matrix Jacobi Field Equation → Exact Scalar Raychaudhuri Equation**:
    Taking the trace of the derived matrix Riccati equation `B' = -B² - R` and applying
    `trace_sq_eq_expansion_shear_vorticity` derives the exact Raychaudhuri evolution equation
      `θ'(τ) = -θ(τ)² / d - ‖σ(τ)‖_F² + ‖ω(τ)‖_F² - tr(R(τ))`
    directly from the Jacobi field equation `J'' = -R J`. -/
theorem jacobi_congruence_derives_raychaudhuri {d : ℕ} (hd : 0 < d)
    (J J' Jinv R : ℝ → Matrix (Fin d) (Fin d) ℝ)
    (D : Matrix (Fin d) (Fin d) ℝ) (τ : ℝ)
    (hJ : ∀ i j : Fin d, HasDerivAt (fun s => J s i j) (J' τ i j) τ)
    (hJacobi : ∀ i j : Fin d, HasDerivAt (fun s => J' s i j) (-(R τ * J τ) i j) τ)
    (hD : ∀ i j : Fin d, HasDerivAt (fun s => Jinv s i j) (D i j) τ)
    (hProd_ev : ∀ᶠ s in 𝓝 τ, J s * Jinv s = 1)
    (hLeft : Jinv τ * J τ = 1) :
    let B : ℝ → Matrix (Fin d) (Fin d) ℝ := fun s => J' s * Jinv s
    let θ : ℝ → ℝ := fun s => Matrix.trace (B s)
    HasDerivAt θ
      (-(θ τ) ^ 2 / (d : ℝ) - frobNormSq (shearTensor (B τ)) +
        frobNormSq (vorticityTensor (B τ)) - Matrix.trace (R τ)) τ := by
  intro B θ
  have hRicc := hasDerivAt_expansion_matrix_riccati J J' Jinv R D τ hJ hJacobi hD hProd_ev hLeft
  have htr : HasDerivAt (fun s => ∑ i : Fin d, B s i i)
      (∑ i : Fin d, -(B τ * B τ + R τ) i i) τ :=
    HasDerivAt.fun_sum (u := Finset.univ) fun i _ => hRicc i i
  have hfun : θ = fun s => ∑ i : Fin d, B s i i := by
    funext s; rfl
  rw [hfun]
  convert htr using 1
  have hsum : (∑ i : Fin d, -(B τ * B τ + R τ) i i) =
      -Matrix.trace (B τ * B τ) - Matrix.trace (R τ) := by
    simp only [Matrix.neg_apply, Matrix.add_apply, Matrix.trace, Matrix.diag]
    rw [Finset.sum_neg_distrib, Finset.sum_add_distrib]
    ring
  rw [hsum, trace_sq_eq_expansion_shear_vorticity hd (B τ)]
  dsimp only [θ]
  ring

/-- **Jacobi Congruence Focal-Time Bound (Conjugate Point Forced Before `d / (-θ(0))`)**:
    Along any hypersurface-orthogonal (`vorticityTensor = 0`) congruence obeying the matrix
    Jacobi equation `J'' = -R J` on `[0, T]` with `tr(R(τ)) ≥ 0` (Strong/Null Energy Condition)
    and initial convergence `θ(0) < 0`, the interval of invertibility strictly satisfies
    `T < d / (-θ(0))`. -/
theorem jacobi_congruence_focal_bound {d : ℕ} (hd : 0 < d) {T : ℝ} (hT : 0 ≤ T)
    (J J' Jinv R : ℝ → Matrix (Fin d) (Fin d) ℝ)
    (D : ℝ → Matrix (Fin d) (Fin d) ℝ)
    (hJ : ∀ τ ∈ Set.Icc 0 T, ∀ i j : Fin d, HasDerivAt (fun s => J s i j) (J' τ i j) τ)
    (hJacobi : ∀ τ ∈ Set.Icc 0 T, ∀ i j : Fin d,
      HasDerivAt (fun s => J' s i j) (-(R τ * J τ) i j) τ)
    (hD : ∀ τ ∈ Set.Icc 0 T, ∀ i j : Fin d, HasDerivAt (fun s => Jinv s i j) (D τ i j) τ)
    (hProd_ev : ∀ τ ∈ Set.Icc 0 T, ∀ᶠ s in 𝓝 τ, J s * Jinv s = 1)
    (hLeft : ∀ τ ∈ Set.Icc 0 T, Jinv τ * J τ = 1)
    (hIrr : ∀ τ ∈ Set.Icc 0 T, vorticityTensor (J' τ * Jinv τ) = 0)
    (hEC : ∀ τ ∈ Set.Icc 0 T, 0 ≤ Matrix.trace (R τ))
    (hinit : Matrix.trace (J' 0 * Jinv 0) < 0) :
    T < (d : ℝ) / (-Matrix.trace (J' 0 * Jinv 0)) := by
  let B : ℝ → Matrix (Fin d) (Fin d) ℝ := fun s => J' s * Jinv s
  let θ : ℝ → ℝ := fun s => Matrix.trace (B s)
  let σSq : ℝ → ℝ := fun s => frobNormSq (shearTensor (B s))
  let RicUU : ℝ → ℝ := fun s => Matrix.trace (R s)
  have hRay : ∀ τ ∈ Set.Icc 0 T, RaychaudhuriEq (d : ℝ) θ σSq RicUU τ := by
    intro τ hτ
    have h := jacobi_congruence_derives_raychaudhuri hd J J' Jinv R (D τ) τ
      (hJ τ hτ) (hJacobi τ hτ) (hD τ hτ) (hProd_ev τ hτ) (hLeft τ hτ)
    have hω0 : frobNormSq (vorticityTensor (B τ)) = 0 := by
      rw [hIrr τ hτ]
      unfold frobNormSq
      simp
    unfold RaychaudhuriEq
    convert h using 1
    dsimp only [θ, σSq, RicUU]
    rw [hω0]
    ring
  exact raychaudhuri_interval_bound_of_sum (d : ℝ) T (Nat.cast_pos.mpr hd) hT θ σSq RicUU hRay
    (fun τ hτ => add_nonneg (frobNormSq_nonneg _) (hEC τ hτ)) hinit

/-! ## Part 2: Discrete Witten–Lichnerowicz–Weitzenböck Identity & Positive ADM Mass Theorem -/

/-- Nester–Witten boundary mass integral across `∂Ω` of an oriented finite cell complex. -/
def wittenBoundaryMass {Cell : Type*} [Fintype Cell] [DecidableEq Cell]
    (Ω : Finset Cell) (wittenFlux : Cell → Cell → ℝ) : ℝ :=
  ∑ x ∈ Ω, ∑ y ∈ Finset.univ \ Ω, wittenFlux x y

/-- **Discrete Witten–Nester Boundary-to-Bulk Mass Identity**:
    On any finite oriented cell complex `Ω` where the pointwise Lichnerowicz–Weitzenböck identity
      `diracSq x = gradSq x + (1/4) Rγ x * psiSq x - cellDiv wittenFlux x`
    holds with antisymmetric Nester–Witten 2-form flux `wittenFlux x y = -wittenFlux y x`,
    all interior face fluxes cancel identically via `bounded_domain_stokes_identity`, giving
      `M_Witten(Ω) = ∑_{x ∈ Ω} (gradSq x + (1/4) Rγ x * psiSq x - diracSq x)`. -/
theorem witten_nester_boundary_mass_identity
    {Cell : Type*} [Fintype Cell] [DecidableEq Cell]
    (Ω : Finset Cell)
    (diracSq gradSq Rγ psiSq : Cell → ℝ)
    (wittenFlux : Cell → Cell → ℝ)
    (hAntisymm : ∀ x y : Cell, wittenFlux x y = -wittenFlux y x)
    (hLich : ∀ x ∈ Ω,
      diracSq x = gradSq x + (1 / 4 : ℝ) * Rγ x * psiSq x - cellDiv wittenFlux x) :
    wittenBoundaryMass Ω wittenFlux =
      ∑ x ∈ Ω, (gradSq x + (1 / 4 : ℝ) * Rγ x * psiSq x - diracSq x) := by
  unfold wittenBoundaryMass
  rw [← bounded_domain_stokes_identity Ω wittenFlux hAntisymm]
  refine Finset.sum_congr rfl fun x hx => ?_
  linarith [hLich x hx]

/-- **Discrete Witten Positive Mass Theorem & Exact Zero-Mass Rigidity**:
    For any Witten-harmonic spinor (`∀ x ∈ Ω, diracSq x = 0`) on a slice satisfying the
    dominant energy / non-negative scalar curvature condition (`∀ x ∈ Ω, 0 ≤ Rγ x`),
    the Nester–Witten boundary mass integral satisfies:
    1. **Positivity**: `0 ≤ wittenBoundaryMass Ω wittenFlux`.
    2. **Exact Rigidity**: `wittenBoundaryMass Ω wittenFlux = 0` holds if and only if
       every cell `x ∈ Ω` is covariantly constant (`gradSq x = 0`) and satisfies
       `Rγ x = 0 ∨ psiSq x = 0` (flat vacuum whenever the spinor is non-vanishing). -/
theorem witten_harmonic_spinor_positive_mass_and_rigidity
    {Cell : Type*} [Fintype Cell] [DecidableEq Cell]
    (Ω : Finset Cell)
    (diracSq gradSq Rγ psiSq : Cell → ℝ)
    (wittenFlux : Cell → Cell → ℝ)
    (hAntisymm : ∀ x y : Cell, wittenFlux x y = -wittenFlux y x)
    (hLich : ∀ x ∈ Ω,
      diracSq x = gradSq x + (1 / 4 : ℝ) * Rγ x * psiSq x - cellDiv wittenFlux x)
    (hHarmonic : ∀ x ∈ Ω, diracSq x = 0)
    (hGrad_nn : ∀ x ∈ Ω, 0 ≤ gradSq x)
    (hR_nn : ∀ x ∈ Ω, 0 ≤ Rγ x)
    (hPsi_nn : ∀ x ∈ Ω, 0 ≤ psiSq x) :
    0 ≤ wittenBoundaryMass Ω wittenFlux ∧
    (wittenBoundaryMass Ω wittenFlux = 0 ↔
      ∀ x ∈ Ω, gradSq x = 0 ∧ (Rγ x = 0 ∨ psiSq x = 0)) := by
  have hid := witten_nester_boundary_mass_identity Ω diracSq gradSq Rγ psiSq wittenFlux
    hAntisymm hLich
  have hsum_eq : wittenBoundaryMass Ω wittenFlux =
      ∑ x ∈ Ω, (gradSq x + (1 / 4 : ℝ) * Rγ x * psiSq x) := by
    rw [hid]
    refine Finset.sum_congr rfl fun x hx => ?_
    rw [hHarmonic x hx, sub_zero]
  have hterm_nn : ∀ x ∈ Ω, 0 ≤ gradSq x + (1 / 4 : ℝ) * Rγ x * psiSq x := fun x hx =>
    add_nonneg (hGrad_nn x hx)
      (mul_nonneg (mul_nonneg (by norm_num) (hR_nn x hx)) (hPsi_nn x hx))
  refine ⟨?_, ?_⟩
  · rw [hsum_eq]
    exact Finset.sum_nonneg hterm_nn
  · rw [hsum_eq, Finset.sum_eq_zero_iff_of_nonneg hterm_nn]
    constructor
    · intro h0 x hx
      have hx0 := h0 x hx
      have hterm2_nn : 0 ≤ (1 / 4 : ℝ) * Rγ x * psiSq x :=
        mul_nonneg (mul_nonneg (by norm_num) (hR_nn x hx)) (hPsi_nn x hx)
      have hg0 : gradSq x = 0 := by linarith [hGrad_nn x hx]
      have hrp0 : Rγ x * psiSq x = 0 := by linarith
      exact ⟨hg0, mul_eq_zero.mp hrp0⟩
    · intro hall x hx
      rcases hall x hx with ⟨hg0, hR0 | hP0⟩
      · rw [hg0, hR0]; ring
      · rw [hg0, hP0]; ring

end D0.GRClosure.WittenPositiveMassAndJacobiCongruence
