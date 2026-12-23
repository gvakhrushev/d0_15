import D0AccessBound

/-!
A parent map of the birth tree is not an edge of the pre-return graph.
First allow arbitrary recodings. Then compute the exact components when
each observer reads a subset of a common, freely continued word.
-/
namespace D0.Response.Access.Origin
open D0GRExecution D0.GRFinish Filter Topology

/-- Refining a test cannot join two separated trials if both old local
observations and the required trial itself descend, with endpoints fixed. -/
theorem project (g h : Setup) (drop : h.Trial → g.Trial)
    (l : h.L → g.L) (r : h.R → g.R)
    (left : ∀ x, g.left (drop x) = l (h.left x))
    (right : ∀ x, g.right (drop x) = r (h.right x))
    (first : drop h.first = g.first) (second : drop h.second = g.second)
    (path : h.Linked) : g.Linked := by
  have step : ∀ x y, h.Edge x y → g.Edge (drop x) (drop y) := by
    intro x y a
    rcases a with a|a
    · exact Or.inl ((left x).trans ((congrArg l a).trans (left y).symm))
    · exact Or.inr ((right x).trans ((congrArg r a).trans (right y).symm))
  have go : ∀ z, h.FromFirst z → g.FromFirst (drop z) := by
    intro z p
    induction p with
    | refl => rw [first]; exact Relation.ReflTransGen.refl
    | tail _ e ih => exact ih.tail (step _ _ e)
  unfold Setup.Linked
  rw [← second]
  exact go h.second path

/-- The index set lists free births after fixing the common preparation.
An orientation of a required AB/BA pair can count as one free coordinate.
No assertion here that arbitrary constrained tables are products. -/
structure Word where
  I : Type
  L : Set I
  R : Set I
  a : I → Bool
  b : I → Bool

namespace Word
variable (w : Word)

def trials : Setup where
  Trial := w.I → Bool
  L := w.L → Bool
  R := w.R → Bool
  left x i := x i.val
  right x i := x i.val
  first := w.a
  second := w.b

def conflict := ∃ i ∈ w.L ∩ w.R, w.a i ≠ w.b i

/-- An exact obstruction with no graph search. The common subset may
be Option.nonempty. Constant old data there do not obstruct the return. -/
theorem components : w.trials.Linked ↔ ¬ w.conflict := by
  classical
  constructor
  · rintro path ⟨i,⟨hi,hj⟩,diff⟩
    exact diff (w.trials.constant (fun x => x ⟨i,hi⟩) (fun y => y ⟨i,hj⟩)
      (fun _ => rfl) path)
  · intro h
    refine w.trials.one_mix (fun i => if i ∈ w.L then w.a i else w.b i) ?_ ?_
    · funext i
      exact (if_pos i.property).symm
    · funext i
      change (if i.val ∈ w.L then w.a i.val else w.b i.val) = w.b i.val
      split
      · exact Classical.byContradiction fun ne => h ⟨i.val,⟨‹_›,i.property⟩,ne⟩
      · rfl

end Word

abbrev Plan := (n : ℕ) → Fin n → Word
def layout (u : Plan) : Layout := fun n i => (u n i).trials

noncomputable def disputed (q : Reading) (s : Mask) (u : Plan) : Finset (Fin q.size) := by
  classical
  exact (s q.size \ q.last).filter fun i => (u q.size i).conflict

/-- Substitute in the parent criterion *without* requiring all contacts
or statistical independence. Count only conflicting, nonterminal ranks. -/
theorem price (q : Reading) (s : Mask) (u : Plan) :
    offers q s (layout u) ↔ excess q ≤ (disputed q s u).card := by
  classical
  have eq : free q s (layout u) = disputed q s u := by
    ext i
    simp only [free_iff,layout,Word.components,not_not,disputed,
      Finset.mem_filter,Finset.mem_sdiff]
    tauto
  rw [exact_capacity,eq]

/-- The same admitted family, not a new terminal. -/
theorem finish (s : Mask) (F : Family) (l : F.Limits) (w : F.Work)
    (u : ∀ (t : F.Tape) (n : ℕ), Fin (F.extraCopies t n + 1) → Fin 74 → Bool → Plan)
    (required : ∀ t, F.issued t → ∀ n c i z,
      let a := F.question t n c i z
      offers a s (layout (u t n c i z)) ∧
        ∀ x ∈ s a.size, ¬ (u t n c i z a.size x).conflict)
    (allowed : ∀ t, F.liftCandidate t →
        (∀ n c i z, offers (F.question t n c i z) s (layout (u t n c i z))) → F.issued t) :
    F.Conclusion := by
  refine finish_linked s F l w (fun t n c i z => layout (u t n c i z)) ?_ allowed
  intro t h n c i z
  obtain ⟨ok,agree⟩ := required t h n c i z
  exact ⟨ok,fun x hx => (Word.components _).mpr (agree x hx)⟩

/-- One freely generated orientation followed by arbitrarily many
separate local births. Nothing was supplied before the common root. -/
abbrev Digit (k : ℕ) := Option (Bool × Fin k)
def grown (k : ℕ) : Word where
  I := Digit k
  L := {i | ∀ j, i ≠ some (true,j)}
  R := {i | ∀ j, i ≠ some (false,j)}
  a _ := false
  b := Option.isNone

def leaf (k : ℕ) (bit : Bool) (a b : Fin k → Bool) : (grown k).trials.Trial
  | Option.none => bit
  | some (false,j) => a j
  | some (true,j) => b j

theorem all_choices (k : ℕ) (bit : Bool) (a b : Fin k → Bool) :
    let g := (grown k).trials
    let x := leaf k bit a b
    g.left x ⟨Option.none,by intro j; simp⟩ = bit ∧
    g.right x ⟨Option.none,by intro j; simp⟩ = bit ∧
    ∀ j, g.left x ⟨some (false,j),by intro t; simp⟩ = a j ∧
         g.right x ⟨some (true,j),by intro t; simp⟩ = b j := by
  exact ⟨rfl,rfl,fun j => ⟨rfl,rfl⟩⟩

theorem separated (k : ℕ) : ¬ (grown k).trials.Linked := by
  intro h
  exact ((grown k).components.mp h) ⟨Option.none,⟨by intro j; simp,by intro j; simp⟩,Bool.false_ne_true⟩

def repeatAt (k : ℕ) : Plan := fun _ _ => grown k

theorem retained (q : Reading) (s : Mask) (k : ℕ) :
    offers q s (layout (repeatAt k)) ↔ offers q s oneSource := by
  have eq : covered s (layout (repeatAt k)) = covered s oneSource := by
    funext n
    ext i
    simp only [mem_covered,layout,repeatAt,oneSource,separated,distinct_components]
  rw [offers_iff,offers_iff,eq]

/-- Even an unbounded suffix, chosen anew at each scale, sign, and
question, cannot by itself eliminate the conditional witness of §6. -/
theorem survives_growth {F : Family} {s : Mask} (P : Schedule F s) (t : F.Tape)
    (a : Window P t) (e : Example P t) (gain : ∀ k, 0 < (F.stage t k).gain)
    (depth : ∀ n, Fin (F.extraCopies t n + 1) → Fin 74 → Bool → ℕ) :
    (∀ n c i z, offers (F.question t n c i z) s (layout (repeatAt (depth n c i z)))) ∧
    (route F s).issued t ∧ ¬ (route F s).stationary t ∧
    ∀ᶠ n in atTop, a.mass / 32 ≤ ‖(F.stage t n).normalized‖ := by
  obtain ⟨h,rest⟩ := survives P t a e gain
  exact ⟨fun n c i z => (retained _ _ _).mpr (h n c i z),rest⟩

end D0.Response.Access.Origin
