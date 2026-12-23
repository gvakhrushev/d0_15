import ReturnName

/-! Use the existing full price transfer and the same-family conclusion.
One direction uses arbitrary actual assignments, the other just the
matched table and one old letter at each request. -/
namespace D0.Independent.Registers
open D0.GRFinish Filter Topology
noncomputable section

variable {F : Family} {d : Ledger F} (r : Registers d)
  (e : ∀ t n, Layout (r.a t n))

include e in
theorem required (t : F.Tape) (old : Printer.possible (r.a t)) : F.stationary t :=
  r.force t (((Printer.criterion (e t)).mp old).1)

include e in
theorem exact (t : F.Tape) (room : Printer.grows (r.a t)) (ok : r.separate t) :
    Printer.possible (r.a t) ↔ F.stationary t :=
  ⟨r.required e t,fun h => (Printer.criterion (e t)).mpr ⟨r.restore t ok h,room⟩⟩

variable
  (reduce : ∀ t x, F.tends t x →
    Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
  (lift : ∀ x, F.solves x →
    ∃ t, F.liftCandidate t ∧ F.tends t x ∧ r.separate t ∧
      F.small t (fun n => (F.stage t n).pull))
  (room : ∀ t, F.liftCandidate t → Printer.grows (r.a t))

include e reduce lift room in
theorem readable_image (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ Printer.possible (r.a t) := by
  constructor
  · intro h
    obtain ⟨t,k,v,sep,pull⟩ := lift x h
    exact ⟨t,v,(Printer.criterion (e t)).mpr ⟨(r.test t sep).mpr pull,room t k⟩⟩
  rintro ⟨t,z,h⟩
  exact reduce t x z (F.recoverSource d.work t (r.required e t h))

include reduce lift room in
theorem joint_finish
    (need : ∀ t, F.issued t → Printer.possible (r.a t))
    (allow : ∀ t, F.liftCandidate t → Printer.standard (e t) → F.issued t)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x) : F.Conclusion :=
  r.physical reduce lift (fun t h => ((Printer.criterion (e t)).mp (need t h)).1)
    (fun t k u => allow t k (Printer.install (e t) u (room t k))) curved wrong

end
end D0.Independent.Registers
