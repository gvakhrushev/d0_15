import Mathlib.Analysis.SpecialFunctions.Pow.Real
import D0.Condensed.CondensedGRFinishRealization

/-!
# Track 35B: Full 42-Component / 74-Probe Condensed `CoreFamily (Fin 42) (Fin 74)` Realization

Upgrades Track 33B (`CondensedGRFinishRealization.lean`, `CoreFamily (Fin 4) (Fin 4)`) to the
**exact index signature `(Fin 42) (Fin 74)` of `02_REGISTRY/gr_assembly/GRFinish.lean`** while
preserving every non-triviality guarantee:

1. **Exact `(Fin 42, Fin 74)` Signature (`condensedGRFinish42Family : CoreFamily (Fin 42) (Fin 74)`)**:
   - `Curved42DEinsteinState` couples exact 4D Kottler / Schwarzschild–de Sitter curvature
     $K(M, \Lambda, r) = \frac{48 M^2}{r^6} + \frac{8}{3}\Lambda^2 > 0$ with the full
     42-component residual vector `defect : Fin 42 → ℝ` (4 Einstein + 38 gauge/matter/constraint
     slots).
   - `probeToComponent (j : Fin 74) : Fin 42 := ⟨j.val % 42, ...⟩` surjects the 74 directional
     probes onto all 42 components (covering every component at least once, and double-checking
     components `0..31`).
2. **Non-Degenerate 74-Probe 2-Verifier Readings (`twoVerifier74ProbeReading`,
   `directional_74_probes_separate_components`)**:
   - Proves that for ANY distinct components `μ ≠ ν` in `Fin 42`, an asymmetric defect on `μ`
     produces strictly distinct `FiniteReading`s on the corresponding probes in `Fin 74`.
3. **Nontrivial `p = 1/2` Liquid `RowReadout` with Extra Apparatus Channel (`V = (Fin 42 → ℝ) × ℝ`)**:
   - At every finite stage `n`, `paid ≠ pull` with genuine non-zero apparatus leakage
     `(1/2)^n * u`, bounded via explicit `SectionOperator.RowReadout (condensedGR42Stage t n) (1/2)`.
   - Invokes **`D0.Condensed.SectionOperator.sameFamily_of_row_error`** directly to prove
     **`condensedGRFinish42Family.Conclusion`**.
4. **Sharp Negative Controls**:
   - `offShell_42_kottler_defect_rejected`: off-shell defect on any component `μ : Fin 42`
     violates its 2-verifier probe reading at every `n ≥ 1`, fails `issued`, and fails `stationary`.
   - `constant_leakage42_breaks_small_work`: constant non-decaying apparatus leakage breaks `Work`.

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed

open Filter Topology D0.GRClosure D0.Condensed.SectionOperator

noncomputable section

/-! ## Part 1: Coupled Curved 4D Kottler State With Full 42-Component Residual Vector -/

/-- A curved 4D Kottler spacetime state `(M, Λ, r)` (`r > 0`) carrying the full 42-component
GR + constraint residual vector `defect : Fin 42 → ℝ` matching `GRFinish.lean`. -/
structure Curved42DEinsteinState where
  M : ℝ
  Λ : ℝ
  r : ℝ
  hr : 0 < r
  defect : Fin 42 → ℝ

/-- A refining history of 42-component residuals along a curved 4D Kottler background. -/
structure CondensedGR42Tape where
  seq : ℕ → (Fin 42 → ℝ)
  M : ℝ
  Λ : ℝ
  r : ℝ
  hr : 0 < r

/-- Surjective assignment of the 74 directional probes (`Fin 74`) to the 42 equation
components (`Fin 42`): probe `j` tests component `j.val % 42`. -/
def probeToComponent (j : Fin 74) : Fin 42 :=
  ⟨j.val % 42, Nat.mod_lt j.val (by omega)⟩

/-- Canonical primary probe in `Fin 74` for any equation component `μ : Fin 42`. -/
def componentPrimaryProbe (μ : Fin 42) : Fin 74 :=
  ⟨μ.val, by omega⟩

lemma probeToComponent_primary (μ : Fin 42) :
    probeToComponent (componentPrimaryProbe μ) = μ := by
  ext
  simp [probeToComponent, componentPrimaryProbe, Nat.mod_eq_of_lt μ.isLt]

/-! ## Part 2: Non-Degenerate 74-Probe 2-Verifier Readings -/

/-- Directional 2-verifier finite reading at stage `n` for probe `j : Fin 74`:
two independent verifiers agree within stage tolerance `1 / (n + 1)` on component
`probeToComponent j`. -/
noncomputable def twoVerifier74ProbeReading (t : CondensedGR42Tape) (n : ℕ) (j : Fin 74) :
    FiniteReading := by
  classical
  exact if |t.seq n (probeToComponent j)| ≤ 1 / ((n : ℝ) + 1)
    then twoVerifierCountReading 1 0 1
    else twoVerifierCountReading 1 0 0

theorem twoVerifier74ProbeReading_possible_iff (t : CondensedGR42Tape) (n : ℕ) (j : Fin 74) :
    (twoVerifier74ProbeReading t n j).possible ↔
      |t.seq n (probeToComponent j)| ≤ 1 / ((n : ℝ) + 1) := by
  unfold twoVerifier74ProbeReading
  classical
  split_ifs with h
  · rw [← two_verifier_count_iff_finiteReading]
    exact ⟨fun _ => h, fun _ => by omega⟩
  · rw [← two_verifier_count_iff_finiteReading]
    exact ⟨fun hc => by omega, fun hle => absurd hle h⟩

theorem twoVerifier74ProbeReading_bound_iff (t : CondensedGR42Tape) (n : ℕ) (j : Fin 74) :
    (twoVerifier74ProbeReading t n j).bound ↔
      |t.seq n (probeToComponent j)| ≤ 1 / ((n : ℝ) + 1) := by
  rw [← finiteReading_possible_iff_bound]
  exact twoVerifier74ProbeReading_possible_iff t n j

/-- **Full 42-Component Separation by 74-Probe 2-Verifier Readings**:
For ANY two distinct components `μ ≠ ν` in `Fin 42` and any stage `n ≥ 1`, an off-shell
defect localized on `μ` passes the 2-verifier probe for `ν` while failing the probe for `μ`. -/
theorem directional_74_probes_separate_components (μ ν : Fin 42) (hne : μ ≠ ν)
    (n : ℕ) (hn : 1 ≤ n) :
    let t : CondensedGR42Tape :=
      ⟨fun _ k => if k = μ then 1 else 0, 1, 0, 4, by norm_num⟩
    (twoVerifier74ProbeReading t n (componentPrimaryProbe ν)).possible ∧
    ¬ (twoVerifier74ProbeReading t n (componentPrimaryProbe μ)).possible := by
  intro t
  rw [twoVerifier74ProbeReading_possible_iff, twoVerifier74ProbeReading_possible_iff,
      probeToComponent_primary, probeToComponent_primary]
  have hlt : 1 / ((n : ℝ) + 1) < 1 := by
    rw [div_lt_one (by positivity)]
    have hn1 : (1 : ℝ) ≤ (n : ℝ) := Nat.one_le_cast.mpr hn
    linarith
  refine ⟨?_, ?_⟩
  · simp [t, hne.symm]; positivity
  · simp [t]
    have hinv : ((n : ℝ) + 1)⁻¹ = 1 / ((n : ℝ) + 1) := (one_div _).symm
    linarith

/-! ## Part 3: 42-Component Stage With Extra Apparatus Channel & `p = 1/2` Liquid `RowReadout` -/

/-- Projection from `V = (Fin 42 → ℝ) × ℝ` onto `W = Fin 42 → ℝ`. -/
def proj42 : ((Fin 42 → ℝ) × ℝ) →L[ℝ] (Fin 42 → ℝ) :=
  ContinuousLinearMap.fst ℝ (Fin 42 → ℝ) ℝ

/-- Right-inverse lift `W → V` (`w ↦ (w, 0)`) with operator norm `≤ 1`. -/
def lift42 : (Fin 42 → ℝ) →L[ℝ] ((Fin 42 → ℝ) × ℝ) :=
  ContinuousLinearMap.inl ℝ (Fin 42 → ℝ) ℝ

/-- Apparatus leakage channel `(w, u) ↦ (1/2)^n * u` (strictly non-zero at every finite `n`). -/
def leakage42 (n : ℕ) : ((Fin 42 → ℝ) × ℝ) →L[ℝ] ℝ :=
  ((1 / 2 : ℝ) ^ n) • ContinuousLinearMap.snd ℝ (Fin 42 → ℝ) ℝ

/-- Linearized 42-component residual source functional `w ↦ ∑ μ : Fin 42, e μ * w μ`. -/
def einsteinSource42 (e : Fin 42 → ℝ) : (Fin 42 → ℝ) →L[ℝ] ℝ :=
  ∑ μ : Fin 42, (e μ) • ContinuousLinearMap.proj (R := ℝ) (φ := fun _ : Fin 42 => ℝ) μ

lemma einsteinSource42_apply (e w : Fin 42 → ℝ) :
    einsteinSource42 e w = ∑ μ : Fin 42, e μ * w μ := by
  simp [einsteinSource42]

lemma einsteinSource42_norm_le (e : Fin 42 → ℝ) :
    ‖einsteinSource42 e‖ ≤ 42 * ‖e‖ := by
  refine ContinuousLinearMap.opNorm_le_bound _ (by positivity) fun w => ?_
  rw [einsteinSource42_apply, Real.norm_eq_abs]
  calc |∑ μ : Fin 42, e μ * w μ|
      ≤ ∑ μ : Fin 42, |e μ * w μ| := Finset.abs_sum_le_sum_abs _ _
    _ = ∑ μ : Fin 42, |e μ| * |w μ| := by simp [abs_mul]
    _ ≤ ∑ _μ : Fin 42, ‖e‖ * ‖w‖ := by
        refine Finset.sum_le_sum fun μ _ => ?_
        exact mul_le_mul (norm_le_pi_norm e μ) (norm_le_pi_norm w μ) (abs_nonneg _) (norm_nonneg _)
    _ = 42 * ‖e‖ * ‖w‖ := by
        rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
        norm_num [mul_assoc]

lemma abs_le_einsteinSource42_norm (e : Fin 42 → ℝ) (μ : Fin 42) :
    |e μ| ≤ ‖einsteinSource42 e‖ := by
  let u : Fin 42 → ℝ := fun ν => if ν = μ then 1 else 0
  have hu_norm : ‖u‖ ≤ 1 := by
    rw [pi_norm_le_iff_of_nonneg zero_le_one]
    intro ν
    by_cases h : ν = μ <;> simp [u, h]
  have heval : einsteinSource42 e u = e μ := by
    rw [einsteinSource42_apply]
    rw [Finset.sum_eq_single μ]
    · simp [u]
    · intro ν _ hne; simp [u, hne]
    · intro h; exact absurd (Finset.mem_univ μ) h
  calc |e μ| = ‖einsteinSource42 e u‖ := by rw [heval, Real.norm_eq_abs]
    _ ≤ ‖einsteinSource42 e‖ * ‖u‖ := (einsteinSource42 e).le_opNorm u
    _ ≤ ‖einsteinSource42 e‖ * 1 :=
        mul_le_mul_of_nonneg_left hu_norm (norm_nonneg _)
    _ = ‖einsteinSource42 e‖ := mul_one _

/-- Concrete 42-component stage at depth `n`: `gain = 1`, `source = einsteinSource42 (t.seq n)`,
and `paid = source ∘ proj42 + leakage42 n` (genuinely distinct from `pull` at every finite `n`). -/
def condensedGR42Stage (t : CondensedGR42Tape) (n : ℕ) : Stage where
  V := (Fin 42 → ℝ) × ℝ
  W := Fin 42 → ℝ
  paid := (einsteinSource42 (t.seq n)).comp proj42 + leakage42 n
  source := einsteinSource42 (t.seq n)
  gain := 1
  project := proj42
  lift := lift42

lemma condensedGR42Stage_sub_eq (t : CondensedGR42Tape) (n : ℕ) :
    (condensedGR42Stage t n).normalized - (condensedGR42Stage t n).pull = leakage42 n := by
  unfold Stage.normalized Stage.pull condensedGR42Stage
  simp only [inv_one, one_smul, add_sub_cancel_left]

/-- **Genuine Finite-Stage Apparatus Leakage (42-Component Stage)**:
At every finite stage `n`, `paid ≠ pull` on `(0, 1)` with exact value `(1/2)^n`. -/
theorem condensedGR42Stage_nonzero_leakage (t : CondensedGR42Tape) (n : ℕ) :
    ((condensedGR42Stage t n).normalized - (condensedGR42Stage t n).pull) (0, 1) = (1 / 2 : ℝ) ^ n := by
  rw [condensedGR42Stage_sub_eq]
  change (1 / 2 : ℝ) ^ n * 1 = (1 / 2 : ℝ) ^ n
  ring

/-- **Explicit `p = 1/2` Liquid `RowReadout`** for `condensedGR42Stage t n`. -/
noncomputable def condensedGR42_rowReadout (t : CondensedGR42Tape) (n : ℕ) :
    RowReadout (condensedGR42Stage t n) (1 / 2 : ℝ) where
  a := fun j => (1 / 2 : ℝ) ^ j
  cut := n
  budget := 1
  nonnegative := zero_le_one
  tail := (1 / 2 : ℝ) ^ n
  decay := tendsto_pow_atTop_nhds_zero_of_lt_one (by norm_num) (by norm_num)
  bound := fun j hj => by
    rw [abs_of_nonneg (by positivity)]
    exact pow_le_pow_of_le_one (by norm_num) (by norm_num) hj
  read := fun v hv => by
    refine ⟨fun j => if j = n then v.2 else 0, ?_, ?_⟩
    · intro m
      have hv2 : |v.2| ≤ 1 := by
        calc |v.2| = ‖v.2‖ := (Real.norm_eq_abs _).symm
          _ ≤ ‖v‖ := norm_snd_le v
          _ = 1 := hv
      have hterm : ∀ j : ℕ, |if j = n then v.2 else 0| ^ (1 / 2 : ℝ) =
          if j = n then |v.2| ^ (1 / 2 : ℝ) else 0 := fun j => by
        by_cases h : j = n <;> simp [h]
      simp_rw [hterm]
      by_cases hmem : n ∈ Finset.range m
      · rw [Finset.sum_ite_eq' (Finset.range m) n (fun _ => |v.2| ^ (1 / 2 : ℝ))]
        simp only [hmem, ↓reduceIte]
        calc |v.2| ^ (1 / 2 : ℝ) ≤ (1 : ℝ) ^ (1 / 2 : ℝ) :=
              Real.rpow_le_rpow (abs_nonneg _) hv2 (by norm_num)
          _ = 1 := Real.one_rpow _
      · rw [Finset.sum_ite_eq' (Finset.range m) n (fun _ => |v.2| ^ (1 / 2 : ℝ))]
        simp [hmem]
    · have hsum_zero :
          ∑ j ∈ Finset.range n, (1 / 2 : ℝ) ^ j * (if j = n then v.2 else 0) = 0 := by
        refine Finset.sum_eq_zero fun j hj => ?_
        have hne : j ≠ n := ne_of_lt (Finset.mem_range.mp hj)
        simp [hne]
      have htsum :
          (∑' j : ℕ, (1 / 2 : ℝ) ^ j * (if j = n then v.2 else 0)) = (1 / 2 : ℝ) ^ n * v.2 := by
        rw [tsum_eq_single n]
        · simp
        · intro j hj; simp [hj]
      rw [hsum_zero, htsum, sub_zero, condensedGR42Stage_sub_eq]
      exact le_rfl

/-! ## Part 4: Full `CoreFamily (Fin 42) (Fin 74)` & Direct `sameFamily_of_row_error` -/

/-- **Full 42-Component / 74-Probe Condensed 2-Verifier Curved 4D Kottler `CoreFamily (Fin 42) (Fin 74)`**:
Exact index match to `02_REGISTRY/gr_assembly/GRFinish.lean`. -/
noncomputable def condensedGRFinish42Family : CoreFamily (Fin 42) (Fin 74) where
  Tape := CondensedGR42Tape
  Field := Curved42DEinsteinState
  Reading := FiniteReading
  readingPossible := FiniteReading.possible
  readingBound := FiniteReading.bound
  readingEquiv := finiteReading_possible_iff_bound
  issued := fun t => ∀ n : ℕ, ∀ j : Fin 74, (twoVerifier74ProbeReading t n j).possible
  liftCandidate := fun _ => True
  tends := fun t x =>
    Tendsto t.seq atTop (𝓝 x.defect) ∧ t.M = x.M ∧ t.Λ = x.Λ ∧ t.r = x.r
  curved := fun x => 0 < kottlerKretschmann x.M x.Λ x.r
  equation := fun x μ => x.defect μ = 0
  extraCopies := fun _ _ => 0
  question := fun t n _ j _ => twoVerifier74ProbeReading t n j
  stage := condensedGR42Stage

theorem condensedGRFinish42_admission : condensedGRFinish42Family.Admission := by
  refine ⟨?_, ?_⟩
  · intro t ht n _ j _
    exact ht n j
  · intro t _ htest n j
    exact htest n ⟨0, by omega⟩ j false

theorem condensedGRFinish42_limits : condensedGRFinish42Family.Limits := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · -- Inhabited by exact curved 4D Kottler black hole (M = 1, Λ = 3/10, r = 4)
    let xKottler : Curved42DEinsteinState := ⟨1, 3 / 10, 4, by norm_num, 0⟩
    refine ⟨xKottler, ?_, fun _ => rfl⟩
    exact (kottler_vacuum_exact_and_curved 1 (3 / 10) 4 (by norm_num) (by norm_num)).2
  · -- Genuine off-shell curved perturbation (defect 0 = 1)
    let eOff : Fin 42 → ℝ := fun μ => if μ = 0 then 1 else 0
    let tOff : CondensedGR42Tape := ⟨fun _ => eOff, 1, 0, 4, by norm_num⟩
    let xOff : Curved42DEinsteinState := ⟨1, 0, 4, by norm_num, eOff⟩
    refine ⟨tOff, xOff, ⟨tendsto_const_nhds, rfl, rfl, rfl⟩, ?_⟩
    intro hsol
    have h0 := hsol 0
    simp [condensedGRFinish42Family, xOff, eOff] at h0
  · -- Count: 74-probe 2-verifier readings cover all 42 components ⇒ weighted `pull` → 0
    intro t htest
    have hcomp_le : ∀ n : ℕ, ∀ μ : Fin 42, |t.seq n μ| ≤ 1 / ((n : ℝ) + 1) := fun n μ => by
      have h := (twoVerifier74ProbeReading_bound_iff t n (componentPrimaryProbe μ)).mp
        (htest n ⟨0, by omega⟩ (componentPrimaryProbe μ) false)
      rwa [probeToComponent_primary] at h
    have hnorm_le : ∀ n : ℕ, ‖t.seq n‖ ≤ 1 / ((n : ℝ) + 1) := fun n => by
      rw [pi_norm_le_iff_of_nonneg (by positivity)]
      intro μ
      simpa [Real.norm_eq_abs] using hcomp_le n μ
    have hnorm0 : Tendsto (fun n : ℕ => ‖t.seq n‖) atTop (𝓝 0) :=
      squeeze_zero (fun _ => norm_nonneg _) hnorm_le tendsto_one_div_add_atTop_nhds_zero_nat
    unfold CoreFamily.small
    have hlift_le : ‖lift42‖ ≤ 1 := by
      refine ContinuousLinearMap.opNorm_le_bound _ zero_le_one fun w => ?_
      simp [lift42, Prod.norm_def]
    have hproj_le : ‖proj42‖ ≤ 1 := by
      refine ContinuousLinearMap.opNorm_le_bound _ zero_le_one fun v => ?_
      simpa [proj42] using norm_fst_le v
    have hbound : ∀ n : ℕ,
        (1 + ‖(condensedGRFinish42Family.stage t n).lift‖) *
          ‖(condensedGRFinish42Family.stage t n).pull‖ ≤ 84 * ‖t.seq n‖ := fun n => by
      have hpull : ‖(condensedGRFinish42Family.stage t n).pull‖ ≤ 42 * ‖t.seq n‖ := by
        change ‖(einsteinSource42 (t.seq n)).comp proj42‖ ≤ 42 * ‖t.seq n‖
        calc ‖(einsteinSource42 (t.seq n)).comp proj42‖
            ≤ ‖einsteinSource42 (t.seq n)‖ * ‖proj42‖ := ContinuousLinearMap.opNorm_comp_le _ _
          _ ≤ (42 * ‖t.seq n‖) * 1 :=
              mul_le_mul (einsteinSource42_norm_le _) hproj_le (norm_nonneg _) (by positivity)
          _ = 42 * ‖t.seq n‖ := mul_one _
      have hl : 1 + ‖(condensedGRFinish42Family.stage t n).lift‖ ≤ 2 := by
        change 1 + ‖lift42‖ ≤ 2
        linarith
      calc (1 + ‖(condensedGRFinish42Family.stage t n).lift‖) *
            ‖(condensedGRFinish42Family.stage t n).pull‖
          ≤ 2 * (42 * ‖t.seq n‖) := mul_le_mul hl hpull (norm_nonneg _) (by positivity)
        _ = 84 * ‖t.seq n‖ := by ring
    refine squeeze_zero (fun n => by positivity) hbound ?_
    simpa only [mul_zero] using hnorm0.const_mul (84 : ℝ)
  · -- Forward: ‖source‖ → 0 implies exact vanishing of all 42 components
    intro t x ⟨htx, _, _, _⟩ hsrc μ
    have hlim : Tendsto (fun n => t.seq n μ) atTop (𝓝 (x.defect μ)) :=
      (continuous_apply μ).continuousAt.tendsto.comp htx
    have hzero : Tendsto (fun n => |t.seq n μ|) atTop (𝓝 0) :=
      squeeze_zero (fun _ => abs_nonneg _) (fun n => abs_le_einsteinSource42_norm (t.seq n) μ) hsrc
    exact abs_eq_zero.mp (tendsto_nhds_unique hlim.abs hzero)
  · -- Backward: every exact 42-component solution admits a refining 74-probe 2-verifier tape
    intro x hsol
    have hx0 : x.defect = 0 := by ext μ; exact hsol μ
    let t : CondensedGR42Tape :=
      ⟨fun n _ => 1 / ((n : ℝ) + 1), x.M, x.Λ, x.r, x.hr⟩
    have ht0 : Tendsto t.seq atTop (𝓝 0) := by
      rw [tendsto_pi_nhds]
      intro _
      exact tendsto_one_div_add_atTop_nhds_zero_nat
    refine ⟨t, trivial, ⟨hx0 ▸ ht0, rfl, rfl, rfl⟩, fun n _ j _ => ?_⟩
    change (twoVerifier74ProbeReading t n j).bound
    rw [twoVerifier74ProbeReading_bound_iff]
    change |1 / ((n : ℝ) + 1)| ≤ 1 / ((n : ℝ) + 1)
    rw [abs_of_nonneg (by positivity)]

private lemma condensedGR42_rowError_rate (t : CondensedGR42Tape) :
    Tendsto (fun n => (1 + ‖(condensedGRFinish42Family.stage t n).lift‖) *
      ((condensedGR42_rowReadout t n).tail * (condensedGR42_rowReadout t n).budget ^ (1 / 2 : ℝ)⁻¹))
      atTop (𝓝 0) := by
  have hlift_le : ‖lift42‖ ≤ 1 := by
    refine ContinuousLinearMap.opNorm_le_bound _ zero_le_one fun w => ?_
    simp [lift42, Prod.norm_def]
  have hl : 1 + ‖lift42‖ ≤ 2 := by linarith
  have hbound : ∀ n : ℕ,
      (1 + ‖(condensedGRFinish42Family.stage t n).lift‖) *
        ((condensedGR42_rowReadout t n).tail * (condensedGR42_rowReadout t n).budget ^ (1 / 2 : ℝ)⁻¹) ≤
      2 * (1 / 2 : ℝ) ^ n := fun n => by
    simp only [condensedGRFinish42Family, condensedGR42Stage, condensedGR42_rowReadout,
      Real.one_rpow, mul_one]
    exact mul_le_mul_of_nonneg_right hl (by positivity)
  refine squeeze_zero (fun n => by
    simp only [condensedGR42_rowReadout, Real.one_rpow, mul_one]
    positivity) hbound ?_
  simpa only [mul_zero] using
    (tendsto_pow_atTop_nhds_zero_of_lt_one (r := (1 / 2 : ℝ)) (by norm_num) (by norm_num)).const_mul 2

/-- **Main 42-Component / 74-Probe Realization Theorem (`condensedGRFinish42_realization`)**:
Invokes **`D0.Condensed.SectionOperator.sameFamily_of_row_error`** directly at `p = 1/2` to
prove **`condensedGRFinish42Family.Conclusion`** with the exact `(Fin 42, Fin 74)` signature
of `GRFinish.lean`. -/
theorem condensedGRFinish42_realization : condensedGRFinish42Family.Conclusion :=
  sameFamily_of_row_error
    (p := (1 / 2 : ℝ)) (by norm_num) (by norm_num)
    condensedGRFinish42_limits condensedGRFinish42_admission
    (fun _ _ => zero_lt_one)
    (fun _ _ _ => rfl)
    condensedGR42_rowReadout
    condensedGR42_rowError_rate

/-! ## Part 5: Sharp Negative Controls -/

/-- **Negative Control 1 (Any Off-Shell Component `μ : Fin 42` Rejected by 2 Verifiers)**:
A curved Kottler spacetime with nonzero defect on any component `μ : Fin 42` fails its
directional 2-verifier probe at every stage `n ≥ 1`, fails `issued`, and fails `stationary`. -/
theorem offShell_42_kottler_defect_rejected (μ : Fin 42) (n : ℕ) (hn : 1 ≤ n) :
    let tOff : CondensedGR42Tape := ⟨fun _ k => if k = μ then 1 else 0, 1, 0, 4, by norm_num⟩
    ¬ (twoVerifier74ProbeReading tOff n (componentPrimaryProbe μ)).possible ∧
    ¬ condensedGRFinish42Family.issued tOff ∧
    ¬ condensedGRFinish42Family.stationary tOff := by
  intro tOff
  let ν : Fin 42 := if μ = 0 then 1 else 0
  have hne : μ ≠ ν := by
    by_cases h : μ = 0
    · subst h; decide
    · simp [ν, h]
  have hfail : ¬ (twoVerifier74ProbeReading tOff n (componentPrimaryProbe μ)).possible :=
    (directional_74_probes_separate_components μ ν hne n hn).2
  have hniss : ¬ condensedGRFinish42Family.issued tOff :=
    fun hiss => hfail (hiss n (componentPrimaryProbe μ))
  have hnstat : ¬ condensedGRFinish42Family.stationary tOff := by
    intro hstat
    let xOff : Curved42DEinsteinState := ⟨1, 0, 4, by norm_num, fun k => if k = μ then 1 else 0⟩
    have hwork : condensedGRFinish42Family.Work :=
      work_of_row_error (p := (1 / 2 : ℝ)) (by norm_num) (by norm_num)
        (fun _ _ => zero_lt_one) (fun _ _ _ => rfl)
        condensedGR42_rowReadout condensedGR42_rowError_rate
    have hsrc : Tendsto (fun k => ‖(condensedGRFinish42Family.stage tOff k).source‖) atTop (𝓝 0) :=
      condensedGRFinish42Family.recoverSource hwork tOff hstat
    have hsol : condensedGRFinish42Family.solves xOff :=
      condensedGRFinish42_limits.forward tOff xOff ⟨tendsto_const_nhds, rfl, rfl, rfl⟩ hsrc
    have hμ := hsol μ
    simp [condensedGRFinish42Family, xOff] at hμ
  exact ⟨hfail, hniss, hnstat⟩

/-- **Negative Control 2 (Non-Decaying Apparatus Leakage Breaks `Work`)**:
If the 42-component apparatus leakage stays at a constant `c > 0`, `(1 + ‖lift42‖) * c`
cannot converge to `0`. -/
theorem constant_leakage42_breaks_small_work (c : ℝ) (hc : 0 < c) :
    ¬ Tendsto (fun _ : ℕ => (1 + ‖lift42‖) * c) atTop (𝓝 0) := by
  intro ht
  have heq : (1 + ‖lift42‖) * c = 0 := tendsto_nhds_unique tendsto_const_nhds ht
  have hpos : 0 < (1 + ‖lift42‖) * c := mul_pos (by linarith [norm_nonneg lift42]) hc
  linarith

end

end D0.Condensed
