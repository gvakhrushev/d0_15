import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Topology.Algebra.Order.LiminfLimsup
import Mathlib.Tactic

/-!
# Causal-Diamond Net & Fixed-Volume Einstein Bridge (Track B)

Formalizes the finite/analytic bridge connecting:
* Mondino–Sämann (2025, `arXiv:2504.10380`): pointed Lorentzian Gromov–Hausdorff (pLGH)
  convergence via finite $\varepsilon$-nets of causal diamonds and time-separation distortion.
* Jacobson (2016, `arXiv:1505.04753`) & Wang (2019, `arXiv:1904.01034`): exact 4D fixed-volume
  causal-diamond area variation $\delta A|_V = -\frac{\pi \ell^4}{15} (G_{00} + \lambda g_{00})$
  and its entanglement-equilibrium equivalence to $G_{00} + \lambda g_{00} = 8\pi G_N T_{00}$.

Epistemic scope: `GR_closed=false`. Proving uniform chronological doubling and timelike
$\mathrm{TCD}_p(K, 4)$ curvature bounds for D0's finite verification poset remains open.
-/

namespace D0.Condensed.CausalDiamondNetBridge

open Filter Topology

/-- A causal 3-chain `p < m < q` satisfying the Lorentzian reverse triangle inequality
`τ(p, q) ≥ τ(p, m) + τ(m, q)` with nonnegative time separations. -/
structure CausalTriple (τ : Fin 3 → Fin 3 → ℝ) : Prop where
  nonneg_01 : 0 ≤ τ 0 1
  nonneg_12 : 0 ≤ τ 1 2
  rev_triangle : τ 0 1 + τ 1 2 ≤ τ 0 2

/-- Finite `ε`-net approximation of a target Lorentzian time-separation `τ_true` by a discrete
causal separation `τ_disc` with uniform distortion bound `|τ_disc i j - τ_true i j| ≤ ε`
(Mondino–Sämann `arXiv:2504.10380`). -/
structure CausalDiamondNet (ε : ℝ) (τ_true τ_disc : Fin 3 → Fin 3 → ℝ) : Prop where
  hε_nonneg : 0 ≤ ε
  disc_causal : CausalTriple τ_disc
  distortion : ∀ i j : Fin 3, |τ_disc i j - τ_true i j| ≤ ε

/-- Quantitative reverse-triangle defect on `τ_true` bounded by `3 ε` from any finite `ε`-net. -/
theorem causal_diamond_net_rev_triangle_defect
    {ε : ℝ} {τ_true τ_disc : Fin 3 → Fin 3 → ℝ}
    (hnet : CausalDiamondNet ε τ_true τ_disc) :
    τ_true 0 1 + τ_true 1 2 ≤ τ_true 0 2 + 3 * ε := by
  have h01 := (abs_le.mp (hnet.distortion 0 1)).1
  have h12 := (abs_le.mp (hnet.distortion 1 2)).1
  have h02 := (abs_le.mp (hnet.distortion 0 2)).2
  linarith [hnet.disc_causal.rev_triangle]

/-- Any sequence of finite causal-diamond `ε_n`-nets with `ε_n → 0` transfers the Lorentzian
reverse triangle inequality exactly to the continuum limit `τ_true`. -/
theorem causal_diamond_net_limit_preserves_reverse_triangle
    {τ_true : Fin 3 → Fin 3 → ℝ}
    {ε : ℕ → ℝ} {τ_disc : ℕ → Fin 3 → Fin 3 → ℝ}
    (hnets : ∀ n, CausalDiamondNet (ε n) τ_true (τ_disc n))
    (hε_zero : Tendsto ε atTop (nhds 0)) :
    CausalTriple τ_true := by
  have h01 : 0 ≤ τ_true 0 1 := by
    have hlim : Tendsto (fun n => -ε n) atTop (nhds 0) := by
      simpa using hε_zero.neg
    refine le_of_tendsto_of_tendsto hlim tendsto_const_nhds (Eventually.of_forall fun n => ?_)
    have hb := (abs_le.mp ((hnets n).distortion 0 1)).2
    linarith [(hnets n).disc_causal.nonneg_01]
  have h12 : 0 ≤ τ_true 1 2 := by
    have hlim : Tendsto (fun n => -ε n) atTop (nhds 0) := by
      simpa using hε_zero.neg
    refine le_of_tendsto_of_tendsto hlim tendsto_const_nhds (Eventually.of_forall fun n => ?_)
    have hb := (abs_le.mp ((hnets n).distortion 1 2)).2
    linarith [(hnets n).disc_causal.nonneg_12]
  have htri : τ_true 0 1 + τ_true 1 2 ≤ τ_true 0 2 := by
    have hlim : Tendsto (fun n => τ_true 0 2 + 3 * ε n) atTop (nhds (τ_true 0 2)) := by
      simpa using (hε_zero.const_mul 3).const_add (τ_true 0 2)
    refine le_of_tendsto_of_tendsto tendsto_const_nhds hlim (Eventually.of_forall fun n => ?_)
    exact causal_diamond_net_rev_triangle_defect (hnets n)
  exact ⟨h01, h12, htri⟩

/-- Exact 4D Jacobson–Wang fixed-volume causal-diamond area variation coefficient:
`-(Ω_2) / (d (d^2 - 1)) = -(4π) / (4 · 15) = -π / 15` (`arXiv:1505.04753`, `arXiv:1904.01034`). -/
theorem jacobson_area_coeff_exact :
    -(4 * Real.pi) / ((4 : ℝ) * ((4 : ℝ) ^ 2 - 1)) = -(Real.pi / 15) := by
  ring

/-- Fixed-volume 4D causal-diamond area variation `δA|_V = -(π / 15) ℓ^4 (G_{00} + Λ g_{00})`. -/
noncomputable def jacobsonAreaVariation (ℓ G₀₀ Λ g₀₀ : ℝ) : ℝ :=
  -(Real.pi / 15) * ℓ ^ 4 * (G₀₀ + Λ * g₀₀)

/-- Positive energy density (`G_{00} + Λ g_{00} > 0`) strictly decreases the horizon area of a
fixed-volume 4D causal diamond (`δA|_V < 0`). -/
theorem fixed_volume_area_deficit_neg_of_pos_energy
    {ℓ G₀₀ Λ g₀₀ : ℝ} (hℓ : 0 < ℓ) (hE : 0 < G₀₀ + Λ * g₀₀) :
    jacobsonAreaVariation ℓ G₀₀ Λ g₀₀ < 0 := by
  unfold jacobsonAreaVariation
  have hpi : 0 < Real.pi / 15 := div_pos Real.pi_pos (by norm_num)
  have hℓ4 : 0 < ℓ ^ 4 := pow_pos hℓ 4
  have hpos : 0 < (Real.pi / 15) * ℓ ^ 4 * (G₀₀ + Λ * g₀₀) :=
    mul_pos (mul_pos hpi hℓ4) hE
  linarith

/-- Entanglement equilibrium (`δS_EE + δS_mat = 0`, where `δS_EE = δA|_V / (4 G_N)` and
`δS_mat = (2 π^2 ℓ^4 / 15) T_{00}`) holds if and only if the 00-component of Einstein's equation
with cosmological constant holds: `G_{00} + Λ g_{00} = 8 π G_N T_{00}`. -/
theorem entanglement_equilibrium_iff_einstein_00
    {ℓ G_N G₀₀ Λ g₀₀ T₀₀ : ℝ} (hℓ : 0 < ℓ) (hG : 0 < G_N) :
    jacobsonAreaVariation ℓ G₀₀ Λ g₀₀ / (4 * G_N) +
        (2 * Real.pi ^ 2 * ℓ ^ 4 / 15) * T₀₀ = 0 ↔
      G₀₀ + Λ * g₀₀ = 8 * Real.pi * G_N * T₀₀ := by
  unfold jacobsonAreaVariation
  have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
  have hℓ4 : ℓ ^ 4 ≠ 0 := ne_of_gt (pow_pos hℓ 4)
  have hGN : G_N ≠ 0 := ne_of_gt hG
  have hfac : Real.pi * ℓ ^ 4 / (60 * G_N) ≠ 0 := by positivity
  have hid :
      (-(Real.pi / 15) * ℓ ^ 4 * (G₀₀ + Λ * g₀₀)) / (4 * G_N) +
        (2 * Real.pi ^ 2 * ℓ ^ 4 / 15) * T₀₀ =
      (Real.pi * ℓ ^ 4 / (60 * G_N)) * (8 * Real.pi * G_N * T₀₀ - (G₀₀ + Λ * g₀₀)) := by
    field_simp [hGN]
    ring
  rw [hid, mul_eq_zero]
  constructor
  · intro h
    rcases h with h0 | h0
    · exact absurd h0 hfac
    · linarith
  · intro h
    right
    linarith

/-! ## Part 2: General Finite Causal Poset `ε`-Nets & Chronological Doubling Precompactness -/

/-- General Lorentzian reverse triangle inequality on an arbitrary causal poset `(X, le)`. -/
structure GeneralCausalPoset {X : Type*} (le : X → X → Prop) (τ : X → X → ℝ) : Prop where
  nonneg : ∀ x y, le x y → 0 ≤ τ x y
  rev_triangle : ∀ x y z, le x y → le y z → τ x y + τ y z ≤ τ x z

/-- General `ε`-net approximation of a target Lorentzian time-separation `τ_true` by a discrete
    causal poset separation `τ_disc` on an arbitrary index set `X` (Mondino–Sämann `2504.10380`). -/
structure GeneralCausalNet {X : Type*} (le : X → X → Prop) (ε : ℝ)
    (τ_true τ_disc : X → X → ℝ) : Prop where
  hε_nonneg : 0 ≤ ε
  disc_causal : GeneralCausalPoset le τ_disc
  distortion : ∀ x y : X, |τ_disc x y - τ_true x y| ≤ ε

/-- Quantitative `3ε` reverse-triangle defect on every causal 3-chain `x ≤ y ≤ z` in `X`. -/
theorem general_causal_net_rev_triangle_defect
    {X : Type*} {le : X → X → Prop} {ε : ℝ} {τ_true τ_disc : X → X → ℝ}
    (hnet : GeneralCausalNet le ε τ_true τ_disc)
    {x y z : X} (hxy : le x y) (hyz : le y z) :
    τ_true x y + τ_true y z ≤ τ_true x z + 3 * ε := by
  have h1 := (abs_le.mp (hnet.distortion x y)).1
  have h2 := (abs_le.mp (hnet.distortion y z)).1
  have h3 := (abs_le.mp (hnet.distortion x z)).2
  linarith [hnet.disc_causal.rev_triangle x y z hxy hyz]

/-- **General Poset Limit Theorem**: Any sequence of finite `ε_n`-nets on `(X, le)` with `ε_n → 0`
    transfers both nonnegativity and the Lorentzian reverse triangle inequality to `τ_true` on
    every causal pair and 3-chain simultaneously. -/
theorem general_causal_net_limit_preserves_poset
    {X : Type*} {le : X → X → Prop} {τ_true : X → X → ℝ}
    {ε : ℕ → ℝ} {τ_disc : ℕ → X → X → ℝ}
    (hnets : ∀ n, GeneralCausalNet le (ε n) τ_true (τ_disc n))
    (hε_zero : Tendsto ε atTop (nhds 0)) :
    GeneralCausalPoset le τ_true := by
  refine ⟨?_, ?_⟩
  · intro x y hxy
    have hlim : Tendsto (fun n => -ε n) atTop (nhds 0) := by
      simpa using hε_zero.neg
    refine le_of_tendsto_of_tendsto hlim tendsto_const_nhds (Eventually.of_forall fun n => ?_)
    have hb := (abs_le.mp ((hnets n).distortion x y)).2
    linarith [(hnets n).disc_causal.nonneg x y hxy]
  · intro x y z hxy hyz
    have hlim : Tendsto (fun n => τ_true x z + 3 * ε n) atTop (nhds (τ_true x z)) := by
      simpa using (hε_zero.const_mul 3).const_add (τ_true x z)
    refine le_of_tendsto_of_tendsto tendsto_const_nhds hlim (Eventually.of_forall fun n => ?_)
    exact general_causal_net_rev_triangle_defect (hnets n) hxy hyz

/-- **Chronological Doubling Covering Bound (Precompactness Criterion)**:
    If a refinement tower of causal-diamond covering numbers `cov : ℕ → ℕ` satisfies a uniform
    chronological doubling constant `D` (`cov (k + 1) ≤ D * cov k`), then `cov k ≤ cov 0 * D ^ k`
    for all scales `k`. -/
theorem chronological_doubling_covering_bound
    (cov : ℕ → ℕ) (D : ℕ) (hdoub : ∀ k, cov (k + 1) ≤ D * cov k) :
    ∀ k : ℕ, cov k ≤ cov 0 * D ^ k := by
  intro k
  induction k with
  | zero => simp
  | succ k ih =>
    calc cov (k + 1) ≤ D * cov k := hdoub k
      _ ≤ D * (cov 0 * D ^ k) := Nat.mul_le_mul_left D ih
      _ = cov 0 * D ^ (k + 1) := by ring

/-- Any finite causal poset `X` covered by `m` causal diamonds each of cardinality `≤ M`
    has total cardinality `≤ m * M`. -/
theorem finite_poset_diamond_cover_card_le
    {X : Type*} [Fintype X] [DecidableEq X]
    {m M : ℕ} (B : Fin m → Finset X)
    (hcover : ∀ x : X, ∃ i : Fin m, x ∈ B i)
    (hsize : ∀ i : Fin m, (B i).card ≤ M) :
    Fintype.card X ≤ m * M := by
  have huniv : (Finset.univ : Finset X) ⊆ Finset.univ.biUnion B := by
    intro x _
    rcases hcover x with ⟨i, hi⟩
    exact Finset.mem_biUnion.mpr ⟨i, Finset.mem_univ i, hi⟩
  calc Fintype.card X = (Finset.univ : Finset X).card := rfl
    _ ≤ (Finset.univ.biUnion B).card := Finset.card_le_card huniv
    _ ≤ ∑ i : Fin m, (B i).card := Finset.card_biUnion_le
    _ ≤ ∑ _i : Fin m, M := Finset.sum_le_sum fun i _ => hsize i
    _ = m * M := by simp

end D0.Condensed.CausalDiamondNetBridge
