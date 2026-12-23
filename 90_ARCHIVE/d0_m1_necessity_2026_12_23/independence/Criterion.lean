import OneReturn

/-!
No 'issue every feasible tape' axiom in the representation result.
The quantifier is existence of a joint-response program on this apparatus.
Compare existence of one success cofinally to full programmability. This
does not force nature to execute the program or supply the apparatus.
-/
namespace D0.Independent
open Filter Topology D0.GRFinish D0GRExecution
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

/- Eventual implementability on the same readings also needs a comparison
   of the raw remainder with the actual tolerance. -/
section
theorem Probe.exact {x : ℝ} (a : Probe x) : a.q.possible ↔ |x| ≤ a.τ := by
  refine ⟨a.small,fun h => ?_⟩
  have e : a.τ * Order.H a.q ≤ a.τ * a.q.last.card :=
    a.count ▸ mul_le_mul_of_nonneg_right h (Nat.cast_nonneg _)
  have k : Order.H a.q ≤ a.q.last.card := by
    exact_mod_cast le_of_mul_le_mul_left e a.pos
  rw [Reading.possible,first_reading_iff]
  unfold Order.H at k
  omega

variable {F : Family} {d : Record F} {t : F.Tape} {c : Track d t}

namespace Track.Releases
variable (u : Track.Releases c)

def sparse := ∃ᶠ n in atTop, ∃ i, (u.address n i).words.verified

def permanent (p : Program) := ∀ᶠ n in atTop, ∀ i,
  let a := u.address n i
  Nonempty (Mark a.words.port (a.words.current (fun j => p (a.ask j).q)))

def within := ∀ᶠ n in atTop, ∀ i j, c.err n ≤ ((u.address n i).ask j).τ

theorem enough (s : ℕ → ℝ) (C : ℝ) (pos : 0 < C)
    (units : ∀ᶠ n in atTop, 0 < s n ∧ ∀ i j, C ≤ s n * ((u.address n i).ask j).τ)
    (order : Tendsto (fun n => s n * c.err n) atTop (𝓝 0)) : u.within := by
  filter_upwards [units,order.eventually (gt_mem_nhds pos)] with n pair gap i j
  exact le_of_mul_le_mul_left (gap.le.trans (pair.2 i j)) pair.1

theorem necessary (h : u.sparse) : ∀ z, c.value z = 0 := by
  apply c.vanishes u.tolerance u.refine
  intro k
  refine (h.and_eventually (u.mesh k)).mono ?_
  rintro n ⟨⟨i,ok⟩,cover⟩
  obtain ⟨j,w⟩ := cover i
  have fit := ((u.address n i).words.capacity.mp ok) j
  exact ⟨(u.address n i).slot j,w,(mul_le_mul_of_nonneg_left
    (((u.address n i).ask j).small fit) (c.positive _ _).le).trans (u.scale n i j)⟩

theorem assign (p : Program) (works : ∀ r, r.possible → (p r).good)
    (threshold : u.within) (zero : ∀ z, c.value z = 0) : u.permanent p := by
  refine threshold.mono fun n fit i => ?_
  apply ((u.address n i).words.on_record _).mpr
  intro j
  apply works
  rw [((u.address n i).ask j).exact]
  have e := c.consistent n ((u.address n i).slot j)
  rw [zero,zero_div,sub_zero] at e
  exact e.trans (fit i j)

theorem repeats (present : ∀ᶠ n in atTop, Nonempty (u.A n)) {p : Program}
    (ok : u.permanent p) : u.sparse := by
  refine ((ok.and present).frequently).mono ?_
  rintro n ⟨all,⟨i⟩⟩
  exact ⟨i,fun j => p (((u.address n i).ask j).q),all i⟩

theorem same_tape (present : ∀ᶠ n in atTop, Nonempty (u.A n)) (room : u.within) :
    ∃ p : Program, (u.sparse ↔ ∀ z, c.value z = 0) ∧
      ((∀ z, c.value z = 0) ↔ u.permanent p) ∧ (u.sparse → F.stationary t) := by
  obtain ⟨p,h⟩ := common_program
  have b := u.assign p h room
  exact ⟨p,⟨u.necessary,fun v => u.repeats present (b v)⟩,
    ⟨b,fun v => u.necessary (u.repeats present v)⟩,fun v => c.paid (u.necessary v)⟩

end Track.Releases
end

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

def sometimes (t : F.Tape) := (s.data t).sparse

def always (t : F.Tape) (p : Program) :=
  ∀ n (a : (s.data t).A n),
    let b := (s.data t).address n a
    Nonempty (Mark b.words.port (b.words.current (fun j => p (b.ask j).q)))

theorem weak {p : Program} {t : F.Tape} (ok : s.always t p) : s.sometimes t :=
  (s.data t).repeats (Eventually.of_forall (s.occupied t)) (p := p) (Eventually.of_forall ok)

theorem use {t : F.Tape} (r : s.sometimes t) : F.stationary t :=
  (s.track t).paid ((s.data t).necessary r)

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
