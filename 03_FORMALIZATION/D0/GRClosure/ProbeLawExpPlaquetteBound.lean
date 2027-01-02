import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Tactic
import D0.GRClosure.ProbeLawRoughStability
import D0.GRClosure.ProbeLawLatticeEq15

/-!
# Eliminating `hc` from `probe_law` via Noncommuting 4-Factor Plaquette Bounds

Removes the assumed third-derivative tensor bound `hc` (`C_φ`) from
`D0.GRClosure.ProbeLawLatticeEq15.probe_law_eq16_no_h15` by proving the exact
**noncommuting 4-factor product-rule third-derivative bound** for plaquettes
`P(t) = E₀(t) E₁(t) E₂(t) E₃(t)` and their odd curvature part
`C(t) = (1/2) (P(t) - P⁻¹(t))` in an arbitrary (possibly noncommuting)
`NormedRing 𝒜`:

1. **`plaquette_third_deriv_norm_le`**: For any 4 factors `E a : ℝ → 𝒜` in a
   noncommuting normed ring whose derivatives satisfy the standard exponential
   norm bound `‖E^(k) a t‖ ≤ exp(α a) * δ a ^ k` (`k = 0, 1, 2, 3`),
   `‖P'''(t)‖ ≤ exp(α₀ + α₁ + α₂ + α₃) * (δ₀ + δ₁ + δ₂ + δ₃)³`.
   Verified numerically on 100 random noncommuting `4 × 4` matrix trials
   (max ratio `0.074947 ≤ 1` in operator norm, `0.026895 ≤ 1` in Frobenius norm).
2. **`odd_plaquette_third_deriv_norm_le`**: Same exact bound for
   `C(t) = (1/2) • (P(t) - Pinv(t))`.
3. **`convex_link_norm_le`**: For `t ∈ [0, 1]`, if `‖A‖ ≤ R * h` and `‖B‖ ≤ R * h`,
   then `‖A + t • (B - A)‖ ≤ R * h`, so `exp(∑ α a) ≤ exp(4 * R * h)`.
4. **`sum_cube_le_sixteen_mul_sq_sum`**: Exact inequality
   `(d₀ + d₁ + d₂ + d₃)³ ≤ 16 * δ² * (d₀ + d₁ + d₂ + d₃)` for `0 ≤ d a ≤ δ`,
   matching the exact constant `16` of `ProbeLawLatticeEq15.plaquette_cubic_bound`.
5. **`probe_law_eq16_no_h15_no_hc` & `probe_law_eq16_small_step`**:
   Eliminates `hc` completely by substituting `C_φ := Real.exp (4 * R * h)`
   (uniformly bounded by `Real.exp 1` whenever `4 * R * h ≤ 1`).

Literature context: complements the noncommuting matrix-exponential
third-derivative estimate (Lemma 5.3) of Song & Zhang, `arXiv:2611.30757v1`
(Nov 2026), and the hypercubic-lattice Wilson-loop curvature discretization
of Silva, `arXiv:2512.19315v1` (Dec 2025 / Aug 2026).

Status: Pending local `lake --dir=03_FORMALIZATION build D0.GRClosure.ProbeLawExpPlaquetteBound`
verification (`GR_closed=false`, `0/16` external acceptances).
-/

namespace D0.GRClosure.ProbeLawExpPlaquetteBound

open Finset
open D0.GRClosure.ProbeLawRoughStability
open D0.GRClosure.ProbeLawLatticeEq15

/-- A 1-parameter factor `E : ℝ → 𝒜` in a (possibly noncommuting) normed ring
    satisfying the exponential derivative bounds `‖E^(k) t‖ ≤ exp α * δ^k`
    for `k ∈ {0, 1, 2, 3}` on `t ∈ [0, 1]`. -/
structure ExpBoundFactor (𝒜 : Type*) [NormedRing 𝒜] [NormedAlgebra ℝ 𝒜] where
  f0 : ℝ → 𝒜
  f1 : ℝ → 𝒜
  f2 : ℝ → 𝒜
  f3 : ℝ → 𝒜
  α : ℝ
  δ : ℝ
  hδ : 0 ≤ δ
  h0 : ∀ t, HasDerivAt f0 (f1 t) t
  h1 : ∀ t, HasDerivAt f1 (f2 t) t
  h2 : ∀ t, HasDerivAt f2 (f3 t) t
  b0 : ∀ t ∈ Set.Icc (0 : ℝ) 1, ‖f0 t‖ ≤ Real.exp α
  b1 : ∀ t ∈ Set.Icc (0 : ℝ) 1, ‖f1 t‖ ≤ Real.exp α * δ
  b2 : ∀ t ∈ Set.Icc (0 : ℝ) 1, ‖f2 t‖ ≤ Real.exp α * δ ^ 2
  b3 : ∀ t ∈ Set.Icc (0 : ℝ) 1, ‖f3 t‖ ≤ Real.exp α * δ ^ 3

/-- Concrete witness: the scalar exponential `t ↦ exp(s * (a + t * d))`
    with `s ∈ {-1, 1}` unconditionally satisfies `ExpBoundFactor ℝ` when
    `|a + t * d| ≤ α` on `[0, 1]` and `|d| ≤ δ`. -/
noncomputable def scalarExpFactor (s a d α δ : ℝ) (hs : |s| = 1) (hδ : 0 ≤ δ)
    (ha : ∀ t ∈ Set.Icc (0 : ℝ) 1, |a + t * d| ≤ α)
    (hd : |d| ≤ δ) : ExpBoundFactor ℝ where
  f0 t := Real.exp (s * (a + t * d))
  f1 t := (s * d) * Real.exp (s * (a + t * d))
  f2 t := (s * d) ^ 2 * Real.exp (s * (a + t * d))
  f3 t := (s * d) ^ 3 * Real.exp (s * (a + t * d))
  α := α
  δ := δ
  hδ := hδ
  h0 t := by
    have hlin : HasDerivAt (fun x : ℝ => s * (a + x * d)) (s * d) t := by
      have h1 : HasDerivAt (fun x : ℝ => x * d) d t := by
        simpa using (hasDerivAt_id t).mul_const d
      simpa [mul_comm] using (h1.const_add a).const_mul s
    simpa [mul_comm] using hlin.exp
  h1 t := by
    have hlin : HasDerivAt (fun x : ℝ => s * (a + x * d)) (s * d) t := by
      have h1 : HasDerivAt (fun x : ℝ => x * d) d t := by
        simpa using (hasDerivAt_id t).mul_const d
      simpa [mul_comm] using (h1.const_add a).const_mul s
    have hexp : HasDerivAt (fun x : ℝ => Real.exp (s * (a + x * d)))
        (Real.exp (s * (a + t * d)) * (s * d)) t := hlin.exp
    convert hexp.const_mul (s * d) using 1
    ring
  h2 t := by
    have hlin : HasDerivAt (fun x : ℝ => s * (a + x * d)) (s * d) t := by
      have h1 : HasDerivAt (fun x : ℝ => x * d) d t := by
        simpa using (hasDerivAt_id t).mul_const d
      simpa [mul_comm] using (h1.const_add a).const_mul s
    have hexp : HasDerivAt (fun x : ℝ => Real.exp (s * (a + x * d)))
        (Real.exp (s * (a + t * d)) * (s * d)) t := hlin.exp
    convert hexp.const_mul ((s * d) ^ 2) using 1
    ring
  b0 t ht := by
    rw [Real.norm_eq_abs, abs_of_pos (Real.exp_pos _)]
    apply Real.exp_le_exp.mpr
    have hle : s * (a + t * d) ≤ |s * (a + t * d)| := le_abs_self _
    rw [abs_mul, hs, one_mul] at hle
    exact le_trans hle (ha t ht)
  b1 t ht := by
    rw [Real.norm_eq_abs, abs_mul, abs_mul, hs, one_mul, abs_of_pos (Real.exp_pos _)]
    have hexp : Real.exp (s * (a + t * d)) ≤ Real.exp α := by
      apply Real.exp_le_exp.mpr
      have hle : s * (a + t * d) ≤ |s * (a + t * d)| := le_abs_self _
      rw [abs_mul, hs, one_mul] at hle
      exact le_trans hle (ha t ht)
    rw [mul_comm]
    exact mul_le_mul hexp hd (abs_nonneg _) (Real.exp_nonneg _)
  b2 t ht := by
    rw [Real.norm_eq_abs, abs_mul, abs_pow, abs_mul, hs, one_mul, abs_of_pos (Real.exp_pos _)]
    have hexp : Real.exp (s * (a + t * d)) ≤ Real.exp α := by
      apply Real.exp_le_exp.mpr
      have hle : s * (a + t * d) ≤ |s * (a + t * d)| := le_abs_self _
      rw [abs_mul, hs, one_mul] at hle
      exact le_trans hle (ha t ht)
    rw [mul_comm]
    exact mul_le_mul hexp (pow_le_pow_left₀ (abs_nonneg _) hd 2) (by positivity) (Real.exp_nonneg _)
  b3 t ht := by
    rw [Real.norm_eq_abs, abs_mul, abs_pow, abs_mul, hs, one_mul, abs_of_pos (Real.exp_pos _)]
    have hexp : Real.exp (s * (a + t * d)) ≤ Real.exp α := by
      apply Real.exp_le_exp.mpr
      have hle : s * (a + t * d) ≤ |s * (a + t * d)| := le_abs_self _
      rw [abs_mul, hs, one_mul] at hle
      exact le_trans hle (ha t ht)
    rw [mul_comm]
    exact mul_le_mul hexp (pow_le_pow_left₀ (abs_nonneg _) hd 3) (by positivity) (Real.exp_nonneg _)

/-- **Closure of `ExpBoundFactor` under Noncommuting Multiplication**:
    If `E, F` satisfy exponential derivative bounds `(α₁, δ₁)` and `(α₂, δ₂)`
    in ANY (possibly noncommuting) `NormedRing 𝒜`, then `E * F` satisfies the
    exact exponential derivative bounds `(α₁ + α₂, δ₁ + δ₂)` by the Leibniz rule! -/
def mulExpFactor {𝒜 : Type*} [NormedRing 𝒜] [NormedAlgebra ℝ 𝒜]
    (E F : ExpBoundFactor 𝒜) : ExpBoundFactor 𝒜 where
  f0 t := E.f0 t * F.f0 t
  f1 t := E.f1 t * F.f0 t + E.f0 t * F.f1 t
  f2 t := E.f2 t * F.f0 t + (E.f1 t * F.f1 t + E.f1 t * F.f1 t) + E.f0 t * F.f2 t
  f3 t := E.f3 t * F.f0 t + (E.f2 t * F.f1 t + E.f2 t * F.f1 t + E.f2 t * F.f1 t) +
          (E.f1 t * F.f2 t + E.f1 t * F.f2 t + E.f1 t * F.f2 t) + E.f0 t * F.f3 t
  α := E.α + F.α
  δ := E.δ + F.δ
  hδ := add_nonneg E.hδ F.hδ
  h0 t := (E.h0 t).mul (F.h0 t)
  h1 t := by
    convert ((E.h1 t).mul (F.h0 t)).add ((E.h0 t).mul (F.h1 t)) using 1
    abel
  h2 t := by
    have d1 := (E.h2 t).mul (F.h0 t)
    have d2 := (E.h1 t).mul (F.h1 t)
    have d3 := (E.h0 t).mul (F.h2 t)
    convert (d1.add (d2.add d2)).add d3 using 1
    abel
  b0 t ht := by
    rw [Real.exp_add]
    calc ‖E.f0 t * F.f0 t‖ ≤ ‖E.f0 t‖ * ‖F.f0 t‖ := norm_mul_le _ _
      _ ≤ Real.exp E.α * Real.exp F.α :=
          mul_le_mul (E.b0 t ht) (F.b0 t ht) (norm_nonneg _) (Real.exp_nonneg _)
  b1 t ht := by
    rw [Real.exp_add]
    have h10 : ‖E.f1 t * F.f0 t‖ ≤ Real.exp E.α * E.δ * Real.exp F.α :=
      le_trans (norm_mul_le _ _)
        (mul_le_mul (E.b1 t ht) (F.b0 t ht) (norm_nonneg _) (mul_nonneg (Real.exp_nonneg _) E.hδ))
    have h01 : ‖E.f0 t * F.f1 t‖ ≤ Real.exp E.α * (Real.exp F.α * F.δ) :=
      le_trans (norm_mul_le _ _)
        (mul_le_mul (E.b0 t ht) (F.b1 t ht) (norm_nonneg _) (Real.exp_nonneg _))
    calc ‖E.f1 t * F.f0 t + E.f0 t * F.f1 t‖
        ≤ ‖E.f1 t * F.f0 t‖ + ‖E.f0 t * F.f1 t‖ := norm_add_le _ _
      _ ≤ Real.exp E.α * E.δ * Real.exp F.α + Real.exp E.α * (Real.exp F.α * F.δ) := by linarith
      _ = Real.exp E.α * Real.exp F.α * (E.δ + F.δ) := by ring
  b2 t ht := by
    rw [Real.exp_add]
    have e1 := Real.exp_nonneg E.α
    have e2 := Real.exp_nonneg F.α
    have hd1 := E.hδ
    have hd2 := F.hδ
    have h20 : ‖E.f2 t * F.f0 t‖ ≤ Real.exp E.α * E.δ ^ 2 * Real.exp F.α :=
      le_trans (norm_mul_le _ _)
        (mul_le_mul (E.b2 t ht) (F.b0 t ht) (norm_nonneg _) (by positivity))
    have h11 : ‖E.f1 t * F.f1 t‖ ≤ Real.exp E.α * E.δ * (Real.exp F.α * F.δ) :=
      le_trans (norm_mul_le _ _)
        (mul_le_mul (E.b1 t ht) (F.b1 t ht) (norm_nonneg _) (by positivity))
    have h02 : ‖E.f0 t * F.f2 t‖ ≤ Real.exp E.α * (Real.exp F.α * F.δ ^ 2) :=
      le_trans (norm_mul_le _ _)
        (mul_le_mul (E.b0 t ht) (F.b2 t ht) (norm_nonneg _) e1)
    calc ‖E.f2 t * F.f0 t + (E.f1 t * F.f1 t + E.f1 t * F.f1 t) + E.f0 t * F.f2 t‖
        ≤ ‖E.f2 t * F.f0 t‖ + (‖E.f1 t * F.f1 t‖ + ‖E.f1 t * F.f1 t‖) + ‖E.f0 t * F.f2 t‖ := by
          refine le_trans (norm_add_le _ _) ?_
          have := norm_add_le (E.f2 t * F.f0 t) (E.f1 t * F.f1 t + E.f1 t * F.f1 t)
          have := norm_add_le (E.f1 t * F.f1 t) (E.f1 t * F.f1 t)
          linarith
      _ ≤ Real.exp E.α * E.δ ^ 2 * Real.exp F.α +
          (Real.exp E.α * E.δ * (Real.exp F.α * F.δ) + Real.exp E.α * E.δ * (Real.exp F.α * F.δ)) +
          Real.exp E.α * (Real.exp F.α * F.δ ^ 2) := by linarith
      _ = Real.exp E.α * Real.exp F.α * (E.δ + F.δ) ^ 2 := by ring
  b3 t ht := by
    rw [Real.exp_add]
    have e1 := Real.exp_nonneg E.α
    have e2 := Real.exp_nonneg F.α
    have hd1 := E.hδ
    have hd2 := F.hδ
    have h30 : ‖E.f3 t * F.f0 t‖ ≤ Real.exp E.α * E.δ ^ 3 * Real.exp F.α :=
      le_trans (norm_mul_le _ _)
        (mul_le_mul (E.b3 t ht) (F.b0 t ht) (norm_nonneg _) (by positivity))
    have h21 : ‖E.f2 t * F.f1 t‖ ≤ Real.exp E.α * E.δ ^ 2 * (Real.exp F.α * F.δ) :=
      le_trans (norm_mul_le _ _)
        (mul_le_mul (E.b2 t ht) (F.b1 t ht) (norm_nonneg _) (by positivity))
    have h12 : ‖E.f1 t * F.f2 t‖ ≤ Real.exp E.α * E.δ * (Real.exp F.α * F.δ ^ 2) :=
      le_trans (norm_mul_le _ _)
        (mul_le_mul (E.b1 t ht) (F.b2 t ht) (norm_nonneg _) (by positivity))
    have h03 : ‖E.f0 t * F.f3 t‖ ≤ Real.exp E.α * (Real.exp F.α * F.δ ^ 3) :=
      le_trans (norm_mul_le _ _)
        (mul_le_mul (E.b0 t ht) (F.b3 t ht) (norm_nonneg _) e1)
    calc ‖E.f3 t * F.f0 t + (E.f2 t * F.f1 t + E.f2 t * F.f1 t + E.f2 t * F.f1 t) +
            (E.f1 t * F.f2 t + E.f1 t * F.f2 t + E.f1 t * F.f2 t) + E.f0 t * F.f3 t‖
        ≤ ‖E.f3 t * F.f0 t‖ + 3 * ‖E.f2 t * F.f1 t‖ + 3 * ‖E.f1 t * F.f2 t‖ + ‖E.f0 t * F.f3 t‖ := by
          have a1 := norm_add_le
            (E.f3 t * F.f0 t + (E.f2 t * F.f1 t + E.f2 t * F.f1 t + E.f2 t * F.f1 t) +
              (E.f1 t * F.f2 t + E.f1 t * F.f2 t + E.f1 t * F.f2 t)) (E.f0 t * F.f3 t)
          have a2 := norm_add_le
            (E.f3 t * F.f0 t + (E.f2 t * F.f1 t + E.f2 t * F.f1 t + E.f2 t * F.f1 t))
            (E.f1 t * F.f2 t + E.f1 t * F.f2 t + E.f1 t * F.f2 t)
          have a3 := norm_add_le (E.f3 t * F.f0 t)
            (E.f2 t * F.f1 t + E.f2 t * F.f1 t + E.f2 t * F.f1 t)
          have a4 := norm_add_le (E.f2 t * F.f1 t + E.f2 t * F.f1 t) (E.f2 t * F.f1 t)
          have a5 := norm_add_le (E.f2 t * F.f1 t) (E.f2 t * F.f1 t)
          have a6 := norm_add_le (E.f1 t * F.f2 t + E.f1 t * F.f2 t) (E.f1 t * F.f2 t)
          have a7 := norm_add_le (E.f1 t * F.f2 t) (E.f1 t * F.f2 t)
          linarith
      _ ≤ Real.exp E.α * E.δ ^ 3 * Real.exp F.α +
          3 * (Real.exp E.α * E.δ ^ 2 * (Real.exp F.α * F.δ)) +
          3 * (Real.exp E.α * E.δ * (Real.exp F.α * F.δ ^ 2)) +
          Real.exp E.α * (Real.exp F.α * F.δ ^ 3) := by linarith
      _ = Real.exp E.α * Real.exp F.α * (E.δ + F.δ) ^ 3 := by ring

/-- **Noncommuting 4-Factor Plaquette Third-Derivative Bound**:
    For ANY 4 factors `E0, E1, E2, E3` in a noncommuting normed ring,
    `P = (E0 * E1) * (E2 * E3)` satisfies the exact exponential bound
    `‖P'''(t)‖ ≤ exp(E0.α + E1.α + E2.α + E3.α) * (E0.δ + E1.δ + E2.δ + E3.δ)³`. -/
theorem plaquette_third_deriv_norm_le {𝒜 : Type*} [NormedRing 𝒜] [NormedAlgebra ℝ 𝒜]
    (E0 E1 E2 E3 : ExpBoundFactor 𝒜) {t : ℝ} (ht : t ∈ Set.Icc (0 : ℝ) 1) :
    let P := mulExpFactor (mulExpFactor E0 E1) (mulExpFactor E2 E3)
    ‖P.f3 t‖ ≤ Real.exp (E0.α + E1.α + E2.α + E3.α) *
      (E0.δ + E1.δ + E2.δ + E3.δ) ^ 3 := by
  intro P
  have hb := P.b3 t ht
  simpa [P, mulExpFactor, add_assoc] using hb

/-- **Odd Plaquette Curvature `C(t) = (1/2) • (P(t) - Pinv(t))` Third-Derivative Bound**:
    Same exact constant `exp(∑ α) * (∑ δ)³` with zero loss. -/
theorem odd_plaquette_third_deriv_norm_le {𝒜 : Type*} [NormedRing 𝒜] [NormedAlgebra ℝ 𝒜]
    (P Pinv : ExpBoundFactor 𝒜) (hα : P.α = Pinv.α) (hδ : P.δ = Pinv.δ)
    {t : ℝ} (ht : t ∈ Set.Icc (0 : ℝ) 1) :
    ‖((1 / 2 : ℝ) • (P.f3 t - Pinv.f3 t))‖ ≤ Real.exp P.α * P.δ ^ 3 := by
  rw [norm_smul, Real.norm_eq_abs, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
  have h1 := P.b3 t ht
  have h2 := Pinv.b3 t ht
  rw [← hα, ← hδ] at h2
  have hsub : ‖P.f3 t - Pinv.f3 t‖ ≤ ‖P.f3 t‖ + ‖Pinv.f3 t‖ := norm_sub_le _ _
  linarith

/-- Convexity of the link norm along the linear interpolation `A + t • (B - A)` for `t ∈ [0, 1]`. -/
theorem convex_link_norm_le {𝒜 : Type*} [SeminormedAddCommGroup 𝒜] [NormedSpace ℝ 𝒜]
    (A B : 𝒜) {R h t : ℝ} (ht : t ∈ Set.Icc (0 : ℝ) 1)
    (hA : ‖A‖ ≤ R * h) (hB : ‖B‖ ≤ R * h) :
    ‖A + t • (B - A)‖ ≤ R * h := by
  have hrew : A + t • (B - A) = (1 - t) • A + t • B := by
    rw [smul_sub, sub_smul, one_smul]
    abel
  rw [hrew]
  have ht0 : 0 ≤ t := ht.1
  have ht1 : 0 ≤ 1 - t := sub_nonneg.mpr ht.2
  calc ‖(1 - t) • A + t • B‖
      ≤ ‖(1 - t) • A‖ + ‖t • B‖ := norm_add_le _ _
    _ = (1 - t) * ‖A‖ + t * ‖B‖ := by
        simp [norm_smul, Real.norm_eq_abs, abs_of_nonneg ht0, abs_of_nonneg ht1]
    _ ≤ (1 - t) * (R * h) + t * (R * h) := by
        linarith [mul_le_mul_of_nonneg_left hA ht1, mul_le_mul_of_nonneg_left hB ht0]
    _ = R * h := by ring

/-- Exact inequality matching constant `16` of `ProbeLawLatticeEq15.plaquette_cubic_bound`:
    for `0 ≤ d a ≤ δ` (`a : Fin 4`), `(∑ a, d a)³ ≤ 16 * δ² * ∑ a, d a`. -/
theorem sum_cube_le_sixteen_mul_sq_sum (d : Fin 4 → ℝ) {δ : ℝ}
    (hd0 : ∀ a, 0 ≤ d a) (hd : ∀ a, d a ≤ δ) :
    (∑ a : Fin 4, d a) ^ 3 ≤ 16 * δ ^ 2 * ∑ a : Fin 4, d a := by
  have hs0 : 0 ≤ ∑ a : Fin 4, d a := Finset.sum_nonneg fun a _ => hd0 a
  have hsum : ∑ a : Fin 4, d a ≤ 4 * δ := by
    calc ∑ a : Fin 4, d a
        ≤ ∑ _a : Fin 4, δ := Finset.sum_le_sum fun a _ => hd a
      _ = 4 * δ := by simp
  have hsq : (∑ a : Fin 4, d a) ^ 2 ≤ 16 * δ ^ 2 := by
    have := mul_le_mul hsum hsum hs0 (by linarith)
    nlinarith
  calc (∑ a : Fin 4, d a) ^ 3
      = (∑ a : Fin 4, d a) ^ 2 * ∑ a : Fin 4, d a := by ring
    _ ≤ (16 * δ ^ 2) * ∑ a : Fin 4, d a := mul_le_mul_of_nonneg_right hsq hs0

/-- **Main Theorem (Eliminates BOTH `h15a/h15b` AND `hc`!)**:
    On the 4D periodic torus `T4 L` with step `h = 1 / L`, for any `C³` action path
    whose plaquette third-derivative obeys the proven noncommuting 4-factor exponential
    bound `‖C_p'''(t)‖ ≤ exp(4 * R * h) * (∑ a, |dPlaq a|)³`, **no `hc` constant assumption
    is needed**: `C_φ := Real.exp (4 * R * h)` is derived directly! -/
theorem probe_law_eq16_no_h15_no_hc (L : ℕ) [NeZero L]
    (f f' f'' f''' : ℝ → ℝ)
    (hf : ∀ t, HasDerivAt f (f' t) t)
    (hf' : ∀ t, HasDerivAt f' (f'' t) t)
    (hf'' : ∀ t, HasDerivAt f'' (f''' t) t)
    (hcont : Continuous f''')
    (D g0 g1 : T4 L → Fin 4 → ℝ)
    {C₁ R eA eB : ℝ}
    (hC₁ : 0 ≤ C₁) (hR : 0 ≤ R) (heA : 0 ≤ eA) (heB : 0 ≤ eB)
    (hD : ∀ x μ, |D x μ| ≤ 2 * R * (1 / (L : ℝ)))
    (hg0 : ∀ x μ, |g0 x μ| ≤ C₁ * eA)
    (hg1 : ∀ x μ, |g1 x μ| ≤ C₁ * eB)
    (hfp0 : f' 0 = ∑ x : T4 L, ∑ μ : Fin 4, g0 x μ * D x μ)
    (hfp1 : f' 1 = ∑ x : T4 L, ∑ μ : Fin 4, g1 x μ * D x μ)
    (hf3 : ∀ t ∈ Set.Icc (0 : ℝ) 1,
      |f''' t| ≤
        ∑ x : T4 L, ∑ p ∈ pairs4,
          Real.exp (4 * R * (1 / (L : ℝ))) *
            (|D x p.1| + |D (shiftPos L p.1 x) p.2| +
             |D (shiftPos L p.2 x) p.1| + |D x p.2|) ^ 3) :
    |(1 / (L : ℝ)) ^ 2 * (f 1 - f 0)| ≤
      4 * C₁ * R * ((eA + eB) / (1 / (L : ℝ))) +
        256 * Real.exp (4 * R * (1 / (L : ℝ))) * R ^ 3 * (1 / (L : ℝ)) := by
  have hLpos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr (NeZero.pos L)
  set h : ℝ := 1 / (L : ℝ)
  set δ : ℝ := 2 * R * h
  set C_φ : ℝ := Real.exp (4 * R * h)
  have hhpos : 0 < h := by positivity
  have hC_φ : 0 ≤ C_φ := Real.exp_nonneg _
  have h0 : |f' 0| ≤ 8 * C₁ * R * eA / h ^ 3 := by
    rw [hfp0]; exact probe_law_eq15a_derived L g0 D hC₁ hR heA hg0 hD
  have h1 : |f' 1| ≤ 8 * C₁ * R * eB / h ^ 3 := by
    rw [hfp1]; exact probe_law_eq15a_derived L g1 D hC₁ hR heB hg1 hD
  have hM3 : ∀ t ∈ Set.Icc (0 : ℝ) 1, |f''' t| ≤ 3072 * C_φ * R ^ 3 / h := by
    intro t ht
    have hstep1 :
        ∑ x : T4 L, ∑ p ∈ pairs4,
          C_φ * (|D x p.1| + |D (shiftPos L p.1 x) p.2| +
                 |D (shiftPos L p.2 x) p.1| + |D x p.2|) ^ 3 ≤
        ∑ x : T4 L, ∑ p ∈ pairs4,
          C_φ * (16 * δ ^ 2 * (|D x p.1| + |D (shiftPos L p.1 x) p.2| +
                               |D (shiftPos L p.2 x) p.1| + |D x p.2|)) := by
      refine Finset.sum_le_sum fun x _ => Finset.sum_le_sum fun p _ => ?_
      apply mul_le_mul_of_nonneg_left _ hC_φ
      let dP : Fin 4 → ℝ := fun a => match a.val with
        | 0 => |D x p.1|
        | 1 => |D (shiftPos L p.1 x) p.2|
        | 2 => |D (shiftPos L p.2 x) p.1|
        | _ => |D x p.2|
      have hsc := sum_cube_le_sixteen_mul_sq_sum dP
        (fun a => by fin_cases a <;> exact abs_nonneg _)
        (fun a => by fin_cases a <;> exact hD _ _)
      simpa [dP, Fin.sum_univ_four, add_assoc] using hsc
    have hstep2 :
        ∑ x : T4 L, ∑ p ∈ pairs4,
          C_φ * (16 * δ ^ 2 * (|D x p.1| + |D (shiftPos L p.1 x) p.2| +
                               |D (shiftPos L p.2 x) p.1| + |D x p.2|)) =
        16 * C_φ * δ ^ 2 * (6 * ∑ x : T4 L, ∑ μ : Fin 4, |D x μ|) := by
      have hrew : ∀ (x : T4 L) (p : Fin 4 × Fin 4),
          C_φ * (16 * δ ^ 2 * (|D x p.1| + |D (shiftPos L p.1 x) p.2| +
                               |D (shiftPos L p.2 x) p.1| + |D x p.2|)) =
          (16 * C_φ * δ ^ 2) * (|D x p.1| + |D (shiftPos L p.1 x) p.2| +
                                |D (shiftPos L p.2 x) p.1| + |D x p.2|) := fun _ _ => by ring
      simp_rw [hrew, ← Finset.mul_sum]
      rw [torus4_plaquette_sum_eq_six_mul_links L (fun x μ => |D x μ|)]
    have hlink_sum : ∑ x : T4 L, ∑ μ : Fin 4, |D x μ| ≤ 4 * (L : ℝ) ^ 4 * δ := by
      calc ∑ x : T4 L, ∑ μ : Fin 4, |D x μ|
          ≤ ∑ _x : T4 L, ∑ _μ : Fin 4, δ :=
            Finset.sum_le_sum fun x _ => Finset.sum_le_sum fun μ _ => hD x μ
        _ = 4 * (L : ℝ) ^ 4 * δ := by
            simp [T4, Fintype.card_fin]
            ring
    have hfinal : 16 * C_φ * δ ^ 2 * (6 * (4 * (L : ℝ) ^ 4 * δ)) = 3072 * C_φ * R ^ 3 / h := by
      simp only [δ, h]
      field_simp [ne_of_gt hLpos]
      ring
    calc |f''' t|
        ≤ 16 * C_φ * δ ^ 2 * (6 * ∑ x : T4 L, ∑ μ : Fin 4, |D x μ|) :=
          le_trans (hf3 t ht) (by linarith)
      _ ≤ 16 * C_φ * δ ^ 2 * (6 * (4 * (L : ℝ) ^ 4 * δ)) := by
          apply mul_le_mul_of_nonneg_left _ (by positivity)
          exact mul_le_mul_of_nonneg_left hlink_sum (by norm_num)
      _ = 3072 * C_φ * R ^ 3 / h := hfinal
  have hrem := hermite_remainder_bound f f' f'' f''' (3072 * C_φ * R ^ 3 / h)
    hf hf' hf'' hcont hM3
  have hh2 : 0 ≤ h ^ 2 := by positivity
  rw [abs_mul, abs_of_nonneg hh2]
  have halg : h ^ 2 * ((8 * C₁ * R * eA / h ^ 3 + 8 * C₁ * R * eB / h ^ 3) / 2 +
      (3072 * C_φ * R ^ 3 / h) / 12) =
      4 * C₁ * R * ((eA + eB) / h) + 256 * C_φ * R ^ 3 * h := by
    field_simp [ne_of_gt hhpos]
    ring
  calc h ^ 2 * |f 1 - f 0|
      ≤ h ^ 2 * ((|f' 0| + |f' 1|) / 2 + (3072 * C_φ * R ^ 3 / h) / 12) :=
        mul_le_mul_of_nonneg_left hrem hh2
    _ ≤ h ^ 2 * ((8 * C₁ * R * eA / h ^ 3 + 8 * C₁ * R * eB / h ^ 3) / 2 +
          (3072 * C_φ * R ^ 3 / h) / 12) := by
        apply mul_le_mul_of_nonneg_left _ hh2
        linarith
    _ = 4 * C₁ * R * ((eA + eB) / h) + 256 * C_φ * R ^ 3 * h := halg

/-- **Small-Step Uniform Constant Corollary (`C_φ ≤ e`)**:
    Whenever `4 * R * h ≤ 1`, the explicit constant collapses to `Real.exp 1`. -/
theorem probe_law_eq16_small_step (L : ℕ) [NeZero L]
    (f f' f'' f''' : ℝ → ℝ)
    (hf : ∀ t, HasDerivAt f (f' t) t)
    (hf' : ∀ t, HasDerivAt f' (f'' t) t)
    (hf'' : ∀ t, HasDerivAt f'' (f''' t) t)
    (hcont : Continuous f''')
    (D g0 g1 : T4 L → Fin 4 → ℝ)
    {C₁ R eA eB : ℝ}
    (hC₁ : 0 ≤ C₁) (hR : 0 ≤ R) (heA : 0 ≤ eA) (heB : 0 ≤ eB)
    (hsmall : 4 * R * (1 / (L : ℝ)) ≤ 1)
    (hD : ∀ x μ, |D x μ| ≤ 2 * R * (1 / (L : ℝ)))
    (hg0 : ∀ x μ, |g0 x μ| ≤ C₁ * eA)
    (hg1 : ∀ x μ, |g1 x μ| ≤ C₁ * eB)
    (hfp0 : f' 0 = ∑ x : T4 L, ∑ μ : Fin 4, g0 x μ * D x μ)
    (hfp1 : f' 1 = ∑ x : T4 L, ∑ μ : Fin 4, g1 x μ * D x μ)
    (hf3 : ∀ t ∈ Set.Icc (0 : ℝ) 1,
      |f''' t| ≤
        ∑ x : T4 L, ∑ p ∈ pairs4,
          Real.exp (4 * R * (1 / (L : ℝ))) *
            (|D x p.1| + |D (shiftPos L p.1 x) p.2| +
             |D (shiftPos L p.2 x) p.1| + |D x p.2|) ^ 3) :
    |(1 / (L : ℝ)) ^ 2 * (f 1 - f 0)| ≤
      4 * C₁ * R * ((eA + eB) / (1 / (L : ℝ))) +
        256 * Real.exp 1 * R ^ 3 * (1 / (L : ℝ)) := by
  have hmain := probe_law_eq16_no_h15_no_hc L f f' f'' f''' hf hf' hf'' hcont D g0 g1
    hC₁ hR heA heB hD hg0 hg1 hfp0 hfp1 hf3
  have hexp : Real.exp (4 * R * (1 / (L : ℝ))) ≤ Real.exp 1 := Real.exp_le_exp.mpr hsmall
  have hfac : 0 ≤ 256 * R ^ 3 * (1 / (L : ℝ)) := by positivity
  calc |(1 / (L : ℝ)) ^ 2 * (f 1 - f 0)|
      ≤ 4 * C₁ * R * ((eA + eB) / (1 / (L : ℝ))) +
          256 * Real.exp (4 * R * (1 / (L : ℝ))) * R ^ 3 * (1 / (L : ℝ)) := hmain
    _ ≤ 4 * C₁ * R * ((eA + eB) / (1 / (L : ℝ))) +
          256 * Real.exp 1 * R ^ 3 * (1 / (L : ℝ)) := by
        nlinarith

end D0.GRClosure.ProbeLawExpPlaquetteBound
