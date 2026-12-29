import ContinuationArchive
import Readiness
import Mathlib.Analysis.Real.Cardinality

/-!
First allow any one finite cut. Then dispense with a late query entirely:
require a finite refutation of each false equality of two old real values.
Even a single arbitrary finite archive stage still allows every future tail.
This is stronger than varying the tail in the image of the zero-based section.
-/

noncomputable section
namespace D0.ArchiveReadiness

open D0.Foundation D0.Condensed D0.Condensed.Records
open D0.Foundation.VerifiabilityNecessity D0.Foundation.VerificationCore

private abbrev M (n : ℕ) := (archiveTower n).modes

private theorem later : StrictMono threshold := by
  intro i j h
  have := stage_strict (Nat.succ_lt_succ h)
  rw [stage_succ, stage_succ] at this
  omega

/-- Same room estimate as the private binary section, now for
an arbitrary value transported from a previously fixed level. -/
private theorem room (k : ℕ) : M (stage k) + M (threshold k) ≤ M (threshold k+1) := by
  let l := stage k + 2
  change l^4 + (l^2 + 3)^4 ≤ (l^2 + 4)^4
  nlinarith [show 0 ≤ 4*l^6 + 41*l^4 + 148*l^2 + 175 by omega,
    show l^4 + (l^2 + 3)^4 + (4*l^6 + 41*l^4 + 148*l^2 + 175) =
      (l^2 + 4)^4 by ring]

open scoped Classical in
private def fill (x : ArchiveThreads) (N : ℕ) (s : History) : ℕ → ℕ
  | 0 => (x.val 0).val
  | n+1 => if n < N then (x.val (n+1)).val else fill x N s n +
      if ∃ i, N ≤ stage i ∧ s i = false ∧ threshold i = n then M n else 0

variable (x : ArchiveThreads) (N : ℕ) (s : History)

private theorem fixed (n : ℕ) (hn : n ≤ N) : fill x N s n = (x.val n).val := by
  cases n with
  | zero => rfl
  | succ n => rw [fill, if_pos (show n < N by omega)]

private theorem flat {k : ℕ} (hk : N ≤ stage k) :
    fill x N s (threshold k) = fill x N s (stage k) := by
  suffices ∀ n, stage k ≤ n → n ≤ threshold k → fill x N s n = fill x N s (stage k)
    from this _ (before_threshold k).le le_rfl
  intro n hn
  induction hn with
  | refl => exact fun _ => rfl
  | @step n hn ih =>
    intro bound
    have no : ¬∃ i, N ≤ stage i ∧ s i = false ∧ threshold i = n := by
      rintro ⟨i, _, _, rfl⟩
      rcases lt_or_ge i k with h|h
      · have l := stage_strict.monotone (show i+1 ≤ k from h)
        rw [stage_succ] at l
        exact Nat.not_lt_of_ge hn l
      · have := later.monotone h
        omega
    rw [fill, if_neg (Nat.not_lt_of_ge (hk.trans hn)), if_neg no, add_zero]
    exact ih (by omega)

private theorem fits (n : ℕ) : fill x N s n < M n := by
  induction n using Nat.strong_induction_on with
  | h n ih =>
    cases n with
    | zero => exact (x.val 0).isLt
    | succ n =>
      rw [fill]
      split
      · exact (x.val (n+1)).isLt
      · split
        · next h =>
          obtain ⟨k, hk, _, rfl⟩ := h
          rw [flat x N s hk]
          exact lt_of_lt_of_le (Nat.add_lt_add_right
            (ih (stage k) (Nat.lt_succ_of_lt (before_threshold k))) _) (room k)
        · rw [add_zero]
          exact (ih n (Nat.lt_succ_self n)).trans (spectral_modes_strictly_increase n)

private def extendThread : ArchiveThreads :=
  ⟨fun n => ⟨fill x N s n, fits x N s n⟩, by
    intro n
    apply Fin.ext
    change fill x N s (n+1) % M n = fill x N s n
    by_cases h : n < N
    · rw [fixed x N s _ h, fixed x N s _ h.le]
      exact congrArg Fin.val (x.property n)
    · rw [fill, if_neg h]
      split <;> simp [Nat.mod_eq_of_lt (fits x N s n)]⟩

theorem full_tail (z : D0Continuum) (n : ℕ) (t : History) :
    ∃ w : D0Continuum, archiveStageProj n w = archiveStageProj n z ∧
      ∀ k, n ≤ stage k → beta w k = t k := by
  let v := archiveHomeomorph z
  let w := archiveHomeomorph.symm (extendThread v n t)
  have hw : archiveHomeomorph w = extendThread v n t := archiveHomeomorph.apply_symm_apply _
  refine ⟨w, ?_, ?_⟩
  · change (archiveHomeomorph w).val n = v.val n
    rw [hw]
    exact Fin.ext (fixed v n t n le_rfl)
  · intro k hk
    have lo := before_threshold k
    have test : beta w k = false ↔ M (threshold k) ≤ fill v n t (threshold k+1) := by
      change decide (((archiveHomeomorph w).val (threshold k+1)).val < M (threshold k)) =
        false ↔ _
      rw [hw, decide_eq_false_iff_not, not_lt]
      rfl
    rw [fill, if_neg (show ¬ threshold k < n by omega)] at test
    have key : (∃ i, n ≤ stage i ∧ t i = false ∧ threshold i = threshold k) ↔ t k = false := by
      constructor
      · rintro ⟨i, _, b, e⟩
        rwa [← later.injective e]
      · exact fun b => ⟨k, hk, b, rfl⟩
    have endpt : beta w k = false ↔ t k = false := by
      rw [test]
      by_cases b : t k = false
      · rw [if_pos (key.mpr b)]
        exact iff_of_true (Nat.le_add_left _ _) b
      · rw [if_neg (mt key.mp b), add_zero]
        exact iff_of_false (Nat.not_le_of_lt (fits v n t _)) b
    exact Bool.eq_iff_iff.mpr (by simpa using not_congr endpt)

/-- Exact extension at a selected stage. All previously recorded data
are fixed, not just the first j letters. No unrecorded prefix is paid twice. -/
theorem same_stage_iff (z : D0Continuum) (j : ℕ) (t : History) :
    (∃ w : D0Continuum, archiveStageProj (stage j) w = archiveStageProj (stage j) z ∧
      beta w = t) ↔ Agree j t (beta z) := by
  obtain ⟨readStage, hr⟩ := prefix_stage j
  have old (w : D0Continuum)
      (eq : archiveStageProj (stage j) w = archiveStageProj (stage j) z) :
      Agree j (beta w) (beta z) := by
    have f := (hr w).symm.trans ((congrArg readStage eq).trans (hr z))
    exact fun k hk => congrFun f ⟨k,hk⟩
  constructor
  · rintro ⟨w, eq, rfl⟩
    exact old w eq
  · intro same
    obtain ⟨w, eq, tail⟩ := full_tail z (stage j) t
    refine ⟨w, eq, ?_⟩
    funext i
    rcases lt_or_ge i j with hi|hi
    · exact (old w eq i hi).trans (same i hi).symm
    · exact tail i (stage_strict.monotone hi)

/-- A countable witness can be any possible surviving joint state.
There is no need for a unique code, an atomic preparation or a particular
decoder. Only one late comparison, against any independent input, is used. -/
structure Later (E : TheoryVerification (archiveSource liftDrop).futureEmpiricalTheory) where
  line : E.protocol.Line
  cat : E.protocol.Catalogue
  possible : D0Continuum → ℕ → Prop
  judge : ℕ → ℕ → D0Continuum → Bool
  agrees : ∀ x i, possible x i → ∀ h z, judge i h z =
    E.protocol.compare line cat (representedRecord E (h,x)) (representedRecord E (h,z))

variable {E : TheoryVerification (archiveSource liftDrop).futureEmpiricalTheory}
  (L : Later E)

theorem same_tape {a b : D0Continuum} {i : ℕ}
    (ha : L.possible a i) (hb : L.possible b i) : beta a = beta b := by
  have same (h : ℕ) : cut h (beta a) = cut h (beta b) := by
    apply (archive_verified liftDrop_law E h a b).mp
    apply (representedRecord_eq_iff E (h,a) (h,b)).mpr
    by_contra bad
    have yes := (representedComparison_iff E L.line L.cat (h,a) (h,b)).mpr bad
    rw [← L.agrees a i ha, L.agrees b i hb] at yes
    exact ((representedComparison_iff E L.line L.cat (h,b) (h,b)).mp yes) rfl
  apply tape_injective
  funext n
  exact (cut_eq_iff_tape _ _ _).mp (same (n+1)) n (Nat.lt_succ_self _)

theorem countable_outputs :
    ∃ f : ℕ → History, ∀ z i, L.possible z i → beta z = f i := by
  classical
  let f (i : ℕ) : History :=
    if h : ∃ z, L.possible z i then beta (Classical.choose h) else (fun _ => true)
  refine ⟨f, fun z i hi => ?_⟩
  have ex : ∃ z, L.possible z i := ⟨z,hi⟩
  dsimp only [f]
  rw [dif_pos ex]
  exact same_tape L hi (Classical.choose_spec ex)

/-- Every actual finite archive fibre contains an input for which
no such passive joint state is possible. The diagonal uses the future
letter numbered n+i, not a fresh external catalogue value. -/
theorem no_cell (z : D0Continuum) (n : ℕ) :
    ∃ w : D0Continuum, archiveStageProj n w = archiveStageProj n z ∧
      ∀ i, ¬ L.possible w i := by
  obtain ⟨f, hf⟩ := countable_outputs L
  obtain ⟨w, e, diagonal⟩ := full_tail z n (fun k => !(f (k-n) k))
  refine ⟨w,e,fun i hi => ?_⟩
  have q := diagonal (n+i) ((Nat.le_add_right n i).trans (stage_strict.id_le _))
  rw [hf w i hi, Nat.add_sub_cancel_left] at q
  exact (Bool.eq_not_self _).mp q

/-- It suffices that THIS positive permission can be independently
certified on a finite stage. No common stage for other inputs or times. -/
theorem no_permission (z : D0Continuum) (permits : D0Continuum → Prop)
    (safe : ∀ x, permits x → ∃ i, L.possible x i)
    (cert : permits z → ∃ n, ∀ w, archiveStageProj n w = archiveStageProj n z → permits w) :
    ¬ permits z := by
  intro h
  obtain ⟨n, branch⟩ := cert h
  obtain ⟨w,e,bad⟩ := no_cell L z n
  obtain ⟨i,hi⟩ := safe w (branch w e)
  exact bad i hi

/-- Use finite-stage factorization on the original LightProfinite
archive to rule out even one continuous binary permission to switch off. -/
theorem active (flag : D0Continuum → Bool) (hf : Continuous flag)
    (safe : ∀ x, flag x = true → ∃ i, L.possible x i) (z : D0Continuum) :
    flag z = false := by
  obtain ⟨n, f, eq⟩ := archive_stage hf
  apply Bool.eq_false_iff.mpr
  apply no_permission L z (fun x => flag x = true) safe
  intro h
  exact ⟨n, fun w hw => by rw [← eq w, hw, eq z]; exact h⟩

private theorem open_cell (U : Set D0Continuum) (op : IsOpen U)
    (z : D0Continuum) (hz : z ∈ U) :
    ∃ n, ∀ w, archiveStageProj n w = archiveStageProj n z → w ∈ U := by
  classical
  obtain ⟨V, cv, member, inside⟩ := compact_exists_isClopen_in_isOpen op hz
  have loc : IsLocallyConstant (fun x => x ∈ V) := by
    apply (IsLocallyConstant.iff_eventually_eq _).mpr
    intro x
    by_cases h : x ∈ V
    · filter_upwards [cv.isOpen.mem_nhds h] with y hy
      exact propext (iff_of_true hy h)
    · filter_upwards [cv.compl.isOpen.mem_nhds (show x ∈ Vᶜ from h)] with y hy
      exact propext (iff_of_false hy h)
  obtain ⟨n, g, hg⟩ := archive_stage_of_local loc
  dsimp only at hg
  refine ⟨n, fun w same => inside ?_⟩
  rw [← hg w, same, hg z]
  exact member

/-- The positive decision alone can be open. Negative outcomes need
not have a uniform test, and no global continuous selector is assumed. -/
theorem no_open (U : Set D0Continuum) (op : IsOpen U)
    (safe : ∀ x ∈ U, ∃ i, L.possible x i) : U = ∅ := by
  apply Set.eq_empty_iff_forall_notMem.mpr
  intro z hz
  obtain ⟨n, inside⟩ := open_cell U op z hz
  obtain ⟨w, same, bad⟩ := no_cell L z n
  obtain ⟨i,hi⟩ := safe w (inside w same)
  exact bad i hi

/-- Noise may be arbitrarily small, state dependent, correlated and
nonlinear. The only support assumption is nonempty interior of the set
of possible *whole* states on the proposed permission set. -/
theorem no_open_memory {Y : Type*} [TopologicalSpace Y]
    [TopologicalSpace.SeparableSpace Y] [Nonempty Y]
    (l : E.protocol.Line) (c : E.protocol.Catalogue)
    (post : D0Continuum → Set Y) (test : Y → ℕ → D0Continuum → Bool)
    (correct : ∀ x u, u ∈ post x → ∀ h z, test u h z =
      E.protocol.compare l c (representedRecord E (h,x)) (representedRecord E (h,z)))
    (U : Set D0Continuum) (op : IsOpen U)
    (noise : ∀ x ∈ U, (interior (post x)).Nonempty) : U = ∅ := by
  let f := TopologicalSpace.denseSeq Y
  let e : Later E := ⟨l, c, fun x i => f i ∈ post x, fun i => test (f i),
    fun x i => correct x (f i)⟩
  apply no_open e U op
  intro x h
  have dense : Dense (Set.range f) := TopologicalSpace.denseRange_denseSeq Y
  obtain ⟨u, ⟨i,rfl⟩, hu⟩ := dense.exists_mem_open isOpen_interior (noise x h)
  exact ⟨i, interior_subset hu⟩

/-- Subprobability of the conjunction of a passive episode and a
'different' response. Accuracy is required for the entire experiment.
There is no assumption of correctness conditional on becoming passive. -/
structure Risks where
  wrongDifference : ℝ
  wrongEquality : ℝ
  passive : D0Continuum → ℝ
  response : D0Continuum → ℕ → D0Continuum → ℝ
  same : ∀ x h z, cut h (beta x) = cut h (beta z) →
    response x h z ≤ wrongDifference
  diff : ∀ x h z, cut h (beta x) ≠ cut h (beta z) →
    passive x - wrongEquality ≤ response x h z
  approx : ℕ → ℕ → D0Continuum → ℝ
  uniform : ∀ x ε, 0 < ε → ∃ n, ∀ h z, |response x h z - approx n h z| < ε

namespace Risks

variable (R : Risks)
def budget := R.wrongDifference + R.wrongEquality
def tol (n : ℕ) : ℝ := 1 / ((n:ℝ)+1)

def code (x : D0Continuum) (i : ℕ) : Prop :=
  R.budget + 2*tol i.unpair.1 < R.passive x ∧
  ∀ h z, |R.response x h z - R.approx i.unpair.2 h z| < tol i.unpair.1

theorem exists_code {x : D0Continuum} (h : R.budget < R.passive x) :
    ∃ i, R.code x i := by
  obtain ⟨j, hj⟩ := exists_nat_one_div_lt (show 0 < (R.passive x - R.budget)/2 by linarith)
  obtain ⟨n, hn⟩ := R.uniform x (tol j) (by unfold tol; positivity)
  refine ⟨Nat.pair j n, ?_⟩
  simp only [code, Nat.unpair_pair]
  exact ⟨by unfold tol; linarith, hn⟩

/-- If the probability of switching off exceeds the sum of the two
error bounds, a sufficiently good countable approximant would solve
the *exact* original late comparison at all depths. -/
def reduce (l : E.protocol.Line) (c : E.protocol.Catalogue) : Later E where
  line := l
  cat := c
  possible := R.code
  judge i h z := decide (R.wrongDifference + tol i.unpair.1 < R.approx i.unpair.2 h z)
  agrees x i hi h z := by
    apply Bool.eq_iff_iff.mpr
    rw [decide_eq_true_eq, representedComparison_iff]
    change _ ↔ ¬ _
    rw [← representedRecord_eq_iff E (h,x) (h,z), archive_verified liftDrop_law]
    obtain ⟨big, close⟩ := hi
    unfold budget at big
    obtain ⟨lo, up⟩ := abs_lt.mp (close h z)
    exact ⟨fun high eq => by linarith [R.same x h z eq],
      fun ne => by linarith [R.diff x h z ne]⟩

theorem exceptions (l : E.protocol.Line) (c : E.protocol.Catalogue) :
    ∃ f : ℕ → History, ∀ x, R.budget < R.passive x → ∃ i, beta x = f i := by
  obtain ⟨f, hf⟩ := countable_outputs (R.reduce l c)
  refine ⟨f, fun x h => ?_⟩
  obtain ⟨i, hi⟩ := R.exists_code h
  exact ⟨i, hf x i hi⟩

theorem limit (l : E.protocol.Line) (c : E.protocol.Catalogue)
    (op : IsOpen {x | R.budget < R.passive x}) (z : D0Continuum) :
    R.passive z ≤ R.wrongDifference + R.wrongEquality := by
  have empty := no_open (R.reduce l c) _ op (fun _ h => R.exists_code h)
  by_contra! bad
  have mem : z ∈ {x | R.budget < R.passive x} := bad
  rw [empty] at mem
  exact mem

end Risks

/-- One registered real value. The verifier runs its own sequence of
finite tests; the second party need not select any resolution. At a
shared endpoint the two intervals are not disjoint. -/
def refutes (s t : History) (h : ℕ) : Prop :=
  hi (cut h s) < lo (cut h t) ∨ hi (cut h t) < lo (cut h s)

private theorem eventually_less (s t : History) (lt : z s < z t) :
    ∃ h, hi (cut h s) < lo (cut h t) := by
  have small := tendsto_pow_atTop_nhds_zero_of_lt_one r_pos.le r_lt
  obtain ⟨h, hcut⟩ := (small.eventually (gt_mem_nhds
    (show (0:ℝ) < (z t-z s)/2 by linarith))).exists
  change r^h < (z t-z s)/2 at hcut
  refine ⟨h, ?_⟩
  linarith [(width_bounds h s).2, (width_bounds h t).2, (z_mem h s).1, (z_mem h t).2]

theorem one_refutation (s t : History) :
    (∃ h, refutes s t h) ↔ z s ≠ z t := by
  constructor
  · rintro ⟨h, hs|hs⟩ eq
    · linarith [(z_mem h s).2, (z_mem h t).1]
    · linarith [(z_mem h t).2, (z_mem h s).1]
  · intro ne
    rcases lt_or_gt_of_ne ne with h|h
    · obtain ⟨i,hi⟩ := eventually_less s t h
      exact ⟨i, Or.inl hi⟩
    · obtain ⟨i,hi⟩ := eventually_less t s h
      exact ⟨i, Or.inr hi⟩

/-- After ANY fixed real archive level, a nondegenerate interval of
old values is still possible, including off the canonical section. -/
theorem interval_in_fibre (x : D0Continuum) (n : ℕ) :
    ∃ a b : ℝ, a < b ∧ ∀ v ∈ Set.Icc a b,
      ∃ y : D0Continuum, archiveStageProj n y = archiveStageProj n x ∧ z (beta y) = v := by
  let w := cut (2*n) (beta x)
  refine ⟨lo w, hi w, sub_pos.mp ((pow_pos r_pos _).trans_le (width_bounds _ _).1), ?_⟩
  intro v hv
  obtain ⟨t, e, value⟩ := (cut_range (2*n) (beta x) v).mpr hv
  obtain ⟨y, old, raw⟩ := (same_stage_iff x n t).mpr (agree_of_cut n (2*n) le_rfl e)
  have read : ReadsAt n (archiveStageProj n) := ⟨id, fun _ => rfl⟩
  obtain ⟨f, hf⟩ := read.mono (stage_strict.id_le n)
  exact ⟨y, (hf y).symm.trans ((congrArg f old).trans (hf x)), raw ▸ value⟩

/-- Only a finite refutation of an incorrect equality is required.
No finite affirmative decision at equality and no late choice of depth. -/
theorem one_value {Y : Type*} [TopologicalSpace Y]
    [TopologicalSpace.SeparableSpace Y] [Nonempty Y]
    (post : D0Continuum → Set Y) (reject : Y → D0Continuum → ℕ → Prop)
    (correct : ∀ x u, u ∈ post x → ∀ t, (∃ i, reject u t i) ↔ z (beta x) ≠ z (beta t))
    (U : Set D0Continuum) (op : IsOpen U)
    (noise : ∀ x ∈ U, (interior (post x)).Nonempty) : U = ∅ := by
  classical
  apply Set.eq_empty_iff_forall_notMem.mpr
  intro x hx
  obtain ⟨n, inside⟩ := open_cell U op x hx
  obtain ⟨a,b,lt,old⟩ := interval_in_fibre x n
  let f := TopologicalSpace.denseSeq Y
  have dense : Dense (Set.range f) := TopologicalSpace.denseRange_denseSeq Y
  let v (i : ℕ) := if h : ∃ t, f i ∈ post t then z (beta (Classical.choose h)) else 0
  have covers : Set.Icc a b ⊆ Set.range v := by
    intro e he
    obtain ⟨w, hw, ew⟩ := old e he
    obtain ⟨u, ⟨i,rfl⟩, hu⟩ := dense.exists_mem_open isOpen_interior (noise w (inside w hw))
    have hi : f i ∈ post w := interior_subset hu
    have existsW : ∃ t, f i ∈ post t := ⟨w, hi⟩
    refine ⟨i, ?_⟩
    dsimp only [v]
    rw [dif_pos existsW, ← ew]
    by_contra ne
    exact (correct w _ hi w).mp ((correct _ _ (Classical.choose_spec existsW) w).mpr ne) rfl
  exact (not_le.mpr lt) (Cardinal.Real.Icc_countable_iff.mp ((Set.countable_range v).mono covers))

/-- The other input can already be fixed. For every equal run,
after any finite transcript and inside ANY old archive fibre there
is a still undetected false equality. Switching sides gives the same
statement for the second input. No request for a new test is used. -/
theorem must_revisit (v : ℝ) (reject : D0Continuum → ℕ → Prop)
    (exactly : ∀ w, (∃ i, reject w i) ↔ z (beta w) ≠ v)
    (finite : ∀ t, IsOpen {w | ∀ i ≤ t, ¬ reject w i})
    (x : D0Continuum) (equal : z (beta x) = v) (n t : ℕ) :
    ∃ w, archiveStageProj n w = archiveStageProj n x ∧
      (∀ i ≤ t, ¬ reject w i) ∧ ∃ i > t, reject w i := by
  have old : ∀ i ≤ t, ¬ reject x i :=
    fun i _ hit => (exactly x).mp ⟨i, hit⟩ equal
  obtain ⟨m, keep⟩ := open_cell _ (finite t) x old
  obtain ⟨a,b,lt,hit⟩ := interval_in_fibre x (max m n)
  have point : ∃ c ∈ Set.Icc a b, c ≠ v := by
    by_cases h : a = v
    · exact ⟨b, ⟨lt.le, le_rfl⟩, by linarith⟩
    · exact ⟨a, ⟨le_rfl, lt.le⟩, h⟩
  obtain ⟨c, hc, ne⟩ := point
  obtain ⟨w, ew, zc⟩ := hit c hc
  have lower (k : ℕ) (le : k ≤ max m n) : archiveStageProj k w = archiveStageProj k x := by
    have read : ReadsAt k (archiveStageProj k) := ⟨id, fun _ => rfl⟩
    obtain ⟨f, hf⟩ := read.mono le
    exact (hf w).symm.trans ((congrArg f ew).trans (hf x))
  have same : ∀ i ≤ t, ¬ reject w i := keep w (lower m (le_max_left _ _))
  obtain ⟨i, endpt⟩ := (exactly w).mpr (by rwa [zc])
  exact ⟨w, lower n (le_max_right _ _), same, i,
    lt_of_not_ge (fun he => same i he endpt), endpt⟩

/-- Maximal possible distance given exactly two independent old cuts.
Both extremes are actually attained; equality at the tolerance is allowed. -/
theorem tolerance (s t : History) (h j : ℕ) (δ : ℝ) :
    (∀ u v, cut h u = cut h s → cut j v = cut j t → |z u-z v| ≤ δ) ↔
      hi (cut h s)-lo (cut j t) ≤ δ ∧ hi (cut j t)-lo (cut h s) ≤ δ := by
  have a := z_mem h s
  have b := z_mem j t
  constructor
  · intro all
    obtain ⟨u, hu, eu⟩ := (cut_range h s _).mpr (Set.right_mem_Icc.mpr (a.1.trans a.2))
    obtain ⟨v, hv, ev⟩ := (cut_range j t _).mpr (Set.left_mem_Icc.mpr (b.1.trans b.2))
    obtain ⟨l, hl, el⟩ := (cut_range h s _).mpr (Set.left_mem_Icc.mpr (a.1.trans a.2))
    obtain ⟨r', hr, er⟩ := (cut_range j t _).mpr (Set.right_mem_Icc.mpr (b.1.trans b.2))
    constructor
    · rw [← eu, ← ev]
      exact (abs_le.mp (all u v hu hv)).2
    · rw [← er, ← el]
      linarith only [(abs_le.mp (all l r' hl hr)).1]
  · rintro ⟨hl,hr⟩ u v hu hv
    have U := z_mem h u
    have V := z_mem j v
    rw [hu] at U
    rw [hv] at V
    exact abs_le.mpr ⟨by linarith [U.1,V.2], by linarith [U.2,V.1]⟩

/-- Uniform detection at each positive error follows from one obligation,
compactness and open finite refutations. It is not a time limit imposed on
the verifier. -/
theorem uniform_detection (done : ℕ → Set (D0Continuum × D0Continuum))
    (early : Monotone done) (op : ∀ t, IsOpen (done t))
    (complete : ∀ x y, z (beta x) ≠ z (beta y) → ∃ t, (x,y) ∈ done t)
    {δ : ℝ} (pos : 0 < δ) :
    ∃ t, ∀ x y, (x,y) ∉ done t → |z (beta x)-z (beta y)| < δ := by
  let close : Set (D0Continuum × D0Continuum) :=
    {q | |z (beta q.1)-z (beta q.2)| < δ}
  have cont := continuous_z.comp continuous_beta
  have small : IsOpen close :=
    isOpen_lt ((cont.comp continuous_fst).sub (cont.comp continuous_snd)).abs continuous_const
  have cover : ∀ q, ∃ t, q ∈ done t ∪ close := by
    rintro ⟨x,y⟩
    by_cases eq : z (beta x) = z (beta y)
    · exact ⟨0, Or.inr (show |z (beta x)-z (beta y)| < δ by simpa [eq] using pos)⟩
    obtain ⟨t, ht⟩ := complete x y eq
    exact ⟨t, Or.inl ht⟩
  obtain ⟨t, hit⟩ := D0.PrecisionReadiness.finite_deadline (fun t => done t ∪ close)
    (fun _ _ le => Set.union_subset_union (early le) (Set.Subset.refl _))
    (fun t => (op t).union small) cover
  exact ⟨t, fun x y h => (hit (x,y)).resolve_left h⟩

open D0.CondensedAnchor in
/-- A literal prefix on each of two independent lines pays at least
twice the accuracy exponent. Derived for the actual archive intervals. -/
theorem two_reads (s t : History) (h j H : ℕ)
    (cert : ∀ u v, cut h u = cut h s → cut j v = cut j t → |z u-z v| ≤ r^H) :
    H+H ≤ weightExp (cut h s) + weightExp (cut j t) := by
  obtain ⟨l,k⟩ := (tolerance s t h j (r^H)).mp cert
  rw [hi_eq] at l k
  let x := r ^ weightExp (cut h s)
  let y := r ^ weightExp (cut j t)
  have sum : x+y ≤ 2*r^H := by dsimp [x,y]; linarith
  have positive : 0 ≤ x+y := add_nonneg (pow_nonneg r_pos.le _) (pow_nonneg r_pos.le _)
  have prod : x*y ≤ r^H*r^H := by
    nlinarith [sq_nonneg (x-y), mul_self_le_mul_self positive sum]
  by_contra! lt
  have rev := pow_lt_pow_right_of_lt_one₀ r_pos r_lt lt
  rw [pow_add, pow_add] at rev
  exact (not_lt.mpr prod) rev

namespace Contact

/-- On two touching intervals, the first unverified level is the shorter
length, except at equal lengths where it is one earlier. The next letter
may cost two. After subtracting the common clock this leaves this guard.
The integer g is left paid length minus right paid length. -/
def room (g : ℤ) (w : ℕ) : Prop :=
  if g = 0 then w = 0 else -2 + (w : ℤ) ≤ g ∧ g ≤ 2 - (w : ℤ)

/-- Read the left B, the right A, or incur a tick without advancing.
Additional charges can only increase the elapsed excess. -/
def step (g : ℤ) (w : ℕ) (g' : ℤ) (w' : ℕ) : Prop :=
  w ≤ w' ∧ (g' = g+2 ∨ g' = g-1 ∨ (g' = g ∧ w < w'))

theorem no_waste {g i j : ℤ} {w u v : ℕ}
    (h : room g w) (a : step g w i u) (b : room i u)
    (c : step i u j v) (d : room j v) : w = 0 := by
  unfold room at h b d
  unfold step at a c
  split_ifs at h b d <;> omega

/-- A local characterization on any run that must still allow equality. -/
theorem law (g : ℕ → ℤ) (w : ℕ → ℕ) (moves : ∀ n, step (g n) (w n) (g (n+1)) (w (n+1))) :
    (∀ n, room (g n) (w n)) ↔
    (∀ n, w n = 0 ∧ -2 ≤ g n ∧ g n ≤ 2 ∧
      ((g (n+1) = g n+2 ∧ g n ≤ 0) ∨ (g (n+1) = g n-1 ∧ -1 ≤ g n))) := by
  constructor
  · intro ok n
    have zero (k : ℕ) : w k = 0 :=
      no_waste (ok k) (moves k) (ok (k+1)) (moves (k+1)) (ok (k+2))
    have bound (k : ℕ) : -2 ≤ g k ∧ g k ≤ 2 := by
      have hh := ok k
      unfold room at hh
      split_ifs at hh <;> omega
    have next := bound (n+1)
    have jump := moves n
    unfold step at jump
    refine ⟨zero n, (bound n).1, (bound n).2, ?_⟩
    have := zero (n+1)
    omega
  · intro ok n
    obtain ⟨eq,l,r,_⟩ := ok n
    unfold room
    split <;> omega

/-- The three orders LRR, RLR and RRL are the only possibilities.
Each left read takes two ticks, each right read one. -/
theorem cycle (i j k : ℤ)
    (hi : i = 2 ∨ i = -1) (hj : j = i+2 ∨ j = i-1) (hk : k = j+2 ∨ k = j-1)
    (bj : -2 ≤ j ∧ j ≤ 2) (bk : -2 ≤ k ∧ k ≤ 2) :
    k = 0 ∧ ((i = 2 ∧ j = 1) ∨ (i = -1 ∧ j = 1) ∨ (i = -1 ∧ j = -2)) := by
  omega

/-- At the first two adjacent resolutions of matching parity, the
previous certificate already requires the long left prefix. The last
right A cannot be read early on the proposed short clock. -/
theorem last_digit {h l r L R : ℕ}
    (oldL : h ≤ l) (early : l+r ≤ 2*h+2)
    (inc : l ≤ L) (parity : l%2 = (h+1)%2 ∧ L%2 = (h+1)%2)
    (sizes : h+1 ≤ L ∧ h+1 ≤ R) (sharp : L+R = 2*h+3) :
    L = h+1 ∧ R = h+2 ∧ l = L ∧ r < R ∧ 2*h+4 ≤ l+(R-1)+2 := by
  omega

end Contact

namespace Public

/-- An index counts completed letters or single delay ticks. The index
may continue on a terminal history; live is then permanently false. -/
structure Reader (X : Type*) where
  t : X → ℕ → ℕ
  h : X → ℕ → ℕ
  live : X → ℕ → Prop
  start : ∀ x, t x 0 = 0
  clock : ∀ x, Monotone (t x)
  depth : ∀ x, Monotone (h x)
  pending : ∀ x n m, n ≤ m → live x m → live x n
  step : ∀ x n, live x n → t x n < t x (n+1) ∧ t x (n+1) ≤ t x n + 2
  /-- After any unresolved observation, an admissible continuation can
  keep this precision until at least two ticks later. During a delay
  follow the same transcript to the next read or a second delay tick. -/
  slow : ∀ x n, live x n → ∃ y m, live y m ∧ h y m ≤ h x n ∧ t x n + 2 ≤ t y (m+1)

variable {X : Type*} (r : Reader X)

def timely (d : ℕ) : Prop :=
  ∀ x H, ∃ n, r.t x n ≤ 2*H+d ∧ (¬ r.live x n ∨ H ≤ r.h x n)

def bounded (d : ℕ) : Prop :=
  ∀ x n, r.live x n → r.t x n ≤ 2*r.h x n + d

/-- An exact equivalence for every nonnegative stock, with no choice of
a preferred execution or probability law. -/
theorem price_iff (d : ℕ) : timely r d ↔ bounded r d := by
  classical
  constructor
  · intro ontime x n live
    obtain ⟨y,m,active,short,cost⟩ := r.slow x n live
    obtain ⟨k,limit,answered⟩ := ontime y (r.h x n+1)
    have late : m+1 ≤ k := by
      by_contra! tooSoon
      have order : k ≤ m := by omega
      have notYet := r.pending y k m order active
      have shallow := r.depth y order
      rcases answered with a|a
      · exact a notYet
      · omega
    have time := r.clock y late
    omega
  · intro cap x H
    by_contra missed
    push Not at missed
    have grows (n : ℕ) : n ≤ r.t x n ∧ r.t x n ≤ 2*H+d := by
      induction n with
      | zero => simp [r.start x]
      | succ n ih =>
        have fail := missed n ih.2
        have move := r.step x n fail.1
        have pay := cap x n fail.1
        omega
    have := grows (2*H+d+1)
    omega

end Public

#print axioms Public.price_iff
#print axioms Contact.law
#print axioms Contact.cycle
#print axioms Contact.last_digit
#print axioms uniform_detection
#print axioms two_reads
#print axioms must_revisit
#print axioms tolerance
#print axioms one_refutation
#print axioms interval_in_fibre
#print axioms one_value

#print axioms Risks.exceptions
#print axioms Risks.limit
#print axioms same_stage_iff
#print axioms no_open_memory
#print axioms full_tail
#print axioms countable_outputs
#print axioms no_permission
#print axioms active
end D0.ArchiveReadiness
