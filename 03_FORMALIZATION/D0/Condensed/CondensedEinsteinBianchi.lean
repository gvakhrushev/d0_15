import D0.Condensed.CondensedLiquidCompleteness
import D0.Condensed.CoframeCovarianceTower
import D0.GRClosure.DeSitterBlackHoleHorizons
import D0.GRClosure.CurvedLorentzianBianchi

/-!
# Track 29B. Summable perturbations and pointwise tests of two metric models

Research draft. The three calculations have distinct inputs.

* Ten real ℓᵖ sequences encode symmetric matrix perturbations. For
  `0 < p ≤ 1` the power-sum pseudometric is complete. The limits and
  fixed points identify the sequence fields only. The determinant test
  passes a given negative bound through a limit at fixed stage. A bound
  at all stages also constrains the background because the perturbations
  decay. The scaled shift is an affine recurrence with a supplied source.
* The Kottler identities evaluate given radial expressions at a pair
  of parameter values. Compactness is used separately to obtain a uniform
  gap for a continuous scalar function of those parameters.
* The spatially flat FLRW test concerns the time component of a covariant
  divergence at selected times. The bounce example repeats one test at
  time `1` for every index.

No map identifies the sequence limit or the affine fixed point with
either spacetime model. No general p-liquid extension property, condensed
Einstein equation or derivation of these models from D0 data is established.
-/

namespace D0.Condensed

open Filter Topology Matrix
open D0.GRClosure.InhomogeneousLorentzian
open D0.GRClosure.DeSitterBlackHoleHorizons
open D0.GRClosure.CurvedLorentzianBianchi

noncomputable section

/-! ## Ten real sequence records -/

/-- One record for each independent entry of a symmetric four by four matrix. -/
abbrev PLiquidSym4 (p : ℝ) : Type := Fin 10 → PLiquidSeq p

/-- Reconstruct the symmetric `4 × 4` perturbation matrix at stage `n : ℕ`. -/
def pLiquidSym4Matrix {p : ℝ} (u : PLiquidSym4 p) (n : ℕ) : Matrix (Fin 4) (Fin 4) ℝ :=
  sym4OfVec (fun c => (u c).seq n)

theorem pLiquidSym4Matrix_isSymm {p : ℝ} (u : PLiquidSym4 p) (n : ℕ) :
    (pLiquidSym4Matrix u n).IsSymm :=
  sym4OfVec_isSymm _

/-- Sum of ten power-sum distances. The stored bounds do not enter. -/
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

/-- Distinct records can have identical sequences in every component. -/
theorem pLiquidSym4Dist_not_separating {p : ℝ} (hp0 : 0 < p) :
    ∃ u v : PLiquidSym4 p, u ≠ v ∧ pLiquidSym4Dist u v = 0 := by
  obtain ⟨a, b, _, _, hne, hzero⟩ := pLiquidDist_not_separating hp0
  refine ⟨fun _ => a, fun _ => b, fun heq => hne (congrFun heq 0), ?_⟩
  simp [pLiquidSym4Dist, hzero]

/-! ## Cauchy limits and determinant bounds -/

/-- Cauchy condition in the sum of the ten pseudometrics. -/
def IsPLiquidSym4Cauchy {p : ℝ} (f : ℕ → PLiquidSym4 p) : Prop :=
  ∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ m ≥ N, ∀ k ≥ N, pLiquidSym4Dist (f m) (f k) < ε

/-- Coordinate limits give a limit record because there are only ten components. -/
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

/-- Two limits agree on all sequence fields. Their stored bounds can differ. -/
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

/-- Fix the stage `n` and take the Cauchy limit in `m`. The symmetric
background and a uniform bound `det ≤ -c²` with `c > 0` give symmetry
and a negative determinant at that stage of the limit. This conclusion
does not select a signature convention or control any derivatives. -/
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
  have hSymm : ∀ m : ℕ, (g₀ + pLiquidSym4Matrix (f m) n).IsSymm :=
    fun m => hg₀.add (pLiquidSym4Matrix_isSymm (f m) n)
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

/-- Now let the stage `n` tend to infinity for one fixed record. Each
perturbation entry tends to zero, so the determinant returns to its
background value. This uses only `p > 0`. -/
theorem pLiquidSym4_det_tendsto_background {p : ℝ} (hp0 : 0 < p)
    (g₀ : Matrix (Fin 4) (Fin 4) ℝ) (u : PLiquidSym4 p) :
    Tendsto (fun n => (g₀ + pLiquidSym4Matrix u n).det) atTop (nhds g₀.det) := by
  have hcoord (k : Fin 10) : Tendsto (u k).seq atTop (nhds 0) := by
    have h := (pLiquid_summable (u k)).tendsto_atTop_zero.rpow_const
      (p := p⁻¹) (Or.inr (by positivity))
    rw [tendsto_zero_iff_abs_tendsto_zero]
    simpa only [Real.rpow_rpow_inv (abs_nonneg _) hp0.ne',
      Real.zero_rpow (inv_ne_zero hp0.ne'), Function.comp_def] using h
  have hentry (i j : Fin 4) :
      Tendsto (fun n => (g₀ + pLiquidSym4Matrix u n) i j) atTop (nhds (g₀ i j)) := by
    change Tendsto (fun n => g₀ i j + (u (sym4Index i j)).seq n) atTop (nhds (g₀ i j))
    simpa only [add_zero] using (hcoord (sym4Index i j)).const_add (g₀ i j)
  simp only [Matrix.det_apply]
  exact tendsto_finsetSum _ fun σ _ =>
    (tendsto_finsetProd _ fun i _ => hentry (σ i) i).const_smul _

/-- A perturbation satisfying a determinant upper bound at every stage exists
exactly when the background itself satisfies it. The reverse direction uses
the zero perturbation. Neither symmetry nor the triangle inequality is needed. -/
theorem pLiquidSym4_uniform_det_iff {p : ℝ} (hp0 : 0 < p)
    (g₀ : Matrix (Fin 4) (Fin 4) ℝ) (d : ℝ) :
    (∃ u : PLiquidSym4 p, ∀ n, (g₀ + pLiquidSym4Matrix u n).det ≤ d) ↔ g₀.det ≤ d := by
  constructor
  · rintro ⟨u, hu⟩
    exact le_of_tendsto (pLiquidSym4_det_tendsto_background hp0 g₀ u) (Eventually.of_forall hu)
  · intro h
    let u : PLiquidSym4 p := fun _ => PLiquidSeq.zero p hp0
    refine ⟨u, fun n => ?_⟩
    have hzero : pLiquidSym4Matrix u n = 0 := by ext i j; rfl
    rwa [hzero, add_zero]

/-- Without a background a summable perturbation cannot maintain a
uniformly negative determinant at all stages. -/
theorem pLiquidSym4_no_uniform_negative_det {p : ℝ} (hp0 : 0 < p)
    (u : PLiquidSym4 p) {c : ℝ} (hc : 0 < c) :
    ¬ ∀ n, (pLiquidSym4Matrix u n).det ≤ -(c ^ 2) := by
  intro h
  have hdet := (pLiquidSym4_uniform_det_iff hp0 0 (-(c ^ 2))).mp
    ⟨u, fun n => by rw [zero_add]; exact h n⟩
  rw [Matrix.det_zero (show Nonempty (Fin 4) from inferInstance)] at hdet
  exact (neg_neg_of_pos (sq_pos_of_pos hc)).not_ge hdet

/-! ## Affine recurrence on the ten sequences -/

/-- Apply the scaled shift independently to each sequence. -/
def goldenTransferSym4 {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (src u : PLiquidSym4 p) : PLiquidSym4 p :=
  fun c => goldenTransferOp hp0 hp1 (src c) (u c)

/-- Exact scaling of the pseudometric. Track 28A proves the factor is below one. -/
theorem goldenTransferSym4_dist_eq {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (src u v : PLiquidSym4 p) :
    pLiquidSym4Dist (goldenTransferSym4 hp0 hp1 src u) (goldenTransferSym4 hp0 hp1 src v) =
      PLiquidSeq.goldenInvReal ^ p * pLiquidSym4Dist u v := by
  unfold pLiquidSym4Dist goldenTransferSym4
  simp_rw [goldenTransferOp_dist_eq hp0 hp1]
  rw [← Finset.mul_sum]

/-- Existence and uniqueness of the ten fixed sequences for the specified
source. The equation compares `.seq` fields only. It imposes no determinant
condition and contains no field equation. -/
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

/-! ## A continuous pair of Kottler parameters -/

/-- Two continuous real functions. Their signs and radial domains are unrestricted. -/
structure CondensedKottlerFamily (T : LightProfinite.{0}) where
  mass : C(T, ℝ)
  lam : C(T, ℝ)

/-- At one parameter value substitute the given Kottler functions into
the three radial Einstein expressions and two curvature formulas. This
requires `r ≠ 0` and `A(r) ≠ 0`. No derivative in the family parameter or
differential Bianchi identity is used in the substitution. -/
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

/-- On a nonempty compact parameter space the strict scalar inequality
has a uniform margin. This gives no common interval of static radii. -/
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

/-- The margin equivalence also holds on the empty space, where both
conditions are vacuous. -/
theorem condensed_kottler_margin_iff (T : LightProfinite.{0}) (fam : CondensedKottlerFamily T) :
    (∃ δ : ℝ, 0 < δ ∧ ∀ t : T, 9 * (fam.mass t) ^ 2 * fam.lam t ≤ 1 - δ) ↔
      ∀ t : T, 9 * (fam.mass t) ^ 2 * fam.lam t < 1 := by
  constructor
  · rintro ⟨δ, hδ, h⟩ t
    exact (h t).trans_lt (sub_lt_self _ hδ)
  · intro h
    rcases isEmpty_or_nonempty T with he | hn
    · exact ⟨1, one_pos, fun t => (he.false t).elim⟩
    · exact @condensed_kottler_uniform_nariai_margin T hn fam h

/-- At a supercritical point of positive mass the radial factor is negative
for every positive radius. Supercriticality alone excludes a uniform margin.
No separate sign assumption on `Λ` is needed. -/
theorem condensed_kottler_supercritical (T : LightProfinite.{0})
    (fam : CondensedKottlerFamily T) (t₀ : T) (hM : 0 < fam.mass t₀)
    (hsuper : 1 < 9 * (fam.mass t₀) ^ 2 * fam.lam t₀) :
    (∀ r : ℝ, 0 < r → kottlerA (fam.mass t₀) (fam.lam t₀) r < 0) ∧
    ¬ ∃ δ : ℝ, 0 < δ ∧ ∀ t : T, 9 * (fam.mass t) ^ 2 * fam.lam t ≤ 1 - δ :=
  ⟨fun r hr => kottler_negative_of_supercritical _ _ r hM hsuper hr,
    fun h => hsuper.asymm ((condensed_kottler_margin_iff T fam).mp h t₀)⟩

/-- Original specialization with an explicit positive `Λ` assumption. -/
theorem condensed_super_nariai_fiber_destroys_static_region
    (T : LightProfinite.{0}) (fam : CondensedKottlerFamily T)
    (t₀ : T) (hM : 0 < fam.mass t₀) (hlam : 0 < fam.lam t₀)
    (hsuper : 1 < 9 * (fam.mass t₀) ^ 2 * fam.lam t₀) :
    (∀ r : ℝ, 0 < r → kottlerA (fam.mass t₀) (fam.lam t₀) r < 0) ∧
    ¬ ∃ δ : ℝ, 0 < δ ∧ ∀ t : T, 9 * (fam.mass t) ^ 2 * fam.lam t ≤ 1 - δ := by
  let _ := hlam
  exact condensed_kottler_supercritical T fam t₀ hM hsuper

/-! ## The time component in a separate spatially flat FLRW model -/

/-- For a family of scale factors sampled at chosen times the trace
coefficient is detected exactly when some sampled `R'` is nonzero.
A family with constant scalar curvature cannot detect it. -/
theorem flrw_family_time_test_iff {I : Type*} (S : I → ScaleFactor) (τ : I → ℝ) (c : ℝ) :
    (∀ i, (S i).covDiv ((S i).perturbedTensor c) (τ i) 0 = 0) ↔
      c = -(1 / 2) ∨ ∀ i, deriv (S i).ricciScalar (τ i) = 0 := by
  simp only [ScaleFactor.perturbed_time_zero_iff, forall_or_left]

/-- This particular test repeats the same bounce at time `1` and component `0`.
A single index suffices. With no index the left side holds for every `c`. -/
theorem wrong_einstein_coeff_breaks_condensed_bianchi
    (T : LightProfinite.{0}) [Nonempty T] (c : ℝ) :
    (∀ _t : T, bounceFactor.covDiv (bounceFactor.perturbedTensor c) 1 0 = 0) ↔ c = -(1 / 2) := by
  constructor
  · intro h
    obtain ⟨t₀⟩ := ‹Nonempty T›
    exact (bounce_uniquely_forces_einstein_coeff c).mp (h t₀)
  · intro hc
    exact (flrw_family_time_test_iff (fun _ : T => bounceFactor) (fun _ => 1) c).mpr (Or.inl hc)

end

end D0.Condensed
