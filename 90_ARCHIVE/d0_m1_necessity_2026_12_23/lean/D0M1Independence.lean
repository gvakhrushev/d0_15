import D0M1Price

/-!
The exact original propositions of GRFinish. No hypothesis is changed inside
the implication being tested. One observed setting may be changed at a time.
-/
namespace D0.M1Test
open D0.GRFinish Filter Topology
open D0.Foundation.VerifiabilityNecessity
open D0.Foundation.EmpiricalTheoryFactorization
open D0.Foundation.M1ClassAdmissibility
open D0.Foundation.VerificationCore

theorem tests_iff (a : Setup) (x : Pair) :
    (family a).tests x Reading.bound ↔ contact a x 0 true = true := by
  constructor
  · intro h
    exact (contact_exact a x 0 true).mp (h 0 0 0 true)
  · intro h _ _ i s
    apply (contact_exact a x i s).mpr
    by_cases e : i = 0
    · subst i
      cases s
      · simp [contact] at h ⊢
        exact h.imp_left Eq.symm
      · exact h
    · have b : (i == 0) = false := by simpa using e
      simp [contact, flag, b]

theorem possible_iff (a : Setup) (x : Pair) :
    (family a).tests x Reading.possible ↔ contact a x 0 true = true :=
  ((family a).capacity x).trans (tests_iff a x)

theorem contact_eq (a : Setup) (x : Pair) :
    contact a x 0 true = true ↔ x.1 = x.2 ∨ (a.defer = true ∧ x.2 = true) := by
  simp [contact, terminal, flag]

theorem required (a : Setup) (t : (family a).Tape) (h : (family a).issued t) :
    (family a).tests t Reading.possible := by
  exact (possible_iff a t).mpr (Bool.and_eq_true_iff.mp h).1

theorem admission_iff (a : Setup) : (family a).Admission ↔ a.shared = false := by
  constructor
  · intro adm
    have p := adm.allowed (true,true) trivial ((possible_iff a _).mpr
      ((contact_eq a _).mpr (Or.inl rfl)))
    change deliver a (true,true) = true at p
    simpa [deliver, free, both, contact, flag] using p
  · intro e
    refine ⟨required a, ?_⟩
    intro x _ h
    have p := (possible_iff a x).mp h
    change deliver a x = true
    simp [deliver, free, e, p]

theorem price_iff (a : Setup) : (family a).Work ↔ a.reread = false := by
  rw [work_iff]
  refine ⟨?_, amount_eq a⟩
  intro h
  have e := h (true,true)
  cases b : a.reread
  · rfl
  · norm_num [amount, contrast, ticks, flag, defect, b] at e

theorem forward (a : Setup) (t : (family a).Tape) (x : (family a).Field)
    (e : (family a).tends t x)
    (h : Tendsto (fun n => ‖((family a).stage t n).source‖) atTop (𝓝 0)) :
    (family a).solves x := by
  change t = x at e
  subst x
  change Tendsto (fun _ : ℕ => ‖component (defect t)‖) atTop (𝓝 0) at h
  have dz := (component_zero _).mp (norm_eq_zero.mp
    (tendsto_nhds_unique tendsto_const_nhds h))
  exact (solves_iff a t).mpr ((defect_zero t).mp dz)

theorem backward (a : Setup) (x : (family a).Field) (sol : (family a).solves x) :
    ∃ t, (family a).liftCandidate t ∧ (family a).tends t x ∧
      (family a).tests t Reading.bound :=
  ⟨x,trivial,rfl,(tests_iff a x).mpr
    ((contact_eq a x).mpr (Or.inl ((solves_iff a x).mp sol)))⟩

theorem limits_iff (a : Setup) : (family a).Limits ↔ a.defer = false := by
  constructor
  · intro l
    cases e : a.defer
    · rfl
    · have b := (tests_iff a (false,true)).mpr ((contact_eq a _).mpr (Or.inr ⟨e,rfl⟩))
      have d := (small_iff a (false,true) (defect (false,true))).mp (l.count _ b)
      exact absurd ((defect_zero _).mp d) (by decide)
  · intro e
    refine ⟨⟨(false,false), mixed_ne _, (solves_iff a _).mpr rfl⟩,
      ⟨(true,false),(true,false),rfl,fun h => absurd ((solves_iff a (true,false)).mp h) (by decide)⟩,
      ?_,forward a, backward a⟩
    intro t h
    have c := (contact_eq a t).mp ((tests_iff a t).mp h)
    apply (small_iff a t (defect t)).mpr
    apply (defect_zero t).mpr
    exact c.resolve_right (fun p => Bool.false_ne_true (e.symm.trans p.1))

/-- All three premises are necessary for the original endpoint on this
one explicitly defined class. This does not make them verification laws. -/
theorem endpoint_iff (a : Setup) : (family a).Conclusion ↔
    (family a).Admission ∧ (family a).Work ∧ (family a).Limits := by
  constructor
  · intro c
    have h11 := (c.2.2.2.2 (true,true)).mp ((solves_iff a _).mpr rfl)
    obtain ⟨t,issued,tends,still⟩ := h11
    change t = (true,true) at tends
    subst t
    refine ⟨(admission_iff _).mpr ?_,(price_iff _).mpr ?_,(limits_iff _).mpr ?_⟩
    · change deliver a (true,true) = true at issued
      simpa [deliver, free, both, contact, flag] using issued
    · have h := (stationary_iff a (true,true)).mp still
      cases b : a.reread
      · rfl
      · norm_num [amount, contrast, ticks, flag, b] at h
    · cases b : a.defer
      · rfl
      · have admitted : (family a).issued (false,true) := by
          change deliver a (false,true) = true
          simp [deliver, contact, terminal, flag, b, free, both]
        have h := (stationary_iff a (false,true)).mp (c.2.1 _ admitted)
        have v : a.reread = false := by
          have on := (stationary_iff a (true,true)).mp still
          cases rr : a.reread
          · rfl
          · norm_num [amount, contrast, ticks, flag, rr] at on
        norm_num [amount, contrast, ticks, flag, v] at h
  · rintro ⟨adm,w,l⟩
    exact (family a).sameFamily l adm w

theorem nonvacuous (a : Setup) :
    (family a).issued (false,false) ∧ (family a).stationary (false,false) ∧
    ¬ (family a).issued (true,false) ∧ ¬ (family a).stationary (true,false) := by
  rw [stationary_iff, stationary_iff]
  change deliver a (false,false) = true ∧ _ ∧ ¬ deliver a (true,false) = true ∧ _
  norm_num [deliver, free, both, contact, flag, terminal, amount, contrast, ticks]

theorem positive_control : (family ordinary).Conclusion :=
  (endpoint_iff _).mpr ⟨(admission_iff _).mpr rfl,(price_iff _).mpr rfl,
    (limits_iff _).mpr rfl⟩

theorem without_admission :
    ¬ (family busy).Admission ∧ (family busy).Work ∧ (family busy).Limits ∧
    ¬ (family busy).Conclusion := by
  rw [endpoint_iff, admission_iff, price_iff, limits_iff]
  decide

theorem without_work :
    (family extra).Admission ∧ ¬ (family extra).Work ∧ (family extra).Limits ∧
    ¬ (family extra).Conclusion := by
  rw [endpoint_iff, admission_iff, price_iff, limits_iff]
  decide

theorem without_limits :
    (family wide).Admission ∧ (family wide).Work ∧ ¬ (family wide).Limits ∧
    ¬ (family wide).Conclusion := by
  rw [endpoint_iff, admission_iff, price_iff, limits_iff]
  decide

/-- The complete record, including its cost, in every finite future experiment. -/
def instrument : CatalogueSystem where
  Candidate := Setup
  Catalogue := Bool
  Output := Pair → List Request → List Receipt × Bool
  eval a b x w :=
    let h := apparatus.run w [sample a x]
    (receipt h, replay b (h,[sample a x]))

theorem instrument_M1 (a : Setup) : M1ClassAdmissible instrument a := by
  intro b c
  change Bool at b c
  funext x w
  change (receipt _, replay b _) = (receipt _, replay c _)
  cases b <;> cases c <;> simp [replay, compareRecords, ne_comm]

theorem no_forcing :
    (∀ a : Setup, M1ClassAdmissible instrument a) ∧
    VerificationContract verifiedTheory.protocol ∧
    ¬ CatalogueOutsourced verifiedTheory.protocol ∧
    (¬ ∀ a : Setup, M1ClassAdmissible instrument a → (family a).Work →
      (family a).Limits → (family a).Admission) ∧
    (¬ ∀ a : Setup, M1ClassAdmissible instrument a → (family a).Admission →
      (family a).Limits → (family a).Work) ∧
    (¬ ∀ a : Setup, M1ClassAdmissible instrument a → (family a).Admission →
      (family a).Work → (family a).Limits) ∧
    (¬ ∀ a : Setup, M1ClassAdmissible instrument a → (family a).Conclusion) := by
  have a := without_admission
  have w := without_work
  have l := without_limits
  exact ⟨instrument_M1, verifiedTheory.contract, (verification_core verifiedTheory).2.1,
    fun h => a.1 (h busy (instrument_M1 busy) a.2.1 a.2.2.1),
    fun h => w.2.1 (h extra (instrument_M1 extra) w.1 w.2.2.1),
    fun h => l.2.2.1 (h wide (instrument_M1 wide) l.1 l.2.1),
    fun h => l.2.2.2 (h wide (instrument_M1 wide))⟩
end D0.M1Test
