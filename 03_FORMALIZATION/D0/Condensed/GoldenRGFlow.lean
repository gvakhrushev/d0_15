import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.NumberTheory.Real.GoldenRatio
import Mathlib.Tactic

/-!
# Track 16: Golden RG Smooth Interpolation & Periodic Aliasing Obstruction

Directly targets `ASSUMP-RG-SMOOTH-INTERP` (Class A analytic bridge #6 in
`02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md`):
1. Discrete golden RG ladder `rgScale Λ k = Λ * φ^(-k)` and exact step ratio `φ⁻¹`.
2. Smooth β-function `rgBeta_val (g' : ℝ) = -g' / log φ` in the log-scale variable
   `s = -log(μ / Λ) / log φ` (so `μ d/dμ = -(1/log φ) d/ds`).
3. Exact agreement between smooth β-function and discrete golden RG slope on affine flows
   `g(s) = g₀ + c s` (`goldenRG_affine_beta_exact`).
4. Multiplicative semigroup uniqueness (`goldenRG_semigroup_unique`): any continuous
   multiplicative positive flow `G` with `G(s+t) = G(s) G(t) / G(0)` and `G(1) = G(0)/φ`
   equals `G(0) * φ^(-s)` uniquely on `ℝ`.
5. Sharp periodic-aliasing no-go (`goldenRG_periodic_aliasing_nogo`): for any amplitude `A ∈ ℝ`,
   `g_A(s) = g₀ + c s + A sin(2π s)` agrees with `g₀ + c k` at EVERY integer RG stage `k ∈ ℤ`,
   yet shifts the smooth β-function at every integer stage by `-2π A / log φ`.
-/

namespace D0.Condensed

open Real

/-- Discrete/continuous golden RG scale `μ(s) = Λ * φ^(-s)`. -/
noncomputable def rgScale (Λ s : ℝ) : ℝ := Λ * goldenRatio ^ (-s)

/-- `log φ > 0`. -/
theorem log_goldenRatio_pos : 0 < Real.log goldenRatio :=
  Real.log_pos one_lt_goldenRatio

/-- Exact one-step golden RG scale ratio: `μ(s + 1) = μ(s) / φ`. -/
theorem rgScale_step (Λ s : ℝ) :
    rgScale Λ (s + 1) = rgScale Λ s / goldenRatio := by
  unfold rgScale
  have hphi : 0 < goldenRatio := goldenRatio_pos
  rw [neg_add, Real.rpow_add hphi, Real.rpow_neg_one, div_eq_mul_inv, mul_assoc]

/-- Discrete golden RG slope between adjacent integer stages:
    `β_φ(g, k) = (g(k + 1) - g(k)) / (-log φ)`. -/
noncomputable def discreteGoldenBeta (g : ℝ → ℝ) (k : ℤ) : ℝ :=
  (g ((k : ℝ) + 1) - g (k : ℝ)) / (-Real.log goldenRatio)

/-- Continuous β-function value corresponding to derivative `g' = dg/ds`:
    since `μ = Λ φ^(-s)`, `μ dg/dμ = -(1 / log φ) dg/ds`. -/
noncomputable def smoothBetaFromDeriv (g' : ℝ) : ℝ :=
  -g' / Real.log goldenRatio

/-- Affine coupling trajectory `g(s) = g₀ + c s`. -/
def affineCoupling (g₀ c s : ℝ) : ℝ := g₀ + c * s

/-- Derivative of `affineCoupling g₀ c` is identically `c`. -/
theorem hasDerivAt_affineCoupling (g₀ c s : ℝ) :
    HasDerivAt (affineCoupling g₀ c) c s := by
  have h1 : HasDerivAt (fun x : ℝ => g₀) 0 s := hasDerivAt_const s g₀
  have h2 : HasDerivAt (fun x : ℝ => c * x) (c * 1) s := (hasDerivAt_id s).const_mul c
  simpa [affineCoupling, zero_add, mul_one] using h1.add h2

/-- Exact agreement of smooth and discrete golden β-functions on affine trajectories. -/
theorem goldenRG_affine_beta_exact (g₀ c : ℝ) (k : ℤ) :
    discreteGoldenBeta (affineCoupling g₀ c) k = smoothBetaFromDeriv c := by
  unfold discreteGoldenBeta affineCoupling smoothBetaFromDeriv
  have hnum : g₀ + c * ((k : ℝ) + 1) - (g₀ + c * (k : ℝ)) = c := by ring
  rw [hnum, div_neg, neg_div]

/-- Perturbed smooth coupling `g_A(s) = g₀ + c s + A sin(2π s)`. -/
noncomputable def aliasedCoupling (g₀ c A s : ℝ) : ℝ :=
  g₀ + c * s + A * Real.sin (2 * Real.pi * s)

/-- `aliasedCoupling` agrees identically with `affineCoupling` at every integer RG stage `k ∈ ℤ`. -/
theorem aliasedCoupling_eq_at_int (g₀ c A : ℝ) (k : ℤ) :
    aliasedCoupling g₀ c A (k : ℝ) = affineCoupling g₀ c (k : ℝ) := by
  unfold aliasedCoupling affineCoupling
  have hsin : Real.sin (2 * Real.pi * (k : ℝ)) = 0 := by
    have hmul : 2 * Real.pi * (k : ℝ) = ((2 * k : ℤ) : ℝ) * Real.pi := by
      push_cast; ring
    rw [hmul]
    exact Real.sin_int_mul_pi (2 * k)
  rw [hsin, mul_zero, add_zero]

/-- Derivative of `aliasedCoupling g₀ c A` at any real `s`. -/
theorem hasDerivAt_aliasedCoupling (g₀ c A s : ℝ) :
    HasDerivAt (aliasedCoupling g₀ c A) (c + 2 * Real.pi * A * Real.cos (2 * Real.pi * s)) s := by
  have hlin : HasDerivAt (fun x : ℝ => g₀ + c * x) c s := hasDerivAt_affineCoupling g₀ c s
  have harg : HasDerivAt (fun x : ℝ => 2 * Real.pi * x) (2 * Real.pi) s := by
    simpa [mul_one] using (hasDerivAt_id s).const_mul (2 * Real.pi)
  have hsin : HasDerivAt (fun x : ℝ => Real.sin (2 * Real.pi * x))
      (Real.cos (2 * Real.pi * s) * (2 * Real.pi)) s :=
    (Real.hasDerivAt_sin (2 * Real.pi * s)).comp s harg
  have hpert : HasDerivAt (fun x : ℝ => A * Real.sin (2 * Real.pi * x))
      (A * (Real.cos (2 * Real.pi * s) * (2 * Real.pi))) s :=
    hsin.const_mul A
  have hsum := hlin.add hpert
  convert hsum using 1
  ring

/-- Sharp periodic-aliasing no-go for `ASSUMP-RG-SMOOTH-INTERP`:
    at every integer RG stage `k ∈ ℤ`, `aliasedCoupling` has the exact same discrete
    samples and discrete β-function as `affineCoupling`, yet its smooth β-function
    is shifted by `-2π A / log φ` (so any prescribed real β-value is realizable!). -/
theorem goldenRG_periodic_aliasing_nogo (g₀ c A : ℝ) (k : ℤ) :
    aliasedCoupling g₀ c A (k : ℝ) = affineCoupling g₀ c (k : ℝ) ∧
    discreteGoldenBeta (aliasedCoupling g₀ c A) k = discreteGoldenBeta (affineCoupling g₀ c) k ∧
    HasDerivAt (aliasedCoupling g₀ c A) (c + 2 * Real.pi * A) (k : ℝ) ∧
    smoothBetaFromDeriv (c + 2 * Real.pi * A) =
      smoothBetaFromDeriv c - (2 * Real.pi * A) / Real.log goldenRatio := by
  refine ⟨aliasedCoupling_eq_at_int g₀ c A k, ?_, ?_, ?_⟩
  · unfold discreteGoldenBeta
    have h1 := aliasedCoupling_eq_at_int g₀ c A (k + 1)
    have h0 := aliasedCoupling_eq_at_int g₀ c A k
    push_cast at h1
    rw [h1, h0]
  · have hd := hasDerivAt_aliasedCoupling g₀ c A (k : ℝ)
    have hcos : Real.cos (2 * Real.pi * (k : ℝ)) = 1 := by
      have hmul : 2 * Real.pi * (k : ℝ) = ((k : ℤ) : ℝ) * (2 * Real.pi) := by ring
      rw [hmul]
      simpa [mul_comm] using Real.cos_int_mul_two_pi k
    simpa [hcos, mul_one] using hd
  · unfold smoothBetaFromDeriv
    ring

/-- Multiplicative semigroup uniqueness on `ℝ`: if `G : ℝ → ℝ` is continuous, strictly positive,
    satisfies `G(s + t) = G(s) * G(t) / G(0)` and `G(1) = G(0) / φ`, then
    `G(s) = G(0) * φ^(-s)` for all `s ∈ ℝ`. -/
theorem goldenRG_semigroup_unique (G : ℝ → ℝ)
    (hcont : Continuous G)
    (hpos : ∀ s, 0 < G s)
    (hcocycle : ∀ s t, G (s + t) = G s * G t / G 0)
    (hstep : G 1 = G 0 / goldenRatio) :
    ∀ s : ℝ, G s = rgScale (G 0) s := by
  have hG0 : 0 < G 0 := hpos 0
  have hphi : 0 < goldenRatio := goldenRatio_pos
  -- Define L(s) = log (G s / G 0); L is continuous and additive with L(1) = -log φ
  let L : ℝ → ℝ := fun s => Real.log (G s / G 0)
  have hLcont : Continuous L := by
    have hdiv : Continuous (fun s => G s / G 0) := hcont.div_const (G 0)
    exact Continuous.log hdiv (fun s => ne_of_gt (div_pos (hpos s) hG0))
  have hLadd : ∀ s t, L (s + t) = L s + L t := by
    intro s t
    change Real.log (G (s + t) / G 0) = Real.log (G s / G 0) + Real.log (G t / G 0)
    have hratio : G (s + t) / G 0 = (G s / G 0) * (G t / G 0) := by
      rw [hcocycle s t]
      field_simp [ne_of_gt hG0]
    rw [hratio, Real.log_mul (ne_of_gt (div_pos (hpos s) hG0)) (ne_of_gt (div_pos (hpos t) hG0))]
  have hL1 : L 1 = -Real.log goldenRatio := by
    change Real.log (G 1 / G 0) = -Real.log goldenRatio
    rw [hstep]
    have h1 : G 0 / goldenRatio / G 0 = goldenRatio⁻¹ := by
      field_simp [ne_of_gt hG0, ne_of_gt hphi]
    rw [h1, Real.log_inv]
  -- Continuous additive map on ℝ is linear: L(s) = s * L(1)
  let f : ℝ →+ ℝ := AddMonoidHom.mk' L hLadd
  have hf_lin : ∀ s : ℝ, L s = s * L 1 := by
    have hclm : ∀ s : ℝ, f s = s * f 1 := by
      intro s
      have hmap := (AddMonoidHom.toRealLinearMap f hLcont).map_smul s (1 : ℝ)
      simpa [f, smul_eq_mul, mul_one] using hmap
    exact hclm
  intro s
  have hLs : Real.log (G s / G 0) = (-s) * Real.log goldenRatio := by
    have := hf_lin s
    rw [hL1] at this
    linarith
  have hexp : G s / G 0 = goldenRatio ^ (-s) := by
    rw [Real.rpow_def_of_pos hphi, ← Real.exp_log (div_pos (hpos s) hG0), hLs]
    congr 1
    ring
  unfold rgScale
  calc G s = (G s / G 0) * G 0 := by field_simp [ne_of_gt hG0]
    _ = goldenRatio ^ (-s) * G 0 := by rw [hexp]
    _ = G 0 * goldenRatio ^ (-s) := mul_comm _ _

end D0.Condensed
