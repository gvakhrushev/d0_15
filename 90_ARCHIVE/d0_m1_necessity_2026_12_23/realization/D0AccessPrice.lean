import D0Access

/-!
Use connectivity of the actual pre-return trials, with no direct mixed
pair assumed. Count the *unlinked* ranks once and use the original paid
work and norm. No change to the 74 coordinates or either sign.
-/
namespace D0.Response.Access
open D0GRExecution D0.GRFinish

abbrev Layout := (n : ℕ) → Fin n → Setup
def oneSource : Layout := fun _ _ => shared

variable (q : Reading) (s : Mask) (g : Layout)

noncomputable def covered : Mask := by
  classical
  exact fun n => (s n).filter fun x => (g n x).Linked

theorem mem_covered (n : ℕ) (x : Fin n) :
    x ∈ covered s g n ↔ x ∈ s n ∧ (g n x).Linked := by
  classical
  simp only [covered,Finset.mem_filter]

/-- Original admissibility on both submitted versions plus local
realizability of the common control on the required intermediate trials.
On a terminal rank no old-letter test of a joint actuator is required. -/
def fits (p r : Equiv.Perm (Fin q.size)) (w : Fin q.size → Equiv.Perm Bool) : Prop :=
  ∀ x m, let a := delivered (q.left.image p) x (w x m)
            let b := delivered (q.right.image r) x (w x m)
            let d := port q s x m
            Old both d a ∧ Old both d b ∧
            (x ∈ s q.size → x ∉ q.last → (g q.size x).Can m a b)

def offers : Prop := ∃ p r w, fits q s g p r w

theorem offers_iff : offers q s g ↔ crossed q s (covered s g) := by
  unfold offers fits crossed
  refine exists_congr fun p => exists_congr fun r => exists_congr fun w =>
    forall_congr' fun x => forall_congr' fun m => ?_
  dsimp only
  refine and_congr_right fun _ => and_congr_right fun _ => ?_
  by_cases last : x ∈ q.last
  · simp [last,port,Together,old_iff,Preserved]
  by_cases paired : x ∈ s q.size
  · simp only [Setup.can_iff,mem_covered,port,paired,last,if_false,if_true,
      not_false_eq_true,true_implies,true_and,diagonal]
  · simp [mem_covered,paired]

theorem native : offers q s oneSource ↔ (wired q s).returns := by
  have h : covered s oneSource = none := by
    funext n
    ext i
    simp [mem_covered,oneSource,distinct_components,none]
  rw [offers_iff,crossed_iff,h]
  have plain : minus s none = s := by funext n; simp [minus,none]
  rw [plain]

theorem linked (all : ∀ x ∈ s q.size, (g q.size x).Linked) :
    offers q s g ↔ q.bound := by
  rw [offers_iff,crossed_iff,wired_iff]
  have nothing : minus s (covered s g) q.size = ∅ := by
    ext x
    simp only [minus,Finset.mem_sdiff,mem_covered,Finset.notMem_empty,iff_false]
    exact fun h => h.2 ⟨h.1,all x h.1⟩
  rw [nothing,Finset.union_empty]
  rfl

/-- The source may have its own group of trials at each coordinate and
sign. Coverage is needed for necessity, not for recovery of solutions. -/
theorem finish_linked (F : Family) (l : F.Limits) (w : F.Work)
    (test : ∀ (t : F.Tape) (n : ℕ), Fin (F.extraCopies t n + 1) → Fin 74 → Bool → Layout)
    (required : ∀ t, F.issued t → ∀ n c i z,
      let a := F.question t n c i z
      offers a s (test t n c i z) ∧
        ∀ x ∈ s a.size, (test t n c i z a.size x).Linked)
    (allowed : ∀ t, F.liftCandidate t →
        (∀ n c i z, offers (F.question t n c i z) s (test t n c i z)) → F.issued t) :
    F.Conclusion := by
  refine F.sameFamily l ⟨?_,?_⟩ w
  · intro t ok
    apply (F.capacity t).mpr
    intro n c i z
    obtain ⟨works,link⟩ := required t ok n c i z
    exact (linked _ _ _ link).mp works
  · intro t lift works
    apply allowed t lift
    intro n c i z
    rw [offers_iff,crossed_iff,wired_iff]
    obtain ⟨a,b⟩ := (F.capacity t).mp works n c i z
    have h := Finset.card_le_card (Finset.subset_union_left
      (s₁ := (F.question t n c i z).last)
      (s₂ := minus s (covered s (test t n c i z)) (F.question t n c i z).size))
    exact ⟨a.trans (Nat.add_le_add_left h _),b.trans (Nat.add_le_add_left h _)⟩


/-- Additional, nonterminal addresses where the two commanded changes
can differ without a compulsory erroneous return. -/
noncomputable def free := (q.last ∪ minus s (covered s g) q.size) \ q.last

theorem free_iff (x : Fin q.size) :
    x ∈ free q s g ↔ x ∉ q.last ∧ x ∈ s q.size ∧ ¬(g q.size x).Linked := by
  simp only [free,minus,Finset.mem_sdiff,Finset.mem_union,mem_covered]
  tauto

def excess := (q.left.card - q.right.card + (q.right.card - q.left.card)) - q.last.card

theorem exact_capacity : offers q s g ↔ excess q ≤ (free q s g).card := by
  have total := Finset.card_sdiff_add_card_eq_card (Finset.subset_union_left
    (s₁ := q.last) (s₂ := minus s (covered s g) q.size))
  rw [offers_iff,crossed_iff,wired_iff,excess,free]
  omega

/-- An observed disagreement of the two *versions* outside the true end.
Both meters can infer it without knowing the other meter's preparation. -/
def changed (p r : Equiv.Perm (Fin q.size)) :=
  Finset.univ.filter fun x => x ∉ q.last ∧ ¬ (x ∈ q.left.image p ↔ x ∈ q.right.image r)

variable (p r : Equiv.Perm (Fin q.size)) (w : Fin q.size → Equiv.Perm Bool)

theorem signal (x : Fin q.size) (b : Bool) :
    delivered (q.left.image p) x b = delivered (q.right.image r) x b ↔
    (x ∈ q.left.image p ↔ x ∈ q.right.image r) := by
  by_cases a : x ∈ q.left.image p <;> by_cases c : x ∈ q.right.image r <;> simp [delivered,a,c]

theorem must_change : excess q ≤ (changed q p r).card := by
  have agree : ∀ x ∉ q.last ∪ changed q p r, x ∈ q.left.image p ↔ x ∈ q.right.image r := by
    intro x outside
    simp only [Finset.mem_union,changed,Finset.mem_filter,Finset.mem_univ,true_and] at outside
    tauto
  have both := kept_count_bound _ _ _ agree
  rw [Finset.card_image_of_injective _ p.injective,Finset.card_image_of_injective _ r.injective] at both
  have le := Finset.card_union_le q.last (changed q p r)
  unfold excess
  omega

theorem where_changed (ok : fits q s g p r w) : changed q p r ⊆ free q s g := by
  intro x inside
  obtain ⟨_,before,unequal⟩ := Finset.mem_filter.mp inside
  have diff := (signal q p r x (w x false)).not.mpr unequal
  obtain ⟨l,r,safe⟩ := ok x false
  have paired : x ∈ s q.size := by
    by_contra h
    simp only [port,before,h,if_false,old_iff,direct_law] at l r
    exact diff (l.trans r.symm)
  exact (free_iff q s g x).mpr ⟨before,paired,
    fun path => diff (((g q.size x).can_iff _ _ _).mp (safe paired before) path)⟩

/-- Sharpness is a construction of permutations, not a minimization
principle for the physical history. -/
theorem attained (ok : offers q s g) :
    ∃ p r w, fits q s g p r w ∧ (changed q p r).card = excess q := by
  obtain ⟨U,sub,size⟩ := Finset.exists_subset_card_eq ((exact_capacity q s g).mp ok)
  have disj : Disjoint q.last U := by
    exact Finset.disjoint_left.mpr fun _ old inside => ((free_iff q s g _).mp (sub inside)).1 old
  have allowed : oldComparison q.left q.right (q.last ∪ U) := by
    rw [old_comparison_iff,Finset.card_union_of_disjoint disj,size,excess]
    omega
  obtain ⟨p,r,w,match'⟩ := allowed
  refine ⟨p,r,w,?_,le_antisymm ?_ (must_change q p r)⟩
  · intro x m
    by_cases late : x ∈ q.last
    · simp [port,late,old_iff,Preserved]
    by_cases more : x ∈ U
    · obtain ⟨_,paired,apart⟩ := (free_iff q s g x).mp (sub more)
      simp only [port,late,paired,if_false,if_true,old_iff]
      exact ⟨common m _,common m _,fun _ _ =>
        ((g q.size x).can_iff _ _ _).mpr fun path => (apart path).elim⟩
    obtain ⟨a,b⟩ := match' x (by simp [late,more]) m
    have l := (returnsLetter_iff _ _).mp a
    have r := (returnsLetter_iff _ _).mp b
    by_cases paired : x ∈ s q.size
    · simp only [port,late,paired,if_false,if_true,old_iff]
      exact ⟨common m _,common m _,fun _ _ => ((g q.size x).can_iff _ _ _).mpr (fun _ => l.trans r.symm)⟩
    · simp [port,late,paired,old_iff,direct_law,l,r]
  · rw [← size]
    apply Finset.card_le_card
    intro x hx
    obtain ⟨_,before,diff⟩ := Finset.mem_filter.mp hx
    by_contra outside
    obtain ⟨a,b⟩ := match' x (by simp [before,outside]) false
    exact diff ((signal q p r x (w x false)).mp
      (((returnsLetter_iff _ _).mp a).trans ((returnsLetter_iff _ _).mp b).symm))

end D0.Response.Access
