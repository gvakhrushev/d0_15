import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Data.Fintype.Pigeonhole
import D0.Condensed.TwoVerifierReproducibilityDescent

/-!
# Track 34. Frequency, fibre agreement and finite readouts

These checks concern specified models. The references to B51, B50 and #513
identify the motivating questions, which remain open at the physical level.

* A mode with two variables grows without a common bound over all frequencies
  at fixed positive time. Bounded frequencies allow a uniform estimate.
  The integer calculation separately assumes an upper bound on the time count.
* One disagreeing pair obstructs factorization. Unique continuous descent uses
  agreement on all pairs in each fibre and the effective epimorphism hypothesis.
* Saturation discards information used by the modular bit. A cyclic counter
  retains enough information for each fixed positive scale.
* The size of the joint record bounds the number of inputs it can distinguish.
  The available channels and the distinctions required of them are inputs.

There is no model here of independent preparations, physical access, cost or
gravitational coupling. The inherited names label the motivating examples.
-/

namespace D0.Condensed

open CategoryTheory Filter Topology

noncomputable section

/-! ## A separated mode and an arithmetic condition on the signature -/

private lemma hasDerivAt_cosh_real (x : ℝ) : HasDerivAt Real.cosh (Real.sinh x) x := by
  have h1 : HasDerivAt (fun y : ℝ => (Real.exp y + Real.exp (-y)) / 2)
      ((Real.exp x + Real.exp (-x) * (-1)) / 2) x :=
    ((Real.hasDerivAt_exp x).add ((Real.hasDerivAt_exp (-x)).comp x (hasDerivAt_neg x))).div_const 2
  have h2 := h1.congr_of_eventuallyEq (Eventually.of_forall fun y => Real.cosh_eq y)
  exact h2.congr_deriv (by rw [Real.sinh_eq]; ring)

private lemma hasDerivAt_sinh_real (x : ℝ) : HasDerivAt Real.sinh (Real.cosh x) x := by
  have h1 : HasDerivAt (fun y : ℝ => (Real.exp y - Real.exp (-y)) / 2)
      ((Real.exp x - Real.exp (-x) * (-1)) / 2) x :=
    ((Real.hasDerivAt_exp x).sub ((Real.hasDerivAt_exp (-x)).comp x (hasDerivAt_neg x))).div_const 2
  have h2 := h1.congr_of_eventuallyEq (Eventually.of_forall fun y => Real.sinh_eq y)
  exact h2.congr_deriv (by rw [Real.cosh_eq]; ring)

/-- A scalar function of `t` and `s`. A spatially constant extension would have
zero spatial derivatives. There is no spatial coordinate in this definition. -/
def ultraMode (k δ t s : ℝ) : ℝ :=
  δ * Real.cosh (k * t) * Real.cos (k * s)

/-- The second derivatives sum to zero. At `t = 0` the first time derivative
vanishes and the amplitude is bounded by the given nonnegative `δ`. -/
theorem ultrahyperbolic_mode_pde_exact (k δ t s : ℝ) (hδ : 0 ≤ δ) :
    let u_tt := δ * k ^ 2 * Real.cosh (k * t) * Real.cos (k * s)
    let u_ss := -(δ * k ^ 2 * Real.cosh (k * t) * Real.cos (k * s))
    HasDerivAt (fun τ => ultraMode k δ τ s) (δ * k * Real.sinh (k * t) * Real.cos (k * s)) t ∧
    HasDerivAt (fun τ => δ * k * Real.sinh (k * τ) * Real.cos (k * s)) u_tt t ∧
    HasDerivAt (fun σ => ultraMode k δ t σ) (-(δ * k * Real.cosh (k * t) * Real.sin (k * s))) s ∧
    HasDerivAt (fun σ => -(δ * k * Real.cosh (k * t) * Real.sin (k * σ))) u_ss s ∧
    u_tt + u_ss = 0 ∧
    |ultraMode k δ 0 s| ≤ δ ∧
    δ * k * Real.sinh (k * 0) * Real.cos (k * s) = 0 := by
  dsimp only
  have hlin_t : HasDerivAt (fun τ : ℝ => k * τ) k t := by
    simpa using (hasDerivAt_id t).const_mul k
  have hlin_s : HasDerivAt (fun σ : ℝ => k * σ) k s := by
    simpa using (hasDerivAt_id s).const_mul k
  refine ⟨?_, ?_, ?_, ?_, by ring, ?_, by simp⟩
  · have h1 := ((hasDerivAt_cosh_real (k * t)).comp t hlin_t).const_mul δ
    have h2 := h1.mul_const (Real.cos (k * s))
    exact (h2.congr_of_eventuallyEq (Eventually.of_forall fun τ => by unfold ultraMode; rfl)).congr_deriv (by ring)
  · have h1 := ((hasDerivAt_sinh_real (k * t)).comp t hlin_t).const_mul (δ * k)
    have h2 := h1.mul_const (Real.cos (k * s))
    exact (h2.congr_of_eventuallyEq (Eventually.of_forall fun τ => by rfl)).congr_deriv (by ring)
  · have h1 := ((Real.hasDerivAt_cos (k * s)).comp s hlin_s).const_mul (δ * Real.cosh (k * t))
    exact (h1.congr_of_eventuallyEq (Eventually.of_forall fun σ => by unfold ultraMode; rfl)).congr_deriv (by ring)
  · have h1 := ((Real.hasDerivAt_sin (k * s)).comp s hlin_s).const_mul (-(δ * k * Real.cosh (k * t)))
    exact (h1.congr_of_eventuallyEq (Eventually.of_forall fun σ => by simp)).congr_deriv (by ring)
  · unfold ultraMode
    simp only [mul_zero, Real.cosh_zero, mul_one, abs_mul, abs_of_nonneg hδ]
    calc δ * |Real.cos (k * s)| ≤ δ * 1 :=
          mul_le_mul_of_nonneg_left (Real.abs_cos_le_one _) hδ
      _ = δ := mul_one δ

/-- An amplitude bound alone gives no common bound at fixed positive time
over all positive frequencies. The witness frequency depends on `δ`, `t` and `A`.
Each mode stays finite at every finite time. No restriction on the frequency
or the derivatives of the initial profile in `s` is imposed. -/
theorem ultrahyperbolic_two_time_blowup_no_apriori_M
    (δ t A : ℝ) (hδ : 0 < δ) (ht : 0 < t) (hA : 0 < A) :
    ∃ k : ℝ, 0 < k ∧
      (∀ s : ℝ, |ultraMode k δ 0 s| ≤ δ) ∧
      A < ultraMode k δ t 0 := by
  let k : ℝ := (2 * A / δ + 1) / t
  have hk : 0 < k := by positivity
  refine ⟨k, hk, fun s => (ultrahyperbolic_mode_pde_exact k δ 0 s (le_of_lt hδ)).2.2.2.2.2.1, ?_⟩
  unfold ultraMode
  simp only [mul_zero, Real.cos_zero, mul_one]
  have hkt : k * t = 2 * A / δ + 1 := by
    dsimp only [k]
    field_simp [ne_of_gt ht]
  have hexp1 : k * t + 1 ≤ Real.exp (k * t) := Real.add_one_le_exp (k * t)
  have hexp2 : 0 < Real.exp (-(k * t)) := Real.exp_pos _
  have hcosh : (k * t + 1) / 2 < Real.cosh (k * t) := by
    rw [Real.cosh_eq]
    linarith
  have hmul : δ * ((k * t + 1) / 2) < δ * Real.cosh (k * t) :=
    mul_lt_mul_of_pos_left hcosh hδ
  have hval : δ * ((k * t + 1) / 2) = A + δ := by
    rw [hkt]
    field_simp [ne_of_gt hδ]
    ring
  linarith

/-- With fixed bandwidth the same modes have a common bound at each time. -/
theorem ultraMode_abs_le_of_frequency_bound (k δ t s K : ℝ) (hk : |k| ≤ K) :
    |ultraMode k δ t s| ≤ |δ| * Real.exp (K * |t|) := by
  have hkt : |k * t| ≤ K * |t| := by
    rw [abs_mul]
    exact mul_le_mul_of_nonneg_right hk (abs_nonneg _)
  have hc : Real.cosh (k * t) ≤ Real.exp (K * |t|) := by
    rw [Real.cosh_eq]
    have hp := Real.exp_le_exp.mpr ((le_abs_self _).trans hkt)
    have hn := Real.exp_le_exp.mpr ((neg_le_abs _).trans hkt)
    linarith
  rw [ultraMode, abs_mul, abs_mul, abs_of_pos (Real.cosh_pos _)]
  exact (mul_le_of_le_one_right (by positivity) (Real.abs_cos_le_one _)).trans
    (mul_le_mul_of_nonneg_left hc (abs_nonneg _))

/-- Given `s ≥ 2` and the upper bound on the specified integer time count,
the formulas yield `s = 2` and `s² = 4`. The mode estimate supplies neither
the counting formulas nor the upper bound. -/
theorem d0_signature_uniqueness_4d (s : ℕ) (hs : 2 ≤ s) (h1time : s * (s - 1) / 2 ≤ 1) :
    s = 2 ∧ s * (s - 1) / 2 = 1 ∧ s ^ 2 = 4 := by
  have hs_le : s ≤ 2 := by
    by_contra hgt
    push Not at hgt
    have h3 : 3 ≤ s := hgt
    have hprod : 6 ≤ s * (s - 1) := by
      have : 2 ≤ s - 1 := by omega
      nlinarith
    omega
  have hs2 : s = 2 := by omega
  subst hs2
  norm_num

/-- A pointwise bound on one product of cosines, uniform in frequency and time.
The statement concerns this expression only. -/
theorem one_time_wave_uniform_stability (k δ t x : ℝ) (hδ : 0 ≤ δ) :
    |δ * Real.cos (k * t) * Real.cos (k * x)| ≤ δ := by
  rw [abs_mul, abs_mul, abs_of_nonneg hδ]
  have hc1 : |Real.cos (k * t)| ≤ 1 := Real.abs_cos_le_one _
  have hc2 : |Real.cos (k * x)| ≤ 1 := Real.abs_cos_le_one _
  have hprod : |Real.cos (k * t)| * |Real.cos (k * x)| ≤ 1 := by
    calc |Real.cos (k * t)| * |Real.cos (k * x)| ≤ 1 * 1 :=
          mul_le_mul hc1 hc2 (abs_nonneg _) zero_le_one
      _ = 1 := one_mul 1
  calc δ * |Real.cos (k * t)| * |Real.cos (k * x)|
      = δ * (|Real.cos (k * t)| * |Real.cos (k * x)|) := by ring
    _ ≤ δ * 1 := mul_le_mul_of_nonneg_left hprod hδ
    _ = δ := mul_one δ

/-! ## One pair and all pairs in a fibre -/

/-- For the obstruction, `σ` can be any point map. Only the equality at `s₀`
is used. Disagreement of the two supplied values rules out even a set-theoretic
factor through `π`. No invertibility or observer independence is assumed. -/
theorem step_recoding_dependence_contradicts_two_verifier_independence
    {S T : LightProfinite.{0}} (π : S ⟶ T) (σ : S → S)
    (hsame : ∀ s : S, π (σ s) = π s)
    (V : C(S, ℝ)) (s₀ : S) (hdep : V (σ s₀) ≠ V s₀) :
    (π (σ s₀) = π s₀ ∧ V (σ s₀) ≠ V s₀) ∧
    (¬ ∃ V_T : T → ℝ, ∀ s : S, V_T (π s) = V s) :=
  ⟨⟨hsame s₀, hdep⟩, two_verifiers_reject_fictional_disagreement π V (σ s₀) s₀ (hsame s₀) hdep⟩

/-- All fibre-preserving point permutations suffice to test every pair, since
they include each swap inside a fibre. This does not require the permutations
to be continuous or physically available. One fixed permutation need not test
all pairs. In particular, the identity preserves every verdict. -/
theorem all_point_recodings_iff_fibre_agreement
    {S T : LightProfinite.{0}} (π : S ⟶ T) (V : C(S, ℝ)) :
    (∀ σ : S ≃ S, (∀ s : S, π (σ s) = π s) → ∀ s : S, V (σ s) = V s) ↔
    (∀ s₁ s₂ : S, π s₁ = π s₂ → V s₁ = V s₂) := by
  classical
  constructor
  · intro hinv a b hab
    have hsame : ∀ s : S, π (Equiv.swap a b s) = π s := by
      intro s
      by_cases ha : s = a
      · rw [ha, Equiv.swap_apply_left, hab]
      by_cases hb : s = b
      · rw [hb, Equiv.swap_apply_right, hab]
      rw [Equiv.swap_apply_of_ne_of_ne ha hb]
    simpa only [Equiv.swap_apply_right] using hinv (Equiv.swap a b) hsame b
  · exact fun h σ hsame s => h (σ s) s (hsame s)

/-- Unique continuous descent assumes agreement on every pair with the same
image. The map `π` is assumed to be an effective epimorphism. -/
theorem two_verifier_step_invariance_forces_region_descent
    {S T : LightProfinite.{0}} (π : S ⟶ T) [EffectiveEpi π] (V : C(S, ℝ))
    (hinv : ∀ s₁ s₂ : S, π s₁ = π s₂ → V s₁ = V s₂) :
    ∃! V_T : C(T, ℝ), ∀ s : S, V_T (π s) = V s :=
  (two_verifier_reproducibility_iff_descent π V).mp hinv

/-! ## A saturating counter and a cyclic counter

In §19 of `M1_LEDGER_RU.md`, (41) uses `H` for the contribution of one mark
and `C` for the reserve, with `C/H = 5148h` and `Y = [J > C]`. Formula (42)
uses `H` for its scale. The original equal-parameter example below instead
saturates at `H + 1`. We also separate the two parameters explicitly.

Here `J` ranges over all natural numbers. The ledger asks about reachable
counts on a given preparation. An obstruction on the larger domain does
not establish the availability of either witness in that preparation.
-/

/-- Quotient parity at the supplied scale. -/
def modularBit42 (H J : ℕ) : ℕ :=
  ((J + H) / (2 * H)) % 2

/-- This first argument is a cutoff. The readout retains each count up to the
cutoff and identifies all larger counts. -/
def overflowSaturate (H J : ℕ) : ℕ :=
  min J (H + 1)

/-- Here the saturation cutoff is chosen equal to the scale. The obstruction
applies to decoders whose only input is that saturated reading. -/
theorem modular_bit_42_contradicts_finite_resource_overflow (H : ℕ) (hH : 1 ≤ H) :
    overflowSaturate H (H + 1) = overflowSaturate H (3 * H + 1) ∧
    modularBit42 H (H + 1) = 1 ∧
    modularBit42 H (3 * H + 1) = 0 ∧
    ¬ ∃ f : ℕ → ℕ, ∀ J : ℕ, f (overflowSaturate H J) = modularBit42 H J := by
  have hsat : overflowSaturate H (H + 1) = overflowSaturate H (3 * H + 1) := by
    unfold overflowSaturate
    omega
  have hdiv1 : (H + 1 + H) / (2 * H) = 1 := by
    have h1 : H + 1 + H = (2 * H) * 1 + 1 := by omega
    have hlt : 1 < 2 * H := by omega
    rw [h1, Nat.mul_add_div (by omega : 0 < 2 * H), Nat.div_eq_of_lt hlt]
  have hdiv2 : (3 * H + 1 + H) / (2 * H) = 2 := by
    have h2 : 3 * H + 1 + H = (2 * H) * 2 + 1 := by omega
    have hlt : 1 < 2 * H := by omega
    rw [h2, Nat.mul_add_div (by omega : 0 < 2 * H), Nat.div_eq_of_lt hlt]
  have hb1 : modularBit42 H (H + 1) = 1 := by
    unfold modularBit42; rw [hdiv1]
  have hb2 : modularBit42 H (3 * H + 1) = 0 := by
    unfold modularBit42; rw [hdiv2]
  refine ⟨hsat, hb1, hb2, ?_⟩
  rintro ⟨f, hf⟩
  have h1 := hf (H + 1)
  have h2 := hf (3 * H + 1)
  rw [hsat] at h1
  rw [hb1] at h1
  rw [hb2] at h2
  omega

/-- For fixed positive `H`, adding any multiple of `4H` preserves the bit. -/
theorem modularBit42_add_periods (H J q : ℕ) (hH : 1 ≤ H) :
    modularBit42 H (J + 4 * H * q) = modularBit42 H J := by
  unfold modularBit42
  rw [show J + 4 * H * q + H = 2 * H * (2 * q) + (J + H) by ring,
    Nat.mul_add_div (by omega : 0 < 2 * H)]
  omega

/-- On all natural counts the same obstruction works for an independent
cutoff `C`. Translating both witnesses by `4HC` puts both above `C`. -/
theorem modularBit42_no_factor_of_saturation (H C : ℕ) (hH : 1 ≤ H) :
    ¬ ∃ f : ℕ → ℕ, ∀ J : ℕ, f (overflowSaturate C J) = modularBit42 H J := by
  obtain ⟨_, hb₁, hb₂, _⟩ := modular_bit_42_contradicts_finite_resource_overflow H hH
  have hlarge : C ≤ 4 * H * C := Nat.le_mul_of_pos_left C (by omega)
  rintro ⟨f, hf⟩
  have h₁ := hf (H + 1 + 4 * H * C)
  have h₂ := hf (3 * H + 1 + 4 * H * C)
  rw [modularBit42_add_periods _ _ _ hH, hb₁, overflowSaturate,
    min_eq_right (by omega)] at h₁
  rw [modularBit42_add_periods _ _ _ hH, hb₂, overflowSaturate,
    min_eq_right (by omega)] at h₂
  omega

/-- If a cyclic counter is permitted, `4H` states suffice for fixed `H ≥ 1`.
The initial state has value zero, the update uses only the previous state,
and the bit depends only on the current state. This supplies no permission
to store or read such a counter in a physical execution. -/
theorem modularBit42_finite_counter (H : ℕ) (hH : 1 ≤ H) :
    ∃ (state : ℕ → Fin (4 * H)) (step : Fin (4 * H) → Fin (4 * H))
      (readBit : Fin (4 * H) → ℕ), (state 0).val = 0 ∧
      (∀ J, state (J + 1) = step (state J)) ∧
      (∀ J, readBit (state J) = modularBit42 H J) := by
  have hp : 0 < 4 * H := by omega
  let state : ℕ → Fin (4 * H) := fun J => ⟨J % (4 * H), Nat.mod_lt _ hp⟩
  refine ⟨state, fun x => state (x.val + 1), fun x => modularBit42 H x.val,
    Nat.zero_mod _, ?_, ?_⟩
  · intro J
    exact Fin.ext (Nat.mod_add_mod J (4 * H) 1).symm
  · intro J
    have h := modularBit42_add_periods H (J % (4 * H)) (J / (4 * H)) hH
    rw [Nat.mod_add_div] at h
    exact h.symm

/-- Here `H` denotes the threshold. This classification assumes both threshold
classes are individually constant for `D` and their answers differ. The
saturated reading itself distinguishes `0` and `1` even when `H ≥ 1`. -/
theorem overflow_binary_detector_unique (H : ℕ) (D : ℕ → Bool)
    (hdep : ∀ J₁ J₂ : ℕ, (H < J₁ ↔ H < J₂) → D J₁ = D J₂)
    (hnc : D 0 ≠ D (H + 1)) :
    (∀ J : ℕ, D J = decide (H < J)) ∨ (∀ J : ℕ, D J = !decide (H < J)) := by
  cases h0 : D 0
  · left
    have h1 : D (H + 1) = true := by
      cases h : D (H + 1)
      · rw [h0, h] at hnc; exact absurd rfl hnc
      · rfl
    intro J
    by_cases hJ : H < J
    · have := hdep J (H + 1) (by omega)
      simp [this, h1, hJ]
    · have := hdep J 0 (by omega)
      simp [this, h0, hJ]
  · right
    have h1 : D (H + 1) = false := by
      cases h : D (H + 1)
      · rfl
      · rw [h0, h] at hnc; exact absurd rfl hnc
    intro J
    by_cases hJ : H < J
    · have := hdep J (H + 1) (by omega)
      simp [this, h1, hJ]
    · have := hdep J 0 (by omega)
      simp [this, h0, hJ]

/-! ## Capacity of a joint finite record -/

/-- Exact size criterion for preserving all `3^N` input labels. A bound on one
channel need not bound the joint record when another channel is readable. -/
theorem finite_record_injective_iff (N K : ℕ) :
    (∃ enc : Fin (3 ^ N) → Fin K, Function.Injective enc) ↔ 3 ^ N ≤ K := by
  constructor
  · rintro ⟨enc, hinj⟩
    simpa using Fintype.card_le_of_injective enc hinj
  · intro hle
    refine ⟨fun x => ⟨x.val, lt_of_lt_of_le x.isLt hle⟩, ?_⟩
    intro x y h
    exact Fin.ext (by simpa using congrArg Fin.val h)

/-- `4^N` is one sufficient capacity. At `N = 0` both types are singletons.
The statement is an injection of finite types, with no physical consistency
or cost assertion. -/
theorem sr_with_free_side_channel_is_two_verifier_consistent (N : ℕ) :
    ∃ enc : Fin (3 ^ N) → Fin (4 ^ N), Function.Injective enc := by
  exact (finite_record_injective_iff N (4 ^ N)).mpr (Nat.pow_le_pow_left (by norm_num) N)

/-- Any given encoding into fewer than `3^N` labels collides. To use this as
an obstruction one must require all input distinctions and bound the complete
joint record across all channels. At `K = 0` no such encoding exists. The
premises impose no dynamics or relation between matter and geometry. -/
theorem no_free_side_channel_pigeonhole_kills_hidden1 (N K : ℕ) (hK : K < 3 ^ N)
    (enc : Fin (3 ^ N) → Fin K) :
    ∃ x₁ x₂ : Fin (3 ^ N), x₁ ≠ x₂ ∧ enc x₁ = enc x₂ := by
  have hcard : Fintype.card (Fin K) < Fintype.card (Fin (3 ^ N)) := by
    simp [hK]
  exact Fintype.exists_ne_map_eq_of_card_lt enc hcard

end

end D0.Condensed
