import D0.Matter.HyperchargeAnomalyVariety
import D0.Bridge.Assumptions.KernelChargeLocalization

/-!
# D0-HYPERCHARGE-BL-DIRECTION-BRIDGE-001

Fix the branch spanned by Y and B−L. The sixth coordinate reads the
coefficient of B−L. A neutral sixth field selects the Y line, including
zero. Branch selection, normalization and physical localization still
need independent justification. See `six_field_classification` for the
other branches. The localization theorem below is a sufficient route.
-/

namespace D0.Matter.HyperchargeBLDirectionBridge

abbrev Yhc := HyperchargeAnomalyVariety.Y
abbrev bMinusL := HyperchargeFlowLattice.bMinusL
abbrev grav := HyperchargeFlowLattice.gravSum
abbrev su2 := HyperchargeAnomalyVariety.su2Sum
abbrev su3 := HyperchargeAnomalyVariety.su3Sum
abbrev cubic := HyperchargeFlowLattice.cubicSum

def combo (a b : ℚ) : Fin 6 → ℚ := fun i => a * Yhc i + b * bMinusL i

open HyperchargeAnomalyVariety (sixCharges AnomalyFree sixCharges_free_iff)

theorem combo_eq_sixCharges (a b : ℚ) :
    combo a b = sixCharges (a/6 + b/3) (-a/2) (a/2) := by
  funext i
  fin_cases i <;> norm_num [combo, Yhc, bMinusL, HyperchargeAnomalyVariety.Y,
    HyperchargeFlowLattice.bMinusL, sixCharges] <;> ring

theorem combo_anomaly_free (a b : ℚ) : AnomalyFree (combo a b) := by
  rw [combo_eq_sixCharges, sixCharges_free_iff]
  exact Or.inr (Or.inr (by ring))

theorem Y_anomaly_free : grav Yhc = 0 ∧ su2 Yhc = 0 ∧ su3 Yhc = 0 ∧ cubic Yhc = 0 := by
  have h := combo_anomaly_free 1 0
  rw [show combo 1 0 = Yhc by funext i; simp [combo]] at h
  exact h

theorem bMinusL_anomaly_free : grav bMinusL = 0 ∧ su2 bMinusL = 0 ∧ su3 bMinusL = 0 ∧ cubic bMinusL = 0 := by
  have h := combo_anomaly_free 0 1
  rw [show combo 0 1 = bMinusL by funext i; simp [combo]] at h
  exact h

/-- The charge on the sterile state `ν^c` (coordinate `5`) equals the `B−L` coefficient `b`. -/
theorem nu_charge_eq_b (a b : ℚ) : combo a b 5 = b := by
  norm_num [combo, Yhc, bMinusL, HyperchargeAnomalyVariety.Y, HyperchargeFlowLattice.bMinusL]

/-! ## Necessity / Sufficiency / Minimality of `Ξ_Y` -/

/-- **Necessity.** `Y` and `B−L` are `ℚ`-independent (a `2×2` minor on columns `{0,1}` is nonzero), and
`B−L` charges `ν^c` — so without `Ξ_Y` there are ≥ 2 inequivalent anomaly-free completions. -/
theorem necessity_two_directions :
    Yhc 0 * bMinusL 1 - Yhc 1 * bMinusL 0 ≠ 0 ∧ combo 0 1 5 = 1 := by
  refine ⟨?_, ?_⟩
  · norm_num [Yhc, bMinusL, HyperchargeAnomalyVariety.Y, HyperchargeFlowLattice.bMinusL]
  · rw [nu_charge_eq_b]

/-- **Sufficiency.** Imposing `Ξ_Y` (`ν^c` uncharged) forces the `B−L` coefficient to vanish. -/
theorem sufficiency (a b : ℚ) (h : combo a b 5 = 0) : b = 0 := by
  rw [nu_charge_eq_b] at h; exact h

/-- With `Ξ_Y` the family collapses to the hypercharge line `span{Y}`. -/
theorem collapses_to_Y (a b : ℚ) (h : combo a b 5 = 0) : combo a b = fun i => a * Yhc i := by
  have hb : b = 0 := sufficiency a b h
  subst hb; funext i; simp [combo]

/-- Among the six coordinates only the sixth sees B−L while vanishing on Y. -/
theorem minimal_bridge_coordinate (i : Fin 6) :
    (Yhc i = 0 ∧ bMinusL i ≠ 0) ↔ i = 5 := by
  fin_cases i <;> norm_num [Yhc, bMinusL, HyperchargeAnomalyVariety.Y,
    HyperchargeFlowLattice.bMinusL] <;> decide

/-- On this plane the sixth charge is b, including when a vanishes. -/
theorem hypercharge_bl_direction_bridge (a b : ℚ) (h_localize : combo a b 5 = 0) :
    b = 0 ∧ combo a b = fun i => a * Yhc i :=
  ⟨sufficiency a b h_localize, collapses_to_Y a b h_localize⟩

theorem hypercharge_of_zone_localization (a b : ℚ)
    (h : D0.Bridge.KernelChargeLocalizationAssumption (combo a b)) :
    b = 0 ∧ combo a b = fun i => a * Yhc i :=
  hypercharge_bl_direction_bridge a b (D0.Bridge.neutral_of_kernel_localization h)

end D0.Matter.HyperchargeBLDirectionBridge
