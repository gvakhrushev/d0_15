import D0.Condensed.GoldenTorusCoding

/-!
# Surjectivity of the Two-Sided Golden Torus Coding (`D0.Condensed.GoldenTorusSurjectivity`)

Proves the **exact geometric surjectivity** of the two-sided Adler–Weiss golden coding map
`torusCode : TwoSidedGoldenSFT → Torus2` constructed in `D0.Condensed.GoldenTorusCoding`:

1. **Future Greedy $\beta$-Expansion (`posGreedy`)**:
   For every $x \in [0, 1)$, the greedy base-$\varphi$ recurrence
   $s_0 = x$, $b_n = (\varphi^{-1} \le s_n)$, $s_{n+1} = \varphi s_n - b_n$
   produces an admissible golden word (no adjacent `true, true`) with
   $\sum_{n=0}^{\infty} b_n \varphi^{-(n+1)} = x$.
   Together with the periodic word $(0, 1, 0, 1, \dots)$ for $x = 1$, this realizes every
   $p \in [0, 1]$ with $w(0) = \text{false}$ and every $p \in [1, \varphi]$ with
   $w(0) = \text{true}$, $w(1) = \text{false}$.
2. **Past Signed-Base $(-\varphi)$ Greedy Expansion (`negGreedy`)**:
   For every $y \in [-1, \varphi^{-1}]$, the signed recurrence
   $r_0 = y$, $c_n = (r_n < -\varphi^{-2})$, $r_{n+1} = -\varphi (r_n + c_n \varphi^{-1})$
   preserves $r_n \in [-1, \varphi^{-1}]$, enforces no adjacent `true, true`, and satisfies
   $\sum_{n=0}^{\infty} c_n (-\varphi^{-1})^{n+1} = y$.
   When $y \in [-\varphi^{-2}, \varphi^{-1}]$, $c_0 = \text{false}$ automatically, making it
   compatible with $w(0) = \text{true}$.
3. **Adler–Weiss Two-Rectangle Fundamental Domain Covering (`exists_torus_rep_in_markov_rects`)**:
   Every $(x, y) \in \mathbb{R}^2$ is $\mathbb{Z}^2$-equivalent to a point whose eigenbasis
   coordinates $(p, q) = (\varphi^{-1} x + y, \varphi x - y)$ lie in the union of the two
   Adler–Weiss Markov rectangles
   $R_0 = [0, 1] \times [-1, \varphi^{-1}]$ and $R_1 = [1, \varphi] \times [-\varphi^{-2}, \varphi^{-1}]$.
4. **Main Theorem (`torusCode_surjective`)**:
   `Function.Surjective torusCode` — every point of $\mathbb{T}^2 = \mathbb{R}^2 / \mathbb{Z}^2$
   has at least one admissible two-sided golden symbolic itinerary $w \in \Sigma_\varphi^{\mathbb{Z}}$.

Discharges the geometric surjectivity half of `ASSUMP-ADLER-WEISS` with zero `sorry` and
zero custom axioms.
-/

namespace D0.Condensed

open scoped goldenRatio
open Filter Topology

/-! ## Part 1: Golden Arithmetic Helpers -/

private theorem phi_inv_sq_eq : (φ⁻¹ : ℝ) ^ 2 = 1 - φ⁻¹ := by
  have hinv : (φ⁻¹ : ℝ) = φ - 1 := TwoSidedGoldenSFT.phi_inv_eq_sub_one
  have hsq : φ ^ 2 = φ + 1 := Real.goldenRatio_sq
  rw [hinv]
  nlinarith

private theorem phi_mul_phi_inv : φ * (φ⁻¹ : ℝ) = 1 :=
  mul_inv_cancel₀ Real.goldenRatio_pos.ne'

private theorem phi_mul_phi_inv_sq : φ * (φ⁻¹ : ℝ) ^ 2 = φ⁻¹ := by
  have h : φ * (φ⁻¹ : ℝ) = 1 := phi_mul_phi_inv
  calc φ * (φ⁻¹ : ℝ) ^ 2 = (φ * φ⁻¹) * φ⁻¹ := by ring
    _ = 1 * φ⁻¹ := by rw [h]
    _ = φ⁻¹ := one_mul _

/-! ## Part 2: Future Greedy Base-`φ` Expansion on `[0, 1]` -/

/-- State sequence for the greedy base-`φ` expansion of `x ∈ [0, 1)`. -/
noncomputable def posGreedyState (x : ℝ) : ℕ → ℝ
  | 0 => x
  | n + 1 =>
    let s := posGreedyState x n
    if φ⁻¹ ≤ s then φ * s - 1 else φ * s

/-- Bit sequence `b_n ∈ Bool` for the greedy base-`φ` expansion of `x ∈ [0, 1)`. -/
noncomputable def posGreedyBit (x : ℝ) (n : ℕ) : Bool :=
  decide (φ⁻¹ ≤ posGreedyState x n)

private theorem posGreedyState_bounds {x : ℝ} (hx0 : 0 ≤ x) (hx1 : x < 1) :
    ∀ n : ℕ, 0 ≤ posGreedyState x n ∧ posGreedyState x n < 1 := by
  intro n
  induction n with
  | zero => exact ⟨hx0, hx1⟩
  | succ n ih =>
    obtain ⟨h0, h1⟩ := ih
    simp only [posGreedyState]
    split_ifs with h
    · constructor
      · have hmul : φ * φ⁻¹ ≤ φ * posGreedyState x n :=
          mul_le_mul_of_nonneg_left h Real.goldenRatio_pos.le
        rw [phi_mul_phi_inv] at hmul
        linarith
      · have hinv : (φ⁻¹ : ℝ) = φ - 1 := TwoSidedGoldenSFT.phi_inv_eq_sub_one
        have hlt : φ * posGreedyState x n < φ * 1 :=
          mul_lt_mul_of_pos_left h1 Real.goldenRatio_pos
        have hlt1 : (φ⁻¹ : ℝ) < 1 := TwoSidedGoldenSFT.phi_inv_lt_one
        linarith
    · push Not at h
      constructor
      · exact mul_nonneg Real.goldenRatio_pos.le h0
      · have hlt : φ * posGreedyState x n < φ * φ⁻¹ :=
          mul_lt_mul_of_pos_left h Real.goldenRatio_pos
        rwa [phi_mul_phi_inv] at hlt

private theorem posGreedyBit_no_adj {x : ℝ} (hx0 : 0 ≤ x) (hx1 : x < 1) :
    ∀ n : ℕ, posGreedyBit x n = true → posGreedyBit x (n + 1) = false := by
  intro n hn
  have hle : φ⁻¹ ≤ posGreedyState x n := by
    simpa only [posGreedyBit, decide_eq_true_eq] using hn
  have h1 : posGreedyState x n < 1 := (posGreedyState_bounds hx0 hx1 n).2
  have hnext : posGreedyState x (n + 1) = φ * posGreedyState x n - 1 := by
    simp only [posGreedyState, hle, ↓reduceIte]
  have hlt : posGreedyState x (n + 1) < φ⁻¹ := by
    rw [hnext]
    have hinv : (φ⁻¹ : ℝ) = φ - 1 := TwoSidedGoldenSFT.phi_inv_eq_sub_one
    have hmul : φ * posGreedyState x n < φ * 1 :=
      mul_lt_mul_of_pos_left h1 Real.goldenRatio_pos
    linarith
  simp only [posGreedyBit, decide_eq_false_iff_not, not_le]
  exact hlt

private theorem posGreedy_step_eq (x : ℝ) (n : ℕ) :
    posGreedyState x n =
      (if posGreedyBit x n then (1 : ℝ) else 0) * φ⁻¹ + φ⁻¹ * posGreedyState x (n + 1) := by
  have hφ : φ ≠ 0 := Real.goldenRatio_pos.ne'
  simp only [posGreedyBit, posGreedyState]
  by_cases h : φ⁻¹ ≤ posGreedyState x n
  · simp only [h, decide_true, ↓reduceIte, one_mul]
    have hmul : φ * (φ⁻¹ + φ⁻¹ * (φ * posGreedyState x n - 1)) = φ * posGreedyState x n := by
      have h1 : φ * φ⁻¹ = 1 := phi_mul_phi_inv
      calc φ * (φ⁻¹ + φ⁻¹ * (φ * posGreedyState x n - 1))
          = (φ * φ⁻¹) + (φ * φ⁻¹) * (φ * posGreedyState x n - 1) := by ring
        _ = 1 + 1 * (φ * posGreedyState x n - 1) := by rw [h1]
        _ = φ * posGreedyState x n := by ring
    exact mul_left_cancel₀ hφ hmul.symm
  · simp only [h, decide_false, Bool.false_eq_true, ↓reduceIte, zero_mul, zero_add]
    have hmul : φ * (φ⁻¹ * (φ * posGreedyState x n)) = φ * posGreedyState x n := by
      calc φ * (φ⁻¹ * (φ * posGreedyState x n))
          = (φ * φ⁻¹) * (φ * posGreedyState x n) := by ring
        _ = 1 * (φ * posGreedyState x n) := by rw [phi_mul_phi_inv]
        _ = φ * posGreedyState x n := one_mul _
    exact mul_left_cancel₀ hφ hmul.symm

private theorem posGreedy_partial_sum (x : ℝ) (N : ℕ) :
    (Finset.range N).sum (fun k => (if posGreedyBit x k then (1 : ℝ) else 0) * (φ⁻¹) ^ (k + 1)) +
      (φ⁻¹) ^ N * posGreedyState x N = x := by
  induction N with
  | zero => simp [posGreedyState]
  | succ N ih =>
    rw [Finset.sum_range_succ]
    have hstep := posGreedy_step_eq x N
    calc (Finset.range N).sum (fun k => (if posGreedyBit x k then (1 : ℝ) else 0) * (φ⁻¹) ^ (k + 1)) +
          (if posGreedyBit x N then (1 : ℝ) else 0) * (φ⁻¹) ^ (N + 1) +
          (φ⁻¹) ^ (N + 1) * posGreedyState x (N + 1)
        = (Finset.range N).sum (fun k => (if posGreedyBit x k then (1 : ℝ) else 0) * (φ⁻¹) ^ (k + 1)) +
          (φ⁻¹) ^ N * ((if posGreedyBit x N then (1 : ℝ) else 0) * φ⁻¹ +
            φ⁻¹ * posGreedyState x (N + 1)) := by
          rw [pow_succ]; ring
      _ = (Finset.range N).sum (fun k => (if posGreedyBit x k then (1 : ℝ) else 0) * (φ⁻¹) ^ (k + 1)) +
          (φ⁻¹) ^ N * posGreedyState x N := by rw [← hstep]
      _ = x := ih

private theorem posGreedy_hasSum {x : ℝ} (hx0 : 0 ≤ x) (hx1 : x < 1) :
    HasSum (fun k : ℕ => (if posGreedyBit x k then (1 : ℝ) else 0) * (φ⁻¹) ^ (k + 1)) x := by
  rw [hasSum_iff_tendsto_nat_of_nonneg]
  · have hrem : Tendsto (fun N : ℕ => (φ⁻¹) ^ N * posGreedyState x N) atTop (𝓝 0) := by
      refine squeeze_zero (fun N => mul_nonneg (pow_nonneg TwoSidedGoldenSFT.phi_inv_pos.le N)
        (posGreedyState_bounds hx0 hx1 N).1)
        (fun N => ?_)
        (tendsto_pow_atTop_nhds_zero_of_lt_one TwoSidedGoldenSFT.phi_inv_pos.le
          TwoSidedGoldenSFT.phi_inv_lt_one)
      calc (φ⁻¹) ^ N * posGreedyState x N
          ≤ (φ⁻¹) ^ N * 1 := mul_le_mul_of_nonneg_left
            (posGreedyState_bounds hx0 hx1 N).2.le (pow_nonneg TwoSidedGoldenSFT.phi_inv_pos.le N)
        _ = (φ⁻¹) ^ N := mul_one _
    have hsub : (fun N : ℕ => (Finset.range N).sum
        (fun k => (if posGreedyBit x k then (1 : ℝ) else 0) * (φ⁻¹) ^ (k + 1))) =
        (fun N : ℕ => x - (φ⁻¹) ^ N * posGreedyState x N) := by
      funext N
      linarith [posGreedy_partial_sum x N]
    rw [hsub]
    simpa only [sub_zero] using tendsto_const_nhds.sub hrem
  · intro k
    split_ifs <;> positivity

/-- Every `p ∈ [0, 1]` is realized by a one-sided golden word `u : ℕ → Bool` with `u 0 = false`. -/
theorem exists_pos_word_unit {p : ℝ} (hp0 : 0 ≤ p) (hp1 : p ≤ 1) :
    ∃ u : ℕ → Bool,
      u 0 = false ∧
      (∀ n : ℕ, u n = true → u (n + 1) = false) ∧
      (∑' n : ℕ, (if u n then (1 : ℝ) else 0) * (φ⁻¹) ^ n) = p := by
  by_cases hlt : p < 1
  · refine ⟨fun n => match n with | 0 => false | k + 1 => posGreedyBit p k, rfl, ?_, ?_⟩
    · intro n hn
      cases n with
      | zero => simp at hn
      | succ k => exact posGreedyBit_no_adj hp0 hlt k hn
    · have hsum := posGreedy_hasSum hp0 hlt
      have htsum : (∑' k : ℕ, (if posGreedyBit p k then (1 : ℝ) else 0) * (φ⁻¹) ^ (k + 1)) = p :=
        hsum.tsum_eq
      have hsumm : Summable (fun n : ℕ =>
          (if (match n with | 0 => false | k + 1 => posGreedyBit p k) then (1 : ℝ) else 0) *
            (φ⁻¹) ^ n) := by
        rw [← summable_nat_add_iff 1]
        simpa using hsum.summable
      rw [hsumm.tsum_eq_zero_add]
      simp only [Bool.false_eq_true, ↓reduceIte, zero_mul, zero_add]
      exact htsum
  · have hp_eq : p = 1 := le_antisymm hp1 (not_lt.mp hlt)
    subst hp_eq
    -- Periodic alternating word `u = (false, true, false, true, ...)` has sum `∑ φ^{-(2k+1)} = 1`.
    let u : ℕ → Bool := fun n => decide (n % 2 = 1)
    refine ⟨u, rfl, ?_, ?_⟩
    · intro n hn
      have hodd : n % 2 = 1 := by simpa [u] using hn
      have heven : (n + 1) % 2 = 0 := by omega
      simp [u, heven]
    · have hgeom : HasSum (fun k : ℕ => ((φ⁻¹) ^ 2) ^ k) (1 - (φ⁻¹) ^ 2)⁻¹ :=
        hasSum_geometric_of_lt_one (sq_nonneg _) (by
          rw [phi_inv_sq_eq]; linarith [TwoSidedGoldenSFT.phi_inv_pos])
      have hodd_sum : HasSum (fun k : ℕ => (φ⁻¹) ^ (2 * k + 1)) 1 := by
        have h1 := hgeom.mul_left (φ⁻¹)
        have hval : φ⁻¹ * (1 - (φ⁻¹) ^ 2)⁻¹ = 1 := by
          rw [phi_inv_sq_eq]
          have hne : (φ⁻¹ : ℝ) ≠ 0 := TwoSidedGoldenSFT.phi_inv_pos.ne'
          have hsub : 1 - (1 - (φ⁻¹ : ℝ)) = φ⁻¹ := by ring
          rw [hsub, mul_inv_cancel₀ hne]
        rw [hval] at h1
        refine h1.congr_fun fun k => ?_
        rw [← pow_mul, pow_succ', mul_comm 2 k]
      have hinj : Function.Injective (fun k : ℕ => 2 * k + 1) := by
        intro a b h
        dsimp only at h
        omega
      have hfull : HasSum (fun n : ℕ => (if u n then (1 : ℝ) else 0) * (φ⁻¹) ^ n) 1 := by
        refine (hinj.hasSum_iff ?_).mp (hodd_sum.congr_fun fun k => ?_)
        · intro n hn
          have hne : n % 2 ≠ 1 := by
            intro h1
            exact hn ⟨n / 2, by dsimp only; omega⟩
          simp only [u, decide_eq_true_eq, hne, ↓reduceIte, zero_mul]
        · have hmod : (2 * k + 1) % 2 = 1 := by omega
          simp only [Function.comp_apply, u, decide_eq_true_eq, hmod, ↓reduceIte, one_mul]
      exact hfull.tsum_eq

/-! ## Part 3: Past Signed-Base `(-φ)` Greedy Expansion on `[-1, φ⁻¹]` -/

/-- State sequence for the signed-base `(-φ)` greedy expansion of `y ∈ [-1, φ⁻¹]`. -/
noncomputable def negGreedyState (y : ℝ) : ℕ → ℝ
  | 0 => y
  | n + 1 =>
    let r := negGreedyState y n
    if r < -(φ⁻¹) ^ 2 then -φ * (r + φ⁻¹) else -φ * r

/-- Bit sequence `c_n ∈ Bool` for the signed-base `(-φ)` greedy expansion of `y ∈ [-1, φ⁻¹]`. -/
noncomputable def negGreedyBit (y : ℝ) (n : ℕ) : Bool :=
  decide (negGreedyState y n < -(φ⁻¹) ^ 2)

private theorem negGreedyState_bounds {y : ℝ} (hy0 : -1 ≤ y) (hy1 : y ≤ φ⁻¹) :
    ∀ n : ℕ, -1 ≤ negGreedyState y n ∧ negGreedyState y n ≤ φ⁻¹ := by
  intro n
  induction n with
  | zero => exact ⟨hy0, hy1⟩
  | succ n ih =>
    obtain ⟨h0, h1⟩ := ih
    simp only [negGreedyState]
    split_ifs with h
    · constructor
      · have hsq : (φ⁻¹ : ℝ) ^ 2 = 1 - φ⁻¹ := phi_inv_sq_eq
        have hlt : negGreedyState y n + φ⁻¹ < φ⁻¹ - (φ⁻¹) ^ 2 := by linarith
        have hmul : φ * (negGreedyState y n + φ⁻¹) < φ * (φ⁻¹ - (φ⁻¹) ^ 2) :=
          mul_lt_mul_of_pos_left hlt Real.goldenRatio_pos
        have hrhs : φ * (φ⁻¹ - (φ⁻¹ : ℝ) ^ 2) = 1 - φ⁻¹ := by
          rw [mul_sub, phi_mul_phi_inv, phi_mul_phi_inv_sq]
        have hphi_pos : 0 < (φ⁻¹ : ℝ) := TwoSidedGoldenSFT.phi_inv_pos
        linarith
      · have hsq : (φ⁻¹ : ℝ) ^ 2 = 1 - φ⁻¹ := phi_inv_sq_eq
        have hge : -(φ⁻¹) ^ 2 ≤ negGreedyState y n + φ⁻¹ := by linarith
        have hmul : φ * (-(φ⁻¹) ^ 2) ≤ φ * (negGreedyState y n + φ⁻¹) :=
          mul_le_mul_of_nonneg_left hge Real.goldenRatio_pos.le
        have hlhs : φ * (-(φ⁻¹ : ℝ) ^ 2) = -φ⁻¹ := by
          rw [mul_neg, phi_mul_phi_inv_sq]
        linarith
    · push Not at h
      constructor
      · have hmul : φ * negGreedyState y n ≤ φ * φ⁻¹ :=
          mul_le_mul_of_nonneg_left h1 Real.goldenRatio_pos.le
        rw [phi_mul_phi_inv] at hmul
        linarith
      · have hmul : φ * (-(φ⁻¹) ^ 2) ≤ φ * negGreedyState y n :=
          mul_le_mul_of_nonneg_left h Real.goldenRatio_pos.le
        have hlhs : φ * (-(φ⁻¹ : ℝ) ^ 2) = -φ⁻¹ := by
          rw [mul_neg, phi_mul_phi_inv_sq]
        linarith

private theorem negGreedyBit_no_adj {y : ℝ} :
    ∀ n : ℕ, negGreedyBit y n = true → negGreedyBit y (n + 1) = false := by
  intro n hn
  have hlt : negGreedyState y n < -(φ⁻¹) ^ 2 := by
    simpa only [negGreedyBit, decide_eq_true_eq] using hn
  have hnext : negGreedyState y (n + 1) = -φ * (negGreedyState y n + φ⁻¹) := by
    simp only [negGreedyState, hlt, ↓reduceIte]
  have hgt : -(φ⁻¹) ^ 2 < negGreedyState y (n + 1) := by
    rw [hnext]
    have hsq : (φ⁻¹ : ℝ) ^ 2 = 1 - φ⁻¹ := phi_inv_sq_eq
    have h1 : negGreedyState y n + φ⁻¹ < φ⁻¹ - (φ⁻¹) ^ 2 := by linarith
    have hmul : φ * (negGreedyState y n + φ⁻¹) < φ * (φ⁻¹ - (φ⁻¹) ^ 2) :=
      mul_lt_mul_of_pos_left h1 Real.goldenRatio_pos
    have hrhs : φ * (φ⁻¹ - (φ⁻¹ : ℝ) ^ 2) = (φ⁻¹) ^ 2 := by
      rw [mul_sub, phi_mul_phi_inv, phi_mul_phi_inv_sq, hsq]
    linarith
  simp only [negGreedyBit, decide_eq_false_iff_not, not_lt]
  exact hgt.le

private theorem negGreedy_step_eq (y : ℝ) (n : ℕ) :
    negGreedyState y n =
      (if negGreedyBit y n then (1 : ℝ) else 0) * (-φ⁻¹) + (-φ⁻¹) * negGreedyState y (n + 1) := by
  have hφ : φ ≠ 0 := Real.goldenRatio_pos.ne'
  simp only [negGreedyBit, negGreedyState]
  by_cases h : negGreedyState y n < -(φ⁻¹) ^ 2
  · simp only [h, decide_true, ↓reduceIte, one_mul]
    have hmul : φ * (-φ⁻¹ + -φ⁻¹ * (-φ * (negGreedyState y n + φ⁻¹))) = φ * negGreedyState y n := by
      have h1 : φ * φ⁻¹ = 1 := phi_mul_phi_inv
      calc φ * (-φ⁻¹ + -φ⁻¹ * (-φ * (negGreedyState y n + φ⁻¹)))
          = -(φ * φ⁻¹) + (φ * φ⁻¹) * (φ * negGreedyState y n + φ * φ⁻¹) := by ring
        _ = -1 + 1 * (φ * negGreedyState y n + 1) := by rw [h1]
        _ = φ * negGreedyState y n := by ring
    exact mul_left_cancel₀ hφ hmul.symm
  · simp only [h, decide_false, Bool.false_eq_true, ↓reduceIte, zero_mul, zero_add]
    have hmul : φ * (-φ⁻¹ * (-φ * negGreedyState y n)) = φ * negGreedyState y n := by
      calc φ * (-φ⁻¹ * (-φ * negGreedyState y n))
          = (φ * φ⁻¹) * (φ * negGreedyState y n) := by ring
        _ = 1 * (φ * negGreedyState y n) := by rw [phi_mul_phi_inv]
        _ = φ * negGreedyState y n := one_mul _
    exact mul_left_cancel₀ hφ hmul.symm

private theorem negGreedy_partial_sum (y : ℝ) (N : ℕ) :
    (Finset.range N).sum (fun k => (if negGreedyBit y k then (1 : ℝ) else 0) * (-φ⁻¹) ^ (k + 1)) +
      (-φ⁻¹) ^ N * negGreedyState y N = y := by
  induction N with
  | zero => simp [negGreedyState]
  | succ N ih =>
    rw [Finset.sum_range_succ]
    have hstep := negGreedy_step_eq y N
    calc (Finset.range N).sum
          (fun k => (if negGreedyBit y k then (1 : ℝ) else 0) * (-φ⁻¹) ^ (k + 1)) +
          (if negGreedyBit y N then (1 : ℝ) else 0) * (-φ⁻¹) ^ (N + 1) +
          (-φ⁻¹) ^ (N + 1) * negGreedyState y (N + 1)
        = (Finset.range N).sum
          (fun k => (if negGreedyBit y k then (1 : ℝ) else 0) * (-φ⁻¹) ^ (k + 1)) +
          (-φ⁻¹) ^ N * ((if negGreedyBit y N then (1 : ℝ) else 0) * (-φ⁻¹) +
            (-φ⁻¹) * negGreedyState y (N + 1)) := by
          rw [pow_succ]; ring
      _ = (Finset.range N).sum
          (fun k => (if negGreedyBit y k then (1 : ℝ) else 0) * (-φ⁻¹) ^ (k + 1)) +
          (-φ⁻¹) ^ N * negGreedyState y N := by rw [← hstep]
      _ = y := ih

private theorem negGreedy_tsum {y : ℝ} (hy0 : -1 ≤ y) (hy1 : y ≤ φ⁻¹) :
    (∑' k : ℕ, (if negGreedyBit y k then (1 : ℝ) else 0) * (-φ⁻¹) ^ (k + 1)) = y := by
  have hsumm : Summable (fun k : ℕ =>
      (if negGreedyBit y k then (1 : ℝ) else 0) * (-φ⁻¹) ^ (k + 1)) := by
    refine Summable.of_norm_bounded (g := fun k : ℕ => (φ⁻¹) ^ k)
      (summable_geometric_of_lt_one TwoSidedGoldenSFT.phi_inv_pos.le
        TwoSidedGoldenSFT.phi_inv_lt_one) ?_
    intro k
    rw [Real.norm_eq_abs, abs_mul, abs_pow, abs_neg, abs_of_nonneg TwoSidedGoldenSFT.phi_inv_pos.le]
    have hpow : (φ⁻¹) ^ (k + 1) ≤ (φ⁻¹) ^ k := by
      rw [pow_succ]
      exact mul_le_of_le_one_right (pow_nonneg TwoSidedGoldenSFT.phi_inv_pos.le k)
        TwoSidedGoldenSFT.phi_inv_lt_one.le
    split_ifs
    · simpa using hpow
    · simp only [abs_zero, zero_mul]
      exact pow_nonneg TwoSidedGoldenSFT.phi_inv_pos.le k
  have hlim_sum : Tendsto (fun N : ℕ => (Finset.range N).sum
      (fun k => (if negGreedyBit y k then (1 : ℝ) else 0) * (-φ⁻¹) ^ (k + 1)))
      atTop (𝓝 (∑' k : ℕ, (if negGreedyBit y k then (1 : ℝ) else 0) * (-φ⁻¹) ^ (k + 1))) :=
    hsumm.hasSum.tendsto_sum_nat
  have hrem : Tendsto (fun N : ℕ => (-φ⁻¹) ^ N * negGreedyState y N) atTop (𝓝 0) := by
    rw [tendsto_zero_iff_norm_tendsto_zero]
    refine squeeze_zero (fun _ => norm_nonneg _) (fun N => ?_)
      (tendsto_pow_atTop_nhds_zero_of_lt_one TwoSidedGoldenSFT.phi_inv_pos.le
        TwoSidedGoldenSFT.phi_inv_lt_one)
    rw [Real.norm_eq_abs, abs_mul, abs_pow, abs_neg, abs_of_nonneg TwoSidedGoldenSFT.phi_inv_pos.le]
    have habs : |negGreedyState y N| ≤ 1 := by
      obtain ⟨hl, hu⟩ := negGreedyState_bounds hy0 hy1 N
      exact abs_le.mpr ⟨hl, hu.trans TwoSidedGoldenSFT.phi_inv_lt_one.le⟩
    calc (φ⁻¹) ^ N * |negGreedyState y N|
        ≤ (φ⁻¹) ^ N * 1 := mul_le_mul_of_nonneg_left habs
          (pow_nonneg TwoSidedGoldenSFT.phi_inv_pos.le N)
      _ = (φ⁻¹) ^ N := mul_one _
  have hlim_y : Tendsto (fun N : ℕ => (Finset.range N).sum
      (fun k => (if negGreedyBit y k then (1 : ℝ) else 0) * (-φ⁻¹) ^ (k + 1)))
      atTop (𝓝 y) := by
    have hsub : (fun N : ℕ => (Finset.range N).sum
        (fun k => (if negGreedyBit y k then (1 : ℝ) else 0) * (-φ⁻¹) ^ (k + 1))) =
        (fun N : ℕ => y - (-φ⁻¹) ^ N * negGreedyState y N) := by
      funext N
      linarith [negGreedy_partial_sum y N]
    rw [hsub]
    simpa only [sub_zero] using tendsto_const_nhds.sub hrem
  exact tendsto_nhds_unique hlim_sum hlim_y

/-! ## Part 4: Realization of Both Adler–Weiss Markov Rectangles `R₀` and `R₁` -/

/-- Helper to assemble a `TwoSidedGoldenSFT` from a nonnegative word `u : ℕ → Bool` and a
negative-index word `v : ℕ → Bool` (`k = -(n + 1)`), given compatibility at `(-1, 0)`. -/
def mkTwoSided (u v : ℕ → Bool)
    (hu : ∀ n : ℕ, u n = true → u (n + 1) = false)
    (hv : ∀ n : ℕ, v n = true → v (n + 1) = false)
    (hseam : v 0 = true → u 0 = false) : TwoSidedGoldenSFT where
  val := fun k => if 0 ≤ k then u k.toNat else v ((-k - 1).toNat)
  property := by
    intro k hk
    by_cases h0 : 0 ≤ k
    · have h1 : 0 ≤ k + 1 := by omega
      have hnat : (k + 1).toNat = k.toNat + 1 := by omega
      simp only [h0, h1, ↓reduceIte, hnat] at hk ⊢
      exact hu k.toNat hk
    · by_cases hm1 : k = -1
      · subst hm1
        simp only [show ¬ (0 : ℤ) ≤ -1 by omega, show (0 : ℤ) ≤ -1 + 1 by omega, ↓reduceIte] at hk ⊢
        exact hseam hk
      · have h1 : ¬ (0 : ℤ) ≤ k + 1 := by omega
        have hnat : (-k - 1).toNat = (-(k + 1) - 1).toNat + 1 := by omega
        simp only [h0, h1, ↓reduceIte] at hk ⊢
        -- Wait: `w k = v ((-k - 1).toNat)` and `w (k + 1) = v ((-(k + 1) - 1).toNat)`.
        -- Notice `(-k - 1).toNat = (-(k + 1) - 1).toNat + 1`, so we need `v (m + 1) = true → v m = false`!
        by_contra htrue
        have hvt : v (-(k + 1) - 1).toNat = true := by
          cases hvx : v (-(k + 1) - 1).toNat <;> simp_all
        have hnext := hv (-(k + 1) - 1).toNat hvt
        rw [← hnat] at hnext
        rw [hnext] at hk
        exact Bool.false_ne_true hk

private theorem posCoord_mkTwoSided (u v : ℕ → Bool) (hu hv hseam) :
    TwoSidedGoldenSFT.posCoord (mkTwoSided u v hu hv hseam) =
      ∑' n : ℕ, (if u n then (1 : ℝ) else 0) * (φ⁻¹) ^ n := by
  unfold TwoSidedGoldenSFT.posCoord TwoSidedGoldenSFT.bit mkTwoSided
  refine tsum_congr fun n => ?_
  simp only [Nat.cast_nonneg, ↓reduceIte, Int.toNat_natCast]

private theorem negCoord_mkTwoSided (u v : ℕ → Bool) (hu hv hseam) :
    TwoSidedGoldenSFT.negCoord (mkTwoSided u v hu hv hseam) =
      ∑' n : ℕ, (if v n then (1 : ℝ) else 0) * (-φ⁻¹) ^ (n + 1) := by
  unfold TwoSidedGoldenSFT.negCoord TwoSidedGoldenSFT.bit mkTwoSided
  refine tsum_congr fun n => ?_
  have hneg : ¬ (0 : ℤ) ≤ -(↑n + 1) := by omega
  have hnat : (-(-(↑n + 1) : ℤ) - 1).toNat = n := by omega
  simp only [hneg, ↓reduceIte, hnat]

/-- **Markov Rectangle `R₀ = [0, 1] × [-1, φ⁻¹]` Realization (`w(0) = false`)**:
Every `(p, q) ∈ [0, 1] × [-1, φ⁻¹]` is realized by a `w : TwoSidedGoldenSFT`. -/
theorem exists_word_of_rect0 {p q : ℝ} (hp0 : 0 ≤ p) (hp1 : p ≤ 1)
    (hq0 : -1 ≤ q) (hq1 : q ≤ φ⁻¹) :
    ∃ w : TwoSidedGoldenSFT,
      TwoSidedGoldenSFT.posCoord w = p ∧ TwoSidedGoldenSFT.negCoord w = q := by
  obtain ⟨u, hu0, hu, hup⟩ := exists_pos_word_unit hp0 hp1
  let v : ℕ → Bool := negGreedyBit q
  have hv : ∀ n : ℕ, v n = true → v (n + 1) = false := negGreedyBit_no_adj
  refine ⟨mkTwoSided u v hu hv (fun _ => hu0), ?_, ?_⟩
  · rw [posCoord_mkTwoSided]; exact hup
  · rw [negCoord_mkTwoSided]; exact negGreedy_tsum hq0 hq1

/-- **Markov Rectangle `R₁ = [1, φ] × [-φ⁻², φ⁻¹]` Realization (`w(0) = true`)**:
Every `(p, q) ∈ [1, φ] × [-φ⁻², φ⁻¹]` is realized by a `w : TwoSidedGoldenSFT`. -/
theorem exists_word_of_rect1 {p q : ℝ} (hp0 : 1 ≤ p) (hp1 : p ≤ φ)
    (hq0 : -(φ⁻¹) ^ 2 ≤ q) (hq1 : q ≤ φ⁻¹) :
    ∃ w : TwoSidedGoldenSFT,
      TwoSidedGoldenSFT.posCoord w = p ∧ TwoSidedGoldenSFT.negCoord w = q := by
  -- Set `p' = φ * (p - 1) ∈ [0, 1]` and build `u'` with `u' 0 = false`, `posCoord u' = p'`.
  -- Wait: we only need `u 0 = true, u 1 = false` and `∑_{n ≥ 1} u n * φ⁻ⁿ = p - 1 ∈ [0, φ⁻¹]`!
  -- Actually `φ * (p - 1) ∈ [0, 1]` since `φ * (φ - 1) = 1`, so `p' = φ * (p - 1) ∈ [0, 1]`
  -- gives `u'` with `u' 0 = false` and `∑ u' n φ⁻ⁿ = p'`, hence
  -- `u 0 = true, u (k+1) = u' k` has `u 1 = u' 0 = false` and sum `1 + φ⁻¹ * p' = p`!
  have hp'0 : 0 ≤ φ * (p - 1) := mul_nonneg Real.goldenRatio_pos.le (by linarith)
  have hp'1 : φ * (p - 1) ≤ 1 := by
    have hmul : φ * (p - 1) ≤ φ * (φ - 1) :=
      mul_le_mul_of_nonneg_left (by linarith) Real.goldenRatio_pos.le
    have hsq : φ * (φ - 1) = 1 := by nlinarith [Real.goldenRatio_sq]
    linarith
  obtain ⟨u', hu'0, hu', hu'p⟩ := exists_pos_word_unit hp'0 hp'1
  let u : ℕ → Bool := fun n => match n with | 0 => true | k + 1 => u' k
  have hu : ∀ n : ℕ, u n = true → u (n + 1) = false := by
    intro n hn
    cases n with
    | zero => exact hu'0
    | succ k => exact hu' k hn
  have hq_lo : -1 ≤ q := by
    have hsq : (φ⁻¹ : ℝ) ^ 2 = 1 - φ⁻¹ := phi_inv_sq_eq
    linarith [TwoSidedGoldenSFT.phi_inv_pos]
  let v : ℕ → Bool := negGreedyBit q
  have hv : ∀ n : ℕ, v n = true → v (n + 1) = false := negGreedyBit_no_adj
  have hv0 : v 0 = false := by
    simp only [v, negGreedyBit, negGreedyState, decide_eq_false_iff_not, not_lt]
    exact hq0
  have hseam : v 0 = true → u 0 = false := by
    intro h; rw [hv0] at h; exact absurd h Bool.false_ne_true
  refine ⟨mkTwoSided u v hu hv hseam, ?_, ?_⟩
  · rw [posCoord_mkTwoSided]
    have hsumm : Summable (fun n : ℕ => (if u n then (1 : ℝ) else 0) * (φ⁻¹) ^ n) := by
      refine Summable.of_nonneg_of_le (fun n => by split_ifs <;> positivity)
        (fun n => by
          split_ifs
          · simp only [one_mul, le_refl]
          · simp only [zero_mul]; exact pow_nonneg TwoSidedGoldenSFT.phi_inv_pos.le n)
        (summable_geometric_of_lt_one TwoSidedGoldenSFT.phi_inv_pos.le
          TwoSidedGoldenSFT.phi_inv_lt_one)
    rw [hsumm.tsum_eq_zero_add]
    have h0 : (if u 0 then (1 : ℝ) else 0) * (φ⁻¹) ^ 0 = 1 := by simp [u]
    rw [h0]
    have htail : (∑' k : ℕ, (if u (k + 1) then (1 : ℝ) else 0) * (φ⁻¹) ^ (k + 1)) =
        φ⁻¹ * (∑' k : ℕ, (if u' k then (1 : ℝ) else 0) * (φ⁻¹) ^ k) := by
      have hsumm' : Summable (fun k : ℕ => (if u' k then (1 : ℝ) else 0) * (φ⁻¹) ^ k) := by
        refine Summable.of_nonneg_of_le (fun n => by split_ifs <;> positivity)
          (fun n => by
            split_ifs
            · simp only [one_mul, le_refl]
            · simp only [zero_mul]; exact pow_nonneg TwoSidedGoldenSFT.phi_inv_pos.le n)
          (summable_geometric_of_lt_one TwoSidedGoldenSFT.phi_inv_pos.le
            TwoSidedGoldenSFT.phi_inv_lt_one)
      rw [← hsumm'.tsum_mul_left]
      congr 1; funext k
      simp only [u, pow_succ']
      ring
    rw [htail, hu'p]
    have h1 : φ⁻¹ * (φ * (p - 1)) = p - 1 := by
      rw [← mul_assoc, inv_mul_cancel₀ Real.goldenRatio_pos.ne', one_mul]
    linarith
  · rw [negCoord_mkTwoSided]; exact negGreedy_tsum hq_lo hq1

/-! ## Part 5: Adler–Weiss Two-Rectangle Covering of `𝕋²` & Main Surjectivity Theorem -/

/-- Inverse eigenbasis identity: if `p = φ⁻¹ * x + y` and `q = φ * x - y`, then
`((p + q) / √5, (φ * p - φ⁻¹ * q) / √5) = (x, y)`. -/
private theorem eigenbasis_inv_eq (x y : ℝ) :
    let p := φ⁻¹ * x + y
    let q := φ * x - y
    ((p + q) / Real.sqrt 5, (φ * p - φ⁻¹ * q) / Real.sqrt 5) = (x, y) := by
  have hs5 : Real.sqrt 5 = 2 * φ - 1 := TwoSidedGoldenSFT.sqrt5_eq_two_phi_sub_one
  have hs5_ne : Real.sqrt 5 ≠ 0 := TwoSidedGoldenSFT.sqrt5_ne_zero
  have hinv : (φ⁻¹ : ℝ) = φ - 1 := TwoSidedGoldenSFT.phi_inv_eq_sub_one
  ext
  · simp only
    rw [div_eq_iff hs5_ne, hinv, hs5]
    ring
  · simp only
    rw [div_eq_iff hs5_ne, hinv, hs5]
    ring

/-- **Adler–Weiss Two-Rectangle Fundamental Domain Covering**:
Every point `(x₀, y₀) ∈ ℝ²` is `ℤ²`-equivalent to a point `(x, y)` whose eigenbasis
coordinates `(p, q) = (φ⁻¹ * x + y, φ * x - y)` lie in `R₀ ∪ R₁`. -/
theorem exists_torus_rep_in_markov_rects (pt : ℝ × ℝ) :
    ∃ (x y : ℝ),
      toTorus2 (x, y) = toTorus2 pt ∧
      ((0 ≤ φ⁻¹ * x + y ∧ φ⁻¹ * x + y ≤ 1 ∧ -1 ≤ φ * x - y ∧ φ * x - y ≤ φ⁻¹) ∨
       (1 ≤ φ⁻¹ * x + y ∧ φ⁻¹ * x + y ≤ φ ∧ -(φ⁻¹) ^ 2 ≤ φ * x - y ∧ φ * x - y ≤ φ⁻¹)) := by
  -- First reduce `pt` modulo `ℤ²` into `[0, 1) × [0, 1)`.
  let x₁ : ℝ := Int.fract pt.1
  let y₁ : ℝ := Int.fract pt.2
  have hx1_0 : 0 ≤ x₁ := Int.fract_nonneg pt.1
  have hx1_1 : x₁ < 1 := Int.fract_lt_one pt.1
  have hy1_0 : 0 ≤ y₁ := Int.fract_nonneg pt.2
  have hy1_1 : y₁ < 1 := Int.fract_lt_one pt.2
  have hrel1 : toTorus2 (x₁, y₁) = toTorus2 pt := by
    rw [toTorus2_eq_iff]
    refine ⟨-⌊pt.1⌋, -⌊pt.2⌋, ?_, ?_⟩
    · simp only [x₁, Int.fract, Int.cast_neg]; ring
    · simp only [y₁, Int.fract, Int.cast_neg]; ring
  have hshift_eq : ∀ (m n : ℤ), toTorus2 (x₁ + m, y₁ + n) = toTorus2 pt := by
    intro m n
    rw [← hrel1, toTorus2_eq_iff]
    exact ⟨m, n, by ring, by ring⟩
  let p := φ⁻¹ * x₁ + y₁
  let q := φ * x₁ - y₁
  have hinv : (φ⁻¹ : ℝ) = φ - 1 := TwoSidedGoldenSFT.phi_inv_eq_sub_one
  have hsq : (φ⁻¹ : ℝ) ^ 2 = 1 - φ⁻¹ := phi_inv_sq_eq
  have hp_lo : 0 ≤ p := by
    have : 0 ≤ φ⁻¹ * x₁ := mul_nonneg TwoSidedGoldenSFT.phi_inv_pos.le hx1_0
    linarith
  have hp_hi : p < φ := by
    have : φ⁻¹ * x₁ < φ⁻¹ * 1 := mul_lt_mul_of_pos_left hx1_1 TwoSidedGoldenSFT.phi_inv_pos
    linarith
  have hq_lo : -1 < q := by
    have : 0 ≤ φ * x₁ := mul_nonneg Real.goldenRatio_pos.le hx1_0
    linarith
  have hq_hi : q < φ := by
    have : φ * x₁ < φ * 1 := mul_lt_mul_of_pos_left hx1_1 Real.goldenRatio_pos
    linarith
  -- Split into the 4 elementary linear regions of `[0, 1) × [0, 1)`.
  by_cases hq : q ≤ φ⁻¹
  · by_cases hp : p ≤ 1
    · -- Case 1: `(x₁, y₁)` already lies in `R₀`.
      exact ⟨x₁, y₁, hrel1, Or.inl ⟨hp_lo, hp, hq_lo.le, hq⟩⟩
    · push Not at hp
      by_cases hq2 : -(φ⁻¹) ^ 2 ≤ q
      · -- Case 2a: `(x₁, y₁)` already lies in `R₁`.
        exact ⟨x₁, y₁, hrel1, Or.inr ⟨hp.le, hp_hi.le, hq2, hq⟩⟩
      · -- Case 2b: shift by `(0, -1)` → `(p', q') = (p - 1, q + 1) ∈ R₀`.
        push Not at hq2
        refine ⟨x₁ + (0 : ℤ), y₁ + (-1 : ℤ), hshift_eq 0 (-1), Or.inl ?_⟩
        simp only [Int.cast_zero, Int.cast_neg, Int.cast_one, add_zero]
        have hlt1 : (φ⁻¹ : ℝ) < 1 := TwoSidedGoldenSFT.phi_inv_lt_one
        refine ⟨by linarith, by linarith, by linarith, by linarith⟩
  · push Not at hq
    by_cases hp : φ⁻¹ ≤ p
    · -- Case 3a: shift by `(-1, 0)` → `(p', q') = (p - φ⁻¹, q - φ) ∈ R₀`.
      refine ⟨x₁ + (-1 : ℤ), y₁ + (0 : ℤ), hshift_eq (-1) 0, Or.inl ?_⟩
      simp only [Int.cast_zero, Int.cast_neg, Int.cast_one, add_zero]
      have hphi_pos : 0 < (φ⁻¹ : ℝ) := TwoSidedGoldenSFT.phi_inv_pos
      refine ⟨by linarith, by linarith, by linarith, by linarith⟩
    · -- Case 3b: shift by `(0, +1)` → `(p', q') = (p + 1, q - 1) ∈ R₁`.
      push Not at hp
      refine ⟨x₁ + (0 : ℤ), y₁ + (1 : ℤ), hshift_eq 0 1, Or.inr ?_⟩
      simp only [Int.cast_zero, Int.cast_one, add_zero]
      refine ⟨by linarith, by linarith, by linarith, by linarith⟩

/-- **Main Theorem (Surjectivity of `torusCode : TwoSidedGoldenSFT → Torus2`)**:
Every point `z ∈ Torus2 = ℝ² / ℤ²` is realized as `torusCode w` for at least one
two-sided admissible golden sequence `w : TwoSidedGoldenSFT`. -/
theorem torusCode_surjective : Function.Surjective torusCode := by
  intro z
  induction z using Quotient.inductionOn with
  | h pt =>
    obtain ⟨x, y, heq, hrect⟩ := exists_torus_rep_in_markov_rects pt
    let p := φ⁻¹ * x + y
    let q := φ * x - y
    have hword : ∃ w : TwoSidedGoldenSFT,
        TwoSidedGoldenSFT.posCoord w = p ∧ TwoSidedGoldenSFT.negCoord w = q := by
      rcases hrect with ⟨hp0, hp1, hq0, hq1⟩ | ⟨hp0, hp1, hq0, hq1⟩
      · exact exists_word_of_rect0 hp0 hp1 hq0 hq1
      · exact exists_word_of_rect1 hp0 hp1 hq0 hq1
    obtain ⟨w, hwp, hwq⟩ := hword
    refine ⟨w, ?_⟩
    change toTorus2 (TwoSidedGoldenSFT.codePoint w) = toTorus2 pt
    rw [← heq]
    congr 1
    unfold TwoSidedGoldenSFT.codePoint
    rw [hwp, hwq]
    exact eigenbasis_inv_eq x y

end D0.Condensed
