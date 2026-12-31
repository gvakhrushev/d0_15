import PathArchive

/-!
Genuine equality dictionaries. Each admissible packet is assigned
one leaf. There are no extra responses or repeated leaves. The cost
of any chosen packet can be placed anywhere from 1 to card-1.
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
open D0.Foundation.M1ClassAdmissibility
variable {b₀ a₀ : Run device Unit} {H U : ℕ → ℕ}
open D0.OneReader
variable {X : Type} {C : Finset X} {T T' : Ticket X}

def plainTree (C : Finset X) (T : Ticket X) :=
  T.outputs.length = C.card ∧ ∀ x : X, (∃ b, Fits (fun y => x=y) T b) ↔ x ∈ C

def leafFor (x : X) : Ticket X := .stop (fun y => x=y)

theorem one_leaf (x : X) : plainTree {x} (leafFor x) := by
  refine ⟨by simp [leafFor,Ticket.outputs],fun y => ?_⟩
  rw [Finset.mem_singleton]
  constructor
  · rintro ⟨_,yes⟩
    exact (yes x).mp rfl
  rintro rfl
  exact ⟨0,fun _ => Iff.rfl⟩

theorem join_trees {C' : Finset X} (first : plainTree C T) (second : plainTree C' T')
    (sep : Disjoint C C') : plainTree (C ∪ C') (.fork T T') := by
  refine ⟨by rw [Ticket.outputs,List.length_append,first.1,second.1,Finset.card_union_of_disjoint sep],
    fun x => ?_⟩
  rw [Finset.mem_union,← first.2,← second.2]
  constructor
  · rintro ⟨b,eq⟩
    rcases eq with ⟨_,a⟩|⟨_,a⟩
    · exact Or.inl ⟨_,a⟩
    exact Or.inr ⟨_,a⟩
  rintro (⟨b,a⟩|⟨b,a⟩)
  · exact ⟨b+1,Or.inl ⟨by omega,a⟩⟩
  exact ⟨b+2,Or.inr ⟨by omega,a⟩⟩

theorem add_left (x : X) (hx : x ∈ C) (ok : plainTree (C.erase x) T) :
    plainTree C (.fork (leafFor x) T) := by
  have yes := join_trees (one_leaf x) ok (by simp)
  rwa [Finset.singleton_union,Finset.insert_erase hx] at yes

theorem any_tree (C : Finset X) (pos : C.Nonempty) : ∃ T, plainTree C T := by
  induction C using Finset.induction_on with
  | empty => simp at pos
  | @insert x C hx ih =>
    by_cases yes : C.Nonempty
    · obtain ⟨t,good⟩ := ih yes
      have ok := join_trees (one_leaf x) good (by simp [hx])
      rw [Finset.singleton_union] at ok
      exact ⟨_,ok⟩
    rw [Finset.not_nonempty_iff_eq_empty.mp yes]
    exact ⟨_,one_leaf x⟩

theorem assign_depth (x : X) (hx : x ∈ C) (depth : ℕ) (room : depth+1 < C.card) :
    ∃ T, plainTree C T ∧ ∀ b, Fits (fun y => x=y) T b ↔ depth+1 ≤ b := by
  induction depth generalizing C with
  | zero =>
    obtain ⟨t,ok⟩ := any_tree (C.erase x) (Finset.card_pos.mp (by
      rw [Finset.card_erase_of_mem hx]; omega))
    refine ⟨_,add_left x hx ok,fun b => ?_⟩
    rw [Fits]
    exact ⟨fun yes => by rcases yes with ⟨le,_⟩|⟨le,_⟩ <;> omega,
      fun le => Or.inl ⟨le,fun _ => Iff.rfl⟩⟩
  | succ depth ih =>
    obtain ⟨y,other⟩ := Finset.card_pos.mp
      (show 0 < (C.erase x).card by rw [Finset.card_erase_of_mem hx]; omega)
    obtain ⟨ne,hy⟩ := Finset.mem_erase.mp other
    obtain ⟨t,ok,spot⟩ := ih (C:=C.erase y) (Finset.mem_erase.mpr ⟨Ne.symm ne,hx⟩)
      (by rw [Finset.card_erase_of_mem hy]; omega)
    have yes := join_trees ok (one_leaf y) (by simp)
    rw [Finset.union_singleton,Finset.insert_erase hy] at yes
    refine ⟨_,yes,fun b => ?_⟩
    rw [Fits,spot]
    refine ⟨?_,fun le => Or.inl ⟨by omega,by omega⟩⟩
    rintro (⟨_,le⟩|⟨_,hit⟩)
    · omega
    exact False.elim (ne ((hit x).mpr rfl))

#print axioms D0.Origin.Path.one_leaf
#print axioms D0.Origin.Path.join_trees
#print axioms D0.Origin.Path.add_left
#print axioms D0.Origin.Path.any_tree
#print axioms D0.Origin.Path.assign_depth
end D0.Origin.Path
