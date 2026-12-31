import PathMeter
import PathPackets
import PathOrder

/-!
The named destinations are the actual Meter moves. A single reader
uses the starting zone and the list of destinations. It neither
consults the running balance nor looks up the time in an external
description of the path.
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

open D0.Meter
variable {y : ℕ → Vertex} {f g : ℕ → ℕ}

open D0.ScenePrice.Zone

def destinations : (d : ℕ) → (s : Zone) → Orders d s → List Vertex
  | 0, _, _ => []
  | d+1, .a, .inl i => ⟨.b,i.1⟩ :: destinations d .b i.2
  | d+1, .a, .inr i => ⟨.c,i.1⟩ :: destinations d .c i.2
  | d+1, .b, .inl i => ⟨.a,i.1⟩ :: destinations d .a i.2
  | d+1, .b, .inr i => ⟨.c,i.1⟩ :: destinations d .c i.2
  | d+1, .c, .inl i => ⟨.a,i.1⟩ :: destinations d .a i.2
  | d+1, .c, .inr i => ⟨.b,i.1⟩ :: destinations d .b i.2

theorem invertible (d : ℕ) (s : Zone) : Function.Injective (destinations d s) := by
  induction d generalizing s with
  | zero => exact fun _ _ _ => Subsingleton.elim (α:=Unit) _ _
  | succ d ih =>
    intro u v eq
    cases s <;> cases u <;> cases v <;>
      simp [destinations,(ih _).eq_iff] at eq ⊢ <;>
      rw [Prod.ext eq.1 eq.2]

def firstStop (x : Item 1) : Vertex := (destinations 1 x.1 x.2).headD ⟨.a,⟨0,by decide⟩⟩

theorem step_zone (s : Zone) (a : Orders 1 s) :
    (firstStop ⟨s,a⟩).1 = arriving 1 s a ∧ s ≠ (firstStop ⟨s,a⟩).1 := by
  cases s <;> cases a <;> simp [firstStop,destinations,arriving]

theorem prefix_step (s : Zone) (u : Orders 1 s) (w : Orders d (arriving 1 s u)) :
    destinations (d+1) s (appendTail d 1 s u w) =
      firstStop ⟨s,u⟩ :: destinations d (arriving 1 s u) w := by
  cases s <;> cases u <;> rfl

def decodeList (d : ℕ) (s : Zone) (names : List Vertex) : Item d :=
  if yes : ∃ u, destinations d s u = names then ⟨s,yes.choose⟩
  else ⟨s,(number d s).symm ⟨0,D0.ScenePrice.nonempty d s⟩⟩

theorem decode_destinations (d : ℕ) (s : Zone) (a : Orders d s) :
    decodeList d s (destinations d s a) = ⟨s,a⟩ := by
  let yes : ∃ u, destinations d s u = destinations d s a := ⟨_,rfl⟩
  rw [decodeList,dif_pos yes,(invertible d s) yes.choose_spec]

def walk (y : ℕ → Vertex) (i : ℕ) : ℕ → List Vertex
  | 0 => []
  | n+1 => y (i+1) :: walk y (i+1) n

theorem walk_is_paid (fund : Funded y f) (i n : ℕ) :
    ((account fund).prefixAt i n ()).map Prod.fst = walk y i n := by
  induction n generalizing i with
  | zero => rfl
  | succ n ih =>
    rw [Run.prefixAt]
    exact congrArg (List.cons (y (i+1))) (ih (i+1))

def readActions (d : ℕ) (q : Tape) (w : List Move) :=
  decodeList d (q.zone q.depth) (w.map Prod.fst)

#print axioms D0.Origin.Path.invertible
#print axioms D0.Origin.Path.step_zone
#print axioms D0.Origin.Path.prefix_step
#print axioms D0.Origin.Path.decode_destinations
#print axioms D0.Origin.Path.walk_is_paid
end D0.Origin.Path
