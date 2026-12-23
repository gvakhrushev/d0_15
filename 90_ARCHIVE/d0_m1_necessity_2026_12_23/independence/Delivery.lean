import Ladder
import Halt

/-! Same-family endpoint without prescribing a threshold, the version,
the first answer, the code of the old questions, or their mean cost. -/
namespace D0.Independent.Registers
open D0.GRFinish Filter Topology
noncomputable section

variable {F : Family} {d : Ledger F} (r : Registers d)

def delivery (t : F.Tape) :=
  ∃ f : ∀ n, History (r.a t n), History.finiteReading f ∧ History.retained f

def simple (t : F.Tape) :=
  ∀ h, ∃ f : ∀ n, History (r.a t n), History.finiteReading f ∧ History.retained f ∧
    ∀ n, (f n).start = h ∧ (f n).heavy 1 = 0

theorem strong (t : F.Tape) (h : r.simple t) : r.delivery t := by
  obtain ⟨f,k,u,_⟩ := h (fun _ => false)
  exact ⟨f,k,u⟩

theorem price (t : F.Tape) (h : r.delivery t) : F.stationary t := by
  obtain ⟨f,k,u⟩ := h
  exact r.original t f k u

/-- Only the recovery of solutions uses small individual increments.
The forward implication needs only the dual norm on all directions. -/
def recovery :=
  ∀ x, F.solves x → ∃ t, F.liftCandidate t ∧ F.tends t x ∧
    Volume.fine (r.a t) ∧ (∀ n i, ((r.a t n).probe i).τ = 18) ∧
    ∀ ε : ℝ, 0 < ε → ∀ᶠ n in atTop, ∀ i, |(d.p t n).x i| < ε

theorem encode (lift : r.recovery) (x : F.Field) (h : F.solves x) :
    ∃ t, F.liftCandidate t ∧ F.tends t x ∧ r.simple t := by
  obtain ⟨t,k,u,f,τ,z⟩ := lift x h
  exact ⟨t,k,u,fun old => History.converse old
    ((Volume.constant _ f (by norm_num) τ).mpr z)⟩

variable (reduce : ∀ t x, F.tends t x →
    Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)

include reduce in
theorem delivered_image (lift : r.recovery) (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ r.delivery t := by
  constructor
  · intro sol
    obtain ⟨t,_,k,u⟩ := r.encode lift x sol
    exact ⟨_,k,r.strong t u⟩
  rintro ⟨t,k,u⟩
  exact reduce t x k (F.recoverSource d.work t (r.price t u))

include reduce in
theorem finish (lift : r.recovery)
    (need : ∀ t, F.issued t → r.delivery t)
    (allow : ∀ t, F.liftCandidate t → r.simple t → F.issued t)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x) : F.Conclusion := by
  have stat (t) (h : F.issued t) := r.price t (need t h)
  have build (x) (h : F.solves x) : ∃ t, F.issued t ∧ F.tends t x := by
    obtain ⟨t,c,v,s⟩ := r.encode lift x h
    exact ⟨t,allow t c s,v⟩
  refine ⟨d.work.positive,stat,?_,?_,fun x => ⟨?_,?_⟩⟩
  · obtain ⟨t,x,v,k⟩ := wrong
    exact ⟨t,x,v,k,fun h => k (reduce t x v (F.recoverSource d.work t h))⟩
  · obtain ⟨x,b,h⟩ := curved
    obtain ⟨t,i,v⟩ := build x h
    exact ⟨t,x,i,v,b,h⟩
  · intro h
    obtain ⟨t,i,v⟩ := build x h
    exact ⟨t,i,v,stat t i⟩
  · rintro ⟨t,_,v,h⟩
    exact reduce t x v (F.recoverSource d.work t h)

end
end D0.Independent.Registers
