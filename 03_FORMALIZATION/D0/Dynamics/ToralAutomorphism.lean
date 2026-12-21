import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Tactic

namespace D0.Dynamics

open Matrix
open scoped BigOperators

/-- Two-state carrier for the finite D0 time-transition operator. -/
abbrev TimeIx := Fin 2

/-- Integer 2 by 2 matrix carrier for the D0 time-transition operator. -/
abbrev ZMat2 := Matrix TimeIx TimeIx Int

/-- Fundamental D0 time-transition operator. -/
def T : ZMat2 := !![0, 1; 1, -1]

theorem trace_T1 : Matrix.trace T = -1 := by
  decide

theorem det_T : Matrix.det T = -1 := by
  decide

theorem det_T_pow (n : Nat) :
    Matrix.det (T ^ n) = (-1 : Int) ^ n := by
  rw [Matrix.det_pow, det_T]

theorem neg_one_pow_square (n : Nat) :
    ((-1 : Int) ^ n) * ((-1 : Int) ^ n) = 1 := by
  induction n with
  | zero => norm_num
  | succ n ih => simp [pow_succ, ih]

/-- Determinant-square form of finite toral volume conservation. -/
theorem toral_volume_conservation_square (n : Nat) :
    Matrix.det (T ^ n) * Matrix.det (T ^ n) = 1 := by
  rw [det_T_pow]
  exact neg_one_pow_square n

/-- Unsigned Lucas numbers in integer form. -/
def lucas : Nat -> Int
  | 0 => 2
  | 1 => 1
  | n + 2 => lucas (n + 1) + lucas n

/-- Signed Lucas trace associated with the D0 time-transition operator. -/
def signedLucasTrace (n : Nat) : Int :=
  (-1 : Int) ^ n * lucas n

theorem signedLucasTrace_recurrence (n : Nat) :
    signedLucasTrace (n + 2) =
      signedLucasTrace n - signedLucasTrace (n + 1) := by
  unfold signedLucasTrace
  change
    (-1 : Int) ^ (n + 2) * (lucas (n + 1) + lucas n) =
      (-1 : Int) ^ n * lucas n -
        (-1 : Int) ^ (n + 1) * lucas (n + 1)
  have hp2 : (-1 : Int) ^ (n + 2) = (-1 : Int) ^ n := by
    calc
      (-1 : Int) ^ (n + 2) =
          (-1 : Int) ^ n * (-1 : Int) ^ 2 := by rw [pow_add]
      _ = (-1 : Int) ^ n := by norm_num
  have hp1 : (-1 : Int) ^ (n + 1) = -((-1 : Int) ^ n) := by
    rw [pow_succ]
    ring
  rw [hp2, hp1]
  ring

/-- Cayley-Hamilton relation for the finite time-transition matrix. -/
theorem T_squared_eq_identity_minus_T :
    T ^ 2 = 1 - T := by
  decide

theorem T_charpoly_quadratic_relation :
    T ^ 2 + T - 1 = 0 := by
  rw [T_squared_eq_identity_minus_T, sub_add_cancel, sub_self]

theorem T_pow_recurrence (n : Nat) :
    T ^ (n + 2) = T ^ n - T ^ (n + 1) := by
  calc
    T ^ (n + 2) = T ^ n * T ^ 2 := by rw [pow_add]
    _ = T ^ n * (1 - T) := by rw [T_squared_eq_identity_minus_T]
    _ = T ^ n * 1 - T ^ n * T := by rw [mul_sub]
    _ = T ^ n - T ^ (n + 1) := by rw [mul_one, pow_succ]

theorem trace_recurrence (n : Nat) :
    Matrix.trace (T ^ (n + 2)) =
      Matrix.trace (T ^ n) - Matrix.trace (T ^ (n + 1)) := by
  rw [T_pow_recurrence, Matrix.trace_sub]

theorem trace_T0 :
    Matrix.trace (T ^ 0) = 2 := by
  decide

theorem signedLucasTrace_zero :
    signedLucasTrace 0 = 2 := by
  decide

theorem signedLucasTrace_one :
    signedLucasTrace 1 = -1 := by
  decide

theorem trace_T_pow_eq_signed_lucas (n : Nat) :
    Matrix.trace (T ^ n) = signedLucasTrace n := by
  induction n using Nat.twoStepInduction with
  | zero => exact trace_T0.trans signedLucasTrace_zero.symm
  | one => rw [pow_one, trace_T1, signedLucasTrace_one]
  | more n ih₀ ih₁ => rw [trace_recurrence, ih₀, ih₁, signedLucasTrace_recurrence]

theorem trace_T2 : Matrix.trace (T ^ 2) = 3 := by
  rw [trace_T_pow_eq_signed_lucas]
  decide

theorem trace_T3 : Matrix.trace (T ^ 3) = -4 := by
  rw [trace_T_pow_eq_signed_lucas]
  decide

theorem trace_T4 : Matrix.trace (T ^ 4) = 7 := by
  rw [trace_T_pow_eq_signed_lucas]
  decide

theorem trace_T5 : Matrix.trace (T ^ 5) = -11 := by
  rw [trace_T_pow_eq_signed_lucas]
  decide

theorem trace_T6 : Matrix.trace (T ^ 6) = 18 := by
  rw [trace_T_pow_eq_signed_lucas]
  decide

theorem trace_evolution_unfolds_d0_geometry :
    Matrix.trace (T ^ 2) = 3 /\
    Matrix.trace (T ^ 3) = -4 /\
    Matrix.trace (T ^ 5) = -11 := by
  exact And.intro trace_T2 (And.intro trace_T3 trace_T5)

/-- Nonnegativity and monotonicity away from the exceptional step L₀ > L₁. -/
theorem lucas_nonnegative : ∀ n, 0 ≤ lucas n :=
  Nat.twoStepInduction (by decide) (by decide) (fun _ h₀ h₁ => add_nonneg h₁ h₀)

theorem lucas_mono_from_one {m n : ℕ} (hm : 1 ≤ m) (hmn : m ≤ n) :
    lucas m ≤ lucas n := by
  induction n, hmn using Nat.le_induction with
  | base => exact le_rfl
  | succ n hn ih =>
    obtain ⟨k, rfl⟩ : ∃ k, n = k + 1 := ⟨n - 1, by omega⟩
    exact ih.trans (le_add_of_nonneg_right (lucas_nonnegative k))

end D0.Dynamics
