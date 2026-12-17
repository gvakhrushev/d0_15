import Mathlib.Algebra.Algebra.Basic
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.NoncommRing

/-!
Block reductions for joint readout. All products are ordered. The output
operator R need not itself be a projection for these implications.
-/

namespace D0JointReadout

variable {A : Type*} [Ring A] {P H L T R D X Z : A}

def J (P H : A) : A := (P - H) ^ 2

theorem expand (hp : P * P = P) (hh : H * H = H) :
    J P H = P + H - P * H - H * P := by
  unfold J
  noncomm_ring [hp, hh]

theorem nested (hp : P * P = P) (hh : H * H = H)
    (hph : P * H = H) (hhp : H * P = H) : J P H = P - H := by
  rw [expand hp hh, hph, hhp, add_sub_cancel_right]

theorem separate (hp : P * P = P) (hh : H * H = H)
    (hph : P * H = 0) (hhp : H * P = 0) : J P H = P + H := by
  rw [expand hp hh, hph, hhp, sub_zero, sub_zero]

theorem separate_commutes (hp : P * P = P) (hh : H * H = H)
    (hph : P * H = 0) (hhp : H * P = 0) (hrh : R * H = 0) (hhr : H * R = 0)
    (hc : R * J P H = J P H * R) : R * P = P * R := by
  rwa [separate hp hh hph hhp, mul_add, add_mul, hrh, hhr, add_zero, add_zero] at hc

/-- Orthogonality of L and T follows directly from their prescribed
left and right actions by P. -/
theorem blocks (hp : P * P = P) (hl : L * L = L) (ht : T * T = T)
    (hpl : P * L = L) (hlp : L * P = L) (hpt : P * T = 0) (htp : T * P = 0) :
    (L + T) * (L + T) = L + T ∧ (P - L) * (P - L) = P - L ∧
    (P - L) * (L + T) = 0 ∧ (L + T) * (P - L) = 0 := by
  have hlt : L * T = 0 := by rw [← hlp, mul_assoc, hpt, mul_zero]
  have htl : T * L = 0 := by rw [← hpl, ← mul_assoc, htp, zero_mul]
  refine ⟨?_, ?_, ?_, ?_⟩ <;> noncomm_ring [hp, hl, ht, hpl, hlp, hpt, htp, hlt, htl]

/-- The off-diagonal blocks of H cancel without requiring a phase convention. -/
theorem supported (hp : P * P = P) (hh : H * H = H)
    (hpl : P * L = L) (hlp : L * P = L) (hpt : P * T = 0) (htp : T * P = 0)
    (hdh : (L + T) * H = H) (hhd : H * (L + T) = H) :
    J P H = P + (T * H * T - L * H * L) := by
  have hph : P * H = L * H := by
    calc
      P * H = P * ((L + T) * H) := by rw [hdh]
      _ = L * H := by rw [← mul_assoc, mul_add, hpl, hpt, add_zero]
  have hhp : H * P = H * L := by
    calc
      H * P = H * (L + T) * P := by rw [hhd]
      _ = H * L := by rw [mul_assoc, add_mul, hlp, htp, add_zero]
  rw [add_mul] at hdh
  rw [mul_add] at hhd
  have hth : T * H = H - L * H := by rwa [eq_sub_iff_add_eq, add_comm]
  have hht : H * T = H - H * L := by rwa [eq_sub_iff_add_eq, add_comm]
  rw [expand hp hh, hph, hhp, hth, sub_mul, mul_assoc L H T, hht]
  noncomm_ring

variable [Algebra ℝ A] {q : ℝ}

theorem crossing (hp : P * P = P) (hh : H * H = H)
    (hpl : P * L = L) (hlp : L * P = L) (hpt : P * T = 0) (htp : T * P = 0)
    (hdh : (L + T) * H = H) (hhd : H * (L + T) = H)
    (hlh : L * H * L = (1 - q) • L) (hth : T * H * T = q • T) :
    J P H = q • (L + T) + (P - L) := by
  rw [supported hp hh hpl hlp hpt htp hdh hhd, hth, hlh, sub_smul, one_smul, smul_add]
  abel

theorem polynomial (hz : Z = q • D + X) (hd : D * D = D) (hx : X * X = X)
    (hxd : X * D = 0) (hdx : D * X = 0) :
    Z ^ 2 - q • Z = (1 - q) • X := by
  rw [hz]
  simp only [pow_two, add_mul, mul_add, smul_mul_assoc, mul_smul_comm, hd, hx, hxd, hdx,
    smul_zero, add_zero, zero_add, smul_add, sub_smul, one_smul]
  abel

theorem recover_commutation (hpoly : Z ^ 2 - q • Z = (1 - q) • X)
    (hq : q ≠ 1) (hc : R * Z = Z * R) : R * X = X * R := by
  have hc2 : R * Z ^ 2 = Z ^ 2 * R := by
    rw [pow_two, ← mul_assoc, hc, mul_assoc, hc, ← mul_assoc]
  have he : R * ((1 - q) • X) = ((1 - q) • X) * R := by
    rw [← hpoly, mul_sub, sub_mul, hc2, mul_smul_comm, smul_mul_assoc, hc]
  rw [mul_smul_comm, smul_mul_assoc] at he
  have hn : 1 - q ≠ 0 := sub_ne_zero.mpr (Ne.symm hq)
  have h := congrArg (fun y : A => (1 - q)⁻¹ • y) he
  simpa only [smul_smul, inv_mul_cancel₀ hn, one_smul] using h

theorem crossing_commutes (hp : P * P = P) (hh : H * H = H)
    (hl : L * L = L) (ht : T * T = T) (hpl : P * L = L) (hlp : L * P = L)
    (hpt : P * T = 0) (htp : T * P = 0)
    (hdh : (L + T) * H = H) (hhd : H * (L + T) = H)
    (hlh : L * H * L = (1 - q) • L) (hth : T * H * T = q • T)
    (hq : q ≠ 1) (hc : R * J P H = J P H * R) :
    R * (P - L) = (P - L) * R := by
  obtain ⟨hd, hx, hxd, hdx⟩ := blocks hp hl ht hpl hlp hpt htp
  have hj := crossing hp hh hpl hlp hpt htp hdh hhd hlh hth
  exact recover_commutation (polynomial hj hd hx hxd hdx) hq hc

end D0JointReadout
