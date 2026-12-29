import D0.GRClosure.SpectralActionGaugeCurvature

/-!
# Track 25B. Cutoff powers, a mixing ratio and affine running

Research draft. Three separate algebraic calculations use supplied inputs.

* The three-term cutoff polynomial has fixed real coefficients. Its change
  under rescaling depends only on the quartic and quadratic terms. The
  coefficient `a4` is arbitrary. This calculation needs no heat trace or
  gauge-field realization and gives no estimate for omitted terms.
* In the mixing formula `g1sq` denotes the unrescaled hypercharge coupling
  squared `g_Y²`. The factor `12π²/f₀` and the relative factor `3/5` are
  prescribed. The value `3/8` follows from the relative factor alone.
* The running model takes affine functions of a real parameter with
  prescribed slopes. In the SM convention used here `a1` represents
  `α₁⁻¹` with `α₁ = (5/3) g_Y² / (4π)`. Equal initial inverse couplings
  in this convention are an extra hypothesis for the ratio `218/115`.

Deriving gauge normalizations, beta coefficients or a common scale from a
spectral action or physical D0 data remains open here.
-/

namespace D0.GRClosure.SpectralActionRenormFlow

/-! ## Rescaling a three-term polynomial -/

/-- Four-dimensional cutoff powers with fixed real moments and coefficients. -/
def spectralActionCutoff (f4 f2 f0 lam a0 a2 a4 : ℝ) : ℝ :=
  f4 * lam ^ 4 * a0 + f2 * lam ^ 2 * a2 + f0 * a4

/-- Rescaling the cutoff multiplies the three contributions by `s⁴`, `s²` and `1`. -/
theorem spectral_action_scaling_hierarchy (f4 f2 f0 lam s a0 a2 a4 : ℝ) :
    spectralActionCutoff f4 f2 f0 (s * lam) a0 a2 a4 =
      s ^ 4 * (f4 * lam ^ 4 * a0) +
      s ^ 2 * (f2 * lam ^ 2 * a2) +
      1 * (f0 * a4) := by
  unfold spectralActionCutoff
  ring

/-- The constant term cancels in the cutoff difference even when both
higher powers contribute. -/
theorem spectral_action_scaling_difference (f4 f2 f0 lam s a0 a2 a4 : ℝ) :
    spectralActionCutoff f4 f2 f0 (s * lam) a0 a2 a4 -
      spectralActionCutoff f4 f2 f0 lam a0 a2 a4 =
      (s ^ 4 - 1) * (f4 * lam ^ 4 * a0) +
      (s ^ 2 - 1) * (f2 * lam ^ 2 * a2) := by
  rw [spectral_action_scaling_hierarchy]
  unfold spectralActionCutoff
  ring

/-- The constant sector alone is unchanged at every cutoff. -/
theorem a4_sector_uv_invariant (f0 lam s a4 : ℝ) :
    spectralActionCutoff 0 0 f0 (s * lam) 0 0 a4 =
    spectralActionCutoff 0 0 f0 lam 0 0 a4 := by
  apply sub_eq_zero.mp
  rw [spectral_action_scaling_difference]
  ring

/-! ## Prescribed coupling normalization and the mixing ratio -/

/-- Check positivity and the relative normalization of three chosen values.
The local name `g1sq` stands for `g_Y²`, before the factor `5/3` is applied. -/
theorem spectral_action_gut_couplings (f0 : ℝ) (hf0 : 0 < f0) :
    let g3sq := 12 * Real.pi ^ 2 / f0
    let g2sq := 12 * Real.pi ^ 2 / f0
    let g1sq := (3 / 5 : ℝ) * (12 * Real.pi ^ 2 / f0)
    0 < g3sq ∧ g3sq = g2sq ∧ (5 / 3 : ℝ) * g1sq = g2sq := by
  dsimp only
  refine ⟨?_, rfl, by ring⟩
  have hpi : 0 < Real.pi ^ 2 := sq_pos_of_pos Real.pi_pos
  positivity

/-- Mixing ratio `g_Y² / (g_Y² + g₂²)`. -/
noncomputable def sin2ThetaW (g1sq g2sq : ℝ) : ℝ :=
  g1sq / (g1sq + g2sq)

/-- The assumed relation `g₂² = (5/3) g_Y²` with positive `g_Y²` yields `3/8`. -/
theorem gut_weinberg_angle_exact (g1sq g2sq : ℝ) (hg1 : 0 < g1sq)
    (hunif : g2sq = (5 / 3 : ℝ) * g1sq) :
    sin2ThetaW g1sq g2sq = 3 / 8 := by
  unfold sin2ThetaW
  rw [hunif]
  field_simp [ne_of_gt hg1]
  norm_num

/-- For positive inputs any other relative normalization changes the ratio. -/
theorem nonunified_violates_weinberg_3_8 (g1sq g2sq : ℝ) (hg1 : 0 < g1sq) (hg2 : 0 < g2sq)
    (hneq : g2sq ≠ (5 / 3 : ℝ) * g1sq) :
    sin2ThetaW g1sq g2sq ≠ 3 / 8 := by
  unfold sin2ThetaW
  intro heq
  have hden : g1sq + g2sq ≠ 0 := by linarith
  rw [div_eq_iff hden] at heq
  apply hneq
  linarith

/-! ## A linear invariant for prescribed affine running

The three SM beta coefficients below are numerical inputs. The first uses
the rescaled U(1) coupling `α₁ = (5/3) g_Y² / (4π)`. The mixing ratio above
uses `g_Y²` directly.
-/
noncomputable def smBeta1 : ℝ := 41 / 10
noncomputable def smBeta2 : ℝ := -19 / 6
def smBeta3 : ℝ := -7

/-- Prescribed inverse-coupling law with slope `b/(2π)`. The parameter `t`
is any real number, interpreted as `ln(Λ/μ)` for positive scales. -/
noncomputable def alphaInvRun (alpha0Inv b t : ℝ) : ℝ :=
  alpha0Inv + (b / (2 * Real.pi)) * t

/-- Three-coupling RG invariant `S₁₂₃ = (b₂ - b₃) α₁⁻¹ + (b₃ - b₁) α₂⁻¹ + (b₁ - b₂) α₃⁻¹`. -/
def rgInvariant123 (b1 b2 b3 a1 a2 a3 : ℝ) : ℝ :=
  (b2 - b3) * a1 + (b3 - b1) * a2 + (b1 - b2) * a3

/-- The linear form is constant when its coefficients use the same
three beta parameters as the slopes, for arbitrary initial values. -/
theorem oneloop_rg_invariant_exact (b1 b2 b3 a1_0 a2_0 a3_0 t : ℝ) :
    rgInvariant123 b1 b2 b3
      (alphaInvRun a1_0 b1 t) (alphaInvRun a2_0 b2 t) (alphaInvRun a3_0 b3 t) =
    rgInvariant123 b1 b2 b3 a1_0 a2_0 a3_0 := by
  unfold rgInvariant123 alphaInvRun
  ring

/-- Specializing to the Standard Model beta coefficients `(41/10, -19/6, -7)`. -/
theorem sm_oneloop_rg_invariant (a1_0 a2_0 a3_0 t : ℝ) :
    rgInvariant123 smBeta1 smBeta2 smBeta3
      (alphaInvRun a1_0 smBeta1 t)
      (alphaInvRun a2_0 smBeta2 t)
      (alphaInvRun a3_0 smBeta3 t) =
    rgInvariant123 smBeta1 smBeta2 smBeta3 a1_0 a2_0 a3_0 :=
  oneloop_rg_invariant_exact smBeta1 smBeta2 smBeta3 a1_0 a2_0 a3_0 t

/-- Differences of the prescribed beta coefficients. -/
theorem sm_beta_diffs :
    smBeta1 - smBeta2 = 109 / 15 ∧ smBeta2 - smBeta3 = 23 / 6 := by
  unfold smBeta1 smBeta2 smBeta3
  constructor <;> norm_num

/-- A common initial inverse coupling `aU` and `t ≠ 0` give the stated
ratio of differences for the three prescribed slopes. -/
theorem sm_unification_ratio_exact (aU t : ℝ) (ht : t ≠ 0) :
    let a1 := alphaInvRun aU smBeta1 t
    let a2 := alphaInvRun aU smBeta2 t
    let a3 := alphaInvRun aU smBeta3 t
    (a1 - a2) / (a2 - a3) = 218 / 115 := by
  dsimp only
  have step (b c : ℝ) :
      alphaInvRun aU b t - alphaInvRun aU c t = (b - c) * t / (2 * Real.pi) := by
    unfold alphaInvRun
    ring
  rw [step, step, sm_beta_diffs.1, sm_beta_diffs.2]
  have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
  field_simp [ht, hpi]
  norm_num

/-- Keep the linear form fixed and perturb only the first running parameter.
The original value changes if `δ`, `t` and `b₂ - b₃` are nonzero. Recomputing
the form with the new parameters would again give an invariant. -/
theorem perturbed_beta_breaks_rg_invariant (b1 b2 b3 a1_0 a2_0 a3_0 t δ : ℝ)
    (ht : t ≠ 0) (hδ : δ ≠ 0) (hdiff : b2 - b3 ≠ 0) :
    rgInvariant123 b1 b2 b3
      (alphaInvRun a1_0 (b1 + δ) t)
      (alphaInvRun a2_0 b2 t)
      (alphaInvRun a3_0 b3 t) ≠
    rgInvariant123 b1 b2 b3 a1_0 a2_0 a3_0 := by
  have hval :
      rgInvariant123 b1 b2 b3
        (alphaInvRun a1_0 (b1 + δ) t)
        (alphaInvRun a2_0 b2 t)
        (alphaInvRun a3_0 b3 t) -
      rgInvariant123 b1 b2 b3 a1_0 a2_0 a3_0 =
      (b2 - b3) * δ * t / (2 * Real.pi) := by
    unfold rgInvariant123 alphaInvRun
    ring
  intro heq
  have hzero : (b2 - b3) * δ * t / (2 * Real.pi) = 0 := by linarith
  have hpi : (2 : ℝ) * Real.pi ≠ 0 := by positivity
  have hprod : (b2 - b3) * δ * t = 0 := (div_eq_zero_iff.mp hzero).resolve_right hpi
  rcases mul_eq_zero.mp hprod with h12 | ht0
  · rcases mul_eq_zero.mp h12 with hb | hd
    · exact hdiff hb
    · exact hδ hd
  · exact ht ht0

end D0.GRClosure.SpectralActionRenormFlow
