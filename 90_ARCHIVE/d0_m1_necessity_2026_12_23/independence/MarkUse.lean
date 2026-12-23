import SpareAnswer
import SameSwitch

/-! No condition is placed here on the two W controls. The observations
are on the two local marks at the same actual working address. -/
namespace D0.Independent.Echo.Mark
open D0.GRFinish Frame
noncomputable section

structure Samples where
  left : Receiver
  right : Receiver
  r : Label
  t : Label

variable {I : Type} {q : I → Reading}

namespace Samples
variable (a : Samples)

def raised (w : Hit q) (p : ∀ j, Order (q j)) (tape : Tape) :=
  let z : Both := (w.h,tape)
  let u := (p w.j).send w.rank w.version w.m
  w.enabled && (questions a.left a.right z w.m a.r a.t !=
    questions a.left a.right (both z u w.issued) w.m a.r a.t)

theorem value (w : Hit q) (p : ∀ j, Order (q j)) (tape : Tape) (d : Contact) :
    a.raised w p tape = ((a.r.1 != a.t.1) && d.check (first w) (last w p)) := by
  dsimp only [raised]
  rw [crossed,← identify w p d false,actual]
  simp [Bool.and_assoc,Bool.and_left_comm]

theorem erased (w : Hit q) (p : ∀ j, Order (q j)) (tape : Tape)
    (same : a.r.1 = a.t.1) : a.raised w p tape = false := by
  simp [raised,crossed,same]

end Samples

structure Installed (b : Issue q) where
  ask : Samples
  different : ask.r.1 ≠ ask.t.1
  second : b.X → Tape

namespace Installed
variable {b : Issue q} (a : Installed b) (g : Gate)
def result (p : ∀ j, Order (q j)) (x : b.X) :=
  a.ask.raised (b.hit x) p (a.second x)

theorem equals (p : ∀ j, Order (q j)) (d : Contact) :
    a.result p = b.toRun.flags d p := by
  funext x
  simp [result,Samples.value _ _ _ _ d,a.different,Run.flags]

/-- Monitor the old successful output on preparation zero. Every other
outcome is a loss. The final decoder is fixed by the earlier issue. -/
def exactOld := ∃ p, Oriented.fail g (a.result p) b.w = 0

/-- One common decoder for equal and unequal address settings.
It may know something about the chosen settings in advance. -/
def unknown := ∃ p, Frame.possible g (a.result p) b.w

theorem same : a.exactOld g ↔ a.unknown g := by
  simp only [exactOld,unknown,Oriented.accepts _ _ _ b.unit b.live,
    Frame.iff_none _ _ _ b.unit b.live]

theorem responds (d : Contact) : a.unknown g ↔ b.acceptsBoth d g := by
  simp only [unknown,a.equals _ d,Issue.acceptsBoth]

/-- Arbitrary strictly positive charges at the two different settings. -/
def billed := ∃ p, ∃ B : Frame.Bill b.X, ∃ r : Reference,
  ∃ m : Read (B.packet g (a.result p) r), ∀ i j, m.out i j (!j) = 0

theorem forced (d : Contact) (h : a.billed g) : b.acceptsBoth d g := by
  obtain ⟨p,B,r,m,ok⟩ := h
  refine ⟨p,?_⟩
  rw [← a.equals p d]
  exact (Frame.iff_none _ _ _ b.unit b.live).mpr (B.no_flip _ _ r m ok)

end Installed

open D0.Foundation.VerifiabilityNecessity in
/-- Only an index into the already proved counting lemma. Using
the canonical logical comparison imposes no extra physical port. -/
def logical : Contact where
  P := canonicalProtocol
  M := canonicalProtocol_verifiable
  send := id
  action i := D0GRExecution.pass_pair i (false,true)
  observed _ := rfl
  l := false
  c := PUnit.unit

variable (F : Family) (g : Gate) (u : Use.Application F)
    (a : ∀ t n, Installed (u t n))
theorem bothWays (limits : F.Limits) (work : F.Work)
    (take : ∀ t, F.issued t → ∀ n, (a t n).billed g)
    (issue : ∀ t, F.liftCandidate t →
      (∀ n, (a t n).exactOld g) → F.issued t) :
    F.Conclusion := by
  apply Use.replacements F logical g u limits work
  · exact fun t ht n => (a t n).forced g logical (take t ht n)
  intro t ht ready
  apply issue t ht
  exact fun n => ((a t n).same g).mpr (((a t n).responds g logical).mpr (ready n))

theorem field (limits : F.Limits) (work : F.Work) (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ ∀ n, (a t n).exactOld g := by
  simp only [Installed.same,Installed.responds _ _ logical]
  exact Use.replacement_image F logical g u limits work x

end
end D0.Independent.Echo.Mark
