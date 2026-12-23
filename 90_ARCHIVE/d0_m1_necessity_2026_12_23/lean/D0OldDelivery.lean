import D0M1Controls

/-!
A second request at one and the same old connector. All future records
can still be perfectly verified. Four independently possible pairs of old
letters cannot be recovered from one received bit before the other arrives.
-/
namespace D0.Delivery
open D0.GRFinish

abbrev Letters := Bool × Bool

def requested (same : Bool) (l : Letters) := (l.1, if same then l.1 else l.2)
def enough (same : Bool) : Prop :=
  ∃ send : Letters → Bool, ∃ read : Bool → Letters,
    ∀ l, read (send l) = requested same l

theorem enough_iff (same : Bool) : enough same ↔ same = true := by
  cases same
  · constructor
    · rintro ⟨s,r,h⟩
      have left : Function.LeftInverse r s := fun l => h l
      have z := Fintype.card_le_of_injective _ left.injective
      simp [Letters] at z
    · intro h
      contradiction
  · exact ⟨fun _ => rfl, fun _ => ⟨Prod.fst,fun b => (b,b),fun _ => rfl⟩⟩

/-- A single public collision for the actual old signal. The whole archive
contains both letters after the deadline. -/
theorem collision :
    (¬ ∃ read : Bool → Letters, ∀ l : Letters, read l.1 = requested false l) ∧
    (∃ read : Letters → Letters, ∀ l : Letters, read l = requested false l) := by
  exact ⟨fun ⟨r,h⟩ => Bool.false_ne_true ((enough_iff _).mp ⟨Prod.fst,r,h⟩),⟨id,fun _ => rfl⟩⟩

/-- The question may refer to a common existing name or to two different
names. The equality bit is computed before the presentations. -/
def room (F : Family) (aliases : F.Tape → ℕ → Bool) (t : F.Tape) := ∀ k, enough (aliases t k)

def atOnePort (F : Family) (aliases : F.Tape → ℕ → Bool) : Family :=
  {F with issued := fun t => F.issued t ∧ room F aliases t}

theorem same_questions (F : Family) (aliases : F.Tape → ℕ → Bool) (t : F.Tape) :
    (atOnePort F aliases).issued t ↔ F.issued t ∧ ∀ k, aliases t k = true := by
  simp only [atOnePort,room,enough_iff]

/-- Exact condition for full candidate admission on this instrument.
Retaining one successful lift per field is a weaker requirement. -/
theorem exactly_when (F : Family) (aliases : F.Tape → ℕ → Bool) (a : F.Admission) :
    (atOnePort F aliases).Admission ↔
      ∀ t, F.liftCandidate t → F.tests t Reading.possible → ∀ k, aliases t k = true := by
  constructor
  · intro d t c p
    exact ((same_questions F aliases t).mp (d.allowed t c p)).2
  · intro h
    exact ⟨fun t i => a.required t i.1,
      fun t c p => (same_questions F aliases t).mpr ⟨a.allowed t c p,h t c p⟩⟩

theorem obstruction (F : Family) (aliases : F.Tape → ℕ → Bool) (a : F.Admission)
    (l : F.Limits) (w : F.Work)
    (ok : ∃ t, F.issued t ∧ ∀ k, aliases t k = true)
    (fail : ∃ x, F.solves x ∧ ∀ t, F.tends t x → ∃ k, aliases t k = false) :
    let H := atOnePort F aliases
    (∃ t, H.issued t) ∧ H.Work ∧ H.Limits ∧
      (∀ t, H.issued t → H.tests t Reading.possible) ∧ ¬ H.Admission ∧ ¬ H.Conclusion := by
  let H := atOnePort F aliases
  have ll : H.Limits := ⟨l.inhabited,l.offShell,l.count,l.forward,l.backward⟩
  have ww : H.Work := ⟨w.positive,w.right,w.residual⟩
  obtain ⟨t,issued,free⟩ := ok
  obtain ⟨x,s,miss⟩ := fail
  have bad : ¬ H.Conclusion := by
    intro h
    obtain ⟨t',h',tx,_⟩ := (h.2.2.2.2 x).mp s
    obtain ⟨k,off⟩ := miss t' tx
    exact Bool.false_ne_true (off.symm.trans (((same_questions F aliases t').mp h').2 k))
  exact ⟨⟨t,(same_questions F aliases t).mpr ⟨issued,free⟩⟩,ww,ll,
    fun v h => a.required v h.1,fun adm => bad (H.sameFamily ll adm ww),bad⟩

/-- Reuse a signed pair of measured inputs as actual addresses. -/
def names (x : D0.M1Test.Pair) (_ : ℕ) := x.1 == false

theorem applied :
    let H := atOnePort (D0.M1Test.family D0.M1Test.ordinary) names
    (∃ t, H.issued t) ∧ H.Work ∧ H.Limits ∧
      (∀ t, H.issued t → H.tests t Reading.possible) ∧ ¬ H.Admission ∧ ¬ H.Conclusion := by
  open D0.M1Test in
    exact obstruction (family ordinary) names ((admission_iff _).mpr rfl)
      ((limits_iff _).mpr rfl) ((price_iff _).mpr rfl)
      ⟨(false,false),(nonvacuous _).1,fun _ => rfl⟩
      ⟨(true,true),(solves_iff _ _).mpr rfl,fun t h => ⟨0,by
        change t = ((true,true) : Pair) at h
        subst t
        rfl⟩⟩

end D0.Delivery
