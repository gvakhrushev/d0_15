import Merged

/-! The completed test is a predicate of paid records. No order chosen
by the verifier and no growing family of distinguishable old sheets. -/
namespace D0.Independent.Registers
open Filter Topology D0.GRFinish
noncomputable section

variable {F : Family} {d : Ledger F} (r : Registers d)
  (e : ∀ t n, Layout (r.a t n))
  {X : Type} [NormedAddCommGroup X] [CompleteSpace X] (s : F.Tape → Sample X)

theorem signal_iff (t : F.Tape) (sep : r.separate t) :
    Signal.passes (s t) (e t) ↔ F.stationary t ∧ (s t).strong := by
  rw [Signal.exact]
  exact ⟨fun h => ⟨r.force t h.1,h.2⟩,fun h => ⟨r.restore t sep h.1,h.2⟩⟩

variable (law : analytic (F := F) s)
  (lift : ∀ x, F.solves x →
    ∃ t, F.liftCandidate t ∧ F.tends t x ∧ r.separate t ∧
      (s t).strong ∧ F.small t (fun n => (F.stage t n).pull))

include law lift in
theorem signal_image (x : F.Field) : F.solves x ↔
    ∃ t, F.tends t x ∧ Signal.passes (s t) (e t) := by
  constructor
  · intro h
    obtain ⟨t,_,v,b,k,a⟩ := lift x h
    exact ⟨t,v,(Signal.exact _ _).mpr ⟨(r.test t b).mpr a,k⟩⟩
  rintro ⟨t,h,k⟩
  obtain ⟨b,j⟩ := (Signal.exact _ _).mp k
  exact resolve (d := d) s law t x h j (r.force t b)

include law lift in
theorem signal_finish
    (need : ∀ t, F.issued t → Signal.passes (s t) (e t))
    (allow : ∀ t, F.liftCandidate t → Signal.passes (s t) (e t) → F.issued t)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x ∧ (s t).strong) :
    F.Conclusion := by
  refine r.support_finish s law (fun t h => (Signal.exact _ _).mp (need t h)) ?_ curved wrong
  intro x h
  obtain ⟨t,c,v,b,k,a⟩ := lift x h
  exact ⟨t,allow t c ((Signal.exact _ _).mpr ⟨(r.test t b).mpr a,k⟩),v⟩

end
end D0.Independent.Registers
