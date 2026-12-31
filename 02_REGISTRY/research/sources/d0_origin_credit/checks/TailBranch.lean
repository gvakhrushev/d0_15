import TailOrigin
import PathStart

/-!
Branches through an arbitrary next named order, with an identical
past, including payments. Future names may change. The auxiliary
generous bill is used only to construct a solvent past on the new route.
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

variable {G : ∀ d, D0.Bias.Stream d ℕ} {y' : ℕ → Vertex}
  {a : Orders i s}

theorem same_walk {k : ℕ} (eq : walk y k i = walk y' k i)
    (before : k < j) (inside : j ≤ k+i) : y j = y' j := by
  induction i generalizing k with
  | zero => omega
  | succ i ih =>
    simp only [walk,List.cons.injEq] at eq
    by_cases first : j=k+1
    · rw [first]
      exact eq.1
    exact ih eq.2 (by omega) (by omega)

theorem same_route (rec : Record F) (other : Record G)
    (same : item F i 0 = item G i 0) :
    ∀ j ≤ i, routeOf F j = routeOf G j := by
  intro j before
  by_cases init : j=0
  · have zone : (item F 0 0).1 = (item G 0 0).1 := by
      rw [← same_zone rec 0 i,← same_zone other 0 i,same]
    rw [init,routeOf,routeOf]
    exact congrArg firstVertexOf zone
  exact same_walk (k:=0) (i:=i) (by rw [route_words rec,route_words other,same])
    (by omega) (by omega)

theorem route_branch (h : Scale p r k) (rec : Record F)
    (read : item F i 0 = ⟨s,a⟩) (e : Orders 1 (arriving i s a)) :
    ∃ G : ∀ d, D0.Bias.Stream d ℕ, Record G ∧ alignedAt G ∧ diffuse G r ∧
      item G i 0 = ⟨s,a⟩ ∧ item G (i+1) 0 = ⟨s,D0.Bias.attach i s a e⟩ ∧
      ∀ j ≤ i, routeOf F j = routeOf G j := by
  obtain ⟨G,rec',al,light,word⟩ := begins_word h (D0.Bias.attach i s a e)
  have same := (rec'.extend 0 i s a).mpr ⟨e,word⟩
  exact ⟨G,rec',al,light,same,word,same_route rec rec' (read.trans same.symm)⟩

def provisional (f : ℕ → ℕ) (i t : ℕ) := f t + 13*(t-i)

theorem new_route_bill (fund : Funded y f) (same : ∀ j ≤ i, y j = y' j)
    (edge : ∀ j, (y' j).1 ≠ (y' (j+1)).1) : Funded y' (provisional f i) := by
  refine ⟨edge,by simp [provisional,fund.zero],?_⟩
  intro j t le
  change provisional f i t + joint (y' t).1 (j-t) ≤ provisional f i j
  unfold provisional
  by_cases old : t ≤ i
  · rw [← same t old]
    have bound : f t + joint (y t).1 (j-t) ≤ f j := fund.old j t le
    omega
  have low := funded_mono fund le
  have cap := short_formula (y' t).1 (j-t)
  omega

theorem past_match {g : ℕ → ℕ} (fund : Funded y f) (other : Funded y' g)
    (same : ∀ j ≤ i, y j = y' j) (paid : ∀ j ≤ i, f j = g j) :
    ∀ j ≤ i, (account fund).here j () = (account other).here j () := by
  intro j le
  change D0.Stationary.tape f y j = D0.Stationary.tape g y' j
  simp only [D0.Stationary.tape,Tape.mk.injEq,true_and]
  constructor <;> funext t
  · exact paid _ ((min_le_right t j).trans le)
  · exact same _ ((min_le_right t j).trans le)

#print axioms D0.Origin.Path.same_walk
#print axioms D0.Origin.Path.same_route
#print axioms D0.Origin.Path.route_branch
#print axioms D0.Origin.Path.new_route_bill
#print axioms D0.Origin.Path.past_match
end D0.Origin.Path
