import Application

/-! The finite scalar response is determined up to its total. Use the
existing owners on their actual rational domain. -/
set_option autoImplicit false
noncomputable section
namespace D0Audit.Splitter.Device
open D0
variable {I H : Type} [Fintype I] {D : Device I H} {u : H}

/-- Recovery agrees with the derived weight exactly for one common
multiple. Its size is not fixed by the normalized outcomes. -/
theorem raw_iff (square : ∀ j, D.out u j = ‖D.amp u j‖ ^ 2) (raw : I → ℝ) :
    (∀ j, D.out u j * ∑ i, raw i = raw j) ↔
      ∀ j, raw j = (∑ i, raw i) * ‖D.amp u j‖ ^ 2 := by
  constructor <;> intro h j <;> simpa only [square, mul_comm, eq_comm] using h j

/-- The interface has rational weights. Only apply it if the response
in this experiment really is a rational array with positive total. -/
theorem rational_readout (square : ∀ j, D.out u j = ‖D.amp u j‖ ^ 2)
    (r : FinitePositiveResponse I)
    (supplied : ∀ j, (r.response j : ℝ) = (finiteResponseTotal r : ℝ) * ‖D.amp u j‖^2)
    (q : FiniteBornReadout r) (j : I) : (q.probability j : ℝ) = D.out u j := by
  rw [finite_born_readout_unique_on_finite_outcomes r q, finiteResponseBornWeight, square,
    Rat.cast_div, supplied]
  have pos : (0 : ℝ) < (finiteResponseTotal r : ℝ) := by exact_mod_cast r.total_positive
  field_simp

/-- Concrete bridge on the intersection of the domains. One rational
phase pair per actually delivered fine label. No coarse-grained interference. -/
theorem fine_labels {S : Type} [Fintype S] [Unique S]
    (square : ∀ j, D.out u j = ‖D.amp u j‖ ^ 2)
    (A : FiniteAmplitudeEffectFrame I S)
    (signal : ∀ j, D.amp u j =
      ⟨(A.amp j default).re, (A.amp j default).im⟩)
    (q : FiniteAmplitudeBornReadout A) (j : I) : (q.probability j : ℝ) = D.out u j := by
  have terms (i : I) : (finiteAmplitudeResponse A i : ℝ) = ‖D.amp u i‖ ^ 2 := by
    rw [Complex.sq_norm, Complex.normSq_apply, signal]
    simp [finiteAmplitudeResponse, amplitudeNormSq]
  have total : (finiteResponseTotal (finiteAmplitudePositiveResponse A) : ℝ) = 1 := by
    change ((∑ i, finiteAmplitudeResponse A i : ℚ) : ℝ) = 1
    rw [Rat.cast_sum]
    simp_rw [terms, ← square]
    exact D.one u
  apply rational_readout square (finiteAmplitudePositiveResponse A) _ q j
  intro i
  rw [total, one_mul]
  exact terms i

end D0Audit.Splitter.Device
