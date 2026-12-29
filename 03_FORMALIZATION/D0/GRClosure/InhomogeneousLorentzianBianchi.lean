import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Comp
import Mathlib.Topology.Algebra.Order.LiminfLimsup
import Mathlib.Tactic

/-!
# Track 22A: Inhomogeneous 4D Lorentzian Geometry, Schwarzschild Vacuum & Radial Bianchi/TOV Identity

Extends `D0.GRClosure.CurvedLorentzianBianchi` (homogeneous FLRW) to **spatially inhomogeneous,
static spherically symmetric 4D Lorentzian spacetimes**
  `ds² = -A(r) dt² + B(r) dr² + r² (dθ² + sin²θ dφ²)`  (`r > 0`, `A(r) > 0`, `B(r) > 0`),
with all radial derivatives computed via Mathlib's `deriv`:

1. **General inhomogeneous mixed Ricci, scalar curvature, Einstein, and Riemann-sectional
   components** (`ricciTT`, `ricciRR`, `ricciThTh`, `scalarCurv`, `einsteinTT`, `einsteinRR`,
   `einsteinThTh`, `kretSec1..4`, `kretschmann`) for arbitrary radial profiles `A, B : ℝ → ℝ`.
2. **Exact inhomogeneous radial differential Bianchi (TOV) identity**
   (`inhomogeneous_radial_bianchi_zero`):
     `deriv (einsteinRR A B) r + (A'/(2A)) * (G^r_r - G^t_t) + (2/r) * (G^r_r - G^θ_θ) = 0`
   for every twice/thrice differentiable positive profile `(A, B)`.
3. **Exact 4D Schwarzschild vacuum solution** (`A(r) = 1 - 2M/r`, `B(r) = (1 - 2M/r)⁻¹`, `r > 2M`):
   - `schwarzschild_vacuum_einstein_zero`: `G^t_t = G^r_r = G^θ_θ = 0` identically;
   - `schwarzschild_kretschmann_exact`: `K(r) = 48 M² / r⁶ > 0` for `M ≠ 0` (proving genuine
     4D Ricci-flat curvature, not flat Minkowski space);
   - `schwarzschild_asymptotically_flat`: `K(r) → 0` as `r → ∞`;
   - `minkowski_kretschmann_zero`: `K(r) = 0` at `M = 0`.
4. **Sharp inhomogeneous negative control** (`unique_einstein_coeff_from_inhomogeneous`):
   on the concrete inhomogeneous profile `A(r) = 1`, `B(r) = 1 + r²` at `r = 1`, the modified
   tensor `G(c)^μ_ν = R^μ_ν + c R δ^μ_ν` has `∇_μ G(c)^μ_r = (c + 1/2) R'(1) = 0` if and only
   if `c = -1/2`.

Zero `sorry`, zero custom axioms.
-/

namespace D0.GRClosure.InhomogeneousLorentzian

open Filter Topology

/-! ## Part 1: Mixed Ricci, Scalar Curvature, Einstein, and Kretschmann Curvature -/

/-- Exact Wald/Carroll mixed Ricci component `R^t_t` for
`ds² = -A(r) dt² + B(r) dr² + r² (dθ² + sin²θ dφ²)`. -/
noncomputable def mixedRicciTT (A B : ℝ → ℝ) (r : ℝ) : ℝ :=
  -(1 / (2 * B r)) * (deriv (deriv A) r / A r - (deriv A r) ^ 2 / (2 * A r ^ 2) -
    deriv A r * deriv B r / (2 * A r * B r) + 2 * deriv A r / (r * A r))

/-- Exact Wald/Carroll mixed Ricci component `R^r_r`. -/
noncomputable def mixedRicciRR (A B : ℝ → ℝ) (r : ℝ) : ℝ :=
  -(1 / (2 * B r)) * (deriv (deriv A) r / A r - (deriv A r) ^ 2 / (2 * A r ^ 2) -
    deriv A r * deriv B r / (2 * A r * B r) - 2 * deriv B r / (r * B r))

/-- Exact Wald/Carroll mixed Ricci component `R^θ_θ = R^φ_φ`. -/
noncomputable def mixedRicciThTh (A B : ℝ → ℝ) (r : ℝ) : ℝ :=
  (1 / r ^ 2) * (1 - 1 / B r) + (1 / (2 * r * B r)) * (deriv B r / B r - deriv A r / A r)

/-- Exact scalar curvature `R = R^t_t + R^r_r + 2 R^θ_θ`. -/
noncomputable def scalarCurv (A B : ℝ → ℝ) (r : ℝ) : ℝ :=
  mixedRicciTT A B r + mixedRicciRR A B r + 2 * mixedRicciThTh A B r

/-- Parameterized mixed Einstein-like tensor `G(c)^μ_ν = R^μ_ν + c R δ^μ_ν`. -/
noncomputable def einsteinTT_param (c : ℝ) (A B : ℝ → ℝ) (r : ℝ) : ℝ :=
  mixedRicciTT A B r + c * scalarCurv A B r

noncomputable def einsteinRR_param (c : ℝ) (A B : ℝ → ℝ) (r : ℝ) : ℝ :=
  mixedRicciRR A B r + c * scalarCurv A B r

noncomputable def einsteinThTh_param (c : ℝ) (A B : ℝ → ℝ) (r : ℝ) : ℝ :=
  mixedRicciThTh A B r + c * scalarCurv A B r

/-- Standard mixed Einstein tensor components (`c = -1/2`). -/
noncomputable def einsteinTT (A B : ℝ → ℝ) (r : ℝ) : ℝ := einsteinTT_param (-1 / 2) A B r
noncomputable def einsteinRR (A B : ℝ → ℝ) (r : ℝ) : ℝ := einsteinRR_param (-1 / 2) A B r
noncomputable def einsteinThTh (A B : ℝ → ℝ) (r : ℝ) : ℝ := einsteinThTh_param (-1 / 2) A B r

/-- Closed-form simplified mixed Einstein components. -/
lemma einsteinTT_eq (A B : ℝ → ℝ) (r : ℝ) (hr : r ≠ 0) (hA : A r ≠ 0) (hB : B r ≠ 0) :
    einsteinTT A B r = (1 / r ^ 2) * (1 / B r - 1) - deriv B r / (r * B r ^ 2) := by
  unfold einsteinTT einsteinTT_param scalarCurv mixedRicciTT mixedRicciRR mixedRicciThTh
  field_simp [hr, hA, hB]
  ring

lemma einsteinRR_eq (A B : ℝ → ℝ) (r : ℝ) (hr : r ≠ 0) (hA : A r ≠ 0) (hB : B r ≠ 0) :
    einsteinRR A B r = (1 / r ^ 2) * (1 / B r - 1) + deriv A r / (r * A r * B r) := by
  unfold einsteinRR einsteinRR_param scalarCurv mixedRicciTT mixedRicciRR mixedRicciThTh
  field_simp [hr, hA, hB]
  ring

lemma einsteinThTh_eq (A B : ℝ → ℝ) (r : ℝ) (hr : r ≠ 0) (hA : A r ≠ 0) (hB : B r ≠ 0) :
    einsteinThTh A B r = (1 / (2 * B r)) *
      (deriv (deriv A) r / A r - (deriv A r) ^ 2 / (2 * A r ^ 2) -
       deriv A r * deriv B r / (2 * A r * B r) +
       deriv A r / (r * A r) - deriv B r / (r * B r)) := by
  unfold einsteinThTh einsteinThTh_param scalarCurv mixedRicciTT mixedRicciRR mixedRicciThTh
  field_simp [hr, hA, hB]
  ring

/-- Radial covariant divergence `∇_μ G(c)^μ_r` for a static spherically symmetric metric:
`∂_r G^r_r + (A'/(2A))(G^r_r - G^t_t) + (2/r)(G^r_r - G^θ_θ)`. -/
noncomputable def radialCovDiv_param (c : ℝ) (A B : ℝ → ℝ) (r : ℝ) : ℝ :=
  deriv (einsteinRR_param c A B) r +
    (deriv A r / (2 * A r)) * (einsteinRR_param c A B r - einsteinTT_param c A B r) +
    (2 / r) * (einsteinRR_param c A B r - einsteinThTh_param c A B r)

noncomputable def radialCovDiv (A B : ℝ → ℝ) (r : ℝ) : ℝ :=
  radialCovDiv_param (-1 / 2) A B r

/-! ## Part 2: Exact Inhomogeneous Radial Differential Bianchi (TOV) Identity -/

/-- **Inhomogeneous Radial Differential Bianchi Identity (Track 22A)**:
For any smooth positive radial metric profiles `A, B : ℝ → ℝ` at `r ≠ 0`,
`∇_μ G^μ_r = ∂_r G^r_r + (A'/(2A))(G^r_r - G^t_t) + (2/r)(G^r_r - G^θ_θ) = 0`. -/
theorem inhomogeneous_radial_bianchi_zero (A B : ℝ → ℝ) (r : ℝ)
    (hr : r ≠ 0) (hA : A r ≠ 0) (hB : B r ≠ 0)
    (hA_diff : DifferentiableAt ℝ A r)
    (hA'_diff : DifferentiableAt ℝ (deriv A) r)
    (hB_diff : DifferentiableAt ℝ B r)
    (h_ev : ∀ᶠ x in 𝓝 r, x ≠ 0 ∧ A x ≠ 0 ∧ B x ≠ 0) :
    radialCovDiv A B r = 0 := by
  -- Express `einsteinRR A B` locally by its closed form so `deriv` computes cleanly
  have heq_ev : einsteinRR A B =ᶠ[𝓝 r]
      fun x => (1 / x ^ 2) * (1 / B x - 1) + deriv A x / (x * A x * B x) := by
    filter_upwards [h_ev] with x ⟨hx, hAx, hBx⟩
    exact einsteinRR_eq A B x hx hAx hBx
  have hderiv_eq : deriv (einsteinRR A B) r =
      deriv (fun x => (1 / x ^ 2) * (1 / B x - 1) + deriv A x / (x * A x * B x)) r :=
    heq_ev.deriv_eq
  -- Compute the exact derivative of the closed-form expression
  have h1 : HasDerivAt (fun x : ℝ => 1 / x ^ 2) (-2 / r ^ 3) r := by
    have hp : HasDerivAt (fun x : ℝ => x ^ 2) (2 * r) r := by
      simpa using hasDerivAt_pow 2 r
    have hi := hp.inv (pow_ne_zero 2 hr)
    have hi' : HasDerivAt (fun x : ℝ => 1 / x ^ 2) (-(2 * r) / (r ^ 2) ^ 2) r := by
      simpa only [one_div] using hi
    convert hi' using 1
    field_simp [hr]
  have h2 : HasDerivAt (fun x : ℝ => 1 / B x - 1) (-deriv B r / B r ^ 2) r := by
    have hs := ((hB_diff.hasDerivAt).inv hB).sub_const 1
    simpa only [one_div] using hs
  have hterm1 : HasDerivAt (fun x : ℝ => (1 / x ^ 2) * (1 / B x - 1))
      ((-2 / r ^ 3) * (1 / B r - 1) + (1 / r ^ 2) * (-deriv B r / B r ^ 2)) r :=
    h1.mul h2
  have hden : HasDerivAt (fun x : ℝ => x * A x * B x)
      ((1 * A r + r * deriv A r) * B r + (r * A r) * deriv B r) r := by
    have hxa := (hasDerivAt_id r).mul hA_diff.hasDerivAt
    exact hxa.mul hB_diff.hasDerivAt
  have hden_ne : r * A r * B r ≠ 0 := mul_ne_zero (mul_ne_zero hr hA) hB
  have hterm2 : HasDerivAt (fun x : ℝ => deriv A x / (x * A x * B x))
      ((deriv (deriv A) r * (r * A r * B r) -
        deriv A r * ((1 * A r + r * deriv A r) * B r + (r * A r) * deriv B r)) /
        (r * A r * B r) ^ 2) r :=
    (hA'_diff.hasDerivAt).div hden hden_ne
  have hsum := hterm1.fun_add hterm2
  have hGrr_deriv : deriv (einsteinRR A B) r =
      (-2 / r ^ 3) * (1 / B r - 1) + (1 / r ^ 2) * (-deriv B r / B r ^ 2) +
      (deriv (deriv A) r * (r * A r * B r) -
        deriv A r * ((1 * A r + r * deriv A r) * B r + (r * A r) * deriv B r)) /
        (r * A r * B r) ^ 2 := by
    rw [hderiv_eq, hsum.deriv]
  unfold radialCovDiv radialCovDiv_param
  change deriv (einsteinRR A B) r +
    (deriv A r / (2 * A r)) * (einsteinRR A B r - einsteinTT A B r) +
    (2 / r) * (einsteinRR A B r - einsteinThTh A B r) = 0
  rw [hGrr_deriv, einsteinTT_eq A B r hr hA hB, einsteinRR_eq A B r hr hA hB,
      einsteinThTh_eq A B r hr hA hB]
  field_simp [hr, hA, hB]
  ring

/-! ## Part 3: Exact 4D Schwarzschild Vacuum & Kretschmann Curvature Scalar -/

/-- Exact sectional Riemann curvature components `K₁ = R^{tr}_{tr}`, `K₂ = R^{tθ}_{tθ}`,
`K₃ = R^{rθ}_{rθ}`, `K₄ = R^{θφ}_{θφ}`, and Kretschmann scalar `K = R_{αβγδ} R^{αβγδ}`. -/
noncomputable def kretSec1 (A B : ℝ → ℝ) (r : ℝ) : ℝ :=
  -(1 / (2 * B r)) * (deriv (deriv A) r / A r - (deriv A r) ^ 2 / (2 * A r ^ 2) -
    deriv A r * deriv B r / (2 * A r * B r))

noncomputable def kretSec2 (A B : ℝ → ℝ) (r : ℝ) : ℝ :=
  -(deriv A r) / (2 * r * A r * B r)

noncomputable def kretSec3 (_A B : ℝ → ℝ) (r : ℝ) : ℝ :=
  deriv B r / (2 * r * B r ^ 2)

noncomputable def kretSec4 (B : ℝ → ℝ) (r : ℝ) : ℝ :=
  (1 / r ^ 2) * (1 - 1 / B r)

/-- Exact Kretschmann curvature scalar `K = 4 (K₁² + 2 K₂² + 2 K₃² + K₄²)`. -/
noncomputable def kretschmann (A B : ℝ → ℝ) (r : ℝ) : ℝ :=
  4 * (kretSec1 A B r ^ 2 + 2 * kretSec2 A B r ^ 2 + 2 * kretSec3 A B r ^ 2 + kretSec4 B r ^ 2)

/-- Schwarzschild metric profiles `A_M(r) = 1 - 2M/r`, `B_M(r) = (1 - 2M/r)⁻¹`. -/
noncomputable def schwA (M r : ℝ) : ℝ := 1 - 2 * M / r
noncomputable def schwB (M r : ℝ) : ℝ := (1 - 2 * M / r)⁻¹

lemma hasDerivAt_schwA (M r : ℝ) (hr : r ≠ 0) :
    HasDerivAt (schwA M) (2 * M / r ^ 2) r := by
  have hinv : HasDerivAt (fun x : ℝ => x⁻¹) (-1 / r ^ 2) r :=
    (hasDerivAt_id r).inv hr
  have hmul : HasDerivAt (fun x : ℝ => 2 * M / x) (2 * M * (-1 / r ^ 2)) r := by
    simpa only [div_eq_mul_inv] using hinv.const_mul (2 * M)
  have hsub : HasDerivAt (schwA M) (0 - 2 * M * (-1 / r ^ 2)) r :=
    (hasDerivAt_const r (1 : ℝ)).fun_sub hmul
  convert hsub using 1
  ring

lemma deriv_schwA_eq (M r : ℝ) (hr : r ≠ 0) :
    deriv (schwA M) r = 2 * M / r ^ 2 :=
  (hasDerivAt_schwA M r hr).deriv

lemma deriv2_schwA_eq (M r : ℝ) (hr : r ≠ 0) :
    deriv (deriv (schwA M)) r = -4 * M / r ^ 3 := by
  have hev : deriv (schwA M) =ᶠ[𝓝 r] fun x => 2 * M / x ^ 2 := by
    filter_upwards [eventually_ne_nhds hr] with x hx
    exact deriv_schwA_eq M x hx
  rw [hev.deriv_eq]
  have hp : HasDerivAt (fun x : ℝ => x ^ 2) (2 * r) r := by
    simpa using hasDerivAt_pow 2 r
  have h : HasDerivAt (fun x : ℝ => 2 * M / x ^ 2) (2 * M * (-(2 * r) / (r ^ 2) ^ 2)) r := by
    simpa only [div_eq_mul_inv] using (hp.inv (pow_ne_zero 2 hr)).const_mul (2 * M)
  have h' : HasDerivAt (fun x : ℝ => 2 * M / x ^ 2) (-4 * M / r ^ 3) r := by
    convert h using 1
    field_simp [hr]; ring
  exact h'.deriv

lemma deriv_schwB_eq (M r : ℝ) (hr : r ≠ 0) (hf : schwA M r ≠ 0) :
    deriv (schwB M) r = -(2 * M / r ^ 2) / (schwA M r) ^ 2 := by
  have h : HasDerivAt (schwB M) (-(2 * M / r ^ 2) / (schwA M r) ^ 2) r :=
    (hasDerivAt_schwA M r hr).inv hf
  exact h.deriv

/-- **Exact 4D Schwarzschild Vacuum Theorem**:
For every mass `M` and radius `r > 0` with `1 - 2M/r ≠ 0`, all mixed Einstein components
`G^t_t = G^r_r = G^θ_θ = 0` vanish identically. -/
theorem schwarzschild_vacuum_einstein_zero (M r : ℝ) (hr : r ≠ 0) (hf : schwA M r ≠ 0) :
    einsteinTT (schwA M) (schwB M) r = 0 ∧
    einsteinRR (schwA M) (schwB M) r = 0 ∧
    einsteinThTh (schwA M) (schwB M) r = 0 := by
  have hB : schwB M r ≠ 0 := inv_ne_zero hf
  have hA1 := deriv_schwA_eq M r hr
  have hA2 := deriv2_schwA_eq M r hr
  have hB1 := deriv_schwB_eq M r hr hf
  have hrew : 1 - 2 * M / r = (r - 2 * M) / r := by field_simp [hr]
  have hrm : r - 2 * M ≠ 0 := by
    intro h; apply hf; unfold schwA; rw [hrew, h, zero_div]
  refine ⟨?_, ?_, ?_⟩
  · rw [einsteinTT_eq _ _ r hr hf hB, hB1]
    unfold schwB schwA; rw [hrew]
    field_simp [hr, hrm]; ring
  · rw [einsteinRR_eq _ _ r hr hf hB, hA1]
    unfold schwB schwA; rw [hrew]
    field_simp [hr, hrm]; ring
  · rw [einsteinThTh_eq _ _ r hr hf hB, hA1, hA2, hB1]
    unfold schwB schwA; rw [hrew]
    field_simp [hr, hrm]; ring

/-- **Exact Schwarzschild Kretschmann Curvature Scalar**:
`K(r) = 48 M² / r⁶` for all `r ≠ 0`, `1 - 2M/r ≠ 0`; strictly positive for `M ≠ 0`
(proving genuine 4D Ricci-flat curvature), vanishing at `M = 0` (Minkowski), and
decaying to `0` as `r → ∞` (asymptotic flatness). -/
theorem schwarzschild_kretschmann_exact (M r : ℝ) (hr : r ≠ 0) (hf : schwA M r ≠ 0) :
    kretschmann (schwA M) (schwB M) r = 48 * M ^ 2 / r ^ 6 := by
  have hA1 := deriv_schwA_eq M r hr
  have hA2 := deriv2_schwA_eq M r hr
  have hB1 := deriv_schwB_eq M r hr hf
  have hrew : 1 - 2 * M / r = (r - 2 * M) / r := by field_simp [hr]
  have hrm : r - 2 * M ≠ 0 := by
    intro h; apply hf; unfold schwA; rw [hrew, h, zero_div]
  unfold kretschmann kretSec1 kretSec2 kretSec3 kretSec4
  rw [hA1, hA2, hB1]
  unfold schwB schwA; rw [hrew]
  field_simp [hr, hrm]
  ring

theorem schwarzschild_nonzero_mass_curved (M r : ℝ) (hM : M ≠ 0) (hr : 0 < r)
    (hf : schwA M r ≠ 0) :
    0 < kretschmann (schwA M) (schwB M) r := by
  rw [schwarzschild_kretschmann_exact M r (ne_of_gt hr) hf]
  have hM2 : 0 < M ^ 2 := sq_pos_of_ne_zero hM
  positivity

theorem minkowski_kretschmann_zero (r : ℝ) (hr : r ≠ 0) :
    kretschmann (schwA 0) (schwB 0) r = 0 := by
  have hf : schwA 0 r ≠ 0 := by unfold schwA; norm_num
  rw [schwarzschild_kretschmann_exact 0 r hr hf]
  norm_num

theorem schwarzschild_asymptotically_flat (M : ℝ) :
    Tendsto (fun r : ℝ => kretschmann (schwA M) (schwB M) r) atTop (𝓝 0) := by
  have hlim : Tendsto (fun r : ℝ => 48 * M ^ 2 / r ^ 6) atTop (𝓝 0) :=
    tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by norm_num : 6 ≠ 0))
  refine hlim.congr' ?_
  filter_upwards [eventually_gt_atTop (max 0 (2 * |M|))] with r hr
  have hrpos : 0 < r := lt_of_le_of_lt (le_max_left _ _) hr
  have h2M : 2 * |M| < r := lt_of_le_of_lt (le_max_right _ _) hr
  have hf : schwA M r ≠ 0 := by
    unfold schwA
    intro heq
    have h1 : 2 * M = r := by
      have : 2 * M / r = 1 := by linarith
      exact (div_eq_one_iff_eq (ne_of_gt hrpos)).mp this
    have : 2 * M ≤ 2 * |M| := by linarith [le_abs_self M]
    linarith
  exact (schwarzschild_kretschmann_exact M r (ne_of_gt hrpos) hf).symm

/-! ## Part 4: Sharp Inhomogeneous Negative Control — Unique Einstein Coefficient `c = -1/2` -/

/-- Concrete inhomogeneous profile `A(r) = 1`, `B(r) = 1 + r²`. -/
def inhA (_r : ℝ) : ℝ := 1
def inhB (r : ℝ) : ℝ := 1 + r ^ 2

lemma scalarCurv_inh (r : ℝ) (hr : r ≠ 0) :
    scalarCurv inhA inhB r = 2 * (3 + r ^ 2) / (1 + r ^ 2) ^ 2 := by
  have hA1 : deriv inhA r = 0 := by unfold inhA; exact deriv_const r (1 : ℝ)
  have hA2 : deriv (deriv inhA) r = 0 := by
    have : deriv inhA = fun _ => (0 : ℝ) := by ext x; unfold inhA; exact deriv_const x (1 : ℝ)
    rw [this]; exact deriv_const r (0 : ℝ)
  have hB1 : deriv inhB r = 2 * r := by
    have h : HasDerivAt inhB (2 * r) r := by
      have hp : HasDerivAt (fun x : ℝ => x ^ 2) (2 * r) r := by simpa using hasDerivAt_pow 2 r
      simpa using (hasDerivAt_const r (1 : ℝ)).add hp
    exact h.deriv
  have hBp : 1 + r ^ 2 ≠ 0 := by positivity
  unfold scalarCurv mixedRicciTT mixedRicciRR mixedRicciThTh
  rw [hA1, hA2, hB1]
  unfold inhA inhB
  field_simp [hr, hBp]
  ring

/-- **Sharp Inhomogeneous Negative Control**:
On the spatially inhomogeneous profile `A(r) = 1`, `B(r) = 1 + r²` at `r = 1`,
`∇_μ (R^μ_r + c R δ^μ_r) = -(c + 1/2) * 3`, which vanishes if and only if `c = -1/2`. -/
theorem unique_einstein_coeff_from_inhomogeneous (c : ℝ) :
    radialCovDiv_param c inhA inhB 1 = 0 ↔ c = -1 / 2 := by
  have h1ne : (1 : ℝ) ≠ 0 := one_ne_zero
  have hBpos : ∀ x : ℝ, inhB x ≠ 0 := fun x => by unfold inhB; positivity
  have hA1 : deriv inhA 1 = 0 := by unfold inhA; exact deriv_const 1 (1 : ℝ)
  have hB_diff : DifferentiableAt ℝ inhB 1 := by unfold inhB; fun_prop
  have hA_diff : DifferentiableAt ℝ inhA 1 := differentiableAt_const (1 : ℝ)
  have hA'_diff : DifferentiableAt ℝ (deriv inhA) 1 := by
    have : deriv inhA = fun _ => (0 : ℝ) := by ext x; unfold inhA; exact deriv_const x (1 : ℝ)
    rw [this]; exact differentiableAt_const (0 : ℝ)
  have hev : ∀ᶠ x in 𝓝 (1 : ℝ), x ≠ 0 ∧ inhA x ≠ 0 ∧ inhB x ≠ 0 := by
    filter_upwards [eventually_ne_nhds h1ne] with x hx
    exact ⟨hx, one_ne_zero, hBpos x⟩
  have hbianchi : radialCovDiv inhA inhB 1 = 0 :=
    inhomogeneous_radial_bianchi_zero inhA inhB 1 h1ne one_ne_zero (hBpos 1)
      hA_diff hA'_diff hB_diff hev
  -- Compute `deriv (scalarCurv inhA inhB) 1 = -3`
  have hR_deriv : deriv (scalarCurv inhA inhB) 1 = -3 := by
    have hRev : scalarCurv inhA inhB =ᶠ[𝓝 (1 : ℝ)] fun x => 2 * (3 + x ^ 2) / (1 + x ^ 2) ^ 2 := by
      filter_upwards [eventually_ne_nhds h1ne] with x hx
      exact scalarCurv_inh x hx
    rw [hRev.deriv_eq]
    have hnum : HasDerivAt (fun x : ℝ => 2 * (3 + x ^ 2)) 4 (1 : ℝ) := by
      have hp : HasDerivAt (fun x : ℝ => x ^ 2) (2 * 1) (1 : ℝ) := by
        simpa using hasDerivAt_pow 2 (1 : ℝ)
      have h := ((hasDerivAt_const (1 : ℝ) (3 : ℝ)).fun_add hp).const_mul 2
      convert h using 1; norm_num
    have hden : HasDerivAt (fun x : ℝ => (1 + x ^ 2) ^ 2) 8 (1 : ℝ) := by
      have hp : HasDerivAt (fun x : ℝ => 1 + x ^ 2) 2 (1 : ℝ) := by
        have h2 : HasDerivAt (fun x : ℝ => x ^ 2) (2 * 1) (1 : ℝ) := by
          simpa using hasDerivAt_pow 2 (1 : ℝ)
        have h := (hasDerivAt_const (1 : ℝ) (1 : ℝ)).fun_add h2
        convert h using 1; norm_num
      have h := hp.pow 2
      convert h using 1; norm_num
    have hdiv := hnum.div hden (by norm_num : ((1 + (1 : ℝ) ^ 2) ^ 2) ≠ 0)
    convert hdiv.deriv using 1
    norm_num
  -- Relate `radialCovDiv_param c` to `radialCovDiv + (c + 1/2) * deriv (scalarCurv inhA inhB) 1`
  have hGrr_diff : DifferentiableAt ℝ (einsteinRR inhA inhB) 1 := by
    have heq_ev : einsteinRR inhA inhB =ᶠ[𝓝 (1 : ℝ)]
        fun x => (1 / x ^ 2) * (1 / inhB x - 1) + deriv inhA x / (x * inhA x * inhB x) := by
      filter_upwards [hev] with x ⟨hx, hAx, hBx⟩
      exact einsteinRR_eq inhA inhB x hx hAx hBx
    have hdiff_rhs : DifferentiableAt ℝ
        (fun x => (1 / x ^ 2) * (1 / inhB x - 1) + deriv inhA x / (x * inhA x * inhB x)) 1 := by
      have hzero : deriv inhA = fun _ => (0 : ℝ) := by ext x; unfold inhA; exact deriv_const x (1 : ℝ)
      rw [hzero]
      have h1 : DifferentiableAt ℝ (fun x : ℝ => 1 / x ^ 2) 1 := by
        exact (differentiableAt_const _).div (differentiableAt_id.pow 2) (by norm_num)
      have h2 : DifferentiableAt ℝ (fun x : ℝ => 1 / inhB x - 1) 1 := by
        exact ((differentiableAt_const _).div hB_diff (hBpos 1)).sub (differentiableAt_const _)
      have h3 : DifferentiableAt ℝ (fun x : ℝ => (0 : ℝ) / (x * inhA x * inhB x)) 1 := by
        simp only [zero_div]; exact differentiableAt_const 0
      exact (h1.mul h2).add h3
    exact hdiff_rhs.congr_of_eventuallyEq heq_ev
  have hR_diff : DifferentiableAt ℝ (scalarCurv inhA inhB) 1 := by
    have hRev : scalarCurv inhA inhB =ᶠ[𝓝 (1 : ℝ)] fun x => 2 * (3 + x ^ 2) / (1 + x ^ 2) ^ 2 := by
      filter_upwards [eventually_ne_nhds h1ne] with x hx
      exact scalarCurv_inh x hx
    have hdiff_rhs : DifferentiableAt ℝ (fun x : ℝ => 2 * (3 + x ^ 2) / (1 + x ^ 2) ^ 2) 1 := by
      apply DifferentiableAt.div
      · fun_prop
      · fun_prop
      · norm_num
    exact hdiff_rhs.congr_of_eventuallyEq hRev
  have hsplit_fn : einsteinRR_param c inhA inhB =
      fun x => einsteinRR inhA inhB x + (c + 1 / 2) * scalarCurv inhA inhB x := by
    ext x
    unfold einsteinRR einsteinRR_param
    ring
  have hderiv_split : deriv (einsteinRR_param c inhA inhB) 1 =
      deriv (einsteinRR inhA inhB) 1 + (c + 1 / 2) * deriv (scalarCurv inhA inhB) 1 := by
    rw [hsplit_fn, deriv_fun_add hGrr_diff (hR_diff.const_mul (c + 1 / 2)),
      deriv_const_mul _ hR_diff]
  have hrel : radialCovDiv_param c inhA inhB 1 =
      radialCovDiv inhA inhB 1 + (c + 1 / 2) * deriv (scalarCurv inhA inhB) 1 := by
    unfold radialCovDiv radialCovDiv_param
    change deriv (einsteinRR_param c inhA inhB) 1 +
        deriv inhA 1 / (2 * inhA 1) * (einsteinRR_param c inhA inhB 1 - einsteinTT_param c inhA inhB 1) +
        2 / 1 * (einsteinRR_param c inhA inhB 1 - einsteinThTh_param c inhA inhB 1) =
      deriv (einsteinRR inhA inhB) 1 +
        deriv inhA 1 / (2 * inhA 1) * (einsteinRR inhA inhB 1 - einsteinTT inhA inhB 1) +
        2 / 1 * (einsteinRR inhA inhB 1 - einsteinThTh inhA inhB 1) +
      (c + 1 / 2) * deriv (scalarCurv inhA inhB) 1
    rw [hderiv_split]
    unfold einsteinRR einsteinTT einsteinThTh einsteinRR_param einsteinTT_param einsteinThTh_param
    ring
  rw [hrel, hbianchi, hR_deriv]
  constructor <;> intro h <;> linarith

end D0.GRClosure.InhomogeneousLorentzian
