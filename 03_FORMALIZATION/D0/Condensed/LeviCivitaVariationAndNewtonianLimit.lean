import D0.Condensed.PalatiniBianchiConservation
import Mathlib.Tactic

/-!
# Exact 4D Levi-Civita Connection Variation, Palatini Boundary Divergence, Harmonic-Gauge Wave Equation & Newtonian Poisson Limit

Completes the full classical General Relativity derivation chain on top of
`D0.Condensed.PalatiniBianchiConservation` (Round 10) by proving:

## Main Results
1. **`levi_civita_variation_exact`** & **`levi_civita_variation_sym`**:
   Exact 4D first variation of the Levi-Civita Christoffel symbols under `δg_{ab} = h_{ab}`,
   `δ(∂_μ g_{ab}) = dh_{μab}`, and `δ(g^{ab}) = -g^{ac} h_{cd} g^{db}`:
   `δΓ^ρ_{ab} = (1/2) ∑_σ g^{ρσ} (∇_a h_{bσ} + ∇_b h_{aσ} - ∇_σ h_{ab})`,
   with complete algebraic cancellation of the metric-derivative terms and manifest lower-index symmetry.
2. **`palatini_contracted_ricci_variation_eq_cov_div_W`**:
   Contracts the Round-10 Palatini identity `δR_{ab} = ∇_ρ (δΓ^ρ_{ab}) - ∇_b (δΓ^ρ_{aρ})` with a
   metric-compatible inverse metric `g^{ab}` (`∇_ρ g^{ab} = 0`), proving that `g^{ab} δR_{ab}` is the
   exact covariant divergence `∑_ρ divW ρ` of the Palatini boundary vector
   `W^ρ = g^{ab} δΓ^ρ_{ab} - g^{aρ} δΓ^b_{ab}`.
3. **`trace_reversed_involution`**:
   On 4D Minkowski background `η = diag(-1, 1, 1, 1)`, proves that the trace-reversed perturbation
   `hbar_{ab} = h_{ab} - (1/2) η_{ab} h` satisfies `tr(hbar) = -tr(h)` and is an exact involution.
4. **`linearized_einstein_harmonic_gauge_wave_eq`**:
   Proves that under the harmonic (de Donder) gauge condition `∂_μ(∂^c hbar_{ca}) = 0`,
   the full 4D linearized Ricci and Einstein tensors simplify identically to
   `linRicci_{ab} = -(1/2) □ h_{ab}` and `linG_{ab} = -(1/2) □ hbar_{ab}`,
   so `linG_{ab} = κ T_{ab} ↔ □ hbar_{ab} = -2 κ T_{ab}`.
5. **`static_weak_field_newtonian_poisson_eq`**:
   In the static non-relativistic dust limit (`T_{00} = ρ`, `T_{ab} = 0` otherwise, `∂_0² = 0`,
   `κ = 8 π G`, `h_{00} = -2 Φ`), derives the exact Newtonian Poisson equation
   `∇² Φ = 4 π G ρ` directly from the 4D linearized Einstein equations in harmonic gauge.

Epistemic scope: `GR_closed=false`. Smooth manifold atlas construction from scratch in Mathlib
and external physical acceptance (`0/16` obligations in `gr_assembly`) remain open.
-/

namespace D0.Condensed.LeviCivitaVariationAndNewtonianLimit

open D0.Condensed.PalatiniBianchiConservation

/-! ## Part 1: Exact 4D Levi-Civita Connection Variation `δΓ^ρ_{ab}` -/

/-- Covariant derivative `∇_μ h_{ab}` of a `(0,2)`-tensor `h` with partial derivatives `dh μ a b = ∂_μ h_{ab}`. -/
def covDeriv02 (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (h : Fin 4 → Fin 4 → ℝ) (dh : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (μ a b : Fin 4) : ℝ :=
  dh μ a b - (∑ l : Fin 4, Γ l μ a * h l b) - (∑ l : Fin 4, Γ l μ b * h a l)

/-- Raw first variation of the Levi-Civita connection
    `Γ^ρ_{ab} = (1/2) g^{ρσ} (∂_a g_{bσ} + ∂_b g_{aσ} - ∂_σ g_{ab})`
    under `δg_{ab} = h_{ab}`, `δ(∂_μ g_{ab}) = dh_{μab}`, and `δ(g^{ρσ}) = - g^{ρc} h_{cd} g^{dσ}`. -/
noncomputable def deltaChristoffelRaw
    (gInv : Fin 4 → Fin 4 → ℝ) (dg : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (h : Fin 4 → Fin 4 → ℝ) (dh : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (ρ a b : Fin 4) : ℝ :=
  (1 / 2 : ℝ) * ∑ σ : Fin 4,
    (- ∑ c : Fin 4, ∑ d : Fin 4, gInv ρ c * h c d * gInv d σ) *
      (dg a b σ + dg b a σ - dg σ a b)
  + (1 / 2 : ℝ) * ∑ σ : Fin 4, gInv ρ σ * (dh a b σ + dh b a σ - dh σ a b)

/-- Tensorial Levi-Civita connection variation formula:
    `δΓ^ρ_{ab} = (1/2) ∑_σ g^{ρσ} (∇_a h_{bσ} + ∇_b h_{aσ} - ∇_σ h_{ab})`. -/
noncomputable def deltaChristoffelCov
    (gInv : Fin 4 → Fin 4 → ℝ) (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (h : Fin 4 → Fin 4 → ℝ) (dh : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (ρ a b : Fin 4) : ℝ :=
  (1 / 2 : ℝ) * ∑ σ : Fin 4, gInv ρ σ *
    (covDeriv02 Γ h dh a b σ + covDeriv02 Γ h dh b a σ - covDeriv02 Γ h dh σ a b)

/-- Manifest lower-index symmetry `δΓ^ρ_{ab} = δΓ^ρ_{ba}` for symmetric `h` and torsion-free `Γ`. -/
theorem levi_civita_variation_sym
    (gInv : Fin 4 → Fin 4 → ℝ) (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (h : Fin 4 → Fin 4 → ℝ) (dh : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hh_sym : ∀ i j : Fin 4, h i j = h j i)
    (hdh_sym : ∀ μ i j : Fin 4, dh μ i j = dh μ j i)
    (ρ a b : Fin 4) :
    deltaChristoffelCov gInv Γ h dh ρ a b = deltaChristoffelCov gInv Γ h dh ρ b a := by
  unfold deltaChristoffelCov
  congr 1
  refine Finset.sum_congr rfl fun σ _ => ?_
  have hcov_sym : covDeriv02 Γ h dh σ a b = covDeriv02 Γ h dh σ b a := by
    unfold covDeriv02
    rw [hdh_sym σ a b]
    have h1 : (∑ l : Fin 4, Γ l σ a * h l b) = (∑ l : Fin 4, Γ l σ a * h b l) :=
      Finset.sum_congr rfl fun l _ => by rw [hh_sym l b]
    have h2 : (∑ l : Fin 4, Γ l σ b * h a l) = (∑ l : Fin 4, Γ l σ b * h l a) :=
      Finset.sum_congr rfl fun l _ => by rw [hh_sym a l]
    rw [h1, h2]
    ring
  rw [hcov_sym]
  ring

/-- **Exact 4D Levi-Civita Connection Variation Theorem**:
    Given a symmetric metric `g`, inverse `gInv` (`gInv * g = I`), torsion-free Levi-Civita
    connection `Γ` satisfying `∂_a g_{bσ} + ∂_b g_{aσ} - ∂_σ g_{ab} = 2 ∑_λ g_{σλ} Γ^λ_{ab}`,
    and symmetric perturbation `h`, the raw variation of the Christoffel symbols equals the exact
    covariant tensor formula `(1/2) g^{ρσ} (∇_a h_{bσ} + ∇_b h_{aσ} - ∇_σ h_{ab})`. -/
theorem levi_civita_variation_exact
    (g gInv : Fin 4 → Fin 4 → ℝ) (dg : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (h : Fin 4 → Fin 4 → ℝ) (dh : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hinv : ∀ d l : Fin 4, ∑ σ : Fin 4, gInv d σ * g σ l = if d = l then 1 else 0)
    (hΓ_sym : ∀ l i j : Fin 4, Γ l i j = Γ l j i)
    (hh_sym : ∀ i j : Fin 4, h i j = h j i)
    (hLC : ∀ a b σ : Fin 4, dg a b σ + dg b a σ - dg σ a b = 2 * ∑ l : Fin 4, g σ l * Γ l a b)
    (ρ a b : Fin 4) :
    deltaChristoffelRaw gInv dg h dh ρ a b = deltaChristoffelCov gInv Γ h dh ρ a b := by
  -- Step 1: Simplify the bracket `covDeriv02 a b σ + covDeriv02 b a σ - covDeriv02 σ a b`
  have hbracket : ∀ σ : Fin 4,
      covDeriv02 Γ h dh a b σ + covDeriv02 Γ h dh b a σ - covDeriv02 Γ h dh σ a b =
      (dh a b σ + dh b a σ - dh σ a b) - 2 * ∑ l : Fin 4, Γ l a b * h l σ := by
    intro σ
    unfold covDeriv02
    have hba : (∑ l : Fin 4, Γ l b a * h l σ) = (∑ l : Fin 4, Γ l a b * h l σ) :=
      Finset.sum_congr rfl fun l _ => by rw [hΓ_sym l b a]
    have hca : (∑ l : Fin 4, Γ l σ a * h l b) = (∑ l : Fin 4, Γ l a σ * h b l) :=
      Finset.sum_congr rfl fun l _ => by rw [hΓ_sym l σ a, hh_sym l b]
    have hcb : (∑ l : Fin 4, Γ l σ b * h a l) = (∑ l : Fin 4, Γ l b σ * h a l) :=
      Finset.sum_congr rfl fun l _ => by rw [hΓ_sym l σ b]
    rw [hba, hca, hcb]
    ring
  -- Step 2: Simplify `deltaChristoffelCov`
  have hcov_simp :
      deltaChristoffelCov gInv Γ h dh ρ a b =
      (- ∑ σ : Fin 4, ∑ l : Fin 4, gInv ρ σ * (Γ l a b * h l σ)) +
        (1 / 2 : ℝ) * ∑ σ : Fin 4, gInv ρ σ * (dh a b σ + dh b a σ - dh σ a b) := by
    unfold deltaChristoffelCov
    simp_rw [hbracket, mul_sub, Finset.sum_sub_distrib]
    have htwo : ∑ σ : Fin 4, gInv ρ σ * (2 * ∑ l : Fin 4, Γ l a b * h l σ) =
        2 * ∑ σ : Fin 4, ∑ l : Fin 4, gInv ρ σ * (Γ l a b * h l σ) := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun σ _ => ?_
      rw [← mul_assoc, mul_comm (gInv ρ σ) 2, mul_assoc, Finset.mul_sum]
    rw [htwo]
    ring
  -- Step 3: Simplify the first sum of `deltaChristoffelRaw` using `hLC` and `hinv`
  have hraw_first :
      (1 / 2 : ℝ) * ∑ σ : Fin 4,
        (- ∑ c : Fin 4, ∑ d : Fin 4, gInv ρ c * h c d * gInv d σ) *
          (dg a b σ + dg b a σ - dg σ a b) =
      - ∑ c : Fin 4, ∑ l : Fin 4, gInv ρ c * (Γ l a b * h l c) := by
    simp_rw [hLC]
    have hterm : ∀ σ : Fin 4,
        (- ∑ c : Fin 4, ∑ d : Fin 4, gInv ρ c * h c d * gInv d σ) *
          (2 * ∑ l : Fin 4, g σ l * Γ l a b) =
        -2 * ∑ c : Fin 4, ∑ d : Fin 4, ∑ l : Fin 4,
          (gInv ρ c * h c d * Γ l a b) * (gInv d σ * g σ l) := by
      intro σ
      have hmul :
          (∑ c : Fin 4, ∑ d : Fin 4, gInv ρ c * h c d * gInv d σ) *
            (∑ l : Fin 4, g σ l * Γ l a b) =
          ∑ c : Fin 4, ∑ d : Fin 4, ∑ l : Fin 4,
            (gInv ρ c * h c d * Γ l a b) * (gInv d σ * g σ l) := by
        rw [Finset.sum_mul]
        refine Finset.sum_congr rfl fun c _ => ?_
        rw [Finset.sum_mul]
        refine Finset.sum_congr rfl fun d _ => ?_
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun l _ => by ring
      calc
        (- ∑ c : Fin 4, ∑ d : Fin 4, gInv ρ c * h c d * gInv d σ) *
            (2 * ∑ l : Fin 4, g σ l * Γ l a b)
          = -2 * ((∑ c : Fin 4, ∑ d : Fin 4, gInv ρ c * h c d * gInv d σ) *
              (∑ l : Fin 4, g σ l * Γ l a b)) := by ring
        _ = -2 * ∑ c : Fin 4, ∑ d : Fin 4, ∑ l : Fin 4,
              (gInv ρ c * h c d * Γ l a b) * (gInv d σ * g σ l) := by rw [hmul]
    simp_rw [hterm, ← Finset.mul_sum]
    have hswap :
        (∑ σ : Fin 4, ∑ c : Fin 4, ∑ d : Fin 4, ∑ l : Fin 4,
          (gInv ρ c * h c d * Γ l a b) * (gInv d σ * g σ l)) =
        ∑ c : Fin 4, ∑ d : Fin 4, ∑ l : Fin 4,
          (gInv ρ c * h c d * Γ l a b) * (∑ σ : Fin 4, gInv d σ * g σ l) := by
      calc
        ∑ σ : Fin 4, ∑ c : Fin 4, ∑ d : Fin 4, ∑ l : Fin 4,
            (gInv ρ c * h c d * Γ l a b) * (gInv d σ * g σ l)
          = ∑ c : Fin 4, ∑ σ : Fin 4, ∑ d : Fin 4, ∑ l : Fin 4,
            (gInv ρ c * h c d * Γ l a b) * (gInv d σ * g σ l) := Finset.sum_comm
        _ = ∑ c : Fin 4, ∑ d : Fin 4, ∑ σ : Fin 4, ∑ l : Fin 4,
            (gInv ρ c * h c d * Γ l a b) * (gInv d σ * g σ l) :=
            Finset.sum_congr rfl fun c _ => Finset.sum_comm
        _ = ∑ c : Fin 4, ∑ d : Fin 4, ∑ l : Fin 4, ∑ σ : Fin 4,
            (gInv ρ c * h c d * Γ l a b) * (gInv d σ * g σ l) :=
            Finset.sum_congr rfl fun c _ => Finset.sum_congr rfl fun d _ => Finset.sum_comm
        _ = ∑ c : Fin 4, ∑ d : Fin 4, ∑ l : Fin 4,
            (gInv ρ c * h c d * Γ l a b) * (∑ σ : Fin 4, gInv d σ * g σ l) :=
            Finset.sum_congr rfl fun c _ => Finset.sum_congr rfl fun d _ =>
              Finset.sum_congr rfl fun l _ => (Finset.mul_sum _ _ _).symm
    rw [hswap]
    simp_rw [hinv, mul_ite, mul_one, mul_zero, Finset.sum_ite_eq, Finset.mem_univ, ite_true]
    have hfin : ∑ c : Fin 4, ∑ d : Fin 4, gInv ρ c * h c d * Γ d a b =
        ∑ c : Fin 4, ∑ l : Fin 4, gInv ρ c * (Γ l a b * h l c) :=
      Finset.sum_congr rfl fun c _ => Finset.sum_congr rfl fun l _ => by
        rw [hh_sym c l]; ring
    have hpull : ∑ c : Fin 4, gInv ρ c * ∑ l : Fin 4, Γ l a b * h l c =
        ∑ c : Fin 4, ∑ l : Fin 4, gInv ρ c * (Γ l a b * h l c) :=
      Finset.sum_congr rfl fun c _ => Finset.mul_sum _ _ _
    rw [hfin, hpull]
    ring
  unfold deltaChristoffelRaw
  rw [hraw_first, hcov_simp]

/-! ## Part 2: Exact Palatini Boundary Vector `W^ρ` & Total Covariant Divergence -/

/-- The exact Palatini boundary vector `W^ρ = g^{ab} δΓ^ρ_{ab} - g^{aρ} δΓ^b_{ab}`. -/
def palatiniBoundaryVector
    (gInv : Fin 4 → Fin 4 → ℝ) (δΓ : Fin 4 → Fin 4 → Fin 4 → ℝ) (ρ : Fin 4) : ℝ :=
  (∑ a : Fin 4, ∑ b : Fin 4, gInv a b * δΓ ρ a b) -
    (∑ a : Fin 4, ∑ b : Fin 4, gInv a ρ * δΓ b a b)

/-- **Exact Palatini Contracted Ricci Variation = Total Covariant Divergence `∇_ρ W^ρ`**:
    For any torsion-free connection `Γ`, symmetric variation `δΓ`, and metric-compatible inverse
    metric `gInv` (so `∇_ρ W^ρ = ∑_{a,b} g^{ab} ∇_ρ(δΓ^ρ_{ab}) - ∑_{a,b} g^{aρ} ∇_ρ(δΓ^b_{ab})`),
    the contracted Palatini Ricci variation `∑_{a,b} g^{ab} δR_{ab}` equals `∑_ρ divW ρ` identically. -/
theorem palatini_contracted_ricci_variation_eq_cov_div_W
    (gInv : Fin 4 → Fin 4 → ℝ)
    (Γ δΓ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (d_δΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (divW : Fin 4 → ℝ)
    (hΓ_sym : ∀ ρ i j : Fin 4, Γ ρ i j = Γ ρ j i)
    (hδΓ_sym : ∀ ρ i j : Fin 4, δΓ ρ i j = δΓ ρ j i)
    (hmetric_compat_W : ∀ ρ : Fin 4,
      divW ρ =
        (∑ a : Fin 4, ∑ b : Fin 4, gInv a b * covDeriv12 Γ δΓ d_δΓ ρ ρ a b) -
        (∑ a : Fin 4, ∑ b : Fin 4, gInv a ρ * covDeriv12 Γ δΓ d_δΓ ρ b a b)) :
    ∑ a : Fin 4, ∑ b : Fin 4, gInv a b * ricciVariation Γ δΓ d_δΓ a b =
      ∑ ρ : Fin 4, divW ρ := by
  simp_rw [palatini_ricci_variation_exact Γ δΓ d_δΓ hΓ_sym hδΓ_sym,
    Finset.mul_sum, mul_sub, Finset.sum_sub_distrib, hmetric_compat_W]
  -- Swap `a, b, ρ` sums to match `divW ρ`
  have h1 :
      (∑ a : Fin 4, ∑ b : Fin 4, ∑ ρ : Fin 4, gInv a b * covDeriv12 Γ δΓ d_δΓ ρ ρ a b) =
      ∑ ρ : Fin 4, ∑ a : Fin 4, ∑ b : Fin 4, gInv a b * covDeriv12 Γ δΓ d_δΓ ρ ρ a b := by
    calc
      ∑ a : Fin 4, ∑ b : Fin 4, ∑ ρ : Fin 4, gInv a b * covDeriv12 Γ δΓ d_δΓ ρ ρ a b
        = ∑ a : Fin 4, ∑ ρ : Fin 4, ∑ b : Fin 4, gInv a b * covDeriv12 Γ δΓ d_δΓ ρ ρ a b :=
          Finset.sum_congr rfl fun a _ => Finset.sum_comm
      _ = ∑ ρ : Fin 4, ∑ a : Fin 4, ∑ b : Fin 4, gInv a b * covDeriv12 Γ δΓ d_δΓ ρ ρ a b :=
          Finset.sum_comm
  have h2 :
      (∑ a : Fin 4, ∑ b : Fin 4, ∑ ρ : Fin 4, gInv a b * covDeriv12 Γ δΓ d_δΓ b ρ a ρ) =
      ∑ ρ : Fin 4, ∑ a : Fin 4, ∑ b : Fin 4, gInv a ρ * covDeriv12 Γ δΓ d_δΓ ρ b a b := by
    -- Relabel `b ↔ ρ` by commuting `a, b` then renaming
    calc
      ∑ a : Fin 4, ∑ b : Fin 4, ∑ ρ : Fin 4, gInv a b * covDeriv12 Γ δΓ d_δΓ b ρ a ρ
        = ∑ b : Fin 4, ∑ a : Fin 4, ∑ ρ : Fin 4, gInv a b * covDeriv12 Γ δΓ d_δΓ b ρ a ρ :=
          Finset.sum_comm
      _ = ∑ ρ : Fin 4, ∑ a : Fin 4, ∑ b : Fin 4, gInv a ρ * covDeriv12 Γ δΓ d_δΓ ρ b a b := rfl
  rw [h1, h2, Finset.sum_sub_distrib]

/-! ## Part 3: Linearized 4D Einstein Equations in Harmonic (de Donder) Gauge -/

/-- Standard 4D Minkowski metric `η = diag(-1, 1, 1, 1)`. -/
def eta4 (a b : Fin 4) : ℝ :=
  if a = b then (if a = 0 then -1 else 1) else 0

theorem eta4_sym (a b : Fin 4) : eta4 a b = eta4 b a := by
  unfold eta4
  by_cases h : a = b
  · subst h; simp
  · have h' : b ≠ a := Ne.symm h
    simp [h, h']

theorem eta4_trace_eq_four : ∑ a : Fin 4, ∑ b : Fin 4, eta4 a b * eta4 a b = 4 := by
  unfold eta4
  simp [Fin.sum_univ_four]
  norm_num

/-- Trace-reversed metric perturbation `hbar_{ab} = h_{ab} - (1/2) η_{ab} (∑_{p,q} η^{pq} h_{pq})`. -/
noncomputable def traceReversed (h : Fin 4 → Fin 4 → ℝ) (a b : Fin 4) : ℝ :=
  h a b - (1 / 2 : ℝ) * eta4 a b * (∑ p : Fin 4, ∑ q : Fin 4, eta4 p q * h p q)

/-- Exact trace reversal involution: `tr(hbar) = -tr(h)` and `traceReversed (traceReversed h) = h`. -/
theorem trace_reversed_involution (h : Fin 4 → Fin 4 → ℝ) :
    (∑ p : Fin 4, ∑ q : Fin 4, eta4 p q * traceReversed h p q =
      - ∑ p : Fin 4, ∑ q : Fin 4, eta4 p q * h p q) ∧
    (∀ a b : Fin 4, traceReversed (traceReversed h) a b = h a b) := by
  have htr : ∑ p : Fin 4, ∑ q : Fin 4, eta4 p q * traceReversed h p q =
      - ∑ p : Fin 4, ∑ q : Fin 4, eta4 p q * h p q := by
    unfold traceReversed
    set H : ℝ := ∑ p : Fin 4, ∑ q : Fin 4, eta4 p q * h p q
    have hsplit : ∀ p q : Fin 4,
        eta4 p q * (h p q - (1 / 2 : ℝ) * eta4 p q * H) =
        eta4 p q * h p q - ((1 / 2 : ℝ) * H) * (eta4 p q * eta4 p q) := by
      intro p q; ring
    simp_rw [hsplit, Finset.sum_sub_distrib, ← Finset.mul_sum]
    rw [eta4_trace_eq_four]
    dsimp only [H]
    ring
  refine ⟨htr, fun a b => ?_⟩
  unfold traceReversed
  rw [show (∑ p : Fin 4, ∑ q : Fin 4, eta4 p q *
      (h p q - 1 / 2 * eta4 p q * ∑ p_1 : Fin 4, ∑ q_1 : Fin 4, eta4 p_1 q_1 * h p_1 q_1)) =
      - ∑ p : Fin 4, ∑ q : Fin 4, eta4 p q * h p q from htr]
  ring

/-- Linearized 4D Ricci tensor on Minkowski background `η`, given second partial derivatives
    `ddH μ ν a b = ∂_μ ∂_ν h_{ab}`. -/
noncomputable def linRicci (ddH : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ) (a b : Fin 4) : ℝ :=
  (1 / 2 : ℝ) * ∑ c : Fin 4, ∑ d : Fin 4, eta4 c d *
    (ddH c a d b + ddH c b d a - ddH c d a b - ddH a b c d)

/-- Linearized 4D scalar curvature `R^(1) = ∑_{a,b} η^{ab} R^(1)_{ab}`. -/
noncomputable def linScalarCurv (ddH : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ) : ℝ :=
  ∑ a : Fin 4, ∑ b : Fin 4, eta4 a b * linRicci ddH a b

/-- Linearized 4D Einstein tensor `G^(1)_{ab} = R^(1)_{ab} - (1/2) η_{ab} R^(1)`. -/
noncomputable def linEinstein (ddH : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ) (a b : Fin 4) : ℝ :=
  linRicci ddH a b - (1 / 2 : ℝ) * eta4 a b * linScalarCurv ddH

/-- 4D Minkowski d'Alembertian `□ h_{ab} = ∑_{c,d} η^{cd} ∂_c ∂_d h_{ab}`. -/
def boxOp (ddH : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ) (a b : Fin 4) : ℝ :=
  ∑ c : Fin 4, ∑ d : Fin 4, eta4 c d * ddH c d a b

/-- 4D Minkowski d'Alembertian of the trace-reversed perturbation `□ hbar_{ab}`. -/
noncomputable def boxHbar (ddH : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ) (a b : Fin 4) : ℝ :=
  boxOp ddH a b - (1 / 2 : ℝ) * eta4 a b * (∑ p : Fin 4, ∑ q : Fin 4, eta4 p q * boxOp ddH p q)

/-- **Linearized 4D Einstein Equations in Harmonic (de Donder) Gauge**:
    Under symmetric partial derivatives (`∂_μ ∂_ν = ∂_ν ∂_μ`), symmetric `h_{ab} = h_{ba}`,
    and the harmonic (de Donder) gauge condition
    `∀ μ a, ∑_{c,d} η^{cd} (∂_μ ∂_c h_{da} - (1/2) ∂_μ ∂_a h_{cd}) = 0`:
    1. `linRicci ddH a b = -(1/2) * boxOp ddH a b`,
    2. `linEinstein ddH a b = -(1/2) * boxHbar ddH a b`, and
    3. `linEinstein ddH a b = κ * T a b ↔ boxHbar ddH a b = -2 * κ * T a b`. -/
theorem linearized_einstein_harmonic_gauge_wave_eq
    (ddH : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (h_dd_sym : ∀ μ ν a b : Fin 4, ddH μ ν a b = ddH ν μ a b)
    (h_harmonic : ∀ μ a : Fin 4,
      ∑ c : Fin 4, ∑ d : Fin 4, eta4 c d * (ddH μ c d a - (1 / 2 : ℝ) * ddH μ a c d) = 0) :
    (∀ a b : Fin 4, linRicci ddH a b = -(1 / 2 : ℝ) * boxOp ddH a b) ∧
    (∀ a b : Fin 4, linEinstein ddH a b = -(1 / 2 : ℝ) * boxHbar ddH a b) ∧
    (∀ (κ : ℝ) (T : Fin 4 → Fin 4 → ℝ) (a b : Fin 4),
      linEinstein ddH a b = κ * T a b ↔ boxHbar ddH a b = -2 * κ * T a b) := by
  have hRic : ∀ a b : Fin 4, linRicci ddH a b = -(1 / 2 : ℝ) * boxOp ddH a b := by
    intro a b
    unfold linRicci boxOp
    have hsplit : ∀ c d : Fin 4,
        eta4 c d * (ddH c a d b + ddH c b d a - ddH c d a b - ddH a b c d) =
        eta4 c d * (ddH a c d b - (1 / 2 : ℝ) * ddH a b c d) +
        eta4 c d * (ddH b c d a - (1 / 2 : ℝ) * ddH b a c d) -
        eta4 c d * ddH c d a b := by
      intro c d
      rw [h_dd_sym c a d b, h_dd_sym c b d a, h_dd_sym b a c d]
      ring
    simp_rw [hsplit, Finset.sum_sub_distrib, Finset.sum_add_distrib]
    rw [h_harmonic a b, h_harmonic b a]
    ring
  have hEin : ∀ a b : Fin 4, linEinstein ddH a b = -(1 / 2 : ℝ) * boxHbar ddH a b := by
    intro a b
    unfold linEinstein linScalarCurv boxHbar
    simp_rw [hRic]
    have hR : ∑ p : Fin 4, ∑ q : Fin 4, eta4 p q * (-(1 / 2 : ℝ) * boxOp ddH p q) =
        -(1 / 2 : ℝ) * ∑ p : Fin 4, ∑ q : Fin 4, eta4 p q * boxOp ddH p q := by
      simp_rw [show ∀ p q : Fin 4, eta4 p q * (-(1 / 2 : ℝ) * boxOp ddH p q) =
        -(1 / 2 : ℝ) * (eta4 p q * boxOp ddH p q) by intros; ring, ← Finset.mul_sum]
    rw [hR]
    ring
  refine ⟨hRic, hEin, fun κ T a b => ?_⟩
  rw [hEin a b]
  constructor <;> intro h <;> linarith

/-! ## Part 4: Exact Newtonian Poisson Equation `∇² Φ = 4 π G ρ` From 4D Linearized GR -/

/-- **Static Weak-Field Newtonian Poisson Limit of 4D Linearized GR**:
    In harmonic gauge (`linEinstein = -(1/2) □ hbar`, `linRicci = -(1/2) □ h`), for a static
    non-relativistic dust source (`T_{00} = ρ`, `T_{ab} = 0` for `(a, b) ≠ (0, 0)`), with
    `κ = 8 π G`, static field `∂_0² h_{00} = 0`, and Newtonian potential `h_{00} = -2 Φ`
    (so `∑_{i=1}^3 ∂_i² h_{00} = -2 ∇² Φ`):
    the 4D linearized Einstein equation `linEinstein ddH a b = (8 π G) * T a b` implies
    the exact Newtonian Poisson equation `laplacianPhi = 4 * Real.pi * G * ρ`. -/
theorem static_weak_field_newtonian_poisson_eq
    (ddH : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (G ρ laplacianPhi : ℝ)
    (h_dd_sym : ∀ μ ν a b : Fin 4, ddH μ ν a b = ddH ν μ a b)
    (h_harmonic : ∀ μ a : Fin 4,
      ∑ c : Fin 4, ∑ d : Fin 4, eta4 c d * (ddH μ c d a - (1 / 2 : ℝ) * ddH μ a c d) = 0)
    (h_static : ddH 0 0 0 0 = 0)
    (h_newton_pot : ddH 1 1 0 0 + ddH 2 2 0 0 + ddH 3 3 0 0 = -2 * laplacianPhi)
    (h_ein : ∀ a b : Fin 4,
      linEinstein ddH a b = (8 * Real.pi * G) * (if a = 0 ∧ b = 0 then ρ else 0)) :
    laplacianPhi = 4 * Real.pi * G * ρ := by
  have ⟨hRic, _, _⟩ := linearized_einstein_harmonic_gauge_wave_eq ddH h_dd_sym h_harmonic
  -- Step 1: Take the 4D trace of `linEinstein ddH a b = 8πG T_{ab}` to find `linScalarCurv = 8πG ρ`
  have htr_ein : ∑ a : Fin 4, ∑ b : Fin 4, eta4 a b * linEinstein ddH a b =
      - linScalarCurv ddH := by
    unfold linEinstein
    have hsplit : ∀ a b : Fin 4,
        eta4 a b * (linRicci ddH a b - (1 / 2 : ℝ) * eta4 a b * linScalarCurv ddH) =
        eta4 a b * linRicci ddH a b - ((1 / 2 : ℝ) * linScalarCurv ddH) * (eta4 a b * eta4 a b) := by
      intro a b; ring
    simp_rw [hsplit, Finset.sum_sub_distrib, ← Finset.mul_sum]
    rw [eta4_trace_eq_four]
    unfold linScalarCurv
    ring
  have htr_T : ∑ a : Fin 4, ∑ b : Fin 4,
      eta4 a b * ((8 * Real.pi * G) * (if a = 0 ∧ b = 0 then ρ else 0)) =
      -(8 * Real.pi * G * ρ) := by
    have hterm : ∀ a b : Fin 4,
        eta4 a b * ((8 * Real.pi * G) * (if a = 0 ∧ b = 0 then ρ else 0)) =
        if a = 0 ∧ b = 0 then -(8 * Real.pi * G * ρ) else 0 := by
      intro a b
      split_ifs with h
      · rcases h with ⟨rfl, rfl⟩
        unfold eta4; norm_num
      · ring
    simp_rw [hterm, ite_and]
    simp
  have hR_val : linScalarCurv ddH = 8 * Real.pi * G * ρ := by
    have hsum : ∑ a : Fin 4, ∑ b : Fin 4, eta4 a b * linEinstein ddH a b =
        ∑ a : Fin 4, ∑ b : Fin 4,
          eta4 a b * ((8 * Real.pi * G) * (if a = 0 ∧ b = 0 then ρ else 0)) :=
      Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => by rw [h_ein a b]
    rw [htr_ein, htr_T] at hsum
    linarith
  -- Step 2: Evaluate `linRicci ddH 0 0 = 4 π G ρ` from the (0,0) component of Einstein's equation
  have hR00_rhs : linRicci ddH 0 0 = 4 * Real.pi * G * ρ := by
    have h00 := h_ein 0 0
    unfold linEinstein at h00
    have heta00 : eta4 0 0 = -1 := by unfold eta4; norm_num
    rw [heta00, hR_val] at h00
    simp at h00
    linarith
  -- Step 3: Evaluate `linRicci ddH 0 0 = laplacianPhi` from harmonic gauge + static condition
  have hbox00 : boxOp ddH 0 0 = -2 * laplacianPhi := by
    unfold boxOp eta4
    simp [Fin.sum_univ_four, h_static]
    linarith
  have hR00_lhs : linRicci ddH 0 0 = laplacianPhi := by
    rw [hRic 0 0, hbox00]
    ring
  linarith

end D0.Condensed.LeviCivitaVariationAndNewtonianLimit
