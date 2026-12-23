import Common

/-! A fresh ordering of each list for repeat presentations. The
apparatus and both of its physical assignments stay fixed. No mixing
between columns, identification of two slots or reuse of one slot. -/
namespace D0.Independent.Volume
open D0GRExecution
noncomputable section
open scoped Classical

variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x} {p : v.Plan}
  (r : View p) {U R : Type} [Fintype R] (e : v.Slot ≃ U × R) (z : Finset R)

def uniform :=
  ∀ π : U → Equiv.Perm R, commonFact r (fun u (j : ↥z) => e.symm (u,π u j.val))

theorem fill (h : z.card ≤ (v.blind p).card) :
    ∃ π : U → Equiv.Perm R, ∀ j : ↥z, ∃ u, e.symm (u,π u j.val) ∈ v.blind p := by
  obtain ⟨a⟩ := Function.Embedding.nonempty_of_card_le (α := ↥z) (β := ↥(v.blind p))
    (by simpa)
  let f := fun j => e (a j).val
  let t := fun u => Finset.univ.filter (fun j : ↥z => (f j).1 = u)
  let A := fun u => (t u).image Subtype.val
  let B := fun u => (t u).image (fun j => (f j).2)
  have same (u) : (A u).card = (B u).card := by
    unfold A B
    rw [Finset.card_image_of_injective _ Subtype.val_injective]
    symm
    apply Finset.card_image_iff.mpr
    intro i hi j hj g
    have pair : f i = f j :=
      Prod.ext ((Finset.mem_filter.mp hi).2.trans (Finset.mem_filter.mp hj).2.symm) g
    exact a.injective (Subtype.ext (e.injective pair))
  choose π eq using fun u => (exact_same_ranks _ _).mpr (same u)
  refine ⟨π,fun j => ⟨(f j).1,?_⟩⟩
  have mem : π (f j).1 j.val ∈ B (f j).1 := by
    rw [← eq]
    exact Finset.mem_image_of_mem _ (Finset.mem_image_of_mem _
      (Finset.mem_filter.mpr ⟨Finset.mem_univ _,rfl⟩))
  obtain ⟨k,hk,g⟩ := Finset.mem_image.mp mem
  have b : ((f j).1,π (f j).1 j.val) = f k :=
    Prod.ext (Finset.mem_filter.mp hk).2.symm g.symm
  rw [b]
  simp [f]

theorem cap : uniform r e z ↔ (v.blind p).card < z.card := by
  constructor
  · intro good
    by_contra! h
    obtain ⟨π,k⟩ := fill e z h
    obtain ⟨j,g⟩ := (common_iff r _).mp (good π)
    obtain ⟨u,h'⟩ := k j
    exact g u h'
  intro h π
  apply (common_iff _ _).mpr
  by_contra! bad
  choose u erased using bad
  let f : ↥z ↪ ↥(v.blind p) := ⟨fun j => ⟨e.symm (u j, π (u j) j.val),erased j⟩,by
    intro i j eq
    have a : (u i, π (u i) i.val) = (u j, π (u j) j.val) :=
      e.symm.injective (congr_arg Subtype.val eq)
    obtain ⟨k,l⟩ := Prod.mk.inj a
    rw [k] at l
    exact Subtype.ext ((π _).injective l)⟩
  have g := Fintype.card_le_of_embedding f
  simp only [Fintype.card_coe] at g
  exact (not_le.mpr h) g

end
end D0.Independent.Volume
