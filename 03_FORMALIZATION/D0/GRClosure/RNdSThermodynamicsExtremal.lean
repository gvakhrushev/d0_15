import D0.GRClosure.ReissnerNordstromDeSitterHorizons
import Mathlib.Analysis.SpecialFunctions.Pow.Deriv

/-!
# Track 27A: 4D Reissner–Nordström Thermodynamics, First Law, Smarr Formula & Cosmic Censorship

Extends `D0.GRClosure.ReissnerNordstromDeSitterHorizons` (`Λ = 0` specialization) with:

1. **Exact outer and inner horizons** `r_± = M ± √(M² - Q²)` for `0 ≤ |Q| < M`:
   `f(r_+) = f(r_-) = 0`, `0 < r_+`, `r_- + r_+ = 2M`, `r_- r_+ = Q²` (`rn_horizons_exact`).
2. **Exact Bekenstein–Hawking entropy, Hawking temperature & horizon potential**:
   `S = π r_+²`, `T_H = κ(r_+)/(2π) = (r_+ - r_-)/(4π r_+²)`, `Φ_+ = Q / r_+`.
3. **Exact Reissner–Nordström Smarr Formula**:
   `2 T_H S + Φ_+ Q = M` (`rn_smarr_exact`).
4. **Exact First Law of Black Hole Thermodynamics (`dM = T_H dS + Φ_+ dQ`)**:
   - at fixed `Q`: `T_H · (∂S/∂M) = 1` (`rn_first_law_dM_exact`)
   - at fixed `M`: `T_H · (∂S/∂Q) + Φ_+ = 0` (`rn_first_law_dQ_exact`)
   computed rigorously via Mathlib's `deriv`.
5. **Exact extremal Reissner–Nordström limit** (`rn_extremal_zero_temp`):
   for `M > 0` and `Q² = M²`, `f(M) = 0`, `f'(M) = 0`, and `κ(M) = 0` (zero temperature).
6. **Two sharp negative controls**:
   - `rn_naked_singularity_no_horizon`: for `Q² > M²`, `f(r) > 0` for all `r > 0`
     (no event horizon — cosmic censorship boundary).
   - `rn_smarr_missing_charge_term_fails`: for `Q ≠ 0`, `2 T_H S ≠ M`
     (the electrostatic work term `Φ_+ Q` is strictly required in the Smarr formula).

Zero `sorry`, zero custom axioms.
-/

namespace D0.GRClosure.RNdSThermodynamicsExtremal

open D0.GRClosure.ReissnerNordstromDeSitterHorizons

/-- Outer horizon radius `r_+(M, Q) = M + √(M² - Q²)`. -/
noncomputable def rnRPlus (M Q : ℝ) : ℝ := M + Real.sqrt (M ^ 2 - Q ^ 2)

/-- Inner (Cauchy) horizon radius `r_-(M, Q) = M - √(M² - Q²)`. -/
noncomputable def rnRMinus (M Q : ℝ) : ℝ := M - Real.sqrt (M ^ 2 - Q ^ 2)

/-- Bekenstein–Hawking entropy `S = π r_+²`. -/
noncomputable def rnEntropy (M Q : ℝ) : ℝ := Real.pi * (rnRPlus M Q) ^ 2

/-- Hawking temperature `T_H = |f'(r_+)| / (4π)`. -/
noncomputable def rnTemp (M Q : ℝ) : ℝ := |deriv (rndsA M Q 0) (rnRPlus M Q)| / (4 * Real.pi)

/-- Electrostatic potential at the outer horizon `Φ_+ = Q / r_+`. -/
noncomputable def rnPhiPlus (M Q : ℝ) : ℝ := Q / rnRPlus M Q

/-- **Exact Outer and Inner Horizons of 4D Reissner–Nordström (`Λ = 0`)**. -/
theorem rn_horizons_exact (M Q : ℝ) (hM : 0 < M) (hsub : Q ^ 2 < M ^ 2) :
    0 < rnRPlus M Q ∧
    rnRMinus M Q + rnRPlus M Q = 2 * M ∧
    rnRMinus M Q * rnRPlus M Q = Q ^ 2 ∧
    rndsA M Q 0 (rnRPlus M Q) = 0 ∧
    (rnRMinus M Q ≠ 0 → rndsA M Q 0 (rnRMinus M Q) = 0) := by
  set Δ := Real.sqrt (M ^ 2 - Q ^ 2)
  have hdisc : 0 < M ^ 2 - Q ^ 2 := by linarith
  have hΔ_pos : 0 < Δ := Real.sqrt_pos.mpr hdisc
  have hΔ_sq : Δ ^ 2 = M ^ 2 - Q ^ 2 := Real.sq_sqrt (le_of_lt hdisc)
  have hrP_pos : 0 < M + Δ := by linarith
  have hsum : (M - Δ) + (M + Δ) = 2 * M := by ring
  have hprod : (M - Δ) * (M + Δ) = Q ^ 2 := by nlinarith [hΔ_sq]
  have hf_eq : ∀ r : ℝ, r ≠ 0 → rndsA M Q 0 r = (r ^ 2 - 2 * M * r + Q ^ 2) / r ^ 2 := by
    intro r hr; unfold rndsA; field_simp [hr]; ring
  refine ⟨hrP_pos, hsum, hprod, ?_, ?_⟩
  · unfold rnRPlus; rw [hf_eq (M + Δ) (ne_of_gt hrP_pos)]
    have hnum : (M + Δ) ^ 2 - 2 * M * (M + Δ) + Q ^ 2 = 0 := by nlinarith [hΔ_sq]
    rw [hnum, zero_div]
  · intro hne
    unfold rnRMinus at hne ⊢
    rw [hf_eq (M - Δ) hne]
    have hnum : (M - Δ) ^ 2 - 2 * M * (M - Δ) + Q ^ 2 = 0 := by nlinarith [hΔ_sq]
    rw [hnum, zero_div]

lemma rnTemp_eq (M Q : ℝ) (hM : 0 < M) (hsub : Q ^ 2 < M ^ 2) :
    rnTemp M Q = Real.sqrt (M ^ 2 - Q ^ 2) / (2 * Real.pi * (rnRPlus M Q) ^ 2) := by
  set Δ := Real.sqrt (M ^ 2 - Q ^ 2)
  have hdisc : 0 < M ^ 2 - Q ^ 2 := by linarith
  have hΔ_pos : 0 < Δ := Real.sqrt_pos.mpr hdisc
  have hΔ_sq : Δ ^ 2 = M ^ 2 - Q ^ 2 := Real.sq_sqrt (le_of_lt hdisc)
  have hrP_pos : 0 < rnRPlus M Q := by unfold rnRPlus; linarith
  have hpi : 0 < Real.pi := Real.pi_pos
  unfold rnTemp
  rw [deriv_rndsA_eq M Q 0 (rnRPlus M Q) (ne_of_gt hrP_pos)]
  have hd : 2 * M / (rnRPlus M Q) ^ 2 - 2 * Q ^ 2 / (rnRPlus M Q) ^ 3 - 2 * 0 / 3 * rnRPlus M Q =
      2 * Δ / (rnRPlus M Q) ^ 2 := by
    have hrP_def : rnRPlus M Q = M + Δ := rfl
    rw [hrP_def]
    field_simp [ne_of_gt (show 0 < M + Δ by linarith)]
    nlinarith [hΔ_sq]
  rw [hd, abs_of_pos (by positivity)]
  field_simp [ne_of_gt hpi, ne_of_gt hrP_pos]
  ring

/-- **Exact Reissner–Nordström Smarr Formula**: `2 T_H S + Φ_+ Q = M`. -/
theorem rn_smarr_exact (M Q : ℝ) (hM : 0 < M) (hsub : Q ^ 2 < M ^ 2) :
    2 * rnTemp M Q * rnEntropy M Q + rnPhiPlus M Q * Q = M := by
  rw [rnTemp_eq M Q hM hsub]
  unfold rnEntropy rnPhiPlus
  set Δ := Real.sqrt (M ^ 2 - Q ^ 2)
  have hdisc : 0 < M ^ 2 - Q ^ 2 := by linarith
  have hΔ_pos : 0 < Δ := Real.sqrt_pos.mpr hdisc
  have hΔ_sq : Δ ^ 2 = M ^ 2 - Q ^ 2 := Real.sq_sqrt (le_of_lt hdisc)
  have hrP_pos : 0 < rnRPlus M Q := by unfold rnRPlus; linarith
  have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
  field_simp [hpi, ne_of_gt hrP_pos]
  unfold rnRPlus
  nlinarith [hΔ_sq]

/-- **Exact First Law of Black Hole Thermodynamics (fixed `Q`)**: `T_H · (∂S/∂M) = 1`. -/
theorem rn_first_law_dM_exact (M Q : ℝ) (hM : 0 < M) (hsub : Q ^ 2 < M ^ 2) :
    rnTemp M Q * deriv (fun x => rnEntropy x Q) M = 1 := by
  rw [rnTemp_eq M Q hM hsub]
  set Δ := Real.sqrt (M ^ 2 - Q ^ 2)
  have hdisc : 0 < M ^ 2 - Q ^ 2 := by linarith
  have hΔ_pos : 0 < Δ := Real.sqrt_pos.mpr hdisc
  have hrP_pos : 0 < rnRPlus M Q := by unfold rnRPlus; linarith
  have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
  have hdisc_d : HasDerivAt (fun x : ℝ => x ^ 2 - Q ^ 2) (2 * M) M := by
    have hp : HasDerivAt (fun x : ℝ => x ^ 2) (2 * M) M := by simpa using hasDerivAt_pow 2 M
    simpa using hp.fun_sub (hasDerivAt_const M (Q ^ 2))
  have hsqrt_d : HasDerivAt (fun x : ℝ => Real.sqrt (x ^ 2 - Q ^ 2)) (M / Δ) M := by
    have hrp := hdisc_d.rpow_const (p := (1 : ℝ) / 2) (Or.inl (ne_of_gt hdisc))
    have hfun : (fun x : ℝ => Real.sqrt (x ^ 2 - Q ^ 2)) =
        (fun x : ℝ => (x ^ 2 - Q ^ 2) ^ ((1 : ℝ) / 2)) := by
      ext x; exact Real.sqrt_eq_rpow _
    rw [hfun]
    convert hrp using 1
    have hpow : (M ^ 2 - Q ^ 2) ^ ((1 : ℝ) / 2 - 1) = Δ⁻¹ := by
      rw [show (1 : ℝ) / 2 - 1 = -((1 : ℝ) / 2) by norm_num, Real.rpow_neg (le_of_lt hdisc),
        ← Real.sqrt_eq_rpow]
    rw [hpow]
    field_simp [ne_of_gt hΔ_pos]
  have hrP_d : HasDerivAt (fun x => rnRPlus x Q) (1 + M / Δ) M := by
    exact (hasDerivAt_id M).fun_add hsqrt_d
  have hS_d : HasDerivAt (fun x => rnEntropy x Q) (2 * Real.pi * rnRPlus M Q * (1 + M / Δ)) M := by
    have hsq := hrP_d.pow 2
    have h := hsq.const_mul Real.pi
    convert h using 1
    ring
  rw [hS_d.deriv]
  field_simp [hpi, ne_of_gt hrP_pos, ne_of_gt hΔ_pos]
  unfold rnRPlus
  ring

/-- **Exact First Law of Black Hole Thermodynamics (fixed `M`)**:
`T_H · (∂S/∂Q) + Φ_+ = 0`. -/
theorem rn_first_law_dQ_exact (M Q : ℝ) (hM : 0 < M) (hsub : Q ^ 2 < M ^ 2) :
    rnTemp M Q * deriv (fun q => rnEntropy M q) Q + rnPhiPlus M Q = 0 := by
  rw [rnTemp_eq M Q hM hsub]
  unfold rnPhiPlus
  set Δ := Real.sqrt (M ^ 2 - Q ^ 2)
  have hdisc : 0 < M ^ 2 - Q ^ 2 := by linarith
  have hΔ_pos : 0 < Δ := Real.sqrt_pos.mpr hdisc
  have hrP_pos : 0 < rnRPlus M Q := by unfold rnRPlus; linarith
  have hpi : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
  have hdisc_d : HasDerivAt (fun q : ℝ => M ^ 2 - q ^ 2) (-2 * Q) Q := by
    have hp : HasDerivAt (fun q : ℝ => q ^ 2) (2 * Q) Q := by simpa using hasDerivAt_pow 2 Q
    have h := (hasDerivAt_const Q (M ^ 2)).fun_sub hp
    convert h using 1
    ring
  have hsqrt_d : HasDerivAt (fun q : ℝ => Real.sqrt (M ^ 2 - q ^ 2)) (-Q / Δ) Q := by
    have hrp := hdisc_d.rpow_const (p := (1 : ℝ) / 2) (Or.inl (ne_of_gt hdisc))
    have hfun : (fun q : ℝ => Real.sqrt (M ^ 2 - q ^ 2)) =
        (fun q : ℝ => (M ^ 2 - q ^ 2) ^ ((1 : ℝ) / 2)) := by
      ext q; exact Real.sqrt_eq_rpow _
    rw [hfun]
    convert hrp using 1
    have hpow : (M ^ 2 - Q ^ 2) ^ ((1 : ℝ) / 2 - 1) = Δ⁻¹ := by
      rw [show (1 : ℝ) / 2 - 1 = -((1 : ℝ) / 2) by norm_num, Real.rpow_neg (le_of_lt hdisc),
        ← Real.sqrt_eq_rpow]
    rw [hpow]
    field_simp [ne_of_gt hΔ_pos]
  have hrP_d : HasDerivAt (fun q => rnRPlus M q) (-Q / Δ) Q := by
    have h := (hasDerivAt_const Q M).fun_add hsqrt_d
    convert h using 1
    ring
  have hS_d : HasDerivAt (fun q => rnEntropy M q) (2 * Real.pi * rnRPlus M Q * (-Q / Δ)) Q := by
    have hsq := hrP_d.pow 2
    have h := hsq.const_mul Real.pi
    convert h using 1
    ring
  rw [hS_d.deriv]
  field_simp [hpi, ne_of_gt hrP_pos, ne_of_gt hΔ_pos]
  ring

/-- **Exact Extremal Reissner–Nordström Limit**:
For `M > 0` and `Q² = M²`, `r_+ = M` is a double root with zero Hawking temperature. -/
theorem rn_extremal_zero_temp (M Q : ℝ) (hM : 0 < M) (hext : Q ^ 2 = M ^ 2) :
    rnRPlus M Q = M ∧
    rndsA M Q 0 M = 0 ∧
    deriv (rndsA M Q 0) M = 0 ∧
    rnTemp M Q = 0 := by
  have hrP : rnRPlus M Q = M := by
    unfold rnRPlus; rw [hext, sub_self, Real.sqrt_zero, add_zero]
  have hf : rndsA M Q 0 M = 0 := by
    unfold rndsA; field_simp [ne_of_gt hM]; nlinarith [hext]
  have hd : deriv (rndsA M Q 0) M = 0 := by
    rw [deriv_rndsA_eq M Q 0 M (ne_of_gt hM)]
    field_simp [ne_of_gt hM]; nlinarith [hext]
  refine ⟨hrP, hf, hd, ?_⟩
  unfold rnTemp; rw [hrP, hd]; norm_num

/-! ## Part 2: Sharp Negative Controls -/

/-- **Negative Control 1 (Cosmic Censorship Boundary)**:
For `Q² > M²`, `f(r) > 0` for all `r > 0` (no event horizon exists). -/
theorem rn_naked_singularity_no_horizon (M Q r : ℝ)
    (hsuper : M ^ 2 < Q ^ 2) (hr : 0 < r) :
    0 < rndsA M Q 0 r := by
  unfold rndsA
  have h1 : 1 - 2 * M / r + Q ^ 2 / r ^ 2 - 0 / 3 * r ^ 2 =
      ((r - M) ^ 2 + (Q ^ 2 - M ^ 2)) / r ^ 2 := by
    field_simp [ne_of_gt hr]; ring
  rw [h1]
  have hnum : 0 < (r - M) ^ 2 + (Q ^ 2 - M ^ 2) := by
    nlinarith [sq_nonneg (r - M)]
  have hden : 0 < r ^ 2 := sq_pos_of_pos hr
  exact div_pos hnum hden

/-- **Negative Control 2**: For any nonzero charge `Q ≠ 0`, dropping the electrostatic work term
`Φ_+ Q` strictly violates the Smarr formula (`2 T_H S ≠ M`). -/
theorem rn_smarr_missing_charge_term_fails (M Q : ℝ) (hM : 0 < M)
    (hsub : Q ^ 2 < M ^ 2) (hQ : Q ≠ 0) :
    2 * rnTemp M Q * rnEntropy M Q ≠ M := by
  have hsmarr := rn_smarr_exact M Q hM hsub
  have hwork_pos : 0 < rnPhiPlus M Q * Q := by
    unfold rnPhiPlus
    have hrP_pos : 0 < rnRPlus M Q := (rn_horizons_exact M Q hM hsub).1
    have hQ2 : 0 < Q ^ 2 := sq_pos_of_ne_zero hQ
    have : Q / rnRPlus M Q * Q = Q ^ 2 / rnRPlus M Q := by ring
    rw [this]
    exact div_pos hQ2 hrP_pos
  linarith

end D0.GRClosure.RNdSThermodynamicsExtremal
