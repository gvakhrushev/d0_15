import Mathlib

/-!
A contractive left inverse of an isometric embedding is unique.
The missing squared norm equals the squared reconstruction error, also
after summing over independent coordinates. No completeness is needed.
-/

namespace D0MemoryDescent

open scoped RealInnerProductSpace

variable {V H : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    [NormedAddCommGroup H] [InnerProductSpace ℝ H]
    (E : V →ₗᵢ[ℝ] H)

/-- Comparing distances to all embedded test vectors suffices, even when
the candidate v is not given by a linear map. -/
theorem pairing_of_distances {x : H} {v : V}
    (h : ∀ z : V, ‖v - z‖ ≤ ‖x - E z‖) (y : V) :
    ⟪v, y⟫ = ⟪x, E y⟫ := by
  by_contra hne
  have hd := sub_ne_zero.mpr (Ne.symm hne)
  let t := (‖x‖^2 + 1) / (⟪x, E y⟫ - ⟪v, y⟫)
  have ht : t * (⟪x, E y⟫ - ⟪v, y⟫) = ‖x‖^2 + 1 := div_mul_cancel₀ _ hd
  have htest := pow_le_pow_left₀ (norm_nonneg _) (h (t • y)) 2
  rw [norm_sub_sq_real, norm_sub_sq_real, E.norm_map, map_smul,
    real_inner_smul_right, real_inner_smul_right] at htest
  linarith only [htest, ht, sq_nonneg ‖x‖, sq_nonneg ‖v‖]

variable (L : H →ₗ[ℝ] V) (hL : ∀ x, ‖L x‖ ≤ ‖x‖) (hE : ∀ y, L (E y) = y)

include hL hE

theorem pairing (x : H) (y : V) : ⟪L x, y⟫ = ⟪x, E y⟫ := by
  apply pairing_of_distances E
  intro z
  simpa only [map_sub, hE] using hL (x - E z)

theorem unique_left_inverse (K : H →ₗ[ℝ] V)
    (hK : ∀ x, ‖K x‖ ≤ ‖x‖) (hKE : ∀ y, K (E y) = y) :
    L = K := by
  ext x
  apply ext_inner_right ℝ
  intro y
  rw [pairing E L hL hE, pairing E K hK hKE]

theorem norm_split (x : H) :
    ‖x‖^2 = ‖L x‖^2 + ‖x - E (L x)‖^2 := by
  rw [norm_sub_sq_real, E.norm_map, ← pairing E L hL hE, real_inner_self_eq_norm_sq]
  ring

/-- An actual state can be reconstructed exactly when the compression
preserves its squared norm. -/
theorem recover_iff (x : H) : ‖x‖^2 = ‖L x‖^2 ↔ x = E (L x) := by
  rw [norm_split E L hL hE x, add_eq_left, sq_eq_zero_iff, norm_eq_zero, sub_eq_zero]

theorem sum_split {ι : Type*} (s : Finset ι) (x : ι → H) :
    (∑ i ∈ s, ‖x i‖^2) =
      (∑ i ∈ s, ‖L (x i)‖^2) + ∑ i ∈ s, ‖x i - E (L (x i))‖^2 := by
  rw [← Finset.sum_add_distrib]
  exact Finset.sum_congr rfl fun i _ => norm_split E L hL hE (x i)

theorem sum_recover_iff {ι : Type*} (s : Finset ι) (x : ι → H) :
    (∑ i ∈ s, ‖x i‖^2) = (∑ i ∈ s, ‖L (x i)‖^2) ↔
      ∀ i ∈ s, x i = E (L (x i)) := by
  rw [sum_split E L hL hE s x, add_eq_left,
    Finset.sum_eq_zero_iff_of_nonneg (fun i _ => sq_nonneg _)]
  simp only [sq_eq_zero_iff, norm_eq_zero, sub_eq_zero]

#print axioms unique_left_inverse
#print axioms sum_recover_iff

end D0MemoryDescent
