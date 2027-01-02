import Mathlib.Data.Finset.Card
import Mathlib.Topology.Order.Basic
import Mathlib.Order.Filter.AtTopBot.Basic
import Mathlib.Tactic

/-!
# Timelike Curvature-Dimension (`TCD_p(K, N)`) Stability & Chronological Doubling Precompactness

Directly reinforces the Lorentzian Gromov–Hausdorff continuum-limit pillar
(`arXiv:2504.10380` Mondino–Sämann; `arXiv:2507.06836` Braun–Gigli–McCann–Ohanyan–Sämann;
`arXiv:2204.13330` Cavalletti–Mondino):

1. **Exact Stability of Synthetic `TCD(K, N)` Entropic Convexity Under Limit Passage**:
   Formalizes the quadratic/dimensional timelike entropic convexity inequality
   `Ent(μ_s) ≤ (1 - s) Ent(μ₀) + s Ent(μ₁) - (K / 2) s (1 - s) τ(μ₀, μ₁)²`
   and proves **exact stability** (`tcd_entropic_convexity_limit`): if a refining sequence of
   discrete causal-set geometries satisfies `TCD(K_n, ∞)` with `K_n → K`, `Ent_n → Ent`, and
   `τ_n → τ`, then the continuum limit satisfies `TCD(K, ∞)` identically.

2. **Exact Stability of the Finite-Dimensional `TCD(K, N)` Variance-Corrected Bound**:
   Proves stability of the sharper finite-dimension (`N > 0`) inequality
   `Ent(μ_s) ≤ (1 - s) Ent(μ₀) + s Ent(μ₁) - (K / 2) s (1 - s) τ² - (1 / N) s (1 - s) (Ent(μ₁) - Ent(μ₀))²`
   under `K_n → K`, `N_n → N` (`N > 0`), `Ent_n → Ent`, and `τ_n → τ` (`tcd_KN_entropic_limit`).

3. **Exact `ε`-Net Cardinality Bound Under Chronological Doubling (`doubling_net_card_bound`)**:
   If a causal diamond satisfies the `D`-doubling covering property across dyadic scales
   `R · 2^{-k}`, proves by induction that the finite `ε`-net cardinality is bounded by `D^k`
   (`(R · 2^{-k})-net` of size `≤ D^k`), giving the quantitative precompactness bound needed for
   pointed Lorentzian Gromov–Hausdorff (pLGH) convergence.

Epistemic boundary: `GR_closed=false`. Proves the exact stability of synthetic curvature bounds
and dyadic doubling cardinality; proving that D0's native discrete causal poset satisfies uniform
chronological doubling and `TCD(K_n, 4)` remains an open physical bridge.
-/

namespace D0.Condensed.LorentzianTCDStability

open Filter Topology

/-!
## Part 1: Exact Stability of Synthetic `TCD(K, ∞)` and `TCD(K, N)` Inequalities
-/

/-- Infinite-dimensional synthetic timelike entropic convexity inequality `TCD(K, ∞)`
    evaluated along a midpoint/interpolation parameter `s ∈ [0, 1]`. -/
def TCDInftyIneq (K s e0 e1 es tau : ℝ) : Prop :=
  es ≤ (1 - s) * e0 + s * e1 - (K / 2) * s * (1 - s) * tau ^ 2

/-- **Exact `TCD(K, ∞)` Stability Theorem**:
    If a sequence of discrete approximations satisfies `TCD(K_n, ∞)` and
    `K_n → K`, `e0_n → e0`, `e1_n → e1`, `es_n → es`, `tau_n → tau`,
    then the continuum limit satisfies `TCD(K, ∞)` identically. -/
theorem tcd_entropic_convexity_limit
    (s : ℝ)
    (K e0 e1 es tau : ℕ → ℝ)
    (K_lim e0_lim e1_lim es_lim tau_lim : ℝ)
    (hK : Tendsto K atTop (𝓝 K_lim))
    (he0 : Tendsto e0 atTop (𝓝 e0_lim))
    (he1 : Tendsto e1 atTop (𝓝 e1_lim))
    (hes : Tendsto es atTop (𝓝 es_lim))
    (htau : Tendsto tau atTop (𝓝 tau_lim))
    (hineq : ∀ n, TCDInftyIneq (K n) s (e0 n) (e1 n) (es n) (tau n)) :
    TCDInftyIneq K_lim s e0_lim e1_lim es_lim tau_lim := by
  unfold TCDInftyIneq at hineq ⊢
  have hrhs : Tendsto
      (fun n => (1 - s) * e0 n + s * e1 n - (K n / 2) * s * (1 - s) * (tau n) ^ 2)
      atTop
      (𝓝 ((1 - s) * e0_lim + s * e1_lim - (K_lim / 2) * s * (1 - s) * tau_lim ^ 2)) := by
    refine ((he0.const_mul (1 - s)).add (he1.const_mul s)).sub ?_
    exact ((((hK.div_const 2).mul_const s).mul_const (1 - s)).mul (htau.pow 2))
  exact le_of_tendsto_of_tendsto hes hrhs (Eventually.of_forall hineq)

/-- Finite-dimensional (`N > 0`) synthetic timelike entropic convexity inequality `TCD(K, N)`
    (with the exact `-(1/N) s (1-s) (e₁ - e₀)²` variance-improvement term). -/
def TCDKNIneq (K N s e0 e1 es tau : ℝ) : Prop :=
  es ≤ (1 - s) * e0 + s * e1 - (K / 2) * s * (1 - s) * tau ^ 2 -
       (1 / N) * s * (1 - s) * (e1 - e0) ^ 2

/-- **Exact `TCD(K, N)` Stability Theorem** (for `N_lim > 0`):
    Dimension-corrected synthetic timelike Ricci bounds pass cleanly to the continuum limit. -/
theorem tcd_KN_entropic_limit
    (s : ℝ)
    (K N e0 e1 es tau : ℕ → ℝ)
    (K_lim N_lim e0_lim e1_lim es_lim tau_lim : ℝ)
    (hN_ne : N_lim ≠ 0)
    (hK : Tendsto K atTop (𝓝 K_lim))
    (hN : Tendsto N atTop (𝓝 N_lim))
    (he0 : Tendsto e0 atTop (𝓝 e0_lim))
    (he1 : Tendsto e1 atTop (𝓝 e1_lim))
    (hes : Tendsto es atTop (𝓝 es_lim))
    (htau : Tendsto tau atTop (𝓝 tau_lim))
    (hineq : ∀ n, TCDKNIneq (K n) (N n) s (e0 n) (e1 n) (es n) (tau n)) :
    TCDKNIneq K_lim N_lim s e0_lim e1_lim es_lim tau_lim := by
  unfold TCDKNIneq at hineq ⊢
  have h1 : Tendsto
      (fun n => (1 - s) * e0 n + s * e1 n - (K n / 2) * s * (1 - s) * (tau n) ^ 2)
      atTop
      (𝓝 ((1 - s) * e0_lim + s * e1_lim - (K_lim / 2) * s * (1 - s) * tau_lim ^ 2)) :=
    ((he0.const_mul (1 - s)).add (he1.const_mul s)).sub
      ((((hK.div_const 2).mul_const s).mul_const (1 - s)).mul (htau.pow 2))
  have h2 : Tendsto
      (fun n => (1 / N n) * s * (1 - s) * (e1 n - e0 n) ^ 2)
      atTop
      (𝓝 ((1 / N_lim) * s * (1 - s) * (e1_lim - e0_lim) ^ 2)) :=
    ((((tendsto_const_nhds.div hN hN_ne).mul_const s).mul_const (1 - s)).mul
      ((he1.sub he0).pow 2))
  exact le_of_tendsto_of_tendsto hes (h1.sub h2) (Eventually.of_forall hineq)

/-- **Two-Sided Midpoint Pinning Implies Exact Ricci Scalar Match**:
    If `s = 1/2`, `tau > 0`, and both `TCD(K, ∞)` and its reverse bound `TCD⁺(K, ∞)` hold with
    equal constant `K`, then the midpoint entropy defect equals `-(K / 8) * tau²` exactly. -/
theorem tcd_midpoint_two_sided_pinning (K e0 e1 em tau : ℝ)
    (hlo : em ≤ (e0 + e1) / 2 - (K / 8) * tau ^ 2)
    (hhi : (e0 + e1) / 2 - (K / 8) * tau ^ 2 ≤ em) :
    em = (e0 + e1) / 2 - (K / 8) * tau ^ 2 :=
  le_antisymm hlo hhi

/-- **`TCD(K, N)` Strictly Strengthens `TCD(K, ∞)`**:
    For any `N > 0` and `s ∈ [0, 1]`, the finite-dimensional bound `TCD(K, N)` implies `TCD(K, ∞)`. -/
theorem tcd_KN_implies_tcd_infty {K N s e0 e1 es tau : ℝ}
    (hN : 0 < N) (hs0 : 0 ≤ s) (hs1 : s ≤ 1)
    (h : TCDKNIneq K N s e0 e1 es tau) :
    TCDInftyIneq K s e0 e1 es tau := by
  unfold TCDKNIneq at h
  unfold TCDInftyIneq
  have hterm : 0 ≤ (1 / N) * s * (1 - s) * (e1 - e0) ^ 2 := by
    have h1s : 0 ≤ 1 - s := by linarith
    positivity
  linarith

/-!
## Part 2: Chronological Doubling & Finite `ε`-Net Precompactness Cardinality Bound
-/

/-- A discrete metric/causal-diamond covering family satisfies `D`-doubling at scale factor 2
    if every level-`k` net `net k` grows by at most a factor `D` upon halving the resolution. -/
structure DyadicDoublingCover (α : Type*) where
  /-- Finite `R · 2^{-k}`-net at dyadic refinement level `k`. -/
  net : ℕ → Finset α
  /-- Doubling constant `D ≥ 1`. -/
  D : ℕ
  /-- Base diamond is covered by a single center. -/
  base_card_le_one : (net 0).card ≤ 1
  /-- Halving the resolution multiplies the required net size by at most `D`. -/
  step_card_le : ∀ k : ℕ, (net (k + 1)).card ≤ D * (net k).card

/-- **Exact Quantitative Precompactness Cardinality Bound**:
    For any `D`-doubling causal-diamond cover, the cardinality of the `(R · 2^{-k})`-net is
    uniformly bounded by `D ^ k`. -/
theorem doubling_net_card_bound {α : Type*} (C : DyadicDoublingCover α) :
    ∀ k : ℕ, (C.net k).card ≤ C.D ^ k := by
  intro k
  induction k with
  | zero =>
    simpa using C.base_card_le_one
  | succ k ih =>
    calc (C.net (k + 1)).card
        ≤ C.D * (C.net k).card := C.step_card_le k
      _ ≤ C.D * C.D ^ k := Nat.mul_le_mul_left C.D ih
      _ = C.D ^ (k + 1) := by ring

/-- **Explicit 4D Causal-Diamond Volume-Doubling Example** (`D = 2^4 = 16`):
    A 4D dyadic refinement multiplies the diamond net size by at most `16^k`. -/
theorem dim4_doubling_bound {α : Type*} (C : DyadicDoublingCover α) (hD : C.D = 16) (k : ℕ) :
    (C.net k).card ≤ 16 ^ k := by
  simpa [hD] using doubling_net_card_bound C k

end D0.Condensed.LorentzianTCDStability
