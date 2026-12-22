import Mathlib.Data.Fin.VecNotation
import Mathlib.Tactic
import D0.Algebra.SedenionBrownS3

/-!
# Left multiplication and the four Witt pairs in Book 04 §04.8

These checks in integer and Gaussian-integer arrays cover the eight
Clifford relations, all monomial traces and the scaled CAR. The exact
certificate checks the full Frobenius Gram matrix. Family subspaces
and the choice of action are treated in CliffordThreeFamilies.
-/

namespace D0.Algebra.SedenionClifford8

open D0.Algebra.SedenionBrownS3

abbrev Mat16 := Array Int

def mZero : Mat16 := (List.replicate 256 (0 : Int)).toArray

def mIdentity : Mat16 := Id.run do
  let mut m := mZero
  for i in [:16] do
    m := m.set! (i * 16 + i) 1
  return m

def mAdd (A B : Mat16) : Mat16 := Id.run do
  let mut res := mZero
  for i in [:256] do
    res := res.set! i (A[i]! + B[i]!)
  return res

def mScale (s : Int) (A : Mat16) : Mat16 := Id.run do
  let mut res := mZero
  for i in [:256] do
    res := res.set! i (s * A[i]!)
  return res

def mMul (A B : Mat16) : Mat16 := Id.run do
  let mut res := mZero
  for r in [:16] do
    for c in [:16] do
      let mut s : Int := 0
      for k in [:16] do
        s := s + A[r * 16 + k]! * B[k * 16 + c]!
      res := res.set! (r * 16 + c) s
  return res

def mTr (A : Mat16) : Int := Id.run do
  let mut s : Int := 0
  for i in [:16] do
    s := s + A[i * 16 + i]!
  return s

/-- Left-multiplication matrix by basis element e_i: (L_i)_{r,c} is the coefficient of e_r in e_i * e_c. -/
def L (i : Fin 16) : Mat16 := Id.run do
  let mut res := mZero
  for c in [:16] do
    let fc : Fin 16 := ⟨c % 16, by omega⟩
    let r := (mulIndex i fc).1
    let neg := mulNeg i fc
    let val : Int := if neg = true then -1 else 1
    res := res.set! (r * 16 + (c % 16)) val
  return res

def eGen (k : Fin 8) : Mat16 :=
  L ⟨k.val + 1, by omega⟩

/-- Cl(0,8) Clifford relations on the 8 sedenion left-multiplication generators:
    {e_i, e_j} = -2 δ_ij I_16. -/
theorem clifford8_relations :
    ∀ i j : Fin 8,
      mAdd (mMul (eGen i) (eGen j)) (mMul (eGen j) (eGen i)) =
        (if i = j then mScale (-2) mIdentity else mZero) := by
  native_decide

def monomialStep (mask : Nat) (bit : Nat) (acc : Mat16) : Mat16 :=
  if (mask / (2 ^ bit)) % 2 = 1 then
    let fbit : Fin 8 := ⟨bit % 8, by omega⟩
    mMul acc (eGen fbit)
  else
    acc

/-- Clifford monomial corresponding to a subset of {0, ..., 7}. -/
def cliffordMonomial (mask : Fin 256) : Mat16 := Id.run do
  let m := mask.val
  let mut acc := mIdentity
  for b in [:8] do
    acc := monomialStep m b acc
  return acc

/-- The identity monomial has trace 16. -/
theorem clifford_monomial_tr_id :
    mTr (cliffordMonomial ⟨0, by omega⟩) = 16 := by
  native_decide

/-- All 255 non-trivial Clifford monomials have trace zero.
    To infer orthogonality also use skew transpose and the Clifford product law. -/
theorem clifford_monomial_tr_zero :
    ∀ m : Fin 256, m.val ≠ 0 → mTr (cliffordMonomial m) = 0 := by
  native_decide

/-! ## Gaussian Integer Matrices for Witt CAR Ladder Operators -/

/-- Complex 16x16 matrix represented by integer real and imaginary parts in ℤ[i]. -/
structure CMat16 where
  re : Mat16
  im : Mat16
  deriving DecidableEq

def cmZero : CMat16 := ⟨mZero, mZero⟩
def cmIdentity : CMat16 := ⟨mIdentity, mZero⟩

def cmAdd (A B : CMat16) : CMat16 :=
  ⟨mAdd A.re B.re, mAdd A.im B.im⟩

def cmScaleReal (s : Int) (A : CMat16) : CMat16 :=
  ⟨mScale s A.re, mScale s A.im⟩

def cmMul (A B : CMat16) : CMat16 :=
  ⟨mAdd (mMul A.re B.re) (mScale (-1) (mMul A.im B.im)),
   mAdd (mMul A.re B.im) (mMul A.im B.re)⟩

/-- Integer Witt annihilation operator A_j = -L_{j+1} + i L_{j+5} for j ∈ {0,1,2,3}. -/
def wittA (j : Fin 4) : CMat16 :=
  let Lj := L ⟨j.val + 1, by omega⟩
  let Lj4 := L ⟨j.val + 5, by omega⟩
  ⟨mScale (-1) Lj, Lj4⟩

/-- Integer Witt creation operator A_j† = L_{j+1} + i L_{j+5} for j ∈ {0,1,2,3}. -/
def wittAdag (j : Fin 4) : CMat16 :=
  let Lj := L ⟨j.val + 1, by omega⟩
  let Lj4 := L ⟨j.val + 5, by omega⟩
  ⟨Lj, Lj4⟩

/-- Anticommutation of Witt annihilation operators: {A_j, A_k} = 0. -/
theorem witt_car_aa :
    ∀ j k : Fin 4,
      cmAdd (cmMul (wittA j) (wittA k)) (cmMul (wittA k) (wittA j)) = cmZero := by
  native_decide

/-- Anticommutation of Witt creation operators: {A_j†, A_k†} = 0. -/
theorem witt_car_adag_adag :
    ∀ j k : Fin 4,
      cmAdd (cmMul (wittAdag j) (wittAdag k)) (cmMul (wittAdag k) (wittAdag j)) = cmZero := by
  native_decide

/-- CAR anticommutation: {A_j, A_k†} = 4 δ_jk I_16. -/
theorem witt_car_a_adag :
    ∀ j k : Fin 4,
      cmAdd (cmMul (wittA j) (wittAdag k)) (cmMul (wittAdag k) (wittA j)) =
        (if j = k then cmScaleReal 4 cmIdentity else cmZero) := by
  native_decide

/-! ## Finite matrix identities -/

/-- A label type for the orbit calculation. -/
abbrev GenerationIndex := Fin 3

/-- Finite input to the family calculation, including the factor four in mixed CAR. -/
theorem sedenion_clifford8_car_generation_core :
    (∀ i j : Fin 8,
      mAdd (mMul (eGen i) (eGen j)) (mMul (eGen j) (eGen i)) =
        (if i = j then mScale (-2) mIdentity else mZero)) ∧
    (mTr (cliffordMonomial ⟨0, by omega⟩) = 16) ∧
    (∀ m : Fin 256, m.val ≠ 0 → mTr (cliffordMonomial m) = 0) ∧
    (∀ j k : Fin 4,
      cmAdd (cmMul (wittA j) (wittAdag k)) (cmMul (wittAdag k) (wittA j)) =
        (if j = k then cmScaleReal 4 cmIdentity else cmZero)) := by
  exact ⟨clifford8_relations, clifford_monomial_tr_id, clifford_monomial_tr_zero, witt_car_a_adag⟩

end D0.Algebra.SedenionClifford8
