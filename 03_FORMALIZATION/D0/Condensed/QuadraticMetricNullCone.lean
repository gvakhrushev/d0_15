import D0.Foundation.M1Predicate
import Mathlib.Analysis.Normed.Group.Basic
import Mathlib.Topology.Separation.Basic
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Tactic

/-!
# Indefinite Jordan–von Neumann Metricity, Pointwise Null-Cone Rigidity, and Separation

Refactored metric-geometry and topological lemmas extracted from Track 43 (Pillars 1–4):
1. Signature-independent Jordan–von Neumann bi-additivity on any real vector space,
   with explicit `ℓ¹` and `ℓ∞` counterexamples.
2. Pointwise algebraic rigidity: any symmetric `4 × 4` matrix vanishing on the Minkowski
   null cone is a scalar multiple `c · η`, and unit volume + orientation fix `c = 1`.
3. General topology: separating continuous real-valued observables induce `T2Space`.
4. Metric analysis: Lipschitz continuity and uniqueness of `O(‖h‖²)` linear tangents.
-/

namespace D0.Condensed.QuadraticMetricNullCone

open D0.Foundation

/-! ## Pillar 1: Universal Jordan–von Neumann Metricity (Arbitrary Signature) -/

/-- The parallelogram identity for a quadratic cost / interval functional `Q : V → ℝ`. -/
def SatisfiesParallelogram {V : Type*} [AddCommGroup V] (Q : V → ℝ) : Prop :=
  ∀ u v : V, Q (u + v) + Q (u - v) = 2 * Q u + 2 * Q v

/-- The canonical polarization pairing associated to `Q : V → ℝ`. -/
noncomputable def polarizedForm {V : Type*} [AddCommGroup V] (Q : V → ℝ) (u v : V) : ℝ :=
  (Q (u + v) - Q (u - v)) / 4

theorem parallelogram_zero {V : Type*} [AddCommGroup V] {Q : V → ℝ}
    (hP : SatisfiesParallelogram Q) : Q 0 = 0 := by
  have h := hP 0 0
  simp only [add_zero, sub_zero] at h
  linarith

theorem parallelogram_even {V : Type*} [AddCommGroup V] {Q : V → ℝ}
    (hP : SatisfiesParallelogram Q) (v : V) : Q (-v) = Q v := by
  have h := hP 0 v
  have h0 := parallelogram_zero hP
  simp only [zero_add, zero_sub, h0, mul_zero] at h
  linarith

theorem parallelogram_two {V : Type*} [AddCommGroup V] {Q : V → ℝ}
    (hP : SatisfiesParallelogram Q) (v : V) : Q (v + v) = 4 * Q v := by
  have h := hP v v
  have h0 := parallelogram_zero hP
  simp only [sub_self, h0, add_zero] at h
  linarith

theorem polarizedForm_diag {V : Type*} [AddCommGroup V] {Q : V → ℝ}
    (hP : SatisfiesParallelogram Q) (v : V) : polarizedForm Q v v = Q v := by
  unfold polarizedForm
  rw [sub_self, parallelogram_zero hP, parallelogram_two hP]
  ring

theorem polarizedForm_symm {V : Type*} [AddCommGroup V] {Q : V → ℝ}
    (hP : SatisfiesParallelogram Q) (u v : V) :
    polarizedForm Q u v = polarizedForm Q v u := by
  unfold polarizedForm
  have hsub : Q (u - v) = Q (v - u) := by
    rw [← parallelogram_even hP (v - u), neg_sub]
  rw [add_comm u v, hsub]

theorem polarizedForm_zero_left {V : Type*} [AddCommGroup V] {Q : V → ℝ}
    (hP : SatisfiesParallelogram Q) (v : V) : polarizedForm Q 0 v = 0 := by
  unfold polarizedForm
  simp only [zero_add, zero_sub, parallelogram_even hP]
  ring

/-- Key identity: `B_Q(u₁ + u₂, v) + B_Q(u₁ - u₂, v) = 2 B_Q(u₁, v)`. -/
lemma polarizedForm_sum_diff_left {V : Type*} [AddCommGroup V] {Q : V → ℝ}
    (hP : SatisfiesParallelogram Q) (u₁ u₂ v : V) :
    polarizedForm Q (u₁ + u₂) v + polarizedForm Q (u₁ - u₂) v =
      2 * polarizedForm Q u₁ v := by
  have h1 := hP (u₁ + v) u₂
  have h2 := hP (u₁ - v) u₂
  have ha1 : u₁ + v + u₂ = u₁ + u₂ + v := by abel
  have ha2 : u₁ + v - u₂ = u₁ - u₂ + v := by abel
  have hb1 : u₁ - v + u₂ = u₁ + u₂ - v := by abel
  have hb2 : u₁ - v - u₂ = u₁ - u₂ - v := by abel
  rw [ha1, ha2] at h1
  rw [hb1, hb2] at h2
  unfold polarizedForm
  linarith

/-- **Universal Reductio 1A (Jordan–von Neumann Bi-Additivity in Arbitrary Signature):**
    On *any* real vector space `V`, if `Q : V → ℝ` satisfies the parallelogram law,
    then its polarization `B_Q(u, v) = (Q(u + v) - Q(u - v)) / 4` is strictly
    bi-additive, symmetric, and recovers `B_Q(v, v) = Q(v)`. -/
theorem polarizedForm_add_left {V : Type*} [AddCommGroup V] [Module ℝ V] {Q : V → ℝ}
    (hP : SatisfiesParallelogram Q) (x y v : V) :
    polarizedForm Q (x + y) v = polarizedForm Q x v + polarizedForm Q y v := by
  have h2 : ∀ w : V, polarizedForm Q (w + w) v = 2 * polarizedForm Q w v := by
    intro w
    have h := polarizedForm_sum_diff_left hP w w v
    rw [sub_self, polarizedForm_zero_left hP] at h
    linarith
  let u₁ : V := ((1 / 2 : ℝ) • (x + y))
  let u₂ : V := ((1 / 2 : ℝ) • (x - y))
  have hsum : u₁ + u₂ = x := by
    dsimp [u₁, u₂]
    rw [← smul_add]
    have hxy : (x + y) + (x - y) = (2 : ℝ) • x := by
      rw [two_smul]; abel
    rw [hxy, smul_smul]
    norm_num
  have hdiff : u₁ - u₂ = y := by
    dsimp [u₁, u₂]
    rw [← smul_sub]
    have hxy : (x + y) - (x - y) = (2 : ℝ) • y := by
      rw [two_smul]; abel
    rw [hxy, smul_smul]
    norm_num
  have hdouble : u₁ + u₁ = x + y := by
    dsimp [u₁]
    rw [← add_smul]
    norm_num
  have hsd := polarizedForm_sum_diff_left hP u₁ u₂ v
  rw [hsum, hdiff] at hsd
  have hd := h2 u₁
  rw [hdouble] at hd
  linarith

/-- **Exact Biconditional Characterization of Bilinear Metricity:**
    `Q : V → ℝ` satisfies the parallelogram identity **iff** there exists a
    symmetric bi-additive pairing `B : V → V → ℝ` with `Q(v) = B(v, v)`. -/
theorem parallelogram_iff_bilinear_quadratic {V : Type*} [AddCommGroup V] [Module ℝ V]
    (Q : V → ℝ) :
    SatisfiesParallelogram Q ↔
      ∃ B : V → V → ℝ,
        (∀ u v, B u v = B v u) ∧
        (∀ x y v, B (x + y) v = B x v + B y v) ∧
        (∀ v, Q v = B v v) := by
  constructor
  · intro hP
    exact ⟨polarizedForm Q, polarizedForm_symm hP, polarizedForm_add_left hP,
      fun v => (polarizedForm_diag hP v).symm⟩
  · rintro ⟨B, hSym, hAddL, hDiag⟩ u v
    have hAddR : ∀ w x y, B w (x + y) = B w x + B w y := by
      intro w x y
      rw [hSym w (x + y), hAddL, hSym x w, hSym y w]
    have hZeroL : ∀ w, B 0 w = 0 := by
      intro w
      have h := hAddL 0 0 w
      rw [add_zero] at h
      linarith
    have hNegL : ∀ x w, B (-x) w = -B x w := by
      intro x w
      have h := hAddL x (-x) w
      rw [add_neg_cancel, hZeroL] at h
      linarith
    have hNegR : ∀ w x, B w (-x) = -B w x := by
      intro w x
      rw [hSym w (-x), hNegL, hSym x w]
    rw [hDiag (u + v), hDiag (u - v), hDiag u, hDiag v]
    have h1 : B (u + v) (u + v) = B u u + 2 * B u v + B v v := by
      rw [hAddL, hAddR, hAddR, hSym v u]; ring
    have h2 : B (u - v) (u - v) = B u u - 2 * B u v + B v v := by
      rw [sub_eq_add_neg, hAddL, hAddR, hAddR, hNegL, hNegR, hNegL, hNegR, hSym v u]; ring
    linarith

/-- Concrete non-quadratic exclusion 1: squared `ℓ¹` (Manhattan lattice) distance
    on `ℝ × ℝ` violates the parallelogram law (`RequiresExternalCatalogue`). -/
def l1Sq (p : ℝ × ℝ) : ℝ := (|p.1| + |p.2|) ^ 2

theorem l1_norm_fails_parallelogram :
    RequiresExternalCatalogue SatisfiesParallelogram l1Sq := by
  intro hP
  have h := hP (1, 0) (0, 1)
  unfold l1Sq at h
  norm_num at h

/-- Concrete non-quadratic exclusion 2: squared `ℓ∞` (max) distance on `ℝ × ℝ`
    violates the parallelogram law (`RequiresExternalCatalogue`). -/
def linfSq (p : ℝ × ℝ) : ℝ := (max |p.1| |p.2|) ^ 2

theorem linf_norm_fails_parallelogram :
    RequiresExternalCatalogue SatisfiesParallelogram linfSq := by
  intro hP
  have h := hP (1, 0) (0, 1)
  unfold linfSq at h
  norm_num at h

/-! ## Pillar 2: Pointwise 4D Minkowski Null-Cone Conformal Rigidity -/

/-- Canonical Minkowski diagonal matrix `η = diag(-1, 1, 1, 1)` on `Fin 4`. -/
def etaDiag (i j : Fin 4) : ℝ :=
  if i = j then (if i = 0 then -1 else 1) else 0

/-- Minkowski quadratic form `η(v) = -v₀² + v₁² + v₂² + v₃²`. -/
def etaQuad (v : Fin 4 → ℝ) : ℝ :=
  -(v 0 ^ 2) + v 1 ^ 2 + v 2 ^ 2 + v 3 ^ 2

/-- Quadratic form of an arbitrary `4 × 4` matrix `G : Matrix (Fin 4) (Fin 4) ℝ`. -/
def matQuad (G : Matrix (Fin 4) (Fin 4) ℝ) (v : Fin 4 → ℝ) : ℝ :=
  ∑ i : Fin 4, ∑ j : Fin 4, G i j * v i * v j

/-- Explicit expansion of `matQuad G v` for any `4 × 4` symmetric matrix `G`. -/
lemma matQuad_expand (G : Matrix (Fin 4) (Fin 4) ℝ) (hSym : ∀ i j, G i j = G j i)
    (v : Fin 4 → ℝ) :
    matQuad G v =
      G 0 0 * v 0 ^ 2 + G 1 1 * v 1 ^ 2 + G 2 2 * v 2 ^ 2 + G 3 3 * v 3 ^ 2 +
      2 * G 0 1 * v 0 * v 1 + 2 * G 0 2 * v 0 * v 2 + 2 * G 0 3 * v 0 * v 3 +
      2 * G 1 2 * v 1 * v 2 + 2 * G 1 3 * v 1 * v 3 + 2 * G 2 3 * v 2 * v 3 := by
  unfold matQuad
  simp only [Fin.sum_univ_four]
  rw [hSym 1 0, hSym 2 0, hSym 3 0, hSym 2 1, hSym 3 1, hSym 3 2]
  ring

/-- **Universal Reductio 2A (Alexandrov–Zeeman / Malament Null-Cone Rigidity):**
    For *every* symmetric `4 × 4` matrix `G`, if `G` vanishes on the Lorentzian
    null cone (`∀ v, etaQuad v = 0 → matQuad G v = 0`), then `G` is necessarily
    a constant conformal multiple of `η`: `∃ λ : ℝ, ∀ i j, G i j = λ * etaDiag i j`. -/
theorem null_cone_forces_conformal_metric
    (G : Matrix (Fin 4) (Fin 4) ℝ)
    (hSym : ∀ i j, G i j = G j i)
    (hNull : ∀ v : Fin 4 → ℝ, etaQuad v = 0 → matQuad G v = 0) :
    ∃ c : ℝ, ∀ i j : Fin 4, G i j = c * etaDiag i j := by
  -- Test null vectors `e₀ ± e_k` for `k = 1, 2, 3`
  have hp1 : matQuad G ![1, 1, 0, 0] = 0 := hNull ![1, 1, 0, 0] (by unfold etaQuad; simp)
  have hm1 : matQuad G ![1, -1, 0, 0] = 0 := hNull ![1, -1, 0, 0] (by unfold etaQuad; simp)
  have hp2 : matQuad G ![1, 0, 1, 0] = 0 := hNull ![1, 0, 1, 0] (by unfold etaQuad; simp)
  have hm2 : matQuad G ![1, 0, -1, 0] = 0 := hNull ![1, 0, -1, 0] (by unfold etaQuad; simp)
  have hp3 : matQuad G ![1, 0, 0, 1] = 0 := hNull ![1, 0, 0, 1] (by unfold etaQuad; simp)
  have hm3 : matQuad G ![1, 0, 0, -1] = 0 := hNull ![1, 0, 0, -1] (by unfold etaQuad; simp)
  -- Test Pythagorean null vectors `5 e₀ + 3 e_j + 4 e_k` for `(j, k) ∈ {(1,2), (1,3), (2,3)}`
  have h12 : matQuad G ![5, 3, 4, 0] = 0 := hNull ![5, 3, 4, 0] (by unfold etaQuad; simp; norm_num)
  have h13 : matQuad G ![5, 3, 0, 4] = 0 := hNull ![5, 3, 0, 4] (by unfold etaQuad; simp; norm_num)
  have h23 : matQuad G ![5, 0, 3, 4] = 0 := hNull ![5, 0, 3, 4] (by unfold etaQuad; simp; norm_num)
  rw [matQuad_expand G hSym] at hp1 hm1 hp2 hm2 hp3 hm3 h12 h13 h23
  simp at hp1 hm1 hp2 hm2 hp3 hm3 h12 h13 h23
  refine ⟨-G 0 0, ?_⟩
  intro i j
  fin_cases i <;> fin_cases j <;>
    simp [Fin.zero_eta, Fin.mk_one, Fin.reduceFinMk, etaDiag] <;>
    first | linarith | (rw [hSym]; linarith)

/-- **Universal Reductio 2B (Operational Volume Count + Time Orientation Force `c = 1`):**
    Once causal order forces `G = c · η`, fixing the local operational volume
    density (`det G = -c⁴ = -1`, i.e. `c⁴ = 1`) and time orientation (`c > 0`)
    uniquely forces `c = 1` (`M1Forced`). -/
def VolumeOrientedConformalScale (c : ℝ) : Prop :=
  0 < c ∧ c ^ 4 = 1

theorem volume_and_orientation_force_unit_scale :
    M1Forced VolumeOrientedConformalScale 1 where
  forced := by
    exact ⟨by norm_num, by norm_num⟩
  unique := by
    intro c ⟨hc_pos, hc4⟩
    have hfact : (c - 1) * (c + 1) * (c ^ 2 + 1) = 0 := by linarith
    have h1 : c + 1 > 0 := by linarith
    have h2 : c ^ 2 + 1 > 0 := by positivity
    have hprod_pos : (c + 1) * (c ^ 2 + 1) > 0 := mul_pos h1 h2
    have hzero : c - 1 = 0 := by
      rcases mul_eq_zero.mp hfact with h12 | h3
      · rcases mul_eq_zero.mp h12 with hcm | hcp
        · exact hcm
        · linarith
      · linarith
    linarith

/-! ## Pillar 3: Universal Operational Quotient ⇒ Hausdorff (`T2Space`) Separation -/

/-- Operational indistinguishability under a family of internal M1 readouts
    `obs : ι → X → ℝ`: two raw states are equivalent iff every internal readout
    agrees on them. -/
def m1Indistinguishable {ι X : Type*} (obs : ι → X → ℝ) (x y : X) : Prop :=
  ∀ i : ι, obs i x = obs i y

def m1Setoid {ι X : Type*} (obs : ι → X → ℝ) : Setoid X where
  r := m1Indistinguishable obs
  iseqv :=
    ⟨fun _ _ => rfl,
     fun h i => (h i).symm,
     fun h1 h2 i => (h1 i).trans (h2 i)⟩

/-- Canonical readout lifted to the M1 operational quotient `Quotient (m1Setoid obs)`. -/
def obsQuot {ι X : Type*} (obs : ι → X → ℝ) (i : ι) :
    Quotient (m1Setoid obs) → ℝ :=
  Quotient.lift (obs i) (fun _ _ h => h i)

/-- **Universal Reductio 3A (Operational Quotient Point Separation):**
    In the M1 operational quotient, any two distinct points are necessarily
    separated by at least one internal readout. -/
theorem m1_quotient_separates_points {ι X : Type*} (obs : ι → X → ℝ)
    (a b : Quotient (m1Setoid obs)) (hne : a ≠ b) :
    ∃ i : ι, obsQuot obs i a ≠ obsQuot obs i b := by
  induction a using Quotient.ind with
  | _ x =>
    induction b using Quotient.ind with
    | _ y =>
      by_contra hall
      push Not at hall
      apply hne
      exact Quotient.sound hall

/-- **Universal Reductio 3B (Separating Continuous Internal Readouts Force `T2Space`):**
    Any topological space `X` whose distinct points are separated by continuous
    internal M1 readouts `obs : ι → X → ℝ` is **necessarily Hausdorff (`T2Space`)**.
    Conversely, any non-Hausdorff space (e.g. a branching manifold with two
    unseparated origins) cannot admit separating continuous internal readouts. -/
theorem separating_continuous_obs_forces_t2 {ι X : Type*} [TopologicalSpace X]
    (obs : ι → X → ℝ)
    (hCont : ∀ i, Continuous (obs i))
    (hSep : ∀ x y : X, x ≠ y → ∃ i, obs i x ≠ obs i y) :
    T2Space X where
  t2 := by
    intro x y hne
    rcases hSep x y hne with ⟨i, hne_val⟩
    rcases t2_separation hne_val with ⟨U, V, hUo, hVo, hxU, hyV, hDisj⟩
    refine ⟨obs i ⁻¹' U, obs i ⁻¹' V, hUo.preimage (hCont i), hVo.preimage (hCont i),
      hxU, hyV, ?_⟩
    exact hDisj.preimage (obs i)

theorem non_hausdorff_violates_m1_separation {ι X : Type} [TopologicalSpace X]
    (hNotT2 : ¬ T2Space X) (obs : ι → X → ℝ) :
    RequiresExternalCatalogue
      (fun f : ι → X → ℝ => (∀ i, Continuous (f i)) ∧ ∀ x y, x ≠ y → ∃ i, f i x ≠ f i y)
      obs := by
  intro ⟨hCont, hSep⟩
  exact hNotT2 (separating_continuous_obs_forces_t2 obs hCont hSep)

/-! ## Pillar 4: Universal Finite Exchange Rate ⇒ Bi-Lipschitz Atlas & Unique Tangent -/

/-- A chart transition map `T : X → Y` between metric spaces satisfies a finite
    operational exchange rate `L > 0` if `dist (T x) (T y) ≤ L * dist x y`. -/
def HasFiniteExchangeRate {X Y : Type*} [PseudoMetricSpace X] [PseudoMetricSpace Y]
    (L : ℝ) (T : X → Y) : Prop :=
  0 < L ∧ ∀ x y : X, dist (T x) (T y) ≤ L * dist x y

/-- **Universal Reductio 4A (Finite Exchange Rate Forces Continuity):**
    Every map with a finite operational exchange rate `L > 0` is continuous. -/
theorem finite_exchange_rate_implies_continuous {X Y : Type*}
    [PseudoMetricSpace X] [PseudoMetricSpace Y]
    {L : ℝ} {T : X → Y} (hL : HasFiniteExchangeRate L T) :
    Continuous T := by
  rw [Metric.continuous_iff]
  intro x ε hε
  refine ⟨ε / L, div_pos hε hL.1, ?_⟩
  intro y hy
  have h1 : dist (T y) (T x) ≤ L * dist y x := hL.2 y x
  have h2 : L * dist y x < L * (ε / L) := mul_lt_mul_of_pos_left hy hL.1
  have h3 : L * (ε / L) = ε := mul_div_cancel₀ ε hL.1.ne'
  linarith

/-- **Bi-Lipschitz Lower Bound:** If `T` and its inverse `T_inv` both have finite
    operational exchange rates `L₁, L₂ > 0`, then `T` satisfies the two-sided
    bi-Lipschitz bound `(1 / L₂) * dist x y ≤ dist (T x) (T y) ≤ L₁ * dist x y`. -/
theorem bi_lipschitz_transition_lower_bound {X Y : Type*}
    [PseudoMetricSpace X] [PseudoMetricSpace Y]
    {L₁ L₂ : ℝ} {T : X → Y} {T_inv : Y → X}
    (h1 : HasFiniteExchangeRate L₁ T)
    (h2 : HasFiniteExchangeRate L₂ T_inv)
    (hLeftInv : ∀ x, T_inv (T x) = x) (x y : X) :
    (1 / L₂) * dist x y ≤ dist (T x) (T y) ∧ dist (T x) (T y) ≤ L₁ * dist x y := by
  constructor
  · have hback : dist (T_inv (T x)) (T_inv (T y)) ≤ L₂ * dist (T x) (T y) := h2.2 (T x) (T y)
    rw [hLeftInv x, hLeftInv y] at hback
    have hpos : 0 < L₂ := h2.1
    rw [one_div, inv_mul_le_iff₀ hpos]
    exact hback
  · exact h1.2 x y

/-- **Universal Reductio 4B (Jump Discontinuity Violates Every Finite Exchange Rate):**
    If `T` has a nonzero jump discontinuity of size `δ > 0` at `x₀`, then `T`
    cannot satisfy `HasFiniteExchangeRate L T` for *any* `L > 0`. -/
theorem discontinuous_jump_violates_m1_exchange_rate {X Y : Type}
    [PseudoMetricSpace X] [PseudoMetricSpace Y]
    (T : X → Y) (x₀ : X) (δ : ℝ) (hδ : 0 < δ)
    (hJump : ∀ ε > 0, ∃ y : X, dist y x₀ < ε ∧ δ ≤ dist (T y) (T x₀)) :
    RequiresExternalCatalogue (fun f : X → Y => ∃ L, HasFiniteExchangeRate L f) T := by
  rintro ⟨L, hLpos, hLip⟩
  rcases hJump (δ / (2 * L)) (by positivity) with ⟨y, hy_dist, hy_jump⟩
  have h1 : dist (T y) (T x₀) ≤ L * dist y x₀ := hLip y x₀
  have h2 : L * dist y x₀ < L * (δ / (2 * L)) := mul_lt_mul_of_pos_left hy_dist hLpos
  have h3 : L * (δ / (2 * L)) = δ / 2 := by field_simp [hLpos.ne']
  linarith

/-- A linear map `A : V →ₗ[ℝ] W` is a quadratic-remainder local tangent
    approximation of `T : V → W` at `x₀` if `‖T(x₀ + h) - T(x₀) - A h‖ ≤ C ‖h‖²`. -/
def IsQuadraticTangent {V W : Type*} [NormedAddCommGroup V] [NormedSpace ℝ V]
    [NormedAddCommGroup W] [NormedSpace ℝ W]
    (T : V → W) (x₀ : V) (A : V →ₗ[ℝ] W) : Prop :=
  ∃ C : ℝ, 0 ≤ C ∧ ∀ h : V, ‖T (x₀ + h) - T x₀ - A h‖ ≤ C * ‖h‖ ^ 2

/-- **Universal Reductio 4C (Quadratic Remainder Forces Unique Tangent Differential):**
    If two linear maps `A₁, A₂` both approximate `T` at `x₀` to quadratic order,
    then `A₁ = A₂` uniquely (so tangent differentials are `M1Forced` once
    existence holds). -/
theorem quadratic_remainder_forces_unique_tangent {V W : Type*}
    [NormedAddCommGroup V] [NormedSpace ℝ V]
    [NormedAddCommGroup W] [NormedSpace ℝ W]
    (T : V → W) (x₀ : V) (A₁ A₂ : V →ₗ[ℝ] W)
    (h1 : IsQuadraticTangent T x₀ A₁)
    (h2 : IsQuadraticTangent T x₀ A₂) :
    A₁ = A₂ := by
  rcases h1 with ⟨C₁, hC₁, hB₁⟩
  rcases h2 with ⟨C₂, hC₂, hB₂⟩
  ext v
  by_contra hne
  have hdiff_ne : A₁ v - A₂ v ≠ 0 := sub_ne_zero.mpr hne
  have hnorm_pos : 0 < ‖A₁ v - A₂ v‖ := norm_pos_iff.mpr hdiff_ne
  let K : ℝ := (C₁ + C₂) * ‖v‖ ^ 2 + 1
  have hK_pos : 0 < K := by positivity
  let t : ℝ := ‖A₁ v - A₂ v‖ / (2 * K)
  have ht_pos : 0 < t := by positivity
  have hb1 := hB₁ (t • v)
  have hb2 := hB₂ (t • v)
  have htri : ‖A₁ (t • v) - A₂ (t • v)‖ ≤
      ‖T (x₀ + t • v) - T x₀ - A₁ (t • v)‖ + ‖T (x₀ + t • v) - T x₀ - A₂ (t • v)‖ := by
    have heq : A₁ (t • v) - A₂ (t • v) =
        -(T (x₀ + t • v) - T x₀ - A₁ (t • v)) + (T (x₀ + t • v) - T x₀ - A₂ (t • v)) := by
      abel
    rw [heq]
    calc ‖-(T (x₀ + t • v) - T x₀ - A₁ (t • v)) + (T (x₀ + t • v) - T x₀ - A₂ (t • v))‖
        ≤ ‖-(T (x₀ + t • v) - T x₀ - A₁ (t • v))‖ + ‖T (x₀ + t • v) - T x₀ - A₂ (t • v)‖ :=
          norm_add_le _ _
      _ = ‖T (x₀ + t • v) - T x₀ - A₁ (t • v)‖ + ‖T (x₀ + t • v) - T x₀ - A₂ (t • v)‖ := by
          rw [norm_neg]
  have hlhs : ‖A₁ (t • v) - A₂ (t • v)‖ = t * ‖A₁ v - A₂ v‖ := by
    rw [map_smul, map_smul, ← smul_sub, norm_smul, Real.norm_of_nonneg ht_pos.le]
  have hrhs_norm : ‖t • v‖ ^ 2 = t ^ 2 * ‖v‖ ^ 2 := by
    rw [norm_smul, Real.norm_of_nonneg ht_pos.le, mul_pow]
  have hbound : t * ‖A₁ v - A₂ v‖ ≤ (C₁ + C₂) * (t ^ 2 * ‖v‖ ^ 2) := by
    rw [← hlhs]
    calc ‖A₁ (t • v) - A₂ (t • v)‖
        ≤ C₁ * ‖t • v‖ ^ 2 + C₂ * ‖t • v‖ ^ 2 := by linarith
      _ = (C₁ + C₂) * (t ^ 2 * ‖v‖ ^ 2) := by rw [hrhs_norm]; ring
  have hdiv : ‖A₁ v - A₂ v‖ ≤ t * ((C₁ + C₂) * ‖v‖ ^ 2) := by
    nlinarith
  have hstrict : t * ((C₁ + C₂) * ‖v‖ ^ 2) < t * K := by
    apply mul_lt_mul_of_pos_left _ ht_pos
    dsimp [K]; linarith
  have htK : t * K = ‖A₁ v - A₂ v‖ / 2 := by
    dsimp [t]
    field_simp [hK_pos.ne']
  linarith

end D0.Condensed.QuadraticMetricNullCone
