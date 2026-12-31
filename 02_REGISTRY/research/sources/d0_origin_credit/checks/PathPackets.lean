import PathEcho

/-!
A sequence of packets determines an ordinary contiguous word of the
observed path. Splitting and joining use the actual end zone. No
independence of packet positions or alignment is required.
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


theorem pieces (rec : Record F) (i q d : ℕ) :
    ∃ s, ∃ u : Orders d s, ∃ w : Orders q (arriving d s u),
      item F d i = ⟨s,u⟩ ∧ item F q (i+d) = ⟨arriving d s u,w⟩ ∧
      item F (q+d) i = ⟨s,appendTail q d s u w⟩ := by
  obtain ⟨s,a,eq⟩ : ∃ s, ∃ a : Parts q d s, item F (q+d) i = ⟨s,orderEquiv q d s a⟩ := by
    let b := item F (q+d) i
    exact ⟨b.1,(orderEquiv _ _ _).symm b.2,by rw [Equiv.apply_symm_apply]⟩
  exact ⟨s,a.1,a.2,initial rec _ _ _ _ _ _ eq,suffix rec _ _ _ _ _ _ eq,eq⟩

theorem glue (rec : Record F) (left : item F d i = item F d j)
    (right : item F q (i+d) = item F q (j+d)) : item F (q+d) i = item F (q+d) j := by
  obtain ⟨s,a,b,l,r,word⟩ := pieces rec i q d
  obtain ⟨t,e,f,l',r',word'⟩ := pieces rec j q d
  rw [l,l'] at left
  obtain ⟨rfl,eq⟩ := Sigma.mk.inj left
  obtain rfl := eq_of_heq eq
  rw [r,r'] at right
  obtain rfl := eq_of_heq (Sigma.mk.inj right).2
  exact word.trans word'.symm

theorem recast {T : Zone → Type} {s z : Zone} (e : s=z) (u : T s) :
    (⟨z,e ▸ u⟩ : Sigma T) = ⟨s,u⟩ := by subst z; rfl

abbrev Stack (d m : ℕ) := (s : Zone) × Packet d m s

def stackAt (A : Stream d ℕ) (m i : ℕ) : Stack d m := ⟨A.loc i,A.collect m i⟩

def firstPart (w : Stack d (n+1)) : Item d := ⟨w.1,w.2.1⟩
def afterPart (w : Stack d (n+1)) : Stack d n := ⟨arriving d w.1 w.2.1,w.2.2⟩

theorem tail_group (A : Stream d ℕ) (n i : ℕ) :
    afterPart (stackAt A (n+1) i) = stackAt A n (A.jump i) := by
  rw [stackAt,Stream.collect]
  exact recast (A.link i) _

theorem grouped (rec : Record F) (jump : ∀ i, (F d).jump i = i+d)
    (same : stackAt (F d) n i = stackAt (F d) n j) : item F (d*n) i = item F (d*n) j := by
  induction n generalizing i j with
  | zero =>
    have eq : (F d).loc i = (F d).loc j := congrArg Sigma.fst same
    rw [Nat.mul_zero]
    obtain ⟨s,a,b,lo,_,full⟩ := pieces rec i d 0
    obtain ⟨t,e,f,hi,_,full'⟩ := pieces rec j d 0
    rw [lo,hi]
    have l : (F d).loc i = s := congrArg Sigma.fst full
    have r : (F d).loc j = t := congrArg Sigma.fst full'
    rw [l,r] at eq
    subst t
    exact congrArg (Sigma.mk s) (show a=e from Subsingleton.elim (α:=Unit) _ _)
  | succ n ih =>
    have tail := congrArg afterPart same
    rw [tail_group,tail_group,jump,jump] at tail
    rw [Nat.mul_succ]
    exact glue rec (congrArg firstPart same) (ih tail)

#print axioms D0.Origin.Path.pieces
#print axioms D0.Origin.Path.glue
#print axioms D0.Origin.Path.recast
#print axioms D0.Origin.Path.tail_group
#print axioms D0.Origin.Path.grouped
end D0.Origin.Path
