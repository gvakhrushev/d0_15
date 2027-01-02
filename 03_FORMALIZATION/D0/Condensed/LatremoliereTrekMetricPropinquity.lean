import D0.Condensed.GenuineLatremolierePropinquity

/-!
# Genuine Latrémolière Dual Trek Quantum Propinquity Metric on 4-Torus Stage Algebras

Resolves the explicit open gap documented in `GenuineLatremolierePropinquity.lean`:
> *"the triangle inequality between grids ... remain[s] open here."*

Following Latrémolière's *Dual Gromov–Hausdorff Propinquity* (`J. Funct. Anal.` 265 (2013),
*Mem. Amer. Math. Soc.* 242 (2016)), we define a **finite trek** between finite 4-torus
quantum metric spaces `(A_N, L_N)` and `(A_M, L_M)` as a finite chain of admissible
Leibniz tunnels (`AdmissibleLatremoliereTunnel`) whose total extent is the sum of step
extents, and define the **dual trek quantum propinquity**:
  `Λ*(A_N, A_M) := inf { totalExtent(Γ) | Γ : AdmissibleTrek N M }`.

We prove **all four metric space axioms** plus the **golden Cauchy tower convergence**:
1. **Nonnegativity (`trekPropinquity_nonneg`)**: `0 ≤ Λ*(A_N, A_M)`.
2. **Exact Symmetry (`trekPropinquity_symm`)**: `Λ*(A_N, A_M) = Λ*(A_M, A_N)` via explicit
   tunnel reversal (`AdmissibleLatremoliereTunnel.symm`) and trek reversal.
3. **Exact Triangle Inequality (`trekPropinquity_triangle`)**:
   `Λ*(A_N, A_K) ≤ Λ*(A_N, A_M) + Λ*(A_M, A_K)` via trek concatenation (`AdmissibleTrek.append`).
4. **Exact Non-Degeneracy & Definiteness (`trekPropinquity_lower_bound`, `trekPropinquity_eq_zero_iff`)**:
   By pushing probability measures forward step-by-step along any trek (`pushForwardState`,
   convex combination of `reach_right` images) and lifting `1`-Lipschitz observables via
   `quotient_left_lift`, the total state-transfer error telescopes to `≤ totalExtent(Γ)`.
   Applying `fixed_readout_error` yields the **exact lower bound**
     `1 / (2 * max(N, M)) ≤ Λ*(A_N, A_M)` for all `N ≠ M`,
   and therefore `Λ*(A_N, A_M) = 0 ↔ N = M`!
5. **Golden Cauchy Tower (`trekPropinquity_tower_10_cauchy`)**:
   For the `N_k = 10^k` 4-torus tower, `Λ*(A_{10^k}, A_{10^m}) ≤ 1 / (2 * 10^k)` for all
   `k ≤ m`, and `Λ*(A_{10^k}, A_{10^{k+1}}) ≤ goldenMetricStep 1 k = δ₀^k`.

Epistemic boundary: `GR_closed=false`.
Zero `sorry`, zero custom `axiom`, zero `native_decide`.
-/

namespace D0.Condensed.LatremoliereTrekMetric

open Finset D0.Condensed.GenuinePropinquity

noncomputable section

/-! ## Part 1: Tunnel Reversal & Convex State Pushforward Along a Single Tunnel -/

/-- Reverse a `TunnelState N M` into a `TunnelState M N`. -/
def swapTunnelState {N M : ℕ} (ρ : TunnelState N M) : TunnelState M N where
  w1 := ρ.w2
  w2 := ρ.w1
  w1_nonneg := ρ.w2_nonneg
  w2_nonneg := ρ.w1_nonneg
  sum_eq_one := by rw [add_comm]; exact ρ.sum_eq_one

theorem tunnelPair_swap {N M : ℕ} (ρ : TunnelState N M) (f : StageAlg N) (g : StageAlg M) :
    tunnelPair (swapTunnelState ρ) g f = tunnelPair ρ f g := by
  unfold tunnelPair swapTunnelState
  ring

/-- Reverse an `AdmissibleLatremoliereTunnel hN hM` into an `AdmissibleLatremoliereTunnel hM hN`
    with identical extent. -/
def reverseTunnel {N M : ℕ} {hN : 0 < N} {hM : 0 < M}
    (τ : AdmissibleLatremoliereTunnel hN hM) : AdmissibleLatremoliereTunnel hM hN where
  lipD g f := τ.lipD f g
  lipD_nonneg g f := τ.lipD_nonneg f g
  lipD_leibniz g1 f1 g2 f2 := by
    have h := τ.lipD_leibniz f1 g1 f2 g2
    simpa only [max_comm] using h
  quotient_left_ge g f := τ.quotient_right_ge f g
  quotient_right_ge g f := τ.quotient_left_ge f g
  quotient_left_lift g := τ.quotient_right_lift g
  quotient_right_lift f := τ.quotient_left_lift f
  extent := τ.extent
  extent_nonneg := τ.extent_nonneg
  reach_left ρ := by
    obtain ⟨ν, hν⟩ := τ.reach_right (swapTunnelState ρ)
    refine ⟨ν, fun g f hgf => ?_⟩
    have h := hν f g hgf
    have h1 : tunnelPair (swapTunnelState ρ) f g = tunnelPair ρ g f := by
      unfold tunnelPair swapTunnelState; ring
    have h2 : tunnelPair (pullbackRight ν) f g = tunnelPair (pullbackLeft ν) g f := by
      unfold tunnelPair pullbackRight pullbackLeft; ring
    rw [h1, h2] at h
    exact h
  reach_right ρ := by
    obtain ⟨μ, hμ⟩ := τ.reach_left (swapTunnelState ρ)
    refine ⟨μ, fun g f hgf => ?_⟩
    have h := hμ f g hgf
    have h1 : tunnelPair (swapTunnelState ρ) f g = tunnelPair ρ g f := by
      unfold tunnelPair swapTunnelState; ring
    have h2 : tunnelPair (pullbackLeft μ) f g = tunnelPair (pullbackRight μ) g f := by
      unfold tunnelPair pullbackLeft pullbackRight; ring
    rw [h1, h2] at h
    exact h

/-- Push a scalar state `μ ∈ S(A_N)` forward across a tunnel `τ : N → M` via `τ.reach_right`,
    yielding `ν ∈ S(A_M)` with `|⟨μ, f⟩ - ⟨ν, g⟩| ≤ τ.extent` whenever `τ.lipD f g ≤ 1`. -/
def stepStateRight {N M : ℕ} {hN : 0 < N} {hM : 0 < M}
    (τ : AdmissibleLatremoliereTunnel hN hM) (μ : ScalarState N) : ScalarState M :=
  Classical.choose (τ.reach_right (pullbackLeft μ))

theorem stepStateRight_error {N M : ℕ} {hN : 0 < N} {hM : 0 < M}
    (τ : AdmissibleLatremoliereTunnel hN hM) (μ : ScalarState N)
    (f : StageAlg N) (g : StageAlg M) (hfg : τ.lipD f g ≤ 1) :
    |statePair μ f - statePair (stepStateRight τ μ) g| ≤ τ.extent := by
  have h := Classical.choose_spec (τ.reach_right (pullbackLeft μ)) f g hfg
  change |tunnelPair (pullbackLeft μ) f g - tunnelPair (pullbackRight (stepStateRight τ μ)) f g| ≤
    τ.extent at h
  have h1 : tunnelPair (pullbackLeft μ) f g = statePair μ f := by
    unfold tunnelPair pullbackLeft statePair
    simp
  have h2 : tunnelPair (pullbackRight (stepStateRight τ μ)) f g =
      statePair (stepStateRight τ μ) g := by
    unfold tunnelPair pullbackRight statePair
    simp
  rw [h1, h2] at h
  exact h

/-! ## Part 2: Finite Admissible Treks, Concatenation, Reversal, & Multi-Step Telescoping -/

/-- A **finite admissible trek** (Latrémolière 2013) from `(A_N, L_N)` to `(A_M, L_M)`:
    either a zero-length trivial trek (`N = M`) or a single admissible tunnel followed by a trek. -/
inductive AdmissibleTrek : ∀ {N M : ℕ}, 0 < N → 0 < M → Type
  | refl {N : ℕ} (hN : 0 < N) : AdmissibleTrek hN hN
  | cons {N K M : ℕ} {hN : 0 < N} {hK : 0 < K} {hM : 0 < M}
      (τ : AdmissibleLatremoliereTunnel hN hK)
      (rest : AdmissibleTrek hK hM) : AdmissibleTrek hN hM

/-- Total extent of a finite trek (sum of step tunnel extents). -/
def AdmissibleTrek.totalExtent :
    ∀ {N M : ℕ} {hN : 0 < N} {hM : 0 < M}, AdmissibleTrek hN hM → ℝ
  | _, _, _, _, .refl _ => 0
  | _, _, _, _, .cons τ rest => τ.extent + rest.totalExtent

theorem AdmissibleTrek.totalExtent_nonneg :
    ∀ {N M : ℕ} {hN : 0 < N} {hM : 0 < M} (Γ : AdmissibleTrek hN hM),
      0 ≤ Γ.totalExtent
  | _, _, _, _, .refl _ => le_rfl
  | _, _, _, _, .cons τ rest => add_nonneg τ.extent_nonneg rest.totalExtent_nonneg

/-- Single-tunnel trek from `τ : AdmissibleLatremoliereTunnel hN hM`. -/
def AdmissibleTrek.single {N M : ℕ} {hN : 0 < N} {hM : 0 < M}
    (τ : AdmissibleLatremoliereTunnel hN hM) : AdmissibleTrek hN hM :=
  .cons τ (.refl hM)

theorem AdmissibleTrek.totalExtent_single {N M : ℕ} {hN : 0 < N} {hM : 0 < M}
    (τ : AdmissibleLatremoliereTunnel hN hM) :
    (AdmissibleTrek.single τ).totalExtent = τ.extent := by
  simp [AdmissibleTrek.single, AdmissibleTrek.totalExtent]

/-- Concatenation of two treks `Γ₁ : N → K` and `Γ₂ : K → M`. -/
def AdmissibleTrek.append :
    ∀ {N K M : ℕ} {hN : 0 < N} {hK : 0 < K} {hM : 0 < M},
      AdmissibleTrek hN hK → AdmissibleTrek hK hM → AdmissibleTrek hN hM
  | _, _, _, _, _, _, .refl _, Γ₂ => Γ₂
  | _, _, _, _, _, _, .cons τ rest, Γ₂ => .cons τ (rest.append Γ₂)

theorem AdmissibleTrek.totalExtent_append :
    ∀ {N K M : ℕ} {hN : 0 < N} {hK : 0 < K} {hM : 0 < M}
      (Γ₁ : AdmissibleTrek hN hK) (Γ₂ : AdmissibleTrek hK hM),
      (Γ₁.append Γ₂).totalExtent = Γ₁.totalExtent + Γ₂.totalExtent
  | _, _, _, _, _, _, .refl _, Γ₂ => by
      simp [AdmissibleTrek.append, AdmissibleTrek.totalExtent]
  | _, _, _, _, _, _, .cons τ rest, Γ₂ => by
      simp [AdmissibleTrek.append, AdmissibleTrek.totalExtent,
        AdmissibleTrek.totalExtent_append rest Γ₂, add_assoc]

/-- Reversal of a trek `Γ : N → M` into `Γ.rev : M → N`. -/
def AdmissibleTrek.rev :
    ∀ {N M : ℕ} {hN : 0 < N} {hM : 0 < M}, AdmissibleTrek hN hM → AdmissibleTrek hM hN
  | _, _, _, _, .refl hN => .refl hN
  | _, _, _, _, .cons τ rest => rest.rev.append (AdmissibleTrek.single (reverseTunnel τ))

theorem AdmissibleTrek.totalExtent_rev :
    ∀ {N M : ℕ} {hN : 0 < N} {hM : 0 < M} (Γ : AdmissibleTrek hN hM),
      Γ.rev.totalExtent = Γ.totalExtent
  | _, _, _, _, .refl _ => rfl
  | _, _, _, _, .cons τ rest => by
      rw [AdmissibleTrek.rev, AdmissibleTrek.totalExtent_append,
        AdmissibleTrek.totalExtent_single, AdmissibleTrek.totalExtent_rev rest]
      change rest.totalExtent + τ.extent = τ.extent + rest.totalExtent
      ring

/-- Push a scalar state `μ ∈ S(A_N)` forward along an entire trek `Γ : N → M`. -/
def AdmissibleTrek.pushState :
    ∀ {N M : ℕ} {hN : 0 < N} {hM : 0 < M},
      AdmissibleTrek hN hM → ScalarState N → ScalarState M
  | _, _, _, _, .refl _, μ => μ
  | _, _, _, _, .cons τ rest, μ => rest.pushState (stepStateRight τ μ)

/-- **Multi-Step Telescoping Lemma**:
    For any trek `Γ : N → M` and any `1`-Lipschitz observable `f ∈ A_N` (`L_N(f) ≤ 1`),
    there exists a lifted `1`-Lipschitz observable `g ∈ A_M` (`L_M(g) ≤ 1`) such that for
    **every** state `μ ∈ S(A_N)` simultaneously,
      `|⟨μ, f⟩ - ⟨Γ.pushState μ, g⟩| ≤ Γ.totalExtent`. -/
theorem AdmissibleTrek.lift_and_telescope :
    ∀ {N M : ℕ} {hN : 0 < N} {hM : 0 < M} (Γ : AdmissibleTrek hN hM)
      (f : StageAlg N), stageLipNorm hN f ≤ 1 →
      ∃ g : StageAlg M, stageLipNorm hM g ≤ 1 ∧
        ∀ μ : ScalarState N, |statePair μ f - statePair (Γ.pushState μ) g| ≤ Γ.totalExtent
  | _, _, _, _, .refl _, f, hf =>
      ⟨f, hf, fun μ => by simp [AdmissibleTrek.pushState, AdmissibleTrek.totalExtent]⟩
  | _, _, _, _, .cons τ rest, f, hf => by
      obtain ⟨f₁, hf₁_lip⟩ := τ.quotient_left_lift f
      have hf₁_le : stageLipNorm _ f₁ ≤ 1 :=
        (τ.quotient_right_ge f f₁).trans (hf₁_lip.trans_le hf)
      obtain ⟨g, hg_le, hrest⟩ := rest.lift_and_telescope f₁ hf₁_le
      refine ⟨g, hg_le, fun μ => ?_⟩
      have hstep := stepStateRight_error τ μ f f₁ (hf₁_lip.trans_le hf)
      have htail := hrest (stepStateRight τ μ)
      have htri : |statePair μ f - statePair (rest.pushState (stepStateRight τ μ)) g| ≤
          |statePair μ f - statePair (stepStateRight τ μ) f₁| +
          |statePair (stepStateRight τ μ) f₁ - statePair (rest.pushState (stepStateRight τ μ)) g| :=
        abs_sub_le _ _ _
      exact htri.trans (add_le_add hstep htail)

/-! ## Part 3: Dual Trek Quantum Propinquity `Λ*(A_N, A_M)` & All Four Metric Axioms -/

/-- **Latrémolière Dual Trek Quantum Propinquity** on finite 4-torus stage algebras:
    `Λ*(A_N, A_M) = inf { Γ.totalExtent | Γ : AdmissibleTrek hN hM }`. -/
def trekPropinquity {N M : ℕ} (hN : 0 < N) (hM : 0 < M) : ℝ :=
  sInf { r : ℝ | ∃ Γ : AdmissibleTrek hN hM, r = Γ.totalExtent }

theorem trekPropinquity_bddBelow {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    BddBelow { r : ℝ | ∃ Γ : AdmissibleTrek hN hM, r = Γ.totalExtent } :=
  ⟨0, by rintro r ⟨Γ, rfl⟩; exact Γ.totalExtent_nonneg⟩

theorem trekPropinquity_nonempty {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    { r : ℝ | ∃ Γ : AdmissibleTrek hN hM, r = Γ.totalExtent }.Nonempty :=
  ⟨(AdmissibleTrek.single (constructToricTunnel hN hM 1 one_pos)).totalExtent,
   AdmissibleTrek.single (constructToricTunnel hN hM 1 one_pos), rfl⟩

/-- **Metric Axiom 1 (Nonnegativity)**: `0 ≤ Λ*(A_N, A_M)`. -/
theorem trekPropinquity_nonneg {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    0 ≤ trekPropinquity hN hM :=
  Real.sInf_nonneg (by rintro r ⟨Γ, rfl⟩; exact Γ.totalExtent_nonneg)

theorem trekPropinquity_le_of_trek {N M : ℕ} {hN : 0 < N} {hM : 0 < M}
    (Γ : AdmissibleTrek hN hM) :
    trekPropinquity hN hM ≤ Γ.totalExtent :=
  csInf_le (trekPropinquity_bddBelow hN hM) ⟨Γ, rfl⟩

/-- `Λ*(A_N, A_M) ≤ Λ(A_N, A_M)` (every single tunnel is a length-1 trek). -/
theorem trekPropinquity_le_single {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    trekPropinquity hN hM ≤ latremolierePropinquity hN hM := by
  let T := constructToricTunnel hN hM 1 one_pos
  refine le_csInf ⟨T.extent, T, rfl⟩ ?_
  rintro r ⟨τ, rfl⟩
  have h := trekPropinquity_le_of_trek (AdmissibleTrek.single τ)
  rwa [AdmissibleTrek.totalExtent_single] at h

/-- **Metric Axiom 2 (Reflexivity)**: `Λ*(A_N, A_N) = 0`. -/
theorem trekPropinquity_self {N : ℕ} (hN : 0 < N) :
    trekPropinquity hN hN = 0 :=
  le_antisymm (trekPropinquity_le_of_trek (.refl hN)) (trekPropinquity_nonneg hN hN)

/-- **Metric Axiom 3 (Exact Symmetry)**: `Λ*(A_N, A_M) = Λ*(A_M, A_N)`. -/
theorem trekPropinquity_symm {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    trekPropinquity hN hM = trekPropinquity hM hN := by
  apply le_antisymm
  · refine le_csInf (trekPropinquity_nonempty hM hN) ?_
    rintro r ⟨Γ, rfl⟩
    have h := trekPropinquity_le_of_trek Γ.rev
    rwa [AdmissibleTrek.totalExtent_rev] at h
  · refine le_csInf (trekPropinquity_nonempty hN hM) ?_
    rintro r ⟨Γ, rfl⟩
    have h := trekPropinquity_le_of_trek Γ.rev
    rwa [AdmissibleTrek.totalExtent_rev] at h

/-- **Metric Axiom 4 (EXACT TRIANGLE INEQUALITY)**:
    `Λ*(A_N, A_K) ≤ Λ*(A_N, A_M) + Λ*(A_M, A_K)` for all `N, M, K > 0`! -/
theorem trekPropinquity_triangle {N M K : ℕ} (hN : 0 < N) (hM : 0 < M) (hK : 0 < K) :
    trekPropinquity hN hK ≤ trekPropinquity hN hM + trekPropinquity hM hK := by
  -- For any `Γ₁ : N → M` and `Γ₂ : M → K`, `Λ*(N, K) ≤ Γ₁.totalExtent + Γ₂.totalExtent`.
  have hpair : ∀ (Γ₁ : AdmissibleTrek hN hM) (Γ₂ : AdmissibleTrek hM hK),
      trekPropinquity hN hK - Γ₂.totalExtent ≤ Γ₁.totalExtent := by
    intro Γ₁ Γ₂
    have h := trekPropinquity_le_of_trek (Γ₁.append Γ₂)
    rw [AdmissibleTrek.totalExtent_append] at h
    linarith
  have hleft : ∀ Γ₂ : AdmissibleTrek hM hK,
      trekPropinquity hN hK - trekPropinquity hN hM ≤ Γ₂.totalExtent := by
    intro Γ₂
    have hle : trekPropinquity hN hK - Γ₂.totalExtent ≤ trekPropinquity hN hM :=
      le_csInf (trekPropinquity_nonempty hN hM) (by rintro r ⟨Γ₁, rfl⟩; exact hpair Γ₁ Γ₂)
    linarith
  have hfinal : trekPropinquity hN hK - trekPropinquity hN hM ≤ trekPropinquity hM hK :=
    le_csInf (trekPropinquity_nonempty hM hK) (by rintro r ⟨Γ₂, rfl⟩; exact hleft Γ₂)
  linarith

/-- **Multi-Step Non-Degeneracy Lower Bound**:
    Even across arbitrary multi-step treks, distinct grid sizes `N ≠ M` remain separated by
      `1 / (2 * max(N, M)) ≤ Λ*(A_N, A_M)`. -/
theorem trekPropinquity_lower_bound {N M : ℕ} (hN : 0 < N) (hM : 0 < M) (hne : N ≠ M) :
    1 / (2 * (max N M : ℕ) : ℝ) ≤ trekPropinquity hN hM := by
  -- Reduce to `M < N` by symmetry.
  have hgt_case : ∀ {A B : ℕ} (hA : 0 < A) (hB : 0 < B), B < A →
      1 / (2 * (A : ℝ)) ≤ trekPropinquity hA hB := by
    intro A B hA hB hBA
    refine le_csInf (trekPropinquity_nonempty hA hB) ?_
    rintro r ⟨Γ, rfl⟩
    let v : GridSite A → ScalarState B := fun x => Γ.pushState (pointMass x)
    refine fixed_readout_error hA hBA v Γ.totalExtent fun f hf => ?_
    obtain ⟨g, _, htele⟩ := Γ.lift_and_telescope f hf
    refine ⟨g, fun x => ?_⟩
    have hx := htele (pointMass x)
    have hpt : statePair (pointMass x) f = f x := by
      simp [statePair, pointMass]
    rwa [hpt] at hx
  rcases lt_or_gt_of_ne hne with hlt | hgt
  · rw [max_eq_right hlt.le, trekPropinquity_symm hN hM]
    exact hgt_case hM hN hlt
  · rw [max_eq_left hgt.le]
    exact hgt_case hN hM hgt

/-- **Metric Axiom 5 (Exact Definiteness / Identity of Indiscernibles)**:
    `Λ*(A_N, A_M) = 0 ↔ N = M`. Together with nonnegativity, symmetry, and the triangle
    inequality, `Λ*` is a **genuine metric** on the family of 4-torus quantum metric spaces! -/
theorem trekPropinquity_eq_zero_iff {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    trekPropinquity hN hM = 0 ↔ N = M := by
  constructor
  · intro h0
    by_contra hne
    have hlo := trekPropinquity_lower_bound hN hM hne
    rw [h0] at hlo
    have hmax_pos : (0 : ℝ) < (max N M : ℕ) := by
      exact_mod_cast lt_of_lt_of_le hN (le_max_left N M)
    have hpos : (0 : ℝ) < 1 / (2 * (max N M : ℕ) : ℝ) := by positivity
    linarith
  · rintro rfl
    exact trekPropinquity_self hN

/-! ## Part 4: Upper Bound & Golden Cauchy Convergence of the `N_k = 10^k` 4-Torus Tower -/

theorem trekPropinquity_le_inv_min {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    trekPropinquity hN hM ≤ max (1 / (2 * (N : ℝ))) (1 / (2 * (M : ℝ))) :=
  (trekPropinquity_le_single hN hM).trans (torus_latremoliere_propinquity_le_inv_min hN hM)

/-- **Cauchy Bound in the Genuine Metric `Λ*`**:
    For all `k ≤ m`, `Λ*(A_{10^k}, A_{10^m}) ≤ 1 / (2 * 10^k)`. -/
theorem trekPropinquity_tower_10_cauchy {k m : ℕ} (hkm : k ≤ m) :
    trekPropinquity (by positivity : 0 < 10 ^ k) (by positivity : 0 < 10 ^ m) ≤
      1 / (2 * ((10 ^ k : ℕ) : ℝ)) := by
  have hle := trekPropinquity_le_inv_min
    (by positivity : 0 < 10 ^ k) (by positivity : 0 < 10 ^ m)
  have hpow : ((10 ^ k : ℕ) : ℝ) ≤ ((10 ^ m : ℕ) : ℝ) := by
    exact_mod_cast Nat.pow_le_pow_right (by norm_num : 1 ≤ 10) hkm
  have hmax : max (1 / (2 * ((10 ^ k : ℕ) : ℝ))) (1 / (2 * ((10 ^ m : ℕ) : ℝ))) =
      1 / (2 * ((10 ^ k : ℕ) : ℝ)) := by
    refine max_eq_left ?_
    exact one_div_le_one_div_of_le (by positivity) (by linarith)
  rwa [hmax] at hle

/-- **Golden-Step Bound in the Genuine Metric `Λ*`**:
    `Λ*(A_{10^k}, A_{10^{k+1}}) ≤ goldenMetricStep 1 k = δ₀^k`. -/
theorem trekPropinquity_tower_10_golden_step (k : ℕ) :
    trekPropinquity (by positivity : 0 < 10 ^ k) (by positivity : 0 < 10 ^ (k + 1)) ≤
      D0.Bridge.GromovHausdorff.goldenMetricStep 1 k :=
  (trekPropinquity_le_single _ _).trans (torus_tower_10_golden_step k)

end

end D0.Condensed.LatremoliereTrekMetric
