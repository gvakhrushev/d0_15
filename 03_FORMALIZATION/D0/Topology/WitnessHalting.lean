import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Tactic
import D0.Core.FiniteTypes

/-!
# D0-IM-004 — what a uniform cyclic average retains

The eight shifts make every diagonal emission scalar. They preserve the
one-step shift as well. Thus shift invariance alone gives neither a scalar
output nor a physical halt rule (Book 01 §01.24).
-/

namespace D0.Topology

open scoped BigOperators
open Matrix

/-- Trace-emission operator `F = diag(1,2,…,8)` over `ℚ` (slot `i` emits `i+1`). -/
def emissionDiag : Matrix (Fin 8) (Fin 8) ℚ := Matrix.diagonal (fun i => (i : ℚ) + 1)

/-- Cyclic shift-by-`k` permutation matrix `P_k[a,b] = 1 ⇔ a = b + k` (addition mod 8). -/
def shiftMat (k : Fin 8) : Matrix (Fin 8) (Fin 8) ℚ :=
  Matrix.of (fun a b => if a = b + k then (1 : ℚ) else 0)

/-- The orbit average of `F` over the cyclic group: `E = (1/8) Σ_k P_k F P_kᵀ`. -/
def orbitAverage : Matrix (Fin 8) (Fin 8) ℚ :=
  (1 / 8 : ℚ) • ∑ k : Fin 8, shiftMat k * emissionDiag * (shiftMat k)ᵀ

/-- The 8 signed roles `Ω₈` number `8` (the cycle length), reusing `D0.Core.FiniteTypes`. -/
theorem signed_roles_card : Fintype.card Omega8 = 8 := card_omega8

/-- The total trace emission `1+2+…+8 = 36`. -/
theorem emission_total : ∑ i : Fin 8, ((i : ℚ) + 1) = 36 := by
  norm_num [Fin.sum_univ_succ]

/-- The orbit-averaged emission per slot is `36/8 = 9/2`. -/
theorem orbit_averaged_emission : (∑ i : Fin 8, ((i : ℚ) + 1)) / 8 = 9 / 2 := by
  rw [emission_total]; norm_num

theorem conjugate_shift (M : Matrix (Fin 8) (Fin 8) ℚ) (k i j : Fin 8) :
    (shiftMat k * M * (shiftMat k)ᵀ) i j = M (i - k) (j - k) := by
  rw [Matrix.mul_apply, Finset.sum_eq_single (j - k)]
  · simp only [Matrix.transpose_apply, shiftMat, Matrix.of_apply, sub_add_cancel, if_true, mul_one]
    rw [Matrix.mul_apply, Finset.sum_eq_single (i - k)]
    · simp [sub_add_cancel]
    · intro a _ ha
      simp [Ne.symm ha, ← sub_eq_iff_eq_add]
    · simp
  · intro a _ ha
    simp [shiftMat, Ne.symm ha, ← sub_eq_iff_eq_add]
  · simp

theorem diagonal_average (f : Fin 8 → ℚ) :
    (1 / 8 : ℚ) • (∑ k : Fin 8, shiftMat k * diagonal f * (shiftMat k)ᵀ) =
      ((∑ i, f i) / 8) • (1 : Matrix (Fin 8) (Fin 8) ℚ) := by
  ext i j
  simp only [smul_apply, smul_eq_mul, Matrix.sum_apply, conjugate_shift, diagonal_apply,
    sub_left_inj, Matrix.one_apply]
  by_cases h : i = j
  · subst j
    simp only [if_true, mul_one]
    rw [show (∑ k : Fin 8, f (i - k)) = ∑ k, f k from (Equiv.subLeft i).sum_comp f]
    ring
  · simp [h]

theorem orbit_average_is_scalar :
    orbitAverage = (9 / 2 : ℚ) • (1 : Matrix (Fin 8) (Fin 8) ℚ) := by
  rw [orbitAverage, emissionDiag, diagonal_average, orbit_averaged_emission]

theorem orbit_average_shift_invariant :
    ∀ k : Fin 8, shiftMat k * orbitAverage * (shiftMat k)ᵀ = orbitAverage := by
  intro k
  ext i j
  rw [conjugate_shift]
  simp [orbit_average_is_scalar, Matrix.one_apply]

/-- A surviving off-diagonal entry prevents scalarity. -/
theorem shift_fixed_nonscalar :
    (∀ k, shiftMat k * shiftMat 1 * (shiftMat k)ᵀ = shiftMat 1) ∧
    ∀ c : ℚ, shiftMat 1 ≠ c • (1 : Matrix (Fin 8) (Fin 8) ℚ) := by
  constructor
  · intro k
    ext i j
    rw [conjugate_shift]
    have h : i - k = j - k + 1 ↔ i = j + 1 := by
      rw [show j - k + 1 = j + 1 - k by abel, sub_left_inj]
    simp [shiftMat, h]
  · intro c heq
    have h := congrArg (fun M => M 1 0) heq
    norm_num [shiftMat, Matrix.one_apply] at h

theorem witness_halting_cert :
    Fintype.card Omega8 = 8 ∧
    (∑ i : Fin 8, ((i : ℚ) + 1)) / 8 = 9 / 2 ∧
    orbitAverage = (9 / 2 : ℚ) • (1 : Matrix (Fin 8) (Fin 8) ℚ) ∧
    (∀ k : Fin 8, shiftMat k * orbitAverage * (shiftMat k)ᵀ = orbitAverage) :=
  ⟨signed_roles_card, orbit_averaged_emission, orbit_average_is_scalar,
   orbit_average_shift_invariant⟩

end D0.Topology
