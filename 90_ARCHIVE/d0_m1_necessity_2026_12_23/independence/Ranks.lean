import Work

/-!
One fixed value of m suffices, provided both versions use the same earlier
write. Ranks refer to a single polarity and include the exceptional
terminal row in the denominator. All actual transfers are still charged.
-/
namespace D0.Independent
open D0GRExecution D0.GRFinish
noncomputable section

namespace Order
variable {q : Reading} (p : Order q)

def misses (m s : Bool) :=
  Finset.univ.filter fun i => i ∉ q.last ∧ p.send i s m ≠ m

def errors (m : Bool) := (p.misses m false).card + (p.misses m true).card

/-- H is the difference of positive cardinalities, in absolute value. -/
def H (r : Reading) := (r.left.card - r.right.card) + (r.right.card - r.left.card)

theorem lower (m : Bool) : H q ≤ q.last.card + p.errors m := by
  let Z := q.last ∪ (p.misses m false ∪ p.misses m true)
  have same : ∀ i ∉ Z, i ∈ q.left.image p.first ↔ i ∈ q.right.image p.second := by
    intro i hi
    have h : i ∉ q.last := fun y => hi (Finset.mem_union_left _ y)
    have eq (s : Bool) : p.send i s m = m := by
      by_contra ne
      apply hi
      apply Finset.mem_union_right
      have t : i ∈ p.misses m s := Finset.mem_filter.mpr ⟨Finset.mem_univ i,h,ne⟩
      cases s
      · exact Finset.mem_union_left _ t
      · exact Finset.mem_union_right _ t
    have t := (eq false).trans (eq true).symm
    by_cases a : i ∈ q.left.image p.first <;> by_cases b : i ∈ q.right.image p.second <;>
      simp [send,delivered,a,b] at t ⊢
  have card := kept_count_bound _ _ _ same
  rw [Finset.card_image_of_injective q.left p.first.injective,
    Finset.card_image_of_injective q.right p.second.injective] at card
  have bound : Z.card ≤ q.last.card + p.errors m :=
    (Finset.card_union_le _ _).trans (Nat.add_le_add_left (Finset.card_union_le _ _) _)
  unfold H
  omega

/-- The same pair of orders realizes the minimum for both m. -/
theorem attainable (r : Reading) :
    ∃ u : Order r, ∀ m, u.errors m = H r - r.last.card := by
  let k := H r - r.last.card
  have room : k ≤ (Finset.univ \ r.last).card := by
    rw [Finset.card_sdiff_of_subset (Finset.subset_univ r.last)]
    have hl := Finset.card_le_univ r.left
    have hr := Finset.card_le_univ r.right
    simp only [Finset.card_univ] at *
    unfold k H
    omega
  obtain ⟨D,sub,n⟩ := Finset.exists_subset_card_eq room
  have sep : Disjoint r.last D := Finset.disjoint_left.mpr
    (fun _ hl hd => (Finset.mem_sdiff.mp (sub hd)).2 hl)
  let s : Reading := {r with last := r.last ∪ D}
  have size : s.last.card = r.last.card + k := by
    change (r.last ∪ D).card = _
    rw [Finset.card_union_of_disjoint sep,n]
  have cap : s.possible := by
    rw [Reading.possible,first_reading_iff,size]
    change r.left.card ≤ r.right.card + (r.last.card+k) ∧
      r.right.card ≤ r.left.card + (r.last.card+k)
    unfold k H
    omega
  obtain ⟨v,good⟩ := (order_iff s).mpr cap
  let flip : Equiv.Perm Bool := ⟨Bool.not,Bool.not,by decide,by decide⟩
  let enc := fun i => if i ∈ r.left.image v.first then Equiv.refl Bool else flip
  let u : Order r := ⟨v.first,v.second,fun i => if i ∈ D then enc i else v.write i⟩
  have outside (i : Fin r.size) (hi : i ∉ r.last) (h : i ∉ D) (m b : Bool) :
      u.send i b m = m := by
    have old := good i (show i ∉ s.last from by simp [s,hi,h]) b m
    simpa [u,send,h,s] using old
  refine ⟨u,fun m => ?_⟩
  have z : u.misses m false = ∅ := by
    apply Finset.eq_empty_iff_forall_notMem.mpr
    intro i hi
    obtain ⟨_,inter,ne⟩ := Finset.mem_filter.mp hi
    apply ne
    by_cases h : i ∈ D
    · by_cases l : i ∈ r.left.image v.first <;> simp [u,send,enc,h,delivered,l,flip,-Finset.mem_image]
    · exact outside i inter h m false
  have Hsub : u.misses m true ⊆ D := by
    intro i hi
    obtain ⟨_,inter,ne⟩ := Finset.mem_filter.mp hi
    exact Classical.byContradiction fun h => ne (outside i inter h m true)
  have small : u.errors m ≤ k := by
    simpa [errors,z,n] using (Finset.card_le_card Hsub)
  exact le_antisymm small (Nat.sub_le_iff_le_add'.mpr (u.lower m))

/-- Counts of actually unanswered interior inputs are retained as well. -/
theorem erased (m : Bool) (seen lost : Bool → Finset (Fin q.size))
    (covers : ∀ s, p.misses m s ⊆ seen s ∪ lost s) :
    H q ≤ q.last.card + (seen false).card + (seen true).card +
        (lost false).card + (lost true).card := by
  have b (s) := (Finset.card_le_card (covers s)).trans (Finset.card_union_le _ _)
  have bound := p.lower m
  unfold errors at bound
  have l := b false
  have r := b true
  omega

end Order

end
end D0.Independent
