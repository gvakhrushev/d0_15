import Mathlib.Algebra.Algebra.Basic
import Mathlib.Algebra.Group.Hom.End
import Mathlib.Algebra.Module.LinearMap.End
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.NoncommRing
import Mathlib.Tactic.Ring

/-!
Two exact identities for forward observations. The survival telescope
retains the final miss. A quadratic relation on one invertible operator
gives a cubic relation for its action by conjugation on arbitrary inputs.
-/

namespace D0ForwardPrice

theorem telescope {E : Type*} [AddCommGroup E] (S : AddMonoid.End E)
    {I H : E} (h : S I = I - H) (N : ℕ) :
    ∑ k ∈ Finset.range N, (S ^ k) H = I - (S ^ N) I := by
  induction N with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, ih, pow_succ]
    change I - (S ^ n) I + (S ^ n) H = I - (S ^ n) (S I)
    rw [h, map_sub]
    abel

variable {A : Type*} [Ring A] [Algebra ℝ A] {V W : A} {c : ℝ}

/-- Inverse determined by the quadratic relation, including repeated roots. -/
theorem quadratic_inverse (hv : V ^ 2 - (2 * c) • V + 1 = 0) :
    V * ((2 * c) • (1 : A) - V) = 1 ∧ ((2 * c) • (1 : A) - V) * V = 1 := by
  have ht : (2 * c) • V - V * V = 1 := by
    rw [pow_two] at hv
    calc
      _ = 1 - (V * V - (2 * c) • V + 1) := by abel
      _ = 1 := by rw [hv, sub_zero]
  constructor
  · rw [mul_sub, mul_smul_comm, mul_one, ht]
  · rw [sub_mul, smul_mul_assoc, one_mul, ht]

theorem inverse_formula (hv : V ^ 2 - (2 * c) • V + 1 = 0) (hvw : V * W = 1) :
    W = (2 * c) • (1 : A) - V := by
  calc
    W = (((2 * c) • (1 : A) - V) * V) * W := by rw [(quadratic_inverse hv).2, one_mul]
    _ = _ := by rw [mul_assoc, hvw, mul_one]

/-- A two-sided product map. It is conjugation when W is the inverse of V. -/
noncomputable def forward (V W : A) : Module.End ℝ A where
  toFun x := V * x * W
  map_add' x y := by rw [mul_add, add_mul]
  map_smul' a x := by rw [mul_smul_comm, smul_mul_assoc]; rfl

theorem forward_apply (V W x : A) : forward V W x = V * x * W := rfl

/-- Both correction terms are needed in the symmetric sum for a general x. -/
theorem symmetric_sum (hv : V ^ 2 - (2 * c) • V + 1 = 0) (hvw : V * W = 1) (x : A) :
    V * x * W + W * x * V = (4 * c ^ 2 - 2) • x +
      (x - V * x * V) + (x - W * x * W) := by
  have hsum : V + W = (2 * c) • (1 : A) := by
    rw [inverse_formula hv hvw, add_sub_cancel]
  have hprod : (V + W) * x * (V + W) = (4 * c ^ 2) • x := by
    rw [hsum, smul_mul_assoc, one_mul, mul_smul_comm, mul_one, smul_smul,
      show (2 * c) * (2 * c) = 4 * c ^ 2 by ring]
  rw [sub_smul, two_smul, ← hprod]
  noncomm_ring

theorem inverse_pointwise (hv : V ^ 2 - (2 * c) • V + 1 = 0) (hvw : V * W = 1) (x : A) :
    W * x * V = V * (V * x * W) * W - (4 * c ^ 2 - 1) • (V * x * W) +
      (4 * c ^ 2 - 1) • x := by
  have hw := inverse_formula hv hvw
  have hv' : V = (2 * c) • (1 : A) - W := by rw [hw, sub_sub_cancel]
  have hvv : V * V = (2 * c) • V - 1 := by
    calc
      _ = V * ((2 * c) • (1 : A) - W) := by rw [← hv']
      _ = _ := by rw [mul_sub, mul_smul_comm, mul_one, hvw]
  have hww : W * W = (2 * c) • W - 1 := by
    calc
      _ = ((2 * c) • (1 : A) - V) * W := by rw [← hw]
      _ = _ := by rw [sub_mul, smul_mul_assoc, one_mul, hvw]
  have hprod : V * (V * x * W) * W = (V * V) * x * (W * W) := by noncomm_ring
  calc
    W * x * V = ((2 * c) • (1 : A) - V) * x * ((2 * c) • (1 : A) - W) := by
      rw [← hw, ← hv']
    _ = _ := by
      rw [hprod, hvv, hww, show 4 * c ^ 2 = (2 * c) * (2 * c) by ring]
      simp only [sub_mul, mul_sub, one_mul, mul_one, smul_mul_assoc, mul_smul_comm,
        smul_sub, smul_smul, sub_smul, one_smul]
      abel

theorem inverse_forward (hv : V ^ 2 - (2 * c) • V + 1 = 0) (hvw : V * W = 1) :
    forward W V = (forward V W) ^ 2 - (4 * c ^ 2 - 1) • forward V W +
      (4 * c ^ 2 - 1) • (1 : Module.End ℝ A) := by
  apply LinearMap.ext
  intro x
  rw [pow_two]
  exact inverse_pointwise hv hvw x

theorem cubic (hv : V ^ 2 - (2 * c) • V + 1 = 0) (hvw : V * W = 1) :
    (forward V W) ^ 3 - (4 * c ^ 2 - 1) • (forward V W) ^ 2 +
      (4 * c ^ 2 - 1) • forward V W - 1 = 0 := by
  have hprod : forward V W * forward W V = 1 := by
    apply LinearMap.ext
    intro x
    rw [Module.End.mul_apply, forward_apply, forward_apply, Module.End.one_apply,
      ← mul_assoc, ← mul_assoc, hvw, one_mul, mul_assoc, hvw, mul_one]
  rw [inverse_forward hv hvw, mul_add, mul_sub, mul_smul_comm, mul_smul_comm,
    mul_one, ← pow_succ', ← pow_two] at hprod
  exact sub_eq_zero.mpr hprod

end D0ForwardPrice
