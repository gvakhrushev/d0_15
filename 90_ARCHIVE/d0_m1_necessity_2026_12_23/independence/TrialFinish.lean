import OneTrial

/-! No assumption that all convergent off-shell tapes pass the strong test.
In particular exact oscillating solutions can have an effective source.
Only one regular wrong limit is needed to demonstrate discrimination. -/
namespace D0.Independent.Registers
open MeasureTheory Filter Topology D0.GRFinish
noncomputable section

variable {F : Family} {d : Ledger F} (r : Registers d)
  (e : ∀ t n, Layout (r.a t n))
  {X : Type} [NormedAddCommGroup X] [CompleteSpace X] (s : F.Tape → Sample X)
  (ν : Measure Bool) [IsProbabilityMeasure ν] (letters : Printer.positiveLetters ν)

/-- Off-shell expansions are needed only after the score comparison.
The final product test can use the linear rows. -/
def analytic {X : Type} [NormedAddCommGroup X] (s : F.Tape → Sample X) :=
  ∀ t x, F.tends t x → (s t).strong →
    ∃ a : Expansion F t x, (∀ u, Tendsto (a.linear u) atTop (𝓝 0)) → a.returns

variable (law : analytic (F := F) s)

omit [CompleteSpace X] in
include law d in
theorem resolve (t : F.Tape) (x : F.Field) (h : F.tends t x) (k : (s t).strong)
    (stat : F.stationary t) : F.solves x := by
  obtain ⟨a,w⟩ := law t x h k
  have zero := F.recoverSource d.work t stat
  exact (a.iff_return zero).mpr (w (a.forced zero))

include e letters in
theorem trial_iff (t : F.Tape) (sep : r.separate t) (room : Printer.grows (r.a t)) :
    Printer.trial ν (r.a t) (s t) ↔ F.stationary t ∧ (s t).strong := by
  rw [Printer.threshold ν letters _ (e t)]
  exact ⟨fun h => ⟨r.force t h.1,h.2.2⟩,fun h => ⟨r.restore t sep h.1,room,h.2⟩⟩

variable (lift : ∀ x, F.solves x →
    ∃ t, F.liftCandidate t ∧ F.tends t x ∧ r.separate t ∧ Printer.grows (r.a t) ∧
      (s t).strong ∧ F.small t (fun n => (F.stage t n).pull))

include law e letters lift in
theorem trial_image (x : F.Field) : F.solves x ↔
    ∃ t, F.tends t x ∧ Printer.trial ν (r.a t) (s t) := by
  constructor
  · intro h
    obtain ⟨t,_,v,b,j,k,a⟩ := lift x h
    exact ⟨t,v,(Printer.threshold ν letters _ (e t)).mpr ⟨(r.test t b).mpr a,j,k⟩⟩
  rintro ⟨t,h,k⟩
  obtain ⟨b,_,j⟩ := (Printer.threshold ν letters _ (e t)).mp k
  exact resolve (d := d) s law t x h j (r.force t b)

omit [CompleteSpace X] in
include law in
theorem support_finish
    (check : ∀ t, F.issued t → r.repeatable t ∧ (s t).strong)
    (build : ∀ x, F.solves x → ∃ t, F.issued t ∧ F.tends t x)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x ∧ (s t).strong) :
    F.Conclusion := by
  have paid (t) (h : F.issued t) := r.force t (check t h).1
  refine ⟨d.work.positive,paid,?_,?_,fun x => ⟨?_,?_⟩⟩
  · obtain ⟨t,x,h,n,k⟩ := wrong
    exact ⟨t,x,h,n,fun a => n (resolve (d := d) s law t x h k a)⟩
  · obtain ⟨x,b,h⟩ := curved
    obtain ⟨t,i,v⟩ := build x h
    exact ⟨t,x,i,v,b,h⟩
  · intro h
    obtain ⟨t,i,v⟩ := build x h
    exact ⟨t,i,v,paid t i⟩
  · rintro ⟨t,i,h,a⟩
    exact resolve (d := d) s law t x h (check t i).2 a

include law e letters lift in
theorem trial_finish
    (need : ∀ t, F.issued t → Printer.trial ν (r.a t) (s t))
    (allow : ∀ t, F.liftCandidate t → Printer.trial ν (r.a t) (s t) → F.issued t)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x ∧ (s t).strong) :
    F.Conclusion := by
  refine r.support_finish s law ?_ ?_ curved wrong
  · intro t h
    have k := (Printer.threshold ν letters _ (e t)).mp (need t h)
    exact ⟨k.1,k.2.2⟩
  · intro x h
    obtain ⟨t,c,v,b,j,k,a⟩ := lift x h
    exact ⟨t,allow t c ((Printer.threshold ν letters _ (e t)).mpr
      ⟨(r.test t b).mpr a,j,k⟩),v⟩

end
end D0.Independent.Registers
