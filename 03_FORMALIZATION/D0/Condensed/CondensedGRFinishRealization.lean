import Mathlib.Analysis.SpecialFunctions.Pow.Real
import D0.Condensed.SectionResidual
import D0.Condensed.TwoVerifierReproducibilityDescent

/-!
# Track 33B. Four scalar tests and a decaying error in an abstract family

This example supplies `Admission`, `Limits` and a `RowReadout` to
`D0.Condensed.SectionOperator.sameFamily_of_row_error`. The result concerns
`CoreFamily (Fin 4) (Fin 4)` with the following choices.

* The field has an arbitrary four-component vector. Solving means that it vanishes.
  A prescribed Kottler scalar controls the separate `curved` predicate. The three
  parameters are copied across `tends` and never constrain the vector.
* Issuance requires every coordinate to meet a stage-dependent threshold.
  Each test selects a budget for the same fixed counts. Neither independence
  of observers nor a descent of data along a cover is used.
* The paid functional is the pull at unit gain plus an error on one extra
  coordinate. The error vanishes on the image of the lift. Its full norm is
  controlled using a one-coordinate witness at each stage and a geometric tail.

No metric or Einstein tensor is constructed here. A physical identification of
the readings, equations, work and limits with the reviewed family remains open.
-/

namespace D0.Condensed

open Filter Topology D0.GRClosure D0.Condensed.SectionOperator

noncomputable section

/-! ## Scalar formulas and independent data -/

/-- The Kottler lapse formula, used on positive radii. -/
def kottlerLapse (M Λ r : ℝ) : ℝ :=
  1 - 2 * M / r - (Λ / 3) * r ^ 2

/-- Prescribed radial derivative expression. The identity below is algebraic. -/
def kottlerLapseDeriv (M Λ r : ℝ) : ℝ :=
  2 * M / r ^ 2 - (2 * Λ / 3) * r

/-- The Kottler Kretschmann formula supplied as a scalar function of the parameters. -/
def kottlerKretschmann (M Λ r : ℝ) : ℝ :=
  48 * M ^ 2 / r ^ 6 + (8 / 3 : ℝ) * Λ ^ 2

/-- The scalar identity uses neither mass positivity nor a nonzero lapse. -/
theorem kottler_radial_identity (M Λ r : ℝ) (hr : r ≠ 0) :
    r * kottlerLapseDeriv M Λ r + kottlerLapse M Λ r - 1 + Λ * r ^ 2 = 0 := by
  unfold kottlerLapseDeriv kottlerLapse
  field_simp [hr]
  ring

/-- At a nonzero radius either parameter can supply strict positivity. -/
theorem kottlerKretschmann_pos_iff (M Λ r : ℝ) (hr : r ≠ 0) :
    0 < kottlerKretschmann M Λ r ↔ M ≠ 0 ∨ Λ ≠ 0 := by
  unfold kottlerKretschmann
  constructor
  · intro h
    by_contra! hzero
    simp [hzero.1, hzero.2] at h
  · rintro (h | h) <;> positivity

/-- A sufficient specialization combining the radial identity and scalar positivity. -/
theorem kottler_vacuum_exact_and_curved (M Λ r : ℝ) (hM : 0 < M) (hr : 0 < r) :
    r * kottlerLapseDeriv M Λ r + kottlerLapse M Λ r - 1 + Λ * r ^ 2 = 0 ∧
    0 < kottlerKretschmann M Λ r := by
  exact ⟨kottler_radial_identity M Λ r hr.ne',
    (kottlerKretschmann_pos_iff M Λ r hr.ne').mpr (.inl hM.ne')⟩

/-- A parameter tuple and an independently specified test vector. -/
structure Curved4DEinsteinState where
  M : ℝ
  Λ : ℝ
  r : ℝ
  hr : 0 < r
  defect : Fin 4 → ℝ

/-- Any sequence of test vectors with a fixed tuple of parameters. -/
structure CondensedGRTape where
  seq : ℕ → (Fin 4 → ℝ)
  M : ℝ
  Λ : ℝ
  r : ℝ
  hr : 0 < r

/-! ## Coordinate thresholds encoded as finite readings -/

/-- The real inequality chooses budget 1 or 0 for counts 1 and 0. This tests
the supplied value directly, without constructing two measurement records. -/
noncomputable def twoVerifierDirReading (t : CondensedGRTape) (n : ℕ) (μ : Fin 4) : FiniteReading :=
  by
    classical
    exact if |t.seq n μ| ≤ 1 / ((n : ℝ) + 1)
      then twoVerifierCountReading 1 0 1
      else twoVerifierCountReading 1 0 0

theorem twoVerifierDirReading_possible_iff (t : CondensedGRTape) (n : ℕ) (μ : Fin 4) :
    (twoVerifierDirReading t n μ).possible ↔ |t.seq n μ| ≤ 1 / ((n : ℝ) + 1) := by
  unfold twoVerifierDirReading
  classical
  split_ifs with h
  · rw [← two_verifier_count_iff_finiteReading]
    exact ⟨fun _ => h, fun _ => by omega⟩
  · rw [← two_verifier_count_iff_finiteReading]
    exact ⟨fun hc => by omega, fun hle => absurd hle h⟩

theorem twoVerifierDirReading_bound_iff (t : CondensedGRTape) (n : ℕ) (μ : Fin 4) :
    (twoVerifierDirReading t n μ).bound ↔ |t.seq n μ| ≤ 1 / ((n : ℝ) + 1) := by
  rw [← finiteReading_possible_iff_bound]
  exact twoVerifierDirReading_possible_iff t n μ

/-- Distinct coordinates can give different outcomes. At stage zero the threshold
is one, so both coordinates in this example pass. -/
theorem directional_questions_separate_components (n : ℕ) (hn : 1 ≤ n) :
    let t : CondensedGRTape :=
      ⟨fun _ μ => if μ = 0 then 1 else 0, 1, 0, 4, by norm_num⟩
    (twoVerifierDirReading t n 1).possible ∧ ¬ (twoVerifierDirReading t n 0).possible := by
  intro t
  rw [twoVerifierDirReading_possible_iff, twoVerifierDirReading_possible_iff]
  have hpos : (0 : ℝ) ≤ 1 / ((n : ℝ) + 1) := by positivity
  have hlt : 1 / ((n : ℝ) + 1) < 1 := by
    rw [div_lt_one (by positivity)]
    have hn1 : (1 : ℝ) ≤ (n : ℝ) := Nat.one_le_cast.mpr hn
    linarith
  refine ⟨?_, ?_⟩
  · simp [t]; positivity
  · simp [t]
    have hinv : ((n : ℝ) + 1)⁻¹ = 1 / ((n : ℝ) + 1) := (one_div _).symm
    linarith

/-! ## The stage and its error on the extra coordinate -/

/-- Projection onto the first factor. -/
def proj4D : ((Fin 4 → ℝ) × ℝ) →L[ℝ] (Fin 4 → ℝ) :=
  ContinuousLinearMap.fst ℝ (Fin 4 → ℝ) ℝ

/-- Right-inverse lift `W → V` (`w ↦ (w, 0)`) with operator norm `≤ 1`. -/
def lift4D : (Fin 4 → ℝ) →L[ℝ] ((Fin 4 → ℝ) × ℝ) :=
  ContinuousLinearMap.inl ℝ (Fin 4 → ℝ) ℝ

/-- Apparatus leakage channel `(w, u) ↦ (1/2)^n * u` (strictly non-zero at every finite stage `n`). -/
def leakage4D (n : ℕ) : ((Fin 4 → ℝ) × ℝ) →L[ℝ] ℝ :=
  ((1 / 2 : ℝ) ^ n) • ContinuousLinearMap.snd ℝ (Fin 4 → ℝ) ℝ

/-- Pair a given vector with a test direction. -/
def einsteinSource4D (e : Fin 4 → ℝ) : (Fin 4 → ℝ) →L[ℝ] ℝ :=
  ∑ μ : Fin 4, (e μ) • ContinuousLinearMap.proj (R := ℝ) (φ := fun _ : Fin 4 => ℝ) μ

lemma einsteinSource4D_apply (e w : Fin 4 → ℝ) :
    einsteinSource4D e w = ∑ μ : Fin 4, e μ * w μ := by
  simp [einsteinSource4D]

lemma einsteinSource4D_norm_le (e : Fin 4 → ℝ) :
    ‖einsteinSource4D e‖ ≤ 4 * ‖e‖ := by
  refine ContinuousLinearMap.opNorm_le_bound _ (by positivity) fun w => ?_
  rw [einsteinSource4D_apply, Real.norm_eq_abs]
  calc |∑ μ : Fin 4, e μ * w μ|
      ≤ ∑ μ : Fin 4, |e μ * w μ| := Finset.abs_sum_le_sum_abs _ _
    _ = ∑ μ : Fin 4, |e μ| * |w μ| := by simp [abs_mul]
    _ ≤ ∑ _μ : Fin 4, ‖e‖ * ‖w‖ := by
        refine Finset.sum_le_sum fun μ _ => ?_
        exact mul_le_mul (norm_le_pi_norm e μ) (norm_le_pi_norm w μ) (abs_nonneg _) (norm_nonneg _)
    _ = 4 * ‖e‖ * ‖w‖ := by simp [mul_assoc]

lemma abs_le_einsteinSource4D_norm (e : Fin 4 → ℝ) (μ : Fin 4) :
    |e μ| ≤ ‖einsteinSource4D e‖ := by
  let u : Fin 4 → ℝ := fun ν => if ν = μ then 1 else 0
  have hu_norm : ‖u‖ ≤ 1 := by
    rw [pi_norm_le_iff_of_nonneg zero_le_one]
    intro ν
    by_cases h : ν = μ <;> simp [u, h]
  have heval : einsteinSource4D e u = e μ := by
    rw [einsteinSource4D_apply]
    rw [Finset.sum_eq_single μ]
    · simp [u]
    · intro ν _ hne; simp [u, hne]
    · intro h; exact absurd (Finset.mem_univ μ) h
  calc |e μ| = ‖einsteinSource4D e u‖ := by rw [heval, Real.norm_eq_abs]
    _ ≤ ‖einsteinSource4D e‖ * ‖u‖ := (einsteinSource4D e).le_opNorm u
    _ ≤ ‖einsteinSource4D e‖ * 1 :=
        mul_le_mul_of_nonneg_left hu_norm (norm_nonneg _)
    _ = ‖einsteinSource4D e‖ := mul_one _

/-- Unit gain and an additive error are part of the definition. -/
def condensedGRStage (t : CondensedGRTape) (n : ℕ) : Stage where
  V := (Fin 4 → ℝ) × ℝ
  W := Fin 4 → ℝ
  paid := (einsteinSource4D (t.seq n)).comp proj4D + leakage4D n
  source := einsteinSource4D (t.seq n)
  gain := 1
  project := proj4D
  lift := lift4D

lemma leakage4D_apply (n : ℕ) (v : (Fin 4 → ℝ) × ℝ) :
    leakage4D n v = (1 / 2 : ℝ) ^ n * v.2 := rfl

lemma condensedGRStage_sub_eq (t : CondensedGRTape) (n : ℕ) :
    (condensedGRStage t n).normalized - (condensedGRStage t n).pull = leakage4D n := by
  ext v
  change (1 : ℝ)⁻¹ * (einsteinSource4D (t.seq n) v.1 + (1 / 2 : ℝ) ^ n * v.2) -
      einsteinSource4D (t.seq n) v.1 = (1 / 2 : ℝ) ^ n * v.2
  ring

/-- At every finite stage the error on the extra unit direction is positive. -/
theorem condensedGRStage_nonzero_leakage (t : CondensedGRTape) (n : ℕ) :
    ((condensedGRStage t n).normalized - (condensedGRStage t n).pull) (0, 1) = (1 / 2 : ℝ) ^ n := by
  rw [condensedGRStage_sub_eq]
  change (1 / 2 : ℝ) ^ n * 1 = (1 / 2 : ℝ) ^ n
  ring

/-- All lifted directions are blind to the error, even at finite stages. -/
theorem condensedGRStage_error_on_lift (t : CondensedGRTape) (n : ℕ) (w : Fin 4 → ℝ) :
    ((condensedGRStage t n).normalized - (condensedGRStage t n).pull) (lift4D w) = 0 := by
  rw [condensedGRStage_sub_eq]
  change (1 / 2 : ℝ) ^ n * 0 = 0
  exact mul_zero _

/-- For each unit vector `v` the witness is supported at most at `n`, the first
index outside `range n`. The budget is one. The exponent `1/2` is a choice. -/
noncomputable def condensedGR_rowReadout (t : CondensedGRTape) (n : ℕ) :
    RowReadout (condensedGRStage t n) (1 / 2 : ℝ) where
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
        by_cases h : j = n
        · simp [h]
        · simp [h]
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
      rw [hsum_zero, htsum, sub_zero, condensedGRStage_sub_eq]
      exact le_rfl

/-! ## A family with four coordinates, a single copy and repeated sign tests -/

/-- All tapes are lift candidates. Parameter equality is required in `tends`,
whereas issuance, the stage functionals and the equations ignore the parameters. -/
noncomputable def condensedGRFinishFamily : CoreFamily (Fin 4) (Fin 4) where
  Tape := CondensedGRTape
  Field := Curved4DEinsteinState
  Reading := FiniteReading
  readingPossible := FiniteReading.possible
  readingBound := FiniteReading.bound
  readingEquiv := finiteReading_possible_iff_bound
  issued := fun t => ∀ n : ℕ, ∀ μ : Fin 4, (twoVerifierDirReading t n μ).possible
  liftCandidate := fun _ => True
  tends := fun t x =>
    Tendsto t.seq atTop (𝓝 x.defect) ∧ t.M = x.M ∧ t.Λ = x.Λ ∧ t.r = x.r
  curved := fun x => 0 < kottlerKretschmann x.M x.Λ x.r
  equation := fun x μ => x.defect μ = 0
  extraCopies := fun _ _ => 0
  question := fun t n _ μ _ => twoVerifierDirReading t n μ
  stage := condensedGRStage

theorem condensedGRFinish_solves_iff (x : Curved4DEinsteinState) :
    condensedGRFinishFamily.solves x ↔ x.defect = 0 :=
  ⟨fun h => funext fun μ => h μ, fun h μ => congrFun h μ⟩

theorem condensedGRFinish_questions_ignore_sign (t : CondensedGRTape) (n : ℕ) (μ : Fin 4) :
    condensedGRFinishFamily.question t n ⟨0, by omega⟩ μ true =
      condensedGRFinishFamily.question t n ⟨0, by omega⟩ μ false := rfl

theorem condensedGRFinish_issued_iff (t : CondensedGRTape) :
    condensedGRFinishFamily.issued t ↔ ∀ n μ, |t.seq n μ| ≤ 1 / ((n : ℝ) + 1) :=
  ⟨fun h n μ => (twoVerifierDirReading_possible_iff t n μ).mp (h n μ),
   fun h n μ => (twoVerifierDirReading_possible_iff t n μ).mpr (h n μ)⟩

theorem condensedGRFinish_admission : condensedGRFinishFamily.Admission := by
  refine ⟨?_, ?_⟩
  · intro t ht n _ μ _
    exact ht n μ
  · intro t _ htest n μ
    exact htest n ⟨0, by omega⟩ μ false

private lemma norm_lift4D_le : ‖lift4D‖ ≤ 1 := by
  refine ContinuousLinearMap.opNorm_le_bound _ zero_le_one fun w => ?_
  simp [lift4D, Prod.norm_def]

private lemma condensedGR_small_pull (t : CondensedGRTape)
    (hnorm0 : Tendsto (fun n => ‖t.seq n‖) atTop (𝓝 0)) :
    condensedGRFinishFamily.small t (fun n => (condensedGRFinishFamily.stage t n).pull) := by
  unfold CoreFamily.small
  have hlift_le := norm_lift4D_le
  have hproj_le : ‖proj4D‖ ≤ 1 := by
    refine ContinuousLinearMap.opNorm_le_bound _ zero_le_one fun v => ?_
    simpa [proj4D] using norm_fst_le v
  have hbound : ∀ n : ℕ,
      (1 + ‖(condensedGRFinishFamily.stage t n).lift‖) *
        ‖(condensedGRFinishFamily.stage t n).pull‖ ≤ 8 * ‖t.seq n‖ := fun n => by
    have hpull : ‖(condensedGRFinishFamily.stage t n).pull‖ ≤ 4 * ‖t.seq n‖ := by
      change ‖(einsteinSource4D (t.seq n)).comp proj4D‖ ≤ 4 * ‖t.seq n‖
      calc ‖(einsteinSource4D (t.seq n)).comp proj4D‖
          ≤ ‖einsteinSource4D (t.seq n)‖ * ‖proj4D‖ := ContinuousLinearMap.opNorm_comp_le _ _
        _ ≤ (4 * ‖t.seq n‖) * 1 :=
            mul_le_mul (einsteinSource4D_norm_le _) hproj_le (norm_nonneg _) (by positivity)
        _ = 4 * ‖t.seq n‖ := mul_one _
    have hl : 1 + ‖(condensedGRFinishFamily.stage t n).lift‖ ≤ 2 := by
      change 1 + ‖lift4D‖ ≤ 2
      linarith
    calc (1 + ‖(condensedGRFinishFamily.stage t n).lift‖) *
          ‖(condensedGRFinishFamily.stage t n).pull‖
        ≤ 2 * (4 * ‖t.seq n‖) := mul_le_mul hl hpull (norm_nonneg _) (by positivity)
      _ = 8 * ‖t.seq n‖ := by ring
  refine squeeze_zero (fun n => by positivity) hbound ?_
  simpa only [mul_zero] using hnorm0.const_mul (8 : ℝ)

private lemma condensedGR_seq_zero (t : CondensedGRTape)
    (hsrc : Tendsto (fun n => ‖(condensedGRFinishFamily.stage t n).source‖) atTop (𝓝 0)) :
    Tendsto t.seq atTop (𝓝 0) := by
  rw [tendsto_zero_iff_norm_tendsto_zero]
  refine squeeze_zero (fun _ => norm_nonneg _) (fun n => ?_) hsrc
  rw [pi_norm_le_iff_of_nonneg (norm_nonneg _)]
  intro μ
  exact abs_le_einsteinSource4D_norm (t.seq n) μ

theorem condensedGRFinish_limits : condensedGRFinishFamily.Limits := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · -- Only scalar positivity and a zero vector are needed. Here 9 M² Λ = 27/10
    -- and the lapse at r = 4 is -11/10. No horizon claim follows.
    let xKottler : Curved4DEinsteinState := ⟨1, 3 / 10, 4, by norm_num, 0⟩
    refine ⟨xKottler, ?_, fun _ => rfl⟩
    exact (kottler_vacuum_exact_and_curved 1 (3 / 10) 4 (by norm_num) (by norm_num)).2
  · -- The radial identity still holds for this tuple. The vector was chosen separately.
    let eOff : Fin 4 → ℝ := fun μ => if μ = 0 then 1 else 0
    let tOff : CondensedGRTape := ⟨fun _ => eOff, 1, 0, 4, by norm_num⟩
    let xOff : Curved4DEinsteinState := ⟨1, 0, 4, by norm_num, eOff⟩
    refine ⟨tOff, xOff, ⟨tendsto_const_nhds, rfl, rfl, rfl⟩, ?_⟩
    rw [condensedGRFinish_solves_iff]
    intro hzero
    simpa [xOff, eOff] using congrFun hzero 0
  · -- Coordinate thresholds imply decay of the weighted pull.
    intro t htest
    have hcomp_le : ∀ n : ℕ, ∀ μ : Fin 4, |t.seq n μ| ≤ 1 / ((n : ℝ) + 1) := fun n μ =>
      (twoVerifierDirReading_bound_iff t n μ).mp (htest n ⟨0, by omega⟩ μ false)
    have hnorm_le : ∀ n : ℕ, ‖t.seq n‖ ≤ 1 / ((n : ℝ) + 1) := fun n => by
      rw [pi_norm_le_iff_of_nonneg (by positivity)]
      intro μ
      simpa [Real.norm_eq_abs] using hcomp_le n μ
    have hnorm0 : Tendsto (fun n : ℕ => ‖t.seq n‖) atTop (𝓝 0) :=
      squeeze_zero (fun _ => norm_nonneg _) hnorm_le tendsto_one_div_add_atTop_nhds_zero_nat
    exact condensedGR_small_pull t hnorm0
  · -- Source decay forces any limiting vector to vanish.
    intro t x ⟨htx, _, _, _⟩ hsrc
    exact (condensedGRFinish_solves_iff x).mpr
      (tendsto_nhds_unique htx (condensedGR_seq_zero t hsrc))
  · -- For any zero vector, copy all parameters and saturate every threshold.
    intro x hsol
    have hx0 := (condensedGRFinish_solves_iff x).mp hsol
    let t : CondensedGRTape :=
      ⟨fun n _ => 1 / ((n : ℝ) + 1), x.M, x.Λ, x.r, x.hr⟩
    have ht0 : Tendsto t.seq atTop (𝓝 0) := by
      rw [tendsto_pi_nhds]
      intro _
      exact tendsto_one_div_add_atTop_nhds_zero_nat
    refine ⟨t, trivial, ⟨hx0 ▸ ht0, rfl, rfl, rfl⟩, fun n _ μ _ => ?_⟩
    change (twoVerifierDirReading t n μ).bound
    rw [twoVerifierDirReading_bound_iff]
    change |1 / ((n : ℝ) + 1)| ≤ 1 / ((n : ℝ) + 1)
    rw [abs_of_nonneg (by positivity)]

private lemma condensedGR_rowError_rate (t : CondensedGRTape) :
    Tendsto (fun n => (1 + ‖(condensedGRFinishFamily.stage t n).lift‖) *
      ((condensedGR_rowReadout t n).tail * (condensedGR_rowReadout t n).budget ^ (1 / 2 : ℝ)⁻¹))
      atTop (𝓝 0) := by
  have hlift_le := norm_lift4D_le
  have hl : 1 + ‖lift4D‖ ≤ 2 := by linarith
  have hbound : ∀ n : ℕ,
      (1 + ‖(condensedGRFinishFamily.stage t n).lift‖) *
        ((condensedGR_rowReadout t n).tail * (condensedGR_rowReadout t n).budget ^ (1 / 2 : ℝ)⁻¹) ≤
      2 * (1 / 2 : ℝ) ^ n := fun n => by
    simp only [condensedGRFinishFamily, condensedGRStage, condensedGR_rowReadout, Real.one_rpow, mul_one]
    exact mul_le_mul_of_nonneg_right hl (by positivity)
  refine squeeze_zero (fun n => by
    simp only [condensedGR_rowReadout, Real.one_rpow, mul_one]
    positivity) hbound ?_
  simpa only [mul_zero] using
    (tendsto_pow_atTop_nhds_zero_of_lt_one (r := (1 / 2 : ℝ)) (by norm_num) (by norm_num)).const_mul 2

/-- The abstract conclusion follows for the definitions above. The row estimate
supplies `Work`, with admission and both limit directions proved separately. -/
theorem condensedGRFinish_realization : condensedGRFinishFamily.Conclusion :=
  sameFamily_of_row_error
    (p := (1 / 2 : ℝ)) (by norm_num) (by norm_num)
    condensedGRFinish_limits condensedGRFinish_admission
    (fun _ _ => zero_lt_one)
    (fun _ _ _ => rfl)
    condensedGR_rowReadout
    condensedGR_rowError_rate

/-! ## Controls on the predicates of this family -/

/-- For this family stationarity requires precisely convergence of the supplied
vectors to zero. No condition on the three scalar parameters enters this test. -/
theorem condensedGRFinish_stationary_iff (t : CondensedGRTape) :
    condensedGRFinishFamily.stationary t ↔ Tendsto t.seq atTop (𝓝 0) := by
  have hwork : condensedGRFinishFamily.Work :=
    work_of_row_error (p := (1 / 2 : ℝ)) (by norm_num) (by norm_num)
      (fun _ _ => zero_lt_one) (fun _ _ _ => rfl) condensedGR_rowReadout condensedGR_rowError_rate
  constructor
  · intro hs
    exact condensedGR_seq_zero t (condensedGRFinishFamily.recoverSource hwork t hs)
  · intro hzero
    exact (condensedGRFinishFamily.transfer hwork t).mpr
      (condensedGR_small_pull t (tendsto_zero_iff_norm_tendsto_zero.mp hzero))

/-- A single early outlier prevents issuance, although all later vectors vanish.
Thus the every-stage bound is stronger than stationarity for a given tape. -/
theorem condensedGRFinish_stationary_not_issued :
    ∃ t, condensedGRFinishFamily.stationary t ∧ ¬ condensedGRFinishFamily.issued t := by
  let t : CondensedGRTape :=
    ⟨fun n => if n = 0 then (fun _ => 2) else 0, 1, 0, 4, by norm_num⟩
  refine ⟨t, (condensedGRFinish_stationary_iff t).mpr ?_, ?_⟩
  · refine tendsto_const_nhds.congr' ?_
    filter_upwards [eventually_gt_atTop (0 : ℕ)] with n hn
    simp [t, hn.ne']
  · intro h
    have hbad := (condensedGRFinish_issued_iff t).mp h 0 0
    norm_num [t] at hbad

/-- A constant vector with first entry one fails that coordinate's reading
from stage one onward. Its nonzero limit also rules out stationarity. -/
theorem offShell_kottler_defect_rejected_by_two_verifiers (n : ℕ) (hn : 1 ≤ n) :
    let tOff : CondensedGRTape := ⟨fun _ μ => if μ = 0 then 1 else 0, 1, 0, 4, by norm_num⟩
    ¬ (twoVerifierDirReading tOff n 0).possible ∧
    ¬ condensedGRFinishFamily.issued tOff ∧
    ¬ condensedGRFinishFamily.stationary tOff := by
  intro tOff
  have hfail : ¬ (twoVerifierDirReading tOff n 0).possible :=
    (directional_questions_separate_components n hn).2
  have hniss : ¬ condensedGRFinishFamily.issued tOff := fun hiss => hfail (hiss n 0)
  have hnstat : ¬ condensedGRFinishFamily.stationary tOff := by
    intro hstat
    have hzero := (condensedGRFinish_stationary_iff tOff).mp hstat
    have hconst : Tendsto tOff.seq atTop (𝓝 (tOff.seq 0)) := tendsto_const_nhds
    have hbad := congrFun (tendsto_nhds_unique hconst hzero) 0
    simp [tOff] at hbad
  exact ⟨hfail, hniss, hnstat⟩

/-- A constant positive scalar error cannot meet the weighted limit for this
fixed lift. This is a scalar test, without a second family of stages. -/
theorem constant_leakage_breaks_small_work (c : ℝ) (hc : 0 < c) :
    ¬ Tendsto (fun _ : ℕ => (1 + ‖lift4D‖) * c) atTop (𝓝 0) := by
  intro ht
  have heq : (1 + ‖lift4D‖) * c = 0 := tendsto_nhds_unique tendsto_const_nhds ht
  have hpos : 0 < (1 + ‖lift4D‖) * c := mul_pos (by linarith [norm_nonneg lift4D]) hc
  linarith

end

end D0.Condensed
