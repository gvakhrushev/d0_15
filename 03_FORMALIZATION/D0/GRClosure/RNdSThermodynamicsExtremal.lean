import D0.GRClosure.ReissnerNordstromDeSitterHorizons
import Mathlib.Analysis.SpecialFunctions.Sqrt

/-!
# Track 27A. Charged radial roots and prescribed thermodynamic functions

Research draft. Set `Λ = 0` in the charged profile of Track 26. For `M > 0`
the two displayed radii are distinct positive roots precisely when
`0 < Q² < M²`. At zero charge the smaller candidate is zero, outside
the nonzero radial domain. At `Q² = M²` the candidates coincide at a
double root. Above that threshold the profile is positive for `r > 0`.
These local and algebraic tests do not identify event or Cauchy horizons,
describe gravitational collapse or prove cosmic censorship.

Entropy, temperature and potential are definitions with fixed normalizations.
The Smarr identity extends to the extremal case. The two derivative identities
use a strictly positive discriminant. Neither the normalization nor a physical
realization of this family follows from these calculations.
-/

namespace D0.GRClosure.RNdSThermodynamicsExtremal

open D0.GRClosure.ReissnerNordstromDeSitterHorizons

/-- Upper candidate radius. The real root test below checks the discriminant. -/
noncomputable def rnRPlus (M Q : ℝ) : ℝ := M + Real.sqrt (M ^ 2 - Q ^ 2)

/-- Lower candidate radius. At zero charge and positive mass this is zero. -/
noncomputable def rnRMinus (M Q : ℝ) : ℝ := M - Real.sqrt (M ^ 2 - Q ^ 2)

/-- Prescribed entropy `S = π r₊²`. -/
noncomputable def rnEntropy (M Q : ℝ) : ℝ := Real.pi * (rnRPlus M Q) ^ 2

/-- Prescribed temperature `T = |A′(r₊)|/(4π)`. -/
noncomputable def rnTemp (M Q : ℝ) : ℝ := |deriv (rndsA M Q 0) (rnRPlus M Q)| / (4 * Real.pi)

/-- Prescribed potential `Φ = Q/r₊`. -/
noncomputable def rnPhiPlus (M Q : ℝ) : ℝ := Q / rnRPlus M Q

/-! ## Radial roots -/

private lemma rn_completed_square (M Q r : ℝ) (hr : r ≠ 0) :
    rndsA M Q 0 r = ((r - M) ^ 2 + (Q ^ 2 - M ^ 2)) / r ^ 2 := by
  unfold rndsA
  field_simp [hr]
  ring

/-- At nonzero radius the two real candidates exhaust the roots.
When the discriminant is negative neither candidate is a root. -/
theorem rn_radial_roots_iff (M Q r : ℝ) (hr : r ≠ 0) :
    rndsA M Q 0 r = 0 ↔
      Q ^ 2 ≤ M ^ 2 ∧ (r = rnRMinus M Q ∨ r = rnRPlus M Q) := by
  rw [rn_completed_square M Q r hr, div_eq_iff (pow_ne_zero 2 hr), zero_mul]
  unfold rnRMinus rnRPlus
  constructor
  · intro h
    have hs : Q ^ 2 ≤ M ^ 2 := by linarith [sq_nonneg (r - M)]
    have hsq : (r - M) ^ 2 = Real.sqrt (M ^ 2 - Q ^ 2) ^ 2 := by
      rw [Real.sq_sqrt (sub_nonneg.mpr hs)]
      linarith
    refine ⟨hs, ?_⟩
    rcases sq_eq_sq_iff_eq_or_eq_neg.mp hsq with heq | heq
    · right; linarith
    · left; linarith
  · rintro ⟨hs, hr'⟩
    have hsq := Real.sq_sqrt (sub_nonneg.mpr hs)
    rcases hr' with rfl | rfl <;> nlinarith

/-- Sharp parameter range for two distinct, ordered positive radii. -/
theorem rn_radii_order_iff (M Q : ℝ) :
    0 < rnRMinus M Q ∧ rnRMinus M Q < rnRPlus M Q ↔
      0 < M ∧ Q ≠ 0 ∧ Q ^ 2 < M ^ 2 := by
  unfold rnRMinus rnRPlus
  constructor
  · rintro ⟨hm, hlt⟩
    have hΔ : 0 < Real.sqrt (M ^ 2 - Q ^ 2) := by linarith
    have hM : 0 < M := by linarith
    refine ⟨hM, ?_, sub_pos.mp (Real.sqrt_pos.mp hΔ)⟩
    intro hQ
    simp [hQ, Real.sqrt_sq hM.le] at hm
  · rintro ⟨hM, hQ, hsub⟩
    have hΔ := Real.sqrt_pos.mpr (sub_pos.mpr hsub)
    have hlt : Real.sqrt (M ^ 2 - Q ^ 2) < M := by
      apply lt_of_pow_lt_pow_left₀ 2 hM.le
      rw [Real.sq_sqrt (sub_nonneg.mpr hsub.le)]
      linarith [sq_pos_of_ne_zero hQ]
    exact ⟨sub_pos.mpr hlt, by linarith⟩

/-- For zero charge the only nonzero root is `2M`. -/
theorem rn_uncharged_radii (M : ℝ) (hM : 0 < M) :
    rnRMinus M 0 = 0 ∧ rnRPlus M 0 = 2 * M ∧
    ∀ r : ℝ, r ≠ 0 → (rndsA M 0 0 r = 0 ↔ r = 2 * M) := by
  have hm : rnRMinus M 0 = 0 := by simp [rnRMinus, Real.sqrt_sq hM.le]
  have hp : rnRPlus M 0 = 2 * M := by simp [rnRPlus, Real.sqrt_sq hM.le, two_mul]
  refine ⟨hm, hp, ?_⟩
  intro r hr
  rw [rn_radial_roots_iff M 0 r hr, hm, hp]
  simp [hr, sq_nonneg]

/-- Vieta identities and the nonzero root tests also hold at equality. -/
theorem rn_horizons_of_le (M Q : ℝ) (hM : 0 < M) (hsub : Q ^ 2 ≤ M ^ 2) :
    0 < rnRPlus M Q ∧
    rnRMinus M Q + rnRPlus M Q = 2 * M ∧
    rnRMinus M Q * rnRPlus M Q = Q ^ 2 ∧
    rndsA M Q 0 (rnRPlus M Q) = 0 ∧
    (rnRMinus M Q ≠ 0 → rndsA M Q 0 (rnRMinus M Q) = 0) := by
  have hp : 0 < rnRPlus M Q := by unfold rnRPlus; positivity
  refine ⟨hp, ?_, ?_, (rn_radial_roots_iff M Q _ hp.ne').mpr ⟨hsub, Or.inr rfl⟩,
    fun hr => (rn_radial_roots_iff M Q _ hr).mpr ⟨hsub, Or.inl rfl⟩⟩
  · unfold rnRMinus rnRPlus; ring
  · unfold rnRMinus rnRPlus
    nlinarith [Real.sq_sqrt (sub_nonneg.mpr hsub)]

/-- The smaller candidate is tested only when it is nonzero. -/
theorem rn_horizons_exact (M Q : ℝ) (hM : 0 < M) (hsub : Q ^ 2 < M ^ 2) :
    0 < rnRPlus M Q ∧
    rnRMinus M Q + rnRPlus M Q = 2 * M ∧
    rnRMinus M Q * rnRPlus M Q = Q ^ 2 ∧
    rndsA M Q 0 (rnRPlus M Q) = 0 ∧
    (rnRMinus M Q ≠ 0 → rndsA M Q 0 (rnRMinus M Q) = 0) := by
  exact rn_horizons_of_le M Q hM hsub.le

/-! ## Smarr identity and differentiation of the prescribed functions -/

/-- Evaluate the slope for a nonnegative discriminant and a nonzero upper radius. -/
lemma rnTemp_eq_of_le (M Q : ℝ) (hr : rnRPlus M Q ≠ 0)
    (hsub : Q ^ 2 ≤ M ^ 2) :
    rnTemp M Q = Real.sqrt (M ^ 2 - Q ^ 2) / (2 * Real.pi * (rnRPlus M Q) ^ 2) := by
  have hd : deriv (rndsA M Q 0) (rnRPlus M Q) =
      2 * Real.sqrt (M ^ 2 - Q ^ 2) / (rnRPlus M Q) ^ 2 := by
    rw [deriv_rndsA_eq _ _ _ _ hr]
    field_simp [hr]
    unfold rnRPlus
    nlinarith [Real.sq_sqrt (sub_nonneg.mpr hsub)]
  unfold rnTemp
  rw [hd, abs_of_nonneg (by positivity)]
  ring

lemma rnTemp_eq (M Q : ℝ) (hM : 0 < M) (hsub : Q ^ 2 < M ^ 2) :
    rnTemp M Q = Real.sqrt (M ^ 2 - Q ^ 2) / (2 * Real.pi * (rnRPlus M Q) ^ 2) := by
  exact rnTemp_eq_of_le M Q (rn_horizons_exact M Q hM hsub).1.ne' hsub.le

/-- Smarr identity including the extremal case. -/
theorem rn_smarr_of_le (M Q : ℝ) (hr : rnRPlus M Q ≠ 0)
    (hsub : Q ^ 2 ≤ M ^ 2) :
    2 * rnTemp M Q * rnEntropy M Q + rnPhiPlus M Q * Q = M := by
  rw [rnTemp_eq_of_le M Q hr hsub]
  unfold rnEntropy rnPhiPlus
  field_simp [Real.pi_pos.ne', hr]
  unfold rnRPlus
  nlinarith [Real.sq_sqrt (sub_nonneg.mpr hsub)]

/-- Smarr identity on the positive-mass subextremal family. -/
theorem rn_smarr_exact (M Q : ℝ) (hM : 0 < M) (hsub : Q ^ 2 < M ^ 2) :
    2 * rnTemp M Q * rnEntropy M Q + rnPhiPlus M Q * Q = M := by
  exact rn_smarr_of_le M Q (rn_horizons_exact M Q hM hsub).1.ne' hsub.le

/-- A common chain rule for the two partial derivative identities below. -/
private lemma rn_first_law_along {m q : ℝ → ℝ} {m' q' t : ℝ}
    (hm : HasDerivAt m m' t) (hq : HasDerivAt q q' t)
    (hr : rnRPlus (m t) (q t) ≠ 0) (hsub : q t ^ 2 < m t ^ 2) :
    rnTemp (m t) (q t) * deriv (fun x => rnEntropy (m x) (q x)) t +
      rnPhiPlus (m t) (q t) * q' = m' := by
  have hdisc := sub_pos.mpr hsub
  have hd : HasDerivAt (fun x => m x ^ 2 - q x ^ 2)
      (2 * m t * m' - 2 * q t * q') t := by
    simpa using (hm.pow 2).fun_sub (hq.pow 2)
  have hrad : HasDerivAt (fun x => rnRPlus (m x) (q x))
      (m' + (2 * m t * m' - 2 * q t * q') / (2 * Real.sqrt (m t ^ 2 - q t ^ 2))) t :=
    hm.fun_add (hd.sqrt hdisc.ne')
  have hs : HasDerivAt (fun x => rnEntropy (m x) (q x))
      (Real.pi * (2 * rnRPlus (m t) (q t) *
        (m' + (2 * m t * m' - 2 * q t * q') / (2 * Real.sqrt (m t ^ 2 - q t ^ 2))))) t := by
    simpa [rnEntropy] using (hrad.pow 2).const_mul Real.pi
  rw [rnTemp_eq_of_le _ _ hr hsub.le, hs.deriv]
  unfold rnPhiPlus
  have hΔ := Real.sqrt_pos.mpr hdisc
  field_simp [Real.pi_pos.ne', hr, hΔ.ne']
  unfold rnRPlus
  ring

/-- Fixed charge identity `T ∂S/∂M = 1`. -/
theorem rn_first_law_dM_exact (M Q : ℝ) (hM : 0 < M) (hsub : Q ^ 2 < M ^ 2) :
    rnTemp M Q * deriv (fun x => rnEntropy x Q) M = 1 := by
  have hr := (rn_horizons_exact M Q hM hsub).1.ne'
  simpa using rn_first_law_along (hasDerivAt_id M) (hasDerivAt_const M Q) hr hsub

/-- Fixed mass identity `T ∂S/∂Q + Φ = 0`. -/
theorem rn_first_law_dQ_exact (M Q : ℝ) (hM : 0 < M) (hsub : Q ^ 2 < M ^ 2) :
    rnTemp M Q * deriv (fun q => rnEntropy M q) Q + rnPhiPlus M Q = 0 := by
  have hr := (rn_horizons_exact M Q hM hsub).1.ne'
  simpa using rn_first_law_along (hasDerivAt_const Q M) (hasDerivAt_id Q) hr hsub

/-! ## Extremal and superextremal cases -/

/-- Evaluation at equality, with the prescribed temperature normalization. -/
theorem rn_extremal_zero_temp (M Q : ℝ) (hM : 0 < M) (hext : Q ^ 2 = M ^ 2) :
    rnRPlus M Q = M ∧
    rndsA M Q 0 M = 0 ∧
    deriv (rndsA M Q 0) M = 0 ∧
    rnTemp M Q = 0 := by
  have hrP : rnRPlus M Q = M := by
    unfold rnRPlus; rw [hext, sub_self, Real.sqrt_zero, add_zero]
  have hf : rndsA M Q 0 M = 0 := by
    simpa only [hrP] using (rn_horizons_of_le M Q hM hext.le).2.2.2.1
  have hd : deriv (rndsA M Q 0) M = 0 := by
    rw [deriv_rndsA_eq M Q 0 M (ne_of_gt hM)]
    field_simp [ne_of_gt hM]; nlinarith [hext]
  refine ⟨hrP, hf, hd, ?_⟩
  unfold rnTemp; rw [hrP, hd]; norm_num

/-- Both radii coincide and the nonzero second derivative completes the double-root test. -/
theorem rn_extremal_double_root (M Q : ℝ) (hM : 0 < M) (hext : Q ^ 2 = M ^ 2) :
    rnRMinus M Q = M ∧ rnRPlus M Q = M ∧ rndsA M Q 0 M = 0 ∧
    deriv (rndsA M Q 0) M = 0 ∧ deriv (deriv (rndsA M Q 0)) M = 2 / M ^ 2 ∧
    0 < deriv (deriv (rndsA M Q 0)) M := by
  obtain ⟨hp, hf, hd, _⟩ := rn_extremal_zero_temp M Q hM hext
  have hd2 : deriv (deriv (rndsA M Q 0)) M = 2 / M ^ 2 := by
    rw [deriv2_rndsA_eq _ _ _ _ hM.ne', hext]
    field_simp
    ring
  exact ⟨by simp [rnRMinus, hext], hp, hf, hd, hd2, by rw [hd2]; positivity⟩

/-- For `Q² > M²` the radial profile is positive throughout the positive axis. -/
theorem rn_naked_singularity_no_horizon (M Q r : ℝ)
    (hsuper : M ^ 2 < Q ^ 2) (hr : 0 < r) :
    0 < rndsA M Q 0 r := by
  rw [rn_completed_square _ _ _ hr.ne']
  exact div_pos (add_pos_of_nonneg_of_pos (sq_nonneg _) (sub_pos.mpr hsuper))
    (sq_pos_of_pos hr)

/-- For the fixed functions, dropping the charge term preserves Smarr exactly at zero charge. -/
theorem rn_smarr_without_charge_iff (M Q : ℝ) (hr : rnRPlus M Q ≠ 0)
    (hsub : Q ^ 2 ≤ M ^ 2) :
    2 * rnTemp M Q * rnEntropy M Q = M ↔ Q = 0 := by
  have hs := rn_smarr_of_le M Q hr hsub
  unfold rnPhiPlus at hs
  constructor
  · intro h
    by_contra hQ
    exact mul_ne_zero (div_ne_zero hQ hr) hQ (by linarith)
  · intro hQ
    subst Q
    simpa using hs

/-- Nonzero charge prevents that deletion on the subextremal family. -/
theorem rn_smarr_missing_charge_term_fails (M Q : ℝ) (hM : 0 < M)
    (hsub : Q ^ 2 < M ^ 2) (hQ : Q ≠ 0) :
    2 * rnTemp M Q * rnEntropy M Q ≠ M := by
  have hr := (rn_horizons_exact M Q hM hsub).1.ne'
  exact mt (rn_smarr_without_charge_iff M Q hr hsub.le).mp hQ

end D0.GRClosure.RNdSThermodynamicsExtremal
