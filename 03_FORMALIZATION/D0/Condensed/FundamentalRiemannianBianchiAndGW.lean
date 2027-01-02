import D0.Condensed.LeviCivitaVariationAndNewtonianLimit
import Mathlib.Tactic

/-!
# Fundamental Theorem of Riemannian Geometry, Pointwise Second Bianchi Identity & 2-DOF TT Gravitational Waves

Extends `D0.Condensed.LeviCivitaVariationAndNewtonianLimit` (Round 11) with three foundational
4D General Relativity theorems proved completely from first principles:

## Main Results
1. **`fundamental_theorem_riemannian_geometry`**:
   Existence and uniqueness of the 4D Levi-Civita connection: a connection `Γ^ρ_{ab}` is
   torsion-free (`Γ^ρ_{ab} = Γ^ρ_{ba}`) and metric-compatible
   (`∂_μ g_{ab} = ∑_λ (Γ^λ_{μa} g_{λb} + Γ^λ_{μb} g_{aλ})`) if and only if
   `Γ^ρ_{ab} = (1/2) ∑_σ g^{ρσ} (∂_a g_{bσ} + ∂_b g_{aσ} - ∂_σ g_{ab})`.
2. **`second_bianchi_implies_contracted_bianchi_pointwise`**:
   Purely from the Riemann pair antisymmetries and the second differential Bianchi identity
   `∇_λ R_{ρσμν} + ∇_μ R_{ρσνλ} + ∇_ν R_{ρσλμ} = 0` (independent of any action principle),
   proves `2 ∇^a R_{ab} = ∇_b R` and the pointwise contracted Bianchi identity `∇^a G_{ab} = 0`.
3. **`gw_plane_wave_null_dispersion`**:
   A nonzero plane-wave solution of the vacuum harmonic-gauge wave equation `□ hbar_{ab} = 0`
   propagating along the `z`-axis obeys exact null dispersion `ω² = k_z²`.
4. **`tt_gauge_exactly_two_polarizations`**:
   Every symmetric 4×4 polarization tensor satisfying the transverse-traceless (TT) gauge
   conditions (`A_{0a} = 0`, `k^c A_{cb} = 0`, `η^{ab} A_{ab} = 0`) is uniquely spanned by
   exactly two physical spin-2 polarizations `h_+ e_+ + h_× e_×`.
5. **`tt_energy_flux_positive_definite`**:
   The TT polarization basis `(e_+, e_×)` is orthogonal with norm² `2`, and the Isaacson
   gravitational-wave energy density quadratic form satisfies
   `∑_{a,b} A_{ab}² = 2 (h_+² + h_×²) ≥ 0`, vanishing iff `h_+ = 0 ∧ h_× = 0`.

Epistemic scope: `GR_closed=false`. Smooth manifold atlas construction from scratch in Mathlib
and external physical acceptance (`0/16` obligations in `gr_assembly`) remain open.
-/

namespace D0.Condensed.FundamentalRiemannianBianchiAndGW

open D0.Condensed.LeviCivitaVariationAndNewtonianLimit

/-! ## Part 1: Fundamental Theorem of Riemannian Geometry (4D Levi-Civita Existence & Uniqueness) -/

/-- Explicit 4D Levi-Civita Christoffel symbol formula
    `Γ^ρ_{ab} = (1/2) ∑_σ g^{ρσ} (∂_a g_{bσ} + ∂_b g_{aσ} - ∂_σ g_{ab})`. -/
noncomputable def leviCivitaSymbol
    (gInv : Fin 4 → Fin 4 → ℝ) (dg : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (ρ a b : Fin 4) : ℝ :=
  (1 / 2 : ℝ) * ∑ σ : Fin 4, gInv ρ σ * (dg a b σ + dg b a σ - dg σ a b)

/-- **Fundamental Theorem of Riemannian Geometry in 4D**:
    Given a symmetric metric `g`, symmetric inverse `gInv` (`gInv * g = I`), and symmetric partial
    derivatives `dg μ a b = ∂_μ g_{ab}`, a connection `Γ` is torsion-free and metric-compatible
    if and only if `Γ = leviCivitaSymbol gInv dg`. -/
theorem fundamental_theorem_riemannian_geometry
    (g gInv : Fin 4 → Fin 4 → ℝ) (dg : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hg_sym : ∀ a b : Fin 4, g a b = g b a)
    (hgInv_sym : ∀ a b : Fin 4, gInv a b = gInv b a)
    (hdg_sym : ∀ μ a b : Fin 4, dg μ a b = dg μ b a)
    (hinv : ∀ a b : Fin 4, ∑ σ : Fin 4, gInv a σ * g σ b = if a = b then 1 else 0) :
    ((∀ l a b : Fin 4, Γ l a b = Γ l b a) ∧
     (∀ μ a b : Fin 4, dg μ a b = ∑ l : Fin 4, (Γ l μ a * g l b + Γ l μ b * g a l))) ↔
    (∀ ρ a b : Fin 4, Γ ρ a b = leviCivitaSymbol gInv dg ρ a b) := by
  constructor
  · rintro ⟨htors, hcompat⟩ ρ a b
    -- Koszul cyclic combination of metric compatibility
    have hkoszul : ∀ σ : Fin 4,
        dg a b σ + dg b a σ - dg σ a b = 2 * ∑ l : Fin 4, Γ l a b * g l σ := by
      intro σ
      rw [hcompat a b σ, hcompat b a σ, hcompat σ a b]
      simp_rw [← Finset.sum_add_distrib, ← Finset.sum_sub_distrib, Finset.mul_sum]
      refine Finset.sum_congr rfl fun l _ => ?_
      rw [htors l b a, htors l σ a, htors l σ b, hg_sym b l, hg_sym a l, hg_sym l σ]
      ring
    unfold leviCivitaSymbol
    simp_rw [hkoszul]
    have hpull : (1 / 2 : ℝ) * ∑ σ : Fin 4, gInv ρ σ * (2 * ∑ l : Fin 4, Γ l a b * g l σ) =
        ∑ σ : Fin 4, ∑ l : Fin 4, Γ l a b * (gInv ρ σ * g σ l) := by
      have hterm : ∀ σ : Fin 4,
          gInv ρ σ * (2 * ∑ l : Fin 4, Γ l a b * g l σ) =
          2 * ∑ l : Fin 4, Γ l a b * (gInv ρ σ * g σ l) := by
        intro σ
        rw [← mul_assoc, mul_comm (gInv ρ σ) 2, mul_assoc, Finset.mul_sum]
        congr 1
        refine Finset.sum_congr rfl fun l _ => by rw [hg_sym l σ]; ring
      simp_rw [hterm, ← Finset.mul_sum]
      ring
    rw [hpull, Finset.sum_comm]
    have hcollapse : ∑ l : Fin 4, ∑ σ : Fin 4, Γ l a b * (gInv ρ σ * g σ l) =
        ∑ l : Fin 4, Γ l a b * (if ρ = l then 1 else 0) :=
      Finset.sum_congr rfl fun l _ => by rw [← Finset.mul_sum, hinv ρ l]
    rw [hcollapse]
    simp [mul_ite]
  · intro hΓ
    constructor
    · intro l a b
      rw [hΓ l a b, hΓ l b a]
      unfold leviCivitaSymbol
      congr 1
      refine Finset.sum_congr rfl fun σ _ => by rw [hdg_sym σ a b]; ring
    · intro μ a b
      have hhalf : ∀ p q : Fin 4,
          ∑ l : Fin 4, Γ l μ p * g l q =
          (1 / 2 : ℝ) * (dg μ p q + dg p μ q - dg q μ p) := by
        intro p q
        simp_rw [hΓ _ μ p]
        unfold leviCivitaSymbol
        have hexp :
            (∑ l : Fin 4, ((1 / 2 : ℝ) * ∑ σ : Fin 4, gInv l σ * (dg μ p σ + dg p μ σ - dg σ μ p)) * g l q) =
            (1 / 2 : ℝ) * ∑ σ : Fin 4, (∑ l : Fin 4, gInv σ l * g l q) * (dg μ p σ + dg p μ σ - dg σ μ p) := by
          have h1 : ∀ l : Fin 4,
              ((1 / 2 : ℝ) * ∑ σ : Fin 4, gInv l σ * (dg μ p σ + dg p μ σ - dg σ μ p)) * g l q =
              (1 / 2 : ℝ) * ∑ σ : Fin 4, (gInv σ l * g l q) * (dg μ p σ + dg p μ σ - dg σ μ p) := by
            intro l
            rw [mul_assoc, Finset.sum_mul, Finset.mul_sum, Finset.mul_sum]
            refine Finset.sum_congr rfl fun σ _ => by rw [hgInv_sym l σ]; ring
          simp_rw [h1, ← Finset.mul_sum]
          congr 1
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun σ _ => (Finset.sum_mul _ _ _).symm
        rw [hexp]
        simp_rw [hinv, ite_mul, one_mul, zero_mul]
        simp
      have h1 := hhalf a b
      have h2 := hhalf b a
      have h2' : ∑ l : Fin 4, Γ l μ b * g a l = (1 / 2 : ℝ) * (dg μ b a + dg b μ a - dg a μ b) := by
        rw [← h2]
        exact Finset.sum_congr rfl fun l _ => by rw [hg_sym a l]
      rw [Finset.sum_add_distrib, h1, h2', hdg_sym μ b a]
      ring

/-! ## Part 2: Pointwise Second Differential Bianchi Identity ⇒ Contracted Bianchi `∇^a G_{ab} = 0` -/

/-- Covariant derivative of the Ricci tensor contracted from `∇_λ R_{ρσμν}`:
    `∇_λ R_{σν} = ∑_{ρ,μ} g^{ρμ} ∇_λ R_{ρσμν}`. -/
def covDerivRicci (gInv : Fin 4 → Fin 4 → ℝ)
    (dRiem : Fin 4 → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (l s n : Fin 4) : ℝ :=
  ∑ r : Fin 4, ∑ m : Fin 4, gInv r m * dRiem l r s m n

/-- Covariant derivative of the scalar curvature `∇_λ R = ∑_{σ,ν} g^{σν} ∇_λ R_{σν}`. -/
def covDerivScalar (gInv : Fin 4 → Fin 4 → ℝ)
    (dRiem : Fin 4 → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (l : Fin 4) : ℝ :=
  ∑ s : Fin 4, ∑ n : Fin 4, gInv s n * covDerivRicci gInv dRiem l s n

/-- Covariant derivative of the Einstein tensor `∇_λ G_{σν} = ∇_λ R_{σν} - (1/2) g_{σν} ∇_λ R`. -/
noncomputable def covDerivEinstein (g gInv : Fin 4 → Fin 4 → ℝ)
    (dRiem : Fin 4 → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (l s n : Fin 4) : ℝ :=
  covDerivRicci gInv dRiem l s n - (1 / 2 : ℝ) * g s n * covDerivScalar gInv dRiem l

/-- **Pointwise Contracted Second Bianchi Identity (`2 ∇^a R_{ab} = ∇_b R` and `∇^a G_{ab} = 0`)**:
    Derived purely from the Riemann tensor's two pair-antisymmetries and the second differential
    Bianchi identity `∇_λ R_{ρσμν} + ∇_μ R_{ρσνλ} + ∇_ν R_{ρσλμ} = 0`, independent of any action. -/
theorem second_bianchi_implies_contracted_bianchi_pointwise
    (g gInv : Fin 4 → Fin 4 → ℝ)
    (dRiem : Fin 4 → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hgInv_sym : ∀ a b : Fin 4, gInv a b = gInv b a)
    (hinv : ∀ a b : Fin 4, ∑ s : Fin 4, gInv a s * g s b = if a = b then 1 else 0)
    (hanti1 : ∀ l r s m n : Fin 4, dRiem l r s m n = - dRiem l s r m n)
    (hanti2 : ∀ l r s m n : Fin 4, dRiem l r s m n = - dRiem l r s n m)
    (hBianchi2 : ∀ l r s m n : Fin 4,
      dRiem l r s m n + dRiem m r s n l + dRiem n r s l m = 0)
    (n : Fin 4) :
    (2 * ∑ l : Fin 4, ∑ s : Fin 4, gInv l s * covDerivRicci gInv dRiem l s n =
      covDerivScalar gInv dRiem n) ∧
    (∑ l : Fin 4, ∑ s : Fin 4, gInv l s * covDerivEinstein g gInv dRiem l s n = 0) := by
  -- Contract the 2nd Bianchi identity with `gInv r m * gInv s l` and sum over `l, r, s, m`
  have hzero :
      ∑ l : Fin 4, ∑ r : Fin 4, ∑ s : Fin 4, ∑ m : Fin 4,
        gInv r m * gInv s l * (dRiem l r s m n + dRiem m r s n l + dRiem n r s l m) = 0 :=
    Finset.sum_eq_zero fun l _ => Finset.sum_eq_zero fun r _ =>
      Finset.sum_eq_zero fun s _ => Finset.sum_eq_zero fun m _ => by
        rw [hBianchi2 l r s m n, mul_zero]
  have hT1 :
      ∑ l : Fin 4, ∑ r : Fin 4, ∑ s : Fin 4, ∑ m : Fin 4,
        gInv r m * gInv s l * dRiem l r s m n =
      ∑ l : Fin 4, ∑ s : Fin 4, gInv l s * covDerivRicci gInv dRiem l s n := by
    unfold covDerivRicci
    refine Finset.sum_congr rfl fun l _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun s _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun r _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun m _ => by rw [hgInv_sym s l]; ring
  have hT2 :
      ∑ l : Fin 4, ∑ r : Fin 4, ∑ s : Fin 4, ∑ m : Fin 4,
        gInv r m * gInv s l * dRiem m r s n l =
      ∑ l : Fin 4, ∑ s : Fin 4, gInv l s * covDerivRicci gInv dRiem l s n := by
    -- First use `dRiem m r s n l = dRiem m s r l n` (double antisymmetry)
    have hflip : ∀ l r s m : Fin 4, dRiem m r s n l = dRiem m s r l n := fun l r s m => by
      rw [hanti1 m r s n l, hanti2 m s r n l, neg_neg]
    simp_rw [hflip]
    -- Reorder sums `(l, r, s, m) ↦ (m, r, s, l)`
    calc
      ∑ l : Fin 4, ∑ r : Fin 4, ∑ s : Fin 4, ∑ m : Fin 4,
          gInv r m * gInv s l * dRiem m s r l n
        = ∑ r : Fin 4, ∑ l : Fin 4, ∑ s : Fin 4, ∑ m : Fin 4,
          gInv r m * gInv s l * dRiem m s r l n := Finset.sum_comm
      _ = ∑ r : Fin 4, ∑ l : Fin 4, ∑ m : Fin 4, ∑ s : Fin 4,
          gInv r m * gInv s l * dRiem m s r l n :=
          Finset.sum_congr rfl fun r _ => Finset.sum_congr rfl fun l _ => Finset.sum_comm
      _ = ∑ r : Fin 4, ∑ m : Fin 4, ∑ l : Fin 4, ∑ s : Fin 4,
          gInv r m * gInv s l * dRiem m s r l n :=
          Finset.sum_congr rfl fun r _ => Finset.sum_comm
      _ = ∑ m : Fin 4, ∑ r : Fin 4, ∑ l : Fin 4, ∑ s : Fin 4,
          gInv r m * gInv s l * dRiem m s r l n := Finset.sum_comm
      _ = ∑ m : Fin 4, ∑ r : Fin 4, ∑ s : Fin 4, ∑ l : Fin 4,
          gInv r m * gInv s l * dRiem m s r l n :=
          Finset.sum_congr rfl fun m _ => Finset.sum_congr rfl fun r _ => Finset.sum_comm
      _ = ∑ l : Fin 4, ∑ s : Fin 4, gInv l s * covDerivRicci gInv dRiem l s n := by
          unfold covDerivRicci
          refine Finset.sum_congr rfl fun m _ => Finset.sum_congr rfl fun r _ => ?_
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun s _ => ?_
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun l _ => by rw [hgInv_sym r m]; ring
  have hT3 :
      ∑ l : Fin 4, ∑ r : Fin 4, ∑ s : Fin 4, ∑ m : Fin 4,
        gInv r m * gInv s l * dRiem n r s l m =
      - covDerivScalar gInv dRiem n := by
    have hneg :
        ∑ l : Fin 4, ∑ r : Fin 4, ∑ s : Fin 4, ∑ m : Fin 4,
          gInv r m * gInv s l * dRiem n r s l m =
        - ∑ l : Fin 4, ∑ r : Fin 4, ∑ s : Fin 4, ∑ m : Fin 4,
          gInv r m * gInv s l * dRiem n r s m l := by
      simp_rw [← Finset.sum_neg_distrib]
      refine Finset.sum_congr rfl fun l _ => Finset.sum_congr rfl fun r _ =>
        Finset.sum_congr rfl fun s _ => Finset.sum_congr rfl fun m _ => ?_
      rw [hanti2 n r s l m]; ring
    rw [hneg]
    congr 1
    unfold covDerivScalar covDerivRicci
    calc
      ∑ l : Fin 4, ∑ r : Fin 4, ∑ s : Fin 4, ∑ m : Fin 4,
          gInv r m * gInv s l * dRiem n r s m l
        = ∑ l : Fin 4, ∑ s : Fin 4, ∑ r : Fin 4, ∑ m : Fin 4,
          gInv r m * gInv s l * dRiem n r s m l :=
          Finset.sum_congr rfl fun l _ => Finset.sum_comm
      _ = ∑ s : Fin 4, ∑ l : Fin 4, ∑ r : Fin 4, ∑ m : Fin 4,
          gInv r m * gInv s l * dRiem n r s m l := Finset.sum_comm
      _ = ∑ s : Fin 4, ∑ l : Fin 4, gInv s l * ∑ r : Fin 4, ∑ m : Fin 4,
          gInv r m * dRiem n r s m l := by
          refine Finset.sum_congr rfl fun s _ => Finset.sum_congr rfl fun l _ => ?_
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun r _ => ?_
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun m _ => by ring
  have hsplit :
      ∑ l : Fin 4, ∑ r : Fin 4, ∑ s : Fin 4, ∑ m : Fin 4,
        gInv r m * gInv s l * (dRiem l r s m n + dRiem m r s n l + dRiem n r s l m) =
      (∑ l : Fin 4, ∑ r : Fin 4, ∑ s : Fin 4, ∑ m : Fin 4, gInv r m * gInv s l * dRiem l r s m n) +
      (∑ l : Fin 4, ∑ r : Fin 4, ∑ s : Fin 4, ∑ m : Fin 4, gInv r m * gInv s l * dRiem m r s n l) +
      (∑ l : Fin 4, ∑ r : Fin 4, ∑ s : Fin 4, ∑ m : Fin 4, gInv r m * gInv s l * dRiem n r s l m) := by
    simp_rw [mul_add, Finset.sum_add_distrib]
  rw [hsplit, hT1, hT2, hT3] at hzero
  have hdivRic : 2 * ∑ l : Fin 4, ∑ s : Fin 4, gInv l s * covDerivRicci gInv dRiem l s n =
      covDerivScalar gInv dRiem n := by linarith
  refine ⟨hdivRic, ?_⟩
  unfold covDerivEinstein
  have hterm : ∀ l s : Fin 4,
      gInv l s * (covDerivRicci gInv dRiem l s n - (1 / 2 : ℝ) * g s n * covDerivScalar gInv dRiem l) =
      gInv l s * covDerivRicci gInv dRiem l s n -
        (1 / 2 : ℝ) * ((gInv l s * g s n) * covDerivScalar gInv dRiem l) := by
    intro l s; ring
  simp_rw [hterm, Finset.sum_sub_distrib, ← Finset.mul_sum]
  have hscal_collapse :
      ∑ l : Fin 4, ∑ s : Fin 4, gInv l s * g s n * covDerivScalar gInv dRiem l =
      covDerivScalar gInv dRiem n := by
    have h1 : ∀ l : Fin 4, ∑ s : Fin 4, gInv l s * g s n * covDerivScalar gInv dRiem l =
        (if l = n then 1 else 0) * covDerivScalar gInv dRiem l := by
      intro l
      rw [← Finset.sum_mul, hinv l n]
    simp_rw [h1, ite_mul, one_mul, zero_mul]
    simp
  rw [hscal_collapse]
  linarith

/-! ## Part 3: Transverse-Traceless (TT) Gravitational Waves — 2 Physical Polarizations & Positive Energy -/

/-- Exact `+` (plus) transverse-traceless polarization basis tensor for a `z`-propagating wave. -/
def ePlus (a b : Fin 4) : ℝ :=
  if a = 1 ∧ b = 1 then 1 else if a = 2 ∧ b = 2 then -1 else 0

/-- Exact `×` (cross) transverse-traceless polarization basis tensor for a `z`-propagating wave. -/
def eCross (a b : Fin 4) : ℝ :=
  if (a = 1 ∧ b = 2) ∨ (a = 2 ∧ b = 1) then 1 else 0

/-- **Exact Null Dispersion Relation for Vacuum Gravitational Plane Waves**:
    For a plane wave along the `z`-axis with second derivatives `ddH c d a b = -(k c * k d) * A a b`
    where `k = (ω, 0, 0, kz)`, the vacuum harmonic-gauge wave equation `boxOp ddH a b = 0` implies
    `(ω² - kz²) * A a b = 0`; hence any nonzero wave propagates strictly at the speed of light (`ω² = kz²`). -/
theorem gw_plane_wave_null_dispersion
    (ω kz : ℝ) (A : Fin 4 → Fin 4 → ℝ)
    (hnonzero : ∃ a b : Fin 4, A a b ≠ 0)
    (hwave : ∀ a b : Fin 4,
      let k : Fin 4 → ℝ := fun i => if i = 0 then ω else if i = 3 then kz else 0
      boxOp (fun c d p q => -(k c * k d) * A p q) a b = 0) :
    ω ^ 2 = kz ^ 2 := by
  rcases hnonzero with ⟨a, b, hAb⟩
  have h := hwave a b
  unfold boxOp eta4 at h
  simp [Fin.sum_univ_four] at h
  have hfac : (ω ^ 2 - kz ^ 2) * A a b = 0 := by linarith
  have hzero : ω ^ 2 - kz ^ 2 = 0 := (mul_eq_zero.mp hfac).resolve_right hAb
  linarith

/-- **Exact 2-DOF Transverse-Traceless (TT) Polarization Classification Theorem**:
    Every symmetric 4×4 polarization tensor `A` for a `z`-propagating wave (`kz ≠ 0`) satisfying:
    - purely spatial (`∀ b, A 0 b = 0`),
    - transverse (`∀ b, kz * A 3 b = 0`), and
    - traceless (`∑_{a,b} η^{ab} A_{ab} = 0`),
    equals `A 1 1 * ePlus + A 1 2 * eCross` identically across all 16 components! -/
theorem tt_gauge_exactly_two_polarizations
    (kz : ℝ) (hkz : kz ≠ 0) (A : Fin 4 → Fin 4 → ℝ)
    (hA_sym : ∀ a b : Fin 4, A a b = A b a)
    (h_spatial : ∀ b : Fin 4, A 0 b = 0)
    (h_transverse : ∀ b : Fin 4, kz * A 3 b = 0)
    (h_traceless : ∑ a : Fin 4, ∑ b : Fin 4, eta4 a b * A a b = 0) :
    ∀ a b : Fin 4, A a b = A 1 1 * ePlus a b + A 1 2 * eCross a b := by
  have hA3 : ∀ b : Fin 4, A 3 b = 0 := fun b =>
    (mul_eq_zero.mp (h_transverse b)).resolve_left hkz
  have hA22 : A 2 2 = - A 1 1 := by
    unfold eta4 at h_traceless
    simp [Fin.sum_univ_four, h_spatial 0, hA3 3] at h_traceless
    linarith
  intro a b
  fin_cases a <;> fin_cases b <;>
    simp [ePlus, eCross, h_spatial, hA3, hA22] <;>
    first | exact hA_sym _ _ | (rw [hA_sym]; simp [h_spatial, hA3])

/-- **Orthogonality & Strict Positivity of the Isaacson Gravitational-Wave Energy Density**:
    The TT basis tensors `(e_+, e_×)` satisfy `⟨e_+, e_+⟩ = 2`, `⟨e_×, e_×⟩ = 2`, `⟨e_+, e_×⟩ = 0`,
    and any TT wave `A = h_+ e_+ + h_× e_×` satisfies
    `∑_{a,b} A_{ab}² = 2 (h_+² + h_×²) ≥ 0`, with equality iff `h_+ = 0 ∧ h_× = 0`. -/
theorem tt_energy_flux_positive_definite (hPlus hCross : ℝ) :
    (∑ a : Fin 4, ∑ b : Fin 4, ePlus a b * ePlus a b = 2) ∧
    (∑ a : Fin 4, ∑ b : Fin 4, eCross a b * eCross a b = 2) ∧
    (∑ a : Fin 4, ∑ b : Fin 4, ePlus a b * eCross a b = 0) ∧
    (let A : Fin 4 → Fin 4 → ℝ := fun a b => hPlus * ePlus a b + hCross * eCross a b
     ∑ a : Fin 4, ∑ b : Fin 4, A a b * A a b = 2 * (hPlus ^ 2 + hCross ^ 2)) ∧
    (0 ≤ 2 * (hPlus ^ 2 + hCross ^ 2)) ∧
    (2 * (hPlus ^ 2 + hCross ^ 2) = 0 ↔ hPlus = 0 ∧ hCross = 0) := by
  have hpp : ∑ a : Fin 4, ∑ b : Fin 4, ePlus a b * ePlus a b = 2 := by
    unfold ePlus; simp [Fin.sum_univ_four]; norm_num
  have hcc : ∑ a : Fin 4, ∑ b : Fin 4, eCross a b * eCross a b = 2 := by
    unfold eCross; simp [Fin.sum_univ_four]; norm_num
  have hpc : ∑ a : Fin 4, ∑ b : Fin 4, ePlus a b * eCross a b = 0 := by
    unfold ePlus eCross; simp [Fin.sum_univ_four]
  refine ⟨hpp, hcc, hpc, ?_, by positivity, ?_⟩
  · dsimp only
    have hexp : ∀ a b : Fin 4,
        (hPlus * ePlus a b + hCross * eCross a b) * (hPlus * ePlus a b + hCross * eCross a b) =
        hPlus ^ 2 * (ePlus a b * ePlus a b) +
        (2 * hPlus * hCross) * (ePlus a b * eCross a b) +
        hCross ^ 2 * (eCross a b * eCross a b) := by
      intro a b; ring
    simp_rw [hexp, Finset.sum_add_distrib, ← Finset.mul_sum]
    rw [hpp, hpc, hcc]
    ring
  · constructor
    · intro h0
      have hsq : hPlus ^ 2 + hCross ^ 2 = 0 := by linarith
      have hp0 : hPlus ^ 2 = 0 := by nlinarith [sq_nonneg hPlus, sq_nonneg hCross]
      have hc0 : hCross ^ 2 = 0 := by nlinarith [sq_nonneg hPlus, sq_nonneg hCross]
      exact ⟨sq_eq_zero_iff.mp hp0, sq_eq_zero_iff.mp hc0⟩
    · rintro ⟨rfl, rfl⟩
      norm_num

end D0.Condensed.FundamentalRiemannianBianchiAndGW
