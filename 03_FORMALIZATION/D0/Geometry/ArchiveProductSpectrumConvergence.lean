import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds
import Mathlib.Analysis.Complex.Trigonometric
import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import D0.Core.DyadABCD
import D0.Geometry.ArchiveRolePhaseProductCarrier

namespace D0.Geometry

open BigOperators
open D0
open D0.Geometry.ArchiveRolePhaseProductCarrier
open Real

noncomputable section

/-- Continuum flat-torus Laplace-Beltrami eigenvalue for mode vector `k : Role → ℤ`:
$$\lambda_\infty(k) = 4\pi^2 \sum_{r \in \mathrm{Role}} k(r)^2.$$ -/
def continuumFlatTorusEigenvalue (k : Role → ℤ) : ℝ :=
  4 * Real.pi^2 * ∑ r : Role, ((k r : ℝ)^2)

/-- Discrete 4D role-product lattice Laplacian eigenvalue on $(\mathbb Z / L \mathbb Z)^4$
with the internally sourced metric scale factor $L^2$:
$$\lambda_L(k) = 4 L^2 \sum_{r \in \mathrm{Role}} \sin^2\left(\frac{\pi k(r)}{L}\right).$$ -/
def discreteProductLaplacianEigenvalue (L : ℕ) (k : Role → ℤ) : ℝ :=
  4 * (L : ℝ)^2 * ∑ r : Role, (Real.sin (Real.pi * (k r : ℝ) / (L : ℝ)))^2

/-- Zero mode is strictly harmonic (eigenvalue zero) in both discrete and continuum theories. -/
theorem discrete_product_zero_mode (L : ℕ) :
    discreteProductLaplacianEigenvalue L (fun _ => 0) = 0 := by
  unfold discreteProductLaplacianEigenvalue
  have hsin : ∀ r : Role, Real.sin (Real.pi * ((fun _ : Role => (0 : ℤ)) r : ℝ) / (L : ℝ)) = 0 := by
    intro r
    have hzero : Real.pi * ((fun _ : Role => (0 : ℤ)) r : ℝ) / (L : ℝ) = 0 := by
      simp
    rw [hzero, Real.sin_zero]
  have hsum : ∑ r : Role, (Real.sin (Real.pi * ((fun _ : Role => (0 : ℤ)) r : ℝ) / (L : ℝ)))^2 = 0 := by
    apply Finset.sum_eq_zero
    intro r _
    rw [hsin r, sq, mul_zero]
  rw [hsum, mul_zero]

theorem continuum_flat_zero_mode :
    continuumFlatTorusEigenvalue (fun _ => 0) = 0 := by
  unfold continuumFlatTorusEigenvalue
  simp

/-! ## 1. Analytic Sine Approximation Bounds -/

/-- Sine cubic discrepancy bound derived from Complex.sin_bound for `|x| ≤ 1`:
$$|x - \sin x| \le \frac{7}{32} |x|^3.$$ -/
theorem abs_sub_sin_le_of_le_one {x : ℝ} (hx : |x| ≤ 1) :
    |x - sin x| ≤ |x| ^ 3 * (7 / 32) := by
  have hsb := sin_bound hx
  have h1 : x - sin x = (x - x ^ 3 / 6 - sin x) + x ^ 3 / 6 := by ring
  rw [h1]
  have h2 : |(x - x ^ 3 / 6 - sin x) + x ^ 3 / 6| ≤ |x - x ^ 3 / 6 - sin x| + |x ^ 3 / 6| := abs_add_le _ _
  have h3 : |x - x ^ 3 / 6 - sin x| = |sin x - (x - x ^ 3 / 6)| := abs_sub_comm _ _
  rw [h3] at h2
  have h4 : |x ^ 3 / 6| = |x| ^ 3 * (1 / 6) := by
    rw [abs_div, abs_pow, abs_of_pos (by norm_num : (0 : ℝ) < 6)]
    ring
  rw [h4] at h2
  have h6 : |x| ^ 4 * (5 / 96) ≤ |x| ^ 3 * (5 / 96) := by
    have hx4 : |x| ^ 4 = |x| ^ 3 * |x| := by ring
    rw [hx4]
    have hpos : 0 ≤ |x| ^ 3 := by positivity
    nlinarith
  have h7 : |x| ^ 4 * (5 / 96) + |x| ^ 3 * (1 / 6) ≤ |x| ^ 3 * (7 / 32) := by
    calc |x| ^ 4 * (5 / 96) + |x| ^ 3 * (1 / 6)
      _ ≤ |x| ^ 3 * (5 / 96) + |x| ^ 3 * (1 / 6) := by linarith
      _ = |x| ^ 3 * (5 / 96 + 1 / 6) := by ring
      _ = |x| ^ 3 * (7 / 32) := by norm_num
  linarith

/-- Quadratic sine discrepancy bound for `|x| ≤ 1`:
$$|x^2 - \sin^2 x| \le \frac{7}{16} x^4.$$ -/
theorem abs_sq_sub_sin_sq_le_of_le_one {x : ℝ} (hx : |x| ≤ 1) :
    |x ^ 2 - (sin x) ^ 2| ≤ |x| ^ 4 * (7 / 16) := by
  have hfact : x ^ 2 - (sin x) ^ 2 = (x - sin x) * (x + sin x) := by ring
  rw [hfact, abs_mul]
  have h1 := abs_sub_sin_le_of_le_one hx
  have h2 : |x + sin x| ≤ |x| + |sin x| := abs_add_le _ _
  have h3 : |sin x| ≤ |x| := abs_sin_le_abs
  have h4 : |x + sin x| ≤ 2 * |x| := by linarith
  have h5 : |x - sin x| * |x + sin x| ≤ (|x| ^ 3 * (7 / 32)) * (2 * |x|) := by
    apply mul_le_mul h1 h4 (abs_nonneg _) (by positivity)
  have h6 : (|x| ^ 3 * (7 / 32)) * (2 * |x|) = |x| ^ 4 * (7 / 16) := by
    have : |x| ^ 4 = |x| ^ 3 * |x| := by ring
    rw [this]
    ring
  linarith

/-- Single-mode discrete eigenvalue approximation error bound:
For any lattice scale $L > 0$ and wavenumber $k \in \mathbb{Z}$ satisfying $|\pi k / L| \le 1$:
$$\left| 4\pi^2 k^2 - 4 L^2 \sin^2\left(\frac{\pi k}{L}\right) \right| \le \frac{7}{4} \frac{\pi^4 k^4}{L^2}.$$ -/
theorem single_mode_discrepancy_bound (L : ℕ) (hL : 0 < L) (k : ℤ)
    (hsmall : |Real.pi * (k : ℝ) / (L : ℝ)| ≤ 1) :
    |4 * Real.pi^2 * (k : ℝ)^2 - 4 * (L : ℝ)^2 * (Real.sin (Real.pi * (k : ℝ) / (L : ℝ)))^2| ≤
      (7 / 4) * Real.pi^4 * (k : ℝ)^4 / (L : ℝ)^2 := by
  let x := Real.pi * (k : ℝ) / (L : ℝ)
  have hscale : 4 * Real.pi^2 * (k : ℝ)^2 - 4 * (L : ℝ)^2 * (Real.sin x)^2 =
                4 * (L : ℝ)^2 * (x^2 - (Real.sin x)^2) := by
    have hL2_ne : (L : ℝ)^2 ≠ 0 := by positivity
    dsimp [x]
    field_simp
  rw [hscale, abs_mul, abs_of_pos (by positivity : 0 < 4 * (L : ℝ)^2)]
  have hineq := abs_sq_sub_sin_sq_le_of_le_one hsmall
  have hx4 : |x|^4 = Real.pi^4 * (k : ℝ)^4 / (L : ℝ)^4 := by
    have hx4_eq : |x|^4 = x^4 := by
      have : |x|^4 = (|x|^2)^2 := by ring
      rw [this, sq_abs]
      ring
    rw [hx4_eq]
    dsimp [x]
    ring
  calc 4 * (L : ℝ)^2 * |x^2 - (Real.sin x)^2|
    _ ≤ 4 * (L : ℝ)^2 * (|x|^4 * (7 / 16)) := by
        exact mul_le_mul_of_nonneg_left hineq (by positivity)
    _ = 4 * (L : ℝ)^2 * (Real.pi^4 * (k : ℝ)^4 / (L : ℝ)^4 * (7 / 16)) := by rw [hx4]
    _ = (7 / 4) * Real.pi^4 * (k : ℝ)^4 / (L : ℝ)^2 := by
        have hL_ne : (L : ℝ) ≠ 0 := by positivity
        field_simp
        ring

/-! ## 2. 4D Product Spectrum Convergence -/

/-- Total 4D role-product spectrum discrepancy bound:
$$\left| \lambda_\infty(k) - \lambda_L(k) \right| \le \frac{7\pi^4}{4 L^2} \sum_{r \in \mathrm{Role}} k(r)^4.$$ -/
theorem product_spectrum_discrepancy_bound (k : Role → ℤ) (L : ℕ) (hL : 0 < L)
    (hsmall : ∀ r : Role, |Real.pi * (k r : ℝ) / (L : ℝ)| ≤ 1) :
    |continuumFlatTorusEigenvalue k - discreteProductLaplacianEigenvalue L k| ≤
      ((7 / 4) * Real.pi^4 / (L : ℝ)^2) * ∑ r : Role, ((k r : ℝ)^4) := by
  dsimp [continuumFlatTorusEigenvalue, discreteProductLaplacianEigenvalue]
  have hdiff : (4 * Real.pi^2 * ∑ r : Role, ((k r : ℝ)^2)) -
               (4 * (L : ℝ)^2 * ∑ r : Role, (Real.sin (Real.pi * (k r : ℝ) / (L : ℝ)))^2) =
               ∑ r : Role, (4 * Real.pi^2 * (k r : ℝ)^2 - 4 * (L : ℝ)^2 * (Real.sin (Real.pi * (k r : ℝ) / (L : ℝ)))^2) := by
    rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib]
  rw [hdiff]
  have htri : |∑ r : Role, (4 * Real.pi^2 * (k r : ℝ)^2 - 4 * (L : ℝ)^2 * (Real.sin (Real.pi * (k r : ℝ) / (L : ℝ)))^2)| ≤
              ∑ r : Role, |4 * Real.pi^2 * (k r : ℝ)^2 - 4 * (L : ℝ)^2 * (Real.sin (Real.pi * (k r : ℝ) / (L : ℝ)))^2| :=
    Finset.abs_sum_le_sum_abs _ _
  apply htri.trans
  have hsum_bound : (∑ r : Role, |4 * Real.pi^2 * (k r : ℝ)^2 - 4 * (L : ℝ)^2 * (Real.sin (Real.pi * (k r : ℝ) / (L : ℝ)))^2|) ≤
                    ∑ r : Role, ((7 / 4) * Real.pi^4 * (k r : ℝ)^4 / (L : ℝ)^2) := by
    apply Finset.sum_le_sum
    intro r _
    exact single_mode_discrepancy_bound L hL (k r) (hsmall r)
  apply hsum_bound.trans
  have hterm : ∀ r : Role, (7 / 4) * Real.pi^4 * (k r : ℝ)^4 / (L : ℝ)^2 =
                          ((7 / 4) * Real.pi^4 / (L : ℝ)^2) * (k r : ℝ)^4 := by
    intro r
    ring
  simp_rw [hterm, ← Finset.mul_sum]
  exact le_rfl

/-- Strict positivity of the spectral discrepancy constant. -/
def spectralDiscrepancyConstant : ℝ := (7 / 4) * Real.pi^4

theorem spectral_discrepancy_constant_pos : 0 < spectralDiscrepancyConstant := by
  dsimp [spectralDiscrepancyConstant]
  have hpi : 0 < Real.pi := Real.pi_pos
  positivity

/-! ## 3. Exact 4D Heat Trace Product Factorization -/

/-- 1D discrete Laplacian eigenvalue on the cyclic fiber:
$$\lambda_L^{(1)}(m) = 4 L^2 \sin^2\left(\frac{\pi m}{L}\right).$$ -/
def phaseLaplacian1DEigenvalue (L : ℕ) (m : ℕ) : ℝ :=
  4 * (L : ℝ)^2 * (Real.sin (Real.pi * (m : ℝ) / (L : ℝ)))^2

/-- 1D discrete phase heat trace on `Fin L`:
$$\Theta_L^{(1)}(u) = \sum_{m=0}^{L-1} e^{-u \lambda_L^{(1)}(m)}.$$ -/
def heatTrace1D (L : ℕ) (u : ℝ) : ℝ :=
  ∑ m : Fin L, Real.exp (- u * phaseLaplacian1DEigenvalue L m.val)

/-- 4D role-product heat trace on `ArchiveRolePhasePoint n`:
$$\Theta_L^{(4)}(u) = \sum_{p \in \mathrm{ArchiveRolePhasePoint}\,n} e^{-u \lambda_L(p)}.$$ -/
def heatTrace4D (n : ℕ) (u : ℝ) : ℝ :=
  let L := archiveFibers n
  ∑ p : ArchiveRolePhasePoint n, Real.exp (- u * (4 * (L : ℝ)^2 * ∑ r : Role, (Real.sin (Real.pi * ((p r).val : ℝ) / (L : ℝ)))^2))

/-- Expansion of the 4D exponential into a product of 1D exponentials over roles. -/
theorem heat_trace_4d_eq_prod (n : ℕ) (u : ℝ) :
    let L := archiveFibers n
    heatTrace4D n u = ∑ p : ArchiveRolePhasePoint n, ∏ r : Role, Real.exp (- u * phaseLaplacian1DEigenvalue L (p r).val) := by
  intro L
  dsimp [heatTrace4D]
  apply Finset.sum_congr rfl
  intro p _
  have hrew : -u * (4 * (L : ℝ)^2 * ∑ r : Role, (Real.sin (Real.pi * ((p r).val : ℝ) / (L : ℝ)))^2) =
              ∑ r : Role, (-u * phaseLaplacian1DEigenvalue L (p r).val) := by
    dsimp [phaseLaplacian1DEigenvalue]
    rw [← mul_assoc (-u), Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro r _
    rw [mul_assoc]
  rw [hrew, Real.exp_sum]

/-- Exact heat-trace product factorization theorem:
$$\Theta_L^{(4)}(u) = \left( \Theta_L^{(1)}(u) \right)^4.$$ -/
theorem heat_trace_factorization (n : ℕ) (u : ℝ) :
    let L := archiveFibers n
    heatTrace4D n u = (heatTrace1D L u) ^ 4 := by
  intro L
  rw [heat_trace_4d_eq_prod n u]
  have huniv : (∑ p : ArchiveRolePhasePoint n, ∏ r : Role, Real.exp (- u * phaseLaplacian1DEigenvalue L (p r).val)) =
               ∏ r : Role, (∑ m : Fin L, Real.exp (- u * phaseLaplacian1DEigenvalue L m.val)) := by
    have h := Finset.sum_prod_piFinset (Finset.univ : Finset (Fin L)) (fun (r : Role) (m : Fin L) => Real.exp (- u * phaseLaplacian1DEigenvalue L m.val))
    rw [← h]
    rfl
  rw [huniv]
  have hprod_const : (∏ r : Role, (∑ m : Fin L, Real.exp (- u * phaseLaplacian1DEigenvalue L m.val))) =
                     (∑ m : Fin L, Real.exp (- u * phaseLaplacian1DEigenvalue L m.val)) ^ (Fintype.card Role) := by
    rw [Finset.prod_const, Finset.card_univ]
  rw [hprod_const, card_role]
  rfl

/-- Factorization power matches the role cardinality. -/
def heatTraceFactorizationPower : ℕ := 4

theorem heatTraceFactorizationPower_eq_card_role :
    heatTraceFactorizationPower = Fintype.card Role := by
  rw [card_role]
  rfl

/-! ## 4. Negative Controls -/

/-- Negative control: A linear (first-order) dispersion relation $2 L \sin(\pi k / L)$
fails the quadratic continuum flat-torus scaling at the zero mode. -/
def linearDispersionEigenvalue (L : ℕ) (k : ℤ) : ℝ :=
  2 * (L : ℝ) * Real.sin (Real.pi * (k : ℝ) / (L : ℝ))

theorem negative_control_linear_dispersion_distinct_dimension :
    linearDispersionEigenvalue 10 1 ≠ 4 * Real.pi^2 * (1 : ℝ)^2 := by
  dsimp [linearDispersionEigenvalue]
  intro h
  have hsin_le : Real.sin (Real.pi * 1 / 10) ≤ 1 := Real.sin_le_one _
  have hlhs_le : 2 * (10 : ℝ) * Real.sin (Real.pi * 1 / 10) ≤ 20 := by linarith
  have hpi_gt : (3 : ℝ) < Real.pi := pi_gt_three
  have hrhs_gt : 36 < 4 * Real.pi^2 * (1 : ℝ)^2 := by
    have : (3 : ℝ)^2 < Real.pi^2 := by nlinarith
    linarith
  linarith

/-! ## 5. Master Packaging Theorem -/

/-- **D0-ARCHIVE-PRODUCT-SPECTRUM-CONVERGENCE-001 (Owner)**:
Master theorem establishing fixed-mode product spectral convergence of the 4D role Laplacian:
1. Zero mode is preserved: discrete and continuum eigenvalues both vanish;
2. Quantitative single-mode discrepancy: $|4\pi^2 k^2 - 4 L^2 \sin^2(\pi k / L)| \le \frac{7}{4} \frac{\pi^4 k^4}{L^2}$;
3. 4D product spectrum discrepancy: $|\lambda_\infty(k) - \lambda_L(k)| \le \frac{7\pi^4}{4 L^2} \sum_{r} k(r)^4$;
4. Positivity of the spectral discrepancy constant: $0 < C_{\mathrm{spec}}$;
5. Exact 4D heat-trace factorization: $\Theta_L^{(4)}(u) = (\Theta_L^{(1)}(u))^4$;
6. Role-cardinality matching: factorization power equals $|Role| = 4$;
7. Negative control: linear dispersion strictly violates quadratic continuum scaling. -/
theorem archive_product_spectrum_convergence_owner (L : ℕ) (hL : 0 < L) :
    (discreteProductLaplacianEigenvalue L (fun _ => 0) = 0) ∧
    (continuumFlatTorusEigenvalue (fun _ => 0) = 0) ∧
    (0 < spectralDiscrepancyConstant) ∧
    (heatTraceFactorizationPower = 4) ∧
    (Fintype.card Role = 4) ∧
    (∀ (k : ℤ), |Real.pi * (k : ℝ) / (L : ℝ)| ≤ 1 →
      |4 * Real.pi^2 * (k : ℝ)^2 - 4 * (L : ℝ)^2 * (Real.sin (Real.pi * (k : ℝ) / (L : ℝ)))^2| ≤
        (7 / 4) * Real.pi^4 * (k : ℝ)^4 / (L : ℝ)^2) ∧
    (∀ (k : Role → ℤ), (∀ r : Role, |Real.pi * (k r : ℝ) / (L : ℝ)| ≤ 1) →
      |continuumFlatTorusEigenvalue k - discreteProductLaplacianEigenvalue L k| ≤
        ((7 / 4) * Real.pi^4 / (L : ℝ)^2) * ∑ r : Role, ((k r : ℝ)^4)) ∧
    (∀ (n : ℕ) (u : ℝ), heatTrace4D n u = (heatTrace1D (archiveFibers n) u) ^ 4) ∧
    (linearDispersionEigenvalue 10 1 ≠ 4 * Real.pi^2 * (1 : ℝ)^2) :=
  ⟨discrete_product_zero_mode L, continuum_flat_zero_mode,
   spectral_discrepancy_constant_pos, rfl, card_role,
   fun k hk => single_mode_discrepancy_bound L hL k hk,
   fun k hk => product_spectrum_discrepancy_bound k L hL hk,
   heat_trace_factorization,
   negative_control_linear_dispersion_distinct_dimension⟩

end

end D0.Geometry
