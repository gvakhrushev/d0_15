import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.Sqrt
import D0.Condensed.CondensedLorentzianDescent

/-!
# Track 32B. Roots and mass identities for Kerr–Newman parameters

Research draft. The polynomial, radius formulas, area, entropy, temperature
and potentials below are inputs. We classify the real roots of the polynomial
and compare the two supplied outer radii. The formulas are total functions
in Lean, including at negative radicands and zero denominators. Root and
derivative claims carry their own domain assumptions.

For positive mass and `a² + Q² ≤ M²` we verify the Smarr and mass identities.
We also compute three separate partial derivatives of the squared mass and
of its positive square root at the prescribed state. At extremality these are
derivatives in independent ambient variables `S, J, Q`. No differentiability
of the radius as a function of `M, a, Q` at a double root is assumed.

Compactness and descent concern continuous parameter triples. No spacetime
metric, Einstein–Maxwell solution, global horizon, singularity visibility,
cosmic censorship or physical thermodynamic law is established here.
-/

namespace D0.Condensed

open CategoryTheory Filter Topology D0.GRClosure

noncomputable section

/-! ## A quadratic and the associated formulas -/

/-- Supplied radial polynomial. -/
def knDelta (M a Q r : ℝ) : ℝ :=
  r ^ 2 - 2 * M * r + a ^ 2 + Q ^ 2

/-- The nonnegative square root of the radicand, zero also for negative inputs. -/
def knDisc (M a Q : ℝ) : ℝ :=
  Real.sqrt (M ^ 2 - a ^ 2 - Q ^ 2)

/-- Candidate larger root. -/
def knRPlus (M a Q : ℝ) : ℝ :=
  M + knDisc M a Q

/-- Candidate smaller root. The zero root is allowed. -/
def knRMinus (M a Q : ℝ) : ℝ :=
  M - knDisc M a Q

/-- Prescribed equatorial static-limit radius. -/
def knRErgo (M Q : ℝ) : ℝ :=
  M + Real.sqrt (M ^ 2 - Q ^ 2)

/-- Area formula evaluated at the candidate larger root. -/
def knArea (M a Q : ℝ) : ℝ :=
  4 * Real.pi * ((knRPlus M a Q) ^ 2 + a ^ 2)

/-- Entropy formula in the convention `S = A/4`. -/
def knEntropy (M a Q : ℝ) : ℝ :=
  Real.pi * ((knRPlus M a Q) ^ 2 + a ^ 2)

/-- Prescribed temperature formula. -/
def knTemp (M a Q : ℝ) : ℝ :=
  knDisc M a Q / (2 * Real.pi * ((knRPlus M a Q) ^ 2 + a ^ 2))

/-- Angular velocity formula. -/
def knOmegaH (M a Q : ℝ) : ℝ :=
  a / ((knRPlus M a Q) ^ 2 + a ^ 2)

/-- Electric potential formula. -/
def knPhiH (M a Q : ℝ) : ℝ :=
  Q * knRPlus M a Q / ((knRPlus M a Q) ^ 2 + a ^ 2)

/-- Irreducible mass defined from the prescribed entropy. -/
def knMirr (M a Q : ℝ) : ℝ :=
  Real.sqrt (knEntropy M a Q / (4 * Real.pi))

/-- Nonnegative radicand gives two polynomial roots, possibly equal. -/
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

/-- A root must satisfy the radicand condition. This excludes spurious
values obtained by applying the total real square root to a negative input. -/
theorem kn_delta_root_iff (M a Q r : ℝ) :
    knDelta M a Q r = 0 ↔
      a ^ 2 + Q ^ 2 ≤ M ^ 2 ∧ (r = knRPlus M a Q ∨ r = knRMinus M a Q) := by
  constructor
  · intro h
    unfold knDelta at h
    have hsub : a ^ 2 + Q ^ 2 ≤ M ^ 2 := by linarith [sq_nonneg (r - M)]
    have hsq : (r - M) ^ 2 = (knDisc M a Q) ^ 2 := by
      rw [knDisc, Real.sq_sqrt (by linarith)]
      linarith
    refine ⟨hsub, ?_⟩
    unfold knRPlus knRMinus
    rcases sq_eq_sq_iff_eq_or_eq_neg.mp hsq with hp | hm
    · left; linarith
    · right; linarith
  · rintro ⟨hsub, rfl | rfl⟩
    · exact (kn_delta_at_horizons M a Q hsub).1
    · exact (kn_delta_at_horizons M a Q hsub).2.1

/-- At positive mass the smaller root can vanish. In particular the
strict radicand condition alone does not give two positive radii. -/
theorem kn_inner_zero_iff (M a Q : ℝ) (hM : 0 < M) :
    knRMinus M a Q = 0 ↔ a = 0 ∧ Q = 0 := by
  constructor
  · intro hz
    have hd : knDisc M a Q = M := (sub_eq_zero.mp hz).symm
    have hrad : 0 < M ^ 2 - a ^ 2 - Q ^ 2 := Real.sqrt_pos.mp (hd.symm ▸ hM : 0 < knDisc M a Q)
    have hsq : (knDisc M a Q) ^ 2 = M ^ 2 - a ^ 2 - Q ^ 2 := Real.sq_sqrt hrad.le
    rw [hd] at hsq
    constructor <;> apply sq_eq_zero_iff.mp <;> linarith [sq_nonneg a, sq_nonneg Q]
  · rintro ⟨rfl, rfl⟩
    simp [knRMinus, knDisc, Real.sqrt_sq hM.le]

/-- The area and entropy formulas agree with the polynomial root identity. -/
theorem kn_area_identity (M a Q : ℝ) (hsub : a ^ 2 + Q ^ 2 ≤ M ^ 2) :
    knArea M a Q = 4 * knEntropy M a Q ∧
      knArea M a Q = 4 * Real.pi * (2 * M * knRPlus M a Q - Q ^ 2) := by
  unfold knArea knEntropy
  exact ⟨by ring, by rw [(kn_delta_at_horizons M a Q hsub).2.2]⟩

private theorem kn_rplus_pos {M : ℝ} (hM : 0 < M) (a Q : ℝ) : 0 < knRPlus M a Q :=
  add_pos_of_pos_of_nonneg hM (Real.sqrt_nonneg _)

/-- At positive mass a positive radicand orders the roots and gives positive temperature. -/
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
  have hrp_pos := kn_rplus_pos hM a Q
  have hden_pos : 0 < (knRPlus M a Q) ^ 2 + a ^ 2 := by positivity
  refine ⟨by unfold knRMinus; linarith, by unfold knRMinus; linarith,
    by unfold knRPlus; linarith, hden_pos, ?_⟩
  unfold knTemp
  exact div_pos hdisc_pos (by positivity)

/-- For nonzero spin the equatorial formula exceeds the larger root.
The numerical comparison does not require a positive mass. -/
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

/-! ## Algebraic identities and partial derivatives -/

/-- Smarr identity for the given scalar formulas with `J = M a`. -/
theorem kn_smarr_formula (M a Q : ℝ) (hM : 0 < M) (hsub : a ^ 2 + Q ^ 2 ≤ M ^ 2) :
    2 * knTemp M a Q * knEntropy M a Q +
    2 * knOmegaH M a Q * (M * a) +
    knPhiH M a Q * Q = M := by
  have hrp_pos := kn_rplus_pos hM a Q
  have hden_ne : (knRPlus M a Q) ^ 2 + a ^ 2 ≠ 0 := ne_of_gt (by positivity)
  have hpi_ne : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
  have harea := (kn_delta_at_horizons M a Q hsub).2.2
  have hsq : (knDisc M a Q) ^ 2 = M ^ 2 - a ^ 2 - Q ^ 2 := Real.sq_sqrt (by linarith)
  unfold knTemp knEntropy knOmegaH knPhiH
  field_simp [hden_ne, hpi_ne]
  unfold knRPlus at harea ⊢
  nlinarith

private theorem kn_mass_numerator (M a Q : ℝ) (hsub : a ^ 2 + Q ^ 2 ≤ M ^ 2) :
    ((knRPlus M a Q) ^ 2 + a ^ 2 + Q ^ 2) ^ 2 + 4 * (M * a) ^ 2 =
      4 * M ^ 2 * ((knRPlus M a Q) ^ 2 + a ^ 2) := by
  have h := (kn_delta_at_horizons M a Q hsub).2.2
  rw [show (knRPlus M a Q) ^ 2 + a ^ 2 + Q ^ 2 = 2 * M * knRPlus M a Q by linarith]
  ring

/-- Christodoulou–Ruffini identity for the supplied irreducible mass. -/
theorem kn_christodoulou_ruffini_mass (M a Q : ℝ) (hM : 0 < M) (hsub : a ^ 2 + Q ^ 2 ≤ M ^ 2) :
    M ^ 2 = (knMirr M a Q + Q ^ 2 / (4 * knMirr M a Q)) ^ 2 +
            (M * a) ^ 2 / (4 * (knMirr M a Q) ^ 2) := by
  have hrp_pos := kn_rplus_pos hM a Q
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
  have hkey := kn_mass_numerator M a Q hsub
  rw [← hmirr_sq] at hkey
  field_simp [hmirr_pos.ne']
  linarith only [hkey]

/-- The irreducible mass equals the mass precisely at zero spin and charge. -/
theorem kn_irreducible_mass_le_mass (M a Q : ℝ) (hM : 0 < M) (hsub : a ^ 2 + Q ^ 2 ≤ M ^ 2) :
    knMirr M a Q ≤ M ∧ (knMirr M a Q = M ↔ a = 0 ∧ Q = 0) := by
  have hcr := kn_christodoulou_ruffini_mass M a Q hM hsub
  have hrp_pos := kn_rplus_pos hM a Q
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

/-- Squared mass as a function of three independent real coordinates. -/
def crMassSq (S J Q : ℝ) : ℝ :=
  S / (4 * Real.pi) + Q ^ 2 / 2 + Real.pi * Q ^ 4 / (4 * S) + Real.pi * J ^ 2 / S

/-- The independent-coordinate mass formula returns `M²` at the input state.
This value is needed before taking the derivative of its square root. -/
theorem kn_crMassSq_eq (M a Q : ℝ) (hM : 0 < M) (hsub : a ^ 2 + Q ^ 2 ≤ M ^ 2) :
    crMassSq (knEntropy M a Q) (M * a) Q = M ^ 2 := by
  have hrp_pos := kn_rplus_pos hM a Q
  have hden : (knRPlus M a Q) ^ 2 + a ^ 2 ≠ 0 := by positivity
  unfold crMassSq knEntropy
  field_simp [Real.pi_ne_zero, hden]
  linarith only [kn_mass_numerator M a Q hsub]

/-- The partial derivatives of `crMassSq` at the chosen triple are `2 M` times
the supplied temperature, angular velocity and electric potential. -/
theorem kn_first_law_partials (M a Q : ℝ) (hM : 0 < M) (hsub : a ^ 2 + Q ^ 2 ≤ M ^ 2) :
    let S := knEntropy M a Q
    let J := M * a
    HasDerivAt (fun s => crMassSq s J Q) (2 * M * knTemp M a Q) S ∧
    HasDerivAt (fun j => crMassSq S j Q) (2 * M * knOmegaH M a Q) J ∧
    HasDerivAt (fun q => crMassSq S J q) (2 * M * knPhiH M a Q) Q := by
  intro S J
  have hrp_pos := kn_rplus_pos hM a Q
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

private theorem kn_sqrt_mass_deriv {M x y : ℝ} {f : ℝ → ℝ} (hM : 0 < M)
    (hval : f x = M ^ 2) (hder : HasDerivAt f (2 * M * y) x) :
    HasDerivAt (fun z => Real.sqrt (f z)) y x := by
  have hne : f x ≠ 0 := by rw [hval]; positivity
  apply (hder.sqrt hne).congr_deriv
  rw [hval, Real.sqrt_sq hM.le]
  field_simp [hM.ne']

/-- The three partial derivatives of the positive square root, evaluated
at the chosen point. The other two ambient coordinates are held fixed in
each derivative. This calculation prescribes no physical process. -/
theorem kn_mass_partials (M a Q : ℝ) (hM : 0 < M) (hsub : a ^ 2 + Q ^ 2 ≤ M ^ 2) :
    let S := knEntropy M a Q
    let J := M * a
    HasDerivAt (fun s => Real.sqrt (crMassSq s J Q)) (knTemp M a Q) S ∧
    HasDerivAt (fun j => Real.sqrt (crMassSq S j Q)) (knOmegaH M a Q) J ∧
    HasDerivAt (fun q => Real.sqrt (crMassSq S J q)) (knPhiH M a Q) Q := by
  intro S J
  obtain ⟨hS, hJ, hQ⟩ := kn_first_law_partials M a Q hM hsub
  have hv := kn_crMassSq_eq M a Q hM hsub
  exact ⟨kn_sqrt_mass_deriv hM hv hS, kn_sqrt_mass_deriv hM hv hJ,
    kn_sqrt_mass_deriv hM hv hQ⟩

/-! ## Extremal substitution and compact families -/

/-- Direct evaluation at the double root for positive mass. This is an
identity at equality, with no limiting family required. -/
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

/-- Three continuous parameters with positive mass and positive radicand. -/
structure CondensedKerrNewmanFamily (T : LightProfinite.{0}) where
  mass : C(T, ℝ)
  spin : C(T, ℝ)
  charge : C(T, ℝ)
  hmass_pos : ∀ t : T, 0 < mass t
  hsubext : ∀ t : T, (spin t) ^ 2 + (charge t) ^ 2 < (mass t) ^ 2

/-- A fixed compact family with positive radicand and mass has positive
minima of the radicand and temperature. The Smarr identity holds pointwise. -/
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

/-- A fiber-invariant parameter triple descends through a surjection.
The conclusion records existence and the three pullback identities. -/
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
  have hπ := π.hom.hom.continuous
  obtain ⟨m, hm, _⟩ :=
    (Records.continuous_readout_iff (π : S → T) hπ hsurj F.mass F.mass.continuous).mp hm_inv
  obtain ⟨a, ha, _⟩ :=
    (Records.continuous_readout_iff (π : S → T) hπ hsurj F.spin F.spin.continuous).mp ha_inv
  obtain ⟨q, hq, _⟩ :=
    (Records.continuous_readout_iff (π : S → T) hπ hsurj F.charge F.charge.continuous).mp hq_inv
  have hpos (t : T) : 0 < m t := by
    obtain ⟨s, rfl⟩ := hsurj t
    rw [hm s]
    exact F.hmass_pos s
  have hsub (t : T) : (a t) ^ 2 + (q t) ^ 2 < (m t) ^ 2 := by
    obtain ⟨s, rfl⟩ := hsurj t
    rw [ha s, hq s, hm s]
    exact F.hsubext s
  exact ⟨⟨m, a, q, hpos, hsub⟩, hm, ha, hq⟩

/-! ## Degenerate inputs and a coefficient test -/

/-- Negative radicand makes the polynomial strictly positive on the real
line. The historical name asserts more than this algebraic conclusion. -/
theorem super_extremal_kn_naked_singularity (M a Q r : ℝ) (hsuper : M ^ 2 < a ^ 2 + Q ^ 2) :
    0 < knDelta M a Q r := by
  unfold knDelta
  have hsq : 0 ≤ (r - M) ^ 2 := sq_nonneg (r - M)
  nlinarith

/-- At a negative radicand Lean gives coincident candidate radii and a
zero temperature, even though neither radius solves the polynomial.
The domain hypothesis in the extremal interpretation is essential. -/
theorem kn_superextremal_formula_collapse (M a Q : ℝ) (hsuper : M ^ 2 < a ^ 2 + Q ^ 2) :
    knRPlus M a Q = M ∧ knRMinus M a Q = M ∧ knTemp M a Q = 0 ∧
      0 < knDelta M a Q M := by
  have hz : knDisc M a Q = 0 := Real.sqrt_eq_zero_of_nonpos (by linarith)
  refine ⟨?_, ?_, ?_, super_extremal_kn_naked_singularity M a Q M hsuper⟩
  · simp [knRPlus, hz]
  · simp [knRMinus, hz]
  · simp [knTemp, hz]

/-- With zero spin the angular term vanishes and its coefficient cannot
be detected. With nonzero spin the prescribed identity fixes it to two. -/
theorem kn_smarr_spin_coefficient_iff (M a Q b : ℝ) (hM : 0 < M) (hsub : a ^ 2 + Q ^ 2 ≤ M ^ 2) :
    2 * knTemp M a Q * knEntropy M a Q +
    b * knOmegaH M a Q * (M * a) +
    knPhiH M a Q * Q = M ↔ b = 2 ∨ a = 0 := by
  have hsmarr := kn_smarr_formula M a Q hM hsub
  constructor
  · intro h
    by_cases ha : a = 0
    · exact Or.inr ha
    have hrp_pos := kn_rplus_pos hM a Q
    have hden : (knRPlus M a Q) ^ 2 + a ^ 2 ≠ 0 := by positivity
    have hrot : knOmegaH M a Q * (M * a) ≠ 0 :=
      mul_ne_zero (div_ne_zero ha hden) (mul_ne_zero hM.ne' ha)
    have hprod : (b - 2) * (knOmegaH M a Q * (M * a)) = 0 := by linarith
    exact Or.inl (sub_eq_zero.mp ((mul_eq_zero.mp hprod).resolve_right hrot))
  · rintro (rfl | rfl)
    · exact hsmarr
    · simpa using hsmarr

/-- Replacing the coefficient two by one fails for nonzero spin. -/
theorem wrong_smarr_spin_coeff_fails
    (M a Q : ℝ) (hM : 0 < M) (ha : a ≠ 0) (hsub : a ^ 2 + Q ^ 2 ≤ M ^ 2) :
    2 * knTemp M a Q * knEntropy M a Q +
    knOmegaH M a Q * (M * a) +
    knPhiH M a Q * Q ≠ M := by
  intro h
  have hb := (kn_smarr_spin_coefficient_iff M a Q 1 hM hsub).mp (by simpa using h)
  exact (by norm_num : (1 : ℝ) ≠ 2) (hb.resolve_right ha)

end

end D0.Condensed
