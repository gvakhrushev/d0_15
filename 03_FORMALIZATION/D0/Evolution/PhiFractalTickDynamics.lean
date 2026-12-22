import D0.IM.ContinuumFromFractalTick

/-!
# D0-PHI-FRACTAL-TICK-DYNAMICS-OWNER-001 — when the discrete law applies

A detector split fixes one number. To iterate that number on an actual sequence,
the same split must govern each step. The continuous extension has the further
hypotheses of `D0.IM.env_unique`. This module uses dimensionless ticks.
-/

namespace D0.Evolution.PhiFractalTickDynamics

open D0
open D0.IM

theorem phi_split_forces_tick_weight {p : ℝ} (hp0 : 0 < p) (hp1 : p < 1) (hp : p + p ^ 2 = 1) :
    p = phi⁻¹ := by
  rw [phi_inv_eq_primitiveRoot]
  exact primitive_quadratic_unique_pos_root hp0 hp1 hp

theorem tick_weight_satisfies_split : phi⁻¹ + (phi⁻¹) ^ 2 = 1 := phi_inv_satisfies_primitive

theorem tick_weight_mem_unit : 0 < phi⁻¹ ∧ phi⁻¹ < 1 := ladder_rate_mem_unit

/-- Apply the split to an arbitrary sequence with possibly different proposed
fractions. A single split at time zero would give only the first step. -/

theorem repeated_split {A p : ℕ → ℝ}
    (step : ∀ n, A (n + 1) = A n * p n)
    (split : ∀ n, 0 < p n ∧ p n < 1 ∧ p n + p n ^ 2 = 1) (n : ℕ) :
    A n = A 0 * ladderAmount n := by
  induction n with
  | zero => simp [ladderAmount]
  | succ n ih =>
    obtain ⟨hp, hu, he⟩ := split n
    rw [step, ih, phi_split_forces_tick_weight hp hu he, ladder_constant_ratio, mul_assoc]

theorem archive_tick_multiplies_by_phi_inv (k : ℕ) :
    ladderAmount (k + 1) = ladderAmount k * phi⁻¹ :=
  ladder_constant_ratio k

theorem archive_tick_nonincreasing (k : ℕ) : ladderAmount (k + 1) ≤ ladderAmount k := by
  rw [archive_tick_multiplies_by_phi_inv]
  exact mul_le_of_le_one_right (pow_nonneg tick_weight_mem_unit.1.le _) tick_weight_mem_unit.2.le

theorem discrete_ladder_closed_form_unit (k : ℕ) : ladderAmount k = (phi⁻¹) ^ k := rfl

theorem discrete_ladder_closed_form (A0 : ℝ) (k : ℕ) :
    A0 * ladderAmount k = A0 * (phi⁻¹) ^ k := by
  rw [discrete_ladder_closed_form_unit]

theorem continuous_envelope_restricts_to_ladder (A0 : ℝ) (k : ℕ) :
    envAmount A0 (k : ℝ) = A0 * ladderAmount k :=
  env_restricts_to_ladder A0 k

theorem continuous_envelope_cocycle (A0 s t : ℝ) (hA0 : A0 ≠ 0) :
    envAmount A0 (s + t) = envAmount A0 s * envAmount A0 t / A0 :=
  env_cocycle A0 s t hA0

theorem log_phi_is_tick_entropy_rate (A0 t : ℝ) :
    envAmount A0 (t + 1) = envAmount A0 t * Real.exp (-(Real.log phi)) := by
  unfold envAmount
  rw [show -((t + 1) * Real.log phi) = (-(t * Real.log phi)) + (-(Real.log phi)) by ring,
      Real.exp_add]
  ring

theorem rate_factor_eq_tick_weight : Real.exp (-(Real.log phi)) = phi⁻¹ := by
  have hpos : (0 : ℝ) < phi := by unfold phi; positivity
  rw [Real.exp_neg, Real.exp_log hpos]

theorem phi_fractal_tick_dynamics_cert :
    (∀ p : ℝ, 0 < p → p < 1 → p + p ^ 2 = 1 → p = phi⁻¹) ∧
    (∀ k : ℕ, ladderAmount (k + 1) = ladderAmount k * phi⁻¹) ∧
    (∀ A0 : ℝ, ∀ k : ℕ, A0 * ladderAmount k = A0 * (phi⁻¹) ^ k) ∧
    (∀ A0 : ℝ, ∀ k : ℕ, envAmount A0 (k : ℝ) = A0 * ladderAmount k) ∧
    (∀ A0 s t : ℝ, A0 ≠ 0 → envAmount A0 (s + t) = envAmount A0 s * envAmount A0 t / A0) ∧
    Real.exp (-(Real.log phi)) = phi⁻¹ :=
  ⟨fun _ hp0 hp1 hp => phi_split_forces_tick_weight hp0 hp1 hp,
   archive_tick_multiplies_by_phi_inv,
   discrete_ladder_closed_form,
   continuous_envelope_restricts_to_ladder,
   continuous_envelope_cocycle,
   rate_factor_eq_tick_weight⟩

end D0.Evolution.PhiFractalTickDynamics
