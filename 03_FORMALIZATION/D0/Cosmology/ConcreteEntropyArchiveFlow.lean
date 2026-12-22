import D0.Cosmology.EntropyArchiveFlow
import Mathlib.Analysis.SpecialFunctions.Log.Basic

/-! Finite positive mass, normalized exponential update. Only score
differences survive normalization. Keeping the partition sum also fixes
the common offset. No linearity or inverse-Laplacian law is assumed. -/

namespace D0.Cosmology

variable {N : Type} [Fintype N]

noncomputable def concreteSoftWeight (η : ℝ) (L_pinv : (N → ℝ) → (N → ℝ))
    (ρ : N → ℝ) (i : N) : ℝ :=
  ρ i * Real.exp (η * L_pinv (centeredDensity ρ) i)

noncomputable def concreteZ (η : ℝ) (L_pinv : (N → ℝ) → (N → ℝ)) (ρ : N → ℝ) : ℝ :=
  ∑ i, concreteSoftWeight η L_pinv ρ i

noncomputable def concreteFlow (η : ℝ) (L_pinv : (N → ℝ) → (N → ℝ))
    (ρ : N → ℝ) (i : N) : ℝ :=
  totalMass ρ * concreteSoftWeight η L_pinv ρ i / concreteZ η L_pinv ρ

variable [Nonempty N]

private lemma mass_pos {ρ : N → ℝ} (h : ∀ i, ρ i > 0) : 0 < totalMass ρ :=
  Finset.sum_pos (fun i _ => h i) Finset.univ_nonempty

lemma concreteZ_pos (η : ℝ) (L_pinv : (N → ℝ) → (N → ℝ)) (ρ : N → ℝ)
    (h_pos : ∀ i, ρ i > 0) : concreteZ η L_pinv ρ > 0 :=
  Finset.sum_pos (fun i _ => mul_pos (h_pos i) (Real.exp_pos _)) Finset.univ_nonempty

theorem softmax_flow_mass_preserving (η : ℝ) (L_pinv : (N → ℝ) → (N → ℝ)) (ρ : N → ℝ)
    (h_pos : ∀ i, ρ i > 0) : totalMass (concreteFlow η L_pinv ρ) = totalMass ρ := by
  unfold totalMass concreteFlow
  rw [← Finset.sum_div, ← Finset.mul_sum]
  exact mul_div_cancel_right₀ _ (concreteZ_pos η L_pinv ρ h_pos).ne'

theorem positivity_if_initial_positive (η : ℝ) (L_pinv : (N → ℝ) → (N → ℝ)) (ρ : N → ℝ)
    (h_pos : ∀ i, ρ i > 0) : ∀ i, concreteFlow η L_pinv ρ i > 0 :=
  fun i => div_pos (mul_pos (mass_pos h_pos) (mul_pos (h_pos i) (Real.exp_pos _)))
    (concreteZ_pos η L_pinv ρ h_pos)

theorem centered_source_zero_mean (ρ : N → ℝ) : totalMass (centeredDensity ρ) = 0 := by
  have hn : 0 < (Fintype.card N : ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  simp [totalMass, centeredDensity, meanDensity, Finset.sum_sub_distrib, mul_div_cancel₀ _ hn.ne']

private lemma flow_log (η : ℝ) (G : (N → ℝ) → (N → ℝ)) (ρ : N → ℝ) (h : ∀ i, ρ i > 0) (i : N) :
    concreteFlow η G ρ i = totalMass ρ * ρ i *
      Real.exp (η * G (centeredDensity ρ) i - Real.log (concreteZ η G ρ)) := by
  rw [Real.exp_sub, Real.exp_log (concreteZ_pos η G ρ h)]
  unfold concreteFlow concreteSoftWeight
  ring

/-- At fixed positive input, the sole ambiguity in the scores is an additive constant. -/
theorem concreteFlow_eq_iff (η θ : ℝ) (G H : (N → ℝ) → (N → ℝ)) (ρ : N → ℝ)
    (h : ∀ i, ρ i > 0) :
    concreteFlow η G ρ = concreteFlow θ H ρ ↔ ∃ c : ℝ, ∀ i,
      η * G (centeredDensity ρ) i = θ * H (centeredDensity ρ) i + c := by
  constructor
  · intro he
    refine ⟨Real.log (concreteZ η G ρ) - Real.log (concreteZ θ H ρ), fun i => ?_⟩
    have hi := congr_fun he i
    rw [flow_log η G ρ h, flow_log θ H ρ h] at hi
    have := Real.exp_injective (mul_left_cancel₀ (mul_pos (mass_pos h) (h i)).ne' hi)
    linarith
  · rintro ⟨c, hc⟩
    have hw (i) : concreteSoftWeight η G ρ i = concreteSoftWeight θ H ρ i * Real.exp c := by
      rw [concreteSoftWeight, concreteSoftWeight, hc, Real.exp_add, mul_assoc]
    have hz : concreteZ η G ρ = concreteZ θ H ρ * Real.exp c := by
      simp only [concreteZ, hw, Finset.sum_mul]
    funext i
    rw [concreteFlow, hz, hw, ← mul_assoc, mul_div_mul_right _ _ (Real.exp_pos c).ne']
    rfl

/-- Observing the total unnormalized weight removes exactly that ambiguity. -/
theorem concreteFlow_with_Z_iff (η θ : ℝ) (G H : (N → ℝ) → (N → ℝ)) (ρ : N → ℝ)
    (h : ∀ i, ρ i > 0) :
    concreteFlow η G ρ = concreteFlow θ H ρ ∧ concreteZ η G ρ = concreteZ θ H ρ ↔
      ∀ i, η * G (centeredDensity ρ) i = θ * H (centeredDensity ρ) i := by
  constructor
  · rintro ⟨he, hz⟩ i
    have hi := congr_fun he i
    rw [concreteFlow, concreteFlow, hz] at hi
    have hw := mul_left_cancel₀ (mass_pos h).ne'
      ((div_left_inj' (concreteZ_pos θ H ρ h).ne').mp hi)
    exact Real.exp_injective (mul_left_cancel₀ (h i).ne' hw)
  · intro he
    refine ⟨(concreteFlow_eq_iff η θ G H ρ h).mpr ⟨0, fun i => by rw [he, add_zero]⟩, ?_⟩
    simp only [concreteZ, concreteSoftWeight, he]

theorem homogeneous_state_maps_to_itself (η : ℝ) (L_pinv : (N → ℝ) → (N → ℝ))
    (h_lin : L_pinv 0 = 0) (ρ : N → ℝ) (h_hom : isHomogeneous ρ) (h_pos : ∀ i, ρ i > 0) :
    concreteFlow η L_pinv ρ = ρ := by
  obtain ⟨c, hc⟩ := h_hom
  have hn : 0 < (Fintype.card N : ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  have hz : centeredDensity ρ = 0 := by
    funext i
    simp [centeredDensity, meanDensity, hc, mul_div_cancel_left₀ _ hn.ne']
  have hw (i) : concreteSoftWeight η L_pinv ρ i = ρ i := by
    simp [concreteSoftWeight, hz, h_lin]
  have he : concreteZ η L_pinv ρ = totalMass ρ := by simp only [concreteZ, hw, totalMass]
  funext i
  rw [concreteFlow, he, hw, mul_div_cancel_left₀ _ (mass_pos h_pos).ne']

end D0.Cosmology
