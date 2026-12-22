import D0.Probability.ArchiveFloorWaterFilling

/-! The projection uses the input density. The shift may be nonunique at
saturation, but every root gives the same nearest vector. -/

namespace D0.Cosmology

open D0.Probability

variable {N : Type} [Fintype N] [Nonempty N]

theorem projection_exists_of_feasible (ρ_floor totalMass : ℝ)
    (h_feas : totalMass ≥ (Fintype.card N : ℝ) * ρ_floor) :
    ∃ x : N → ℝ, (∑ i, x i = totalMass) ∧ (∀ i, x i ≥ ρ_floor) := by
  obtain ⟨x, hb, hm⟩ := feasibility totalMass ρ_floor h_feas
  exact ⟨x, hm, hb⟩

/-- The constant fallback below the feasible threshold only preserves mass. -/
noncomputable def floorMassProjection (ρ : N → ℝ) (ρ_floor totalMass : ℝ) : N → ℝ :=
  if h : (Fintype.card N : ℝ) * ρ_floor ≤ totalMass then
    waterFill ρ ((waterFill_exists_iff ρ totalMass ρ_floor).mpr h).choose ρ_floor
  else
    fun _ => totalMass / (Fintype.card N : ℝ)

private theorem projection_repr (ρ : N → ℝ) (b M : ℝ) (h : (Fintype.card N : ℝ) * b ≤ M) :
    ∃ ν, IsWaterFillingRoot ρ M b ν ∧ floorMassProjection ρ b M = waterFill ρ ν b := by
  let hex := (waterFill_exists_iff ρ M b).mpr h
  exact ⟨hex.choose, hex.choose_spec, dif_pos h⟩

theorem projection_preserves_mass (ρ : N → ℝ) (ρ_floor totalMass : ℝ)
    (h_feas : totalMass ≥ (Fintype.card N : ℝ) * ρ_floor) :
    (∑ i, floorMassProjection ρ ρ_floor totalMass i) = totalMass := by
  obtain ⟨ν, hm, eq⟩ := projection_repr ρ ρ_floor totalMass h_feas
  rw [eq]
  exact hm

theorem projection_preserves_floor (ρ : N → ℝ) (ρ_floor totalMass : ℝ)
    (h_feas : totalMass ≥ (Fintype.card N : ℝ) * ρ_floor) (i : N) :
    floorMassProjection ρ ρ_floor totalMass i ≥ ρ_floor := by
  obtain ⟨ν, _, eq⟩ := projection_repr ρ ρ_floor totalMass h_feas
  rw [eq]
  exact waterFill_preserves_floor _ _ _ _

theorem projection_strict_minimum (ρ : N → ℝ) (b M : ℝ) (y : N → ℝ)
    (hy : ∀ i, b ≤ y i) (hm : ∑ i, y i = M) (hne : y ≠ floorMassProjection ρ b M) :
    ∑ i, (floorMassProjection ρ b M i - ρ i)^2 < ∑ i, (y i - ρ i)^2 := by
  have h : (Fintype.card N : ℝ) * b ≤ M := by
    rw [← hm]
    simpa using Finset.sum_le_sum (s := Finset.univ) fun i _ => hy i
  obtain ⟨ν, hν, eq⟩ := projection_repr ρ b M h
  rw [eq] at hne ⊢
  exact waterFill_projection hν y hy hm hne

theorem projection_fixes_feasible (ρ : N → ℝ) (b M : ℝ) (hb : ∀ i, b ≤ ρ i)
    (hm : ∑ i, ρ i = M) : floorMassProjection ρ b M = ρ := by
  by_contra ne
  have h := projection_strict_minimum ρ b M ρ hb hm (Ne.symm ne)
  simp at h
  exact h.not_ge (Finset.sum_nonneg fun _ _ => sq_nonneg _)

end D0.Cosmology
