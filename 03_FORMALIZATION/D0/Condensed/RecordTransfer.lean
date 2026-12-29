import D0.Condensed.RecordStage
import D0.Condensed.RecordAction
import D0.Condensed.RecordLabelBudget
import Mathlib.Order.Interval.Set.Infinite

/-!
# Exact and noisy finite programs on the D0 archive

The budget is public and never replenished. A measurement is made once.
All necessary bounds allow even a discontinuous tag of the whole archive,
including distinctions invisible to beta. The constructions use only beta.
-/

namespace D0.Condensed.Records

open D0.Foundation D0.Foundation.EmpiricalTheoryFactorization
open D0.Foundation.TheoryTransfer Function

noncomputable section

/-- Exact transfer, composing both interpretations on the same preparation. -/
theorem archive_transfer {U : D0Continuum → D0Continuum}
    (law : ∀ x, beta (U x) = drop (beta x)) (h : ℕ) (x : D0Continuum) (w : Commands) :
    (archiveSource U).profile (h,x) w () = target.profile (pack (h,beta x)) w () :=
  (archive_source_profile U law h x w).trans (transfer h (beta x) w).symm

theorem visible_transfer {U : D0Continuum → D0Continuum} {h : ℕ}
    (law : VisibleDeletion U h) (x : D0Continuum) (w : Commands) :
    (archiveSource U).profile (h,x) w () = target.profile (pack (h,beta x)) w () :=
  ((sameAnswers_iff U h).mpr law x w).trans (transfer h (beta x) w).symm

theorem visible_first_stage {U : D0Continuum → D0Continuum} {n : ℕ}
    (law : VisibleDeletion U (n+1)) (j : ℕ) :
    ReadsAt j (fun x (w : Commands) => (archiveSource U).profile (n+1,x) w ()) ↔
      stage (n+1) ≤ j := by
  have e : (fun x (w : Commands) => (archiveSource U).profile (n+1,x) w ()) =
      (fun x (w : Commands) => (archiveSource liftDrop).profile (n+1,x) w ()) := by
    funext x w
    exact (visible_transfer law x w).trans (archive_transfer liftDrop_law _ _ _).symm
  rw [e]
  exact first_stage_iff liftDrop_law n j

/-- The data may come from any fixed sensor. Only the relation specifying
the possible readings is involved. This gives both directions of the interface
for another readout without identifying that readout with z. -/
theorem sensor_iff {X : Type*} (h : ℕ) (allowed : History → X → Prop) :
    (∃ D : X → List Bool, ∀ s a, allowed s a → D a = cut h s) ↔
    (∃ F : X → Commands → Answer, ∀ s a, allowed s a →
      ∀ w, F a w = target.profile (pack (h,s)) w ()) := by
  constructor
  · rintro ⟨D,hD⟩
    refine ⟨fun a => play (D a), fun s a ha w => ?_⟩
    change play (D a) w = _
    rw [hD s a ha, transfer, source_play]
  · rintro ⟨F,hF⟩
    refine ⟨fun a => invFun play (F a), fun s a ha => ?_⟩
    have he : F a = play (cut h s) := by
      funext w
      rw [hF s a ha w, transfer, source_play]
    exact (congrArg (invFun play) he).trans (Function.leftInverse_invFun play_injective (cut h s))

/-- Required outputs after measuring a noisy coordinate and a single
error-free label, including the empty program and all words after stopping. -/
def ArchivePrograms (U : D0Continuum → D0Continuum) (h : ℕ) (ε : ℝ) (Tag : Type) : Prop :=
  ∃ (b : D0Continuum → Tag) (F : Tag → ℝ → Commands → Answer),
    ∀ x y, |y - z (beta x)| ≤ ε → ∀ w, F (b x) y w = (archiveSource U).profile (h,x) w ()

theorem programs_iff {U : D0Continuum → D0Continuum}
    {h : ℕ} (law : VisibleDeletion U h) (ε : ℝ) (Tag : Type) :
    ArchivePrograms U h ε Tag ↔
      ∃ (b : History → Tag) (D : Tag → ℝ → List Bool),
        ∀ s y, |y - z s| ≤ ε → D (b s) y = cut h s := by
  constructor
  · rintro ⟨b,F,hF⟩
    let ok (s : History) (a : Tag × ℝ) := b (embed s) = a.1 ∧ |a.2 - z s| ≤ ε
    have hF' : ∀ s a, ok s a → ∀ w, F a.1 a.2 w = target.profile (pack (h,s)) w () := by
      rintro s ⟨i,y⟩ ⟨hi, hy⟩ w
      change b (embed s) = i at hi
      subst i
      have hx := hF (embed s) y (by rw [beta_embed]; exact hy) w
      rw [visible_transfer law, beta_embed] at hx
      exact hx
    obtain ⟨D,hD⟩ := (sensor_iff h ok).mpr ⟨fun a => F a.1 a.2, hF'⟩
    exact ⟨b ∘ embed, fun i y => D (i,y), fun s y hy => hD s _ ⟨rfl,hy⟩⟩
  · rintro ⟨b,D,hD⟩
    refine ⟨b ∘ beta, fun i y => play (D i y), fun x y hy w => ?_⟩
    change play (D (b (beta x)) y) w = _
    rw [hD _ _ hy, visible_transfer law, transfer, source_play]

/-- Sharp capacity for simultaneous recovery of *all* program answers. -/
theorem archive_label_budget {U : D0Continuum → D0Continuum}
    {h : ℕ} (law : VisibleDeletion U h) (K : ℕ) (ε : ℝ) (he : 0 ≤ ε) :
    ArchivePrograms U h ε (Fin K) ↔ ∀ y, (possible h ε y).ncard ≤ K :=
  (programs_iff law ε (Fin K)).trans (label_budget h K ε he)

theorem archive_sharp_bit {U : D0Continuum → D0Continuum}
    {h : ℕ} (law : VisibleDeletion U h) (hh : 2 ≤ h) (ε : ℝ) :
    ArchivePrograms U h ε Bool ↔ 2 * ε < r ^ (h+1) :=
  (programs_iff law ε Bool).trans (sharp_bit h hh ε)

theorem small_budget (U : D0Continuum → D0Continuum) (ε : ℝ) :
    ArchivePrograms U 0 ε Bool ∧ ArchivePrograms U 1 ε Bool := by
  have one : VisibleDeletion U 1 := by
    intro x
    rw [show 1 - cost (beta x 0) = 0 by have := cost_bounds (beta x 0); omega]
    simp
  exact ⟨(programs_iff (one.mono (Nat.zero_le _)) ε Bool).mpr
      ⟨fun _ => false, fun _ _ => [], budget_zero ε⟩,
    (programs_iff one ε Bool).mpr ⟨fun s => s 0, fun a _ => [a], budget_one ε⟩⟩

/-- Concrete application. The actual archive endomorphism and the noisy
decoder are supplied. No inversion of the next noisy real is required. -/
theorem noisy_archive_transfer {h : ℕ} {ε : ℝ} (safe : 2 * ε < r ^ (h+1))
    (x : D0Continuum) (y : ℝ) (hy : |y - z (beta x)| ≤ ε) (w : Commands) :
    play (noisyRead h ε (label h (beta x)) y) w =
      (archiveSource liftDrop).profile (h,x) w () := by
  rw [noisy_correct safe (beta x) y hy, archive_transfer liftDrop_law, transfer, source_play]

/-- An executable reader using only a finite list after one measurement.
Its state type allows all budgets. At fixed initial h the reachable inputs
are precisely described by the cut and its suffixes. -/
def wordReader : FutureExecution where
  State := List Bool
  Action := Unit
  Test := Unit
  Outcome := Answer
  step _ u := u.tail
  observe u _ := u.head?

def wordInterpretation : Interpretation source wordReader where
  stateMap p := cut p.1 p.2
  actionWord a := [a]
  testMap := id
  outcomeMap := id
  outcome_injective := injective_id
  step_commutes := by
    rintro _ ⟨n,s⟩
    change cut (advance (n,s)).1 (advance (n,s)).2 = (cut n s).tail
    cases n with
    | zero => change cut 0 s = (cut 0 s).tail; rw [cut_zero]; rfl
    | succ n => rw [cut_succ n]; rfl
  observe_commutes := by
    rintro ⟨h,s⟩ _
    change (cut h s).head? = observe (h,s)
    cases h with
    | zero => rw [cut_zero]; rfl
    | succ n => rw [cut_succ]; rfl

theorem run_decoded {h : ℕ} {s : History} {u : List Bool} (hu : u = cut h s)
    (w : Commands) : wordReader.profile u w () = source.profile (h,s) w () := by
  have hw : wordInterpretation.compile w = w := by
    induction w with
    | nil => rfl
    | cons a w ih =>
      change a :: wordInterpretation.compile w = a :: w
      rw [ih]
  have H := wordInterpretation.profile_commutes (h,s) w ()
  rw [hw] at H
  rw [hu]
  exact H

/-- Actual transitions on the decoded list suffice at the stated precision. -/
theorem noisy_run_archive {U : D0Continuum → D0Continuum}
    {h : ℕ} (law : VisibleDeletion U h) {ε : ℝ}
    (safe : 2 * ε < r ^ (h+1)) (x : D0Continuum) (y : ℝ)
    (hy : |y - z (beta x)| ≤ ε) (w : Commands) :
    wordReader.profile (noisyRead h ε (label h (beta x)) y) w () =
      (archiveSource U).profile (h,x) w () :=
  (run_decoded (noisy_correct safe (beta x) y hy) w).trans
    ((sameAnswers_iff U h).mpr law x w).symm

/-- A discrete continuous query descending through z is constant. -/
theorem discrete_z {Q : Type*} [TopologicalSpace Q] [DiscreteTopology Q]
    (f : History → Q) (hf : Continuous f)
    (desc : ∀ s t, z s = z t → f s = f t) (s t : History) : f s = f t := by
  let d : History → Set.range z := Set.rangeFactorization z
  have hd : Continuous d := continuous_z.subtype_mk _
  have surj : Surjective d := by
    rintro ⟨_,u,rfl⟩
    exact ⟨u,rfl⟩
  obtain ⟨g,hg,_⟩ := (continuous_readout_iff d hd surj f hf).mp
    (fun u v e => desc u v (congrArg Subtype.val e))
  letI : PreconnectedSpace (Set.range z) :=
    isPreconnected_iff_preconnectedSpace.mp (by rw [range_z]; exact isPreconnected_Icc)
  rw [← hg s, ← hg t]
  exact ((IsLocallyConstant.iff_continuous g).mpr g.continuous).apply_eq_of_preconnectedSpace _ _

/-- Cost in *cut depth* for a sensor that must approximate z within the
strict one-bit tolerance. Directly reading a coarser cut is a different task. -/
theorem precision_depth (h m : ℕ) :
    (∃ ε : ℝ, 2 * ε < r ^ (h+1) ∧ ∃ g : List Bool → ℝ,
      ∀ s, |g (cut m s) - z s| ≤ ε) ↔ h + 2 ≤ m := by
  constructor
  · rintro ⟨ε, he, estimate⟩
    exact (pow_lt_pow_iff_right_of_lt_one₀ r_pos r_lt).mp
      (((minimax m ε).mp estimate).trans_lt he)
  · intro hm
    refine ⟨r ^ m / 2, ?_, (minimax _ _).mpr (by linarith)⟩
    rw [show (2 : ℝ) * (r ^ m / 2) = r ^ m by ring]
    exact pow_lt_pow_right_of_lt_one₀ r_pos r_lt hm

/-- The analog coordinate has no common stage, even though each fixed
budget's entire response function does (`archive_stage_programs`). -/
theorem no_coordinate_stage : ¬ CommonStage (z ∘ beta) := by
  intro hyp
  have sub : Set.Icc (0 : ℝ) 1 ⊆ Set.range (z ∘ beta) := by
    rw [← range_z]
    rintro _ ⟨s,rfl⟩
    exact ⟨embed s, by rw [comp_apply, beta_embed]⟩
  exact (Set.Icc_infinite zero_lt_one) (hyp.local_read.range_finite.subset sub)

end
end D0.Condensed.Records
