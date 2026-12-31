import PathNames

/-!
Every coherent order record can be executed on the same named meter.
The starting name within the initial zone is irrelevant and can be
chosen once. Decoding is common to all records and all ledgers.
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

def routeOf (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) : ℕ → Vertex
  | 0 => ⟨(item F 0 0).1,⟨0,by cases (item F 0 0).1 <;> decide⟩⟩
  | i+1 => firstStop (item F 1 i)

variable (rec : Record F)
include rec

theorem same_zone (i n : ℕ) : (item F n i).1 = (item F 0 i).1 := by
  obtain ⟨s,u,w,zero,_,full⟩ := pieces rec i n 0
  rw [zero]
  exact congrArg Sigma.fst full

theorem route_zone (i : ℕ) : (routeOf F i).1 = (item F 0 i).1 := by
  cases i with
  | zero => rfl
  | succ i =>
    rw [routeOf,← rec.next,strip]
    obtain ⟨z,a⟩ := item F 1 i
    cases z <;> cases a <;> rfl

theorem legal (i : ℕ) : (routeOf F i).1 ≠ (routeOf F (i+1)).1 := by
  rw [route_zone rec,← same_zone rec i 1,show routeOf F (i+1) = firstStop (item F 1 i) from rfl]
  exact (step_zone (item F 1 i).1 (item F 1 i).2).2

theorem route_words (i d : ℕ) : walk (routeOf F) i d =
    destinations d (item F d i).1 (item F d i).2 := by
  induction d generalizing i with
  | zero => rfl
  | succ d ih =>
    obtain ⟨s,u,w,first,later,full⟩ := pieces rec i d 1
    rw [walk,ih,show routeOf F (i+1) = firstStop (item F 1 i) from rfl,first,later,full]
    exact (prefix_step s u w).symm

theorem identify (fund : Funded (routeOf F) f) (i d : ℕ) :
    readActions d ((account fund).here i ()) ((account fund).prefixAt i d ()) = item F d i := by
  rw [readActions,walk_is_paid,route_words rec]
  have z : (((account fund).here i ()).zone ((account fund).here i ()).depth) =
      (item F d i).1 := by
    simpa only [account,Tape.zone,D0.Stationary.tape,min_self] using
      (route_zone rec i).trans (same_zone rec i d).symm
  rw [z,decode_destinations]

def named (rec : Record F) (fund : Funded (routeOf F) f) :
    Reading (account fund) () F where
  decode := readActions
  issued := identify rec fund

#print axioms D0.Origin.Path.same_zone
#print axioms D0.Origin.Path.route_zone
#print axioms D0.Origin.Path.legal
#print axioms D0.Origin.Path.route_words
#print axioms D0.Origin.Path.identify
end D0.Origin.Path
