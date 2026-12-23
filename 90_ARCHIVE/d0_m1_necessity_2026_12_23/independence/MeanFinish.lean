import LocalMean

/-! End-to-end consumer of one old physical response with local
calibration. Neither the sheet nor a strong limit is an input. -/
namespace D0.Independent.Registers
open Filter Topology D0.GRFinish
noncomputable section

variable {F : Family} {d : Ledger F} (r : Registers d)
  (e : ∀ t n, Layout (r.a t n)) {X : Type} [NormedAddCommGroup X] [CompleteSpace X]
  (s : F.Tape → Sample X) (m : F.Tape → Meter) (g : ∀ t, Mesh (s t) (m t))

def calibrated (t : F.Tape) := Signal.retained (e t) (m t) ∧ Summable (g t).gap

theorem old_measurement {t : F.Tape} (h : r.calibrated e s m g t) :
    r.repeatable t ∧ (s t).strong := by
  have b := Signal.consequence _ _ h.1
  exact ⟨(Volume.threshold _).mpr b.1.tendsto_atTop_zero,(g t).converge b.2 h.2⟩

omit [CompleteSpace X] in
theorem from_readings {t : F.Tape} (unit : (m t).scale)
    (bounded : (m t).finite) (rows : Summable (fun n => (r.a t n).load))
    (localError : Summable (g t).gap) : r.calibrated e s m g t :=
  ⟨(Signal.equivalent _ _ unit).mpr ⟨rows,bounded⟩,localError⟩

variable (law : analytic (F := F) s)
  (lift : ∀ x, F.solves x → ∃ t, F.liftCandidate t ∧ F.tends t x ∧
    (m t).scale ∧ (m t).finite ∧ Summable (fun n => (r.a t n).load) ∧ Summable (g t).gap)

include law lift in
theorem calibrated_image (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ r.calibrated e s m g t := by
  constructor
  · intro k
    obtain ⟨t,_,h,u,b,a,w⟩ := lift x k
    exact ⟨t,h,r.from_readings e s m g u b a w⟩
  rintro ⟨t,h,a⟩
  obtain ⟨b,k⟩ := r.old_measurement e s m g a
  exact resolve (d := d) s law t x h k (r.force t b)

include law lift in
theorem calibrated_finish
    (need : ∀ t, F.issued t → r.calibrated e s m g t)
    (allow : ∀ t, F.liftCandidate t → r.calibrated e s m g t → F.issued t)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x ∧ (s t).strong) :
    F.Conclusion := by
  refine r.support_finish s law (fun t h => r.old_measurement e s m g (need t h)) ?_ curved wrong
  intro x k
  obtain ⟨t,c,h,u,b,a,w⟩ := lift x k
  exact ⟨t,allow t c (r.from_readings e s m g u b a w),h⟩

end
end D0.Independent.Registers
