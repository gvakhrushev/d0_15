import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Data.Matrix.Basic
import Mathlib.Data.Matrix.Mul
import Mathlib.Algebra.BigOperators.Group.Finset.Basic

/-!
# Critical Solder Hessian Obstruction & Fixed-Metric Stationary Homotopy

This file formalizes two core analytic theorems for the curved stationary-sector
obstruction program (`MEMO_A4D_RESOLVED_CURVED_STATIONARY_CLOSURE.md`, §§9.15, 9.33, 9.42):

1. **Cofactor Critical-Line Link-Derivative Obstruction**:
   For any differentiable family of symmetric real `n × n` matrices `M(s)`,
   a differentiable cofactor vector family `V(s)`, and a scalar `d(s)` satisfying
   `M(s) *ᵥ V(s) = d(s) • e_k`, at every simple root `s₀` (`d(s₀) = 0`, `d'(s₀) ≠ 0`)
   with `V(s₀)_k ≠ 0` and open-chart denominator `Δ(s₀) ≠ 0`:
   - `V(s₀) ∈ ker M(s₀)`,
   - the exact quadratic derivative satisfies `⟨V(s₀), M'(s₀) V(s₀)⟩ = d'(s₀) · V(s₀)_k ≠ 0`,
   - for every nonzero scalar `c ≠ 0`, the un-cleared quadratic action
     `s ↦ (1/2) ⟨c V(s₀), (Δ(s)⁻¹ • M(s)) (c V(s₀))⟩` has strictly nonzero derivative
     `c² d'(s₀) V(s₀)_k / (2 Δ(s₀)) ≠ 0` at `s₀`.
   Consequently, whenever `ker M(s₀)` is 1-dimensional (spanned by `V(s₀)`), no nonzero
   critical coframe at `s₀` can be a stationary point of the quadratic action along `s`.

2. **Fixed-Metric Stationary Homotopy Theorem & Connectedness Counterexample**:
   - Along any differentiable path `s ↦ Y(s)` of stationary points of `y ↦ S(Q, y)`
     at fixed `Q`, the action value is constant: `S(Q, Y(1)) = S(Q, Y(0))`.
   - Sharpness counterexample: for `S(q, y) = y³ - 3 q y`, the total stationary locus
     `{(t², t) : t ∈ ℝ}` is smoothly path-connected, yet the two stationary points
     `(1, -1)` and `(1, 1)` over the same `q = 1` have distinct action values (`2 ≠ -2`)
     and distinct `q`-derivatives (`3 ≠ -3`).
-/

namespace D0.Geometry.CriticalSolderHessianObstruction

open scoped BigOperators
open Matrix Finset

section CofactorObstruction

variable {n : ℕ}

/-- The quadratic form `⟨v, M v⟩ = ∑ᵢ ∑ⱼ vᵢ Mᵢⱼ vⱼ`. -/
def quadForm (M : Matrix (Fin n) (Fin n) ℝ) (v : Fin n → ℝ) : ℝ :=
  ∑ i : Fin n, ∑ j : Fin n, v i * M i j * v j

/-- Equivalence of `quadForm M v` with `∑ᵢ vᵢ (M *ᵥ v)ᵢ`. -/
lemma quadForm_eq_dot_mulVec (M : Matrix (Fin n) (Fin n) ℝ) (v : Fin n → ℝ) :
    quadForm M v = ∑ i : Fin n, v i * (M.mulVec v i) := by
  unfold quadForm
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Matrix.mulVec, dotProduct, Finset.mul_sum]
  refine Finset.sum_congr rfl fun j _ => ?_
  ring

/-- Quadratic form scales quadratically in the vector argument. -/
lemma quadForm_smul_vec (M : Matrix (Fin n) (Fin n) ℝ) (c : ℝ) (v : Fin n → ℝ) :
    quadForm M (c • v) = c ^ 2 * quadForm M v := by
  unfold quadForm
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun j _ => ?_
  simp only [Pi.smul_apply, smul_eq_mul]
  ring

/-- Quadratic form scales linearly in the matrix argument. -/
lemma quadForm_smul_mat (a : ℝ) (M : Matrix (Fin n) (Fin n) ℝ) (v : Fin n → ℝ) :
    quadForm (a • M) v = a * quadForm M v := by
  unfold quadForm
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun j _ => ?_
  simp only [Matrix.smul_apply, smul_eq_mul]
  ring

/-- Symmetry of the bilinear pairing `⟨v, M w⟩ = ⟨M v, w⟩` when `Mᵀ = M`. -/
lemma dot_mulVec_symm {M : Matrix (Fin n) (Fin n) ℝ} (hSymm : M.transpose = M)
    (v w : Fin n → ℝ) :
    (∑ i : Fin n, v i * M.mulVec w i) = ∑ i : Fin n, M.mulVec v i * w i := by
  have h1 : (∑ i : Fin n, v i * M.mulVec w i) = ∑ i : Fin n, ∑ j : Fin n, v i * M i j * w j := by
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Matrix.mulVec, dotProduct, Finset.mul_sum]
    refine Finset.sum_congr rfl fun j _ => by ring
  have h2 : (∑ i : Fin n, M.mulVec v i * w i) = ∑ i : Fin n, ∑ j : Fin n, M i j * v j * w i := by
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Matrix.mulVec, dotProduct, Finset.sum_mul]
  rw [h1, h2, Finset.sum_comm]
  refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
  have hM : M j i = M i j := by
    have := congr_fun (congr_fun hSymm i) j
    simpa [Matrix.transpose_apply] using this
  rw [hM]
  ring

/-- Derivative of each component of `s ↦ M(s) *ᵥ V(s)`. -/
lemma hasDerivAt_mulVec_entry
    (M : ℝ → Matrix (Fin n) (Fin n) ℝ) (M' : Matrix (Fin n) (Fin n) ℝ)
    (V : ℝ → Fin n → ℝ) (V' : Fin n → ℝ) (s₀ : ℝ)
    (hM : ∀ i j, HasDerivAt (fun s => M s i j) (M' i j) s₀)
    (hV : ∀ j, HasDerivAt (fun s => V s j) (V' j) s₀)
    (i : Fin n) :
    HasDerivAt (fun s => (M s).mulVec (V s) i)
      (M'.mulVec (V s₀) i + (M s₀).mulVec V' i) s₀ := by
  have hfun : (fun s => (M s).mulVec (V s) i) = fun s => ∑ j : Fin n, M s i j * V s j := by
    funext s
    simp [Matrix.mulVec, dotProduct]
  rw [hfun]
  have hsum := HasDerivAt.fun_sum (u := Finset.univ)
    (A := fun j s => M s i j * V s j)
    (A' := fun j => M' i j * V s₀ j + M s₀ i j * V' j)
    (x := s₀)
    (fun j _ => (hM i j).mul (hV j))
  convert hsum using 1
  rw [Finset.sum_add_distrib]
  simp [Matrix.mulVec, dotProduct]

/-- Derivative of `s ↦ quadForm (M s) v` at fixed `v`. -/
lemma hasDerivAt_quadForm_fixed_vec
    (M : ℝ → Matrix (Fin n) (Fin n) ℝ) (M' : Matrix (Fin n) (Fin n) ℝ)
    (v : Fin n → ℝ) (s₀ : ℝ)
    (hM : ∀ i j, HasDerivAt (fun s => M s i j) (M' i j) s₀) :
    HasDerivAt (fun s => quadForm (M s) v) (quadForm M' v) s₀ := by
  unfold quadForm
  have houter := HasDerivAt.fun_sum (u := Finset.univ)
    (A := fun i s => ∑ j : Fin n, v i * M s i j * v j)
    (A' := fun i => ∑ j : Fin n, v i * M' i j * v j)
    (x := s₀)
    fun i _ => by
      have hinner := HasDerivAt.fun_sum (u := Finset.univ)
        (A := fun j s => v i * M s i j * v j)
        (A' := fun j => v i * M' i j * v j)
        (x := s₀)
        fun j _ => by
          have h1 : HasDerivAt (fun s => v i * M s i j) (v i * M' i j) s₀ :=
            (hM i j).const_mul (v i)
          exact h1.mul_const (v j)
      exact hinner
  exact houter

/-- **Theorem 1 (Cofactor Kernel Membership)**:
If `M(s) *ᵥ V(s) = d(s) • e_k` and `d(s₀) = 0`, then `V(s₀) ∈ ker M(s₀)`. -/
theorem cofactor_kernel_at_root
    (M : ℝ → Matrix (Fin n) (Fin n) ℝ)
    (V : ℝ → Fin n → ℝ) (d : ℝ → ℝ) (k : Fin n) (s₀ : ℝ)
    (hAdj : ∀ s i, (M s).mulVec (V s) i = if i = k then d s else 0)
    (hd0 : d s₀ = 0) :
    (M s₀).mulVec (V s₀) = 0 := by
  funext i
  rw [hAdj s₀ i, hd0]
  simp

/-- **Theorem 2 (Exact Cofactor Quadratic-Derivative Identity)**:
If `M(s) *ᵥ V(s) = d(s) • e_k` for all `s`, `M(s₀)` is symmetric, and `d(s₀) = 0`,
then `⟨V(s₀), M'(s₀) V(s₀)⟩ = d'(s₀) · V(s₀)_k`. -/
theorem cofactor_quadratic_derivative_identity
    (M : ℝ → Matrix (Fin n) (Fin n) ℝ) (M' : Matrix (Fin n) (Fin n) ℝ)
    (V : ℝ → Fin n → ℝ) (V' : Fin n → ℝ)
    (d : ℝ → ℝ) (d' : ℝ) (k : Fin n) (s₀ : ℝ)
    (hSymm : (M s₀).transpose = M s₀)
    (hM : ∀ i j, HasDerivAt (fun s => M s i j) (M' i j) s₀)
    (hV : ∀ j, HasDerivAt (fun s => V s j) (V' j) s₀)
    (hd : HasDerivAt d d' s₀)
    (hAdj : ∀ s i, (M s).mulVec (V s) i = if i = k then d s else 0)
    (hd0 : d s₀ = 0) :
    quadForm M' (V s₀) = d' * V s₀ k := by
  have hDiff : ∀ i : Fin n,
      M'.mulVec (V s₀) i + (M s₀).mulVec V' i = if i = k then d' else 0 := by
    intro i
    have hL := hasDerivAt_mulVec_entry M M' V V' s₀ hM hV i
    have hEq : (fun s => (M s).mulVec (V s) i) = fun s => if i = k then d s else 0 := by
      funext s; exact hAdj s i
    rw [hEq] at hL
    by_cases hik : i = k
    · subst hik
      simp only [ite_true] at hL ⊢
      exact hL.unique hd
    · simp only [hik, ite_false] at hL ⊢
      exact hL.unique (hasDerivAt_const s₀ (0 : ℝ))
  have hKer : (M s₀).mulVec (V s₀) = 0 := cofactor_kernel_at_root M V d k s₀ hAdj hd0
  have hVanish : (∑ i : Fin n, V s₀ i * (M s₀).mulVec V' i) = 0 := by
    rw [dot_mulVec_symm hSymm (V s₀) V', hKer]
    simp
  rw [quadForm_eq_dot_mulVec]
  have hSum : (∑ i : Fin n, V s₀ i * (M'.mulVec (V s₀) i + (M s₀).mulVec V' i)) =
      V s₀ k * d' := by
    have hStep : (∑ i : Fin n, V s₀ i * (M'.mulVec (V s₀) i + (M s₀).mulVec V' i)) =
        ∑ i : Fin n, V s₀ i * (if i = k then d' else 0) :=
      Finset.sum_congr rfl fun i _ => by rw [hDiff i]
    rw [hStep]
    simp
  have hSplit :
      (∑ i : Fin n, V s₀ i * (M'.mulVec (V s₀) i + (M s₀).mulVec V' i)) =
      (∑ i : Fin n, V s₀ i * M'.mulVec (V s₀) i) +
      (∑ i : Fin n, V s₀ i * (M s₀).mulVec V' i) := by
    rw [← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun i _ => by ring
  linarith

/-- **Theorem 3 (Cleared-Denominator Scaling Identity)**:
For `H(s) = Δ(s)⁻¹ • M(s)` with `Δ(s₀) ≠ 0`, at any root `d(s₀) = 0`, the derivative
of the un-cleared quadratic action `s ↦ (1/2) ⟨c V(s₀), H(s) (c V(s₀))⟩` at `s₀`
is independent of `Δ'(s₀)` and equals `c² · d'(s₀) · V(s₀)_k / (2 · Δ(s₀))`. -/
theorem hasDerivAt_cleared_quadratic_action
    (M : ℝ → Matrix (Fin n) (Fin n) ℝ) (M' : Matrix (Fin n) (Fin n) ℝ)
    (V : ℝ → Fin n → ℝ) (V' : Fin n → ℝ)
    (d : ℝ → ℝ) (d' : ℝ) (Δ : ℝ → ℝ) (Δ' : ℝ) (k : Fin n) (s₀ c : ℝ)
    (hSymm : (M s₀).transpose = M s₀)
    (hM : ∀ i j, HasDerivAt (fun s => M s i j) (M' i j) s₀)
    (hV : ∀ j, HasDerivAt (fun s => V s j) (V' j) s₀)
    (hd : HasDerivAt d d' s₀)
    (hΔ : HasDerivAt Δ Δ' s₀)
    (hΔ0 : Δ s₀ ≠ 0)
    (hAdj : ∀ s i, (M s).mulVec (V s) i = if i = k then d s else 0)
    (hd0 : d s₀ = 0) :
    HasDerivAt
      (fun s => (1 / 2 : ℝ) * quadForm ((Δ s)⁻¹ • M s) (c • V s₀))
      (c ^ 2 * d' * V s₀ k / (2 * Δ s₀))
      s₀ := by
  have hQuad0 : quadForm (M s₀) (V s₀) = 0 := by
    rw [quadForm_eq_dot_mulVec, cofactor_kernel_at_root M V d k s₀ hAdj hd0]
    simp
  have hQuadDeriv : HasDerivAt (fun s => quadForm (M s) (V s₀)) (d' * V s₀ k) s₀ := by
    rw [← cofactor_quadratic_derivative_identity M M' V V' d d' k s₀ hSymm hM hV hd hAdj hd0]
    exact hasDerivAt_quadForm_fixed_vec M M' (V s₀) s₀ hM
  have hInv : HasDerivAt (fun s => (Δ s)⁻¹) (-Δ' / (Δ s₀) ^ 2) s₀ := hΔ.inv hΔ0
  have hProd := hInv.mul hQuadDeriv
  have hScaled := hProd.const_mul ((1 / 2 : ℝ) * c ^ 2)
  have hFunEq :
      (fun s => (1 / 2 : ℝ) * quadForm ((Δ s)⁻¹ • M s) (c • V s₀)) =
      fun s => ((1 / 2 : ℝ) * c ^ 2) * ((Δ s)⁻¹ * quadForm (M s) (V s₀)) := by
    funext s
    rw [quadForm_smul_mat, quadForm_smul_vec]
    ring
  rw [hFunEq]
  convert hScaled using 1
  rw [hQuad0]
  field_simp [hΔ0]
  ring

/-- **Theorem 4 (Simple-Root Critical-Line Link-Euler Obstruction)**:
At any simple root `s₀` (`d(s₀) = 0`, `d'(s₀) ≠ 0`) with `V(s₀)_k ≠ 0` and `Δ(s₀) ≠ 0`,
if `ker M(s₀)` is 1-dimensional (spanned by `V(s₀)`), then for EVERY nonzero critical
vector `v ∈ ker M(s₀)` (`v ≠ 0`), the quadratic action `s ↦ (1/2) ⟨v, H(s) v⟩` has a
strictly nonzero derivative at `s₀`. Thus no nonzero stationary point exists at `s₀`. -/
theorem simple_root_critical_line_obstruction
    (M : ℝ → Matrix (Fin n) (Fin n) ℝ) (M' : Matrix (Fin n) (Fin n) ℝ)
    (V : ℝ → Fin n → ℝ) (V' : Fin n → ℝ)
    (d : ℝ → ℝ) (d' : ℝ) (Δ : ℝ → ℝ) (Δ' : ℝ) (k : Fin n) (s₀ : ℝ)
    (hSymm : (M s₀).transpose = M s₀)
    (hM : ∀ i j, HasDerivAt (fun s => M s i j) (M' i j) s₀)
    (hV : ∀ j, HasDerivAt (fun s => V s j) (V' j) s₀)
    (hd : HasDerivAt d d' s₀)
    (hΔ : HasDerivAt Δ Δ' s₀)
    (hΔ0 : Δ s₀ ≠ 0)
    (hAdj : ∀ s i, (M s).mulVec (V s) i = if i = k then d s else 0)
    (hd0 : d s₀ = 0)
    (hd' : d' ≠ 0)
    (hVk : V s₀ k ≠ 0)
    (hKer1D : ∀ v : Fin n → ℝ, (M s₀).mulVec v = 0 → ∃ c : ℝ, v = c • V s₀) :
    ∀ v : Fin n → ℝ, (M s₀).mulVec v = 0 → v ≠ 0 →
      ¬ HasDerivAt (fun s => (1 / 2 : ℝ) * quadForm ((Δ s)⁻¹ • M s) v) 0 s₀ := by
  intro v hvKer hvNe hZero
  rcases hKer1D v hvKer with ⟨c, rfl⟩
  have hc : c ≠ 0 := by
    intro h
    apply hvNe
    simp [h]
  have hAct := hasDerivAt_cleared_quadratic_action M M' V V' d d' Δ Δ' k s₀ c
    hSymm hM hV hd hΔ hΔ0 hAdj hd0
  have hEq0 : c ^ 2 * d' * V s₀ k / (2 * Δ s₀) = 0 := hAct.unique hZero
  have hDenNe : 2 * Δ s₀ ≠ 0 := mul_ne_zero (by norm_num) hΔ0
  have hNum0 : c ^ 2 * d' * V s₀ k = 0 := (div_eq_zero_iff.mp hEq0).resolve_right hDenNe
  have hNumNe : c ^ 2 * d' * V s₀ k ≠ 0 :=
    mul_ne_zero (mul_ne_zero (pow_ne_zero 2 hc) hd') hVk
  exact hNumNe hNum0

end CofactorObstruction

section StationaryHomotopy

/-- **Theorem 5 (Fixed-Metric Stationary Homotopy Invariance, §9.33)**:
Let `S : E_Q × E_Y → ℝ` and fix `Q : E_Q`. If `Y : ℝ → E_Y` is a differentiable path
on `[0, 1]` along which `y ↦ S(Q, y)` is stationary (`HasFDerivAt (fun y => S (Q, y)) 0 (Y s)`
for all `s ∈ [0, 1]`), then the action value is invariant: `S(Q, Y(1)) = S(Q, Y(0))`. -/
theorem stationary_homotopy_action_invariance
    {E_Q E_Y : Type*} [NormedAddCommGroup E_Y] [NormedSpace ℝ E_Y]
    (S : E_Q × E_Y → ℝ) (Q : E_Q) (Y : ℝ → E_Y)
    (hY : ∀ s ∈ Set.Icc (0 : ℝ) 1, ∃ Y', HasDerivAt Y Y' s)
    (hStat : ∀ s ∈ Set.Icc (0 : ℝ) 1, HasFDerivAt (fun y => S (Q, y)) (0 : E_Y →L[ℝ] ℝ) (Y s)) :
    S (Q, Y 1) = S (Q, Y 0) := by
  have hDerivZero : ∀ s ∈ Set.Icc (0 : ℝ) 1, HasDerivAt (fun t => S (Q, Y t)) 0 s := by
    intro s hs
    rcases hY s hs with ⟨Y', hYs⟩
    have hComp := (hStat s hs).comp_hasDerivAt s hYs
    simpa using hComp
  have hCont : ContinuousOn (fun t => S (Q, Y t)) (Set.Icc 0 1) :=
    fun s hs => (hDerivZero s hs).continuousAt.continuousWithinAt
  have hMVT := exists_hasDerivAt_eq_slope (fun t => S (Q, Y t)) (fun _ => (0 : ℝ))
    zero_lt_one hCont (fun s hs => hDerivZero s (Set.Ioo_subset_Icc_self hs))
  rcases hMVT with ⟨c, _, hSlope⟩
  linarith

/-- Fold potential `S_fold(q, y) = y³ - 3 q y` showing that total connectedness of the
stationary manifold does NOT imply action equality over the same `q` without fixed-`q` homotopy. -/
def foldAction (q y : ℝ) : ℝ := y ^ 3 - 3 * q * y

/-- Exact `y`-derivative of `foldAction`: `∂_y S_fold(q, y) = 3 y² - 3 q`. -/
lemma hasDerivAt_foldAction_y (q y : ℝ) :
    HasDerivAt (fun y' => foldAction q y') (3 * y ^ 2 - 3 * q) y := by
  unfold foldAction
  have h1 : HasDerivAt (fun y' : ℝ => y' ^ 3) (3 * y ^ 2) y := by
    simpa using hasDerivAt_pow 3 y
  have h2 : HasDerivAt (fun y' : ℝ => 3 * q * y') (3 * q * 1) y :=
    (hasDerivAt_id y).const_mul (3 * q)
  simpa using h1.sub h2

/-- Exact `q`-derivative of `foldAction`: `∂_q S_fold(q, y) = -3 y`. -/
lemma hasDerivAt_foldAction_q (q y : ℝ) :
    HasDerivAt (fun q' => foldAction q' y) (-3 * y) q := by
  unfold foldAction
  have h1 : HasDerivAt (fun _ : ℝ => y ^ 3) 0 q := hasDerivAt_const q (y ^ 3)
  have h2 : HasDerivAt (fun q' : ℝ => 3 * q' * y) (3 * y) q := by
    have ha : HasDerivAt (fun q' : ℝ => 3 * q') (3 * 1) q := (hasDerivAt_id q).const_mul 3
    simpa [mul_assoc] using ha.mul_const y
  simpa using h1.sub h2

/-- **Theorem 6 (Sharpness Counterexample for §9.33)**:
For `foldAction(q, y) = y³ - 3 q y`, the smooth curve `γ(t) = (t², t)` connects
`(1, -1)` to `(1, 1)` inside the stationary locus `∂_y S = 0`, yet at `q = 1` the
two stationary branches have strictly different action values (`-2 ≠ 2`) and strictly
different `q`-derivatives (`-3 ≠ 3`). -/
theorem fold_counterexample_connected_not_constant :
    let γ : ℝ → ℝ × ℝ := fun t => (t ^ 2, t)
    (∀ t : ℝ, HasDerivAt (fun y' => foldAction (γ t).1 y') 0 (γ t).2) ∧
    γ (-1) = (1, -1) ∧
    γ 1 = (1, 1) ∧
    foldAction 1 1 ≠ foldAction 1 (-1) ∧
    (-3 * (1 : ℝ)) ≠ (-3 * (-1 : ℝ)) := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · intro t
    have h := hasDerivAt_foldAction_y (t ^ 2) t
    have h0 : 3 * t ^ 2 - 3 * t ^ 2 = 0 := by ring
    rwa [h0] at h
  · norm_num
  · norm_num
  · unfold foldAction; norm_num
  · norm_num

end StationaryHomotopy

end D0.Geometry.CriticalSolderHessianObstruction
