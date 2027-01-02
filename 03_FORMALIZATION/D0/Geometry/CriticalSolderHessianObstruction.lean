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

section FourChannelConeObstruction

/-- Euclidean 4-vector quadratic form `v₀² + v₁² + v₂² + v₃²`. -/
def euclidQuad (v : Fin 4 → ℝ) : ℝ :=
  v 0 ^ 2 + v 1 ^ 2 + v 2 ^ 2 + v 3 ^ 2

/-- Lorentzian `(+, -, -, -)` quadratic form `v₀² - v₁² - v₂² - v₃²`. -/
def minkowskiQuad (v : Fin 4 → ℝ) : ℝ :=
  v 0 ^ 2 - v 1 ^ 2 - v 2 ^ 2 - v 3 ^ 2

lemma euclidQuad_nonneg (v : Fin 4 → ℝ) : 0 ≤ euclidQuad v := by
  unfold euclidQuad
  positivity

lemma euclidQuad_eq_zero_iff (v : Fin 4 → ℝ) : euclidQuad v = 0 ↔ v = 0 := by
  constructor
  · intro h
    unfold euclidQuad at h
    have h0 : v 0 = 0 := by nlinarith [sq_nonneg (v 0), sq_nonneg (v 1), sq_nonneg (v 2), sq_nonneg (v 3)]
    have h1 : v 1 = 0 := by nlinarith [sq_nonneg (v 0), sq_nonneg (v 1), sq_nonneg (v 2), sq_nonneg (v 3)]
    have h2 : v 2 = 0 := by nlinarith [sq_nonneg (v 0), sq_nonneg (v 1), sq_nonneg (v 2), sq_nonneg (v 3)]
    have h3 : v 3 = 0 := by nlinarith [sq_nonneg (v 0), sq_nonneg (v 1), sq_nonneg (v 2), sq_nonneg (v 3)]
    funext k
    fin_cases k
    · exact h0
    · exact h1
    · exact h2
    · exact h3
  · rintro rfl
    unfold euclidQuad
    norm_num

lemma abs_minkowskiQuad_le_euclidQuad (v : Fin 4 → ℝ) :
    |minkowskiQuad v| ≤ euclidQuad v := by
  unfold minkowskiQuad euclidQuad
  rw [abs_le]
  constructor <;> nlinarith [sq_nonneg (v 0), sq_nonneg (v 1), sq_nonneg (v 2), sq_nonneg (v 3)]

lemma dom_channel_nonneg {c_η c_n : ℝ} (h : |c_η| ≤ c_n) (v : Fin 4 → ℝ) :
    0 ≤ c_η * minkowskiQuad v + c_n * euclidQuad v := by
  have h1 : |c_η * minkowskiQuad v| ≤ c_n * euclidQuad v := by
    rw [abs_mul]
    exact mul_le_mul h (abs_minkowskiQuad_le_euclidQuad v) (abs_nonneg _)
      (le_trans (abs_nonneg _) h)
  linarith [(abs_le.mp h1).1]

lemma dom_channel_eq_zero_imp_vec_zero {c_η c_n : ℝ} (h : |c_η| < c_n) {v : Fin 4 → ℝ}
    (h0 : c_η * minkowskiQuad v + c_n * euclidQuad v = 0) : v = 0 := by
  by_contra hv
  have hePos : 0 < euclidQuad v := by
    rcases lt_or_eq_of_le (euclidQuad_nonneg v) with hlt | heq
    · exact hlt
    · exact absurd ((euclidQuad_eq_zero_iff v).mp heq.symm) hv
  have h1 : |c_η * minkowskiQuad v| ≤ |c_η| * euclidQuad v := by
    rw [abs_mul]
    exact mul_le_mul_of_nonneg_left (abs_minkowskiQuad_le_euclidQuad v) (abs_nonneg _)
  have h2 : |c_η| * euclidQuad v < c_n * euclidQuad v :=
    mul_lt_mul_of_pos_right h hePos
  linarith [(abs_le.mp h1).1]

/-- The combined 4-channel quadratic translation-sector action `I_c` evaluated on
adjacent and opposite 4-vector residuals. -/
def fourChannelAction {m₁ m₂ : ℕ}
    (c_η_adj c_η_opp c_n_adj c_n_opp : ℝ)
    (R_adj : Fin m₁ → Fin 4 → ℝ) (R_opp : Fin m₂ → Fin 4 → ℝ) : ℝ :=
  (∑ e : Fin m₁, (c_η_adj * minkowskiQuad (R_adj e) + c_n_adj * euclidQuad (R_adj e))) +
  (∑ e : Fin m₂, (c_η_opp * minkowskiQuad (R_opp e) + c_n_opp * euclidQuad (R_opp e)))

/-- Positive observer-dominated cone in coupling space `ℝ⁴`. -/
def InPosObserverCone (c_η_adj c_η_opp c_n_adj c_n_opp : ℝ) : Prop :=
  |c_η_adj| ≤ c_n_adj ∧ |c_η_opp| ≤ c_n_opp ∧
    (|c_η_adj| < c_n_adj ∨ |c_η_opp| < c_n_opp)

/-- Full observer-dominated double-cone in coupling space `ℝ⁴` (positive cone or its negation). -/
def InObserverDoubleCone (c_η_adj c_η_opp c_n_adj c_n_opp : ℝ) : Prop :=
  InPosObserverCone c_η_adj c_η_opp c_n_adj c_n_opp ∨
  InPosObserverCone (-c_η_adj) (-c_η_opp) (-c_n_adj) (-c_n_opp)

lemma fourChannelAction_neg {m₁ m₂ : ℕ}
    (c_η_adj c_η_opp c_n_adj c_n_opp : ℝ)
    (R_adj : Fin m₁ → Fin 4 → ℝ) (R_opp : Fin m₂ → Fin 4 → ℝ) :
    fourChannelAction (-c_η_adj) (-c_η_opp) (-c_n_adj) (-c_n_opp) R_adj R_opp =
      -fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp R_adj R_opp := by
  unfold fourChannelAction
  simp only [neg_mul, ← neg_add, Finset.sum_neg_distrib]

/-- **Theorem 7 (Observer-Dominated Double-Cone Kernel Collapse, §9.45)**:
For any coupling vector `(c_η_adj, c_η_opp, c_n_adj, c_n_opp)` in the observer-dominated
double-cone, if the adjacent and opposite residual vanishing loci coincide (as proved in
§9.44 on all 70 roots of `q(s)` where `ker Q_{n,adj} = ker Q_{n,opp} = im G`), then
`I_c(R_adj, R_opp) = 0` forces EVERY residual vector to vanish identically. -/
theorem fourChannelAction_eq_zero_implies_residuals_zero {m₁ m₂ : ℕ}
    (c_η_adj c_η_opp c_n_adj c_n_opp : ℝ)
    (R_adj : Fin m₁ → Fin 4 → ℝ) (R_opp : Fin m₂ → Fin 4 → ℝ)
    (hCone : InObserverDoubleCone c_η_adj c_η_opp c_n_adj c_n_opp)
    (hKerEq : (∀ e, R_adj e = 0) ↔ (∀ e, R_opp e = 0))
    (hZero : fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp R_adj R_opp = 0) :
    (∀ e, R_adj e = 0) ∧ (∀ e, R_opp e = 0) := by
  have hPos : ∀ a₁ a₂ b₁ b₂ : ℝ,
      InPosObserverCone a₁ a₂ b₁ b₂ →
      fourChannelAction a₁ a₂ b₁ b₂ R_adj R_opp = 0 →
      (∀ e, R_adj e = 0) ∧ (∀ e, R_opp e = 0) := by
    intro a₁ a₂ b₁ b₂ ⟨hle₁, hle₂, hStrict⟩ hZ
    unfold fourChannelAction at hZ
    have hNonneg₁ : ∀ e ∈ (Finset.univ : Finset (Fin m₁)),
        0 ≤ a₁ * minkowskiQuad (R_adj e) + b₁ * euclidQuad (R_adj e) :=
      fun e _ => dom_channel_nonneg hle₁ (R_adj e)
    have hNonneg₂ : ∀ e ∈ (Finset.univ : Finset (Fin m₂)),
        0 ≤ a₂ * minkowskiQuad (R_opp e) + b₂ * euclidQuad (R_opp e) :=
      fun e _ => dom_channel_nonneg hle₂ (R_opp e)
    have hSum1Nonneg : 0 ≤ ∑ e : Fin m₁, (a₁ * minkowskiQuad (R_adj e) + b₁ * euclidQuad (R_adj e)) :=
      Finset.sum_nonneg hNonneg₁
    have hSum2Nonneg : 0 ≤ ∑ e : Fin m₂, (a₂ * minkowskiQuad (R_opp e) + b₂ * euclidQuad (R_opp e)) :=
      Finset.sum_nonneg hNonneg₂
    have hSum1Zero : (∑ e : Fin m₁, (a₁ * minkowskiQuad (R_adj e) + b₁ * euclidQuad (R_adj e))) = 0 :=
      by linarith
    have hSum2Zero : (∑ e : Fin m₂, (a₂ * minkowskiQuad (R_opp e) + b₂ * euclidQuad (R_opp e))) = 0 :=
      by linarith
    rcases hStrict with hlt₁ | hlt₂
    · have hAdj : ∀ e, R_adj e = 0 := fun e => by
        have he := (Finset.sum_eq_zero_iff_of_nonneg hNonneg₁).mp hSum1Zero e (Finset.mem_univ e)
        exact dom_channel_eq_zero_imp_vec_zero hlt₁ he
      exact ⟨hAdj, hKerEq.mp hAdj⟩
    · have hOpp : ∀ e, R_opp e = 0 := fun e => by
        have he := (Finset.sum_eq_zero_iff_of_nonneg hNonneg₂).mp hSum2Zero e (Finset.mem_univ e)
        exact dom_channel_eq_zero_imp_vec_zero hlt₂ he
      exact ⟨hKerEq.mpr hOpp, hOpp⟩
  rcases hCone with hP | hN
  · exact hPos c_η_adj c_η_opp c_n_adj c_n_opp hP hZero
  · apply hPos (-c_η_adj) (-c_η_opp) (-c_n_adj) (-c_n_opp) hN
    rw [fourChannelAction_neg, hZero, neg_zero]

/-- Radial stationarity of a degree-2 homogeneous function `f(t) = t² f(1)` at `t = 1`
forces `f(1) = 0`. -/
lemma quadratic_radial_stationary_eq_zero (f : ℝ → ℝ)
    (hHom : ∀ t : ℝ, f t = t ^ 2 * f 1)
    (hStat : HasDerivAt f 0 1) : f 1 = 0 := by
  have hEq : f = fun t : ℝ => t ^ 2 * f 1 := funext hHom
  rw [hEq] at hStat
  have hDeriv : HasDerivAt (fun t : ℝ => t ^ 2 * f 1) ((2 * (1 : ℝ) ^ (2 - 1)) * f 1) 1 :=
    (hasDerivAt_pow 2 (1 : ℝ)).mul_const (f 1)
  have h0 := hDeriv.unique hStat
  norm_num at h0
  exact h0

lemma hasDerivAt_sq_zero_of_zero {g : ℝ → ℝ} {g' s₀ : ℝ}
    (hg : HasDerivAt g g' s₀) (hg0 : g s₀ = 0) :
    HasDerivAt (fun s => g s ^ 2) 0 s₀ := by
  have h := hg.pow 2
  simpa [hg0] using h

lemma hasDerivAt_euclidQuad_zero_of_zero
    (v : ℝ → Fin 4 → ℝ) (v' : Fin 4 → ℝ) (s₀ : ℝ)
    (hv : ∀ k, HasDerivAt (fun s => v s k) (v' k) s₀)
    (hv0 : v s₀ = 0) :
    HasDerivAt (fun s => euclidQuad (v s)) 0 s₀ := by
  have h0 : ∀ k : Fin 4, v s₀ k = 0 := fun k => by simp [hv0]
  unfold euclidQuad
  have d0 := hasDerivAt_sq_zero_of_zero (hv 0) (h0 0)
  have d1 := hasDerivAt_sq_zero_of_zero (hv 1) (h0 1)
  have d2 := hasDerivAt_sq_zero_of_zero (hv 2) (h0 2)
  have d3 := hasDerivAt_sq_zero_of_zero (hv 3) (h0 3)
  simpa using ((d0.add d1).add d2).add d3

lemma hasDerivAt_minkowskiQuad_zero_of_zero
    (v : ℝ → Fin 4 → ℝ) (v' : Fin 4 → ℝ) (s₀ : ℝ)
    (hv : ∀ k, HasDerivAt (fun s => v s k) (v' k) s₀)
    (hv0 : v s₀ = 0) :
    HasDerivAt (fun s => minkowskiQuad (v s)) 0 s₀ := by
  have h0 : ∀ k : Fin 4, v s₀ k = 0 := fun k => by simp [hv0]
  unfold minkowskiQuad
  have d0 := hasDerivAt_sq_zero_of_zero (hv 0) (h0 0)
  have d1 := hasDerivAt_sq_zero_of_zero (hv 1) (h0 1)
  have d2 := hasDerivAt_sq_zero_of_zero (hv 2) (h0 2)
  have d3 := hasDerivAt_sq_zero_of_zero (hv 3) (h0 3)
  simpa using ((d0.sub d1).sub d2).sub d3

/-- If all residual vectors vanish at `s₀`, then `∂_s I_c(s₀, b) = 0` by the product rule. -/
lemma hasDerivAt_fourChannelAction_zero_of_vanishing {m₁ m₂ : ℕ}
    (c_η_adj c_η_opp c_n_adj c_n_opp : ℝ)
    (R_adj : ℝ → Fin m₁ → Fin 4 → ℝ) (R_adj' : Fin m₁ → Fin 4 → ℝ)
    (R_opp : ℝ → Fin m₂ → Fin 4 → ℝ) (R_opp' : Fin m₂ → Fin 4 → ℝ) (s₀ : ℝ)
    (hR_adj : ∀ e k, HasDerivAt (fun s => R_adj s e k) (R_adj' e k) s₀)
    (hR_opp : ∀ e k, HasDerivAt (fun s => R_opp s e k) (R_opp' e k) s₀)
    (hAdj0 : ∀ e, R_adj s₀ e = 0)
    (hOpp0 : ∀ e, R_opp s₀ e = 0) :
    HasDerivAt
      (fun s => fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp (R_adj s) (R_opp s))
      0 s₀ := by
  unfold fourChannelAction
  have hSum1 : HasDerivAt
      (fun s => ∑ e : Fin m₁, (c_η_adj * minkowskiQuad (R_adj s e) + c_n_adj * euclidQuad (R_adj s e)))
      0 s₀ := by
    have h := HasDerivAt.fun_sum (u := (Finset.univ : Finset (Fin m₁)))
      (A := fun e s => c_η_adj * minkowskiQuad (R_adj s e) + c_n_adj * euclidQuad (R_adj s e))
      (A' := fun _ => (0 : ℝ)) (x := s₀) fun e _ => by
        have hm := (hasDerivAt_minkowskiQuad_zero_of_zero (fun s => R_adj s e) (R_adj' e) s₀
          (hR_adj e) (hAdj0 e)).const_mul c_η_adj
        have he := (hasDerivAt_euclidQuad_zero_of_zero (fun s => R_adj s e) (R_adj' e) s₀
          (hR_adj e) (hAdj0 e)).const_mul c_n_adj
        simpa using hm.add he
    simpa using h
  have hSum2 : HasDerivAt
      (fun s => ∑ e : Fin m₂, (c_η_opp * minkowskiQuad (R_opp s e) + c_n_opp * euclidQuad (R_opp s e)))
      0 s₀ := by
    have h := HasDerivAt.fun_sum (u := (Finset.univ : Finset (Fin m₂)))
      (A := fun e s => c_η_opp * minkowskiQuad (R_opp s e) + c_n_opp * euclidQuad (R_opp s e))
      (A' := fun _ => (0 : ℝ)) (x := s₀) fun e _ => by
        have hm := (hasDerivAt_minkowskiQuad_zero_of_zero (fun s => R_opp s e) (R_opp' e) s₀
          (hR_opp e) (hOpp0 e)).const_mul c_η_opp
        have he := (hasDerivAt_euclidQuad_zero_of_zero (fun s => R_opp s e) (R_opp' e) s₀
          (hR_opp e) (hOpp0 e)).const_mul c_n_opp
        simpa using hm.add he
    simpa using h
  simpa using hSum1.add hSum2

/-- **Theorem 8 (Full Arbitrary-`b` Four-Channel Obstruction on the Observer-Dominated Double-Cone, §9.45)**:
Removes the coordinate-ray restriction of §9.44 completely on the entire observer-dominated
double-cone in coupling space `ℝ⁴`: for EVERY coupling vector in `InObserverDoubleCone`,
EVERY nonzero critical coframe `v ∈ ker M(s₀)` at a simple root `s₀` of the base solder Hessian,
and EVERY translation vector `b` (no ray assumption) satisfying radial stationarity in `b`,
the combined action `s ↦ (1/2) ⟨v, Δ(s)⁻¹ M(s) v⟩ + I_c(s, b)` cannot be stationary in `s` at `s₀`. -/
theorem four_channel_cone_full_obstruction_at_simple_root
    {n m₁ m₂ : ℕ} {B : Type*} [SMul ℝ B]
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
    (hKer1D : ∀ v : Fin n → ℝ, (M s₀).mulVec v = 0 → ∃ c : ℝ, v = c • V s₀)
    (c_η_adj c_η_opp c_n_adj c_n_opp : ℝ)
    (hCone : InObserverDoubleCone c_η_adj c_η_opp c_n_adj c_n_opp)
    (R_adj : ℝ → B → Fin m₁ → Fin 4 → ℝ) (R_opp : ℝ → B → Fin m₂ → Fin 4 → ℝ)
    (b : B)
    (hHom : ∀ t : ℝ,
      fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp (R_adj s₀ (t • b)) (R_opp s₀ (t • b)) =
      t ^ 2 * fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp (R_adj s₀ ((1 : ℝ) • b)) (R_opp s₀ ((1 : ℝ) • b)))
    (hOne : (1 : ℝ) • b = b)
    (hRadStat : HasDerivAt
      (fun t : ℝ => fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp (R_adj s₀ (t • b)) (R_opp s₀ (t • b)))
      0 1)
    (hKerEq : (∀ e, R_adj s₀ b e = 0) ↔ (∀ e, R_opp s₀ b e = 0))
    (R_adj' : Fin m₁ → Fin 4 → ℝ) (R_opp' : Fin m₂ → Fin 4 → ℝ)
    (hR_adj : ∀ e k, HasDerivAt (fun s => R_adj s b e k) (R_adj' e k) s₀)
    (hR_opp : ∀ e k, HasDerivAt (fun s => R_opp s b e k) (R_opp' e k) s₀) :
    ∀ v : Fin n → ℝ, (M s₀).mulVec v = 0 → v ≠ 0 →
      ¬ HasDerivAt
          (fun s => (1 / 2 : ℝ) * quadForm ((Δ s)⁻¹ • M s) v +
            fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp (R_adj s b) (R_opp s b))
          0 s₀ := by
  intro v hvKer hvNe hTotZero
  have hIcZero1 :
      fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp (R_adj s₀ ((1 : ℝ) • b)) (R_opp s₀ ((1 : ℝ) • b)) = 0 :=
    quadratic_radial_stationary_eq_zero
      (fun t => fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp (R_adj s₀ (t • b)) (R_opp s₀ (t • b)))
      hHom hRadStat
  rw [hOne] at hIcZero1
  have ⟨hAdj0, hOpp0⟩ := fourChannelAction_eq_zero_implies_residuals_zero
    c_η_adj c_η_opp c_n_adj c_n_opp (R_adj s₀ b) (R_opp s₀ b) hCone hKerEq hIcZero1
  have hIcDeriv0 : HasDerivAt
      (fun s => fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp (R_adj s b) (R_opp s b))
      0 s₀ :=
    hasDerivAt_fourChannelAction_zero_of_vanishing
      c_η_adj c_η_opp c_n_adj c_n_opp
      (fun s => R_adj s b) R_adj' (fun s => R_opp s b) R_opp' s₀
      hR_adj hR_opp hAdj0 hOpp0
  have hBaseZero : HasDerivAt (fun s => (1 / 2 : ℝ) * quadForm ((Δ s)⁻¹ • M s) v) 0 s₀ := by
    have hSub := hTotZero.sub hIcDeriv0
    have hFun : (fun s => (1 / 2 : ℝ) * quadForm ((Δ s)⁻¹ • M s) v) =
        (fun s => (1 / 2 : ℝ) * quadForm ((Δ s)⁻¹ • M s) v +
          fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp (R_adj s b) (R_opp s b)) -
        (fun s => fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp (R_adj s b) (R_opp s b)) := by
      funext s; simp [Pi.sub_apply]
    rw [hFun]
    simpa using hSub
  exact simple_root_critical_line_obstruction M M' V V' d d' Δ Δ' k s₀
    hSymm hM hV hd hΔ hΔ0 hAdj hd0 hd' hVk hKer1D v hvKer hvNe hBaseZero

/-- Directional derivative of a symmetric quadratic form `b ↦ quadForm Q b` along `u` at `b`
equals `2 * ∑ i, u i * (Q *ᵥ b) i`. -/
lemma hasDerivAt_quadForm_directional {N : ℕ}
    (Q : Matrix (Fin N) (Fin N) ℝ) (hQSymm : Q.transpose = Q) (b u : Fin N → ℝ) :
    HasDerivAt (fun t : ℝ => quadForm Q (b + t • u))
      (2 * ∑ i : Fin N, u i * Q.mulVec b i) 0 := by
  have hExpand : (fun t : ℝ => quadForm Q (b + t • u)) =
      fun t => quadForm Q b + t * (2 * ∑ i : Fin N, u i * Q.mulVec b i) + t ^ 2 * quadForm Q u := by
    funext t
    have h1 : quadForm Q (b + t • u) =
        ∑ i : Fin N, (b i + t * u i) * (Q.mulVec b i + t * Q.mulVec u i) := by
      rw [quadForm_eq_dot_mulVec]
      refine Finset.sum_congr rfl fun i _ => ?_
      have hmv : Q.mulVec (b + t • u) i = Q.mulVec b i + t * Q.mulVec u i := by
        simp [Matrix.mulVec, dotProduct, Pi.add_apply, Pi.smul_apply, smul_eq_mul,
          mul_add, Finset.sum_add_distrib, Finset.mul_sum, mul_left_comm]
      simp [Pi.add_apply, Pi.smul_apply, smul_eq_mul, hmv]
    have hSymmBU : (∑ i : Fin N, b i * Q.mulVec u i) = ∑ i : Fin N, u i * Q.mulVec b i := by
      rw [dot_mulVec_symm hQSymm b u]
      refine Finset.sum_congr rfl fun i _ => by ring
    rw [h1]
    have hSplit :
        (∑ i : Fin N, (b i + t * u i) * (Q.mulVec b i + t * Q.mulVec u i)) =
        (∑ i : Fin N, b i * Q.mulVec b i) +
        t * ((∑ i : Fin N, b i * Q.mulVec u i) + (∑ i : Fin N, u i * Q.mulVec b i)) +
        t ^ 2 * (∑ i : Fin N, u i * Q.mulVec u i) := by
      simp only [Finset.mul_sum, ← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun i _ => by ring
    rw [hSplit, hSymmBU, ← quadForm_eq_dot_mulVec Q b, ← quadForm_eq_dot_mulVec Q u]
    ring
  rw [hExpand]
  have d0 : HasDerivAt (fun _ : ℝ => quadForm Q b) 0 0 := hasDerivAt_const 0 _
  have d1 : HasDerivAt (fun t : ℝ => t * (2 * ∑ i : Fin N, u i * Q.mulVec b i))
      (1 * (2 * ∑ i : Fin N, u i * Q.mulVec b i)) 0 :=
    (hasDerivAt_id (0 : ℝ)).mul_const _
  have d2 : HasDerivAt (fun t : ℝ => t ^ 2 * quadForm Q u)
      ((2 * (0 : ℝ) ^ (2 - 1)) * quadForm Q u) 0 :=
    (hasDerivAt_pow 2 (0 : ℝ)).mul_const _
  simpa using (d0.add d1).add d2

/-- Full directional translation stationarity of a symmetric quadratic form `Q` at `b`
forces `Q *ᵥ b = 0`. -/
lemma symmetric_quadForm_stationary_imp_mulVec_zero {N : ℕ}
    (Q : Matrix (Fin N) (Fin N) ℝ) (hQSymm : Q.transpose = Q) (b : Fin N → ℝ)
    (hStat : ∀ u : Fin N → ℝ, HasDerivAt (fun t : ℝ => quadForm Q (b + t • u)) 0 0) :
    Q.mulVec b = 0 := by
  funext k
  let e : Fin N → ℝ := fun i => if i = k then 1 else 0
  have hd := hasDerivAt_quadForm_directional Q hQSymm b e
  have h0 := hd.unique (hStat e)
  have hsum : (∑ i : Fin N, e i * Q.mulVec b i) = Q.mulVec b k := by
    simp [e]
  rw [hsum] at h0
  simp only [Pi.zero_apply]
  linarith

/-- **Theorem 9 (Full-Signature Nondegenerate-Hessian Obstruction for Arbitrary `b` and `c`, §9.46)**:
Removes BOTH the coordinate-ray restriction (§9.44) AND the observer-dominated double-cone
restriction (§9.45) on the entire Zariski-open dense subset of coupling space `ℝ⁴` where the
combined translation Hessian `Q_c(s₀)` has kernel contained in the residual vanishing locus
(equivalently, `ker Q_c(s₀) = im G(s₀)` when the gauge-fixed `12 × 12` block `Q_c^{(12)}(s₀)`
is invertible). Works for arbitrary signature (including pure Lorentzian `η` and indefinite
observer-difference couplings). -/
theorem four_channel_full_signature_obstruction_at_simple_root
    {n m₁ m₂ N : ℕ}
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
    (hKer1D : ∀ v : Fin n → ℝ, (M s₀).mulVec v = 0 → ∃ c : ℝ, v = c • V s₀)
    (c_η_adj c_η_opp c_n_adj c_n_opp : ℝ)
    (R_adj : ℝ → (Fin N → ℝ) → Fin m₁ → Fin 4 → ℝ)
    (R_opp : ℝ → (Fin N → ℝ) → Fin m₂ → Fin 4 → ℝ)
    (Q_c : Matrix (Fin N) (Fin N) ℝ)
    (hQSymm : Q_c.transpose = Q_c)
    (hQRep : ∀ w : Fin N → ℝ,
      fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp (R_adj s₀ w) (R_opp s₀ w) =
      quadForm Q_c w)
    (hKerSub : ∀ w : Fin N → ℝ, Q_c.mulVec w = 0 →
      (∀ e, R_adj s₀ w e = 0) ∧ (∀ e, R_opp s₀ w e = 0))
    (b : Fin N → ℝ)
    (hTransStat : ∀ u : Fin N → ℝ,
      HasDerivAt (fun t : ℝ =>
        fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp
          (R_adj s₀ (b + t • u)) (R_opp s₀ (b + t • u))) 0 0)
    (R_adj' : Fin m₁ → Fin 4 → ℝ) (R_opp' : Fin m₂ → Fin 4 → ℝ)
    (hR_adj : ∀ e k, HasDerivAt (fun s => R_adj s b e k) (R_adj' e k) s₀)
    (hR_opp : ∀ e k, HasDerivAt (fun s => R_opp s b e k) (R_opp' e k) s₀) :
    ∀ v : Fin n → ℝ, (M s₀).mulVec v = 0 → v ≠ 0 →
      ¬ HasDerivAt
          (fun s => (1 / 2 : ℝ) * quadForm ((Δ s)⁻¹ • M s) v +
            fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp (R_adj s b) (R_opp s b))
          0 s₀ := by
  intro v hvKer hvNe hTotZero
  have hQStat : ∀ u : Fin N → ℝ, HasDerivAt (fun t : ℝ => quadForm Q_c (b + t • u)) 0 0 := by
    intro u
    have hEq : (fun t : ℝ => quadForm Q_c (b + t • u)) =
        fun t => fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp
          (R_adj s₀ (b + t • u)) (R_opp s₀ (b + t • u)) := by
      funext t; exact (hQRep (b + t • u)).symm
    rw [hEq]
    exact hTransStat u
  have hQbZero : Q_c.mulVec b = 0 :=
    symmetric_quadForm_stationary_imp_mulVec_zero Q_c hQSymm b hQStat
  have ⟨hAdj0, hOpp0⟩ := hKerSub b hQbZero
  have hIcDeriv0 : HasDerivAt
      (fun s => fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp (R_adj s b) (R_opp s b))
      0 s₀ :=
    hasDerivAt_fourChannelAction_zero_of_vanishing
      c_η_adj c_η_opp c_n_adj c_n_opp
      (fun s => R_adj s b) R_adj' (fun s => R_opp s b) R_opp' s₀
      hR_adj hR_opp hAdj0 hOpp0
  have hBaseZero : HasDerivAt (fun s => (1 / 2 : ℝ) * quadForm ((Δ s)⁻¹ • M s) v) 0 s₀ := by
    have hSub := hTotZero.sub hIcDeriv0
    have hFun : (fun s => (1 / 2 : ℝ) * quadForm ((Δ s)⁻¹ • M s) v) =
        (fun s => (1 / 2 : ℝ) * quadForm ((Δ s)⁻¹ • M s) v +
          fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp (R_adj s b) (R_opp s b)) -
        (fun s => fourChannelAction c_η_adj c_η_opp c_n_adj c_n_opp (R_adj s b) (R_opp s b)) := by
      funext s; simp [Pi.sub_apply]
    rw [hFun]
    simpa using hSub
  exact simple_root_critical_line_obstruction M M' V V' d d' Δ Δ' k s₀
    hSymm hM hV hd hΔ hΔ0 hAdj hd0 hd' hVk hKer1D v hvKer hvNe hBaseZero

/-- **Theorem 10 (Two-Direction Discriminant Collinearity Obstruction, §9.47)**:
Closes the discriminant hypersurface `det Q_c^{(12)}(s₀) = 0` wherever `ker Q_c` is
1-dimensional (spanned by `b₀`, e.g., at every simple root of `det(Q_A + λ Q_B)`):
for ANY two differentiable link-variation curves `t ↦ (H_α(t), Q_α(t))` and
`t ↦ (H_β(t), Q_β(t))` passing through `(H(s₀), Q_c)` at `t = 0`, if the 2-direction
link-Euler collinearity determinant
`W_{α,β} = ⟨V₀, H'_α V₀⟩ ⟨b₀, Q'_β b₀⟩ - ⟨V₀, H'_β V₀⟩ ⟨b₀, Q'_α b₀⟩ ≠ 0`,
then for EVERY nonzero critical coframe `v = c_⋆ • V₀` (`c_⋆ ≠ 0`) and EVERY translation
vector `b` satisfying full translation stationarity at `Q_c`, the combined action
`S_tot = (1/2) ⟨v, H v⟩ + ⟨b, Q_c b⟩` cannot be simultaneously stationary along both
link-variation directions `α` and `β`. -/
theorem two_direction_discriminant_collinearity_obstruction
    {n N : ℕ}
    (H_α H_β : ℝ → Matrix (Fin n) (Fin n) ℝ)
    (H'_α H'_β : Matrix (Fin n) (Fin n) ℝ)
    (Q_α Q_β : ℝ → Matrix (Fin N) (Fin N) ℝ)
    (Q'_α Q'_β : Matrix (Fin N) (Fin N) ℝ)
    (Q_c : Matrix (Fin N) (Fin N) ℝ)
    (hQSymm : Q_c.transpose = Q_c)
    (hHα : ∀ i j, HasDerivAt (fun t => H_α t i j) (H'_α i j) 0)
    (hHβ : ∀ i j, HasDerivAt (fun t => H_β t i j) (H'_β i j) 0)
    (hQα : ∀ i j, HasDerivAt (fun t => Q_α t i j) (Q'_α i j) 0)
    (hQβ : ∀ i j, HasDerivAt (fun t => Q_β t i j) (Q'_β i j) 0)
    (V₀ : Fin n → ℝ) (b₀ : Fin N → ℝ)
    (hKerQ1D : ∀ w : Fin N → ℝ, Q_c.mulVec w = 0 → ∃ τ : ℝ, w = τ • b₀)
    (hW : quadForm H'_α V₀ * quadForm Q'_β b₀ - quadForm H'_β V₀ * quadForm Q'_α b₀ ≠ 0)
    (cStar : ℝ) (hc : cStar ≠ 0) (b : Fin N → ℝ)
    (hTransStat : ∀ u : Fin N → ℝ, HasDerivAt (fun t : ℝ => quadForm Q_c (b + t • u)) 0 0) :
    ¬ (HasDerivAt (fun t => (1 / 2 : ℝ) * quadForm (H_α t) (cStar • V₀) + quadForm (Q_α t) b) 0 0 ∧
       HasDerivAt (fun t => (1 / 2 : ℝ) * quadForm (H_β t) (cStar • V₀) + quadForm (Q_β t) b) 0 0) := by
  rintro ⟨hStatα, hStatβ⟩
  have hQbZero : Q_c.mulVec b = 0 :=
    symmetric_quadForm_stationary_imp_mulVec_zero Q_c hQSymm b hTransStat
  rcases hKerQ1D b hQbZero with ⟨τ, rfl⟩
  have hDα : HasDerivAt
      (fun t => (1 / 2 : ℝ) * quadForm (H_α t) (cStar • V₀) + quadForm (Q_α t) (τ • b₀))
      ((1 / 2 : ℝ) * quadForm H'_α (cStar • V₀) + quadForm Q'_α (τ • b₀)) 0 :=
    ((hasDerivAt_quadForm_fixed_vec H_α H'_α (cStar • V₀) 0 hHα).const_mul (1 / 2 : ℝ)).add
      (hasDerivAt_quadForm_fixed_vec Q_α Q'_α (τ • b₀) 0 hQα)
  have hDβ : HasDerivAt
      (fun t => (1 / 2 : ℝ) * quadForm (H_β t) (cStar • V₀) + quadForm (Q_β t) (τ • b₀))
      ((1 / 2 : ℝ) * quadForm H'_β (cStar • V₀) + quadForm Q'_β (τ • b₀)) 0 :=
    ((hasDerivAt_quadForm_fixed_vec H_β H'_β (cStar • V₀) 0 hHβ).const_mul (1 / 2 : ℝ)).add
      (hasDerivAt_quadForm_fixed_vec Q_β Q'_β (τ • b₀) 0 hQβ)
  have hEqα : (1 / 2 : ℝ) * cStar ^ 2 * quadForm H'_α V₀ + τ ^ 2 * quadForm Q'_α b₀ = 0 := by
    have h := hDα.unique hStatα
    rw [quadForm_smul_vec, quadForm_smul_vec] at h
    linarith
  have hEqβ : (1 / 2 : ℝ) * cStar ^ 2 * quadForm H'_β V₀ + τ ^ 2 * quadForm Q'_β b₀ = 0 := by
    have h := hDβ.unique hStatβ
    rw [quadForm_smul_vec, quadForm_smul_vec] at h
    linarith
  have hElim :
      (1 / 2 : ℝ) * cStar ^ 2 *
        (quadForm H'_α V₀ * quadForm Q'_β b₀ - quadForm H'_β V₀ * quadForm Q'_α b₀) = 0 := by
    calc
      (1 / 2 : ℝ) * cStar ^ 2 *
          (quadForm H'_α V₀ * quadForm Q'_β b₀ - quadForm H'_β V₀ * quadForm Q'_α b₀)
        = ((1 / 2 : ℝ) * cStar ^ 2 * quadForm H'_α V₀ + τ ^ 2 * quadForm Q'_α b₀) *
            quadForm Q'_β b₀ -
          ((1 / 2 : ℝ) * cStar ^ 2 * quadForm H'_β V₀ + τ ^ 2 * quadForm Q'_β b₀) *
            quadForm Q'_α b₀ := by ring
      _ = 0 * quadForm Q'_β b₀ - 0 * quadForm Q'_α b₀ := by rw [hEqα, hEqβ]
      _ = 0 := by ring
  have hNonzero :
      (1 / 2 : ℝ) * cStar ^ 2 *
        (quadForm H'_α V₀ * quadForm Q'_β b₀ - quadForm H'_β V₀ * quadForm Q'_α b₀) ≠ 0 :=
    mul_ne_zero (mul_ne_zero (by norm_num) (pow_ne_zero 2 hc)) hW
  exact hNonzero hElim

/-- **Theorem 11 (Semidefinite Sum-of-Squares Obstruction, Arbitrary Corank, §9.47)**:
Closes even high-corank semidefinite rays such as `Q_{η,opp} + Q_{n,opp} = 2 ∑ R_0²` (corank 7)
and `Q_{η,opp} - Q_{n,opp} = -2 ∑ (R_1² + R_2² + R_3²)` (corank 1): for any signed sum of
squares `I(s, b) = σ * ∑ e, (R_e(s, b))²` (`σ ≠ 0`) that is homogeneous of degree 2 in `b`,
radial stationarity in `b` at `s₀` forces `I(s₀, b) = 0`, hence every `R_e(s₀, b) = 0`, hence
`∂_s I(s₀, b) = 0` by the product rule — so no nonzero critical coframe `v ∈ ker M(s₀)` can
be stationary in `s` at `s₀`, with NO rank or nondegeneracy assumption on the Hessian. -/
theorem semidefinite_sum_of_squares_obstruction_at_simple_root
    {n m : ℕ} {B : Type*} [SMul ℝ B]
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
    (hKer1D : ∀ v : Fin n → ℝ, (M s₀).mulVec v = 0 → ∃ c : ℝ, v = c • V s₀)
    (σ : ℝ) (hσ : σ ≠ 0)
    (R : ℝ → B → Fin m → ℝ) (b : B)
    (hHom : ∀ t : ℝ,
      σ * (∑ e : Fin m, (R s₀ (t • b) e) ^ 2) =
      t ^ 2 * (σ * (∑ e : Fin m, (R s₀ ((1 : ℝ) • b) e) ^ 2)))
    (hOne : (1 : ℝ) • b = b)
    (hRadStat : HasDerivAt (fun t : ℝ => σ * (∑ e : Fin m, (R s₀ (t • b) e) ^ 2)) 0 1)
    (R' : Fin m → ℝ)
    (hR : ∀ e, HasDerivAt (fun s => R s b e) (R' e) s₀) :
    ∀ v : Fin n → ℝ, (M s₀).mulVec v = 0 → v ≠ 0 →
      ¬ HasDerivAt
          (fun s => (1 / 2 : ℝ) * quadForm ((Δ s)⁻¹ • M s) v +
            σ * (∑ e : Fin m, (R s b e) ^ 2))
          0 s₀ := by
  intro v hvKer hvNe hTotZero
  have hZero1 : σ * (∑ e : Fin m, (R s₀ ((1 : ℝ) • b) e) ^ 2) = 0 :=
    quadratic_radial_stationary_eq_zero
      (fun t => σ * (∑ e : Fin m, (R s₀ (t • b) e) ^ 2)) hHom hRadStat
  rw [hOne] at hZero1
  have hSumZero : (∑ e : Fin m, (R s₀ b e) ^ 2) = 0 :=
    (mul_eq_zero.mp hZero1).resolve_left hσ
  have hReZero : ∀ e : Fin m, R s₀ b e = 0 := fun e => by
    have hsq : (R s₀ b e) ^ 2 = 0 :=
      (Finset.sum_eq_zero_iff_of_nonneg (fun j _ => sq_nonneg (R s₀ b j))).mp
        hSumZero e (Finset.mem_univ e)
    exact sq_eq_zero_iff.mp hsq
  have hIDeriv0 : HasDerivAt (fun s => σ * (∑ e : Fin m, (R s b e) ^ 2)) 0 s₀ := by
    have hSumD : HasDerivAt (fun s => ∑ e : Fin m, (R s b e) ^ 2) 0 s₀ := by
      have h := HasDerivAt.fun_sum (u := (Finset.univ : Finset (Fin m)))
        (A := fun e s => (R s b e) ^ 2) (A' := fun _ => (0 : ℝ)) (x := s₀)
        fun e _ => hasDerivAt_sq_zero_of_zero (hR e) (hReZero e)
      simpa using h
    simpa using hSumD.const_mul σ
  have hBaseZero : HasDerivAt (fun s => (1 / 2 : ℝ) * quadForm ((Δ s)⁻¹ • M s) v) 0 s₀ := by
    have hSub := hTotZero.sub hIDeriv0
    have hFun : (fun s => (1 / 2 : ℝ) * quadForm ((Δ s)⁻¹ • M s) v) =
        (fun s => (1 / 2 : ℝ) * quadForm ((Δ s)⁻¹ • M s) v +
          σ * (∑ e : Fin m, (R s b e) ^ 2)) -
        (fun s => σ * (∑ e : Fin m, (R s b e) ^ 2)) := by
      funext s; simp [Pi.sub_apply]
    rw [hFun]
    simpa using hSub
  exact simple_root_critical_line_obstruction M M' V V' d d' Δ Δ' k s₀
    hSymm hM hV hd hΔ hΔ0 hAdj hd0 hd' hVk hKer1D v hvKer hvNe hBaseZero

end FourChannelConeObstruction

end D0.Geometry.CriticalSolderHessianObstruction
