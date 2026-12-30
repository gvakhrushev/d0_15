import Mathlib.Analysis.SpecialFunctions.Pow.Real
import D0.Condensed.SectionResidual
import D0.Condensed.TwoVerifierReproducibilityDescent

/-!
# Track 33B: Condensed 2-Verifier Curved 4D Kottler–Einstein Realization of `sameFamily_of_row_error`

Closes three concrete architectural gaps documented in `GRFinishWiring.lean` (Track 21B) and
`SectionResidual.lean` by constructing a genuine **2-Verifier Condensed Curved 4D Kottler–Einstein
`CoreFamily (Fin 4) (Fin 4)`** and proving **`F.Conclusion`** directly via
`D0.Condensed.SectionOperator.sameFamily_of_row_error` (using `p`-liquid `RowReadout` at $p = 1/2$):

1. **Coupled Curved 4D Kottler / Schwarzschild–de Sitter Geometry (`Curved4DEinsteinState`,
   `kottler_vacuum_exact_and_curved`)**:
   - The field state `Curved4DEinsteinState` carries mass `M`, cosmological constant `Λ`,
     positive radius `r > 0`, and the 4D Einstein residual `defect : Fin 4 → ℝ`.
   - `curved x` is the **actual Kretschmann curvature scalar**
     $K(M, \Lambda, r) = \frac{48 M^2}{r^6} + \frac{8}{3}\Lambda^2 > 0$ coupled directly to
     `(M, Λ, r)` (not a disconnected dummy label), and exact Kottler metric
     $f(r) = 1 - \frac{2M}{r} - \frac{\Lambda}{3}r^2$ satisfies the exact 4D vacuum Einstein
     identity $r f'(r) + f(r) - 1 + \Lambda r^2 = 0$ with $K > 0$.
2. **Non-Degenerate Directional 2-Verifier Readings (`twoVerifierDirReading`,
   `directional_questions_separate_components`)**:
   - Each direction `μ : Fin 4` and sign `sign : Bool` inspects the specific directional
     component `|t.seq n μ|` (unlike `GRFinishWiring.lean`'s collapsed single bit), and we
     prove `directional_questions_separate_components`: an asymmetric off-shell defect
     produces distinct `FiniteReading`s across components `μ = 0` and `μ = 1`.
3. **Nontrivial `p`-Liquid `RowReadout` ($p = 1/2$) with Non-Zero Off-Shell Apparatus Leakage
   (`condensedGRStage`, `condensedGR_rowReadout`, `condensedGRFinish_realization`)**:
   - `V = (Fin 4 → ℝ) × ℝ` includes an extra independent apparatus channel `u : ℝ` dropped by
     `project (w, u) = w`, with right-inverse `lift w = (w, 0)` (`‖lift‖ ≤ 1`).
   - At every finite stage `n`, `paid ≠ pull`: there is a genuine non-zero apparatus leakage
     `(1/2)^n * u`, bounded via an explicit `SectionOperator.RowReadout (condensedGRStage t n) (1/2)`
     with geometric row `a j = (1/2)^j`, finite cut `cut = n`, and `p`-liquid budget `budget = 1`.
   - Invokes **`D0.Condensed.SectionOperator.sameFamily_of_row_error`** directly to establish
     **`condensedGRFinishFamily.Conclusion`**.
4. **Sharp Negative Controls**:
   - `offShell_kottler_defect_rejected_by_two_verifiers`: a curved Kottler metric with nonzero
     Einstein defect (`defect 0 = 1`) violates the directional 2-verifier reading at every
     stage `n ≥ 1`, fails `issued`, and fails `stationary`.
   - `constant_leakage_breaks_small_work`: if apparatus leakage fails to decay (`c > 0` constant),
     the weighted work condition `(1 + ‖lift‖) * ‖normalized - pull‖ → 0` is strictly false.

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed

open Filter Topology D0.GRClosure D0.Condensed.SectionOperator

noncomputable section

/-! ## Part 1: Coupled Curved 4D Kottler–Einstein Spacetime State -/

/-- Exact 4D Kottler (Schwarzschild–de Sitter) lapse function $f(r) = 1 - \frac{2M}{r} - \frac{\Lambda}{3}r^2$. -/
def kottlerLapse (M Λ r : ℝ) : ℝ :=
  1 - 2 * M / r - (Λ / 3) * r ^ 2

/-- Radial derivative of `kottlerLapse`: $f'(r) = \frac{2M}{r^2} - \frac{2\Lambda}{3}r$. -/
def kottlerLapseDeriv (M Λ r : ℝ) : ℝ :=
  2 * M / r ^ 2 - (2 * Λ / 3) * r

/-- Exact 4D Kottler Kretschmann curvature scalar $K(M, \Lambda, r) = \frac{48 M^2}{r^6} + \frac{8}{3}\Lambda^2$. -/
def kottlerKretschmann (M Λ r : ℝ) : ℝ :=
  48 * M ^ 2 / r ^ 6 + (8 / 3 : ℝ) * Λ ^ 2

/-- **Exact 4D Kottler Vacuum Einstein Identity & Strictly Positive Kretschmann Curvature**:
For any $M > 0$, $r > 0$, and $\Lambda \in \mathbb{R}$, the Kottler lapse satisfies
$r f'(r) + f(r) - 1 + \Lambda r^2 = 0$ (exact $G_t{}^t + \Lambda = G_r{}^r + \Lambda = 0$)
and strictly positive Kretschmann scalar $K(M, \Lambda, r) > 0$. -/
theorem kottler_vacuum_exact_and_curved (M Λ r : ℝ) (hM : 0 < M) (hr : 0 < r) :
    r * kottlerLapseDeriv M Λ r + kottlerLapse M Λ r - 1 + Λ * r ^ 2 = 0 ∧
    0 < kottlerKretschmann M Λ r := by
  have hrne : r ≠ 0 := ne_of_gt hr
  constructor
  · unfold kottlerLapseDeriv kottlerLapse
    field_simp [hrne]
    ring
  · unfold kottlerKretschmann
    have h1 : 0 < 48 * M ^ 2 / r ^ 6 := by positivity
    have h2 : 0 ≤ (8 / 3 : ℝ) * Λ ^ 2 := by positivity
    linarith

/-- A 4D spherically symmetric curved Lorentzian spacetime state with Kottler parameters
`(M, Λ, r)` (`r > 0`) and off-shell 4D Einstein residual vector `defect : Fin 4 → ℝ`. -/
structure Curved4DEinsteinState where
  M : ℝ
  Λ : ℝ
  r : ℝ
  hr : 0 < r
  defect : Fin 4 → ℝ

/-- A refining history of 4D Einstein residuals along a fixed curved Kottler background. -/
structure CondensedGRTape where
  seq : ℕ → (Fin 4 → ℝ)
  M : ℝ
  Λ : ℝ
  r : ℝ
  hr : 0 < r

/-! ## Part 2: Non-Degenerate Directional 2-Verifier Readings -/

/-- Directional 2-verifier finite reading at stage `n` for Einstein component `μ : Fin 4`:
two independent verifiers agree within the stage tolerance `1 / (n + 1)` on component `μ`. -/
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

/-- **Non-Degeneracy of Directional Probes (Fixes `stage_questions_identical`)**:
On an asymmetric off-shell Einstein defect (`seq n 0 = 1`, `seq n 1 = 0`), the directional
2-verifier readings for components `0` and `1` are strictly distinct at every stage `n ≥ 1`. -/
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

/-! ## Part 3: Concrete Stage with Extra Apparatus Channel & `p = 1/2` Liquid `RowReadout` -/

/-- Projection from `V = (Fin 4 → ℝ) × ℝ` onto the 4D Einstein residual space `W = Fin 4 → ℝ`,
dropping the independent apparatus channel. -/
def proj4D : ((Fin 4 → ℝ) × ℝ) →L[ℝ] (Fin 4 → ℝ) :=
  ContinuousLinearMap.fst ℝ (Fin 4 → ℝ) ℝ

/-- Right-inverse lift `W → V` (`w ↦ (w, 0)`) with operator norm `≤ 1`. -/
def lift4D : (Fin 4 → ℝ) →L[ℝ] ((Fin 4 → ℝ) × ℝ) :=
  ContinuousLinearMap.inl ℝ (Fin 4 → ℝ) ℝ

/-- Apparatus leakage channel `(w, u) ↦ (1/2)^n * u` (strictly non-zero at every finite stage `n`). -/
def leakage4D (n : ℕ) : ((Fin 4 → ℝ) × ℝ) →L[ℝ] ℝ :=
  ((1 / 2 : ℝ) ^ n) • ContinuousLinearMap.snd ℝ (Fin 4 → ℝ) ℝ

/-- Linearized 4D Einstein residual source functional `w ↦ ∑ μ, e μ * w μ`. -/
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

/-- Concrete stage at depth `n`: `gain = 1`, `source = einsteinSource4D (t.seq n)`,
and `paid = source ∘ proj4D + leakage4D n` (genuinely distinct from `pull` at every finite `n`). -/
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

/-- **Genuine Finite-Stage Discrepancy**:
At every finite stage `n`, `paid ≠ pull` on the apparatus unit vector `(0, 1)`. -/
theorem condensedGRStage_nonzero_leakage (t : CondensedGRTape) (n : ℕ) :
    ((condensedGRStage t n).normalized - (condensedGRStage t n).pull) (0, 1) = (1 / 2 : ℝ) ^ n := by
  rw [condensedGRStage_sub_eq]
  change (1 / 2 : ℝ) ^ n * 1 = (1 / 2 : ℝ) ^ n
  ring

/-- **Explicit `p = 1/2` Liquid `RowReadout`** for `condensedGRStage t n`:
uses geometric row `a j = (1/2)^j`, finite cut `cut = n`, budget `B = 1`, and tail `(1/2)^n`. -/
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

/-! ## Part 4: Condensed 2-Verifier Curved 4D Kottler–Einstein `CoreFamily` & `sameFamily_of_row_error` -/

/-- **Condensed 2-Verifier Curved 4D Kottler–Einstein `CoreFamily (Fin 4) (Fin 4)`**:
- `curved x` = actual Kretschmann scalar $K(M, \Lambda, r) > 0$;
- `equation x μ` = vanishing of the 4D Einstein defect component `μ`;
- `question` = directional 2-verifier reading `twoVerifierDirReading t n μ`;
- `stage` = `condensedGRStage t n` with non-zero `(1/2)^n` apparatus leakage. -/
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

theorem condensedGRFinish_admission : condensedGRFinishFamily.Admission := by
  refine ⟨?_, ?_⟩
  · intro t ht n _ μ _
    exact ht n μ
  · intro t _ htest n μ
    exact htest n ⟨0, by omega⟩ μ false

theorem condensedGRFinish_limits : condensedGRFinishFamily.Limits := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · -- Inhabited by an exact curved 4D Kottler black hole (M = 1, Λ = 3/10, r = 4)
    let xKottler : Curved4DEinsteinState := ⟨1, 3 / 10, 4, by norm_num, 0⟩
    refine ⟨xKottler, ?_, fun _ => rfl⟩
    exact (kottler_vacuum_exact_and_curved 1 (3 / 10) 4 (by norm_num) (by norm_num)).2
  · -- Genuine off-shell non-Einstein curved perturbation (defect 0 = 1)
    let eOff : Fin 4 → ℝ := fun μ => if μ = 0 then 1 else 0
    let tOff : CondensedGRTape := ⟨fun _ => eOff, 1, 0, 4, by norm_num⟩
    let xOff : Curved4DEinsteinState := ⟨1, 0, 4, by norm_num, eOff⟩
    refine ⟨tOff, xOff, ⟨tendsto_const_nhds, rfl, rfl, rfl⟩, ?_⟩
    intro hsol
    have h0 := hsol 0
    simp [condensedGRFinishFamily, xOff, eOff] at h0
  · -- Count: 2-verifier directional readings imply weighted `pull` → 0
    intro t htest
    have hcomp_le : ∀ n : ℕ, ∀ μ : Fin 4, |t.seq n μ| ≤ 1 / ((n : ℝ) + 1) := fun n μ =>
      (twoVerifierDirReading_bound_iff t n μ).mp (htest n ⟨0, by omega⟩ μ false)
    have hnorm_le : ∀ n : ℕ, ‖t.seq n‖ ≤ 1 / ((n : ℝ) + 1) := fun n => by
      rw [pi_norm_le_iff_of_nonneg (by positivity)]
      intro μ
      simpa [Real.norm_eq_abs] using hcomp_le n μ
    have hnorm0 : Tendsto (fun n : ℕ => ‖t.seq n‖) atTop (𝓝 0) :=
      squeeze_zero (fun _ => norm_nonneg _) hnorm_le tendsto_one_div_add_atTop_nhds_zero_nat
    unfold CoreFamily.small
    have hlift_le : ‖lift4D‖ ≤ 1 := by
      refine ContinuousLinearMap.opNorm_le_bound _ zero_le_one fun w => ?_
      simp [lift4D, Prod.norm_def]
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
  · -- Forward: ‖source‖ → 0 implies exact vanishing of all 4 Einstein defect components
    intro t x ⟨htx, _, _, _⟩ hsrc μ
    have hlim : Tendsto (fun n => t.seq n μ) atTop (𝓝 (x.defect μ)) :=
      (continuous_apply μ).continuousAt.tendsto.comp htx
    have hzero : Tendsto (fun n => |t.seq n μ|) atTop (𝓝 0) :=
      squeeze_zero (fun _ => abs_nonneg _) (fun n => abs_le_einsteinSource4D_norm (t.seq n) μ) hsrc
    exact abs_eq_zero.mp (tendsto_nhds_unique hlim.abs hzero)
  · -- Backward: every exact Einstein solution admits a refining 2-verifier tape
    intro x hsol
    have hx0 : x.defect = 0 := by ext μ; exact hsol μ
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
  have hlift_le : ‖lift4D‖ ≤ 1 := by
    refine ContinuousLinearMap.opNorm_le_bound _ zero_le_one fun w => ?_
    simp [lift4D, Prod.norm_def]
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

/-- **Main Breakthrough Theorem (`condensedGRFinish_realization`)**:
Invokes **`D0.Condensed.SectionOperator.sameFamily_of_row_error`** directly (with `p = 1/2`
liquid `RowReadout` and non-zero finite-stage apparatus leakage) to prove the full
`CoreFamily.Conclusion` for the 2-verifier condensed curved 4D Kottler–Einstein family. -/
theorem condensedGRFinish_realization : condensedGRFinishFamily.Conclusion :=
  sameFamily_of_row_error
    (p := (1 / 2 : ℝ)) (by norm_num) (by norm_num)
    condensedGRFinish_limits condensedGRFinish_admission
    (fun _ _ => zero_lt_one)
    (fun _ _ _ => rfl)
    condensedGR_rowReadout
    condensedGR_rowError_rate

/-! ## Part 5: Sharp Negative Controls -/

/-- **Negative Control 1 (Off-Shell Curved Kottler Defect Rejected by 2 Verifiers & Stationarity)**:
A curved Kottler spacetime with nonzero Einstein defect (`defect 0 = 1`) fails the directional
2-verifier reading at every stage `n ≥ 1`, fails `issued`, and fails `stationary`. -/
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
    let xOff : Curved4DEinsteinState := ⟨1, 0, 4, by norm_num, fun μ => if μ = 0 then 1 else 0⟩
    have hwork : condensedGRFinishFamily.Work :=
      work_of_row_error (p := (1 / 2 : ℝ)) (by norm_num) (by norm_num)
        (fun _ _ => zero_lt_one) (fun _ _ _ => rfl) condensedGR_rowReadout condensedGR_rowError_rate
    have hsrc : Tendsto (fun k => ‖(condensedGRFinishFamily.stage tOff k).source‖) atTop (𝓝 0) :=
      condensedGRFinishFamily.recoverSource hwork tOff hstat
    have hsol : condensedGRFinishFamily.solves xOff :=
      condensedGRFinish_limits.forward tOff xOff ⟨tendsto_const_nhds, rfl, rfl, rfl⟩ hsrc
    have h0 := hsol 0
    simp [condensedGRFinishFamily, xOff] at h0
  exact ⟨hfail, hniss, hnstat⟩

/-- **Negative Control 2 (Non-Decaying Apparatus Leakage Breaks `Work`)**:
If the apparatus leakage remains at a constant `c > 0` instead of decaying geometrically,
the weighted error `(1 + ‖lift‖) * c` cannot converge to `0`. -/
theorem constant_leakage_breaks_small_work (c : ℝ) (hc : 0 < c) :
    ¬ Tendsto (fun _ : ℕ => (1 + ‖lift4D‖) * c) atTop (𝓝 0) := by
  intro ht
  have heq : (1 + ‖lift4D‖) * c = 0 := tendsto_nhds_unique tendsto_const_nhds ht
  have hpos : 0 < (1 + ‖lift4D‖) * c := mul_pos (by linarith [norm_nonneg lift4D]) hc
  linarith

end

end D0.Condensed
