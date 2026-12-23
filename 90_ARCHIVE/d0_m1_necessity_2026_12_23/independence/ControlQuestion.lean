import BlindFlag
import PrivateDates

/-! Use the original two W controls on the full word. The answers
can be compared on that word after V². No receipt of a or c is
required. Coexistence with the old preparation test is separate. -/
namespace D0.Independent.Echo
open D0.GRFinish D0GRExecution Finset
noncomputable section

variable {I : Type} {q : I → Reading}

namespace Run
variable (r : Run q) (d : Contact) (p : ∀ j, Order (q j))

def flags (x : r.X) := d.check (first (r.hit x)) (last (r.hit x) p)

theorem changes : (∀ x, r.flags d p x ≠ true) ↔ ∀ j, (p j).good := by
  simp only [flags,ne_eq,d.compare,not_not,controls]
  constructor
  · intro equal j i hi s a
    obtain ⟨x,_,eq⟩ := r.reach j i hi s a
    have k := equal x
    rw [eq] at k
    exact k rfl rfl
  exact fun ok x yes _ => ok _ _ ((r.hit x).inside yes) _ _

variable (s : Gate) (w : r.X → ℝ)

/-- A single strategy, retaining the sharp comparison result. The two
blocks are orthogonal subspaces in the public record. Reading the
comparison first retains all coherence inside each possible answer. -/
def joint :=
  ∃ t : Observer r.X, (delivery (r.flags d p) false 1 (fun x => w x)).loss s t ≤ 0

theorem together (unit : ∑ x, w x ^ 2 = 1) (live : ∀ x, w x ≠ 0) :
    r.joint d p s w ↔ ∀ j, (p j).good := by
  rw [joint,criterion s w unit live,← r.changes d p]
  simp

theorem flat (unit : ∑ x, w x ^ 2 = 1) (ok : ∀ j, (p j).good) :
    (delivery (r.flags d p) false 1 (fun x => w x)).loss s (oldReader s w unit) = 0 := by
  have f := (r.changes d p).mpr ok
  exact accept s w unit _ _ (fun x => by simpa using f x)

/-- A much weaker necessary property of a repeatable check. One
nonzero affirmative certificate for the individual signed word would
suffice. An ordinary exact joint test implies it here by the same
characterization. -/
theorem named (live : ∀ x, w x ≠ 0) :
    covered w s (r.flags d p) ↔ ∀ j, (p j).good :=
  (excluded w s _ live).trans (r.changes d p)

theorem approximate (live : ∀ x, w x ≠ 0)
    (t : RecordTest r.X) (legal : t.budget) (kept : t.miss s w ≤ 0)
    (sound : ∀ i x, r.flags d p x ≠ true → t.branch i x = 0)
    (few : (∑ x with r.flags d p x = true, (1 - t.click x)) < 1) :
    ∀ j, (p j).good := by
  rw [← r.changes d p]
  intro y mismatch
  let a := univ.filter (fun x => r.flags d p x = true)
  have hy : y ∈ a := mem_filter.mpr ⟨mem_univ _,mismatch⟩
  exact few.not_ge (t.hide s w kept legal live a ⟨y,hy⟩ (fun i x hx =>
    sound i x (fun eq => hx (mem_filter.mpr ⟨mem_univ _,eq⟩))))

end Run

structure Issue (q : I → Reading) extends Run q where
  w : X → ℝ
  unit : ∑ x, w x ^ 2 = 1
  live : ∀ x, w x ≠ 0

namespace Issue
variable (b : Issue q) (d : Contact) (s : Gate)

def can := ∃ p, b.toRun.joint d p s b.w
def canName := ∃ p, covered b.w s (b.toRun.flags d p)

theorem possible : b.can d s ↔ ∀ j, (q j).possible := by
  simp only [can,b.toRun.together d _ s _ b.unit b.live,← order_iff]
  exact Classical.skolem.symm

theorem weaker : b.canName d s ↔ b.can d s := by
  simp only [can,canName,b.toRun.together d _ s _ b.unit b.live,b.toRun.named d _ s _ b.live]

end Issue

namespace Use
variable (F : Family) (d : Contact) (s : Gate)

abbrev Application := ∀ t n, Issue (Execution.ask F t n)

variable (u : Application F)

theorem test (t : F.Tape) :
    (∀ n, (u t n).can d s) ↔ F.tests t Reading.possible := by
  simp only [Issue.possible,Family.tests,Execution.ask,Execution.Idx,Prod.forall]

theorem common :
    ∃ prog : Program, ∀ t, F.tests t Reading.bound → ∀ n,
      let b := u t n
      (delivery (b.toRun.flags d (fun j => prog (Execution.ask F t n j)))
        false 1 (fun x => b.w x)).loss s (oldReader s b.w b.unit) = 0 := by
  obtain ⟨p,ok⟩ := common_program
  refine ⟨p,fun t fit n => ?_⟩
  apply (u t n).toRun.flat _ _ _ _ (u t n).unit
  intro j
  exact ok _ ((F.capacity t).mpr fit n j.1 j.2.1 j.2.2)

theorem compare (limits : F.Limits) (work : F.Work)
    (take : ∀ t, F.issued t → ∀ n, (u t n).canName d s)
    (issue : ∀ t, F.liftCandidate t → (∀ n, (u t n).can d s) → F.issued t) :
    F.Conclusion := by
  apply F.sameFamily limits _ work
  constructor
  · intro t ok
    exact (test F d s u t).mp fun n => ((u t n).weaker d s).mp (take t ok n)
  · intro t lift ready
    exact issue t lift ((test F d s u t).mpr ready)

/-- The two physical arrows concerning issued tapes are absent from
this characterization of the image of the answerable tapes. -/
theorem image (limits : F.Limits) (work : F.Work) (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ ∀ n, (u t n).can d s := by
  constructor
  · intro sol
    obtain ⟨t,_,here,ok⟩ := limits.backward x sol
    exact ⟨t,here,(test F d s u t).mpr ((F.capacity t).mpr ok)⟩
  rintro ⟨t,here,ok⟩
  have small := limits.count t ((F.capacity t).mp ((test F d s u t).mp ok))
  exact limits.forward t x here (F.recoverSource work t ((F.transfer work t).mpr small))

end Use
end
end D0.Independent.Echo
