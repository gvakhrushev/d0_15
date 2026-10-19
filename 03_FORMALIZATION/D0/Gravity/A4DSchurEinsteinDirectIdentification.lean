import Mathlib.Algebra.MvPolynomial.PDeriv
import Mathlib.Data.Matrix.Basic
import Mathlib.Tactic

/-!
# Direct Schur–Einstein identification

This standalone finite-symbol owner formalizes the exact flat comparison recorded
in merged PR #273.  The Schur symbol is reconstructed from the accepted sparse
regular connection block and the four coefficient matrices of the mixed symbol.
The Einstein symbol is separately built from the standard linearized tensor
formula with signature `(1,-1,-1,-1)`, raised output indices, and doubled
off-diagonal symmetric Euler coordinates.

The variables `0..3` are covariant momentum components and `4..13` are the ten
symmetric metric coordinates in order `(00,01,02,03,11,12,13,22,23,33)`.
No nonlinear or continuum Einstein claim is made.
-/

namespace D0.Gravity.A4DSchurEinsteinDirectIdentification

open scoped BigOperators

abbrev I4 := Fin 4
abbrev I10 := Fin 10
abbrev I24 := Fin 24
abbrev V := Fin 14
abbrev Poly := MvPolynomial V ℚ

/-- Embed a momentum coordinate in the first four polynomial variables. -/
def momentumVar (i : I4) : V := ⟨i.val, by omega⟩

/-- Embed a symmetric metric coordinate in the last ten variables. -/
def metricVar (i : I10) : V := ⟨4 + i.val, by omega⟩

noncomputable def momentum (i : I4) : Poly := MvPolynomial.X (momentumVar i)
noncomputable def metricCoordinate (i : I10) : Poly := MvPolynomial.X (metricVar i)

def schurOwnerA0Entry (i j : Nat) : ℚ :=
  match (i, j) with
  | (0, 15) => (1 : ℚ)
  | (0, 22) => (1 : ℚ)
  | (1, 9) => (-1 : ℚ)
  | (1, 23) => (1 : ℚ)
  | (2, 10) => (-1 : ℚ)
  | (2, 17) => (-1 : ℚ)
  | (3, 7) => (1 : ℚ)
  | (3, 12) => (-1 : ℚ)
  | (4, 8) => (1 : ℚ)
  | (4, 18) => (-1 : ℚ)
  | (5, 14) => (1 : ℚ)
  | (5, 19) => (-1 : ℚ)
  | (6, 13) => (1 : ℚ)
  | (6, 20) => (1 : ℚ)
  | (7, 3) => (1 : ℚ)
  | (7, 12) => (-1 : ℚ)
  | (8, 4) => (1 : ℚ)
  | (8, 18) => (-1 : ℚ)
  | (9, 1) => (-1 : ℚ)
  | (9, 23) => (1 : ℚ)
  | (10, 2) => (-1 : ℚ)
  | (10, 17) => (-1 : ℚ)
  | (11, 16) => (1 : ℚ)
  | (11, 21) => (-1 : ℚ)
  | (12, 3) => (-1 : ℚ)
  | (12, 7) => (-1 : ℚ)
  | (13, 6) => (1 : ℚ)
  | (13, 20) => (1 : ℚ)
  | (14, 5) => (1 : ℚ)
  | (14, 19) => (-1 : ℚ)
  | (15, 0) => (1 : ℚ)
  | (15, 22) => (-1 : ℚ)
  | (16, 11) => (1 : ℚ)
  | (16, 21) => (1 : ℚ)
  | (17, 2) => (-1 : ℚ)
  | (17, 10) => (-1 : ℚ)
  | (18, 4) => (-1 : ℚ)
  | (18, 8) => (-1 : ℚ)
  | (19, 5) => (-1 : ℚ)
  | (19, 14) => (-1 : ℚ)
  | (20, 6) => (1 : ℚ)
  | (20, 13) => (1 : ℚ)
  | (21, 11) => (-1 : ℚ)
  | (21, 16) => (1 : ℚ)
  | (22, 0) => (1 : ℚ)
  | (22, 15) => (-1 : ℚ)
  | (23, 1) => (1 : ℚ)
  | (23, 9) => (1 : ℚ)
  | _ => 0

def schurOwnerA0InverseEntry (i j : Nat) : ℚ :=
  match (i, j) with
  | (0, 0) => (1 : ℚ) / 2
  | (0, 15) => (1 : ℚ) / 2
  | (0, 22) => (1 : ℚ) / 2
  | (1, 1) => (1 : ℚ) / 2
  | (1, 9) => (-1 : ℚ) / 2
  | (1, 23) => (1 : ℚ) / 2
  | (2, 2) => (1 : ℚ) / 2
  | (2, 10) => (-1 : ℚ) / 2
  | (2, 17) => (-1 : ℚ) / 2
  | (3, 3) => (-1 : ℚ) / 2
  | (3, 7) => (1 : ℚ) / 2
  | (3, 12) => (-1 : ℚ) / 2
  | (4, 4) => (-1 : ℚ) / 2
  | (4, 8) => (1 : ℚ) / 2
  | (4, 18) => (-1 : ℚ) / 2
  | (5, 5) => (-1 : ℚ) / 2
  | (5, 14) => (1 : ℚ) / 2
  | (5, 19) => (-1 : ℚ) / 2
  | (6, 6) => (-1 : ℚ) / 2
  | (6, 13) => (1 : ℚ) / 2
  | (6, 20) => (1 : ℚ) / 2
  | (7, 3) => (1 : ℚ) / 2
  | (7, 7) => (-1 : ℚ) / 2
  | (7, 12) => (-1 : ℚ) / 2
  | (8, 4) => (1 : ℚ) / 2
  | (8, 8) => (-1 : ℚ) / 2
  | (8, 18) => (-1 : ℚ) / 2
  | (9, 1) => (-1 : ℚ) / 2
  | (9, 9) => (1 : ℚ) / 2
  | (9, 23) => (1 : ℚ) / 2
  | (10, 2) => (-1 : ℚ) / 2
  | (10, 10) => (1 : ℚ) / 2
  | (10, 17) => (-1 : ℚ) / 2
  | (11, 11) => (1 : ℚ) / 2
  | (11, 16) => (1 : ℚ) / 2
  | (11, 21) => (-1 : ℚ) / 2
  | (12, 3) => (-1 : ℚ) / 2
  | (12, 7) => (-1 : ℚ) / 2
  | (12, 12) => (-1 : ℚ) / 2
  | (13, 6) => (1 : ℚ) / 2
  | (13, 13) => (-1 : ℚ) / 2
  | (13, 20) => (1 : ℚ) / 2
  | (14, 5) => (1 : ℚ) / 2
  | (14, 14) => (-1 : ℚ) / 2
  | (14, 19) => (-1 : ℚ) / 2
  | (15, 0) => (1 : ℚ) / 2
  | (15, 15) => (1 : ℚ) / 2
  | (15, 22) => (-1 : ℚ) / 2
  | (16, 11) => (1 : ℚ) / 2
  | (16, 16) => (1 : ℚ) / 2
  | (16, 21) => (1 : ℚ) / 2
  | (17, 2) => (-1 : ℚ) / 2
  | (17, 10) => (-1 : ℚ) / 2
  | (17, 17) => (1 : ℚ) / 2
  | (18, 4) => (-1 : ℚ) / 2
  | (18, 8) => (-1 : ℚ) / 2
  | (18, 18) => (-1 : ℚ) / 2
  | (19, 5) => (-1 : ℚ) / 2
  | (19, 14) => (-1 : ℚ) / 2
  | (19, 19) => (-1 : ℚ) / 2
  | (20, 6) => (1 : ℚ) / 2
  | (20, 13) => (1 : ℚ) / 2
  | (20, 20) => (-1 : ℚ) / 2
  | (21, 11) => (-1 : ℚ) / 2
  | (21, 16) => (1 : ℚ) / 2
  | (21, 21) => (1 : ℚ) / 2
  | (22, 0) => (1 : ℚ) / 2
  | (22, 15) => (-1 : ℚ) / 2
  | (22, 22) => (1 : ℚ) / 2
  | (23, 1) => (1 : ℚ) / 2
  | (23, 9) => (1 : ℚ) / 2
  | (23, 23) => (1 : ℚ) / 2
  | _ => 0

def schurOwnerCEntry (r i j : Nat) : ℚ :=
  match (r, i, j) with
  | (0, 6, 7) => (-1 : ℚ) / 2
  | (0, 6, 9) => (-1 : ℚ) / 2
  | (0, 7, 5) => (1 : ℚ) / 2
  | (0, 8, 6) => (1 : ℚ) / 2
  | (0, 9, 2) => (1 : ℚ) / 2
  | (0, 10, 3) => (1 : ℚ) / 2
  | (0, 12, 5) => (1 : ℚ) / 2
  | (0, 13, 4) => (-1 : ℚ) / 2
  | (0, 13, 9) => (-1 : ℚ) / 2
  | (0, 14, 8) => (1 : ℚ) / 2
  | (0, 15, 1) => (-1 : ℚ) / 2
  | (0, 17, 3) => (1 : ℚ) / 2
  | (0, 18, 6) => (1 : ℚ) / 2
  | (0, 19, 8) => (1 : ℚ) / 2
  | (0, 20, 4) => (-1 : ℚ) / 2
  | (0, 20, 7) => (-1 : ℚ) / 2
  | (0, 22, 1) => (-1 : ℚ) / 2
  | (0, 23, 2) => (-1 : ℚ) / 2
  | (1, 0, 7) => (1 : ℚ) / 2
  | (1, 0, 9) => (1 : ℚ) / 2
  | (1, 1, 5) => (-1 : ℚ) / 2
  | (1, 2, 6) => (-1 : ℚ) / 2
  | (1, 3, 2) => (-1 : ℚ) / 2
  | (1, 4, 3) => (-1 : ℚ) / 2
  | (1, 12, 2) => (-1 : ℚ) / 2
  | (1, 13, 1) => (1 : ℚ) / 2
  | (1, 15, 0) => (1 : ℚ) / 2
  | (1, 15, 9) => (-1 : ℚ) / 2
  | (1, 16, 8) => (1 : ℚ) / 2
  | (1, 17, 6) => (-1 : ℚ) / 2
  | (1, 18, 3) => (-1 : ℚ) / 2
  | (1, 20, 1) => (1 : ℚ) / 2
  | (1, 21, 8) => (1 : ℚ) / 2
  | (1, 22, 0) => (1 : ℚ) / 2
  | (1, 22, 7) => (-1 : ℚ) / 2
  | (1, 23, 5) => (1 : ℚ) / 2
  | (2, 0, 5) => (-1 : ℚ) / 2
  | (2, 1, 4) => (1 : ℚ) / 2
  | (2, 1, 9) => (1 : ℚ) / 2
  | (2, 2, 8) => (-1 : ℚ) / 2
  | (2, 3, 1) => (1 : ℚ) / 2
  | (2, 5, 3) => (-1 : ℚ) / 2
  | (2, 6, 2) => (1 : ℚ) / 2
  | (2, 7, 1) => (-1 : ℚ) / 2
  | (2, 9, 0) => (-1 : ℚ) / 2
  | (2, 9, 9) => (1 : ℚ) / 2
  | (2, 10, 8) => (-1 : ℚ) / 2
  | (2, 11, 6) => (1 : ℚ) / 2
  | (2, 19, 3) => (-1 : ℚ) / 2
  | (2, 20, 2) => (1 : ℚ) / 2
  | (2, 21, 6) => (-1 : ℚ) / 2
  | (2, 22, 5) => (1 : ℚ) / 2
  | (2, 23, 0) => (1 : ℚ) / 2
  | (2, 23, 4) => (-1 : ℚ) / 2
  | (3, 0, 6) => (-1 : ℚ) / 2
  | (3, 1, 8) => (-1 : ℚ) / 2
  | (3, 2, 4) => (1 : ℚ) / 2
  | (3, 2, 7) => (1 : ℚ) / 2
  | (3, 4, 1) => (1 : ℚ) / 2
  | (3, 5, 2) => (1 : ℚ) / 2
  | (3, 6, 3) => (1 : ℚ) / 2
  | (3, 8, 1) => (-1 : ℚ) / 2
  | (3, 9, 8) => (-1 : ℚ) / 2
  | (3, 10, 0) => (-1 : ℚ) / 2
  | (3, 10, 7) => (1 : ℚ) / 2
  | (3, 11, 5) => (-1 : ℚ) / 2
  | (3, 13, 3) => (1 : ℚ) / 2
  | (3, 14, 2) => (-1 : ℚ) / 2
  | (3, 15, 6) => (1 : ℚ) / 2
  | (3, 16, 5) => (-1 : ℚ) / 2
  | (3, 17, 0) => (-1 : ℚ) / 2
  | (3, 17, 4) => (1 : ℚ) / 2
  | _ => 0

/-- Exact accepted trivial-character connection Hessian A₀, size 24×24. -/
def schurOwnerA0 : Matrix I24 I24 ℚ :=
  fun i j => schurOwnerA0Entry i.val j.val

/-- Exact inverse of A₀ in the merged #270 convention. -/
def schurOwnerA0Inverse : Matrix I24 I24 ℚ :=
  fun i j => schurOwnerA0InverseEntry i.val j.val

theorem schurOwnerA0_inverse_left : schurOwnerA0 * schurOwnerA0Inverse = 1 := by
  native_decide

theorem schurOwnerA0_inverse_right : schurOwnerA0Inverse * schurOwnerA0 = 1 := by
  native_decide

/-- The exact 24×10 mixed symbol C₁(k), linear in covariant momentum k. -/
noncomputable def mixedSymbol : Matrix I24 I10 Poly := fun i j =>
  ∑ r : I4, momentum r * MvPolynomial.C (schurOwnerCEntry r.val i.val j.val)

/-- A₀⁻¹ embedded in the polynomial coefficient ring. -/
noncomputable def schurOwnerA0InversePoly : Matrix I24 I24 Poly :=
  fun i j => MvPolynomial.C (schurOwnerA0InverseEntry i.val j.val)

/-- Finite Schur symbol -C₁(k)ᵀ A₀⁻¹ C₁(k). -/
noncomputable def schurSymbol : Matrix I10 I10 Poly :=
  -((mixedSymbol.transpose * schurOwnerA0InversePoly) * mixedSymbol)

/-- The repository's ten upper-triangle metric-coordinate index. -/
def symIndex (a b : I4) : I10 :=
  match (a.val, b.val) with
  | (0, 0) => 0
  | (0, 1) | (1, 0) => 1
  | (0, 2) | (2, 0) => 2
  | (0, 3) | (3, 0) => 3
  | (1, 1) => 4
  | (1, 2) | (2, 1) => 5
  | (1, 3) | (3, 1) => 6
  | (2, 2) => 7
  | (2, 3) | (3, 2) => 8
  | (3, 3) => 9
  | _ => 0

/-- Ordered representative of a symmetric coordinate. -/
def symPair (i : I10) : I4 × I4 :=
  match i.val with
  | 0 => (0, 0)
  | 1 => (0, 1)
  | 2 => (0, 2)
  | 3 => (0, 3)
  | 4 => (1, 1)
  | 5 => (1, 2)
  | 6 => (1, 3)
  | 7 => (2, 2)
  | 8 => (2, 3)
  | 9 => (3, 3)
  | _ => (0, 0)

def minkowskiSign (i : I4) : ℚ := if i.val = 0 then 1 else -1
noncomputable def minkowskiSignPoly (i : I4) : Poly := MvPolynomial.C (minkowskiSign i)

noncomputable def metricEntry (mu nu : I4) : Poly := metricCoordinate (symIndex mu nu)

noncomputable def momentumUp (mu : I4) : Poly := minkowskiSignPoly mu * momentum mu

noncomputable def momentumSquared : Poly :=
  ∑ mu : I4, minkowskiSignPoly mu * momentum mu * momentum mu

noncomputable def metricTrace : Poly :=
  ∑ mu : I4, minkowskiSignPoly mu * metricEntry mu mu

noncomputable def momentumMetricContraction : Poly :=
  ∑ mu : I4, ∑ nu : I4,
    momentumUp mu * momentumUp nu * metricEntry mu nu

noncomputable def momentumMetricRow (mu nu : I4) : Poly :=
  ∑ rho : I4, momentumUp rho * metricEntry nu rho

noncomputable def momentumMetricColumn (mu nu : I4) : Poly :=
  ∑ rho : I4, momentumUp rho * metricEntry mu rho

/-- Standard covariant linearized Einstein tensor, directly from the index formula. -/
noncomputable def einsteinLower (mu nu : I4) : Poly :=
  MvPolynomial.C (1 / 2 : ℚ) * (
      momentum mu * momentumMetricRow mu nu
    + momentum nu * momentumMetricColumn mu nu
    - momentumSquared * metricEntry mu nu
    - momentum mu * momentum nu * metricTrace
    - MvPolynomial.C (if mu = nu then minkowskiSign mu else 0) *
        (momentumMetricContraction - momentumSquared * metricTrace))

/-- Raise both tensor output indices for the metric Euler-coordinate pairing. -/
noncomputable def einsteinRaised (mu nu : I4) : Poly :=
  minkowskiSignPoly mu * minkowskiSignPoly nu * einsteinLower mu nu

def symmetricOutputFactor (mu nu : I4) : ℚ := if mu = nu then 1 else 2

noncomputable def einsteinCoordinateOutput (i : I10) : Poly :=
  let (mu, nu) := symPair i
  MvPolynomial.C (symmetricOutputFactor mu nu) * einsteinRaised mu nu

noncomputable def einsteinLoweredCoordinateOutput (i : I10) : Poly :=
  let (mu, nu) := symPair i
  MvPolynomial.C (symmetricOutputFactor mu nu) * einsteinLower mu nu

noncomputable def einsteinNoFactorTwoOutput (i : I10) : Poly :=
  let (mu, nu) := symPair i
  einsteinRaised mu nu

/-- Direct standard linearized Einstein symbol, obtained by differentiating its output. -/
noncomputable def einsteinSymbol : Matrix I10 I10 Poly := fun i j =>
  MvPolynomial.pderiv (metricVar j) (einsteinCoordinateOutput i)

noncomputable def einsteinLoweredSymbol : Matrix I10 I10 Poly := fun i j =>
  MvPolynomial.pderiv (metricVar j) (einsteinLoweredCoordinateOutput i)

noncomputable def einsteinNoFactorTwoSymbol : Matrix I10 I10 Poly := fun i j =>
  MvPolynomial.pderiv (metricVar j) (einsteinNoFactorTwoOutput i)

/-- Exact coefficientwise equality in all 100 symmetric-coordinate entries. -/
theorem schur_equals_minus_half_einstein :
    schurSymbol = (-(1 / 2 : ℚ)) • einsteinSymbol := by
  classical
  ext i j
  fin_cases i <;> fin_cases j
  all_goals
    simp [schurSymbol, schurOwnerA0InversePoly, mixedSymbol,
      einsteinSymbol, einsteinCoordinateOutput, einsteinRaised, einsteinLower,
      momentumMetricRow, momentumMetricColumn, momentumMetricContraction,
      metricTrace, metricEntry, momentumSquared, momentumUp, momentum,
      metricCoordinate, momentumVar, metricVar, minkowskiSign,
      minkowskiSignPoly, symmetricOutputFactor, symIndex, symPair,
      schurOwnerA0InverseEntry, schurOwnerCEntry, Matrix.mul_apply,
      Matrix.transpose_apply, MvPolynomial.pderiv_mul, Fin.sum_univ_succ]
    <;> ring_nf

/-- Four exact polynomial Bianchi identities k_μ G⁽¹⁾^{μν}=0. -/
noncomputable def bianchiPolynomial (nu : I4) : Poly :=
  ∑ mu : I4, momentum mu * einsteinRaised mu nu

theorem linearized_bianchi_identity (nu : I4) : bianchiPolynomial nu = 0 := by
  classical
  fin_cases nu <;>
    simp [bianchiPolynomial, einsteinRaised, einsteinLower,
      momentumMetricRow, momentumMetricColumn, momentumMetricContraction,
      metricTrace, metricEntry, momentumSquared, momentumUp, momentum,
      metricCoordinate, momentumVar, metricVar, minkowskiSign,
      minkowskiSignPoly, symIndex, symPair,
      Fin.sum_univ_succ]
      <;> ring

/-- The monomial k₂² used to make each hostile convention control concrete. -/
noncomputable def momentumTwoSquaredExponent : V →₀ ℕ :=
  Finsupp.single (momentumVar 2) 2

noncomputable def momentumTwoSquaredCoefficient (p : Poly) : ℚ :=
  MvPolynomial.coeff momentumTwoSquaredExponent p

/-- Exact coefficient of a quadratic momentum monomial at `k₂²`. -/
private theorem coeff_momentum_pair (r s : I4) :
    MvPolynomial.coeff momentumTwoSquaredExponent (momentum r * momentum s) =
      if r = 2 ∧ s = 2 then 1 else 0 := by
  classical
  fin_cases r <;> fin_cases s <;>
    simp [momentum, momentumVar, momentumTwoSquaredExponent,
      MvPolynomial.coeff_X_mul', Finsupp.single_add]

noncomputable def loweredOutputControl (i j : I10) : Poly :=
  schurSymbol i j + MvPolynomial.C (1 / 2 : ℚ) * einsteinLoweredSymbol i j

noncomputable def missingOffDiagonalFactorControl (i j : I10) : Poly :=
  schurSymbol i j + MvPolynomial.C (1 / 2 : ℚ) * einsteinNoFactorTwoSymbol i j

noncomputable def reversedSchurSignControl (i j : I10) : Poly :=
  schurSymbol i j - MvPolynomial.C (1 / 2 : ℚ) * einsteinSymbol i j

theorem lowered_output_control_has_exact_nonzero_coefficient :
    momentumTwoSquaredCoefficient (loweredOutputControl 1 1) = 1 := by
  classical
  unfold loweredOutputControl
  rw [schur_equals_minus_half_einstein]
  simp [momentumTwoSquaredCoefficient, momentumTwoSquaredExponent,
    loweredOutputControl, einsteinSymbol, einsteinLoweredSymbol,
    einsteinCoordinateOutput, einsteinLoweredCoordinateOutput,
    einsteinRaised, einsteinLower, momentumMetricRow, momentumMetricColumn,
    momentumMetricContraction, metricTrace, metricEntry, momentumSquared,
    momentumUp, momentum, metricCoordinate, momentumVar, metricVar,
    minkowskiSign, minkowskiSignPoly, symmetricOutputFactor,
    symIndex, symPair, MvPolynomial.coeff_pderiv,
    MvPolynomial.coeff_mul_X, MvPolynomial.coeff_X_mul',
    MvPolynomial.coeff_C_mul, MvPolynomial.coeff_mul,
    coeff_momentum_pair]
  <;> ring_nf
  <;> simp [MvPolynomial.coeff_C_mul, MvPolynomial.coeff_X_mul',
    MvPolynomial.coeff_mul, coeff_momentum_pair]
  <;> norm_num

theorem missing_offdiagonal_factor_control_has_exact_nonzero_coefficient :
    momentumTwoSquaredCoefficient (missingOffDiagonalFactorControl 1 1) = 1 / 4 := by
  classical
  unfold missingOffDiagonalFactorControl
  rw [schur_equals_minus_half_einstein]
  simp [momentumTwoSquaredCoefficient, momentumTwoSquaredExponent,
    missingOffDiagonalFactorControl, einsteinSymbol,
    einsteinNoFactorTwoSymbol, einsteinCoordinateOutput,
    einsteinNoFactorTwoOutput, einsteinRaised, einsteinLower,
    momentumMetricRow, momentumMetricColumn, momentumMetricContraction,
    metricTrace, metricEntry, momentumSquared, momentumUp, momentum,
    metricCoordinate, momentumVar, metricVar, minkowskiSign,
    minkowskiSignPoly, symmetricOutputFactor, symIndex, symPair,
    MvPolynomial.coeff_pderiv, MvPolynomial.coeff_mul_X,
    MvPolynomial.coeff_X_mul', MvPolynomial.coeff_C_mul,
    MvPolynomial.coeff_mul, coeff_momentum_pair]
  <;> ring_nf
  <;> simp [MvPolynomial.coeff_C_mul, MvPolynomial.coeff_X_mul',
    MvPolynomial.coeff_mul, coeff_momentum_pair]
  <;> norm_num

theorem reversed_schur_sign_control_has_exact_nonzero_coefficient :
    momentumTwoSquaredCoefficient (reversedSchurSignControl 0 4) = -(1 / 2 : ℚ) := by
  classical
  unfold reversedSchurSignControl
  rw [schur_equals_minus_half_einstein]
  simp [momentumTwoSquaredCoefficient, momentumTwoSquaredExponent,
    reversedSchurSignControl, einsteinSymbol, einsteinCoordinateOutput,
    einsteinRaised, einsteinLower, momentumMetricRow, momentumMetricColumn,
    momentumMetricContraction, metricTrace, metricEntry, momentumSquared,
    momentumUp, momentum, metricCoordinate, momentumVar, metricVar,
    minkowskiSign, minkowskiSignPoly, symmetricOutputFactor,
    symIndex, symPair, MvPolynomial.coeff_pderiv,
    MvPolynomial.coeff_mul_X, MvPolynomial.coeff_X_mul',
    MvPolynomial.coeff_C_mul, MvPolynomial.coeff_mul,
    coeff_momentum_pair]
  <;> ring_nf
  <;> simp [MvPolynomial.coeff_C_mul, MvPolynomial.coeff_X_mul',
    MvPolynomial.coeff_mul, coeff_momentum_pair]
  <;> norm_num

end D0.Gravity.A4DSchurEinsteinDirectIdentification
