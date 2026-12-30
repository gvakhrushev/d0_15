import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Comp
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.LinearAlgebra.Matrix.Adjugate
import Mathlib.LinearAlgebra.Matrix.NonsingularInverse
import D0.Condensed.CondensedLorentzianDescent

/-!
# Track 30A. Pointwise variation of a matrix density with fixed Ricci data

We differentiate along g + ε • h. The determinant and inverse formulas apply to finite
real square matrices. In dimension four we hold Ric and Λ fixed, and add a prescribed
linear source term. Stationarity for all symmetric h then gives an algebraic equation
under the symmetry conditions below. The family version descends continuous fields
along a LightProfinite cover. The two-term spectral density is an input.

This calculation does not vary a metric-dependent Ricci tensor, connection, boundary
term or matter action. It supplies neither an integrated field equation nor a spectral
expansion or physical coupling law.
-/

namespace D0.Condensed

open CategoryTheory Filter Topology Matrix D0.GRClosure

noncomputable section

/-! ## Jacobi’s determinant formula and the volume factor -/

/-- A nonidentity permutation moves an index different from any given j. -/
lemma perm_ne_one_exists_moved_ne {n : Type*} [DecidableEq n]
    (σ : Equiv.Perm n) (hσ : σ ≠ 1) (j : n) :
    ∃ i : n, i ≠ j ∧ σ i ≠ i := by
  by_cases hj : σ j = j
  · have hex : ∃ i : n, σ i ≠ i := by
      by_contra hall
      push Not at hall
      exact hσ (Equiv.ext hall)
    obtain ⟨i, hi⟩ := hex
    refine ⟨i, ?_, hi⟩
    intro hij
    rw [hij] at hi
    exact hi hj
  · refine ⟨σ j, ?_, ?_⟩
    · exact hj
    · intro hfix
      exact hj (σ.injective hfix)

/-- The derivative of the determinant at the identity is the trace. -/
theorem hasDerivAt_det_one_add_smul {n : Type*} [Fintype n] [DecidableEq n]
    (M : Matrix n n ℝ) :
    HasDerivAt (fun ε : ℝ => (1 + ε • M).det) M.trace 0 := by
  have hfun : (fun ε : ℝ => (1 + ε • M).det) =
      fun ε : ℝ => ∑ σ : Equiv.Perm n,
        ((Equiv.Perm.sign σ : ℤ) : ℝ) * ∏ i : n, ((1 : Matrix n n ℝ) (σ i) i + ε * M (σ i) i) := by
    funext ε
    rw [Matrix.det_apply]
    refine Finset.sum_congr rfl fun σ _ => ?_
    rw [Units.smul_def, zsmul_eq_mul]
    simp [Matrix.add_apply, Matrix.smul_apply]
  rw [hfun]
  have hterm : ∀ σ : Equiv.Perm n,
      HasDerivAt
        (fun ε : ℝ =>
          ((Equiv.Perm.sign σ : ℤ) : ℝ) *
            ∏ i : n, ((1 : Matrix n n ℝ) (σ i) i + ε * M (σ i) i))
        (if σ = 1 then M.trace else 0) 0 := by
    intro σ
    have hprod :
        HasDerivAt
          (fun ε : ℝ => ∏ i : n, ((1 : Matrix n n ℝ) (σ i) i + ε * M (σ i) i))
          (∑ j ∈ (Finset.univ : Finset n),
            (∏ i ∈ Finset.univ.erase j, ((1 : Matrix n n ℝ) (σ i) i + (0 : ℝ) * M (σ i) i)) *
              M (σ j) j) 0 := by
      have hp := HasDerivAt.finsetProd (u := (Finset.univ : Finset n))
        (f := fun i ε => (1 : Matrix n n ℝ) (σ i) i + ε * M (σ i) i)
        (f' := fun i => M (σ i) i) (x := (0 : ℝ)) (fun i _ => by
          have h1 : HasDerivAt (fun ε : ℝ => ε * M (σ i) i) (M (σ i) i) 0 := by
            simpa using (hasDerivAt_id (0 : ℝ)).mul_const (M (σ i) i)
          exact h1.const_add ((1 : Matrix n n ℝ) (σ i) i))
      have heq : (fun ε : ℝ => ∏ i : n, ((1 : Matrix n n ℝ) (σ i) i + ε * M (σ i) i)) =
          ∏ i ∈ (Finset.univ : Finset n), fun ε : ℝ =>
            ((1 : Matrix n n ℝ) (σ i) i + ε * M (σ i) i) := by
        funext ε; simp [Finset.prod_apply]
      rw [heq]
      simpa [smul_eq_mul] using hp
    have hmul := hprod.const_mul ((Equiv.Perm.sign σ : ℤ) : ℝ)
    convert hmul using 1
    by_cases hσ : σ = 1
    · subst hσ
      simp [Matrix.trace, Matrix.diag, Matrix.one_apply]
    · simp only [if_neg hσ]
      have hsum0 :
          (∑ j ∈ (Finset.univ : Finset n),
            (∏ i ∈ Finset.univ.erase j, ((1 : Matrix n n ℝ) (σ i) i + (0 : ℝ) * M (σ i) i)) *
              M (σ j) j) = 0 := by
        refine Finset.sum_eq_zero fun j _ => ?_
        obtain ⟨i, hij, hmov⟩ := perm_ne_one_exists_moved_ne σ hσ j
        have hprod0 :
            (∏ k ∈ Finset.univ.erase j,
              ((1 : Matrix n n ℝ) (σ k) k + (0 : ℝ) * M (σ k) k)) = 0 := by
          refine Finset.prod_eq_zero (Finset.mem_erase.mpr ⟨hij, Finset.mem_univ i⟩) ?_
          simp [hmov]
        rw [hprod0, zero_mul]
      rw [hsum0, mul_zero]
  have hsum := HasDerivAt.fun_sum (u := (Finset.univ : Finset (Equiv.Perm n)))
    (fun σ _ => hterm σ)
  convert hsum using 1
  simp

/-- Jacobi’s formula along a line through an invertible matrix. -/
theorem hasDerivAt_det_add_smul {n : Type*} [Fintype n] [DecidableEq n]
    (g h : Matrix n n ℝ) (hg : g.det ≠ 0) :
    HasDerivAt (fun ε : ℝ => (g + ε • h).det) (g.det * (g⁻¹ * h).trace) 0 := by
  have hunit : IsUnit g.det := isUnit_iff_ne_zero.mpr hg
  have hgginv : g * g⁻¹ = 1 := Matrix.mul_nonsing_inv g hunit
  have hfun : (fun ε : ℝ => (g + ε • h).det) =
      fun ε : ℝ => g.det * (1 + ε • (g⁻¹ * h)).det := by
    funext ε
    have hfac : g + ε • h = g * (1 + ε • (g⁻¹ * h)) := by
      rw [Matrix.mul_add, Matrix.mul_one, Matrix.mul_smul, ← Matrix.mul_assoc, hgginv,
        Matrix.one_mul]
    rw [hfac, Matrix.det_mul]
  rw [hfun]
  exact (hasDerivAt_det_one_add_smul (g⁻¹ * h)).const_mul g.det

/-- Variation of the real volume factor at a matrix with negative determinant. -/
theorem hasDerivAt_sqrt_neg_det_add_smul {n : Type*} [Fintype n] [DecidableEq n]
    (g h : Matrix n n ℝ) (hg : g.det < 0) :
    HasDerivAt (fun ε : ℝ => Real.sqrt (-(g + ε • h).det))
      ((1 / 2 : ℝ) * Real.sqrt (-g.det) * (g⁻¹ * h).trace) 0 := by
  have hgne : g.det ≠ 0 := ne_of_lt hg
  have hneg : HasDerivAt (fun ε : ℝ => -(g + ε • h).det) (-(g.det * (g⁻¹ * h).trace)) 0 :=
    (hasDerivAt_det_add_smul g h hgne).neg
  have hpos : -(g + (0 : ℝ) • h).det ≠ 0 := by
    simp only [zero_smul, add_zero]
    linarith
  have hsqrt := hneg.sqrt hpos
  convert hsqrt using 1
  simp only [zero_smul, add_zero]
  have hsq : 0 < Real.sqrt (-g.det) := Real.sqrt_pos.mpr (by linarith)
  field_simp [ne_of_gt hsq]
  rw [Real.sq_sqrt (by linarith)]
  ring

/-! ## Entrywise inverse variation -/

/-- Entrywise differentiability of the adjugate matrix `ε ↦ adjugate (g + ε • h) i j`. -/
lemma differentiableAt_adjugate_add_smul {n : Type*} [Fintype n] [DecidableEq n]
    (g h : Matrix n n ℝ) (i j : n) :
    DifferentiableAt ℝ (fun ε : ℝ => (g + ε • h).adjugate i j) 0 := by
  have hfun : (fun ε : ℝ => (g + ε • h).adjugate i j) =
      fun ε : ℝ => (Matrix.updateRow (g + ε • h) j (Pi.single i 1)).det := by
    funext ε
    exact Matrix.adjugate_apply (g + ε • h) i j
  rw [hfun]
  have hdet : (fun ε : ℝ => (Matrix.updateRow (g + ε • h) j (Pi.single i 1)).det) =
      fun ε : ℝ => ∑ σ : Equiv.Perm n,
        ((Equiv.Perm.sign σ : ℤ) : ℝ) *
          ∏ k : n, Matrix.updateRow (g + ε • h) j (Pi.single i 1) (σ k) k := by
    funext ε
    rw [Matrix.det_apply]
    refine Finset.sum_congr rfl fun σ _ => ?_
    rw [Units.smul_def, zsmul_eq_mul]
  rw [hdet]
  refine DifferentiableAt.fun_sum fun σ _ => ?_
  refine DifferentiableAt.const_mul ?_ _
  have hprod : DifferentiableAt ℝ
      (∏ k ∈ (Finset.univ : Finset n),
        fun ε : ℝ => Matrix.updateRow (g + ε • h) j (Pi.single i 1) (σ k) k) 0 := by
    refine DifferentiableAt.finsetProd fun k _ => ?_
    by_cases hkj : σ k = j
    · have hconst : (fun ε : ℝ => Matrix.updateRow (g + ε • h) j (Pi.single i 1) (σ k) k) =
          fun _ => ((Pi.single i (1 : ℝ) : n → ℝ) k) := by
        funext ε
        rw [hkj, Matrix.updateRow_self]
      rw [hconst]
      exact differentiableAt_const _
    · have hlin : (fun ε : ℝ => Matrix.updateRow (g + ε • h) j (Pi.single i 1) (σ k) k) =
          fun ε => g (σ k) k + ε * h (σ k) k := by
        funext ε
        rw [Matrix.updateRow_ne hkj]
        simp [Matrix.add_apply, Matrix.smul_apply]
      rw [hlin]
      exact (differentiableAt_const _).add (differentiableAt_id.mul_const _)
  have heq : (fun ε : ℝ => ∏ k : n, Matrix.updateRow (g + ε • h) j (Pi.single i 1) (σ k) k) =
      ∏ k ∈ (Finset.univ : Finset n),
        fun ε : ℝ => Matrix.updateRow (g + ε • h) j (Pi.single i 1) (σ k) k := by
    funext ε; simp [Finset.prod_apply]
  rw [heq]
  exact hprod

/-- Entrywise differentiability of the matrix inverse `ε ↦ (g + ε • h)⁻¹ i j` at `ε = 0`
whenever `g.det ≠ 0`. -/
lemma differentiableAt_inv_add_smul {n : Type*} [Fintype n] [DecidableEq n]
    (g h : Matrix n n ℝ) (hg : g.det ≠ 0) (i j : n) :
    DifferentiableAt ℝ (fun ε : ℝ => (g + ε • h)⁻¹ i j) 0 := by
  have hfun : (fun ε : ℝ => (g + ε • h)⁻¹ i j) =
      fun ε : ℝ => (g + ε • h).det⁻¹ * (g + ε • h).adjugate i j := by
    funext ε
    rw [Matrix.inv_def]
    simp [Matrix.smul_apply]
  rw [hfun]
  have hdet_diff : DifferentiableAt ℝ (fun ε : ℝ => (g + ε • h).det) 0 :=
    (hasDerivAt_det_add_smul g h hg).differentiableAt
  have hdet0 : (g + (0 : ℝ) • h).det ≠ 0 := by simpa using hg
  exact (hdet_diff.inv hdet0).mul (differentiableAt_adjugate_add_smul g h i j)

/-- Entrywise inverse derivative at any invertible real matrix. -/
theorem hasDerivAt_inv_add_smul {n : Type*} [Fintype n] [DecidableEq n]
    (g h : Matrix n n ℝ) (hg : g.det ≠ 0) (i j : n) :
    HasDerivAt (fun ε : ℝ => (g + ε • h)⁻¹ i j) (-(g⁻¹ * h * g⁻¹) i j) 0 := by
  let D : Matrix n n ℝ := fun a b => deriv (fun ε : ℝ => (g + ε • h)⁻¹ a b) 0
  have hD : ∀ a b : n, HasDerivAt (fun ε : ℝ => (g + ε • h)⁻¹ a b) (D a b) 0 :=
    fun a b => (differentiableAt_inv_add_smul g h hg a b).hasDerivAt
  have hne_nhds : ∀ᶠ ε in 𝓝 (0 : ℝ), (g + ε • h).det ≠ 0 := by
    have h0 : (g + (0 : ℝ) • h).det ≠ 0 := by simpa using hg
    exact (hasDerivAt_det_add_smul g h hg).continuousAt.eventually_ne h0
  have hprod_eq : ∀ a b : n,
      (fun ε : ℝ => ∑ k : n, (g a k + ε * h a k) * (g + ε • h)⁻¹ k b) =ᶠ[𝓝 0]
      (fun _ : ℝ => (1 : Matrix n n ℝ) a b) := by
    intro a b
    filter_upwards [hne_nhds] with ε hε
    have hmul : (g + ε • h) * (g + ε • h)⁻¹ = 1 :=
      Matrix.mul_nonsing_inv (g + ε • h) (isUnit_iff_ne_zero.mpr hε)
    have hent := congrFun (congrFun hmul a) b
    simpa [Matrix.mul_apply, Matrix.add_apply, Matrix.smul_apply] using hent
  have hmat_eq : g * D + h * g⁻¹ = 0 := by
    ext a b
    have hderiv_sum :
        HasDerivAt (fun ε : ℝ => ∑ k : n, (g a k + ε * h a k) * (g + ε • h)⁻¹ k b)
          (∑ k : n, (h a k * g⁻¹ k b + g a k * D k b)) 0 := by
      refine HasDerivAt.fun_sum fun k _ => ?_
      have h1 : HasDerivAt (fun ε : ℝ => g a k + ε * h a k) (h a k) 0 := by
        simpa using ((hasDerivAt_id (0 : ℝ)).mul_const (h a k)).const_add (g a k)
      have h2 := hD k b
      have hm := h1.mul h2
      simpa [zero_smul, add_zero, zero_mul] using hm
    have hderiv_zero :
        HasDerivAt (fun ε : ℝ => ∑ k : n, (g a k + ε * h a k) * (g + ε • h)⁻¹ k b) 0 0 :=
      (hasDerivAt_const (0 : ℝ) ((1 : Matrix n n ℝ) a b)).congr_of_eventuallyEq (hprod_eq a b)
    have heq := hderiv_sum.unique hderiv_zero
    simp only [Matrix.add_apply, Matrix.mul_apply, Matrix.zero_apply]
    rw [← Finset.sum_add_distrib]
    simpa [add_comm] using heq
  have hD_eq : D = -(g⁻¹ * h * g⁻¹) := by
    have hunit : IsUnit g.det := isUnit_iff_ne_zero.mpr hg
    have hginvg : g⁻¹ * g = 1 := Matrix.nonsing_inv_mul g hunit
    have hmul0 : g⁻¹ * (g * D + h * g⁻¹) = 0 := by rw [hmat_eq, Matrix.mul_zero]
    rw [Matrix.mul_add, ← Matrix.mul_assoc, hginvg, Matrix.one_mul, ← Matrix.mul_assoc] at hmul0
    exact eq_neg_of_add_eq_zero_left hmul0
  have hij := hD i j
  rw [hD_eq] at hij
  exact hij

/-- Variation of the contraction with a fixed matrix R. -/
theorem hasDerivAt_trace_inv_mul {n : Type*} [Fintype n] [DecidableEq n]
    (g h R : Matrix n n ℝ) (hg : g.det ≠ 0) :
    HasDerivAt (fun ε : ℝ => ((g + ε • h)⁻¹ * R).trace)
      (-((g⁻¹ * R * g⁻¹ * h).trace)) 0 := by
  have hfun : (fun ε : ℝ => ((g + ε • h)⁻¹ * R).trace) =
      fun ε : ℝ => ∑ i : n, ∑ k : n, (g + ε • h)⁻¹ i k * R k i := by
    funext ε
    simp [Matrix.trace, Matrix.diag, Matrix.mul_apply]
  rw [hfun]
  have hsum :
      HasDerivAt (fun ε : ℝ => ∑ i : n, ∑ k : n, (g + ε • h)⁻¹ i k * R k i)
        (∑ i : n, ∑ k : n, (-(g⁻¹ * h * g⁻¹) i k) * R k i) 0 := by
    refine HasDerivAt.fun_sum fun i _ => HasDerivAt.fun_sum fun k _ => ?_
    exact (hasDerivAt_inv_add_smul g h hg i k).mul_const (R k i)
  convert hsum using 1
  have hcyc : (g⁻¹ * h * g⁻¹ * R).trace = (g⁻¹ * R * g⁻¹ * h).trace := by
    calc
      (g⁻¹ * h * g⁻¹ * R).trace
          = ((g⁻¹ * h) * (g⁻¹ * R)).trace := by simp [Matrix.mul_assoc]
      _ = ((g⁻¹ * R) * (g⁻¹ * h)).trace := Matrix.trace_mul_comm (g⁻¹ * h) (g⁻¹ * R)
      _ = (g⁻¹ * R * g⁻¹ * h).trace := by simp [Matrix.mul_assoc]
  rw [← hcyc]
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, neg_mul, Finset.sum_neg_distrib]

/-! ## Four-dimensional density with fixed Ric and Λ -/

/-- Contraction of a given matrix Ric with the inverse of g. -/
def scalarCurvature4 (g Ric : Matrix (Fin 4) (Fin 4) ℝ) : ℝ :=
  (g⁻¹ * Ric).trace

/-- Four-dimensional trace reversal of the supplied Ricci data. -/
def einsteinTensor4 (g Ric : Matrix (Fin 4) (Fin 4) ℝ) : Matrix (Fin 4) (Fin 4) ℝ :=
  Ric - ((1 / 2 : ℝ) * scalarCurvature4 g Ric) • g

/-- Pointwise Einstein–Hilbert density with independent Ric and Λ. -/
def einsteinHilbertLagrangian (g Ric : Matrix (Fin 4) (Fin 4) ℝ) (Λ : ℝ) : ℝ :=
  Real.sqrt (-g.det) * (scalarCurvature4 g Ric - 2 * Λ)

/-- Directional derivative in g with Ric and Λ fixed. -/
theorem hasDerivAt_einsteinHilbertLagrangian
    (g h Ric : Matrix (Fin 4) (Fin 4) ℝ) (Λ : ℝ) (hg : g.det < 0) :
    HasDerivAt
      (fun ε : ℝ => einsteinHilbertLagrangian (g + ε • h) Ric Λ)
      (-Real.sqrt (-g.det) *
        (g⁻¹ * (einsteinTensor4 g Ric + Λ • g) * g⁻¹ * h).trace) 0 := by
  have hgne : g.det ≠ 0 := ne_of_lt hg
  have hunit : IsUnit g.det := isUnit_iff_ne_zero.mpr hgne
  have hgginv : g * g⁻¹ = 1 := Matrix.mul_nonsing_inv g hunit
  have hvol := hasDerivAt_sqrt_neg_det_add_smul g h hg
  have hscal : HasDerivAt (fun ε : ℝ => scalarCurvature4 (g + ε • h) Ric - 2 * Λ)
      (-((g⁻¹ * Ric * g⁻¹ * h).trace)) 0 :=
    (hasDerivAt_trace_inv_mul g h Ric hgne).sub_const (2 * Λ)
  have hprod := hvol.mul hscal
  convert hprod using 1
  simp only [zero_smul, add_zero]
  have hmat :
      g⁻¹ * (einsteinTensor4 g Ric + Λ • g) * g⁻¹ * h =
        g⁻¹ * Ric * g⁻¹ * h -
          ((1 / 2 : ℝ) * (scalarCurvature4 g Ric - 2 * Λ)) • (g⁻¹ * h) := by
    unfold einsteinTensor4
    have hlin : Ric - ((1 / 2 : ℝ) * scalarCurvature4 g Ric) • g + Λ • g =
        Ric - ((1 / 2 : ℝ) * (scalarCurvature4 g Ric - 2 * Λ)) • g := by
      ext i j
      simp only [Matrix.add_apply, Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul]
      ring
    rw [hlin, Matrix.mul_sub, Matrix.sub_mul, Matrix.sub_mul,
      Matrix.mul_smul, Matrix.smul_mul, Matrix.smul_mul,
      Matrix.mul_assoc g⁻¹ g g⁻¹, hgginv, Matrix.mul_one]
  rw [hmat, Matrix.trace_sub, Matrix.trace_smul, smul_eq_mul]
  ring

/-! ## Testing the algebraic equation on symmetric perturbations -/

/-- Transpose commutes with the matrix inverse, including the singular convention. -/
lemma inv_isSymm_of_isSymm {n : Type*} [Fintype n] [DecidableEq n]
    (g : Matrix n n ℝ) (hsym : g.IsSymm) : g⁻¹.IsSymm := by
  rw [Matrix.IsSymm, Matrix.transpose_nonsing_inv, hsym.eq]

/-- For a real symmetric matrix `A`, `Tr(A * A) = 0` implies `A = 0`. -/
lemma eq_zero_of_isSymm_trace_mul_self_eq_zero {n : Type*} [Fintype n] [DecidableEq n]
    (A : Matrix n n ℝ) (hA : A.IsSymm) (htr : (A * A).trace = 0) : A = 0 := by
  have hsum : ∑ i : n, ∑ j : n, (A i j) ^ 2 = 0 := by
    have h1 : (A * A).trace = ∑ i : n, ∑ j : n, (A i j) ^ 2 := by
      simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply]
      refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
      have hji : A j i = A i j := congrFun (congrFun hA.eq i) j
      rw [hji, sq]
    rw [← h1, htr]
  ext i j
  have hi : ∑ k : n, (A i k) ^ 2 = 0 :=
    (Finset.sum_eq_zero_iff_of_nonneg fun a _ =>
      Finset.sum_nonneg fun b _ => sq_nonneg (A a b)).mp hsum i (Finset.mem_univ i)
  have hij : (A i j) ^ 2 = 0 :=
    (Finset.sum_eq_zero_iff_of_nonneg fun b _ => sq_nonneg (A i b)).mp hi j (Finset.mem_univ j)
  exact sq_eq_zero_iff.mp hij

/-- Symmetry of the combined coefficient suffices for symmetric tests to detect it.
In the forward direction the coefficient itself is an admissible test. -/
theorem variational_stationarity_iff_of_symmetric_coefficient
    (g Ric Tmat : Matrix (Fin 4) (Fin 4) ℝ) (Λ κ : ℝ)
    (hg_det : g.det < 0)
    (hcoeff : (g⁻¹ * (einsteinTensor4 g Ric + Λ • g - κ • Tmat) * g⁻¹).IsSymm) :
    (∀ h : Matrix (Fin 4) (Fin 4) ℝ, h.IsSymm →
      deriv (fun ε : ℝ => einsteinHilbertLagrangian (g + ε • h) Ric Λ) 0 +
        κ * Real.sqrt (-g.det) * (g⁻¹ * Tmat * g⁻¹ * h).trace = 0) ↔
    einsteinTensor4 g Ric + Λ • g = κ • Tmat := by
  have hgne : g.det ≠ 0 := ne_of_lt hg_det
  have hunit : IsUnit g.det := isUnit_iff_ne_zero.mpr hgne
  have hsqrt_pos : 0 < Real.sqrt (-g.det) := Real.sqrt_pos.mpr (by linarith)
  constructor
  · intro hstat
    let E : Matrix (Fin 4) (Fin 4) ℝ := einsteinTensor4 g Ric + Λ • g - κ • Tmat
    let A : Matrix (Fin 4) (Fin 4) ℝ := g⁻¹ * E * g⁻¹
    have hA_sym : A.IsSymm := hcoeff
    have h0 := hstat A hA_sym
    rw [(hasDerivAt_einsteinHilbertLagrangian g A Ric Λ hg_det).deriv] at h0
    have hcomb :
        -Real.sqrt (-g.det) * (g⁻¹ * (einsteinTensor4 g Ric + Λ • g) * g⁻¹ * A).trace +
          κ * Real.sqrt (-g.det) * (g⁻¹ * Tmat * g⁻¹ * A).trace =
        -Real.sqrt (-g.det) * (A * A).trace := by
      have htr (h : Matrix (Fin 4) (Fin 4) ℝ) : (A * h).trace =
          (g⁻¹ * (einsteinTensor4 g Ric + Λ • g) * g⁻¹ * h).trace -
          κ * (g⁻¹ * Tmat * g⁻¹ * h).trace := by
        simp only [A, E, Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_smul, Matrix.smul_mul,
          Matrix.trace_sub, Matrix.trace_smul, smul_eq_mul]
      rw [htr A]
      ring
    rw [hcomb] at h0
    have hAA : (A * A).trace = 0 := by
      have hne : -Real.sqrt (-g.det) ≠ 0 := by linarith
      exact (mul_eq_zero.mp h0).resolve_left hne
    have hA0 : A = 0 := eq_zero_of_isSymm_trace_mul_self_eq_zero A hA_sym hAA
    have hE0 : E = 0 := by
      have hgg : g * g⁻¹ = 1 := Matrix.mul_nonsing_inv g hunit
      have hgg' : g⁻¹ * g = 1 := Matrix.nonsing_inv_mul g hunit
      calc
        E = 1 * E * 1 := by simp
        _ = (g * g⁻¹) * E * (g⁻¹ * g) := by rw [hgg, hgg']
        _ = g * A * g := by simp [A, Matrix.mul_assoc]
        _ = g * 0 * g := by rw [hA0]
        _ = 0 := by simp
    exact sub_eq_zero.mp hE0
  · intro heq h _
    rw [(hasDerivAt_einsteinHilbertLagrangian g h Ric Λ hg_det).deriv, heq]
    simp only [Matrix.mul_smul, Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul]
    ring

/-- Separate symmetry of g, Ric and Tmat suffices for the pointwise equivalence.
The Tmat term in the stationarity test is prescribed. -/
theorem variational_stationarity_iff_einstein_eq
    (g Ric Tmat : Matrix (Fin 4) (Fin 4) ℝ) (Λ κ : ℝ)
    (hg_sym : g.IsSymm) (hg_det : g.det < 0)
    (hRic_sym : Ric.IsSymm) (hT_sym : Tmat.IsSymm) :
    (∀ h : Matrix (Fin 4) (Fin 4) ℝ, h.IsSymm →
      deriv (fun ε : ℝ => einsteinHilbertLagrangian (g + ε • h) Ric Λ) 0 +
        κ * Real.sqrt (-g.det) * (g⁻¹ * Tmat * g⁻¹ * h).trace = 0) ↔
    einsteinTensor4 g Ric + Λ • g = κ • Tmat := by
  apply variational_stationarity_iff_of_symmetric_coefficient g Ric Tmat Λ κ hg_det
  have hE : (einsteinTensor4 g Ric + Λ • g - κ • Tmat).IsSymm :=
    ((hRic_sym.sub (hg_sym.smul ((1 / 2 : ℝ) * scalarCurvature4 g Ric))).add
      (hg_sym.smul Λ)).sub (hT_sym.smul κ)
  have hginv := inv_isSymm_of_isSymm g hg_sym
  rw [Matrix.IsSymm]
  simp only [Matrix.transpose_mul, hginv.eq, hE.eq, Matrix.mul_assoc]

/-! ## Continuous families and descent -/

/-- A coframe and independent continuous data over a light profinite space.
No compatibility between Ric and derivatives of the coframe is assumed. -/
structure CondensedEinsteinHilbertFamily (T : LightProfinite.{0}) where
  coframe : CondensedLorentzianCoframe T
  Ric : C(T, Matrix (Fin 4) (Fin 4) ℝ)
  Ric_sym : ∀ t : T, (Ric t).IsSymm
  Λ : C(T, ℝ)
  Tmat : C(T, Matrix (Fin 4) (Fin 4) ℝ)
  Tmat_sym : ∀ t : T, (Tmat t).IsSymm
  κ : ℝ

/-- The same stationarity test and algebraic equation at every point of a family. -/
theorem condensed_variational_einstein_iff
    (T : LightProfinite.{0}) (F : CondensedEinsteinHilbertFamily T) :
    (∀ (t : T) (h : Matrix (Fin 4) (Fin 4) ℝ), h.IsSymm →
      deriv (fun ε : ℝ =>
        einsteinHilbertLagrangian (coframeMetric (F.coframe.e t) + ε • h) (F.Ric t) (F.Λ t)) 0 +
      F.κ * Real.sqrt (-(coframeMetric (F.coframe.e t)).det) *
        ((coframeMetric (F.coframe.e t))⁻¹ * (F.Tmat t) *
          (coframeMetric (F.coframe.e t))⁻¹ * h).trace = 0) ↔
    (∀ t : T,
      einsteinTensor4 (coframeMetric (F.coframe.e t)) (F.Ric t) +
        (F.Λ t) • coframeMetric (F.coframe.e t) = F.κ • (F.Tmat t)) := by
  exact forall_congr' fun t => variational_stationarity_iff_einstein_eq
    (coframeMetric (F.coframe.e t)) (F.Ric t) (F.Tmat t) (F.Λ t) F.κ
    (coframeMetric_isSymm (F.coframe.e t))
    (coframeMetric_det_neg (F.coframe.e t) (F.coframe.nondeg t))
    (F.Ric_sym t) (F.Tmat_sym t)

/-- Descend the continuous fields and the equation from fibrewise invariant data.
The conclusion retains the metric, its symmetry and determinant sign. A global
coframe is not asserted. -/
theorem condensed_variational_effectiveEpi_descent
    {S T : LightProfinite.{0}} (π : S ⟶ T) [EffectiveEpi π]
    (F : CondensedEinsteinHilbertFamily S)
    (hinv_g : ∀ s₁ s₂ : S, π s₁ = π s₂ →
      coframeMetric (F.coframe.e s₁) = coframeMetric (F.coframe.e s₂))
    (hinv_Ric : ∀ s₁ s₂ : S, π s₁ = π s₂ → F.Ric s₁ = F.Ric s₂)
    (hinv_Λ : ∀ s₁ s₂ : S, π s₁ = π s₂ → F.Λ s₁ = F.Λ s₂)
    (hinv_T : ∀ s₁ s₂ : S, π s₁ = π s₂ → F.Tmat s₁ = F.Tmat s₂)
    (hstat : ∀ (s : S) (h : Matrix (Fin 4) (Fin 4) ℝ), h.IsSymm →
      deriv (fun ε : ℝ =>
        einsteinHilbertLagrangian (coframeMetric (F.coframe.e s) + ε • h) (F.Ric s) (F.Λ s)) 0 +
      F.κ * Real.sqrt (-(coframeMetric (F.coframe.e s)).det) *
        ((coframeMetric (F.coframe.e s))⁻¹ * (F.Tmat s) *
          (coframeMetric (F.coframe.e s))⁻¹ * h).trace = 0) :
    ∃ (gT RicT TmatT : C(T, Matrix (Fin 4) (Fin 4) ℝ)) (ΛT : C(T, ℝ)),
      (∀ s : S, gT (π s) = coframeMetric (F.coframe.e s) ∧
        RicT (π s) = F.Ric s ∧ ΛT (π s) = F.Λ s ∧ TmatT (π s) = F.Tmat s) ∧
      (∀ t : T, (gT t).IsSymm ∧ (gT t).det < 0 ∧
        einsteinTensor4 (gT t) (RicT t) + (ΛT t) • (gT t) = F.κ • (TmatT t)) := by
  have hsurj : Function.Surjective π :=
    (LightProfinite.effectiveEpi_iff_surjective π).mp inferInstance
  have hπ_cont : Continuous (π : S → T) := π.hom.hom.continuous
  obtain ⟨gT, ⟨hgEq, hgProps⟩, _⟩ :=
    condensed_lorentzian_effectiveEpi_descent π F.coframe hinv_g
  obtain ⟨RicT, hRicEq, _⟩ :=
    (Records.continuous_readout_iff (π : S → T) hπ_cont hsurj F.Ric F.Ric.continuous).mp hinv_Ric
  obtain ⟨ΛT, hΛEq, _⟩ :=
    (Records.continuous_readout_iff (π : S → T) hπ_cont hsurj F.Λ F.Λ.continuous).mp hinv_Λ
  obtain ⟨TmatT, hTEq, _⟩ :=
    (Records.continuous_readout_iff (π : S → T) hπ_cont hsurj F.Tmat F.Tmat.continuous).mp hinv_T
  have hEinS := (condensed_variational_einstein_iff S F).mp hstat
  refine ⟨gT, RicT, TmatT, ΛT, fun s => ⟨hgEq s, hRicEq s, hΛEq s, hTEq s⟩, ?_⟩
  intro t
  obtain ⟨s, rfl⟩ := hsurj t
  refine ⟨(hgProps (π s)).1, (hgProps (π s)).2, ?_⟩
  rw [hgEq s, hRicEq s, hΛEq s, hTEq s]
  exact hEinS s

/- In four dimensions trace reversal is involutive for invertible g. -/
private lemma einsteinTensor4_injective (g : Matrix (Fin 4) (Fin 4) ℝ) (hg : g.det ≠ 0) :
    Function.Injective (einsteinTensor4 g) := by
  have hginv := Matrix.nonsing_inv_mul g (isUnit_iff_ne_zero.mpr hg)
  have htr1 : (1 : Matrix (Fin 4) (Fin 4) ℝ).trace = 4 := by simp [Matrix.trace, Matrix.diag]
  have htr (R : Matrix (Fin 4) (Fin 4) ℝ) :
      scalarCurvature4 g (einsteinTensor4 g R) = -scalarCurvature4 g R := by
    unfold einsteinTensor4 scalarCurvature4
    rw [Matrix.mul_sub, Matrix.mul_smul, hginv, Matrix.trace_sub, Matrix.trace_smul,
      smul_eq_mul, htr1]
    ring
  have hinvol : Function.Involutive (einsteinTensor4 g) := by
    intro R
    change einsteinTensor4 g R - ((1 / 2 : ℝ) * scalarCurvature4 g (einsteinTensor4 g R)) • g = R
    rw [htr]
    unfold einsteinTensor4
    rw [mul_neg, neg_smul, sub_neg_eq_add, sub_add_cancel]
  exact hinvol.injective

/-- At stationarity, invariance of g, Λ and Tmat forces invariance of Ric. This
also works at κ = 0, when the equation alone puts no constraint on Tmat. -/
theorem condensed_variational_descent_of_source
    {S T : LightProfinite.{0}} (π : S ⟶ T) [EffectiveEpi π]
    (F : CondensedEinsteinHilbertFamily S)
    (hinv_g : ∀ s₁ s₂ : S, π s₁ = π s₂ →
      coframeMetric (F.coframe.e s₁) = coframeMetric (F.coframe.e s₂))
    (hinv_Λ : ∀ s₁ s₂ : S, π s₁ = π s₂ → F.Λ s₁ = F.Λ s₂)
    (hinv_T : ∀ s₁ s₂ : S, π s₁ = π s₂ → F.Tmat s₁ = F.Tmat s₂)
    (hstat : ∀ (s : S) (h : Matrix (Fin 4) (Fin 4) ℝ), h.IsSymm →
      deriv (fun ε : ℝ =>
        einsteinHilbertLagrangian (coframeMetric (F.coframe.e s) + ε • h) (F.Ric s) (F.Λ s)) 0 +
      F.κ * Real.sqrt (-(coframeMetric (F.coframe.e s)).det) *
        ((coframeMetric (F.coframe.e s))⁻¹ * (F.Tmat s) *
          (coframeMetric (F.coframe.e s))⁻¹ * h).trace = 0) :
    ∃ (gT RicT TmatT : C(T, Matrix (Fin 4) (Fin 4) ℝ)) (ΛT : C(T, ℝ)),
      (∀ s : S, gT (π s) = coframeMetric (F.coframe.e s) ∧
        RicT (π s) = F.Ric s ∧ ΛT (π s) = F.Λ s ∧ TmatT (π s) = F.Tmat s) ∧
      (∀ t : T, (gT t).IsSymm ∧ (gT t).det < 0 ∧
        einsteinTensor4 (gT t) (RicT t) + (ΛT t) • (gT t) = F.κ • (TmatT t)) := by
  refine condensed_variational_effectiveEpi_descent π F hinv_g ?_ hinv_Λ hinv_T hstat
  intro s t h
  have hEin := (condensed_variational_einstein_iff S F).mp hstat
  have hs := hEin s
  rw [hinv_g s t h, hinv_Λ s t h, hinv_T s t h] at hs
  apply einsteinTensor4_injective _ (coframeMetric_det_neg (F.coframe.e t) (F.coframe.nondeg t)).ne
  exact add_right_cancel (hs.trans (hEin t).symm)

/-! ## Rescaling a prescribed two-term density -/

/-- A nonzero curvature coefficient suffices for the rescaling.
For Λcut = 0 the whole density vanishes independently of Ric. -/
theorem spectral_density_stationarity_iff_of_nonzero_scale
    (g Ric : Matrix (Fin 4) (Fin 4) ℝ) (c₀ c₂ Λcut : ℝ)
    (hg_sym : g.IsSymm) (hg_det : g.det < 0) (hRic_sym : Ric.IsSymm)
    (hscale_ne : c₂ * Λcut ^ 2 ≠ 0) :
    let Λeff : ℝ := -(c₀ * Λcut ^ 2) / (2 * c₂)
    (∀ h : Matrix (Fin 4) (Fin 4) ℝ, h.IsSymm →
      deriv (fun ε : ℝ =>
        Real.sqrt (-(g + ε • h).det) *
          (c₀ * Λcut ^ 4 + c₂ * Λcut ^ 2 * scalarCurvature4 (g + ε • h) Ric)) 0 = 0) ↔
    einsteinTensor4 g Ric + Λeff • g = 0 := by
  intro Λeff
  have hc₂ : c₂ ≠ 0 := fun he => hscale_ne (by rw [he, zero_mul])
  have hfun : ∀ h : Matrix (Fin 4) (Fin 4) ℝ,
      (fun ε : ℝ =>
        Real.sqrt (-(g + ε • h).det) *
          (c₀ * Λcut ^ 4 + c₂ * Λcut ^ 2 * scalarCurvature4 (g + ε • h) Ric)) =
      fun ε : ℝ => (c₂ * Λcut ^ 2) * einsteinHilbertLagrangian (g + ε • h) Ric Λeff := by
    intro h
    funext ε
    unfold einsteinHilbertLagrangian
    have hconst : c₀ * Λcut ^ 4 + c₂ * Λcut ^ 2 * scalarCurvature4 (g + ε • h) Ric =
        (c₂ * Λcut ^ 2) * (scalarCurvature4 (g + ε • h) Ric - 2 * Λeff) := by
      simp only [Λeff]
      field_simp [hc₂]
      ring
    rw [hconst]
    ring
  have hiff := variational_stationarity_iff_einstein_eq g Ric 0 Λeff 0
    hg_sym hg_det hRic_sym Matrix.isSymm_zero
  simp only [zero_mul, add_zero, zero_smul] at hiff
  rw [← hiff]
  refine forall_congr' fun h => imp_congr_right fun _ => ?_
  rw [hfun h, deriv_const_mul_field, mul_eq_zero, or_iff_right hscale_ne]

/-- Positive-coefficient specialization for a prescribed two-term density.
The effective Λ is a ratio of the supplied coefficients. -/
theorem condensed_spectral_action_einstein_coupling
    (g Ric : Matrix (Fin 4) (Fin 4) ℝ) (c₀ c₂ Λcut : ℝ)
    (hg_sym : g.IsSymm) (hg_det : g.det < 0) (hRic_sym : Ric.IsSymm)
    (hc₂ : 0 < c₂) (hΛcut : 0 < Λcut) :
    let Λeff : ℝ := -(c₀ * Λcut ^ 2) / (2 * c₂)
    (∀ h : Matrix (Fin 4) (Fin 4) ℝ, h.IsSymm →
      deriv (fun ε : ℝ =>
        Real.sqrt (-(g + ε • h).det) *
          (c₀ * Λcut ^ 4 + c₂ * Λcut ^ 2 * scalarCurvature4 (g + ε • h) Ric)) 0 = 0) ↔
    einsteinTensor4 g Ric + Λeff • g = 0 := by
  exact spectral_density_stationarity_iff_of_nonzero_scale g Ric c₀ c₂ Λcut
    hg_sym hg_det hRic_sym (by positivity)

/-! ## Checks on the volume factor and the source -/

/-- With g the Minkowski matrix and Ric prescribed as Λ • g the vacuum algebraic
equation holds. The scalar contraction alone has nonzero derivative along g.
These data model a relation at one point and do not construct de Sitter spacetime. -/
theorem omitting_volume_variation_breaks_deSitter (Λ : ℝ) (hΛ : Λ ≠ 0) :
    (einsteinTensor4 minkowski4 (Λ • minkowski4) + Λ • minkowski4 = 0) ∧
    (deriv (fun ε : ℝ => scalarCurvature4 (minkowski4 + ε • minkowski4) (Λ • minkowski4)) 0 ≠ 0) := by
  have hg_det : minkowski4.det < 0 := by rw [minkowski4_det]; norm_num
  have hg_ne : minkowski4.det ≠ 0 := ne_of_lt hg_det
  have hunit : IsUnit minkowski4.det := isUnit_iff_ne_zero.mpr hg_ne
  have hinv_mul : minkowski4⁻¹ * minkowski4 = 1 := Matrix.nonsing_inv_mul minkowski4 hunit
  have htr1 : (1 : Matrix (Fin 4) (Fin 4) ℝ).trace = 4 := by
    simp [Matrix.trace, Matrix.diag]
  have hR : scalarCurvature4 minkowski4 (Λ • minkowski4) = 4 * Λ := by
    unfold scalarCurvature4
    rw [Matrix.mul_smul, hinv_mul, Matrix.trace_smul, smul_eq_mul, htr1]
    ring
  constructor
  · unfold einsteinTensor4
    rw [hR]
    ext i j
    simp only [Matrix.add_apply, Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul,
      Matrix.zero_apply]
    ring
  · have hd := (hasDerivAt_trace_inv_mul minkowski4 minkowski4 (Λ • minkowski4) hg_ne).deriv
    change deriv (fun ε : ℝ => ((minkowski4 + ε • minkowski4)⁻¹ * (Λ • minkowski4)).trace) 0 ≠ 0
    rw [hd]
    rw [Matrix.mul_smul, hinv_mul, Matrix.smul_mul, Matrix.one_mul, Matrix.smul_mul,
      hinv_mul, Matrix.trace_smul, smul_eq_mul, htr1]
    intro h0
    apply hΛ
    linarith

/-- Failure of the algebraic equation implies existence of a symmetric detecting direction. -/
theorem offShell_ricci_gives_nonzero_variation
    (g Ric Tmat : Matrix (Fin 4) (Fin 4) ℝ) (Λ κ : ℝ)
    (hg_sym : g.IsSymm) (hg_det : g.det < 0)
    (hRic_sym : Ric.IsSymm) (hT_sym : Tmat.IsSymm)
    (hoff : einsteinTensor4 g Ric + Λ • g ≠ κ • Tmat) :
    ∃ h : Matrix (Fin 4) (Fin 4) ℝ, h.IsSymm ∧
      deriv (fun ε : ℝ => einsteinHilbertLagrangian (g + ε • h) Ric Λ) 0 +
        κ * Real.sqrt (-g.det) * (g⁻¹ * Tmat * g⁻¹ * h).trace ≠ 0 := by
  by_contra hall
  push Not at hall
  exact hoff ((variational_stationarity_iff_einstein_eq g Ric Tmat Λ κ
    hg_sym hg_det hRic_sym hT_sym).mp hall)

end

end D0.Condensed
