import PathPackets

/-!
An identical bundle is paid for the same word at the point two
groups after the tested cut. The reader does not get a new choice
of starting zone at either a group boundary or a packet boundary.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open Filter
open scoped Classical Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω} {v : Ω}
  {p r k : ℝ} {N w d i j n K L M c b : ℕ} {P : VerificationProtocol}
  {t u : Dictionary d d} {z z' : Zone}

open Serial
variable {R : Type} {emit : R → List Bool} {A : Stream d ℕ} {work : Expenses ℕ}

variable {F : ∀ d : ℕ, D0.Bias.Stream d ℕ} {s : Zone} {g q : ℕ}


def seriesAt (A : Stream d ℕ) (n i : ℕ) : Bundle d d n :=
  ⟨A.loc i,(A.send d).trace (route A d) n i⟩

def headPart (w : Bundle d d (n+1)) : Stack d (steps d) := ⟨w.1,w.2.1⟩
def tailPart (w : Bundle d d (n+1)) : Bundle d d n := ⟨D0.Bias.last d d w.1 w.2.1,w.2.2⟩

theorem after_series (A : Stream d ℕ) (n i : ℕ) :
    tailPart (seriesAt A (n+1) i) = seriesAt A n ((A.send d).T i) := by
  rw [seriesAt,Shipping.trace]
  exact recast (route A d i) _

theorem series_word (rec : Record F) (jump : ∀ i, (F d).jump i = i+d)
    (same : seriesAt (F d) n i = seriesAt (F d) n j) :
    item F (Calendar.width d*n) i = item F (Calendar.width d*n) j := by
  induction n generalizing i j with
  | zero =>
    have eq : (F d).loc i = (F d).loc j := congrArg Sigma.fst same
    have h0 : stackAt (F d) 0 i = stackAt (F d) 0 j := by
      unfold stackAt
      rw [Stream.collect,Stream.collect]
      exact congrArg (fun z => (⟨z,()⟩ : Stack d 0)) eq
    simpa only [Nat.mul_zero] using grouped rec jump h0
  | succ n ih =>
    have tail := congrArg tailPart same
    rw [after_series,after_series] at tail
    have T (i) : ((F d).send d).T i = i+Calendar.width d := offset jump i (steps d)
    rw [T,T] at tail
    rw [Nat.mul_succ]
    exact glue rec (grouped rec jump (congrArg headPart same)) (ih tail)

def frameAt (A : Stream d ℕ) (m : ℕ) := (A.send d).data (route A d) m

theorem same_frame (rec : Record F) (jump : ∀ i, (F d).jump i = i+d)
    (same : frameAt (F d) n i = frameAt (F d) n j) :
    item F (Calendar.width d*n) (i+Calendar.width d*2) =
      item F (Calendar.width d*n) (j+Calendar.width d*2) := by
  let a := (F d).send d
  have two (i) : a.T (a.T i) = i+Calendar.width d*2 := packet _ jump i 0
  rw [← two,← two]
  exact series_word rec jump same

#print axioms D0.Origin.Path.after_series
#print axioms D0.Origin.Path.series_word
#print axioms D0.Origin.Path.same_frame
end D0.Origin.Path
