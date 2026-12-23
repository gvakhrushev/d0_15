import Chain
import Criterion

/-! No growth of the instantaneous rank resolution. The new physical input
would be the protection of at least one distinction along the specified
comparisons. The image theorem is independent of actual issuance. -/
namespace D0.Independent.Relay
open D0.GRFinish Filter Topology
noncomputable section

/-- The order depends only on the actual comparison table. In particular
it does not depend on a schedule, its tested groups or the future field. -/
theorem rule :
    ∃ p : Program, ∀ (x : ℝ) (a : Probe x), a.sorted (p a.q) := by
  let follows (q : Reading) (p : Order q) :=
    ∀ i m, p.send i false m = m ∧ p.send i true m =
      if q.size ≤ i.val + Order.H q then !m else m
  have h (q : Reading) : ∃ p : Order q, (∃ p : Order q, follows q p) → follows q p := by
    by_cases hit : ∃ p : Order q, follows q p
    · obtain ⟨p,hp⟩ := hit
      exact ⟨p,fun _ => hp⟩
    exact ⟨⟨Equiv.refl _,Equiv.refl _,fun _ => Equiv.refl _⟩,
      fun pos => False.elim (hit pos)⟩
  choose p hp using h
  exact ⟨p,fun _ a => hp _ a.load⟩

variable {F : Family} {d : Record F}

structure Experiment (d : Record F) where
  track : ∀ t, Track d t
  survey : ∀ t, (track t).Survey
  original : ∀ t n, ∃ i k s, ((survey t).a n).q = F.question t n i k s
  budget : ∀ t, Summable fun n => (track t).err n / ((survey t).a n).cutoff

namespace Experiment
variable (u : Experiment d)

def observable (t : F.Tape) := possible (u.survey t).a

def fixed (p : Program) (t : F.Tape) :=
  survives (u.survey t).a (fun n => p ((u.survey t).a n).q)

theorem use (t : F.Tape) (h : u.observable t) : F.stationary t :=
  (u.survey t).stationary h

theorem stable (t : F.Tape) (z : ∀ w, (u.track t).value w = 0) :
    u.observable t := (u.survey t).return_all z (u.budget t)

/-- Exact equivalence for a regular record. No off-shell rank test
is silently inserted into the notion of a permitted tape. -/
theorem iff_zero (t : F.Tape) :
    u.observable t ↔ ∀ w, (u.track t).value w = 0 :=
  ⟨(u.survey t).zero, u.stable t⟩

theorem uniform :
    ∃ p : Program, ∀ t : F.Tape, u.observable t ↔ u.fixed p t := by
  obtain ⟨p,h⟩ := rule
  refine ⟨p,fun t => ⟨fun m => ?_, fun m => ⟨_,m⟩⟩⟩
  exact optimum _ _ (fun n => h _ ((u.survey t).a n).toProbe)
    ((criterion _).mp m)

theorem image
    (reduce : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (recover : ∀ x, F.solves x →
      ∃ t, F.liftCandidate t ∧ F.tends t x ∧ ∀ w, (u.track t).value w = 0) :
    ∃ p : Program, ∀ x,
      (F.solves x ↔ ∃ t, F.tends t x ∧ u.observable t) ∧
      (F.solves x ↔ ∃ t, F.liftCandidate t ∧ F.tends t x ∧ u.fixed p t) := by
  obtain ⟨p,h⟩ := u.uniform
  refine ⟨p,fun x => ?_⟩
  have up (sol : F.solves x) :
      ∃ t, F.liftCandidate t ∧ F.tends t x ∧ u.fixed p t := by
    obtain ⟨t,c,v,z⟩ := recover x sol
    exact ⟨t,c,v,(h t).mp (u.stable t z)⟩
  have down (t) (v : F.tends t x) (ok : u.observable t) :=
    reduce t x v (F.recoverSource d.work t (u.use t ok))
  refine ⟨⟨?_,?_⟩,⟨up,?_⟩⟩
  · intro sol
    obtain ⟨t,_,v,ok⟩ := up sol
    exact ⟨t,v,(h t).mpr ok⟩
  · rintro ⟨t,v,ok⟩
    exact down t v ok
  · rintro ⟨t,_,v,ok⟩
    exact down t v ((h t).mpr ok)

/-- Substitution in the original conclusion. Both directions of the
physical link to issued tapes are stated, without a capacity premise. -/
theorem physical
    (history : ∀ t, F.issued t → u.observable t)
    (allow : ∀ t, F.liftCandidate t → u.observable t → F.issued t)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x)
    (reduce : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (recover : ∀ x, F.solves x →
      ∃ t, F.liftCandidate t ∧ F.tends t x ∧ ∀ w, (u.track t).value w = 0) :
    F.Conclusion := by
  obtain ⟨p,h⟩ := u.image reduce recover
  obtain ⟨x,b,s⟩ := curved
  obtain ⟨t,c,v,k⟩ := (h x).2.mp s
  have actual : F.issued t := allow t c ⟨_,k⟩
  refine ⟨d.work.positive,fun t i => u.use t (history t i),?_,⟨t,x,actual,v,b,s⟩,?_⟩
  · obtain ⟨r,y,l,off⟩ := wrong
    exact ⟨r,y,l,off,fun stat => off (reduce r y l (F.recoverSource d.work r stat))⟩
  intro y
  constructor
  · intro sol
    obtain ⟨r,c',v',ok⟩ := (h y).2.mp sol
    exact ⟨r,allow r c' ⟨_,ok⟩,v',u.use r ⟨_,ok⟩⟩
  · rintro ⟨r,_,v',stat⟩
    exact reduce r y v' (F.recoverSource d.work r stat)

end Experiment
end
end D0.Independent.Relay
