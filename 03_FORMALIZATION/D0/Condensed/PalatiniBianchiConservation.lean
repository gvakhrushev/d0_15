import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Data.Matrix.Basic
import D0.Condensed.GlobalEinsteinVariation
import Mathlib.Tactic

/-!
# Exact 4D Palatini Variation, Diffeomorphism Invariance, Contracted Bianchi Identity & Covariant Conservation

Closes the variational derivation of General Relativity from first principles by proving:

1. **`hasDerivAt_inverse_metric_variation`**:
   Exact matrix-calculus derivation of the inverse metric first variation
   `δ(g^{ab}) = - ∑_{c,d} g^{ac} h_{cd} g^{db}` from `g(ε) * g⁻¹(ε) = I`.
2. **`palatini_ricci_variation_exact`**:
   Exact 4D Palatini identity
   `δR_{ab} = ∑_ρ (∇_ρ (δΓ^ρ_{ab}) - ∇_b (δΓ^ρ_{aρ}))`
   for any torsion-free connection `Γ^ρ_{ab} = Γ^ρ_{ba}` and symmetric variation `δΓ^ρ_{ab} = δΓ^ρ_{ba}`,
   proving complete algebraic cancellation of all quadratic `Γ · δΓ` terms.
3. **`einstein_hilbert_lambda_first_variation_exact`**:
   Exact first variation of the 4D Einstein–Hilbert–`Λ` Lagrangian density `√V (α₀ + α₂ R)`:
   `δ(√V (α₀ + α₂ R)) = √V ∑_{a,b} ((1/2) α₀ g^{ab} - α₂ G^{ab}) h_{ab} + α₂ √V (g^{ab} δR_{ab})`,
   deriving the Einstein tensor `G^{ab} = R^{ab} - (1/2) R g^{ab}` and cosmological term
   `(1/2) α₀ g^{ab}` directly from Jacobi + inverse-metric + Palatini variations.
4. **`symmetric_tensor_lie_contraction_ibp`**:
   Exact algebraic integration-by-parts identity for any symmetric tensor `E^{ab}` contracted with
   an infinitesimal diffeomorphism (Lie-derivative) metric variation `h_{ab} = ∇_a ξ_b + ∇_b ξ_a`.
5. **`diffeomorphism_invariance_implies_div_free_ae`** (Noether's Second Theorem in `L¹`):
   Using `du_bois_reymond_ae_eq_zero` (`D0.Condensed.GlobalEinsteinVariation`), vanishing of the
   diffeomorphism variation on a closed manifold (vanishing total divergence) implies
   `∇_a E^{ab} = 0` `μ`-almost everywhere for all 4 components `b : Fin 4`.
6. **`contracted_bianchi_and_stress_energy_conservation_ae`**:
   Deduces the contracted Bianchi identity `∇_a G^{ab} = 0` `μ`-a.e. from diffeomorphism invariance
   of the Einstein–Hilbert–`Λ` action plus metric compatibility `∇_a g^{ab} = 0`, and deduces
   covariant conservation of the stress-energy tensor `∇_a T^{ab} = 0` `μ`-a.e. from the Einstein
   field equations (`κ ≠ 0`).

Epistemic scope: `GR_closed=false`. Smooth manifold atlas construction from scratch in Mathlib
and external physical acceptance (`0/16` obligations in `gr_assembly`) remain open.
-/

namespace D0.Condensed.PalatiniBianchiConservation

open MeasureTheory Real Filter Topology Set
open D0.Condensed.GlobalEinsteinVariation

/-! ## Part 1: Exact 4D Inverse-Metric Variation `δ(g⁻¹) = - g⁻¹ h g⁻¹` -/

/-- Exact entrywise first variation of the inverse 4×4 metric `gInv ε = (g ε)⁻¹`:
    If `g ε * gInv ε = 1` for all `ε` near `0`, `gInv 0 * g 0 = 1`, and entrywise derivatives at `0`
    are `h` and `dgInv`, then `dgInv a b = - ∑ c, ∑ d, gInv 0 a c * h c d * gInv 0 d b`. -/
theorem hasDerivAt_inverse_metric_variation
    (g gInv : ℝ → Matrix (Fin 4) (Fin 4) ℝ)
    (h dgInv : Matrix (Fin 4) (Fin 4) ℝ)
    (hright : ∀ᶠ ε in nhds (0 : ℝ), g ε * gInv ε = 1)
    (hleft0 : gInv 0 * g 0 = 1)
    (hg : ∀ i j : Fin 4, HasDerivAt (fun ε => g ε i j) (h i j) 0)
    (hgInv : ∀ i j : Fin 4, HasDerivAt (fun ε => gInv ε i j) (dgInv i j) 0) :
    ∀ a b : Fin 4, dgInv a b = - ∑ c : Fin 4, ∑ d : Fin 4, gInv 0 a c * h c d * gInv 0 d b := by
  have hprod_deriv : ∀ c b : Fin 4,
      (∑ d : Fin 4, (h c d * gInv 0 d b + g 0 c d * dgInv d b)) = 0 := by
    intro c b
    have hsum_deriv : HasDerivAt (fun ε => (g ε * gInv ε) c b)
        (∑ d : Fin 4, (h c d * gInv 0 d b + g 0 c d * dgInv d b)) 0 := by
      have hterm : ∀ d ∈ (Finset.univ : Finset (Fin 4)),
          HasDerivAt (fun ε => g ε c d * gInv ε d b)
            (h c d * gInv 0 d b + g 0 c d * dgInv d b) 0 :=
        fun d _ => (hg c d).mul (hgInv d b)
      simpa [Matrix.mul_apply] using HasDerivAt.sum hterm
    have hconst : HasDerivAt (fun _ : ℝ => ((1 : Matrix (Fin 4) (Fin 4) ℝ) c b)) 0 0 :=
      hasDerivAt_const 0 _
    have heq : (fun ε => (g ε * gInv ε) c b) =ᶠ[nhds (0 : ℝ)]
        (fun _ => (1 : Matrix (Fin 4) (Fin 4) ℝ) c b) :=
      hright.mono fun ε hε => congrArg (fun M => M c b) hε
    have hconst' : HasDerivAt (fun ε => (g ε * gInv ε) c b) 0 0 :=
      hconst.congr_of_eventuallyEq heq
    exact hsum_deriv.unique hconst'
  intro a b
  have hzero : ∑ c : Fin 4, gInv 0 a c *
      (∑ d : Fin 4, (h c d * gInv 0 d b + g 0 c d * dgInv d b)) = 0 :=
    Finset.sum_eq_zero fun c _ => by rw [hprod_deriv c b, mul_zero]
  have hsplit :
      ∑ c : Fin 4, gInv 0 a c *
        (∑ d : Fin 4, (h c d * gInv 0 d b + g 0 c d * dgInv d b)) =
      (∑ c : Fin 4, ∑ d : Fin 4, gInv 0 a c * h c d * gInv 0 d b) +
        (∑ d : Fin 4, (∑ c : Fin 4, gInv 0 a c * g 0 c d) * dgInv d b) := by
    simp_rw [Finset.mul_sum, mul_add, Finset.sum_add_distrib]
    congr 1
    · refine Finset.sum_congr rfl fun c _ => Finset.sum_congr rfl fun d _ => by ring
    · rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun d _ => ?_
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun c _ => by ring
  have hident : ∑ d : Fin 4, (∑ c : Fin 4, gInv 0 a c * g 0 c d) * dgInv d b = dgInv a b := by
    have hcol : ∀ d : Fin 4, ∑ c : Fin 4, gInv 0 a c * g 0 c d = if a = d then 1 else 0 := by
      intro d
      have h1 := congrArg (fun M => M a d) hleft0
      simpa [Matrix.mul_apply, Matrix.one_apply] using h1
    simp_rw [hcol]
    simp
  rw [hsplit, hident] at hzero
  linarith

/-! ## Part 2: Exact 4D Palatini Identity `δR_{ab} = ∇_ρ (δΓ^ρ_{ab}) - ∇_b (δΓ^ρ_{aρ})` -/

/-- Covariant derivative `∇_μ T^ρ_{ab}` of a `(1,2)`-tensor `T^ρ_{ab}` with partial derivatives
    `dT μ ρ a b = ∂_μ T^ρ_{ab}` and connection coefficients `Γ^ρ_{μσ}`. -/
def covDeriv12 (Γ T : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (dT : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (μ ρ a b : Fin 4) : ℝ :=
  dT μ ρ a b
    + ∑ σ : Fin 4, Γ ρ μ σ * T σ a b
    - ∑ σ : Fin 4, Γ σ μ a * T ρ σ b
    - ∑ σ : Fin 4, Γ σ μ b * T ρ a σ

/-- First variation `δR_{ab}` of the Ricci tensor
    `R_{ab} = ∂_ρ Γ^ρ_{ab} - ∂_b Γ^ρ_{aρ} + Γ^ρ_{ρσ} Γ^σ_{ab} - Γ^ρ_{bσ} Γ^σ_{aρ}`
    under a connection variation `Γ ↦ Γ + ε δΓ` with partial derivatives `d_δΓ μ ρ a b = ∂_μ (δΓ^ρ_{ab})`. -/
def ricciVariation (Γ δΓ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (d_δΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (a b : Fin 4) : ℝ :=
  (∑ ρ : Fin 4, d_δΓ ρ ρ a b) - (∑ ρ : Fin 4, d_δΓ b ρ a ρ)
    + (∑ ρ : Fin 4, ∑ σ : Fin 4, (δΓ ρ ρ σ * Γ σ a b + Γ ρ ρ σ * δΓ σ a b))
    - (∑ ρ : Fin 4, ∑ σ : Fin 4, (δΓ ρ b σ * Γ σ a ρ + Γ ρ b σ * δΓ σ a ρ))

/-- **Exact 4D Palatini Identity**:
    For any torsion-free connection `Γ^ρ_{ab} = Γ^ρ_{ba}` and symmetric connection variation
    `δΓ^ρ_{ab} = δΓ^ρ_{ba}`, the first variation of the Ricci tensor equals the exact covariant
    divergence difference `∑_ρ (∇_ρ (δΓ^ρ_{ab}) - ∇_b (δΓ^ρ_{aρ}))`. -/
theorem palatini_ricci_variation_exact
    (Γ δΓ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (d_δΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hΓ_sym : ∀ ρ i j : Fin 4, Γ ρ i j = Γ ρ j i)
    (hδΓ_sym : ∀ ρ i j : Fin 4, δΓ ρ i j = δΓ ρ j i)
    (a b : Fin 4) :
    ricciVariation Γ δΓ d_δΓ a b =
      ∑ ρ : Fin 4, (covDeriv12 Γ δΓ d_δΓ ρ ρ a b - covDeriv12 Γ δΓ d_δΓ b ρ a ρ) := by
  unfold ricciVariation covDeriv12
  simp_rw [Finset.sum_sub_distrib, Finset.sum_add_distrib]
  -- Cancel the two `(Γ σ ρ a * δΓ ρ σ b)` vs `(Γ σ b a * δΓ ρ σ ρ)`? Wait: let's match terms!
  -- First, note:
  -- S1 = ∑ ρ, ∑ σ, Γ ρ ρ σ * δΓ σ a b
  -- S2 = ∑ ρ, ∑ σ, Γ σ ρ a * δΓ ρ σ b
  -- S3 = ∑ ρ, ∑ σ, Γ σ ρ b * δΓ ρ a σ
  -- S4 = ∑ ρ, ∑ σ, Γ ρ b σ * δΓ σ a ρ
  -- S5 = ∑ ρ, ∑ σ, Γ σ b a * δΓ ρ σ ρ
  -- S6 = ∑ ρ, ∑ σ, Γ σ b ρ * δΓ ρ a σ
  -- Notice S3 = S6 (by symmetry of Γ in lower indices: Γ σ ρ b = Γ σ b ρ)!
  -- Notice S2 = ∑ ρ, ∑ σ, Γ ρ b σ * δΓ σ a ρ? No:
  -- Wait: S5 = ∑ ρ, ∑ σ, Γ σ b a * δΓ ρ σ ρ = ∑ ρ, ∑ σ, δΓ ρ ρ σ * Γ σ a b (by swapping ρ, σ? No, Γ σ b a = Γ σ a b and δΓ ρ σ ρ = δΓ ρ ρ σ)!
  -- And S2 = ∑ ρ, ∑ σ, Γ σ ρ a * δΓ ρ σ b: swap ρ ↔ σ → ∑ σ, ∑ ρ, Γ ρ σ a * δΓ σ ρ b = ∑ ρ, ∑ σ, δΓ ρ b σ * Γ σ a ρ!
  have hS3_eq_S6 :
      (∑ ρ : Fin 4, ∑ σ : Fin 4, Γ σ ρ b * δΓ ρ a σ) =
      (∑ ρ : Fin 4, ∑ σ : Fin 4, Γ σ b ρ * δΓ ρ a σ) := by
    refine Finset.sum_congr rfl fun ρ _ => Finset.sum_congr rfl fun σ _ => ?_
    rw [hΓ_sym σ ρ b]
  have hS5_eq :
      (∑ ρ : Fin 4, ∑ σ : Fin 4, Γ σ b a * δΓ ρ σ ρ) =
      (∑ ρ : Fin 4, ∑ σ : Fin 4, δΓ ρ ρ σ * Γ σ a b) := by
    refine Finset.sum_congr rfl fun ρ _ => Finset.sum_congr rfl fun σ _ => ?_
    rw [hΓ_sym σ b a, hδΓ_sym ρ σ ρ, mul_comm]
  have hS2_eq :
      (∑ ρ : Fin 4, ∑ σ : Fin 4, Γ σ ρ a * δΓ ρ σ b) =
      (∑ ρ : Fin 4, ∑ σ : Fin 4, δΓ ρ b σ * Γ σ a ρ) := by
    refine Finset.sum_congr rfl fun ρ _ => Finset.sum_congr rfl fun σ _ => ?_
    rw [hΓ_sym σ ρ a, hδΓ_sym ρ σ b, mul_comm]
  rw [hS3_eq_S6, hS5_eq, hS2_eq]
  ring

/-! ## Part 3: Exact First Variation of the Einstein–Hilbert–`Λ` Density `√V (α₀ + α₂ R)` -/

/-- Contravariant Ricci tensor `R^{ab} = ∑_{c,d} g^{ac} g^{bd} R_{cd}`. -/
def ricciUp (gInv R_dn : Matrix (Fin 4) (Fin 4) ℝ) (a b : Fin 4) : ℝ :=
  ∑ c : Fin 4, ∑ d : Fin 4, gInv a c * gInv b d * R_dn c d

/-- Contravariant Einstein tensor `G^{ab} = R^{ab} - (1/2) R g^{ab}`. -/
noncomputable def einsteinUp (gInv R_dn : Matrix (Fin 4) (Fin 4) ℝ) (R : ℝ) (a b : Fin 4) : ℝ :=
  ricciUp gInv R_dn a b - (1 / 2 : ℝ) * R * gInv a b

/-- **Exact First Variation of the 4D Einstein–Hilbert–`Λ` Lagrangian Density**:
    Combining:
    - Jacobi volume variation `δ(√V) = (1/2) √V ∑ g^{ab} h_{ab}`,
    - Exact inverse-metric variation `δ(g^{ab}) = - ∑ g^{ac} h_{cd} g^{db}`, and
    - Scalar curvature `R = ∑ g^{ab} R_{ab}`,
    the pointwise first variation of `L(ε) = √(V ε) * (α₀ + α₂ * ∑_{a,b} gInv ε a b * R_dn ε a b)`
    splits identically into the bulk Einstein–Hilbert–`Λ` variation plus the Palatini divergence term
    `α₂ * √(V 0) * ∑_{a,b} gInv 0 a b * δR_dn a b`. -/
theorem einstein_hilbert_lambda_first_variation_exact
    (α₀ α₂ : ℝ)
    (V : ℝ → ℝ) (g gInv R_dn : ℝ → Matrix (Fin 4) (Fin 4) ℝ)
    (h dgInv dR_dn : Matrix (Fin 4) (Fin 4) ℝ)
    (hV_pos : 0 < V 0)
    (hV_deriv : HasDerivAt V (V 0 * ∑ a : Fin 4, ∑ b : Fin 4, gInv 0 a b * h a b) 0)
    (hright : ∀ᶠ ε in nhds (0 : ℝ), g ε * gInv ε = 1)
    (hleft0 : gInv 0 * g 0 = 1)
    (hgInv_sym0 : ∀ a b : Fin 4, gInv 0 a b = gInv 0 b a)
    (hg : ∀ i j : Fin 4, HasDerivAt (fun ε => g ε i j) (h i j) 0)
    (hgInv : ∀ i j : Fin 4, HasDerivAt (fun ε => gInv ε i j) (dgInv i j) 0)
    (hR_dn : ∀ i j : Fin 4, HasDerivAt (fun ε => R_dn ε i j) (dR_dn i j) 0) :
    let R0 : ℝ := ∑ a : Fin 4, ∑ b : Fin 4, gInv 0 a b * R_dn 0 a b
    HasDerivAt
      (fun ε => Real.sqrt (V ε) * (α₀ + α₂ * ∑ a : Fin 4, ∑ b : Fin 4, gInv ε a b * R_dn ε a b))
      (Real.sqrt (V 0) *
          (∑ a : Fin 4, ∑ b : Fin 4,
            ((1 / 2 : ℝ) * α₀ * gInv 0 a b - α₂ * einsteinUp (gInv 0) (R_dn 0) R0 a b) * h a b)
        + α₂ * Real.sqrt (V 0) * (∑ a : Fin 4, ∑ b : Fin 4, gInv 0 a b * dR_dn a b))
      0 := by
  intro R0
  have hsqrt := hasDerivAt_sqrt_volume_variation hV_pos hV_deriv
  have hdgInv_eq := hasDerivAt_inverse_metric_variation g gInv h dgInv hright hleft0 hg hgInv
  have hR_deriv : HasDerivAt (fun ε => ∑ a : Fin 4, ∑ b : Fin 4, gInv ε a b * R_dn ε a b)
      (∑ a : Fin 4, ∑ b : Fin 4, (dgInv a b * R_dn 0 a b + gInv 0 a b * dR_dn a b)) 0 := by
    have hinner : ∀ a ∈ (Finset.univ : Finset (Fin 4)),
        HasDerivAt (fun ε => ∑ b : Fin 4, gInv ε a b * R_dn ε a b)
          (∑ b : Fin 4, (dgInv a b * R_dn 0 a b + gInv 0 a b * dR_dn a b)) 0 := by
      intro a _
      have ht : ∀ b ∈ (Finset.univ : Finset (Fin 4)),
          HasDerivAt (fun ε => gInv ε a b * R_dn ε a b)
            (dgInv a b * R_dn 0 a b + gInv 0 a b * dR_dn a b) 0 :=
        fun b _ => (hgInv a b).mul (hR_dn a b)
      simpa using HasDerivAt.sum ht
    simpa using HasDerivAt.sum hinner
  have hbracket : HasDerivAt
      (fun ε => α₀ + α₂ * ∑ a : Fin 4, ∑ b : Fin 4, gInv ε a b * R_dn ε a b)
      (α₂ * ∑ a : Fin 4, ∑ b : Fin 4, (dgInv a b * R_dn 0 a b + gInv 0 a b * dR_dn a b)) 0 := by
    have h := (hasDerivAt_const 0 α₀).add (hR_deriv.const_mul α₂)
    convert h using 1
    ring
  have hprod := hsqrt.mul hbracket
  convert hprod using 1
  -- Prove the exact algebraic identity equating the derivative to the Einstein–Hilbert–Λ + Palatini form
  have hdgInv_contract :
      (∑ a : Fin 4, ∑ b : Fin 4, dgInv a b * R_dn 0 a b) =
      - ∑ c : Fin 4, ∑ d : Fin 4, ricciUp (gInv 0) (R_dn 0) c d * h c d := by
    have h1 : ∀ a b : Fin 4, dgInv a b * R_dn 0 a b =
        - ∑ c : Fin 4, ∑ d : Fin 4, (gInv 0 a c * gInv 0 d b * R_dn 0 a b) * h c d := by
      intro a b
      rw [hdgInv_eq a b, neg_mul, Finset.sum_mul]
      congr 1
      refine Finset.sum_congr rfl fun c _ => ?_
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun d _ => by ring
    simp_rw [h1, Finset.sum_neg_distrib]
    congr 1
    -- Swap sums `(a, b)` with `(c, d)`
    calc
      ∑ a : Fin 4, ∑ b : Fin 4, ∑ c : Fin 4, ∑ d : Fin 4,
          (gInv 0 a c * gInv 0 d b * R_dn 0 a b) * h c d
        = ∑ a : Fin 4, ∑ c : Fin 4, ∑ b : Fin 4, ∑ d : Fin 4,
          (gInv 0 a c * gInv 0 d b * R_dn 0 a b) * h c d := by
          refine Finset.sum_congr rfl fun a _ => Finset.sum_comm
      _ = ∑ c : Fin 4, ∑ a : Fin 4, ∑ b : Fin 4, ∑ d : Fin 4,
          (gInv 0 a c * gInv 0 d b * R_dn 0 a b) * h c d := by
          exact Finset.sum_comm
      _ = ∑ c : Fin 4, ∑ a : Fin 4, ∑ d : Fin 4, ∑ b : Fin 4,
          (gInv 0 a c * gInv 0 d b * R_dn 0 a b) * h c d := by
          refine Finset.sum_congr rfl fun c _ => Finset.sum_congr rfl fun a _ => Finset.sum_comm
      _ = ∑ c : Fin 4, ∑ d : Fin 4, ∑ a : Fin 4, ∑ b : Fin 4,
          (gInv 0 a c * gInv 0 d b * R_dn 0 a b) * h c d := by
          refine Finset.sum_congr rfl fun c _ => Finset.sum_comm
      _ = ∑ c : Fin 4, ∑ d : Fin 4, ricciUp (gInv 0) (R_dn 0) c d * h c d := by
          refine Finset.sum_congr rfl fun c _ => Finset.sum_congr rfl fun d _ => ?_
          unfold ricciUp
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun a _ => ?_
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun b _ => ?_
          rw [hgInv_sym0 a c, hgInv_sym0 d b]
  have hsum_split :
      (∑ a : Fin 4, ∑ b : Fin 4, (dgInv a b * R_dn 0 a b + gInv 0 a b * dR_dn a b)) =
      (- ∑ a : Fin 4, ∑ b : Fin 4, ricciUp (gInv 0) (R_dn 0) a b * h a b) +
        (∑ a : Fin 4, ∑ b : Fin 4, gInv 0 a b * dR_dn a b) := by
    simp_rw [Finset.sum_add_distrib]
    rw [hdgInv_contract]
  rw [hsum_split]
  have hlhs_expand :
      ∑ a : Fin 4, ∑ b : Fin 4,
        ((1 / 2 : ℝ) * α₀ * gInv 0 a b - α₂ * einsteinUp (gInv 0) (R_dn 0) R0 a b) * h a b =
      (1 / 2 : ℝ) * (α₀ + α₂ * R0) * (∑ a : Fin 4, ∑ b : Fin 4, gInv 0 a b * h a b) -
        α₂ * (∑ a : Fin 4, ∑ b : Fin 4, ricciUp (gInv 0) (R_dn 0) a b * h a b) := by
    unfold einsteinUp
    have hterm : ∀ a b : Fin 4,
        ((1 / 2 : ℝ) * α₀ * gInv 0 a b -
          α₂ * (ricciUp (gInv 0) (R_dn 0) a b - (1 / 2 : ℝ) * R0 * gInv 0 a b)) * h a b =
        ((1 / 2 : ℝ) * (α₀ + α₂ * R0)) * (gInv 0 a b * h a b) -
          α₂ * (ricciUp (gInv 0) (R_dn 0) a b * h a b) := by
      intro a b; ring
    simp_rw [hterm, Finset.sum_sub_distrib, ← Finset.mul_sum]
  rw [hlhs_expand]
  change _ = (1 / 2 : ℝ) * Real.sqrt (V 0) * (∑ a : Fin 4, ∑ b : Fin 4, gInv 0 a b * h a b) *
      (α₀ + α₂ * R0) + Real.sqrt (V 0) * (α₂ *
        ((- ∑ a : Fin 4, ∑ b : Fin 4, ricciUp (gInv 0) (R_dn 0) a b * h a b) +
          ∑ a : Fin 4, ∑ b : Fin 4, gInv 0 a b * dR_dn a b))
  ring

/-! ## Part 4: Diffeomorphism Invariance, Contracted Bianchi Identity & Covariant Conservation -/

/-- Infinitesimal diffeomorphism (Lie-derivative) metric variation
    `h_ξ(a, b) = ∇_a ξ_b + ∇_b ξ_a` generated by a covector field `ξ` with covariant derivative `∇ξ`. -/
def lieMetricVar (nablaXi : Fin 4 → Fin 4 → ℝ) (a b : Fin 4) : ℝ :=
  nablaXi a b + nablaXi b a

theorem lieMetricVar_sym (nablaXi : Fin 4 → Fin 4 → ℝ) (a b : Fin 4) :
    lieMetricVar nablaXi a b = lieMetricVar nablaXi b a := by
  unfold lieMetricVar; ring

/-- **Pointwise Integration-by-Parts Identity for Symmetric Tensor Contraction with a Lie Variation**:
    For any symmetric tensor `E^{ab} = E^{ba}`, covector `ξ_b`, covariant derivative `∇_a ξ_b`,
    divergence `divE b = ∑_a ∇_a E^{ab}`, and total flux divergence `divFlux = ∑_a ∇_a (∑_b E^{ab} ξ_b)`
    satisfying the Leibniz rule `divFlux = ∑_b (divE b * ξ_b) + ∑_a ∑_b E^{ab} * ∇_a ξ_b`:
    `∑_a ∑_b E^{ab} (∇_a ξ_b + ∇_b ξ_a) = 2 * divFlux - 2 * ∑_b divE b * ξ_b`. -/
theorem symmetric_tensor_lie_contraction_ibp
    (E nablaXi : Fin 4 → Fin 4 → ℝ)
    (xi divE : Fin 4 → ℝ) (divFlux : ℝ)
    (hE_sym : ∀ a b : Fin 4, E a b = E b a)
    (hleibniz : divFlux = (∑ b : Fin 4, divE b * xi b) +
      (∑ a : Fin 4, ∑ b : Fin 4, E a b * nablaXi a b)) :
    ∑ a : Fin 4, ∑ b : Fin 4, E a b * lieMetricVar nablaXi a b =
      2 * divFlux - 2 * ∑ b : Fin 4, divE b * xi b := by
  unfold lieMetricVar
  simp_rw [mul_add, Finset.sum_add_distrib]
  have hswap : (∑ a : Fin 4, ∑ b : Fin 4, E a b * nablaXi b a) =
      (∑ a : Fin 4, ∑ b : Fin 4, E a b * nablaXi a b) := by
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
    rw [hE_sym b a]
  rw [hswap, hleibniz]
  ring

/-- **Noether's Second Theorem in `L¹` (Diffeomorphism Invariance ⇒ Covariant Divergence-Free `μ`-a.e.)**:
    If `w(x) > 0` `μ`-a.e. and a divergence vector field `divE : X → Fin 4 → ℝ` satisfies
    `∫ x, w x * (∑ b, divE x b * ξ x b) ∂μ = 0` for all bounded measurable covector test fields `ξ`
    (the integrated form of `δ_ξ S = 0` after integrating by parts on a closed manifold with vanishing
    boundary flux), then `∀ b : Fin 4, ∀ᵐ x ∂μ, divE x b = 0`. -/
theorem diffeomorphism_invariance_implies_div_free_ae
    {X : Type*} [MeasurableSpace X] (μ : Measure X)
    (w : X → ℝ) (divE : X → Fin 4 → ℝ)
    (hw_pos : ∀ᵐ x ∂μ, 0 < w x)
    (hInt : ∀ b : Fin 4, Integrable (fun x : X => w x * divE x b) μ)
    (hdiffeo : ∀ ξ : X → Fin 4 → ℝ,
      (∀ b : Fin 4, AEStronglyMeasurable (fun x => ξ x b) μ) →
      (∀ x b, |ξ x b| ≤ 1) →
      ∫ x : X, w x * (∑ b : Fin 4, divE x b * ξ x b) ∂μ = 0) :
    ∀ b : Fin 4, ∀ᵐ x ∂μ, divE x b = 0 := by
  intro b
  let F : X → ℝ := fun x => w x * divE x b
  have hF_zero : F =ᵐ[μ] 0 := by
    refine du_bois_reymond_ae_eq_zero μ F (hInt b) ?_
    intro s hs_meas hs_bound
    let ξ : X → Fin 4 → ℝ := fun x c => if c = b then s x else 0
    have hξ_meas : ∀ c : Fin 4, AEStronglyMeasurable (fun x => ξ x c) μ := by
      intro c
      dsimp only [ξ]
      by_cases hcb : c = b
      · simp [hcb, hs_meas]
      · simp [hcb, aestronglyMeasurable_const]
    have hξ_bound : ∀ x c, |ξ x c| ≤ 1 := by
      intro x c
      dsimp only [ξ]
      split_ifs
      · exact hs_bound x
      · norm_num
    have h0 := hdiffeo ξ hξ_meas hξ_bound
    have hrew : (fun x : X => w x * ∑ c : Fin 4, divE x c * ξ x c) = (fun x : X => F x * s x) := by
      ext x
      dsimp only [ξ, F]
      have hsum : ∑ c : Fin 4, divE x c * (if c = b then s x else 0) = divE x b * s x := by
        simp [mul_ite]
      rw [hsum]
      ring
    rwa [hrew] at h0
  filter_upwards [hw_pos, hF_zero] with x hwx hFx
  exact (mul_eq_zero.mp hFx).resolve_left hwx.ne'

/-- **Contracted Bianchi Identity (`∇_a G^{ab} = 0` a.e.) & Covariant Stress-Energy Conservation
    (`∇_a T^{ab} = 0` a.e.)**:
    1. Diffeomorphism invariance of the Einstein–Hilbert–`Λ` action gives
       `∇_a (G^{ab} + Λ g^{ab}) = 0` `μ`-a.e.
    2. Metric compatibility (`∇_a g^{ab} = 0` `μ`-a.e.) immediately yields the **contracted Bianchi
       identity** `∇_a G^{ab} = 0` `μ`-a.e.
    3. Together with the divergence of the 10-component Einstein field equations
       `divG + Λ * divg = κ * divT` (`κ ≠ 0`), this proves **covariant conservation of the
       stress-energy tensor** `∇_a T^{ab} = 0` `μ`-a.e. -/
theorem contracted_bianchi_and_stress_energy_conservation_ae
    {X : Type*} [MeasurableSpace X] (μ : Measure X)
    (Λ κ : ℝ) (hκ : κ ≠ 0)
    (w : X → ℝ) (divG divg divT : X → Fin 4 → ℝ)
    (hw_pos : ∀ᵐ x ∂μ, 0 < w x)
    (hInt_EH : ∀ b : Fin 4, Integrable (fun x : X => w x * (divG x b + Λ * divg x b)) μ)
    (hdiffeo_EH : ∀ ξ : X → Fin 4 → ℝ,
      (∀ b : Fin 4, AEStronglyMeasurable (fun x => ξ x b) μ) →
      (∀ x b, |ξ x b| ≤ 1) →
      ∫ x : X, w x * (∑ b : Fin 4, (divG x b + Λ * divg x b) * ξ x b) ∂μ = 0)
    (hmetric_compat : ∀ b : Fin 4, ∀ᵐ x ∂μ, divg x b = 0)
    (hEin_div : ∀ b : Fin 4, ∀ᵐ x ∂μ, divG x b + Λ * divg x b = κ * divT x b) :
    (∀ b : Fin 4, ∀ᵐ x ∂μ, divG x b = 0) ∧
    (∀ b : Fin 4, ∀ᵐ x ∂μ, divT x b = 0) := by
  have hEH_zero : ∀ b : Fin 4, ∀ᵐ x ∂μ, divG x b + Λ * divg x b = 0 :=
    diffeomorphism_invariance_implies_div_free_ae μ w
      (fun x b => divG x b + Λ * divg x b) hw_pos hInt_EH hdiffeo_EH
  constructor
  · intro b
    filter_upwards [hEH_zero b, hmetric_compat b] with x h1 h2
    rw [h2, mul_zero, add_zero] at h1
    exact h1
  · intro b
    filter_upwards [hEH_zero b, hEin_div b] with x h1 h2
    have hκT : κ * divT x b = 0 := by linarith
    exact (mul_eq_zero.mp hκT).resolve_left hκ

end D0.Condensed.PalatiniBianchiConservation
