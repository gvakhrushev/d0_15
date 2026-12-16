import Mathlib

/-!
Whole-cut projections in a common star ring. A rectangular V is represented
by its off-diagonal block. Only isometry on D is required. For the mixed
spectral band we use the exact defect polynomial and a nonzero coefficient.
-/

namespace D0WholeCut

section Whole

variable {R : Type*} [Ring R] [StarRing R] {V D Q B : R}

/-- The output projector reduces Q. The input compression is itself a
projection, and B is idempotent on the entire selected input. -/
theorem whole_cut (hD : IsStarProjection D) (hQ : IsStarProjection Q)
    (hV : star V * V * D = D) (hB : B = star V * Q * V)
    (hinv : D * (B * D) = B * D)
    (hleak : (1 - V * star V) * (Q * (V * D)) = 0) :
    IsStarProjection (V * D * star V) ∧ Commute (V * D * star V) Q ∧
    Commute D B ∧ IsStarProjection (D * B * D) ∧ B * B * D = B * D := by
  have hd := hD.isSelfAdjoint.star_eq
  have hq := hQ.isSelfAdjoint.star_eq
  have hb : star B = B := by simp only [hB, star_mul, star_star, hq, mul_assoc]
  have hdb : Commute D B := by
    have h : D * (B * D) = D * B := by
      simpa only [star_mul, hb, hd, mul_assoc] using congrArg star hinv
    exact h.symm.trans hinv
  have hback : V * (B * D) = Q * (V * D) := by
    rw [sub_mul, one_mul, sub_eq_zero] at hleak
    simpa only [hB, mul_assoc] using hleak.symm
  have hbb : B * B * D = B * D := by
    calc
      _ = star V * (Q * (V * (B * D))) := by simp only [hB, mul_assoc]
      _ = star V * (Q * (V * D)) := by
        rw [hback, ← mul_assoc Q Q, hQ.isIdempotentElem.eq]
      _ = B * D := by simp only [hB, mul_assoc]
  have hp : star (V * D * star V) = V * D * star V := by
    simp only [star_mul, star_star, hd, mul_assoc]
  have hqp : Q * (V * D * star V) = V * (B * D) * star V := by
    rw [hback, mul_assoc Q]
  refine ⟨⟨?_, hp⟩, ?_, hdb, ⟨?_, ?_⟩, hbb⟩
  · change V * D * star V * (V * D * star V) = V * D * star V
    calc
      _ = V * (D * (star V * V * D)) * star V := by simp only [mul_assoc]
      _ = _ := by rw [hV, hD.isIdempotentElem.eq]
  · have h := congrArg star hqp
    rw [star_mul, hp, hq, star_mul, star_star, star_mul, star_mul, hb, hd, hdb.eq] at h
    exact (h.trans (mul_assoc V (B * D) (star V)).symm).trans hqp.symm
  · change D * B * D * (D * B * D) = D * B * D
    rw [mul_assoc D B D, hinv, mul_assoc B D, hinv, ← mul_assoc, hbb]
  · change star (D * B * D) = D * B * D
    simp only [star_mul, hd, hb, mul_assoc]

end Whole

section Band

variable {R : Type*} [Ring R] [Algebra ℝ R] {D B Z : R} {q : ℝ}

/-- The mixed band is a polynomial in B. The spectral identity suffices
without a separate diagonalization hypothesis. -/
theorem band_commute (hq : q * (1-q) ≠ 0) (hB : B - B * B = (q * (1-q)) • Z)
    (hc : Commute D B) : Commute D Z := by
  have h := (hc.sub_right (hc.mul_right hc)).eq
  rw [hB, mul_smul_comm, smul_mul_assoc] at h
  exact smul_right_injective R hq h

/-- For a whole cut, idempotence on the selected input already excludes
the mixed band, without any hypothesis of disjoint ranges. -/
theorem sharp_excludes_band (hq : q * (1-q) ≠ 0) (hB : B - B * B = (q * (1-q)) • Z)
    (hc : Commute D B) (hsharp : B * B * D = B * D) : D * Z = 0 := by
  refine (band_commute hq hB hc).eq.trans ?_
  apply smul_right_injective R hq
  change (q * (1-q)) • (Z * D) = (q * (1-q)) • (0 : R)
  rw [smul_zero, ← smul_mul_assoc, ← hB, sub_mul, hsharp, sub_self]

end Band

theorem disjoint_band {E : Type*} [AddCommGroup E] [Module ℝ E]
    {D B Z : Module.End ℝ E} {q : ℝ} (hq : q * (1-q) ≠ 0)
    (hB : B - B * B = (q * (1-q)) • Z) (hc : Commute D B)
    (hdis : Disjoint (LinearMap.range D) (LinearMap.range Z)) :
    D * Z = 0 := by
  have h := band_commute hq hB hc
  ext x
  change (D * Z) x = 0
  refine Submodule.disjoint_def.mp hdis _ ⟨Z x, rfl⟩ ⟨D x, ?_⟩
  rw [h.eq]
  rfl

#print axioms whole_cut
#print axioms sharp_excludes_band
#print axioms disjoint_band

end D0WholeCut
