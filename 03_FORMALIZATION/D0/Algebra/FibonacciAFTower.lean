import D0.Geometry.FibonacciBratteliRefinement
import D0.VNext.PerronGNSTower

/-!
# Finite Fibonacci AF data

The public names used by the carrier comparisons refer to a single path recurrence
and the same trace identities as the refinement modules. Book 02 §02.15 distinguishes
algebra dimensions, word spaces and the GNS trace form. The limit and residue
interpretations require separate arguments.
-/

namespace D0.Algebra.FibonacciAFTower

open Matrix D0

def Mphi : Matrix (Fin 2) (Fin 2) ℤ := Geometry.FibonacciBratteliRefinement.Mphi

/-- Words ending at each of the two vertices, starting from one path per vertex. -/
def pathCount : ℕ → ℕ × ℕ
  | 0 => (1, 1)
  | n + 1 => ((pathCount n).1 + (pathCount n).2, (pathCount n).1)

/-- The two full matrix blocks contribute their squared sizes. -/
def dimA (n : ℕ) : ℕ := (pathCount n).1 ^ 2 + (pathCount n).2 ^ 2

theorem af_dimensions_initial :
    dimA 0 = 2 ∧ dimA 1 = 5 ∧ dimA 2 = 13 ∧ dimA 3 = 34 ∧ dimA 4 = 89 := by decide

theorem two_step_bratteli_matrix : Mphi * Mphi = !![2, 1; 1, 1] := by decide

theorem af_dimensions_strictly_increasing :
    dimA 0 < dimA 1 ∧ dimA 1 < dimA 2 ∧ dimA 2 < dimA 3 ∧ dimA 3 < dimA 4 := by decide

theorem phi_ne_zero : phi ≠ 0 := VNext.PerronGNSTower.phi_ne_zero

theorem perron_eigenvalue_relation : phi * phi = phi + 1 :=
  VNext.PerronGNSTower.perron_eigenvalue_relation

theorem perron_trace_consistency :
    1 + phi⁻¹ = phi ∧ phi⁻¹ * phi = 1 :=
  VNext.PerronGNSTower.perron_trace_compatible_with_refinement

theorem gns_refinement_isometry {A B : Type*} [Mul A] [Mul B] [Star A] [Star B]
    (tauA : A → ℝ) (tauB : B → ℝ) (iota : A → B)
    (hmul : ∀ x y : A, iota (x * y) = iota x * iota y)
    (hstar : ∀ x : A, iota (star x) = star (iota x))
    (htr : ∀ a : A, tauB (iota a) = tauA a) :
    ∀ x y : A, tauB (star (iota y) * iota x) = tauA (star y * x) :=
  VNext.PerronGNSTower.gns_refinement_isometry tauA tauB iota hmul hstar htr

/-- `D0-FIBONACCI-AF-TOWER-OWNER-001` packages three finite checks. -/
theorem fibonacci_af_tower_owner :
    (dimA 0 = 2 ∧ dimA 1 = 5 ∧ dimA 2 = 13 ∧ dimA 3 = 34 ∧ dimA 4 = 89) ∧
    (1 + phi⁻¹ = phi ∧ phi⁻¹ * phi = 1) ∧
    (Mphi * Mphi = !![2, 1; 1, 1]) :=
  ⟨af_dimensions_initial, perron_trace_consistency, two_step_bratteli_matrix⟩

end D0.Algebra.FibonacciAFTower
