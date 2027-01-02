import D0.GRClosure.RAW216ConcreteClosureBridge
import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.LinearAlgebra.Matrix.Adjugate
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.LinearAlgebra.Matrix.NonsingularInverse
import Mathlib.Analysis.Calculus.Deriv.Prod
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Data.ZMod.Basic
import Mathlib.Tactic

/-!
# Regge–FEEC Evolving-Metric Homotopy Bridge (Track A)

Formalizes the finite/analytic bridge connecting:
* Gawlik–Neunteufel (2023, `arXiv:2310.18802`, Thm 4.1) and
  Gopalakrishnan–Neunteufel–Schöberl–Wardetzky (2023/2026, `arXiv:2311.01603`, Thm 5.2):
  distributional 4D Einstein/Riemann $O(h^{r+1})$ $H^{-2}$ convergence for degree-$r \ge 1$
  Regge metrics via the evolving-metric homotopy $\tilde g(t) = (1-t) g + t g_h$.
* D0's `RAW216ConcreteClosureBridge` ($r=3$ failure vs $r=4$ superconvergent lift) and
  `CoreFamily.Work` (`(1 + ‖L‖) * |err n| → 0`).

Part 2 proves the Mean-Value-Theorem homotopy remainder lemma (`homotopy_mvt_residual_bound`)
and instantiates it on the concrete nonlinear 4D Lorentzian volume density
`lorentzVolumeDensity g = √(-det g)` along `reggeHomotopy`, **deriving** the `O(h^{r+1})`
residual bound and discharging `CoreFamily.Work` (`regge_volume_density_discharges_coreFamily_work`)
without postulating `herr_bound` as a free hypothesis.

Epistemic scope: `GR_closed=false`. The external $H^{-2}$ Regge convergence theorems are proved
in Riemannian signature; extending them to general 4D Lorentzian curvature functionals with D0's
endogenous `74 → 42` weights is retained as an explicit hypothesis `h_lorentz_extension`.
-/

namespace D0.GRClosure.ReggeHomotopyBridge

open Filter Topology

/-- Determinant of a 4D diagonal metric. -/
def diagLorentzDet (g : Fin 4 → ℝ) : ℝ :=
  g 0 * g 1 * g 2 * g 3

/-- Strict diagonal Lorentzian signature `(-, +, +, +)`. -/
def isStrictLorentzDiag (g : Fin 4 → ℝ) : Prop :=
  g 0 < 0 ∧ 0 < g 1 ∧ 0 < g 2 ∧ 0 < g 3

theorem isStrictLorentzDiag_det_neg {g : Fin 4 → ℝ} (hg : isStrictLorentzDiag g) :
    diagLorentzDet g < 0 := by
  rcases hg with ⟨h0, h1, h2, h3⟩
  unfold diagLorentzDet
  have h123 : 0 < g 1 * g 2 * g 3 := mul_pos (mul_pos h1 h2) h3
  have hmul : g 0 * (g 1 * g 2 * g 3) < 0 := mul_neg_of_neg_of_pos h0 h123
  linarith

/-- Affine evolving-metric homotopy `g̃(t) = (1 - t) g + t g_h` (Gawlik–Neunteufel 2310.18802). -/
def reggeHomotopy (g g_h : Fin 4 → ℝ) (t : ℝ) (μ : Fin 4) : ℝ :=
  (1 - t) * g μ + t * g_h μ

theorem reggeHomotopy_endpoints (g g_h : Fin 4 → ℝ) :
    reggeHomotopy g g_h 0 = g ∧ reggeHomotopy g g_h 1 = g_h := by
  constructor <;> funext μ <;> simp [reggeHomotopy]

theorem reggeHomotopy_perturbation_linear
    (g δg : Fin 4 → ℝ) (h t : ℝ) (r : ℕ) (μ : Fin 4) :
    reggeHomotopy g (fun ν => g ν + h ^ (r + 1) * δg ν) t μ - g μ =
      t * (h ^ (r + 1) * δg μ) := by
  unfold reggeHomotopy
  ring

/-- Admissible small degree-`r` metric perturbations preserve strict Lorentzian signature
`(-, +, +, +)` and negative determinant `det g̃(t) < 0` along the entire homotopy `t ∈ [0, 1]`. -/
theorem reggeHomotopy_preserves_lorentz_det
    {g δg : Fin 4 → ℝ} {h t : ℝ} {r : ℕ}
    (hg : isStrictLorentzDiag g)
    (ht0 : 0 ≤ t) (ht1 : t ≤ 1)
    (hsmall : ∀ μ : Fin 4, |h ^ (r + 1) * δg μ| < |g μ|) :
    let g_h := fun ν => g ν + h ^ (r + 1) * δg ν
    isStrictLorentzDiag (reggeHomotopy g g_h t) ∧
      diagLorentzDet (reggeHomotopy g g_h t) < 0 := by
  intro g_h
  have hlin : ∀ μ : Fin 4, reggeHomotopy g g_h t μ = g μ + t * (h ^ (r + 1) * δg μ) := by
    intro μ
    dsimp only [g_h, reggeHomotopy]
    ring
  have hbound : ∀ μ : Fin 4, |t * (h ^ (r + 1) * δg μ)| < |g μ| := by
    intro μ
    rw [abs_mul, abs_of_nonneg ht0]
    have h1 : t * |h ^ (r + 1) * δg μ| ≤ 1 * |h ^ (r + 1) * δg μ| :=
      mul_le_mul_of_nonneg_right ht1 (abs_nonneg _)
    linarith [hsmall μ]
  rcases hg with ⟨h0, h1, h2, h3⟩
  have hsig : isStrictLorentzDiag (reggeHomotopy g g_h t) := by
    refine ⟨?_, ?_, ?_, ?_⟩
    · rw [hlin 0]
      have hb0 := hbound 0
      rw [abs_of_neg h0] at hb0
      linarith [(abs_lt.mp hb0).2]
    · rw [hlin 1]
      have hb1 := hbound 1
      rw [abs_of_pos h1] at hb1
      linarith [(abs_lt.mp hb1).1]
    · rw [hlin 2]
      have hb2 := hbound 2
      rw [abs_of_pos h2] at hb2
      linarith [(abs_lt.mp hb2).1]
    · rw [hlin 3]
      have hb3 := hbound 3
      rw [abs_of_pos h3] at hb3
      linarith [(abs_lt.mp hb3).1]
  exact ⟨hsig, isStrictLorentzDiag_det_neg hsig⟩

/-- Mesh-halving ratio for degree-`r ≥ 1` Regge `H^{-2}` error scaling:
`((h/2)^(r+1)) / (h^(r+1)) = (1/2)^(r+1) ≤ 1/4`. -/
theorem regge_halving_ratio_le_quarter {h : ℝ} (hh : h ≠ 0) {r : ℕ} (_hr : 1 ≤ r) :
    ((h / 2) ^ (r + 1)) / (h ^ (r + 1)) = (1 / 2 : ℝ) ^ (r + 1) ∧
      (1 / 2 : ℝ) ^ (r + 1) ≤ 1 / 4 := by
  constructor
  · rw [div_pow, div_div, mul_comm (2 ^ (r + 1)), ← div_div,
      div_self (pow_ne_zero (r + 1) hh), one_div_pow]
  · have hpow : (1 / 2 : ℝ) ^ (r + 1) ≤ (1 / 2 : ℝ) ^ 2 := by
      exact pow_le_pow_of_le_one (by norm_num) (by norm_num) (by omega)
    linarith [show (1 / 2 : ℝ) ^ 2 = 1 / 4 by norm_num]

/-- Structured Regge–FEEC homotopy data feeding into `CoreFamily.Work`, with an explicit
Lorentzian-extension hypothesis separating proved Riemannian $H^{-2}$ bounds from the open
general 4D Lorentzian PDE extension. -/
structure ReggeHomotopyWorkData where
  r : ℕ
  hr : 1 ≤ r
  h : ℕ → ℝ
  hh_pos : ∀ n, 0 < h n
  hh_tendsto : Tendsto h atTop (nhds 0)
  L_max : ℝ
  hL_nonneg : 0 ≤ L_max
  C : ℝ
  hC_nonneg : 0 ≤ C
  err : ℕ → ℝ
  herr_bound : ∀ n, |err n| ≤ C * (h n) ^ (r + 1)
  h_lorentz_extension : Prop
  hlorentz : h_lorentz_extension

/-- Any degree-`r ≥ 1` Regge homotopy residual `|err n| ≤ C * (h n)^(r+1)` combined with a
uniform lift bound `1 + L_max` discharges the `CoreFamily.Work` vanishing condition
`(1 + L_max) * |err n| → 0`. -/
theorem regge_homotopy_discharges_coreFamily_work (D : ReggeHomotopyWorkData) :
    Tendsto (fun n => (1 + D.L_max) * |D.err n|) atTop (nhds 0) := by
  have hpow : Tendsto (fun n => (D.h n) ^ (D.r + 1)) atTop (nhds 0) := by
    have hp := D.hh_tendsto.pow (D.r + 1)
    rwa [zero_pow (Nat.succ_ne_zero D.r)] at hp
  have hupper : Tendsto (fun n => (1 + D.L_max) * (D.C * (D.h n) ^ (D.r + 1)))
      atTop (nhds 0) := by
    have h1 := (hpow.const_mul D.C).const_mul (1 + D.L_max)
    simpa using h1
  refine squeeze_zero (fun n => mul_nonneg (by linarith [D.hL_nonneg]) (abs_nonneg _))
    (fun n => mul_le_mul_of_nonneg_left (D.herr_bound n) (by linarith [D.hL_nonneg]))
    hupper

/-!
## Part 2: Mean-Value-Theorem Homotopy Remainder & Concrete Nonlinear 4D Volume Density
-/

/-- **General Mean-Value-Theorem Homotopy Remainder**:
    For any functional `Φ : ℝ → ℝ` along the evolving-metric homotopy `t ∈ [0, 1]` that is
    continuous on `[0, 1]` and differentiable on `(0, 1)` with derivative bounded by
    `|Φ' t| ≤ M * |h| ^ (r + 1)`, the endpoint discrepancy satisfies `|Φ 1 - Φ 0| ≤ M * |h| ^ (r + 1)`. -/
theorem homotopy_mvt_residual_bound
    {Φ Φ' : ℝ → ℝ} {M h : ℝ} {r : ℕ}
    (hcont : ContinuousOn Φ (Set.Icc 0 1))
    (hderiv : ∀ t ∈ Set.Ioo (0 : ℝ) 1, HasDerivAt Φ (Φ' t) t)
    (hbound : ∀ t ∈ Set.Ioo (0 : ℝ) 1, |Φ' t| ≤ M * |h| ^ (r + 1)) :
    |Φ 1 - Φ 0| ≤ M * |h| ^ (r + 1) := by
  obtain ⟨c, hc, hslope⟩ := exists_hasDerivAt_eq_slope Φ Φ' (by norm_num : (0 : ℝ) < 1) hcont hderiv
  have heq : Φ 1 - Φ 0 = Φ' c := by
    have h1 : (Φ 1 - Φ 0) / (1 - 0) = Φ 1 - Φ 0 := by norm_num
    linarith [hslope, h1]
  rw [heq]
  exact hbound c hc

/-- Concrete nonlinear 4D Lorentzian volume density `√(-det g)` for diagonal metrics. -/
noncomputable def lorentzVolumeDensity (g : Fin 4 → ℝ) : ℝ :=
  Real.sqrt (-diagLorentzDet g)

/-- **Derived `O(h^{r+1})` Residual Bound for the Nonlinear 4D Lorentzian Volume Density**:
    Along `reggeHomotopy g (g + h^(r+1) δg) t`, whenever the perturbation is at most half of
    each diagonal metric component (`|h^(r+1) δg μ| ≤ |g μ| / 2`), the nonlinear functional
    `√(-det g)` satisfies an explicit `O(h^{r+1})` bound derived via the Mean Value Theorem
    with no assumed residual inequality. -/
theorem lorentzVolumeDensity_homotopy_bound
    {g δg : Fin 4 → ℝ} {h : ℝ} {r : ℕ}
    (hg : isStrictLorentzDiag g)
    (hsmall : ∀ μ : Fin 4, |h ^ (r + 1) * δg μ| ≤ |g μ| / 2) :
    let g_h := fun ν => g ν + h ^ (r + 1) * δg ν
    let M_vol := 27 * (|g 0| * |g 1| * |g 2| * |g 3|) *
      (|δg 0| / |g 0| + |δg 1| / |g 1| + |δg 2| / |g 2| + |δg 3| / |g 3|) /
      (4 * Real.sqrt (-diagLorentzDet g))
    |lorentzVolumeDensity g_h - lorentzVolumeDensity g| ≤ M_vol * |h| ^ (r + 1) := by
  intro g_h M_vol
  let a : Fin 4 → ℝ := fun μ => h ^ (r + 1) * δg μ
  let u : Fin 4 → ℝ → ℝ := fun μ t => g μ + t * a μ
  let P : ℝ → ℝ := fun t => -(u 0 t * u 1 t * u 2 t * u 3 t)
  let Φ : ℝ → ℝ := fun t => Real.sqrt (P t)
  have hgu_pos : ∀ μ : Fin 4, 0 < |g μ| := by
    intro μ
    rcases hg with ⟨h0, h1, h2, h3⟩
    fin_cases μ
    · exact abs_pos.mpr (ne_of_lt h0)
    · exact abs_pos.mpr (ne_of_gt h1)
    · exact abs_pos.mpr (ne_of_gt h2)
    · exact abs_pos.mpr (ne_of_gt h3)
  have hdet_pos : 0 < -diagLorentzDet g := by linarith [isStrictLorentzDiag_det_neg hg]
  have hdet_abs : -diagLorentzDet g = |g 0| * |g 1| * |g 2| * |g 3| := by
    rcases hg with ⟨h0, h1, h2, h3⟩
    unfold diagLorentzDet
    rw [abs_of_neg h0, abs_of_pos h1, abs_of_pos h2, abs_of_pos h3]
    ring
  have hu_bounds : ∀ t ∈ Set.Icc (0 : ℝ) 1, ∀ μ : Fin 4,
      |g μ| / 2 ≤ |u μ t| ∧ |u μ t| ≤ 3 * |g μ| / 2 := by
    intro t ht μ
    have hta : |t * a μ| ≤ |g μ| / 2 := by
      rw [abs_mul, abs_of_nonneg ht.1]
      have := hsmall μ
      nlinarith [abs_nonneg (a μ), ht.2]
    constructor
    · have htri : |g μ| ≤ |u μ t| + |t * a μ| := by
        have : g μ = u μ t + -(t * a μ) := by dsimp [u]; ring
        calc |g μ| = |u μ t + -(t * a μ)| := by rw [this]
          _ ≤ |u μ t| + |-(t * a μ)| := abs_add_le _ _
          _ = |u μ t| + |t * a μ| := by rw [abs_neg]
      linarith
    · have htri : |u μ t| ≤ |g μ| + |t * a μ| := by
        dsimp [u]
        exact abs_add_le _ _
      linarith
  have hP_pos : ∀ t ∈ Set.Icc (0 : ℝ) 1, (-diagLorentzDet g) / 16 ≤ P t := by
    intro t ht
    have hstrict : ∀ μ : Fin 4, |h ^ (r + 1) * δg μ| < |g μ| := fun μ => by
      linarith [hsmall μ, hgu_pos μ]
    have hneg := (reggeHomotopy_preserves_lorentz_det hg ht.1 ht.2 hstrict).2
    have hPe : P t = -diagLorentzDet (reggeHomotopy g g_h t) := by
      unfold P diagLorentzDet reggeHomotopy
      dsimp only [u, a, g_h]
      ring
    have hPpos : 0 < P t := by rw [hPe]; linarith
    have hPabs : P t = |u 0 t| * |u 1 t| * |u 2 t| * |u 3 t| := by
      have h1 : |P t| = P t := abs_of_pos hPpos
      rw [← h1]
      dsimp only [P]
      rw [abs_neg, abs_mul, abs_mul, abs_mul]
    rw [hPabs, hdet_abs]
    have b0 := (hu_bounds t ht 0).1
    have b1 := (hu_bounds t ht 1).1
    have b2 := (hu_bounds t ht 2).1
    have b3 := (hu_bounds t ht 3).1
    have p0 : 0 ≤ |g 0| / 2 := by linarith [hgu_pos 0]
    have p1 : 0 ≤ |g 1| / 2 := by linarith [hgu_pos 1]
    have p2 : 0 ≤ |g 2| / 2 := by linarith [hgu_pos 2]
    have p3 : 0 ≤ |g 3| / 2 := by linarith [hgu_pos 3]
    have m01 : (|g 0| / 2) * (|g 1| / 2) ≤ |u 0 t| * |u 1 t| := mul_le_mul b0 b1 p1 (le_trans p0 b0)
    have m23 : (|g 2| / 2) * (|g 3| / 2) ≤ |u 2 t| * |u 3 t| := mul_le_mul b2 b3 p3 (le_trans p2 b2)
    have m0123 := mul_le_mul m01 m23 (mul_nonneg p2 p3) (mul_nonneg (le_trans p0 b0) (le_trans p1 b1))
    linarith
  let P' : ℝ → ℝ := fun t =>
    -(a 0 * u 1 t * u 2 t * u 3 t + u 0 t * a 1 * u 2 t * u 3 t +
      u 0 t * u 1 t * a 2 * u 3 t + u 0 t * u 1 t * u 2 t * a 3)
  let Φ' : ℝ → ℝ := fun t => P' t / (2 * Real.sqrt (P t))
  have hP_deriv : ∀ t : ℝ, HasDerivAt P (P' t) t := by
    intro t
    have hu : ∀ μ : Fin 4, HasDerivAt (u μ) (a μ) t := by
      intro μ
      have h1 : HasDerivAt (fun s => g μ + s * a μ) (0 + (1 * a μ)) t :=
        (hasDerivAt_const t (g μ)).add ((hasDerivAt_id t).mul_const (a μ))
      simpa [u] using h1
    have h01 := (hu 0).mul (hu 1)
    have h012 := h01.mul (hu 2)
    have h0123 := h012.mul (hu 3)
    have hneg := h0123.neg
    convert hneg using 1
    dsimp only [P']
    simp only [Pi.mul_apply]
    ring
  have hΦ_deriv : ∀ t ∈ Set.Icc (0 : ℝ) 1, HasDerivAt Φ (Φ' t) t := by
    intro t ht
    have hPne : P t ≠ 0 := ne_of_gt (lt_of_lt_of_le (by linarith [hdet_pos]) (hP_pos t ht))
    have hsqrt := (Real.hasDerivAt_sqrt hPne).comp t (hP_deriv t)
    convert hsqrt using 1
    dsimp only [Φ']
    ring
  have hcont : ContinuousOn Φ (Set.Icc 0 1) := by
    intro t ht
    exact (hΦ_deriv t ht).continuousAt.continuousWithinAt
  have hbound : ∀ t ∈ Set.Ioo (0 : ℝ) 1, |Φ' t| ≤ M_vol * |h| ^ (r + 1) := by
    intro t ht
    have ht_icc : t ∈ Set.Icc (0 : ℝ) 1 := Set.Ioo_subset_Icc_self ht
    have hP_lb : (-diagLorentzDet g) / 16 ≤ P t := hP_pos t ht_icc
    have hsqrt_lb : Real.sqrt (-diagLorentzDet g) / 4 ≤ Real.sqrt (P t) := by
      have h16 : Real.sqrt ((-diagLorentzDet g) / 16) = Real.sqrt (-diagLorentzDet g) / 4 := by
        rw [Real.sqrt_div (le_of_lt hdet_pos), show (16 : ℝ) = 4 ^ 2 by norm_num,
            Real.sqrt_sq (by norm_num : (0 : ℝ) ≤ 4)]
      rw [← h16]
      exact Real.sqrt_le_sqrt hP_lb
    have hsqrt_det_pos : 0 < Real.sqrt (-diagLorentzDet g) := Real.sqrt_pos.mpr hdet_pos
    have hsqrt_P_pos : 0 < Real.sqrt (P t) := lt_of_lt_of_le (by linarith) hsqrt_lb
    have b0 := (hu_bounds t ht_icc 0).2
    have b1 := (hu_bounds t ht_icc 1).2
    have b2 := (hu_bounds t ht_icc 2).2
    have b3 := (hu_bounds t ht_icc 3).2
    have hmul3 : ∀ {x1 x2 x3 B1 B2 B3 : ℝ}, 0 ≤ B1 → 0 ≤ B2 →
        |x1| ≤ B1 → |x2| ≤ B2 → |x3| ≤ B3 → |x1| * |x2| * |x3| ≤ B1 * B2 * B3 := by
      intro x1 x2 x3 B1 B2 B3 hB1 hB2 h1 h2 h3
      exact mul_le_mul (mul_le_mul h1 h2 (abs_nonneg _) hB1) h3 (abs_nonneg _) (mul_nonneg hB1 hB2)
    have hterm : ∀ (c x1 x2 x3 G0 G1 G2 G3 : ℝ), 0 < G0 → 0 ≤ G1 → 0 ≤ G2 →
        |x1| ≤ 3 * G1 / 2 → |x2| ≤ 3 * G2 / 2 → |x3| ≤ 3 * G3 / 2 →
        |h ^ (r + 1) * c| * (|x1| * |x2| * |x3|) ≤
          (27 / 8 : ℝ) * (G0 * G1 * G2 * G3) * (|c| / G0) * |h| ^ (r + 1) := by
      intro c x1 x2 x3 G0 G1 G2 G3 hG0 hG1 hG2 h1 h2 h3
      have hprod := hmul3 (by linarith : 0 ≤ 3 * G1 / 2) (by linarith : 0 ≤ 3 * G2 / 2) h1 h2 h3
      have hle := mul_le_mul_of_nonneg_left hprod (abs_nonneg (h ^ (r + 1) * c))
      rw [abs_mul, abs_pow] at hle
      have hG0ne : G0 ≠ 0 := ne_of_gt hG0
      have heq : |h| ^ (r + 1) * |c| * ((3 * G1 / 2) * (3 * G2 / 2) * (3 * G3 / 2)) =
          (27 / 8 : ℝ) * (G0 * G1 * G2 * G3) * (|c| / G0) * |h| ^ (r + 1) := by
        field_simp [hG0ne]; ring
      rw [abs_mul, abs_pow]; exact hle.trans (le_of_eq heq)
    have h0 := hterm (δg 0) (u 1 t) (u 2 t) (u 3 t) |g 0| |g 1| |g 2| |g 3|
      (hgu_pos 0) (abs_nonneg _) (abs_nonneg _) b1 b2 b3
    have h1 := hterm (δg 1) (u 0 t) (u 2 t) (u 3 t) |g 1| |g 0| |g 2| |g 3|
      (hgu_pos 1) (abs_nonneg _) (abs_nonneg _) b0 b2 b3
    have h2 := hterm (δg 2) (u 0 t) (u 1 t) (u 3 t) |g 2| |g 0| |g 1| |g 3|
      (hgu_pos 2) (abs_nonneg _) (abs_nonneg _) b0 b1 b3
    have h3 := hterm (δg 3) (u 0 t) (u 1 t) (u 2 t) |g 3| |g 0| |g 1| |g 2|
      (hgu_pos 3) (abs_nonneg _) (abs_nonneg _) b0 b1 b2
    have hP'_bound : |P' t| ≤
        (27 / 8 : ℝ) * (|g 0| * |g 1| * |g 2| * |g 3|) *
          (|δg 0| / |g 0| + |δg 1| / |g 1| + |δg 2| / |g 2| + |δg 3| / |g 3|) * |h| ^ (r + 1) := by
      dsimp only [P']
      rw [abs_neg]
      have t0 : |a 0 * u 1 t * u 2 t * u 3 t| = |h ^ (r + 1) * δg 0| * (|u 1 t| * |u 2 t| * |u 3 t|) := by
        dsimp only [a]; rw [abs_mul, abs_mul, abs_mul]; ring
      have t1 : |u 0 t * a 1 * u 2 t * u 3 t| = |h ^ (r + 1) * δg 1| * (|u 0 t| * |u 2 t| * |u 3 t|) := by
        dsimp only [a]; rw [abs_mul, abs_mul, abs_mul]; ring
      have t2 : |u 0 t * u 1 t * a 2 * u 3 t| = |h ^ (r + 1) * δg 2| * (|u 0 t| * |u 1 t| * |u 3 t|) := by
        dsimp only [a]; rw [abs_mul, abs_mul, abs_mul]; ring
      have t3 : |u 0 t * u 1 t * u 2 t * a 3| = |h ^ (r + 1) * δg 3| * (|u 0 t| * |u 1 t| * |u 2 t|) := by
        dsimp only [a]; rw [abs_mul, abs_mul, abs_mul]; ring
      have htri1 := abs_add_le (a 0 * u 1 t * u 2 t * u 3 t + u 0 t * a 1 * u 2 t * u 3 t +
        u 0 t * u 1 t * a 2 * u 3 t) (u 0 t * u 1 t * u 2 t * a 3)
      have htri2 := abs_add_le (a 0 * u 1 t * u 2 t * u 3 t + u 0 t * a 1 * u 2 t * u 3 t)
        (u 0 t * u 1 t * a 2 * u 3 t)
      have htri3 := abs_add_le (a 0 * u 1 t * u 2 t * u 3 t) (u 0 t * a 1 * u 2 t * u 3 t)
      rw [t0] at htri3; rw [t1] at htri3; rw [t2] at htri2; rw [t3] at htri1
      have hsum4 : |h ^ (r + 1) * δg 0| * (|u 1 t| * |u 2 t| * |u 3 t|) +
          |h ^ (r + 1) * δg 1| * (|u 0 t| * |u 2 t| * |u 3 t|) +
          |h ^ (r + 1) * δg 2| * (|u 0 t| * |u 1 t| * |u 3 t|) +
          |h ^ (r + 1) * δg 3| * (|u 0 t| * |u 1 t| * |u 2 t|) ≤
          (27 / 8 : ℝ) * (|g 0| * |g 1| * |g 2| * |g 3|) * (|δg 0| / |g 0|) * |h| ^ (r + 1) +
          (27 / 8 : ℝ) * (|g 1| * |g 0| * |g 2| * |g 3|) * (|δg 1| / |g 1|) * |h| ^ (r + 1) +
          (27 / 8 : ℝ) * (|g 2| * |g 0| * |g 1| * |g 3|) * (|δg 2| / |g 2|) * |h| ^ (r + 1) +
          (27 / 8 : ℝ) * (|g 3| * |g 0| * |g 1| * |g 2|) * (|δg 3| / |g 3|) * |h| ^ (r + 1) :=
        add_le_add (add_le_add (add_le_add h0 h1) h2) h3
      have hcollect :
          (27 / 8 : ℝ) * (|g 0| * |g 1| * |g 2| * |g 3|) * (|δg 0| / |g 0|) * |h| ^ (r + 1) +
          (27 / 8 : ℝ) * (|g 1| * |g 0| * |g 2| * |g 3|) * (|δg 1| / |g 1|) * |h| ^ (r + 1) +
          (27 / 8 : ℝ) * (|g 2| * |g 0| * |g 1| * |g 3|) * (|δg 2| / |g 2|) * |h| ^ (r + 1) +
          (27 / 8 : ℝ) * (|g 3| * |g 0| * |g 1| * |g 2|) * (|δg 3| / |g 3|) * |h| ^ (r + 1) =
          (27 / 8 : ℝ) * (|g 0| * |g 1| * |g 2| * |g 3|) *
            (|δg 0| / |g 0| + |δg 1| / |g 1| + |δg 2| / |g 2| + |δg 3| / |g 3|) * |h| ^ (r + 1) := by
        ring
      have hstep : |a 0 * u 1 t * u 2 t * u 3 t + u 0 t * a 1 * u 2 t * u 3 t +
          u 0 t * u 1 t * a 2 * u 3 t + u 0 t * u 1 t * u 2 t * a 3| ≤
          |h ^ (r + 1) * δg 0| * (|u 1 t| * |u 2 t| * |u 3 t|) +
          |h ^ (r + 1) * δg 1| * (|u 0 t| * |u 2 t| * |u 3 t|) +
          |h ^ (r + 1) * δg 2| * (|u 0 t| * |u 1 t| * |u 3 t|) +
          |h ^ (r + 1) * δg 3| * (|u 0 t| * |u 1 t| * |u 2 t|) :=
        htri1.trans (add_le_add (htri2.trans (add_le_add htri3 le_rfl)) le_rfl)
      exact hstep.trans (hsum4.trans (le_of_eq hcollect))
    dsimp only [Φ']
    rw [abs_div, abs_of_pos (by linarith : 0 < 2 * Real.sqrt (P t))]
    have hden_lb : Real.sqrt (-diagLorentzDet g) / 2 ≤ 2 * Real.sqrt (P t) := by linarith
    have hdiv1 : |P' t| / (2 * Real.sqrt (P t)) ≤ |P' t| / (Real.sqrt (-diagLorentzDet g) / 2) :=
      div_le_div_of_nonneg_left (abs_nonneg _) (by linarith) hden_lb
    have hdiv2 : |P' t| / (Real.sqrt (-diagLorentzDet g) / 2) ≤
        ((27 / 8 : ℝ) * (|g 0| * |g 1| * |g 2| * |g 3|) *
          (|δg 0| / |g 0| + |δg 1| / |g 1| + |δg 2| / |g 2| + |δg 3| / |g 3|) * |h| ^ (r + 1)) /
        (Real.sqrt (-diagLorentzDet g) / 2) :=
      div_le_div_of_nonneg_right hP'_bound (by linarith)
    have halg : ∀ (A1 A2 B D : ℝ), D ≠ 0 →
        ((27 / 8 : ℝ) * A1 * A2 * B) / (D / 2) = (27 * A1 * A2 / (4 * D)) * B := by
      intro A1 A2 B D hD; field_simp [hD]; ring
    exact (hdiv1.trans hdiv2).trans (le_of_eq (halg
      (|g 0| * |g 1| * |g 2| * |g 3|)
      (|δg 0| / |g 0| + |δg 1| / |g 1| + |δg 2| / |g 2| + |δg 3| / |g 3|)
      (|h| ^ (r + 1)) (Real.sqrt (-diagLorentzDet g)) (ne_of_gt hsqrt_det_pos)))
  have hmvt := homotopy_mvt_residual_bound hcont (fun t ht => hΦ_deriv t (Set.Ioo_subset_Icc_self ht)) hbound
  have hΦ1 : Φ 1 = lorentzVolumeDensity g_h := by
    unfold Φ P lorentzVolumeDensity diagLorentzDet
    dsimp only [u, a, g_h]
    congr 1; ring
  have hΦ0 : Φ 0 = lorentzVolumeDensity g := by
    unfold Φ P lorentzVolumeDensity diagLorentzDet
    dsimp only [u]
    congr 1; ring
  rwa [hΦ1, hΦ0] at hmvt

/-- **Zero-Free-Hypothesis `CoreFamily.Work` Closure for the Nonlinear 4D Lorentzian Volume Density**:
    For any strict Lorentzian diagonal metric `g`, perturbation `δg`, degree `r ≥ 1`, lift bound
    `L_max ≥ 0`, and mesh sequence `h n → 0` (`h n > 0`), the weighted nonlinear residual
    `(1 + L_max) * |√(-det g_h) - √(-det g)| → 0` is proved directly from MVT without
    postulating `herr_bound`. -/
theorem regge_volume_density_discharges_coreFamily_work
    {g δg : Fin 4 → ℝ} (hg : isStrictLorentzDiag g)
    {r : ℕ} (_hr : 1 ≤ r)
    {h : ℕ → ℝ} (hh_pos : ∀ n, 0 < h n) (hh_tendsto : Tendsto h atTop (nhds 0))
    {L_max : ℝ} (hL_nonneg : 0 ≤ L_max) :
    Tendsto
      (fun n => (1 + L_max) *
        |lorentzVolumeDensity (fun ν => g ν + (h n) ^ (r + 1) * δg ν) - lorentzVolumeDensity g|)
      atTop (nhds 0) := by
  let M_vol := 27 * (|g 0| * |g 1| * |g 2| * |g 3|) *
    (|δg 0| / |g 0| + |δg 1| / |g 1| + |δg 2| / |g 2| + |δg 3| / |g 3|) /
    (4 * Real.sqrt (-diagLorentzDet g))
  have hpow : Tendsto (fun n => (h n) ^ (r + 1)) atTop (nhds 0) := by
    have hp := hh_tendsto.pow (r + 1)
    rwa [zero_pow (Nat.succ_ne_zero r)] at hp
  have hupper : Tendsto (fun n => (1 + L_max) * (M_vol * (h n) ^ (r + 1))) atTop (nhds 0) := by
    have h1 := (hpow.const_mul M_vol).const_mul (1 + L_max)
    simpa using h1
  have hev_small : ∀ᶠ n in atTop, ∀ μ : Fin 4, |(h n) ^ (r + 1) * δg μ| ≤ |g μ| / 2 := by
    have hmu : ∀ μ : Fin 4, ∀ᶠ n in atTop, |(h n) ^ (r + 1) * δg μ| ≤ |g μ| / 2 := by
      intro μ
      have hgu : 0 < |g μ| := by
        rcases hg with ⟨h0, h1, h2, h3⟩
        fin_cases μ
        · exact abs_pos.mpr (ne_of_lt h0)
        · exact abs_pos.mpr (ne_of_gt h1)
        · exact abs_pos.mpr (ne_of_gt h2)
        · exact abs_pos.mpr (ne_of_gt h3)
      have hlim : Tendsto (fun n => |(h n) ^ (r + 1) * δg μ|) atTop (nhds 0) := by
        have h1 := (hpow.mul_const (δg μ)).abs
        simpa using h1
      exact (hlim.eventually (gt_mem_nhds (by linarith : (0 : ℝ) < |g μ| / 2))).mono
        fun n hn => le_of_lt hn
    have hall := ((hmu 0).and (hmu 1)).and ((hmu 2).and (hmu 3))
    refine hall.mono fun n hn μ => ?_
    fin_cases μ
    · exact hn.1.1
    · exact hn.1.2
    · exact hn.2.1
    · exact hn.2.2
  refine squeeze_zero' (Eventually.of_forall fun n => mul_nonneg (by linarith) (abs_nonneg _))
    (hev_small.mono fun n hn => ?_) hupper
  have hvol := lorentzVolumeDensity_homotopy_bound hg hn
  rw [abs_of_pos (hh_pos n)] at hvol
  exact mul_le_mul_of_nonneg_left hvol (by linarith)

/-! ## Part 3: Analytic Jacobi Determinant Variation & Stage-Level `CoreFamily` Closure -/

/-- **Analytic Jacobi Determinant Derivative Formula (4D Diagonal Lorentzian Homotopy)**:
    Proves directly from `HasDerivAt` (not postulated as an algebraic identity) that along
    `g̃(t) = g + t · δg`, the derivative of `det g̃(t)` at `t = 0` equals
    `det(g) · ∑_μ (δg_μ / g_μ) = det(g) · tr(g⁻¹ δg)`. -/
theorem hasDerivAt_diagLorentzDet_homotopy
    {g δg : Fin 4 → ℝ} (hg : isStrictLorentzDiag g) :
    HasDerivAt (fun t => diagLorentzDet (fun μ => g μ + t * δg μ))
      (diagLorentzDet g * (δg 0 / g 0 + δg 1 / g 1 + δg 2 / g 2 + δg 3 / g 3)) 0 := by
  rcases hg with ⟨h0, h1, h2, h3⟩
  have hne0 : g 0 ≠ 0 := ne_of_lt h0
  have hne1 : g 1 ≠ 0 := ne_of_gt h1
  have hne2 : g 2 ≠ 0 := ne_of_gt h2
  have hne3 : g 3 ≠ 0 := ne_of_gt h3
  have hd : ∀ μ : Fin 4, HasDerivAt (fun t => g μ + t * δg μ) (δg μ) 0 := by
    intro μ
    simpa only [one_mul] using ((hasDerivAt_id (0 : ℝ)).mul_const (δg μ)).const_add (g μ)
  have hprod := (((hd 0).mul (hd 1)).mul (hd 2)).mul (hd 3)
  convert hprod using 1
  unfold diagLorentzDet
  simp only [Pi.mul_apply, zero_mul, add_zero]
  field_simp [hne0, hne1, hne2, hne3]

/-- **Analytic Volume-Element Variation `δ√(-det g) = (1/2) √(-det g) · tr(g⁻¹ δg)`**
    derived directly via `Real.hasDerivAt_sqrt` and the chain rule. -/
theorem hasDerivAt_sqrt_neg_diagLorentzDet_homotopy
    {g δg : Fin 4 → ℝ} (hg : isStrictLorentzDiag g) :
    HasDerivAt (fun t => Real.sqrt (-diagLorentzDet (fun μ => g μ + t * δg μ)))
      ((1 / 2 : ℝ) * Real.sqrt (-diagLorentzDet g) *
        (δg 0 / g 0 + δg 1 / g 1 + δg 2 / g 2 + δg 3 / g 3)) 0 := by
  have hdet_neg : diagLorentzDet g < 0 := isStrictLorentzDiag_det_neg hg
  have hpos : 0 < -diagLorentzDet g := by linarith
  have hneg_deriv := (hasDerivAt_diagLorentzDet_homotopy (δg := δg) hg).neg
  have hval0 : -diagLorentzDet (fun μ => g μ + (0 : ℝ) * δg μ) ≠ 0 := by
    simpa [diagLorentzDet] using ne_of_gt hpos
  have hsqrt := (Real.hasDerivAt_sqrt hval0).comp 0 hneg_deriv
  convert hsqrt using 1
  have h0eq : -diagLorentzDet (fun μ => g μ + (0 : ℝ) * δg μ) = -diagLorentzDet g := by
    simp [diagLorentzDet]
  rw [h0eq]
  have hsq_pos : 0 < Real.sqrt (-diagLorentzDet g) := Real.sqrt_pos.mpr hpos
  have hsq_ne : Real.sqrt (-diagLorentzDet g) ≠ 0 := ne_of_gt hsq_pos
  field_simp [hsq_ne]
  rw [Real.sq_sqrt (le_of_lt hpos)]
  ring

open D0.GRClosure
open D0.Condensed.SectionOperator

/-- Explicit `SectionOperator.RowReadout` (`p = 1`) from a degree-`r ≥ 1` Regge homotopy bound. -/
noncomputable def reggeRowReadout (s : Stage) (r : ℕ) (C h : ℝ)
    (hC : 0 ≤ C) (hh : 0 < h)
    (hres : ∀ v : s.V, ‖v‖ = 1 → |(s.normalized - s.pull) v| ≤ C * h ^ (r + 1)) :
    RowReadout s 1 where
  a := fun j => if j = 0 then h ^ (r + 1) else 0
  cut := 0
  budget := C
  nonnegative := hC
  tail := h ^ (r + 1)
  decay := tendsto_atTop_of_eventually_const (i₀ := 1) (fun j hj => by
    have hne : j ≠ 0 := by omega
    simp [hne])
  bound := fun j _ => by
    have hpos : 0 ≤ h ^ (r + 1) := by positivity
    by_cases hj : j = 0
    · simp only [hj, ↓reduceIte, abs_of_nonneg hpos, le_rfl]
    · simp only [hj, ↓reduceIte, abs_zero, hpos]
  read := fun v hv => by
    refine ⟨fun j => if j = 0 then C else 0, ?_, ?_⟩
    · intro N
      by_cases hN : N = 0
      · subst hN; simp [hC]
      · have h0 : 0 ∈ Finset.range N := Finset.mem_range.mpr (Nat.pos_of_ne_zero hN)
        rw [Finset.sum_eq_single 0 (fun j _ hj => by simp [hj]) (fun h => absurd h0 h)]
        simp only [↓reduceIte, Real.rpow_one, abs_of_nonneg hC, le_rfl]
    · have htsum : (∑' j : ℕ, (if j = 0 then h ^ (r + 1) else 0) *
          (if j = 0 then C else 0)) = C * h ^ (r + 1) := by
        rw [tsum_eq_single 0 (fun j hj => by simp [hj])]
        simp [mul_comm]
      simp only [Finset.range_zero, Finset.sum_empty, sub_zero]
      rw [htsum, abs_of_nonneg (mul_nonneg hC (by positivity))]
      exact hres v hv

/-- **Stage-Level Regge Homotopy → `CoreFamily.Work ∧ CoreFamily.Conclusion`** via
    `SectionOperator.sameFamily_of_row_error`. -/
theorem regge_homotopy_discharges_coreFamily_stage
    {E P : Type} (F : CoreFamily E P)
    (r : ℕ) (_hr : 1 ≤ r)
    (h : ℕ → ℝ) (hPos : ∀ n, 0 < h n) (hLim : Tendsto h atTop (𝓝 0))
    (C L_max : F.Tape → ℝ) (hC : ∀ t, 0 ≤ C t) (_hL : ∀ t, 0 ≤ L_max t)
    (hlift : ∀ t n, ‖(F.stage t n).lift‖ ≤ L_max t)
    (hgain : ∀ t n, 0 < (F.stage t n).gain)
    (hright : ∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (hres : ∀ t n (v : (F.stage t n).V), ‖v‖ = 1 →
      |((F.stage t n).normalized - (F.stage t n).pull) v| ≤ C t * (h n) ^ (r + 1))
    (hLimits : F.Limits) (hAdmission : F.Admission) :
    F.Work ∧ F.Conclusion := by
  let rr : ∀ t n, RowReadout (F.stage t n) 1 :=
    fun t n => reggeRowReadout (F.stage t n) r (C t) (h n) (hC t) (hPos n) (hres t n)
  have hrate : ∀ t, Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) *
      ((rr t n).tail * (rr t n).budget ^ (1 : ℝ)⁻¹)) atTop (𝓝 0) := by
    intro t
    have hpow : Tendsto (fun n => (h n) ^ (r + 1)) atTop (𝓝 0) := by
      have hp := hLim.pow (r + 1)
      rwa [zero_pow (Nat.succ_ne_zero r)] at hp
    have hmaj : Tendsto (fun n => ((1 + L_max t) * C t) * (h n) ^ (r + 1)) atTop (𝓝 0) := by
      simpa only [mul_zero] using hpow.const_mul ((1 + L_max t) * C t)
    refine squeeze_zero (fun n => ?_) (fun n => ?_) hmaj
    · dsimp [rr, reggeRowReadout]
      have h1 : 0 ≤ 1 + ‖(F.stage t n).lift‖ := by positivity
      have h2 : 0 ≤ (h n) ^ (r + 1) := by positivity [hPos n]
      have h3 : 0 ≤ (C t) ^ (1 : ℝ)⁻¹ := Real.rpow_nonneg (hC t) _
      exact mul_nonneg h1 (mul_nonneg h2 h3)
    · dsimp [rr, reggeRowReadout]
      rw [inv_one, Real.rpow_one]
      have h1 : 1 + ‖(F.stage t n).lift‖ ≤ 1 + L_max t := by linarith [hlift t n]
      have h2 : 0 ≤ (h n) ^ (r + 1) * C t := mul_nonneg (by positivity [hPos n]) (hC t)
      calc (1 + ‖(F.stage t n).lift‖) * ((h n) ^ (r + 1) * C t)
          ≤ (1 + L_max t) * ((h n) ^ (r + 1) * C t) := mul_le_mul_of_nonneg_right h1 h2
        _ = (1 + L_max t) * C t * (h n) ^ (r + 1) := by ring
  exact ⟨work_of_row_error zero_lt_one le_rfl hgain hright rr hrate,
    sameFamily_of_row_error zero_lt_one le_rfl hLimits hAdmission hgain hright rr hrate⟩

/-! ## Part 4: Analytic Einstein–Hilbert Variation & Nonlinear `O(h^{r+1})` Homotopy Bound -/

/-- **Analytic Inverse-Metric Variation (`δ(g^{μμ}) = -δg_{μμ} / g_{μμ}^2`)**:
    Proved directly via `HasDerivAt.inv` along the 4D diagonal Lorentzian homotopy
    `g̃_μ(t) = g_μ + t · δg_μ`. -/
theorem hasDerivAt_inv_diagLorentzMetric
    {g δg : Fin 4 → ℝ} (hg : isStrictLorentzDiag g) (μ : Fin 4) :
    HasDerivAt (fun t => (g μ + t * δg μ)⁻¹) (-(δg μ) / (g μ) ^ 2) 0 := by
  have hne : g μ ≠ 0 := by
    rcases hg with ⟨h0, h1, h2, h3⟩
    fin_cases μ
    · exact ne_of_lt h0
    · exact ne_of_gt h1
    · exact ne_of_gt h2
    · exact ne_of_gt h3
  have hd : HasDerivAt (fun t => g μ + t * δg μ) (δg μ) 0 := by
    simpa only [one_mul] using ((hasDerivAt_id (0 : ℝ)).mul_const (δg μ)).const_add (g μ)
  have hval : g μ + (0 : ℝ) * δg μ ≠ 0 := by simpa using hne
  have hinv := (hasDerivAt_inv hval).comp (0 : ℝ) hd
  convert hinv using 1
  simp only [zero_mul, add_zero]
  ring

/-- Concrete nonlinear 4D Einstein–Hilbert action density `L_EH(g, R, Λ) = √(-det g) · (R - 2 Λ)`. -/
noncomputable def einsteinHilbertDensity (g : Fin 4 → ℝ) (R Λ : ℝ) : ℝ :=
  lorentzVolumeDensity g * (R - 2 * Λ)

/-- **Analytic First Variation of the 4D Einstein–Hilbert Density**:
    Combines the analytic Jacobi volume-element variation (`hasDerivAt_sqrt_neg_diagLorentzDet_homotopy`)
    with the Palatini curvature variation (`δR = -∑_μ R_μ (δg_μ / g_μ^2) + divW`) via the product
    rule `HasDerivAt.mul`, deriving the exact Einstein + cosmological-constant variation
    `-√(-det g) ∑_μ (R_μ - (1/2) R g_μ + Λ g_μ) (δg_μ / g_μ^2) + √(-det g) · divW`. -/
theorem hasDerivAt_einsteinHilbertDensity_homotopy
    {g δg Ric : Fin 4 → ℝ} (hg : isStrictLorentzDiag g)
    {R_curve : ℝ → ℝ} {divW Λ : ℝ}
    (hR_deriv : HasDerivAt R_curve
      (-(Ric 0 * δg 0 / (g 0) ^ 2 + Ric 1 * δg 1 / (g 1) ^ 2 +
         Ric 2 * δg 2 / (g 2) ^ 2 + Ric 3 * δg 3 / (g 3) ^ 2) + divW) 0) :
    let R0 := R_curve 0
    HasDerivAt
      (fun t => einsteinHilbertDensity (fun μ => g μ + t * δg μ) (R_curve t) Λ)
      (-lorentzVolumeDensity g *
          ((Ric 0 - (1 / 2 : ℝ) * R0 * g 0 + Λ * g 0) * (δg 0 / (g 0) ^ 2) +
           (Ric 1 - (1 / 2 : ℝ) * R0 * g 1 + Λ * g 1) * (δg 1 / (g 1) ^ 2) +
           (Ric 2 - (1 / 2 : ℝ) * R0 * g 2 + Λ * g 2) * (δg 2 / (g 2) ^ 2) +
           (Ric 3 - (1 / 2 : ℝ) * R0 * g 3 + Λ * g 3) * (δg 3 / (g 3) ^ 2)) +
        lorentzVolumeDensity g * divW) 0 := by
  intro R0
  rcases hg with ⟨h0, h1, h2, h3⟩
  have hne0 : g 0 ≠ 0 := ne_of_lt h0
  have hne1 : g 1 ≠ 0 := ne_of_gt h1
  have hne2 : g 2 ≠ 0 := ne_of_gt h2
  have hne3 : g 3 ≠ 0 := ne_of_gt h3
  have hvol := hasDerivAt_sqrt_neg_diagLorentzDet_homotopy (δg := δg) ⟨h0, h1, h2, h3⟩
  have hRsub : HasDerivAt (fun t => R_curve t - 2 * Λ)
      (-(Ric 0 * δg 0 / (g 0) ^ 2 + Ric 1 * δg 1 / (g 1) ^ 2 +
         Ric 2 * δg 2 / (g 2) ^ 2 + Ric 3 * δg 3 / (g 3) ^ 2) + divW) 0 :=
    hR_deriv.sub_const (2 * Λ)
  have hprod := hvol.mul hRsub
  convert hprod using 1
  unfold lorentzVolumeDensity
  have hdet0 : diagLorentzDet (fun μ => g μ + (0 : ℝ) * δg μ) = diagLorentzDet g := by
    simp [diagLorentzDet]
  rw [hdet0]
  dsimp only [R0]
  field_simp [hne0, hne1, hne2, hne3]
  ring

/-- **Einstein Field Equations Equivalent to Analytic Stationarity of `L_EH + L_matter`**:
    For compactly supported variations (`divW = 0`) around any strict Lorentzian diagonal
    metric `g`, vanishing of the analytic first variation of `L_EH + L_matter` for all `δg`
    holds if and only if the diagonal Einstein equations
    `(R_μ - (1/2) R g_μ) + Λ g_μ = κ T_μ` hold for every `μ : Fin 4`. -/
theorem einsteinHilbert_stationarity_iff_diag_einstein
    {g Ric T : Fin 4 → ℝ} (hg : isStrictLorentzDiag g) (R0 Λ κ : ℝ) :
    (∀ δg : Fin 4 → ℝ,
      -lorentzVolumeDensity g *
          ((Ric 0 - (1 / 2 : ℝ) * R0 * g 0 + Λ * g 0) * (δg 0 / (g 0) ^ 2) +
           (Ric 1 - (1 / 2 : ℝ) * R0 * g 1 + Λ * g 1) * (δg 1 / (g 1) ^ 2) +
           (Ric 2 - (1 / 2 : ℝ) * R0 * g 2 + Λ * g 2) * (δg 2 / (g 2) ^ 2) +
           (Ric 3 - (1 / 2 : ℝ) * R0 * g 3 + Λ * g 3) * (δg 3 / (g 3) ^ 2)) +
        lorentzVolumeDensity g *
          (κ * T 0 * (δg 0 / (g 0) ^ 2) + κ * T 1 * (δg 1 / (g 1) ^ 2) +
           κ * T 2 * (δg 2 / (g 2) ^ 2) + κ * T 3 * (δg 3 / (g 3) ^ 2)) = 0) ↔
    ∀ μ : Fin 4, (Ric μ - (1 / 2 : ℝ) * R0 * g μ) + Λ * g μ = κ * T μ := by
  have hvol_pos : 0 < lorentzVolumeDensity g := by
    unfold lorentzVolumeDensity
    exact Real.sqrt_pos.mpr (by linarith [isStrictLorentzDiag_det_neg hg])
  have hvol_ne : lorentzVolumeDensity g ≠ 0 := ne_of_gt hvol_pos
  rcases hg with ⟨h0, h1, h2, h3⟩
  have hne0 : (g 0) ^ 2 ≠ 0 := pow_ne_zero 2 (ne_of_lt h0)
  have hne1 : (g 1) ^ 2 ≠ 0 := pow_ne_zero 2 (ne_of_gt h1)
  have hne2 : (g 2) ^ 2 ≠ 0 := pow_ne_zero 2 (ne_of_gt h2)
  have hne3 : (g 3) ^ 2 ≠ 0 := pow_ne_zero 2 (ne_of_gt h3)
  constructor
  · intro hstat μ
    fin_cases μ
    · have htest := hstat (fun ν => if ν = 0 then (g 0) ^ 2 else 0)
      simp only [Fin.isValue, ↓reduceIte, Fin.reduceEq, zero_div, add_zero,
        mul_zero, div_self hne0, mul_one] at htest
      change (Ric 0 - 1 / 2 * R0 * g 0) + Λ * g 0 = κ * T 0
      nlinarith
    · have htest := hstat (fun ν => if ν = 1 then (g 1) ^ 2 else 0)
      simp only [Fin.isValue, ↓reduceIte, Fin.reduceEq, zero_div, add_zero, zero_add,
        mul_zero, div_self hne1, mul_one] at htest
      change (Ric 1 - 1 / 2 * R0 * g 1) + Λ * g 1 = κ * T 1
      nlinarith
    · have htest := hstat (fun ν => if ν = 2 then (g 2) ^ 2 else 0)
      simp only [Fin.isValue, ↓reduceIte, Fin.reduceEq, zero_div, add_zero, zero_add,
        mul_zero, div_self hne2, mul_one] at htest
      change (Ric 2 - 1 / 2 * R0 * g 2) + Λ * g 2 = κ * T 2
      nlinarith
    · have htest := hstat (fun ν => if ν = 3 then (g 3) ^ 2 else 0)
      simp only [Fin.isValue, ↓reduceIte, Fin.reduceEq, zero_div, add_zero, zero_add,
        mul_zero, div_self hne3, mul_one] at htest
      change (Ric 3 - 1 / 2 * R0 * g 3) + Λ * g 3 = κ * T 3
      nlinarith
  · intro heq δg
    have e0 := heq 0
    have e1 := heq 1
    have e2 := heq 2
    have e3 := heq 3
    rw [e0, e1, e2, e3]
    ring

/-- **Nonlinear `O(h^{r+1})` MVT Homotopy Bound for the 4D Einstein–Hilbert Density**:
    Combines `lorentzVolumeDensity_homotopy_bound` with the `O(h^{r+1})` scalar curvature
    discrepancy `|R_h - R| ≤ C_R |h|^{r+1}` to prove an explicit nonlinear `O(h^{r+1})`
    error bound for `√(-det g_h)(R_h - 2 Λ) - √(-det g)(R - 2 Λ)`. -/
theorem einsteinHilbertDensity_homotopy_bound
    {g δg : Fin 4 → ℝ} {h R R_h Λ C_R : ℝ} {r : ℕ}
    (hg : isStrictLorentzDiag g)
    (hsmall : ∀ μ : Fin 4, |h ^ (r + 1) * δg μ| ≤ |g μ| / 2)
    (hR_bound : |R_h - R| ≤ C_R * |h| ^ (r + 1)) :
    let g_h := fun ν => g ν + h ^ (r + 1) * δg ν
    let M_vol := 27 * (|g 0| * |g 1| * |g 2| * |g 3|) *
      (|δg 0| / |g 0| + |δg 1| / |g 1| + |δg 2| / |g 2| + |δg 3| / |g 3|) /
      (4 * Real.sqrt (-diagLorentzDet g))
    |einsteinHilbertDensity g_h R_h Λ - einsteinHilbertDensity g R Λ| ≤
      ((9 / 4 : ℝ) * lorentzVolumeDensity g * C_R + M_vol * |R - 2 * Λ|) * |h| ^ (r + 1) := by
  intro g_h M_vol
  have hvol_bound := lorentzVolumeDensity_homotopy_bound hg hsmall
  have hgu_pos : ∀ μ : Fin 4, 0 < |g μ| := by
    intro μ
    rcases hg with ⟨h0, h1, h2, h3⟩
    fin_cases μ
    · exact abs_pos.mpr (ne_of_lt h0)
    · exact abs_pos.mpr (ne_of_gt h1)
    · exact abs_pos.mpr (ne_of_gt h2)
    · exact abs_pos.mpr (ne_of_gt h3)
  have hdet_pos : 0 < -diagLorentzDet g := by linarith [isStrictLorentzDiag_det_neg hg]
  have hdet_abs : -diagLorentzDet g = |g 0| * |g 1| * |g 2| * |g 3| := by
    rcases hg with ⟨h0, h1, h2, h3⟩
    unfold diagLorentzDet
    rw [abs_of_neg h0, abs_of_pos h1, abs_of_pos h2, abs_of_pos h3]
    ring
  have hgh_ub : ∀ μ : Fin 4, |g_h μ| ≤ 3 * |g μ| / 2 := by
    intro μ
    dsimp only [g_h]
    linarith [abs_add_le (g μ) (h ^ (r + 1) * δg μ), hsmall μ]
  have hstrict : ∀ μ : Fin 4, |h ^ (r + 1) * δg μ| < |g μ| := fun μ => by
    linarith [hsmall μ, hgu_pos μ]
  have hdet_gh_neg : diagLorentzDet g_h < 0 := by
    have h1 := (reggeHomotopy_preserves_lorentz_det hg (by norm_num : (0 : ℝ) ≤ 1) le_rfl hstrict).2
    have heq : reggeHomotopy g g_h 1 = g_h := (reggeHomotopy_endpoints g g_h).2
    rwa [heq] at h1
  have hdet_gh_ub : -diagLorentzDet g_h ≤ (81 / 16 : ℝ) * (-diagLorentzDet g) := by
    have hpos_gh : 0 < -diagLorentzDet g_h := by linarith
    have habs_gh : -diagLorentzDet g_h = |g_h 0| * |g_h 1| * |g_h 2| * |g_h 3| := by
      have h1 : |-diagLorentzDet g_h| = -diagLorentzDet g_h := abs_of_pos hpos_gh
      rw [← h1]
      unfold diagLorentzDet
      rw [abs_neg, abs_mul, abs_mul, abs_mul]
    rw [habs_gh, hdet_abs]
    have b0 := hgh_ub 0
    have b1 := hgh_ub 1
    have b2 := hgh_ub 2
    have b3 := hgh_ub 3
    have m01 : |g_h 0| * |g_h 1| ≤ (3 * |g 0| / 2) * (3 * |g 1| / 2) :=
      mul_le_mul b0 b1 (abs_nonneg _) (by positivity)
    have m23 : |g_h 2| * |g_h 3| ≤ (3 * |g 2| / 2) * (3 * |g 3| / 2) :=
      mul_le_mul b2 b3 (abs_nonneg _) (by positivity)
    have m0123 := mul_le_mul m01 m23 (mul_nonneg (abs_nonneg _) (abs_nonneg _)) (by positivity)
    linarith
  have hvol_gh_ub : lorentzVolumeDensity g_h ≤ (9 / 4 : ℝ) * lorentzVolumeDensity g := by
    unfold lorentzVolumeDensity
    have hsq := Real.sqrt_le_sqrt hdet_gh_ub
    rw [Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ 81 / 16)] at hsq
    have h81 : Real.sqrt (81 / 16 : ℝ) = 9 / 4 := by
      rw [show (81 / 16 : ℝ) = (9 / 4) ^ 2 by norm_num, Real.sqrt_sq (by norm_num : (0 : ℝ) ≤ 9 / 4)]
    rwa [h81] at hsq
  have hvol_gh_nonneg : 0 ≤ lorentzVolumeDensity g_h := Real.sqrt_nonneg _
  have hsplit : einsteinHilbertDensity g_h R_h Λ - einsteinHilbertDensity g R Λ =
      lorentzVolumeDensity g_h * (R_h - R) +
      (lorentzVolumeDensity g_h - lorentzVolumeDensity g) * (R - 2 * Λ) := by
    unfold einsteinHilbertDensity
    ring
  rw [hsplit]
  have htri := abs_add_le (lorentzVolumeDensity g_h * (R_h - R))
    ((lorentzVolumeDensity g_h - lorentzVolumeDensity g) * (R - 2 * Λ))
  have ht1 : |lorentzVolumeDensity g_h * (R_h - R)| ≤
      (9 / 4 : ℝ) * lorentzVolumeDensity g * C_R * |h| ^ (r + 1) := by
    rw [abs_mul, abs_of_nonneg hvol_gh_nonneg]
    calc lorentzVolumeDensity g_h * |R_h - R|
        ≤ ((9 / 4 : ℝ) * lorentzVolumeDensity g) * (C_R * |h| ^ (r + 1)) :=
          mul_le_mul hvol_gh_ub hR_bound (abs_nonneg _) (by positivity [Real.sqrt_nonneg (-diagLorentzDet g)])
      _ = (9 / 4 : ℝ) * lorentzVolumeDensity g * C_R * |h| ^ (r + 1) := by ring
  have ht2 : |(lorentzVolumeDensity g_h - lorentzVolumeDensity g) * (R - 2 * Λ)| ≤
      M_vol * |R - 2 * Λ| * |h| ^ (r + 1) := by
    rw [abs_mul]
    calc |lorentzVolumeDensity g_h - lorentzVolumeDensity g| * |R - 2 * Λ|
        ≤ (M_vol * |h| ^ (r + 1)) * |R - 2 * Λ| :=
          mul_le_mul_of_nonneg_right hvol_bound (abs_nonneg _)
      _ = M_vol * |R - 2 * Λ| * |h| ^ (r + 1) := by ring
  linarith


/-!
## Part 4b: General Non-Diagonal `n × n` & 4D Matrix Jacobi Formula and Analytic Einstein–Hilbert Variation
-/

/-- Product-rule derivative at `t = 0` for any finite product of affine functions `a i + t * b i`. -/
private lemma hasDerivAt_finset_prod_linear {ι : Type*} [DecidableEq ι]
    (s : Finset ι) (a b : ι → ℝ) :
    HasDerivAt (fun t : ℝ => ∏ i ∈ s, (a i + t * b i))
      (∑ i ∈ s, b i * ∏ j ∈ s.erase i, a j) 0 := by
  induction s using Finset.induction_on with
  | empty =>
    simpa using hasDerivAt_const (0 : ℝ) (1 : ℝ)
  | @insert k s hk ih =>
    have hk_deriv : HasDerivAt (fun t : ℝ => a k + t * b k) (b k) 0 := by
      have h1 : HasDerivAt (fun t : ℝ => a k + t * b k) (0 + (1 * b k)) 0 :=
        (hasDerivAt_const (0 : ℝ) (a k)).add ((hasDerivAt_id (0 : ℝ)).mul_const (b k))
      simpa using h1
    have hmul := hk_deriv.mul ih
    have hfun : (fun t : ℝ => ∏ i ∈ insert k s, (a i + t * b i)) =
        (fun t : ℝ => (a k + t * b k) * ∏ i ∈ s, (a i + t * b i)) := by
      funext t
      exact Finset.prod_insert hk
    rw [hfun]
    convert hmul using 1
    simp only [zero_mul, add_zero]
    rw [Finset.sum_insert hk, Finset.erase_insert hk, Finset.mul_sum]
    congr 1
    refine Finset.sum_congr rfl fun i hi => ?_
    have hne : i ≠ k := fun h => hk (h ▸ hi)
    have herase : (insert k s).erase i = insert k (s.erase i) := Finset.erase_insert_of_ne hne.symm
    rw [herase, Finset.prod_insert (fun hmem => hk (Finset.mem_of_mem_erase hmem))]
    ring

/-- Expansion of `(A.updateRow r v).det` as `∑ k, v k * A.adjugate k r` via multilinearity
    and `Matrix.adjugate_apply`. -/
private lemma det_updateRow_eq_sum_adjugate {n : Type*} [DecidableEq n] [Fintype n]
    (A : Matrix n n ℝ) (r : n) (v : n → ℝ) :
    (A.updateRow r v).det = ∑ k : n, v k * A.adjugate k r := by
  have hv : v = ∑ k : n, v k • Pi.single k (1 : ℝ) := by
    funext j
    simp [Finset.sum_apply, Pi.single_apply]
  have hlin : ∀ (s : Finset n),
      (A.updateRow r (∑ k ∈ s, v k • Pi.single k (1 : ℝ))).det =
        ∑ k ∈ s, v k * (A.updateRow r (Pi.single k (1 : ℝ))).det := by
    intro s
    induction s using Finset.induction_on with
    | empty =>
      simp only [Finset.sum_empty]
      exact Matrix.det_eq_zero_of_row_eq_zero r (by simp)
    | @insert k s hk ih =>
      rw [Finset.sum_insert hk, Matrix.det_updateRow_add, Matrix.det_updateRow_smul, ih,
          Finset.sum_insert hk]
  conv_lhs => rw [hv]
  rw [hlin Finset.univ]
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [Matrix.adjugate_apply]

/-- **General Non-Diagonal `n × n` Analytic Jacobi Formula**:
    For **every** `n × n` real matrix `g` and perturbation `δg` (with no diagonal assumption),
    the exact calculus derivative of `t ↦ det(g + t • δg)` at `t = 0` equals
    `Matrix.trace (g.adjugate * δg)`. -/
theorem hasDerivAt_det_linear {n : Type*} [DecidableEq n] [Fintype n]
    (g δg : Matrix n n ℝ) :
    HasDerivAt (fun t : ℝ => (g + t • δg).det) (Matrix.trace (g.adjugate * δg)) 0 := by
  have hdet_eq : (fun t : ℝ => (g + t • δg).det) =
      fun t : ℝ => ∑ σ : Equiv.Perm n,
        (Equiv.Perm.sign σ : ℝ) * ∏ i : n, (g (σ i) i + t * δg (σ i) i) := by
    funext t
    rw [Matrix.det_apply]
    refine Finset.sum_congr rfl fun σ _ => ?_
    simp only [Units.smul_def, zsmul_eq_mul, Matrix.add_apply, Matrix.smul_apply,
      smul_eq_mul]
  rw [hdet_eq]
  have hterm : ∀ σ : Equiv.Perm n,
      HasDerivAt
        (fun t : ℝ => (Equiv.Perm.sign σ : ℝ) * ∏ i : n, (g (σ i) i + t * δg (σ i) i))
        ((Equiv.Perm.sign σ : ℝ) *
          ∑ i : n, δg (σ i) i * ∏ j ∈ Finset.univ.erase i, g (σ j) j) 0 := by
    intro σ
    exact (hasDerivAt_finset_prod_linear Finset.univ (fun i => g (σ i) i) (fun i => δg (σ i) i)).const_mul _
  have hsum : HasDerivAt (fun t : ℝ => ∑ σ : Equiv.Perm n, (Equiv.Perm.sign σ : ℝ) * ∏ i : n, (g (σ i) i + t * δg (σ i) i))
      (∑ σ : Equiv.Perm n, (Equiv.Perm.sign σ : ℝ) * ∑ i : n, δg (σ i) i * ∏ j ∈ Finset.univ.erase i, g (σ j) j) 0 := by
    have hfun : (∑ σ : Equiv.Perm n, fun t : ℝ => (Equiv.Perm.sign σ : ℝ) * ∏ i : n, (g (σ i) i + t * δg (σ i) i)) =
        (fun t : ℝ => ∑ σ : Equiv.Perm n, (Equiv.Perm.sign σ : ℝ) * ∏ i : n, (g (σ i) i + t * δg (σ i) i)) := by
      funext t; simp [Finset.sum_apply]
    rw [← hfun]
    exact HasDerivAt.sum fun σ _ => hterm σ
  convert hsum using 1
  -- Rewrite the sum into `∑ r, (g.updateRow r (δg r)).det` and apply `det_updateRow_eq_sum_adjugate`
  have hcol : (∑ σ : Equiv.Perm n, (Equiv.Perm.sign σ : ℝ) *
      ∑ i : n, δg (σ i) i * ∏ j ∈ Finset.univ.erase i, g (σ j) j) =
      ∑ r : n, (g.updateRow r (δg r)).det := by
    have hreidx : ∀ σ : Equiv.Perm n,
        (∑ i : n, δg (σ i) i * ∏ j ∈ Finset.univ.erase i, g (σ j) j) =
        ∑ r : n, δg r (σ.symm r) * ∏ j ∈ Finset.univ.erase (σ.symm r), g (σ j) j := by
      intro σ
      refine Fintype.sum_equiv σ _ _ fun i => ?_
      simp
    simp_rw [hreidx, Finset.mul_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun r _ => ?_
    rw [Matrix.det_apply]
    refine Finset.sum_congr rfl fun σ _ => ?_
    simp only [Units.smul_def, zsmul_eq_mul]
    congr 1
    rw [← Finset.mul_prod_erase Finset.univ (fun j => (g.updateRow r (δg r)) (σ j) j)
      (Finset.mem_univ (σ.symm r))]
    have hhead : (g.updateRow r (δg r)) (σ (σ.symm r)) (σ.symm r) = δg r (σ.symm r) := by
      simp [Matrix.updateRow_self]
    rw [hhead]
    congr 1
    refine Finset.prod_congr rfl fun j hj => ?_
    have hne : σ j ≠ r := by
      intro heq
      have : j = σ.symm r := by rw [← heq]; simp
      exact (Finset.mem_erase.mp hj).1 this
    simp [Matrix.updateRow_ne hne]
  rw [hcol]
  simp_rw [det_updateRow_eq_sum_adjugate]
  rw [Finset.sum_comm]
  unfold Matrix.trace Matrix.diag
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [Matrix.mul_apply]
  refine Finset.sum_congr rfl fun r _ => by ring

/-- For any invertible non-diagonal `n × n` matrix `g` (`g.det ≠ 0`),
    `Matrix.trace (g.adjugate * δg) = g.det * Matrix.trace (g⁻¹ * δg)`. -/
theorem trace_adjugate_mul_eq_det_mul_trace_inv {n : Type*} [DecidableEq n] [Fintype n]
    (g δg : Matrix n n ℝ) (hdet : g.det ≠ 0) :
    Matrix.trace (g.adjugate * δg) = g.det * Matrix.trace (g⁻¹ * δg) := by
  have hadj : g.adjugate = g.det • g⁻¹ := by
    have hinv : g⁻¹ = g.det⁻¹ • g.adjugate := by rw [Matrix.inv_def, Ring.inverse_eq_inv']
    rw [hinv, smul_smul, mul_inv_cancel₀ hdet, one_smul]
  rw [hadj, Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul]

/-- **Non-Diagonal 4D Analytic Volume-Element Variation (`δ√(-det g) = (1/2) √(-det g) tr(g⁻¹ δg)`)**:
    For **every** non-diagonal `4 × 4` Lorentzian metric `g` with `g.det < 0` and **every**
    perturbation `δg : Matrix (Fin 4) (Fin 4) ℝ`, the exact calculus derivative of
    `t ↦ √(-det(g + t • δg))` at `t = 0` equals `(1 / 2) * √(-g.det) * tr(g⁻¹ * δg)`. -/
theorem hasDerivAt_lorentz_sqrt_neg_det_fin4
    (g δg : Matrix (Fin 4) (Fin 4) ℝ) (hneg : g.det < 0) :
    HasDerivAt (fun t : ℝ => Real.sqrt (-(g + t • δg).det))
      ((1 / 2 : ℝ) * Real.sqrt (-g.det) * Matrix.trace (g⁻¹ * δg)) 0 := by
  have hdet_ne : g.det ≠ 0 := ne_of_lt hneg
  have hneg_pos : 0 < -g.det := by linarith
  have hneg_ne : -g.det ≠ 0 := ne_of_gt hneg_pos
  have hdet_d : HasDerivAt (fun t : ℝ => -(g + t • δg).det) (-Matrix.trace (g.adjugate * δg)) 0 :=
    (hasDerivAt_det_linear g δg).neg
  have h0 : -(g + (0 : ℝ) • δg).det = -g.det := by simp
  have hsqrt := (Real.hasDerivAt_sqrt (by rwa [h0])).comp 0 hdet_d
  convert hsqrt using 1
  rw [h0, trace_adjugate_mul_eq_det_mul_trace_inv g δg hdet_ne]
  have hsq : Real.sqrt (-g.det) ^ 2 = -g.det := Real.sq_sqrt (le_of_lt hneg_pos)
  have hsqrt_ne : Real.sqrt (-g.det) ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr hneg_pos)
  field_simp [hsqrt_ne]
  rw [hsq]
  ring

/-- **Analytic 4D Einstein–Hilbert + `Λ` Action Variation from `HasDerivAt`**:
    For any non-diagonal `4 × 4` Lorentzian metric `g` (`g.det < 0`), any perturbation `δg`,
    and any differentiable scalar curvature family `R : ℝ → ℝ` whose variation at `t = 0`
    equals `Matrix.trace (Ric * (-g⁻¹ * δg * g⁻¹))` (Palatini identity modulo boundary term),
    the exact calculus derivative of the Einstein–Hilbert + `Λ` Lagrangian density
    `t ↦ √(-det(g + t • δg)) * (R t - 2 * Λ)` at `t = 0` equals
    `√(-g.det) * tr((Ric - (1/2) * R 0 • g + Λ • g) * (-g⁻¹ * δg * g⁻¹))`. -/
theorem hasDerivAt_einstein_hilbert_action_fin4
    (g δg Ric : Matrix (Fin 4) (Fin 4) ℝ) (hneg : g.det < 0)
    (R : ℝ → ℝ) (Λ : ℝ)
    (hR : HasDerivAt R (Matrix.trace (Ric * (-g⁻¹ * δg * g⁻¹))) 0) :
    HasDerivAt (fun t : ℝ => Real.sqrt (-(g + t • δg).det) * (R t - 2 * Λ))
      (Real.sqrt (-g.det) *
        Matrix.trace ((Ric - ((1 / 2 : ℝ) * R 0) • g + Λ • g) * (-g⁻¹ * δg * g⁻¹))) 0 := by
  have hvol := hasDerivAt_lorentz_sqrt_neg_det_fin4 g δg hneg
  have hRsub : HasDerivAt (fun t : ℝ => R t - 2 * Λ) (Matrix.trace (Ric * (-g⁻¹ * δg * g⁻¹))) 0 := by
    simpa using hR.sub_const (2 * Λ)
  have hprod := hvol.mul hRsub
  have h0 : Real.sqrt (-(g + (0 : ℝ) • δg).det) = Real.sqrt (-g.det) := by simp
  have hginv : g * g⁻¹ = 1 := Matrix.mul_nonsing_inv g (isUnit_iff_ne_zero.mpr (ne_of_lt hneg))
  have htr_g : Matrix.trace (g * (-g⁻¹ * δg * g⁻¹)) = -Matrix.trace (g⁻¹ * δg) := by
    have hmul : g * (-g⁻¹ * δg * g⁻¹) = -(δg * g⁻¹) := by
      calc g * (-g⁻¹ * δg * g⁻¹)
          = -((g * g⁻¹) * (δg * g⁻¹)) := by noncomm_ring
        _ = -(δg * g⁻¹) := by rw [hginv, Matrix.one_mul]
    rw [hmul, Matrix.trace_neg, Matrix.trace_mul_comm δg g⁻¹]
  convert hprod using 1
  rw [h0]
  have hlin : Matrix.trace ((Ric - ((1 / 2 : ℝ) * R 0) • g + Λ • g) * (-g⁻¹ * δg * g⁻¹)) =
      Matrix.trace (Ric * (-g⁻¹ * δg * g⁻¹)) + (1 / 2 : ℝ) * (R 0 - 2 * Λ) * Matrix.trace (g⁻¹ * δg) := by
    rw [Matrix.add_mul, Matrix.sub_mul, Matrix.trace_add, Matrix.trace_sub,
        Matrix.smul_mul, Matrix.smul_mul, Matrix.trace_smul, Matrix.trace_smul,
        smul_eq_mul, smul_eq_mul, htr_g]
    ring
  rw [hlin]
  ring

/-!
## Part 5: General Non-Diagonal `n × n` Inverse-Metric Derivative, Palatini Trace Decomposition & Full 10-Component Tensor Einstein Equations
-/

/-- **General Non-Diagonal `n × n` Analytic Inverse-Metric Derivative**:
    For **any** invertible `n × n` real matrix `g` (`g.det ≠ 0`) and any perturbation `δg`,
    the exact calculus derivative of `t ↦ (g + t • δg)⁻¹ i j` at `t = 0` equals
    `(-g⁻¹ * δg * g⁻¹) i j`, derived directly from `HasDerivAt` and `(g + t • δg) * (g + t • δg)⁻¹ = 1`. -/
theorem hasDerivAt_inv_matrix_linear {n : Type*} [DecidableEq n] [Fintype n]
    (g δg : Matrix n n ℝ) (hdet : g.det ≠ 0) (i j : n) :
    HasDerivAt (fun t : ℝ => (g + t • δg)⁻¹ i j) ((-g⁻¹ * δg * g⁻¹) i j) 0 := by
  have hdet0 : (g + (0 : ℝ) • δg).det ≠ 0 := by simpa using hdet
  have hdet_deriv : HasDerivAt (fun t : ℝ => (g + t • δg).det) (Matrix.trace (g.adjugate * δg)) 0 :=
    hasDerivAt_det_linear g δg
  have hdet_inv_diff : DifferentiableAt ℝ (fun t : ℝ => ((g + t • δg).det)⁻¹) 0 :=
    ((hasDerivAt_inv hdet0).comp (0 : ℝ) hdet_deriv).differentiableAt
  have hadj_diff : ∀ p q : n, DifferentiableAt ℝ (fun t : ℝ => (g + t • δg).adjugate p q) 0 := by
    intro p q
    have hfun : (fun t : ℝ => (g + t • δg).adjugate p q) =
        fun t : ℝ => (g.updateRow q (Pi.single p 1) + t • δg.updateRow q 0).det := by
      funext t
      rw [Matrix.adjugate_apply]
      congr 1
      ext a b
      by_cases ha : a = q
      · subst ha
        simp [Matrix.updateRow_self]
      · simp [Matrix.updateRow_ne ha]
    rw [hfun]
    exact (hasDerivAt_det_linear (g.updateRow q (Pi.single p 1)) (δg.updateRow q 0)).differentiableAt
  have hinv_diff : ∀ p q : n, DifferentiableAt ℝ (fun t : ℝ => (g + t • δg)⁻¹ p q) 0 := by
    intro p q
    have hfun : (fun t : ℝ => (g + t • δg)⁻¹ p q) =
        fun t : ℝ => ((g + t • δg).det)⁻¹ * (g + t • δg).adjugate p q := by
      funext t
      rw [Matrix.inv_def, Ring.inverse_eq_inv', Matrix.smul_apply, smul_eq_mul]
    rw [hfun]
    exact hdet_inv_diff.mul (hadj_diff p q)
  let D : Matrix n n ℝ := fun p q => deriv (fun t : ℝ => (g + t • δg)⁻¹ p q) 0
  have hD : ∀ p q : n, HasDerivAt (fun t : ℝ => (g + t • δg)⁻¹ p q) (D p q) 0 :=
    fun p q => (hinv_diff p q).hasDerivAt
  have hev_det : ∀ᶠ t in 𝓝 (0 : ℝ), (g + t • δg).det ≠ 0 :=
    hdet_deriv.continuousAt.eventually_ne hdet0
  have hprod_zero : δg * g⁻¹ + g * D = 0 := by
    ext a b
    have hev_eq : (fun t : ℝ => ∑ k : n, (g + t • δg) a k * (g + t • δg)⁻¹ k b) =ᶠ[𝓝 (0 : ℝ)]
        fun _ : ℝ => (1 : Matrix n n ℝ) a b := by
      refine hev_det.mono fun t ht => ?_
      have hmul : (g + t • δg) * (g + t • δg)⁻¹ = 1 :=
        Matrix.mul_nonsing_inv (g + t • δg) (isUnit_iff_ne_zero.mpr ht)
      have hentry := congrArg (fun M : Matrix n n ℝ => M a b) hmul
      simpa [Matrix.mul_apply] using hentry
    have hterm : ∀ k : n,
        HasDerivAt (fun t : ℝ => (g + t • δg) a k * (g + t • δg)⁻¹ k b)
          (δg a k * g⁻¹ k b + g a k * D k b) 0 := by
      intro k
      have hlin : HasDerivAt (fun t : ℝ => (g + t • δg) a k) (δg a k) 0 := by
        have h1 : HasDerivAt (fun t : ℝ => g a k + t * δg a k) (0 + (1 * δg a k)) 0 :=
          (hasDerivAt_const (0 : ℝ) (g a k)).add ((hasDerivAt_id (0 : ℝ)).mul_const (δg a k))
        simpa [Matrix.add_apply, Matrix.smul_apply, smul_eq_mul] using h1
      have hmul := hlin.mul (hD k b)
      simpa [Matrix.add_apply, Matrix.smul_apply, smul_eq_mul, zero_mul, add_zero] using hmul
    have hlhs : HasDerivAt (fun t : ℝ => ∑ k : n, (g + t • δg) a k * (g + t • δg)⁻¹ k b)
        (∑ k : n, (δg a k * g⁻¹ k b + g a k * D k b)) 0 :=
      HasDerivAt.fun_sum (u := Finset.univ) fun k _ => hterm k
    have hrhs : HasDerivAt (fun t : ℝ => ∑ k : n, (g + t • δg) a k * (g + t • δg)⁻¹ k b) 0 0 :=
      (hasDerivAt_const (0 : ℝ) ((1 : Matrix n n ℝ) a b)).congr_of_eventuallyEq hev_eq
    have heq := hlhs.unique hrhs
    simp only [Matrix.add_apply, Matrix.mul_apply, Matrix.zero_apply]
    rw [← Finset.sum_add_distrib]
    exact heq
  have hDeq : D = -g⁻¹ * δg * g⁻¹ := by
    have hinv_l : g⁻¹ * g = 1 := Matrix.nonsing_inv_mul g (isUnit_iff_ne_zero.mpr hdet)
    have h1 : g⁻¹ * (δg * g⁻¹ + g * D) = 0 := by rw [hprod_zero, Matrix.mul_zero]
    rw [Matrix.mul_add, ← Matrix.mul_assoc g⁻¹ g D, hinv_l, Matrix.one_mul] at h1
    have h2 : D = -(g⁻¹ * (δg * g⁻¹)) := eq_neg_of_add_eq_zero_right h1
    rw [h2, ← Matrix.mul_assoc, Matrix.neg_mul, Matrix.neg_mul]
  simpa [hDeq] using hD i j

/-- **Analytic Non-Diagonal Palatini Curvature Trace Decomposition**:
    For any invertible `n × n` metric `g` (`g.det ≠ 0`), any perturbation `δg`, and any
    differentiable Ricci tensor family `Ric_curve : ℝ → Matrix n n ℝ` with entrywise
    derivative `δRic` at `t = 0`, the exact calculus derivative of `t ↦ tr((g + t • δg)⁻¹ * Ric(t))`
    at `t = 0` equals `tr((-g⁻¹ * δg * g⁻¹) * Ric(0)) + tr(g⁻¹ * δRic)`. -/
theorem hasDerivAt_trace_inv_mul_ricci {n : Type*} [DecidableEq n] [Fintype n]
    (g δg : Matrix n n ℝ) (hdet : g.det ≠ 0)
    (Ric_curve : ℝ → Matrix n n ℝ) (δRic : Matrix n n ℝ)
    (hRic : ∀ i j : n, HasDerivAt (fun t : ℝ => Ric_curve t i j) (δRic i j) 0) :
    HasDerivAt (fun t : ℝ => Matrix.trace ((g + t • δg)⁻¹ * Ric_curve t))
      (Matrix.trace ((-g⁻¹ * δg * g⁻¹) * Ric_curve 0) + Matrix.trace (g⁻¹ * δRic)) 0 := by
  have hfun : (fun t : ℝ => Matrix.trace ((g + t • δg)⁻¹ * Ric_curve t)) =
      fun t : ℝ => ∑ i : n, ∑ j : n, (g + t • δg)⁻¹ i j * Ric_curve t j i := by
    funext t
    simp [Matrix.trace, Matrix.diag, Matrix.mul_apply]
  rw [hfun]
  have hinner : ∀ i : n,
      HasDerivAt (fun t : ℝ => ∑ j : n, (g + t • δg)⁻¹ i j * Ric_curve t j i)
        (∑ j : n, ((-g⁻¹ * δg * g⁻¹) i j * Ric_curve 0 j i + g⁻¹ i j * δRic j i)) 0 := by
    intro i
    refine HasDerivAt.fun_sum (u := Finset.univ) fun j _ => ?_
    have hmul := (hasDerivAt_inv_matrix_linear g δg hdet i j).mul (hRic j i)
    simpa [zero_smul, add_zero] using hmul
  have houter := HasDerivAt.fun_sum (u := Finset.univ) fun i _ => hinner i
  convert houter using 1
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply]
  simp_rw [Finset.sum_add_distrib]

/-- **Full Non-Diagonal 10-Component Tensor Einstein Field Equations from Analytic Stationarity**:
    For **every** symmetric non-diagonal `4 × 4` Lorentzian metric `g` (`g.IsSymm`, `g.det < 0`)
    and symmetric `Ric`, `T`, vanishing of the analytic Einstein–Hilbert + matter first variation
    for all symmetric metric perturbations `δg` holds **if and only if** the full 10-component
    tensor Einstein field equations `Ric - (1/2) R₀ g + Λ g = κ T` hold. -/
theorem einstein_hilbert_stationarity_iff_tensor_einstein_fin4
    (g Ric T : Matrix (Fin 4) (Fin 4) ℝ)
    (hg_symm : g.IsSymm) (hneg : g.det < 0)
    (hRic_symm : Ric.IsSymm) (hT_symm : T.IsSymm)
    (R0 Λ κ : ℝ) :
    (∀ δg : Matrix (Fin 4) (Fin 4) ℝ, δg.IsSymm →
      Real.sqrt (-g.det) *
        Matrix.trace ((Ric - ((1 / 2 : ℝ) * R0) • g + Λ • g - κ • T) * (-g⁻¹ * δg * g⁻¹)) = 0) ↔
    Ric - ((1 / 2 : ℝ) * R0) • g + Λ • g = κ • T := by
  have hdet_ne : g.det ≠ 0 := ne_of_lt hneg
  have hsqrt_pos : 0 < Real.sqrt (-g.det) := Real.sqrt_pos.mpr (by linarith)
  have hsqrt_ne : Real.sqrt (-g.det) ≠ 0 := ne_of_gt hsqrt_pos
  have hginv_l : g⁻¹ * g = 1 := Matrix.nonsing_inv_mul g (isUnit_iff_ne_zero.mpr hdet_ne)
  have hginv_r : g * g⁻¹ = 1 := Matrix.mul_nonsing_inv g (isUnit_iff_ne_zero.mpr hdet_ne)
  constructor
  · intro hstat
    let E : Matrix (Fin 4) (Fin 4) ℝ := Ric - ((1 / 2 : ℝ) * R0) • g + Λ • g - κ • T
    have hE_symm : E.IsSymm := by
      ext a b
      simp [E, Matrix.transpose_apply, hg_symm.apply, hRic_symm.apply, hT_symm.apply]
    have hE_zero : E = 0 := by
      ext a b
      let H : Matrix (Fin 4) (Fin 4) ℝ :=
        fun i j => (if i = a ∧ j = b then 1 else 0) + (if i = b ∧ j = a then 1 else 0)
      have hH_symm : H.IsSymm := by
        ext i j
        simp only [H, Matrix.transpose_apply]
        have e1 : (j = a ∧ i = b) ↔ (i = b ∧ j = a) := and_comm
        have e2 : (j = b ∧ i = a) ↔ (i = a ∧ j = b) := and_comm
        simp only [e1, e2]
        ring
      let δg : Matrix (Fin 4) (Fin 4) ℝ := -(g * H * g)
      have hδg_symm : δg.IsSymm := by
        unfold Matrix.IsSymm
        dsimp [δg]
        rw [Matrix.transpose_mul, Matrix.transpose_mul,
            hg_symm.eq, hH_symm.eq, Matrix.mul_assoc]
      have hpull : -g⁻¹ * δg * g⁻¹ = H := by
        dsimp [δg]
        calc -g⁻¹ * -(g * H * g) * g⁻¹
            = (g⁻¹ * g) * H * (g * g⁻¹) := by noncomm_ring
          _ = 1 * H * 1 := by rw [hginv_l, hginv_r]
          _ = H := by rw [Matrix.one_mul, Matrix.mul_one]
      have hzero := hstat δg hδg_symm
      rw [hpull] at hzero
      have htr_zero : Matrix.trace (E * H) = 0 :=
        (mul_eq_zero.mp hzero).resolve_left hsqrt_ne
      have htr_val : Matrix.trace (E * H) = E b a + E a b := by
        simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, H, mul_add]
        simp_rw [Finset.sum_add_distrib]
        have s1 : (∑ i : Fin 4, ∑ j : Fin 4, E i j * if j = a ∧ i = b then (1 : ℝ) else 0) = E b a := by
          rw [Finset.sum_eq_single b]
          · rw [Finset.sum_eq_single a]
            · simp
            · intro j _ hj; simp [hj]
            · intro ha; exact absurd (Finset.mem_univ a) ha
          · intro i _ hi
            refine Finset.sum_eq_zero fun j _ => ?_
            simp [hi]
          · intro hb; exact absurd (Finset.mem_univ b) hb
        have s2 : (∑ i : Fin 4, ∑ j : Fin 4, E i j * if j = b ∧ i = a then (1 : ℝ) else 0) = E a b := by
          rw [Finset.sum_eq_single a]
          · rw [Finset.sum_eq_single b]
            · simp
            · intro j _ hj; simp [hj]
            · intro hb; exact absurd (Finset.mem_univ b) hb
          · intro i _ hi
            refine Finset.sum_eq_zero fun j _ => ?_
            simp [hi]
          · intro ha; exact absurd (Finset.mem_univ a) ha
        rw [s1, s2]
      have hsym_ab : E b a = E a b := by
        have := congrArg (fun M : Matrix (Fin 4) (Fin 4) ℝ => M a b) hE_symm.eq
        simpa [Matrix.transpose_apply] using this
      rw [htr_val, hsym_ab] at htr_zero
      simp only [Matrix.zero_apply]
      linarith
    exact sub_eq_zero.mp hE_zero
  · intro heq δg _
    rw [heq, sub_self, Matrix.zero_mul, Matrix.trace_zero, mul_zero]

/-!
## Part 6: Closed 4-Torus Discrete Stokes Theorem, Palatini Boundary-Term Vanishing & Integrated 4D Action Stationarity
-/

/-- Discrete 4-torus `(ℤ / L ℤ)⁴` carrying periodic 4D metric and curvature fields. -/
abbrev Torus4 (L : ℕ) := Fin 4 → ZMod L

/-- Periodic lattice shift in coordinate direction `μ : Fin 4`. -/
def torusShift {L : ℕ} (x : Torus4 L) (μ : Fin 4) : Torus4 L :=
  x + Pi.single μ (1 : ZMod L)

/-- Forward finite-difference derivative in coordinate direction `μ : Fin 4`. -/
def fwdDiff {L : ℕ} (f : Torus4 L → ℝ) (μ : Fin 4) (x : Torus4 L) : ℝ :=
  f (torusShift x μ) - f x

/-- Discrete divergence of a 4-vector field `W` on the periodic 4-torus `Torus4 L`. -/
def discreteDiv {L : ℕ} (W : Torus4 L → Fin 4 → ℝ) (x : Torus4 L) : ℝ :=
  ∑ μ : Fin 4, fwdDiff (fun y => W y μ) μ x

/-- **Exact Discrete Telescoping on `Torus4 L`**:
    For every scalar field `f : Torus4 L → ℝ` and direction `μ : Fin 4`, the sum of forward
    differences over the closed periodic 4-torus vanishes identically. -/
theorem sum_fwdDiff_eq_zero {L : ℕ} [NeZero L] (f : Torus4 L → ℝ) (μ : Fin 4) :
    ∑ x : Torus4 L, fwdDiff f μ x = 0 := by
  unfold fwdDiff torusShift
  rw [Finset.sum_sub_distrib]
  have hshift : (∑ x : Torus4 L, f (x + Pi.single μ (1 : ZMod L))) = ∑ x : Torus4 L, f x :=
    Fintype.sum_equiv (Equiv.addRight (Pi.single μ (1 : ZMod L))) _ _ fun _ => rfl
  rw [hshift, sub_self]

/-- **Discrete Stokes / Divergence Theorem on the Closed 4-Torus**:
    The integral (sum) of any discrete divergence `∑ μ, Δ_μ W^μ(x)` over `Torus4 L` is
    identically zero without imposing boundary assumptions. -/
theorem sum_discreteDiv_eq_zero {L : ℕ} [NeZero L] (W : Torus4 L → Fin 4 → ℝ) :
    ∑ x : Torus4 L, discreteDiv W x = 0 := by
  unfold discreteDiv
  rw [Finset.sum_comm]
  refine Finset.sum_eq_zero fun μ _ => ?_
  exact sum_fwdDiff_eq_zero (fun y => W y μ) μ

/-- **Integrated 4D Closed-Torus Einstein–Hilbert + `Λ` Action Variation (Palatini Boundary Term Derived Zero)**:
    For any periodic field of non-diagonal Lorentzian metrics `g : Torus4 L → Matrix (Fin 4) (Fin 4) ℝ`
    (`(g x).det < 0`), any metric variation field `δg`, and any differentiable Ricci family
    `Ric_curve` whose metric-weighted Palatini variation `√(-det g(x)) tr(g(x)⁻¹ δRic(x))` is a
    discrete divergence `discreteDiv W x`, the global integrated action
    `S_EH(t) = ∑ x, √(-det(g x + t • δg x)) * (tr((g x + t • δg x)⁻¹ * Ric_curve x t) - 2 Λ)`
    has exact calculus derivative at `t = 0` equal to
    `∑ x, √(-det(g x)) * tr((Ric_curve x 0 - (1/2) R₀(x) g(x) + Λ g(x)) * (-g(x)⁻¹ δg(x) g(x)⁻¹))`,
    with the Palatini boundary term provably annihilated by `sum_discreteDiv_eq_zero`. -/
theorem hasDerivAt_integrated_torus_einstein_hilbert_action {L : ℕ} [NeZero L]
    (g δg : Torus4 L → Matrix (Fin 4) (Fin 4) ℝ)
    (hneg : ∀ x : Torus4 L, (g x).det < 0)
    (Ric_curve : Torus4 L → ℝ → Matrix (Fin 4) (Fin 4) ℝ)
    (δRic : Torus4 L → Matrix (Fin 4) (Fin 4) ℝ)
    (hRic : ∀ x i j, HasDerivAt (fun t : ℝ => Ric_curve x t i j) (δRic x i j) 0)
    (W : Torus4 L → Fin 4 → ℝ)
    (hPalatini : ∀ x : Torus4 L,
      Real.sqrt (-(g x).det) * Matrix.trace ((g x)⁻¹ * δRic x) = discreteDiv W x)
    (Λ : ℝ) :
    HasDerivAt
      (fun t : ℝ => ∑ x : Torus4 L,
        Real.sqrt (-(g x + t • δg x).det) *
          (Matrix.trace ((g x + t • δg x)⁻¹ * Ric_curve x t) - 2 * Λ))
      (∑ x : Torus4 L,
        Real.sqrt (-(g x).det) *
          Matrix.trace
            ((Ric_curve x 0 - ((1 / 2 : ℝ) * Matrix.trace ((g x)⁻¹ * Ric_curve x 0)) • g x + Λ • g x) *
              (-(g x)⁻¹ * δg x * (g x)⁻¹)))
      0 := by
  have hsite : ∀ x : Torus4 L,
      HasDerivAt
        (fun t : ℝ => Real.sqrt (-(g x + t • δg x).det) *
          (Matrix.trace ((g x + t • δg x)⁻¹ * Ric_curve x t) - 2 * Λ))
        (Real.sqrt (-(g x).det) *
          Matrix.trace
            ((Ric_curve x 0 - ((1 / 2 : ℝ) * Matrix.trace ((g x)⁻¹ * Ric_curve x 0)) • g x + Λ • g x) *
              (-(g x)⁻¹ * δg x * (g x)⁻¹)) +
          discreteDiv W x) 0 := by
    intro x
    have hdet_ne : (g x).det ≠ 0 := ne_of_lt (hneg x)
    have hvol := hasDerivAt_lorentz_sqrt_neg_det_fin4 (g x) (δg x) (hneg x)
    have hR := (hasDerivAt_trace_inv_mul_ricci (g x) (δg x) hdet_ne
      (Ric_curve x) (δRic x) (hRic x)).sub_const (2 * Λ)
    have hprod := hvol.mul hR
    have h0_vol : Real.sqrt (-(g x + (0 : ℝ) • δg x).det) = Real.sqrt (-(g x).det) := by simp
    have h0_inv : (g x + (0 : ℝ) • δg x)⁻¹ = (g x)⁻¹ := by simp
    have hginv : g x * (g x)⁻¹ = 1 := Matrix.mul_nonsing_inv (g x) (isUnit_iff_ne_zero.mpr hdet_ne)
    have htr_g : Matrix.trace (g x * (-(g x)⁻¹ * δg x * (g x)⁻¹)) = -Matrix.trace ((g x)⁻¹ * δg x) := by
      have hmul : g x * (-(g x)⁻¹ * δg x * (g x)⁻¹) = -(δg x * (g x)⁻¹) := by
        calc g x * (-(g x)⁻¹ * δg x * (g x)⁻¹)
            = -((g x * (g x)⁻¹) * (δg x * (g x)⁻¹)) := by noncomm_ring
          _ = -(δg x * (g x)⁻¹) := by rw [hginv, Matrix.one_mul]
      rw [hmul, Matrix.trace_neg, Matrix.trace_mul_comm (δg x) (g x)⁻¹]
    have htr_ric : Matrix.trace (Ric_curve x 0 * (-(g x)⁻¹ * δg x * (g x)⁻¹)) =
        Matrix.trace ((-(g x)⁻¹ * δg x * (g x)⁻¹) * Ric_curve x 0) :=
      Matrix.trace_mul_comm _ _
    convert hprod using 1
    rw [h0_vol, h0_inv, ← hPalatini x]
    have hlin : Matrix.trace
        ((Ric_curve x 0 - ((1 / 2 : ℝ) * Matrix.trace ((g x)⁻¹ * Ric_curve x 0)) • g x + Λ • g x) *
          (-(g x)⁻¹ * δg x * (g x)⁻¹)) =
        Matrix.trace ((-(g x)⁻¹ * δg x * (g x)⁻¹) * Ric_curve x 0) +
          (1 / 2 : ℝ) * (Matrix.trace ((g x)⁻¹ * Ric_curve x 0) - 2 * Λ) *
            Matrix.trace ((g x)⁻¹ * δg x) := by
      rw [Matrix.add_mul, Matrix.sub_mul, Matrix.trace_add, Matrix.trace_sub,
          Matrix.smul_mul, Matrix.smul_mul, Matrix.trace_smul, Matrix.trace_smul,
          smul_eq_mul, smul_eq_mul, htr_g, htr_ric]
      ring
    rw [hlin]
    ring
  have hsum := HasDerivAt.fun_sum (u := Finset.univ) fun x _ => hsite x
  convert hsum using 1
  rw [Finset.sum_add_distrib, sum_discreteDiv_eq_zero W, add_zero]

/-- **Global-to-Local Integrated 4D Torus Stationarity ⇔ Pointwise Full 10-Component Tensor Einstein Equations**:
    On the closed 4-torus `Torus4 L`, vanishing of the integrated Einstein–Hilbert + `Λ` + matter
    first variation for all symmetric metric field perturbations `δg : Torus4 L → Matrix (Fin 4) (Fin 4) ℝ`
    holds **if and only if** the full 10-component tensor Einstein field equations
    `Ric x - (1/2) R₀(x) g(x) + Λ g(x) = κ T(x)` hold at every site `x : Torus4 L`. -/
theorem integrated_torus_einstein_hilbert_stationarity_iff_pointwise_einstein {L : ℕ} [NeZero L]
    (g Ric T : Torus4 L → Matrix (Fin 4) (Fin 4) ℝ)
    (hg_symm : ∀ x, (g x).IsSymm) (hneg : ∀ x, (g x).det < 0)
    (hRic_symm : ∀ x, (Ric x).IsSymm) (hT_symm : ∀ x, (T x).IsSymm)
    (R0 : Torus4 L → ℝ) (Λ κ : ℝ) :
    (∀ δg : Torus4 L → Matrix (Fin 4) (Fin 4) ℝ, (∀ x, (δg x).IsSymm) →
      ∑ x : Torus4 L,
        Real.sqrt (-(g x).det) *
          Matrix.trace ((Ric x - ((1 / 2 : ℝ) * R0 x) • g x + Λ • g x - κ • T x) *
            (-(g x)⁻¹ * δg x * (g x)⁻¹)) = 0) ↔
    ∀ x : Torus4 L, Ric x - ((1 / 2 : ℝ) * R0 x) • g x + Λ • g x = κ • T x := by
  constructor
  · intro hstat x
    rw [← einstein_hilbert_stationarity_iff_tensor_einstein_fin4 (g x) (Ric x) (T x)
      (hg_symm x) (hneg x) (hRic_symm x) (hT_symm x) (R0 x) Λ κ]
    intro δg_x hδg_x
    let δg : Torus4 L → Matrix (Fin 4) (Fin 4) ℝ := fun y => if y = x then δg_x else 0
    have hδg_symm : ∀ y, (δg y).IsSymm := by
      intro y
      by_cases hy : y = x
      · simpa [δg, hy] using hδg_x
      · simp [δg, hy, Matrix.IsSymm]
    have hzero := hstat δg hδg_symm
    rw [Finset.sum_eq_single x] at hzero
    · simpa [δg] using hzero
    · intro y _ hy
      simp [δg, hy]
    · intro hx
      exact absurd (Finset.mem_univ x) hx
  · intro heq δg _
    refine Finset.sum_eq_zero fun x _ => ?_
    rw [heq x, sub_self, Matrix.zero_mul, Matrix.trace_zero, mul_zero]

end D0.GRClosure.ReggeHomotopyBridge
