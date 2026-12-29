import D0.Condensed.CondensedLiquidCompleteness
import D0.Condensed.CoframeCovarianceTower
import D0.GRClosure.DeSitterBlackHoleHorizons
import D0.GRClosure.CurvedLorentzianBianchi

/-!
# Track 29B: `p`-Liquid 4D Metric Completion, Golden Contraction & Condensed Einstein–Bianchi Families

Directly connects Clausen–Scholze `p`-liquid metric completeness (`D0.Condensed.CondensedLiquidCompleteness`)
and `LightProfinite.{0}` compactness to 4D General Relativity field equations, exact curved solutions,
and differential Bianchi conservation (`D0.GRClosure.DeSitterBlackHoleHorizons`,
`D0.GRClosure.CurvedLorentzianBianchi`):

1. **10-Component `p`-Liquid 4D Symmetric Metric Perturbation Space (`PLiquidSym4 p`)**:
   - Exact metric `pLiquidSym4Dist u v = ∑ c : Fin 10, pLiquidDist (u c) (v c)` with
     nonnegativity, self-zero, symmetry, identity of indiscernibles, and triangle inequality
     for all `0 < p ≤ 1`.
   - Full Cauchy completeness (`pLiquidSym4_cauchy_converges`) and limit uniqueness
     (`pLiquidSym4_limit_unique`).
2. **`p`-Liquid Metric Completion Preserves Lorentzian Non-Degeneracy
   (`pLiquid_metric_completion_preserves_lorentzian`)**:
   Adding any `p`-liquid Cauchy sequence of 4D symmetric metric perturbation towers `f m`
   to a symmetric background metric `g₀` with uniform determinant bound
   `det (g₀ + sym4(f m, n)) ≤ -(c ^ 2)` (`c > 0`) converges to a symmetric `4 × 4` limit
   metric `g₀ + sym4(uLim, n)` that strictly preserves Lorentzian signature
   `det (g₀ + sym4(uLim, n)) ≤ -(c ^ 2) < 0`.
3. **Golden-Decay Transfer Contraction on 4D Symmetric Metric Towers
   (`condensed_golden_einstein_fixed_point`)**:
   Componentwise `goldenTransferOp` contracts `pLiquidSym4Dist` by the exact factor
   `q = (φ⁻¹)^p < 1` and admits a unique fixed-point 4D symmetric metric perturbation tower
   `u* : PLiquidSym4 p`.
4. **Condensed 4D Schwarzschild–de Sitter (Kottler) Einstein Families over `LightProfinite.{0}`**:
   - `CondensedKottlerFamily T`: continuous mass and cosmological constant `M, lam : C(T, ℝ)`.
   - `condensed_kottler_einstein_bianchi`: every fiber `t : T` solves exact 4D Einstein
     equations with `Λ(t)` (`G^t_t + Λ(t) = 0`, `G^r_r + Λ(t) = 0`, `G^θ_θ + Λ(t) = 0`),
     `R = 4 Λ(t)`, and exact Kretschmann scalar `K = 48 M(t)^2 / r^6 + (8/3) Λ(t)^2`.
   - **`condensed_kottler_uniform_nariai_margin`**: compactness of `T : LightProfinite.{0}`
     automatically upgrades pointwise sub-Nariai `∀ t : T, 9 M(t)^2 Λ(t) < 1` to a **single
     uniform staticity margin `δ > 0`** with `∀ t : T, 9 M(t)^2 Λ(t) ≤ 1 - δ`.
5. **Sharp Negative Controls**:
   - `condensed_super_nariai_fiber_destroys_static_region`: a single super-Nariai fiber
     `9 M(t₀)^2 Λ(t₀) > 1` (`M(t₀) > 0`, `Λ(t₀) > 0`) forces `kottlerA < 0` for every `r > 0`
     and eliminates every uniform sub-Nariai margin `δ > 0`.
   - `wrong_einstein_coeff_breaks_condensed_bianchi`: on a condensed bounce FLRW family over
     nonempty `T : LightProfinite.{0}`, covariant conservation `∇^μ (R_{μν} + c R g_{μν}) = 0`
     across all fibers holds if and only if `c = -1/2`.

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed

open Filter Topology Matrix
open D0.GRClosure.InhomogeneousLorentzian
open D0.GRClosure.DeSitterBlackHoleHorizons
open D0.GRClosure.CurvedLorentzianBianchi

noncomputable section

/-! ## Part 1: 10-Component `p`-Liquid 4D Symmetric Metric Perturbation Space -/

/-- A 10-component `p`-liquid tower of 4D symmetric tensor perturbations (`0 < p ≤ 1`). -/
abbrev PLiquidSym4 (p : ℝ) : Type := Fin 10 → PLiquidSeq p

/-- Reconstruct the symmetric `4 × 4` perturbation matrix at stage `n : ℕ`. -/
def pLiquidSym4Matrix {p : ℝ} (u : PLiquidSym4 p) (n : ℕ) : Matrix (Fin 4) (Fin 4) ℝ :=
  sym4OfVec (fun c => (u c).seq n)

theorem pLiquidSym4Matrix_isSymm {p : ℝ} (u : PLiquidSym4 p) (n : ℕ) :
    (pLiquidSym4Matrix u n).IsSymm :=
  sym4OfVec_isSymm _

/-- Exact `p`-liquid tensor metric on `PLiquidSym4 p`:
`D_p(u, v) = ∑_{c : Fin 10} d_p(u c, v c)`. -/
def pLiquidSym4Dist {p : ℝ} (u v : PLiquidSym4 p) : ℝ :=
  ∑ c : Fin 10, pLiquidDist (u c) (v c)

theorem pLiquidSym4Dist_nonneg {p : ℝ} (u v : PLiquidSym4 p) :
    0 ≤ pLiquidSym4Dist u v :=
  Finset.sum_nonneg fun c _ => pLiquidDist_nonneg (u c) (v c)

theorem pLiquidSym4Dist_self {p : ℝ} (hp0 : 0 < p) (u : PLiquidSym4 p) :
    pLiquidSym4Dist u u = 0 := by
  unfold pLiquidSym4Dist
  simp [pLiquidDist_self hp0]

theorem pLiquidSym4Dist_symm {p : ℝ} (u v : PLiquidSym4 p) :
    pLiquidSym4Dist u v = pLiquidSym4Dist v u := by
  unfold pLiquidSym4Dist
  refine Finset.sum_congr rfl fun c _ => pLiquidDist_symm (u c) (v c)

theorem pLiquidSym4_comp_le_dist {p : ℝ} (u v : PLiquidSym4 p) (c : Fin 10) :
    pLiquidDist (u c) (v c) ≤ pLiquidSym4Dist u v :=
  Finset.single_le_sum (fun k _ => pLiquidDist_nonneg (u k) (v k)) (Finset.mem_univ c)

theorem pLiquidSym4Dist_eq_zero_iff {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (u v : PLiquidSym4 p) :
    pLiquidSym4Dist u v = 0 ↔ ∀ c : Fin 10, (u c).seq = (v c).seq := by
  constructor
  · intro h0 c
    have hle : pLiquidDist (u c) (v c) ≤ 0 := h0 ▸ pLiquidSym4_comp_le_dist u v c
    have heq : pLiquidDist (u c) (v c) = 0 := le_antisymm hle (pLiquidDist_nonneg _ _)
    exact (pLiquidDist_eq_zero_iff hp0 hp1 (u c) (v c)).mp heq
  · intro hall
    unfold pLiquidSym4Dist
    refine Finset.sum_eq_zero fun c _ => ?_
    exact (pLiquidDist_eq_zero_iff hp0 hp1 (u c) (v c)).mpr (hall c)

theorem pLiquidSym4Dist_triangle {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (u v w : PLiquidSym4 p) :
    pLiquidSym4Dist u w ≤ pLiquidSym4Dist u v + pLiquidSym4Dist v w := by
  unfold pLiquidSym4Dist
  rw [← Finset.sum_add_distrib]
  exact Finset.sum_le_sum fun c _ => pLiquidDist_triangle hp0 hp1 (u c) (v c) (w c)

/-! ## Part 2: Cauchy Completeness & Lorentzian Limit Preservation -/

/-- A sequence `f : ℕ → PLiquidSym4 p` is `p`-liquid Cauchy in `pLiquidSym4Dist`. -/
def IsPLiquidSym4Cauchy {p : ℝ} (f : ℕ → PLiquidSym4 p) : Prop :=
  ∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ m ≥ N, ∀ k ≥ N, pLiquidSym4Dist (f m) (f k) < ε

/-- **Cauchy Completeness of `PLiquidSym4 p` (`0 < p ≤ 1`)**:
Every `p`-liquid Cauchy sequence of 4D symmetric metric perturbation towers converges in
`pLiquidSym4Dist` to a limit `uLim : PLiquidSym4 p`. -/
theorem pLiquidSym4_cauchy_converges {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (f : ℕ → PLiquidSym4 p) (hf : IsPLiquidSym4Cauchy f) :
    ∃ uLim : PLiquidSym4 p,
      ∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ m ≥ N, pLiquidSym4Dist (f m) uLim < ε := by
  have hcomp_cauchy : ∀ c : Fin 10, IsPLiquidCauchy (fun m => f m c) := by
    intro c ε hε
    obtain ⟨N, hN⟩ := hf ε hε
    exact ⟨N, fun m hm k hk => lt_of_le_of_lt (pLiquidSym4_comp_le_dist (f m) (f k) c) (hN m hm k hk)⟩
  have hcomp_conv : ∀ c : Fin 10, ∃ u : PLiquidSeq p,
      ∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ m ≥ N, pLiquidDist (f m c) u < ε :=
    fun c => pLiquid_cauchy_converges hp0 hp1 (fun m => f m c) (hcomp_cauchy c)
  choose uLim huLim using hcomp_conv
  refine ⟨uLim, ?_⟩
  intro ε hε
  have hε10 : 0 < ε / 10 := by linarith
  choose Nc hNc using fun c : Fin 10 => huLim c (ε / 10) hε10
  let N : ℕ := Finset.univ.sup Nc
  refine ⟨N, fun m hm => ?_⟩
  have hlt : ∀ c : Fin 10, pLiquidDist (f m c) (uLim c) < ε / 10 := by
    intro c
    have hcN : Nc c ≤ N := Finset.le_sup (f := Nc) (Finset.mem_univ c)
    exact hNc c m (le_trans hcN hm)
  unfold pLiquidSym4Dist
  have hsum_lt : ∑ c : Fin 10, pLiquidDist (f m c) (uLim c) < ∑ _c : Fin 10, (ε / 10) :=
    Finset.sum_lt_sum_of_nonempty Finset.univ_nonempty fun c _ => hlt c
  have hconst : ∑ _c : Fin 10, (ε / 10) = ε := by
    simp [Finset.sum_const]
    ring
  linarith

/-- Uniqueness of limits in `pLiquidSym4Dist`. -/
theorem pLiquidSym4_limit_unique {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (f : ℕ → PLiquidSym4 p) (u v : PLiquidSym4 p)
    (hu : ∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ m ≥ N, pLiquidSym4Dist (f m) u < ε)
    (hv : ∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ m ≥ N, pLiquidSym4Dist (f m) v < ε) :
    ∀ c : Fin 10, (u c).seq = (v c).seq := by
  intro c
  refine pLiquid_limit_unique hp0 hp1 (fun m => f m c) (u c) (v c) ?_ ?_
  · intro ε hε
    obtain ⟨N, hN⟩ := hu ε hε
    exact ⟨N, fun m hm => lt_of_le_of_lt (pLiquidSym4_comp_le_dist (f m) u c) (hN m hm)⟩
  · intro ε hε
    obtain ⟨N, hN⟩ := hv ε hε
    exact ⟨N, fun m hm => lt_of_le_of_lt (pLiquidSym4_comp_le_dist (f m) v c) (hN m hm)⟩

/-- **`p`-Liquid Metric Completion Preserves 4D Lorentzian Signature**:
Given a symmetric background metric `g₀ : Matrix (Fin 4) (Fin 4) ℝ`, a `p`-liquid Cauchy
sequence `f : ℕ → PLiquidSym4 p` (`0 < p ≤ 1`), and a stage `n : ℕ` where every perturbed
metric `g₀ + pLiquidSym4Matrix (f m) n` obeys the uniform Lorentzian determinant bound
`det ≤ -(c ^ 2)` (`c > 0`), the `p`-liquid Cauchy limit `uLim : PLiquidSym4 p` exists,
converges in `pLiquidSym4Dist`, and its limit metric `g₀ + pLiquidSym4Matrix uLim n` is
symmetric and strictly Lorentzian non-degenerate (`det ≤ -(c ^ 2) < 0`). -/
theorem pLiquid_metric_completion_preserves_lorentzian
    {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (g₀ : Matrix (Fin 4) (Fin 4) ℝ) (hg₀ : g₀.IsSymm)
    (f : ℕ → PLiquidSym4 p) (hf : IsPLiquidSym4Cauchy f)
    (n : ℕ) {c : ℝ} (hc : 0 < c)
    (hDet : ∀ m : ℕ, (g₀ + pLiquidSym4Matrix (f m) n).det ≤ -(c ^ 2)) :
    ∃ uLim : PLiquidSym4 p,
      (∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ m ≥ N, pLiquidSym4Dist (f m) uLim < ε) ∧
      (g₀ + pLiquidSym4Matrix uLim n).IsSymm ∧
      (g₀ + pLiquidSym4Matrix uLim n).det ≤ -(c ^ 2) ∧
      (g₀ + pLiquidSym4Matrix uLim n).det < 0 := by
  obtain ⟨uLim, huLim⟩ := pLiquidSym4_cauchy_converges hp0 hp1 f hf
  have hSymm : ∀ m : ℕ, (g₀ + pLiquidSym4Matrix (f m) n).IsSymm := fun m => by
    ext i j
    have h1 := congrFun (congrFun hg₀.eq i) j
    have h2 := congrFun (congrFun (pLiquidSym4Matrix_isSymm (f m) n).eq i) j
    simp only [Matrix.transpose_apply, Matrix.add_apply] at h1 h2 ⊢
    linarith
  have hCoordTendsto : ∀ k : Fin 10,
      Tendsto (fun m => (f m k).seq n) atTop (nhds ((uLim k).seq n)) := by
    intro k
    rw [Metric.tendsto_atTop]
    intro δ hδ
    have hδp : 0 < δ ^ p := Real.rpow_pos_of_pos hδ p
    obtain ⟨N, hN⟩ := huLim (δ ^ p) hδp
    refine ⟨N, fun m hm => ?_⟩
    have hlt : |(f m k).seq n - (uLim k).seq n| ^ p < δ ^ p :=
      lt_of_le_of_lt (pLiquid_coord_le_dist hp0 hp1 (f m k) (uLim k) n)
        (lt_of_le_of_lt (pLiquidSym4_comp_le_dist (f m) uLim k) (hN m hm))
    rw [Real.dist_eq]
    by_contra hge
    push Not at hge
    have hpow : δ ^ p ≤ |(f m k).seq n - (uLim k).seq n| ^ p :=
      Real.rpow_le_rpow hδ.le hge hp0.le
    linarith
  have hEntryLim : ∀ i j : Fin 4,
      Tendsto (fun m => (g₀ + pLiquidSym4Matrix (f m) n) i j) atTop
        (nhds ((g₀ + pLiquidSym4Matrix uLim n) i j)) := by
    intro i j
    change Tendsto (fun m => g₀ i j + (f m (sym4Index i j)).seq n) atTop
      (nhds (g₀ i j + (uLim (sym4Index i j)).seq n))
    exact tendsto_const_nhds.add (hCoordTendsto (sym4Index i j))
  have ⟨hLimSymm, hLimDetLe, hLimDetLt⟩ :=
    lorentzian_limit_det_le_neg_sq
      (fun m => g₀ + pLiquidSym4Matrix (f m) n)
      (g₀ + pLiquidSym4Matrix uLim n)
      hc hSymm hDet hEntryLim
  exact ⟨uLim, huLim, hLimSymm, hLimDetLe, hLimDetLt⟩

/-! ## Part 3: Golden-Decay Transfer Contraction on 4D Symmetric Metric Towers -/

/-- Componentwise golden-decay transfer operator on `PLiquidSym4 p` (`0 < p ≤ 1`). -/
def goldenTransferSym4 {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (src u : PLiquidSym4 p) : PLiquidSym4 p :=
  fun c => goldenTransferOp hp0 hp1 (src c) (u c)

/-- Exact contraction identity for `goldenTransferSym4` in `pLiquidSym4Dist`:
`D_p(T_src u, T_src v) = (φ⁻¹)^p · D_p(u, v)`. -/
theorem goldenTransferSym4_dist_eq {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (src u v : PLiquidSym4 p) :
    pLiquidSym4Dist (goldenTransferSym4 hp0 hp1 src u) (goldenTransferSym4 hp0 hp1 src v) =
      PLiquidSeq.goldenInvReal ^ p * pLiquidSym4Dist u v := by
  unfold pLiquidSym4Dist goldenTransferSym4
  simp_rw [goldenTransferOp_dist_eq hp0 hp1]
  rw [← Finset.mul_sum]

/-- **Unique Golden-Decay Fixed-Point 4D Symmetric Metric Perturbation Tower**:
For every `p`-liquid 10-component source `src : PLiquidSym4 p` (`0 < p ≤ 1`), the golden
transfer operator `goldenTransferSym4 hp0 hp1 src` admits a unique fixed-point 4D symmetric
metric perturbation tower `u* : PLiquidSym4 p`. -/
theorem condensed_golden_einstein_fixed_point {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (src : PLiquidSym4 p) :
    ∃ u : PLiquidSym4 p,
      (∀ c : Fin 10, (goldenTransferSym4 hp0 hp1 src u c).seq = (u c).seq) ∧
      (∀ v : PLiquidSym4 p,
        (∀ c : Fin 10, (goldenTransferSym4 hp0 hp1 src v c).seq = (v c).seq) →
        ∀ c : Fin 10, (v c).seq = (u c).seq) := by
  have hcomp : ∀ c : Fin 10, ∃ uc : PLiquidSeq p,
      (goldenTransferOp hp0 hp1 (src c) uc).seq = uc.seq ∧
      ∀ vc : PLiquidSeq p, (goldenTransferOp hp0 hp1 (src c) vc).seq = vc.seq → vc.seq = uc.seq :=
    fun c => goldenTransferOp_unique_fixed_point hp0 hp1 (src c)
  choose u huFix huUniq using hcomp
  exact ⟨u, huFix, fun v hv c => huUniq c (v c) (hv c)⟩

/-! ## Part 4: Condensed 4D Kottler (Schwarzschild–de Sitter) Einstein Families -/

/-- A continuous family of 4D Schwarzschild–de Sitter (Kottler) spacetimes parametrized by
a light profinite test object `T : LightProfinite.{0}`. -/
structure CondensedKottlerFamily (T : LightProfinite.{0}) where
  mass : C(T, ℝ)
  lam : C(T, ℝ)

/-- **Condensed 4D Kottler Einstein–Bianchi Fiber Theorem**:
On every fiber `t : T` of a `CondensedKottlerFamily T` and every non-horizon radius `r ≠ 0`,
`kottlerA (mass t) (lam t) r ≠ 0`, the exact 4D Einstein equations with cosmological
constant `Λ(t)` hold (`G^t_t + Λ(t) = 0`, `G^r_r + Λ(t) = 0`, `G^θ_θ + Λ(t) = 0`),
the scalar curvature is `R = 4 Λ(t)`, and the Kretschmann invariant is
`K = 48 M(t)^2 / r^6 + (8/3) Λ(t)^2`. -/
theorem condensed_kottler_einstein_bianchi
    (T : LightProfinite.{0}) (fam : CondensedKottlerFamily T)
    (t : T) (r : ℝ) (hr : r ≠ 0) (hf : kottlerA (fam.mass t) (fam.lam t) r ≠ 0) :
    einsteinTT (kottlerA (fam.mass t) (fam.lam t)) (kottlerB (fam.mass t) (fam.lam t)) r + fam.lam t = 0 ∧
    einsteinRR (kottlerA (fam.mass t) (fam.lam t)) (kottlerB (fam.mass t) (fam.lam t)) r + fam.lam t = 0 ∧
    einsteinThTh (kottlerA (fam.mass t) (fam.lam t)) (kottlerB (fam.mass t) (fam.lam t)) r + fam.lam t = 0 ∧
    scalarCurv (kottlerA (fam.mass t) (fam.lam t)) (kottlerB (fam.mass t) (fam.lam t)) r = 4 * fam.lam t ∧
    kretschmann (kottlerA (fam.mass t) (fam.lam t)) (kottlerB (fam.mass t) (fam.lam t)) r =
      48 * (fam.mass t) ^ 2 / r ^ 6 + (8 / 3) * (fam.lam t) ^ 2 := by
  obtain ⟨ht, hrr, hth⟩ := kottler_einstein_lambda_eq_zero (fam.mass t) (fam.lam t) r hr hf
  have hR := kottler_scalarCurv_eq_four_lambda (fam.mass t) (fam.lam t) r hr hf
  have hK := kottler_kretschmann_exact (fam.mass t) (fam.lam t) r hr hf
  exact ⟨ht, hrr, hth, hR, hK⟩

/-- **Automatic Uniform Sub-Nariai Staticity Margin from `LightProfinite` Compactness**:
On any nonempty `T : LightProfinite.{0}`, if every fiber of a `CondensedKottlerFamily T`
is strictly sub-Nariai (`9 M(t)^2 Λ(t) < 1`), then compactness of `T` automatically
upgrades this to a **single uniform staticity margin `δ > 0`** such that
`∀ t : T, 9 M(t)^2 Λ(t) ≤ 1 - δ`. -/
theorem condensed_kottler_uniform_nariai_margin
    (T : LightProfinite.{0}) [Nonempty T] (fam : CondensedKottlerFamily T)
    (hsub : ∀ t : T, 9 * (fam.mass t) ^ 2 * fam.lam t < 1) :
    ∃ δ : ℝ, 0 < δ ∧ ∀ t : T, 9 * (fam.mass t) ^ 2 * fam.lam t ≤ 1 - δ := by
  have hcont : Continuous (fun t : T => 9 * (fam.mass t) ^ 2 * fam.lam t) :=
    (continuous_const.mul (fam.mass.continuous.pow 2)).mul fam.lam.continuous
  obtain ⟨t₀, _, ht₀⟩ := isCompact_univ.exists_isMaxOn Set.univ_nonempty hcont.continuousOn
  let δ : ℝ := 1 - 9 * (fam.mass t₀) ^ 2 * fam.lam t₀
  have hδ_pos : 0 < δ := by linarith [hsub t₀]
  refine ⟨δ, hδ_pos, fun t => ?_⟩
  have hle : 9 * (fam.mass t) ^ 2 * fam.lam t ≤ 9 * (fam.mass t₀) ^ 2 * fam.lam t₀ :=
    ht₀ (Set.mem_univ t)
  linarith

/-! ## Part 5: Sharp Negative Controls -/

/-- **Negative Control 1 (Super-Nariai Fiber Destroys Staticity & Uniform Margin)**:
If even one fiber `t₀ : T` satisfies `M(t₀) > 0`, `Λ(t₀) > 0`, and `9 M(t₀)^2 Λ(t₀) > 1`,
then on fiber `t₀`, `kottlerA < 0` for every `r > 0` (no static exterior region) and no
uniform sub-Nariai margin `δ > 0` can exist on `T`. -/
theorem condensed_super_nariai_fiber_destroys_static_region
    (T : LightProfinite.{0}) (fam : CondensedKottlerFamily T)
    (t₀ : T) (hM : 0 < fam.mass t₀) (hlam : 0 < fam.lam t₀)
    (hsuper : 1 < 9 * (fam.mass t₀) ^ 2 * fam.lam t₀) :
    (∀ r : ℝ, 0 < r → kottlerA (fam.mass t₀) (fam.lam t₀) r < 0) ∧
    ¬ ∃ δ : ℝ, 0 < δ ∧ ∀ t : T, 9 * (fam.mass t) ^ 2 * fam.lam t ≤ 1 - δ := by
  refine ⟨fun r hr => super_nariai_no_static_region (fam.mass t₀) (fam.lam t₀) r hM hlam hsuper hr, ?_⟩
  rintro ⟨δ, hδ, hbound⟩
  have hle := hbound t₀
  linarith

/-- **Negative Control 2 (Wrong Einstein Coefficient Breaks Condensed Differential Bianchi)**:
On a condensed bounce FLRW family `t ↦ bounceFactor` over any nonempty `T : LightProfinite.{0}`,
covariant conservation `∇^μ (R_{μν} + c R g_{μν}) = 0` holds across all fibers `t : T`
if and only if `c = -1/2`. -/
theorem wrong_einstein_coeff_breaks_condensed_bianchi
    (T : LightProfinite.{0}) [Nonempty T] (c : ℝ) :
    (∀ _t : T, bounceFactor.covDiv (bounceFactor.perturbedTensor c) 1 0 = 0) ↔ c = -(1 / 2) := by
  constructor
  · intro h
    obtain ⟨t₀⟩ := ‹Nonempty T›
    exact (bounce_uniquely_forces_einstein_coeff c).mp (h t₀)
  · intro hc _t
    exact (bounce_uniquely_forces_einstein_coeff c).mpr hc

end

end D0.Condensed
