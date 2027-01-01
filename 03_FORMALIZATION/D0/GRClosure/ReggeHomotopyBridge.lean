import D0.GRClosure.RAW216ConcreteClosureBridge
import Mathlib.Analysis.SpecificLimits.Basic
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

Epistemic scope: `GR_closed=false`. The external $H^{-2}$ Regge convergence theorems are proved
in Riemannian signature; extending them to general 4D Lorentzian metrics with D0's endogenous
`74 → 42` weights is retained as an explicit hypothesis `h_lorentz_extension`.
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
theorem regge_halving_ratio_le_quarter {h : ℝ} (hh : h ≠ 0) {r : ℕ} (hr : 1 ≤ r) :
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

end D0.GRClosure.ReggeHomotopyBridge
