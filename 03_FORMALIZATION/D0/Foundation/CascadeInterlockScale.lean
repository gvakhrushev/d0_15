import Mathlib.Tactic
import Mathlib.GroupTheory.SpecificGroups.Quaternion
import D0.Foundation.CascadeChain

/-!
# D0-CASCADE-INTERLOCK-SCALE-001 — ratios of cardinalities

A ratio of two finite subset sizes, with nonempty denominator, is
rational on any carrier. This applies even when the group has
noncommuting elements. An irrational weight supplied independently
would fall outside `carrierRealizedRatio`.
-/

namespace D0.Foundation

open scoped Classical

/-- The chosen scale rule uses ratios of cardinalities of finite subsets. -/
def carrierRealizedRatio (G : Type*) (r : ℝ) : Prop :=
  ∃ s t : Finset G, t.Nonempty ∧ r = (s.card : ℝ) / (t.card : ℝ)

/-- **Every ratio a carrier realizes is rational, hence CAPTURED** (fails the 6→7 obligation
`NonCaptured = Irrational`). Fully generic: the failure is intrinsic to finite-stage
realization, not to any particular group. -/
theorem finite_carrier_ratio_captured {G : Type*} {r : ℝ}
    (h : carrierRealizedRatio G r) : ¬ NonCaptured r := by
  obtain ⟨s, t, _, rfl⟩ := h
  have hcast : ((s.card : ℝ) / (t.card : ℝ)) = (((s.card : ℚ) / (t.card : ℚ) : ℚ) : ℝ) := by
    push_cast
    ring
  rw [hcast]
  exact Rat.not_irrational _

/-- **The second interlock link (5→6 → 6→7), at the scaffold's carried order**: the carrier
that repairs order memory (`S₃`; `Q₈` likewise — both controls cited from the owned floor
module) realizes only captured scale ratios — the
very object that fixed the previous floor is one the next floor rejects. Conjuncts: the 5→6
obligation holds on both repair carriers (both controls cited from
`D0-CASCADE-FLOOR-ORDER-MEMORY-001`), and every scale ratio either carrier realizes fails
the 6→7 obligation. -/
theorem chain_linked_five_six_to_six_seven :
    OrderEncoded (Equiv.Perm (Fin 3))
      ∧ OrderEncoded (QuaternionGroup 2)
      ∧ (∀ r : ℝ, carrierRealizedRatio (Equiv.Perm (Fin 3)) r → ¬ NonCaptured r)
      ∧ (∀ r : ℝ, carrierRealizedRatio (QuaternionGroup 2) r → ¬ NonCaptured r) :=
  ⟨control_orderEncoded, control_quaternion_orderEncoded,
    fun _ h => finite_carrier_ratio_captured h,
    fun _ h => finite_carrier_ratio_captured h⟩

/-- **The floors do not collapse**: the 6→7 obligation is satisfiable (by the corpus's own
survivor `φ`, cited from the floor module) while no carrier-realized ratio satisfies it —
the scale requirement genuinely forces the cascade OUT of the finite carrier, it does not
merely restate order memory. -/
theorem scale_floor_forces_out :
    NonCaptured ((1 + Real.sqrt 5) / 2)
      ∧ ∀ r : ℝ, carrierRealizedRatio (Equiv.Perm (Fin 3)) r → ¬ NonCaptured r :=
  ⟨phi_non_captured, fun _ h => finite_carrier_ratio_captured h⟩

end D0.Foundation
