import D0.Condensed.RecordTower

/-!
# The stopped reader and the exact data machine

An action deletes a single raw letter while the budget is positive. At zero,
every action is the identity and the answer is none. Program order, signals,
and test outcomes are all explicit.
-/

namespace D0.Condensed.Records

open D0.Foundation D0.Foundation.EmpiricalTheoryFactorization
open D0.Foundation.TheoryTransfer D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore Function

noncomputable section

abbrev Commands := List Unit
abbrev Answer := Option Bool
abbrev Budgeted := ℕ × History

def advance : Budgeted → Budgeted
  | (0, s) => (0, s)
  | (n+1, s) => (n+1 - cost (s 0), drop s)

def observe : Budgeted → Answer
  | (0, _) => none
  | (_+1, s) => some (s 0)

def source : FutureExecution where
  State := Budgeted
  Action := Unit
  Test := Unit
  Outcome := Answer
  step _ := advance
  observe p _ := observe p

/-- An executable stopped interpreter. No real input is needed after decoding. -/
def play (u : List Bool) (w : Commands) : Answer := u[w.length]?

theorem source_play (h : ℕ) (s : History) (w : Commands) :
    source.profile (h, s) w () = play (cut h s) w := by
  induction w generalizing h s with
  | nil =>
    cases h with
    | zero => rw [cut_zero]; rfl
    | succ n => rw [cut_succ]; rfl
  | cons a w ih =>
    refine (source.profile_step a (h,s) w ()).symm.trans ?_
    cases h with
    | zero =>
      change source.profile (0, s) w () = _
      rw [ih, cut_zero]
      simp [play]
    | succ n =>
      change source.profile (n+1-cost (s 0), drop s) w () = _
      rw [ih, cut_succ n s]
      simp [play]

theorem play_injective : Injective play := by
  intro u v he
  apply List.ext_getElem?
  intro i
  have e := congrFun he (List.replicate i ())
  simpa [play] using e

theorem profile_eq_iff (h : ℕ) (s t : History) :
    source.profile (h, s) = source.profile (h, t) ↔ cut h s = cut h t := by
  constructor
  · intro he
    apply play_injective
    funext w
    rw [← source_play, ← source_play, he]
  · intro he
    funext w q
    cases q
    rw [source_play, source_play, he]

theorem verified_cut (E : TheoryVerification source.futureEmpiricalTheory)
    (h : ℕ) (s t : History) :
    representedRecord E (h, s) = representedRecord E (h, t) ↔ cut h s = cut h t :=
  (representedRecord_eq_iff E _ _).trans (profile_eq_iff _ _ _)

abbrev Packed := Σ h : ℕ, Y h

def pack (p : Budgeted) : Packed := ⟨p.1, record p.1 p.2⟩

def forget (p : Packed) : ℕ × (ℝ × Bool) := (p.1, p.2.val)

theorem forget_injective : Injective forget := by
  rintro ⟨n, y⟩ ⟨m, v⟩ e
  change (n, y.val) = (m, v.val) at e
  obtain ⟨rfl, hv⟩ := Prod.mk.inj e
  rw [show y = v from Subtype.ext hv]

/-- The two inverse affine branches. -/
def undo (a : Bool) (p : ℝ) := if a then p / r else (p-r) / r^2

theorem undo_first (s : History) : undo (s 0) (z s) = z (drop s) := by
  obtain ⟨a, t, rfl⟩ := split_history s
  cases a
  · rw [undo, put_zero, if_neg Bool.false_ne_true, z_B, add_sub_cancel_left, drop_put,
        mul_div_cancel_left₀ _ (pow_pos r_pos 2).ne']
  · rw [undo, put_zero, if_pos rfl, z_A, drop_put, mul_div_cancel_left₀ _ r_pos.ne']

/-- Operate on the visible pair. Neither an input stream nor a lift is an
argument. The inaccessible empty word at positive budget is totalized. -/
def compute (h : ℕ) (y : ℝ × Bool) : List Bool → ℕ × (ℝ × Bool)
  | [] => (h, y)
  | a :: u =>
    let k := h - cost a
    (k, undo a y.1, decide (rank k u % 2 = 1))

def nextData (p : Packed) := compute p.1 p.2.val (read p.1 p.2)

theorem next_pack (p : Budgeted) : nextData (pack p) = forget (pack (advance p)) := by
  rcases p with ⟨h, s⟩
  change compute h (data h s) (read h (record h s)) = _
  rw [read_record]
  cases h with
  | zero => rw [cut_zero]; rfl
  | succ n =>
    rw [cut_succ, compute]
    simp only [data, undo_first]
    rfl

theorem pack_surj : Surjective pack := by
  rintro ⟨n, y⟩
  obtain ⟨s, rfl⟩ := record_surj _ y
  exact ⟨(n, s), rfl⟩

theorem next_mem (p : Packed) : (nextData p).2 ∈ Set.range (data (nextData p).1) := by
  obtain ⟨q, rfl⟩ := pack_surj p
  rw [next_pack]
  exact ⟨(advance q).2, rfl⟩

def stepData (p : Packed) : Packed := ⟨(nextData p).1, ⟨(nextData p).2, next_mem p⟩⟩

theorem step_pack (p : Budgeted) : stepData (pack p) = pack (advance p) :=
  forget_injective (next_pack p)

def target : FutureExecution where
  State := Packed
  Action := Unit
  Test := Unit
  Outcome := Answer
  step _ := stepData
  observe p _ := (read p.1 p.2).head?

def interpretation : Interpretation source target where
  stateMap := pack
  actionWord a := [a]
  testMap := id
  outcomeMap := id
  outcome_injective := injective_id
  step_commutes _ p := (step_pack p).symm
  observe_commutes := by
    rintro ⟨h,s⟩ _
    change (read h (record h s)).head? = observe (h, s)
    rw [read_record]
    cases h with
    | zero => rw [cut_zero]; rfl
    | succ n => rw [cut_succ]; rfl

@[simp] theorem compile_same (w : Commands) : interpretation.compile w = w := by
  induction w with
  | nil => rfl
  | cons a w ih =>
    change a :: interpretation.compile w = a :: w
    rw [ih]

/-- Application of the owned transfer theorem to *all* finite commands. -/
theorem transfer (h : ℕ) (s : History) (w : Commands) :
    target.profile (pack (h,s)) w () = source.profile (h,s) w () := by
  have H := interpretation.profile_commutes (h,s) w ()
  rw [compile_same] at H
  exact H

theorem step_zero (y : Y 0) : stepData ⟨0, y⟩ = ⟨0, y⟩ := by
  obtain ⟨s, rfl⟩ := record_surj 0 y
  exact step_pack (0,s)

theorem target_read (h : ℕ) (y : Y h) (w : Commands) :
    target.profile ⟨h,y⟩ w () = play (read h y) w := by
  obtain ⟨s, rfl⟩ := record_surj h y
  rw [read_record]
  exact (transfer h s w).trans (source_play _ _ _)

/-- Budgeted execution on the archive itself. The admissibility of U is
separate. Its only mathematical law here is deletion of the visible letter. -/
def archiveSource (U : D0Continuum → D0Continuum) : FutureExecution where
  State := ℕ × D0Continuum
  Action := Unit
  Test := Unit
  Outcome := Answer
  step _ p := match p with
    | (0, x) => (0, x)
    | (n+1, x) => (n+1 - cost (beta x 0), U x)
  observe p _ := observe (p.1, beta p.2)

def archiveInterpretation (U : D0Continuum → D0Continuum)
    (law : ∀ x, beta (U x) = drop (beta x)) :
    Interpretation (archiveSource U) source where
  stateMap p := (p.1, beta p.2)
  actionWord a := [a]
  testMap := id
  outcomeMap := id
  outcome_injective := injective_id
  step_commutes := by
    rintro _ ⟨n, x⟩
    cases n with
    | zero => rfl
    | succ n => exact congrArg (fun s => (n+1-cost (beta x 0),s)) (law x)
  observe_commutes _ _ := rfl

theorem archive_source_profile (U : D0Continuum → D0Continuum)
    (law : ∀ x, beta (U x) = drop (beta x)) (h : ℕ) (x : D0Continuum) (w : Commands) :
    (archiveSource U).profile (h,x) w () = source.profile (h,beta x) w () := by
  let I := archiveInterpretation U law
  have hw : I.compile w = w := by
    induction w with
    | nil => rfl
    | cons a w ih =>
      change a :: I.compile w = a :: w
      rw [ih]
  have H := I.profile_commutes (h,x) w ()
  rw [hw] at H
  exact H.symm

theorem archive_verified {U : D0Continuum → D0Continuum}
    (law : ∀ x, beta (U x) = drop (beta x))
    (E : TheoryVerification (archiveSource U).futureEmpiricalTheory)
    (h : ℕ) (x y : D0Continuum) :
    representedRecord E (h,x) = representedRecord E (h,y) ↔ cut h (beta x) = cut h (beta y) := by
  rw [representedRecord_eq_iff, ← profile_eq_iff]
  constructor
  · intro e
    funext w q
    cases q
    rw [← archive_source_profile U law, ← archive_source_profile U law, e]
  · intro e
    funext w q
    cases q
    rw [archive_source_profile U law, archive_source_profile U law, e]

/-- A single archive level suffices for the whole infinite menu of words when
the initial budget is fixed. Only the outputs, not z itself, factor here. -/
theorem archive_target_stage (h : ℕ) :
    ReadsAt (stage h) (fun x (w : Commands) => target.profile (pack (h,beta x)) w ()) := by
  obtain ⟨g, hg⟩ := cut_at_stage h
  refine ⟨fun a => play (g a), fun x => ?_⟩
  funext w
  change play (g (archiveStageProj (stage h) x)) w = target.profile (pack (h,beta x)) w ()
  rw [hg, transfer, source_play]
  rfl

theorem archive_stage_programs (U : D0Continuum → D0Continuum)
    (law : ∀ x, beta (U x) = drop (beta x)) (h : ℕ) :
    ReadsAt (stage h) (fun x (w : Commands) => (archiveSource U).profile (h,x) w ()) := by
  obtain ⟨g, hg⟩ := archive_target_stage h
  refine ⟨g, fun x => ?_⟩
  funext w
  rw [hg]
  change target.profile (pack (h,beta x)) w () = (archiveSource U).profile (h,x) w ()
  rw [archive_source_profile U law, transfer]

/-- A memory with K possible states and no analog side information. -/
def Fits (h K : ℕ) : Prop := ∃ (b : History → Fin K) (d : Fin K → Commands → Answer),
  ∀ s w, d (b s) w = source.profile (h,s) w ()

theorem memory_iff (h K : ℕ) : Fits h K ↔ count h ≤ K := by
  constructor
  · rintro ⟨b, d, hd⟩
    choose s hs using fun i : Fin (count h) => index_onto h i i.isLt
    have hinj : Injective (fun i => b (s i)) := by
      intro i j e
      have same : source.profile (h, s i) = source.profile (h, s j) := by
        funext w t
        cases t
        rw [← hd, ← hd, show b (s i) = b (s j) from e]
      apply Fin.ext
      rw [← hs i, ← hs j]
      exact (index_eq_iff _ _ _).mpr ((profile_eq_iff _ _ _).mp same)
    simpa using Fintype.card_le_of_injective _ hinj
  · intro hk
    let b : History → Fin K := fun s => ⟨index h s, (index_lt h s).trans_le hk⟩
    refine ⟨b, fun i => play (cut h (invFun b i)), fun s w => ?_⟩
    have he : b (invFun b (b s)) = b s := invFun_eq ⟨s, rfl⟩
    have hc := (index_eq_iff h (invFun b (b s)) s).mp (congrArg Fin.val he)
    change play (cut h (invFun b (b s))) w = _
    rw [source_play, hc]

theorem archive_memory_iff (h K : ℕ) :
    (∃ (b : D0Continuum → Fin K) (d : Fin K → Commands → Answer),
      ∀ x w, d (b x) w = target.profile (pack (h,beta x)) w ()) ↔ count h ≤ K := by
  rw [← memory_iff]
  constructor
  · rintro ⟨b, d, hd⟩
    exact ⟨b ∘ embed, d, fun s w => by rw [comp_apply, hd, transfer, beta_embed]⟩
  · rintro ⟨b, d, hd⟩
    exact ⟨b ∘ beta, d, fun x w => by rw [comp_apply, hd, transfer]⟩

/-- No coordinate-only observation or update can meet the primitive diagrams
at a positive budget. -/
theorem neither_diagram (h : ℕ) :
    (¬ ∃ f : ℝ → Answer, ∀ s, f (z s) = observe (h+1, s)) ∧
    (¬ ∃ g : ℝ → ℝ, ∀ s, g (z s) = z (advance (h+1,s)).2) := by
  constructor
  · rintro ⟨f, hf⟩
    have ha := hf (put true allB)
    have hb := hf (put false allA)
    simp [observe] at ha hb
    exact Bool.false_ne_true (Option.some.inj (hb.symm.trans ha))
  · rintro ⟨g, hg⟩
    have ha := hg (put true allB)
    have hb := hg (put false allA)
    simp [advance] at ha hb
    exact one_ne_zero (ha.symm.trans hb)

end
end D0.Condensed.Records
