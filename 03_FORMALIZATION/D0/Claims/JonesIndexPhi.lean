import D0.Core.Phi
import D0.NumberTheory.JonesSlotSelector

/-!
# D0-JONES-INDEX-PHI-001 — exact arithmetic at n = 5

The trigonometric identity uses `Real.cos_pi_div_five` through
`jonesSlot_five`. The subfactor interpretation requires ASSUMP-JONES-INDEX.
-/

namespace D0.Claims

open D0

/-- The n=5 Jones index value `(3+√5)/2` equals `φ²` (exact; reuses `D0.Core.Phi`). -/
theorem jones_index_n5_value : (3 + Real.sqrt 5) / 2 = phi ^ 2 := by
  unfold phi
  nlinarith [sqrt_five_sq, Real.sqrt_nonneg 5]

/-- The Fibonacci quantum dimension `d_τ = φ` satisfies the fusion relation `d_τ² = d_τ + 1`
(`τ⊗τ = 1 ⊕ τ`). This is exactly `phi_sq`. -/
theorem fib_quantum_dim_fusion : phi ^ 2 = phi + 1 := phi_sq

/-- So the n=5 Jones index value is `φ + 1 = (3+√5)/2`. -/
theorem jones_index_n5_eq_phi_add_one : (3 + Real.sqrt 5) / 2 = phi + 1 := by
  rw [jones_index_n5_value]; exact phi_sq

theorem jones_slot_five_value : D0.NumberTheory.jonesSlot 5 = phi ^ 2 :=
  D0.NumberTheory.jonesSlot_five.trans jones_index_n5_value

theorem jones_index_phi :
    (3 + Real.sqrt 5) / 2 = phi ^ 2 ∧ phi ^ 2 = phi + 1 :=
  ⟨jones_index_n5_value, phi_sq⟩

end D0.Claims
