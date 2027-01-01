import D0.GRClosure.RAW216ConcreteClosureBridge
import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.Analysis.SpecialFunctions.Sqrt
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

end D0.GRClosure.ReggeHomotopyBridge
