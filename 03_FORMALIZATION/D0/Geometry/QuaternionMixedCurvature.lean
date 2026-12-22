import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.LinearAlgebra.Matrix.Notation
import Mathlib.Data.Real.Basic
import Mathlib.Tactic
import D0.Representation.CouplingAxisReadout

/-!
# Quaternion axis identities for D0-QUATERNION-MIXED-CURVATURE-001

For the specified representation, the anticommutator reads the dot
product and the commutator reads the cross product. The latter fixes the
squared norm for any two unit coordinate axes. No space-time connection
or dynamical field equation is introduced here.
-/

namespace D0.Geometry.QuaternionMixedCurvature

open Matrix
open D0.Representation.CouplingAxisReadout

abbrev M4 := Matrix (Fin 4) (Fin 4) ℝ

/-- Cross product in $\mathbb{R}^3$. -/
def crossProduct (u v : Fin 3 → ℝ) : Fin 3 → ℝ :=
  ![u 1 * v 2 - u 2 * v 1,
    u 2 * v 0 - u 0 * v 2,
    u 0 * v 1 - u 1 * v 0]

/-- Dot product in $\mathbb{R}^3$. -/
def dotProduct (u v : Fin 3 → ℝ) : ℝ :=
  u 0 * v 0 + u 1 * v 1 + u 2 * v 2

/-- Generator matrix for a 3-vector $u \in \mathbb{R}^3$. -/
def G (u : Fin 3 → ℝ) : M4 :=
  axis (u 0) (u 1) (u 2)

/-- **D0-QUATERNION-MIXED-CURVATURE-001 (Anticommutator / Dot Identity)**:
$$G(u) G(v) + G(v) G(u) = -2 (u \cdot v) I_4.$$ -/
theorem quaternion_anticommutator_dot (u v : Fin 3 → ℝ) :
    G u * G v + G v * G u = (-2 * dotProduct u v) • (1 : M4) := by
  exact axis_anticommutator (u 0) (u 1) (u 2) (v 0) (v 1) (v 2)

/-- **D0-QUATERNION-MIXED-CURVATURE-001 (Commutator / Cross Identity)**:
$$[G(u), G(v)] = 2 G(u \times v).$$ -/
theorem quaternion_commutator_cross (u v : Fin 3 → ℝ) :
    G u * G v - G v * G u = (2 : ℝ) • G (crossProduct u v) := by
  unfold G axis crossProduct
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [Matrix.sub_apply, Matrix.smul_apply] <;>
    ring

/-- Spatial reference basis axes: $e_0 = (1,0,0), e_1 = (0,1,0), e_2 = (0,0,1)$. -/
def e (i : Fin 3) : Fin 3 → ℝ :=
  match i with
  | 0 => ![1, 0, 0]
  | 1 => ![0, 1, 0]
  | 2 => ![0, 0, 1]

def G_ref (i : Fin 3) : M4 := G (e i)

/-- Directional curvature between two spatial role axes:
$$F_{ij} := [G_i, G_j] = G_i G_j - G_j G_i.$$ -/
def directionalCurvature (i j : Fin 3) : M4 :=
  G_ref i * G_ref j - G_ref j * G_ref i

/-- Self-commutator vanishes identically: $F_{ii} = 0$. -/
theorem directional_curvature_self_zero (i : Fin 3) :
    directionalCurvature i i = 0 := by
  unfold directionalCurvature
  simp

theorem cross_e0_e1 : crossProduct (e 0) (e 1) = e 2 := by
  unfold crossProduct e
  ext k
  fin_cases k <;> simp

theorem cross_e1_e2 : crossProduct (e 1) (e 2) = e 0 := by
  unfold crossProduct e
  ext k
  fin_cases k <;> simp

theorem cross_e2_e0 : crossProduct (e 2) (e 0) = e 1 := by
  unfold crossProduct e
  ext k
  fin_cases k <;> simp

/-- The three cyclic commutators in the chosen basis. -/
theorem cross_role_curvature_01 : directionalCurvature 0 1 = (2 : ℝ) • G_ref 2 := by
  unfold directionalCurvature G_ref
  rw [quaternion_commutator_cross, cross_e0_e1]

theorem cross_role_curvature_12 : directionalCurvature 1 2 = (2 : ℝ) • G_ref 0 := by
  unfold directionalCurvature G_ref
  rw [quaternion_commutator_cross, cross_e1_e2]

theorem cross_role_curvature_20 : directionalCurvature 2 0 = (2 : ℝ) • G_ref 1 := by
  unfold directionalCurvature G_ref
  rw [quaternion_commutator_cross, cross_e2_e0]

/-- Frobenius norm squared of a matrix: $\operatorname{Tr}(M^\top M)$. -/
def frobeniusNormSq (M : M4) : ℝ :=
  Matrix.trace (M.transpose * M)

/-- Frobenius norm squared of zero matrix is 0. -/
theorem frobenius_zero : frobeniusNormSq (0 : M4) = 0 := by
  unfold frobeniusNormSq Matrix.trace
  simp

theorem frobenius_scaled_generator (a : ℝ) (u : Fin 3 → ℝ) :
    frobeniusNormSq (a • G u) = 4 * a^2 * dotProduct u u := by
  simp [frobeniusNormSq, G, axis, dotProduct, Matrix.trace,
    Matrix.mul_apply, Matrix.transpose_apply, Fin.sum_univ_four]
  ring

theorem frobenius_ref_generator (i : Fin 3) : frobeniusNormSq (G_ref i) = 4 := by
  have h := frobenius_scaled_generator 1 (e i)
  fin_cases i <;> simpa [G_ref, e, dotProduct] using h

theorem frobenius_G_ref_0 : frobeniusNormSq (G_ref 0) = 4 := frobenius_ref_generator 0
theorem frobenius_G_ref_1 : frobeniusNormSq (G_ref 1) = 4 := frobenius_ref_generator 1
theorem frobenius_G_ref_2 : frobeniusNormSq (G_ref 2) = 4 := frobenius_ref_generator 2

/-- D0-QUATERNION-CROSS-ROLE-COMMUTATOR-ALGEBRA-001, including reverse order. -/
theorem curvature_norm (i j : Fin 3) :
    frobeniusNormSq (directionalCurvature i j) = if i = j then 0 else 16 := by
  rw [directionalCurvature, G_ref, G_ref, quaternion_commutator_cross,
    frobenius_scaled_generator]
  fin_cases i <;> fin_cases j <;> norm_num [dotProduct, crossProduct, e, Matrix.cons_val_two]

theorem cross_role_frobenius_magnitude :
    frobeniusNormSq (directionalCurvature 0 1) = 16 ∧
    frobeniusNormSq (directionalCurvature 1 2) = 16 ∧
    frobeniusNormSq (directionalCurvature 2 0) = 16 := by
  simp only [curvature_norm, if_neg (show (0:Fin 3) ≠ 1 by decide),
    if_neg (show (1:Fin 3) ≠ 2 by decide), if_neg (show (2:Fin 3) ≠ 0 by decide),
    and_self]

theorem cross_role_nonzero {i j : Fin 3} (h : i ≠ j) : directionalCurvature i j ≠ 0 := by
  intro he
  have hn := curvature_norm i j
  rw [he, frobenius_zero, if_neg h] at hn
  norm_num at hn

theorem cross_role_curvature_01_nonzero : directionalCurvature 0 1 ≠ 0 :=
  cross_role_nonzero (by decide)

theorem cross_role_curvature_12_nonzero : directionalCurvature 1 2 ≠ 0 :=
  cross_role_nonzero (by decide)

theorem cross_role_curvature_20_nonzero : directionalCurvature 2 0 ≠ 0 :=
  cross_role_nonzero (by decide)

end D0.Geometry.QuaternionMixedCurvature
