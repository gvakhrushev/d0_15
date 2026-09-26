import Mathlib.Data.Real.Basic
import Mathlib.Data.Fintype.Basic
import Mathlib.Data.Fintype.Card
import Mathlib.Data.Fin.VecNotation
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace D0.Geometry

/-- The three nonzero L=2 checkerboard characters supplied by the exact
certificate.  The full momentum-sector enumeration remains in that
certificate; this type records exactly those three sectors. -/
inductive A4DCheckerboardSector where
  | timeSpace1
  | timeSpace2
  | space12
  deriving DecidableEq

instance : Fintype A4DCheckerboardSector where
  elems := {.timeSpace1, .timeSpace2, .space12}
  complete := by
    intro sector
    cases sector <;> simp

/-- Sign character attached to each listed checkerboard sector. -/
def a4dCheckerboardCharacter (sector : A4DCheckerboardSector) : Fin 4 → ℤ :=
  match sector with
  | .timeSpace1 => fun i => if i.val = 0 || i.val = 1 then -1 else 1
  | .timeSpace2 => fun i => if i.val = 0 || i.val = 2 then -1 else 1
  | .space12 => fun i => if i.val = 0 then -1 else if i.val = 3 then -1 else 1

theorem a4dCheckerboardSector_card :
    Fintype.card A4DCheckerboardSector = 3 := by
  decide

theorem a4dCheckerboardCharacter_timeSpace1 :
    a4dCheckerboardCharacter .timeSpace1 = ![-1, -1, 1, 1] := by
  funext i
  fin_cases i <;> rfl

theorem a4dCheckerboardCharacter_timeSpace2 :
    a4dCheckerboardCharacter .timeSpace2 = ![-1, 1, -1, 1] := by
  funext i
  fin_cases i <;> rfl

theorem a4dCheckerboardCharacter_space12 :
    a4dCheckerboardCharacter .space12 = ![-1, 1, 1, -1] := by
  funext i
  fin_cases i <;> rfl

/-- Exact rational coefficient table for the certificate's projected cubic
obstruction in the typed physical basis (u,v).  Rows and columns index u,v.
The table is the formal witness; reconstruction from the original 40
variables is the finite enumeration retained in the exact Python checker. -/
def a4dCheckerboardObstructionCoefficient
    (_sector : A4DCheckerboardSector) (i j : Fin 2) : ℚ :=
  if i = j then -(32 : ℚ) / 3 else 0

theorem a4dCheckerboardObstructionCoefficient_diag
    (sector : A4DCheckerboardSector) (i : Fin 2) :
    a4dCheckerboardObstructionCoefficient sector i i = -(32 : ℚ) / 3 := by
  simp [a4dCheckerboardObstructionCoefficient]

theorem a4dCheckerboardObstructionCoefficient_offdiag
    (sector : A4DCheckerboardSector) (i j : Fin 2) (h : i ≠ j) :
    a4dCheckerboardObstructionCoefficient sector i j = 0 := by
  simp [a4dCheckerboardObstructionCoefficient, h]

/-- Quadratic form obtained by evaluating the typed exact coefficient table
on coordinates a,b in the certificate's physical basis. -/
def a4dCheckerboardObstruction
    (sector : A4DCheckerboardSector) (a b : ℝ) : ℝ :=
  a * (a4dCheckerboardObstructionCoefficient sector 0 0 : ℝ) * a +
  a * (a4dCheckerboardObstructionCoefficient sector 0 1 : ℝ) * b +
  b * (a4dCheckerboardObstructionCoefficient sector 1 0 : ℝ) * a +
  b * (a4dCheckerboardObstructionCoefficient sector 1 1 : ℝ) * b

theorem a4dCheckerboardObstruction_eq
    (sector : A4DCheckerboardSector) (a b : ℝ) :
    a4dCheckerboardObstruction sector a b =
      (-(32 : ℝ) / 3) * (a ^ 2 + b ^ 2) := by
  simp [a4dCheckerboardObstruction, a4dCheckerboardObstructionCoefficient]
  ring

/-- On each of the three recorded sectors, the projected obstruction
vanishes exactly at the zero vector of the physical two-plane. -/
theorem a4dCheckerboardObstruction_eq_zero_iff
    (sector : A4DCheckerboardSector) (a b : ℝ) :
    a4dCheckerboardObstruction sector a b = 0 ↔ a = 0 ∧ b = 0 := by
  rw [a4dCheckerboardObstruction_eq]
  constructor
  · intro h
    have hsquares : a ^ 2 + b ^ 2 = 0 := by
      nlinarith
    have ha2 : a ^ 2 = 0 := by
      nlinarith [sq_nonneg a, sq_nonneg b]
    have hb2 : b ^ 2 = 0 := by
      nlinarith [sq_nonneg a, sq_nonneg b]
    exact ⟨(sq_eq_zero_iff).mp ha2, (sq_eq_zero_iff).mp hb2⟩
  · rintro ⟨rfl, rfl⟩
    simp

end D0.Geometry
