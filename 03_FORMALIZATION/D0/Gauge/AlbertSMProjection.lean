import Mathlib.Data.Fin.VecNotation
import Mathlib.Tactic
import D0.Algebra.AlbertJordan
import D0.Gauge.SMGaugeDecomposition
import D0.Gauge.SMCharges

/-!
# Gauge dimensions and charge conventions

The dimension comparison is necessary for an embedding. It gives no
subgroup or action on the 27 coordinates. The central phase calculation
below tests the specified Weyl content. A proposed global action must
say what it does with this kernel.
-/

namespace D0.Gauge.AlbertSMProjection

open D0.Gauge
open D0.Algebra.AlbertJordan
open D0.Matter.HyperchargeBLDirectionBridge

/-- Dimension of the color Lie algebra $\mathfrak{su}(3)$: $3^2 - 1 = 8$. -/
def dimSU3 : ℕ := 8

/-- Dimension of the weak isospin Lie algebra $\mathfrak{su}(2)$: $2^2 - 1 = 3$. -/
def dimSU2 : ℕ := 3

/-- Dimension of the weak hypercharge Lie algebra $\mathfrak{u}(1)$: 1. -/
def dimU1 : ℕ := 1

/-- Total dimension of the Standard Model gauge Lie algebra:
$\dim(\mathfrak{su}(3) \times \mathfrak{su}(2) \times \mathfrak{u}(1)) = 8 + 3 + 1 = 12$. -/
def smGaugeDim : ℕ := dimSU3 + dimSU2 + dimU1

theorem sm_gauge_dim_eq_twelve : smGaugeDim = 12 := by
  rfl

/-- Dimension of the Standard Model gauge algebra with respect to the Albert automorphism group $F_4$:
$\dim(\mathfrak{sm}) = 12 < \dim(F_4) = 52$. -/
theorem sm_gauge_dim_le_f4 : smGaugeDim < f4Dim := by
  decide

/-- The exact number of gauge factors in the Standard Model: 3. -/
theorem sm_factor_count_eq_three :
    frozenSMGaugeFactorLedger.length = 3 := by
  rfl

/-- Mapping from the 6-component hypercharge vector `Yhc` to the frozen Weyl generation fields. -/
theorem albert_hypercharge_matches_weyl_generation :
    Yhc 0 = D0.QL.hypercharge ∧
    Yhc 1 = D0.uRc.hypercharge ∧
    Yhc 2 = D0.dRc.hypercharge ∧
    Yhc 3 = D0.LL.hypercharge ∧
    Yhc 4 = D0.eRc.hypercharge ∧
    Yhc 5 = D0.nuRc.hypercharge := by
  refine ⟨rfl, rfl, rfl, rfl, rfl, rfl⟩

/-- D0-ALBERT-SM-GAUGE-DIMENSION-ALIGNMENT-001. The fixed ledger matches
the six charges and has four vanishing anomaly sums. -/
theorem albert_sm_gauge_dimension_alignment_owner :
    smGaugeDim = 12 ∧
    smGaugeDim < f4Dim ∧
    frozenSMGaugeFactorLedger.length = 3 ∧
    (Yhc 0 = D0.QL.hypercharge ∧
     Yhc 1 = D0.uRc.hypercharge ∧
     Yhc 2 = D0.dRc.hypercharge ∧
     Yhc 3 = D0.LL.hypercharge ∧
     Yhc 4 = D0.eRc.hypercharge ∧
     Yhc 5 = D0.nuRc.hypercharge) ∧
    (D0.gravU1Sum = 0 ∧
     D0.cubicU1Sum = 0 ∧
     D0.su2su2u1Sum = 0 ∧
     D0.su3su3u1Sum = 0) := by
  refine ⟨sm_gauge_dim_eq_twelve, sm_gauge_dim_le_f4, sm_factor_count_eq_three,
          albert_hypercharge_matches_weyl_generation, frozen_sm_generation_anomaly_free⟩

/-- Legacy alias for compatibility. -/
theorem albert_sm_gauge_projection_owner :
    smGaugeDim = 12 ∧
    smGaugeDim < f4Dim ∧
    frozenSMGaugeFactorLedger.length = 3 ∧
    (Yhc 0 = D0.QL.hypercharge ∧
     Yhc 1 = D0.uRc.hypercharge ∧
     Yhc 2 = D0.dRc.hypercharge ∧
     Yhc 3 = D0.LL.hypercharge ∧
     Yhc 4 = D0.eRc.hypercharge ∧
     Yhc 5 = D0.nuRc.hypercharge) ∧
    (D0.gravU1Sum = 0 ∧
     D0.cubicU1Sum = 0 ∧
     D0.su2su2u1Sum = 0 ∧
     D0.su3su3u1Sum = 0) :=
  albert_sm_gauge_dimension_alignment_owner

/-- Integer normalization for the central U(1) character. -/
def weights : Fin 6 → ℤ := ![1, -4, 2, -3, 6, 0]

theorem weights_eq_six_Y (i : Fin 6) : (weights i : ℚ) = 6 * Yhc i := by
  fin_cases i <;> norm_num [weights, Yhc, D0.Matter.HyperchargeAnomalyVariety.Y]

section Central
variable {G : Type} [CommGroup G]

/-- The assumed triplet, antitriplet and doublet actions on the six
fields, restricted to central phases. The last field is a singlet. -/
def centralKernel (c w t : G) : Prop :=
  c ^ 3 = 1 ∧ w ^ 2 = 1 ∧
  c * w * t ^ (weights 0) = 1 ∧
  c⁻¹ * t ^ (weights 1) = 1 ∧ c⁻¹ * t ^ (weights 2) = 1 ∧
  w * t ^ (weights 3) = 1 ∧ t ^ (weights 4) = 1 ∧ t ^ (weights 5) = 1

theorem central_kernel_iff (c w t : G) :
    centralKernel c w t ↔ c = t ^ 2 ∧ w = t ^ 3 ∧ t ^ 6 = 1 := by
  change (c ^ 3 = 1 ∧ w ^ 2 = 1 ∧ c * w * t ^ (1 : ℤ) = 1 ∧
    c⁻¹ * t ^ (-4 : ℤ) = 1 ∧ c⁻¹ * t ^ (2 : ℤ) = 1 ∧ w * t ^ (-3 : ℤ) = 1 ∧
    t ^ (6 : ℤ) = 1 ∧ t ^ (0 : ℤ) = 1) ↔ _
  simp only [zpow_neg, zpow_ofNat, pow_zero, pow_one, inv_mul_eq_one, mul_inv_eq_one]
  constructor
  · rintro ⟨_, _, _, _, hc, hw, h, _⟩
    exact ⟨hc, hw, h⟩
  · rintro ⟨rfl,rfl,h⟩
    refine ⟨?_, ?_, ?_, ?_, rfl, rfl, h, trivial⟩
    · rw [← pow_mul]
      exact h
    · rw [← pow_mul]
      exact h
    · rw [← pow_add, ← pow_succ]
      exact h
    · symm
      rw [← mul_eq_one_iff_eq_inv, ← pow_add]
      exact h
end Central

/-- A nontrivial sign already acts trivially in the specified weights. -/
theorem central_sign :
    centralKernel (1 : ℚˣ) (-1) (-1) ∧ (-1 : ℚˣ) ≠ 1 := by
  rw [central_kernel_iff]
  norm_num

end D0.Gauge.AlbertSMProjection
