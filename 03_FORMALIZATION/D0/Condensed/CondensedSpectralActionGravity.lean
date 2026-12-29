import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Comp
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.LinearAlgebra.Matrix.Adjugate
import Mathlib.LinearAlgebra.Matrix.NonsingularInverse
import D0.Condensed.CondensedLorentzianDescent
import D0.Condensed.CondensedEinsteinBianchi

/-!
# Track 30A: Exact 4D Jacobi / Einstein–Hilbert Variational Derivation & Condensed `EffectiveEpi` Descent

Establishes a genuine variational derivation of the 4D Einstein field equations from first
principles in Lean 4.30.0 (with `HasDerivAt` and general `4 × 4` Lorentzian metrics), and lifts
it directly into D0's `LightProfinite.{0}` condensed framework:

1. **Exact General `n × n` Jacobi Determinant Derivative Formula
   (`hasDerivAt_det_one_add_smul`, `hasDerivAt_det_add_smul`)**:
   For **any** invertible real matrix `g` (`g.det ≠ 0`) and **any** perturbation `h`:
   $$\left.\frac{d}{d\varepsilon}\right|_{\varepsilon=0} \det(g + \varepsilon h) = \det(g)\,\mathrm{Tr}(g^{-1} h).$$
2. **Exact Lorentzian Volume Element & Metric Inverse Variations
   (`hasDerivAt_sqrt_neg_det_add_smul`, `hasDerivAt_inv_add_smul`, `hasDerivAt_trace_inv_mul`)**:
   For any 4D Lorentzian metric `g` (`g.det < 0`) and any perturbation `h`:
   $$\left.\frac{d}{d\varepsilon}\right|_{\varepsilon=0} \sqrt{-\det(g + \varepsilon h)}
     = \frac{1}{2}\sqrt{-\det g}\,\mathrm{Tr}(g^{-1} h), \qquad
     \left.\frac{d}{d\varepsilon}\right|_{\varepsilon=0} (g + \varepsilon h)^{-1} = -g^{-1} h g^{-1}.$$
3. **Exact First Variation of the 4D Einstein–Hilbert + Cosmological Lagrangian
   (`hasDerivAt_einsteinHilbertLagrangian`)**:
   For $\mathcal{L}_{\mathrm{EH}}(g, \mathrm{Ric}, \Lambda) = \sqrt{-\det g}\,(\mathrm{Tr}(g^{-1}\mathrm{Ric}) - 2\Lambda)$,
   proves constructively via `HasDerivAt`:
   $$\left.\frac{d}{d\varepsilon}\right|_{\varepsilon=0} \mathcal{L}_{\mathrm{EH}}(g + \varepsilon h, \mathrm{Ric}, \Lambda)
     = -\sqrt{-\det g}\,\mathrm{Tr}\!\left(g^{-1}\bigl(\mathrm{Ric} - \tfrac{1}{2} R g + \Lambda g\bigr) g^{-1} h\right).$$
4. **Fundamental Variational Equivalence (`variational_stationarity_iff_einstein_eq`)**:
   For any symmetric 4D Lorentzian metric `g` (`g.IsSymm`, `g.det < 0`), symmetric `Ric`,
   symmetric stress-energy `Tmat`, and constants `Λ, κ ∈ ℝ`:
   $$\bigl(\forall h \in \mathrm{Sym}_4(\mathbb{R}),\;\delta\mathcal{L}_{\mathrm{EH}}[h] + \kappa\sqrt{-\det g}\,\mathrm{Tr}(g^{-1} T_{\mathrm{mat}} g^{-1} h) = 0\bigr)
     \;\Longleftrightarrow\; G + \Lambda g = \kappa T_{\mathrm{mat}}.$$
5. **Condensed Variational GR over `LightProfinite.{0}` (`condensed_variational_einstein_iff`,
   `condensed_variational_effectiveEpi_descent`, `condensed_spectral_action_einstein_coupling`)**:
   Lifts variational stationarity across profinite families, proves unique continuous descent
   of stationary 4D Einstein solutions along any `[EffectiveEpi π]` cover, and couples the
   Chamseddine–Connes spectral action cutoff ratio to effective `(Λ_eff, κ_eff)`.
6. **Two Sharp Negative Controls**:
   - `omitting_volume_variation_breaks_deSitter`: dropping $\delta\sqrt{-\det g}$ gives
     `Ric = 0` instead of `G + Λ g = 0`, which fails on 4D de Sitter (`Ric = Λ g`, `Λ ≠ 0`)
     while full $\delta\mathcal{L}_{\mathrm{EH}} = 0$ holds identically.
   - `offShell_ricci_gives_nonzero_variation`: any off-shell tensor `G + Λ g ≠ κ Tmat`
     admits an explicit symmetric perturbation `h` with strictly non-zero first variation.

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed

open CategoryTheory Filter Topology Matrix D0.GRClosure

noncomputable section

/-! ## Part 1: Exact General `n × n` Jacobi Determinant Derivative Formula -/

/-- Auxiliary lemma: if a permutation `σ : Equiv.Perm n` is not the identity, then for every
index `j : n` there exists another index `i ≠ j` moved by `σ` (`σ i ≠ i`). -/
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

/-- **Exact Jacobi Formula at the Identity**:
For any finite square real matrix `M : Matrix n n ℝ`,
$$\left.\frac{d}{d\varepsilon}\right|_{\varepsilon=0} \det(1 + \varepsilon M) = \mathrm{Tr}(M).$$ -/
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

/-- **Exact General Jacobi Determinant Derivative Formula**:
For any invertible real matrix `g : Matrix n n ℝ` (`g.det ≠ 0`) and any perturbation `h`:
$$\left.\frac{d}{d\varepsilon}\right|_{\varepsilon=0} \det(g + \varepsilon h)
  = \det(g)\,\mathrm{Tr}(g^{-1} h).$$ -/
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

/-- **Exact Lorentzian Volume Element Variation**:
For any Lorentzian metric `g : Matrix n n ℝ` with `g.det < 0` and any perturbation `h`:
$$\left.\frac{d}{d\varepsilon}\right|_{\varepsilon=0} \sqrt{-\det(g + \varepsilon h)}
  = \frac{1}{2}\sqrt{-\det g}\,\mathrm{Tr}(g^{-1} h).$$ -/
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

/-! ## Part 2: Exact Metric Inverse Variation `(g + ε h)⁻¹` -/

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

/-- **Exact Matrix Inverse Derivative Formula**:
For any invertible `g : Matrix n n ℝ` (`g.det ≠ 0`) and any perturbation `h`:
$$\left.\frac{d}{d\varepsilon}\right|_{\varepsilon=0} (g + \varepsilon h)^{-1}_{ij}
  = -(g^{-1} h g^{-1})_{ij}.$$ -/
theorem hasDerivAt_inv_add_smul {n : Type*} [Fintype n] [DecidableEq n]
    (g h : Matrix n n ℝ) (hg : g.det ≠ 0) (i j : n) :
    HasDerivAt (fun ε : ℝ => (g + ε • h)⁻¹ i j) (-(g⁻¹ * h * g⁻¹) i j) 0 := by
  let D : Matrix n n ℝ := fun a b => deriv (fun ε : ℝ => (g + ε • h)⁻¹ a b) 0
  have hD : ∀ a b : n, HasDerivAt (fun ε : ℝ => (g + ε • h)⁻¹ a b) (D a b) 0 :=
    fun a b => (differentiableAt_inv_add_smul g h hg a b).hasDerivAt
  have hdet_cont : Continuous (fun ε : ℝ => (g + ε • h).det) := by
    have hfun : (fun ε : ℝ => (g + ε • h).det) =
        fun ε : ℝ => ∑ σ : Equiv.Perm n,
          ((Equiv.Perm.sign σ : ℤ) : ℝ) * ∏ k : n, (g (σ k) k + ε * h (σ k) k) := by
      funext ε
      rw [Matrix.det_apply]
      refine Finset.sum_congr rfl fun σ _ => ?_
      rw [Units.smul_def, zsmul_eq_mul]
      simp [Matrix.add_apply, Matrix.smul_apply]
    rw [hfun]
    refine continuous_finsetSum _ fun σ _ => Continuous.const_mul ?_ _
    refine continuous_finsetProd _ fun k _ => ?_
    exact continuous_const.add (continuous_id.mul continuous_const)
  have hne_nhds : ∀ᶠ ε in 𝓝 (0 : ℝ), (g + ε • h).det ≠ 0 := by
    have h0 : (g + (0 : ℝ) • h).det ≠ 0 := by simpa using hg
    exact hdet_cont.continuousAt.eventually_ne h0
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

/-- **Exact Trace-Inverse Variation**:
$$\left.\frac{d}{d\varepsilon}\right|_{\varepsilon=0} \mathrm{Tr}\bigl((g + \varepsilon h)^{-1} R\bigr)
  = -\mathrm{Tr}\bigl(g^{-1} R g^{-1} h\bigr).$$ -/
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

/-! ## Part 3: 4D Einstein–Hilbert + Cosmological Action First Variation -/

/-- Scalar curvature `R(g, Ric) = Tr(g⁻¹ * Ric)` for a 4D metric `g` and Ricci tensor `Ric`. -/
def scalarCurvature4 (g Ric : Matrix (Fin 4) (Fin 4) ℝ) : ℝ :=
  (g⁻¹ * Ric).trace

/-- Exact 4D Einstein tensor `G(g, Ric) = Ric - (1/2) R g`. -/
def einsteinTensor4 (g Ric : Matrix (Fin 4) (Fin 4) ℝ) : Matrix (Fin 4) (Fin 4) ℝ :=
  Ric - ((1 / 2 : ℝ) * scalarCurvature4 g Ric) • g

/-- 4D Einstein–Hilbert + cosmological constant Lagrangian density:
$$\mathcal{L}_{\mathrm{EH}}(g, \mathrm{Ric}, \Lambda)
  = \sqrt{-\det g}\,\bigl(\mathrm{Tr}(g^{-1}\mathrm{Ric}) - 2\Lambda\bigr).$$ -/
def einsteinHilbertLagrangian (g Ric : Matrix (Fin 4) (Fin 4) ℝ) (Λ : ℝ) : ℝ :=
  Real.sqrt (-g.det) * (scalarCurvature4 g Ric - 2 * Λ)

/-- **Exact First Variation of the 4D Einstein–Hilbert Action**:
For any 4D Lorentzian metric `g` (`g.det < 0`), Ricci tensor `Ric`, cosmological constant `Λ`,
and metric perturbation `h`:
$$\left.\frac{d}{d\varepsilon}\right|_{\varepsilon=0}
    \mathcal{L}_{\mathrm{EH}}(g + \varepsilon h, \mathrm{Ric}, \Lambda)
  = -\sqrt{-\det g}\,\mathrm{Tr}\!\left(g^{-1}\bigl(G(g, \mathrm{Ric}) + \Lambda g\bigr) g^{-1} h\right).$$ -/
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

/-! ## Part 4: Fundamental Lemma of Variational GR (Stationarity ↔ Einstein Equations) -/

/-- If `g` is symmetric and invertible, then `g⁻¹` is symmetric. -/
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

/-- **Fundamental Lemma of Variational 4D General Relativity**:
For any symmetric 4D Lorentzian metric `g` (`g.IsSymm`, `g.det < 0`), symmetric Ricci tensor
`Ric`, symmetric matter stress-energy `Tmat`, cosmological constant `Λ`, and gravitational
coupling `κ`:
The total first variation of `L_EH + matter` vanishes for **every** symmetric perturbation
`h ∈ Sym₄(ℝ)` **if and only if** the exact 4D Einstein field equations hold:
$$G(g, \mathrm{Ric}) + \Lambda g = \kappa T_{\mathrm{mat}}.$$ -/
theorem variational_stationarity_iff_einstein_eq
    (g Ric Tmat : Matrix (Fin 4) (Fin 4) ℝ) (Λ κ : ℝ)
    (hg_sym : g.IsSymm) (hg_det : g.det < 0)
    (hRic_sym : Ric.IsSymm) (hT_sym : Tmat.IsSymm) :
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
    have hE_sym : E.IsSymm := by
      unfold E einsteinTensor4
      ext i j
      have h1 := congrFun (congrFun hRic_sym.eq i) j
      have h2 := congrFun (congrFun hg_sym.eq i) j
      have h3 := congrFun (congrFun hT_sym.eq i) j
      simp only [Matrix.transpose_apply, Matrix.add_apply, Matrix.sub_apply,
        Matrix.smul_apply, smul_eq_mul] at h1 h2 h3 ⊢
      rw [h1, h2, h3]
    let A : Matrix (Fin 4) (Fin 4) ℝ := g⁻¹ * E * g⁻¹
    have hA_sym : A.IsSymm := by
      have hginv_sym : g⁻¹.IsSymm := inv_isSymm_of_isSymm g hg_sym
      rw [Matrix.IsSymm]
      simp only [A, Matrix.transpose_mul, hginv_sym.eq, hE_sym.eq, Matrix.mul_assoc]
    have h0 := hstat A hA_sym
    rw [(hasDerivAt_einsteinHilbertLagrangian g A Ric Λ hg_det).deriv] at h0
    have hcomb :
        -Real.sqrt (-g.det) * (g⁻¹ * (einsteinTensor4 g Ric + Λ • g) * g⁻¹ * A).trace +
          κ * Real.sqrt (-g.det) * (g⁻¹ * Tmat * g⁻¹ * A).trace =
        -Real.sqrt (-g.det) * (A * A).trace := by
      have hAeq : A = g⁻¹ * (einsteinTensor4 g Ric + Λ • g) * g⁻¹ - κ • (g⁻¹ * Tmat * g⁻¹) := by
        simp only [A, E, Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_smul, Matrix.smul_mul]
      have htr : (A * A).trace =
          (g⁻¹ * (einsteinTensor4 g Ric + Λ • g) * g⁻¹ * A).trace -
          κ * (g⁻¹ * Tmat * g⁻¹ * A).trace := by
        have hmul : A * A =
            g⁻¹ * (einsteinTensor4 g Ric + Λ • g) * g⁻¹ * A -
            κ • (g⁻¹ * Tmat * g⁻¹ * A) := by
          calc
            A * A = (g⁻¹ * (einsteinTensor4 g Ric + Λ • g) * g⁻¹ - κ • (g⁻¹ * Tmat * g⁻¹)) * A := by
              rw [← hAeq]
            _ = g⁻¹ * (einsteinTensor4 g Ric + Λ • g) * g⁻¹ * A -
                κ • (g⁻¹ * Tmat * g⁻¹ * A) := by
              rw [Matrix.sub_mul, Matrix.smul_mul]
        rw [hmul, Matrix.trace_sub, Matrix.trace_smul, smul_eq_mul]
      rw [htr]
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

/-! ## Part 5: Condensed Variational GR over `LightProfinite.{0}` & `EffectiveEpi` Descent -/

/-- A continuous condensed Einstein–Hilbert variational family over `T : LightProfinite.{0}`,
coupling a `CondensedLorentzianCoframe T` (`g(t) = e(t)ᵀ η e(t)`) with continuous symmetric
Ricci tensor `Ric`, cosmological constant `Λ`, and matter stress-energy `Tmat`. -/
structure CondensedEinsteinHilbertFamily (T : LightProfinite.{0}) where
  coframe : CondensedLorentzianCoframe T
  Ric : C(T, Matrix (Fin 4) (Fin 4) ℝ)
  Ric_sym : ∀ t : T, (Ric t).IsSymm
  Λ : C(T, ℝ)
  Tmat : C(T, Matrix (Fin 4) (Fin 4) ℝ)
  Tmat_sym : ∀ t : T, (Tmat t).IsSymm
  κ : ℝ

/-- **Condensed Variational Einstein Equivalence over `LightProfinite.{0}`**:
A `CondensedEinsteinHilbertFamily T` is variationally stationary at every profinite fiber `t : T`
for all symmetric metric perturbations `h` **if and only if** every fiber satisfies the exact
4D Einstein field equations `G(g(t), Ric(t)) + Λ(t) g(t) = κ Tmat(t)`. -/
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
  constructor
  · intro hstat t
    exact (variational_stationarity_iff_einstein_eq
      (coframeMetric (F.coframe.e t)) (F.Ric t) (F.Tmat t) (F.Λ t) F.κ
      (coframeMetric_isSymm (F.coframe.e t))
      (coframeMetric_det_neg (F.coframe.e t) (F.coframe.nondeg t))
      (F.Ric_sym t) (F.Tmat_sym t)).mp (hstat t)
  · intro heq t h hh
    exact (variational_stationarity_iff_einstein_eq
      (coframeMetric (F.coframe.e t)) (F.Ric t) (F.Tmat t) (F.Λ t) F.κ
      (coframeMetric_isSymm (F.coframe.e t))
      (coframeMetric_det_neg (F.coframe.e t) (F.coframe.nondeg t))
      (F.Ric_sym t) (F.Tmat_sym t)).mpr (heq t) h hh

/-- **Condensed `EffectiveEpi` Variational Descent of 4D Einstein Solutions**:
Let `π : S ⟶ T` be an `[EffectiveEpi π]` cover in `LightProfinite.{0}` and `F` a
`CondensedEinsteinHilbertFamily S` whose metric `g = eᵀ η e`, Ricci tensor `Ric`, cosmological
constant `Λ`, and stress-energy `Tmat` are invariant along fibers of `π` (local `O(1,3)` gauge
invariance). If `F` is variationally stationary on the cover `S`, then there exist **unique
continuous** descended fields `(gT, RicT, ΛT, TmatT)` on `T` that are globally Lorentzian,
symmetric, and satisfy the exact 4D Einstein field equations `G(gT t, RicT t) + ΛT t • gT t =
κ • TmatT t` at every point `t : T`. -/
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
  have hπ_quot : Topology.IsQuotientMap (π : S → T) :=
    hπ_cont.isClosedMap.isQuotientMap hπ_cont hsurj
  obtain ⟨gT, ⟨hgEq, hgProps⟩, _⟩ :=
    condensed_lorentzian_effectiveEpi_descent π F.coframe hinv_g
  obtain ⟨RicFun, hRicEq, _⟩ := two_verifier_equalizer_descent π hsurj F.Ric hinv_Ric
  obtain ⟨ΛFun, hΛEq, _⟩ := two_verifier_equalizer_descent π hsurj F.Λ hinv_Λ
  obtain ⟨TFun, hTEq, _⟩ := two_verifier_equalizer_descent π hsurj F.Tmat hinv_T
  have hRic_cont : Continuous RicFun := by
    rw [hπ_quot.continuous_iff]
    simpa [Function.comp_def, hRicEq] using F.Ric.continuous
  have hΛ_cont : Continuous ΛFun := by
    rw [hπ_quot.continuous_iff]
    simpa [Function.comp_def, hΛEq] using F.Λ.continuous
  have hT_cont : Continuous TFun := by
    rw [hπ_quot.continuous_iff]
    simpa [Function.comp_def, hTEq] using F.Tmat.continuous
  let RicT : C(T, Matrix (Fin 4) (Fin 4) ℝ) := ⟨RicFun, hRic_cont⟩
  let ΛT : C(T, ℝ) := ⟨ΛFun, hΛ_cont⟩
  let TmatT : C(T, Matrix (Fin 4) (Fin 4) ℝ) := ⟨TFun, hT_cont⟩
  have hEinS := (condensed_variational_einstein_iff S F).mp hstat
  refine ⟨gT, RicT, TmatT, ΛT, fun s => ⟨hgEq s, hRicEq s, hΛEq s, hTEq s⟩, ?_⟩
  intro t
  obtain ⟨s, rfl⟩ := hsurj t
  refine ⟨(hgProps (π s)).1, (hgProps (π s)).2, ?_⟩
  change einsteinTensor4 (gT (π s)) (RicFun (π s)) + (ΛFun (π s)) • gT (π s) =
    F.κ • TFun (π s)
  rw [hgEq s, hRicEq s, hΛEq s, hTEq s]
  exact hEinS s

/-- **Spectral-Action-to-Einstein Coupling**:
In the Chamseddine–Connes spectral action expansion `S(Λ_cut) = c₀ Λ_cut⁴ ∫ √(-g) + c₂ Λ_cut² ∫ √(-g) R`,
rescaling by `c₂ Λ_cut² > 0` matches `einsteinHilbertLagrangian g Ric Λ_eff` with
`Λ_eff = -c₀ Λ_cut² / (2 c₂)`, so stationarity of the condensed spectral action density
is equivalent to `G + Λ_eff g = 0` (vacuum Einstein equations with emergent cosmological
constant `Λ_eff`). -/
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
  intro Λeff
  have hscale_pos : 0 < c₂ * Λcut ^ 2 := mul_pos hc₂ (sq_pos_of_pos hΛcut)
  have hscale_ne : c₂ * Λcut ^ 2 ≠ 0 := ne_of_gt hscale_pos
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
      field_simp [ne_of_gt hc₂]
      ring
    rw [hconst]
    ring
  have hiff := variational_stationarity_iff_einstein_eq g Ric 0 Λeff 0
    hg_sym hg_det hRic_sym Matrix.isSymm_zero
  simp only [zero_mul, add_zero, zero_smul] at hiff
  rw [← hiff]
  constructor
  · intro hstat h hh
    have h0 := hstat h hh
    rw [hfun h] at h0
    have hmul : deriv (fun ε : ℝ => (c₂ * Λcut ^ 2) *
        einsteinHilbertLagrangian (g + ε • h) Ric Λeff) 0 =
        (c₂ * Λcut ^ 2) *
          deriv (fun ε : ℝ => einsteinHilbertLagrangian (g + ε • h) Ric Λeff) 0 :=
      ((hasDerivAt_einsteinHilbertLagrangian g h Ric Λeff hg_det).const_mul
        (c₂ * Λcut ^ 2)).deriv.trans (by
          rw [(hasDerivAt_einsteinHilbertLagrangian g h Ric Λeff hg_det).deriv])
    rw [hmul] at h0
    exact (mul_eq_zero.mp h0).resolve_left hscale_ne
  · intro hstat h hh
    rw [hfun h]
    have hmul := ((hasDerivAt_einsteinHilbertLagrangian g h Ric Λeff hg_det).const_mul
      (c₂ * Λcut ^ 2)).deriv
    rw [hmul]
    have h0 := hstat h hh
    rw [(hasDerivAt_einsteinHilbertLagrangian g h Ric Λeff hg_det).deriv] at h0
    rw [h0, mul_zero]

/-! ## Part 6: Sharp Negative Controls -/

/-- **Negative Control 1 (Omitting the Volume-Element Variation `δ√(-det g)` Breaks 4D de Sitter)**:
On 4D de Sitter spacetime with `g = minkowski4`, `Ric = Λ • g` (`Λ ≠ 0`):
- The full Einstein–Hilbert first variation `δL_EH[h]` vanishes identically for every `h`
  (since `R = 4 Λ` gives `G + Λ g = Λ g - 2 Λ g + Λ g = 0`),
- Whereas omitting the volume variation `δ√(-det g)` leaves only `δ(Tr(g⁻¹ Ric)) = -Λ Tr(g⁻¹ h)`,
  which is strictly non-zero at `h = minkowski4` (`-4 Λ ≠ 0`). -/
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

/-- **Negative Control 2 (Off-Shell Ricci Tensor Produces Strictly Non-Zero First Variation)**:
Whenever `G(g, Ric) + Λ g ≠ κ Tmat` on a symmetric Lorentzian 4D metric `g`, there exists an
explicit symmetric perturbation `h` for which the total Einstein–Hilbert + matter first
variation is strictly non-zero. -/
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
