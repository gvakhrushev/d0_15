import Mathlib.GroupTheory.Perm.Basic
import Mathlib.Logic.Equiv.Fintype
import Mathlib.Tactic

/-!
# D0-CANONICAL-WITHIN-ZONE-SELECTOR-M1-NOGO-001

A full labelling cannot stay fixed under all relabellings in a nontrivial part.
The proof cancels the bijection and uses one transposition. A history that fixes
an address changes the allowed permutation group.
-/

namespace D0.Foundation.CanonicalSelectorNoGo

open Equiv

/-- Bijections b fixed by postcomposition with every inverse permutation. -/
def equivariantSections (n : ℕ) : Finset (Equiv.Perm (Fin n)) :=
  Finset.univ.filter (fun b => ∀ g : Equiv.Perm (Fin n), b.trans g⁻¹ = b)

theorem fixed_forces_all_identity {n : ℕ} {b : Equiv.Perm (Fin n)}
    (hb : ∀ g : Equiv.Perm (Fin n), b.trans g⁻¹ = b) :
    ∀ g : Equiv.Perm (Fin n), g = 1 := by
  intro g
  have h : g⁻¹ * b = 1 * b := by
    rw [one_mul, Equiv.Perm.mul_def]
    exact hb g
  exact inv_eq_one.mp (mul_right_cancel h)

/-- Two distinct points give a permutation that is not the identity. -/
theorem no_fixed_labeling {n : ℕ} (hn : 2 ≤ n) (b : Equiv.Perm (Fin n)) :
    ¬ (∀ g : Equiv.Perm (Fin n), b.trans g⁻¹ = b) := by
  intro hb
  obtain ⟨x, y, hxy⟩ : ∃ x y : Fin n, x ≠ y :=
    ⟨⟨0, by omega⟩, ⟨1, by omega⟩, by
      intro h
      have h' : (0 : ℕ) = 1 := congrArg Fin.val h
      omega⟩
  have hswap : Equiv.swap x y = 1 := fixed_forces_all_identity hb (Equiv.swap x y)
  have happ : Equiv.swap x y x = y := Equiv.swap_apply_left x y
  rw [hswap, Equiv.Perm.one_apply] at happ
  exact hxy happ

theorem no_equivariant_section {n : ℕ} (hn : 2 ≤ n) : (equivariantSections n).card = 0 := by
  rw [Finset.card_eq_zero]
  unfold equivariantSections
  rw [Finset.filter_eq_empty_iff]
  exact fun b _ => no_fixed_labeling hn b

theorem scene_zones_no_section :
    (∀ b : Equiv.Perm (Fin 9),  ¬ (∀ g, b.trans g⁻¹ = b)) ∧
    (∀ b : Equiv.Perm (Fin 11), ¬ (∀ g, b.trans g⁻¹ = b)) ∧
    (∀ b : Equiv.Perm (Fin 13), ¬ (∀ g, b.trans g⁻¹ = b)) :=
  ⟨no_fixed_labeling (by omega), no_fixed_labeling (by omega), no_fixed_labeling (by omega)⟩

theorem control_n1_has_section : (equivariantSections 1).card = 1 := by
  have unique : equivariantSections 1 = {1} := by
    ext b
    simp only [equivariantSections, Finset.mem_filter, Finset.mem_univ, true_and,
      Finset.mem_singleton]
    exact iff_of_true (fun _ => Subsingleton.elim _ _) (Subsingleton.elim _ _)
  rw [unique, Finset.card_singleton]

theorem no_section_n2 : (equivariantSections 2).card = 0 := no_equivariant_section (by decide)
theorem no_section_n3 : (equivariantSections 3).card = 0 := no_equivariant_section (by decide)
theorem no_section_n4 : (equivariantSections 4).card = 0 := no_equivariant_section (by decide)

/-- Apply the general obstruction to the three scene parts and compare a singleton. -/
theorem canonical_within_zone_selector_nogo :
    (equivariantSections 9).card = 0 ∧
    (equivariantSections 11).card = 0 ∧
    (equivariantSections 13).card = 0 ∧
    ((equivariantSections 9).card * (equivariantSections 11).card
      * (equivariantSections 13).card = 0) ∧
    (equivariantSections 1).card = 1 := by
  have h9  : (equivariantSections 9).card  = 0 := no_equivariant_section (by omega)
  have h11 : (equivariantSections 11).card = 0 := no_equivariant_section (by omega)
  have h13 : (equivariantSections 13).card = 0 := no_equivariant_section (by omega)
  exact ⟨h9, h11, h13, by rw [h9, h11, h13], control_n1_has_section⟩

end D0.Foundation.CanonicalSelectorNoGo
