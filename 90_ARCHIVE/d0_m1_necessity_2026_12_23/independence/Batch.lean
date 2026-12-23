import Volume

/-! A decision on any one old-sized batch from the fixed table.
This quantitative robustness check allows rejected answers, as zero
contrast. A version or a sign is never inferred from a lucky trial. -/
namespace D0.Independent.Volume
open Recheck
noncomputable section
open scoped Classical

variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x} (p : v.Plan)

def polarity (i : v.Slot) := (p i.1).signal i.2 false

theorem always (a : ∀ i, (v.probe i).sorted (p i)) (z : v.Batch) :
    v.cost z (polarity p) ≤ min 1 v.load := by
  have eq (i : v.Slot) : 1-polarity p i = if i ∈ v.blind p then (1:ℝ) else 0 := by
    simp only [polarity,blind,Finset.mem_filter,Finset.mem_univ,true_and,Order.blind_iff,
      Order.signal,(a i.1 i.2 false).1]
    cases (p i.1).send i.2 true false <;> norm_num [Order.spin]
  have same : z.val.filter (fun i => i ∈ v.blind p) = z.val ∩ v.blind p := by ext; simp
  have le := (Finset.card_le_card (Finset.inter_subset_left
    (s₁ := z.val) (s₂ := v.blind p))).trans_eq z.property
  have le' := (Finset.card_le_card (Finset.inter_subset_right
    (s₁ := z.val) (s₂ := v.blind p))).trans_eq (v.exact p a)
  have g : 0 < (v.base : ℝ) := by exact_mod_cast v.occupied
  unfold cost
  simp only [eq,← Finset.sum_filter,same,Finset.sum_const,nsmul_eq_mul,mul_one]
  exact le_min ((div_le_iff₀ g).mpr (by rw [one_mul];exact_mod_cast le))
    (div_le_div_of_nonneg_right (by exact_mod_cast le') g.le)

theorem adverse {η : ℝ} (pos : 0 ≤ η) :
    ∃ z : v.Batch, ∀ (M : Type) (d : ∀ i, Channel (p i) η M)
        (w : v.Slot → M) (f : v.Slot → M → ℝ), (∀ i y, |f i y| ≤ 1) →
      η * min 1 v.load ≤ v.cost z (fun i => (d i.1).split (f i) (w i) i.2) := by
  obtain ⟨z,k⟩ := v.critical p η pos
  refine ⟨z,fun M d w f bound => k _ ?_ ?_⟩
  · intro i _
    have b := (le_abs_self _).trans ((d i.1).one (bound i) (w i) i.2)
    exact b.trans (sub_le_self _ (by split <;> simp [pos]))
  · intro i hi
    have bad := (Finset.mem_filter.mp (Finset.mem_inter.mp hi).2).2
    simpa only [if_pos bad,mul_one] using
      (le_abs_self _).trans ((d i.1).one (bound i) (w i) i.2)

theorem sharp (v : Volume I x) :
    (∀ u : v.Plan, ∃ z : v.Batch, min 1 v.load ≤ v.cost z (polarity u)) ∧
    (∃ u : v.Plan, ∀ z : v.Batch, v.cost z (polarity u) ≤ min 1 v.load) := by
  constructor
  · intro u
    obtain ⟨z,h⟩ := v.critical u 1 zero_le_one
    rw [one_mul] at h
    refine ⟨z,h _ (fun i _ => ?_) (fun i hi => ?_)⟩
    · unfold polarity Order.signal
      cases (u i.1).send i.2 false false <;> cases (u i.1).send i.2 true false <;>
        norm_num [Order.spin]
    · have bad := ((u i.1).blind_iff _).mp
        (Finset.mem_filter.mp (Finset.mem_inter.mp hi).2).2
      unfold polarity Order.signal
      revert bad
      cases (u i.1).send i.2 false false <;> cases (u i.1).send i.2 true false <;>
        norm_num [Order.spin]
  choose u good using fun i => (v.probe i).load
  exact ⟨u,always u good⟩

end
end D0.Independent.Volume
