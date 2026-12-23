import Delayed

/-! One finite table per release. Its rows include every active address,
site, coordinate and both signs. There is no ordering between levels, no
sampling of boxes, and no smoothness in the counting lemma. -/
namespace D0.Independent
open D0.GRFinish
noncomputable section
open scoped Classical

structure Volume (I : Type) [Fintype I] (x : I → ℝ) where
  probe : ∀ i, Probe (x i)
  live : Nonempty I

namespace Volume
variable {I : Type} [Fintype I] {x : I → ℝ} (v : Volume I x)

abbrev Slot := Σ i, Fin (v.probe i).q.size
abbrev Plan := ∀ i, Order (v.probe i).q
def base := ∑ i, (v.probe i).q.last.card
def shifts := ∑ i, Order.H (v.probe i).q
def load := (v.shifts:ℝ)/v.base

theorem occupied : 0 < v.base := by
  letI := v.live
  exact Finset.sum_pos (fun i _ => (v.probe i).last) Finset.univ_nonempty

theorem room : v.base ≤ Fintype.card v.Slot := by
  unfold base Slot
  rw [Fintype.card_sigma]
  exact Finset.sum_le_sum fun _ _ => Finset.card_le_univ _

def blind (p : v.Plan) :=
  Finset.univ.filter (fun r : v.Slot => r.2 ∈ (p r.1).blind)

theorem card (p : v.Plan) : (v.blind p).card = ∑ i, (p i).blind.card := by
  have h : v.blind p = Finset.univ.sigma fun i => (p i).blind := by
    ext; simp [blind]
  rw [h,Finset.card_sigma]

theorem necessary (p : v.Plan) : v.shifts ≤ (v.blind p).card := by
  rw [v.card]
  exact Finset.sum_le_sum fun i _ => (p i).variation

theorem exact (p : v.Plan) (h : ∀ i, (v.probe i).sorted (p i)) :
    (v.blind p).card = v.shifts := by
  rw [v.card,shifts]
  refine Finset.sum_congr rfl fun i _ => ?_
  let a := v.probe i
  let b : Pool (x i) := ⟨a,_,a.last,(Finset.card_le_univ _).trans_eq (Fintype.card_fin _)⟩
  exact (congr_arg Finset.card (b.sorted_blind (p i) (h i))).trans b.tail_card

def Batch := {z : Finset v.Slot // z.card = v.base}

theorem attack (p : v.Plan) :
    ∃ z : v.Batch, min v.base v.shifts ≤ (z.val ∩ v.blind p).card := by
  obtain ⟨s,sub,n⟩ := Finset.exists_subset_card_eq
    ((min_le_right v.base v.shifts).trans (v.necessary p))
  have l : v.base ≤ (Finset.univ : Finset v.Slot).card := by simpa using v.room
  obtain ⟨t,st,_,m⟩ := Finset.exists_subsuperset_card_eq (Finset.subset_univ s)
    (n.trans_le (min_le_left _ _)) l
  exact ⟨⟨t,m⟩,n.symm.trans_le (Finset.card_le_card (Finset.subset_inter st sub))⟩

/-- A response is the difference between the two acceptance
probabilities. Error counts failures, never just successful receipts. -/
def cost (z : v.Batch) (b : v.Slot → ℝ) :=
  (∑ i ∈ z.val, (1-b i)) / v.base

theorem critical (p : v.Plan) (η : ℝ) (pos : 0 ≤ η) :
    ∃ z : v.Batch, ∀ b : v.Slot → ℝ,
      (∀ i ∈ z.val, b i ≤ 1) →
      (∀ i ∈ z.val ∩ v.blind p, b i ≤ 1-η) →
      η * min 1 v.load ≤ v.cost z b := by
  obtain ⟨z,h⟩ := v.attack p
  have c : 0 < (v.base : ℝ) := by exact_mod_cast v.occupied
  have m : min 1 v.load = ((min v.base v.shifts:ℕ) : ℝ)/v.base := by
    rw [load,Nat.cast_min,← min_div_div_right c.le,div_self c.ne']
  refine ⟨z,fun b ok fail => ?_⟩
  rw [m,← mul_div_assoc, cost]
  apply div_le_div_of_nonneg_right _ c.le
  calc
    _ ≤ η * ((z.val ∩ v.blind p).card : ℝ) :=
      mul_le_mul_of_nonneg_left (by exact_mod_cast h) pos
    _ = ∑ _ ∈ z.val ∩ v.blind p, η := by simp [mul_comm]
    _ ≤ ∑ i ∈ z.val ∩ v.blind p, (1-b i) :=
      Finset.sum_le_sum fun i hi => by linarith only [fail i hi]
    _ ≤ _ := Finset.sum_le_sum_of_subset_of_nonneg Finset.inter_subset_left
      (fun i hi _ => sub_nonneg.mpr (ok i hi))

end Volume
end
end D0.Independent
