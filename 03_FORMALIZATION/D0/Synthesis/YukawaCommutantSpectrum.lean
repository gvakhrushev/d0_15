import D0.Synthesis.TransportFieldNoGolden
import Mathlib.Topology.Order.IntermediateValue

/-!
# What a rational operator commuting with the quotient can predict

`JointCommutant.joint_range` gives all six parameters on the vertices.
Here the visible action is applied to the actual real eigenvectors of Q.
For a nonconstant polynomial the resulting three values are distinct and
irrational. This test supplies neither a coefficient choice nor a physical
identification of the three modes with particles.
-/

namespace D0.Synthesis.YukawaCommutantSpectrum

open D0.Spectral.JointCommutant
open D0.Spectral.TransportClosedForm (mode realQ secular_root_gives_eigenvector)

theorem no_integer_root (n : ℤ) : n ^ 3 - 359 * n - 2574 ≠ 0 :=
  D0.Spectral.TransportNotGolden.transport_no_integer_root n

theorem no_rational_root_rat (q : ℚ) : q ^ 3 - 359 * q - 2574 ≠ 0 := no_rational_root q

/-- Apply the visible matrix itself to a transport eigenvector. -/
theorem visible_on_mode (B : Small) (h : B * Q = Q * B)
    (x : ℝ) (hx : x^3 - 359*x - 2574 = 0) :
    let p := readColumn B
    mode x ≠ 0 ∧ ((algebraMap ℚ ℝ).mapMatrix B).mulVec (mode x) =
      ((p 0 : ℝ) + p 1*x + p 2*x^2) • mode x := by
  let f := (algebraMap ℚ ℝ).mapMatrix (m := Fin 3)
  have hs (a : ℚ) (T : Small) : f (a • T) = (a : ℝ) • f T := by
    ext i j
    simp [f]
  have hq : f Q = realQ := rfl
  obtain ⟨hne, hmode⟩ := secular_root_gives_eigenvector x hx
  refine ⟨hne, ?_⟩
  have hp : f B = (readColumn B 0 : ℝ) • (1 : Matrix (Fin 3) (Fin 3) ℝ) +
      (readColumn B 1 : ℝ) • realQ + (readColumn B 2 : ℝ) • (realQ * realQ) := by
    conv_lhs => rw [visible_polynomial h]
    simp only [poly, LinearMap.coe_mk, AddHom.coe_mk, map_add, map_mul, map_one, hs, hq]
  rw [hp]
  simp only [Matrix.add_mulVec, Matrix.smul_mulVec, Matrix.one_mulVec,
    ← Matrix.mulVec_mulVec, hmode, Matrix.mulVec_smul, smul_smul, add_smul, pow_two]

/-- A collision at two distinct roots would make the third root rational. -/
theorem qq_spectrum_splits (a b c : ℚ) (hbc : ¬(b = 0 ∧ c = 0))
    (lam mu : ℝ) (hl : lam ^ 3 - 359 * lam - 2574 = 0)
    (hm : mu ^ 3 - 359 * mu - 2574 = 0) (hne : lam ≠ mu) :
    (a : ℝ) + b * lam + c * lam ^ 2 ≠ (a : ℝ) + b * mu + c * mu ^ 2 := by
  intro heq
  have hfac : (lam - mu) * ((b : ℝ) + (c : ℝ) * (lam + mu)) = 0 := by
    linear_combination heq
  have hsum : (b : ℝ) + (c : ℝ) * (lam + mu) = 0 :=
    (mul_eq_zero.mp hfac).resolve_left (sub_ne_zero.mpr hne)
  by_cases hc : c = 0
  · have hcR : (c : ℝ) = 0 := by exact_mod_cast hc
    have hb : (b : ℝ) = 0 := by rw [hcR] at hsum; linarith
    exact hbc ⟨by exact_mod_cast hb, hc⟩
  · have hcR : (c : ℝ) ≠ 0 := by exact_mod_cast hc
    have hs : lam + mu = -((b : ℝ) / (c : ℝ)) := by
      field_simp
      linear_combination hsum
    have hquadfac : (lam - mu) * (lam ^ 2 + lam * mu + mu ^ 2 - 359) = 0 := by
      linear_combination hl - hm
    have hquad : lam ^ 2 + lam * mu + mu ^ 2 - 359 = 0 :=
      (mul_eq_zero.mp hquadfac).resolve_left (sub_ne_zero.mpr hne)
    have hprod : lam * mu * (lam + mu) + 2574 = 0 := by
      linear_combination lam * hquad - hl
    have hkey : (lam + mu) ^ 3 - 359 * (lam + mu) + 2574 = 0 := by
      linear_combination hl + hm + 3 * hprod
    rw [hs] at hkey
    have hR : ((b / c : ℚ) : ℝ) ^ 3 - 359 * ((b / c : ℚ) : ℝ) - 2574 = 0 := by
      push_cast
      linear_combination -hkey
    have hQ : (b / c : ℚ) ^ 3 - 359 * (b / c) - 2574 = 0 := by exact_mod_cast hR
    exact no_rational_root_rat (b / c) hQ

theorem transport_three_real_roots :
    ∃ l1 l2 l3 : ℝ,
      (l1 ^ 3 - 359 * l1 - 2574 = 0) ∧ (l2 ^ 3 - 359 * l2 - 2574 = 0) ∧
      (l3 ^ 3 - 359 * l3 - 2574 = 0) ∧
      (-13 ≤ l1 ∧ l1 ≤ -12) ∧ (-10 ≤ l2 ∧ l2 ≤ -9) ∧ (21 ≤ l3 ∧ l3 ≤ 22) ∧
      l1 < l2 ∧ l2 < l3 := by
  have hcont : Continuous fun x : ℝ => x ^ 3 - 359 * x - 2574 := by continuity
  obtain ⟨x1, hx1, hf1⟩ :=
    intermediate_value_Icc (by norm_num : (-13 : ℝ) ≤ -12) hcont.continuousOn
      (by norm_num :
        (0 : ℝ) ∈ Set.Icc ((-13 : ℝ) ^ 3 - 359 * (-13) - 2574)
          ((-12 : ℝ) ^ 3 - 359 * (-12) - 2574))
  obtain ⟨x2, hx2, hf2⟩ :=
    intermediate_value_Icc' (by norm_num : (-10 : ℝ) ≤ -9) hcont.continuousOn
      (by norm_num :
        (0 : ℝ) ∈ Set.Icc ((-9 : ℝ) ^ 3 - 359 * (-9) - 2574)
          ((-10 : ℝ) ^ 3 - 359 * (-10) - 2574))
  obtain ⟨x3, hx3, hf3⟩ :=
    intermediate_value_Icc (by norm_num : (21 : ℝ) ≤ 22) hcont.continuousOn
      (by norm_num :
        (0 : ℝ) ∈ Set.Icc ((21 : ℝ) ^ 3 - 359 * 21 - 2574)
          ((22 : ℝ) ^ 3 - 359 * 22 - 2574))
  refine ⟨x1, x2, x3, hf1, hf2, hf3, ⟨hx1.1, hx1.2⟩, ⟨hx2.1, hx2.2⟩, ⟨hx3.1, hx3.2⟩, ?_, ?_⟩
  · linarith [hx1.2, hx2.1]
  · linarith [hx2.2, hx3.1]

open Polynomial in
/-- A rational value would give a relation of degree at most two at a
root whose minimal polynomial has degree three. -/
theorem no_rational_value_at_root (a b c r : ℚ) (hbc : ¬(b = 0 ∧ c = 0))
    (lam : ℝ) (hl : lam ^ 3 - 359 * lam - 2574 = 0) :
    (a : ℝ) + b * lam + c * lam ^ 2 ≠ r := by
  intro heq
  let f : Polynomial ℚ := C a + C b * X + C c * X^2 - C r
  have he : aeval lam f = 0 := by simp [f, heq]
  have hne : f ≠ 0 := by
    intro hz
    have u := congrArg (fun p => eval 1 p) hz
    have v := congrArg (fun p => eval (-1) p) hz
    have w := congrArg (fun p => eval 0 p) hz
    norm_num [f] at u v w
    exact hbc ⟨by linarith, by linarith⟩
  have hdeg := natDegree_le_of_dvd (minpoly.dvd ℚ lam he) hne
  rw [TransportFieldNoGolden.transport_minpoly lam hl, TransportFieldNoGolden.Pcubic_natDegree] at hdeg
  have : f.natDegree ≤ 2 := by unfold f; compute_degree
  omega

theorem equivariant_yukawa_rigidity :
    (∃ l1 l2 l3 : ℝ,
      (l1 ^ 3 - 359 * l1 - 2574 = 0) ∧ (l2 ^ 3 - 359 * l2 - 2574 = 0) ∧
      (l3 ^ 3 - 359 * l3 - 2574 = 0) ∧
      (-13 ≤ l1 ∧ l1 ≤ -12) ∧ (-10 ≤ l2 ∧ l2 ≤ -9) ∧ (21 ≤ l3 ∧ l3 ≤ 22) ∧
      l1 < l2 ∧ l2 < l3) ∧
    (∀ a b c : ℚ, ¬(b = 0 ∧ c = 0) →
      ∀ lam mu : ℝ, lam ^ 3 - 359 * lam - 2574 = 0 → mu ^ 3 - 359 * mu - 2574 = 0 →
        lam ≠ mu →
        (a : ℝ) + b * lam + c * lam ^ 2 ≠ (a : ℝ) + b * mu + c * mu ^ 2) ∧
    (∀ a b c r : ℚ, ¬(b = 0 ∧ c = 0) → ∀ lam : ℝ, lam ^ 3 - 359 * lam - 2574 = 0 →
      (a : ℝ) + b * lam + c * lam ^ 2 ≠ r) ∧
    (∀ q : ℚ, q ^ 3 - 359 * q - 2574 ≠ 0) :=
  ⟨transport_three_real_roots, qq_spectrum_splits, no_rational_value_at_root,
   no_rational_root_rat⟩

end D0.Synthesis.YukawaCommutantSpectrum
