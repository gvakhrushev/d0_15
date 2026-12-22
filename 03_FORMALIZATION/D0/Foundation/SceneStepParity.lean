import D0.Dynamics.ToralAutomorphism

/-!
# D0-SCENE-STEP-PARITY-001. A conditional rule for the first step

The determinant fixes the orientation of the toral map. Preservation of
address parity and the obligation to retain the address L₅ need their own
justification. For example, the same matrix permits writing down the even
step 4 if skipping L₅ is allowed.
-/

namespace D0.Foundation.SceneStepParity

abbrev T := D0.Dynamics.T

theorem det_T : T.det = -1 := D0.Dynamics.det_T

theorem T_symmetric : T.transpose = T := by decide

theorem det_T_neg : T.det < 0 := by rw [det_T]; decide

/-- Natural values of the same integer sequence as the toral trace law. -/
def lucas (n : ℕ) : ℕ := (D0.Dynamics.lucas n).toNat

theorem lucas_five : lucas 5 = 11 := by decide

theorem step_skips_eleven : 9 + 4 = 13 ∧ lucas 5 = 11 ∧ 9 < 11 ∧ 11 < 13 := by decide

/-- Positivity, parity and no skipping jointly determine the first step. -/
theorem first_step_of_parity_no_skip (d : ℕ) (positive : 0 < d)
    (parity : (9 + d) % 2 = 9 % 2) (keep : ¬ (9 < lucas 5 ∧ lucas 5 < 9 + d)) :
    d = 2 := by
  rw [lucas_five] at keep
  omega

/-- Numerical facts used in the proposed ladder. -/
theorem scene_step_parity :
    T.det = -1 ∧ T.transpose = T ∧ lucas 5 = 11 ∧ (9 + 2 = 11 ∧ 11 + 2 = 13) :=
  ⟨det_T, T_symmetric, lucas_five, by decide⟩

end D0.Foundation.SceneStepParity
