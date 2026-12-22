import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic

/-!
The detector model in vp_dm_classicality_guardrail.py assumes a reduction
by the square root of the number of averaged modes. Correlated modes may
violate this model. Suppression of the measured bound says nothing about
classicality of the underlying state.
-/

namespace D0
noncomputable section

structure WeakCouplingReadout where
  eta : ℝ
  rawNonclassicalityBound : ℝ
  detectorNoise : ℝ
  modeCount : ℕ
  eta_nonneg : 0 ≤ eta
  rawNonclassicality_nonneg : 0 ≤ rawNonclassicalityBound
  noise_positive : 0 < detectorNoise
  averaged : 1 < modeCount

def QuantumSignatureBound (h : WeakCouplingReadout) : ℝ :=
  h.eta * h.rawNonclassicalityBound / Real.sqrt h.modeCount

def WeakCouplingClassicalization (h : WeakCouplingReadout) : Prop :=
  QuantumSignatureBound h ≤ h.detectorNoise

abbrev RealisticWeakCouplingClassicalization := WeakCouplingClassicalization

theorem nonclassical_signature_suppressed (h : WeakCouplingReadout) :
    QuantumSignatureBound h ≤ h.eta * h.rawNonclassicalityBound := by
  have hm : 1 < (h.modeCount : ℝ) := by exact_mod_cast h.averaged
  exact div_le_self (mul_nonneg h.eta_nonneg h.rawNonclassicality_nonneg)
    (Real.one_le_sqrt.mpr hm.le)

/-- A threshold on the parameters is necessary and sufficient in this model. -/
theorem weak_coupling_readout_classical_guardrail (h : WeakCouplingReadout) :
    WeakCouplingClassicalization h ↔
      h.eta * h.rawNonclassicalityBound ≤ h.detectorNoise * Real.sqrt h.modeCount := by
  have hp : 0 < h.modeCount := lt_trans Nat.zero_lt_one h.averaged
  exact div_le_iff₀ (by positivity : 0 < Real.sqrt h.modeCount)

theorem nonclassical_signature_below_noise (h : WeakCouplingReadout)
    (hbound : h.eta * h.rawNonclassicalityBound ≤ h.detectorNoise * Real.sqrt h.modeCount) :
    QuantumSignatureBound h ≤ h.detectorNoise :=
  (weak_coupling_readout_classical_guardrail h).mpr hbound

end
end D0
