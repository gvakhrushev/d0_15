import D0.Condensed.RecordProfile
import D0.Geometry.ArchiveTwoLimitSeparation

/-!
# Actual archive thresholds, their continuous section and the raw shift

A raw A is true and a raw B is false, following the convention of cylWeight.
The selected stages are sparse. No minimality of their indices is asserted.
-/

namespace D0.Condensed.Records

open D0.Foundation D0.Geometry.ArchiveTwoLimitSeparation Function
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.TheoryTransfer

noncomputable section

abbrev History := ℕ → Bool

def drop (s : History) : History := fun k => s (k + 1)

theorem continuous_drop : Continuous drop :=
  continuous_pi fun k => continuous_apply (k + 1)

def Agree (n : ℕ) (s t : History) : Prop := ∀ j < n, s j = t j

/-- A function depending on a fixed prefix is locally constant, with no
topology on the target required. -/
theorem local_of_prefix {Z : Type*} {f : History → Z} (n : ℕ)
    (h : ∀ s t, Agree n s t → f s = f t) : IsLocallyConstant f := by
  let p : History → Fin n → Bool := fun s i => s i.val
  have hp : Continuous p := continuous_pi fun i => continuous_apply i.val
  have hl := (IsLocallyConstant.iff_continuous p).mpr hp
  apply (IsLocallyConstant.iff_eventually_eq f).mpr
  intro s
  filter_upwards [hl.eventually_eq s] with t ht
  exact h t s (fun j hj => congrFun ht ⟨j, hj⟩)

/-- The indices of the two lifts in the existing BinaryArchive. -/
def stage : ℕ → ℕ
  | 0 => 2
  | k+1 => (stage k + 2)^2 + 2

def threshold (k : ℕ) := (stage k + 2)^2 + 1

theorem stage_succ (k : ℕ) : stage (k+1) = threshold k + 1 := by
  rw [stage, threshold]

theorem before_threshold (k : ℕ) : stage k < threshold k := by
  unfold threshold
  nlinarith

theorem stage_strict : StrictMono stage := strictMono_nat_of_lt_succ fun k => by
  rw [stage_succ]
  exact (before_threshold k).trans (Nat.lt_succ_self _)

def letter (k : ℕ) : FiniteStageObservable Bool where
  stage := threshold k + 1
  readout a := decide (a.val < (archiveTower (threshold k)).modes)

def beta (x : D0Continuum) : History := fun k => (letter k).eval x

/-- Upper lift is B. The comparison unfolds the original private indices. -/
theorem beta_B (x : D0Continuum) (k : ℕ) :
    beta x k = false ↔ k ∈ BinaryArchive.read (archiveHomeomorph x) := by
  simp only [beta, letter, FiniteStageObservable.eval, decide_eq_false_iff_not,
    not_lt, BinaryArchive.read, Set.mem_setOf_eq]
  rfl'

theorem continuous_beta : Continuous beta :=
  continuous_pi fun k => (letter k).continuous_eval

theorem refined_letter (k j : ℕ) (x : D0Continuum) :
    ((letter k).refineBy j).eval x = beta x k :=
  (letter k).refineBy_eval j x

def embed (s : History) : D0Continuum :=
  archiveHomeomorph.symm (BinaryArchive.write {k | s k = false})

@[simp] theorem beta_embed (s : History) : beta (embed s) = s := by
  funext k
  have h := beta_B (embed s) k
  rw [embed, archiveHomeomorph.apply_symm_apply, BinaryArchive.read_write _] at h
  change beta (embed s) k = false ↔ s k = false at h
  exact Bool.eq_iff_iff.mpr (by simpa using not_congr h)

theorem beta_onto : Surjective beta := fun s => ⟨embed s, beta_embed s⟩

/-- Read a full raw prefix at the concrete stage n_k and preserve it through
every refinement. The individual decoders compose adjacent projections. -/
theorem prefix_stage (n : ℕ) : ReadsAt (stage n)
    (fun x (i : Fin n) => beta x i.val) := by
  have each (i : Fin n) : ReadsAt (stage n) (fun x => beta x i.val) := by
    apply ReadsAt.mono (n := threshold i.val + 1)
    · exact ⟨(letter i.val).readout, fun _ => rfl⟩
    · rw [← stage_succ]
      exact stage_strict.monotone i.isLt
  choose d hd using each
  exact ⟨fun a i => d i a, fun x => funext fun i => hd i x⟩

theorem read_of_prefix {Z : Type*} {f : History → Z} (n : ℕ)
    (h : ∀ s t, Agree n s t → f s = f t) : ReadsAt (stage n) (f ∘ beta) := by
  obtain ⟨g, hg⟩ := prefix_stage n
  obtain ⟨d, hd, _⟩ := two_verifier_equalizer_descent (archiveStageProj (stage n))
    (archive_coordinate_surjective _) (f ∘ beta) (by
      intro x y e
      apply h
      intro j hj
      exact congrFun ((hg x).symm.trans ((congrArg g e).trans (hg y))) ⟨j, hj⟩)
  exact ⟨d, hd⟩

theorem no_common_stage : ¬ CommonStage beta := by
  intro h
  have hf := h.local_read.range_finite
  rw [beta_onto.range_eq] at hf
  exact Set.infinite_univ hf

theorem no_finite_menu : ¬ SeparatingMenu beta := by
  intro h
  exact no_common_stage (h.common fun k => (letter k).continuous_eval)

theorem no_continuous_comparison : ¬ Continuous (verdict beta) := by
  intro h
  exact no_common_stage ((profile_criteria beta (fun k => (letter k).continuous_eval)).2.2.mpr h)

theorem actual_residue_control :
    (archiveProjection 0 (archiveProjection 1 ⟨81, by decide⟩)).val = 0 ∧
      81 % (archiveTower 0).modes = 1 := by decide

/- Expose the recurrence only to bound the dependence of each coordinate
of the old section. The link to write is definitional. -/
open scoped Classical in
private def position (b : Set ℕ) : ℕ → ℕ
  | 0 => 0
  | n+1 => position b n + if ∃ k ∈ b, threshold k = n then (archiveTower n).modes else 0

private theorem write_position (b : Set ℕ) (n : ℕ) :
    ((BinaryArchive.write b).val n).val = position b n := by rfl'

private theorem write_of_agree (n : ℕ) (s t : History) (h : Agree n s t) :
    position {k | s k = false} n = position {k | t k = false} n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    have key (k : ℕ) (e : threshold k = n) : s k = t k :=
      h k (by have hg := before_threshold k; have hm : k ≤ stage k := stage_strict.id_le k; omega)
    have he : (∃ k ∈ {j | s j = false}, threshold k = n) ↔
        ∃ k ∈ {j | t j = false}, threshold k = n := by
      constructor
      · rintro ⟨k,hk,e⟩
        exact ⟨k, (key k e).symm.trans hk, e⟩
      · rintro ⟨k,hk,e⟩
        exact ⟨k, (key k e).trans hk, e⟩
    rw [position, position, ih (fun k hk => h k (by omega))]
    split <;> split
    · rfl
    · rename_i hs ht
      exact (ht (he.mp hs)).elim
    · rename_i hs ht
      exact (hs (he.mpr ht)).elim
    · rfl

theorem continuous_embed : Continuous embed := by
  apply archiveHomeomorph.symm.continuous.comp
  apply Continuous.subtype_mk
  apply continuous_pi (A := ArchivePoints)
  intro n
  apply IsLocallyConstant.continuous
  apply local_of_prefix n
  intro s t h
  apply Fin.ext
  exact (write_position _ _).trans ((write_of_agree n s t h).trans (write_position _ _).symm)

private theorem modes_one (n : ℕ) : 1 < (archiveTower n).modes := by
  induction n with
  | zero => decide
  | succ n ih => exact ih.trans (spectral_modes_strictly_increase n)

/-- The section is not an inverse on the whole archive. Already coordinate
zero of every written history is zero, unlike that of the constant-one thread. -/
theorem section_not_inverse : ¬ LeftInverse embed beta := by
  let a : ArchiveThreads := ⟨fun n => ⟨1, modes_one n⟩,
    fun n => Fin.ext (Nat.mod_eq_of_lt (modes_one n))⟩
  intro h
  have he := congrArg archiveHomeomorph (h (archiveHomeomorph.symm a))
  rw [embed, archiveHomeomorph.apply_symm_apply, archiveHomeomorph.apply_symm_apply] at he
  exact Nat.zero_ne_one (congrArg (fun t : ArchiveThreads => (t.val 0).val) he)

/-- Mathematical realization of raw deletion. -/
def liftDrop (x : D0Continuum) : D0Continuum := embed (drop (beta x))

theorem continuous_liftDrop : Continuous liftDrop :=
  continuous_embed.comp (continuous_drop.comp continuous_beta)

theorem liftDrop_law (x : D0Continuum) : beta (liftDrop x) = drop (beta x) :=
  beta_embed _

def rawReader : FutureExecution where
  State := History
  Action := Unit
  Test := Unit
  Outcome := Bool
  step _ := drop
  observe s _ := s 0

def archiveReader (U : D0Continuum → D0Continuum) : FutureExecution where
  State := D0Continuum
  Action := Unit
  Test := Unit
  Outcome := Bool
  step _ := U
  observe x _ := beta x 0

def rawInterpretation (U : D0Continuum → D0Continuum)
    (law : ∀ x, beta (U x) = drop (beta x)) :
    Interpretation (archiveReader U) rawReader where
  stateMap := beta
  actionWord a := [a]
  testMap := id
  outcomeMap := id
  outcome_injective := injective_id
  step_commutes _ := law
  observe_commutes _ _ := rfl

theorem raw_profile (s : History) (w : List Unit) :
    rawReader.profile s w () = s w.length := by
  induction w generalizing s with
  | nil => rfl
  | cons a w ih => exact ih (drop s)

theorem archive_profile (U : D0Continuum → D0Continuum)
    (law : ∀ x, beta (U x) = drop (beta x)) (x : D0Continuum) (w : List Unit) :
    (archiveReader U).profile x w () = beta x w.length := by
  let I := rawInterpretation U law
  have hw : I.compile w = w := by
    induction w with
    | nil => rfl
    | cons a v ih =>
      change a :: I.compile v = a :: v
      rw [ih]
  have hp := I.profile_commutes x w ()
  rw [hw] at hp
  exact hp.symm.trans (raw_profile _ _)

theorem archive_profile_eq_iff (U : D0Continuum → D0Continuum)
    (law : ∀ x, beta (U x) = drop (beta x)) (x y : D0Continuum) :
    (archiveReader U).profile x = (archiveReader U).profile y ↔ beta x = beta y := by
  constructor
  · intro he
    funext n
    have h := congrFun (congrFun he (List.replicate n ())) ()
    rw [archive_profile U law, archive_profile U law] at h
    change beta x (List.replicate n ()).length = beta y (List.replicate n ()).length at h
    simpa using h
  · intro he
    funext w t
    cases t
    rw [archive_profile U law, archive_profile U law, he]

end
end D0.Condensed.Records
