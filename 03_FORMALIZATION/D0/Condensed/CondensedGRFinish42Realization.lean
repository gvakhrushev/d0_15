import Mathlib.Analysis.SpecialFunctions.Pow.Real
import D0.Condensed.CondensedGRFinishRealization

/-!
# Track 35B. Coordinate thresholds and signed functionals in an abstract family

The index types agree with those in `02_REGISTRY/gr_assembly/GRFinish.lean`.
Each equation sets one of 42 free coordinates to zero. No identification with
metric, matter, gauge or constraint equations is supplied. A separate Kottler
scalar tests `curved`. It has no effect on the vector, tests or functionals.

Probes 0 through 41 cover the coordinates. The other 32 repeat the first 32.
Both signs select the same test. Every issued history has the same complete
record of finite readings. The signed source and paid functional can still
differ at every finite stage, though the differences tend to zero. Outside
the issued subset equal records need not determine even stationarity.

The row estimate controls an error at unit gain. This supplies `Work` for
`CoreFamily.Conclusion` with separately proved admission and limits. Transport
of physical readings, equations, gain and work remains open.
-/

namespace D0.Condensed

open Filter Topology D0.GRClosure D0.Condensed.SectionOperator

noncomputable section

/-! ## Data and indexing -/

/-- Three scalar parameters and a freely chosen vector. -/
structure Curved42DEinsteinState where
  M : ℝ
  Λ : ℝ
  r : ℝ
  hr : 0 < r
  defect : Fin 42 → ℝ

/-- A sequence of arbitrary vectors with a fixed parameter tuple. -/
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

/-! ## Coordinate tests -/

/-- One comparison chooses the budget for the fixed counts 1 and 0.
No independently produced reports enter the construction. -/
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

/-- A persistent unit spike distinguishes its coordinate from every other
one after stage zero. That history fails issuance. -/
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

/-! ## A signed pairing and an error on an extra coordinate -/

/-- Projection from `V = (Fin 42 → ℝ) × ℝ` onto `W = Fin 42 → ℝ`. -/
def proj42 : ((Fin 42 → ℝ) × ℝ) →L[ℝ] (Fin 42 → ℝ) :=
  ContinuousLinearMap.fst ℝ (Fin 42 → ℝ) ℝ

/-- Right-inverse lift `W → V` (`w ↦ (w, 0)`) with operator norm `≤ 1`. -/
def lift42 : (Fin 42 → ℝ) →L[ℝ] ((Fin 42 → ℝ) × ℝ) :=
  ContinuousLinearMap.inl ℝ (Fin 42 → ℝ) ℝ

/-- Apparatus leakage channel `(w, u) ↦ (1/2)^n * u` (strictly non-zero at every finite `n`). -/
def leakage42 (n : ℕ) : ((Fin 42 → ℝ) × ℝ) →L[ℝ] ℝ :=
  ((1 / 2 : ℝ) ^ n) • ContinuousLinearMap.snd ℝ (Fin 42 → ℝ) ℝ

/-- Pair the supplied vector with a test vector. -/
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

lemma einsteinSource42_basis (e : Fin 42 → ℝ) (μ : Fin 42) :
    einsteinSource42 e (fun ν => if ν = μ then 1 else 0) = e μ := by
  rw [einsteinSource42_apply]
  simp

lemma abs_le_einsteinSource42_norm (e : Fin 42 → ℝ) (μ : Fin 42) :
    |e μ| ≤ ‖einsteinSource42 e‖ := by
  let u : Fin 42 → ℝ := fun ν => if ν = μ then 1 else 0
  have hu_norm : ‖u‖ ≤ 1 := by
    rw [pi_norm_le_iff_of_nonneg zero_le_one]
    intro ν
    by_cases h : ν = μ <;> simp [u, h]
  have heval : einsteinSource42 e u = e μ := by
    simpa only [u] using einsteinSource42_basis e μ
  calc |e μ| = ‖einsteinSource42 e u‖ := by rw [heval, Real.norm_eq_abs]
    _ ≤ ‖einsteinSource42 e‖ * ‖u‖ := (einsteinSource42 e).le_opNorm u
    _ ≤ ‖einsteinSource42 e‖ * 1 :=
        mul_le_mul_of_nonneg_left hu_norm (norm_nonneg _)
    _ = ‖einsteinSource42 e‖ := mul_one _

/-- Both unit gain and the additive error are specified here. -/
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

/-- The extra unit direction detects a nonzero error at every finite stage. -/
theorem condensedGR42Stage_nonzero_leakage (t : CondensedGR42Tape) (n : ℕ) :
    ((condensedGR42Stage t n).normalized - (condensedGR42Stage t n).pull) (0, 1) = (1 / 2 : ℝ) ^ n := by
  rw [condensedGR42Stage_sub_eq]
  change (1 / 2 : ℝ) ^ n * 1 = (1 / 2 : ℝ) ^ n
  ring

/-- On lifted directions the error vanishes exactly. -/
lemma condensedGR42Stage_paid_on_lift (t : CondensedGR42Tape) (n : ℕ) (w : Fin 42 → ℝ) :
    (condensedGR42Stage t n).paid (lift42 w) = (condensedGR42Stage t n).source w := by
  change ((einsteinSource42 (t.seq n)).comp proj42 + leakage42 n) (lift42 w) =
    einsteinSource42 (t.seq n) w
  rw [ContinuousLinearMap.add_apply, ContinuousLinearMap.comp_apply]
  simp [lift42, proj42, leakage42]

/-- The row at `p = 1/2` uses a witness supported at most at index `n`. -/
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

/-! ## Tests and equations in this family -/

/-- All tapes qualify as lift candidates. The parameter equalities in `tends`
are imposed independently of the vector convergence. -/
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

theorem condensedGRFinish42_solves_iff (x : Curved42DEinsteinState) :
    condensedGRFinish42Family.solves x ↔ x.defect = 0 :=
  ⟨fun h => funext fun μ => h μ, fun h μ => congrFun h μ⟩

/-- There is only one copy at each stage, so this records every question. -/
def condensedGR42Reports (t : CondensedGR42Tape) : ℕ → Fin 74 → Bool → FiniteReading :=
  fun n j sign => condensedGRFinish42Family.question t n ⟨0, by omega⟩ j sign

/-- The last 32 probes repeat the first 32 even across opposite sign labels. -/
theorem condensedGR42Reports_repeat (t : CondensedGR42Tape) (n : ℕ) (i : Fin 32) (a b : Bool) :
    condensedGR42Reports t n ⟨42 + i.val, by omega⟩ a =
      condensedGR42Reports t n ⟨i.val, by omega⟩ b := by
  have heq : probeToComponent ⟨42 + i.val, by omega⟩ = probeToComponent ⟨i.val, by omega⟩ := by
    ext
    simp only [probeToComponent]
    omega
  change twoVerifier74ProbeReading t n ⟨42 + i.val, by omega⟩ =
    twoVerifier74ProbeReading t n ⟨i.val, by omega⟩
  unfold twoVerifier74ProbeReading
  rw [heq]

/-- Equality of absolute coordinates suffices for equality of the entire record. -/
theorem condensedGR42Reports_eq_of_abs (t u : CondensedGR42Tape)
    (h : ∀ n μ, |t.seq n μ| = |u.seq n μ|) :
    condensedGR42Reports t = condensedGR42Reports u := by
  funext n j sign
  change twoVerifier74ProbeReading t n j = twoVerifier74ProbeReading u n j
  unfold twoVerifier74ProbeReading
  rw [h]

/-- One threshold test per coordinate is sufficient for issuance. -/
theorem condensedGRFinish42_issued_iff (t : CondensedGR42Tape) :
    condensedGRFinish42Family.issued t ↔ ∀ n μ, |t.seq n μ| ≤ 1 / ((n : ℝ) + 1) := by
  constructor
  · intro ht n μ
    have h := (twoVerifier74ProbeReading_possible_iff t n (componentPrimaryProbe μ)).mp
      (ht n (componentPrimaryProbe μ))
    rwa [probeToComponent_primary] at h
  · exact fun h n j => (twoVerifier74ProbeReading_possible_iff t n j).mpr (h n _)

/-- Even the full finite readings are constant on the issued subset. -/
theorem condensedGR42Reports_of_issued (t : CondensedGR42Tape)
    (ht : condensedGRFinish42Family.issued t) :
    condensedGR42Reports t = fun _ _ _ => twoVerifierCountReading 1 0 1 := by
  funext n j sign
  change twoVerifier74ProbeReading t n j = _
  exact if_pos ((condensedGRFinish42_issued_iff t).mp ht n (probeToComponent j))

theorem condensedGRFinish42_admission : condensedGRFinish42Family.Admission := by
  refine ⟨?_, ?_⟩
  · intro t ht n _ j _
    exact ht n j
  · intro t _ htest n j
    exact htest n ⟨0, by omega⟩ j false

private lemma issued42_norm_le (t : CondensedGR42Tape)
    (ht : condensedGRFinish42Family.issued t) (n : ℕ) :
    ‖t.seq n‖ ≤ 1 / ((n : ℝ) + 1) := by
  rw [pi_norm_le_iff_of_nonneg (by positivity)]
  exact (condensedGRFinish42_issued_iff t).mp ht n

private lemma norm_comp_proj42_le (f : (Fin 42 → ℝ) →L[ℝ] ℝ) : ‖f.comp proj42‖ ≤ ‖f‖ := by
  have hp : ‖proj42‖ ≤ 1 := by
    refine ContinuousLinearMap.opNorm_le_bound _ zero_le_one fun v => ?_
    simpa [proj42] using norm_fst_le v
  exact (f.opNorm_comp_le proj42).trans (mul_le_of_le_one_right (norm_nonneg _) hp)

private lemma small42_pull_of_zero (t : CondensedGR42Tape)
    (hzero : Tendsto t.seq atTop (𝓝 0)) :
    condensedGRFinish42Family.small t (fun n => (condensedGRFinish42Family.stage t n).pull) := by
  have hnorm := tendsto_zero_iff_norm_tendsto_zero.mp hzero
  have hpull : Tendsto (fun n => ‖(condensedGR42Stage t n).pull‖) atTop (𝓝 0) := by
    refine squeeze_zero (fun _ => norm_nonneg _) (fun n =>
      (norm_comp_proj42_le (einsteinSource42 (t.seq n))).trans (einsteinSource42_norm_le _)) ?_
    simpa only [mul_zero] using hnorm.const_mul (42 : ℝ)
  unfold CoreFamily.small
  simpa only [mul_zero] using hpull.const_mul (1 + ‖lift42‖)

private lemma seq42_zero_of_source (t : CondensedGR42Tape)
    (hsrc : Tendsto (fun n => ‖(condensedGRFinish42Family.stage t n).source‖) atTop (𝓝 0)) :
    Tendsto t.seq atTop (𝓝 0) := by
  rw [tendsto_zero_iff_norm_tendsto_zero]
  refine squeeze_zero (fun _ => norm_nonneg _) (fun n => ?_) hsrc
  rw [pi_norm_le_iff_of_nonneg (norm_nonneg _)]
  exact abs_le_einsteinSource42_norm (t.seq n)

theorem condensedGRFinish42_limits : condensedGRFinish42Family.Limits := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · -- Only a positive scalar and a zero vector are needed. The lapse here is -11/10.
    let xKottler : Curved42DEinsteinState := ⟨1, 3 / 10, 4, by norm_num, 0⟩
    refine ⟨xKottler, ?_, fun _ => rfl⟩
    exact (kottler_vacuum_exact_and_curved 1 (3 / 10) 4 (by norm_num) (by norm_num)).2
  · -- A chosen nonzero vector with constant history.
    let eOff : Fin 42 → ℝ := fun μ => if μ = 0 then 1 else 0
    let tOff : CondensedGR42Tape := ⟨fun _ => eOff, 1, 0, 4, by norm_num⟩
    let xOff : Curved42DEinsteinState := ⟨1, 0, 4, by norm_num, eOff⟩
    refine ⟨tOff, xOff, ⟨tendsto_const_nhds, rfl, rfl, rfl⟩, ?_⟩
    intro hsol
    have h0 := hsol 0
    simp [condensedGRFinish42Family, xOff, eOff] at h0
  · -- The tests imply a uniform bound on the stage vector.
    intro t htest
    have ht := condensedGRFinish42_admission.allowed t trivial
      ((condensedGRFinish42Family.capacity t).mpr htest)
    apply small42_pull_of_zero
    rw [tendsto_zero_iff_norm_tendsto_zero]
    exact squeeze_zero (fun _ => norm_nonneg _) (issued42_norm_le t ht)
      tendsto_one_div_add_atTop_nhds_zero_nat
  · -- The limiting vector must vanish if the source norm tends to zero.
    intro t x ⟨htx, _, _, _⟩ hsrc
    exact (condensedGRFinish42_solves_iff x).mpr
      (tendsto_nhds_unique htx (seq42_zero_of_source t hsrc))
  · -- Copy the three parameters and saturate all thresholds.
    intro x hsol
    have hx0 := (condensedGRFinish42_solves_iff x).mp hsol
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
  simpa only [condensedGRFinish42Family, condensedGR42Stage, condensedGR42_rowReadout,
      Real.one_rpow, mul_one, mul_zero] using
    (tendsto_pow_atTop_nhds_zero_of_lt_one (r := (1 / 2 : ℝ))
      (by norm_num) (by norm_num)).const_mul (1 + ‖lift42‖)

/-- The abstract conclusion uses the test and limit implications above
together with the stage estimate. -/
theorem condensedGRFinish42_realization : condensedGRFinish42Family.Conclusion :=
  sameFamily_of_row_error
    (p := (1 / 2 : ℝ)) (by norm_num) (by norm_num)
    condensedGRFinish42_limits condensedGRFinish42_admission
    (fun _ _ => zero_lt_one)
    (fun _ _ _ => rfl)
    condensedGR42_rowReadout
    condensedGR42_rowError_rate

/-- In this model stationarity is exactly decay of the supplied sequence. -/
theorem condensedGRFinish42_stationary_iff (t : CondensedGR42Tape) :
    condensedGRFinish42Family.stationary t ↔ Tendsto t.seq atTop (𝓝 0) := by
  have hw : condensedGRFinish42Family.Work :=
    work_of_row_error (p := (1 / 2 : ℝ)) (by norm_num) (by norm_num)
      (fun _ _ => zero_lt_one) (fun _ _ _ => rfl)
      condensedGR42_rowReadout condensedGR42_rowError_rate
  exact ⟨fun hs => seq42_zero_of_source t (condensedGRFinish42Family.recoverSource hw t hs),
    fun hz => (condensedGRFinish42Family.transfer hw t).mpr (small42_pull_of_zero t hz)⟩

/-! ## What the complete record determines -/

/-- Opposite vectors on the threshold give the same record at both signs
for every probe at every stage. Both histories are issued. -/
theorem condensedGR42_opposite_issued :
    ∃ t u : CondensedGR42Tape, condensedGRFinish42Family.issued t ∧
      condensedGRFinish42Family.issued u ∧ condensedGR42Reports t = condensedGR42Reports u ∧
      (∀ n μ, t.seq n μ = 1 / ((n : ℝ) + 1)) ∧
      (∀ n μ, u.seq n μ = -(1 / ((n : ℝ) + 1))) ∧
      t.M = u.M ∧ t.Λ = u.Λ ∧ t.r = u.r := by
  let t : CondensedGR42Tape := ⟨fun n _ => 1 / ((n : ℝ) + 1), 1, 0, 4, by norm_num⟩
  let u : CondensedGR42Tape := ⟨fun n _ => -(1 / ((n : ℝ) + 1)), 1, 0, 4, by norm_num⟩
  refine ⟨t, u, ?_, ?_, condensedGR42Reports_eq_of_abs t u ?_,
    fun _ _ => rfl, fun _ _ => rfl, rfl, rfl, rfl⟩
  · apply (condensedGRFinish42_issued_iff t).mpr
    intro n μ
    exact (abs_of_nonneg (by positivity : 0 ≤ 1 / ((n : ℝ) + 1))).le
  · apply (condensedGRFinish42_issued_iff u).mpr
    intro n μ
    simp only [u, abs_neg, abs_of_nonneg (by positivity : 0 ≤ 1 / ((n : ℝ) + 1))]
    exact le_rfl
  · intro n μ
    simp only [t, u, abs_neg]

/-- Even one signed coordinate of the source cannot be decoded at any given
stage from the entire sequence of finite readings on all issued histories. -/
theorem condensedGR42_no_source_basis_decoder (n : ℕ) (μ : Fin 42) :
    ¬ ∃ decode : (ℕ → Fin 74 → Bool → FiniteReading) → ℝ,
      ∀ t : CondensedGR42Tape, condensedGRFinish42Family.issued t →
        decode (condensedGR42Reports t) =
          einsteinSource42 (t.seq n) (fun ν => if ν = μ then 1 else 0) := by
  rintro ⟨decode, h⟩
  obtain ⟨t, u, ht, hu, heq, hpos, hneg, _⟩ := condensedGR42_opposite_issued
  have hbad := (h t ht).symm.trans ((congrArg decode heq).trans (h u hu))
  rw [einsteinSource42_basis, einsteinSource42_basis, hpos, hneg] at hbad
  linarith [show 0 < 1 / ((n : ℝ) + 1) by positivity]

/-- Hence exact recovery of the paid functional also fails. Evaluating on
a lifted basis vector would recover the signed source coordinate. -/
theorem condensedGR42_no_paid_decoder (n : ℕ) :
    ¬ ∃ decode : (ℕ → Fin 74 → Bool → FiniteReading) → ((Fin 42 → ℝ) × ℝ) →L[ℝ] ℝ,
      ∀ t : CondensedGR42Tape, condensedGRFinish42Family.issued t →
        decode (condensedGR42Reports t) = (condensedGR42Stage t n).paid := by
  rintro ⟨decode, h⟩
  let w : Fin 42 → ℝ := fun ν => if ν = 0 then 1 else 0
  apply condensedGR42_no_source_basis_decoder n 0
  refine ⟨fun r => decode r (lift42 w), fun t ht => ?_⟩
  dsimp only
  rw [h t ht]
  simpa only [w, condensedGR42Stage] using condensedGR42Stage_paid_on_lift t n w

/-- This family uses the same normed domain at all stages and on all tapes. -/
def condensedGR42Paid (t : CondensedGR42Tape) (n : ℕ) : ((Fin 42 → ℝ) × ℝ) →L[ℝ] ℝ :=
  (condensedGR42Stage t n).paid

/-- The additive error is identical for any two histories. Their full paid
difference is a pullback of the source difference. -/
theorem condensedGR42_issued_gap (t u : CondensedGR42Tape)
    (ht : condensedGRFinish42Family.issued t) (hu : condensedGRFinish42Family.issued u) (n : ℕ) :
    ‖condensedGR42Paid t n - condensedGR42Paid u n‖ ≤
      ‖einsteinSource42 (t.seq n) - einsteinSource42 (u.seq n)‖ ∧
    ‖einsteinSource42 (t.seq n) - einsteinSource42 (u.seq n)‖ ≤
      84 * (1 / ((n : ℝ) + 1)) := by
  constructor
  · let f := einsteinSource42 (t.seq n)
    let g := einsteinSource42 (u.seq n)
    change ‖(f.comp proj42 + leakage42 n) - (g.comp proj42 + leakage42 n)‖ ≤ ‖f - g‖
    rw [add_sub_add_right_eq_sub]
    have heq : f.comp proj42 - g.comp proj42 = (f - g).comp proj42 := by
      exact ContinuousLinearMap.ext fun _ => rfl
    rw [heq]
    exact norm_comp_proj42_le _
  · refine (norm_sub_le _ _).trans ?_
    linarith [einsteinSource42_norm_le (t.seq n), einsteinSource42_norm_le (u.seq n),
      issued42_norm_le t ht n, issued42_norm_le u hu n]

/-- At unit gain the full discrepancy tends to zero even with the lift weight. -/
theorem condensedGR42_issued_weighted_gap_zero (t u : CondensedGR42Tape)
    (ht : condensedGRFinish42Family.issued t) (hu : condensedGRFinish42Family.issued u) :
    Tendsto (fun n => (1 + ‖lift42‖) *
      ‖condensedGR42Paid t n - condensedGR42Paid u n‖) atTop (𝓝 0) := by
  have h : Tendsto (fun n => ‖condensedGR42Paid t n - condensedGR42Paid u n‖) atTop (𝓝 0) := by
    refine squeeze_zero (fun _ => norm_nonneg _) (fun n =>
      (condensedGR42_issued_gap t u ht hu n).1.trans (condensedGR42_issued_gap t u ht hu n).2) ?_
    simpa only [mul_zero] using tendsto_one_div_add_atTop_nhds_zero_nat.const_mul (84 : ℝ)
  simpa only [mul_zero] using h.const_mul (1 + ‖lift42‖)

/-! ## Controls on the hypotheses -/

/-- Outside the issued subset the same complete record can accompany distinct
limits. Both primary tests at coordinate zero fail at every stage. -/
theorem condensedGR42_same_reports_distinct_stationarity :
    let t : CondensedGR42Tape :=
      ⟨fun n μ => if μ = 0 then 2 / ((n : ℝ) + 1) else 0, 1, 0, 4, by norm_num⟩
    let u : CondensedGR42Tape := ⟨fun _ μ => if μ = 0 then 2 else 0, 1, 0, 4, by norm_num⟩
    condensedGR42Reports t = condensedGR42Reports u ∧
      ¬ condensedGRFinish42Family.issued t ∧ ¬ condensedGRFinish42Family.issued u ∧
      condensedGRFinish42Family.stationary t ∧ ¬ condensedGRFinish42Family.stationary u := by
  intro t u
  have ht (n : ℕ) : ¬ |2 / ((n : ℝ) + 1)| ≤ 1 / ((n : ℝ) + 1) := by
    rw [abs_of_pos (by positivity)]
    exact not_le.mpr (div_lt_div_of_pos_right (by norm_num) (by positivity))
  have hu (n : ℕ) : ¬ |(2 : ℝ)| ≤ 1 / ((n : ℝ) + 1) := by
    rw [abs_of_pos (by norm_num), not_le, div_lt_iff₀ (by positivity)]
    linarith [Nat.cast_nonneg (α := ℝ) n]
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · funext n j sign
    change twoVerifier74ProbeReading t n j = twoVerifier74ProbeReading u n j
    unfold twoVerifier74ProbeReading
    by_cases h : probeToComponent j = 0
    · simp only [t, u, h, ↓reduceIte, if_neg (ht n), if_neg (hu n)]
    · simp only [t, u, if_neg h]
  · intro h
    exact ht 0 ((condensedGRFinish42_issued_iff t).mp h 0 0)
  · intro h
    exact hu 0 ((condensedGRFinish42_issued_iff u).mp h 0 0)
  · rw [condensedGRFinish42_stationary_iff, tendsto_pi_nhds]
    intro μ
    by_cases h : μ = 0
    · simpa [t, h, div_eq_mul_inv] using
        tendsto_one_div_add_atTop_nhds_zero_nat.const_mul (2 : ℝ)
    · simp [t, h]
  · intro hs
    have hzero := (condensedGRFinish42_stationary_iff u).mp hs
    have hconst : Tendsto u.seq atTop (𝓝 (u.seq 0)) := tendsto_const_nhds
    have hbad := congrFun (tendsto_nhds_unique hconst hzero) 0
    norm_num [u] at hbad

/-- A persistent unit spike fails its primary test from stage one onward.
Nonzero entries alone need not violate the tests. -/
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
    have hzero := (condensedGRFinish42_stationary_iff tOff).mp hstat
    have hconst : Tendsto tOff.seq atTop (𝓝 (tOff.seq 0)) := tendsto_const_nhds
    have hbad := congrFun (tendsto_nhds_unique hconst hzero) μ
    simp [tOff] at hbad
  exact ⟨hfail, hniss, hnstat⟩

/-- The weighted limit would fail for a constant positive scalar error. -/
theorem constant_leakage42_breaks_small_work (c : ℝ) (hc : 0 < c) :
    ¬ Tendsto (fun _ : ℕ => (1 + ‖lift42‖) * c) atTop (𝓝 0) := by
  intro ht
  have heq : (1 + ‖lift42‖) * c = 0 := tendsto_nhds_unique tendsto_const_nhds ht
  have hpos : 0 < (1 + ‖lift42‖) * c := mul_pos (by linarith [norm_nonneg lift42]) hc
  linarith

end

end D0.Condensed

namespace D0.Condensed

open Filter Topology

noncomputable section

/-! ## When threshold answers determine decay

The sets of thresholds are fixed before choosing a history. All answers are
retained, including equality at the threshold. The criterion concerns all
nonnegative sequences. No additional physical probes are assumed available.
-/

/-- Some threshold lies in the indicated half-open interval at every
sufficiently late stage. The lower endpoint may depend on the upper one. -/
def ThresholdScales (R : ℕ → Set ℝ) : Prop :=
  ∀ ε : ℝ, 0 < ε → ∃ δ : ℝ, 0 < δ ∧ ∀ᶠ n in atTop, ∃ r ∈ R n, δ ≤ r ∧ r < ε

/-- The complete record determines whether a nonnegative input tends to zero. -/
def ThresholdDeterminesZero (R : ℕ → Set ℝ) : Prop :=
  ∀ x y : ℕ → ℝ, (∀ n, 0 ≤ x n) → (∀ n, 0 ≤ y n) →
    (∀ n, ∀ r ∈ R n, x n ≤ r ↔ y n ≤ r) →
    (Tendsto x atTop (𝓝 0) ↔ Tendsto y atTop (𝓝 0))

private lemma threshold_zero_transfer {R : ℕ → Set ℝ} (hR : ThresholdScales R)
    {x y : ℕ → ℝ} (hy : ∀ n, 0 ≤ y n)
    (hpass : ∀ n, ∀ r ∈ R n, x n ≤ r → y n ≤ r) (hx : Tendsto x atTop (𝓝 0)) :
    Tendsto y atTop (𝓝 0) := by
  refine tendsto_order.mpr ⟨fun a ha => Eventually.of_forall (fun n => ha.trans_le (hy n)), ?_⟩
  intro ε hε
  obtain ⟨δ, hδ, hlate⟩ := hR ε hε
  filter_upwards [hlate, (tendsto_order.mp hx).2 δ hδ] with n hn hnδ
  obtain ⟨r, hr, hlow, hupp⟩ := hn
  exact (hpass n r hr (hnδ.le.trans hlow)).trans_lt hupp

/-- A missing interval gives a sparse pair of indistinguishable histories.
The chosen indices may repeat. Past the finitely many early choices, every
index in the range has only late preimages. -/
theorem threshold_determines_zero_iff (R : ℕ → Set ℝ) :
    ThresholdDeterminesZero R ↔ ThresholdScales R := by
  classical
  constructor
  · intro hd
    by_contra hmiss
    unfold ThresholdScales at hmiss
    simp only [eventually_atTop] at hmiss
    push Not at hmiss
    obtain ⟨ε, hε, hgap⟩ := hmiss
    let d (k : ℕ) := min ε (1 / ((k : ℝ) + 1))
    have hdpos (k : ℕ) : 0 < d k := lt_min hε (by positivity)
    choose m hm hnone using fun k : ℕ => hgap (d k) (hdpos k) k
    let x (n : ℕ) := if h : ∃ k, m k = n then d h.choose else 0
    let y (n : ℕ) := if ∃ k, m k = n then ε else 0
    have hx (n : ℕ) : 0 ≤ x n := by
      unfold x
      split
      · exact (hdpos _).le
      · exact le_rfl
    have hy (n : ℕ) : 0 ≤ y n := by
      unfold y
      split <;> positivity
    have hsame (n : ℕ) (r : ℝ) (hr : r ∈ R n) : x n ≤ r ↔ y n ≤ r := by
      by_cases h : ∃ k, m k = n
      · simp only [x, y, dif_pos h, if_pos h]
        have hp := hnone h.choose
        rw [h.choose_spec] at hp
        exact ⟨hp r hr, fun hle => (min_le_left _ _).trans hle⟩
      · simp [x, y, h]
    have hx0 : Tendsto x atTop (𝓝 0) := by
      refine tendsto_order.mpr ⟨fun a ha => Eventually.of_forall (fun n => ha.trans_le (hx n)), ?_⟩
      intro η hη
      obtain ⟨K, hK⟩ := eventually_atTop.mp
        ((tendsto_order.mp tendsto_one_div_add_atTop_nhds_zero_nat).2 η hη)
      have hpast : ∀ᶠ n in atTop, ∀ k ∈ Set.Iio K, m k < n :=
        (eventually_all_finite (Set.finite_Iio K)).mpr (fun k _ => eventually_gt_atTop (m k))
      filter_upwards [hpast] with n hn
      unfold x
      split
      · next h =>
          have hk : K ≤ h.choose := le_of_not_gt fun hlt =>
            (hn h.choose hlt).ne h.choose_spec
          exact (min_le_right _ _).trans_lt (hK _ hk)
      · exact hη
    have hy0 := (hd x y hx hy hsame).mp hx0
    obtain ⟨N, hN⟩ := eventually_atTop.mp ((tendsto_order.mp hy0).2 ε hε)
    have hbad := hN (m N) (hm N)
    simp only [y, if_pos (show ∃ k, m k = m N from ⟨N, rfl⟩), lt_self_iff_false] at hbad
  · intro hR x y hx hy heq
    exact ⟨threshold_zero_transfer hR hy (fun n r hr => (heq n r hr).mp),
      threshold_zero_transfer hR hx (fun n r hr => (heq n r hr).mpr)⟩

/-- A single threshold at each stage cannot meet the criterion, even if it
varies with the stage. A late lower bound conflicts with a smaller upper cut. -/
theorem singleton_threshold_not_scales (r : ℕ → ℝ) :
    ¬ ThresholdScales (fun n => {r n}) := by
  intro h
  obtain ⟨δ, hδ, h₁⟩ := h 1 one_pos
  obtain ⟨_, _, h₂⟩ := h δ hδ
  obtain ⟨n, ⟨s, hs, hsδ, _⟩, t, ht, _, htδ⟩ := (h₁.and h₂).exists
  rw [Set.mem_singleton_iff] at hs ht
  rw [hs] at hsδ
  rw [ht] at htδ
  exact htδ.not_ge hsδ

/-- Use the same threshold set at all 74 probe indices.
Both sign labels repeat the same comparison. The predicate concerns all
tapes and includes those that fail issuance. -/
def ThresholdDetermines42Stationarity (R : ℕ → Set ℝ) : Prop :=
  ∀ t u : CondensedGR42Tape,
    (∀ n j, ∀ r ∈ R n, |t.seq n (probeToComponent j)| ≤ r ↔
      |u.seq n (probeToComponent j)| ≤ r) →
    (condensedGRFinish42Family.stationary t ↔ condensedGRFinish42Family.stationary u)

/-- The scalar obstruction embeds by repeating one nonnegative value.
For sufficiency, one primary probe per coordinate covers all 42 limits. -/
theorem threshold_determines42_stationarity_iff (R : ℕ → Set ℝ) :
    ThresholdDetermines42Stationarity R ↔ ThresholdScales R := by
  rw [← threshold_determines_zero_iff]
  constructor
  · intro ht x y hx hy heq
    let tape (z : ℕ → ℝ) : CondensedGR42Tape := ⟨fun n _ => z n, 1, 0, 4, by norm_num⟩
    have hstat (z : ℕ → ℝ) :
        condensedGRFinish42Family.stationary (tape z) ↔ Tendsto z atTop (𝓝 0) := by
      rw [condensedGRFinish42_stationary_iff, tendsto_pi_nhds]
      exact ⟨fun h => h 0, fun h _ => h⟩
    rw [← hstat x, ← hstat y]
    apply ht
    intro n j r hr
    simpa only [tape, abs_of_nonneg (hx n), abs_of_nonneg (hy n)] using heq n r hr
  · intro hd t u heq
    rw [condensedGRFinish42_stationary_iff, condensedGRFinish42_stationary_iff,
      tendsto_pi_nhds, tendsto_pi_nhds]
    refine forall_congr' fun μ => ?_
    change Tendsto (fun n => t.seq n μ) atTop (𝓝 0) ↔
      Tendsto (fun n => u.seq n μ) atTop (𝓝 0)
    conv_lhs => rw [tendsto_zero_iff_abs_tendsto_zero]
    conv_rhs => rw [tendsto_zero_iff_abs_tendsto_zero]
    refine hd (fun n => |t.seq n μ|) (fun n => |u.seq n μ|)
      (fun _ => abs_nonneg _) (fun _ => abs_nonneg _) ?_
    intro n r hr
    simpa only [probeToComponent_primary] using heq n (componentPrimaryProbe μ) r hr

/-- In particular the original cut at 1/(n+1) cannot work on all tapes. -/
theorem condensedGR42_single_threshold_insufficient :
    ¬ ThresholdDetermines42Stationarity (fun n => {1 / ((n : ℝ) + 1)}) :=
  fun h => singleton_threshold_not_scales _ ((threshold_determines42_stationarity_iff _).mp h)

/-- A finite set per stage can satisfy the criterion. Here each threshold
indexed by k ≤ n tests the current value at n. Keeping old answers about
earlier values would give different data. This is only a numerical example. -/
theorem finite_prefix_threshold_scales :
    ThresholdScales (fun n => (fun k : ℕ => 1 / ((k : ℝ) + 1)) '' Set.Iic n) := by
  intro ε hε
  obtain ⟨k, hk⟩ := ((tendsto_order.mp tendsto_one_div_add_atTop_nhds_zero_nat).2 ε hε).exists
  refine ⟨1 / ((k : ℝ) + 1), by positivity, ?_⟩
  filter_upwards [eventually_ge_atTop k] with n hn
  exact ⟨_, ⟨k, hn, rfl⟩, le_rfl, hk⟩

/-! ## Adaptive readings on unrestricted streams

Input j represents amplitude 1/(j+1). The state may include the entire
public transcript and the time. Its update uses only the current response.
A private finite register may be revealed as part of that response.
-/

section
variable {S C : Type} (read : S → ℕ → C) (next : S → C → S)

/-- Equal transcripts must preserve convergence to zero on reciprocal inputs. -/
def DetectsDecay (s : S) : Prop :=
  ∀ (q : ℕ → S) (x y : ℕ → ℕ), q 0 = s →
    (∀ n, q (n+1) = next (q n) (read (q n) (x n))) →
    (∀ n, read (q n) (x n) = read (q n) (y n)) →
    (∀ b, ∃ m, ∀ n ≥ m, b ≤ x n) → ∀ b, ∃ m, ∀ n ≥ m, b ≤ y n

private theorem decay_step {s : S} (ok : DetectsDecay read next s) (j : ℕ) :
    DetectsDecay read next (next s (read s j)) := by
  intro q x y h0 hq he hx b
  have r := ok (fun n => Nat.casesOn n s q) (fun n => Nat.casesOn n j x)
    (fun n => Nat.casesOn n j y) rfl (fun n => by cases n with
      | zero => exact h0
      | succ n => exact hq n) (fun n => by cases n with
      | zero => rfl
      | succ n => exact he n) (by
        intro a
        obtain ⟨m, hm⟩ := hx a
        refine ⟨m+1, ?_⟩
        rintro (_ | n) h
        · omega
        · exact hm n (by omega)) b
  obtain ⟨m, hm⟩ := r
  exact ⟨m, fun n hn => hm (n+1) (by omega)⟩

/-- A finite block of indices at least d, with its final response
indistinguishable from the response to the fixed index b. -/
private def Hit (b d : ℕ) (s : S) : ℕ → Prop
  | 0 => ∃ j ≥ d, read s j = read s b
  | n+1 => ∃ j ≥ d, Hit b d (next s (read s j)) n

/-- If no range separated the fixed amplitude, repeatedly follow a shortest
block ending in a collision and raise the lower bound on input indices.
Changing the last index of each such block to b preserves every answer. -/
private theorem decay_trap {U : Set S} {b : ℕ}
    (closed : ∀ s ∈ U, ∀ j ≥ b, next s (read s j) ∈ U)
    (start : ∃ s ∈ U, DetectsDecay read next s) :
    ∃ s ∈ U, DetectsDecay read next s ∧
      ∃ d > b, ¬ ∃ n, Hit read next b d s n := by
  classical
  by_contra! bad
  let T := {s // s ∈ U ∧ DetectsDecay read next s}
  let P := T × ℕ
  let level (p : P) := b + 1 + p.2
  have ex (p : P) : ∃ n, Hit read next b (level p) p.1.val n :=
    (bad p.1.val p.1.property.1 p.1.property.2 (level p) (by unfold level; omega))
  let dist (p : P) := Nat.find (ex p)
  have advance (p : P) : ∃ (j : ℕ) (r : P), level p ≤ j ∧
      r.1.val = next p.1.val (read p.1.val j) ∧
      ((r.2 = p.2 + 1 ∧ read p.1.val j = read p.1.val b) ∨
       (r.2 = p.2 ∧ dist r < dist p)) := by
    have h : Hit read next b (level p) p.1.val (dist p) := Nat.find_spec (ex p)
    have extend (j : ℕ) (hj : level p ≤ j) :
        next p.1.val (read p.1.val j) ∈ U ∧
        DetectsDecay read next (next p.1.val (read p.1.val j)) :=
      ⟨closed _ p.1.property.1 _ (by unfold level at hj; omega),
       decay_step read next p.1.property.2 j⟩
    cases hd : dist p with
    | zero =>
      rw [hd, Hit] at h
      obtain ⟨j, hj, eq⟩ := h
      exact ⟨j, (⟨_, extend j hj⟩, p.2+1), hj, rfl, Or.inl ⟨rfl, eq⟩⟩
    | succ n =>
      rw [hd, Hit] at h
      obtain ⟨j, hj, h⟩ := h
      let r : P := (⟨_, extend j hj⟩, p.2)
      exact ⟨j, r, hj, rfl, Or.inr ⟨rfl, Nat.lt_succ_of_le (Nat.find_min' (ex r) h)⟩⟩
  choose val step rule using advance
  obtain ⟨s, hs, ok⟩ := start
  let path (n : ℕ) := Nat.rec (motive := fun _ => P) (⟨s, hs, ok⟩, 0) (fun _ p => step p) n
  let q (n : ℕ) := (path n).1.val
  let x (n : ℕ) := val (path n)
  let k (n : ℕ) := (path n).2
  let y (n : ℕ) := if k (n+1) = k n then x n else b
  have run (n : ℕ) : q (n+1) = next (q n) (read (q n) (x n)) := (rule (path n)).2.1
  have prop (n : ℕ) : (k (n+1) = k n + 1 ∧ read (q n) (x n) = read (q n) b) ∨
      (k (n+1) = k n ∧ dist (path (n+1)) < dist (path n)) := (rule (path n)).2.2
  have mono : Monotone k := monotone_nat_of_le_succ fun n => by
    rcases prop n with h | h <;> omega
  have up (n : ℕ) : ∃ m ≥ n, k (m+1) ≠ k m := by
    by_contra! h
    have drop (j : ℕ) : dist (path (n+j)) + j ≤ dist (path n) := by
      induction j with
      | zero => simp
      | succ j ih =>
        have a := ((prop (n+j)).resolve_left (by
          intro ht
          have := h (n+j) (by omega)
          omega)).2
        change dist (path (n+j+1)) + (j+1) ≤ dist (path n)
        omega
    have := drop (dist (path n)+1)
    omega
  have high (a : ℕ) : ∃ n, a ≤ k n := by
    induction a with
    | zero => exact ⟨0, Nat.zero_le _⟩
    | succ a ih =>
      obtain ⟨n, hn⟩ := ih
      obtain ⟨m, hm, ne⟩ := up n
      have := mono hm
      have hstep : k m ≤ k (m+1) := mono (Nat.le_succ m)
      exact ⟨m+1, by omega⟩
  have agree (n : ℕ) : read (q n) (x n) = read (q n) (y n) := by
    unfold y
    split
    · rfl
    · rename_i hne
      exact ((prop n).resolve_right (fun h => hne h.1)).2
  have nullX : ∀ a, ∃ m, ∀ n ≥ m, a ≤ x n := by
    intro a
    obtain ⟨m, hm⟩ := high a
    refine ⟨m, fun n hn => (hm.trans (mono hn)).trans ?_⟩
    exact (Nat.le_add_left _ _).trans (rule (path n)).1
  obtain ⟨n, hn⟩ := ok q x y rfl run agree nullX (b+1)
  obtain ⟨m, hm, ne⟩ := up n
  simpa [y, ne] using hn m hm

/-- For every k, a detector must keep k different answers available.
Once a range of small inputs is fixed, the previous separations persist
under all later inputs in that range. -/
theorem decay_requires_many_answers {s : S} (ok : DetectsDecay read next s) (k : ℕ) :
    ∃ (U : Set S) (b : ℕ) (L : Finset ℕ), L.card = k ∧
      (∃ t ∈ U, DetectsDecay read next t) ∧
      (∀ t ∈ U, ∀ j ≥ b, next t (read t j) ∈ U) ∧
      (∀ t ∈ U, Set.InjOn (read t) L) ∧
      (∀ t ∈ U, ∀ i ∈ L, ∀ j ≥ b, read t i ≠ read t j) := by
  induction k with
  | zero =>
    exact ⟨Set.univ, 0, ∅, rfl, ⟨s, Set.mem_univ _, ok⟩, fun _ _ _ _ => Set.mem_univ _,
      by simp, by simp⟩
  | succ k ih =>
    obtain ⟨U, b, L, size, start, closed, inj, sep⟩ := ih
    obtain ⟨t, ht, sound, d, hd, none⟩ := decay_trap read next closed start
    let V := {u | u ∈ U ∧ ¬∃ n, Hit read next b d u n}
    have hV : t ∈ V := ⟨ht, none⟩
    have fresh : b ∉ L := fun hb => sep t ht b hb b le_rfl rfl
    refine ⟨V, d, insert b L, by rw [Finset.card_insert_of_notMem fresh, size],
      ⟨t, hV, sound⟩, ?_, ?_, ?_⟩
    · intro u hu j hj
      refine ⟨closed u hu.1 j (hd.le.trans hj), ?_⟩
      rintro ⟨n, hit⟩
      exact hu.2 ⟨n+1, by rw [Hit]; exact ⟨j, hj, hit⟩⟩
    · intro u hu i hi j hj eq
      rw [Finset.mem_coe, Finset.mem_insert] at hi hj
      rcases hi with rfl | hi <;> rcases hj with rfl | hj
      · rfl
      · exact (sep u hu.1 _ hj _ le_rfl eq.symm).elim
      · exact (sep u hu.1 _ hi _ le_rfl eq).elim
      · exact inj u hu.1 hi hj eq
    · intro u hu i hi j hj eq
      rcases Finset.mem_insert.mp hi with rfl | hi
      · exact hu.2 ⟨0, by rw [Hit]; exact ⟨j, hj, eq.symm⟩⟩
      · exact sep u hu.1 i hi j (hd.le.trans hj) eq

/-- No uniformly finite response alphabet suffices, even with arbitrary
public feedback. This statement already holds for reciprocal amplitudes. -/
theorem finite_feedback_misses_decay [Fintype C] (s : S) : ¬ DetectsDecay read next s := by
  classical
  intro ok
  obtain ⟨_, _, L, size, ⟨t, ht, _⟩, _, inj, _⟩ :=
    decay_requires_many_answers read next ok (Fintype.card C + 1)
  have h := Finset.card_le_univ (L.image (read t))
  rw [Finset.card_image_iff.mpr (inj t ht), size] at h
  omega

/-- Even occasional late bottlenecks are impossible. The time-indexed
bound may count the response together with the next private state.
Any memory of earlier observations may remain in the state S. -/
theorem decay_budget_tends_to_infinity {s : S} (ok : DetectsDecay read next s)
    (clock : S → ℕ) (tick : ∀ t c, clock (next t c) = clock t + 1)
    (budget : ℕ → ℕ) (cap : ∀ t (L : Finset ℕ), Set.InjOn (read t) L →
      L.card ≤ budget (clock t)) :
    Tendsto budget atTop atTop := by
  refine tendsto_atTop.2 fun k => ?_
  obtain ⟨U, b, L, size, ⟨t, ht, _⟩, closed, inj, _⟩ := decay_requires_many_answers read next ok k
  have later (m : ℕ) : ∃ u ∈ U, clock u = clock t + m := by
    induction m with
    | zero => exact ⟨t, ht, rfl⟩
    | succ m ih =>
      obtain ⟨u, hu, htime⟩ := ih
      exact ⟨_, closed u hu b le_rfl, by rw [tick, htime, Nat.add_assoc]⟩
  filter_upwards [eventually_ge_atTop (clock t)] with n hn
  obtain ⟨u, hu, he⟩ := later (n - clock t)
  rw [Nat.add_sub_of_le hn] at he
  simpa only [size, he] using cap u L (inj u hu)

end
/-- Reciprocal test tapes require no relation between successive stages. -/
def reciprocal42Tape (x : ℕ → ℕ) : CondensedGR42Tape :=
  ⟨fun n _ => 1 / ((x n : ℝ) + 1), 1, 0, 4, by norm_num⟩

theorem reciprocal42_stationary_iff (x : ℕ → ℕ) :
    condensedGRFinish42Family.stationary (reciprocal42Tape x) ↔
      ∀ b, ∃ m, ∀ n ≥ m, b ≤ x n := by
  rw [condensedGRFinish42_stationary_iff, tendsto_pi_nhds]
  constructor
  · intro h b
    have ht : Tendsto (fun n => 1 / ((x n : ℝ) + 1)) atTop (𝓝 0) := h 0
    obtain ⟨m, hm⟩ := eventually_atTop.mp
      ((tendsto_order.mp ht).2 (1 / ((b : ℝ) + 1)) (by positivity))
    refine ⟨m, fun n hn => le_of_not_gt fun hlt => ?_⟩
    exact (hm n hn).not_ge (one_div_le_one_div_of_le (by positivity)
      (add_le_add_left (Nat.cast_le.mpr hlt.le) _))
  · intro h _
    exact tendsto_one_div_add_atTop_nhds_zero_nat.comp
      (show Tendsto x atTop atTop from tendsto_atTop.2 fun b => eventually_atTop.2 (h b))

/-- An adaptive measurement of the current reciprocal index has two
indistinguishable runs, one stationary and one not. This concerns all
tapes, not just those already admitted by the issuance test. -/
theorem finite_feedback_misses42_stationarity {S C : Type} [Fintype C]
    (read : S → ℕ → C) (next : S → C → S) (s : S) :
    ∃ (q : ℕ → S) (x y : ℕ → ℕ), q 0 = s ∧
      (∀ n, q (n+1) = next (q n) (read (q n) (x n))) ∧
      (∀ n, read (q n) (x n) = read (q n) (y n)) ∧
      condensedGRFinish42Family.stationary (reciprocal42Tape x) ∧
      ¬ condensedGRFinish42Family.stationary (reciprocal42Tape y) := by
  by_contra h
  apply finite_feedback_misses_decay read next s
  intro q x y hs hq he hx
  apply (reciprocal42_stationary_iff y).mp
  exact by_contra fun hy => h ⟨q, x, y, hs, hq, he, (reciprocal42_stationary_iff x).mpr hx, hy⟩

/-! ## A one-bit output with growing private memory

Block j covers times [2^j,2^(j+1)). Its comparisons are nested, so
the length of the initial segment of successes suffices. Freeze this
counter during the next block and use a second one for new samples.
Time zero is irrelevant to the limit.
-/

/-- One delayed bit at each time. t.seq uses the sup norm on all 42 entries. -/
def delayed42Bit (L : ℕ → ℕ) (t : CondensedGR42Tape) (n : ℕ) : Prop :=
  let i := Nat.log 2 n
  let k := n - 2^i
  0 < i ∧ k < L (i-1) ∧
    ∀ m : ℕ, 2^(i-1) ≤ m → m < 2^i → ‖t.seq m‖ ≤ 1 / ((k : ℝ) + 1)

/-- Every requested comparison of a completed block has its own
transmission time. L j may grow arbitrarily slowly. -/
theorem delayed42Bit_at (L : ℕ → ℕ) (t : CondensedGR42Tape) (j k : ℕ)
    (size : L j ≤ j+1) (hk : k < L j) :
    delayed42Bit L t (2^(j+1) + k) ↔
      ∀ m : ℕ, 2^j ≤ m → m < 2^(j+1) → ‖t.seq m‖ ≤ 1 / ((k : ℝ) + 1) := by
  have h₁ : j+1 ≤ Nat.log 2 (2^(j+1) + k) :=
    Nat.le_log_of_pow_le (by decide) (Nat.le_add_right _ _)
  have h₂ : Nat.log 2 (2^(j+1) + k) < j+1+1 := by
    rw [Nat.log_lt_iff_lt_pow (by decide) (by positivity), pow_succ 2 (j+1)]
    have := Nat.lt_two_pow_self (n := j+1)
    omega
  have he : Nat.log 2 (2^(j+1) + k) = j+1 := by omega
  simp only [delayed42Bit, he, Nat.add_sub_cancel_left, Nat.add_sub_cancel,
    Nat.succ_pos, hk, true_and]

/-- A complete transcript of the delayed bits detects stationarity.
No rate for a convergent input or terminal decision time is required. -/
theorem delayed42_stationary_iff (L : ℕ → ℕ) (size : ∀ j, L j ≤ j+1)
    (grows : Tendsto L atTop atTop) (t : CondensedGR42Tape) :
    condensedGRFinish42Family.stationary t ↔
      ∀ k : ℕ, ∀ᶠ j in atTop, delayed42Bit L t (2^(j+1) + k) := by
  rw [condensedGRFinish42_stationary_iff, tendsto_zero_iff_norm_tendsto_zero]
  constructor
  · intro hz k
    obtain ⟨m, hm⟩ := eventually_atTop.mp
      ((tendsto_order.mp hz).2 (1 / ((k : ℝ) + 1)) (by positivity))
    filter_upwards [eventually_ge_atTop m, grows.eventually (eventually_gt_atTop k)] with j hj hk
    rw [delayed42Bit_at L t j k (size j) hk]
    exact fun n hn _ => (hm n (hj.trans (Nat.lt_two_pow_self.le.trans hn))).le
  · intro h
    refine tendsto_order.mpr ⟨fun a ha => Eventually.of_forall fun _ =>
      ha.trans_le (norm_nonneg _), ?_⟩
    intro ε hε
    obtain ⟨k, hk⟩ := ((tendsto_order.mp tendsto_one_div_add_atTop_nhds_zero_nat).2 ε hε).exists
    obtain ⟨J, hJ⟩ := eventually_atTop.mp ((h k).and (grows.eventually (eventually_gt_atTop k)))
    filter_upwards [eventually_ge_atTop (2^J)] with n hn
    obtain ⟨hbit, hlen⟩ := hJ (Nat.log 2 n) (Nat.le_log_of_pow_le (by decide) hn)
    rw [delayed42Bit_at L t _ k (size _) hlen] at hbit
    exact (hbit n (Nat.pow_log_le_self _ (ne_of_gt (lt_of_lt_of_le (by positivity) hn)))
      (Nat.lt_pow_succ_log_self (by decide) _)).trans_lt hk

/-- The number of successful nested comparisons on one sample, capped at L.
Zero means that even the first comparison failed, or no tests were made. -/
def passCount42 (L : ℕ) (v : Fin 42 → ℝ) : ℕ := by
  classical
  exact Nat.findGreatest (fun r => r = 0 ∨ ‖v‖ ≤ 1 / (r : ℝ)) L

private theorem passCount42_spec (L k : ℕ) (hk : k < L) (v : Fin 42 → ℝ) :
    k < passCount42 L v ↔ ‖v‖ ≤ 1 / ((k : ℝ) + 1) := by
  classical
  let P (r : ℕ) := r = 0 ∨ ‖v‖ ≤ 1 / (r : ℝ)
  change k < Nat.findGreatest P L ↔ _
  constructor
  · intro h
    have hp : P (Nat.findGreatest P L) := Nat.findGreatest_spec (Nat.zero_le L) (Or.inl rfl)
    exact (hp.resolve_left (by omega)).trans (one_div_le_one_div_of_le
      (by positivity) (by exact_mod_cast h))
  · intro h
    exact Nat.le_findGreatest (P := P) (m := k+1) hk
      (Or.inr (by simpa only [Nat.cast_add, Nat.cast_one] using h))

/-- One running register, starting at time a. Only its previous state and
the current sample enter the update. -/
def blockRegister42 (t : CondensedGR42Tape) (a L : ℕ) : ℕ → ℕ
  | 0 => L
  | n+1 => min (blockRegister42 t a L n) (passCount42 L (t.seq (a+n)))

theorem blockRegister42_le (t : CondensedGR42Tape) (a L n : ℕ) :
    blockRegister42 t a L n ≤ L := by
  induction n with
  | zero => exact le_rfl
  | succ n ih => exact (min_le_left _ _).trans ih

private theorem register_spec (t : CondensedGR42Tape) (a L k : ℕ) (hk : k < L) (n : ℕ) :
    k < blockRegister42 t a L n ↔
      ∀ m, a ≤ m → m < a+n → ‖t.seq m‖ ≤ 1 / ((k : ℝ) + 1) := by
  induction n with
  | zero => exact ⟨fun _ _ _ _ => by omega, fun _ => hk⟩
  | succ n ih =>
    rw [blockRegister42, lt_min_iff, ih, passCount42_spec L k hk]
    constructor
    · rintro ⟨past, last⟩ m hm hm'
      by_cases he : m = a+n
      · exact he.symm ▸ last
      · exact past m hm (by omega)
    · intro h
      exact ⟨fun m hm hm' => h m hm (by omega), h _ (by omega) (by omega)⟩

/-- The previous frozen counter supplies each scheduled bit without
rereading old samples. During transmission the other register accumulates
the current block with the same update. -/
theorem delayed42Bit_from_register (L : ℕ → ℕ) (t : CondensedGR42Tape) (j k : ℕ)
    (size : L j ≤ j+1) (hk : k < L j) :
    delayed42Bit L t (2^(j+1) + k) ↔ k < blockRegister42 t (2^j) (L j) (2^j) := by
  rw [delayed42Bit_at L t j k size hk, register_spec _ _ _ k hk, pow_succ 2 j, Nat.mul_two]

end

end D0.Condensed
