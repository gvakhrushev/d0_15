import D0.Geometry.ArchiveCARFockCarrier
import Mathlib.Topology.MetricSpace.Pseudo.Defs

/-!
# A conditional bound through a common limit

The finite fibre has sixteen entries. A distance to the proposed limit
and a bound for each stage are separate inputs. No tunnel or limit is
constructed here.
-/

namespace D0.Geometry

open D0

def spinorModuleDimension : ℕ := Fintype.card ArchiveFockState

theorem spinorModuleDimension_eq_pow_role :
    spinorModuleDimension = 2 ^ Fintype.card Role := by
  rw [spinorModuleDimension, card_archive_fock_state, card_role]
  rfl

noncomputable def propinquityPolynomialBound (C_prop : ℝ) (L : ℕ) : ℝ :=
  C_prop / (L : ℝ)

theorem common_limit_cauchy_bound (C_prop : ℝ) (L M : ℕ) :
    propinquityPolynomialBound C_prop L + propinquityPolynomialBound C_prop M =
      C_prop * (1 / (L : ℝ) + 1 / (M : ℝ)) := by
  simp only [propinquityPolynomialBound, mul_add, ← mul_div_assoc, mul_one]

/-- Use this only after identifying the metric and proving the two stage estimates. -/
theorem stage_distance_via_limit {X : Type*} [PseudoMetricSpace X] (x y z : X)
    (C : ℝ) (L M : ℕ) (hx : dist x z ≤ propinquityPolynomialBound C L)
    (hy : dist y z ≤ propinquityPolynomialBound C M) :
    dist x y ≤ C * (1 / (L : ℝ) + 1 / (M : ℝ)) := by
  rw [← common_limit_cauchy_bound]
  exact (dist_triangle_right x y z).trans (add_le_add hx hy)

theorem archive_concrete_spectral_propinquity_owner :
    spinorModuleDimension = 16 ∧ Fintype.card Role = 4 ∧
    ∀ C_prop : ℝ, ∀ L M : ℕ,
      propinquityPolynomialBound C_prop L + propinquityPolynomialBound C_prop M =
        C_prop * (1 / (L : ℝ) + 1 / (M : ℝ)) :=
  ⟨card_archive_fock_state, card_role, common_limit_cauchy_bound⟩

end D0.Geometry
