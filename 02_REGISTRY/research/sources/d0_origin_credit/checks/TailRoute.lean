import TailBranch

/-!
For each literal next name the very same full prefix has a solvent
continuation. All later original goals are met optimally and the same
readers still work. This does not choose that continuation for nature.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open D0.Meter D0.Shared Filter Serial
open scoped Classical Topology

variable {p r k : ℝ} {i j n l d t M N c : ℕ} {s u : Zone}
  {y : ℕ → Vertex} {f : ℕ → ℕ} {F : ∀ d, D0.Bias.Stream d ℕ}
  {P : VerificationProtocol} {R : Type} {emit : R → List Bool} {work : Expenses ℕ}

variable {G : ∀ d, D0.Bias.Stream d ℕ} {g : ℕ → ℕ}
  {a : Orders i s} {e : Orders 1 (arriving i s a)}

def samePreparation (fund : Funded (routeOf F) f) (other : Funded (routeOf G) g) (i : ℕ) :=
  (∀ j ≤ i, (account fund).here j () = (account other).here j ()) ∧
    ∀ j < i, (account fund).step j () = (account other).step j ()

theorem flat_after (h : Scale p r k) (fund : Funded y f) (i : ℕ)
    (exactly : ∀ j ≥ i, ∀ n, (account fund).HasRun () j n) :
    ∀ d, stableSpan p r k y f i d := by
  intro d
  apply (law_at_cut h fund i d).mp
  apply Eventually.of_forall
  intro n
  have bound {j : ℕ} (late : i ≤ j) (m : ℕ) :
      f j + askPrice fund j m = f (j+m) :=
    (quote_nat fund j m).trans ((policy fund j m).mp (exactly j late m)).symm
  rw [closedBill,closedBill,bound (Nat.le_add_right i d),bound le_rfl,zero_add,Nat.add_assoc]

theorem every_name (h : Scale p r k) (fund : Funded (routeOf F) f) (rec : Record F)
    (V : VerificationContract P) (emit : R → List Bool) (work : Expenses ℕ)
    (read : item F i 0 = ⟨s,a⟩) (e : Orders 1 (arriving i s a)) :
    ∃ G : ∀ d, D0.Bias.Stream d ℕ, ∃ g, ∃ other : Funded (routeOf G) g,
      Record G ∧ item G i 0 = ⟨s,a⟩ ∧ item G (i+1) 0 = ⟨s,D0.Bias.attach i s a e⟩ ∧
      samePreparation fund other i ∧ acceptsAll (account other) G ∧
      tests (account other) () P emit work G 1 ∧
      (∀ j ≥ i, ∀ n, (account other).HasRun () j n) ∧
      ∀ d, stableSpan p r k (routeOf G) g i d := by
  obtain ⟨G,ok,al,light,first,word,same⟩ := route_branch h rec read e
  let base := new_route_bill fund same (legal ok)
  let other := continues base i
  have kept (j : ℕ) (le : j ≤ i) : f j = dueAt (routeOf G) (provisional f i) i j := by
    rw [← past _ _ _ j le,provisional,Nat.sub_eq_zero_of_le le,mul_zero,add_zero]
  have all : acceptsAll (account other) G :=
    fun {_} v {_} _ _ => sound h v ok light other (recovers base h i)
  have aligned : aligned G := fun m => ⟨m+1,by omega,al _⟩
  refine ⟨G,_,other,ok,first,word,⟨past_match fund other same kept,?_⟩,all,
    probes h aligned (all V emit work).2.2.2,all_later base i,flat_after h other i (all_later base i)⟩
  intro j le
  change [advance (routeOf F) f j] = [advance (routeOf G) _ j]
  rw [advance,advance,same _ le,kept _ le,kept j le.le]

#print axioms D0.Origin.Path.flat_after
#print axioms D0.Origin.Path.every_name
end D0.Origin.Path
