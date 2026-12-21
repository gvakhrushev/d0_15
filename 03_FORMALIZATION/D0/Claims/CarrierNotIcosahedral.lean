import Mathlib.GroupTheory.SpecificGroups.Alternating
import Mathlib.Tactic

/-!
# D0-CARRIER-NOT-ICOSAHEDRAL-001 — action on the three zone labels

Every graph automorphism permutes the nonadjacency classes (including the diagonal).
Their sizes fix each label here. Even without size constraints one cannot represent
the 60 rotations faithfully by permuting three labels. This statement concerns the
quotient. Permuting five vertices inside one zone realizes A₅ on vertices and acts
trivially on the quotient. See `04_CERTIFICATES/vp_carrier_not_icosahedral.py`.
-/

namespace D0.Claims

def zoneSize : Fin 3 → ℕ
  | 0 => 9
  | 1 => 11
  | 2 => 13

theorem zone_sizes_injective : Function.Injective zoneSize := by decide

theorem induced_zone_symmetry_trivial :
    (Finset.univ.filter
      (fun σ : Equiv.Perm (Fin 3) => ∀ i, zoneSize (σ i) = zoneSize i)).card = 1 := by
  have h : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 3) =>
      ∀ i, zoneSize (σ i) = zoneSize i)) = {Equiv.refl _} := by
    ext σ
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_singleton]
    constructor
    · intro hs
      exact Equiv.ext fun i => zone_sizes_injective (hs i)
    · rintro rfl i
      rfl
  rw [h, Finset.card_singleton]

theorem a5_order : Nat.factorial 5 / 2 = 60 := by decide

theorem equal_zones_would_admit_S3 :
    (Finset.univ.filter
      (fun σ : Equiv.Perm (Fin 3) => ∀ i, (fun _ : Fin 3 => (7 : ℕ)) (σ i)
        = (fun _ : Fin 3 => (7 : ℕ)) i)).card = 6 := by
  simp [Fintype.card_perm, Nat.factorial]

/-- The bound applies even to three equally sized zones. -/
theorem no_faithful_zone_action (f : alternatingGroup (Fin 5) → Equiv.Perm (Fin 3)) :
    ¬ Function.Injective f := by
  intro hf
  have h := Fintype.card_le_of_injective f hf
  rw [card_alternatingGroup, Fintype.card_perm, Fintype.card_fin, Fintype.card_fin,
    a5_order] at h
  exact (by decide : ¬ 60 ≤ Nat.factorial 3) h

/-- The original numerical comparison, restricted to the quotient by zones. -/
theorem carrier_not_icosahedral :
    (Finset.univ.filter
      (fun σ : Equiv.Perm (Fin 3) => ∀ i, zoneSize (σ i) = zoneSize i)).card = 1
    ∧ Nat.factorial 5 / 2 = 60
    ∧ 1 < Nat.factorial 5 / 2 :=
  ⟨induced_zone_symmetry_trivial, a5_order, by decide⟩

end D0.Claims
