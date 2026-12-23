import WordReading

/-! Apply a conclusive equality certificate to the full price and
the same solution class. -/
namespace D0.Independent.Registers
open D0.GRFinish
noncomputable section

variable {F : Family} {d : Ledger F} (r : Registers d)
  (e : ∀ t n, Layout (r.a t n)) {X : Type} [NormedAddCommGroup X] [CompleteSpace X]
  (s : F.Tape → Sample X) (m : F.Tape → Meter) (u : ∀ t, Mesh (s t) (m t))
  (Y : F.Tape → ℕ → Type) [∀ t n, Nonempty (Y t n)]

def oldWord (t : F.Tape) :=
  Signal.certificate (e t) (m t).mixed (Y t) ∧ Summable (u t).gap

theorem verified {t : F.Tape} (w : r.oldWord e s m u Y t) :
    r.repeatable t ∧ (s t).strong := by
  have a := Signal.consequence _ _ ((Signal.recovery _ _ _).mp w.1)
  exact ⟨(Volume.threshold _).mpr a.1.tendsto_atTop_zero,(u t).converge a.2 w.2⟩

variable (law : analytic (F := F) s)
  (lift : ∀ x, F.solves x → ∃ t, F.liftCandidate t ∧ F.tends t x ∧
    (m t).scale ∧ (m t).finite ∧ Summable (fun n => (r.a t n).load) ∧ Summable (u t).gap)

omit [CompleteSpace X] in
include lift in
theorem mark_solution {x : F.Field} (h : F.solves x) :
    ∃ t, F.liftCandidate t ∧ F.tends t x ∧ r.oldWord e s m u Y t := by
  obtain ⟨t,b,q,a,v,j,f⟩ := lift x h
  exact ⟨t,b,q,(Signal.calibrated _ _ _ a).mpr ⟨j,v⟩,f⟩

include law lift in
theorem word_image (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ r.oldWord e s m u Y t := by
  constructor
  · intro h
    obtain ⟨t,_,q,w⟩ := r.mark_solution e s m u Y lift h
    exact ⟨t,q,w⟩
  rintro ⟨t,h,k⟩
  obtain ⟨p,a⟩ := r.verified e s m u Y k
  exact resolve (d := d) s law t x h a (r.force t p)

include law lift in
theorem word_finish
    (need : ∀ t, F.issued t → r.oldWord e s m u Y t)
    (allow : ∀ t, F.liftCandidate t → r.oldWord e s m u Y t → F.issued t)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x ∧ (s t).strong) :
    F.Conclusion := by
  refine r.support_finish s law (fun t h => r.verified e s m u Y (need t h)) ?_ curved wrong
  intro x q
  obtain ⟨t,b,h,k⟩ := r.mark_solution e s m u Y lift q
  exact ⟨t,allow t b k,h⟩

end
end D0.Independent.Registers
