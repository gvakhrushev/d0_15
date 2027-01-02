import D0.Condensed.LorentzianGromovSyntheticEinstein
import D0.Condensed.CausalDiamondNetBridge
import D0.Condensed.LorentzianTCDStability
import D0.Condensed.FiniteClockTypeIIAndCausalAction
import D0.Condensed.InjectivityCutoffHeatKernel
import D0.Condensed.LiquidMeasureContraction
import D0.Geometry.CAR16TorusNoDoubling

/-!
# Operational Causal-Convexity, Synthetic `TCD` → 4D Einstein–Λ & Lorentzian Dirac `a₂` Bridge

Wires together seven existing D0 modules across Foundation, Condensed, Causal Geometry,
Hadamard Heat-Kernel Parametrix, Lorentzian Spectral Zeta, and `CAR16` Lattice Dirac
operators to close two cross-domain transitions from
`02_REGISTRY/research/EXTERNAL_LITERATURE_BRIDGE_ROADMAP_2027_01_01.md` (§6 Priorities 1 & 3):

1. **Priority 1 — Synthetic Lorentzian Bypass of Regge Instability**:
   - `operational_causet_quotient_limit_preserves_lorentzian`: transfers finite `ε_n`-net
     causal approximations (`CausalDiamondNetBridge.GeneralCausalNet`) into the continuum
     limit and down to the canonical operational quotient `CausetQuot τ_true` with exact
     Point Distinction (`tauQuot_point_distinction`) and Lorentzian reverse triangle axioms.
   - `discrete_two_sided_tcd_limit_forces_4d_einstein_lambda`: proves that discrete two-sided
     `TCD` entropic convexity bounds converging to `Λ * g μ` pass to the continuum limit
     (`LorentzianTCDStability.tcd_entropic_convexity_limit`), pin `Ric μ = Λ * g μ`
     (`synthetic_entropic_bounds_pin_ricci`), and force exact 4D Einstein–Λ equations
     `G_μ + Λ g_μ = 0` with `R = 4 Λ`.
   - `vacuum_synthetic_einstein_iff_causal_diamond_equilibrium`: connects synthetic 4D
     Ricci pinning directly to Jacobson–Wang fixed-volume causal-diamond entanglement
     equilibrium (`CausalDiamondNetBridge.entanglement_equilibrium_iff_einstein_00`).

2. **Priority 3 — Operational Causal Convexity → Hadamard Cutoff Locality → Lorentzian `a₂` + `CAR16`**:
   - `causal_convexity_forces_interior_hadamard_cutoff_unit`: proves that whenever the
     interior ball `B_{ρ/2}` is operationally causally convex (`CausallyConvex`), no finite
     causal chain starting and ending inside `B_{ρ/2}` can exit into the exterior cutoff
     annulus, locking `radialCutoff ρ (dist (γ i)) = 1` along the entire chain while
     exterior events (`r ≥ ρ`) vanish identically (`radialCutoff ρ r = 0`).
   - `lorentzian_hadamard_a2_zeta_and_car16_nodoubling_unified`: unifies cutoff-localized
     4D heat-kernel `a₂(x₀) = -(1/3) R(x₀)`, Wick-rotation-free Lorentzian Dirac-square
     spectral-zeta residue (`lorentzianDiracZetaA2Residue`), and zero-fermion-doubling
     `CAR16` lattice Dirac dispersion (`carDiracEigenSq_eq_zero_iff`).

Epistemic scope: `GR_closed=false` (`0/16` externally accepted obligations). Zero `sorry`,
zero custom `axiom`, zero `native_decide`.
-/

namespace D0.Condensed.OperationalCausalToEinsteinAndDiracBridge

open Filter Topology Set MeasureTheory
open D0.Condensed.LorentzianGromovSyntheticEinstein
open D0.Condensed.CausalDiamondNetBridge
open D0.Condensed.LorentzianTCDStability
open D0.Condensed.FiniteClockTypeIIAndCausalAction
open D0.Condensed.InjectivityCutoffHeatKernel
open D0.Condensed.LiquidMeasureContraction
open D0.Condensed.DuhamelVolterraHeatKernel
open D0.Condensed.SpatialGaussianParametrix
open D0.Geometry.CAR16TorusNoDoubling

/-! ## Part 1: Priority 1 — Operational `ε_n`-Nets → `CausetQuot` → Two-Sided `TCD` → 4D Einstein–Λ -/

/-- **Operational `ε_n`-Net Limit + Canonical Point-Distinction Quotient**:
    Any sequence of finite `ε_n`-net approximations `τ_disc n` (`ε_n → 0`) of a nonnegative
    operational time separation `τ_true` transfers the Lorentzian reverse triangle inequality
    to `τ_true` and descends to `CausetQuot τ_true` with exact Point Distinction and preserved
    Lorentzian axioms. -/
theorem operational_causet_quotient_limit_preserves_lorentzian
    {X : Type*} {τ_true : X → X → ℝ}
    {ε : ℕ → ℝ} {τ_disc : ℕ → X → X → ℝ}
    (hnn : ∀ x y : X, 0 ≤ τ_true x y)
    (hnets : ∀ n, GeneralCausalNet (fun x y => 0 < τ_true x y) (ε n) τ_true (τ_disc n))
    (hε_zero : Tendsto ε atTop (𝓝 0)) :
    (∀ a b : CausetQuot τ_true,
      (∀ c : CausetQuot τ_true,
        tauQuot τ_true a c = tauQuot τ_true b c ∧
        tauQuot τ_true c a = tauQuot τ_true c b) → a = b) ∧
    (∀ a b : CausetQuot τ_true, 0 ≤ tauQuot τ_true a b) ∧
    (∀ a b c : CausetQuot τ_true,
      0 < tauQuot τ_true a b → 0 < tauQuot τ_true b c →
      tauQuot τ_true a b + tauQuot τ_true b c ≤ tauQuot τ_true a c) := by
  have hposet : GeneralCausalPoset (fun x y => 0 < τ_true x y) τ_true :=
    general_causal_net_limit_preserves_poset hnets hε_zero
  have hquot := tauQuot_preserves_lorentzian_axioms hnn hposet.rev_triangle
  exact ⟨fun a b h => tauQuot_point_distinction τ_true a b h, hquot.1, hquot.2⟩

/-- **Discrete Two-Sided `TCD` Stability → Continuum Ricci Pinning → Exact 4D Einstein–Λ**:
    If along every coordinate direction `μ : Fin 4` of a nondegenerate diagonal 4D metric `g`,
    discrete operational entropic profiles `(e0_n, e1_n, em_n, τ_n)` obey both lower
    `TCD(K_lo_n, ∞)` and upper `-TCD(K_hi_n, ∞)` midpoint bounds with
    `K_lo_n, K_hi_n → Λ * g μ` and `τ_n → τ_lim μ > 0`, then the continuum limit forces
    `Ric μ = Λ * g μ`, `R = 4 Λ`, and `(Ric μ - (1/2) R g μ) + Λ g μ = 0` for all `μ : Fin 4`. -/
theorem discrete_two_sided_tcd_limit_forces_4d_einstein_lambda
    (g Ric : Fin 4 → ℝ) (hg : ∀ μ : Fin 4, g μ ≠ 0) (Λ : ℝ)
    (K_lo K_hi e0 e1 em τ : Fin 4 → ℕ → ℝ)
    (e0_lim e1_lim em_lim τ_lim : Fin 4 → ℝ)
    (hτ_pos : ∀ μ : Fin 4, 0 < τ_lim μ)
    (hK_lo : ∀ μ : Fin 4, Tendsto (K_lo μ) atTop (𝓝 (Λ * g μ)))
    (hK_hi : ∀ μ : Fin 4, Tendsto (K_hi μ) atTop (𝓝 (Λ * g μ)))
    (he0 : ∀ μ : Fin 4, Tendsto (e0 μ) atTop (𝓝 (e0_lim μ)))
    (he1 : ∀ μ : Fin 4, Tendsto (e1 μ) atTop (𝓝 (e1_lim μ)))
    (hem : ∀ μ : Fin 4, Tendsto (em μ) atTop (𝓝 (em_lim μ)))
    (hτ : ∀ μ : Fin 4, Tendsto (τ μ) atTop (𝓝 (τ_lim μ)))
    (hlo : ∀ μ n, TCDInftyIneq (K_lo μ n) (1 / 2 : ℝ) (e0 μ n) (e1 μ n) (em μ n) (τ μ n))
    (hhi : ∀ μ n, (e0 μ n + e1 μ n) / 2 - (K_hi μ n / 8) * (τ μ n) ^ 2 ≤ em μ n)
    (hprof : ∀ μ : Fin 4,
      em_lim μ = (e0_lim μ + e1_lim μ) / 2 - (Ric μ / 8) * (τ_lim μ) ^ 2) :
    let R := ∑ μ : Fin 4, Ric μ / g μ
    (∀ μ : Fin 4, Ric μ = Λ * g μ) ∧
    R = 4 * Λ ∧
    (∀ μ : Fin 4, (Ric μ - (1 / 2 : ℝ) * R * g μ) + Λ * g μ = 0) := by
  have hpin : ∀ μ : Fin 4, Ric μ = Λ * g μ := by
    intro μ
    have hlim_lo := tcd_entropic_convexity_limit (1 / 2 : ℝ)
      (K_lo μ) (e0 μ) (e1 μ) (em μ) (τ μ)
      (Λ * g μ) (e0_lim μ) (e1_lim μ) (em_lim μ) (τ_lim μ)
      (hK_lo μ) (he0 μ) (he1 μ) (hem μ) (hτ μ) (hlo μ)
    unfold TCDInftyIneq at hlim_lo
    have hlo' : em_lim μ ≤ (e0_lim μ + e1_lim μ) / 2 - (Λ * g μ / 8) * (τ_lim μ) ^ 2 := by
      linarith
    have hrhs_hi : Tendsto
        (fun n => (e0 μ n + e1 μ n) / 2 - (K_hi μ n / 8) * (τ μ n) ^ 2)
        atTop
        (𝓝 ((e0_lim μ + e1_lim μ) / 2 - (Λ * g μ / 8) * (τ_lim μ) ^ 2)) :=
      (((he0 μ).add (he1 μ)).div_const 2).sub
        (((hK_hi μ).div_const 8).mul ((hτ μ).pow 2))
    have hhi' : (e0_lim μ + e1_lim μ) / 2 - (Λ * g μ / 8) * (τ_lim μ) ^ 2 ≤ em_lim μ :=
      le_of_tendsto_of_tendsto hrhs_hi (hem μ) (Eventually.of_forall (hhi μ))
    have hbounds := synthetic_entropic_bounds_pin_ricci (hτ_pos μ) (hprof μ) hlo' hhi'
    exact le_antisymm hbounds.2 hbounds.1
  have hein := synthetic_ricci_pinning_forces_4d_einstein_lambda g Ric hg Λ hpin
  exact ⟨hpin, hein.1, hein.2⟩

/-- **Consistency of Synthetic 4D Ricci Pinning with Vacuum Causal-Diamond Entanglement Equilibrium**:
    Whenever synthetic Ricci pinning `Ric μ = Λ * g μ` holds on a nondegenerate 4D diagonal
    metric `g`, the `00`-Einstein–Λ component vanishes identically and satisfies exact
    Jacobson–Wang fixed-volume vacuum entanglement equilibrium (`δS_EE = 0`). -/
theorem vacuum_synthetic_einstein_implies_causal_diamond_equilibrium
    (g Ric : Fin 4 → ℝ) (hg : ∀ μ : Fin 4, g μ ≠ 0) (Λ ℓ G_N : ℝ)
    (hℓ : 0 < ℓ) (hG : 0 < G_N)
    (hpin : ∀ μ : Fin 4, Ric μ = Λ * g μ) :
    let R := ∑ μ : Fin 4, Ric μ / g μ
    let G₀₀ := Ric 0 - (1 / 2 : ℝ) * R * g 0
    G₀₀ + Λ * g 0 = 0 ∧
    jacobsonAreaVariation ℓ G₀₀ Λ (g 0) / (4 * G_N) +
      (2 * Real.pi ^ 2 * ℓ ^ 4 / 15) * 0 = 0 := by
  intro R G₀₀
  have h0 : G₀₀ + Λ * g 0 = 0 :=
    (synthetic_ricci_pinning_forces_4d_einstein_lambda g Ric hg Λ hpin).2 0
  refine ⟨h0, ?_⟩
  exact (entanglement_equilibrium_iff_einstein_00 hℓ hG).mpr (by linarith)

/-! ## Part 2: Priority 3 — Causal Convexity → Hadamard Cutoff Locality → Lorentzian `a₂` + `CAR16` -/

/-- **Operational Causal Convexity Locks the Interior Hadamard Cutoff to Unity**:
    In any transitive, reflexive causal poset `(X, le)` equipped with a radial distance
    `dist : X → ℝ` and injectivity radius `ρ > 0`, if the interior ball `U = {x | dist x ≤ ρ/2}`
    is operationally causally convex (`CausallyConvex le U`), then along every finite causal
    chain `γ : Fin (k + 1) → X` starting and ending in `U`:
    1. every intermediate event stays in `U` (no hidden return from outside `B_{ρ/2}`),
    2. the `C²` Hermite-quintic Hadamard cutoff is identically `1` on every step `γ i`, and
    3. every exterior event `y` with `dist y ≥ ρ` has vanishing cutoff `radialCutoff ρ (dist y) = 0`. -/
theorem causal_convexity_forces_interior_hadamard_cutoff_unit
    {X : Type*} {le : X → X → Prop}
    (htrans : ∀ a b c, le a b → le b c → le a c)
    (hrefl : ∀ a, le a a)
    (dist : X → ℝ) {ρ : ℝ} (hρ : 0 < ρ)
    (hconv : CausallyConvex le {x : X | dist x ≤ ρ / 2})
    {k : ℕ} (γ : Fin (k + 1) → X)
    (hchain : ∀ i : Fin k, le (γ i.castSucc) (γ i.succ))
    (hstart : dist (γ 0) ≤ ρ / 2)
    (hend : dist (γ ⟨k, Nat.lt_succ_self k⟩) ≤ ρ / 2) :
    (∀ i : Fin (k + 1), dist (γ i) ≤ ρ / 2 ∧ radialCutoff ρ (dist (γ i)) = 1) ∧
    (∀ y : X, ρ ≤ dist y → radialCutoff ρ (dist y) = 0) := by
  have hstay := causallyConvex_no_return htrans hrefl hconv γ hchain hstart hend
  refine ⟨fun i => ⟨hstay i, radialCutoff_eq_one_of_le (hstay i)⟩, ?_⟩
  intro y hy
  exact radialCutoff_eq_zero_of_ge hρ hy

/-- **Unified Lorentzian Spin-Dirac `a₂` Cutoff Limit, Spectral-Zeta Residue & `CAR16` No-Doubling**:
    Combines three proved D0 spectral theorems into a single interface:
    1. Cutoff-localized 4D heat-kernel parametrix extracts `-(1/3) R(x₀)` as `t → 0⁺`,
    2. Wick-rotation-free Lorentzian Dirac-square spectral-zeta residue matches
       `localSpinDiracA2Density R_x₀ e = -(1/3) R_x₀ * det e` identically, and
    3. D0's native `H₁₆ = Λ*(ℂ⁴)` lattice Dirac operator `carDiracEigenSq L k` has zero
       fermion doublers (`λ²(k) = 0 ↔ k = 0`) for every stage `L ≥ 1`. -/
theorem lorentzian_hadamard_a2_zeta_and_car16_nodoubling_unified
    (R_x₀ U₀ C_curv ρ A t₀ : ℝ) (e : Matrix (Fin 4) (Fin 4) ℝ)
    (ht₀ : 0 < t₀) (hU₀ : 0 ≤ U₀) (hC : 0 ≤ C_curv) (hρ : 0 < ρ) (hA : 0 ≤ A)
    (u_diag R_int R_cut : ℝ → ℝ)
    (hR_cont : Continuous (fun s => R_int s + R_cut s))
    (hu_bound : ∀ s ∈ Icc 0 t₀, |u_diag s| ≤ U₀)
    (hInt : ∀ s ∈ Icc 0 t₀, |R_int s| ≤ C_curv * s)
    (hCut0 : R_cut 0 = 0)
    (hCut_pos : ∀ s ∈ Icc 0 t₀, 0 < s →
      ∃ r : ℝ, ρ / 2 ≤ r ∧
        |R_cut s| ≤ A * (4 * Real.pi * s) ^ (-2 : ℤ) * Real.exp (-(r ^ 2) / (4 * s)))
    (hint : ∀ t ∈ Icc 0 t₀,
      IntervalIntegrable
        (fun s : ℝ =>
          |((4 * Real.pi * (t - s)) ^ 2 * heatKernel4D (t - s) 0 * u_diag (t - s)) *
            volterraResolvent (fun u => R_int u + R_cut u) s|)
        volume 0 t) :
    Tendsto
      (fun t : ℝ =>
        let H := fun s : ℝ => (4 * Real.pi * s) ^ 2 * heatKernel4D s 0 * u_diag s
        let rem := volterraConv H (volterraResolvent (fun u => R_int u + R_cut u)) t
        let K_diag := (4 * Real.pi * t) ^ (-2 : ℤ) * (4 + t * (-(1 / 3 : ℝ) * R_x₀) + rem)
        ((4 * Real.pi * t) ^ 2 * K_diag - 4) / t)
      (nhdsWithin 0 (Ioi 0)) (nhds (-(1 / 3 : ℝ) * R_x₀)) ∧
    (lorentzianDiracZetaA2Residue R_x₀ e.det =
      D0.Condensed.CurvedSpinDiracLichnerowiczSeeleyDeWitt.localSpinDiracA2Density R_x₀ e ∧
     lorentzianDiracZetaA2Residue R_x₀ e.det = -(1 / 3 : ℝ) * R_x₀ * e.det) ∧
    (∀ (L : ℕ), 0 < L → ∀ k : Fin 4 → Fin L,
      carDiracEigenSq L k = 0 ↔ ∀ μ : Fin 4, (k μ).val = 0) :=
  ⟨cutoff_localized_spin_dirac_a2_limit R_x₀ U₀ C_curv ρ A t₀
      ht₀ hU₀ hC hρ hA u_diag R_int R_cut hR_cont hu_bound hInt hCut0 hCut_pos hint,
   lorentzian_dirac_zeta_residue_matches_local_a2 R_x₀ e,
   fun L hL k => carDiracEigenSq_eq_zero_iff L hL k⟩

end D0.Condensed.OperationalCausalToEinsteinAndDiracBridge
