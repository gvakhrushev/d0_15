import Grid

/-!
A weighted threshold for orders with *both* one-sided rivals.
Start from the full rectangle left after striking singleton rows
and columns. This counts intersections without a second charge.
-/
noncomputable section
namespace D0.Addressed
open D0.Fourteen D0.OneReader D0.JointTest
open scoped Classical

def marked (G : Finset Cell) (f : Cell → Nbr) := (alone G f).image f

theorem marked_size (G : Finset Cell) (f : Cell → Nbr) :
    (marked G f).card = (alone G f).card := by
  apply Finset.card_image_of_injOn
  intro a ha b hb same
  exact (Finset.mem_filter.mp ha).2 b (Finset.mem_filter.mp hb).1 same

def clean (G : Finset Cell) : Finset Cell :=
  (marked G Prod.fst)ᶜ ×ˢ (marked G Prod.snd)ᶜ

theorem unused (G : Finset Cell) (f : Cell → Nbr) {e : Cell} (present : e ∈ G)
    (rival : e ∉ alone G f) : f e ∈ (marked G f)ᶜ := by
  apply Finset.mem_compl.mpr
  intro mark
  obtain ⟨a,ha,h⟩ := Finset.mem_image.mp mark
  have same := (Finset.mem_filter.mp ha).2 e present h
  exact rival (same ▸ ha)

theorem inside (G : Finset Cell) : live G ⊆ clean G := by
  intro e he
  obtain ⟨present,both⟩ := Finset.mem_sdiff.mp he
  exact Finset.mem_product.mpr
    ⟨unused G Prod.fst present (fun a => both (Finset.mem_union_left _ a)),
     unused G Prod.snd present (fun a => both (Finset.mem_union_right _ a))⟩

theorem clean_card (G : Finset Cell) :
    (clean G).card = (24-(alone G Prod.fst).card)*(24-(alone G Prod.snd).card) := by
  unfold clean
  rw [Finset.card_product, Finset.card_compl, Finset.card_compl,marked_size,marked_size]
  simp [Nbr]

abbrev heavy := (counts 13).2.1
abbrev extent := (counts 14).1

theorem remains (G : Finset Cell) (f : Cell → Nbr) :
    extent - (alone G f).card * heavy ≤ ∑ i ∈ (marked G f)ᶜ, load i := by
  have one : ∀ i, load i ≤ heavy := by
    rintro (i|i)
    · exact le_refl _
    · exact sizes.2.2.1
  have full : (∑ v : Nbr, load v) = extent := by
    rw [Fintype.sum_sum_type]
    simp only [load, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul]
    rfl
  have lost := Finset.sum_le_card_nsmul (marked G f) load heavy (fun i _ => one i)
  rw [smul_eq_mul,marked_size] at lost
  have add := Finset.sum_add_sum_compl (marked G f) load
  rw [full] at add
  apply Nat.sub_le_iff_le_add.mpr
  rw [Nat.add_comm]
  exact add.symm.le.trans (Nat.add_le_add_right lost _)

theorem weighted (G : Finset Cell) :
    (extent - (alone G Prod.fst).card*heavy) * (extent - (alone G Prod.snd).card*heavy)
      ≤ (∑ e ∈ live G, choices e) + ((clean G).card - (live G).card)*maxCell := by
  have base : (extent - (alone G Prod.fst).card*heavy) *
      (extent - (alone G Prod.snd).card*heavy) ≤ ∑ e ∈ clean G, choices e := by
    rw [clean, Finset.sum_product]
    simp only [choices, ← Finset.mul_sum, ← Finset.sum_mul]
    exact Nat.mul_le_mul (remains G Prod.fst) (remains G Prod.snd)
  have omitted := Finset.sum_le_card_nsmul (clean G \ live G) choices maxCell (fun e _ => each e)
  rw [smul_eq_mul, Finset.card_sdiff_of_subset (inside G)] at omitted
  have add := Finset.sum_sdiff (inside G) (f := choices)
  rw [Nat.add_comm]
  exact base.trans (add.symm.le.trans (Nat.add_le_add_right omitted _))

theorem constants :
    extent = 5986628124149309434 ∧ heavy = 257453571028232128 ∧
    maxCell = 66282341235188965341855229051408384 := by
  refine ⟨sizes.2.2.2.1,sizes.2.2.2.2,?_⟩
  unfold maxCell
  rw [sizes.2.2.2.2]
  norm_num

/-- This inequality also rules out all four-singleton configurations
when at most 87 cells are absent. -/
theorem arithmetic (r c m u n : ℕ)
    (rows : r ≤ 3) (cols : c ≤ 3) (number : 489 ≤ n) (loss : n ≤ m+r+c)
    (space : m ≤ (24-r)*(24-c))
    (weight : (extent - r*heavy)*(extent - c*heavy) ≤ u + ((24-r)*(24-c)-m)*maxCell) :
    30022797787681219206024726788999162788 ≤ u ∧
    (503 ≤ n → 30950750564973864720810699995718880164 ≤ u) := by
  rw [constants.1,constants.2.1,constants.2.2] at weight
  interval_cases r <;> interval_cases c <;> norm_num at space weight <;> omega

theorem sharp (G : Finset Cell) (large : 489 ≤ G.card) :
    30022797787681219206024726788999162788 ≤ Fintype.card (Orders G) ∧
    (503 ≤ G.card → 30950750564973864720810699995718880164 ≤ Fintype.card (Orders G)) := by
  have r := few G large Prod.fst id (fun _ _ => rfl) Function.injective_id
  have c := few G large Prod.snd Prod.swap (fun _ _ => rfl) Prod.swap_injective
  have both := Finset.card_union_le (alone G Prod.fst) (alone G Prod.snd)
  have loss := Finset.le_card_sdiff (t := G)
    (s := alone G Prod.fst ∪ alone G Prod.snd)
  have space := Finset.card_le_card (inside G)
  have weight := weighted G
  rw [clean_card] at space weight
  rw [orders_card]
  exact arithmetic _ _ (live G).card _ _ r c large (by unfold live; omega) space weight

theorem sharp_address (table : Fin 89 → Finset Cell)
    (data : 43433 ≤ ∑ i, (table i).card) :
    ∃ i, Nat.fib 181 < Fintype.card (Orders (table i)) := by
  have large : ∃ i, 489 ≤ (table i).card := by
    by_contra! none
    have h : (∑ i, (table i).card) ≤ ∑ _ : Fin 89, (488 : ℕ) :=
      Finset.sum_le_sum (fun i _ => Nat.le_of_lt_succ (none i))
    norm_num at h
    omega
  obtain ⟨i,hi⟩ := large
  exact ⟨i,lt_of_lt_of_le (by norm_num) (sharp _ hi).1⟩

/-- The cheap population cannot cover every live profile, even if
every datum uses its own branch of a single decoder. -/
theorem hard_address (table : Fin 89 → Finset Cell)
    (data : 43433 ≤ ∑ i, (table i).card)
    {Q : Type} (ask : ∀ i, Orders (table i) → Q → Prop)
    (visible : ∀ i, Separates (ask i)) (reader : Fin 89 → Ticket Q) :
    ∃ i, ∃ e, Hard (reader i) (ask i e) 181 := by
  obtain ⟨i,many⟩ := sharp_address table data
  exact ⟨i,witness (b := 180) (reader i) (visible i) many⟩

#print axioms weighted
#print axioms arithmetic
#print axioms sharp
#print axioms sharp_address
#print axioms hard_address
end D0.Addressed
