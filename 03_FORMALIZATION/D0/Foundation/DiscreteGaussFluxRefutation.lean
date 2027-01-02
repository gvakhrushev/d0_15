import Mathlib.Data.Finset.Card
import Mathlib.Data.Int.Basic
import Mathlib.Tactic
import D0.Condensed.TwoVerifierDeliveryBudgetReductio

/-!
# Discrete Gauss–Ostrogradsky Divergence & Non-Axiomatic Refutation of `4xy + x²`

Directly resolves the peer-review objection to `PhysicalExchangeNecessity.lean` (where
`DiscreteClockTransducer` postulated `|normResidual| = scale · |traceAt|` as a structure field
and `stage4xyPlusX2` manually hardcoded `excluded = Finset.univ`):

1. **Concrete 5-Point Discrete Laplacian `lap5` (No Axiomatic Transducer)**:
   - Evaluates the exact finite-difference Laplacian
     `(Δ_h u)(i, j) = (u(i+1,j) + u(i-1,j) + u(i,j+1) + u(i,j-1) - 4 u(i,j)) / h²`
     directly on the concrete polynomial fields `u_4xy(x, y) = 4xy` and
     `u_4xy_x2(x, y) = 4xy + x²`, proving identically `lap5 (u_4xy h) h i j = 0` and
     `lap5 (u_4xy_x2 h) h i j = 2` for all `h ≠ 0` and all lattice sites `(i, j) : ℤ × ℤ`.

2. **Exact 2D Discrete Gauss–Ostrogradsky (Divergence) Theorem (`discrete_gauss_divergence_2d`)**:
   - Proves by exact 1D telescoping on `Fin N × Fin N` that for **every** scalar field
     `u : ℤ → ℤ → ℝ`, every `h ≠ 0`, and every `N : ℕ`:
       `∑_{i, j : Fin N} lap5 u h i j = boxBoundaryFlux u h N`,
     where `boxBoundaryFlux` is the exact sum of the `4 N` outward normal finite differences
     on the four boundary sides of the `N × N` box.
   - Immediately yields `boxBoundaryFlux (u_4xy h) h N = 0` and
     `boxBoundaryFlux (u_4xy_x2 h) h N = 2 N²`.

3. **Computed (Non-Manual) Violation Set & Exact Reproducibility Dichotomy**:
   - Constructs a single unified `computedFieldDeliveryStage u h τ N : TwoPassDeliveryStage`
     whose excluded set is **computed** by filtering `Fin (max N 1) × Fin (max N 1)` against
     `τ < |lap5 u h i j|` (never hardcoded as `Finset.univ`!).
   - Proves `AsymptoticTwoVerifierReproducibility` **holds** for the vacuum profile `4xy`
     (for any `τ > 0`, `computedViolations = ∅`), and **fails** (`¬ AsymptoticTwoVerifierReproducibility`)
     for the non-vacuum profile `4xy + x²` (for any `τ < 2`, `computedViolations.card = N²`,
     derived from `lap5_4xy_x2_eq_two` and `volume_scale_exclusion_refutes_reproducibility`).

4. **Purely Boundary-Flux Pigeonhole & Finite-Clock Capacity Obstruction (Zero Interior Probing)**:
   - Even if a verifier inspects **only** the `4 N` boundary edges of `Ω_N`, the Discrete
     Divergence Theorem forces:
     - `boundary_max_flux_forced_for_4xy_x2`: at least one boundary edge carries normal flux
       `≥ N / 2` (unbounded as `N → ∞`);
     - `boundary_violation_count_lower_bound`: for any per-edge tolerance `τ ≥ 0` and finite
       clock cap `M > 0`, the computed set of boundary edges exceeding `τ` satisfies
       `violatingBoundaryEdges.card * M + 4 N * τ ≥ 2 N²`;
     - `finite_clock_boundary_capacity_obstruction`: no fixed finite per-edge clock bound `M`
       can represent the boundary flux of `4xy + x²` on grids with `N > 2 M`.

Epistemic boundary: `GR_closed=false`.
Zero `sorry`, zero custom `axiom`, zero `native_decide`.
-/

namespace D0.Foundation.DiscreteGaussFluxRefutation

open Finset
open D0.Condensed.TwoVerifierDeliveryBudgetReductio

noncomputable section

/-! ## Part 1: Concrete 5-Point Discrete Laplacian & Exact `4xy` vs `4xy + x²` Evaluation -/

/-- Exact 5-point discrete Laplacian `(Δ_h u)(i, j)` on `ℤ × ℤ` with grid spacing `h`. -/
def lap5 (u : ℤ → ℤ → ℝ) (h : ℝ) (i j : ℤ) : ℝ :=
  (u (i + 1) j + u (i - 1) j + u i (j + 1) + u i (j - 1) - 4 * u i j) / h ^ 2

/-- Concrete vacuum harmonic profile `u(x, y) = 4 x y` sampled at `(i h, j h)`. -/
def field4xy (h : ℝ) (i j : ℤ) : ℝ :=
  4 * ((i : ℝ) * h) * ((j : ℝ) * h)

/-- Concrete non-vacuum profile `u(x, y) = 4 x y + x²` sampled at `(i h, j h)`. -/
def field4xyPlusX2 (h : ℝ) (i j : ℤ) : ℝ :=
  4 * ((i : ℝ) * h) * ((j : ℝ) * h) + ((i : ℝ) * h) ^ 2

/-- Exact discrete Laplacian of `4xy` is identically `0` at every lattice site. -/
theorem lap5_4xy_eq_zero {h : ℝ} (hh : h ≠ 0) (i j : ℤ) :
    lap5 (field4xy h) h i j = 0 := by
  unfold lap5 field4xy
  push_cast
  have hh2 : h ^ 2 ≠ 0 := pow_ne_zero 2 hh
  field_simp [hh2]
  ring

/-- Exact discrete Laplacian of `4xy + x²` is identically `2` at every lattice site. -/
theorem lap5_4xy_x2_eq_two {h : ℝ} (hh : h ≠ 0) (i j : ℤ) :
    lap5 (field4xyPlusX2 h) h i j = 2 := by
  unfold lap5 field4xyPlusX2
  push_cast
  have hh2 : h ^ 2 ≠ 0 := pow_ne_zero 2 hh
  field_simp [hh2]
  ring

/-! ## Part 2: Exact 2D Discrete Gauss–Ostrogradsky Divergence Theorem -/

/-- 1D finite telescoping sum on `Fin N`: `∑_{k : Fin N} (f (k + 1) - f k) = f N - f 0`. -/
private lemma sum_fin_telescope (f : ℤ → ℝ) (N : ℕ) :
    ∑ k : Fin N, (f ((k.val : ℤ) + 1) - f (k.val : ℤ)) = f (N : ℤ) - f 0 := by
  induction N with
  | zero => simp
  | succ n ih =>
    rw [Fin.sum_univ_castSucc, ih]
    simp only [Fin.val_castSucc, Fin.val_last, Nat.cast_succ]
    ring

/-- 1D discrete second-difference telescoping:
    `∑_{k : Fin N} (f(k+1) + f(k-1) - 2 f(k)) = (f(N) - f(N-1)) - (f(0) - f(-1))`. -/
private lemma sum_fin_second_diff (f : ℤ → ℝ) (N : ℕ) :
    ∑ k : Fin N, (f ((k.val : ℤ) + 1) + f ((k.val : ℤ) - 1) - 2 * f (k.val : ℤ)) =
      (f (N : ℤ) - f ((N : ℤ) - 1)) - (f 0 - f (-1)) := by
  have hrew : ∀ k : Fin N,
      f ((k.val : ℤ) + 1) + f ((k.val : ℤ) - 1) - 2 * f (k.val : ℤ) =
        (f ((k.val : ℤ) + 1) - f (k.val : ℤ)) - (f (k.val : ℤ) - f ((k.val : ℤ) - 1)) := by
    intro k; ring
  simp_rw [hrew]
  let g : ℤ → ℝ := fun m => f m - f (m - 1)
  have hg : ∀ k : Fin N,
      (f ((k.val : ℤ) + 1) - f (k.val : ℤ)) - (f (k.val : ℤ) - f ((k.val : ℤ) - 1)) =
        g ((k.val : ℤ) + 1) - g (k.val : ℤ) := by
    intro k; dsimp only [g]; ring_nf
  simp_rw [hg]
  rw [sum_fin_telescope g N]
  dsimp only [g]
  ring_nf

/-- Outward normal finite-difference flux across each of the `4 N` boundary edges of `Fin N × Fin N`:
    - `0`: right edge `(N - 1 → N, j)`
    - `1`: left edge `(0 → -1, j)`
    - `2`: top edge `(i, N - 1 → N)`
    - `3`: bottom edge `(i, 0 → -1)`. -/
def boundaryEdgeFlux (u : ℤ → ℤ → ℝ) (h : ℝ) (N : ℕ) (e : Fin 4 × Fin N) : ℝ :=
  match e.1 with
  | ⟨0, _⟩ => (u (N : ℤ) (e.2.val : ℤ) - u ((N : ℤ) - 1) (e.2.val : ℤ)) / h ^ 2
  | ⟨1, _⟩ => (u (-1) (e.2.val : ℤ) - u 0 (e.2.val : ℤ)) / h ^ 2
  | ⟨2, _⟩ => (u (e.2.val : ℤ) (N : ℤ) - u (e.2.val : ℤ) ((N : ℤ) - 1)) / h ^ 2
  | ⟨3, _⟩ => (u (e.2.val : ℤ) (-1) - u (e.2.val : ℤ) 0) / h ^ 2

/-- Total outward boundary flux of `u` across the `4 N` edges of `Fin N × Fin N`. -/
def boxBoundaryFlux (u : ℤ → ℤ → ℝ) (h : ℝ) (N : ℕ) : ℝ :=
  ∑ e : Fin 4 × Fin N, boundaryEdgeFlux u h N e

/-- **Exact 2D Discrete Gauss–Ostrogradsky (Divergence) Theorem**:
    For **every** scalar field `u : ℤ → ℤ → ℝ`, every `h ≠ 0`, and every `N : ℕ`,
    the bulk sum of the 5-point discrete Laplacian over `Fin N × Fin N` equals the exact
    sum of the `4 N` outward normal boundary fluxes `boxBoundaryFlux u h N`. -/
theorem discrete_gauss_divergence_2d (u : ℤ → ℤ → ℝ) (h : ℝ) (N : ℕ) :
    ∑ p : Fin N × Fin N, lap5 u h (p.1.val : ℤ) (p.2.val : ℤ) = boxBoundaryFlux u h N := by
  rw [Fintype.sum_prod_type]
  have hsplit : ∀ (i j : Fin N),
      lap5 u h (i.val : ℤ) (j.val : ℤ) =
        (u ((i.val : ℤ) + 1) (j.val : ℤ) + u ((i.val : ℤ) - 1) (j.val : ℤ) -
          2 * u (i.val : ℤ) (j.val : ℤ)) / h ^ 2 +
        (u (i.val : ℤ) ((j.val : ℤ) + 1) + u (i.val : ℤ) ((j.val : ℤ) - 1) -
          2 * u (i.val : ℤ) (j.val : ℤ)) / h ^ 2 := by
    intro i j; unfold lap5; ring
  simp_rw [hsplit, Finset.sum_add_distrib]
  have hx : (∑ i : Fin N, ∑ j : Fin N,
        (u ((i.val : ℤ) + 1) (j.val : ℤ) + u ((i.val : ℤ) - 1) (j.val : ℤ) -
          2 * u (i.val : ℤ) (j.val : ℤ)) / h ^ 2) =
      (∑ j : Fin N, (u (N : ℤ) (j.val : ℤ) - u ((N : ℤ) - 1) (j.val : ℤ)) / h ^ 2) +
      (∑ j : Fin N, (u (-1) (j.val : ℤ) - u 0 (j.val : ℤ)) / h ^ 2) := by
    rw [Finset.sum_comm]
    rw [← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun j _ => ?_
    rw [← Finset.sum_div, sum_fin_second_diff (fun m => u m (j.val : ℤ)) N]
    ring
  have hy : (∑ i : Fin N, ∑ j : Fin N,
        (u (i.val : ℤ) ((j.val : ℤ) + 1) + u (i.val : ℤ) ((j.val : ℤ) - 1) -
          2 * u (i.val : ℤ) (j.val : ℤ)) / h ^ 2) =
      (∑ i : Fin N, (u (i.val : ℤ) (N : ℤ) - u (i.val : ℤ) ((N : ℤ) - 1)) / h ^ 2) +
      (∑ i : Fin N, (u (i.val : ℤ) (-1) - u (i.val : ℤ) 0) / h ^ 2) := by
    rw [← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [← Finset.sum_div, sum_fin_second_diff (fun m => u (i.val : ℤ) m) N]
    ring
  rw [hx, hy]
  unfold boxBoundaryFlux
  rw [Fintype.sum_prod_type, Fin.sum_univ_four]
  simp only [boundaryEdgeFlux, Fin.isValue]
  ring

theorem boxBoundaryFlux_4xy {h : ℝ} (hh : h ≠ 0) (N : ℕ) :
    boxBoundaryFlux (field4xy h) h N = 0 := by
  rw [← discrete_gauss_divergence_2d]
  refine Finset.sum_eq_zero fun p _ => lap5_4xy_eq_zero hh _ _

theorem boxBoundaryFlux_4xy_x2 {h : ℝ} (hh : h ≠ 0) (N : ℕ) :
    boxBoundaryFlux (field4xyPlusX2 h) h N = 2 * (N : ℝ) ^ 2 := by
  rw [← discrete_gauss_divergence_2d]
  have hconst : ∀ p : Fin N × Fin N,
      lap5 (field4xyPlusX2 h) h (p.1.val : ℤ) (p.2.val : ℤ) = 2 :=
    fun p => lap5_4xy_x2_eq_two hh _ _
  simp_rw [hconst]
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_prod, Fintype.card_fin,
    nsmul_eq_mul, Nat.cast_mul]
  ring

/-! ## Part 3: Computed (Non-Manual) Violation Set & Reproducibility Dichotomy -/

/-- The **computed** set of lattice sites in `Fin N × Fin N` where `|Δ_h u| > τ`
    (never hardcoded as `Finset.univ`!). -/
def computedViolations (u : ℤ → ℤ → ℝ) (h τ : ℝ) (N : ℕ) : Finset (Fin N × Fin N) :=
  Finset.univ.filter (fun p : Fin N × Fin N => τ < |lap5 u h (p.1.val : ℤ) (p.2.val : ℤ)|)

/-- Unified two-pass delivery stage driven purely by the **computed** harmonicity violation
    set `computedViolations u h τ (max N 1)` with bulk volume gain `(max N 1)²`. -/
def computedFieldDeliveryStage (u : ℤ → ℤ → ℝ) (h τ : ℝ) (N : ℕ) : TwoPassDeliveryStage where
  I := Fin (max N 1) × Fin (max N 1)
  excluded := computedViolations u h τ (max N 1)
  written := fun _ => true
  mark := fun _ => true
  gain := ((max N 1 : ℕ) : ℝ) ^ 2
  hgain_pos := pow_pos (Nat.cast_pos.mpr (lt_of_lt_of_le Nat.zero_lt_one (le_max_right N 1))) 2

/-- For the vacuum profile `4xy`, `computedViolations` is empty for every `τ > 0`. -/
theorem computedViolations_4xy_empty {h τ : ℝ} (hh : h ≠ 0) (hτ : 0 < τ) (N : ℕ) :
    computedViolations (field4xy h) h τ N = ∅ := by
  ext p
  simp only [computedViolations, Finset.mem_filter, Finset.mem_univ, true_and,
    Finset.notMem_empty, iff_false, not_lt]
  rw [lap5_4xy_eq_zero hh, abs_zero]
  exact le_of_lt hτ

/-- For the non-vacuum profile `4xy + x²`, `computedViolations` is **proved** to equal
    all `N²` sites for every tolerance `τ < 2`. -/
theorem computedViolations_4xy_x2_card {h τ : ℝ} (hh : h ≠ 0) (hτ : τ < 2) (N : ℕ) :
    (computedViolations (field4xyPlusX2 h) h τ N).card = N ^ 2 := by
  have hall : computedViolations (field4xyPlusX2 h) h τ N = Finset.univ := by
    ext p
    simp only [computedViolations, Finset.mem_filter, Finset.mem_univ, true_and, iff_true]
    rw [lap5_4xy_x2_eq_two hh, abs_of_pos (by norm_num : (0 : ℝ) < 2)]
    exact hτ
  rw [hall, Finset.card_univ, Fintype.card_prod, Fintype.card_fin]
  ring

/-- **Non-Axiomatic Reproducibility Dichotomy (`4xy` PASS vs. `4xy + x²` REFUTED)**:
    With zero axiomatic transducer fields and zero manual `excluded = Finset.univ`,
    the single computed interface `computedFieldDeliveryStage`:
    1. **Accepts** the vacuum profile `4xy` (`AsymptoticTwoVerifierReproducibility` holds for all `τ > 0`).
    2. **Refutes** the non-vacuum profile `4xy + x²` (`¬ AsymptoticTwoVerifierReproducibility`
       for all `τ < 2`). -/
theorem nonaxiomatic_4xy_vs_4xy_x2_dichotomy {h τ : ℝ} (hh : h ≠ 0) (hτ0 : 0 < τ) (hτ2 : τ < 2) :
    AsymptoticTwoVerifierReproducibility (computedFieldDeliveryStage (field4xy h) h τ) ∧
    ¬ AsymptoticTwoVerifierReproducibility (computedFieldDeliveryStage (field4xyPlusX2 h) h τ) := by
  constructor
  · rw [two_verifier_reproducibility_iff_budget_decay]
    intro ε hε
    refine ⟨1, fun N _ _ => ?_⟩
    change ((computedViolations (field4xy h) h τ (max N 1)).card : ℝ) /
      (((max N 1 : ℕ) : ℝ) ^ 2) < ε
    rw [computedViolations_4xy_empty hh hτ0, Finset.card_empty, Nat.cast_zero, zero_div]
    exact hε
  · refine volume_scale_exclusion_refutes_reproducibility
      (computedFieldDeliveryStage (field4xyPlusX2 h) h τ) (c₀ := 1) one_pos fun N _ => ?_
    change 1 * (((max N 1 : ℕ) : ℝ) ^ 2) ≤
      ((computedViolations (field4xyPlusX2 h) h τ (max N 1)).card : ℝ)
    rw [computedViolations_4xy_x2_card hh hτ2]
    push_cast
    linarith

/-! ## Part 4: Purely Boundary-Flux Pigeonhole & Finite-Clock Capacity Obstruction -/

/-- **Purely Boundary-Flux Pigeonhole Lower Bound (Zero Interior Probing)**:
    On any `N × N` box (`N ≥ 1`), the Discrete Divergence Theorem forces at least one of the
    `4 N` boundary edges of `4xy + x²` to carry outward normal flux `≥ N / 2`. -/
theorem boundary_max_flux_forced_for_4xy_x2 {h : ℝ} (hh : h ≠ 0) {N : ℕ} (hN : 0 < N) :
    ∃ e : Fin 4 × Fin N, (N : ℝ) / 2 ≤ boundaryEdgeFlux (field4xyPlusX2 h) h N e := by
  by_contra hall
  push Not at hall
  have hsum_lt : boxBoundaryFlux (field4xyPlusX2 h) h N <
      ∑ _e : Fin 4 × Fin N, ((N : ℝ) / 2) := by
    unfold boxBoundaryFlux
    have hne : (Finset.univ : Finset (Fin 4 × Fin N)).Nonempty :=
      ⟨(0, ⟨0, hN⟩), Finset.mem_univ _⟩
    exact Finset.sum_lt_sum_of_nonempty hne fun e _ => hall e
  rw [boxBoundaryFlux_4xy_x2 hh N] at hsum_lt
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_prod, Fintype.card_fin,
    nsmul_eq_mul, Nat.cast_mul, Nat.cast_ofNat] at hsum_lt
  linarith

/-- Computed set of boundary edges where `|boundaryEdgeFlux u h N e| > τ`. -/
def violatingBoundaryEdges (u : ℤ → ℤ → ℝ) (h τ : ℝ) (N : ℕ) : Finset (Fin 4 × Fin N) :=
  Finset.univ.filter (fun e : Fin 4 × Fin N => τ < |boundaryEdgeFlux u h N e|)

/-- **Forced Boundary Violation Count Lower Bound**:
    If every boundary edge flux of `4xy + x²` is bounded in magnitude by a finite clock cap `M > 0`,
    then for any edge tolerance `τ ≥ 0`, the computed set of boundary edges violating `|flux| ≤ τ`
    MUST satisfy `violatingBoundaryEdges.card * M + 4 N * τ ≥ 2 N²`. -/
theorem boundary_violation_count_lower_bound {h τ M : ℝ} (hh : h ≠ 0) (hτ : 0 ≤ τ)
    (N : ℕ) (hcap : ∀ e : Fin 4 × Fin N, |boundaryEdgeFlux (field4xyPlusX2 h) h N e| ≤ M) :
    2 * (N : ℝ) ^ 2 ≤
      ((violatingBoundaryEdges (field4xyPlusX2 h) h τ N).card : ℝ) * M + 4 * (N : ℝ) * τ := by
  have hflux := boxBoundaryFlux_4xy_x2 hh N
  have hle_abs : 2 * (N : ℝ) ^ 2 ≤
      ∑ e : Fin 4 × Fin N, |boundaryEdgeFlux (field4xyPlusX2 h) h N e| := by
    rw [← hflux]
    unfold boxBoundaryFlux
    exact Finset.sum_le_sum fun e _ => le_abs_self _
  have hsplit : ∑ e : Fin 4 × Fin N, |boundaryEdgeFlux (field4xyPlusX2 h) h N e| ≤
      ∑ e : Fin 4 × Fin N,
        ((if τ < |boundaryEdgeFlux (field4xyPlusX2 h) h N e| then M else 0) + τ) := by
    refine Finset.sum_le_sum fun e _ => ?_
    split_ifs with hgt
    · linarith [hcap e]
    · push Not at hgt; linarith
  have heval : (∑ e : Fin 4 × Fin N,
        ((if τ < |boundaryEdgeFlux (field4xyPlusX2 h) h N e| then M else 0) + τ)) =
      ((violatingBoundaryEdges (field4xyPlusX2 h) h τ N).card : ℝ) * M + 4 * (N : ℝ) * τ := by
    rw [Finset.sum_add_distrib]
    have h1 : (∑ e : Fin 4 × Fin N,
        if τ < |boundaryEdgeFlux (field4xyPlusX2 h) h N e| then M else 0) =
        ((violatingBoundaryEdges (field4xyPlusX2 h) h τ N).card : ℝ) * M := by
      rw [Finset.sum_ite, Finset.sum_const_zero, add_zero, Finset.sum_const, nsmul_eq_mul]
      rfl
    have h2 : (∑ _e : Fin 4 × Fin N, τ) = 4 * (N : ℝ) * τ := by
      simp only [Finset.sum_const, Finset.card_univ, Fintype.card_prod, Fintype.card_fin,
        nsmul_eq_mul, Nat.cast_mul, Nat.cast_ofNat]
      ring
    rw [h1, h2]
  linarith

/-- **Finite-Clock Boundary Capacity Obstruction**:
    No fixed finite per-edge clock cap `M` can even represent the boundary flux of `4xy + x²`
    on any `N × N` grid with `N > 2 M` (since `4 N · M < 2 N² = boxBoundaryFlux`). -/
theorem finite_clock_boundary_capacity_obstruction {h M : ℝ} (hh : h ≠ 0) {N : ℕ}
    (hN : 2 * M < (N : ℝ)) (hNpos : 0 < N) :
    ¬ (∀ e : Fin 4 × Fin N, |boundaryEdgeFlux (field4xyPlusX2 h) h N e| ≤ M) := by
  intro hcap
  have hle := boundary_violation_count_lower_bound hh le_rfl N hcap
  have hcard_le : ((violatingBoundaryEdges (field4xyPlusX2 h) h 0 N).card : ℝ) ≤ 4 * (N : ℝ) := by
    have hc : (violatingBoundaryEdges (field4xyPlusX2 h) h 0 N).card ≤
        (Finset.univ : Finset (Fin 4 × Fin N)).card := Finset.card_filter_le _ _
    simp only [Finset.card_univ, Fintype.card_prod, Fintype.card_fin] at hc
    exact_mod_cast hc
  have hM_nn : 0 ≤ M := (abs_nonneg _).trans (hcap (0, ⟨0, hNpos⟩))
  have hN_r : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hNpos
  nlinarith

end

end D0.Foundation.DiscreteGaussFluxRefutation
