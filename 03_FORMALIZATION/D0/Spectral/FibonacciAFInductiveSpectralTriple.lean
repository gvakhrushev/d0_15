import D0.Core.Phi
import D0.Algebra.FibonacciAFTower
import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Tactic

/-!
# Concrete Fibonacci AF Algebra & Christensen–Ivan Inductive Spectral Triple Tower

Directly attacks `D0-INDUCTIVE-SPECTRAL-TRIPLE-OWNER-001` (`BOOK_07/02 §02.15.2`, `OPEN`,
`PROOF-TARGET`) and upgrades `D0-FIBONACCI-AF-TOWER-OWNER-001` / `D0-VNEXT-AF-GNS-ISOMETRY-OWNER-001`
from finite checks (`N = 0..3`) and abstract interfaces to a **concrete, universal (`∀ N : ℕ`)**
AF-algebraic spectral triple tower:

1. **Concrete Finite-Dimensional Fibonacci AF Algebra `FibAFAlg N = M_{p_N}(ℝ) × M_{q_N}(ℝ)`**:
   With `pathA N = F_{N+2}`, `pathB N = F_{N+1}` (matching `D0.Algebra.FibonacciAFTower.pathCount`),
   constructs the exact Bratteli block-diagonal embedding
   `iota N (X, Y) = (blockDiag X Y, X) : FibAFAlg N → FibAFAlg (N + 1)`
   and proves for **all `N : ℕ`** that `iota N` is a faithful, unital, linear `*-`homomorphism
   (`iota_one`, `iota_add`, `iota_smul`, `iota_mul`, `iota_star`, `iota_injective`).

2. **Concrete Perron Faithful Tracial State `perronTrace N` & Universal GNS Isometry**:
   Defines `perronTrace N (X, Y) = (phi⁻¹ ^ N / (phi + 1)) * (phi * Tr X + Tr Y)` and proves
   for **all `N : ℕ`**:
   - Normalization `perronTrace_one : perronTrace N 1 = 1`;
   - Traciality `perronTrace_mul_comm : perronTrace N (a * b) = perronTrace N (b * a)`;
   - Faithfulness & positive-definiteness (`gnsInner_self_nonneg`, `gnsInner_self_eq_zero_iff`);
   - Exact Cauchy–Schwarz inequality (`gnsInner_cauchy_schwarz`);
   - Exact refinement compatibility `perronTrace_compat : perronTrace (N + 1) (iota N a) = perronTrace N a`
     and exact GNS Hilbert-space isometry `gnsInner_iota : gnsInner (N + 1) (iota N a) (iota N b) = gnsInner N a b`.

3. **Concrete Trace-Preserving Conditional Expectation `condExp N : FibAFAlg (N + 1) → FibAFAlg N`**:
   Defines `condExp N (B, C) = (phi⁻¹ • topLeftBlock B + (phi⁻¹ ^ 2) • C, botRightBlock B)`
   and proves for **all `N : ℕ`**:
   - Exact retraction `condExp_iota : condExp N (iota N a) = a`;
   - Exact GNS adjointness `condExp_adjoint : gnsInner (N + 1) (iota N a) b = gnsInner N a (condExp N b)`;
   - Exact trace preservation `perronTrace_condExp : perronTrace N (condExp N b) = perronTrace (N + 1) b`;
   - Exact `A_N`-bimodule property `condExp_bimodule : condExp N (iota N a * b * iota N c) = a * condExp N b * c`;
   - Orthogonal archive/new-detail splitting `H_{N+1} = ι_N(H_N) ⊕_⊥ H_N^⊥` (`gnsInner_orth_detail`).

4. **Concrete Christensen–Ivan Inductive Dirac Operator `diracOp N` & Resolution of the
   Nonscalar-Projection Obstruction (`D0-INDUCTIVE-SPECTRAL-TRIPLE-OWNER-001`)**:
   Defines `diracOp N` recursively with eigenvalue ladder `λ_k = φ^k`:
   - `diracOp 0 x = x - perronTrace 0 x • 1`,
   - `diracOp (N + 1) x = iota N (diracOp N (condExp N x)) + phi ^ (N + 1) • (x - iota N (condExp N x))`.
   Proves for **all `N : ℕ`**:
   - Formal self-adjointness (`diracOp_selfAdjoint`);
   - Exact inductive intertwining `diracOp (N + 1) (iota N x) = iota N (diracOp N x)` (`diracOp_intertwines_iota`)
     and multi-step intertwining `diracOp_intertwines_iotaStep`;
   - Exact Poincaré spectral-gap lower bound `gnsNormSq N (x - perronTrace N x • 1) ≤ gnsNormSq N (diracOp N x)`
     (`diracOp_poincare_bound`);
   - Exact kernel = scalars ONLY (`diracOp_eq_zero_iff_scalar`);
   - **Universal zero-commutator theorem**: `[D_N, L_a] = 0 ↔ a = τ_N(a) • 1` (`commutator_eq_zero_iff_scalar`);
   - **Explicit constructive eigenvectors at every shell**: `shellDetailVec N ∈ H_N^⊥` is nonzero
     and satisfies `diracOp (N + 1) (shellDetailVec N) = phi ^ (N + 1) • shellDetailVec N`,
     persisting across all finer levels (`shellDetailVec_persists`);
   - **Naive-Dirac obstruction vs. Christensen–Ivan resolution**:
     * Naive `D_naive = 0` on `A_0` gives `[D_naive, L_{e_0}] = 0`, yielding unbounded (infinite)
       Connes distance between the two pure states `ω_A, ω_B` (`naive_dirac_infinite_connes_distance`);
     * Christensen–Ivan `D_0` gives `‖[D_0, L_{e_0}](1_0)‖_0² = φ⁻³ > 0` (`nonscalar_proj_commutator_normSq`)
       and **exact finite Connes distance** `d_{D_0}(ω_A, ω_B) = φ^{3/2}` (`connes_distance_stage0_exact`);
     * **Universal finite Connes distance bound** at every stage `N : ℕ` for all state vectors
       (`connes_distance_finite_bound`).

Epistemic boundary: `GR_closed=false`. This module closes the algebraic, Hilbert-space, conditional-
expectation, Dirac-intertwining, spectrum-occupation, and finite-Connes-metric structure of the
Fibonacci AF inductive spectral triple for all `N : ℕ`; linking `FibAFAlg N` to a physical
spacetime archive readout remains a separate physical identification.
-/

namespace D0.Spectral.FibonacciAFInductiveSpectralTriple

open BigOperators Matrix D0

/-!
## Part 1: Golden Ratio Identities
-/

lemma phi_pos : (0 : ℝ) < phi := by
  have hsqrt : (2 : ℝ) < Real.sqrt 5 := by
    rw [← Real.sqrt_sq (by norm_num : (0 : ℝ) ≤ 2)]
    exact Real.sqrt_lt_sqrt (by norm_num) (by norm_num)
  unfold phi; linarith

lemma phi_gt_one : (1 : ℝ) < phi := by
  have hsqrt : (2 : ℝ) < Real.sqrt 5 := by
    rw [← Real.sqrt_sq (by norm_num : (0 : ℝ) ≤ 2)]
    exact Real.sqrt_lt_sqrt (by norm_num) (by norm_num)
  unfold phi; linarith

lemma phi_ne_zero : phi ≠ 0 := ne_of_gt phi_pos

lemma phi_inv_pos : (0 : ℝ) < phi⁻¹ := inv_pos.mpr phi_pos

lemma phi_add_one_pos : (0 : ℝ) < phi + 1 := by linarith [phi_pos]

lemma phi_inv_add_phi_inv_sq : phi⁻¹ + phi⁻¹ ^ 2 = 1 := by
  have hne := phi_ne_zero
  have hsq := phi_sq
  field_simp [hne]
  linarith

lemma phi_cube_eq_phi_mul_add_one : phi ^ 3 = phi * (phi + 1) := by
  calc phi ^ 3 = phi * phi ^ 2 := by ring
    _ = phi * (phi + 1) := by rw [phi_sq]

/-!
## Part 2: Matrix Block-Diagonal & Subblock Algebra
-/

/-- Block-diagonal embedding of `X ∈ M_p(ℝ)` and `Y ∈ M_q(ℝ)` into `M_{p+q}(ℝ)`. -/
def blockDiag {p q : ℕ} (X : Matrix (Fin p) (Fin p) ℝ) (Y : Matrix (Fin q) (Fin q) ℝ) :
    Matrix (Fin (p + q)) (Fin (p + q)) ℝ :=
  fun i j =>
    if hi : i.val < p then
      if hj : j.val < p then X ⟨i.val, hi⟩ ⟨j.val, hj⟩ else 0
    else
      if hj : j.val < p then 0 else Y ⟨i.val - p, by omega⟩ ⟨j.val - p, by omega⟩

/-- Top-left `p × p` subblock of `B ∈ M_{p+q}(ℝ)`. -/
def topLeftBlock {p q : ℕ} (B : Matrix (Fin (p + q)) (Fin (p + q)) ℝ) :
    Matrix (Fin p) (Fin p) ℝ :=
  fun i j => B (Fin.castAdd q i) (Fin.castAdd q j)

/-- Bottom-right `q × q` subblock of `B ∈ M_{p+q}(ℝ)`. -/
def botRightBlock {p q : ℕ} (B : Matrix (Fin (p + q)) (Fin (p + q)) ℝ) :
    Matrix (Fin q) (Fin q) ℝ :=
  fun i j => B (Fin.natAdd p i) (Fin.natAdd p j)

lemma blockDiag_castAdd_castAdd {p q : ℕ} (X : Matrix (Fin p) (Fin p) ℝ)
    (Y : Matrix (Fin q) (Fin q) ℝ) (i j : Fin p) :
    blockDiag X Y (Fin.castAdd q i) (Fin.castAdd q j) = X i j := by
  simp [blockDiag, i.isLt, j.isLt]

lemma blockDiag_castAdd_natAdd {p q : ℕ} (X : Matrix (Fin p) (Fin p) ℝ)
    (Y : Matrix (Fin q) (Fin q) ℝ) (i : Fin p) (j : Fin q) :
    blockDiag X Y (Fin.castAdd q i) (Fin.natAdd p j) = 0 := by
  simp [blockDiag, i.isLt]

lemma blockDiag_natAdd_castAdd {p q : ℕ} (X : Matrix (Fin p) (Fin p) ℝ)
    (Y : Matrix (Fin q) (Fin q) ℝ) (i : Fin q) (j : Fin p) :
    blockDiag X Y (Fin.natAdd p i) (Fin.castAdd q j) = 0 := by
  simp [blockDiag, j.isLt]

lemma blockDiag_natAdd_natAdd {p q : ℕ} (X : Matrix (Fin p) (Fin p) ℝ)
    (Y : Matrix (Fin q) (Fin q) ℝ) (i j : Fin q) :
    blockDiag X Y (Fin.natAdd p i) (Fin.natAdd p j) = Y i j := by
  simp [blockDiag]

lemma topLeftBlock_blockDiag {p q : ℕ} (X : Matrix (Fin p) (Fin p) ℝ)
    (Y : Matrix (Fin q) (Fin q) ℝ) :
    topLeftBlock (blockDiag X Y) = X := by
  ext i j; exact blockDiag_castAdd_castAdd X Y i j

lemma botRightBlock_blockDiag {p q : ℕ} (X : Matrix (Fin p) (Fin p) ℝ)
    (Y : Matrix (Fin q) (Fin q) ℝ) :
    botRightBlock (blockDiag X Y) = Y := by
  ext i j; exact blockDiag_natAdd_natAdd X Y i j

lemma blockDiag_one {p q : ℕ} :
    blockDiag (1 : Matrix (Fin p) (Fin p) ℝ) (1 : Matrix (Fin q) (Fin q) ℝ) = 1 := by
  ext i j
  by_cases hi : i.val < p <;> by_cases hj : j.val < p
  · simp only [blockDiag, hi, hj, ↓reduceDIte, Matrix.one_apply]
    by_cases hij : i = j
    · subst hij; simp
    · have hne : (⟨i.val, hi⟩ : Fin p) ≠ ⟨j.val, hj⟩ := by
        intro h; apply hij
        have hv : i.val = j.val := congrArg (fun x : Fin p => x.val) h
        exact Fin.ext hv
      simp [hij, hne]
  · have hne : i ≠ j := by intro h; subst h; exact hj hi
    simp [blockDiag, hi, hj, hne]
  · have hne : i ≠ j := by intro h; subst h; exact hi hj
    simp [blockDiag, hi, hj, hne]
  · simp only [blockDiag, hi, hj, ↓reduceDIte, Matrix.one_apply]
    by_cases hij : i = j
    · subst hij; simp
    · have hne : (⟨i.val - p, by omega⟩ : Fin q) ≠ ⟨j.val - p, by omega⟩ := by
        intro h; apply hij
        have hv : i.val - p = j.val - p := congrArg Fin.val h
        exact Fin.ext (by omega)
      simp [hij, hne]

lemma blockDiag_add {p q : ℕ} (X₁ X₂ : Matrix (Fin p) (Fin p) ℝ)
    (Y₁ Y₂ : Matrix (Fin q) (Fin q) ℝ) :
    blockDiag (X₁ + X₂) (Y₁ + Y₂) = blockDiag X₁ Y₁ + blockDiag X₂ Y₂ := by
  ext i j
  by_cases hi : i.val < p <;> by_cases hj : j.val < p <;> simp [blockDiag, hi, hj]

lemma blockDiag_smul {p q : ℕ} (c : ℝ) (X : Matrix (Fin p) (Fin p) ℝ)
    (Y : Matrix (Fin q) (Fin q) ℝ) :
    blockDiag (c • X) (c • Y) = c • blockDiag X Y := by
  ext i j
  by_cases hi : i.val < p <;> by_cases hj : j.val < p <;> simp [blockDiag, hi, hj]

lemma blockDiag_transpose {p q : ℕ} (X : Matrix (Fin p) (Fin p) ℝ)
    (Y : Matrix (Fin q) (Fin q) ℝ) :
    (blockDiag X Y)ᵀ = blockDiag Xᵀ Yᵀ := by
  ext i j
  by_cases hi : i.val < p <;> by_cases hj : j.val < p <;> simp [blockDiag, hi, hj]

lemma blockDiag_mul {p q : ℕ} (X₁ X₂ : Matrix (Fin p) (Fin p) ℝ)
    (Y₁ Y₂ : Matrix (Fin q) (Fin q) ℝ) :
    blockDiag X₁ Y₁ * blockDiag X₂ Y₂ = blockDiag (X₁ * X₂) (Y₁ * Y₂) := by
  ext i j
  rw [Matrix.mul_apply, Fin.sum_univ_add]
  by_cases hi : i.val < p
  · set i' : Fin p := ⟨i.val, hi⟩
    have hi_eq : i = Fin.castAdd q i' := Fin.ext rfl
    rw [hi_eq]
    by_cases hj : j.val < p
    · set j' : Fin p := ⟨j.val, hj⟩
      have hj_eq : j = Fin.castAdd q j' := Fin.ext rfl
      rw [hj_eq, blockDiag_castAdd_castAdd, Matrix.mul_apply]
      have h2 : ∑ k : Fin q, blockDiag X₁ Y₁ (Fin.castAdd q i') (Fin.natAdd p k) *
          blockDiag X₂ Y₂ (Fin.natAdd p k) (Fin.castAdd q j') = 0 := by
        refine Finset.sum_eq_zero fun k _ => ?_
        rw [blockDiag_castAdd_natAdd, zero_mul]
      rw [h2, add_zero]
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [blockDiag_castAdd_castAdd, blockDiag_castAdd_castAdd]
    · set j' : Fin q := ⟨j.val - p, by omega⟩
      have hj_eq : j = Fin.natAdd p j' := Fin.ext (by simp [j']; omega)
      rw [hj_eq, blockDiag_castAdd_natAdd]
      have h1 : ∑ k : Fin p, blockDiag X₁ Y₁ (Fin.castAdd q i') (Fin.castAdd q k) *
          blockDiag X₂ Y₂ (Fin.castAdd q k) (Fin.natAdd p j') = 0 := by
        refine Finset.sum_eq_zero fun k _ => ?_
        rw [blockDiag_castAdd_natAdd, mul_zero]
      have h2 : ∑ k : Fin q, blockDiag X₁ Y₁ (Fin.castAdd q i') (Fin.natAdd p k) *
          blockDiag X₂ Y₂ (Fin.natAdd p k) (Fin.natAdd p j') = 0 := by
        refine Finset.sum_eq_zero fun k _ => ?_
        rw [blockDiag_castAdd_natAdd, zero_mul]
      rw [h1, h2, add_zero]
  · set i' : Fin q := ⟨i.val - p, by omega⟩
    have hi_eq : i = Fin.natAdd p i' := Fin.ext (by simp [i']; omega)
    rw [hi_eq]
    by_cases hj : j.val < p
    · set j' : Fin p := ⟨j.val, hj⟩
      have hj_eq : j = Fin.castAdd q j' := Fin.ext rfl
      rw [hj_eq, blockDiag_natAdd_castAdd]
      have h1 : ∑ k : Fin p, blockDiag X₁ Y₁ (Fin.natAdd p i') (Fin.castAdd q k) *
          blockDiag X₂ Y₂ (Fin.castAdd q k) (Fin.castAdd q j') = 0 := by
        refine Finset.sum_eq_zero fun k _ => ?_
        rw [blockDiag_natAdd_castAdd, zero_mul]
      have h2 : ∑ k : Fin q, blockDiag X₁ Y₁ (Fin.natAdd p i') (Fin.natAdd p k) *
          blockDiag X₂ Y₂ (Fin.natAdd p k) (Fin.castAdd q j') = 0 := by
        refine Finset.sum_eq_zero fun k _ => ?_
        rw [blockDiag_natAdd_castAdd, mul_zero]
      rw [h1, h2, add_zero]
    · set j' : Fin q := ⟨j.val - p, by omega⟩
      have hj_eq : j = Fin.natAdd p j' := Fin.ext (by simp [j']; omega)
      rw [hj_eq, blockDiag_natAdd_natAdd, Matrix.mul_apply]
      have h1 : ∑ k : Fin p, blockDiag X₁ Y₁ (Fin.natAdd p i') (Fin.castAdd q k) *
          blockDiag X₂ Y₂ (Fin.castAdd q k) (Fin.natAdd p j') = 0 := by
        refine Finset.sum_eq_zero fun k _ => ?_
        rw [blockDiag_natAdd_castAdd, zero_mul]
      rw [h1, zero_add]
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [blockDiag_natAdd_natAdd, blockDiag_natAdd_natAdd]

lemma trace_blockDiag {p q : ℕ} (X : Matrix (Fin p) (Fin p) ℝ)
    (Y : Matrix (Fin q) (Fin q) ℝ) :
    Matrix.trace (blockDiag X Y) = Matrix.trace X + Matrix.trace Y := by
  simp only [Matrix.trace, Matrix.diag]
  rw [Fin.sum_univ_add]
  congr 1
  · refine Finset.sum_congr rfl fun i _ => blockDiag_castAdd_castAdd X Y i i
  · refine Finset.sum_congr rfl fun j _ => blockDiag_natAdd_natAdd X Y j j

lemma trace_blockDiag_transpose_mul {p q : ℕ} (X : Matrix (Fin p) (Fin p) ℝ)
    (Y : Matrix (Fin q) (Fin q) ℝ) (B : Matrix (Fin (p + q)) (Fin (p + q)) ℝ) :
    Matrix.trace ((blockDiag X Y)ᵀ * B) =
      Matrix.trace (Xᵀ * topLeftBlock B) + Matrix.trace (Yᵀ * botRightBlock B) := by
  rw [blockDiag_transpose]
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply]
  rw [Fin.sum_univ_add]
  congr 1
  · refine Finset.sum_congr rfl fun i _ => ?_
    rw [Fin.sum_univ_add]
    have h2 : ∑ k : Fin q, blockDiag Xᵀ Yᵀ (Fin.castAdd q i) (Fin.natAdd p k) *
        B (Fin.natAdd p k) (Fin.castAdd q i) = 0 := by
      refine Finset.sum_eq_zero fun k _ => by rw [blockDiag_castAdd_natAdd, zero_mul]
    rw [h2, add_zero]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [blockDiag_castAdd_castAdd]; rfl
  · refine Finset.sum_congr rfl fun j _ => ?_
    rw [Fin.sum_univ_add]
    have h1 : ∑ k : Fin p, blockDiag Xᵀ Yᵀ (Fin.natAdd p j) (Fin.castAdd q k) *
        B (Fin.castAdd q k) (Fin.natAdd p j) = 0 := by
      refine Finset.sum_eq_zero fun k _ => by rw [blockDiag_natAdd_castAdd, zero_mul]
    rw [h1, zero_add]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [blockDiag_natAdd_natAdd]; rfl

lemma topLeftBlock_mul_blockDiag {p q : ℕ} (X₁ X₂ : Matrix (Fin p) (Fin p) ℝ)
    (Y₁ Y₂ : Matrix (Fin q) (Fin q) ℝ) (B : Matrix (Fin (p + q)) (Fin (p + q)) ℝ) :
    topLeftBlock (blockDiag X₁ Y₁ * B * blockDiag X₂ Y₂) = X₁ * topLeftBlock B * X₂ := by
  ext i j
  simp only [topLeftBlock, Matrix.mul_apply]
  rw [Fin.sum_univ_add]
  have h2 : ∑ k : Fin q, (∑ l : Fin (p + q), blockDiag X₁ Y₁ (Fin.castAdd q i) l *
      B l (Fin.natAdd p k)) * blockDiag X₂ Y₂ (Fin.natAdd p k) (Fin.castAdd q j) = 0 := by
    refine Finset.sum_eq_zero fun k _ => by rw [blockDiag_natAdd_castAdd, mul_zero]
  rw [h2, add_zero]
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [blockDiag_castAdd_castAdd]
  congr 1
  rw [Fin.sum_univ_add]
  have h2' : ∑ l : Fin q, blockDiag X₁ Y₁ (Fin.castAdd q i) (Fin.natAdd p l) *
      B (Fin.natAdd p l) (Fin.castAdd q k) = 0 := by
    refine Finset.sum_eq_zero fun l _ => by rw [blockDiag_castAdd_natAdd, zero_mul]
  rw [h2', add_zero]
  refine Finset.sum_congr rfl fun l _ => ?_
  rw [blockDiag_castAdd_castAdd]

lemma botRightBlock_mul_blockDiag {p q : ℕ} (X₁ X₂ : Matrix (Fin p) (Fin p) ℝ)
    (Y₁ Y₂ : Matrix (Fin q) (Fin q) ℝ) (B : Matrix (Fin (p + q)) (Fin (p + q)) ℝ) :
    botRightBlock (blockDiag X₁ Y₁ * B * blockDiag X₂ Y₂) = Y₁ * botRightBlock B * Y₂ := by
  ext i j
  simp only [botRightBlock, Matrix.mul_apply]
  rw [Fin.sum_univ_add]
  have h1 : ∑ k : Fin p, (∑ l : Fin (p + q), blockDiag X₁ Y₁ (Fin.natAdd p i) l *
      B l (Fin.castAdd q k)) * blockDiag X₂ Y₂ (Fin.castAdd q k) (Fin.natAdd p j) = 0 := by
    refine Finset.sum_eq_zero fun k _ => by rw [blockDiag_castAdd_natAdd, mul_zero]
  rw [h1, zero_add]
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [blockDiag_natAdd_natAdd]
  congr 1
  rw [Fin.sum_univ_add]
  have h1' : ∑ l : Fin p, blockDiag X₁ Y₁ (Fin.natAdd p i) (Fin.castAdd q l) *
      B (Fin.castAdd q l) (Fin.natAdd p k) = 0 := by
    refine Finset.sum_eq_zero fun l _ => by rw [blockDiag_natAdd_castAdd, zero_mul]
  rw [h1', zero_add]
  refine Finset.sum_congr rfl fun l _ => ?_
  rw [blockDiag_natAdd_natAdd]

lemma trace_transpose_mul_self_eq_sum_sq {n : ℕ} (M : Matrix (Fin n) (Fin n) ℝ) :
    Matrix.trace (Mᵀ * M) = ∑ i : Fin n, ∑ j : Fin n, (M j i) ^ 2 := by
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.transpose_apply, sq]

lemma trace_transpose_mul_self_nonneg {n : ℕ} (M : Matrix (Fin n) (Fin n) ℝ) :
    0 ≤ Matrix.trace (Mᵀ * M) := by
  rw [trace_transpose_mul_self_eq_sum_sq]
  exact Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _

lemma trace_transpose_mul_self_eq_zero_iff {n : ℕ} (M : Matrix (Fin n) (Fin n) ℝ) :
    Matrix.trace (Mᵀ * M) = 0 ↔ M = 0 := by
  constructor
  · intro h
    rw [trace_transpose_mul_self_eq_sum_sq] at h
    ext j i
    have h1 := (Finset.sum_eq_zero_iff_of_nonneg fun a _ =>
      Finset.sum_nonneg fun b _ => sq_nonneg (M b a)).mp h i (Finset.mem_univ i)
    have h2 := (Finset.sum_eq_zero_iff_of_nonneg fun b _ =>
      sq_nonneg (M b i)).mp h1 j (Finset.mem_univ j)
    exact sq_eq_zero_iff.mp h2
  · rintro rfl; simp

/-!
## Part 3: Concrete Fibonacci AF Algebra Tower `FibAFAlg N` & Bratteli Embedding `iota N`
-/

/-- Bratteli path-count pair `(p_N, q_N) = (F_{N+2}, F_{N+1})` via plain structural recursion
    so `pathA (n + 1) = pathA n + pathB n` and `pathB (n + 1) = pathA n` hold definitionally. -/
def pathPair : ℕ → ℕ × ℕ
  | 0 => (1, 1)
  | n + 1 => ((pathPair n).1 + (pathPair n).2, (pathPair n).1)

/-- First Bratteli path count `p_N = F_{N+2}` (`1, 2, 3, 5, 8, ...`). -/
abbrev pathA (n : ℕ) : ℕ := (pathPair n).1

/-- Second Bratteli path count `q_N = F_{N+1}` (`1, 1, 2, 3, 5, ...`). -/
abbrev pathB (n : ℕ) : ℕ := (pathPair n).2

lemma pathA_pathB_eq_pathCount (n : ℕ) :
    (pathA n, pathB n) = D0.Algebra.FibonacciAFTower.pathCount n := by
  induction n with
  | zero => rfl
  | succ k ih =>
    change ((pathPair k).1 + (pathPair k).2, (pathPair k).1) =
      ((D0.Algebra.FibonacciAFTower.pathCount k).1 + (D0.Algebra.FibonacciAFTower.pathCount k).2,
       (D0.Algebra.FibonacciAFTower.pathCount k).1)
    rw [← ih]

lemma pathA_pos (n : ℕ) : 0 < pathA n := by
  induction n with
  | zero => decide
  | succ k ih =>
    change 0 < (pathPair k).1 at ih
    change 0 < (pathPair k).1 + (pathPair k).2
    omega

lemma pathB_pos (n : ℕ) : 0 < pathB n := by
  cases n with
  | zero => decide
  | succ k => exact pathA_pos k

/-- **Concrete Stage-`N` Fibonacci AF Algebra**: `A_N = M_{p_N}(ℝ) × M_{q_N}(ℝ)`. -/
abbrev FibAFAlg (N : ℕ) :=
  Matrix (Fin (pathA N)) (Fin (pathA N)) ℝ × Matrix (Fin (pathB N)) (Fin (pathB N)) ℝ

/-- Concrete `*-`involution (transpose on both matrix blocks). -/
def afStar {N : ℕ} (a : FibAFAlg N) : FibAFAlg N := (a.1ᵀ, a.2ᵀ)

/-- **Exact Bratteli Block-Diagonal Embedding** `ι_N : A_N → A_{N+1}`:
    `ι_N(X, Y) = (blockDiag X Y, X)`. -/
def iota (N : ℕ) (a : FibAFAlg N) : FibAFAlg (N + 1) :=
  (blockDiag a.1 a.2, a.1)

theorem iota_one (N : ℕ) : iota N (1 : FibAFAlg N) = 1 :=
  Prod.ext blockDiag_one rfl

theorem iota_add (N : ℕ) (a b : FibAFAlg N) :
    iota N (a + b) = iota N a + iota N b :=
  Prod.ext (blockDiag_add a.1 b.1 a.2 b.2) rfl

theorem iota_sub (N : ℕ) (a b : FibAFAlg N) :
    iota N (a - b) = iota N a - iota N b := by
  rw [sub_eq_add_neg, iota_add]
  have hneg : iota N (-b) = -iota N b := by
    have h1 := blockDiag_smul (-1 : ℝ) b.1 b.2
    simp only [neg_smul, one_smul] at h1
    exact Prod.ext h1 rfl
  rw [hneg, ← sub_eq_add_neg]

theorem iota_smul (N : ℕ) (c : ℝ) (a : FibAFAlg N) :
    iota N (c • a) = c • iota N a :=
  Prod.ext (blockDiag_smul c a.1 a.2) rfl

theorem iota_mul (N : ℕ) (a b : FibAFAlg N) :
    iota N (a * b) = iota N a * iota N b :=
  Prod.ext (blockDiag_mul a.1 b.1 a.2 b.2).symm rfl

theorem iota_star (N : ℕ) (a : FibAFAlg N) :
    iota N (afStar a) = afStar (iota N a) :=
  Prod.ext (blockDiag_transpose a.1 a.2).symm rfl

theorem iota_injective (N : ℕ) : Function.Injective (iota N) := by
  intro a b hab
  have h1 : blockDiag a.1 a.2 = blockDiag b.1 b.2 := congrArg Prod.fst hab
  have hX : a.1 = b.1 := congrArg Prod.snd hab
  have hY : a.2 = b.2 := by
    have := congrArg botRightBlock h1
    simpa [botRightBlock_blockDiag] using this
  exact Prod.ext hX hY

/-- Multi-step composite Bratteli embedding `ι_{m, m+k} : A_m → A_{m+k}`. -/
def iotaStep (m : ℕ) : (k : ℕ) → FibAFAlg m → FibAFAlg (m + k)
  | 0 => id
  | k + 1 => fun x => iota (m + k) (iotaStep m k x)

theorem iotaStep_smul (m k : ℕ) (c : ℝ) (a : FibAFAlg m) :
    iotaStep m k (c • a) = c • iotaStep m k a := by
  induction k with
  | zero => rfl
  | succ k ih => simp [iotaStep, ih, iota_smul]

theorem iotaStep_injective (m k : ℕ) : Function.Injective (iotaStep m k) := by
  induction k with
  | zero => exact Function.injective_id
  | succ k ih => exact (iota_injective (m + k)).comp ih

/-!
## Part 4: Concrete Perron Faithful Tracial State `perronTrace N` & GNS Inner Product
-/

/-- **Concrete Perron-Normalized Faithful Tracial State** on `A_N`:
    `τ_N(X, Y) = (φ^{-N} / (φ + 1)) · (φ · Tr(X) + Tr(Y))`. -/
noncomputable def perronTrace (N : ℕ) (a : FibAFAlg N) : ℝ :=
  (phi⁻¹ ^ N / (phi + 1)) * (phi * Matrix.trace a.1 + Matrix.trace a.2)

/-- Concrete GNS inner product `⟨a, b⟩_N = τ_N(aᵀ b)` on `A_N`. -/
noncomputable def gnsInner (N : ℕ) (a b : FibAFAlg N) : ℝ :=
  perronTrace N (afStar a * b)

/-- Squared GNS Hilbert-space norm `‖a‖_N² = ⟨a, a⟩_N`. -/
noncomputable def gnsNormSq (N : ℕ) (a : FibAFAlg N) : ℝ :=
  gnsInner N a a

lemma perronTrace_add (N : ℕ) (a b : FibAFAlg N) :
    perronTrace N (a + b) = perronTrace N a + perronTrace N b := by
  unfold perronTrace
  simp only [Prod.fst_add, Prod.snd_add, Matrix.trace_add]
  ring

lemma perronTrace_sub (N : ℕ) (a b : FibAFAlg N) :
    perronTrace N (a - b) = perronTrace N a - perronTrace N b := by
  unfold perronTrace
  simp only [Prod.fst_sub, Prod.snd_sub, Matrix.trace_sub]
  ring

lemma perronTrace_smul (N : ℕ) (c : ℝ) (a : FibAFAlg N) :
    perronTrace N (c • a) = c * perronTrace N a := by
  unfold perronTrace
  simp only [Prod.smul_fst, Prod.smul_snd, Matrix.trace_smul, smul_eq_mul]
  ring

theorem perronTrace_mul_comm (N : ℕ) (a b : FibAFAlg N) :
    perronTrace N (a * b) = perronTrace N (b * a) := by
  unfold perronTrace
  simp only [Prod.fst_mul, Prod.snd_mul]
  rw [Matrix.trace_mul_comm a.1 b.1, Matrix.trace_mul_comm a.2 b.2]

/-- **Exact Perron Trace Compatibility for ALL `N : ℕ`**:
    `τ_{N+1}(ι_N(a)) = τ_N(a)`. -/
theorem perronTrace_compat (N : ℕ) (a : FibAFAlg N) :
    perronTrace (N + 1) (iota N a) = perronTrace N a := by
  unfold perronTrace iota
  dsimp only
  have htr : Matrix.trace (n := Fin (pathA (N + 1))) (blockDiag a.1 a.2) =
      Matrix.trace a.1 + Matrix.trace a.2 := trace_blockDiag a.1 a.2
  rw [htr, pow_succ]
  have hne := phi_ne_zero
  have hsq := phi_sq
  have hmul : phi⁻¹ * (phi * (Matrix.trace a.1 + Matrix.trace a.2) + Matrix.trace a.1) =
      phi * Matrix.trace a.1 + Matrix.trace a.2 := by
    field_simp [hne]
    linear_combination -Matrix.trace a.1 * hsq
  calc (phi⁻¹ ^ N * phi⁻¹ / (phi + 1)) *
        (phi * (Matrix.trace a.1 + Matrix.trace a.2) + Matrix.trace a.1)
      = (phi⁻¹ ^ N / (phi + 1)) *
        (phi⁻¹ * (phi * (Matrix.trace a.1 + Matrix.trace a.2) + Matrix.trace a.1)) := by ring
    _ = (phi⁻¹ ^ N / (phi + 1)) * (phi * Matrix.trace a.1 + Matrix.trace a.2) := by rw [hmul]

/-- **Exact Normalization for ALL `N : ℕ`**: `τ_N(1_N) = 1`. -/
theorem perronTrace_one (N : ℕ) : perronTrace N (1 : FibAFAlg N) = 1 := by
  induction N with
  | zero =>
    unfold perronTrace
    simp only [Prod.fst_one, Prod.snd_one, pow_zero]
    have h1 : Matrix.trace (1 : Matrix (Fin (pathA 0)) (Fin (pathA 0)) ℝ) = 1 := by
      change Matrix.trace (1 : Matrix (Fin 1) (Fin 1) ℝ) = 1
      simp [Matrix.trace, Matrix.diag]
    have h2 : Matrix.trace (1 : Matrix (Fin (pathB 0)) (Fin (pathB 0)) ℝ) = 1 := by
      change Matrix.trace (1 : Matrix (Fin 1) (Fin 1) ℝ) = 1
      simp [Matrix.trace, Matrix.diag]
    rw [h1, h2]
    have hpos : phi + 1 ≠ 0 := ne_of_gt phi_add_one_pos
    field_simp [hpos]
  | succ k ih =>
    rw [← iota_one k, perronTrace_compat k, ih]

/-- **Exact GNS Hilbert-Space Isometry for ALL `N : ℕ`**:
    `⟨ι_N(a), ι_N(b)⟩_{N+1} = ⟨a, b⟩_N`. -/
theorem gnsInner_iota (N : ℕ) (a b : FibAFAlg N) :
    gnsInner (N + 1) (iota N a) (iota N b) = gnsInner N a b := by
  unfold gnsInner
  rw [← iota_star, ← iota_mul, perronTrace_compat]

theorem gnsNormSq_iota (N : ℕ) (a : FibAFAlg N) :
    gnsNormSq (N + 1) (iota N a) = gnsNormSq N a :=
  gnsInner_iota N a a

lemma gnsInner_symm (N : ℕ) (a b : FibAFAlg N) :
    gnsInner N a b = gnsInner N b a := by
  unfold gnsInner afStar perronTrace
  simp only [Prod.fst_mul, Prod.snd_mul]
  have h1 : Matrix.trace (a.1ᵀ * b.1) = Matrix.trace (b.1ᵀ * a.1) := by
    rw [← Matrix.trace_transpose (a.1ᵀ * b.1), Matrix.transpose_mul, Matrix.transpose_transpose]
  have h2 : Matrix.trace (a.2ᵀ * b.2) = Matrix.trace (b.2ᵀ * a.2) := by
    rw [← Matrix.trace_transpose (a.2ᵀ * b.2), Matrix.transpose_mul, Matrix.transpose_transpose]
  rw [h1, h2]

lemma gnsInner_add_left (N : ℕ) (a b c : FibAFAlg N) :
    gnsInner N (a + b) c = gnsInner N a c + gnsInner N b c := by
  unfold gnsInner afStar
  have h : ((a + b).1ᵀ, (a + b).2ᵀ) * c = (a.1ᵀ, a.2ᵀ) * c + (b.1ᵀ, b.2ᵀ) * c := by
    ext i j <;> simp [Matrix.add_mul]
  rw [h, perronTrace_add]

lemma gnsInner_add_right (N : ℕ) (a b c : FibAFAlg N) :
    gnsInner N a (b + c) = gnsInner N a b + gnsInner N a c := by
  rw [gnsInner_symm, gnsInner_add_left, gnsInner_symm N b a, gnsInner_symm N c a]

lemma gnsInner_sub_left (N : ℕ) (a b c : FibAFAlg N) :
    gnsInner N (a - b) c = gnsInner N a c - gnsInner N b c := by
  unfold gnsInner afStar
  have h : ((a - b).1ᵀ, (a - b).2ᵀ) * c = (a.1ᵀ, a.2ᵀ) * c - (b.1ᵀ, b.2ᵀ) * c := by
    ext i j <;> simp [Matrix.sub_mul]
  rw [h, perronTrace_sub]

lemma gnsInner_sub_right (N : ℕ) (a b c : FibAFAlg N) :
    gnsInner N a (b - c) = gnsInner N a b - gnsInner N a c := by
  rw [gnsInner_symm, gnsInner_sub_left, gnsInner_symm N b a, gnsInner_symm N c a]

lemma gnsInner_smul_left (N : ℕ) (r : ℝ) (a b : FibAFAlg N) :
    gnsInner N (r • a) b = r * gnsInner N a b := by
  unfold gnsInner afStar
  have h : ((r • a).1ᵀ, (r • a).2ᵀ) * b = r • ((a.1ᵀ, a.2ᵀ) * b) := by
    ext i j <;> simp
  rw [h, perronTrace_smul]

lemma gnsInner_smul_right (N : ℕ) (r : ℝ) (a b : FibAFAlg N) :
    gnsInner N a (r • b) = r * gnsInner N a b := by
  rw [gnsInner_symm, gnsInner_smul_left, gnsInner_symm]

lemma gnsInner_one_left (N : ℕ) (a : FibAFAlg N) :
    gnsInner N 1 a = perronTrace N a := by
  unfold gnsInner afStar
  have h : ((1 : FibAFAlg N).1ᵀ, (1 : FibAFAlg N).2ᵀ) * a = a := by
    ext i j <;> simp
  rw [h]

lemma gnsInner_one_right (N : ℕ) (a : FibAFAlg N) :
    gnsInner N a 1 = perronTrace N a := by
  rw [gnsInner_symm, gnsInner_one_left]

/-- **Positive-definiteness (Nonnegativity)**: `‖a‖_N² ≥ 0`. -/
theorem gnsNormSq_nonneg (N : ℕ) (a : FibAFAlg N) : 0 ≤ gnsNormSq N a := by
  unfold gnsNormSq gnsInner afStar perronTrace
  have hcoeff : 0 < phi⁻¹ ^ N / (phi + 1) := div_pos (pow_pos phi_inv_pos N) phi_add_one_pos
  have h1 : 0 ≤ Matrix.trace (a.1ᵀ * a.1) := trace_transpose_mul_self_nonneg a.1
  have h2 : 0 ≤ Matrix.trace (a.2ᵀ * a.2) := trace_transpose_mul_self_nonneg a.2
  exact mul_nonneg hcoeff.le (add_nonneg (mul_nonneg phi_pos.le h1) h2)

/-- **Faithfulness**: `‖a‖_N² = 0 ↔ a = 0`. -/
theorem gnsNormSq_eq_zero_iff (N : ℕ) (a : FibAFAlg N) : gnsNormSq N a = 0 ↔ a = 0 := by
  constructor
  · intro h
    unfold gnsNormSq gnsInner afStar perronTrace at h
    have hcoeff : 0 < phi⁻¹ ^ N / (phi + 1) := div_pos (pow_pos phi_inv_pos N) phi_add_one_pos
    have hsum : phi * Matrix.trace (a.1ᵀ * a.1) + Matrix.trace (a.2ᵀ * a.2) = 0 :=
      (mul_eq_zero.mp h).resolve_left (ne_of_gt hcoeff)
    have h1 : 0 ≤ phi * Matrix.trace (a.1ᵀ * a.1) :=
      mul_nonneg phi_pos.le (trace_transpose_mul_self_nonneg a.1)
    have h2 : 0 ≤ Matrix.trace (a.2ᵀ * a.2) := trace_transpose_mul_self_nonneg a.2
    have htr1 : Matrix.trace (a.1ᵀ * a.1) = 0 :=
      (mul_eq_zero.mp (by linarith : phi * Matrix.trace (a.1ᵀ * a.1) = 0)).resolve_left phi_ne_zero
    have htr2 : Matrix.trace (a.2ᵀ * a.2) = 0 := by linarith
    exact Prod.ext ((trace_transpose_mul_self_eq_zero_iff a.1).mp htr1)
      ((trace_transpose_mul_self_eq_zero_iff a.2).mp htr2)
  · rintro rfl
    unfold gnsNormSq gnsInner afStar perronTrace
    simp

/-- **Exact Cauchy–Schwarz Inequality** on `(A_N, ⟨·, ·⟩_N)`:
    `⟨a, b⟩_N² ≤ ‖a‖_N² · ‖b‖_N²`. -/
theorem gnsInner_cauchy_schwarz (N : ℕ) (a b : FibAFAlg N) :
    (gnsInner N a b) ^ 2 ≤ gnsNormSq N a * gnsNormSq N b := by
  rcases eq_or_lt_of_le (gnsNormSq_nonneg N b) with hb0 | hbpos
  · have hb : b = 0 := (gnsNormSq_eq_zero_iff N b).mp hb0.symm
    subst hb
    rw [← hb0, mul_zero]
    unfold gnsInner afStar perronTrace
    simp
  · set t : ℝ := gnsInner N a b / gnsNormSq N b
    have hnonneg : 0 ≤ gnsNormSq N (a - t • b) := gnsNormSq_nonneg N (a - t • b)
    have hexp : gnsNormSq N (a - t • b) =
        gnsNormSq N a - 2 * t * gnsInner N a b + t ^ 2 * gnsNormSq N b := by
      unfold gnsNormSq
      rw [gnsInner_sub_left, gnsInner_sub_right, gnsInner_sub_right,
        gnsInner_smul_left, gnsInner_smul_right, gnsInner_smul_right, gnsInner_smul_left,
        gnsInner_symm N b a]
      ring
    rw [hexp] at hnonneg
    have hmul := mul_nonneg hnonneg hbpos.le
    have hrew : (gnsNormSq N a - 2 * t * gnsInner N a b + t ^ 2 * gnsNormSq N b) * gnsNormSq N b =
        gnsNormSq N a * gnsNormSq N b - (gnsInner N a b) ^ 2 := by
      unfold t
      have hne : gnsNormSq N b ≠ 0 := ne_of_gt hbpos
      field_simp [hne]
      ring
    linarith

lemma gnsNormSq_add_of_orth {N : ℕ} {a b : FibAFAlg N} (horth : gnsInner N a b = 0) :
    gnsNormSq N (a + b) = gnsNormSq N a + gnsNormSq N b := by
  unfold gnsNormSq
  rw [gnsInner_add_left, gnsInner_add_right, gnsInner_add_right, gnsInner_symm N b a, horth]
  ring

lemma gnsNormSq_smul (N : ℕ) (c : ℝ) (a : FibAFAlg N) :
    gnsNormSq N (c • a) = c ^ 2 * gnsNormSq N a := by
  unfold gnsNormSq
  rw [gnsInner_smul_left, gnsInner_smul_right]
  ring

/-!
## Part 5: Concrete Trace-Preserving Conditional Expectation `condExp N : A_{N+1} → A_N`
-/

/-- **Concrete Trace-Preserving Conditional Expectation** `E_N : A_{N+1} → A_N`:
    `E_N(B, C) = (φ⁻¹ · topLeftBlock B + φ⁻² · C, botRightBlock B)`. -/
noncomputable def condExp (N : ℕ) (b : FibAFAlg (N + 1)) : FibAFAlg N :=
  let B1 : Matrix (Fin (pathA N + pathB N)) (Fin (pathA N + pathB N)) ℝ := b.1
  let B2 : Matrix (Fin (pathA N)) (Fin (pathA N)) ℝ := b.2
  (phi⁻¹ • topLeftBlock B1 + (phi⁻¹ ^ 2) • B2, botRightBlock B1)

lemma condExp_add (N : ℕ) (a b : FibAFAlg (N + 1)) :
    condExp N (a + b) = condExp N a + condExp N b := by
  ext i j
  · change phi⁻¹ * (a.1 + b.1) (Fin.castAdd (pathB N) i) (Fin.castAdd (pathB N) j) +
      phi⁻¹ ^ 2 * (a.2 + b.2) i j =
      (phi⁻¹ * a.1 (Fin.castAdd (pathB N) i) (Fin.castAdd (pathB N) j) + phi⁻¹ ^ 2 * a.2 i j) +
      (phi⁻¹ * b.1 (Fin.castAdd (pathB N) i) (Fin.castAdd (pathB N) j) + phi⁻¹ ^ 2 * b.2 i j)
    simp only [Matrix.add_apply]; ring
  · simp [condExp, botRightBlock]

lemma condExp_sub (N : ℕ) (a b : FibAFAlg (N + 1)) :
    condExp N (a - b) = condExp N a - condExp N b := by
  ext i j
  · change phi⁻¹ * (a.1 - b.1) (Fin.castAdd (pathB N) i) (Fin.castAdd (pathB N) j) +
      phi⁻¹ ^ 2 * (a.2 - b.2) i j =
      (phi⁻¹ * a.1 (Fin.castAdd (pathB N) i) (Fin.castAdd (pathB N) j) + phi⁻¹ ^ 2 * a.2 i j) -
      (phi⁻¹ * b.1 (Fin.castAdd (pathB N) i) (Fin.castAdd (pathB N) j) + phi⁻¹ ^ 2 * b.2 i j)
    simp only [Matrix.sub_apply]; ring
  · simp [condExp, botRightBlock]

lemma condExp_smul (N : ℕ) (c : ℝ) (a : FibAFAlg (N + 1)) :
    condExp N (c • a) = c • condExp N a := by
  ext i j
  · change phi⁻¹ * (c • a.1) (Fin.castAdd (pathB N) i) (Fin.castAdd (pathB N) j) +
      phi⁻¹ ^ 2 * (c • a.2) i j =
      c * (phi⁻¹ * a.1 (Fin.castAdd (pathB N) i) (Fin.castAdd (pathB N) j) + phi⁻¹ ^ 2 * a.2 i j)
    simp only [Matrix.smul_apply, smul_eq_mul]; ring
  · simp [condExp, botRightBlock]

/-- **Exact Idempotent Retraction**: `E_N(ι_N(a)) = a` for all `N : ℕ` and `a ∈ A_N`. -/
theorem condExp_iota (N : ℕ) (a : FibAFAlg N) : condExp N (iota N a) = a := by
  ext i j
  · simp only [condExp, iota, topLeftBlock_blockDiag, Matrix.add_apply, Matrix.smul_apply,
      smul_eq_mul]
    calc phi⁻¹ * a.1 i j + phi⁻¹ ^ 2 * a.1 i j
        = (phi⁻¹ + phi⁻¹ ^ 2) * a.1 i j := by ring
      _ = 1 * a.1 i j := by rw [phi_inv_add_phi_inv_sq]
      _ = a.1 i j := one_mul _
  · simp [condExp, iota, botRightBlock_blockDiag]

/-- **Exact GNS Adjointness**: `⟨ι_N(a), b⟩_{N+1} = ⟨a, E_N(b)⟩_N` for all `N : ℕ`. -/
theorem condExp_adjoint (N : ℕ) (a : FibAFAlg N) (b : FibAFAlg (N + 1)) :
    gnsInner (N + 1) (iota N a) b = gnsInner N a (condExp N b) := by
  unfold gnsInner afStar iota condExp perronTrace
  dsimp only
  let B1 : Matrix (Fin (pathA N + pathB N)) (Fin (pathA N + pathB N)) ℝ := b.1
  let B2 : Matrix (Fin (pathA N)) (Fin (pathA N)) ℝ := b.2
  have htr : Matrix.trace ((blockDiag a.1 a.2)ᵀ * B1) =
      Matrix.trace (a.1ᵀ * topLeftBlock B1) + Matrix.trace (a.2ᵀ * botRightBlock B1) :=
    trace_blockDiag_transpose_mul a.1 a.2 B1
  change (phi⁻¹ ^ (N + 1) / (phi + 1)) *
      (phi * Matrix.trace ((blockDiag a.1 a.2)ᵀ * B1) +
       Matrix.trace (a.1ᵀ * B2)) =
    (phi⁻¹ ^ N / (phi + 1)) *
      (phi * Matrix.trace (a.1ᵀ * (phi⁻¹ • topLeftBlock B1 + phi⁻¹ ^ 2 • B2)) +
       Matrix.trace (a.2ᵀ * botRightBlock B1))
  rw [htr, Matrix.mul_add, Matrix.trace_add, Matrix.mul_smul, Matrix.mul_smul,
    Matrix.trace_smul, Matrix.trace_smul, smul_eq_mul, smul_eq_mul, pow_succ]
  have hne := phi_ne_zero
  field_simp [hne]
  ring

/-- **Exact Trace Preservation**: `τ_N(E_N(b)) = τ_{N+1}(b)` for all `N : ℕ`. -/
theorem perronTrace_condExp (N : ℕ) (b : FibAFAlg (N + 1)) :
    perronTrace N (condExp N b) = perronTrace (N + 1) b := by
  rw [← gnsInner_one_left N, ← condExp_adjoint N 1 b, iota_one N, gnsInner_one_left]

/-- **Exact `A_N`-Bimodule Property**:
    `E_N(ι_N(a) · b · ι_N(c)) = a · E_N(b) · c` for all `N : ℕ`. -/
theorem condExp_bimodule (N : ℕ) (a c : FibAFAlg N) (b : FibAFAlg (N + 1)) :
    condExp N (iota N a * b * iota N c) = a * condExp N b * c := by
  let B1 : Matrix (Fin (pathA N + pathB N)) (Fin (pathA N + pathB N)) ℝ := b.1
  let B2 : Matrix (Fin (pathA N)) (Fin (pathA N)) ℝ := b.2
  have htl : topLeftBlock (blockDiag a.1 a.2 * B1 * blockDiag c.1 c.2) =
      a.1 * topLeftBlock B1 * c.1 := topLeftBlock_mul_blockDiag a.1 c.1 a.2 c.2 B1
  have hbr : botRightBlock (blockDiag a.1 a.2 * B1 * blockDiag c.1 c.2) =
      a.2 * botRightBlock B1 * c.2 := botRightBlock_mul_blockDiag a.1 c.1 a.2 c.2 B1
  refine Prod.ext ?_ hbr
  change phi⁻¹ • topLeftBlock (blockDiag a.1 a.2 * B1 * blockDiag c.1 c.2) +
      phi⁻¹ ^ 2 • (a.1 * B2 * c.1) =
    a.1 * (phi⁻¹ • topLeftBlock B1 + phi⁻¹ ^ 2 • B2) * c.1
  rw [htl, Matrix.mul_add, Matrix.add_mul, Matrix.mul_smul, Matrix.smul_mul,
    Matrix.mul_smul, Matrix.smul_mul]

/-- **Exact Orthogonality of Archive Embedding & New-Detail Complement**:
    `⟨ι_N(a), b - ι_N(E_N(b))⟩_{N+1} = 0` for all `a ∈ A_N`, `b ∈ A_{N+1}`. -/
theorem gnsInner_orth_detail (N : ℕ) (a : FibAFAlg N) (b : FibAFAlg (N + 1)) :
    gnsInner (N + 1) (iota N a) (b - iota N (condExp N b)) = 0 := by
  rw [gnsInner_sub_right, condExp_adjoint, gnsInner_iota, sub_self]

/-!
## Part 6: Concrete Christensen–Ivan Inductive Dirac Operator `diracOp N`
-/

/-- **Concrete Christensen–Ivan Inductive Dirac Operator `D_N : A_N → A_N`** with golden
    eigenvalue ladder `λ_k = φ^k`:
    - `D_0(x) = x - τ_0(x) · 1_0`,
    - `D_{N+1}(x) = ι_N(D_N(E_N(x))) + φ^{N+1} · (x - ι_N(E_N(x)))`. -/
noncomputable def diracOp : (N : ℕ) → FibAFAlg N → FibAFAlg N
  | 0 => fun x => x - perronTrace 0 x • (1 : FibAFAlg 0)
  | N + 1 => fun x =>
      iota N (diracOp N (condExp N x)) +
      (phi ^ (N + 1)) • (x - iota N (condExp N x))

lemma diracOp_add (N : ℕ) (x y : FibAFAlg N) :
    diracOp N (x + y) = diracOp N x + diracOp N y := by
  induction N with
  | zero =>
    simp only [diracOp, perronTrace_add, add_smul]
    abel
  | succ k ih =>
    simp only [diracOp, condExp_add, ih, iota_add, smul_sub, smul_add]
    abel

lemma diracOp_smul (N : ℕ) (c : ℝ) (x : FibAFAlg N) :
    diracOp N (c • x) = c • diracOp N x := by
  induction N with
  | zero =>
    simp only [diracOp, perronTrace_smul, smul_sub, smul_smul]
  | succ k ih =>
    simp only [diracOp, condExp_smul, ih, iota_smul, smul_add, smul_sub, smul_smul]
    rw [mul_comm c (phi ^ (k + 1))]

/-- **Exact Inductive Dirac Intertwining for ALL `N : ℕ`**:
    `D_{N+1}(ι_N(x)) = ι_N(D_N(x))`. -/
theorem diracOp_intertwines_iota (N : ℕ) (x : FibAFAlg N) :
    diracOp (N + 1) (iota N x) = iota N (diracOp N x) := by
  simp [diracOp, condExp_iota]

/-- **Multi-Step Inductive Dirac Intertwining**: `D_{m+k}(ι_{m,m+k}(x)) = ι_{m,m+k}(D_m(x))`. -/
theorem diracOp_intertwines_iotaStep (m k : ℕ) (x : FibAFAlg m) :
    diracOp (m + k) (iotaStep m k x) = iotaStep m k (diracOp m x) := by
  induction k with
  | zero => rfl
  | succ k ih =>
    change diracOp ((m + k) + 1) (iota (m + k) (iotaStep m k x)) =
      iota (m + k) (iotaStep m k (diracOp m x))
    rw [diracOp_intertwines_iota, ih]

/-- **Vacuum Annihilation**: `D_N(1_N) = 0` for all `N : ℕ`. -/
theorem diracOp_one (N : ℕ) : diracOp N (1 : FibAFAlg N) = 0 := by
  induction N with
  | zero =>
    simp [diracOp, perronTrace_one]
  | succ k ih =>
    rw [← iota_one k, diracOp_intertwines_iota, ih]
    have h0 : iota k (0 : FibAFAlg k) = 0 := by
      have := iota_smul k 0 (0 : FibAFAlg k)
      simpa using this
    exact h0

/-- **Exact Formal Self-Adjointness for ALL `N : ℕ`**:
    `⟨D_N x, y⟩_N = ⟨x, D_N y⟩_N`. -/
theorem diracOp_selfAdjoint (N : ℕ) (x y : FibAFAlg N) :
    gnsInner N (diracOp N x) y = gnsInner N x (diracOp N y) := by
  induction N with
  | zero =>
    simp only [diracOp]
    rw [gnsInner_sub_left, gnsInner_sub_right, gnsInner_smul_left, gnsInner_smul_right,
      gnsInner_one_left, gnsInner_one_right]
    ring
  | succ k ih =>
    simp only [diracOp]
    rw [gnsInner_add_left, gnsInner_add_right, gnsInner_smul_left, gnsInner_smul_right]
    have h1 : gnsInner (k + 1) (iota k (diracOp k (condExp k x))) y =
        gnsInner (k + 1) x (iota k (diracOp k (condExp k y))) := by
      rw [condExp_adjoint, ih, gnsInner_symm k, ← condExp_adjoint, gnsInner_symm (k + 1)]
    have h2 : gnsInner (k + 1) (x - iota k (condExp k x)) y =
        gnsInner (k + 1) x (y - iota k (condExp k y)) := by
      rw [gnsInner_sub_left, gnsInner_sub_right, condExp_adjoint, gnsInner_symm k,
        ← condExp_adjoint, gnsInner_symm (k + 1) (iota k (condExp k y)) x]
    rw [h1, h2]

/-- **Exact Poincaré Spectral-Gap Lower Bound for ALL `N : ℕ`**:
    `‖x - τ_N(x) · 1_N‖_N² ≤ ‖D_N x‖_N²`. -/
theorem diracOp_poincare_bound (N : ℕ) (x : FibAFAlg N) :
    gnsNormSq N (x - perronTrace N x • (1 : FibAFAlg N)) ≤ gnsNormSq N (diracOp N x) := by
  induction N with
  | zero => exact le_rfl
  | succ k ih =>
    set p := iota k (condExp k x)
    set q := x - p
    have horth_D : gnsInner (k + 1) (iota k (diracOp k (condExp k x)))
        ((phi ^ (k + 1)) • q) = 0 := by
      rw [gnsInner_smul_right, gnsInner_orth_detail, mul_zero]
    have hD_pyth : gnsNormSq (k + 1) (diracOp (k + 1) x) =
        gnsNormSq k (diracOp k (condExp k x)) + (phi ^ (k + 1)) ^ 2 * gnsNormSq (k + 1) q := by
      change gnsNormSq (k + 1) (iota k (diracOp k (condExp k x)) + (phi ^ (k + 1)) • q) = _
      rw [gnsNormSq_add_of_orth horth_D, gnsNormSq_iota, gnsNormSq_smul]
    have hsplit : x - perronTrace (k + 1) x • (1 : FibAFAlg (k + 1)) =
        iota k (condExp k x - perronTrace k (condExp k x) • (1 : FibAFAlg k)) + q := by
      rw [iota_sub, iota_smul, iota_one, perronTrace_condExp]
      change x - perronTrace (k + 1) x • (1 : FibAFAlg (k + 1)) =
        p - perronTrace (k + 1) x • (1 : FibAFAlg (k + 1)) + (x - p)
      abel
    have horth_x : gnsInner (k + 1)
        (iota k (condExp k x - perronTrace k (condExp k x) • (1 : FibAFAlg k))) q = 0 :=
      gnsInner_orth_detail k _ x
    have hx_pyth : gnsNormSq (k + 1) (x - perronTrace (k + 1) x • (1 : FibAFAlg (k + 1))) =
        gnsNormSq k (condExp k x - perronTrace k (condExp k x) • (1 : FibAFAlg k)) +
        gnsNormSq (k + 1) q := by
      rw [hsplit, gnsNormSq_add_of_orth horth_x, gnsNormSq_iota]
    have hphi_ge_one : (1 : ℝ) ≤ (phi ^ (k + 1)) ^ 2 := by
      have h1 : (1 : ℝ) ≤ phi ^ (k + 1) := one_le_pow₀ phi_gt_one.le
      nlinarith
    have hq_nonneg : 0 ≤ gnsNormSq (k + 1) q := gnsNormSq_nonneg (k + 1) q
    have hstep1 := ih (condExp k x)
    have hstep2 : gnsNormSq (k + 1) q ≤ (phi ^ (k + 1)) ^ 2 * gnsNormSq (k + 1) q := by
      nlinarith
    linarith

/-- **Exact Kernel = Scalars ONLY (`ker(D_N) = ℝ · 1_N`)**:
    `D_N(x) = 0 ↔ x = τ_N(x) · 1_N` for every `N : ℕ`. -/
theorem diracOp_eq_zero_iff_scalar (N : ℕ) (x : FibAFAlg N) :
    diracOp N x = 0 ↔ x = perronTrace N x • (1 : FibAFAlg N) := by
  constructor
  · intro h
    have hnorm0 : gnsNormSq N (diracOp N x) = 0 := (gnsNormSq_eq_zero_iff N _).mpr h
    have hle := diracOp_poincare_bound N x
    have hge := gnsNormSq_nonneg N (x - perronTrace N x • (1 : FibAFAlg N))
    have hsub0 : x - perronTrace N x • (1 : FibAFAlg N) = 0 :=
      (gnsNormSq_eq_zero_iff N _).mp (le_antisymm (hle.trans_eq hnorm0) hge)
    exact sub_eq_zero.mp hsub0
  · rintro hx
    rw [hx, diracOp_smul, diracOp_one, smul_zero]

/-!
## Part 7: Explicit Constructive Shell Eigenvectors Occupying `{φ^k | k ≥ 1}`
-/

/-- Explicit nonzero off-diagonal matrix unit in the top-right `p_N × q_N` block of `A_{N+1}`:
    lies strictly in `H_N^⊥ = ker(E_N)` and is an exact eigenvector of `D_{N+1}` with eigenvalue
    `φ^{N+1}`. -/
def shellDetailVec (N : ℕ) : FibAFAlg (N + 1) :=
  (fun i j => if i.val = 0 ∧ j.val = pathA N then (1 : ℝ) else 0, 0)

theorem shellDetailVec_ne_zero (N : ℕ) : shellDetailVec N ≠ 0 := by
  intro h
  have hA : 0 < pathA N := pathA_pos N
  have hB : 0 < pathB N := pathB_pos N
  have hi0 : 0 < pathA (N + 1) := by change 0 < pathA N + pathB N; omega
  have hj0 : pathA N < pathA (N + 1) := by change pathA N < pathA N + pathB N; omega
  have h1 := congrArg (fun x : FibAFAlg (N + 1) => x.1 ⟨0, hi0⟩ ⟨pathA N, hj0⟩) h
  simp [shellDetailVec] at h1

theorem condExp_shellDetailVec (N : ℕ) : condExp N (shellDetailVec N) = 0 := by
  ext i j
  · have hj : j.val ≠ pathA N := ne_of_lt j.isLt
    change phi⁻¹ * (if i.val = 0 ∧ j.val = pathA N then (1 : ℝ) else 0) + phi⁻¹ ^ 2 * 0 = 0
    simp [hj]
  · have hA : pathA N ≠ 0 := Nat.ne_of_gt (pathA_pos N)
    change (if pathA N + i.val = 0 ∧ pathA N + j.val = pathA N then (1 : ℝ) else 0) = 0
    simp [hA]

/-- **Constructive Spectrum Occupation & Inductive Persistence**:
    For every `N : ℕ` and every refinement depth `k : ℕ`, `ι_{N+1, N+1+k}(shellDetailVec N)` is
    a nonzero exact eigenvector of `D_{N+1+k}` with eigenvalue `φ^{N+1}`. -/
theorem shellDetailVec_persists (N k : ℕ) :
    iotaStep (N + 1) k (shellDetailVec N) ≠ 0 ∧
    diracOp (N + 1 + k) (iotaStep (N + 1) k (shellDetailVec N)) =
      (phi ^ (N + 1)) • iotaStep (N + 1) k (shellDetailVec N) := by
  have heig0 : diracOp (N + 1) (shellDetailVec N) = (phi ^ (N + 1)) • shellDetailVec N := by
    have hD0 : diracOp N (0 : FibAFAlg N) = 0 := by
      simpa using diracOp_smul N 0 (0 : FibAFAlg N)
    have hi0 : iota N (0 : FibAFAlg N) = 0 := by
      simpa using iota_smul N 0 (0 : FibAFAlg N)
    simp [diracOp, condExp_shellDetailVec, hD0, hi0]
  refine ⟨?_, ?_⟩
  · intro h0
    apply shellDetailVec_ne_zero N
    have hi0 : iotaStep (N + 1) k 0 = 0 := by
      simpa using iotaStep_smul (N + 1) k 0 (0 : FibAFAlg (N + 1))
    exact iotaStep_injective (N + 1) k (h0.trans hi0.symm)
  · rw [diracOp_intertwines_iotaStep, heig0, iotaStep_smul]

/-!
## Part 8: Commutators, Resolution of Nonscalar Projection Obstruction & Finite Connes Metric
-/

/-- Algebraic Dirac commutator `[D_N, L_a](x) = D_N(a · x) - a · D_N(x)`. -/
noncomputable def diracComm (N : ℕ) (a x : FibAFAlg N) : FibAFAlg N :=
  diracOp N (a * x) - a * diracOp N x

lemma diracComm_at_one (N : ℕ) (a : FibAFAlg N) :
    diracComm N a 1 = diracOp N a := by
  simp [diracComm, diracOp_one]

/-- **Universal Zero-Commutator = Scalars Theorem**:
    At every stage `N : ℕ`, `[D_N, L_a] = 0` if and only if `a` is a scalar multiple of `1_N`. -/
theorem commutator_eq_zero_iff_scalar (N : ℕ) (a : FibAFAlg N) :
    (∀ x : FibAFAlg N, diracComm N a x = 0) ↔ a = perronTrace N a • (1 : FibAFAlg N) := by
  constructor
  · intro h
    have h1 := h 1
    rw [diracComm_at_one] at h1
    exact (diracOp_eq_zero_iff_scalar N a).mp h1
  · intro ha x
    rw [ha]
    unfold diracComm
    have hmul : (perronTrace N a • (1 : FibAFAlg N)) * x = perronTrace N a • x := by
      simp
    have hmul2 : (perronTrace N a • (1 : FibAFAlg N)) * diracOp N x =
        perronTrace N a • diracOp N x := by
      simp
    rw [hmul, hmul2, diracOp_smul, sub_self]

/-- **Universal Finite Connes Spectral Distance Bound for ALL `N : ℕ`**:
    For any two states on `A_N` represented by vectors `ξ₁, ξ₂ ∈ A_N` (`⟨ξᵢ, 1_N⟩_N = 1`) and any
    observable `a ∈ A_N` with Lip-seminorm `‖[D_N, L_a](1_N)‖_N ≤ 1`,
    `|⟨ξ₁, a⟩_N - ⟨ξ₂, a⟩_N| ≤ √(‖ξ₁ - ξ₂‖_N²)`. -/
theorem connes_distance_finite_bound (N : ℕ) (ξ₁ ξ₂ a : FibAFAlg N)
    (hξ₁ : gnsInner N ξ₁ 1 = 1) (hξ₂ : gnsInner N ξ₂ 1 = 1)
    (hlip : gnsNormSq N (diracComm N a 1) ≤ 1) :
    |gnsInner N ξ₁ a - gnsInner N ξ₂ a| ≤ Real.sqrt (gnsNormSq N (ξ₁ - ξ₂)) := by
  have hshift : gnsInner N ξ₁ a - gnsInner N ξ₂ a =
      gnsInner N (ξ₁ - ξ₂) (a - perronTrace N a • (1 : FibAFAlg N)) := by
    rw [gnsInner_sub_left, gnsInner_sub_right, gnsInner_sub_right,
      gnsInner_smul_right, gnsInner_smul_right, hξ₁, hξ₂]
    ring
  rw [hshift]
  have hcs := gnsInner_cauchy_schwarz N (ξ₁ - ξ₂) (a - perronTrace N a • (1 : FibAFAlg N))
  have hpoinc := diracOp_poincare_bound N a
  rw [diracComm_at_one] at hlip
  have ha_le : gnsNormSq N (a - perronTrace N a • (1 : FibAFAlg N)) ≤ 1 := hpoinc.trans hlip
  have hsq_le : (gnsInner N (ξ₁ - ξ₂) (a - perronTrace N a • (1 : FibAFAlg N))) ^ 2 ≤
      gnsNormSq N (ξ₁ - ξ₂) := by
    have hξ_nonneg := gnsNormSq_nonneg N (ξ₁ - ξ₂)
    nlinarith
  have habs_sq : |gnsInner N (ξ₁ - ξ₂) (a - perronTrace N a • (1 : FibAFAlg N))| ^ 2 ≤
      (Real.sqrt (gnsNormSq N (ξ₁ - ξ₂))) ^ 2 := by
    rw [sq_abs, Real.sq_sqrt (gnsNormSq_nonneg N (ξ₁ - ξ₂))]
    exact hsq_le
  nlinarith [abs_nonneg (gnsInner N (ξ₁ - ξ₂) (a - perronTrace N a • (1 : FibAFAlg N))),
    Real.sqrt_nonneg (gnsNormSq N (ξ₁ - ξ₂))]

/-!
## Part 9: Stage-0 Pure States, Naive Obstruction & Exact Connes Distance `φ^{3/2}`
-/

/-- Canonical index `0` in the 1-dimensional stage-0 blocks `Fin (pathA 0)` and `Fin (pathB 0)`. -/
def idx0A : Fin (pathA 0) := ⟨0, by decide⟩
def idx0B : Fin (pathB 0) := ⟨0, by decide⟩

/-- The two pure character states on `A_0 = M_1(ℝ) × M_1(ℝ) ≅ ℝ × ℝ`. -/
def stateA (a : FibAFAlg 0) : ℝ := a.1 idx0A idx0A
def stateB (a : FibAFAlg 0) : ℝ := a.2 idx0B idx0B

/-- The nonscalar initial projection `e_0 = (1, 0) ∈ A_0` cited in
    `D0-INDUCTIVE-SPECTRAL-TRIPLE-OWNER-001`. -/
def nonscalarProj0 : FibAFAlg 0 := (1, 0)

/-- **Naive-Dirac Obstruction (`D0-INDUCTIVE-SPECTRAL-TRIPLE-OWNER-001`)**:
    With the naive `D_naive = 0` on `A_0`, every scalar multiple `M • e_0` has identically zero
    commutator `[D_naive, L_{M • e_0}] = 0` while `|ω_A(M • e_0) - ω_B(M • e_0)| = |M|`, forcing
    infinite Connes distance between `ω_A` and `ω_B`. -/
theorem naive_dirac_infinite_connes_distance (M : ℝ) :
    let D_naive : FibAFAlg 0 → FibAFAlg 0 := fun _ => 0
    (∀ x, D_naive ((M • nonscalarProj0) * x) - (M • nonscalarProj0) * D_naive x = 0) ∧
    |stateA (M • nonscalarProj0) - stateB (M • nonscalarProj0)| = |M| := by
  refine ⟨fun x => by simp, ?_⟩
  simp [stateA, stateB, nonscalarProj0]

/-- **Exact Formula for `‖[D_0, L_a](1_0)‖_0² = (ω_A(a) - ω_B(a))² · φ⁻³`**:
    On `A_0`, the Christensen–Ivan Dirac commutator norm squared equals `(x - y)² / φ³` exactly. -/
theorem stage0_commutator_normSq_exact (a : FibAFAlg 0) :
    gnsNormSq 0 (diracComm 0 a 1) = (stateA a - stateB a) ^ 2 * (phi⁻¹) ^ 3 := by
  rw [diracComm_at_one]
  unfold diracOp gnsNormSq gnsInner afStar perronTrace stateA stateB
  have htr1 : ∀ M : Matrix (Fin (pathA 0)) (Fin (pathA 0)) ℝ, Matrix.trace M = M idx0A idx0A := by
    intro M
    let M' : Matrix (Fin 1) (Fin 1) ℝ := M
    change Matrix.trace M' = M' 0 0
    simp [Matrix.trace, Matrix.diag]
  have htr2 : ∀ M : Matrix (Fin (pathB 0)) (Fin (pathB 0)) ℝ, Matrix.trace M = M idx0B idx0B := by
    intro M
    let M' : Matrix (Fin 1) (Fin 1) ℝ := M
    change Matrix.trace M' = M' 0 0
    simp [Matrix.trace, Matrix.diag]
  have hmul1 : ∀ M : Matrix (Fin (pathA 0)) (Fin (pathA 0)) ℝ,
      (Mᵀ * M) idx0A idx0A = (M idx0A idx0A) ^ 2 := by
    intro M
    let M' : Matrix (Fin 1) (Fin 1) ℝ := M
    change (M'ᵀ * M') 0 0 = (M' 0 0) ^ 2
    simp [Matrix.mul_apply, sq]
  have hmul2 : ∀ M : Matrix (Fin (pathB 0)) (Fin (pathB 0)) ℝ,
      (Mᵀ * M) idx0B idx0B = (M idx0B idx0B) ^ 2 := by
    intro M
    let M' : Matrix (Fin 1) (Fin 1) ℝ := M
    change (M'ᵀ * M') 0 0 = (M' 0 0) ^ 2
    simp [Matrix.mul_apply, sq]
  have hone1 : (1 : FibAFAlg 0).1 idx0A idx0A = 1 := by simp
  have hone2 : (1 : FibAFAlg 0).2 idx0B idx0B = 1 := by simp
  simp only [Prod.fst_mul, Prod.snd_mul, htr1, htr2, hmul1, hmul2, pow_zero, one_div,
    Prod.fst_sub, Prod.snd_sub, Prod.smul_fst, Prod.smul_snd, Matrix.sub_apply, Matrix.smul_apply,
    hone1, hone2, smul_eq_mul, mul_one]
  have hne := phi_ne_zero
  have hadd : phi + 1 ≠ 0 := ne_of_gt phi_add_one_pos
  have hsq := phi_sq
  have hphi4 : (phi + 1) ^ 2 = phi ^ 4 := by
    calc (phi + 1) ^ 2 = (phi ^ 2) ^ 2 := by rw [← hsq]
      _ = phi ^ 4 := by ring
  field_simp [hne, hadd]
  linear_combination -(phi + 1) * (a.1 idx0A idx0A - a.2 idx0B idx0B) ^ 2 * hphi4

/-- **Resolution of the Nonscalar Initial Projection Obstruction**:
    For the nonscalar projection `e_0 = (1, 0) ∈ A_0`, `‖[D_0, L_{e_0}](1_0)‖_0² = φ⁻³ > 0`. -/
theorem nonscalar_proj_commutator_normSq :
    gnsNormSq 0 (diracComm 0 nonscalarProj0 1) = (phi⁻¹) ^ 3 ∧
    0 < gnsNormSq 0 (diracComm 0 nonscalarProj0 1) := by
  have h := stage0_commutator_normSq_exact nonscalarProj0
  have hval : stateA nonscalarProj0 - stateB nonscalarProj0 = 1 := by
    simp [stateA, stateB, nonscalarProj0]
  rw [hval, one_pow, one_mul] at h
  exact ⟨h, h.symm ▸ pow_pos phi_inv_pos 3⟩

/-- **Exact Closed-Form Connes Spectral Distance `d_{D_0}(ω_A, ω_B) = φ^{3/2}`**:
    1. Every `a ∈ A_0` with `‖[D_0, L_a](1_0)‖_0 ≤ 1` satisfies `|ω_A(a) - ω_B(a)| ≤ √(φ³)`;
    2. The witness `a_* = (√(φ³), 0) ∈ A_0` satisfies `‖[D_0, L_{a_*}](1_0)‖_0² = 1` and
       `|ω_A(a_*) - ω_B(a_*)| = √(φ³)`. -/
theorem connes_distance_stage0_exact :
    (∀ a : FibAFAlg 0, gnsNormSq 0 (diracComm 0 a 1) ≤ 1 →
      |stateA a - stateB a| ≤ Real.sqrt (phi ^ 3)) ∧
    (∃ a : FibAFAlg 0, gnsNormSq 0 (diracComm 0 a 1) = 1 ∧
      |stateA a - stateB a| = Real.sqrt (phi ^ 3)) := by
  constructor
  · intro a hlip
    rw [stage0_commutator_normSq_exact] at hlip
    have hphi3_pos : 0 < phi ^ 3 := pow_pos phi_pos 3
    have hsq : (stateA a - stateB a) ^ 2 ≤ phi ^ 3 := by
      have hmul := mul_le_mul_of_nonneg_right hlip hphi3_pos.le
      rw [mul_assoc, ← mul_pow, inv_mul_cancel₀ phi_ne_zero, one_pow, mul_one, one_mul] at hmul
      exact hmul
    have habs_sq : |stateA a - stateB a| ^ 2 ≤ (Real.sqrt (phi ^ 3)) ^ 2 := by
      rw [sq_abs, Real.sq_sqrt hphi3_pos.le]
      exact hsq
    nlinarith [abs_nonneg (stateA a - stateB a), Real.sqrt_nonneg (phi ^ 3)]
  · refine ⟨(Real.sqrt (phi ^ 3) • nonscalarProj0), ?_, ?_⟩
    · rw [stage0_commutator_normSq_exact]
      have hval : stateA (Real.sqrt (phi ^ 3) • nonscalarProj0) -
          stateB (Real.sqrt (phi ^ 3) • nonscalarProj0) = Real.sqrt (phi ^ 3) := by
        simp [stateA, stateB, nonscalarProj0]
      rw [hval, Real.sq_sqrt (pow_pos phi_pos 3).le, ← mul_pow,
        mul_inv_cancel₀ phi_ne_zero, one_pow]
    · have hval : stateA (Real.sqrt (phi ^ 3) • nonscalarProj0) -
          stateB (Real.sqrt (phi ^ 3) • nonscalarProj0) = Real.sqrt (phi ^ 3) := by
        simp [stateA, stateB, nonscalarProj0]
      rw [hval, abs_of_nonneg (Real.sqrt_nonneg _)]

end D0.Spectral.FibonacciAFInductiveSpectralTriple
