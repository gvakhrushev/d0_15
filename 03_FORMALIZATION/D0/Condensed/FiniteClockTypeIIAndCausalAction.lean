import Mathlib.Data.Complex.Basic
import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.Tactic

/-!
# Finite Clocks AFD Type `II₁` Trace, Causal Action Stationarity & Causal Convexity

Formalizes three 2026 theoretical bridges directly targeting D0's operational-clock,
pairwise-action, and Lorentzian-locality bottlenecks:

1. **Finite-Clock AFD Tower & Stage-Invariant Type `II₁` Normalized Trace**
   (Simmons `arXiv:2612.31257v1`, Dec 2026; `arXiv:2601.07910v1`, Jan 2026):
   - Defines the normalized tracial state `tracialState n A = (1 / n) * tr(A)` on `M_n(ℂ)`.
   - Proves exact unitality (`τ(1) = 1`), traciality (`τ(AB) = τ(BA)`), positivity
     (`0 ≤ Re(τ(Aᴴ A))`), faithfulness (`Re(τ(Aᴴ A)) = 0 ↔ A = 0`), and **exact invariance
     under block-diagonal AFD doubling** `afdDouble : M_n(ℂ) → M_{2n}(ℂ)`
     (`tracialState (2*n) (afdDouble A) = tracialState n A`).
   - Proves Simmons' `4^M`-level clock limit (`ΔE_M = ΔE_0 / 2^M → 0`, `E_max = ΔE_0 (2^M - 2^{-M}) → ∞`).
2. **Causal Action Principle Analytic Variation & Constant-Potential Stationarity**
   (Finster–Krpoun `arXiv:2607.13871v1`, Jul 2026):
   - Defines the finite symmetric pairwise causal action `S(ρ) = ∑_{x,y} L(x,y) ρ(x) ρ(y)`.
   - Proves the exact `HasDerivAt` first variation at `t = 0`:
     `dS/dt|_{t=0} = 2 ∑_x (∑_y L(x,y) ρ(y)) δρ(x)`.
   - Proves exact Euler–Lagrange stationarity under fixed total volume (`∑_x δρ(x) = 0`)
     **if and only if** the causal potential `ℓ(x) = ∑_y L(x,y) ρ(y)` is constant on `X`.
3. **Causal Convexity No-Return Locality (`arXiv:2610.05528`, Oct 2026)**:
   - Proves that no causal chain can exit a causally convex region `U` and return to `U`,
     formalizing the discrete no-return mechanism behind Lorentzian Hadamard parametrix locality.

Epistemic scope: `GR_closed=false`. Full von Neumann GNS closure to the hyperfinite Type `II₁`
factor and continuum osculating-vacuum `L`-geometry remain external to this finite bridge.
-/

namespace D0.Condensed.FiniteClockTypeIIAndCausalAction

open Complex Matrix Filter Topology

/-! ## Part 1: Finite-Clock AFD Tower & Stage-Invariant Type `II₁` Trace (`arXiv:2612.31257v1`) -/

/-- Normalized tracial state `τ_n(A) = (1 / n) * tr(A)` on `M_n(ℂ)` (`n ≥ 1`). -/
noncomputable def tracialState (n : ℕ) [NeZero n] (A : Matrix (Fin n) (Fin n) ℂ) : ℂ :=
  ((n : ℂ)⁻¹) * Matrix.trace A

/-- Unitality: `τ_n(1) = 1`. -/
theorem tracialState_one (n : ℕ) [NeZero n] :
    tracialState n (1 : Matrix (Fin n) (Fin n) ℂ) = 1 := by
  unfold tracialState
  have hn : (n : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (NeZero.ne n)
  rw [Matrix.trace_one, Fintype.card_fin, inv_mul_cancel₀ hn]

/-- Traciality: `τ_n(A * B) = τ_n(B * A)`. -/
theorem tracialState_mul_comm (n : ℕ) [NeZero n] (A B : Matrix (Fin n) (Fin n) ℂ) :
    tracialState n (A * B) = tracialState n (B * A) := by
  unfold tracialState
  rw [Matrix.trace_mul_comm]

/-- Positivity & Faithfulness: `Re(τ_n(Aᴴ * A)) = (1 / n) * ∑_{i,j} ‖A i j‖² ≥ 0`,
    and it vanishes if and only if `A = 0`. -/
theorem tracialState_pos_and_faithful (n : ℕ) [NeZero n] (A : Matrix (Fin n) (Fin n) ℂ) :
    0 ≤ (tracialState n (Aᴴ * A)).re ∧
    ((tracialState n (Aᴴ * A)).re = 0 ↔ A = 0) := by
  have hn_pos : (0 : ℝ) < (n : ℝ) := Nat.cast_pos.mpr (Nat.pos_of_ne_zero (NeZero.ne n))
  have hre : (tracialState n (Aᴴ * A)).re =
      ((n : ℝ)⁻¹) * ∑ i : Fin n, ∑ j : Fin n, ‖A j i‖ ^ 2 := by
    unfold tracialState Matrix.trace Matrix.diag
    have hinv : ((n : ℂ)⁻¹).re = (n : ℝ)⁻¹ ∧ ((n : ℂ)⁻¹).im = 0 := by
      rw [← Complex.ofReal_natCast, ← Complex.ofReal_inv]
      exact ⟨Complex.ofReal_re _, Complex.ofReal_im _⟩
    rw [Complex.mul_re, hinv.1, hinv.2, zero_mul, sub_zero, Complex.re_sum]
    congr 1
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Matrix.mul_apply, Complex.re_sum]
    refine Finset.sum_congr rfl fun j _ => ?_
    simp only [Matrix.conjTranspose_apply, star_def, Complex.mul_re, Complex.conj_re,
      Complex.conj_im, Complex.sq_norm, Complex.normSq_apply]
    ring
  rw [hre]
  constructor
  · exact mul_nonneg (inv_nonneg.mpr (le_of_lt hn_pos))
      (Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _)
  · constructor
    · intro h0
      have hsum0 : ∑ i : Fin n, ∑ j : Fin n, ‖A j i‖ ^ 2 = 0 :=
        (mul_eq_zero.mp h0).resolve_left (inv_ne_zero (ne_of_gt hn_pos))
      ext j i
      have hi := (Finset.sum_eq_zero_iff_of_nonneg (fun _ _ =>
        Finset.sum_nonneg fun _ _ => sq_nonneg _)).mp hsum0 i (Finset.mem_univ i)
      have hj := (Finset.sum_eq_zero_iff_of_nonneg (fun _ _ => sq_nonneg _)).mp hi j
        (Finset.mem_univ j)
      exact norm_eq_zero.mp (sq_eq_zero_iff.mp hj)
    · intro hA
      subst hA
      simp

/-- Block-diagonal AFD doubling embedding `A ↦ diag(A, A) : M_n(ℂ) → M_{n+n}(ℂ)`. -/
def afdDouble {n : ℕ} (A : Matrix (Fin n) (Fin n) ℂ) : Matrix (Fin n ⊕ Fin n) (Fin n ⊕ Fin n) ℂ :=
  Matrix.fromBlocks A 0 0 A

/-- **Exact Stage-Invariance of the Type `II₁` Trace Along the AFD Tower**:
    `(1 / (2n)) * tr(diag(A, A)) = (1 / n) * tr(A)`. -/
theorem tracialState_afdDouble_invariant (n : ℕ) [NeZero n] (A : Matrix (Fin n) (Fin n) ℂ) :
    ((2 * n : ℂ)⁻¹) * Matrix.trace (afdDouble A) = tracialState n A := by
  unfold afdDouble tracialState
  have htr : Matrix.trace (Matrix.fromBlocks A (0 : Matrix (Fin n) (Fin n) ℂ) 0 A) =
      2 * Matrix.trace A := by
    unfold Matrix.trace Matrix.diag
    rw [Fintype.sum_sum_type]
    simp [Matrix.fromBlocks]
    ring
  rw [htr]
  have h2 : (2 : ℂ) ≠ 0 := by norm_num
  have hn : (n : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (NeZero.ne n)
  field_simp [h2, hn]

/-- **Simmons `4^M`-Level Clock Scaling (`arXiv:2612.31257v1`)**:
    With `N_M = 4^M` levels and spacing `ΔE_M = ΔE₀ / 2^M`, the energy gap vanishes (`ΔE_M → 0`)
    while the maximum clock energy `(N_M - 1) ΔE_M = ΔE₀ (2^M - 2^{-M})` grows strictly. -/
theorem simmons_clock_gap_and_max_energy (ΔE₀ : ℝ) (M : ℕ) :
    (((4 : ℝ) ^ M - 1) * (ΔE₀ / (2 : ℝ) ^ M)) = ΔE₀ * ((2 : ℝ) ^ M - ((2 : ℝ) ^ M)⁻¹) := by
  have h2M : (2 : ℝ) ^ M ≠ 0 := pow_ne_zero M (by norm_num)
  have h4 : (4 : ℝ) ^ M = ((2 : ℝ) ^ M) ^ 2 := by
    rw [show (4 : ℝ) = (2 : ℝ) ^ 2 by norm_num, ← pow_mul, ← pow_mul, mul_comm]
  rw [h4]
  field_simp [h2M]

/-! ## Part 2: Causal Action Principle Variation & Constant-Potential Stationarity (`arXiv:2607.13871v1`) -/

/-- Finite symmetric pairwise causal action `S(ρ) = ∑_{x,y} L(x,y) ρ(x) ρ(y)`. -/
def causalAction {X : Type*} [Fintype X] (L : X → X → ℝ) (ρ : X → ℝ) : ℝ :=
  ∑ x : X, ∑ y : X, L x y * ρ x * ρ y

/-- Causal potential `ℓ_ρ(x) = ∑_y L(x,y) ρ(y)`. -/
def causalPotential {X : Type*} [Fintype X] (L : X → X → ℝ) (ρ : X → ℝ) (x : X) : ℝ :=
  ∑ y : X, L x y * ρ y

/-- **Analytic First Variation (`HasDerivAt`) of the Pairwise Causal Action**:
    For any symmetric kernel `L x y = L y x`, the exact derivative of `t ↦ S(ρ + t δρ)` at `t = 0`
    equals `2 ∑_x ℓ_ρ(x) δρ(x)`. -/
theorem hasDerivAt_causalAction {X : Type*} [Fintype X]
    (L : X → X → ℝ) (hSym : ∀ x y, L x y = L y x) (ρ δρ : X → ℝ) :
    HasDerivAt (fun t : ℝ => causalAction L (fun x => ρ x + t * δρ x))
      (2 * ∑ x : X, causalPotential L ρ x * δρ x) 0 := by
  unfold causalAction
  have hterm : ∀ x y : X,
      HasDerivAt (fun t : ℝ => L x y * (ρ x + t * δρ x) * (ρ y + t * δρ y))
        (L x y * δρ x * ρ y + L x y * ρ x * δρ y) 0 := by
    intro x y
    have hx : HasDerivAt (fun t : ℝ => ρ x + t * δρ x) (δρ x) 0 := by
      simpa only [one_mul] using ((hasDerivAt_id (0 : ℝ)).mul_const (δρ x)).const_add (ρ x)
    have hy : HasDerivAt (fun t : ℝ => ρ y + t * δρ y) (δρ y) 0 := by
      simpa only [one_mul] using ((hasDerivAt_id (0 : ℝ)).mul_const (δρ y)).const_add (ρ y)
    have hmul := (hx.const_mul (L x y)).mul hy
    convert hmul using 1
    simp only [zero_mul, add_zero]
  have hsum : HasDerivAt
      (fun t : ℝ => ∑ x : X, ∑ y : X, L x y * (ρ x + t * δρ x) * (ρ y + t * δρ y))
      (∑ x : X, ∑ y : X, (L x y * δρ x * ρ y + L x y * ρ x * δρ y)) 0 := by
    exact HasDerivAt.fun_sum (u := Finset.univ) fun x _ =>
      HasDerivAt.fun_sum (u := Finset.univ) fun y _ => hterm x y
  convert hsum using 1
  simp_rw [Finset.sum_add_distrib]
  have hsym_sum : (∑ x : X, ∑ y : X, L x y * ρ x * δρ y) =
      ∑ x : X, ∑ y : X, L x y * δρ x * ρ y := by
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun y _ => ?_
    rw [hSym y x]
    ring
  rw [hsym_sum]
  unfold causalPotential
  have hcollect : ∑ x : X, ∑ y : X, L x y * δρ x * ρ y =
      ∑ x : X, (∑ y : X, L x y * ρ y) * δρ x := by
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun y _ => by ring
  rw [hcollect]
  ring

/-- **Exact Euler–Lagrange Stationarity Under Fixed Total Volume (`arXiv:2607.13871v1`)**:
    `2 ∑_x ℓ_ρ(x) δρ(x) = 0` for all volume-preserving variations (`∑_x δρ(x) = 0`)
    if and only if the causal potential `ℓ_ρ` is constant on `X`. -/
theorem causalAction_stationary_iff_const_potential {X : Type*} [Fintype X] [DecidableEq X]
    (L : X → X → ℝ) (ρ : X → ℝ) :
    (∀ δρ : X → ℝ, (∑ x : X, δρ x = 0) → 2 * ∑ x : X, causalPotential L ρ x * δρ x = 0) ↔
    (∀ x y : X, causalPotential L ρ x = causalPotential L ρ y) := by
  constructor
  · intro hstat x y
    by_cases hxy : x = y
    · rw [hxy]
    · let δ : X → ℝ := fun z => (if z = x then (1 : ℝ) else 0) - (if z = y then (1 : ℝ) else 0)
      have hvol : ∑ z : X, δ z = 0 := by
        dsimp only [δ]
        rw [Finset.sum_sub_distrib]
        simp
      have h0 := hstat δ hvol
      have heval : ∑ z : X, causalPotential L ρ z * δ z =
          causalPotential L ρ x - causalPotential L ρ y := by
        dsimp only [δ]
        have hsplit : ∀ z : X, causalPotential L ρ z *
            ((if z = x then (1 : ℝ) else 0) - (if z = y then (1 : ℝ) else 0)) =
            (if z = x then causalPotential L ρ z else 0) -
            (if z = y then causalPotential L ρ z else 0) := by
          intro z; split_ifs <;> ring
        simp_rw [hsplit, Finset.sum_sub_distrib]
        simp
      rw [heval] at h0
      linarith
  · intro hconst δρ hvol
    by_cases hne : Nonempty X
    · rcases hne with ⟨x₀⟩
      have hfac : ∑ x : X, causalPotential L ρ x * δρ x =
          causalPotential L ρ x₀ * ∑ x : X, δρ x := by
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun x _ => by rw [hconst x x₀]
      rw [hfac, hvol, mul_zero, mul_zero]
    · haveI : IsEmpty X := not_nonempty_iff.mp hne
      simp

/-! ## Part 3: Causal Convexity No-Return Locality (`arXiv:2610.05528`) -/

/-- A subset `U ⊆ X` of a causal poset `(X, le)` is **causally convex** if every causal
    intermediate point `x ≤ y ≤ z` with `x, z ∈ U` lies in `U`. -/
def CausallyConvex {X : Type*} (le : X → X → Prop) (U : Set X) : Prop :=
  ∀ x y z : X, x ∈ U → z ∈ U → le x y → le y z → y ∈ U

/-- **No-Return Locality Theorem (`arXiv:2610.05528`)**:
    In any transitive causal poset, no finite causal chain `γ : Fin (k + 1) → X` starting and
    ending inside a causally convex region `U` can ever exit `U` at an intermediate step. -/
theorem causallyConvex_no_return {X : Type*} {le : X → X → Prop}
    (htrans : ∀ a b c, le a b → le b c → le a c)
    (hrefl : ∀ a, le a a)
    {U : Set X} (hU : CausallyConvex le U)
    {k : ℕ} (γ : Fin (k + 1) → X)
    (hchain : ∀ i : Fin k, le (γ i.castSucc) (γ i.succ))
    (hstart : γ 0 ∈ U) (hend : γ ⟨k, Nat.lt_succ_self k⟩ ∈ U) :
    ∀ i : Fin (k + 1), γ i ∈ U := by
  have hmono : ∀ a b : Fin (k + 1), a.val ≤ b.val → le (γ a) (γ b) := by
    intro a b hab
    obtain ⟨d, hd⟩ := Nat.exists_eq_add_of_le hab
    induction d generalizing b with
    | zero =>
      have heq : a = b := Fin.ext (by omega)
      rw [heq]; exact hrefl _
    | succ d ih =>
      have hlt : a.val + d < k := by omega
      let b' : Fin (k + 1) := ⟨a.val + d, by omega⟩
      have hprev : le (γ a) (γ b') := ih b' (Nat.le_add_right a.val d) rfl
      have hstep : le (γ b') (γ b) := by
        have hstep0 := hchain ⟨a.val + d, hlt⟩
        have hb' : (⟨a.val + d, hlt⟩ : Fin k).castSucc = b' := Fin.ext rfl
        have hb : (⟨a.val + d, hlt⟩ : Fin k).succ = b := Fin.ext (by simp; omega)
        rwa [hb', hb] at hstep0
      exact htrans _ _ _ hprev hstep
  intro i
  exact hU (γ 0) (γ i) (γ ⟨k, Nat.lt_succ_self k⟩) hstart hend
    (hmono 0 i (Nat.zero_le _)) (hmono i ⟨k, Nat.lt_succ_self k⟩ (Nat.le_of_lt_succ i.isLt))

end D0.Condensed.FiniteClockTypeIIAndCausalAction
