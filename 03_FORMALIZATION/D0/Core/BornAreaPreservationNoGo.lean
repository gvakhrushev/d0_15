import D0.Core.BornQuadraticResponse

/-!
# D0-BORN-AREA-PRESERVATION-INSUFFICIENT-NOGO-001

A quarter turn and a shear each have determinant one. The shear changes
the Euclidean response and fixes the square of the second coordinate.
The detector argument in Book 01 §01.6.1b needs a specified action on the
amplitudes. Area preservation alone leaves that action open.
-/

namespace D0

def phaseShear (z : PhaseAmplitude) : PhaseAmplitude where
  re := z.re + z.im
  im := z.im

theorem quarter_turn_and_shear_both_area_preserving :
    (!![(0 : ℚ), -1; 1, 0]).det = 1 ∧ (!![(1 : ℚ), 1; 0, 1]).det = 1 := by
  constructor <;> simp [Matrix.det_fin_two]

theorem quarter_turn_preserves_norm (z : PhaseAmplitude) :
    amplitudeNormSq (phaseQuarterTurn z) = amplitudeNormSq z := by
  simp [amplitudeNormSq, phaseQuarterTurn]
  ring

theorem shear_does_not_preserve_norm :
    amplitudeNormSq (phaseShear { re := 1, im := 1 }) ≠ amplitudeNormSq { re := 1, im := 1 } := by
  norm_num [amplitudeNormSq, phaseShear]

def normSqResponse : PhaseQuadraticResponse where
  xx := 1
  xy := 0
  yy := 1

theorem normSqResponse_quarter_turn_invariant : QuarterTurnInvariant normSqResponse := by
  intro z
  simp [phaseQuadraticEval, normSqResponse, phaseQuarterTurn]
  ring

def shearInvariantResponse : PhaseQuadraticResponse where
  xx := 0
  xy := 0
  yy := 1

theorem shear_fixes_a_different_form (z : PhaseAmplitude) :
    phaseQuadraticEval shearInvariantResponse (phaseShear z)
      = phaseQuadraticEval shearInvariantResponse z := by
  simp [phaseQuadraticEval, shearInvariantResponse, phaseShear]

theorem area_preservation_insufficient :
    ((!![(1 : ℚ), 1; 0, 1]).det = 1) ∧
    (amplitudeNormSq (phaseShear { re := 1, im := 1 }) ≠ amplitudeNormSq { re := 1, im := 1 }) ∧
    (∀ z, phaseQuadraticEval shearInvariantResponse (phaseShear z)
        = phaseQuadraticEval shearInvariantResponse z) ∧
    QuarterTurnInvariant normSqResponse :=
  ⟨(quarter_turn_and_shear_both_area_preserving).2, shear_does_not_preserve_norm,
    shear_fixes_a_different_form, normSqResponse_quarter_turn_invariant⟩

end D0
