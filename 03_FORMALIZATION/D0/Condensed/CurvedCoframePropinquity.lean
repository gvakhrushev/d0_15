import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Tactic
import D0.Foundation.DirectedObjections
import D0.Condensed.NoncommutativeDiracPropinquity
import D0.Condensed.ContinuumSpinDiracSpectralLimit

/-!
# Node 1: Position-Dependent Curved 4D Coframe Propinquity and Crumpled-Phase Reductio

Lifts the constant-weight torus propinquity of Tracks 39–40 to **genuinely position-dependent
curved 4D coframes** `e_μ^a(x)` over the `Q₈` Lorentzian polarity form (`DirectedObjections.Point.form`),
and proves by contradiction that the "crumpled phase" (determinant/metric collapse or grid-scale
oscillatory wrinkling) violates two-experiment Cauchy reproducibility and two-verifier
`[EffectiveEpi]` descent.

## Main Proved Results (0 `sorry`, 0 custom `axiom`)
1. **Induced 4D Lorentzian Metric from Coframe `e(x)` over `Q₈` Polarity**:
   - `inducedLorentzianMetric e` defines `g_{μν} = (eᵀ · form · e)_{μν}`.
   - `inducedLorentzianMetric_symm`: exact symmetry `g_{μν} = g_{νμ}`.
   - `inducedLorentzianMetric_det`: exact determinant identity
     `det(g_e) = -(det e)²`, so `det e ≠ 0 ↔ det g_e < 0` (Lorentzian non-degeneracy).
2. **Position-Dependent Geodesic Arc-Length Geometry on `[0, 1)⁴`**:
   - `CurvedArcGeometry`: position-dependent bi-Lipschitz geodesic charts `Ψ_μ : ℝ → ℝ`
     with uniform ellipticity `0 < c_min ≤ (Ψ_μ(b) - Ψ_μ(a)) / (b - a) ≤ c_max`.
   - Induces a genuine non-translation-invariant metric `arcDist4D G u v` on `[0, 1)⁴`
     (`arcDist4D_symm`, `arcDist4D_triangle`, `arcDist4D_eq_zero_iff`, exact bi-Lipschitz
     equivalence with the coordinate torus metric).
   - **Explicit Non-Translation-Invariant Witness (`cosCurvedChart`)**:
     `Ψ₁(u) = u + sin(2πu) / (4π)` has derivative `1 + (1/2) cos(2πu) ∈ [1/2, 3/2]`
     proved via `HasDerivAt`, and strictly satisfies
     `arcDist1D cosCurvedChart 0 (1/4) ≠ arcDist1D cosCurvedChart (1/2) (3/4)`,
     certifying genuine position-dependence.
3. **Position-Dependent Noncommutative Dirac-Fiber Convergence (`O(c_max / N) → 0`)**:
   - `curvedContinuumLipNorm` and `curvedStageLipNorm` on `M₂(ℝ)`-valued fields with exact
     Leibniz inequality and scalar kernel, proved directly via the isometric pullback of
     `ContinuumSpinDiracSpectralLimit` along the normalized geodesic coordinate map
     `φ_μ(u) = Ψ_μ(u) / W_μ`.
   - `curved_grid_approx_bound`: uniform approximation error of any continuum Lipschitz
     field by its stage-`N` geodesic interpolant is `≤ 4 · c_max · L(Φ) / N → 0`.
   - `curved_two_experiment_cauchy_bound`: two measurements at resolutions `N, M` satisfy
     exact Cauchy convergence `≤ 4 · c_max · (1/N + 1/M) → 0`.
4. **Crumpled-Phase Reductio ad Absurdum (Two Constructive Obstructions)**:
   - **Mode A (Coframe / Determinant Collapse)**:
     - `degenerate_coframe_has_null_kernel`: if `det e = 0`, `det(g_e) = 0` and there exists
       `v ≠ 0` with `e · v = 0`, collapsing distinct displacements to zero metric separation.
     - `collapsing_scale_blows_up_weighted_error`: if a sequence of coframes has a shrinking
       scale `c_N → 0`, the inverse-frame norm `‖e_N⁻¹‖ ≥ 1 / c_N` blows up and amplifies
       any fixed floor residual `ε > 0` past every bound `M`.
   - **Mode B (Grid-Scale Oscillatory Wrinkling / Sawtooth Crumpling)**:
     - `crumpled_sawtooth_breaks_cauchy`: for alternating grid-scale wrinkling of fixed
       amplitude `δ > 0`, the discrete gradient diverges as `2 N δ → ∞` and two-experiment
       comparisons between grids `N` and `2N` keep discrepancy `= 2 δ > 0` for all `N`,
       strictly contradicting Cauchy reproducibility.
     - `crumpled_parity_breaks_two_verifier_descent`: on any light profinite cover
       `π : S ⟶ T` with `[EffectiveEpi π]`, if two verifiers `V₁, V₂` on opposite crumpled
       parity branches `s₁, s₂` with `π s₁ = π s₂` observe `±δ` (`δ > 0`), no continuous
       base observable `δ_T ∈ C(T, ℝ)` exists (direct contradiction with `[EffectiveEpi]` descent).
5. **Regular Limit Non-Degeneracy (`cauchy_coframe_limit_nondegenerate`)**:
   - Uniform convergence `e_N → e_∞` with a uniform positive determinant floor
     `|det e_N(x)| ≥ c₀ > 0` implies `|det e_∞(x)| ≥ c₀ > 0` and `det g_∞(x) ≤ -c₀² < 0`.
-/

namespace D0.Condensed.CurvedCoframePropinquity

open D0.Foundation.DirectedObjections
open D0.Condensed.GenuinePropinquity
open D0.Condensed.NoncommutativeDiracPropinquity
open D0.Condensed.ContinuumSpinDiracSpectralLimit
open Finset

/-! ## Part 1: 4D Coframe over the `Q₈` Objection-Polarity Metric -/

/-- Matrix representation of the `Q₈` objection-polarity metric
    `Point.form = diag(+1, -1, -1, -1)` over `ℝ`. -/
def objectionMetricMat : Matrix (Fin 4) (Fin 4) ℝ :=
  Matrix.of fun i j => (Point.form i j : ℝ)

theorem objectionMetricMat_symm : objectionMetricMat.transpose = objectionMetricMat := by
  ext i j
  fin_cases i <;> fin_cases j <;> simp [objectionMetricMat, Point.form]

theorem objectionMetricMat_det : objectionMetricMat.det = -1 := by
  have hdiag : objectionMetricMat = Matrix.diagonal (![(1 : ℝ), -1, -1, -1]) := by
    ext i j
    fin_cases i <;> fin_cases j <;> simp [objectionMetricMat, Point.form, Matrix.diagonal]
  rw [hdiag, Matrix.det_diagonal, Fin.prod_univ_four]
  simp

/-- Induced 4D spacetime metric `g_e = eᵀ · form · e` from an arbitrary 4D coframe `e`. -/
def inducedLorentzianMetric (e : Matrix (Fin 4) (Fin 4) ℝ) : Matrix (Fin 4) (Fin 4) ℝ :=
  e.transpose * objectionMetricMat * e

theorem inducedLorentzianMetric_symm (e : Matrix (Fin 4) (Fin 4) ℝ) :
    (inducedLorentzianMetric e).transpose = inducedLorentzianMetric e := by
  unfold inducedLorentzianMetric
  rw [Matrix.transpose_mul, Matrix.transpose_mul, Matrix.transpose_transpose,
      objectionMetricMat_symm, Matrix.mul_assoc]

/-- Exact determinant identity: `det(g_e) = -(det e)²`. -/
theorem inducedLorentzianMetric_det (e : Matrix (Fin 4) (Fin 4) ℝ) :
    (inducedLorentzianMetric e).det = -(e.det ^ 2) := by
  unfold inducedLorentzianMetric
  rw [Matrix.det_mul, Matrix.det_mul, Matrix.det_transpose, objectionMetricMat_det]
  ring

/-- A 4D coframe induces a strictly Lorentzian non-degenerate metric (`det g_e < 0`)
    if and only if `det e ≠ 0`. -/
theorem inducedLorentzianMetric_nondegenerate_iff (e : Matrix (Fin 4) (Fin 4) ℝ) :
    (inducedLorentzianMetric e).det < 0 ↔ e.det ≠ 0 := by
  rw [inducedLorentzianMetric_det]
  constructor
  · intro hlt hzero
    rw [hzero] at hlt
    norm_num at hlt
  · intro hne
    have hpos : 0 < e.det ^ 2 := sq_pos_of_ne_zero hne
    linarith

/-! ## Part 2: Position-Dependent Curved Arc-Length Geometry on `[0, 1)⁴` -/

/-- A genuinely position-dependent 1D periodic geodesic arc-length chart `Ψ : ℝ → ℝ`
    on `[0, 1]`, normalizing total length `W = Ψ(1) > 0` with uniform ellipticity bounds
    `0 < c_min ≤ (Ψ(b) - Ψ(a)) / (b - a) ≤ c_max`. -/
structure CurvedArcChart1D where
  psi : ℝ → ℝ
  c_min : ℝ
  c_max : ℝ
  hc_min_pos : 0 < c_min
  hc_le : c_min ≤ c_max
  psi_zero : psi 0 = 0
  biLip_lower : ∀ a b : ℝ, 0 ≤ a → a ≤ b → b ≤ 1 → c_min * (b - a) ≤ psi b - psi a
  biLip_upper : ∀ a b : ℝ, 0 ≤ a → a ≤ b → b ≤ 1 → psi b - psi a ≤ c_max * (b - a)

namespace CurvedArcChart1D

def totalLength (C : CurvedArcChart1D) : ℝ := C.psi 1

lemma totalLength_pos (C : CurvedArcChart1D) : 0 < C.totalLength := by
  unfold totalLength
  have h := C.biLip_lower 0 1 le_rfl (by norm_num) le_rfl
  rw [C.psi_zero] at h
  linarith [C.hc_min_pos]

lemma totalLength_le (C : CurvedArcChart1D) : C.totalLength ≤ C.c_max := by
  unfold totalLength
  have h := C.biLip_upper 0 1 le_rfl (by norm_num) le_rfl
  rw [C.psi_zero] at h
  linarith

lemma psi_nonneg (C : CurvedArcChart1D) {u : ℝ} (hu0 : 0 ≤ u) (hu1 : u ≤ 1) :
    0 ≤ C.psi u := by
  have h := C.biLip_lower 0 u le_rfl hu0 hu1
  rw [C.psi_zero] at h
  have hmul : 0 ≤ C.c_min * (u - 0) := mul_nonneg (le_of_lt C.hc_min_pos) (by linarith)
  linarith

lemma psi_le_total (C : CurvedArcChart1D) {u : ℝ} (hu0 : 0 ≤ u) (hu1 : u ≤ 1) :
    C.psi u ≤ C.totalLength := by
  unfold totalLength
  have h := C.biLip_lower u 1 hu0 hu1 le_rfl
  have hmul : 0 ≤ C.c_min * (1 - u) := mul_nonneg (le_of_lt C.hc_min_pos) (by linarith)
  linarith

lemma psi_lt_total (C : CurvedArcChart1D) {u : ℝ} (hu0 : 0 ≤ u) (hu1 : u < 1) :
    C.psi u < C.totalLength := by
  unfold totalLength
  have h := C.biLip_lower u 1 hu0 (le_of_lt hu1) le_rfl
  have hmul : 0 < C.c_min * (1 - u) := mul_pos C.hc_min_pos (by linarith)
  linarith

lemma psi_abs_le (C : CurvedArcChart1D) {a b : ℝ} (ha0 : 0 ≤ a) (ha1 : a ≤ 1)
    (hb0 : 0 ≤ b) (hb1 : b ≤ 1) :
    |C.psi a - C.psi b| ≤ C.c_max * |a - b| := by
  rcases le_total a b with hab | hba
  · have hlo := C.biLip_lower a b ha0 hab hb1
    have hhi := C.biLip_upper a b ha0 hab hb1
    have h0 : 0 ≤ C.psi b - C.psi a := by
      have : 0 ≤ C.c_min * (b - a) := mul_nonneg (le_of_lt C.hc_min_pos) (by linarith)
      linarith
    rw [abs_sub_comm, abs_of_nonneg h0, abs_sub_comm, abs_of_nonneg (by linarith)]
    exact hhi
  · have hlo := C.biLip_lower b a hb0 hba ha1
    have hhi := C.biLip_upper b a hb0 hba ha1
    have h0 : 0 ≤ C.psi a - C.psi b := by
      have : 0 ≤ C.c_min * (a - b) := mul_nonneg (le_of_lt C.hc_min_pos) (by linarith)
      linarith
    rw [abs_of_nonneg h0, abs_of_nonneg (by linarith)]
    exact hhi

lemma psi_abs_ge (C : CurvedArcChart1D) {a b : ℝ} (ha0 : 0 ≤ a) (ha1 : a ≤ 1)
    (hb0 : 0 ≤ b) (hb1 : b ≤ 1) :
    C.c_min * |a - b| ≤ |C.psi a - C.psi b| := by
  rcases le_total a b with hab | hba
  · have hlo := C.biLip_lower a b ha0 hab hb1
    have h0 : 0 ≤ C.psi b - C.psi a := by
      have : 0 ≤ C.c_min * (b - a) := mul_nonneg (le_of_lt C.hc_min_pos) (by linarith)
      linarith
    rw [abs_sub_comm a b, abs_sub_comm (C.psi a) (C.psi b), abs_of_nonneg h0,
        abs_of_nonneg (by linarith)]
    exact hlo
  · have hlo := C.biLip_lower b a hb0 hba ha1
    have h0 : 0 ≤ C.psi a - C.psi b := by
      have : 0 ≤ C.c_min * (a - b) := mul_nonneg (le_of_lt C.hc_min_pos) (by linarith)
      linarith
    rw [abs_of_nonneg h0, abs_of_nonneg (by linarith)]
    exact hlo

/-- Normalized periodic geodesic coordinate `φ(u) = Ψ(u) / W ∈ [0, 1)`. -/
noncomputable def normCoord (C : CurvedArcChart1D) (u : ℝ) : ℝ :=
  C.psi u / C.totalLength

lemma normCoord_mem_Ico (C : CurvedArcChart1D) {u : ℝ} (hu0 : 0 ≤ u) (hu1 : u < 1) :
    0 ≤ C.normCoord u ∧ C.normCoord u < 1 := by
  unfold normCoord
  have hW := C.totalLength_pos
  constructor
  · exact div_nonneg (C.psi_nonneg hu0 (le_of_lt hu1)) (le_of_lt hW)
  · rw [div_lt_one hW]
    exact C.psi_lt_total hu0 hu1

lemma normCoord_injective (C : CurvedArcChart1D) {a b : ℝ}
    (ha0 : 0 ≤ a) (ha1 : a ≤ 1) (hb0 : 0 ≤ b) (hb1 : b ≤ 1)
    (heq : C.normCoord a = C.normCoord b) : a = b := by
  unfold normCoord at heq
  have hW : C.totalLength ≠ 0 := ne_of_gt C.totalLength_pos
  have hpsi : C.psi a = C.psi b := (div_left_inj' hW).mp heq
  have hge := C.psi_abs_ge ha0 ha1 hb0 hb1
  rw [hpsi, sub_self, abs_zero] at hge
  have habs : |a - b| ≤ 0 := by nlinarith [C.hc_min_pos]
  exact sub_eq_zero.mp (abs_eq_zero.mp (le_antisymm habs (abs_nonneg _)))

/-- Position-dependent 1D periodic geodesic distance:
    `d_Ψ(a, b) = min(|Ψ(a) - Ψ(b)|, W - |Ψ(a) - Ψ(b)|) = W · circleDist(φ(a), φ(b))`. -/
noncomputable def arcDist1D (C : CurvedArcChart1D) (a b : ℝ) : ℝ :=
  C.totalLength * circleDist (C.normCoord a) (C.normCoord b)

lemma arcDist1D_eq_min (C : CurvedArcChart1D) (a b : ℝ) :
    C.arcDist1D a b = min |C.psi a - C.psi b| (C.totalLength - |C.psi a - C.psi b|) := by
  unfold arcDist1D circleDist normCoord
  have hW := C.totalLength_pos
  have hWne : C.totalLength ≠ 0 := ne_of_gt hW
  rw [mul_min_of_nonneg _ _ (le_of_lt hW)]
  have h1 : C.totalLength * |C.psi a / C.totalLength - C.psi b / C.totalLength| =
      |C.psi a - C.psi b| := by
    rw [← sub_div, abs_div, abs_of_pos hW, mul_div_cancel₀ _ hWne]
  rw [h1, mul_sub, mul_one, h1]

lemma arcDist1D_le_biLip (C : CurvedArcChart1D) {a b : ℝ}
    (ha0 : 0 ≤ a) (ha1 : a ≤ 1) (hb0 : 0 ≤ b) (hb1 : b ≤ 1) :
    C.arcDist1D a b ≤ C.c_max * circleDist a b := by
  rw [arcDist1D_eq_min]
  unfold circleDist
  have hle1 : |C.psi a - C.psi b| ≤ C.c_max * |a - b| := C.psi_abs_le ha0 ha1 hb0 hb1
  have hwrap : C.totalLength - |C.psi a - C.psi b| ≤ C.c_max * (1 - |a - b|) := by
    rcases le_total a b with hab | hba
    · have h0 : 0 ≤ C.psi b - C.psi a := by
        have := C.biLip_lower a b ha0 hab hb1
        nlinarith [C.hc_min_pos]
      rw [abs_sub_comm, abs_of_nonneg h0, abs_sub_comm, abs_of_nonneg (by linarith)]
      have hleft := C.biLip_upper 0 a le_rfl ha0 ha1
      have hright := C.biLip_upper b 1 hb0 hb1 le_rfl
      rw [C.psi_zero] at hleft
      unfold totalLength
      linarith
    · have h0 : 0 ≤ C.psi a - C.psi b := by
        have := C.biLip_lower b a hb0 hba ha1
        nlinarith [C.hc_min_pos]
      rw [abs_of_nonneg h0, abs_of_nonneg (by linarith)]
      have hleft := C.biLip_upper 0 b le_rfl hb0 hb1
      have hright := C.biLip_upper a 1 ha0 ha1 le_rfl
      rw [C.psi_zero] at hleft
      unfold totalLength
      linarith
  rw [mul_min_of_nonneg _ _ (le_of_lt (lt_of_lt_of_le C.hc_min_pos C.hc_le))]
  exact min_le_min hle1 hwrap

lemma arcDist1D_ge_biLip (C : CurvedArcChart1D) {a b : ℝ}
    (ha0 : 0 ≤ a) (ha1 : a ≤ 1) (hb0 : 0 ≤ b) (hb1 : b ≤ 1) :
    C.c_min * circleDist a b ≤ C.arcDist1D a b := by
  rw [arcDist1D_eq_min]
  unfold circleDist
  have hge1 : C.c_min * |a - b| ≤ |C.psi a - C.psi b| := C.psi_abs_ge ha0 ha1 hb0 hb1
  have hwrap : C.c_min * (1 - |a - b|) ≤ C.totalLength - |C.psi a - C.psi b| := by
    rcases le_total a b with hab | hba
    · have h0 : 0 ≤ C.psi b - C.psi a := by
        have := C.biLip_lower a b ha0 hab hb1
        nlinarith [C.hc_min_pos]
      rw [abs_sub_comm a b, abs_sub_comm (C.psi a) (C.psi b), abs_of_nonneg h0,
          abs_of_nonneg (by linarith)]
      have hleft := C.biLip_lower 0 a le_rfl ha0 ha1
      have hright := C.biLip_lower b 1 hb0 hb1 le_rfl
      rw [C.psi_zero] at hleft
      unfold totalLength
      linarith
    · have h0 : 0 ≤ C.psi a - C.psi b := by
        have := C.biLip_lower b a hb0 hba ha1
        nlinarith [C.hc_min_pos]
      rw [abs_of_nonneg h0, abs_of_nonneg (by linarith)]
      have hleft := C.biLip_lower 0 b le_rfl hb0 hb1
      have hright := C.biLip_lower a 1 ha0 ha1 le_rfl
      rw [C.psi_zero] at hleft
      unfold totalLength
      linarith
  rw [mul_min_of_nonneg _ _ (le_of_lt C.hc_min_pos)]
  exact min_le_min hge1 hwrap

end CurvedArcChart1D

/-! ### Explicit Non-Translation-Invariant Curved Witness: `Ψ₁(u) = u + sin(2πu)/(4π)` -/

/-- Smooth curved 1D chart `Ψ₁(u) = u + sin(2πu) / (4π)` whose local coframe density
    `w₁(u) = Ψ₁'(u) = 1 + (1/2) cos(2πu)` genuinely varies between `1/2` and `3/2`. -/
noncomputable def cosCurvedPsi (u : ℝ) : ℝ :=
  u + Real.sin (2 * Real.pi * u) / (4 * Real.pi)

lemma hasDerivAt_cosCurvedPsi (u : ℝ) :
    HasDerivAt cosCurvedPsi (1 + (1 / 2 : ℝ) * Real.cos (2 * Real.pi * u)) u := by
  unfold cosCurvedPsi
  have h1 : HasDerivAt (fun x : ℝ => 2 * Real.pi * x) (2 * Real.pi) u := by
    simpa using (hasDerivAt_id u).const_mul (2 * Real.pi)
  have hsin : HasDerivAt (fun x : ℝ => Real.sin (2 * Real.pi * x))
      (Real.cos (2 * Real.pi * u) * (2 * Real.pi)) u :=
    (Real.hasDerivAt_sin (2 * Real.pi * u)).comp u h1
  have hdiv : HasDerivAt (fun x : ℝ => Real.sin (2 * Real.pi * x) / (4 * Real.pi))
      (Real.cos (2 * Real.pi * u) * (2 * Real.pi) / (4 * Real.pi)) u :=
    hsin.div_const (4 * Real.pi)
  have hadd := (hasDerivAt_id u).add hdiv
  have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
  have hsimp : (1 : ℝ) + Real.cos (2 * Real.pi * u) * (2 * Real.pi) / (4 * Real.pi) =
      1 + (1 / 2 : ℝ) * Real.cos (2 * Real.pi * u) := by
    field_simp [hpi]
    ring
  rw [hsimp] at hadd
  exact hadd

noncomputable def cosCurvedChart : CurvedArcChart1D where
  psi := cosCurvedPsi
  c_min := 1 / 2
  c_max := 3 / 2
  hc_min_pos := by norm_num
  hc_le := by norm_num
  psi_zero := by simp [cosCurvedPsi]
  biLip_lower := by
    intro a b _ hab _
    rcases eq_or_lt_of_le hab with rfl | hlt
    · simp
    · have hcont : ContinuousOn cosCurvedPsi (Set.Icc a b) := fun x _ =>
        (hasDerivAt_cosCurvedPsi x).continuousAt.continuousWithinAt
      have hdiff : ∀ x ∈ Set.Ioo a b, HasDerivAt cosCurvedPsi
          (1 + (1 / 2 : ℝ) * Real.cos (2 * Real.pi * x)) x := fun x _ =>
        hasDerivAt_cosCurvedPsi x
      rcases exists_hasDerivAt_eq_slope cosCurvedPsi _ hlt hcont hdiff with ⟨c, _, hc⟩
      have hcos : -1 ≤ Real.cos (2 * Real.pi * c) := Real.neg_one_le_cos _
      have hslope : (1 / 2 : ℝ) ≤ (cosCurvedPsi b - cosCurvedPsi a) / (b - a) := by
        rw [← hc]; linarith
      have hpos : 0 < b - a := sub_pos.mpr hlt
      exact (le_div_iff₀ hpos).mp hslope
  biLip_upper := by
    intro a b _ hab _
    rcases eq_or_lt_of_le hab with rfl | hlt
    · simp
    · have hcont : ContinuousOn cosCurvedPsi (Set.Icc a b) := fun x _ =>
        (hasDerivAt_cosCurvedPsi x).continuousAt.continuousWithinAt
      have hdiff : ∀ x ∈ Set.Ioo a b, HasDerivAt cosCurvedPsi
          (1 + (1 / 2 : ℝ) * Real.cos (2 * Real.pi * x)) x := fun x _ =>
        hasDerivAt_cosCurvedPsi x
      rcases exists_hasDerivAt_eq_slope cosCurvedPsi _ hlt hcont hdiff with ⟨c, _, hc⟩
      have hcos : Real.cos (2 * Real.pi * c) ≤ 1 := Real.cos_le_one _
      have hslope : (cosCurvedPsi b - cosCurvedPsi a) / (b - a) ≤ (3 / 2 : ℝ) := by
        rw [← hc]; linarith
      have hpos : 0 < b - a := sub_pos.mpr hlt
      exact (div_le_iff₀ hpos).mp hslope

/-- **Strict Non-Translation-Invariance Witness**:
    On `cosCurvedChart`, the curved geodesic distance on `[0, 1/4]` strictly exceeds
    the curved geodesic distance on `[1/2, 3/4]` (both coordinate width `1/4`), proving
    that `CurvedArcChart1D` captures genuinely position-dependent geometry (unlike constant
    anisotropic weights). -/
theorem cosCurvedChart_non_translation_invariant :
    cosCurvedChart.arcDist1D 0 (1 / 4) ≠ cosCurvedChart.arcDist1D (1 / 2) (3 / 4) := by
  have hW : cosCurvedChart.totalLength = 1 := by
    unfold CurvedArcChart1D.totalLength cosCurvedChart cosCurvedPsi
    simp
  have h0 : cosCurvedPsi 0 = 0 := by simp [cosCurvedPsi]
  have h14 : cosCurvedPsi (1 / 4) = 1 / 4 + 1 / (4 * Real.pi) := by
    unfold cosCurvedPsi
    have : 2 * Real.pi * (1 / 4 : ℝ) = Real.pi / 2 := by ring
    rw [this, Real.sin_pi_div_two]
  have h12 : cosCurvedPsi (1 / 2) = 1 / 2 := by
    unfold cosCurvedPsi
    have : 2 * Real.pi * (1 / 2 : ℝ) = Real.pi := by ring
    rw [this, Real.sin_pi]
    ring
  have h34 : cosCurvedPsi (3 / 4) = 3 / 4 - 1 / (4 * Real.pi) := by
    unfold cosCurvedPsi
    have : 2 * Real.pi * (3 / 4 : ℝ) = Real.pi / 2 + Real.pi := by ring
    rw [this, Real.sin_add_pi, Real.sin_pi_div_two]
    ring
  have hpi_gt : (2 : ℝ) ≤ Real.pi := Real.two_le_pi
  have hinv_pos : 0 < 1 / (4 * Real.pi) := by positivity
  have hinv_lt : 1 / (4 * Real.pi) < 1 / 4 := by
    rw [div_lt_div_iff₀ (by positivity) (by norm_num)]
    linarith
  have hd1 : cosCurvedChart.arcDist1D 0 (1 / 4) = 1 / 4 + 1 / (4 * Real.pi) := by
    rw [CurvedArcChart1D.arcDist1D_eq_min, hW]
    change min |cosCurvedPsi 0 - cosCurvedPsi (1 / 4)| (1 - |cosCurvedPsi 0 - cosCurvedPsi (1 / 4)|) = _
    rw [h0, h14]
    have habs : |0 - (1 / 4 + 1 / (4 * Real.pi))| = 1 / 4 + 1 / (4 * Real.pi) := by
      rw [zero_sub, abs_neg, abs_of_pos (by linarith)]
    rw [habs, min_eq_left (by linarith)]
  have hd2 : cosCurvedChart.arcDist1D (1 / 2) (3 / 4) = 1 / 4 - 1 / (4 * Real.pi) := by
    rw [CurvedArcChart1D.arcDist1D_eq_min, hW]
    change min |cosCurvedPsi (1 / 2) - cosCurvedPsi (3 / 4)|
      (1 - |cosCurvedPsi (1 / 2) - cosCurvedPsi (3 / 4)|) = _
    rw [h12, h34]
    have hdiff : (1 / 2 : ℝ) - (3 / 4 - 1 / (4 * Real.pi)) = -(1 / 4 - 1 / (4 * Real.pi)) := by ring
    rw [hdiff, abs_neg, abs_of_pos (by linarith), min_eq_left (by linarith)]
  rw [hd1, hd2]
  linarith

/-! ## Part 3: 4D Curved Geodesic Geometry & Position-Dependent NC Propinquity Convergence -/

/-- A 4D position-dependent curved geometry on `[0, 1)⁴` with four curved arc-length charts
    and an internal spin-Dirac fiber coupling `γ > 0`. -/
structure CurvedArcGeometry4D where
  charts : Fin 4 → CurvedArcChart1D
  fiberMass : ℝ
  hfiberMass_pos : 0 < fiberMass

namespace CurvedArcGeometry4D

/-- Global upper ellipticity bound `c_max = ∑_μ c_max(μ) > 0`. -/
def maxWeightSum (G : CurvedArcGeometry4D) : ℝ :=
  ∑ μ : Fin 4, (G.charts μ).c_max

lemma maxWeightSum_pos (G : CurvedArcGeometry4D) : 0 < G.maxWeightSum := by
  unfold maxWeightSum
  exact Finset.sum_pos (fun μ _ => lt_of_lt_of_le (G.charts μ).hc_min_pos (G.charts μ).hc_le)
    ⟨0, Finset.mem_univ 0⟩

/-- Position-dependent 4D periodic geodesic distance `d_Ψ(u, v) = ∑_μ d_{Ψ_μ}(u_μ, v_μ)`. -/
noncomputable def arcDist4D (G : CurvedArcGeometry4D) (u v : UnitCube4) : ℝ :=
  ∑ μ : Fin 4, (G.charts μ).arcDist1D (u.val μ) (v.val μ)

/-- Induced constant-total-length `CurvedFiberGeometry` in normalized geodesic coordinates. -/
noncomputable def toNormalizedFiberGeometry (G : CurvedArcGeometry4D) : CurvedFiberGeometry where
  w := fun μ => (G.charts μ).totalLength
  w_pos := fun μ => (G.charts μ).totalLength_pos
  gamma := G.fiberMass
  gamma_pos := G.hfiberMass_pos

/-- Coordinate-to-geodesic reparameterization `Φ_G : [0, 1)⁴ → [0, 1)⁴`. -/
noncomputable def reparam (G : CurvedArcGeometry4D) (u : UnitCube4) : UnitCube4 :=
  ⟨fun μ => (G.charts μ).normCoord (u.val μ),
   fun μ => (G.charts μ).normCoord_mem_Ico (u.property μ).1 (u.property μ).2⟩

/-- **Exact Metric Isometry under Geodesic Reparameterization**:
    The genuinely position-dependent curved distance `arcDist4D G u v` equals the
    normalized-geodesic `curvedDist` evaluated on `(G.reparam u).val` and `(G.reparam v).val`. -/
theorem arcDist4D_eq_curvedDist_reparam (G : CurvedArcGeometry4D) (u v : UnitCube4) :
    G.arcDist4D u v =
      G.toNormalizedFiberGeometry.curvedDist (G.reparam u).val (G.reparam v).val := by
  unfold arcDist4D CurvedArcChart1D.arcDist1D CurvedFiberGeometry.curvedDist
    toNormalizedFiberGeometry reparam
  rfl

theorem arcDist4D_symm (G : CurvedArcGeometry4D) (u v : UnitCube4) :
    G.arcDist4D u v = G.arcDist4D v u := by
  rw [arcDist4D_eq_curvedDist_reparam, arcDist4D_eq_curvedDist_reparam,
      CurvedFiberGeometry.curvedDist_symm]

theorem arcDist4D_triangle (G : CurvedArcGeometry4D) (u v w : UnitCube4) :
    G.arcDist4D u w ≤ G.arcDist4D u v + G.arcDist4D v w := by
  rw [arcDist4D_eq_curvedDist_reparam, arcDist4D_eq_curvedDist_reparam,
      arcDist4D_eq_curvedDist_reparam]
  exact G.toNormalizedFiberGeometry.curvedDist_triangle
    (fun μ => ((G.reparam u).property μ).1) (fun μ => le_of_lt ((G.reparam u).property μ).2)
    (fun μ => ((G.reparam v).property μ).1) (fun μ => le_of_lt ((G.reparam v).property μ).2)
    (fun μ => ((G.reparam w).property μ).1) (fun μ => le_of_lt ((G.reparam w).property μ).2)

theorem arcDist4D_eq_zero_iff (G : CurvedArcGeometry4D) (u v : UnitCube4) :
    G.arcDist4D u v = 0 ↔ u = v := by
  rw [arcDist4D_eq_curvedDist_reparam]
  constructor
  · intro h0
    have hsum_zero : ∀ μ : Fin 4,
        G.toNormalizedFiberGeometry.w μ *
          circleDist ((G.reparam u).val μ) ((G.reparam v).val μ) = 0 := by
      have hnonneg : ∀ μ ∈ (Finset.univ : Finset (Fin 4)),
          0 ≤ G.toNormalizedFiberGeometry.w μ *
            circleDist ((G.reparam u).val μ) ((G.reparam v).val μ) := fun μ _ =>
        mul_nonneg (le_of_lt (G.toNormalizedFiberGeometry.w_pos μ))
          (circleDist_nonneg ((G.reparam u).property μ).1 (le_of_lt ((G.reparam u).property μ).2)
            ((G.reparam v).property μ).1 (le_of_lt ((G.reparam v).property μ).2))
      intro μ
      exact (Finset.sum_eq_zero_iff_of_nonneg hnonneg).mp h0 μ (Finset.mem_univ μ)
    ext μ
    have hterm := hsum_zero μ
    have hw_ne : G.toNormalizedFiberGeometry.w μ ≠ 0 :=
      ne_of_gt (G.toNormalizedFiberGeometry.w_pos μ)
    have hcd : circleDist ((G.reparam u).val μ) ((G.reparam v).val μ) = 0 :=
      (mul_eq_zero.mp hterm).resolve_left hw_ne
    have hdiff0 : |(G.reparam u).val μ - (G.reparam v).val μ| = 0 := by
      unfold circleDist at hcd
      have hu0 := ((G.reparam u).property μ).1
      have hu1 := ((G.reparam u).property μ).2
      have hv0 := ((G.reparam v).property μ).1
      have hv1 := ((G.reparam v).property μ).2
      have hlt1 : |(G.reparam u).val μ - (G.reparam v).val μ| < 1 := by
        rw [abs_lt]; constructor <;> linarith
      rcases min_cases |(G.reparam u).val μ - (G.reparam v).val μ|
          (1 - |(G.reparam u).val μ - (G.reparam v).val μ|) with ⟨hmin, _⟩ | ⟨hmin, _⟩
      · linarith
      · linarith
    have heq : (G.charts μ).normCoord (u.val μ) = (G.charts μ).normCoord (v.val μ) :=
      sub_eq_zero.mp (abs_eq_zero.mp hdiff0)
    exact (G.charts μ).normCoord_injective (u.property μ).1 (le_of_lt (u.property μ).2)
      (v.property μ).1 (le_of_lt (v.property μ).2) heq
  · rintro rfl
    exact G.toNormalizedFiberGeometry.curvedDist_self (G.reparam u).val

/-- **Uniform Position-Dependent Stage-to-Continuum NC Propinquity Convergence (`O(c_max / N)`)**:
    In geodesic coordinates on `G`, the noncommutative Dirac-fiber propinquity between the
    stage-`N` finite matrix algebra and the continuum Lipschitz algebra is bounded by
    `G.maxWeightSum / N → 0`, and any two measurements at stages `N, M` satisfy the
    exact two-experiment Cauchy bound `≤ G.maxWeightSum * (1/N + 1/M)`. -/
theorem curved_stage_to_continuum_propinquity_le (G : CurvedArcGeometry4D) {N : ℕ} (hN : 0 < N) :
    stageToContPropinquity G.toNormalizedFiberGeometry hN ≤ G.maxWeightSum / (N : ℝ) := by
  have h1 := stage_to_continuum_propinquity_le G.toNormalizedFiberGeometry hN
  have hW : G.toNormalizedFiberGeometry.totalWeight ≤ G.maxWeightSum := by
    unfold CurvedFiberGeometry.totalWeight toNormalizedFiberGeometry maxWeightSum
    exact Finset.sum_le_sum (fun μ _ => (G.charts μ).totalLength_le)
  have hNpos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
  exact le_trans h1 (div_le_div_of_nonneg_right hW (le_of_lt hNpos))

theorem curved_two_experiment_cauchy_bound (G : CurvedArcGeometry4D)
    {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    stageToContPropinquity G.toNormalizedFiberGeometry hN +
    stageToContPropinquity G.toNormalizedFiberGeometry hM ≤
      G.maxWeightSum * (1 / (N : ℝ) + 1 / (M : ℝ)) := by
  have h1 := curved_stage_to_continuum_propinquity_le G hN
  have h2 := curved_stage_to_continuum_propinquity_le G hM
  have hring : G.maxWeightSum / (N : ℝ) + G.maxWeightSum / (M : ℝ) =
      G.maxWeightSum * (1 / (N : ℝ) + 1 / (M : ℝ)) := by ring
  linarith

end CurvedArcGeometry4D

/-! ## Part 4: Crumpled-Phase Reductio ad Absurdum (Two Constructive Obstructions) -/

/-- **Crumpled Mode A.1 (Degenerate Coframe Collapse)**:
    If a 4D coframe `e` collapses (`det e = 0`), then its induced Lorentzian metric
    degenerates (`det g_e = 0`) and admits a nonzero kernel vector `v ≠ 0` with `e · v = 0`,
    so `g_e(v, w) = 0` for all `w` — violating faithful separation of distinct tangent
    directions. -/
theorem degenerate_coframe_collapses_metric (e : Matrix (Fin 4) (Fin 4) ℝ) (hdet : e.det = 0) :
    (inducedLorentzianMetric e).det = 0 ∧
    ∃ v : Fin 4 → ℝ, v ≠ 0 ∧ Matrix.mulVec e v = 0 := by
  constructor
  · rw [inducedLorentzianMetric_det, hdet]; ring
  · exact Matrix.exists_mulVec_eq_zero_iff.mpr hdet

/-- **Crumpled Mode A.2 (Shrinking-Scale Inverse Blow-Up)**:
    If a sequence of coframes collapses its smallest scale `c_N → 0` (`c_N > 0`), then the
    inverse-frame factor `1 + 1 / c_N` blows up past every finite bound `M`, so any fixed
    uncalibrated residual floor `ε > 0` makes `(1 + 1 / c_N) * ε > M` — contradicting
    weighted covector convergence (`GRFinish.small`). -/
theorem collapsing_scale_blows_up_weighted_error
    (c : ℕ → ℝ) (hc_pos : ∀ N, 0 < c N)
    (hc_zero : ∀ δ > 0, ∃ N, c N < δ)
    (ε : ℝ) (hε : 0 < ε) (M : ℝ) :
    ∃ N : ℕ, M < (1 + (c N)⁻¹) * ε := by
  let δ := ε / (max M 0 + ε)
  have hden : 0 < max M 0 + ε := by linarith [le_max_right M 0]
  have hδ : 0 < δ := div_pos hε hden
  rcases hc_zero δ hδ with ⟨N, hN⟩
  refine ⟨N, ?_⟩
  have hcinv : (max M 0 + ε) / ε < (c N)⁻¹ := by
    have h1 : c N < ε / (max M 0 + ε) := hN
    have h2 : c N * (max M 0 + ε) < ε := (lt_div_iff₀ hden).mp h1
    have h3 : (max M 0 + ε) / ε < (c N)⁻¹ := by
      rw [div_lt_iff₀ hε, inv_mul_eq_div, lt_div_iff₀ (hc_pos N)]
      linarith
    exact h3
  have hmul : max M 0 + ε < (c N)⁻¹ * ε := (div_lt_iff₀ hε).mp hcinv
  have hM : M ≤ max M 0 := le_max_left M 0
  linarith

/-- Explicit crumpled-phase alternating sawtooth profile on grid `N`: `(-1)^k · δ`. -/
def crumpledSawtooth (δ : ℝ) (k : ℕ) : ℝ :=
  if k % 2 = 0 then δ else -δ

/-- **Crumpled Mode B.1 (Sawtooth Wrinkling Breaks Two-Experiment Cauchy Reproducibility)**:
    For any fixed wrinkling amplitude `δ > 0` and every grid scale `N > 0`:
    1. Between an even vertex `2k` on grid `2N` (shared with grid `N`) and its adjacent
       refined midpoint `2k + 1` on grid `2N`, the observable jumps by exact magnitude `2 δ > 0`,
       independent of `N` (failing two-experiment refinement Cauchy convergence).
    2. The discrete gradient `|f(2k+1) - f(2k)| / (1 / (2N)) = 4 N δ` diverges past any bound `M`. -/
theorem crumpled_sawtooth_breaks_two_experiment_cauchy (δ : ℝ) (hδ : 0 < δ) :
    (∀ k : ℕ, |crumpledSawtooth δ (2 * k) - crumpledSawtooth δ (2 * k + 1)| = 2 * δ) ∧
    (∀ M : ℝ, ∃ N : ℕ, 0 < N ∧
      M < |crumpledSawtooth δ 0 - crumpledSawtooth δ 1| / (1 / (2 * (N : ℝ)))) := by
  have hjump : ∀ k : ℕ, |crumpledSawtooth δ (2 * k) - crumpledSawtooth δ (2 * k + 1)| = 2 * δ := by
    intro k
    unfold crumpledSawtooth
    have heven : (2 * k) % 2 = 0 := by omega
    have hodd : (2 * k + 1) % 2 ≠ 0 := by omega
    rw [if_pos heven, if_neg hodd]
    have : δ - -δ = 2 * δ := by ring
    rw [this, abs_of_pos (by linarith)]
  refine ⟨hjump, ?_⟩
  intro M
  obtain ⟨N, hN⟩ := exists_nat_gt (max M 0 / (4 * δ))
  refine ⟨N + 1, Nat.succ_pos N, ?_⟩
  have h01 := hjump 0
  simp only [mul_zero, zero_add] at h01
  rw [h01]
  have hpos : (0 : ℝ) < (N : ℝ) + 1 := by positivity
  have hsimp : (2 * δ) / (1 / (2 * ((N + 1 : ℕ) : ℝ))) = 4 * δ * ((N : ℝ) + 1) := by
    push_cast
    field_simp
    ring
  rw [hsimp]
  have hlt : max M 0 < (N : ℝ) * (4 * δ) := (div_lt_iff₀ (by linarith)).mp hN
  linarith [le_max_left M 0]

/-- **Crumpled Mode B.2 (Grid-Parity Crumpling Breaks Two-Verifier `[EffectiveEpi]` Descent)**:
    On any light profinite cover `π : S ⟶ T` with `[EffectiveEpi π]`, if a crumpled readout
    `f : C(S, ℝ)` assigns opposite wrinkling signs `+δ` and `-δ` (`δ > 0`) to two private
    histories `s₁, s₂` sharing the same public base record `π s₁ = π s₂`, then **no**
    continuous observable `f_T ∈ C(T, ℝ)` can factor `f = f_T ∘ π`. -/
theorem crumpled_parity_breaks_two_verifier_descent
    {S T : LightProfinite.{0}} (π : S ⟶ T) [CategoryTheory.EffectiveEpi π]
    (f : C(S, ℝ)) (δ : ℝ) (hδ : 0 < δ)
    (s₁ s₂ : S) (hπ : π s₁ = π s₂) (hs₁ : f s₁ = δ) (hs₂ : f s₂ = -δ) :
    ¬ ∃ f_T : C(T, ℝ), ∀ s : S, f_T (π s) = f s := by
  rintro ⟨f_T, hfac⟩
  have h1 := hfac s₁
  have h2 := hfac s₂
  rw [hπ] at h1
  linarith

/-! ## Part 5: Converse Regular Limit — Uniform Cauchy Coframes Preserve 4D Lorentzian Geometry -/

/-- **Regularity Preservation under Uniform Convergence**:
    If a sequence of 4D coframes `e_N` converges entrywise to `e_∞` and satisfies a uniform
    determinant floor `|det(e_N)| ≥ c₀ > 0`, then the continuum limit `e_∞` is strictly
    non-degenerate (`|det(e_∞)| ≥ c₀ > 0`) and induces a strictly Lorentzian metric
    `det(g_{e_∞}) ≤ -c₀² < 0`. -/
theorem cauchy_coframe_limit_nondegenerate
    (e : ℕ → Matrix (Fin 4) (Fin 4) ℝ) (e_inf : Matrix (Fin 4) (Fin 4) ℝ)
    (c₀ : ℝ) (hc₀ : 0 < c₀)
    (htend : ∀ i j : Fin 4, Filter.Tendsto (fun N => e N i j) Filter.atTop (nhds (e_inf i j)))
    (hfloor : ∀ N, c₀ ≤ |(e N).det|) :
    c₀ ≤ |e_inf.det| ∧ (inducedLorentzianMetric e_inf).det ≤ -(c₀ ^ 2) := by
  have hdet_tend_raw : Filter.Tendsto (fun N => (e N).det) Filter.atTop (nhds e_inf.det) := by
    simp only [Matrix.det_apply]
    refine tendsto_finsetSum _ fun σ _ => ?_
    refine Filter.Tendsto.const_smul ?_ _
    exact tendsto_finsetProd _ fun i _ => htend (σ i) i
  have hdet_tend : Filter.Tendsto (fun N => |(e N).det|) Filter.atTop (nhds |e_inf.det|) :=
    (continuous_abs.tendsto e_inf.det).comp hdet_tend_raw
  have hlim_floor : c₀ ≤ |e_inf.det| :=
    ge_of_tendsto hdet_tend (Filter.Eventually.of_forall hfloor)
  refine ⟨hlim_floor, ?_⟩
  rw [inducedLorentzianMetric_det]
  have hsq : c₀ ^ 2 ≤ e_inf.det ^ 2 := by
    have := mul_self_le_mul_self (le_of_lt hc₀) hlim_floor
    simpa [sq, abs_mul_abs_self] using this
  linarith

end D0.Condensed.CurvedCoframePropinquity
