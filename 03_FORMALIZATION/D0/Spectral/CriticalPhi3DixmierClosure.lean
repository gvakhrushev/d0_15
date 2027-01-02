import D0.Core.Phi
import D0.Spectral.WeakSchattenDixmierTrace
import D0.Spectral.AlphaFeshbachDixmierOwner
import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.Analysis.SpecificLimits.Normed
import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Tactic

/-!
# Critical `φ³`-Perron Weak-Schatten `ℒ^{1,∞}` Operator & Unconditional Dixmier Trace Closure

Directly attacks `D0-ALPHA-FESHBACH-DIXMIER-OWNER-001` (`BOOK_02 §02.13.7`) and
`D0-PERRON-PHI3-NORMALIZATION-ORIGIN-001` (`BOOK_03 §03.21`), constructing the exact missing
critical `ℒ^{1,∞} \ ℒ¹` artifact identified in `D0.Spectral.AlphaProfiniteTowerNoGo`:

1. **Exact Fibonacci–Lucas Perron Carrier (`M_φ^k`, `L_{kn} = Tr(M_φ^{kn})`)**:
   For the golden substitution matrix `fibMat = !![1, 1; 1, 0]` (Perron eigenvalue `φ`), proves
   exact Binet formula `(lucas m : ℝ) = φ^m + ψ^m` (`lucas_binet`) and exact matrix-trace
   realization `Matrix.trace (fibMat ^ m) = lucas m` (`trace_fibMat_pow_eq_lucas`).
   For the 3-zone / rank-3 power `fibMat ^ 3 = !![3, 2; 2, 1]`, the Perron eigenvector `(φ, 1)`
   has exact eigenvalue `φ³ = 2φ + 1`.

2. **Exact Criticality Trichotomy over `k : ℕ` (`D0-PERRON-PHI3-NORMALIZATION-ORIGIN-001`)**:
   Pairing shell multiplicities `m_n(k) = L_{kn} = Tr((M_φ^k)^n)` with the D0 weight decay
   `w_n = c · φ^{-3n}` gives shell contribution `m_n(k) · w_n = c · (φ^{(k-3)n} + (-1)^{kn} φ^{-(k+3)n})`:
   - **Subcritical (`k < 3`, i.e., `k ∈ {0, 1, 2}`)**: strictly trace-class (`ℒ¹`), so the
     shell logarithmic Cesàro ratio converges to `0` (`subcritical_shell_dixmier_zero`),
     generalizing `D0-ALPHA-PROFINITE-TOWER-NOGO-001`.
   - **Critical (`k = 3`, uniquely matching `feshbachBlock.activeRank = 3`)**: `m_n(3) · w_n = c + c(-1)^n φ^{-6n}`
     lies strictly in `ℒ^{1,∞} \ ℒ¹`, with nonzero unconditional limit `c / (3 log φ)` in natural
     logarithm and exact `c` in the canonical tower logarithm `log_{φ³}(N) = log N / (3 log φ)`.
   - **Supercritical (`k > 3`)**: shell contribution grows exponentially like `φ^{(k-3)n}` and
     the logarithmic Cesàro ratio diverges to `+∞` (`supercritical_shell_dixmier_diverges`),
     leaving `ℒ^{1,∞}`.

3. **Full Connes-Measurability on ALL `N → ∞` (`critSV_dixmierAvg_tendsto`)**:
   Constructs the explicit infinite singular-value sequence `critSV c : ℕ → ℝ` (monotone
   nonincreasing for `c ≥ 0`, with `L_{3n}` copies of `c · φ^{-3n}` on shell `n`), and proves:
   - `critSV c` is **not** trace-class for `c ≠ 0` (`critSV_not_trace_class`);
   - `critSV c` satisfies the exact weak-Schatten `ℒ^{1,∞}` pointwise bound
     `(j + 1) · critSV c j ≤ (φ³ + 2) · c` (`critSV_weak_schatten_bound`);
   - **Unconditional Dixmier trace for ALL `N → ∞`** (not only along shell endpoints `K_3(M)`):
     `Tendsto (dixmierAvg (critSV c)) atTop (𝓝 (c / (3 * Real.log phi)))` and
     `Tendsto (phi3DixmierAvg (critSV c)) atTop (𝓝 c)`;
   - **Trace-class Feshbach memory perturbation invariance** via `dixmierAvg_add_trace_class_invariant`.

4. **Instantiation on D0 Algebraic Invariants**:
   Specializes to `c = 12288 / 5` (`μ₂`), `c = feshbachFiniteResidue = α_alg⁻¹`, and
   `c = deltaAlphaSeam = Δ_α`.

Epistemic boundary: `GR_closed=false`. The transcendental factor `1 / (3 log φ)` between natural
`log N` and the canonical tower logarithm `log_{φ³}(N)` is tracked explicitly; deriving the
amplitude normalization `c` (including the `2¹¹` active–archive pairing) from D0's microscopic
action remains an open physical bridge.
-/

namespace D0.Spectral.CriticalPhi3DixmierClosure

open Filter Topology BigOperators Matrix D0
open D0.Spectral.WeakSchattenDixmierTrace

/-!
## Part 1: Golden Ratio Inequalities & Fibonacci–Lucas Perron Carrier
-/

lemma sqrt5_gt_two : (2 : ℝ) < Real.sqrt 5 := by
  have h : (2 : ℝ) ^ 2 < 5 := by norm_num
  rw [← Real.sqrt_sq (by norm_num : (0 : ℝ) ≤ 2)]
  exact Real.sqrt_lt_sqrt (by norm_num) h

lemma sqrt5_lt_three : Real.sqrt 5 < 3 := by
  have h : (5 : ℝ) < 3 ^ 2 := by norm_num
  rw [← Real.sqrt_sq (by norm_num : (0 : ℝ) ≤ 3)]
  exact Real.sqrt_lt_sqrt (by norm_num) h

lemma phi_gt_one : (1 : ℝ) < phi := by
  unfold phi
  linarith [sqrt5_gt_two]

lemma phi_pos : (0 : ℝ) < phi := by
  linarith [phi_gt_one]

lemma phi_ne_zero : phi ≠ 0 := ne_of_gt phi_pos

lemma phi_inv_pos : (0 : ℝ) < phi⁻¹ := inv_pos.mpr phi_pos

lemma phi_inv_lt_one : phi⁻¹ < 1 := by
  rw [inv_lt_one₀ phi_pos]
  exact phi_gt_one

lemma psi_eq_neg_phi_inv : psi = -phi⁻¹ := by
  have h := phi_mul_psi
  field_simp [phi_ne_zero]
  linarith

lemma abs_psi_eq_phi_inv : |psi| = phi⁻¹ := by
  rw [psi_eq_neg_phi_inv, abs_neg, abs_of_pos phi_inv_pos]

lemma phi_cube_eq : phi ^ 3 = 2 * phi + 1 := by
  calc phi ^ 3 = phi * phi ^ 2 := by ring
    _ = phi * (phi + 1) := by rw [phi_sq]
    _ = phi ^ 2 + phi := by ring
    _ = (phi + 1) + phi := by rw [phi_sq]
    _ = 2 * phi + 1 := by ring

lemma phi_cube_gt_four : (4 : ℝ) < phi ^ 3 := by
  rw [phi_cube_eq]
  unfold phi
  linarith [sqrt5_gt_two]

lemma phi_cube_gt_one : (1 : ℝ) < phi ^ 3 := by
  linarith [phi_cube_gt_four]

lemma phi_inv_cube_lt_one : (phi⁻¹) ^ 3 < 1 :=
  pow_lt_one₀ phi_inv_pos.le phi_inv_lt_one (by norm_num)

lemma log_phi_pos : 0 < Real.log phi := Real.log_pos phi_gt_one

/-- Lucas numbers `L_0 = 2, L_1 = 1, L_{n+2} = L_{n+1} + L_n`. -/
def lucas : ℕ → ℕ
  | 0 => 2
  | 1 => 1
  | n + 2 => lucas (n + 1) + lucas n

lemma lucas_pos : ∀ n : ℕ, 1 ≤ lucas n
  | 0 => by decide
  | 1 => by decide
  | n + 2 => by
    have h1 := lucas_pos (n + 1)
    have h2 := lucas_pos n
    simp only [lucas]
    omega

/-- Exact Binet formula for Lucas numbers: `(L_m : ℝ) = φ^m + ψ^m`. -/
theorem lucas_binet : ∀ m : ℕ, (lucas m : ℝ) = phi ^ m + psi ^ m := by
  intro m
  induction m using Nat.strong_induction_on with
  | h m ih =>
    match m with
    | 0 =>
      simp [lucas]
      norm_num
    | 1 =>
      simp [lucas, phi_add_psi]
    | k + 2 =>
      simp only [lucas, Nat.cast_add]
      rw [ih (k + 1) (by omega), ih k (by omega)]
      have hphi : phi ^ (k + 2) = phi ^ (k + 1) + phi ^ k := by
        calc phi ^ (k + 2) = phi ^ k * phi ^ 2 := by ring
          _ = phi ^ k * (phi + 1) := by rw [phi_sq]
          _ = phi ^ (k + 1) + phi ^ k := by ring
      have hpsi : psi ^ (k + 2) = psi ^ (k + 1) + psi ^ k := by
        calc psi ^ (k + 2) = psi ^ k * psi ^ 2 := by ring
          _ = psi ^ k * (psi + 1) := by rw [psi_sq]
          _ = psi ^ (k + 1) + psi ^ k := by ring
      linarith

/-- Fibonacci substitution matrix `M_φ = [[1, 1], [1, 0]]`. -/
def fibMat : Matrix (Fin 2) (Fin 2) ℕ := !![1, 1; 1, 0]

/-- Fibonacci numbers `F_0 = 0, F_1 = 1, F_{n+2} = F_{n+1} + F_n`. -/
def fibNat : ℕ → ℕ
  | 0 => 0
  | 1 => 1
  | n + 2 => fibNat (n + 1) + fibNat n

lemma fibMat_pow_entries : ∀ m : ℕ,
    fibMat ^ (m + 1) = !![fibNat (m + 2), fibNat (m + 1); fibNat (m + 1), fibNat m] := by
  intro m
  induction m with
  | zero =>
    ext i j
    fin_cases i <;> fin_cases j <;> decide
  | succ k ih =>
    rw [pow_succ, ih]
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp [fibMat, fibNat, Matrix.mul_apply, Fin.sum_univ_two]

lemma lucas_eq_fib_sum : ∀ m : ℕ, lucas (m + 1) = fibNat (m + 2) + fibNat m := by
  intro m
  induction m using Nat.strong_induction_on with
  | h m ih =>
    match m with
    | 0 => decide
    | 1 => decide
    | k + 2 =>
      have h1 := ih (k + 1) (by omega)
      have h2 := ih k (by omega)
      simp only [lucas, fibNat] at h1 h2 ⊢
      omega

/-- Exact matrix-trace realization: `Tr(M_φ^m) = L_m` for every `m : ℕ`. -/
theorem trace_fibMat_pow_eq_lucas : ∀ m : ℕ, Matrix.trace (fibMat ^ m) = lucas m
  | 0 => by
    simp [Matrix.trace, Matrix.diag, lucas]
  | k + 1 => by
    rw [fibMat_pow_entries k]
    simp [Matrix.trace, Matrix.diag, Fin.sum_univ_two, lucas_eq_fib_sum k]

/-- The 3-step / 3-zone Fibonacci matrix `M_φ^3 = [[3, 2], [2, 1]]` has exact Perron
    eigenvalue `φ³ = 2φ + 1` on eigenvector `(φ, 1)`. -/
theorem fibMat_cube_perron_eigenvector :
    fibMat ^ 3 = !![3, 2; 2, 1] ∧
    (!![(3 : ℝ), 2; 2, 1]).mulVec ![phi, 1] = (phi ^ 3) • ![phi, 1] := by
  refine ⟨by ext i j; fin_cases i <;> fin_cases j <;> decide, ?_⟩
  ext i
  fin_cases i
  · simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two, phi_cube_eq]
    nlinarith [phi_sq]
  · simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two, phi_cube_eq]

/-!
## Part 2: Shell Sums, Mode Counts & Criticality Trichotomy (`k < 3`, `k = 3`, `k > 3`)
-/

/-- Total mode count up to shell `M` (inclusive) for the `M_φ^k` carrier tower:
    `K_k(M) = ∑_{n=0}^M L_{k n}`. -/
def shellCumCount (k M : ℕ) : ℕ :=
  ∑ n ∈ Finset.range (M + 1), lucas (k * n)

/-- Partial trace / singular-value sum up to shell `M` (inclusive) with weight decay `c · φ^{-3n}`:
    `S_k(c, M) = ∑_{n=0}^M L_{k n} · c · φ^{-3n}`. -/
noncomputable def shellCumSum (k : ℕ) (c : ℝ) (M : ℕ) : ℝ :=
  ∑ n ∈ Finset.range (M + 1), (lucas (k * n) : ℝ) * (c * (phi⁻¹) ^ (3 * n))

/-- Shell-level logarithmic Cesàro ratio `S_k(c, M) / log(K_k(M))`. -/
noncomputable def shellDixmierAvg (k : ℕ) (c : ℝ) (M : ℕ) : ℝ :=
  shellCumSum k c M / Real.log (shellCumCount k M : ℝ)

/-- Canonical `φ³`-logarithm `log_{φ³}(x) = log x / (3 log φ)`. -/
noncomputable def phi3Log (x : ℝ) : ℝ := Real.log x / (3 * Real.log phi)

lemma shellCumCount_ge_succ (k M : ℕ) : M + 1 ≤ shellCumCount k M := by
  unfold shellCumCount
  calc M + 1 = ∑ _n ∈ Finset.range (M + 1), 1 := by simp
    _ ≤ ∑ n ∈ Finset.range (M + 1), lucas (k * n) :=
      Finset.sum_le_sum fun n _ => lucas_pos (k * n)

lemma shellCumCount_ge_two (k M : ℕ) : 2 ≤ shellCumCount k M := by
  unfold shellCumCount
  have h0 : 0 ∈ Finset.range (M + 1) := Finset.mem_range.mpr (Nat.succ_pos M)
  have hle : lucas (k * 0) ≤ ∑ n ∈ Finset.range (M + 1), lucas (k * n) :=
    Finset.single_le_sum (f := fun n => lucas (k * n)) (fun _ _ => Nat.zero_le _) h0
  simpa [lucas] using hle

lemma log_shellCumCount_pos (k M : ℕ) : 0 < Real.log (shellCumCount k M : ℝ) := by
  have h2 : (2 : ℝ) ≤ (shellCumCount k M : ℝ) := by exact_mod_cast shellCumCount_ge_two k M
  exact Real.log_pos (by linarith)

lemma tendsto_log_shellCumCount_atTop (k : ℕ) :
    Tendsto (fun M : ℕ => Real.log (shellCumCount k M : ℝ)) atTop atTop := by
  refine tendsto_atTop_mono (fun M => ?_) (Real.tendsto_log_atTop.comp
    (tendsto_natCast_atTop_atTop.comp (tendsto_add_atTop_nat 1)))
  have hpos : (0 : ℝ) < ((M + 1 : ℕ) : ℝ) := Nat.cast_pos.mpr (Nat.succ_pos M)
  have hle : ((M + 1 : ℕ) : ℝ) ≤ (shellCumCount k M : ℝ) := by
    exact_mod_cast shellCumCount_ge_succ k M
  exact Real.log_le_log hpos hle

/-- Exact algebraic decomposition of the `n`-th shell contribution. -/
lemma shell_term_formula (k n : ℕ) :
    (lucas (k * n) : ℝ) * (phi⁻¹) ^ (3 * n) =
      (phi ^ (k * n) * (phi⁻¹) ^ (3 * n)) + ((-1 : ℝ) ^ (k * n) * (phi⁻¹) ^ ((k + 3) * n)) := by
  rw [lucas_binet, add_mul, psi_eq_neg_phi_inv, neg_eq_neg_one_mul, mul_pow]
  congr 1
  rw [mul_assoc, ← pow_add]
  congr 2
  ring

/-- Helper: geometric partial sum bound `∑_{n=0}^{M} r^n ≤ (1 - r)⁻¹` for `0 ≤ r < 1`. -/
lemma geom_sum_le_inv_one_sub {r : ℝ} (hr0 : 0 ≤ r) (hr1 : r < 1) (N : ℕ) :
    ∑ n ∈ Finset.range N, r ^ n ≤ (1 - r)⁻¹ := by
  have hne : r ≠ 1 := ne_of_lt hr1
  rw [geom_sum_eq hne]
  have hpos : 0 < 1 - r := sub_pos.mpr hr1
  have hnum : 1 - r ^ N ≤ 1 := by
    have : 0 ≤ r ^ N := pow_nonneg hr0 N
    linarith
  have hrew : (r ^ N - 1) / (r - 1) = (1 - r ^ N) / (1 - r) := by
    field_simp [sub_ne_zero.mpr hne, sub_ne_zero.mpr hne.symm]
    ring
  rw [hrew, div_eq_mul_inv]
  simpa using mul_le_mul_of_nonneg_right hnum (inv_nonneg.mpr hpos.le)

/-- **Subcritical Case (`k < 3`)**: For `k ∈ {0, 1, 2}`, the `M_φ^k` carrier tower is strictly
    trace-class (`ℒ¹`), so its shell Dixmier trace vanishes identically (`→ 0`). -/
theorem subcritical_shell_dixmier_zero {k : ℕ} (hk : k < 3) (c : ℝ) :
    Tendsto (shellDixmierAvg k c) atTop (𝓝 0) := by
  have hbound : ∀ M : ℕ, |shellCumSum k c M| ≤
      |c| * ((1 - phi⁻¹)⁻¹ + (1 - phi⁻¹)⁻¹) := by
    intro M
    unfold shellCumSum
    have hfactor : ∑ n ∈ Finset.range (M + 1), (lucas (k * n) : ℝ) * (c * (phi⁻¹) ^ (3 * n)) =
        c * ∑ n ∈ Finset.range (M + 1), (lucas (k * n) : ℝ) * (phi⁻¹) ^ (3 * n) := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun n _ => by ring
    rw [hfactor, abs_mul]
    apply mul_le_mul_of_nonneg_left _ (abs_nonneg c)
    have hsum_abs : |∑ n ∈ Finset.range (M + 1), (lucas (k * n) : ℝ) * (phi⁻¹) ^ (3 * n)| ≤
        ∑ n ∈ Finset.range (M + 1), |(lucas (k * n) : ℝ) * (phi⁻¹) ^ (3 * n)| :=
      Finset.abs_sum_le_sum_abs _ _
    refine hsum_abs.trans ?_
    have hterm : ∀ n : ℕ, |(lucas (k * n) : ℝ) * (phi⁻¹) ^ (3 * n)| ≤
        (phi⁻¹) ^ n + (phi⁻¹) ^ n := by
      intro n
      rw [shell_term_formula]
      have h1 : phi ^ (k * n) * (phi⁻¹) ^ (3 * n) = (phi⁻¹) ^ ((3 - k) * n) := by
        have hsplit : 3 * n = k * n + (3 - k) * n := by
          have : 3 = k + (3 - k) := by omega
          calc 3 * n = (k + (3 - k)) * n := by rw [← this]
            _ = k * n + (3 - k) * n := add_mul _ _ _
        rw [hsplit, pow_add, ← mul_assoc, ← mul_pow, mul_inv_cancel₀ phi_ne_zero, one_pow, one_mul]
      rw [h1]
      refine (abs_add_le _ _).trans (add_le_add ?_ ?_)
      · rw [abs_of_nonneg (pow_nonneg phi_inv_pos.le _)]
        have hle : n ≤ (3 - k) * n := Nat.le_mul_of_pos_left n (by omega)
        exact pow_le_pow_of_le_one phi_inv_pos.le phi_inv_lt_one.le hle
      · rw [abs_mul, abs_pow, abs_neg, abs_one, one_pow, one_mul,
          abs_of_nonneg (pow_nonneg phi_inv_pos.le _)]
        have hle : n ≤ (k + 3) * n := Nat.le_mul_of_pos_left n (by omega)
        exact pow_le_pow_of_le_one phi_inv_pos.le phi_inv_lt_one.le hle
    calc ∑ n ∈ Finset.range (M + 1), |(lucas (k * n) : ℝ) * (phi⁻¹) ^ (3 * n)|
        ≤ ∑ n ∈ Finset.range (M + 1), ((phi⁻¹) ^ n + (phi⁻¹) ^ n) :=
          Finset.sum_le_sum fun n _ => hterm n
      _ = (∑ n ∈ Finset.range (M + 1), (phi⁻¹) ^ n) +
          (∑ n ∈ Finset.range (M + 1), (phi⁻¹) ^ n) := Finset.sum_add_distrib
      _ ≤ (1 - phi⁻¹)⁻¹ + (1 - phi⁻¹)⁻¹ :=
          add_le_add (geom_sum_le_inv_one_sub phi_inv_pos.le phi_inv_lt_one _)
            (geom_sum_le_inv_one_sub phi_inv_pos.le phi_inv_lt_one _)
  set B : ℝ := |c| * ((1 - phi⁻¹)⁻¹ + (1 - phi⁻¹)⁻¹)
  have hB0 : Tendsto (fun M : ℕ => B / Real.log (shellCumCount k M : ℝ)) atTop (𝓝 0) :=
    tendsto_const_nhds.div_atTop (tendsto_log_shellCumCount_atTop k)
  have hnegB0 : Tendsto (fun M : ℕ => -(B / Real.log (shellCumCount k M : ℝ))) atTop (𝓝 0) := by
    simpa using hB0.neg
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le hnegB0 hB0 (fun M => ?_) (fun M => ?_)
  · have hlog := log_shellCumCount_pos k M
    have habs := (abs_le.mp (hbound M)).1
    unfold shellDixmierAvg
    rw [← neg_div]
    exact div_le_div_of_nonneg_right habs hlog.le
  · have hlog := log_shellCumCount_pos k M
    have habs := (abs_le.mp (hbound M)).2
    unfold shellDixmierAvg
    exact div_le_div_of_nonneg_right habs hlog.le

/-- **Supercritical Case (`k > 3`)**: For any `k ≥ 4` and `c > 0`, the `M_φ^k` carrier tower
    leaves `ℒ^{1,∞}`: its shell Dixmier ratio diverges to `+∞`. -/
theorem supercritical_shell_dixmier_diverges {k : ℕ} (hk : 3 < k) {c : ℝ} (hc : 0 < c) :
    Tendsto (shellDixmierAvg k c) atTop atTop := by
  have hS_lower : ∀ M : ℕ, c * (phi ^ M - 1) ≤ shellCumSum k c M := by
    intro M
    unfold shellCumSum
    have hM_mem : M ∈ Finset.range (M + 1) := Finset.mem_range.mpr (Nat.lt_succ_self M)
    have hnonneg : ∀ n ∈ Finset.range (M + 1),
        0 ≤ (lucas (k * n) : ℝ) * (c * (phi⁻¹) ^ (3 * n)) :=
      fun n _ => mul_nonneg (Nat.cast_nonneg _) (mul_nonneg hc.le (pow_nonneg phi_inv_pos.le _))
    have hsingle := Finset.single_le_sum hnonneg hM_mem
    refine le_trans ?_ hsingle
    have hrew : (lucas (k * M) : ℝ) * (c * (phi⁻¹) ^ (3 * M)) =
        c * ((lucas (k * M) : ℝ) * (phi⁻¹) ^ (3 * M)) := by ring
    rw [hrew, shell_term_formula]
    apply mul_le_mul_of_nonneg_left _ hc.le
    have hpow : phi ^ (k * M) * (phi⁻¹) ^ (3 * M) = phi ^ ((k - 3) * M) := by
      have hsplit : k * M = (k - 3) * M + 3 * M := by
        have : k = (k - 3) + 3 := by omega
        calc k * M = ((k - 3) + 3) * M := by rw [← this]
          _ = (k - 3) * M + 3 * M := add_mul _ _ _
      rw [hsplit, pow_add, mul_assoc, ← mul_pow, mul_inv_cancel₀ phi_ne_zero, one_pow, mul_one]
    rw [hpow]
    have h1 : phi ^ M ≤ phi ^ ((k - 3) * M) :=
      pow_le_pow_right₀ phi_gt_one.le (Nat.le_mul_of_pos_left M (by omega))
    have h2 : -1 ≤ (-1 : ℝ) ^ (k * M) * (phi⁻¹) ^ ((k + 3) * M) := by
      have habs : |(-1 : ℝ) ^ (k * M) * (phi⁻¹) ^ ((k + 3) * M)| ≤ 1 := by
        rw [abs_mul, abs_pow, abs_neg, abs_one, one_pow, one_mul,
          abs_of_nonneg (pow_nonneg phi_inv_pos.le _)]
        exact pow_le_one₀ phi_inv_pos.le phi_inv_lt_one.le
      exact (abs_le.mp habs).1
    linarith
  have hK_upper : ∀ M : ℕ, (shellCumCount k M : ℝ) ≤ 2 * ((M : ℝ) + 1) * phi ^ (k * M) := by
    intro M
    unfold shellCumCount
    push_cast
    calc ∑ n ∈ Finset.range (M + 1), (lucas (k * n) : ℝ)
        ≤ ∑ _n ∈ Finset.range (M + 1), (2 * phi ^ (k * M)) := by
          refine Finset.sum_le_sum fun n hn => ?_
          have hnM : n ≤ M := Nat.lt_succ_iff.mp (Finset.mem_range.mp hn)
          rw [lucas_binet]
          have h1 : phi ^ (k * n) ≤ phi ^ (k * M) :=
            pow_le_pow_right₀ phi_gt_one.le (Nat.mul_le_mul_left k hnM)
          have h2 : psi ^ (k * n) ≤ phi ^ (k * M) := by
            have habs : |psi ^ (k * n)| ≤ 1 := by
              rw [abs_pow, abs_psi_eq_phi_inv]
              exact pow_le_one₀ phi_inv_pos.le phi_inv_lt_one.le
            have hle1 : psi ^ (k * n) ≤ 1 := (abs_le.mp habs).2
            exact hle1.trans (one_le_pow₀ phi_gt_one.le)
          linarith
      _ = ((M + 1 : ℕ) : ℝ) * (2 * phi ^ (k * M)) := by simp
      _ = 2 * ((M : ℝ) + 1) * phi ^ (k * M) := by push_cast; ring
  have hlogK_upper : ∀ M : ℕ, 1 ≤ M →
      Real.log (shellCumCount k M : ℝ) ≤ ((k : ℝ) * Real.log phi + 2) * (M : ℝ) := by
    intro M hM
    have hKpos : (0 : ℝ) < (shellCumCount k M : ℝ) :=
      Nat.cast_pos.mpr (lt_of_lt_of_le (by norm_num) (shellCumCount_ge_two k M))
    have hle := Real.log_le_log hKpos (hK_upper M)
    have hM1 : (1 : ℝ) ≤ (M : ℝ) := by exact_mod_cast hM
    have hpos1 : (0 : ℝ) < 2 * ((M : ℝ) + 1) := by positivity
    have hpos2 : (0 : ℝ) < phi ^ (k * M) := pow_pos phi_pos _
    rw [Real.log_mul (ne_of_gt hpos1) (ne_of_gt hpos2), Real.log_pow] at hle
    have hlog2M : Real.log (2 * ((M : ℝ) + 1)) ≤ 2 * (M : ℝ) := by
      have h4M : 2 * ((M : ℝ) + 1) ≤ 4 * (M : ℝ) := by linarith
      have hstep1 : Real.log (2 * ((M : ℝ) + 1)) ≤ Real.log (4 * (M : ℝ)) :=
        Real.log_le_log hpos1 h4M
      have hstep2 : Real.log (4 * (M : ℝ)) = Real.log 4 + Real.log (M : ℝ) :=
        Real.log_mul (by norm_num) (by linarith)
      have hlog4 : Real.log 4 ≤ 2 := by
        have h4eq : (4 : ℝ) = 2 ^ 2 := by norm_num
        rw [h4eq, Real.log_pow]
        have hlog2 : Real.log 2 ≤ 1 := by
          have := Real.log_le_sub_one_of_pos (by norm_num : (0 : ℝ) < 2)
          linarith
        push_cast; linarith
      have hlogM : Real.log (M : ℝ) ≤ (M : ℝ) - 1 := Real.log_le_sub_one_of_pos (by linarith)
      linarith
    have hcast : ((k * M : ℕ) : ℝ) * Real.log phi = (k : ℝ) * Real.log phi * (M : ℝ) := by
      push_cast; ring
    linarith
  set A : ℝ := (k : ℝ) * Real.log phi + 2
  have hApos : 0 < A := by
    have : 0 ≤ (k : ℝ) * Real.log phi := mul_nonneg (Nat.cast_nonneg k) log_phi_pos.le
    linarith
  have h_exp_div : Tendsto (fun M : ℕ => c * (phi ^ M - 1) / (A * (M : ℝ))) atTop atTop := by
    have h1 : Tendsto (fun M : ℕ => phi ^ M / (M : ℝ)) atTop atTop := by
      set δ : ℝ := phi - 1
      have hδ : 0 < δ := sub_pos.mpr phi_gt_one
      have hlin : Tendsto (fun M : ℕ => ((M : ℝ) - 1) * (δ ^ 2 / 2)) atTop atTop :=
        (tendsto_natCast_atTop_atTop.atTop_add tendsto_const_nhds).atTop_mul_const
          (by positivity : 0 < δ ^ 2 / 2)
      refine tendsto_atTop_mono' atTop ?_ hlin
      filter_upwards [eventually_ge_atTop 2] with M hM
      have hMpos : (0 : ℝ) < (M : ℝ) := by positivity
      have hbinom : (M : ℝ) * ((M : ℝ) - 1) / 2 * δ ^ 2 ≤ (1 + δ) ^ M := by
        have hchoose : ((Nat.choose M 2 : ℕ) : ℝ) * δ ^ 2 ≤ (1 + δ) ^ M := by
          have hsum := add_pow δ 1 M
          rw [add_comm] at hsum
          rw [hsum]
          have hmem : 2 ∈ Finset.range (M + 1) := Finset.mem_range.mpr (by omega)
          have hsingle := Finset.single_le_sum
            (f := fun m => δ ^ m * 1 ^ (M - m) * (M.choose m : ℝ))
            (fun m _ => by positivity) hmem
          simpa [mul_comm, mul_left_comm, mul_assoc] using hsingle
        have hch : ((Nat.choose M 2 : ℕ) : ℝ) = (M : ℝ) * ((M : ℝ) - 1) / 2 := by
          rw [Nat.choose_two_right]
          have hdiv : 2 ∣ M * (M - 1) := Nat.even_mul_pred_self M |>.two_dvd
          rw [Nat.cast_div hdiv (by norm_num), Nat.cast_mul, Nat.cast_sub (by omega), Nat.cast_one]
          norm_num
        rwa [hch] at hchoose
      have hphi_eq : 1 + δ = phi := by unfold δ; ring
      rw [hphi_eq] at hbinom
      rw [le_div_iff₀ hMpos]
      linarith
    have h2 : Tendsto (fun M : ℕ => (1 : ℝ) / (M : ℝ)) atTop (𝓝 0) :=
      tendsto_const_nhds.div_atTop tendsto_natCast_atTop_atTop
    have h3 : Tendsto (fun M : ℕ => phi ^ M / (M : ℝ) - 1 / (M : ℝ)) atTop atTop :=
      h1.atTop_add h2.neg
    have h4 : Tendsto (fun M : ℕ => (c / A) * (phi ^ M / (M : ℝ) - 1 / (M : ℝ))) atTop atTop :=
      Tendsto.const_mul_atTop (div_pos hc hApos) h3
    refine h4.congr' ?_
    filter_upwards [eventually_ge_atTop 1] with M hM
    have hMne : (M : ℝ) ≠ 0 := by positivity
    have hAne : A ≠ 0 := ne_of_gt hApos
    field_simp [hMne, hAne]
  refine tendsto_atTop_mono' atTop ?_ h_exp_div
  filter_upwards [eventually_ge_atTop 1] with M hM
  have hlog_pos := log_shellCumCount_pos k M
  have hlog_le := hlogK_upper M hM
  have hnum_nonneg : 0 ≤ c * (phi ^ M - 1) :=
    mul_nonneg hc.le (sub_nonneg.mpr (one_le_pow₀ phi_gt_one.le))
  unfold shellDixmierAvg
  calc c * (phi ^ M - 1) / (A * (M : ℝ))
      ≤ c * (phi ^ M - 1) / Real.log (shellCumCount k M : ℝ) :=
        div_le_div_of_nonneg_left hnum_nonneg hlog_pos hlog_le
    _ ≤ shellCumSum k c M / Real.log (shellCumCount k M : ℝ) :=
        div_le_div_of_nonneg_right (hS_lower M) hlog_pos.le

/-!
## Part 3: Critical `k = 3` Carrier Tower & Exact Shell Bounds
-/

/-- Exact shell contribution on the critical `k = 3` tower: `L_{3n} φ^{-3n} = 1 + (-1)^n φ^{-6n}`. -/
lemma crit_shell_term (n : ℕ) :
    (lucas (3 * n) : ℝ) * (phi⁻¹) ^ (3 * n) = 1 + (-1 : ℝ) ^ n * (phi⁻¹) ^ (6 * n) := by
  rw [shell_term_formula 3 n]
  have h1 : phi ^ (3 * n) * (phi⁻¹) ^ (3 * n) = 1 := by
    rw [← mul_pow, mul_inv_cancel₀ phi_ne_zero, one_pow]
  have h2 : (-1 : ℝ) ^ (3 * n) = (-1 : ℝ) ^ n := by
    rw [pow_mul]
    norm_num
  have h3 : (3 + 3) * n = 6 * n := by ring
  rw [h1, h2, h3]

/-- Exact shell partial sum decomposition on the critical `k = 3` tower:
    `S_3(c, M) = c · (M + 1) + c · R(M)` with `|R(M)| ≤ (1 - φ^{-6})⁻¹`. -/
lemma crit_shellCumSum_bound (c : ℝ) (M : ℕ) :
    |shellCumSum 3 c M - c * ((M : ℝ) + 1)| ≤ |c| * (1 - (phi⁻¹) ^ 6)⁻¹ := by
  have hrew : shellCumSum 3 c M - c * ((M : ℝ) + 1) =
      c * ∑ n ∈ Finset.range (M + 1), (-1 : ℝ) ^ n * (phi⁻¹) ^ (6 * n) := by
    unfold shellCumSum
    have hsum : ∑ n ∈ Finset.range (M + 1), (lucas (3 * n) : ℝ) * (c * (phi⁻¹) ^ (3 * n)) =
        c * ∑ n ∈ Finset.range (M + 1), (1 + (-1 : ℝ) ^ n * (phi⁻¹) ^ (6 * n)) := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun n _ => ?_
      have ht := crit_shell_term n
      calc (lucas (3 * n) : ℝ) * (c * (phi⁻¹) ^ (3 * n))
          = c * ((lucas (3 * n) : ℝ) * (phi⁻¹) ^ (3 * n)) := by ring
        _ = c * (1 + (-1 : ℝ) ^ n * (phi⁻¹) ^ (6 * n)) := by rw [ht]
    rw [hsum, Finset.sum_add_distrib]
    simp only [Finset.sum_const, Finset.card_range, nsmul_eq_mul, mul_one, Nat.cast_add, Nat.cast_one]
    ring
  rw [hrew, abs_mul]
  apply mul_le_mul_of_nonneg_left _ (abs_nonneg c)
  have h1 : |∑ n ∈ Finset.range (M + 1), (-1 : ℝ) ^ n * (phi⁻¹) ^ (6 * n)| ≤
      ∑ n ∈ Finset.range (M + 1), ((phi⁻¹) ^ 6) ^ n := by
    refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
    refine Finset.sum_le_sum fun n _ => ?_
    rw [abs_mul, abs_pow, abs_neg, abs_one, one_pow, one_mul,
      abs_of_nonneg (pow_nonneg phi_inv_pos.le _), pow_mul]
  have hr0 : (0 : ℝ) ≤ (phi⁻¹) ^ 6 := pow_nonneg phi_inv_pos.le 6
  have hr1 : (phi⁻¹) ^ 6 < 1 := pow_lt_one₀ phi_inv_pos.le phi_inv_lt_one (by norm_num)
  exact h1.trans (geom_sum_le_inv_one_sub hr0 hr1 (M + 1))

/-- Exact mode-count sandwich on the critical `k = 3` tower:
    `φ^{3M} ≤ K_3(M) ≤ (φ³ + 2) · φ^{3M}` for every `M : ℕ`. -/
lemma crit_shellCumCount_sandwich (M : ℕ) :
    phi ^ (3 * M) ≤ (shellCumCount 3 M : ℝ) ∧
    (shellCumCount 3 M : ℝ) ≤ (phi ^ 3 + 2) * phi ^ (3 * M) := by
  constructor
  · cases M with
    | zero =>
      simp [shellCumCount, lucas]
    | succ m =>
      unfold shellCumCount
      push_cast
      have h0 : 0 ∈ Finset.range (m + 2) := Finset.mem_range.mpr (by omega)
      have hm : m + 1 ∈ Finset.range (m + 2) := Finset.mem_range.mpr (by omega)
      have hne : (0 : ℕ) ≠ m + 1 := by omega
      have hpair : (lucas 0 : ℝ) + (lucas (3 * (m + 1)) : ℝ) ≤
          ∑ n ∈ Finset.range (m + 2), (lucas (3 * n) : ℝ) := by
        have hsub : ({0, m + 1} : Finset ℕ) ⊆ Finset.range (m + 2) := by
          intro x hx
          simp only [Finset.mem_insert, Finset.mem_singleton] at hx
          rcases hx with rfl | rfl <;> assumption
        have hle := Finset.sum_le_sum_of_subset_of_nonneg (f := fun n => (lucas (3 * n) : ℝ)) hsub (fun i _ _ => Nat.cast_nonneg _)
        rw [Finset.sum_pair hne] at hle
        simpa using hle
      refine le_trans ?_ hpair
      rw [lucas_binet (3 * (m + 1))]
      have hL0 : (lucas 0 : ℝ) = 2 := by simp [lucas]
      have hpsi : -1 ≤ psi ^ (3 * (m + 1)) := by
        have habs : |psi ^ (3 * (m + 1))| ≤ 1 := by
          rw [abs_pow, abs_psi_eq_phi_inv]
          exact pow_le_one₀ phi_inv_pos.le phi_inv_lt_one.le
        exact (abs_le.mp habs).1
      linarith
  · unfold shellCumCount
    push_cast
    have hsplit : ∑ n ∈ Finset.range (M + 1), (lucas (3 * n) : ℝ) =
        (∑ n ∈ Finset.range (M + 1), (phi ^ 3) ^ n) +
        (∑ n ∈ Finset.range (M + 1), psi ^ (3 * n)) := by
      rw [← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun n _ => ?_
      rw [lucas_binet, pow_mul]
    rw [hsplit]
    have hgeom1 : ∑ n ∈ Finset.range (M + 1), (phi ^ 3) ^ n ≤ 2 * phi ^ (3 * M) := by
      have hne : phi ^ 3 ≠ 1 := ne_of_gt phi_cube_gt_one
      rw [geom_sum_eq hne]
      have hden : 0 < phi ^ 3 - 1 := sub_pos.mpr phi_cube_gt_one
      rw [div_le_iff₀ hden]
      have hpow : (phi ^ 3) ^ (M + 1) = phi ^ 3 * phi ^ (3 * M) := by
        rw [pow_succ, pow_mul, mul_comm]
      rw [hpow]
      have hposM : 0 < phi ^ (3 * M) := pow_pos phi_pos _
      have hgt2 : (2 : ℝ) ≤ phi ^ 3 - 2 := by linarith [phi_cube_gt_four]
      nlinarith
    have hgeom2 : ∑ n ∈ Finset.range (M + 1), psi ^ (3 * n) ≤ 2 := by
      have h1 : ∑ n ∈ Finset.range (M + 1), psi ^ (3 * n) ≤
          ∑ n ∈ Finset.range (M + 1), ((phi⁻¹) ^ 3) ^ n := by
        refine Finset.sum_le_sum fun n _ => ?_
        have habs : |psi ^ (3 * n)| = ((phi⁻¹) ^ 3) ^ n := by
          rw [abs_pow, abs_psi_eq_phi_inv, pow_mul]
        exact (le_abs_self _).trans_eq habs
      have h2 := geom_sum_le_inv_one_sub (pow_nonneg phi_inv_pos.le 3) phi_inv_cube_lt_one (M + 1)
      have h3 : (1 - (phi⁻¹) ^ 3)⁻¹ ≤ 2 := by
        have hinv4 : (phi⁻¹) ^ 3 ≤ 1 / 4 := by
          rw [inv_pow]
          have h4 := phi_cube_gt_four
          rw [inv_le_iff_one_le_mul₀ (pow_pos phi_pos 3)]
          linarith
        have hpos : (0 : ℝ) < 1 - (phi⁻¹) ^ 3 := by linarith
        rw [inv_le_iff_one_le_mul₀ hpos]
        linarith
      exact h1.trans (h2.trans h3)
    have h1le : (1 : ℝ) ≤ phi ^ (3 * M) := one_le_pow₀ phi_gt_one.le
    have h4 := phi_cube_gt_four
    nlinarith

/-- Logarithmic sandwich for `K_3(M)`:
    `3 M log φ ≤ log K_3(M) ≤ 3 M log φ + log (φ³ + 2)`. -/
lemma log_crit_shellCumCount_sandwich (M : ℕ) :
    3 * (M : ℝ) * Real.log phi ≤ Real.log (shellCumCount 3 M : ℝ) ∧
    Real.log (shellCumCount 3 M : ℝ) ≤ 3 * (M : ℝ) * Real.log phi + Real.log (phi ^ 3 + 2) := by
  have hsand := crit_shellCumCount_sandwich M
  have hKpos : (0 : ℝ) < (shellCumCount 3 M : ℝ) :=
    Nat.cast_pos.mpr (lt_of_lt_of_le (by norm_num) (shellCumCount_ge_two 3 M))
  have hpowpos : (0 : ℝ) < phi ^ (3 * M) := pow_pos phi_pos _
  have hCpos : (0 : ℝ) < phi ^ 3 + 2 := by linarith [phi_cube_gt_four]
  constructor
  · have h := Real.log_le_log hpowpos hsand.1
    rw [Real.log_pow] at h
    have hcast : ((3 * M : ℕ) : ℝ) * Real.log phi = 3 * (M : ℝ) * Real.log phi := by
      push_cast; ring
    linarith
  · have h := Real.log_le_log hKpos hsand.2
    rw [Real.log_mul (ne_of_gt hCpos) (ne_of_gt hpowpos), Real.log_pow] at h
    have hcast : ((3 * M : ℕ) : ℝ) * Real.log phi = 3 * (M : ℝ) * Real.log phi := by
      push_cast; ring
    linarith

/-!
## Part 4: Concrete Infinite-Dimensional Singular-Value Sequence `critSV c` & Full Connes-Measurability
-/

lemma critShellOf_exists (j : ℕ) : ∃ n : ℕ, j < shellCumCount 3 n :=
  ⟨j, lt_of_lt_of_le (Nat.lt_succ_self j) (shellCumCount_ge_succ 3 j)⟩

/-- Shell index of the `j`-th singular value (0-indexed): the smallest `n : ℕ` with `j < K_3(n)`. -/
def critShellOf (j : ℕ) : ℕ :=
  Nat.find (critShellOf_exists j)

lemma critShellOf_spec (j : ℕ) : j < shellCumCount 3 (critShellOf j) :=
  Nat.find_spec (critShellOf_exists j)

lemma critShellOf_min {j n : ℕ} (h : n < critShellOf j) : shellCumCount 3 n ≤ j :=
  not_lt.mp (Nat.find_min (critShellOf_exists j) h)

lemma shellCumCount_strictMono (k : ℕ) : StrictMono (shellCumCount k) := by
  refine strictMono_nat_of_lt_succ fun M => ?_
  change shellCumCount k M < shellCumCount k (M + 1)
  unfold shellCumCount
  rw [Finset.sum_range_succ (fun n => lucas (k * n)) (M + 1)]
  have hpos : 0 < lucas (k * (M + 1)) := lucas_pos _
  omega

lemma critShellOf_mono : Monotone critShellOf := by
  intro i j hij
  by_contra hlt
  push Not at hlt
  have h1 : shellCumCount 3 (critShellOf j) ≤ i := critShellOf_min hlt
  have h2 : j < shellCumCount 3 (critShellOf j) := critShellOf_spec j
  omega

lemma critShellOf_eq_iff (j n : ℕ) :
    critShellOf j = n ↔
      j < shellCumCount 3 n ∧ ∀ m < n, shellCumCount 3 m ≤ j := by
  constructor
  · rintro rfl
    exact ⟨critShellOf_spec j, fun m hm => critShellOf_min hm⟩
  · rintro ⟨h1, h2⟩
    have hle : critShellOf j ≤ n := Nat.find_le h1
    by_contra hne
    have hlt : critShellOf j < n := lt_of_le_of_ne hle hne
    have := h2 (critShellOf j) hlt
    have := critShellOf_spec j
    omega

/-- Number of indices `j ∈ range (K_3(M))` lying on shell `n ≤ M` is exactly `L_{3n}`. -/
lemma critShell_card_in_range (M n : ℕ) (hn : n ≤ M) :
    ((Finset.range (shellCumCount 3 M)).filter (fun j => critShellOf j = n)).card =
      lucas (3 * n) := by
  cases n with
  | zero =>
    have hset : (Finset.range (shellCumCount 3 M)).filter (fun j => critShellOf j = 0) =
        Finset.range (shellCumCount 3 0) := by
      ext j
      simp only [Finset.mem_filter, Finset.mem_range, critShellOf_eq_iff]
      constructor
      · rintro ⟨_, h1, _⟩; exact h1
      · intro h1
        have hle : shellCumCount 3 0 ≤ shellCumCount 3 M :=
          (shellCumCount_strictMono 3).monotone (Nat.zero_le M)
        exact ⟨lt_of_lt_of_le h1 hle, h1, fun m hm => by omega⟩
    rw [hset, Finset.card_range]
    simp [shellCumCount]
  | succ m =>
    have hset : (Finset.range (shellCumCount 3 M)).filter (fun j => critShellOf j = m + 1) =
        Finset.Ico (shellCumCount 3 m) (shellCumCount 3 (m + 1)) := by
      ext j
      simp only [Finset.mem_filter, Finset.mem_range, Finset.mem_Ico, critShellOf_eq_iff]
      constructor
      · rintro ⟨_, h1, h2⟩
        exact ⟨h2 m (Nat.lt_succ_self m), h1⟩
      · rintro ⟨hlo, hhi⟩
        have hle : shellCumCount 3 (m + 1) ≤ shellCumCount 3 M :=
          (shellCumCount_strictMono 3).monotone hn
        refine ⟨lt_of_lt_of_le hhi hle, hhi, fun r hr => ?_⟩
        have hrm : r ≤ m := Nat.lt_succ_iff.mp hr
        exact le_trans ((shellCumCount_strictMono 3).monotone hrm) hlo
    rw [hset, Nat.card_Ico]
    unfold shellCumCount
    rw [Finset.sum_range_succ (fun n => lucas (3 * n)) (m + 1)]
    omega

/-- **Concrete infinite singular-value sequence `critSV c : ℕ → ℝ`** of the critical `φ³`-Perron
    weak-Schatten operator `T_{φ³}(c)`: `L_{3n}` copies of `c · φ^{-3n}` on each shell `n`. -/
noncomputable def critSV (c : ℝ) (j : ℕ) : ℝ :=
  c * (phi⁻¹) ^ (3 * critShellOf j)

lemma critSV_one_nonneg (j : ℕ) : 0 ≤ critSV 1 j :=
  mul_nonneg zero_le_one (pow_nonneg phi_inv_pos.le _)

/-- For `c ≥ 0`, `critSV c` is nonnegative and monotone nonincreasing (`Antitone`). -/
theorem critSV_antitone {c : ℝ} (hc : 0 ≤ c) : Antitone (critSV c) := by
  intro i j hij
  unfold critSV
  apply mul_le_mul_of_nonneg_left _ hc
  exact pow_le_pow_of_le_one phi_inv_pos.le phi_inv_lt_one.le
    (Nat.mul_le_mul_left 3 (critShellOf_mono hij))

/-- Exact sum of `critSV c` over the first `K_3(M)` singular values equals `shellCumSum 3 c M`. -/
theorem sum_critSV_at_shell (c : ℝ) (M : ℕ) :
    ∑ j ∈ Finset.range (shellCumCount 3 M), critSV c j = shellCumSum 3 c M := by
  have hmaps : ∀ j ∈ Finset.range (shellCumCount 3 M), critShellOf j ∈ Finset.range (M + 1) := by
    intro j hj
    rw [Finset.mem_range] at hj ⊢
    have hle : critShellOf j ≤ M := Nat.find_le hj
    omega
  rw [← Finset.sum_fiberwise_of_maps_to (g := critShellOf) (f := critSV c) hmaps]
  unfold shellCumSum
  refine Finset.sum_congr rfl fun n hn => ?_
  have hnM : n ≤ M := Nat.lt_succ_iff.mp (Finset.mem_range.mp hn)
  have hconst : ∑ j ∈ (Finset.range (shellCumCount 3 M)).filter (fun j => critShellOf j = n),
      critSV c j =
      ∑ _j ∈ (Finset.range (shellCumCount 3 M)).filter (fun j => critShellOf j = n),
        (c * (phi⁻¹) ^ (3 * n)) := by
    refine Finset.sum_congr rfl fun j hj => ?_
    have hjn : critShellOf j = n := (Finset.mem_filter.mp hj).2
    simp [critSV, hjn]
  rw [hconst, Finset.sum_const, critShell_card_in_range M n hnM, nsmul_eq_mul]

/-- **Weak-Schatten `ℒ^{1,∞}` pointwise bound**: for `c ≥ 0` and every `j : ℕ`,
    `(j + 1) · critSV c j ≤ (φ³ + 2) · c`. -/
theorem critSV_weak_schatten_bound {c : ℝ} (hc : 0 ≤ c) (j : ℕ) :
    ((j : ℝ) + 1) * critSV c j ≤ (phi ^ 3 + 2) * c := by
  have hj : j + 1 ≤ shellCumCount 3 (critShellOf j) := critShellOf_spec j
  have hjR : (j : ℝ) + 1 ≤ (shellCumCount 3 (critShellOf j) : ℝ) := by exact_mod_cast hj
  have hup := (crit_shellCumCount_sandwich (critShellOf j)).2
  have hpos : 0 ≤ critSV c j := mul_nonneg hc (pow_nonneg phi_inv_pos.le _)
  calc ((j : ℝ) + 1) * critSV c j
      ≤ (shellCumCount 3 (critShellOf j) : ℝ) * critSV c j :=
        mul_le_mul_of_nonneg_right hjR hpos
    _ ≤ ((phi ^ 3 + 2) * phi ^ (3 * critShellOf j)) * (c * (phi⁻¹) ^ (3 * critShellOf j)) :=
        mul_le_mul_of_nonneg_right hup hpos
    _ = (phi ^ 3 + 2) * c * (phi ^ (3 * critShellOf j) * (phi⁻¹) ^ (3 * critShellOf j)) := by ring
    _ = (phi ^ 3 + 2) * c * 1 := by
        rw [← mul_pow, mul_inv_cancel₀ phi_ne_zero, one_pow]
    _ = (phi ^ 3 + 2) * c := mul_one _

/-- **Non-Trace-Class (`T_{φ³}(c) ∉ ℒ¹`)**: for every `c ≠ 0`, `critSV c` is NOT trace-class. -/
theorem critSV_not_trace_class {c : ℝ} (hc : c ≠ 0) : ¬ IsTraceClassSeq (critSV c) := by
  rintro ⟨Mbound, _, hbound⟩
  have hcpos : 0 < |c| := abs_pos.mpr hc
  have hgrow : ∀ M : ℕ, |c| * ((M : ℝ) + 1) - |c| * (1 - (phi⁻¹) ^ 6)⁻¹ ≤ Mbound := by
    intro M
    have h1 := hbound (shellCumCount 3 M)
    have h2 : |shellCumSum 3 c M| ≤ ∑ j ∈ Finset.range (shellCumCount 3 M), |critSV c j| := by
      rw [← sum_critSV_at_shell c M]
      exact Finset.abs_sum_le_sum_abs _ _
    have h3 := crit_shellCumSum_bound c M
    have htri : |c| * ((M : ℝ) + 1) - |shellCumSum 3 c M| ≤
        |shellCumSum 3 c M - c * ((M : ℝ) + 1)| := by
      have habs : |c * ((M : ℝ) + 1)| = |c| * ((M : ℝ) + 1) := by
        rw [abs_mul, abs_of_nonneg (by positivity : (0 : ℝ) ≤ (M : ℝ) + 1)]
      rw [← habs]
      have h := abs_sub_abs_le_abs_sub (c * ((M : ℝ) + 1)) (shellCumSum 3 c M)
      rw [abs_sub_comm] at h
      exact h
    linarith
  obtain ⟨M, hM⟩ := exists_nat_gt (Mbound / |c| + (1 - (phi⁻¹) ^ 6)⁻¹)
  have hstep := hgrow M
  have hmul : Mbound + |c| * (1 - (phi⁻¹) ^ 6)⁻¹ < |c| * (M : ℝ) := by
    have := mul_lt_mul_of_pos_left hM hcpos
    have hrew : |c| * (Mbound / |c| + (1 - (phi⁻¹) ^ 6)⁻¹) =
        Mbound + |c| * (1 - (phi⁻¹) ^ 6)⁻¹ := by
      field_simp [ne_of_gt hcpos]
    linarith
  linarith

/-- **Core Unconditional Dixmier Limit for `c = 1` on ALL `N → ∞`**:
    `dixmierAvg (critSV 1) N → 1 / (3 log φ)` as `N → ∞` (full Connes-measurability). -/
theorem critSV_one_dixmierAvg_tendsto :
    Tendsto (dixmierAvg (critSV 1)) atTop (𝓝 (1 / (3 * Real.log phi))) := by
  set R : ℝ := (1 - (phi⁻¹) ^ 6)⁻¹
  set L : ℝ := Real.log (phi ^ 3 + 2)
  have h3log : 0 < 3 * Real.log phi := mul_pos (by norm_num) log_phi_pos
  have hM_tendsto : Tendsto (fun N : ℕ => critShellOf (N - 1)) atTop atTop := by
    rw [tendsto_atTop_atTop]
    intro b
    refine ⟨shellCumCount 3 b + 1, fun N hN => ?_⟩
    by_contra hlt
    push Not at hlt
    have hle : shellCumCount 3 (critShellOf (N - 1)) ≤ shellCumCount 3 b :=
      (shellCumCount_strictMono 3).monotone (Nat.le_of_lt hlt)
    have hspec := critShellOf_spec (N - 1)
    omega
  have hlower_lim : Tendsto
      (fun M : ℕ => ((M : ℝ) - R) / (3 * (M : ℝ) * Real.log phi + L))
      atTop (𝓝 (1 / (3 * Real.log phi))) := by
    have hnum : Tendsto (fun M : ℕ => 1 - R / (M : ℝ)) atTop (𝓝 (1 - 0)) :=
      tendsto_const_nhds.sub (tendsto_const_nhds.div_atTop tendsto_natCast_atTop_atTop)
    have hden : Tendsto (fun M : ℕ => 3 * Real.log phi + L / (M : ℝ)) atTop
        (𝓝 (3 * Real.log phi + 0)) :=
      tendsto_const_nhds.add (tendsto_const_nhds.div_atTop tendsto_natCast_atTop_atTop)
    have hdiv := hnum.div hden (ne_of_gt (by linarith))
    simp only [sub_zero, add_zero] at hdiv
    refine hdiv.congr' ?_
    filter_upwards [eventually_ge_atTop 1] with M hM
    simp only [Pi.div_apply]
    have hMne : (M : ℝ) ≠ 0 := by positivity
    field_simp [hMne]
  have hupper_lim : Tendsto
      (fun M : ℕ => ((M : ℝ) + 1 + R) / (3 * ((M : ℝ) - 1) * Real.log phi))
      atTop (𝓝 (1 / (3 * Real.log phi))) := by
    have hnum : Tendsto (fun M : ℕ => 1 + (1 + R) / (M : ℝ)) atTop (𝓝 (1 + 0)) :=
      tendsto_const_nhds.add (tendsto_const_nhds.div_atTop tendsto_natCast_atTop_atTop)
    have hden : Tendsto (fun M : ℕ => 3 * Real.log phi - (3 * Real.log phi) / (M : ℝ)) atTop
        (𝓝 (3 * Real.log phi - 0)) :=
      tendsto_const_nhds.sub (tendsto_const_nhds.div_atTop tendsto_natCast_atTop_atTop)
    have hdiv := hnum.div hden (ne_of_gt (by linarith))
    simp only [sub_zero, add_zero] at hdiv
    refine hdiv.congr' ?_
    filter_upwards [eventually_ge_atTop 2] with M hM
    simp only [Pi.div_apply]
    have hMne : (M : ℝ) ≠ 0 := by positivity
    field_simp [hMne]
    ring
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le'
    (hlower_lim.comp hM_tendsto) (hupper_lim.comp hM_tendsto) ?_ ?_
  · have hM2 : ∀ᶠ N in atTop, 2 ≤ critShellOf (N - 1) :=
      hM_tendsto.eventually (eventually_ge_atTop 2)
    filter_upwards [hM2, eventually_ge_atTop 2] with N hMN hN2
    set M := critShellOf (N - 1)
    have hM1 : 1 ≤ M := by omega
    have hlo_idx : shellCumCount 3 (M - 1) ≤ N := by
      have h1 : shellCumCount 3 (M - 1) ≤ N - 1 := critShellOf_min (j := N - 1) (n := M - 1) (by omega)
      omega
    have hhi_idx : N ≤ shellCumCount 3 M := by
      have h1 : N - 1 < shellCumCount 3 M := critShellOf_spec (N - 1)
      omega
    have hsum_lo : shellCumSum 3 1 (M - 1) ≤ ∑ j ∈ Finset.range N, critSV 1 j := by
      rw [← sum_critSV_at_shell 1 (M - 1)]
      exact Finset.sum_le_sum_of_subset_of_nonneg (Finset.range_mono hlo_idx)
        (fun j _ _ => critSV_one_nonneg j)
    have hS_lo : (M : ℝ) - R ≤ shellCumSum 3 1 (M - 1) := by
      have hb := (abs_le.mp (crit_shellCumSum_bound 1 (M - 1))).1
      have hcast : ((M - 1 : ℕ) : ℝ) + 1 = (M : ℝ) := by
        rw [Nat.cast_sub hM1, Nat.cast_one]; ring
      rw [hcast, one_mul, abs_one, one_mul] at hb
      linarith
    have hlog_pos : 0 < Real.log (N : ℝ) :=
      Real.log_pos (by exact_mod_cast (show 1 < N by omega))
    have hlog_hi : Real.log (N : ℝ) ≤ 3 * (M : ℝ) * Real.log phi + L := by
      have h1 : Real.log (N : ℝ) ≤ Real.log (shellCumCount 3 M : ℝ) :=
        Real.log_le_log (by positivity) (by exact_mod_cast hhi_idx)
      exact h1.trans (log_crit_shellCumCount_sandwich M).2
    have hden_pos : 0 < 3 * (M : ℝ) * Real.log phi + L := lt_of_lt_of_le hlog_pos hlog_hi
    unfold dixmierAvg
    by_cases hnum : 0 ≤ (M : ℝ) - R
    · calc ((M : ℝ) - R) / (3 * (M : ℝ) * Real.log phi + L)
          ≤ ((M : ℝ) - R) / Real.log (N : ℝ) :=
            div_le_div_of_nonneg_left hnum hlog_pos hlog_hi
        _ ≤ (∑ j ∈ Finset.range N, critSV 1 j) / Real.log (N : ℝ) :=
            div_le_div_of_nonneg_right (hS_lo.trans hsum_lo) hlog_pos.le
    · push Not at hnum
      have hneg : ((M : ℝ) - R) / (3 * (M : ℝ) * Real.log phi + L) ≤ 0 :=
        div_nonpos_of_nonpos_of_nonneg hnum.le hden_pos.le
      have hnonneg : 0 ≤ (∑ j ∈ Finset.range N, critSV 1 j) / Real.log (N : ℝ) :=
        div_nonneg (Finset.sum_nonneg fun j _ => critSV_one_nonneg j) hlog_pos.le
      exact hneg.trans hnonneg
  · have hM2 : ∀ᶠ N in atTop, 2 ≤ critShellOf (N - 1) :=
      hM_tendsto.eventually (eventually_ge_atTop 2)
    filter_upwards [hM2, eventually_ge_atTop 2] with N hMN hN2
    set M := critShellOf (N - 1)
    have hM1 : 1 ≤ M := by omega
    have hlo_idx : shellCumCount 3 (M - 1) ≤ N := by
      have h1 : shellCumCount 3 (M - 1) ≤ N - 1 := critShellOf_min (j := N - 1) (n := M - 1) (by omega)
      omega
    have hhi_idx : N ≤ shellCumCount 3 M := by
      have h1 : N - 1 < shellCumCount 3 M := critShellOf_spec (N - 1)
      omega
    have hsum_hi : ∑ j ∈ Finset.range N, critSV 1 j ≤ shellCumSum 3 1 M := by
      rw [← sum_critSV_at_shell 1 M]
      exact Finset.sum_le_sum_of_subset_of_nonneg (Finset.range_mono hhi_idx)
        (fun j _ _ => critSV_one_nonneg j)
    have hS_hi : shellCumSum 3 1 M ≤ (M : ℝ) + 1 + R := by
      have hb := (abs_le.mp (crit_shellCumSum_bound 1 M)).2
      rw [one_mul, abs_one, one_mul] at hb
      linarith
    have hlog_lo : 3 * ((M : ℝ) - 1) * Real.log phi ≤ Real.log (N : ℝ) := by
      have h1 : Real.log (shellCumCount 3 (M - 1) : ℝ) ≤ Real.log (N : ℝ) :=
        Real.log_le_log (Nat.cast_pos.mpr (lt_of_lt_of_le (by norm_num) (shellCumCount_ge_two 3 (M - 1))))
          (by exact_mod_cast hlo_idx)
      have h2 := (log_crit_shellCumCount_sandwich (M - 1)).1
      rw [Nat.cast_sub hM1, Nat.cast_one] at h2
      exact h2.trans h1
    have hden_pos : 0 < 3 * ((M : ℝ) - 1) * Real.log phi := by
      have hMgt : (1 : ℝ) < (M : ℝ) := by exact_mod_cast (show 1 < M by omega)
      exact mul_pos (mul_pos (by norm_num) (sub_pos.mpr hMgt)) log_phi_pos
    have hlog_pos : 0 < Real.log (N : ℝ) := lt_of_lt_of_le hden_pos hlog_lo
    have hsum_nonneg : 0 ≤ ∑ j ∈ Finset.range N, critSV 1 j :=
      Finset.sum_nonneg fun j _ => critSV_one_nonneg j
    unfold dixmierAvg
    calc (∑ j ∈ Finset.range N, critSV 1 j) / Real.log (N : ℝ)
        ≤ ((M : ℝ) + 1 + R) / Real.log (N : ℝ) :=
          div_le_div_of_nonneg_right (hsum_hi.trans hS_hi) hlog_pos.le
      _ ≤ ((M : ℝ) + 1 + R) / (3 * ((M : ℝ) - 1) * Real.log phi) :=
          div_le_div_of_nonneg_left (hsum_nonneg.trans (hsum_hi.trans hS_hi)) hden_pos hlog_lo

/-- **Full Unconditional Dixmier Trace Theorem (`critSV c`, arbitrary `c : ℝ`)**:
    For every `c ∈ ℝ`, `dixmierAvg (critSV c) N → c / (3 log φ)` as `N → ∞`. -/
theorem critSV_dixmierAvg_tendsto (c : ℝ) :
    Tendsto (dixmierAvg (critSV c)) atTop (𝓝 (c / (3 * Real.log phi))) := by
  have hscale : dixmierAvg (critSV c) = fun N => c * dixmierAvg (critSV 1) N := by
    funext N
    unfold dixmierAvg critSV
    rw [← mul_div_assoc, Finset.mul_sum]
    congr 1
    refine Finset.sum_congr rfl fun j _ => by ring
  rw [hscale]
  have h := critSV_one_dixmierAvg_tendsto.const_mul c
  rw [mul_one_div] at h
  exact h

/-- Canonical `φ³`-logarithmic Dixmier average `∑_{j<N} μ_j / log_{φ³}(N)`. -/
noncomputable def phi3DixmierAvg (μ : ℕ → ℝ) (N : ℕ) : ℝ :=
  (∑ j ∈ Finset.range N, μ j) / phi3Log (N : ℝ)

/-- **Exact `ℚ(φ)`-Preserving Tower Dixmier Trace (`log_{φ³}` normalization)**:
    In the canonical `φ³`-tower logarithm `log_{φ³}(N) = log N / (3 log φ)`, the Dixmier
    trace of `critSV c` converges unconditionally to `c` with NO transcendental factor. -/
theorem critSV_phi3DixmierAvg_tendsto (c : ℝ) :
    Tendsto (phi3DixmierAvg (critSV c)) atTop (𝓝 c) := by
  have hrew : phi3DixmierAvg (critSV c) = fun N => (3 * Real.log phi) * dixmierAvg (critSV c) N := by
    funext N
    unfold phi3DixmierAvg phi3Log dixmierAvg
    rw [div_div_eq_mul_div, mul_comm, mul_div_assoc]
  rw [hrew]
  have h := (critSV_dixmierAvg_tendsto c).const_mul (3 * Real.log phi)
  have hne : 3 * Real.log phi ≠ 0 := ne_of_gt (mul_pos (by norm_num) log_phi_pos)
  simpa [mul_div_cancel₀ c hne] using h

/-- **Trace-Class Feshbach Memory Invariance on `T_{φ³}(c)`**:
    Adding ANY trace-class memory perturbation `r ∈ ℒ¹` leaves both the natural and
    `φ³`-logarithmic Dixmier traces of `critSV c` strictly unchanged. -/
theorem critSV_add_trace_class_invariant (c : ℝ) {r : ℕ → ℝ} (hr : IsTraceClassSeq r) :
    Tendsto (dixmierAvg (fun j => critSV c j + r j)) atTop (𝓝 (c / (3 * Real.log phi))) ∧
    Tendsto (phi3DixmierAvg (fun j => critSV c j + r j)) atTop (𝓝 c) := by
  have h1 := dixmierAvg_add_trace_class_invariant (critSV_dixmierAvg_tendsto c) hr
  refine ⟨h1, ?_⟩
  have hrew : phi3DixmierAvg (fun j => critSV c j + r j) =
      fun N => (3 * Real.log phi) * dixmierAvg (fun j => critSV c j + r j) N := by
    funext N
    unfold phi3DixmierAvg phi3Log dixmierAvg
    rw [div_div_eq_mul_div, mul_comm, mul_div_assoc]
  rw [hrew]
  have hne : 3 * Real.log phi ≠ 0 := ne_of_gt (mul_pos (by norm_num) log_phi_pos)
  simpa [mul_div_cancel₀ c hne] using h1.const_mul (3 * Real.log phi)

/-!
## Part 5: Master Closure & D0 Invariant Specializations
-/

/-- **Master Criticality & Perron-`φ³` Origin Theorem (`D0-PERRON-PHI3-NORMALIZATION-ORIGIN-001` &
    `D0-ALPHA-FESHBACH-DIXMIER-OWNER-001`)**:
    Among all Fibonacci-power carriers `M_φ^k` (`m_n(k) = Tr(M_φ^{kn}) = L_{kn}`) paired with D0's
    `φ^{-3n}` weight decay:
    1. `k < 3` is trace-class (`ℒ¹`, Dixmier trace `= 0`),
    2. `k = 3` (`Tr(M_φ^{3n}) = L_{3n}`, Perron eigenvalue `φ³ = 2φ + 1`, matching `activeRank = 3`)
       is the UNIQUE critical carrier in `ℒ^{1,∞} \ ℒ¹` with unconditional Dixmier limit
       `c / (3 log φ)` (and exact `c` in `log_{φ³}`),
    3. `k > 3` diverges to `+∞` (outside `ℒ^{1,∞}`). -/
theorem critical_phi3_perron_dichotomy {c : ℝ} (hc : 0 < c) :
    (∀ k < 3, Tendsto (shellDixmierAvg k c) atTop (𝓝 0)) ∧
    (¬ IsTraceClassSeq (critSV c)) ∧
    (∀ j : ℕ, ((j : ℝ) + 1) * critSV c j ≤ (phi ^ 3 + 2) * c) ∧
    Tendsto (dixmierAvg (critSV c)) atTop (𝓝 (c / (3 * Real.log phi))) ∧
    Tendsto (phi3DixmierAvg (critSV c)) atTop (𝓝 c) ∧
    (∀ k, 3 < k → Tendsto (shellDixmierAvg k c) atTop atTop) :=
  ⟨fun _ hk => subcritical_shell_dixmier_zero hk c,
   critSV_not_trace_class (ne_of_gt hc),
   critSV_weak_schatten_bound hc.le,
   critSV_dixmierAvg_tendsto c,
   critSV_phi3DixmierAvg_tendsto c,
   fun _ hk => supercritical_shell_dixmier_diverges hk hc⟩

/-- Direct instantiation on the three D0 spectral invariants (`μ₂ = 12288/5`,
    `α_alg⁻¹ = 159739/5 - (294902/15)φ`, and `Δ_α = -156109/5 + (289442/15)φ`). -/
theorem d0_alpha_critical_phi3_dixmier_realizations :
    Tendsto (phi3DixmierAvg (critSV (12288 / 5))) atTop (𝓝 (12288 / 5)) ∧
    Tendsto (phi3DixmierAvg (critSV feshbachFiniteResidue)) atTop
      (𝓝 (159739 / 5 - 294902 / 15 * phi)) ∧
    Tendsto (phi3DixmierAvg (critSV deltaAlphaSeam)) atTop
      (𝓝 (-156109 / 5 + 289442 / 15 * phi)) ∧
    Tendsto (dixmierAvg (critSV deltaAlphaSeam)) atTop
      (𝓝 (deltaAlphaSeam / (3 * Real.log phi))) := by
  refine ⟨critSV_phi3DixmierAvg_tendsto (12288 / 5), ?_, ?_, critSV_dixmierAvg_tendsto deltaAlphaSeam⟩
  · simpa [feshbach_residue_value] using critSV_phi3DixmierAvg_tendsto feshbachFiniteResidue
  · simpa [deltaAlphaSeam] using critSV_phi3DixmierAvg_tendsto deltaAlphaSeam

end D0.Spectral.CriticalPhi3DixmierClosure
