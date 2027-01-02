import D0.Spectral.WeakSchattenDixmierTrace
import D0.Spectral.PerronPhi3Carrier
import D0.Spectral.AlphaFeshbachDixmierOwner

/-!
# Integer Fibonacci Operator Counting & Full `ℕ` Dixmier Measurability Bridge

Directly attacks the open cross-book transition between Books 02, 03, and 06
(`D0-PERRON-PHI3-NORMALIZATION-ORIGIN-001` & `D0-ALPHA-FESHBACH-DIXMIER-OWNER-001`):

`D0.Spectral.PerronPhi3Carrier` noted that `α = φ³` is irrational, so its geometric sum
`count K = ∑ α^N` was only a real-valued proxy rather than an integer eigenvalue counting
function of an actual operator, and its limit was taken only along the geometric subsequence `K`.

Here we close that operator-counting gap constructively with **exact natural-number
multiplicities** drawn from the canonical Fibonacci transfer matrix `F = !![1, 1; 1, 0]`:

1. **Exact Integer Path-Counting Multiplicities (`trace_fibMat3_pow`, `lucas3_binet`)**:
   - Defines `fibMat3 := !![1, 1; 1, 0] ^ 3 = !![3, 2; 2, 1]` and the integer Lucas sequence
     `lucas3 0 = 2`, `lucas3 1 = 4`, `lucas3 (k + 2) = 4 * lucas3 (k + 1) + lucas3 k`.
   - Proves via Cayley–Hamilton (`fibMat3 ^ 2 = 4 • fibMat3 + 1`) that
     `Matrix.trace (fibMat3 ^ k) = lucas3 k` for every `k : ℕ`, and proves the exact Binet
     formula `(lucas3 k : ℝ) = (φ³)^k + (-φ⁻³)^k`.

2. **True Integer Eigenvalue Counting & Full `ℕ` Singular-Value Sequence (`fibSingularVal`)**:
   - Defines the exact integer cumulative multiplicity `cumCount K = ∑_{k < K} lucas3 k ∈ ℕ`
     and the true operator singular-value sequence `fibSingularVal c n = c / lucas3 (levelOf n)`
     on `⨁_{k=0}^∞ ℂ^{lucas3 k}`, where each level `k` has exact integer multiplicity `lucas3 k`
     and level trace `lucas3 k * (c / lucas3 k) = c`.
   - Proves exact level partial sums `∑_{n < cumCount K} fibSingularVal c n = c * K` and
     two-sided logarithmic bounds for EVERY intermediate `N ∈ ℕ` (not just the subsequence `cumCount K`).

3. **Full `ℕ` Dixmier Measurability & Feshbach Archive Perturbation Invariance**:
   - Proves unconditional convergence of `dixmierAvg (fibSingularVal c)` along ALL `N : ℕ`
     (`fibSingularVal_dixmier_limit`):
       `Tendsto (dixmierAvg (fibSingularVal c)) atTop (𝓝 (c / (3 * Real.log phi)))`.
   - Proves that adding ANY finite-rank (in particular, the 30-dim Feshbach archive block)
     or trace-class perturbation `r ∈ ℒ¹` leaves the full-`ℕ` Dixmier trace strictly invariant
     (`fibSingularVal_add_trace_class_dixmier_limit`), and proves the exact normalization
     characterization `Tendsto (dixmierAvg (fibSingularVal c + r)) atTop (𝓝 y) ↔ c = 3 * y * log φ`
     (`fibSingularVal_dixmier_normalization_iff`).

Epistemic boundary: `GR_closed=false`. Proves the exact integer-multiplicity operator counting
and full-`ℕ` Dixmier measurability bridge; deriving the physical amplitude `c` from first
principles without referencing the target `Δ_α` remains an explicit scientific boundary.
Zero `sorry`, zero custom `axiom`, zero `native_decide`.
-/

namespace D0.Spectral.IntegerFibonacciDixmierBridge

open D0
open D0.Spectral
open D0.Spectral.WeakSchattenDixmierTrace
open D0.Spectral.PerronPhi3Carrier
open Filter Topology Finset Matrix

/-! ## Part 1: Canonical Fibonacci Transfer Matrix `F³`, Cayley–Hamilton & Exact Binet Formula -/

/-- Canonical `2 × 2` Fibonacci transfer matrix `F = !![1, 1; 1, 0]` over `ℕ`. -/
def fibMat : Matrix (Fin 2) (Fin 2) ℕ := !![1, 1; 1, 0]

/-- Third power `F³ = !![3, 2; 2, 1]` corresponding to Perron growth `α = φ³`. -/
def fibMat3 : Matrix (Fin 2) (Fin 2) ℕ := fibMat ^ 3

lemma fibMat3_eq : fibMat3 = !![3, 2; 2, 1] := by
  unfold fibMat3 fibMat
  ext i j
  fin_cases i <;> fin_cases j <;> decide

/-- Exact Cayley–Hamilton recurrence for `F³`: `(F³)² = 4 • F³ + I₂`. -/
theorem fibMat3_sq_eq : fibMat3 ^ 2 = 4 • fibMat3 + (1 : Matrix (Fin 2) (Fin 2) ℕ) := by
  rw [fibMat3_eq]
  ext i j
  fin_cases i <;> fin_cases j <;> decide

/-- Exact integer multiplicity sequence `d_k = L_{3k} = Tr(F^{3k}) ∈ ℕ`:
    `d_0 = 2`, `d_1 = 4`, `d_{k+2} = 4 d_{k+1} + d_k`. -/
def lucas3 : ℕ → ℕ
  | 0 => 2
  | 1 => 4
  | k + 2 => 4 * lucas3 (k + 1) + lucas3 k

theorem lucas3_ge_two : ∀ k : ℕ, 2 ≤ lucas3 k
  | 0 => by decide
  | 1 => by decide
  | k + 2 => by
      have h1 := lucas3_ge_two (k + 1)
      have h0 := lucas3_ge_two k
      simp only [lucas3]
      omega

theorem lucas3_pos (k : ℕ) : 0 < lucas3 k := lt_of_lt_of_le (by decide) (lucas3_ge_two k)

/-- **Exact Operator Path-Counting Theorem**:
    `lucas3 k` is literally the trace `Tr((F³)^k)` (number of closed `3k`-step loops on the
    canonical Fibonacci graph). -/
theorem trace_fibMat3_pow : ∀ k : ℕ, Matrix.trace (fibMat3 ^ k) = lucas3 k
  | 0 => by
      simp [lucas3, Matrix.trace, Matrix.diag, Fin.sum_univ_two]
  | 1 => by
      rw [pow_one, fibMat3_eq]
      simp [lucas3, Matrix.trace, Matrix.diag, Fin.sum_univ_two]
  | k + 2 => by
      have hpow : fibMat3 ^ (k + 2) = 4 • fibMat3 ^ (k + 1) + fibMat3 ^ k := by
        calc fibMat3 ^ (k + 2)
            = fibMat3 ^ k * fibMat3 ^ 2 := by rw [pow_add]
          _ = fibMat3 ^ k * (4 • fibMat3 + 1) := by rw [fibMat3_sq_eq]
          _ = fibMat3 ^ k * (4 • fibMat3) + fibMat3 ^ k * 1 := Matrix.mul_add _ _ _
          _ = 4 • (fibMat3 ^ k * fibMat3) + fibMat3 ^ k := by rw [Matrix.mul_smul, Matrix.mul_one]
          _ = 4 • fibMat3 ^ (k + 1) + fibMat3 ^ k := by rw [← pow_succ]
      rw [hpow, Matrix.trace_add, Matrix.trace_smul, smul_eq_mul,
        trace_fibMat3_pow (k + 1), trace_fibMat3_pow k]
      rfl

/-- Algebraic root identities for `α = φ³` and `-α⁻¹ = -φ⁻³`:
    both satisfy `t² = 4 t + 1` and `α + (-α⁻¹) = 4`. -/
lemma alpha_sub_inv_eq_four : alpha - alpha⁻¹ = 4 := by
  have hphi_pos : 0 < phi := lt_trans zero_lt_one one_lt_phi
  have hphi_ne : phi ≠ 0 := ne_of_gt hphi_pos
  have h1 : phi - phi⁻¹ = 1 := by
    field_simp [hphi_ne]
    linarith [phi_sq]
  have halpha_inv : alpha⁻¹ = phi⁻¹ ^ 3 := by
    unfold alpha; rw [inv_pow]
  rw [halpha_inv]
  unfold alpha
  have hcube : (phi - phi⁻¹) ^ 3 = phi ^ 3 - phi⁻¹ ^ 3 - 3 * (phi - phi⁻¹) := by
    have hprod : phi * phi⁻¹ = 1 := mul_inv_cancel₀ hphi_ne
    calc (phi - phi⁻¹) ^ 3
        = phi ^ 3 - 3 * (phi * phi⁻¹) * (phi - phi⁻¹) - phi⁻¹ ^ 3 := by ring
      _ = phi ^ 3 - 3 * 1 * (phi - phi⁻¹) - phi⁻¹ ^ 3 := by rw [hprod]
      _ = phi ^ 3 - phi⁻¹ ^ 3 - 3 * (phi - phi⁻¹) := by ring
  rw [h1] at hcube
  linarith

lemma alpha_sq_eq : alpha ^ 2 = 4 * alpha + 1 := by
  have hne : alpha ≠ 0 := ne_of_gt alpha_pos
  have h := alpha_sub_inv_eq_four
  have hmul := congr_arg (fun t => t * alpha) h
  dsimp only at hmul
  rw [sub_mul, inv_mul_cancel₀ hne] at hmul
  linarith

lemma neg_alpha_inv_sq_eq : (-alpha⁻¹) ^ 2 = 4 * (-alpha⁻¹) + 1 := by
  have hne : alpha ≠ 0 := ne_of_gt alpha_pos
  have h := alpha_sub_inv_eq_four
  have hmul := congr_arg (fun t => t * (-alpha⁻¹)) h
  dsimp only at hmul
  have hcancel : alpha * (-alpha⁻¹) = -1 := by
    rw [mul_neg, mul_inv_cancel₀ hne]
  have hsq : (-alpha⁻¹) ^ 2 = alpha⁻¹ * alpha⁻¹ := by ring
  nlinarith

/-- **Exact Binet Formula for `lucas3 k`**:
    `(lucas3 k : ℝ) = α^k + (-α⁻¹)^k` for every `k : ℕ`. -/
theorem lucas3_binet : ∀ k : ℕ, (lucas3 k : ℝ) = alpha ^ k + (-alpha⁻¹) ^ k
  | 0 => by simp [lucas3]; norm_num
  | 1 => by
      simp only [lucas3, Nat.cast_ofNat, pow_one]
      linarith [alpha_sub_inv_eq_four]
  | k + 2 => by
      have ih1 := lucas3_binet (k + 1)
      have ih0 := lucas3_binet k
      simp only [lucas3, Nat.cast_add, Nat.cast_mul, Nat.cast_ofNat]
      rw [ih1, ih0]
      have ha : alpha ^ (k + 2) = 4 * alpha ^ (k + 1) + alpha ^ k := by
        calc alpha ^ (k + 2) = alpha ^ k * alpha ^ 2 := by rw [pow_add]
          _ = alpha ^ k * (4 * alpha + 1) := by rw [alpha_sq_eq]
          _ = 4 * (alpha ^ k * alpha) + alpha ^ k := by ring
          _ = 4 * alpha ^ (k + 1) + alpha ^ k := by rw [← pow_succ]
      have hb : (-alpha⁻¹) ^ (k + 2) = 4 * (-alpha⁻¹) ^ (k + 1) + (-alpha⁻¹) ^ k := by
        calc (-alpha⁻¹) ^ (k + 2) = (-alpha⁻¹) ^ k * (-alpha⁻¹) ^ 2 := by rw [pow_add]
          _ = (-alpha⁻¹) ^ k * (4 * (-alpha⁻¹) + 1) := by rw [neg_alpha_inv_sq_eq]
          _ = 4 * ((-alpha⁻¹) ^ k * (-alpha⁻¹)) + (-alpha⁻¹) ^ k := by ring
          _ = 4 * (-alpha⁻¹) ^ (k + 1) + (-alpha⁻¹) ^ k := by rw [← pow_succ]
      linarith

lemma abs_neg_alpha_inv_pow_le_one (k : ℕ) : |(-alpha⁻¹) ^ k| ≤ 1 := by
  rw [abs_pow, abs_neg, abs_of_pos (inv_pos.mpr alpha_pos)]
  have hle : alpha⁻¹ ≤ 1 := inv_le_one_of_one_le₀ alpha_gt_one.le
  exact pow_le_one₀ (inv_pos.mpr alpha_pos).le hle

theorem lucas3_bounds (k : ℕ) :
    alpha ^ k - 1 ≤ (lucas3 k : ℝ) ∧ (lucas3 k : ℝ) ≤ alpha ^ k + 1 := by
  rw [lucas3_binet]
  have habs := abs_le.mp (abs_neg_alpha_inv_pow_le_one k)
  constructor <;> linarith

theorem lucas3_le_two_mul_alpha_pow (k : ℕ) : (lucas3 k : ℝ) ≤ 2 * alpha ^ k := by
  have hpow : (1 : ℝ) ≤ alpha ^ k := one_le_pow₀ alpha_gt_one.le
  linarith [(lucas3_bounds k).2]

/-! ## Part 2: True Integer Eigenvalue Counting `cumCount` & Level Index `levelOf` -/

/-- Exact integer cumulative eigenvalue count through levels `0, 1, …, K - 1`:
    `cumCount K = ∑_{k < K} lucas3 k ∈ ℕ`. -/
def cumCount (K : ℕ) : ℕ := ∑ k ∈ Finset.range K, lucas3 k

lemma cumCount_zero : cumCount 0 = 0 := rfl

lemma cumCount_succ (K : ℕ) : cumCount (K + 1) = cumCount K + lucas3 K :=
  Finset.sum_range_succ lucas3 K

theorem cumCount_strictMono : StrictMono cumCount :=
  strictMono_nat_of_lt_succ fun K => by
    rw [cumCount_succ]
    have := lucas3_pos K
    omega

theorem two_mul_le_cumCount (K : ℕ) : 2 * K ≤ cumCount K := by
  induction K with
  | zero => simp [cumCount]
  | succ k ih =>
    rw [cumCount_succ]
    have := lucas3_ge_two k
    omega

theorem exists_level_gt (n : ℕ) : ∃ K : ℕ, n < cumCount (K + 1) := by
  refine ⟨n, ?_⟩
  have := two_mul_le_cumCount (n + 1)
  omega

/-- Unique level `K = levelOf n` containing the `n`-th singular value:
    `cumCount K ≤ n < cumCount (K + 1)`. -/
noncomputable def levelOf (n : ℕ) : ℕ := Nat.find (exists_level_gt n)

theorem lt_cumCount_levelOf_succ (n : ℕ) : n < cumCount (levelOf n + 1) :=
  Nat.find_spec (exists_level_gt n)

theorem cumCount_levelOf_le (n : ℕ) : cumCount (levelOf n) ≤ n := by
  by_contra! h
  cases hL : levelOf n with
  | zero =>
    rw [hL, cumCount_zero] at h
    omega
  | succ m =>
    rw [hL] at h
    have hmin := Nat.find_min (exists_level_gt n) (show m < levelOf n by omega)
    exact hmin h

theorem levelOf_eq_iff (n K : ℕ) :
    levelOf n = K ↔ cumCount K ≤ n ∧ n < cumCount (K + 1) := by
  constructor
  · rintro rfl
    exact ⟨cumCount_levelOf_le n, lt_cumCount_levelOf_succ n⟩
  · rintro ⟨hle, hlt⟩
    by_contra hne
    rcases lt_or_gt_of_ne hne with hlt' | hgt'
    · have h1 : levelOf n + 1 ≤ K := hlt'
      have h2 : cumCount (levelOf n + 1) ≤ cumCount K := cumCount_strictMono.monotone h1
      have h3 := lt_cumCount_levelOf_succ n
      omega
    · have h1 : K + 1 ≤ levelOf n := hgt'
      have h2 : cumCount (K + 1) ≤ cumCount (levelOf n) := cumCount_strictMono.monotone h1
      have h3 := cumCount_levelOf_le n
      omega

theorem tendsto_levelOf_atTop : Tendsto levelOf atTop atTop := by
  rw [tendsto_atTop_atTop]
  intro B
  refine ⟨cumCount B, fun n hn => ?_⟩
  by_contra! hlt
  have h1 : levelOf n + 1 ≤ B := hlt
  have h2 : cumCount (levelOf n + 1) ≤ cumCount B := cumCount_strictMono.monotone h1
  have h3 := lt_cumCount_levelOf_succ n
  omega

/-- Lower bound on integer cumulative count: for `K ≥ 1`, `α^{K-1} / 2 ≤ cumCount K`. -/
theorem cumCount_ge_half_alpha_pow (K : ℕ) (hK : 1 ≤ K) :
    alpha ^ (K - 1) / 2 ≤ (cumCount K : ℝ) := by
  obtain ⟨m, rfl⟩ := Nat.exists_eq_add_of_le' hK
  have hmem : m ∈ Finset.range (m + 1) := Finset.mem_range.mpr (Nat.lt_succ_self m)
  have hsingle : lucas3 m ≤ cumCount (m + 1) :=
    Finset.single_le_sum (f := lucas3) (fun _ _ => Nat.zero_le _) hmem
  have hcast : (lucas3 m : ℝ) ≤ (cumCount (m + 1) : ℝ) := by exact_mod_cast hsingle
  have hhalf : alpha ^ m / 2 ≤ (lucas3 m : ℝ) := by
    cases m with
    | zero =>
      simp [lucas3]; norm_num
    | succ j =>
      have halpha4 : (4 : ℝ) < alpha := by
        have hinv : alpha⁻¹ < 1 := inv_lt_one_of_one_lt₀ alpha_gt_one
        have hpos : 0 < alpha⁻¹ := inv_pos.mpr alpha_pos
        linarith [alpha_sub_inv_eq_four]
      have hpow : (4 : ℝ) ≤ alpha ^ (j + 1) := by
        calc (4 : ℝ) ≤ alpha := halpha4.le
          _ = alpha ^ 1 := (pow_one alpha).symm
          _ ≤ alpha ^ (j + 1) := pow_le_pow_right₀ alpha_gt_one.le (by omega)
      linarith [(lucas3_bounds (j + 1)).1]
  simpa [Nat.add_sub_cancel] using hhalf.trans hcast

/-- Upper bound on integer cumulative count: `cumCount K ≤ 2 * α^K`. -/
theorem cumCount_le_two_alpha_pow (K : ℕ) : (cumCount K : ℝ) ≤ 2 * alpha ^ K := by
  have hsum : (cumCount K : ℝ) = ∑ k ∈ Finset.range K, (lucas3 k : ℝ) := by
    unfold cumCount; push_cast; rfl
  rw [hsum]
  have h1 : ∑ k ∈ Finset.range K, (lucas3 k : ℝ) ≤ ∑ k ∈ Finset.range K, 2 * alpha ^ k :=
    Finset.sum_le_sum fun k _ => lucas3_le_two_mul_alpha_pow k
  have hgeom : ∑ k ∈ Finset.range K, 2 * alpha ^ k = 2 * ((alpha ^ K - 1) / (alpha - 1)) := by
    rw [← Finset.mul_sum, geom_sum_eq (ne_of_gt alpha_gt_one) K]
  have ha_sub : (1 : ℝ) ≤ alpha - 1 := by
    have hpos : 0 < alpha⁻¹ := inv_pos.mpr alpha_pos
    linarith [alpha_sub_inv_eq_four]
  have hdiv : (alpha ^ K - 1) / (alpha - 1) ≤ alpha ^ K := by
    have hpos : 0 < alpha - 1 := by linarith
    rw [div_le_iff₀ hpos]
    have hnn : 0 ≤ alpha ^ K := pow_nonneg alpha_pos.le K
    nlinarith
  linarith

/-! ## Part 3: True Operator Singular Values & Full `ℕ` Dixmier Measurability -/

/-- True infinite-dimensional singular-value sequence `μ_c : ℕ → ℝ` of the operator
    `T_c = ⨁_{k=0}^∞ (c / lucas3 k) · I_{lucas3 k}` with exact integer multiplicities `lucas3 k`. -/
noncomputable def fibSingularVal (c : ℝ) (n : ℕ) : ℝ :=
  c / (lucas3 (levelOf n) : ℝ)

lemma fibSingularVal_eq_mul_one (c : ℝ) (n : ℕ) :
    fibSingularVal c n = c * fibSingularVal 1 n := by
  unfold fibSingularVal; ring

/-- Exact level-block sum: summing `fibSingularVal c` over `[cumCount K, cumCount (K + 1))`
    gives `c` identically! -/
theorem sum_fibSingularVal_block (c : ℝ) (K : ℕ) :
    ∑ n ∈ Finset.Ico (cumCount K) (cumCount (K + 1)), fibSingularVal c n = c := by
  have hconst : ∀ n ∈ Finset.Ico (cumCount K) (cumCount (K + 1)),
      fibSingularVal c n = c / (lucas3 K : ℝ) := by
    intro n hn
    rw [Finset.mem_Ico] at hn
    unfold fibSingularVal
    rw [(levelOf_eq_iff n K).mpr hn]
  rw [Finset.sum_congr rfl hconst, Finset.sum_const, Nat.card_Ico, cumCount_succ,
    Nat.add_sub_cancel_left, nsmul_eq_mul]
  have hne : (lucas3 K : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (ne_of_gt (lucas3_pos K))
  field_simp [hne]

/-- Exact cumulative partial sum at every level boundary `cumCount K`:
    `∑_{n < cumCount K} fibSingularVal c n = c * K`. -/
theorem sum_fibSingularVal_cumCount (c : ℝ) :
    ∀ K : ℕ, ∑ n ∈ Finset.range (cumCount K), fibSingularVal c n = c * (K : ℝ)
  | 0 => by simp [cumCount]
  | K + 1 => by
      have hle : cumCount K ≤ cumCount (K + 1) := (cumCount_strictMono (Nat.lt_succ_self K)).le
      have hsplit : Finset.range (cumCount (K + 1)) =
          Finset.range (cumCount K) ∪ Finset.Ico (cumCount K) (cumCount (K + 1)) := by
        ext n; simp only [Finset.mem_range, Finset.mem_union, Finset.mem_Ico]; omega
      have hdisj : Disjoint (Finset.range (cumCount K))
          (Finset.Ico (cumCount K) (cumCount (K + 1))) := by
        rw [Finset.disjoint_left]
        intro n h1 h2
        rw [Finset.mem_range] at h1; rw [Finset.mem_Ico] at h2; omega
      rw [hsplit, Finset.sum_union hdisj, sum_fibSingularVal_cumCount c K,
        sum_fibSingularVal_block c K]
      push_cast; ring

/-- Exact intermediate partial-sum sandwich for EVERY `N : ℕ`:
    `levelOf N ≤ ∑_{n < N} fibSingularVal 1 n ≤ levelOf N + 1`. -/
theorem sum_fibSingularVal_one_sandwich (N : ℕ) :
    (levelOf N : ℝ) ≤ ∑ n ∈ Finset.range N, fibSingularVal 1 n ∧
    ∑ n ∈ Finset.range N, fibSingularVal 1 n ≤ (levelOf N : ℝ) + 1 := by
  have hle : cumCount (levelOf N) ≤ N := cumCount_levelOf_le N
  have hlt : N < cumCount (levelOf N + 1) := lt_cumCount_levelOf_succ N
  have hnn : ∀ n : ℕ, 0 ≤ fibSingularVal 1 n := fun n => by
    unfold fibSingularVal
    exact div_nonneg zero_le_one (Nat.cast_nonneg _)
  have hlow : ∑ n ∈ Finset.range (cumCount (levelOf N)), fibSingularVal 1 n ≤
      ∑ n ∈ Finset.range N, fibSingularVal 1 n :=
    Finset.sum_le_sum_of_subset_of_nonneg (Finset.range_mono hle) (fun n _ _ => hnn n)
  have hhigh : ∑ n ∈ Finset.range N, fibSingularVal 1 n ≤
      ∑ n ∈ Finset.range (cumCount (levelOf N + 1)), fibSingularVal 1 n :=
    Finset.sum_le_sum_of_subset_of_nonneg (Finset.range_mono hlt.le) (fun n _ _ => hnn n)
  rw [sum_fibSingularVal_cumCount 1 (levelOf N), one_mul] at hlow
  rw [sum_fibSingularVal_cumCount 1 (levelOf N + 1), one_mul, Nat.cast_add, Nat.cast_one] at hhigh
  exact ⟨hlow, hhigh⟩

/-- **Full-`ℕ` Dixmier Limit for the Unit Fibonacci Operator (`c = 1`)**:
    `dixmierAvg (fibSingularVal 1) N → 1 / (3 * log φ)` as `N → ∞` over ALL `N : ℕ`! -/
theorem fibSingularVal_one_dixmier_limit :
    Tendsto (dixmierAvg (fibSingularVal 1)) atTop (𝓝 (1 / (3 * Real.log phi))) := by
  rw [← log_alpha_eq]
  have hK_top : Tendsto (fun N : ℕ => (levelOf N : ℝ)) atTop atTop :=
    tendsto_natCast_atTop_atTop.comp tendsto_levelOf_atTop
  have hinvK : Tendsto (fun N : ℕ => (1 : ℝ) / (levelOf N : ℝ)) atTop (𝓝 0) :=
    tendsto_const_nhds.div_atTop hK_top
  -- Lower bound sequence tending to `1 / log α`
  have hlow_tend : Tendsto
      (fun N : ℕ => (levelOf N : ℝ) /
        (((levelOf N : ℝ) + 1) * Real.log alpha + Real.log 2))
      atTop (𝓝 (1 / Real.log alpha)) := by
    have hden : Tendsto
        (fun N : ℕ => (1 + 1 / (levelOf N : ℝ)) * Real.log alpha +
          Real.log 2 * (1 / (levelOf N : ℝ)))
        atTop (𝓝 (Real.log alpha)) := by
      have h1 : Tendsto (fun N : ℕ => (1 + 1 / (levelOf N : ℝ)) * Real.log alpha) atTop
          (𝓝 ((1 + 0) * Real.log alpha)) :=
        (tendsto_const_nhds.add hinvK).mul_const (Real.log alpha)
      have h2 : Tendsto (fun N : ℕ => Real.log 2 * (1 / (levelOf N : ℝ))) atTop
          (𝓝 (Real.log 2 * 0)) := hinvK.const_mul (Real.log 2)
      simpa using h1.add h2
    have hq : Tendsto
        (fun N : ℕ => (1 : ℝ) / ((1 + 1 / (levelOf N : ℝ)) * Real.log alpha +
          Real.log 2 * (1 / (levelOf N : ℝ))))
        atTop (𝓝 (1 / Real.log alpha)) :=
      tendsto_const_nhds.div hden (ne_of_gt log_alpha_pos)
    refine hq.congr' ?_
    filter_upwards [tendsto_levelOf_atTop.eventually (eventually_ge_atTop 1)] with N hK1
    have hKpos : (0 : ℝ) < (levelOf N : ℝ) := by exact_mod_cast hK1
    field_simp [ne_of_gt hKpos]
  -- Upper bound sequence tending to `1 / log α`
  have hup_tend : Tendsto
      (fun N : ℕ => ((levelOf N : ℝ) + 1) /
        (((levelOf N : ℝ) - 1) * Real.log alpha - Real.log 2))
      atTop (𝓝 (1 / Real.log alpha)) := by
    have hnum : Tendsto (fun N : ℕ => 1 + 1 / (levelOf N : ℝ)) atTop (𝓝 1) := by
      simpa using tendsto_const_nhds.add hinvK
    have hden : Tendsto
        (fun N : ℕ => (1 - 1 / (levelOf N : ℝ)) * Real.log alpha -
          Real.log 2 * (1 / (levelOf N : ℝ)))
        atTop (𝓝 (Real.log alpha)) := by
      have h1 : Tendsto (fun N : ℕ => (1 - 1 / (levelOf N : ℝ)) * Real.log alpha) atTop
          (𝓝 ((1 - 0) * Real.log alpha)) :=
        (tendsto_const_nhds.sub hinvK).mul_const (Real.log alpha)
      have h2 : Tendsto (fun N : ℕ => Real.log 2 * (1 / (levelOf N : ℝ))) atTop
          (𝓝 (Real.log 2 * 0)) := hinvK.const_mul (Real.log 2)
      simpa using h1.sub h2
    have hq : Tendsto
        (fun N : ℕ => (1 + 1 / (levelOf N : ℝ)) /
          ((1 - 1 / (levelOf N : ℝ)) * Real.log alpha -
            Real.log 2 * (1 / (levelOf N : ℝ))))
        atTop (𝓝 (1 / Real.log alpha)) :=
      hnum.div hden (ne_of_gt log_alpha_pos)
    refine hq.congr' ?_
    filter_upwards [tendsto_levelOf_atTop.eventually (eventually_ge_atTop 1)] with N hK1
    have hKpos : (0 : ℝ) < (levelOf N : ℝ) := by exact_mod_cast hK1
    field_simp [ne_of_gt hKpos]
  -- Squeeze `dixmierAvg (fibSingularVal 1) N` between `hlow_tend` and `hup_tend`
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le' hlow_tend hup_tend ?_ ?_
  · filter_upwards [tendsto_levelOf_atTop.eventually (eventually_ge_atTop 2)] with N hK2
    have hK1 : 1 ≤ levelOf N := by omega
    have hNge : cumCount 2 ≤ N :=
      (cumCount_strictMono.monotone hK2).trans (cumCount_levelOf_le N)
    have hN2 : 2 ≤ N := by
      have : 2 ≤ cumCount 2 := by
        have := two_mul_le_cumCount 2; omega
      omega
    have hNpos : (0 : ℝ) < (N : ℝ) := by exact_mod_cast (show 0 < N by omega)
    have hlogN_pos : 0 < Real.log (N : ℝ) := Real.log_pos (by exact_mod_cast (show 1 < N by omega))
    have hN_le_up : (N : ℝ) ≤ 2 * alpha ^ (levelOf N + 1) := by
      have h1 : (N : ℝ) ≤ (cumCount (levelOf N + 1) : ℝ) := by
        exact_mod_cast (lt_cumCount_levelOf_succ N).le
      exact h1.trans (cumCount_le_two_alpha_pow (levelOf N + 1))
    have hlogN_le : Real.log (N : ℝ) ≤ ((levelOf N : ℝ) + 1) * Real.log alpha + Real.log 2 := by
      have h1 := Real.log_le_log hNpos hN_le_up
      rw [Real.log_mul (by norm_num) (pow_ne_zero _ (ne_of_gt alpha_pos)), Real.log_pow] at h1
      push_cast at h1; linarith
    have hden_pos : 0 < ((levelOf N : ℝ) + 1) * Real.log alpha + Real.log 2 :=
      lt_of_lt_of_le hlogN_pos hlogN_le
    unfold dixmierAvg
    have hsum_ge := (sum_fibSingularVal_one_sandwich N).1
    calc (levelOf N : ℝ) / (((levelOf N : ℝ) + 1) * Real.log alpha + Real.log 2)
        ≤ (levelOf N : ℝ) / Real.log (N : ℝ) :=
          div_le_div_of_nonneg_left (Nat.cast_nonneg _) hlogN_pos hlogN_le
      _ ≤ (∑ n ∈ Finset.range N, fibSingularVal 1 n) / Real.log (N : ℝ) :=
          div_le_div_of_nonneg_right hsum_ge hlogN_pos.le
  · filter_upwards [tendsto_levelOf_atTop.eventually (eventually_ge_atTop 3)] with N hK3
    have hK1 : 1 ≤ levelOf N := by omega
    have hNge : cumCount 3 ≤ N :=
      (cumCount_strictMono.monotone hK3).trans (cumCount_levelOf_le N)
    have hN2 : 2 ≤ N := by
      have := two_mul_le_cumCount 3; omega
    have hNpos : (0 : ℝ) < (N : ℝ) := by exact_mod_cast (show 0 < N by omega)
    have hlogN_pos : 0 < Real.log (N : ℝ) := Real.log_pos (by exact_mod_cast (show 1 < N by omega))
    have hlow_N : alpha ^ (levelOf N - 1) / 2 ≤ (N : ℝ) := by
      have h1 := cumCount_ge_half_alpha_pow (levelOf N) hK1
      have h2 : (cumCount (levelOf N) : ℝ) ≤ (N : ℝ) := by exact_mod_cast cumCount_levelOf_le N
      exact h1.trans h2
    have hlogN_ge : ((levelOf N : ℝ) - 1) * Real.log alpha - Real.log 2 ≤ Real.log (N : ℝ) := by
      have h1 := Real.log_le_log (div_pos (pow_pos alpha_pos _) (by norm_num)) hlow_N
      rw [Real.log_div (pow_ne_zero _ (ne_of_gt alpha_pos)) (by norm_num), Real.log_pow,
        Nat.cast_sub hK1, Nat.cast_one] at h1
      linarith
    have hden_pos : 0 < ((levelOf N : ℝ) - 1) * Real.log alpha - Real.log 2 := by
      have hK_ge3 : (3 : ℝ) ≤ (levelOf N : ℝ) := by exact_mod_cast hK3
      have hlog_alpha_gt1 : Real.log 2 < Real.log alpha := by
        refine Real.log_lt_log (by norm_num) ?_
        have hpos : 0 < alpha⁻¹ := inv_pos.mpr alpha_pos
        linarith [alpha_sub_inv_eq_four]
      have hlog2_pos : 0 < Real.log 2 := Real.log_pos (by norm_num)
      nlinarith
    unfold dixmierAvg
    have hsum_le := (sum_fibSingularVal_one_sandwich N).2
    calc (∑ n ∈ Finset.range N, fibSingularVal 1 n) / Real.log (N : ℝ)
        ≤ ((levelOf N : ℝ) + 1) / Real.log (N : ℝ) :=
          div_le_div_of_nonneg_right hsum_le hlogN_pos.le
      _ ≤ ((levelOf N : ℝ) + 1) / (((levelOf N : ℝ) - 1) * Real.log alpha - Real.log 2) :=
          div_le_div_of_nonneg_left (by positivity) hden_pos hlogN_ge

/-- **MAIN FULL-`ℕ` DIXMIER MEASURABILITY THEOREM FOR THE INTEGER FIBONACCI OPERATOR**:
    For every real amplitude `c : ℝ`, the true integer-multiplicity operator `fibSingularVal c`
    is unconditionally Dixmier measurable along ALL `N : ℕ` with exact Dixmier trace
      `Tr_ω(T_c) = c / (3 * log φ)`. -/
theorem fibSingularVal_dixmier_limit (c : ℝ) :
    Tendsto (dixmierAvg (fibSingularVal c)) atTop (𝓝 (c / (3 * Real.log phi))) := by
  have hrew : dixmierAvg (fibSingularVal c) = fun N => c * dixmierAvg (fibSingularVal 1) N := by
    funext N
    unfold dixmierAvg
    simp_rw [fibSingularVal_eq_mul_one, ← Finset.mul_sum, mul_div_assoc]
  rw [hrew]
  have h := fibSingularVal_one_dixmier_limit.const_mul c
  simpa [mul_one_div] using h

/-! ## Part 4: Finite-Rank / Trace-Class Feshbach Perturbation Invariance & Normalization Bridge -/

/-- Any finitely supported (finite-rank) singular-value perturbation (such as the 30-dim
    Feshbach archive block `feshbachBlock`) belongs to the trace class `ℒ¹`. -/
theorem isTraceClassSeq_of_finite_support {r : ℕ → ℝ} (M₀ : ℕ) (hsupp : ∀ k ≥ M₀, r k = 0) :
    IsTraceClassSeq r := by
  refine ⟨∑ k ∈ Finset.range M₀, |r k|, Finset.sum_nonneg fun _ _ => abs_nonneg _, fun N => ?_⟩
  rcases le_total N M₀ with hle | hge
  · exact Finset.sum_le_sum_of_subset_of_nonneg (Finset.range_mono hle)
      (fun _ _ _ => abs_nonneg _)
  · have hsplit : Finset.range N = Finset.range M₀ ∪ Finset.Ico M₀ N := by
      ext k; simp only [Finset.mem_range, Finset.mem_union, Finset.mem_Ico]; omega
    have hdisj : Disjoint (Finset.range M₀) (Finset.Ico M₀ N) := by
      rw [Finset.disjoint_left]
      intro k h1 h2; rw [Finset.mem_range] at h1; rw [Finset.mem_Ico] at h2; omega
    rw [hsplit, Finset.sum_union hdisj]
    have hzero : ∑ k ∈ Finset.Ico M₀ N, |r k| = 0 :=
      Finset.sum_eq_zero fun k hk => by
        rw [Finset.mem_Ico] at hk; rw [hsupp k hk.1, abs_zero]
    rw [hzero, add_zero]

/-- **Trace-Class & Finite-Archive Perturbation Invariance**:
    Adding ANY trace-class perturbation `r ∈ ℒ¹` (in particular, any finite-rank Feshbach
    archive perturbation) leaves the full-`ℕ` Dixmier trace of the integer Fibonacci operator
    strictly equal to `c / (3 * log φ)`. -/
theorem fibSingularVal_add_trace_class_dixmier_limit (c : ℝ) {r : ℕ → ℝ}
    (hr : IsTraceClassSeq r) :
    Tendsto (dixmierAvg (fun n => fibSingularVal c n + r n)) atTop
      (𝓝 (c / (3 * Real.log phi))) :=
  dixmierAvg_add_trace_class_invariant (fibSingularVal_dixmier_limit c) hr

/-- **Exact Normalization Uniqueness Characterization** (`D0-PERRON-PHI3-NORMALIZATION-ORIGIN-001`):
    For any trace-class perturbation `r ∈ ℒ¹`, the perturbed integer Fibonacci operator has
    full-`ℕ` Dixmier trace `y` if and only if `c = 3 * y * log φ`. -/
theorem fibSingularVal_dixmier_normalization_iff (c y : ℝ) {r : ℕ → ℝ}
    (hr : IsTraceClassSeq r) :
    Tendsto (dixmierAvg (fun n => fibSingularVal c n + r n)) atTop (𝓝 y) ↔
      c = 3 * y * Real.log phi := by
  have hlim := fibSingularVal_add_trace_class_dixmier_limit c hr
  have h3log_pos : 0 < 3 * Real.log phi := by
    rw [← log_alpha_eq]; exact log_alpha_pos
  constructor
  · intro hy
    have heq : c / (3 * Real.log phi) = y := tendsto_nhds_unique hlim hy
    have hmul := (div_eq_iff (ne_of_gt h3log_pos)).mp heq
    linarith
  · intro hc
    have heq : c / (3 * Real.log phi) = y := by
      rw [hc]; field_simp [ne_of_gt h3log_pos]
    rwa [heq] at hlim

/-- **Composite Cross-Book Bridge (`Books 02 + 03 + 06`)**:
    Unifies:
    1. Exact integer graph path-counting multiplicities `Tr((F³)^k) = lucas3 k`,
    2. Full-`ℕ` Dixmier measurability of `fibSingularVal c + r` for ANY finite 30-dim Feshbach
       archive perturbation `r` supported on `Fin 30`,
    3. Exact finite Feshbach archive residue `feshbachFiniteResidue = 159739/5 - (294902/15)φ`
       from `AlphaFeshbachDixmierOwner.lean`. -/
theorem fibSingularVal_dixmier_feshbach_composite (c : ℝ) (r : ℕ → ℝ)
    (harch : ∀ k ≥ feshbachBlock.archiveDim, r k = 0) :
    (∀ k : ℕ, Matrix.trace (fibMat3 ^ k) = lucas3 k) ∧
    Tendsto (dixmierAvg (fun n => fibSingularVal c n + r n)) atTop
      (𝓝 (c / (3 * Real.log phi))) ∧
    feshbachFiniteResidue = 159739 / 5 - 294902 / 15 * phi :=
  ⟨trace_fibMat3_pow,
   fibSingularVal_add_trace_class_dixmier_limit c
     (isTraceClassSeq_of_finite_support feshbachBlock.archiveDim harch),
   feshbach_residue_value⟩

end D0.Spectral.IntegerFibonacciDixmierBridge
