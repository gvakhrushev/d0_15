import OneReturn

/-!
No 'issue every feasible tape' axiom in the representation result.
The quantifier is existence of a joint-response program on this apparatus.
Compare existence of one success cofinally to full programmability. This
does not force nature to execute the program or supply the apparatus.
-/
namespace D0.Independent
open Filter Topology D0.GRFinish
noncomputable section

abbrev Program := ∀ r : Reading, Order r

theorem common_program : ∃ p : Program, ∀ r, r.possible → (p r).good := by
  classical
  have works (r : Reading) : ∃ v : Order r, r.possible → v.good := by
    by_cases h : r.possible
    · obtain ⟨p,hp⟩ := (order_iff _).mpr h
      exact ⟨p,fun _ => hp⟩
    exact ⟨⟨Equiv.refl _,Equiv.refl _,fun _ => Equiv.refl _⟩,
      fun k => False.elim (h k)⟩
  exact Classical.skolem.mp works

variable {F : Family} {d : Record F}

/-- Only tapes on the regular carrier. An address can see both values
of β after W. Each corresponding table is a pre-existing question. -/
structure Windows (d : Record F) where
  track : ∀ t, Track d t
  data : ∀ t, Track.Releases (track t)
  occupied : ∀ t n, Nonempty ((data t).A n)
  original : ∀ t n a j, ∃ i k s, (((data t).address n a).ask j).q =
    F.question t n i k s

namespace Windows
variable (s : Windows d)

def sometimes (t : F.Tape) :=
  ∃ᶠ n in atTop, ∃ a, ((s.data t).address n a).words.verified

def always (t : F.Tape) (p : Program) :=
  ∀ n (a : (s.data t).A n),
    let b := (s.data t).address n a
    Nonempty (Mark b.words.port (b.words.current (fun j => p (b.ask j).q)))

theorem weak {p : Program} {t : F.Tape} (ok : s.always t p) : s.sometimes t := by
  apply Eventually.frequently
  apply Eventually.of_forall
  intro n
  obtain ⟨a⟩ := s.occupied t n
  exact ⟨a,fun j => p (((s.data t).address n a).ask j).q,ok n a⟩

theorem use {t : F.Tape} (r : s.sometimes t) : F.stationary t := by
  let u := s.data t
  apply (s.track t).paid
  apply (s.track t).vanishes u.tolerance u.refine
  intro k
  apply (r.and_eventually (u.mesh k)).mono
  rintro n ⟨⟨a,ok⟩,fine⟩
  obtain ⟨j,here⟩ := fine a
  have cap := ((u.address n a).words.capacity.mp ok) j
  have obs := ((u.address n a).ask j).small cap
  exact ⟨(u.address n a).slot j,here,
    (mul_le_mul_of_nonneg_left obs ((s.track t).positive _ _).le).trans (u.scale n a j)⟩

theorem install (p : Program) (working : ∀ r, r.possible → (p r).good)
    {t : F.Tape} (h : F.tests t Reading.bound) : s.always t p := by
  intro n a
  apply (((s.data t).address n a).words.on_record _).mpr
  intro j
  apply working
  obtain ⟨i,k,b,link⟩ := s.original t n a j
  rw [link]
  exact (F.capacity t).mpr h n i k b

/-- The same assignment rule works for every regular solution. Neither
old-letter verification at a specified time nor Family.Admission nor
Limits.count enters this equivalence. The two analytic arrows are explicit. -/
theorem exact_image
    (reduce : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (recover : ∀ x, F.solves x →
      ∃ t, F.liftCandidate t ∧ F.tends t x ∧ F.tests t Reading.bound) :
    ∃ p : Program, ∀ x,
      (F.solves x ↔ ∃ t, F.tends t x ∧ s.sometimes t) ∧
      (F.solves x ↔ ∃ t, F.liftCandidate t ∧ F.tends t x ∧
        s.always t p) := by
  obtain ⟨p,g⟩ := common_program
  refine ⟨p,fun x => ?_⟩
  have up (sol : F.solves x) :
      ∃ t, F.liftCandidate t ∧ F.tends t x ∧ s.always t p := by
    obtain ⟨t,l,v,h⟩ := recover x sol
    have a := s.install p g h
    exact ⟨t,l,v,a⟩
  have down (t) (v : F.tends t x) (h : s.sometimes t) :=
    reduce t x v (F.recoverSource d.work t (s.use h))
  refine ⟨⟨?_,?_⟩,⟨up,?_⟩⟩
  · intro sol
    obtain ⟨t,_,v,a⟩ := up sol
    exact ⟨t,v,s.weak a⟩
  · rintro ⟨t,v,r⟩
    exact down t v r
  · rintro ⟨t,_,v,a⟩
    exact down t v (s.weak a)

end Windows
end
end D0.Independent
