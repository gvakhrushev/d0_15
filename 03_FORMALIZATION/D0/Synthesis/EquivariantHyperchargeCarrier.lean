import D0.Synthesis.EquivariantSeamNoGo
import Mathlib.Tactic

/-!
# Reading charges directly on vertices or edges

A scalar invariant under within-zone permutations has at most three
values on vertices or symmetric edges and six on directed edges.
The five charges are pairwise distinct even up to sign. A readout
that reverses sign on reversing the edge therefore fails too.
See `D0.Matter.no_odd_charge_readout` for signed conserved currents.
-/

namespace D0.Synthesis.EquivariantHyperchargeCarrier

open D0.Synthesis.EquivariantSeamNoGo
open D0.Spectral.DarkArchiveStructure

/-- Equivariance for vertex functions: invariance under every same-zone transposition. -/
def EquivariantVec (v : Fin 33 → ℚ) : Prop :=
  ∀ a b : Fin 33, zone a = zone b → ∀ u, v (Equiv.swap a b u) = v u

/-- An equivariant vertex function is constant on zones — delegation to the owned
`swap_fixed_zoneConstant` (`EquivariantSeamNoGo`), whose `hfix` hypothesis IS `EquivariantVec`. -/
theorem equivariant_zone_constant (v : Fin 33 → ℚ) (hv : EquivariantVec v) :
    ∀ u w : Fin 33, zone u = zone w → v u = v w :=
  fun u w huw => swap_fixed_zoneConstant v hv u w huw

/-- Zone labels of the three representatives. -/
theorem zone_reps :
    zone (0 : Fin 33) = 0 ∧ zone (9 : Fin 33) = 1 ∧ zone (20 : Fin 33) = 2 := by
  decide

/-- The image of an equivariant vertex function lies in the three representative values. -/
theorem vec_image_subset (v : Fin 33 → ℚ) (hv : EquivariantVec v) :
    Finset.univ.image v ⊆ ({v 0, v 9, v 20} : Finset ℚ) := by
  intro y hy
  obtain ⟨u, _, rfl⟩ := Finset.mem_image.mp hy
  have h3 : ∀ z : Fin 3, z = 0 ∨ z = 1 ∨ z = 2 := by decide
  have hz := equivariant_zone_constant v hv
  simp only [Finset.mem_insert, Finset.mem_singleton]
  rcases h3 (zone u) with h | h | h
  · exact Or.inl (hz u 0 (h.trans zone_reps.1.symm))
  · exact Or.inr (Or.inl (hz u 9 (h.trans zone_reps.2.1.symm)))
  · exact Or.inr (Or.inr (hz u 20 (h.trans zone_reps.2.2.symm)))

/-- An equivariant (matrix) edge function is constant on ordered cross-zone pair classes. -/
theorem equivariant_cross_constant (F : Fin 33 → Fin 33 → ℚ) (hF : Equivariant F) :
    ∀ i j i' j' : Fin 33, zone i = zone i' → zone j = zone j' → zone i ≠ zone j →
      F i j = F i' j' := by
  intro i j i' j' hii hjj hne
  have hji : j ≠ i := fun h => hne (congrArg zone h.symm)
  have hji' : j ≠ i' := fun h => hne (hii.trans (congrArg zone h).symm)
  have hi'j : i' ≠ j := fun h => hne (hii.trans (congrArg zone h))
  have hi'j' : i' ≠ j' := fun h => hne (hii.trans ((congrArg zone h).trans hjj.symm))
  have step1 : F i' j = F i j := by
    have h := hF i i' hii i j
    rw [Equiv.swap_apply_left, Equiv.swap_apply_of_ne_of_ne hji hji'] at h
    exact h
  have step2 : F i' j' = F i' j := by
    have h := hF j j' hjj i' j
    rw [Equiv.swap_apply_left, Equiv.swap_apply_of_ne_of_ne hi'j hi'j'] at h
    exact h
  rw [step2, step1]

/-- The cross-zone (edge) index set. -/
def crossPairs : Finset (Fin 33 × Fin 33) :=
  Finset.univ.filter (fun p => zone p.1 ≠ zone p.2)

/-- The image of an equivariant directed edge function over edges lies in six class values. -/
theorem oriented_image_subset (F : Fin 33 → Fin 33 → ℚ) (hF : Equivariant F) :
    crossPairs.image (fun p => F p.1 p.2)
      ⊆ ({F 0 9, F 0 20, F 9 0, F 9 20, F 20 0, F 20 9} : Finset ℚ) := by
  intro y hy
  obtain ⟨p, hp, rfl⟩ := Finset.mem_image.mp hy
  have hne : zone p.1 ≠ zone p.2 := (Finset.mem_filter.mp hp).2
  have h3 : ∀ z : Fin 3, z = 0 ∨ z = 1 ∨ z = 2 := by decide
  have hcc := equivariant_cross_constant F hF
  simp only [Finset.mem_insert, Finset.mem_singleton]
  rcases h3 (zone p.1) with h1 | h1 | h1 <;> rcases h3 (zone p.2) with h2 | h2 | h2
  · exact absurd (h1.trans h2.symm) hne
  · exact Or.inl (hcc p.1 p.2 0 9 (h1.trans zone_reps.1.symm) (h2.trans zone_reps.2.1.symm) hne)
  · exact Or.inr (Or.inl (hcc p.1 p.2 0 20 (h1.trans zone_reps.1.symm)
      (h2.trans zone_reps.2.2.symm) hne))
  · exact Or.inr (Or.inr (Or.inl (hcc p.1 p.2 9 0 (h1.trans zone_reps.2.1.symm)
      (h2.trans zone_reps.1.symm) hne)))
  · exact absurd (h1.trans h2.symm) hne
  · exact Or.inr (Or.inr (Or.inr (Or.inl (hcc p.1 p.2 9 20 (h1.trans zone_reps.2.1.symm)
      (h2.trans zone_reps.2.2.symm) hne))))
  · exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (hcc p.1 p.2 20 0
      (h1.trans zone_reps.2.2.symm) (h2.trans zone_reps.1.symm) hne)))))
  · exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (hcc p.1 p.2 20 9
      (h1.trans zone_reps.2.2.symm) (h2.trans zone_reps.2.1.symm) hne)))))
  · exact absurd (h1.trans h2.symm) hne

/-- **The directed-carrier bound**: at most six values — the counting gate that the 5-value row
passes (`5 ≤ 6`). -/
theorem oriented_edge_image_card_le_six (F : Fin 33 → Fin 33 → ℚ) (hF : Equivariant F) :
    (crossPairs.image (fun p => F p.1 p.2)).card ≤ 6 := by
  refine le_trans (Finset.card_le_card (oriented_image_subset F hF)) ?_
  have c1 : ({F 20 9} : Finset ℚ).card = 1 := Finset.card_singleton _
  have c2 := Finset.card_insert_le (F 20 0) ({F 20 9} : Finset ℚ)
  have c3 := Finset.card_insert_le (F 9 20) ({F 20 0, F 20 9} : Finset ℚ)
  have c4 := Finset.card_insert_le (F 9 0) ({F 9 20, F 20 0, F 20 9} : Finset ℚ)
  have c5 := Finset.card_insert_le (F 0 20) ({F 9 0, F 9 20, F 20 0, F 20 9} : Finset ℚ)
  have c6 := Finset.card_insert_le (F 0 9)
    ({F 0 20, F 9 0, F 9 20, F 20 0, F 20 9} : Finset ℚ)
  omega

/-- A symmetric equivariant edge weight collapses to three values. -/
theorem symmetric_image_subset (F : Fin 33 → Fin 33 → ℚ) (hF : Equivariant F)
    (hsym : ∀ i j, F i j = F j i) :
    crossPairs.image (fun p => F p.1 p.2) ⊆ ({F 0 9, F 0 20, F 9 20} : Finset ℚ) := by
  intro y hy
  have h6 := oriented_image_subset F hF hy
  simp only [Finset.mem_insert, Finset.mem_singleton] at h6 ⊢
  rcases h6 with h | h | h | h | h | h
  · exact Or.inl h
  · exact Or.inr (Or.inl h)
  · exact Or.inl (h.trans (hsym 9 0))
  · exact Or.inr (Or.inr h)
  · exact Or.inr (Or.inl (h.trans (hsym 20 0)))
  · exact Or.inr (Or.inr (h.trans (hsym 20 9)))

/-- The 6-field (left-Weyl, with `ν_R = 0`) row has six distinct values: under that convention
the directed-carrier gate saturates. -/
theorem hypercharge_row_six :
    ({1/6, -2/3, 1/3, -1/2, 1, 0} : Finset ℚ).card = 6 := by
  decide +kernel

/-- The owned hypercharge row has five distinct values. -/
theorem hypercharge_row_five :
    ({1/6, -2/3, 1/3, -1/2, 1} : Finset ℚ).card = 5 := by
  decide +kernel

/-- **No-go: no equivariant vertex hypercharge.** The 5-value row cannot land in a ≤3-value
image. -/
theorem vertex_carrier_nogo (v : Fin 33 → ℚ) (hv : EquivariantVec v) :
    ¬ (({1/6, -2/3, 1/3, -1/2, 1} : Finset ℚ) ⊆ Finset.univ.image v) := by
  intro hsub
  have h5 := hypercharge_row_five
  have hrow := Finset.card_le_card hsub
  have himg := Finset.card_le_card (vec_image_subset v hv)
  have c1 : ({v 20} : Finset ℚ).card = 1 := Finset.card_singleton _
  have c2 := Finset.card_insert_le (v 9) ({v 20} : Finset ℚ)
  have c3 := Finset.card_insert_le (v 0) ({v 9, v 20} : Finset ℚ)
  omega

/-- **No-go: no equivariant symmetric edge hypercharge.** Undirected weights also cap at 3. -/
theorem unoriented_edge_carrier_nogo (F : Fin 33 → Fin 33 → ℚ) (hF : Equivariant F)
    (hsym : ∀ i j, F i j = F j i) :
    ¬ (({1/6, -2/3, 1/3, -1/2, 1} : Finset ℚ) ⊆ crossPairs.image (fun p => F p.1 p.2)) := by
  intro hsub
  have h5 := hypercharge_row_five
  have hrow := Finset.card_le_card hsub
  have himg := Finset.card_le_card (symmetric_image_subset F hF hsym)
  have c1 : ({F 9 20} : Finset ℚ).card = 1 := Finset.card_singleton _
  have c2 := Finset.card_insert_le (F 0 20) ({F 9 20} : Finset ℚ)
  have c3 := Finset.card_insert_le (F 0 9) ({F 0 20, F 9 20} : Finset ℚ)
  omega

/-- An odd readout of a signed current is also odd under reversal.
Covering the five nonzero charges would therefore need ten values. -/
theorem reversed_edge_nogo (F : Fin 33 → Fin 33 → ℚ) (hF : Equivariant F)
    (hrev : ∀ i j, F j i = - F i j) :
    ¬ (({1/6, -2/3, 1/3, -1/2, 1} : Finset ℚ) ⊆
        crossPairs.image (fun p => F p.1 p.2)) := by
  intro h
  let Y : Finset ℚ := {1/6, -2/3, 1/3, -1/2, 1}
  have card : (Y ∪ Y.image Neg.neg).card = 10 := by decide +kernel
  have hrevY : Y ∪ Y.image Neg.neg ⊆ crossPairs.image (fun p => F p.1 p.2) := by
    refine Finset.union_subset h ?_
    intro z hz
    obtain ⟨y, hy, rfl⟩ := Finset.mem_image.mp hz
    obtain ⟨⟨i,j⟩, hij, rfl⟩ := Finset.mem_image.mp (h hy)
    refine Finset.mem_image.mpr ⟨(j,i), Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩, hrev i j⟩
    exact Ne.symm (Finset.mem_filter.mp hij).2
  have hbound := (Finset.card_le_card hrevY).trans (oriented_edge_image_card_le_six F hF)
  omega

/-- The directed upper bound by itself leaves room for the five values. -/
theorem carrier_selection :
    (∀ v, EquivariantVec v →
      ¬ (({1/6, -2/3, 1/3, -1/2, 1} : Finset ℚ) ⊆ Finset.univ.image v)) ∧
    (∀ F, Equivariant F → (∀ i j, F i j = F j i) →
      ¬ (({1/6, -2/3, 1/3, -1/2, 1} : Finset ℚ) ⊆ crossPairs.image (fun p => F p.1 p.2))) ∧
    (∀ F, Equivariant F → (crossPairs.image (fun p => F p.1 p.2)).card ≤ 6) ∧
    (({1/6, -2/3, 1/3, -1/2, 1} : Finset ℚ).card ≤ 6) :=
  ⟨vertex_carrier_nogo, unoriented_edge_carrier_nogo,
   oriented_edge_image_card_le_six, by rw [hypercharge_row_five]; omega⟩

end D0.Synthesis.EquivariantHyperchargeCarrier
