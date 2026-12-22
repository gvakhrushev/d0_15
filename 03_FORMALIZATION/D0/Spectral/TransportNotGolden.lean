import Mathlib.RingTheory.Polynomial.RationalRoot
import D0.Algebra.GaloisPhiNontrivial

/-!
# The transport cubic has no root in ℚ(√5)

A root `a+b√5` with `b≠0` would produce the rational root `−2a` of the
same cubic. Its monicity and reduction modulo 5 exclude rational roots.

**Retraction retained.** This concerns field membership. A construction
driven by golden recursion can produce integer matrices with cubic
eigenvalues. The earlier claim excluding that construction is withdrawn.
-/

namespace D0.Spectral.TransportNotGolden

def transport (x : ℚ) : ℚ := x ^ 3 - 359 * x - 2574
def reduced (x : ℚ) : ℚ := 4 * x ^ 3 - 359 * x + 1287

/-- Monicity reduces rational roots to integers. A single reduction
modulo 5 then rules out every integer at once. -/
theorem transport_no_integer_root (n : ℤ) : n ^ 3 - 359 * n - 2574 ≠ 0 := by
  have h : ∀ x : ZMod 5, x ^ 3 - 359 * x - 2574 ≠ 0 := by decide
  intro he
  apply h n
  exact_mod_cast congrArg (Int.cast : ℤ → ZMod 5) he

open Polynomial in
theorem transport_no_rational_root (q : ℚ) : transport q ≠ 0 := by
  let f : Polynomial ℤ := X^3 - (C 359 * X + C 2574)
  have hm : f.Monic := by
    apply monic_X_pow_sub
    apply lt_of_le_of_lt (b := (1 : WithBot ℕ))
    · compute_degree
    · decide
  intro h
  unfold transport at h
  have he : aeval q f = 0 := by simp [f, map_ofNat, ← sub_sub, h]
  obtain ⟨n, hn, _⟩ := exists_integer_of_is_root_of_monic hm he
  change q = (n : ℚ) at hn
  rw [hn] at h
  exact transport_no_integer_root n (by exact_mod_cast h)

/-- The component equation is just the same cubic at `−2a`. -/
theorem reduced_no_rational_root (a : ℚ) : reduced a ≠ 0 := by
  intro h
  apply transport_no_rational_root (-2*a)
  unfold transport
  unfold reduced at h
  linear_combination -2 * h

/-- **The substitution step.** If the `√5` component vanishes with `b ≠ 0`, then `5b² = 359 − 3a²`,
and the rational component becomes the reduced cubic (up to the factor `−2`). -/
theorem golden_component_reduction (a b : ℚ) (hb : b ≠ 0)
    (h2 : 3 * a ^ 2 * b + 5 * b ^ 3 - 359 * b = 0) :
    5 * b ^ 2 = 359 - 3 * a ^ 2 ∧
    (a ^ 3 + 15 * a * b ^ 2 - 359 * a - 2574 = 0 → reduced a = 0) := by
  have hfac : b * (3 * a ^ 2 + 5 * b ^ 2 - 359) = 0 := by ring_nf; linarith [h2]
  have hz : 3 * a ^ 2 + 5 * b ^ 2 - 359 = 0 := by
    rcases mul_eq_zero.mp hfac with h | h
    · exact absurd h hb
    · exact h
  have hb2 : 5 * b ^ 2 = 359 - 3 * a ^ 2 := by linarith
  refine ⟨hb2, ?_⟩
  intro h1
  have : a ^ 3 + 3 * a * (5 * b ^ 2) - 359 * a - 2574 = 0 := by linarith [h1]
  rw [hb2] at this
  unfold reduced
  linarith [this]

/-- Independent rational and irrational coefficients cannot both vanish. -/
theorem no_golden_components (a b : ℚ)
    (h₁ : a^3 + 15*a*b^2 - 359*a - 2574 = 0)
    (h₂ : 3*a^2*b + 5*b^3 - 359*b = 0) : False := by
  by_cases hb : b = 0
  · exact transport_no_rational_root a (by simpa [hb, transport] using h₁)
  exact reduced_no_rational_root a ((golden_component_reduction a b hb h₂).2 h₁)

theorem no_golden_transport_mode (a b : ℚ) :
    let x := (a : ℝ) + b * Real.sqrt 5
    x^3 - 359*x - 2574 ≠ 0 := by
  intro x h
  let u := a^3 + 15*a*b^2 - 359*a - 2574
  let v := 3*a^2*b + 5*b^3 - 359*b
  have he : (u : ℝ) + v * Real.sqrt 5 = 0 := by
    dsimp [u, v]
    push_cast
    unfold x at h
    linear_combination h - (3*a*b^2 + b^3 * Real.sqrt 5) * D0.sqrt_five_sq
  by_cases hv : v = 0
  · rw [hv, Rat.cast_zero, zero_mul, add_zero] at he
    exact no_golden_components a b (show u = 0 by exact_mod_cast he) hv
  apply D0.irrational_sqrt_five
  refine ⟨-u/v, ?_⟩
  push_cast
  rw [div_eq_iff (by exact_mod_cast hv : (v : ℝ) ≠ 0)]
  linarith

/-- **The three modes are real and separated**, bracketed by integer sign changes:
one root in `(21, 22)`, one in `(-10, -9)`, one in `(-13, -12)`. -/
theorem transport_roots_bracketed :
    transport 21 < 0 ∧ 0 < transport 22 ∧
    0 < transport (-10) ∧ transport (-9) < 0 ∧
    transport (-13) < 0 ∧ 0 < transport (-12) := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> · unfold transport; norm_num

end D0.Spectral.TransportNotGolden
