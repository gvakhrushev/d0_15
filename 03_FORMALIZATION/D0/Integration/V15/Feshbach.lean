import Mathlib.LinearAlgebra.Matrix.SchurComplement
import Mathlib.Tactic
import Mathlib.RingTheory.Polynomial.Basic

/-!
# Schur reduction for scene edges

Book 02 §02.18.4 uses `endpoint_pencil` for the two endpoint sums and
`bartholdi` for the full determinant, including singular flip parameters.
The final examples check the integer Schur instance and the ambiguity of
a pressure ratio given a total response (Book 08 §08.6).
-/

open Matrix Polynomial
namespace D0.Integration.V15.Feshbach

variable {R E V : Type*} [CommRing R] [Fintype E] [DecidableEq E] [Fintype V] [DecidableEq V]

/-- Reverse the two orientations of each undirected edge. -/
def flip (E R : Type*) [DecidableEq E] [CommRing R] :
    Matrix (E ⊕ E) (E ⊕ E) R := fromBlocks 0 1 1 0

theorem flip_sq : flip E R * flip E R = 1 := by
  simp [flip, fromBlocks_multiply, fromBlocks_one]

private theorem flip_det (r : R) :
    (1 + r • flip E R).det = (1 - r^2) ^ Fintype.card E := by
  have hb : 1 + r • flip E R =
      fromBlocks (1 : Matrix E E R) (r • (1 : Matrix E E R)) (r • (1 : Matrix E E R)) 1 := by
    unfold flip
    rw [fromBlocks_smul, ← fromBlocks_one (l := E) (m := E) (α := R), fromBlocks_add]
    simp
  have scale : (1 - r^2) • (1 : Matrix E E R) = 1 - r^2 • (1 : Matrix E E R) := by
    rw [sub_smul, one_smul]
  rw [hb, det_fromBlocks_one₁₁, Matrix.smul_mul, Matrix.one_mul, smul_smul, ← sq,
    ← scale, det_smul, det_one, mul_one]

/-- Eliminate the edge block after multiplying by the scalar denominator.
This identity needs no inverse and also applies over rings with zero divisors. -/
private theorem scaled_det (r : R)
    (S : Matrix V (E ⊕ E) R) (T : Matrix (E ⊕ E) V R) :
    (1 - r^2) ^ Fintype.card V * (1 + r • flip E R - T * S).det =
    (1 - r^2) ^ Fintype.card E *
      ((1 - r^2) • (1 : Matrix V V R) - (S * T - r • (S * flip E R * T))).det := by
  let J := flip E R
  let f := 1 - r^2
  have h : (1 - r • J) * (1 + r • J) = f • (1 : Matrix (E ⊕ E) (E ⊕ E) R) := by
    rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_add, Matrix.mul_one, Matrix.smul_mul,
      Matrix.mul_smul, flip_sq, smul_smul]
    simp only [f, sq, sub_smul, one_smul]
    abel
  let D := (1 + r • J)
  let L := S * (1 - r • J)
  let F := (f • (1 : Matrix V V R))
  have hl : L * D = F * S := by
    dsimp only [L, D, F]
    rw [Matrix.mul_assoc, h, Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_one, Matrix.one_mul]
  have hs : L * T = S * T - r • (S * J * T) := by
    dsimp only [L]
    rw [Matrix.mul_sub, Matrix.mul_one, Matrix.mul_smul, Matrix.sub_mul, Matrix.smul_mul]
  have prod : fromBlocks (1 : Matrix (E ⊕ E) (E ⊕ E) R) 0 (-L) F *
      fromBlocks D T S 1 = fromBlocks D T 0 (F - (S * T - r • (S * J * T))) := by
    simp only [fromBlocks_multiply, Matrix.one_mul, Matrix.zero_mul, add_zero,
      Matrix.neg_mul, hl, neg_add_cancel, Matrix.mul_one, hs, neg_add_eq_sub]
  have hd := congrArg det prod
  rw [det_mul, det_fromBlocks_zero₁₂, det_one, one_mul,
    det_fromBlocks_one₂₂, det_fromBlocks_zero₂₁] at hd
  unfold F D J f at hd
  rw [det_smul, det_one, mul_one, flip_det] at hd
  exact hd

private theorem eval_const (r : R) {m n : Type*} (A : Matrix m n R) :
    (A.map C).map (evalRingHom r) = A := by
  ext i j
  simp

private theorem eval_scale (r : R) {m : Type*} (x : R[X]) (A : Matrix m m R[X]) :
    (x • A).map (evalRingHom r) = evalRingHom r x • A.map (evalRingHom r) :=
  Matrix.map_smul' _ x A (map_mul (evalRingHom r))

private theorem eval_one (r : R) {m : Type*} [Fintype m] [DecidableEq m] :
    (1 : Matrix m m R[X]).map (evalRingHom r) = 1 := map_one (evalRingHom r).mapMatrix

/-- Use a polynomial indeterminate to cancel the common factor before evaluation.
The resulting edge determinant also holds at r = 1 and r = -1. -/
theorem paired_edge_det [IsDomain R] (r : R)
    (S : Matrix V (E ⊕ E) R) (T : Matrix (E ⊕ E) V R)
    (h : Fintype.card V ≤ Fintype.card E) :
    (1 + r • flip E R - T * S).det = (1 - r^2) ^ (Fintype.card E - Fintype.card V) *
      ((1 - r^2) • (1 : Matrix V V R) - (S * T - r • (S * flip E R * T))).det := by
  have hp := scaled_det (X : R[X]) (S.map C) (T.map C)
  have hn : (1 - X^2 : R[X]) ≠ 0 := by
    intro h0
    have := congrArg (eval (0 : R)) h0
    simp at this
  conv_rhs at hp => lhs; arg 2; rw [← Nat.add_sub_of_le h]
  rw [pow_add, mul_assoc] at hp
  have hx := mul_left_cancel₀ (pow_ne_zero _ hn) hp
  let e := evalRingHom r
  have hi : (flip E R[X]).map e = flip E R := by
    ext (i|i) (j|j) <;> simp [e, flip, Matrix.one_apply, apply_ite (eval r)]
  have result := congrArg e hx
  simp only [map_mul, map_pow, map_sub, map_one, RingHom.map_det,
    map_add] at result
  simp only [RingHom.mapMatrix_apply, Matrix.map_mul] at result
  dsimp only [e] at hi result
  simp only [eval_scale, eval_const, eval_one, Matrix.map_mul, hi, map_sub, map_one, map_pow] at result
  simpa only [e, coe_evalRingHom, eval_X] using result

/-- The Bartholdi polynomial identity on the two orientations of each edge.
S and T collect tails and heads. The hypothesis S J = T identifies reversal.
With u,t indeterminates the formula holds coefficient by coefficient. -/
theorem bartholdi [IsDomain R] (u t : R) (S T : Matrix V (E ⊕ E) R)
    (h : Fintype.card V ≤ Fintype.card E) (hT : S * flip E R = T) :
    (1 - u • (Tᵀ * S - flip E R + t • flip E R)).det =
      (1 - (1-t)^2 * u^2) ^ (Fintype.card E - Fintype.card V) *
        (1 - u • (S * Tᵀ) + ((1-t)*u^2) • (T * Tᵀ - (1-t) • (1 : Matrix V V R))).det := by
  have hb := paired_edge_det ((1-t)*u) S (u • Tᵀ) h
  rw [hT, Matrix.smul_mul, Matrix.mul_smul, Matrix.mul_smul, mul_pow] at hb
  have hl : 1 - u • (Tᵀ * S - flip E R + t • flip E R) =
      1 + ((1-t)*u) • flip E R - u • (Tᵀ * S) := by module
  rw [hl, hb]
  congr 2
  module

/-- Tail and head sums intertwine the full pencil. The parameter t is free. -/
theorem endpoint_pencil (t : R) (S T : Matrix V (E ⊕ E) R)
    (hT : S * flip E R = T) :
    S * (Tᵀ * S - flip E R + t • flip E R) = (S * Tᵀ) * S - (1-t) • T ∧
    T * (Tᵀ * S - flip E R + t • flip E R) =
      (T * Tᵀ - (1-t) • (1 : Matrix V V R)) * S := by
  have hS : T * flip E R = S := by
    rw [← hT, Matrix.mul_assoc, flip_sq, Matrix.mul_one]
  simp only [Matrix.mul_add, Matrix.mul_sub, Matrix.mul_smul, ← Matrix.mul_assoc, hT, hS,
    Matrix.sub_mul, Matrix.smul_mul, Matrix.one_mul, sub_smul, one_smul]
  constructor <;> abel

omit [DecidableEq V] in
/-- On the simultaneous kernel only reversal remains. The formula already
holds on the larger kernel of the tail map. -/
theorem tail_kernel_action (t : R) (S T : Matrix V (E ⊕ E) R)
    (x : (E ⊕ E) → R) (hx : S *ᵥ x = 0) :
    (Tᵀ * S - flip E R + t • flip E R) *ᵥ x = (t-1) • (flip E R *ᵥ x) := by
  rw [Matrix.add_mulVec, Matrix.sub_mulVec, Matrix.smul_mulVec, ← Matrix.mulVec_mulVec, hx,
    Matrix.mulVec_zero, sub_smul, one_smul]
  abel
/-- The full block operator `M = [[A,B],[C,I]]` (concrete integer instance). -/
def Mfull : Matrix (Fin 4) (Fin 4) ℤ := !![2, 1, 1, 0; 0, 3, 1, 1; 0, 1, 1, 0; 1, 0, 0, 1]

/-- The Schur complement `A − B·C` of the `D = I` block. -/
def Schur : Matrix (Fin 2) (Fin 2) ℤ := !![2, 0; -1, 2]

/-- Check the two integer determinants independently. -/
theorem feshbach_schur_factorization : Mfull.det = Schur.det ∧ Mfull.det = 4 := by
  decide +kernel

/-- Equation-of-state ratio `w = p/ρ`. -/
def w (rho p : ℚ) : ℚ := p / rho

/-- The two-source response observable fixes only the TOTAL (the log-derivative trace `R_Q + R_P`); model it as
`response (ρ,p) = ρ + p`. -/
def response (rho p : ℚ) : ℚ := rho + p

/-- Two positive splits of one response can give distinct pressure ratios. -/
theorem eos_underdetermined :
    response 3 1 = response 1 3 ∧ w 3 1 ≠ w 1 3 := by
  norm_num [response, w]

end D0.Integration.V15.Feshbach
