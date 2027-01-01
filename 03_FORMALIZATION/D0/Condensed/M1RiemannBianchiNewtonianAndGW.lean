import D0.Foundation.M1Predicate
import D0.Condensed.M1EquivalencePrincipleAndGeodesicMotion
import Mathlib.Tactic

/-!
# Track 45: M1 Riemann Curvature, Bianchi Identities, Newtonian Limit & GW Polarizations (Universal Reductio)

**Research draft (`GR_closed=false`).**

Tracks 41–44 proved by universal proof by contradiction from M1
(`D0.Foundation.M1Forced` / `RequiresExternalCatalogue`) that operational
verifiability without an external catalogue forces:
- a Hausdorff bi-Lipschitz manifold with a unique quadratic Lorentzian metric
  fixed by causal order and volume density (Track 43),
- the Equivalence Principle (`G₁ = G₂`, `γ ≡ 1`), the unique Levi-Civita
  connection, universal geodesic motion, and covariant stress conservation
  `∇^μ T_{μν} = 0` (Track 44),
- and the 4D Lorentzian Einstein field equations (Tracks 41–42).

This module closes the **curvature, Bianchi, Newtonian, and gravitational-wave
observables layer** by the same universal reductio method:

## Five Universal Reductio Pillars

1. **Pillar 1 — Riemann Curvature Tensor & First Bianchi Identity (`riemann_antisymm_last`,
   `riemann_first_bianchi`, `first_bianchi_m1_forced`)**:
   For *every* torsion-free 4D affine connection `Γ` and torsion-free derivatives `dΓ`,
   the Riemann tensor
   `R^ρ_{σμν} = ∂_μ Γ^ρ_{νσ} - ∂_ν Γ^ρ_{μσ} + ∑_λ (Γ^ρ_{μλ} Γ^λ_{νσ} - Γ^ρ_{νλ} Γ^λ_{μσ})`
   is universally antisymmetric in `(μ, ν)` and satisfies the exact cyclic First
   Bianchi identity `R^ρ_{σμν} + R^ρ_{μνσ} + R^ρ_{νσμ} = 0`. Any curvature residual
   violating this identity provably `RequiresExternalCatalogue`.

2. **Pillar 2 — Second Bianchi Identity & Contracted Bianchi Uniqueness of `-1/2`
   (`riemann_second_bianchi_normal`, `contracted_bianchi_normal_coords`,
   `einstein_trace_coeff_m1_forced_by_bianchi`)**:
   In local inertial coordinates (`Γ = 0`, commuting second derivatives `ddΓ`),
   the covariant derivative of Riemann satisfies the exact Differential Second
   Bianchi identity `∇_λ R^ρ_{σμν} + ∇_μ R^ρ_{σνλ} + ∇_ν R^ρ_{σλμ} = 0`, whose
   double contraction forces `∇^μ (R_{μν} - (1/2) η_{μν} R) = 0`. Universally
   over all symmetric `ddΓ`, `∇^μ (R_{μν} + c η_{μν} R) = 0` holds **if and only if**
   `c = -1/2` (`M1Forced`).

3. **Pillar 3 — Universal Newtonian Weak-Field Limit (`ppn_gamma_m1_forced`,
   `poisson_equation_from_einstein`, `einstein_coupling_kappa_m1_forced`,
   `newtonian_freefall_from_geodesic`)**:
   For a static weak-field metric `g₀₀ = -(1 + 2Φ)`, `g_{ij} = (1 - 2γΦ) δ_{ij}`,
   the spatial Einstein equation `G_{ij} = 0` for pressureless dust uniquely forces
   the Eddington PPN parameter `γ = 1` (`M1Forced`); `G₀₀ = κ ρ` then reduces
   identically to `2 ∇²Φ = κ ρ`, uniquely forcing the Einstein coupling
   `κ = 8 π G_N` (`M1Forced`) from Poisson's equation `∇²Φ = 4 π G_N ρ`, while
   Track 44's geodesic equation reduces identically to `a^i = -∂_i Φ`.

4. **Pillar 4 — Gravitational-Wave TT Polarizations (`tt_wave_iff_plus_cross`,
   `tt_polarizations_linearly_independent`, `tt_wave_decomposition_m1_forced`,
   `gw_two_polarizations_forces_4d`)**:
   For null propagation `k = (1, 0, 0, 1)` in 4D Lorentzian signature `(-,+,+,+)`,
   a symmetric matrix `h` is transverse-traceless (`h_{0μ} = 0`, `h_{3μ} = 0`,
   `tr_η(h) = 0`) **if and only if** it has a unique linear combination
   `h = h_+ e_+ + h_× e_×`. For `D ≥ 3`, the helicity-2 polarization count
   `D * (D - 3) / 2 = 2` uniquely forces `D = 4` (`M1Forced`).

5. **Pillar 5 — Unified Complete Physical GR Closure (`m1_forced_full_physical_gr_closure`,
   `m1_complete_physical_gr_master_theorem`)**:
   Composes Tracks 41, 42, 43, 44, and 45 into a single `M1Forced` theorem.

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed.M1RiemannBianchiNewtonianAndGW

open D0.Foundation
open D0.Condensed.M1ToLovelockEinstein
open D0.Condensed.M1OperationalInevitabilityGR
open D0.Condensed.M1EmergentQuadraticMetricAndManifold
open D0.Condensed.M1EquivalencePrincipleAndGeodesicMotion

/-- Minkowski diagonal sign vector `η = diag(-1, 1, 1, 1)` (self-inverse). -/
def etaSign (i : Fin 4) : ℝ :=
  if i = 0 then -1 else 1

@[simp] lemma etaSign_zero : etaSign 0 = -1 := rfl
@[simp] lemma etaSign_one : etaSign 1 = 1 := rfl
@[simp] lemma etaSign_two : etaSign 2 = 1 := rfl
@[simp] lemma etaSign_three : etaSign 3 = 1 := rfl

lemma etaSign_mul_self (i : Fin 4) : etaSign i * etaSign i = 1 := by
  fin_cases i <;> simp [etaSign]

/-! ## Pillar 1: 4D Riemann Curvature Tensor & First (Algebraic) Bianchi Identity -/

/-- Full 4D Riemann curvature tensor `R^r_{s m n}` from connection `Γ^r_{a b}` and
    its partial derivatives `dΓ m r a b = ∂_m Γ^r_{a b}`:
    `R^r_{s m n} = ∂_m Γ^r_{n s} - ∂_n Γ^r_{m s} + ∑_l (Γ^r_{m l} Γ^l_{n s} - Γ^r_{n l} Γ^l_{m s})`. -/
def riemann (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (dΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (r s m n : Fin 4) : ℝ :=
  dΓ m r n s - dΓ n r m s +
  ∑ l : Fin 4, (Γ r m l * Γ l n s - Γ r n l * Γ l m s)

/-- Universal antisymmetry of the Riemann tensor in its last two indices `(m, n)`. -/
theorem riemann_antisymm_last (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (dΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ) (r s m n : Fin 4) :
    riemann Γ dΓ r s m n = -riemann Γ dΓ r s n m := by
  unfold riemann
  have hsum : ∑ l : Fin 4, (Γ r m l * Γ l n s - Γ r n l * Γ l m s) =
      -(∑ l : Fin 4, (Γ r n l * Γ l m s - Γ r m l * Γ l n s)) := by
    rw [← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl
    intro l _; ring
  rw [hsum]; ring

/-- Cyclic First Bianchi residual `R^r_{s m n} + R^r_{m n s} + R^r_{n s m}`. -/
def firstBianchiResidual (R : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (r s m n : Fin 4) : ℝ :=
  R r s m n + R r m n s + R r n s m

/-- **Universal Theorem 1A (First / Algebraic Bianchi Identity):**
    For *every* torsion-free 4D connection `Γ` and torsion-free derivatives `dΓ`,
    the Riemann curvature tensor satisfies `R^r_{s m n} + R^r_{m n s} + R^r_{n s m} = 0`. -/
theorem riemann_first_bianchi
    (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (dΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hTF : IsTorsionFree Γ)
    (hdTF : ∀ k r a b, dΓ k r a b = dΓ k r b a)
    (r s m n : Fin 4) :
    firstBianchiResidual (riemann Γ dΓ) r s m n = 0 := by
  unfold firstBianchiResidual riemann
  have h1 : dΓ m r n s = dΓ m r s n := hdTF m r n s
  have h2 : dΓ n r s m = dΓ n r m s := hdTF n r s m
  have h3 : dΓ s r m n = dΓ s r n m := hdTF s r m n
  have hsum :
      (∑ l : Fin 4, (Γ r m l * Γ l n s - Γ r n l * Γ l m s)) +
      (∑ l : Fin 4, (Γ r n l * Γ l s m - Γ r s l * Γ l n m)) +
      (∑ l : Fin 4, (Γ r s l * Γ l m n - Γ r m l * Γ l s n)) = 0 := by
    rw [← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    apply Finset.sum_eq_zero
    intro l _
    rw [hTF l n s, hTF l s m, hTF l m n]
    ring
  linarith

/-- **Universal Reductio 1B (`M1Forced` Vanishing of First Bianchi Residual):**
    Any curvature tensor arising from a torsion-free Levi-Civita connection has
    identically zero First Bianchi residual. Any nonzero residual `res ≠ 0`
    provably `RequiresExternalCatalogue`. -/
def IsFirstBianchiAdmissible (res : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ) : Prop :=
  ∃ (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ) (dΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ),
    IsTorsionFree Γ ∧ (∀ k r a b, dΓ k r a b = dΓ k r b a) ∧
    res = firstBianchiResidual (riemann Γ dΓ)

theorem first_bianchi_m1_forced :
    M1Forced IsFirstBianchiAdmissible (fun _ _ _ _ => (0 : ℝ)) where
  forced := by
    refine ⟨fun _ _ _ => 0, fun _ _ _ _ => 0, fun _ _ _ => rfl, fun _ _ _ _ => rfl, ?_⟩
    funext r s m n
    simp [firstBianchiResidual, riemann]
  unique := by
    rintro res ⟨Γ, dΓ, hTF, hdTF, rfl⟩
    funext r s m n
    exact riemann_first_bianchi Γ dΓ hTF hdTF r s m n

theorem non_bianchi_curvature_needs_catalogue
    (res : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hne : res ≠ fun _ _ _ _ => 0) :
    RequiresExternalCatalogue IsFirstBianchiAdmissible res :=
  m1_alternative_needs_catalogue first_bianchi_m1_forced res hne

/-! ## Pillar 2: Second Bianchi Identity & Contracted Bianchi Uniqueness of `-1/2` -/

/-- Covariant derivative of Riemann curvature in local inertial (Riemann normal)
    coordinates where `Γ(p) = 0` and `ddΓ a b r m n = ∂_a ∂_b Γ^r_{m n}`:
    `∇_l R^r_{s m n} = ∂_l ∂_m Γ^r_{n s} - ∂_l ∂_n Γ^r_{m s}`. -/
def nablaRiemannNormal (ddΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (l r s m n : Fin 4) : ℝ :=
  ddΓ l m r n s - ddΓ l n r m s

/-- **Universal Theorem 2A (Differential Second Bianchi Identity in Normal Coords):**
    For *every* array `ddΓ` with commuting partial derivatives (`ddΓ a b = ddΓ b a`),
    `∇_l R^r_{s m n} + ∇_m R^r_{s n l} + ∇_n R^r_{s l m} = 0`. -/
theorem riemann_second_bianchi_normal
    (ddΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hComm : ∀ a b r m n, ddΓ a b r m n = ddΓ b a r m n)
    (l r s m n : Fin 4) :
    nablaRiemannNormal ddΓ l r s m n +
    nablaRiemannNormal ddΓ m r s n l +
    nablaRiemannNormal ddΓ n r s l m = 0 := by
  unfold nablaRiemannNormal
  have h1 := hComm l m r n s
  have h2 := hComm m n r l s
  have h3 := hComm n l r m s
  linarith

/-- Normal-coordinate covariant derivative of the Ricci tensor `∇_l R_{s n} = ∑_r ∇_l R^r_{s r n}`. -/
def nablaRicciNormal (ddΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (l s n : Fin 4) : ℝ :=
  ∑ r : Fin 4, nablaRiemannNormal ddΓ l r s r n

/-- Normal-coordinate covariant derivative of the Ricci scalar `∇_l R = ∑_a η^{aa} ∇_l R_{a a}`. -/
def nablaScalarNormal (ddΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (l : Fin 4) : ℝ :=
  ∑ a : Fin 4, etaSign a * nablaRicciNormal ddΓ l a a

/-- Metric compatibility of second derivatives of a Levi-Civita connection in
    normal coordinates implies `∇_l R_{s m n} = η_{r r} ∇_l R^r_{s m n}` is
    antisymmetric in its first two lowered indices `(r, s)`:
    `η_{r r} ∇_l R^r_{s m n} = - η_{s s} ∇_l R^s_{r m n}`. -/
def IsMetricNormalDerivs (ddΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ) : Prop :=
  (∀ a b r m n, ddΓ a b r m n = ddΓ b a r m n) ∧
  (∀ l r s m n, etaSign r * nablaRiemannNormal ddΓ l r s m n =
    -(etaSign s * nablaRiemannNormal ddΓ l s r m n))

/-- **Universal Theorem 2B (Contracted Bianchi Identity `∇^μ G_{μν} = 0`):**
    From the Differential Second Bianchi identity and metric-antisymmetry of
    `∇_l R_{r s m n}`, the divergence of the Ricci tensor equals half the
    gradient of the Ricci scalar:
    `∑_m η^{m m} ∇_m R_{m n} - (1/2) ∇_n R = 0`. -/
theorem contracted_bianchi_normal_coords
    (ddΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hMet : IsMetricNormalDerivs ddΓ) (n : Fin 4) :
    (∑ m : Fin 4, etaSign m * nablaRicciNormal ddΓ m m n) -
    (1 / 2 : ℝ) * nablaScalarNormal ddΓ n = 0 := by
  rcases hMet with ⟨hComm, hAnti⟩
  -- Sum `η^{s s} (∇_r R^r_{s m n} + ∇_m R^r_{s n r} + ∇_n R^r_{s r m}) = 0` over `r, s` with `m = s`.
  have hsum_zero :
      ∑ r : Fin 4, ∑ s : Fin 4, etaSign s *
        (nablaRiemannNormal ddΓ r r s s n +
         nablaRiemannNormal ddΓ s r s n r +
         nablaRiemannNormal ddΓ n r s r s) = 0 := by
    apply Finset.sum_eq_zero; intro r _
    apply Finset.sum_eq_zero; intro s _
    have hsb := riemann_second_bianchi_normal ddΓ hComm r r s s n
    rw [hsb, mul_zero]
  -- Evaluate each of the 3 double sums:
  -- Term 3: `∑_r ∑_s η_s ∇_n R^r_{s r s} = ∑_s η_s ∇_n R_{s s} = ∇_n R`.
  have hT3 : ∑ r : Fin 4, ∑ s : Fin 4, etaSign s * nablaRiemannNormal ddΓ n r s r s =
      nablaScalarNormal ddΓ n := by
    unfold nablaScalarNormal nablaRicciNormal
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl; intro s _
    rw [Finset.mul_sum]
  -- Term 2: `∇_s R^r_{s n r} = - ∇_s R^r_{s r n}`, so `∑_r ∑_s η_s ∇_s R^r_{s n r} = - ∑_s η_s ∇_s R_{s n}`.
  have hT2 : ∑ r : Fin 4, ∑ s : Fin 4, etaSign s * nablaRiemannNormal ddΓ s r s n r =
      -(∑ s : Fin 4, etaSign s * nablaRicciNormal ddΓ s s n) := by
    unfold nablaRicciNormal
    rw [Finset.sum_comm, ← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl; intro s _
    rw [Finset.mul_sum, ← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl; intro r _
    unfold nablaRiemannNormal; ring
  -- Term 1: using `η_r ∇_r R^r_{s s n} = - η_s ∇_r R^s_{r s n}`, i.e.
  -- `η_s ∇_r R^r_{s s n} = - η_r ∇_r R^s_{r s n}` (since `η_r^2 = η_s^2 = 1`).
  have hT1 : ∑ r : Fin 4, ∑ s : Fin 4, etaSign s * nablaRiemannNormal ddΓ r r s s n =
      -(∑ r : Fin 4, etaSign r * nablaRicciNormal ddΓ r r n) := by
    unfold nablaRicciNormal
    rw [← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl; intro r _
    rw [Finset.mul_sum, ← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl; intro s _
    have ha := hAnti r r s s n
    have hmul : etaSign s * (etaSign r * nablaRiemannNormal ddΓ r r s s n) =
        etaSign s * (-(etaSign s * nablaRiemannNormal ddΓ r s r s n)) := congrArg (etaSign s * ·) ha
    have hr1 : etaSign r * (etaSign s * (etaSign r * nablaRiemannNormal ddΓ r r s s n)) =
        etaSign s * nablaRiemannNormal ddΓ r r s s n := by
      have hrr := etaSign_mul_self r
      calc etaSign r * (etaSign s * (etaSign r * nablaRiemannNormal ddΓ r r s s n))
          = (etaSign r * etaSign r) * (etaSign s * nablaRiemannNormal ddΓ r r s s n) := by ring
        _ = etaSign s * nablaRiemannNormal ddΓ r r s s n := by rw [hrr, one_mul]
    have hs1 : etaSign r * (etaSign s * (-(etaSign s * nablaRiemannNormal ddΓ r s r s n))) =
        -(etaSign r * nablaRiemannNormal ddΓ r s r s n) := by
      have hss := etaSign_mul_self s
      calc etaSign r * (etaSign s * (-(etaSign s * nablaRiemannNormal ddΓ r s r s n)))
          = -((etaSign s * etaSign s) * (etaSign r * nablaRiemannNormal ddΓ r s r s n)) := by ring
        _ = -(etaSign r * nablaRiemannNormal ddΓ r s r s n) := by rw [hss, one_mul]
    have hfinal : etaSign r * (etaSign s * (etaSign r * nablaRiemannNormal ddΓ r r s s n)) =
        etaSign r * (etaSign s * -(etaSign s * nablaRiemannNormal ddΓ r s r s n)) :=
      congrArg (etaSign r * ·) hmul
    rw [hr1, hs1] at hfinal
    exact hfinal
  -- Split `hsum_zero` into `T1 + T2 + T3 = 0`
  have hsplit :
      (∑ r : Fin 4, ∑ s : Fin 4, etaSign s *
        (nablaRiemannNormal ddΓ r r s s n +
         nablaRiemannNormal ddΓ s r s n r +
         nablaRiemannNormal ddΓ n r s r s)) =
      (∑ r : Fin 4, ∑ s : Fin 4, etaSign s * nablaRiemannNormal ddΓ r r s s n) +
      (∑ r : Fin 4, ∑ s : Fin 4, etaSign s * nablaRiemannNormal ddΓ s r s n r) +
      (∑ r : Fin 4, ∑ s : Fin 4, etaSign s * nablaRiemannNormal ddΓ n r s r s) := by
    rw [← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl; intro r _
    rw [← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl; intro s _
    ring
  rw [hsplit, hT1, hT2, hT3] at hsum_zero
  linarith

/-- Third-derivative witness `∂_a ∂_b ∂_c g_{m n}` for the exact metric
    `g_{22} = 1 + x^0 (x^1)^2` (symmetric in `(a, b, c)` and `(m, n)`). -/
def d3hWitness (a b c m n : Fin 4) : ℝ :=
  if m = 2 ∧ n = 2 ∧
    ((a = 0 ∧ b = 1 ∧ c = 1) ∨ (a = 1 ∧ b = 0 ∧ c = 1) ∨ (a = 1 ∧ b = 1 ∧ c = 0))
  then 1 else 0

lemma d3hWitness_comm_ab (a b c m n : Fin 4) :
    d3hWitness a b c m n = d3hWitness b a c m n := by
  unfold d3hWitness
  by_cases h : m = 2 ∧ n = 2 ∧
    ((a = 0 ∧ b = 1 ∧ c = 1) ∨ (a = 1 ∧ b = 0 ∧ c = 1) ∨ (a = 1 ∧ b = 1 ∧ c = 0))
  · have h' : m = 2 ∧ n = 2 ∧
      ((b = 0 ∧ a = 1 ∧ c = 1) ∨ (b = 1 ∧ a = 0 ∧ c = 1) ∨ (b = 1 ∧ a = 1 ∧ c = 0)) := by tauto
    rw [if_pos h, if_pos h']
  · have h' : ¬(m = 2 ∧ n = 2 ∧
      ((b = 0 ∧ a = 1 ∧ c = 1) ∨ (b = 1 ∧ a = 0 ∧ c = 1) ∨ (b = 1 ∧ a = 1 ∧ c = 0))) := by tauto
    rw [if_neg h, if_neg h']

lemma d3hWitness_comm_bc (a b c m n : Fin 4) :
    d3hWitness a b c m n = d3hWitness a c b m n := by
  unfold d3hWitness
  by_cases h : m = 2 ∧ n = 2 ∧
    ((a = 0 ∧ b = 1 ∧ c = 1) ∨ (a = 1 ∧ b = 0 ∧ c = 1) ∨ (a = 1 ∧ b = 1 ∧ c = 0))
  · have h' : m = 2 ∧ n = 2 ∧
      ((a = 0 ∧ c = 1 ∧ b = 1) ∨ (a = 1 ∧ c = 0 ∧ b = 1) ∨ (a = 1 ∧ c = 1 ∧ b = 0)) := by tauto
    rw [if_pos h, if_pos h']
  · have h' : ¬(m = 2 ∧ n = 2 ∧
      ((a = 0 ∧ c = 1 ∧ b = 1) ∨ (a = 1 ∧ c = 0 ∧ b = 1) ∨ (a = 1 ∧ c = 1 ∧ b = 0))) := by tauto
    rw [if_neg h, if_neg h']

lemma d3hWitness_sym_mn (a b c m n : Fin 4) :
    d3hWitness a b c m n = d3hWitness a b c n m := by
  unfold d3hWitness
  by_cases h : m = 2 ∧ n = 2 ∧
    ((a = 0 ∧ b = 1 ∧ c = 1) ∨ (a = 1 ∧ b = 0 ∧ c = 1) ∨ (a = 1 ∧ b = 1 ∧ c = 0))
  · have h' : n = 2 ∧ m = 2 ∧
      ((a = 0 ∧ b = 1 ∧ c = 1) ∨ (a = 1 ∧ b = 0 ∧ c = 1) ∨ (a = 1 ∧ b = 1 ∧ c = 0)) := by tauto
    rw [if_pos h, if_pos h']
  · have h' : ¬(n = 2 ∧ m = 2 ∧
      ((a = 0 ∧ b = 1 ∧ c = 1) ∨ (a = 1 ∧ b = 0 ∧ c = 1) ∨ (a = 1 ∧ b = 1 ∧ c = 0))) := by tauto
    rw [if_neg h, if_neg h']

/-- Explicit metric-compatible normal-coordinate witness `ddΓ` generated by
    `g_{22} = 1 + x^0 (x^1)^2`, yielding `∇_0 R = -2 ≠ 0` (proving non-degeneracy
    of the Bianchi uniqueness test). -/
def nonZeroScalarGradDDG (a b r m n : Fin 4) : ℝ :=
  etaSign r * (d3hWitness a b m n r + d3hWitness a b n m r - d3hWitness a b r m n)

lemma nonZeroScalarGradDDG_metric : IsMetricNormalDerivs nonZeroScalarGradDDG := by
  constructor
  · intro a b r m n
    unfold nonZeroScalarGradDDG
    rw [d3hWitness_comm_ab a b m n r, d3hWitness_comm_ab a b n m r, d3hWitness_comm_ab a b r m n]
  · intro l r s m n
    unfold nablaRiemannNormal nonZeroScalarGradDDG
    have hrr := etaSign_mul_self r
    have hss := etaSign_mul_self s
    have h1 : d3hWitness l m n s r = d3hWitness l m n r s := d3hWitness_sym_mn l m n s r
    have h2 : d3hWitness l n m s r = d3hWitness l n m r s := d3hWitness_sym_mn l n m s r
    have hc1 : d3hWitness l m n r s = d3hWitness l n m r s := d3hWitness_comm_bc l m n r s
    calc etaSign r * (etaSign r * (d3hWitness l m n s r + d3hWitness l m s n r - d3hWitness l m r n s) -
            etaSign r * (d3hWitness l n m s r + d3hWitness l n s m r - d3hWitness l n r m s))
        = (etaSign r * etaSign r) * (d3hWitness l m n s r + d3hWitness l m s n r - d3hWitness l m r n s -
            (d3hWitness l n m s r + d3hWitness l n s m r - d3hWitness l n r m s)) := by ring
      _ = d3hWitness l m n s r + d3hWitness l m s n r - d3hWitness l m r n s -
            (d3hWitness l n m s r + d3hWitness l n s m r - d3hWitness l n r m s) := by rw [hrr, one_mul]
      _ = -(d3hWitness l m n r s + d3hWitness l m r n s - d3hWitness l m s n r -
            (d3hWitness l n m r s + d3hWitness l n r m s - d3hWitness l n s m r)) := by
            rw [h1, h2, hc1]; ring
      _ = -((etaSign s * etaSign s) * (d3hWitness l m n r s + d3hWitness l m r n s - d3hWitness l m s n r -
            (d3hWitness l n m r s + d3hWitness l n r m s - d3hWitness l n s m r))) := by rw [hss, one_mul]
      _ = -(etaSign s * (etaSign s * (d3hWitness l m n r s + d3hWitness l m r n s - d3hWitness l m s n r) -
            etaSign s * (d3hWitness l n m r s + d3hWitness l n r m s - d3hWitness l n s m r))) := by ring

lemma nonZeroScalarGradDDG_nablaScalar_ne_zero :
    nablaScalarNormal nonZeroScalarGradDDG 0 ≠ 0 := by
  unfold nablaScalarNormal nablaRicciNormal nablaRiemannNormal
  simp [Fin.sum_univ_four, nonZeroScalarGradDDG, d3hWitness, etaSign]

/-- Admissibility of a trace coefficient `c` in `E^{(c)}_{μν} = R_{μν} + c η_{μν} R`:
    its contracted covariant divergence vanishes for *every* metric-compatible `ddΓ`. -/
def IsBianchiConservedTraceCoeff (c : ℝ) : Prop :=
  ∀ (ddΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ),
    IsMetricNormalDerivs ddΓ →
    ∀ n : Fin 4,
      (∑ m : Fin 4, etaSign m * nablaRicciNormal ddΓ m m n) +
      c * nablaScalarNormal ddΓ n = 0

/-- **Universal Reductio 2C (`M1Forced` Einstein Trace Coefficient `c = -1/2` from Bianchi):**
    Among all linear combinations `R_{μν} + c η_{μν} R`, exact covariant conservation
    across all metric-compatible curvatures uniquely forces `c = -1/2`. -/
theorem einstein_trace_coeff_m1_forced_by_bianchi :
    M1Forced IsBianchiConservedTraceCoeff (-1 / 2 : ℝ) where
  forced := by
    intro ddΓ hMet n
    have hcb := contracted_bianchi_normal_coords ddΓ hMet n
    linarith
  unique := by
    intro c hc
    have h0 := hc nonZeroScalarGradDDG nonZeroScalarGradDDG_metric 0
    have hcb := contracted_bianchi_normal_coords nonZeroScalarGradDDG nonZeroScalarGradDDG_metric 0
    have hne := nonZeroScalarGradDDG_nablaScalar_ne_zero
    have hmul : (c + 1 / 2) * nablaScalarNormal nonZeroScalarGradDDG 0 = 0 := by linarith
    rcases mul_eq_zero.mp hmul with hzero | hsc
    · linarith
    · exact absurd hsc hne

/-! ## Pillar 3: Universal Newtonian Weak-Field Limit (PPN `γ = 1`, Poisson `∇²Φ = 4π G_N ρ`, `a = -∇Φ`) -/

/-- Static weak-field linearized Ricci components for `g₀₀ = -(1 + 2Φ)`,
    `g_{ij} = (1 - 2γ Φ) δ_{ij}` with symmetric spatial Hessian `HΦ : Fin 3 → Fin 3 → ℝ`
    (`HΦ i j = ∂_i ∂_j Φ`) and Laplacian `lapΦ = ∑_k HΦ k k`. -/
def laplacian3 (HΦ : Fin 3 → Fin 3 → ℝ) : ℝ :=
  HΦ 0 0 + HΦ 1 1 + HΦ 2 2

def weakRic00 (HΦ : Fin 3 → Fin 3 → ℝ) : ℝ :=
  laplacian3 HΦ

def weakRicSpatial (γ : ℝ) (HΦ : Fin 3 → Fin 3 → ℝ) (i j : Fin 3) : ℝ :=
  (γ - 1) * HΦ i j + γ * (if i = j then 1 else 0) * laplacian3 HΦ

def weakRicciScalar (γ : ℝ) (HΦ : Fin 3 → Fin 3 → ℝ) : ℝ :=
  -weakRic00 HΦ + ∑ i : Fin 3, weakRicSpatial γ HΦ i i

/-- Linearized `00`-component of the Einstein tensor `G₀₀ = R₀₀ - (1/2) η₀₀ R = R₀₀ + (1/2) R`. -/
noncomputable def weakEinstein00 (γ : ℝ) (HΦ : Fin 3 → Fin 3 → ℝ) : ℝ :=
  weakRic00 HΦ + (1 / 2 : ℝ) * weakRicciScalar γ HΦ

/-- Linearized spatial Einstein tensor `G_{ij} = R_{ij} - (1/2) δ_{ij} R`. -/
noncomputable def weakEinsteinSpatial (γ : ℝ) (HΦ : Fin 3 → Fin 3 → ℝ) (i j : Fin 3) : ℝ :=
  weakRicSpatial γ HΦ i j - (1 / 2 : ℝ) * (if i = j then 1 else 0) * weakRicciScalar γ HΦ

lemma weakRicciScalar_eq (γ : ℝ) (HΦ : Fin 3 → Fin 3 → ℝ) :
    weakRicciScalar γ HΦ = (4 * γ - 2) * laplacian3 HΦ := by
  unfold weakRicciScalar weakRic00 weakRicSpatial laplacian3
  simp [Fin.sum_univ_three]
  ring

lemma weakEinstein00_eq (γ : ℝ) (HΦ : Fin 3 → Fin 3 → ℝ) :
    weakEinstein00 γ HΦ = 2 * γ * laplacian3 HΦ := by
  unfold weakEinstein00 weakRic00
  rw [weakRicciScalar_eq]
  ring

lemma weakEinsteinSpatial_eq (γ : ℝ) (HΦ : Fin 3 → Fin 3 → ℝ) (i j : Fin 3) :
    weakEinsteinSpatial γ HΦ i j =
      (γ - 1) * (HΦ i j - (if i = j then 1 else 0) * laplacian3 HΦ) := by
  unfold weakEinsteinSpatial weakRicSpatial
  rw [weakRicciScalar_eq]
  split_ifs <;> ring

/-- **Universal Reductio 3A (`M1Forced` Eddington PPN Parameter `γ = 1`):**
    Vanishing of the spatial Einstein tensor `G_{ij} = 0` for pressureless static
    dust across all symmetric Hessians `HΦ` uniquely forces `γ = 1`. Any `γ ≠ 1`
    provably `RequiresExternalCatalogue`. -/
def IsPressurelessDustPPN (γ : ℝ) : Prop :=
  ∀ (HΦ : Fin 3 → Fin 3 → ℝ), (∀ i j, HΦ i j = HΦ j i) →
    ∀ i j : Fin 3, weakEinsteinSpatial γ HΦ i j = 0

theorem ppn_gamma_m1_forced :
    M1Forced IsPressurelessDustPPN (1 : ℝ) where
  forced := by
    intro HΦ _ i j
    rw [weakEinsteinSpatial_eq]
    ring
  unique := by
    intro γ hγ
    -- Test on diagonal Hessian `diag(1, 0, 0)` (which has `HΦ 1 1 - lapΦ = -1 ≠ 0`)
    let H0 : Fin 3 → Fin 3 → ℝ := fun i j => if i = 0 ∧ j = 0 then 1 else 0
    have hSym : ∀ i j, H0 i j = H0 j i := by
      intro i j; fin_cases i <;> fin_cases j <;> rfl
    have h11 := hγ H0 hSym 1 1
    rw [weakEinsteinSpatial_eq] at h11
    simp [H0, laplacian3] at h11
    linarith

theorem non_gr_ppn_gamma_needs_catalogue (γ : ℝ) (hne : γ ≠ 1) :
    RequiresExternalCatalogue IsPressurelessDustPPN γ :=
  m1_alternative_needs_catalogue ppn_gamma_m1_forced γ hne

/-- **Universal Theorem 3B (Poisson Equation from Einstein `G₀₀ = 8π G_N ρ`):**
    At `γ = 1`, Einstein's `00`-equation `G₀₀ = 8π G_N ρ` is equivalent to
    Newton's Poisson equation `∇²Φ = 4π G_N ρ`. -/
theorem poisson_equation_from_einstein (G_N ρ : ℝ) (HΦ : Fin 3 → Fin 3 → ℝ) :
    weakEinstein00 1 HΦ = 8 * Real.pi * G_N * ρ ↔
    laplacian3 HΦ = 4 * Real.pi * G_N * ρ := by
  rw [weakEinstein00_eq]
  constructor <;> intro h <;> linarith

/-- **Universal Reductio 3C (`M1Forced` Einstein Coupling Constant `κ = 8π G_N`):**
    Matching `G₀₀ = κ ρ` (at `γ = 1`) to Newton's Poisson equation `∇²Φ = 4π G_N ρ`
    for any nonzero mass density `ρ ≠ 0` uniquely forces `κ = 8π G_N`. -/
theorem einstein_coupling_kappa_m1_forced (G_N : ℝ) :
    M1Forced
      (fun κ : ℝ => ∀ (ρ : ℝ) (HΦ : Fin 3 → Fin 3 → ℝ),
        laplacian3 HΦ = 4 * Real.pi * G_N * ρ → weakEinstein00 1 HΦ = κ * ρ)
      (8 * Real.pi * G_N) where
  forced := by
    intro ρ HΦ hP
    rw [weakEinstein00_eq]
    linarith
  unique := by
    intro κ hκ
    let H1 : Fin 3 → Fin 3 → ℝ := fun i j =>
      if i = 0 ∧ j = 0 then 4 * Real.pi * G_N else 0
    have hLap : laplacian3 H1 = 4 * Real.pi * G_N * 1 := by
      simp [H1, laplacian3]
    have hEq := hκ 1 H1 hLap
    rw [weakEinstein00_eq, hLap] at hEq
    linarith

/-- **Universal Theorem 3D (Newtonian Free-Fall `a^i = -∂_i Φ` from Track 44 Geodesic):**
    For a static weak-field metric (`dg 0 = 0`, `dg k 0 0 = -2 ∂_k Φ`, `ginv = diag(-1,1,1,1)`)
    and a slow test particle (`v = (1, 0, 0, 0)`), Track 44's `geodesicAccel` gives
    exact Newtonian acceleration `a^0 = 0`, `a^i = -∂_i Φ` for `i = 1, 2, 3`. -/
def weakStaticMetricInv : Matrix (Fin 4) (Fin 4) ℝ :=
  Matrix.diagonal etaSign

def weakStaticDG (gradΦ : Fin 4 → ℝ) (l m n : Fin 4) : ℝ :=
  if l ≠ 0 ∧ m = 0 ∧ n = 0 then -2 * gradΦ l else 0

theorem newtonian_freefall_from_geodesic (gradΦ : Fin 4 → ℝ) :
    let v : Fin 4 → ℝ := fun i => if i = 0 then 1 else 0
    geodesicAccel weakStaticMetricInv (weakStaticDG gradΦ) v 0 = 0 ∧
    ∀ i : Fin 4, i ≠ 0 →
      geodesicAccel weakStaticMetricInv (weakStaticDG gradΦ) v i = -gradΦ i := by
  intro v
  constructor
  · unfold geodesicAccel leviCivita weakStaticMetricInv weakStaticDG
    simp [v, Fin.sum_univ_four, etaSign]
  · intro i hi
    unfold geodesicAccel leviCivita weakStaticMetricInv weakStaticDG
    fin_cases i
    · exact absurd rfl hi
    · simp [v, Fin.sum_univ_four, etaSign]
    · simp [v, Fin.sum_univ_four, etaSign]
    · simp [v, Fin.sum_univ_four, etaSign]

/-! ## Pillar 4: Exact 4D Gravitational-Wave TT Polarizations (`e_+`, `e_×`, `D(D-3)/2 = 2`) -/

/-- A symmetric `4 × 4` metric perturbation `h` satisfies the Transverse-Traceless
    (TT) gravitational-wave conditions for null wavevector `k = (1, 0, 0, 1)` iff:
    1. Symmetric: `h i j = h j i`,
    2. Spatial gauge: `h 0 j = 0`,
    3. Transverse to `k = (1, 0, 0, 1)`: `∑_m η^{mm} h_{i m} k_m = 0` (reducing to `h i 3 = 0`),
    4. Traceless: `∑_m η^{mm} h_{m m} = 0`. -/
def IsTTGravitationalWave (h : Matrix (Fin 4) (Fin 4) ℝ) : Prop :=
  (∀ i j, h i j = h j i) ∧
  (∀ j, h 0 j = 0) ∧
  (∀ i, -h i 0 + h i 3 = 0) ∧
  (∑ m : Fin 4, etaSign m * h m m = 0)

/-- The canonical `+` polarization basis matrix `e_+ = diag(0, 1, -1, 0)`. -/
def gwPlusBasis : Matrix (Fin 4) (Fin 4) ℝ :=
  Matrix.of fun i j =>
    if i = 1 ∧ j = 1 then 1
    else if i = 2 ∧ j = 2 then -1
    else 0

/-- The canonical `×` polarization basis matrix `e_×` (1 at `(1,2)` and `(2,1)`). -/
def gwCrossBasis : Matrix (Fin 4) (Fin 4) ℝ :=
  Matrix.of fun i j =>
    if (i = 1 ∧ j = 2) ∨ (i = 2 ∧ j = 1) then 1 else 0

/-- Linear combination `h_+ e_+ + h_× e_×`. -/
def gwWaveOfAmplitudes (p : ℝ × ℝ) : Matrix (Fin 4) (Fin 4) ℝ :=
  p.1 • gwPlusBasis + p.2 • gwCrossBasis

/-- **Universal Theorem 4A (Exact 2-Polarization Characterization `TT ⇔ Span(e_+, e_×)`):**
    A `4 × 4` perturbation `h` satisfies `IsTTGravitationalWave h` if and only if
    there exists a unique pair `(h_+, h_×) : ℝ × ℝ` with `h = h_+ e_+ + h_× e_×`. -/
theorem tt_wave_iff_plus_cross (h : Matrix (Fin 4) (Fin 4) ℝ) :
    IsTTGravitationalWave h ↔ ∃ p : ℝ × ℝ, h = gwWaveOfAmplitudes p := by
  constructor
  · rintro ⟨hSym, h0, hTrans, hTr⟩
    refine ⟨(h 1 1, h 1 2), ?_⟩
    have h3 : ∀ i : Fin 4, h i 3 = 0 := by
      intro i
      have ht := hTrans i
      have hi0 : h i 0 = 0 := by rw [hSym i 0]; exact h0 i
      linarith
    have h22 : h 2 2 = -h 1 1 := by
      simp [Fin.sum_univ_four, etaSign, h0 0, h3 3] at hTr
      linarith
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp [gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis,
        Fin.zero_eta, Fin.mk_one, Fin.reduceFinMk]
    · exact h0 0
    · exact h0 1
    · exact h0 2
    · exact h0 3
    · rw [hSym 1 0]; exact h0 1
    · exact h3 1
    · rw [hSym 2 0]; exact h0 2
    · exact hSym 2 1
    · exact h22
    · exact h3 2
    · rw [hSym 3 0]; exact h0 3
    · rw [hSym 3 1]; exact h3 1
    · rw [hSym 3 2]; exact h3 2
    · exact h3 3
  · rintro ⟨⟨a, b⟩, rfl⟩
    refine ⟨?_, ?_, ?_, ?_⟩
    · intro i j
      fin_cases i <;> fin_cases j <;>
        simp [gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis]
    · intro j
      fin_cases j <;>
        simp [gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis]
    · intro i
      fin_cases i <;>
        simp [gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis]
    · simp [Fin.sum_univ_four, etaSign, gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis]

/-- Linear independence of the two gravitational-wave polarizations `e_+` and `e_×`. -/
theorem tt_polarizations_linearly_independent (a b : ℝ)
    (h0 : gwWaveOfAmplitudes (a, b) = 0) : a = 0 ∧ b = 0 := by
  have h11 : gwWaveOfAmplitudes (a, b) 1 1 = 0 := by rw [h0]; rfl
  have h12 : gwWaveOfAmplitudes (a, b) 1 2 = 0 := by rw [h0]; rfl
  simp [gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis] at h11 h12
  exact ⟨h11, h12⟩

/-- **Universal Reductio 4B (`M1Forced` Unique `(h_+, h_×)` Amplitude Decomposition):**
    Every TT gravitational wave `h` uniquely determines its `(h_+, h_×)` amplitude pair. -/
theorem tt_wave_decomposition_m1_forced (h : Matrix (Fin 4) (Fin 4) ℝ)
    (hTT : IsTTGravitationalWave h) :
    M1Forced (fun p : ℝ × ℝ => h = gwWaveOfAmplitudes p) (h 1 1, h 1 2) where
  forced := by
    rcases (tt_wave_iff_plus_cross h).mp hTT with ⟨⟨a, b⟩, hab⟩
    have ha : h 1 1 = a := by
      rw [hab]; simp [gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis]
    have hb : h 1 2 = b := by
      rw [hab]; simp [gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis]
    rw [ha, hb]; exact hab
  unique := by
    rintro ⟨a, b⟩ hab
    have ha : h 1 1 = a := by
      rw [hab]; simp [gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis]
    have hb : h 1 2 = b := by
      rw [hab]; simp [gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis]
    ext <;> simp [ha, hb]

/-- Number of propagating massless helicity-2 gravitational-wave polarizations
    in `D` spacetime dimensions: `D * (D - 3) / 2`. -/
def gwPolarizations (D : ℕ) : ℕ := D * (D - 3) / 2

lemma gwPolarizations_3 : gwPolarizations 3 = 0 := rfl
lemma gwPolarizations_4 : gwPolarizations 4 = 2 := rfl
lemma gwPolarizations_5 : gwPolarizations 5 = 5 := rfl

/-- **Universal Reductio 4C (`M1Forced` `D = 4` from Two GW Polarizations):**
    For `D ≥ 3`, having exactly 2 propagating gravitational-wave polarizations
    (`D * (D - 3) / 2 = 2`) uniquely forces `D = 4`. Any `D ≠ 4` (with `D ≥ 3`)
    either has zero propagating waves (`D = 3`) or `≥ 5` polarizations (`D ≥ 5`). -/
theorem gw_two_polarizations_forces_4d :
    M1Forced (fun D : ℕ => D ≥ 3 ∧ gwPolarizations D = 2) 4 where
  forced := ⟨by omega, rfl⟩
  unique := by
    intro D ⟨hD3, hPol⟩
    unfold gwPolarizations at hPol
    by_cases h3 : D = 3
    · subst h3; simp at hPol
    · by_cases h4 : D = 4
      · exact h4
      · have h5 : D ≥ 5 := by omega
        have hmul : D * (D - 3) ≥ 5 * 2 := Nat.mul_le_mul h5 (by omega)
        omega

/-! ## Pillar 5: Unified Complete M1-to-GR Physical Closure (Tracks 41 + 42 + 43 + 44 + 45) -/

/-- Complete physical GR closure combining Tracks 41–44 with the curvature,
    Bianchi, Newtonian/PPN, and gravitational-wave observables of Track 45. -/
structure FullPhysicalGRClosure where
  framework : CompleteGRPhysicalFramework
  einsteinTraceCoeff : ℝ
  ppnGamma : ℝ
  gwPolarizationCount : ℕ

/-- The canonical complete physical 4D General Relativity closure forced by M1. -/
noncomputable def canonicalFullGRClosure : FullPhysicalGRClosure where
  framework := canonicalCompleteGRFramework
  einsteinTraceCoeff := -1 / 2
  ppnGamma := 1
  gwPolarizationCount := 2

/-- Full M1 admissibility predicate on `FullPhysicalGRClosure`. -/
def M1FullPhysicalGRAdmissible (C : FullPhysicalGRClosure) : Prop :=
  M1CompleteGRAdmissible C.framework ∧
  IsBianchiConservedTraceCoeff C.einsteinTraceCoeff ∧
  IsPressurelessDustPPN C.ppnGamma ∧
  C.gwPolarizationCount = gwPolarizations C.framework.spacetime.dynamics.dim

/-- **Grand Physical Closure Uniqueness (`M1Forced` Complete Physical 4D GR):**
    `canonicalFullGRClosure` is uniquely M1-forced across the entire chain from
    pre-geometric operational records through curvature, Bianchi conservation,
    the Newtonian Poisson limit (`γ = 1`, `κ = 8π G_N`), and the 2 TT
    gravitational-wave polarizations. -/
theorem m1_forced_full_physical_gr_closure :
    M1Forced M1FullPhysicalGRAdmissible canonicalFullGRClosure where
  forced := ⟨m1_forced_complete_4d_gr_framework.forced,
    einstein_trace_coeff_m1_forced_by_bianchi.forced,
    ppn_gamma_m1_forced.forced, rfl⟩
  unique := by
    intro C ⟨hF, hTr, hPPN, hPol⟩
    have hFEq : C.framework = canonicalCompleteGRFramework :=
      m1_forced_complete_4d_gr_framework.unique C.framework hF
    have hTrEq : C.einsteinTraceCoeff = -1 / 2 :=
      einstein_trace_coeff_m1_forced_by_bianchi.unique C.einsteinTraceCoeff hTr
    have hPPNEq : C.ppnGamma = 1 :=
      ppn_gamma_m1_forced.unique C.ppnGamma hPPN
    have hDim : C.framework.spacetime.dynamics.dim = 4 := by
      rw [hFEq]; rfl
    have hPolEq : C.gwPolarizationCount = 2 := by
      rw [hPol, hDim]; rfl
    cases C
    simp only at hFEq hTrEq hPPNEq hPolEq
    subst hFEq hTrEq hPPNEq hPolEq
    rfl

theorem any_alternative_physical_gr_needs_catalogue (C : FullPhysicalGRClosure)
    (hC : C ≠ canonicalFullGRClosure) :
    RequiresExternalCatalogue M1FullPhysicalGRAdmissible C :=
  m1_alternative_needs_catalogue m1_forced_full_physical_gr_closure C hC

/-- **Master Composition (Tracks 41 + 42 + 43 + 44 + 45):**
    Single Lean theorem unifying all five universal M1 reductio tracks:
    - Track 45: First & Second Bianchi identities, contracted Bianchi forcing
      `c = -1/2`, PPN `γ = 1`, Poisson limit `κ = 8π G_N`, Newtonian free-fall
      `a = -∇Φ`, and exact 2 TT gravitational-wave polarizations forcing `D = 4`,
    - Track 44: Equivalence Principle (`G₁ = G₂`, `γ ≡ 1`), Levi-Civita
      uniqueness, geodesic equation, covariant stress conservation,
    - Track 43: Jordan–von Neumann metricity, Alexandrov–Zeeman null-cone
      rigidity + volume normalization, Hausdorff quotient, bi-Lipschitz atlas,
    - Track 42: Mutual exchange, relabelling invariance, Ostrogradsky 2nd-order,
      Hadamard Lorentzian signature, `D = 4` Weyl + Gauss–Bonnet uniqueness,
    - Track 41: 4D Palatini variation, curved 4D witness, 4D Gauss–Bonnet vanishing. -/
theorem m1_complete_physical_gr_master_theorem :
    M1Forced M1FullPhysicalGRAdmissible canonicalFullGRClosure ∧
    (∀ C ≠ canonicalFullGRClosure, RequiresExternalCatalogue M1FullPhysicalGRAdmissible C) ∧
    M1Forced IsFirstBianchiAdmissible (fun _ _ _ _ => (0 : ℝ)) ∧
    M1Forced IsBianchiConservedTraceCoeff (-1 / 2 : ℝ) ∧
    M1Forced IsPressurelessDustPPN (1 : ℝ) ∧
    M1Forced (fun D : ℕ => D ≥ 3 ∧ gwPolarizations D = 2) 4 ∧
    M1Forced M1CompleteGRAdmissible canonicalCompleteGRFramework := by
  exact ⟨m1_forced_full_physical_gr_closure,
    any_alternative_physical_gr_needs_catalogue,
    first_bianchi_m1_forced,
    einstein_trace_coeff_m1_forced_by_bianchi,
    ppn_gamma_m1_forced,
    gw_two_polarizations_forces_4d,
    m1_forced_complete_4d_gr_framework⟩

end D0.Condensed.M1RiemannBianchiNewtonianAndGW
