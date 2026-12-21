import D0.Core.Phi
import D0.VNext2.SceneHistoryPerronTrace

/-!
# Uniform counting versus Perron mass on the scene

For all walks, count one singleton at each vertex and append every allowed
successor. The positive eigenvector normalizes cylinder mass at every depth.
The same identity bounds the raw count without any asymptotic estimate.
Assigning one mode per walk at scale φⁿ then violates a fourth-power bound.
-/

namespace D0.Continuum.SceneHistoryWeyl4Compatibility

open D0 D0.Claims D0.VNext2.ScenePerronTraceCanonicity
open D0.VNext2.SceneHistoryPerronTrace Filter

noncomputable section

abbrev transportCubic := sceneTransportCubic

theorem phi_pow_four : phi ^ 4 = 3 * phi + 2 := by
  linear_combination (phi ^ 2 + phi + 2) * phi_sq

theorem three_phi_plus_two_cubed : (3 * phi + 2) ^ 3 = 144 * phi + 89 := by
  linear_combination (27 * phi + 81) * phi_sq

theorem transport_cubic_at_phi_four :
    transportCubic (phi ^ 4) = -933 * phi - 3203 := by
  rw [transportCubic, sceneTransportCubic, phi_pow_four, three_phi_plus_two_cubed]
  ring

theorem phi_pos : 0 < phi := by unfold phi; positivity

theorem transport_cubic_at_phi_four_ne_zero :
    transportCubic (phi ^ 4) ≠ 0 := by
  rw [transport_cubic_at_phi_four]
  have hp : 0 < phi := phi_pos
  have : -933 * phi - 3203 < 0 := by linarith
  linarith

/-- No real root of the transport cubic equals the proposed fourth power. -/
theorem scene_history_weyl4_incompatibility (rho : ℝ) (h_root : transportCubic rho = 0) :
    rho ≠ phi ^ 4 := by
  intro heq
  subst rho
  exact transport_cubic_at_phi_four_ne_zero h_root

/-- Summary owner for `D0-SCENE-HISTORY-WEYL4-COMPATIBILITY-001`. -/
theorem scene_history_weyl4_compatibility_owner :
    transportCubic (phi ^ 4) = -933 * phi - 3203 ∧
    transportCubic (phi ^ 4) ≠ 0 ∧
    (∀ rho : ℝ, transportCubic rho = 0 → rho ≠ phi ^ 4) := by
  refine ⟨transport_cubic_at_phi_four,
          transport_cubic_at_phi_four_ne_zero,
          scene_history_weyl4_incompatibility⟩

/-- Number of walks of length n ending at v. The starting vertex is free. -/
def walksTo : ℕ → Fin 33 → ℕ
  | 0, _ => 1
  | n + 1, w => ∑ v, if zone31 v = zone31 w then 0 else walksTo n v

def walkCount (n : ℕ) : ℕ := ∑ v, walksTo n v

/-- Append a step before summing, or sum the observable over all successors. -/
theorem sum_extensions (n : ℕ) (f : Fin 33 → ℝ) :
    (∑ w, walksTo (n + 1) w * f w) =
    ∑ v, walksTo n v * ∑ w, (Adj31 v w : ℝ) * f w := by
  simp only [walksTo, Nat.cast_sum, Finset.sum_mul, Finset.mul_sum]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun v _ => Finset.sum_congr rfl fun w _ => ?_
  by_cases h : zone31 v = zone31 w <;> simp [Adj31, h]

/-- Extend an individual cylinder by one edge. -/
theorem perron_cylinder (n : ℕ) (v : Fin 33) :
    (∑ w, (Adj31 v w : ℝ) * (fullScenePerronVector w / sceneRho ^ (n + 1))) =
      fullScenePerronVector v / sceneRho ^ n := by
  simp only [← mul_div_assoc, ← Finset.sum_div, fullScenePerron_eigen_equation]
  have hp := sceneRho_pos
  rw [pow_succ]
  field_simp

/-- Total mass one in the equivalent form without division by ρⁿ. -/
theorem perron_all_depths (n : ℕ) :
    (∑ v, walksTo n v * fullScenePerronVector v) = sceneRho ^ n := by
  induction n with
  | zero => simp [walksTo, fullScenePerronVector_sum_eq_one]
  | succ n ih =>
    rw [sum_extensions]
    simp_rw [fullScenePerron_eigen_equation, mul_left_comm _ sceneRho]
    rw [← Finset.mul_sum, ih, pow_succ']

private theorem profile_bounds (v : Fin 33) :
    (sceneRho + 9) * fullScenePerronVector v ≤ 1 ∧
    1 ≤ (sceneRho + 13) * fullScenePerronVector v := by
  have hp := sceneRho_pos
  unfold fullScenePerronVector
  split <;> constructor <;> field_simp <;> linarith

/-- Raw multiplicities are uniformly comparable to ρⁿ, including depth zero. -/
theorem walk_count_bounds (n : ℕ) :
    (sceneRho + 9) * sceneRho ^ n ≤ (walkCount n : ℝ) ∧
    (walkCount n : ℝ) ≤ (sceneRho + 13) * sceneRho ^ n := by
  rw [← perron_all_depths, walkCount, Nat.cast_sum, Finset.mul_sum, Finset.mul_sum]
  constructor <;> apply Finset.sum_le_sum <;> intro v _
  · rw [mul_left_comm]
    simpa using mul_le_mul_of_nonneg_left (profile_bounds v).1
      (Nat.cast_nonneg (α := ℝ) (walksTo n v))
  · rw [mul_left_comm]
    simpa using mul_le_mul_of_nonneg_left (profile_bounds v).2
      (Nat.cast_nonneg (α := ℝ) (walksTo n v))

/-- D0-SCENE-HISTORY-WEYL4-COMPATIBILITY-001 at the specified scale.
A mode for every walk would exceed every constant times (φⁿ)⁴. -/
theorem raw_walks_exceed_weyl_four :
    Tendsto (fun n : ℕ => (walkCount n : ℝ) / (phi ^ n) ^ 4) atTop atTop := by
  have hr : 20 < sceneRho := by
    by_contra! h
    exact (scene_cubic_no_positive_root_le_20 _ sceneRho_pos h).ne sceneRho_cubic
  have hp := phi_pos
  have hg : 1 < sceneRho / phi ^ 4 := by
    rw [one_lt_div (by positivity), phi_pow_four]
    nlinarith [phi_sq]
  apply tendsto_atTop_mono _ (tendsto_pow_atTop_atTop_of_one_lt hg)
  intro n
  rw [div_pow, ← pow_mul, mul_comm 4 n, pow_mul]
  apply div_le_div_of_nonneg_right _ (by positivity)
  exact le_trans (le_mul_of_one_le_left (by positivity) (by linarith : 1 ≤ sceneRho + 9))
    (walk_count_bounds n).1

end
end D0.Continuum.SceneHistoryWeyl4Compatibility
