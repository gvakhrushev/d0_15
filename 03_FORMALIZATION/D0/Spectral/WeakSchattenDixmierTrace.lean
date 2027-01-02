import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Order.Filter.AtTopBot.Basic
import Mathlib.Topology.Order.Basic
import Mathlib.Topology.Instances.Real.Lemmas
import Mathlib.Data.Matrix.Basic
import Mathlib.Tactic

/-!
# Analytic Weak-Schatten `ℒ^{1,∞}` Dixmier Trace & Feshbach–Schur Elimination

Directly attacks `D0-ALPHA-FESHBACH-DIXMIER-OWNER-001` (`BOOK_02 §02.13.7`, `OPEN`, `PROOF-TARGET`):
moving beyond finite archive polynomial moments (`D0.Spectral.AlphaFeshbachDixmierOwner`) to genuine
infinite-dimensional spectral analysis in the weak Schatten ideal `ℒ^{1,∞}`:

1. **Exact Harmonic–Logarithmic Sandwich & Asymptotic Limit**:
   Proves `Real.log (N + 1) ≤ ∑_{k=1}^N (1/k) ≤ 1 + Real.log N` (`harmonicSum_log_sandwich`)
   from `Real.log_le_sub_one_of_pos`, and derives the exact analytic limit
   `Tendsto (fun N => harmonicSum N / Real.log N) atTop (𝓝 1)` (`harmonicSum_div_log_tendsto_one`).

2. **Why Trace-Class Towers Vanish (`dixmierAvg_tendsto_zero_of_trace_class`)**:
   Proves that for ANY trace-class singular-value sequence (`∃ M, ∀ N, ∑_{k=1}^N |μ k| ≤ M`),
   the logarithmic Cesàro average `(1 / log N) ∑_{k=1}^N μ_k` tends to `0`, giving the analytic
   mechanism behind `D0-ALPHA-PROFINITE-TOWER-NOGO-001`.

3. **Exact Nonzero Dixmier Trace on `ℒ^{1,∞}` & Trace-Class Perturbation Invariance**:
   Proves that any weak-Schatten spectrum `μ k = c / k + r k` with trace-class remainder `r ∈ ℒ¹`
   has exact nonzero Dixmier trace `Tendsto (dixmierAvg μ) atTop (𝓝 c)` (`dixmierAvg_weak_schatten_limit`),
   and that adding ANY trace-class Feshbach memory perturbation leaves the Dixmier trace strictly
   invariant (`dixmierAvg_add_trace_class_invariant`).

4. **Exact Block-Operator Feshbach–Schur Elimination (`feshbach_schur_block_elimination`)**:
   Proves the exact linear-system equivalence between the full active/archive block operator
   `[[A, B], [C, D]]` and the reduced Feshbach–Schur complement `S = A - B D⁻¹ C`.

Epistemic boundary: `GR_closed=false`. This module proves the general analytic Dixmier-trace
and Feshbach–Schur theorems; identifying a concrete physical D0 operator whose `ℒ^{1,∞}` residue
coefficient `c` equals `Δ_α` remains an open scientific/physical bridge.
-/

namespace D0.Spectral.WeakSchattenDixmierTrace

open Filter Topology BigOperators Matrix

/-!
## Part 1: Exact Harmonic–Logarithmic Sandwich & Asymptotic Limit
-/

/-- Harmonic sum `H_N = ∑_{k=1}^N (1 / k)` indexed via `Finset.range N` (`k ↦ k + 1`). -/
noncomputable def harmonicSum (N : ℕ) : ℝ :=
  ∑ k ∈ Finset.range N, (1 : ℝ) / ((k : ℝ) + 1)

/-- Elementary upper step bound: `log (k + 2) - log (k + 1) ≤ 1 / (k + 1)`. -/
lemma log_succ_sub_le_inv (k : ℕ) :
    Real.log ((k : ℝ) + 2) - Real.log ((k : ℝ) + 1) ≤ 1 / ((k : ℝ) + 1) := by
  have hk1 : (0 : ℝ) < (k : ℝ) + 1 := by positivity
  have hk2 : (0 : ℝ) < (k : ℝ) + 2 := by positivity
  have hdiv : (0 : ℝ) < ((k : ℝ) + 2) / ((k : ℝ) + 1) := div_pos hk2 hk1
  have h1 := Real.log_le_sub_one_of_pos hdiv
  rw [Real.log_div (ne_of_gt hk2) (ne_of_gt hk1)] at h1
  have h2 : ((k : ℝ) + 2) / ((k : ℝ) + 1) - 1 = 1 / ((k : ℝ) + 1) := by
    field_simp [ne_of_gt hk1]
    ring
  linarith

/-- Elementary lower step bound: `1 / (k + 2) ≤ log (k + 2) - log (k + 1)`. -/
lemma inv_succ_le_log_succ_sub (k : ℕ) :
    1 / ((k : ℝ) + 2) ≤ Real.log ((k : ℝ) + 2) - Real.log ((k : ℝ) + 1) := by
  have hk1 : (0 : ℝ) < (k : ℝ) + 1 := by positivity
  have hk2 : (0 : ℝ) < (k : ℝ) + 2 := by positivity
  have hdiv : (0 : ℝ) < ((k : ℝ) + 1) / ((k : ℝ) + 2) := div_pos hk1 hk2
  have h1 := Real.log_le_sub_one_of_pos hdiv
  rw [Real.log_div (ne_of_gt hk1) (ne_of_gt hk2)] at h1
  have h2 : ((k : ℝ) + 1) / ((k : ℝ) + 2) - 1 = -(1 / ((k : ℝ) + 2)) := by
    field_simp [ne_of_gt hk2]
    ring
  linarith

/-- Lower bound: `log (N + 1) ≤ H_N` for all `N : ℕ`. -/
theorem log_succ_le_harmonicSum (N : ℕ) : Real.log ((N : ℝ) + 1) ≤ harmonicSum N := by
  induction N with
  | zero =>
    simp [harmonicSum]
  | succ n ih =>
    unfold harmonicSum at ih ⊢
    rw [Finset.sum_range_succ]
    have hstep := log_succ_sub_le_inv n
    push_cast
    rw [show (n : ℝ) + 1 + 1 = (n : ℝ) + 2 by ring]
    linarith

/-- Upper bound: `H_N ≤ 1 + log N` for all `N ≥ 1`. -/
theorem harmonicSum_le_one_add_log : ∀ N : ℕ, 1 ≤ N → harmonicSum N ≤ 1 + Real.log (N : ℝ) := by
  intro N hN
  obtain ⟨m, rfl⟩ := Nat.exists_eq_add_of_le' hN
  induction m with
  | zero =>
    simp [harmonicSum]
  | succ k ih =>
    have ih' := ih (Nat.le_add_left 1 k)
    unfold harmonicSum at ih' ⊢
    rw [show k + 1 + 1 = (k + 1) + 1 by omega, Finset.sum_range_succ]
    have hstep := inv_succ_le_log_succ_sub k
    have hcast1 : ((k + 1 : ℕ) : ℝ) + 1 = (k : ℝ) + 2 := by push_cast; ring
    have hcast2 : ((k + 1 : ℕ) : ℝ) = (k : ℝ) + 1 := by push_cast; ring
    have hcast3 : ((k + 1 + 1 : ℕ) : ℝ) = (k : ℝ) + 2 := by push_cast; ring
    rw [hcast1, hcast3]
    rw [hcast2] at ih'
    linarith

/-- **Exact Harmonic–Logarithmic Sandwich**:
    For every `N ≥ 1`, `log N ≤ log (N + 1) ≤ H_N ≤ 1 + log N`. -/
theorem harmonicSum_log_sandwich (N : ℕ) (hN : 1 ≤ N) :
    Real.log (N : ℝ) ≤ harmonicSum N ∧ harmonicSum N ≤ 1 + Real.log (N : ℝ) := by
  have hNpos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
  have hmono : Real.log (N : ℝ) ≤ Real.log ((N : ℝ) + 1) :=
    Real.log_le_log hNpos (by linarith)
  exact ⟨hmono.trans (log_succ_le_harmonicSum N), harmonicSum_le_one_add_log N hN⟩

/-- `Real.log (N : ℝ) → +∞` as `N → ∞`. -/
lemma tendsto_log_natCast_atTop : Tendsto (fun N : ℕ => Real.log (N : ℝ)) atTop atTop :=
  Real.tendsto_log_atTop.comp tendsto_natCast_atTop_atTop

/-- **Exact Asymptotic Limit `H_N / log N → 1`** (the core analytic engine of the Dixmier trace). -/
theorem harmonicSum_div_log_tendsto_one :
    Tendsto (fun N : ℕ => harmonicSum N / Real.log (N : ℝ)) atTop (𝓝 1) := by
  have hupper : Tendsto (fun N : ℕ => 1 / Real.log (N : ℝ) + 1) atTop (𝓝 1) := by
    have h0 : Tendsto (fun N : ℕ => (1 : ℝ) / Real.log (N : ℝ)) atTop (𝓝 0) :=
      tendsto_const_nhds.div_atTop tendsto_log_natCast_atTop
    simpa using h0.add tendsto_const_nhds
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds hupper ?_ ?_
  · filter_upwards [eventually_ge_atTop 2] with N hN
    have hlog_pos : 0 < Real.log (N : ℝ) :=
      Real.log_pos (by exact_mod_cast (show 1 < N by omega))
    have hsand := (harmonicSum_log_sandwich N (by omega)).1
    exact (one_le_div hlog_pos).mpr hsand
  · filter_upwards [eventually_ge_atTop 2] with N hN
    have hlog_pos : 0 < Real.log (N : ℝ) :=
      Real.log_pos (by exact_mod_cast (show 1 < N by omega))
    have hsand := (harmonicSum_log_sandwich N (by omega)).2
    have hdiv : harmonicSum N / Real.log (N : ℝ) ≤ (1 + Real.log (N : ℝ)) / Real.log (N : ℝ) :=
      div_le_div_of_nonneg_right hsand hlog_pos.le
    have hrew : (1 + Real.log (N : ℝ)) / Real.log (N : ℝ) = 1 / Real.log (N : ℝ) + 1 := by
      rw [add_div, div_self (ne_of_gt hlog_pos)]
    linarith

/-!
## Part 2: Trace-Class Vanishing vs. Weak-Schatten `ℒ^{1,∞}` Nonzero Dixmier Trace
-/

/-- Logarithmic Cesàro partial average defining the Dixmier trace functional on a singular-value
    sequence `μ : ℕ → ℝ` (indexed by `k ↦ k + 1`):
    `dixmierAvg μ N = (1 / log N) ∑_{k=0}^{N-1} μ k`. -/
noncomputable def dixmierAvg (μ : ℕ → ℝ) (N : ℕ) : ℝ :=
  (∑ k ∈ Finset.range N, μ k) / Real.log (N : ℝ)

/-- Trace-class (`ℒ¹`) bound on a sequence `r : ℕ → ℝ`: uniformly bounded partial `ℓ¹` sums. -/
def IsTraceClassSeq (r : ℕ → ℝ) : Prop :=
  ∃ M : ℝ, 0 ≤ M ∧ ∀ N : ℕ, ∑ k ∈ Finset.range N, |r k| ≤ M

/-- **Analytic Vanishing of the Dixmier Trace on `ℒ¹`** (rigorous mechanism behind
    `D0-ALPHA-PROFINITE-TOWER-NOGO-001`): every trace-class sequence has Dixmier trace `0`. -/
theorem dixmierAvg_tendsto_zero_of_trace_class {r : ℕ → ℝ} (hr : IsTraceClassSeq r) :
    Tendsto (dixmierAvg r) atTop (𝓝 0) := by
  obtain ⟨M, hM, hbound⟩ := hr
  have hM_zero : Tendsto (fun N : ℕ => M / Real.log (N : ℝ)) atTop (𝓝 0) :=
    tendsto_const_nhds.div_atTop tendsto_log_natCast_atTop
  have hnegM_zero : Tendsto (fun N : ℕ => -(M / Real.log (N : ℝ))) atTop (𝓝 0) := by
    simpa using hM_zero.neg
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le' hnegM_zero hM_zero ?_ ?_
  · filter_upwards [eventually_ge_atTop 2] with N hN
    have hlog_pos : 0 < Real.log (N : ℝ) :=
      Real.log_pos (by exact_mod_cast (show 1 < N by omega))
    have habs : |∑ k ∈ Finset.range N, r k| ≤ M :=
      (Finset.abs_sum_le_sum_abs r (Finset.range N)).trans (hbound N)
    have hle : -M ≤ ∑ k ∈ Finset.range N, r k := (abs_le.mp habs).1
    unfold dixmierAvg
    rw [← neg_div]
    exact div_le_div_of_nonneg_right hle hlog_pos.le
  · filter_upwards [eventually_ge_atTop 2] with N hN
    have hlog_pos : 0 < Real.log (N : ℝ) :=
      Real.log_pos (by exact_mod_cast (show 1 < N by omega))
    have habs : |∑ k ∈ Finset.range N, r k| ≤ M :=
      (Finset.abs_sum_le_sum_abs r (Finset.range N)).trans (hbound N)
    have hle : ∑ k ∈ Finset.range N, r k ≤ M := (abs_le.mp habs).2
    unfold dixmierAvg
    exact div_le_div_of_nonneg_right hle hlog_pos.le

/-- **Exact Nonzero Dixmier Trace on the Weak Schatten Ideal `ℒ^{1,∞}`**:
    For ANY operator spectrum `μ k = c / (k + 1) + r k` with trace-class remainder `r ∈ ℒ¹`,
    the Dixmier trace exists unconditionally (independent of generalized limit `ω`) and equals `c`. -/
theorem dixmierAvg_weak_schatten_limit (c : ℝ) {r : ℕ → ℝ} (hr : IsTraceClassSeq r) :
    Tendsto (dixmierAvg (fun k => c / ((k : ℝ) + 1) + r k)) atTop (𝓝 c) := by
  have hsplit : dixmierAvg (fun k => c / ((k : ℝ) + 1) + r k) =
      fun N : ℕ => c * (harmonicSum N / Real.log (N : ℝ)) + dixmierAvg r N := by
    funext N
    unfold dixmierAvg harmonicSum
    rw [Finset.sum_add_distrib, add_div]
    congr 1
    have hmul : ∑ k ∈ Finset.range N, c / ((k : ℝ) + 1) =
        c * ∑ k ∈ Finset.range N, (1 : ℝ) / ((k : ℝ) + 1) := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun k _ => by ring
    rw [hmul, mul_div_assoc]
  rw [hsplit]
  have h1 : Tendsto (fun N : ℕ => c * (harmonicSum N / Real.log (N : ℝ))) atTop (𝓝 (c * 1)) :=
    harmonicSum_div_log_tendsto_one.const_mul c
  have h2 := dixmierAvg_tendsto_zero_of_trace_class hr
  simpa using h1.add h2

/-- **Trace-Class Perturbation Invariance of the Dixmier Trace**:
    Adding any trace-class Feshbach memory perturbation `r ∈ ℒ¹` leaves any convergent Dixmier
    trace strictly unchanged. -/
theorem dixmierAvg_add_trace_class_invariant {μ r : ℕ → ℝ} {L : ℝ}
    (hμ : Tendsto (dixmierAvg μ) atTop (𝓝 L)) (hr : IsTraceClassSeq r) :
    Tendsto (dixmierAvg (fun k => μ k + r k)) atTop (𝓝 L) := by
  have hsplit : dixmierAvg (fun k => μ k + r k) =
      fun N : ℕ => dixmierAvg μ N + dixmierAvg r N := by
    funext N
    unfold dixmierAvg
    rw [Finset.sum_add_distrib, add_div]
  rw [hsplit]
  simpa using hμ.add (dixmierAvg_tendsto_zero_of_trace_class hr)

/-!
## Part 3: Exact Block-Operator Feshbach–Schur Complement Elimination
-/

/-- Exact Feshbach–Schur complement `S = A - B * D⁻¹ * C` for an active (`m`) / archive (`n`)
    block decomposition `[[A, B], [C, D]]`. -/
def feshbachSchurComplement {K : Type*} [CommRing K] {m n : Type*} [Fintype m] [Fintype n]
    (A : Matrix m m K) (B : Matrix m n K) (C : Matrix n m K) (Dinv : Matrix n n K) :
    Matrix m m K :=
  A - B * Dinv * C

/-- **Exact Feshbach–Schur Block Elimination Theorem**:
    Given an invertible archive block `D` (`D * Dinv = 1`, `Dinv * D = 1`), the coupled
    active/archive linear system `A x + B y = f`, `C x + D y = 0` holds if and only if
    `y = -Dinv * C * x` and the reduced Feshbach–Schur equation `(A - B Dinv C) x = f` holds. -/
theorem feshbach_schur_block_elimination {K : Type*} [CommRing K] {m n : Type*}
    [Fintype m] [Fintype n] [DecidableEq n]
    (A : Matrix m m K) (B : Matrix m n K) (C : Matrix n m K)
    (D Dinv : Matrix n n K)
    (hD_left : Dinv * D = 1) (hD_right : D * Dinv = 1)
    (x f : m → K) (y : n → K) :
    (A.mulVec x + B.mulVec y = f ∧ C.mulVec x + D.mulVec y = 0) ↔
      (y = -(Dinv.mulVec (C.mulVec x)) ∧
       (feshbachSchurComplement A B C Dinv).mulVec x = f) := by
  constructor
  · rintro ⟨h1, h2⟩
    have hDy : D.mulVec y = -(C.mulVec x) := eq_neg_of_add_eq_zero_right h2
    have hy : y = -(Dinv.mulVec (C.mulVec x)) := by
      have hmul := congr_arg Dinv.mulVec hDy
      rw [Matrix.mulVec_mulVec, hD_left, Matrix.one_mulVec, Matrix.mulVec_neg] at hmul
      exact hmul
    refine ⟨hy, ?_⟩
    unfold feshbachSchurComplement
    rw [Matrix.sub_mulVec, ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec]
    rw [hy, Matrix.mulVec_neg] at h1
    simpa [sub_eq_add_neg] using h1
  · rintro ⟨hy, hS⟩
    refine ⟨?_, ?_⟩
    · unfold feshbachSchurComplement at hS
      rw [Matrix.sub_mulVec, ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec] at hS
      rw [hy, Matrix.mulVec_neg]
      simpa [sub_eq_add_neg] using hS
    · rw [hy, Matrix.mulVec_neg, Matrix.mulVec_mulVec, hD_right, Matrix.one_mulVec]
      simp

end D0.Spectral.WeakSchattenDixmierTrace
