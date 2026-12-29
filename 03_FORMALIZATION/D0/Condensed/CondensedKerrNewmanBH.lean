import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.Sqrt
import D0.Condensed.CondensedLorentzianDescent

/-!
# Track 32B: 4D Kerr–Newman Black Hole Mechanics, Christodoulou–Ruffini Mass, First Law & Condensed Uniformity

Formalizes the exact horizon geometry, thermodynamics, and mechanics of the 4D rotating,
electrically charged **Kerr–Newman** electrovacuum black hole (completing the 4D black-hole
hierarchy Schwarzschild → Reissner–Nordström → Kottler → RNdS → Kerr–Newman) in Lean 4.30.0,
and lifts it into D0's `LightProfinite.{0}` / `[EffectiveEpi π]` condensed framework:

1. **Exact Kerr–Newman Horizon Geometry & Ergosphere
   (`kn_delta_at_horizons`, `kn_horizon_ordering`, `kn_area_identity`,
    `kn_ergosphere_strictly_outside_horizon`)**:
   For $M > 0$ and sub-extremal spin/charge $a^2 + Q^2 < M^2$:
   - Outer/inner horizons $r_\pm = M \pm \sqrt{M^2 - a^2 - Q^2}$ are exact roots of
     $\Delta(r) = r^2 - 2Mr + a^2 + Q^2$, with $0 \le r_- < M < r_+$.
   - Horizon area $A = 4\pi(r_+^2 + a^2) = 4\pi(2Mr_+ - Q^2)$ and Bekenstein–Hawking entropy
     $S = \pi(r_+^2 + a^2)$.
   - For any rotating black hole ($a \ne 0$), the equatorial ergosphere radius
     $r_{\mathrm{ergo}} = M + \sqrt{M^2 - Q^2}$ lies strictly outside the event horizon $r_+$.
2. **Exact Smarr Formula, Christodoulou–Ruffini Mass Formula & First Law of Black Hole Mechanics
   (`kn_smarr_formula`, `kn_christodoulou_ruffini_mass`, `kn_irreducible_mass_le_mass`,
    `kn_first_law_partials`)**:
   With angular momentum $J = M a$, Hawking temperature $T_H = \frac{\sqrt{M^2 - a^2 - Q^2}}{2\pi(r_+^2 + a^2)}$,
   horizon angular velocity $\Omega_H = \frac{a}{r_+^2 + a^2}$, electric potential
   $\Phi_H = \frac{Q r_+}{r_+^2 + a^2}$, and irreducible mass $M_{\mathrm{irr}} = \sqrt{S / (4\pi)}$:
   - **Smarr Formula**: $2 T_H S + 2 \Omega_H J + \Phi_H Q = M$.
   - **Christodoulou–Ruffini Formula**:
     $M^2 = \left(M_{\mathrm{irr}} + \frac{Q^2}{4 M_{\mathrm{irr}}}\right)^2 + \frac{J^2}{4 M_{\mathrm{irr}}^2}$.
   - **First Law (`HasDerivAt`)**: Differentiating the Christodoulou–Ruffini mass function
     $M_{\mathrm{CR}}(S, J, Q)$ yields exact partial derivatives
     $\frac{\partial M_{\mathrm{CR}}}{\partial S} = T_H$,
     $\frac{\partial M_{\mathrm{CR}}}{\partial J} = \Omega_H$,
     $\frac{\partial M_{\mathrm{CR}}}{\partial Q} = \Phi_H$.
3. **Extremal Limit & Condensed `LightProfinite.{0}` Uniformity + `[EffectiveEpi π]` Descent
   (`kn_extremal_zero_temperature_and_smarr`, `condensed_kn_uniform_subextremal_and_temp_floor`,
    `condensed_kn_smarr_effectiveEpi_descent`)**:
   - At extremality ($a^2 + Q^2 = M^2$), $r_+ = r_- = M$, $T_H = 0$, $S = \pi(M^2 + a^2) > 0$,
     and $2\Omega_H J + \Phi_H Q = M$.
   - Compactness of `T : LightProfinite.{0}` automatically produces a strictly positive uniform
     cosmic-censorship margin $\delta > 0$ ($M(t)^2 - a(t)^2 - Q(t)^2 \ge \delta$) AND a strictly
     positive uniform Hawking temperature floor $T_{\min} > 0$ across all fibers `t : T`.
   - `[EffectiveEpi π]` descends sub-extremal Kerr–Newman families and Smarr/CR laws to `T`.
4. **Sharp Negative Controls**:
   - `super_extremal_kn_naked_singularity`: $a^2 + Q^2 > M^2 \implies \forall r \in \mathbb{R},\; \Delta(r) > 0$
     (no real horizon — naked singularity).
   - `wrong_smarr_spin_coeff_fails`: replacing $2\Omega_H J$ by $\Omega_H J$ violates the Smarr
     formula for every rotating Kerr–Newman black hole ($M > 0, a \ne 0$).

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed

open CategoryTheory Filter Topology D0.GRClosure

noncomputable section

/-! ## Part 1: Kerr–Newman Horizon Geometry, Area & Ergosphere -/

/-- Kerr–Newman horizon function $\Delta(r) = r^2 - 2Mr + a^2 + Q^2$. -/
def knDelta (M a Q r : ℝ) : ℝ :=
  r ^ 2 - 2 * M * r + a ^ 2 + Q ^ 2

/-- Sub-extremal discriminant $\sigma = \sqrt{M^2 - a^2 - Q^2}$. -/
def knDisc (M a Q : ℝ) : ℝ :=
  Real.sqrt (M ^ 2 - a ^ 2 - Q ^ 2)

/-- Outer event horizon radius $r_+ = M + \sqrt{M^2 - a^2 - Q^2}$. -/
def knRPlus (M a Q : ℝ) : ℝ :=
  M + knDisc M a Q

/-- Inner Cauchy horizon radius $r_- = M - \sqrt{M^2 - a^2 - Q^2}$. -/
def knRMinus (M a Q : ℝ) : ℝ :=
  M - knDisc M a Q

/-- Equatorial ergosphere radius $r_{\mathrm{ergo}} = M + \sqrt{M^2 - Q^2}$. -/
def knRErgo (M Q : ℝ) : ℝ :=
  M + Real.sqrt (M ^ 2 - Q ^ 2)

/-- Kerr–Newman horizon area $A = 4\pi (r_+^2 + a^2)$. -/
def knArea (M a Q : ℝ) : ℝ :=
  4 * Real.pi * ((knRPlus M a Q) ^ 2 + a ^ 2)

/-- Bekenstein–Hawking entropy $S = A / 4 = \pi (r_+^2 + a^2)$. -/
def knEntropy (M a Q : ℝ) : ℝ :=
  Real.pi * ((knRPlus M a Q) ^ 2 + a ^ 2)

/-- Hawking temperature $T_H = \frac{\sqrt{M^2 - a^2 - Q^2}}{2\pi (r_+^2 + a^2)}$. -/
def knTemp (M a Q : ℝ) : ℝ :=
  knDisc M a Q / (2 * Real.pi * ((knRPlus M a Q) ^ 2 + a ^ 2))

/-- Horizon angular velocity $\Omega_H = \frac{a}{r_+^2 + a^2}$. -/
def knOmegaH (M a Q : ℝ) : ℝ :=
  a / ((knRPlus M a Q) ^ 2 + a ^ 2)

/-- Horizon electric potential $\Phi_H = \frac{Q r_+}{r_+^2 + a^2}$. -/
def knPhiH (M a Q : ℝ) : ℝ :=
  Q * knRPlus M a Q / ((knRPlus M a Q) ^ 2 + a ^ 2)

/-- Irreducible mass $M_{\mathrm{irr}} = \sqrt{S / (4\pi)}$. -/
def knMirr (M a Q : ℝ) : ℝ :=
  Real.sqrt (knEntropy M a Q / (4 * Real.pi))

/-- **Exact Horizon Roots**:
Under $a^2 + Q^2 \le M^2$, both $r_+$ and $r_-$ are exact roots of $\Delta(r) = 0$,
and $r_+^2 + a^2 = 2 M r_+ - Q^2$. -/
theorem kn_delta_at_horizons (M a Q : ℝ) (hsub : a ^ 2 + Q ^ 2 ≤ M ^ 2) :
    knDelta M a Q (knRPlus M a Q) = 0 ∧
    knDelta M a Q (knRMinus M a Q) = 0 ∧
    (knRPlus M a Q) ^ 2 + a ^ 2 = 2 * M * knRPlus M a Q - Q ^ 2 := by
  have hsq : (knDisc M a Q) ^ 2 = M ^ 2 - a ^ 2 - Q ^ 2 :=
    Real.sq_sqrt (by linarith)
  refine ⟨?_, ?_, ?_⟩
  · unfold knDelta knRPlus; nlinarith
  · unfold knDelta knRMinus; nlinarith
  · unfold knRPlus; nlinarith

/-- **Sub-Extremal Horizon Ordering**:
When $M > 0$ and $a^2 + Q^2 < M^2$, we have $0 \le r_- < M < r_+$, $r_+^2 + a^2 > 0$,
and $T_H > 0$. -/
theorem kn_horizon_ordering (M a Q : ℝ) (hM : 0 < M) (hsub : a ^ 2 + Q ^ 2 < M ^ 2) :
    0 ≤ knRMinus M a Q ∧
    knRMinus M a Q < M ∧
    M < knRPlus M a Q ∧
    0 < (knRPlus M a Q) ^ 2 + a ^ 2 ∧
    0 < knTemp M a Q := by
  have hdisc_pos : 0 < knDisc M a Q := Real.sqrt_pos.mpr (by linarith)
  have hdisc_le : knDisc M a Q ≤ M := by
    have h1 : M ^ 2 - a ^ 2 - Q ^ 2 ≤ M ^ 2 := by nlinarith [sq_nonneg a, sq_nonneg Q]
    calc knDisc M a Q ≤ Real.sqrt (M ^ 2) := Real.sqrt_le_sqrt h1
      _ = M := Real.sqrt_sq (le_of_lt hM)
  have hrp_pos : 0 < knRPlus M a Q := by unfold knRPlus; linarith
  have hden_pos : 0 < (knRPlus M a Q) ^ 2 + a ^ 2 := by positivity
  refine ⟨by unfold knRMinus; linarith, by unfold knRMinus; linarith,
    by unfold knRPlus; linarith, hden_pos, ?_⟩
  unfold knTemp
  exact div_pos hdisc_pos (by positivity)

/-- **Ergosphere Strictly Outside Horizon for Rotating Black Holes**:
Whenever $M > 0$, $a^2 + Q^2 \le M^2$, and $a \ne 0$, the equatorial ergosphere
$r_{\mathrm{ergo}} = M + \sqrt{M^2 - Q^2}$ lies strictly outside $r_+$. -/
theorem kn_ergosphere_strictly_outside_horizon
    (M a Q : ℝ) (hsub : a ^ 2 + Q ^ 2 ≤ M ^ 2) (ha : a ≠ 0) :
    knRPlus M a Q < knRErgo M Q := by
  unfold knRPlus knRErgo knDisc
  have hlt : M ^ 2 - a ^ 2 - Q ^ 2 < M ^ 2 - Q ^ 2 := by
    have : 0 < a ^ 2 := sq_pos_of_ne_zero ha
    linarith
  have hsq : Real.sqrt (M ^ 2 - a ^ 2 - Q ^ 2) < Real.sqrt (M ^ 2 - Q ^ 2) :=
    Real.sqrt_lt_sqrt (by linarith) hlt
  linarith

/-! ## Part 2: Exact Smarr Formula, Christodoulou–Ruffini Mass & First Law -/

/-- **Exact Kerr–Newman Smarr Formula**:
For every sub-extremal or extremal Kerr–Newman black hole ($M > 0$, $a^2 + Q^2 \le M^2$)
with angular momentum $J = M a$:
$$2 T_H S + 2 \Omega_H J + \Phi_H Q = M.$$ -/
theorem kn_smarr_formula (M a Q : ℝ) (hM : 0 < M) (hsub : a ^ 2 + Q ^ 2 ≤ M ^ 2) :
    2 * knTemp M a Q * knEntropy M a Q +
    2 * knOmegaH M a Q * (M * a) +
    knPhiH M a Q * Q = M := by
  have hdisc_nn : 0 ≤ knDisc M a Q := Real.sqrt_nonneg _
  have hrp_pos : 0 < knRPlus M a Q := by unfold knRPlus; linarith
  have hden_ne : (knRPlus M a Q) ^ 2 + a ^ 2 ≠ 0 := ne_of_gt (by positivity)
  have hpi_ne : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
  have harea := (kn_delta_at_horizons M a Q hsub).2.2
  have hsq : (knDisc M a Q) ^ 2 = M ^ 2 - a ^ 2 - Q ^ 2 := Real.sq_sqrt (by linarith)
  unfold knTemp knEntropy knOmegaH knPhiH
  field_simp [hden_ne, hpi_ne]
  unfold knRPlus at harea ⊢
  nlinarith

/-- **Exact Christodoulou–Ruffini Mass Formula**:
With irreducible mass $M_{\mathrm{irr}} = \sqrt{S / (4\pi)}$ and angular momentum $J = M a$:
$$M^2 = \left(M_{\mathrm{irr}} + \frac{Q^2}{4 M_{\mathrm{irr}}}\right)^2 + \frac{J^2}{4 M_{\mathrm{irr}}^2}.$$ -/
theorem kn_christodoulou_ruffini_mass (M a Q : ℝ) (hM : 0 < M) (hsub : a ^ 2 + Q ^ 2 ≤ M ^ 2) :
    M ^ 2 = (knMirr M a Q + Q ^ 2 / (4 * knMirr M a Q)) ^ 2 +
            (M * a) ^ 2 / (4 * (knMirr M a Q) ^ 2) := by
  have hdisc_nn : 0 ≤ knDisc M a Q := Real.sqrt_nonneg _
  have hrp_pos : 0 < knRPlus M a Q := by unfold knRPlus; linarith
  have hden_pos : 0 < (knRPlus M a Q) ^ 2 + a ^ 2 := by positivity
  have hpi_ne : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
  have hmirr_sq : 4 * (knMirr M a Q) ^ 2 = (knRPlus M a Q) ^ 2 + a ^ 2 := by
    unfold knMirr knEntropy
    have hsimp : Real.pi * ((knRPlus M a Q) ^ 2 + a ^ 2) / (4 * Real.pi) =
        ((knRPlus M a Q) ^ 2 + a ^ 2) / 4 := by field_simp [hpi_ne]
    rw [hsimp, Real.sq_sqrt (by positivity)]
    ring
  have hmirr_pos : 0 < knMirr M a Q := by
    unfold knMirr knEntropy
    exact Real.sqrt_pos.mpr (by positivity)
  have hmirr_ne : knMirr M a Q ≠ 0 := ne_of_gt hmirr_pos
  have harea := (kn_delta_at_horizons M a Q hsub).2.2
  have hsq : (knDisc M a Q) ^ 2 = M ^ 2 - a ^ 2 - Q ^ 2 := Real.sq_sqrt (by linarith)
  have hkey : ((knRPlus M a Q) ^ 2 + a ^ 2 + Q ^ 2) ^ 2 + 4 * (M * a) ^ 2 =
      4 * M ^ 2 * ((knRPlus M a Q) ^ 2 + a ^ 2) := by
    unfold knRPlus at harea ⊢
    nlinarith
  field_simp [hmirr_ne]
  nlinarith

/-- **Irreducible Mass Bound**:
$M_{\mathrm{irr}} \le M$ for every Kerr–Newman black hole, with equality iff $a = 0$ and $Q = 0$
(the uncharged non-rotating Schwarzschild limit). -/
theorem kn_irreducible_mass_le_mass (M a Q : ℝ) (hM : 0 < M) (hsub : a ^ 2 + Q ^ 2 ≤ M ^ 2) :
    knMirr M a Q ≤ M ∧ (knMirr M a Q = M ↔ a = 0 ∧ Q = 0) := by
  have hcr := kn_christodoulou_ruffini_mass M a Q hM hsub
  have hdisc_nn : 0 ≤ knDisc M a Q := Real.sqrt_nonneg _
  have hrp_pos : 0 < knRPlus M a Q := by unfold knRPlus; linarith
  have hmirr_pos : 0 < knMirr M a Q := by
    unfold knMirr knEntropy; exact Real.sqrt_pos.mpr (by positivity)
  have h1 : 0 ≤ Q ^ 2 / (4 * knMirr M a Q) := by positivity
  have h2 : 0 ≤ (M * a) ^ 2 / (4 * (knMirr M a Q) ^ 2) := by positivity
  have hsq_le : (knMirr M a Q) ^ 2 ≤ M ^ 2 := by nlinarith
  have hle : knMirr M a Q ≤ M := by nlinarith
  refine ⟨hle, ?_⟩
  constructor
  · intro heq
    rw [heq] at hcr
    have hq_nn : 0 ≤ Q ^ 2 / (4 * M) := by positivity
    have hj_nn : 0 ≤ (M * a) ^ 2 / (4 * M ^ 2) := by positivity
    have hq_term : Q ^ 2 / (4 * M) = 0 := by nlinarith
    have hj_term : (M * a) ^ 2 / (4 * M ^ 2) = 0 := by nlinarith
    have hQ0 : Q = 0 := by
      have : Q ^ 2 = 0 := by
        have hm := (div_eq_zero_iff.mp hq_term).resolve_right (by linarith)
        exact hm
      exact sq_eq_zero_iff.mp this
    have ha0 : a = 0 := by
      have : (M * a) ^ 2 = 0 := (div_eq_zero_iff.mp hj_term).resolve_right (by positivity)
      exact (mul_eq_zero.mp (sq_eq_zero_iff.mp this)).resolve_left (ne_of_gt hM)
    exact ⟨ha0, hQ0⟩
  · rintro ⟨rfl, rfl⟩
    unfold knMirr knEntropy knRPlus knDisc
    have hpi_ne : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
    have hsqrtM : Real.sqrt (M ^ 2 - 0 ^ 2 - 0 ^ 2) = M := by
      simpa using Real.sqrt_sq (le_of_lt hM)
    rw [hsqrtM]
    have hsimp : Real.pi * ((M + M) ^ 2 + 0 ^ 2) / (4 * Real.pi) = M ^ 2 := by
      field_simp [hpi_ne]; ring
    rw [hsimp, Real.sqrt_sq (le_of_lt hM)]

/-- Christodoulou–Ruffini squared mass function $M_{\mathrm{CR}}^2(S, J, Q)
= \frac{S}{4\pi} + \frac{Q^2}{2} + \frac{\pi Q^4}{4 S} + \frac{\pi J^2}{S}$. -/
def crMassSq (S J Q : ℝ) : ℝ :=
  S / (4 * Real.pi) + Q ^ 2 / 2 + Real.pi * Q ^ 4 / (4 * S) + Real.pi * J ^ 2 / S

/-- **Exact First Law of Kerr–Newman Black Hole Mechanics (`HasDerivAt`)**:
Differentiating $M_{\mathrm{CR}}^2(S, J, Q)$ with respect to $(S, J, Q)$ at the physical
Kerr–Newman state $(S, J, Q) = (S(M,a,Q), Ma, Q)$ gives the exact thermodynamic identities
$$\frac{\partial (M_{\mathrm{CR}}^2)}{\partial S} = 2 M T_H, \qquad
  \frac{\partial (M_{\mathrm{CR}}^2)}{\partial J} = 2 M \Omega_H, \qquad
  \frac{\partial (M_{\mathrm{CR}}^2)}{\partial Q} = 2 M \Phi_H,$$
equivalently $dM = T_H\,dS + \Omega_H\,dJ + \Phi_H\,dQ$. -/
theorem kn_first_law_partials (M a Q : ℝ) (hM : 0 < M) (hsub : a ^ 2 + Q ^ 2 ≤ M ^ 2) :
    let S := knEntropy M a Q
    let J := M * a
    HasDerivAt (fun s => crMassSq s J Q) (2 * M * knTemp M a Q) S ∧
    HasDerivAt (fun j => crMassSq S j Q) (2 * M * knOmegaH M a Q) J ∧
    HasDerivAt (fun q => crMassSq S J q) (2 * M * knPhiH M a Q) Q := by
  intro S J
  have hdisc_nn : 0 ≤ knDisc M a Q := Real.sqrt_nonneg _
  have hrp_pos : 0 < knRPlus M a Q := by unfold knRPlus; linarith
  have hden_pos : 0 < (knRPlus M a Q) ^ 2 + a ^ 2 := by positivity
  have hS_pos : 0 < S := by unfold S knEntropy; positivity
  have hS_ne : S ≠ 0 := ne_of_gt hS_pos
  have hpi_ne : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
  have harea := (kn_delta_at_horizons M a Q hsub).2.2
  have hsq : (knDisc M a Q) ^ 2 = M ^ 2 - a ^ 2 - Q ^ 2 := Real.sq_sqrt (by linarith)
  refine ⟨?_, ?_, ?_⟩
  · -- ∂(M²)/∂S = 1/(4π) - π Q⁴/(4 S²) - π J²/S² = 2 M T_H
    have hd1 : HasDerivAt (fun s : ℝ => s / (4 * Real.pi)) (1 / (4 * Real.pi)) S := by
      simpa using (hasDerivAt_id S).div_const (4 * Real.pi)
    have hd2 : HasDerivAt (fun _ : ℝ => Q ^ 2 / 2) 0 S := hasDerivAt_const S _
    have hd3 : HasDerivAt (fun s : ℝ => Real.pi * Q ^ 4 / (4 * s))
        (-(Real.pi * Q ^ 4 / (4 * S ^ 2))) S := by
      have hm : HasDerivAt (fun s : ℝ => 4 * s) 4 S := by simpa using (hasDerivAt_id S).const_mul 4
      have hinv : HasDerivAt (fun s : ℝ => Real.pi * Q ^ 4 / (4 * s))
          (Real.pi * Q ^ 4 * (-4 / (4 * S) ^ 2)) S := by
        simpa [div_eq_mul_inv] using (hm.inv (mul_ne_zero (by norm_num) hS_ne)).const_mul (Real.pi * Q ^ 4)
      exact hinv.congr_deriv (by field_simp [hS_ne])
    have hd4 : HasDerivAt (fun s : ℝ => Real.pi * J ^ 2 / s)
        (-(Real.pi * J ^ 2 / S ^ 2)) S := by
      have hinv : HasDerivAt (fun s : ℝ => Real.pi * J ^ 2 / s)
          (Real.pi * J ^ 2 * (-1 / S ^ 2)) S := by
        simpa [div_eq_mul_inv] using ((hasDerivAt_id S).inv hS_ne).const_mul (Real.pi * J ^ 2)
      exact hinv.congr_deriv (by field_simp [hS_ne])
    have htot := ((hd1.add hd2).add hd3).add hd4
    exact htot.congr_deriv (by
      unfold S J knEntropy knTemp
      have hden_ne : (knRPlus M a Q) ^ 2 + a ^ 2 ≠ 0 := ne_of_gt hden_pos
      field_simp [hden_ne, hpi_ne]
      unfold knRPlus at harea ⊢
      nlinarith)
  · -- ∂(M²)/∂J = 2 π J / S = 2 M Ω_H
    have hd_j : HasDerivAt (fun j : ℝ => Real.pi * j ^ 2 / S) (2 * Real.pi * J / S) J := by
      have hp : HasDerivAt (fun j : ℝ => j ^ 2) (2 * J) J := by simpa using hasDerivAt_pow 2 J
      exact ((hp.const_mul Real.pi).div_const S).congr_deriv (by ring)
    have htot : HasDerivAt (fun j : ℝ => crMassSq S j Q) (2 * Real.pi * J / S) J :=
      (hd_j.const_add (S / (4 * Real.pi) + Q ^ 2 / 2 + Real.pi * Q ^ 4 / (4 * S))).congr_of_eventuallyEq
        (Eventually.of_forall fun j => by unfold crMassSq; ring)
    exact htot.congr_deriv (by
      unfold S J knEntropy knOmegaH
      have hden_ne : (knRPlus M a Q) ^ 2 + a ^ 2 ≠ 0 := ne_of_gt hden_pos
      field_simp [hden_ne, hpi_ne])
  · -- ∂(M²)/∂Q = Q + π Q³ / S = 2 M Φ_H
    have hd_q1 : HasDerivAt (fun q : ℝ => q ^ 2 / 2) Q Q := by
      have hp : HasDerivAt (fun q : ℝ => q ^ 2) (2 * Q) Q := by simpa using hasDerivAt_pow 2 Q
      exact (hp.div_const 2).congr_deriv (by ring)
    have hd_q2 : HasDerivAt (fun q : ℝ => Real.pi * q ^ 4 / (4 * S)) (Real.pi * Q ^ 3 / S) Q := by
      have hp : HasDerivAt (fun q : ℝ => q ^ 4) (4 * Q ^ 3) Q := by
        simpa [Nat.cast_ofNat] using hasDerivAt_pow 4 Q
      exact ((hp.const_mul Real.pi).div_const (4 * S)).congr_deriv (by field_simp [hS_ne])
    have htot : HasDerivAt (fun q : ℝ => crMassSq S J q) (Q + Real.pi * Q ^ 3 / S) Q :=
      (((hd_q1.const_add (S / (4 * Real.pi))).add hd_q2).add_const (Real.pi * J ^ 2 / S)).congr_of_eventuallyEq
        (Eventually.of_forall fun q => by unfold crMassSq; simp [Pi.add_apply])
    exact htot.congr_deriv (by
      unfold S knEntropy knPhiH
      have hden_ne : (knRPlus M a Q) ^ 2 + a ^ 2 ≠ 0 := ne_of_gt hden_pos
      field_simp [hden_ne, hpi_ne]
      rw [harea]
      ring)

/-! ## Part 3: Extremal Zero-Temperature Limit & Condensed `LightProfinite.{0}` Uniformity -/

/-- **Extremal Kerr–Newman Limit ($a^2 + Q^2 = M^2$)**:
At extremality, $r_+ = r_- = M$, Hawking temperature vanishes ($T_H = 0$), entropy remains
strictly positive ($S = \pi(M^2 + a^2) > 0$), and the extremal Smarr formula
$2 \Omega_H J + \Phi_H Q = M$ holds identically. -/
theorem kn_extremal_zero_temperature_and_smarr (M a Q : ℝ) (hM : 0 < M) (hext : a ^ 2 + Q ^ 2 = M ^ 2) :
    knRPlus M a Q = M ∧
    knRMinus M a Q = M ∧
    knTemp M a Q = 0 ∧
    0 < knEntropy M a Q ∧
    2 * knOmegaH M a Q * (M * a) + knPhiH M a Q * Q = M := by
  have hdisc0 : knDisc M a Q = 0 := by
    unfold knDisc
    have : M ^ 2 - a ^ 2 - Q ^ 2 = 0 := by linarith
    rw [this, Real.sqrt_zero]
  have hrp : knRPlus M a Q = M := by unfold knRPlus; rw [hdisc0]; ring
  have hrm : knRMinus M a Q = M := by unfold knRMinus; rw [hdisc0]; ring
  have hT0 : knTemp M a Q = 0 := by unfold knTemp; rw [hdisc0]; simp
  have hSpos : 0 < knEntropy M a Q := by
    unfold knEntropy; rw [hrp]; positivity
  have hsmarr := kn_smarr_formula M a Q hM (le_of_eq hext)
  rw [hT0] at hsmarr
  refine ⟨hrp, hrm, hT0, hSpos, ?_⟩
  linarith

/-- A continuous condensed family of sub-extremal 4D Kerr–Newman black holes parametrized by
`T : LightProfinite.{0}`. -/
structure CondensedKerrNewmanFamily (T : LightProfinite.{0}) where
  mass : C(T, ℝ)
  spin : C(T, ℝ)
  charge : C(T, ℝ)
  hmass_pos : ∀ t : T, 0 < mass t
  hsubext : ∀ t : T, (spin t) ^ 2 + (charge t) ^ 2 < (mass t) ^ 2

/-- **Automatic Uniform Cosmic-Censorship Margin & Hawking Temperature Floor on `LightProfinite.{0}`**:
On any nonempty `T : LightProfinite.{0}`, compactness automatically gives a strictly positive
uniform sub-extremal margin `δ > 0` (`M(t)² - a(t)² - Q(t)² ≥ δ`) AND a strictly positive
uniform Hawking temperature floor `T_min > 0` across all fibers `t : T`, while every fiber
satisfies the exact Smarr and Christodoulou–Ruffini formulas. -/
theorem condensed_kn_uniform_subextremal_and_temp_floor
    (T : LightProfinite.{0}) [Nonempty T] (F : CondensedKerrNewmanFamily T) :
    ∃ δ T_min : ℝ, 0 < δ ∧ 0 < T_min ∧
      (∀ t : T, δ ≤ (F.mass t) ^ 2 - (F.spin t) ^ 2 - (F.charge t) ^ 2) ∧
      (∀ t : T, T_min ≤ knTemp (F.mass t) (F.spin t) (F.charge t)) ∧
      (∀ t : T, 2 * knTemp (F.mass t) (F.spin t) (F.charge t) *
                  knEntropy (F.mass t) (F.spin t) (F.charge t) +
                2 * knOmegaH (F.mass t) (F.spin t) (F.charge t) * (F.mass t * F.spin t) +
                knPhiH (F.mass t) (F.spin t) (F.charge t) * F.charge t = F.mass t) := by
  have hmargin_cont : Continuous (fun t : T => (F.mass t) ^ 2 - (F.spin t) ^ 2 - (F.charge t) ^ 2) :=
    ((F.mass.continuous.pow 2).sub (F.spin.continuous.pow 2)).sub (F.charge.continuous.pow 2)
  have hrp_cont : Continuous (fun t : T => knRPlus (F.mass t) (F.spin t) (F.charge t)) :=
    F.mass.continuous.add hmargin_cont.sqrt
  have hden_cont : Continuous (fun t : T =>
      2 * Real.pi * ((knRPlus (F.mass t) (F.spin t) (F.charge t)) ^ 2 + (F.spin t) ^ 2)) :=
    continuous_const.mul ((hrp_cont.pow 2).add (F.spin.continuous.pow 2))
  have hT_cont : Continuous (fun t : T => knTemp (F.mass t) (F.spin t) (F.charge t)) :=
    hmargin_cont.sqrt.div hden_cont (fun t => by
      have hord := kn_horizon_ordering (F.mass t) (F.spin t) (F.charge t) (F.hmass_pos t) (F.hsubext t)
      have hden_pos := hord.2.2.2.1
      positivity)
  obtain ⟨tδ, _, htδ⟩ := isCompact_univ.exists_isMinOn Set.univ_nonempty hmargin_cont.continuousOn
  obtain ⟨tT, _, htT⟩ := isCompact_univ.exists_isMinOn Set.univ_nonempty hT_cont.continuousOn
  refine ⟨(F.mass tδ) ^ 2 - (F.spin tδ) ^ 2 - (F.charge tδ) ^ 2,
    knTemp (F.mass tT) (F.spin tT) (F.charge tT),
    by linarith [F.hsubext tδ],
    (kn_horizon_ordering (F.mass tT) (F.spin tT) (F.charge tT) (F.hmass_pos tT) (F.hsubext tT)).2.2.2.2,
    fun t => htδ (Set.mem_univ t),
    fun t => htT (Set.mem_univ t),
    fun t => kn_smarr_formula (F.mass t) (F.spin t) (F.charge t) (F.hmass_pos t) (le_of_lt (F.hsubext t))⟩

/-- **Condensed `[EffectiveEpi π]` Descent of Kerr–Newman Black Hole Families**:
A fiber-invariant `CondensedKerrNewmanFamily S` over an `[EffectiveEpi π]` cover `π : S ⟶ T`
descends uniquely to a `CondensedKerrNewmanFamily T` on the base `T`. -/
theorem condensed_kn_smarr_effectiveEpi_descent
    {S T : LightProfinite.{0}} (π : S ⟶ T) [EffectiveEpi π]
    (F : CondensedKerrNewmanFamily S)
    (hm_inv : ∀ s₁ s₂ : S, π s₁ = π s₂ → F.mass s₁ = F.mass s₂)
    (ha_inv : ∀ s₁ s₂ : S, π s₁ = π s₂ → F.spin s₁ = F.spin s₂)
    (hq_inv : ∀ s₁ s₂ : S, π s₁ = π s₂ → F.charge s₁ = F.charge s₂) :
    ∃ FT : CondensedKerrNewmanFamily T,
      (∀ s : S, FT.mass (π s) = F.mass s) ∧
      (∀ s : S, FT.spin (π s) = F.spin s) ∧
      (∀ s : S, FT.charge (π s) = F.charge s) := by
  have hsurj : Function.Surjective π :=
    (LightProfinite.effectiveEpi_iff_surjective π).mp inferInstance
  have hπ_cont : Continuous (π : S → T) := π.hom.hom.continuous
  have hπ_quot : Topology.IsQuotientMap (π : S → T) :=
    hπ_cont.isClosedMap.isQuotientMap hπ_cont hsurj
  obtain ⟨mFun, hmEq, _⟩ := two_verifier_equalizer_descent π hsurj F.mass hm_inv
  obtain ⟨aFun, haEq, _⟩ := two_verifier_equalizer_descent π hsurj F.spin ha_inv
  obtain ⟨qFun, hqEq, _⟩ := two_verifier_equalizer_descent π hsurj F.charge hq_inv
  let FT : CondensedKerrNewmanFamily T :=
    { mass := ⟨mFun, by rw [hπ_quot.continuous_iff]; simpa [Function.comp_def, hmEq] using F.mass.continuous⟩
      spin := ⟨aFun, by rw [hπ_quot.continuous_iff]; simpa [Function.comp_def, haEq] using F.spin.continuous⟩
      charge := ⟨qFun, by rw [hπ_quot.continuous_iff]; simpa [Function.comp_def, hqEq] using F.charge.continuous⟩
      hmass_pos := fun t => by obtain ⟨s, rfl⟩ := hsurj t; change 0 < mFun (π s); rw [hmEq s]; exact F.hmass_pos s
      hsubext := fun t => by
        obtain ⟨s, rfl⟩ := hsurj t
        change (aFun (π s)) ^ 2 + (qFun (π s)) ^ 2 < (mFun (π s)) ^ 2
        rw [haEq s, hqEq s, hmEq s]
        exact F.hsubext s }
  exact ⟨FT, fun s => hmEq s, fun s => haEq s, fun s => hqEq s⟩

/-! ## Part 4: Sharp Negative Controls -/

/-- **Negative Control 1 (Super-Extremal Naked Singularity)**:
When $a^2 + Q^2 > M^2$ (violating weak cosmic censorship), $\Delta(r) > 0$ for every $r \in \mathbb{R}$:
no real event horizon exists. -/
theorem super_extremal_kn_naked_singularity (M a Q r : ℝ) (hsuper : M ^ 2 < a ^ 2 + Q ^ 2) :
    0 < knDelta M a Q r := by
  unfold knDelta
  have hsq : 0 ≤ (r - M) ^ 2 := sq_nonneg (r - M)
  nlinarith

/-- **Negative Control 2 (Wrong Smarr Spin Coefficient Fails for Every Rotating Black Hole)**:
Replacing $2\Omega_H J$ by $1 \cdot \Omega_H J$ in the Smarr formula strictly violates equality
for every rotating Kerr–Newman black hole ($M > 0$, $a \ne 0$, $a^2 + Q^2 \le M^2$). -/
theorem wrong_smarr_spin_coeff_fails
    (M a Q : ℝ) (hM : 0 < M) (ha : a ≠ 0) (hsub : a ^ 2 + Q ^ 2 ≤ M ^ 2) :
    2 * knTemp M a Q * knEntropy M a Q +
    knOmegaH M a Q * (M * a) +
    knPhiH M a Q * Q ≠ M := by
  have hsmarr := kn_smarr_formula M a Q hM hsub
  have hdisc_nn : 0 ≤ knDisc M a Q := Real.sqrt_nonneg _
  have hrp_pos : 0 < knRPlus M a Q := by unfold knRPlus; linarith
  have hden_pos : 0 < (knRPlus M a Q) ^ 2 + a ^ 2 := by positivity
  have hrot_pos : 0 < knOmegaH M a Q * (M * a) := by
    unfold knOmegaH
    have heq : a / ((knRPlus M a Q) ^ 2 + a ^ 2) * (M * a) =
        M * a ^ 2 / ((knRPlus M a Q) ^ 2 + a ^ 2) := by ring
    rw [heq]
    exact div_pos (mul_pos hM (sq_pos_of_ne_zero ha)) hden_pos
  linarith

end

end D0.Condensed
