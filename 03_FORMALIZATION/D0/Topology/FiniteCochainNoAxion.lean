import D0.Topology.GradedIncidenceComplex

/-!
# Exact densities and face weights

An edge coboundary has zero pairing with precisely those face weights in
the left kernel of d₁ (when quantified over all edge inputs). The identity
d₁d₀ = 0 does not put an arbitrary weight in that kernel. These statements
concern finite cochains, with no assumption on a particle or winding field.
-/

open scoped BigOperators

namespace D0.Topology

structure TopologicalDensity (C : GradedCellComplex) where
  carrier : C.F → ℝ
  is_exact : ∃ B : C.E → ℝ, carrier = d1 C B

theorem finite_d_d_zero (C : GradedCellComplex) :
    ∀ A : C.V → ℝ, ∀ f : C.F, d1 C (d0 C A) f = 0 :=
  discrete_exact_bianchi C

/-- Testing edge basis vectors is sufficient and necessary. -/
theorem theta_annihilates_exact_iff (C : GradedCellComplex) (θ : C.F → ℝ) :
    (∀ B : C.E → ℝ, ∑ f, d1 C B f * θ f = 0) ↔
    ∀ e, ∑ f, C.boundary2 f e * θ f = 0 := by
  constructor
  · classical
    intro h e
    simpa [d1] using h (fun i => if i = e then 1 else 0)
  · intro h B
    simp only [d1, Finset.sum_mul]
    rw [Finset.sum_comm]
    refine Finset.sum_eq_zero fun e _ => ?_
    simp_rw [mul_right_comm (C.boundary2 _ e) (B e), ← Finset.sum_mul, h e, zero_mul]

theorem finite_cochain_exact_topological_density_annihilates_theta_core
    (C : GradedCellComplex) (ρ : TopologicalDensity C) (θ : C.F → ℝ)
    (h : ∀ e, ∑ f, C.boundary2 f e * θ f = 0) :
    ∑ f, ρ.carrier f * θ f = 0 := by
  obtain ⟨B, hB⟩ := ρ.is_exact
  rw [hB]
  exact (theta_annihilates_exact_iff C θ).mpr h B

end D0.Topology
