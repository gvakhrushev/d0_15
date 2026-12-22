import D0.Metrology.PSDPurification

/-! Book 00 §00.16, Book 06. Which part of the leakage changes when
the observer has access to the smaller subspace Q inside P? -/

namespace D0.Metrology

open Matrix

variable {n : ℕ} {K : Type*} [CommRing K] [StarRing K]

theorem quantum_metrology_limits [PartialOrder K] [StarOrderedRing K] (U PN Pi : Matrix (Fin n) (Fin n) K)
    (hPNh : PNᴴ = PN) (hPNi : PN * PN = PN) (hPih : Piᴴ = Pi) (hPii : Pi * Pi = Pi)
    (hsub : Pi * PN = Pi) :
    (Pi * Uᴴ * (PN - Pi) * U * Pi).PosSemidef :=
  psd_purification_inequality U Pi (PN - Pi) hPih
    (proj_diff_posSemidef PN Pi hPNh hPNi hPih hPii hsub)

variable (U P Q : Matrix (Fin n) (Fin n) K)

def leakage := P * Uᴴ * (1 - P) * U * P

theorem leakage_difference (hp : Pᴴ = P) (hq : Qᴴ = Q) (h : Q * P = Q) :
    leakage U Q - Q * leakage U P * Q = Q * Uᴴ * (P - Q) * U * Q := by
  have hc : Q * leakage U P * Q = Q * Uᴴ * (1 - P) * U * Q := by
    unfold leakage
    rw [← mul_assoc, ← mul_assoc, ← mul_assoc, ← mul_assoc, h, mul_assoc,
      nesting_adjoint P Q hp hq h]
  rw [hc]
  unfold leakage
  noncomm_ring

theorem leakage_difference_psd [PartialOrder K] [StarOrderedRing K]
    (hp : Pᴴ = P) (hi : P * P = P) (hq : Qᴴ = Q)
    (hj : Q * Q = Q) (h : Q * P = Q) :
    (leakage U Q - Q * leakage U P * Q).PosSemidef := by
  rw [leakage_difference U P Q hp hq h]
  exact quantum_metrology_limits U P Q hp hi hq hj h

/-- No increase in trace exactly when the intervening subspace receives nothing. -/
theorem leakage_trace_eq_iff [PartialOrder K] [StarOrderedRing K] [NoZeroDivisors K]
    (hp : Pᴴ = P) (hi : P * P = P)
    (hq : Qᴴ = Q) (hj : Q * Q = Q) (h : Q * P = Q) :
    (leakage U Q).trace = (Q * leakage U P * Q).trace ↔ (P - Q) * U * Q = 0 := by
  rw [← sub_eq_zero, ← trace_sub, leakage_difference U P Q hp hq h]
  have hg : ((P - Q) * U * Q)ᴴ * ((P - Q) * U * Q) = Q * Uᴴ * (P - Q) * U * Q := by
    rw [conjTranspose_mul, conjTranspose_mul, hq]
    have he := congrArg (fun R => Q * Uᴴ * R * U * Q)
      (nested_difference_gram P Q hp hi hq hj h)
    simpa only [mul_assoc] using he
  rw [← hg, trace_conjTranspose_mul_self_eq_zero_iff]

end D0.Metrology
