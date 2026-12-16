import Mathlib

/-!
A scalar terminal effect restricts to any supported cut. The two-sided
compression is algebraic. Passage from quadratic zero tests to vector
support additionally uses the implication star X * X = 0 → X = 0.
-/

namespace D0PortCut

variable {R : Type*} [Ring R] [StarRing R]

/-- A test at B is transported backwards through A before it is used. -/
theorem product_defect (A B P : R) :
    (1 - A * B * star (A * B)) * P =
      (1 - A * star A) * P + A * ((1 - B * star B) * (star A * P)) := by
  simp only [star_mul, sub_mul, mul_sub, one_mul, mul_assoc]
  abel

/-- Operators are listed in product order, with the latest gate first. -/
def probes : List R → R → List R
  | [], _ => []
  | A :: rest, P => star P * (1 - A * star A) * P :: probes rest (star A * P)

theorem probe_sum (gates : List R) (P : R) :
    (probes gates P).sum = star P * (1 - gates.prod * star gates.prod) * P := by
  induction gates generalizing P with
  | nil => simp [probes]
  | cons A rest ih =>
    rw [probes, List.sum_cons, ih, List.prod_cons]
    simp only [star_mul, star_star, sub_mul, mul_sub, mul_one, mul_assoc]
    abel

theorem support_of_test {V P : R} (proper : ∀ X : R, star X * X = 0 → X = 0)
    (hV : V * star V * V = V) (hz : star P * (1 - V * star V) * P = 0) :
    (1 - V * star V) * P = 0 := by
  have hE : IsStarProjection (V * star V) := by
    refine ⟨?_, ?_⟩
    · change V * star V * (V * star V) = V * star V
      rw [← mul_assoc, hV]
    · change star (V * star V) = V * star V
      rw [star_mul, star_star]
  apply proper
  rw [star_mul, hE.one_sub.isSelfAdjoint.star_eq]
  calc
    _ = star P * ((1 - V * star V) * (1 - V * star V)) * P := by simp only [mul_assoc]
    _ = 0 := by rw [hE.one_sub.isIdempotentElem.eq, hz]

section Terminal

variable [Algebra ℝ R] {T P V F : R} {q : ℝ}

/-- The old input effect F need only reproduce the tested cut after transport. -/
theorem compress (hP : IsStarProjection P) (hs : (1 - V * star V) * P = 0)
    (ht : star V * T * V = q • F) (hf : V * F * star V * P = P) :
    P * T * P = q • P := by
  rw [sub_mul, one_mul, sub_eq_zero] at hs
  have hl := hs.symm
  have hr : P * (V * star V) = P := by
    simpa only [star_mul, star_star, hP.isSelfAdjoint.star_eq] using congrArg star hl
  calc
    _ = P * (V * star V) * T * (V * star V * P) := by rw [hr, hl]
    _ = P * (V * (star V * T * V) * star V * P) := by simp only [mul_assoc]
    _ = q • P := by
      rw [ht, mul_smul_comm, smul_mul_assoc, smul_mul_assoc, hf,
        mul_smul_comm, hP.isIdempotentElem.eq]

/-- No invariance of P under T is required. Nor must V be a global isometry. -/
theorem port_cut (hP : IsStarProjection P) (hs : V * star V * P = P)
    (ht : star V * T * V = q • (star V * V)) : P * T * P = q • P := by
  refine compress hP (by rw [sub_mul, one_mul, hs, sub_self]) ht ?_
  calc
    _ = V * star V * (V * star V * P) := by simp only [mul_assoc]
    _ = P := by rw [hs, hs]

theorem old_cut (hP : IsStarProjection P) (hs : V * star V * P = P)
    (ht : star V * T * V = q • F) (hold : V * F = V) : P * T * P = q • P := by
  exact compress hP (by rw [sub_mul, one_mul, hs, sub_self]) ht (by rw [hold, hs])

theorem port_from_probes (gates : List R)
    (proper : ∀ X : R, star X * X = 0 → X = 0) (hP : IsStarProjection P)
    (hV : gates.prod * star gates.prod * gates.prod = gates.prod)
    (hz : (probes gates P).sum = 0)
    (ht : star gates.prod * T * gates.prod = q • (star gates.prod * gates.prod)) :
    P * T * P = q • P := by
  rw [probe_sum] at hz
  have hs := support_of_test proper hV hz
  rw [sub_mul, one_mul, sub_eq_zero] at hs
  exact port_cut hP hs.symm ht

end Terminal

#print axioms product_defect
#print axioms old_cut
#print axioms port_from_probes

end D0PortCut
