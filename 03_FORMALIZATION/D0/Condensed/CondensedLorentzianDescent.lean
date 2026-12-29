import Mathlib.Topology.Instances.Matrix
import D0.Condensed.LightVerificationSheaf
import D0.Condensed.CoframeCovarianceTower
import D0.GRClosure.CompactCoframeInfSup
import D0.GRClosure.NonlinearCurved4DGR

/-!
# Track 29A: Condensed Lorentzian Descent & Uniform Compact Inf-Sup Bridge to 4D GR

Directly bridges D0's genuine `Mathlib.Condensed.Light` apparatus (`LightProfinite.{0}`,
`EffectiveEpi`, `coframeMetric`) to the 4D General Relativity closure spine
(`D0.GRClosure.CompactCoframeInfSup`, `D0.GRClosure.NonlinearCurved4DGR`):

1. **Condensed Lorentzian Coframe Bundles (`CondensedLorentzianCoframe T`)**:
   A continuous invertible 4D coframe family `e : C(T, Matrix (Fin 4) (Fin 4) ℝ)` over any
   profinite test object `T : LightProfinite.{0}` with `∀ t : T, (e t).det ≠ 0`.
2. **Automatic Uniform Lorentzian Floor from Profinite Compactness
   (`condensed_coframe_uniform_det_lower_bound`)**:
   On any nonempty `T : LightProfinite.{0}`, compactness of `T` automatically upgrades
   pointwise non-degeneracy `(e t).det ≠ 0` to a **single uniform strictly positive floor
   `c > 0`** such that `∀ t : T, c ≤ |(e t).det|` and
   `∀ t : T, (coframeMetric (e t)).det ≤ -(c ^ 2) < 0` — eliminating hand-assumed uniform
   determinant floors.
3. **Effective-Epimorphism Lorentzian Metric Descent
   (`condensed_lorentzian_effectiveEpi_descent`)**:
   For any `[EffectiveEpi π]` cover `π : S ⟶ T` in `LightProfinite.{0}` and a
   `CondensedLorentzianCoframe S` whose induced metric `coframeMetric (eS s)` is invariant
   on fibers (local `O(1,3)` gauge invariance), there exists a **unique continuous** global
   symmetric 4D Lorentzian metric `gT : C(T, Matrix (Fin 4) (Fin 4) ℝ)` on `T` satisfying
   `gT (π s) = coframeMetric (eS s)` everywhere, with `(gT t).IsSymm` and `(gT t).det < 0`
   (continuity proved constructively via `IsClosedMap.isQuotientMap` on compact Hausdorff
   `LightProfinite` spaces).
4. **Condensed Uniform Inf-Sup Stability (`condensed_gr_uniform_infsup`) &
   Unified Condensed-to-GR Closure (`condensed_lorentzian_core_family_closure`)**:
   Applies `D0.GRClosure.compact_coframe_uniform_rightInverse` directly over `T : LightProfinite.{0}`,
   composing with `small_of_uniform_lift_bound`, `kantorovich_contraction_limit`, and
   `raw216_closure_of_r_ge_4`.
5. **Sharp Negative Controls**:
   - `non_surjective_cover_fails_metric_descent`: dropping surjectivity of `π : S → T` breaks
     uniqueness of Lorentzian metric descent.
   - `singular_fiber_breaks_uniform_lorentzian_floor`: a single singular fiber `det (e t₀) = 0`
     destroys every uniform Lorentzian floor `c > 0`.

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed

open CategoryTheory Filter Topology Matrix D0.GRClosure

noncomputable section

/-! ## Part 1: Continuity of `Matrix.det` and `coframeMetric` -/

/-- The determinant of a `4 × 4` real matrix is continuous. -/
theorem continuous_matrix4_det :
    Continuous (fun A : Matrix (Fin 4) (Fin 4) ℝ => A.det) := by
  have h : (fun A : Matrix (Fin 4) (Fin 4) ℝ => A.det) =
      fun A => ∑ σ : Equiv.Perm (Fin 4), Equiv.Perm.sign σ • ∏ i : Fin 4, A (σ i) i := by
    funext A
    exact Matrix.det_apply A
  rw [h]
  refine continuous_finsetSum _ fun σ _ => ?_
  refine Continuous.const_smul ?_ (Equiv.Perm.sign σ)
  refine continuous_finsetProd _ fun i _ => ?_
  exact (continuous_apply i).comp (continuous_apply (σ i))

/-- The coframe pullback `e ↦ eᵀ * η₄ * e` is continuous on `Matrix (Fin 4) (Fin 4) ℝ`. -/
theorem continuous_coframeMetric :
    Continuous (fun e : Matrix (Fin 4) (Fin 4) ℝ => coframeMetric e) := by
  unfold coframeMetric
  have hT : Continuous (fun e : Matrix (Fin 4) (Fin 4) ℝ => eᵀ) := by
    refine continuous_pi fun i => continuous_pi fun j => ?_
    exact (continuous_apply i).comp (continuous_apply j)
  exact (hT.matrix_mul continuous_const).matrix_mul continuous_id

/-! ## Part 2: Condensed Lorentzian Coframe & Automatic Uniform Determinant Floor -/

/-- A continuous invertible 4D Lorentzian coframe family over a light profinite test object
`T : LightProfinite.{0}`. -/
structure CondensedLorentzianCoframe (T : LightProfinite.{0}) where
  e : C(T, Matrix (Fin 4) (Fin 4) ℝ)
  nondeg : ∀ t : T, (e t).det ≠ 0

/-- **Automatic Uniform Lorentzian Non-Degeneracy from Profinite Compactness**:
On any nonempty `T : LightProfinite.{0}`, compactness of `T` upgrades pointwise
invertibility `∀ t : T, (e t).det ≠ 0` to a **single uniform floor `c > 0`** such that
every fiber obeys `c ≤ |(e t).det|` and `(coframeMetric (e t)).det ≤ -(c ^ 2) < 0`. -/
theorem condensed_coframe_uniform_det_lower_bound
    (T : LightProfinite.{0}) [Nonempty T] (cf : CondensedLorentzianCoframe T) :
    ∃ c : ℝ, 0 < c ∧
      (∀ t : T, c ≤ |(cf.e t).det|) ∧
      (∀ t : T, (coframeMetric (cf.e t)).det ≤ -(c ^ 2) ∧ (coframeMetric (cf.e t)).det < 0) := by
  have hcont : Continuous (fun t : T => |(cf.e t).det|) :=
    continuous_abs.comp (continuous_matrix4_det.comp cf.e.continuous)
  obtain ⟨t₀, _, ht₀⟩ := isCompact_univ.exists_isMinOn Set.univ_nonempty hcont.continuousOn
  let c : ℝ := |(cf.e t₀).det|
  have hc_pos : 0 < c := abs_pos.mpr (cf.nondeg t₀)
  have hle : ∀ t : T, c ≤ |(cf.e t).det| := fun t => ht₀ (Set.mem_univ t)
  refine ⟨c, hc_pos, hle, fun t => coframeMetric_det_le_neg_sq (cf.e t) hc_pos (hle t)⟩

/-! ## Part 3: Effective-Epimorphism Continuous Lorentzian Metric Descent -/

/-- **Condensed `EffectiveEpi` Continuous Lorentzian Metric Descent**:
Let `π : S ⟶ T` be an effective epimorphism in `LightProfinite.{0}` (equivalently, a
continuous surjection of sequential profinite spaces) and `cf : CondensedLorentzianCoframe S`
a continuous invertible 4D coframe on `S` whose induced Lorentzian metric `coframeMetric (cf.e s)`
is invariant on fibers (`π s₁ = π s₂ → coframeMetric (cf.e s₁) = coframeMetric (cf.e s₂)`,
i.e., local `O(1,3)` gauge invariance). Then there exists a **unique continuous** global
metric `gT : C(T, Matrix (Fin 4) (Fin 4) ℝ)` on `T` such that:
1. `∀ s : S, gT (π s) = coframeMetric (cf.e s)` (exact descent),
2. `∀ t : T, (gT t).IsSymm` (global symmetry),
3. `∀ t : T, (gT t).det < 0` (global strict Lorentzian non-degeneracy). -/
theorem condensed_lorentzian_effectiveEpi_descent
    {S T : LightProfinite.{0}} (π : S ⟶ T) [EffectiveEpi π]
    (cf : CondensedLorentzianCoframe S)
    (hinv : ∀ s₁ s₂ : S, π s₁ = π s₂ →
      coframeMetric (cf.e s₁) = coframeMetric (cf.e s₂)) :
    ∃! gT : C(T, Matrix (Fin 4) (Fin 4) ℝ),
      (∀ s : S, gT (π s) = coframeMetric (cf.e s)) ∧
      (∀ t : T, (gT t).IsSymm ∧ (gT t).det < 0) := by
  have hsurj : Function.Surjective π :=
    (LightProfinite.effectiveEpi_iff_surjective π).mp inferInstance
  obtain ⟨gFun, hgEq, hgUniq⟩ :=
    two_verifier_equalizer_descent π hsurj (fun s => coframeMetric (cf.e s)) hinv
  have hπ_cont : Continuous (π : S → T) := π.hom.hom.continuous
  have hπ_closed : IsClosedMap (π : S → T) := hπ_cont.isClosedMap
  have hπ_quot : Topology.IsQuotientMap (π : S → T) :=
    hπ_closed.isQuotientMap hπ_cont hsurj
  have hg_cont : Continuous gFun := by
    rw [hπ_quot.continuous_iff]
    have hcomp : gFun ∘ (π : S → T) = fun s => coframeMetric (cf.e s) := funext hgEq
    rw [hcomp]
    exact continuous_coframeMetric.comp cf.e.continuous
  let gT : C(T, Matrix (Fin 4) (Fin 4) ℝ) := ⟨gFun, hg_cont⟩
  have hgProps : ∀ t : T, (gT t).IsSymm ∧ (gT t).det < 0 := by
    intro t
    obtain ⟨s, rfl⟩ := hsurj t
    change (gFun (π s)).IsSymm ∧ (gFun (π s)).det < 0
    rw [hgEq s]
    exact ⟨coframeMetric_isSymm (cf.e s), coframeMetric_det_neg (cf.e s) (cf.nondeg s)⟩
  refine ⟨gT, ⟨hgEq, hgProps⟩, ?_⟩
  intro gT' ⟨hgT'Eq, _⟩
  ext t i j
  have hfun : (gT' : T → Matrix (Fin 4) (Fin 4) ℝ) = gFun := hgUniq gT' hgT'Eq
  exact congrFun (congrFun (congrFun hfun t) i) j

/-! ## Part 4: Condensed Uniform Inf-Sup & Unified Condensed-to-GR Closure -/

/-- **Condensed Uniform Inf-Sup Theorem on `LightProfinite.{0}`**:
Every continuous family of GR linearized operators `P : C(T, V →L[ℝ] W)` over a light
profinite test space `T : LightProfinite.{0}` with Banach target `W` and pointwise bounded
right inverses automatically admits a **single uniform inf-sup bound `M ≥ 0`** and right
inverses `R : T → (W →L[ℝ] V)` across all of `T`. -/
theorem condensed_gr_uniform_infsup
    {V W : Type*} [NormedAddCommGroup V] [NormedSpace ℝ V]
    [NormedAddCommGroup W] [NormedSpace ℝ W] [CompleteSpace W]
    (T : LightProfinite.{0})
    (P : C(T, V →L[ℝ] W))
    (hpointwise : ∀ t : T, ∃ R₀ : W →L[ℝ] V, (P t).comp R₀ = 1) :
    ∃ (M : ℝ) (R : T → (W →L[ℝ] V)),
      0 ≤ M ∧
      (∀ t : T, (P t).comp (R t) = 1) ∧
      (∀ t : T, Function.RightInverse (R t) (P t)) ∧
      (∀ t : T, ‖R t‖ ≤ M) :=
  compact_coframe_uniform_rightInverse P P.continuous hpointwise

/-- **Unified Condensed-to-GR Core Family Closure Theorem**:
Over any nonempty `T : LightProfinite.{0}`, given:
- a `CondensedLorentzianCoframe T`,
- a continuous linearized operator family `P : C(T, V →L[ℝ] W)` with pointwise right inverses,
- a `CoreFamily` whose stage lifts are controlled by the condensed right inverses `R t`,
- vanishing discretization defect `‖normalized_n - pull_n‖ → 0`,
- Newton–Kantorovich Lipschitz/residual data `L, η ≥ 0` with `M_kant * L * η < 1/2`,
- RAW-216 stencil half-width `r ≥ 4` and mesh `h n > 0`, `h n → 0`,
simultaneously yields:
1. A uniform Lorentzian determinant floor `c > 0` with `∀ t : T, det (g(e t)) ≤ -c² < 0`,
2. A uniform inf-sup bound `M ≥ 0` for `P` on `T`,
3. `F.small` work-residual closure on the tape `τ`,
4. Newton–Kantorovich geometric convergence `η * (2 * M_kant * L * η)^k → 0`,
5. Superconvergent RAW-216 mesh closure `(h n)^(2r) / (h n)^6 → 0`. -/
theorem condensed_lorentzian_core_family_closure
    {V W : Type*} [NormedAddCommGroup V] [NormedSpace ℝ V]
    [NormedAddCommGroup W] [NormedSpace ℝ W] [CompleteSpace W]
    {EqIdx ProbeIdx : Type}
    (T : LightProfinite.{0}) [Nonempty T]
    (cf : CondensedLorentzianCoframe T)
    (P : C(T, V →L[ℝ] W))
    (hpointwise : ∀ t : T, ∃ R₀ : W →L[ℝ] V, (P t).comp R₀ = 1)
    (F : CoreFamily EqIdx ProbeIdx) (τ : F.Tape)
    (hmatch : ∀ (M : ℝ) (R : T → (W →L[ℝ] V)),
      (∀ t : T, ‖R t‖ ≤ M) → ∀ n : ℕ, ∃ t : T, ‖(F.stage τ n).lift‖ ≤ ‖R t‖)
    (hres : Tendsto (fun n => ‖(F.stage τ n).normalized - (F.stage τ n).pull‖) atTop (𝓝 0))
    (M_kant L η : ℝ) (hMk : 0 ≤ M_kant) (hL : 0 ≤ L) (hη : 0 ≤ η)
    (hAlpha : M_kant * L * η < 1 / 2)
    (r : ℕ) (hr : 4 ≤ r)
    (h : ℕ → ℝ) (hPos : ∀ n, 0 < h n) (hLim : Tendsto h atTop (𝓝 0)) :
    (∃ c : ℝ, 0 < c ∧ ∀ t : T, (coframeMetric (cf.e t)).det ≤ -(c ^ 2) ∧
      (coframeMetric (cf.e t)).det < 0) ∧
    (∃ M : ℝ, 0 ≤ M ∧ ∃ R : T → (W →L[ℝ] V),
      (∀ t : T, (P t).comp (R t) = 1) ∧ ∀ t : T, ‖R t‖ ≤ M) ∧
    F.small τ (fun n => (F.stage τ n).normalized - (F.stage τ n).pull) ∧
    Tendsto (fun k : ℕ => η * (2 * (M_kant * L * η)) ^ k) atTop (𝓝 0) ∧
    Tendsto (fun n : ℕ => (h n) ^ (2 * r) / (h n) ^ 6) atTop (𝓝 0) := by
  obtain ⟨c, hc_pos, _, hdet⟩ := condensed_coframe_uniform_det_lower_bound T cf
  obtain ⟨M, R, hM0, hPR, _, hRM⟩ := condensed_gr_uniform_infsup T P hpointwise
  have hSmall : F.small τ (fun n => (F.stage τ n).normalized - (F.stage τ n).pull) :=
    compact_coframe_work_residual F τ P P.continuous hpointwise hmatch hres
  have ⟨_, _, hKant⟩ := kantorovich_contraction_limit M_kant L η hMk hL hη hAlpha
  have hRaw := raw216_closure_of_r_ge_4 r hr h hPos hLim
  exact ⟨⟨c, hc_pos, hdet⟩, ⟨M, hM0, R, hPR, hRM⟩, hSmall, hKant, hRaw⟩

/-! ## Part 5: Sharp Negative Controls -/

/-- **Negative Control 1 (Non-Surjective Cover Breaks Metric Descent Uniqueness)**:
If `π : S → T` is not surjective (misses some `t₀ : T`), then there exist two distinct
global symmetric Lorentzian metrics `g₁ ≠ g₂` on `T` that agree identically on every
pullback `π s` (every fiber is `minkowski4` vs `2 • minkowski4` at `t₀`). -/
theorem non_surjective_cover_fails_metric_descent
    {S T : Type*} (π : S → T) (t₀ : T) (hmiss : ∀ s : S, π s ≠ t₀) :
    ∃ g₁ g₂ : T → Matrix (Fin 4) (Fin 4) ℝ,
      g₁ ≠ g₂ ∧
      (∀ s : S, g₁ (π s) = g₂ (π s)) ∧
      (∀ t : T, (g₁ t).IsSymm ∧ (g₁ t).det < 0) ∧
      (∀ t : T, (g₂ t).IsSymm ∧ (g₂ t).det < 0) := by
  classical
  let g₁ : T → Matrix (Fin 4) (Fin 4) ℝ := fun _ => minkowski4
  let g₂ : T → Matrix (Fin 4) (Fin 4) ℝ := fun t => if t = t₀ then (2 : ℝ) • minkowski4 else minkowski4
  have hne : g₁ ≠ g₂ := by
    intro h
    have h00 := congrFun (congrFun (congrFun h t₀) 0) 0
    simp [g₁, g₂, minkowski4, minkowskiDiag] at h00
  have h2symm : ((2 : ℝ) • minkowski4).IsSymm := by
    ext i j
    have h := congrFun (congrFun minkowski4_isSymm.eq i) j
    simp only [Matrix.transpose_apply, Matrix.smul_apply, smul_eq_mul] at h ⊢
    rw [h]
  have h2det : ((2 : ℝ) • minkowski4).det < 0 := by
    rw [Matrix.det_smul, Fintype.card_fin, minkowski4_det]
    norm_num
  refine ⟨g₁, g₂, hne, ?_, ?_, ?_⟩
  · intro s
    simp [g₁, g₂, hmiss s]
  · intro _
    exact ⟨minkowski4_isSymm, by rw [minkowski4_det]; norm_num⟩
  · intro t
    by_cases ht : t = t₀
    · rw [show g₂ t = (2 : ℝ) • minkowski4 by simp [g₂, ht]]
      exact ⟨h2symm, h2det⟩
    · rw [show g₂ t = minkowski4 by simp [g₂, ht]]
      exact ⟨minkowski4_isSymm, by rw [minkowski4_det]; norm_num⟩

/-- **Negative Control 2 (Single Singular Fiber Destroys Uniform Lorentzian Floor)**:
If a continuous coframe family `e : C(T, Matrix (Fin 4) (Fin 4) ℝ)` degenerates at even
one fiber `t₀ : T` (`(e t₀).det = 0`), then no strictly positive uniform Lorentzian floor
`c > 0` can satisfy `∀ t : T, (coframeMetric (e t)).det ≤ -(c ^ 2)`. -/
theorem singular_fiber_breaks_uniform_lorentzian_floor
    (T : LightProfinite.{0}) (e : C(T, Matrix (Fin 4) (Fin 4) ℝ))
    (t₀ : T) (hsing : (e t₀).det = 0) :
    ¬ ∃ c : ℝ, 0 < c ∧ ∀ t : T, (coframeMetric (e t)).det ≤ -(c ^ 2) := by
  rintro ⟨c, hc, hbound⟩
  have h0 : (coframeMetric (e t₀)).det = 0 := coframeMetric_singular_det_zero (e t₀) hsing
  have hle : (0 : ℝ) ≤ -(c ^ 2) := h0 ▸ hbound t₀
  have hc2 : 0 < c ^ 2 := sq_pos_of_pos hc
  linarith

end

end D0.Condensed
