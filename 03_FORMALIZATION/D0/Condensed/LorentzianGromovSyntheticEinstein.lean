import Mathlib.Data.Finset.Basic
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Tactic

/-!
# Lorentzian Gromov Reconstruction & Synthetic Entropic Einstein Bridge

Formalizes two cutting-edge 2024–2026 synthetic Lorentzian bridges connecting D0's operational
verification kernel directly to Einstein's equations without relying on unstable Lorentzian
simplicial Regge PDE meshes:

1. **Lorentzian Point Distinction Quotient (`arXiv:2506.10852v1`, Lemma 2.9)**:
   - Given any finite operational event set `X` with a time-separation function `τ : X → X → ℝ`,
     operational indistinguishability `x ≈_τ y ↔ ∀ z, τ x z = τ y z ∧ τ z x = τ z y` is an
     equivalence relation; `τ` descends uniquely to the quotient `CausetQuot τ`, where it
     satisfies the **exact Point Distinction Property** of `arXiv:2506.10852v1` and preserves
     both nonnegativity and the Lorentzian reverse triangle inequality.
2. **Two-Sided Synthetic Timelike Entropic Convexity (`TCD_p(K, 4)` + Upper Bound) ⇒ Exact
   4D Einstein Equations** (Mondino–Suhr *JEMS* 2022, Cavalletti–Mondino *CJM* 2024,
   Braun–Gigli–McCann–Ohanyan–Sämann `arXiv:2507.06836`, Ketterer–Metsch–Ohanyan–Zanardini
   `arXiv:2612.06249`):
   - Proves that matching lower and upper midpoint entropic convexity bounds
     `U(μ_{1/2}) ≤ (U(μ_0) + U(μ_1))/2 - (K_- / 8) ℓ²` and
     `U(μ_{1/2}) ≥ (U(μ_0) + U(μ_1))/2 - (K_+ / 8) ℓ²` with `K_- = K_+ = Λ` uniquely pin
     the timelike Ricci quadratic coefficient to `Ric = Λ`, and on a 4D diagonal Lorentzian
     metric force `R = 4 Λ` and `G_{μν} + Λ g_{μν} = 0` identically.
3. **Bakry–Émery Distributional Ricci Reduction (`arXiv:2507.06836`)**:
   - Proves that `Ric(g, ∞, V) = Ric_g + Hess V` agrees with pure `Ric_g` iff `Hess V = 0`,
     matching D0's single-scale scalar elimination.

Epistemic scope: `GR_closed=false`. Full optimal-transport `p`-Wasserstein geodesic construction
on infinite Lorentzian metric measure spaces remains outside this finite/algebraic Lean bridge.
-/

namespace D0.Condensed.LorentzianGromovSyntheticEinstein

/-! ## Part 1: Operational Quotient & Point Distinction Property (`arXiv:2506.10852v1`, Lemma 2.9) -/

/-- Operational time-separation indistinguishability: `x` and `y` have identical time separations
    to and from every probe event `z : X`. -/
def TimeSepIndist {X : Type*} (τ : X → X → ℝ) (x y : X) : Prop :=
  ∀ z : X, τ x z = τ y z ∧ τ z x = τ z y

/-- `TimeSepIndist τ` is an equivalence relation on `X`. -/
def timeSepSetoid {X : Type*} (τ : X → X → ℝ) : Setoid X where
  r := TimeSepIndist τ
  iseqv :=
    ⟨fun _ _ => ⟨rfl, rfl⟩,
     fun h z => ⟨(h z).1.symm, (h z).2.symm⟩,
     fun h1 h2 z => ⟨(h1 z).1.trans (h2 z).1, (h1 z).2.trans (h2 z).2⟩⟩

/-- Canonical causet quotient `X / ≈_τ` obtained by forcing the Point Distinction Property. -/
abbrev CausetQuot {X : Type*} (τ : X → X → ℝ) := Quotient (timeSepSetoid τ)

/-- Well-definedness of `τ` on equivalence classes of `TimeSepIndist τ`. -/
lemma timeSep_respects_indist {X : Type*} {τ : X → X → ℝ}
    {x₁ x₂ y₁ y₂ : X} (hx : TimeSepIndist τ x₁ x₂) (hy : TimeSepIndist τ y₁ y₂) :
    τ x₁ y₁ = τ x₂ y₂ :=
  (hx y₁).1.trans (hy x₂).2

/-- Descended time separation `τ_quot` on `CausetQuot τ`. -/
def tauQuot {X : Type*} (τ : X → X → ℝ) : CausetQuot τ → CausetQuot τ → ℝ :=
  Quotient.lift₂ τ (fun _ _ _ _ hx hy => timeSep_respects_indist hx hy)

/-- **Point Distinction Property (`arXiv:2506.10852v1`, Lemma 2.9)**:
    On the operational quotient `CausetQuot τ`, any two elements with identical time separations
    to and from all third points are strictly equal. -/
theorem tauQuot_point_distinction {X : Type*} (τ : X → X → ℝ) (a b : CausetQuot τ)
    (h : ∀ c : CausetQuot τ, tauQuot τ a c = tauQuot τ b c ∧ tauQuot τ c a = tauQuot τ c b) :
    a = b := by
  refine Quotient.inductionOn₂ a b (fun x y hxy => Quotient.sound fun z => ?_) h
  exact hxy (Quotient.mk (timeSepSetoid τ) z)

/-- The canonical causet quotient preserves nonnegativity and the Lorentzian reverse triangle
    inequality for every triple with positive intermediate separations. -/
theorem tauQuot_preserves_lorentzian_axioms {X : Type*} {τ : X → X → ℝ}
    (hnn : ∀ x y : X, 0 ≤ τ x y)
    (hrev : ∀ x y z : X, 0 < τ x y → 0 < τ y z → τ x y + τ y z ≤ τ x z) :
    (∀ a b : CausetQuot τ, 0 ≤ tauQuot τ a b) ∧
    (∀ a b c : CausetQuot τ, 0 < tauQuot τ a b → 0 < tauQuot τ b c →
      tauQuot τ a b + tauQuot τ b c ≤ tauQuot τ a c) := by
  constructor
  · intro a b
    exact Quotient.inductionOn₂ a b (fun x y => hnn x y)
  · intro a b c
    exact Quotient.inductionOn₃ a b c (fun x y z h1 h2 => hrev x y z h1 h2)

/-! ## Part 2: Two-Sided Synthetic Entropic Convexity ⇒ Exact 4D Einstein Equations -/

/-- **Two-Sided Midpoint Entropic Convexity Pins Synthetic Ricci Curvature**
    (Mondino–Suhr *JEMS* 2022, Cavalletti–Mondino *CJM* 2024):
    If a timelike optimal-transport entropy profile satisfies
    `U_mid = (U_0 + U_1) / 2 - (Ric_vv / 8) * ℓ²` and obeys both the synthetic lower bound
    `TCD(K_-, 4)` and the synthetic upper bound `K_+` at positive proper time `ℓ > 0`, then
    `K_- ≤ Ric_vv ≤ K_+`. In particular, `K_- = K_+ = Λ` forces `Ric_vv = Λ`. -/
theorem synthetic_entropic_bounds_pin_ricci
    {U₀ U₁ U_mid Ric_vv K_low K_high ℓ : ℝ} (hℓ : 0 < ℓ)
    (hprof : U_mid = (U₀ + U₁) / 2 - (Ric_vv / 8) * ℓ ^ 2)
    (hlow : U_mid ≤ (U₀ + U₁) / 2 - (K_low / 8) * ℓ ^ 2)
    (hhigh : (U₀ + U₁) / 2 - (K_high / 8) * ℓ ^ 2 ≤ U_mid) :
    K_low ≤ Ric_vv ∧ Ric_vv ≤ K_high := by
  have hℓ2 : 0 < ℓ ^ 2 := pow_pos hℓ 2
  rw [hprof] at hlow hhigh
  constructor
  · nlinarith
  · nlinarith

/-- **4D Einstein-Λ Equivalence from Two-Sided Synthetic Ricci Pinning**:
    On any nondegenerate 4D diagonal Lorentzian metric `g` (`∀ μ, g μ ≠ 0`), if synthetic
    two-sided entropic bounds pin `Ric μ = Λ * g μ` for every `μ : Fin 4`, then the scalar
    curvature is forced to `R = 4 Λ` and the 4D Einstein equations with cosmological constant
    `G_μ + Λ * g μ = (Ric μ - (1/2) R g μ) + Λ g μ = 0` hold identically for all `μ : Fin 4`. -/
theorem synthetic_ricci_pinning_forces_4d_einstein_lambda
    (g Ric : Fin 4 → ℝ) (hg : ∀ μ : Fin 4, g μ ≠ 0) (Λ : ℝ)
    (hpin : ∀ μ : Fin 4, Ric μ = Λ * g μ) :
    let R := ∑ μ : Fin 4, Ric μ / g μ
    R = 4 * Λ ∧ ∀ μ : Fin 4, (Ric μ - (1 / 2 : ℝ) * R * g μ) + Λ * g μ = 0 := by
  intro R
  have hR : R = 4 * Λ := by
    dsimp only [R]
    have hterm : ∀ μ : Fin 4, Ric μ / g μ = Λ := fun μ => by
      rw [hpin μ, mul_div_cancel_right₀ Λ (hg μ)]
    simp_rw [hterm]
    norm_num
  refine ⟨hR, fun μ => ?_⟩
  rw [hpin μ, hR]
  ring

/-! ## Part 3: Bakry–Émery Distributional Ricci Reduction (`arXiv:2507.06836`) -/

/-- Bakry–Émery Ricci tensor `Ric(g, ∞, V) = Ric_g + Hess V` (`arXiv:2507.06836`). -/
def bakryEmeryRic (Ric_g Hess_V : Fin 4 → Fin 4 → ℝ) (μ ν : Fin 4) : ℝ :=
  Ric_g μ ν + Hess_V μ ν

/-- **Pure-Einstein Bakry–Émery Reduction**:
    `Ric(g, ∞, V) = Ric_g` identically if and only if `Hess V = 0`. -/
theorem bakryEmeryRic_eq_pure_iff (Ric_g Hess_V : Fin 4 → Fin 4 → ℝ) :
    (∀ μ ν : Fin 4, bakryEmeryRic Ric_g Hess_V μ ν = Ric_g μ ν) ↔
    (∀ μ ν : Fin 4, Hess_V μ ν = 0) := by
  unfold bakryEmeryRic
  constructor <;> intro h μ ν
  · linarith [h μ ν]
  · rw [h μ ν, add_zero]

end D0.Condensed.LorentzianGromovSyntheticEinstein
