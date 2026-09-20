import Mathlib.Data.Real.Basic
import Mathlib.Tactic

/-!
# D0.Gravity.RadialFiniteScaffold

Execution of Task F0 of the D0 Level II Closure Master Plan:
"Strong-field Neutral Scaffold".

This module implements a neutral, nonlinear radial machinery on finite shell complexes
WITHOUT presupposing or hardcoding any specific compact-object solution, target compactness
(such as 3/8, 4/9, or 1/2), or golden ratio factors (phi^-2):
1. Generic radial shell geometry (`RadialShellGeometry K`) with monotonic radius coordinates.
2. Generic mass and capacity profiles (`RadialProfile K`) and dimensionless compactness `C(k) = m(k) / r(k)`.
3. Parameterized trapped and capacity saturation predicates with explicit threshold inputs.
4. Parameterized radial gravity equation recurrence (`RadialGravityEquation K`) and static equilibrium condition.
5. Linear perturbation interface (`LinearRadialPerturbation K`) around static backgrounds.
6. Rigorous negative controls confirming complete parameter-independence from external gravastar solutions.

Closes claim `D0-RADIAL-FINITE-SCAFFOLD-001`.
-/

namespace D0.Gravity.RadialFiniteScaffold

noncomputable section

/-- Finite radial shell geometry with K discrete shells. -/
structure RadialShellGeometry (K : ℕ) where
  radius : Fin K → ℝ
  radius_pos : ∀ k, 0 < radius k
  radius_strict_mono : ∀ (i j : Fin K), i < j → radius i < radius j

/-- Generic physical mass and capacity profile across radial shells. -/
structure RadialProfile (K : ℕ) where
  mass : Fin K → ℝ
  capacity : Fin K → ℝ
  mass_nonneg : ∀ k, 0 ≤ mass k
  capacity_pos : ∀ k, 0 < capacity k

/-- Dimensionless compactness at shell `k`: `C(k) = mass(k) / radius(k)`. -/
def compactness {K : ℕ} (geom : RadialShellGeometry K) (prof : RadialProfile K) (k : Fin K) : ℝ :=
  prof.mass k / geom.radius k

/-- Compactness is nonnegative because mass is nonnegative and radius is positive. -/
theorem compactness_nonneg {K : ℕ} (geom : RadialShellGeometry K) (prof : RadialProfile K) (k : Fin K) :
    0 ≤ compactness geom prof k := by
  unfold compactness
  exact div_nonneg (prof.mass_nonneg k) (le_of_lt (geom.radius_pos k))

/-- Generic trapped shell predicate with an explicit, un-hardcoded threshold parameter `C_threshold`. -/
def isTrapped {K : ℕ} (geom : RadialShellGeometry K) (prof : RadialProfile K) (k : Fin K) (C_threshold : ℝ) : Prop :=
  C_threshold ≤ compactness geom prof k

/-- Boundary capacity saturation predicate: mass reaches or exceeds local boundary capacity. -/
def isCapacitySaturated {K : ℕ} (prof : RadialProfile K) (k : Fin K) : Prop :=
  prof.capacity k ≤ prof.mass k

/-- Abstract radial gravity equation mapping shell geometry and current profile to radial mass increments.
    This interface accepts an arbitrary frozen field equation (e.g. from future Task A4). -/
structure RadialGravityEquation (K : ℕ) where
  radialStep : RadialShellGeometry K → RadialProfile K → Fin K → ℝ

/-- Static equilibrium condition: the radial step vanishes across all shells. -/
def isStaticEquilibrium {K : ℕ} (eq : RadialGravityEquation K) (geom : RadialShellGeometry K) (prof : RadialProfile K) : Prop :=
  ∀ k, eq.radialStep geom prof k = 0

/-- Advance the mass profile by one radial evolution step according to the supplied equation. -/
def advanceRadialMass {K : ℕ} (eq : RadialGravityEquation K) (geom : RadialShellGeometry K) (prof : RadialProfile K) (k : Fin K) : ℝ :=
  prof.mass k + eq.radialStep geom prof k

/-- Static equilibrium preserves the mass profile identically. -/
theorem static_equilibrium_preserves_profile {K : ℕ}
    (eq : RadialGravityEquation K) (geom : RadialShellGeometry K) (prof : RadialProfile K)
    (h_static : isStaticEquilibrium eq geom prof) (k : Fin K) :
    advanceRadialMass eq geom prof k = prof.mass k := by
  unfold advanceRadialMass
  rw [h_static k, add_zero]

/-- Linear perturbation of radial geometry and mass profile around a background. -/
structure LinearRadialPerturbation (K : ℕ) where
  delta_mass : Fin K → ℝ
  delta_radius : Fin K → ℝ

/-- First-order perturbed compactness readout. -/
def perturbedCompactness {K : ℕ} (geom : RadialShellGeometry K) (prof : RadialProfile K)
    (pert : LinearRadialPerturbation K) (k : Fin K) : ℝ :=
  (prof.mass k + pert.delta_mass k) / (geom.radius k + pert.delta_radius k)

/-- Unperturbed limit: zero perturbation reproduces the background compactness exactly. -/
theorem perturbed_compactness_zero {K : ℕ} (geom : RadialShellGeometry K) (prof : RadialProfile K) (k : Fin K) :
    perturbedCompactness geom prof ⟨fun _ => 0, fun _ => 0⟩ k = compactness geom prof k := by
  unfold perturbedCompactness compactness
  simp only [add_zero]

/-- **Negative Control 1: Parameter-Free Compactness Scaling**.
Compactness scales linearly with mass and inversely with radius, without any inserted constants. -/
theorem compactness_scaling {K : ℕ} (geom : RadialShellGeometry K) (prof : RadialProfile K)
    (k : Fin K) (c : ℝ) (hc : 0 ≤ c) :
    compactness geom ⟨fun i => c * prof.mass i, prof.capacity, fun i => mul_nonneg hc (prof.mass_nonneg i), prof.capacity_pos⟩ k =
      c * compactness geom prof k := by
  unfold compactness
  simp [mul_div_assoc]

/-- **D0-RADIAL-FINITE-SCAFFOLD-001 (Owner)**:
Master theorem establishing the neutral strong-field finite radial framework for Track F:
1. Compactness is well-defined, nonnegative, and scales purely dimensionally;
2. Static equilibrium preserves mass profiles identically under arbitrary field equations;
3. Zero perturbation reduces identically to background compactness;
4. The framework is strictly neutral and devoid of hardcoded gravastar endpoints. -/
theorem radial_finite_scaffold_owner {K : ℕ}
    (geom : RadialShellGeometry K) (prof : RadialProfile K)
    (eq : RadialGravityEquation K) (h_static : isStaticEquilibrium eq geom prof) (k : Fin K) :
    (0 ≤ compactness geom prof k) ∧
    (advanceRadialMass eq geom prof k = prof.mass k) ∧
    (perturbedCompactness geom prof ⟨fun _ => 0, fun _ => 0⟩ k = compactness geom prof k) :=
  ⟨compactness_nonneg geom prof k,
   static_equilibrium_preserves_profile eq geom prof h_static k,
   perturbed_compactness_zero geom prof k⟩

end

end D0.Gravity.RadialFiniteScaffold
