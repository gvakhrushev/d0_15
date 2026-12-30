import Sharp
import Repack

/-!
The matching countermodel. Under a fixed address, discard 88 of
the 121 heavy cells. Every late profile can fit under the old cutoff.
-/
noncomputable section
namespace D0.Addressed
open D0.Fourteen D0.OneReader D0.JointTest
open scoped Classical

theorem sufficient_slots {Q : Type} (t : Ticket Q) {b : ℕ}
    (h : t.work ≤ b) {g : Q → Prop} (found : g ∈ t.outputs) : Fits g t b := by
  induction t generalizing b with
  | stop k =>
    have eq : g = k := by simpa only [Ticket.outputs,List.mem_singleton] using found
    subst g
    exact fun _ => Iff.rfl
  | fork t u l r =>
    rw [Ticket.work,max_le_iff] at h
    rw [Ticket.outputs,List.mem_append] at found
    rcases found with x|y
    · exact .inl ⟨by omega,l (by omega) x⟩
    · exact .inr ⟨by omega,r (by omega) y⟩

theorem reader_exists {A Q : Type} [Fintype A] {b : ℕ}
    (enough : Fintype.card A ≤ Nat.fib (b+1)) (ask : A → Q → Prop) :
    ∃ t : Ticket Q, t.work ≤ b ∧ ∀ x, Fits (ask x) t b := by
  let e := Fintype.equivFin A
  let f := fun i => if hi : i < Fintype.card A then ask (e.symm ⟨i,hi⟩) else fun _ => False
  obtain ⟨t,price,all⟩ := D0.ScenePrice.full_tree b f
  refine ⟨t,price,?_⟩
  intro x
  apply sufficient_slots t price
  simpa [f] using all (e x).val (lt_of_lt_of_le (Fin.isLt _) enough)

theorem lost_cells (U : Finset Nbr) (h : Finset Cell)
    (sub : h ⊆ U ×ˢ U) (num : h.card = 88) (high : ∀ v ∈ U, load v = heavy) :
    ∑ i ∈ h, choices i = 88*maxCell := by
  have eq : ∑ i ∈ h, choices i = ∑ _ ∈ h, maxCell := by
      refine Finset.sum_congr rfl ?_
      intro e he
      have mem := Finset.mem_product.mp (sub he)
      rw [choices,high _ mem.1,high _ mem.2,maxCell,pow_two]
  rw [eq,Finset.sum_const,smul_eq_mul,num]

theorem small_layer : ∃ G : Finset Cell, G.card = 488 ∧
    Fintype.card (Orders G) ≤ Nat.fib 181 := by
  let U : Finset Nbr := (Finset.univ : Finset (Fin 11)).image Sum.inl
  have card : U.card = 11 := by
    unfold U
    rw [Finset.card_image_of_injective _ Sum.inl_injective]
    simp
  obtain ⟨h,sub,num⟩ := Finset.exists_subset_card_eq
    (show 88 ≤ (U ×ˢ U).card by rw [Finset.card_product,card]; decide)
  have high : ∀ v ∈ U, load v = heavy := by
    intro v hv
    obtain ⟨i,_,rfl⟩ := Finset.mem_image.mp hv
    rfl
  have all := lost_cells U h sub num high
  refine ⟨hᶜ,?_,?_⟩
  · rw [Finset.card_compl,num]
    simp [Cell,Nbr]
  · rw [orders_card]
    have few : (∑ e ∈ live hᶜ, choices e) ≤ ∑ e ∈ hᶜ, choices e := by
      exact Finset.sum_le_sum_of_subset (Finset.sdiff_subset)
    have add := Finset.sum_add_sum_compl h choices
    rw [all,total,allOrders,sizes.2.2.2.1,constants.2.2] at add
    apply few.trans
    norm_num at add ⊢
    omega

/-- In the catalogue with one fewer label no counting proof can force
a 181-tick transcript, even with arbitrary distinguishable profiles. -/
theorem counter (Q : Type) :
    ∃ table : Fin 89 → Finset Cell, (∑ i, (table i).card) = 43432 ∧
    ∀ ask : ∀ i, Orders (table i) → Q → Prop,
      ∃ reader : Fin 89 → Ticket Q, ∀ i e, ¬ Hard (reader i) (ask i e) 181 := by
  obtain ⟨G,num,low⟩ := small_layer
  refine ⟨fun _ => G,by simp [num],?_⟩
  intro ask
  have each : ∀ i, ∃ t : Ticket Q, t.work ≤ 180 ∧ ∀ x, Fits (ask i x) t 180 :=
    fun i => reader_exists (b := 180) low (ask i)
  choose t _price ok using each
  exact ⟨t,fun i x hard => absurd (hard 180 (ok i x)) (by decide)⟩

#print axioms reader_exists
#print axioms small_layer
#print axioms counter
end D0.Addressed
