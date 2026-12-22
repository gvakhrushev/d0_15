import D0.Matter.NeutrinoPhasonWaves

/-!
# Why the HESE event table alone cannot select attenuation

Fix energy and depth proxies for true source bins. The proposed attenuation
acts before a linear detector response. Holding flux and exposure fixed gives
a testable inequality. If baseline intensity is free in each bin, a rescaling
can instead reproduce every undamped detector count with the same response.
The external event and provenance checks live in the HESE replay.
-/

namespace D0.Passport

open D0.Matter
noncomputable section

variable {ι : Type*} [Fintype ι]

/-- One row of a detector response, applied to the incident intensities. -/
def detectorCount (response intensity : ι → ℝ) : ℝ :=
  ∑ i, response i * intensity i

def dampedIntensity (x z intensity : ι → ℝ) (i : ι) : ℝ :=
  intensity i * phasonDamping (x i) (z i)

theorem fixed_baseline_bounds (response x z intensity : ι → ℝ)
    (hr : ∀ i, 0 ≤ response i) (hz : ∀ i, 0 ≤ z i) (hi : ∀ i, 0 ≤ intensity i) :
    0 ≤ detectorCount response (dampedIntensity x z intensity) ∧
    detectorCount response (dampedIntensity x z intensity) ≤ detectorCount response intensity := by
  constructor
  · exact Finset.sum_nonneg fun i _ => mul_nonneg (hr i)
      (mul_nonneg (hi i) (damping_bounds _ _ (hz i)).1.le)
  · exact Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_left
      (mul_le_of_le_one_right (hi i) (damping_bounds _ _ (hz i)).2) (hr i)

/-- Strict loss needs at least one positive-depth source with positive response. -/
theorem positive_exposed_bin_strict (response x z intensity : ι → ℝ)
    (hr : ∀ i, 0 ≤ response i) (hz : ∀ i, 0 ≤ z i) (hi : ∀ i, 0 ≤ intensity i)
    (k : ι) (rk : 0 < response k) (zk : 0 < z k) (ik : 0 < intensity k) :
    detectorCount response (dampedIntensity x z intensity) < detectorCount response intensity := by
  apply Finset.sum_lt_sum
  · exact fun i _ => mul_le_mul_of_nonneg_left
      (mul_le_of_le_one_right (hi i) (damping_bounds _ _ (hz i)).2) (hr i)
  · exact ⟨k, Finset.mem_univ _, mul_lt_mul_of_pos_left
      (mul_lt_of_lt_one_right ik (damping_strict _ _ zk)) rk⟩

/-- One change of the free incident spectrum fits all response rows at once. -/
theorem free_baseline_absorbs_damping (x z intensity : ι → ℝ)
    (hz : ∀ i, 0 ≤ z i) (hi : ∀ i, 0 ≤ intensity i) :
    ∃ altered : ι → ℝ, (∀ i, 0 ≤ altered i) ∧
      (∀ i, 0 < intensity i → 0 < z i → intensity i < altered i) ∧
      ∀ response, detectorCount response (dampedIntensity x z altered) =
        detectorCount response intensity := by
  let altered := fun i => intensity i / phasonDamping (x i) (z i)
  have hp (i : ι) := (damping_bounds (x i) (z i) (hz i)).1
  refine ⟨altered, fun i => div_nonneg (hi i) (hp i).le, ?_, ?_⟩
  · intro i hpos depth
    exact (lt_div_iff₀ (hp i)).mpr (mul_lt_of_lt_one_right hpos (damping_strict _ _ depth))
  · have cancel : dampedIntensity x z altered = intensity := by
      funext i
      exact div_mul_cancel₀ _ (hp i).ne'
    intro response
    rw [cancel]

end
end D0.Passport
