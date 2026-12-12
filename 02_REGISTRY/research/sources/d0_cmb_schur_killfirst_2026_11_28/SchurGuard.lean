import Mathlib.Tactic
import D0.Cosmology.FiedlerActiveSectorDisjointness

/-!
A scoped consequence of the registered scene Laplacian, Reynolds projector,
and Fiedler projector: no Q-to-Fiedler coupling is produced by qI + L.
This does not rule out a different, independently derived operator.
-/
namespace CMBFiedlerSchurGuard

open D0.Claims.InvariantGenerationBridge
open D0.Cosmology.FiedlerProjectorOperator
open D0.Cosmology.FiedlerActiveSectorDisjointness

set_option maxRecDepth 8192
set_option maxHeartbeats 12000000

abbrev M := Matrix (Fin 33) (Fin 33) ℚ

theorem q_laplacian_fiedler_zero : Q * Lq * PiF = 0 := by
  rw [Matrix.mul_assoc, Lq_mul_PiF, Matrix.mul_smul, Q_mul_PiF_eq_zero, smul_zero]

theorem q_shifted_laplacian_fiedler_zero (q : ℚ) :
    Q * (q • (1 : M) + Lq) * PiF = 0 := by
  rw [Matrix.mul_assoc, Matrix.add_mul, Matrix.smul_mul, Matrix.one_mul,
      Lq_mul_PiF, Matrix.mul_add, Matrix.mul_smul, Matrix.mul_smul,
      Q_mul_PiF_eq_zero]
  simp


/-- Every nonnegative integer power preserves the Fiedler eigenspace. -/
theorem lap_power_fiedler (n : ℕ) :
    Lq ^ n * PiF = ((20 : ℚ) ^ n) • PiF := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [pow_succ', Matrix.mul_assoc, ih, Matrix.mul_smul, Lq_mul_PiF, smul_smul, pow_succ']
    rw [mul_comm]

theorem q_lap_power_fiedler_zero (n : ℕ) : Q * (Lq ^ n) * PiF = 0 := by
  rw [Matrix.mul_assoc, lap_power_fiedler, Matrix.mul_smul, Q_mul_PiF_eq_zero, smul_zero]

/-- Every finite polynomial in L has zero visible/Fiedler cross-block. -/
theorem q_lap_polynomial_fiedler_zero (s : Finset ℕ) (a : ℕ → ℚ) :
    Q * (∑ n ∈ s, a n • Lq ^ n) * PiF = 0 := by
  rw [Finset.mul_sum, Finset.sum_mul]
  apply Finset.sum_eq_zero
  intro n hn
  rw [Matrix.mul_smul, Matrix.smul_mul, q_lap_power_fiedler_zero, smul_zero]

/-- The original Laplacian is symmetric on the declared finite carrier. -/
theorem laplacian_transpose : Lq.transpose = Lq := by
  have hadj (i j : Fin 33) : D0.Cosmology.Adj j i = D0.Cosmology.Adj i j := by
    by_cases h : j ≠ i ∧ D0.Cosmology.lbl j ≠ D0.Cosmology.lbl i
    · have h' : i ≠ j ∧ D0.Cosmology.lbl i ≠ D0.Cosmology.lbl j :=
        ⟨Ne.symm h.1, Ne.symm h.2⟩
      simp only [D0.Cosmology.Adj, if_pos h, if_pos h']
    · have h' : ¬ (i ≠ j ∧ D0.Cosmology.lbl i ≠ D0.Cosmology.lbl j) :=
        fun hp => h ⟨Ne.symm hp.1, Ne.symm hp.2⟩
      simp only [D0.Cosmology.Adj, if_neg h, if_neg h']
  ext i j
  simp only [Lq, D0.Cosmology.Lap, Matrix.transpose_apply, Matrix.of_apply]
  by_cases h : j = i
  · subst j
    rfl
  · have h' : i ≠ j := Ne.symm h
    rw [if_neg h, if_neg h', hadj]

theorem fiedler_laplacian : PiF * Lq = (20 : ℚ) • PiF := by
  have h := congrArg Matrix.transpose Lq_mul_PiF
  simpa [Matrix.transpose_mul, PiF_transpose, laplacian_transpose] using h


theorem fiedler_lap_power (n : ℕ) :
    PiF * (Lq ^ n) = ((20 : ℚ) ^ n) • PiF := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [pow_succ, ← Matrix.mul_assoc, ih, Matrix.smul_mul,
      fiedler_laplacian, smul_smul, pow_succ]

theorem fiedler_lap_power_q_zero (n : ℕ) : PiF * (Lq ^ n) * Q = 0 := by
  rw [fiedler_lap_power, Matrix.smul_mul, PiF_mul_Q_eq_zero, smul_zero]

theorem fiedler_lap_polynomial_q_zero (s : Finset ℕ) (a : ℕ → ℚ) :
    PiF * (∑ n ∈ s, a n • Lq ^ n) * Q = 0 := by
  rw [Finset.mul_sum, Finset.sum_mul]
  apply Finset.sum_eq_zero
  intro n hn
  rw [Matrix.mul_smul, Matrix.smul_mul, fiedler_lap_power_q_zero, smul_zero]

theorem fiedler_shifted_laplacian_q_zero (q : ℚ) :
    PiF * (q • (1 : M) + Lq) * Q = 0 := by
  rw [Matrix.mul_add, Matrix.mul_smul, Matrix.mul_one, fiedler_laplacian,
      Matrix.add_mul, Matrix.smul_mul, Matrix.smul_mul, PiF_mul_Q_eq_zero]
  simp

/-- A concrete symmetry-breaking test operator, not an asserted D0 input. -/
def testPotential : M := Matrix.single 20 20 1

theorem perturbation_cross_entry : (Q * testPotential * PiF) 20 20 = 12 / 169 := by
  classical
  have hm (A B : M) : (A * testPotential * B) 20 20 = A 20 20 * B 20 20 := by
    rw [Matrix.mul_apply, Finset.sum_eq_single 20]
    · simp [Matrix.mul_apply, testPotential, Matrix.single_apply]
    · intro b _ hb
      simp [Matrix.mul_apply, testPotential, Ne.symm hb]
    · simp
  rw [hm]
  have hq : Q 20 20 = 1 / 13 := by
    norm_num [Q, zoneSize, D0.Claims.zone31, Matrix.cons_val_two, Matrix.vecHead, Matrix.vecTail]
  have hf : PiF 20 20 = 12 / 13 := by
    norm_num [PiF, inPart13]
  rw [hq, hf]
  norm_num

theorem perturbation_cross_nonzero : Q * testPotential * PiF ≠ 0 := by
  intro h
  have h20 := congrFun (congrFun h 20) 20
  rw [perturbation_cross_entry] at h20
  norm_num at h20

end CMBFiedlerSchurGuard

#print axioms CMBFiedlerSchurGuard.q_shifted_laplacian_fiedler_zero
#print axioms CMBFiedlerSchurGuard.fiedler_shifted_laplacian_q_zero
#print axioms CMBFiedlerSchurGuard.q_lap_polynomial_fiedler_zero
#print axioms CMBFiedlerSchurGuard.fiedler_lap_polynomial_q_zero
#print axioms CMBFiedlerSchurGuard.perturbation_cross_nonzero
