import Mathlib.Data.Matrix.Basic
import Mathlib.Tactic
import D0.Core.Phi

set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

/-!
# D0-VNEXT-AF-GNS-ISOMETRY-OWNER-001

The scalar Perron identities and preservation of the trace form are separate.
The latter requires a supplied map preserving products, adjoints and the trace.
Positivity and completion are additional inputs for a Hilbert representation.
-/

namespace D0.VNext.PerronGNSTower

open Matrix D0

/-- A trace-preserving star homomorphism preserves the trace form. -/
theorem gns_refinement_isometry {A B : Type*} [Mul A] [Mul B] [Star A] [Star B]
    (tauA : A → ℝ) (tauB : B → ℝ) (iota : A → B)
    (hmul : ∀ x y : A, iota (x * y) = iota x * iota y)
    (hstar : ∀ x : A, iota (star x) = star (iota x))
    (htr : ∀ a : A, tauB (iota a) = tauA a) :
    ∀ x y : A, tauB (star (iota y) * iota x) = tauA (star y * x) := by
  intro x y
  rw [← hstar, ← hmul, htr]

theorem phi_ne_zero : phi ≠ 0 := ne_of_gt (by unfold phi; positivity)

/-- **The Perron eigenvalue relation** `M_φ v = φ v` for `v = (φ,1)`, i.e. its content `φ·φ = φ + 1`. -/
theorem perron_eigenvalue_relation : phi * phi = phi + 1 := by
  rw [← pow_two]; exact phi_sq

/-- **The Perron trace is refinement-compatible**: the trace vectors `t_N = (φ,1)`, `t_{N+1} = φ⁻¹(φ,1)`
satisfy `M_φ t_{N+1} = t_N`, which reduces to the scalar identities `1 + φ⁻¹ = φ` (top component) and
`φ⁻¹·φ = 1` (bottom component). Hence `τ_{N+1} ∘ ι_N = τ_N`. -/
theorem perron_trace_compatible_with_refinement :
    1 + phi⁻¹ = phi ∧ phi⁻¹ * phi = 1 := by
  refine ⟨?_, inv_mul_cancel₀ phi_ne_zero⟩
  rw [phi_inv_eq_primitiveRoot]
  unfold phi primitiveRoot
  ring

/-- Perron identities and conditional preservation of the trace form. -/
theorem perron_gns_tower_owner :
    (1 + phi⁻¹ = phi ∧ phi⁻¹ * phi = 1)
      ∧ (∀ {A B : Type} [inst : Mul A] [inst2 : Mul B] [inst3 : Star A] [inst4 : Star B]
          (tauA : A → ℝ) (tauB : B → ℝ) (iota : A → B),
          (∀ x y : A, iota (x * y) = iota x * iota y) →
          (∀ x : A, iota (star x) = star (iota x)) →
          (∀ a : A, tauB (iota a) = tauA a) →
          ∀ x y : A, tauB (star (iota y) * iota x) = tauA (star y * x)) := by
  refine ⟨perron_trace_compatible_with_refinement, ?_⟩
  intro A B _ _ _ _ tauA tauB iota hmul hstar htr
  exact gns_refinement_isometry tauA tauB iota hmul hstar htr

end D0.VNext.PerronGNSTower
