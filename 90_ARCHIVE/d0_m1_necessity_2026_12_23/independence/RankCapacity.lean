import MeasuredRank

/-! Exact effective allowance and the error budget without a uniform
signal or any independent choice of messages. -/
namespace D0.Independent.Echo.Single.Trial
open D0.GRFinish D0GRExecution Finset
noncomputable section
open scoped Classical

variable {I : Type} {q : I → Reading} (b : Trial q)

theorem original_holes (j : I) : (q j).last ⊆ Order.dark (b.weight j) := by
  intro i inside
  have z (s : Bool) : b.weight j i s = 0 := by
    apply sum_eq_zero
    intro x ok
    have same : b.place x = ⟨j,i,s⟩ := (mem_filter.mp ok).2
    have terminal : (b.hit x).rank ∈ (q (b.hit x).j).last := by
      let prop (v : Cell q) := v.2.1 ∈ (q v.1).last
      exact (show prop (b.place x) from same.symm ▸ (show prop ⟨j,i,s⟩ from inside))
    have off : (b.hit x).enabled ≠ true := fun e => (b.hit x).inside e terminal
    simp [amount,off]
  exact mem_filter.mpr ⟨mem_univ _,by simp [Order.low,z]⟩

def capacity (j : I) := (Order.dark (b.weight j)).card
def fits := ∀ j, Order.H (q j) ≤ b.capacity j

theorem room (j : I) : (q j).last.card ≤ b.capacity j := card_le_card (b.original_holes j)

theorem base_ok (h : ∀ j, (q j).possible) : b.fits := by
  intro j
  have e := h j
  rw [Reading.possible,first_reading_iff] at e
  have k := b.room j
  unfold Order.H
  omega

variable [Fintype I] (g : Gate)

theorem zero (normal : b.blank) (p : ∀ j, Order (q j)) :
    b.error g p = 0 ↔ ∀ j, (p j).charge (b.weight j) ≤ 0 := by
  have pos := sq_pos_of_pos g.pos
  have a := lt_of_lt_of_le pos g.ordered
  have nn (j : I) : 0 ≤ (p j).charge (b.weight j) :=
    sum_nonneg fun i _ => (p j).free _ (b.weight_nonneg j) i
  have lo := (b.between p g normal).1
  have hi := (b.between p g normal).2
  constructor
  · intro ok j
    rw [ok] at lo
    have t := single_le_sum (f := fun i => (p i).charge (b.weight i)) (fun i _ => nn i) (mem_univ j)
    exact t.trans (nonpos_of_mul_nonpos_right lo (mul_pos a pos))
  intro fine
  have z : ∑ i, (p i).charge (b.weight i) = 0 :=
    sum_eq_zero (fun i _ => le_antisymm (fine i) (nn i))
  rw [z,mul_zero] at lo hi
  exact le_antisymm hi lo

theorem exact_capacity (normal : b.blank) : b.can g ↔ b.fits := by
  simp only [can,b.zero g normal,fits,capacity,← Order.zero_budget _ (b.weight_nonneg _)]
  constructor
  · rintro ⟨p,h⟩ j
    exact ⟨p j,h j⟩
  intro h
  choose p good using h
  exact ⟨p,good⟩

omit [Fintype I] in
/-- Positions on which the cheaper of the two errors can be made
for zero cost. No global lower bound on positive costs is needed. -/
theorem blind (j : I) (i : Fin (q j).size) :
    i ∈ Order.dark (b.weight j) ↔ ∃ s, ∀ x, b.place x = ⟨j,i,s⟩ →
      (b.hit x).enabled = true → (b.hit x).issued = true → ¬ b.distinct g x := by
  have h (s : Bool) : (∀ x, b.place x = ⟨j,i,s⟩ →
        (b.hit x).enabled = true → (b.hit x).issued = true → ¬ b.distinct g x) ↔
      b.weight j i s = 0 := by
    have t := not_congr (b.detectable g j i s)
    have fix : b.weight j i s ≤ 0 ↔ b.weight j i s = 0 :=
      ⟨fun a => le_antisymm a (b.weight_nonneg j i s),fun a => a.le⟩
    rw [not_lt,fix] at t
    simpa using t.symm
  simp only [h,Order.dark,mem_filter,mem_univ,true_and,Order.low,Bool.exists_bool]
  have a := b.weight_nonneg j i false
  have d := b.weight_nonneg j i true
  rcases le_total (b.weight j i false) (b.weight j i true) with k|k
  · rw [min_eq_left k]
    exact ⟨Or.inl,fun e => e.elim id (fun t => le_antisymm (k.trans_eq t) a)⟩
  rw [min_eq_right k]
  exact ⟨Or.inr,fun e => e.elim (fun t => le_antisymm (k.trans_eq t) d) id⟩

end
end D0.Independent.Echo.Single.Trial
