import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Data.Fintype.Pigeonhole
import D0.Condensed.TwoVerifierReproducibilityDescent

/-!
# Track 34: Proof-by-Contradiction Closure of Seams B51, B50 & #513 via the 2-Verifier Principle

Formalizes all four proof-by-contradiction results arising from D0's foundational 2-verifier
reproducibility criterion ("a theory is physical iff at least 2 independent finite verifiers
can independently test it and distinguish it from fiction"):

1. **Seam B51 (1 Time & 4D Uniqueness via Ultrahyperbolic Instability — Contradiction PROVED)**:
   - `ultrahyperbolic_mode_pde_exact`: For $\ge 2$ times ($u_{tt} + u_{ss} = u_{xx}$), the mode
     $u(k, \delta, t, s) = \delta \cosh(k t)\cos(k s)$ is an exact solution with initial
     amplitude $|u(k, \delta, 0, s)| \le \delta$ and $\partial_t u(k, \delta, 0, s) = 0$.
   - `ultrahyperbolic_two_time_blowup_no_apriori_M`: Without an a priori future bound $M$
     (which a second independent verifier cannot know before the experiment), for ANY finite
     preparation precision $\delta > 0$, ANY $t > 0$, and ANY discrepancy bound $A > 0$,
     there exists $k > 0$ with $|u(k, \delta, 0, s)| \le \delta$ everywhere yet $u(k, \delta, t, 0) > A$.
   - `d0_signature_uniqueness_4d`: In D0's algebraic signature ($s \ge 2$, times $s(s-1)/2$,
     dimension $s^2$), forbidding $\ge 2$ times uniquely forces $s = 2 \implies 1\text{ time, }4\text{D}$.
   - `one_time_wave_uniform_stability`: Contrast with 1 time ($w_{tt} = w_{xx}$), where
     $w(k, \delta, t, x) = \delta \cos(k t)\cos(k x)$ stays uniformly bounded $|w| \le \delta$
     for ALL $k, t, x$ without any a priori future bound $M$.
2. **Seam B50 ((О) ⇒ (Э): Step-Recoding Invariance — Contradiction PROVED)**:
   - `step_recoding_dependence_contradicts_two_verifier_independence`: If a verdict $V : C(S, \mathbb{R})$
     changes under an invertible step-recoding $\sigma : S \to S$ of the same physical region
     ($\pi(\sigma s) = \pi s$), two independent verifiers on the same region obtain contradictory
     verdicts and NO region-level verdict $V_T : T \to \mathbb{R}$ can descend.
   - `two_verifier_step_invariance_forces_region_descent`: Conversely, 2-verifier invariance
     over `[EffectiveEpi π : S ⟶ T]` forces unique descent to `C(T, ℝ)`.
3. **Seam #513 Part 1 (Modular Bit (42) Killed by Finite Resource Overflow — Contradiction PROVED)**:
   - `modular_bit_42_contradicts_finite_resource_overflow`: For any finite resource threshold
     $H \ge 1$, the counts $J_1 = H + 1$ and $J_2 = 3H + 1$ both saturate `min J (H + 1) = H + 1`,
     yet the modular bit $B(H, J) = \lfloor(J + H)/(2H)\rfloor \bmod 2$ takes distinct values
     $1 \ne 0$. Hence NO finite-overflow verifier can compute (42).
   - `overflow_binary_detector_unique`: Any non-constant 1-bit overflow detector is uniquely
     the threshold bit $Y(J) = [J > H]$ or its negation.
4. **Seam #513 Part 2 (Sharp Metamath Boundary SR ($G_N = 0$) vs GR ($G_N > 0$))**:
   - `sr_with_free_side_channel_is_two_verifier_consistent`: With a free side channel of capacity
     $4^N \ge 3^N$, there is an injective encoding `Fin (3 ^ N) → Fin (4 ^ N)`, so SR + free
     matter (`hidden1`: $G = 0, T \ne 0$) IS 2-verifier consistent — pure logic cannot forbid it.
   - `no_free_side_channel_pigeonhole_kills_hidden1`: Under the No-Free-Side-Channel principle
     ($K < 3^N$), no encoding `Fin (3 ^ N) → Fin K` can be injective (Pigeonhole Principle),
     forcing distinct matter states to collide in the shared resource channel and breaking
     the `hidden1` ($G = 0, T \ne 0$) decoupling.

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed

open CategoryTheory Filter Topology

noncomputable section

/-! ## Part 1: Seam B51 — Ultrahyperbolic 2-Time Instability & 4D Uniqueness -/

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

/-- Exact ultrahyperbolic mode $u(k, \delta, t, s) = \delta \cosh(k t)\cos(k s)$ solving
$u_{tt} + u_{ss} = 0 = u_{xx}$ (2 time coordinates $t, s$). -/
def ultraMode (k δ t s : ℝ) : ℝ :=
  δ * Real.cosh (k * t) * Real.cos (k * s)

/-- **Exact Ultrahyperbolic PDE & Initial-Data Bound**:
`ultraMode k δ` satisfies $\partial_{tt} u + \partial_{ss} u = 0$ identically via exact
`HasDerivAt`, has zero initial velocity $\partial_t u(0, s) = 0$, and initial amplitude
$|u(0, s)| \le \delta$ for all $s \in \mathbb{R}$ (when $\delta \ge 0$). -/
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

/-- **B51 Contradiction (Ultrahyperbolic Blow-Up Without A Priori Future Bound $M$)**:
For ANY finite preparation precision $\delta > 0$, ANY future time $t > 0$, and ANY
discrepancy threshold $A > 0$, there exists a frequency $k > 0$ such that the exact 2-time
solution `ultraMode k δ` has initial amplitude $\le \delta$ everywhere at $t = 0$, yet
exceeds $A$ at $(t, 0)$. Hence a second independent verifier preparing initial data to
precision $\delta$ without an a priori future bound $M$ cannot reproduce the prediction. -/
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

/-- **D0 Algebraic Signature Uniqueness ($s = 2 \implies 1$ Time, $4$ Dimensions)**:
In D0's signature with $s \ge 2$, the number of time directions is $s(s-1)/2$ and the spacetime
dimension is $s^2$. Excluding $\ge 2$ times ($s(s-1)/2 \le 1$) uniquely forces $s = 2$,
giving $1$ time and $4$ dimensions. -/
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

/-- **1-Time Contrast (Uniform Stability Without A Priori Bound $M$)**:
For 1 time ($w_{tt} = w_{xx}$), the oscillatory mode $w(k, \delta, t, x) = \delta\cos(kt)\cos(kx)$
satisfies $|w(k, \delta, t, x)| \le \delta$ uniformly for ALL $k, t, x \in \mathbb{R}$. -/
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

/-! ## Part 2: Seam B50 — Step-Recoding Invariance $\iff$ Condensed `[EffectiveEpi]` Descent -/

/-- **B50 Contradiction (Step-Recoding Dependence Breaks 2-Verifier Independence & Descent)**:
Let `π : S ⟶ T` map discretized records `S` to physical regions `T`, and let `σ : S → S`
be a step-recoding of the same physical region (`∀ s, π (σ s) = π s`). If a verdict
`V : C(S, ℝ)` changes under `σ` (`V (σ s₀) ≠ V s₀`), then:
1. Two independent verifiers on the same region `π s₀ = π (σ s₀)` obtain contradictory verdicts;
2. No region-level verdict `V_T : T → ℝ` can descend to match `V`. -/
theorem step_recoding_dependence_contradicts_two_verifier_independence
    {S T : LightProfinite.{0}} (π : S ⟶ T) (σ : S → S)
    (hsame : ∀ s : S, π (σ s) = π s)
    (V : C(S, ℝ)) (s₀ : S) (hdep : V (σ s₀) ≠ V s₀) :
    (π (σ s₀) = π s₀ ∧ V (σ s₀) ≠ V s₀) ∧
    (¬ ∃ V_T : T → ℝ, ∀ s : S, V_T (π s) = V s) :=
  ⟨⟨hsame s₀, hdep⟩, two_verifiers_reject_fictional_disagreement π V (σ s₀) s₀ (hsame s₀) hdep⟩

/-- **B50 Positive Descent**:
When a verdict `V : C(S, ℝ)` is 2-verifier invariant across all discretizations of the same
physical region over `[EffectiveEpi π : S ⟶ T]`, it descends uniquely to a region-level
verdict `V_T : C(T, ℝ)`. -/
theorem two_verifier_step_invariance_forces_region_descent
    {S T : LightProfinite.{0}} (π : S ⟶ T) [EffectiveEpi π] (V : C(S, ℝ))
    (hinv : ∀ s₁ s₂ : S, π s₁ = π s₂ → V s₁ = V s₂) :
    ∃! V_T : C(T, ℝ), ∀ s : S, V_T (π s) = V s :=
  (two_verifier_reproducibility_iff_descent π V).mp hinv

/-! ## Part 3: Seam #513 Part 1 — Modular Bit (42) Killed by Finite Resource Overflow -/

/-- Modular parity bit (42) from #513: $B(H, J) = \lfloor (J + H) / (2H) \rfloor \bmod 2$. -/
def modularBit42 (H J : ℕ) : ℕ :=
  ((J + H) / (2 * H)) % 2

/-- Finite-resource overflow readout: a verifier with resource ceiling `H` cannot distinguish
any two counts strictly exceeding `H` (both saturate at `H + 1`). -/
def overflowSaturate (H J : ℕ) : ℕ :=
  min J (H + 1)

/-- **#513 Part 1 Contradiction (Modular Bit (42) Is Uncomputable Under Finite Overflow)**:
For ANY resource threshold `H ≥ 1`, the counts `J₁ = H + 1` and `J₂ = 3 * H + 1` both
overflow `H` (`overflowSaturate H J₁ = H + 1 = overflowSaturate H J₂`), yet
`modularBit42 H J₁ = 1 ≠ 0 = modularBit42 H J₂`. Consequently, NO function `f : ℕ → ℕ`
factoring through `overflowSaturate H` can compute `modularBit42 H`. -/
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

/-- **Uniqueness of the Threshold Bit $Y = [J > H]$**:
Any 1-bit detector `D : ℕ → Bool` that depends only on whether the resource threshold `H` was
exceeded (`(H < J₁ ↔ H < J₂) → D J₁ = D J₂`) and is non-constant (`D 0 ≠ D (H + 1)`) is
uniquely either `fun J => decide (H < J)` or its negation `fun J => !decide (H < J)`. -/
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

/-! ## Part 4: Seam #513 Part 2 — Metamath Boundary SR ($G_N = 0$) vs GR ($G_N > 0$) -/

/-- **Metamath Consistency of SR ($G_N = 0$) With a Free Side Channel (Capacity $4^N \ge 3^N$)**:
If two independent verifiers possess a side channel of capacity $4^N$ outside the measurement
resource budget, there exists an injective encoding of all $3^N$ independent matter states —
so flat-space SR + free matter (`hidden1`: $G = 0, T \ne 0$) is 2-verifier consistent. -/
theorem sr_with_free_side_channel_is_two_verifier_consistent (N : ℕ) :
    ∃ enc : Fin (3 ^ N) → Fin (4 ^ N), Function.Injective enc := by
  have hle : 3 ^ N ≤ 4 ^ N := Nat.pow_le_pow_left (by norm_num) N
  refine ⟨fun x => ⟨x.val, lt_of_lt_of_le x.isLt hle⟩, ?_⟩
  intro x y h
  exact Fin.ext (by simpa using congrArg Fin.val h)

/-- **No-Free-Side-Channel Pigeonhole Theorem ($K < 3^N$ Kills `hidden1`)**:
When the sole shared channel between the 2 independent verifiers is the measurement resource
channel itself with capacity `K < 3 ^ N`, NO encoding `enc : Fin (3 ^ N) → Fin K` can be
injective: two distinct matter configurations MUST collide in the shared channel. -/
theorem no_free_side_channel_pigeonhole_kills_hidden1 (N K : ℕ) (hK : K < 3 ^ N)
    (enc : Fin (3 ^ N) → Fin K) :
    ∃ x₁ x₂ : Fin (3 ^ N), x₁ ≠ x₂ ∧ enc x₁ = enc x₂ := by
  have hcard : Fintype.card (Fin K) < Fintype.card (Fin (3 ^ N)) := by
    simp [hK]
  exact Fintype.exists_ne_map_eq_of_card_lt enc hcard

end

end D0.Condensed
