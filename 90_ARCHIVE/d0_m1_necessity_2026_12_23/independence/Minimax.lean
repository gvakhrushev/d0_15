import Packets

/-! Exact minimax contraction for a uniform group of old questions.
No adaptation by the two assignments after the group has been tested. -/
namespace D0.Independent
open D0.GRFinish D0GRExecution
noncomputable section

namespace Order
variable {q : Reading} (p : Order q)

theorem attack (b : ℕ) (le : b ≤ q.size) :
    ∃ z : Finset (Fin q.size), z.card = b ∧ min b (H q) ≤ (z ∩ p.blind).card := by
  obtain ⟨s,sub,n⟩ := Finset.exists_subset_card_eq
    ((min_le_right b (H q)).trans p.variation)
  have big : b ≤ (Finset.univ : Finset (Fin q.size)).card := by simpa using le
  obtain ⟨t,st,_,m⟩ := Finset.exists_subsuperset_card_eq (Finset.subset_univ s)
    (n.trans_le (min_le_left _ _)) big
  exact ⟨t,m,n.symm.trans_le (Finset.card_le_card (Finset.subset_inter st sub))⟩

end Order

/-- A sample of distinct names from the unchanged table. Its cardinal
need not equal the number of terminal places. No apparatus scale, gate,
physical price or allowed old address is changed by sampling. -/
structure Pool (x : ℝ) extends Probe x where
  width : ℕ
  occupied : 0 < width
  capacity : width ≤ q.size

namespace Pool
variable {x : ℝ} (a : Pool x)

abbrev Group := { z : Finset (Fin a.q.size) // z.card = a.width }

def cutoff := a.τ * a.width / a.q.last.card

theorem positive : 0 < a.cutoff := by
  unfold cutoff
  have h := a.occupied
  have h' := a.last
  have t := a.pos
  positivity

def floorLoss := min 1 (|x|/a.cutoff)

theorem bounds : 0 ≤ a.floorLoss ∧ a.floorLoss ≤ 1 :=
  ⟨le_min zero_le_one (div_nonneg (abs_nonneg _) a.positive.le), min_le_left _ _⟩

theorem card_loss :
    a.floorLoss =
      (↑(min a.width (Order.H a.q)) : ℝ) / a.width := by
  have pos : 0 < (a.width : ℝ) := by exact_mod_cast a.occupied
  have eq : |x|/a.cutoff = (Order.H a.q : ℝ)/a.width := by
    have g : 0 < (a.q.last.card : ℝ) := by exact_mod_cast a.last
    rw [div_eq_div_iff a.positive.ne' pos.ne',cutoff,← mul_div_assoc,eq_div_iff g.ne']
    linear_combination (a.width : ℝ) * a.count
  rw [floorLoss,eq,Nat.cast_min,← min_div_div_right pos.le,div_self pos.ne']

theorem worst (p : Order a.q) :
    ∃ z : a.Group, a.floorLoss ≤ p.loss z.val ∧ |p.gain z.val| ≤ 1-a.floorLoss := by
  obtain ⟨z,h,e⟩ := p.attack _ a.capacity
  have bound : a.floorLoss ≤ p.loss z := by
    rw [a.card_loss, Order.loss,h]
    exact div_le_div_of_nonneg_right (by exact_mod_cast e) (by positivity)
  exact ⟨⟨z,h⟩,bound,(p.contract z (a.occupied.trans_eq h.symm)).trans
    (sub_le_sub_left bound _)⟩

theorem sorted_blind (p : Order a.q) (ok : a.sorted p) : p.blind = a.tailRanks := by
  ext i
  rw [Order.blind_iff,(ok i false).1,(ok i false).2]
  by_cases h : a.q.size ≤ i.val + Order.H a.q <;> simp [Probe.sent,Probe.tailRanks,h]

theorem sorted_optimal (p : Order a.q) (ok : a.sorted p) (z : a.Group) :
    p.loss z.val ≤ a.floorLoss ∧ p.gain z.val = 1 - p.loss z.val := by
  have h := z.property
  constructor
  · rw [a.card_loss, Order.loss,h]
    refine div_le_div_of_nonneg_right ?_ (by positivity)
    have b : (z.val ∩ p.blind).card ≤ min a.width (Order.H a.q) := by
      rw [a.sorted_blind p ok]
      exact le_min ((Finset.card_le_card Finset.inter_subset_left).trans_eq h)
        ((Finset.card_le_card Finset.inter_subset_right).trans_eq a.tail_card)
    exact_mod_cast b
  · have nn (i) : 0 ≤ p.signal i false := by
      rw [Order.signal,(ok i false).1]
      cases p.send i true false <;> norm_num [Order.spin]
    rw [← p.available z.val (a.occupied.trans_eq h.symm)]
    simp only [abs_of_nonneg (nn _), Order.gain]

theorem value :
    (∀ p : Order a.q, ∃ z : a.Group, |p.gain z.val| ≤ 1 - a.floorLoss) ∧
    (∃ p : Order a.q, ∀ z : a.Group, 1 - a.floorLoss ≤ p.gain z.val) := by
  constructor
  · intro p
    obtain ⟨z,_,g⟩ := a.worst p
    exact ⟨z,g⟩
  · obtain ⟨p,g⟩ := a.load
    refine ⟨p,fun z => ?_⟩
    obtain ⟨b,h⟩ := a.sorted_optimal p g z
    rw [h]
    exact sub_le_sub_left b _

end Pool
end
end D0.Independent
