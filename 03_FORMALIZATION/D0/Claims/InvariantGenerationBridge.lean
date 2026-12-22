import D0.Claims.Signature31Split
import D0.Foundation.InvariantMinimal

/-!
# D0-INVARIANT-GENERATION-BRIDGE-001

The first projector averages the orbit of the literal adjacent swaps.
The second uses the graph partition. Their equality follows from connectivity
and the three fibre sizes. This is one rank-three space with two descriptions.
-/

namespace D0.Claims.InvariantGenerationBridge

open D0.Foundation

abbrev gens := InvariantMinimal.gens
abbrev step := InvariantMinimal.step
abbrev orbit := InvariantMinimal.orbit

theorem gens_length : gens.length = 30 := by decide

def P : Matrix (Fin 33) (Fin 33) ℚ :=
  Matrix.of fun i j => if j ∈ orbit i then ((orbit i).card : ℚ)⁻¹ else 0

def zoneSize : Fin 3 → ℚ := ![9, 11, 13]

def Q : Matrix (Fin 33) (Fin 33) ℚ :=
  Matrix.of fun i j => if zone31 i = zone31 j then (zoneSize (zone31 i))⁻¹ else 0

private theorem fibre_size : ∀ z : Fin 3,
    ((Finset.univ.filter fun k => zone31 k = z).card : ℚ) = zoneSize z := by decide

private theorem size_ne_zero : ∀ z, zoneSize z ≠ 0 := by decide

theorem bridge_entrywise (i j : Fin 33) : P i j = Q i j := by
  have same : j ∈ orbit i ↔ zone31 i = zone31 j := InvariantMinimal.mem_orbit_iff_zone i j
  have fibre : orbit i = Finset.univ.filter fun k => zone31 k = zone31 i := by
    ext k
    simp only [Finset.mem_filter, Finset.mem_univ, true_and]
    exact (InvariantMinimal.mem_orbit_iff_zone i k).trans eq_comm
  have size : ((orbit i).card : ℚ) = zoneSize (zone31 i) := by rw [fibre, fibre_size]
  simp only [P, Q, Matrix.of_apply, same, size]

theorem bridge_projector_eq : P = Q := Matrix.ext bridge_entrywise

theorem q_idempotent : Q * Q = Q := by
  ext i j
  rw [Matrix.mul_apply]
  have entry (k : Fin 33) : Q i k * Q k j =
      if zone31 k = zone31 i then (zoneSize (zone31 i))⁻¹ * Q i j else 0 := by
    by_cases h : zone31 k = zone31 i
    · simp [Q, h]
    · simp [Q, h, Ne.symm h]
  simp_rw [entry]
  rw [← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul, fibre_size,
      ← mul_assoc, mul_inv_cancel₀ (size_ne_zero _), one_mul]

theorem q_symmetric : Q.transpose = Q := by
  ext i j
  by_cases h : zone31 i = zone31 j
  · simp [Q, h]
  · simp [Q, h, Ne.symm h]

theorem q_trace_three : Matrix.trace Q = 3 := by
  change (∑ i, Q i i) = 3
  rw [← Finset.sum_fiberwise Finset.univ zone31]
  have one (z : Fin 3) : (∑ i : Fin 33 with zone31 i = z, Q i i) = 1 := by
    have c : ∀ i ∈ Finset.univ.filter (fun k => zone31 k = z), Q i i = (zoneSize z)⁻¹ := by
      intro i hi
      simp [Q, (Finset.mem_filter.mp hi).2]
    rw [Finset.sum_congr rfl c, Finset.sum_const, nsmul_eq_mul, fibre_size,
        mul_inv_cancel₀ (size_ne_zero _)]
  simp_rw [one]
  simp

theorem orbit_count_three : (Finset.univ.image orbit).card = 3 :=
  InvariantMinimal.orbit_count_three

theorem invariant_generation_bridge :
    P = Q ∧ Q * Q = Q ∧ Matrix.trace Q = 3 ∧ (Finset.univ.image orbit).card = 3 :=
  ⟨bridge_projector_eq, q_idempotent, q_trace_three, orbit_count_three⟩

end D0.Claims.InvariantGenerationBridge
