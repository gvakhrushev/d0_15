import D0.Spectral.DeltaAlphaExact
import Mathlib.Data.Nat.Choose.Sum
import Mathlib.NumberTheory.Real.GoldenRatio
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# Weight, multiplicity and trace calculations

Research draft. The base-e exclusion assumes that log φ is outside the golden field.
At fixed normalization 1/5 the displayed target fixes dimension seven.
Allowing a rational normalization for each dimension leaves a free
choice. The trace and discriminant identities do not select a physical
weight or establish uniqueness of a microscopic realization.
-/

namespace D0.GRClosure

open scoped goldenRatio

/-- Membership in the golden quadratic field `ℚ(φ) ⊂ ℝ`. -/
def inGoldenField (x : ℝ) : Prop :=
  ∃ a b : ℚ, x = (a : ℝ) + (b : ℝ) * φ

/-- Sum of the binomial multiplicities for eleven generators. -/
theorem clifford_fock_v11_dim :
    (∑ k ∈ Finset.range 12, Nat.choose 11 k) = 2048 := by
  rw [Nat.sum_range_choose 11]
  norm_num

/-- Exact golden identity `1 - φ⁻³ = 2 / φ^2` (equivalently `φ^3 - 1 = 2 * φ`). -/
theorem one_sub_inv_phi_cube : 1 - (φ⁻¹) ^ 3 = 2 / φ ^ 2 := by
  have hφ : φ ≠ 0 := Real.goldenRatio_pos.ne'
  have hsq : φ ^ 2 = φ + 1 := Real.goldenRatio_sq
  have hcube : φ ^ 3 = 2 * φ + 1 := by
    calc
      φ ^ 3 = φ ^ 2 * φ := by ring
      _ = (φ + 1) * φ := by rw [hsq]
      _ = φ ^ 2 + φ := by ring
      _ = (φ + 1) + φ := by rw [hsq]
      _ = 2 * φ + 1 := by ring
  calc
    1 - (φ⁻¹) ^ 3 = (φ ^ 3 - 1) / φ ^ 3 := by
      rw [inv_pow, ← one_div, one_sub_div (pow_ne_zero 3 hφ)]
    _ = (φ * 2) / (φ * φ ^ 2) := by
      have hnum : φ ^ 3 - 1 = φ * 2 := by linarith
      have hden : φ ^ 3 = φ * φ ^ 2 := by ring
      rw [hnum, hden]
    _ = 2 / φ ^ 2 := mul_div_mul_left 2 (φ ^ 2) hφ

/-- Exact `ℚ(φ)` Clifford–Fock sum identity for `Λ*(V_11)`:
`2^11 / (1 - φ⁻³) = 1024 * φ^2`. -/
theorem r5_clifford_fock_exact_sum :
    ((2 : ℝ) ^ 11) / (1 - (φ⁻¹) ^ 3) = 1024 * φ ^ 2 := by
  have hφ2 : φ ^ 2 ≠ 0 := pow_ne_zero 2 Real.goldenRatio_pos.ne'
  rw [one_sub_inv_phi_cube, div_div_eq_mul_div]
  ring

/-- Exact intrinsic `log_{φ^3}` target value on `Λ*(V_11)` with geometric weight `6/5`:
`(6 / 5) * 2^11 = 12288 / 5 = 2457.6`. -/
theorem r5_intrinsic_target_exact :
    ((6 : ℚ) / 5) * (2 : ℚ) ^ 11 = 12288 / 5 := by
  norm_num

/-- Exact inverse sixteenth power in the golden basis. -/
theorem phi_inv16_exact : phi⁻¹ ^ 16 = 1597 - 987 * phi := by
  have h8 : phi⁻¹ ^ 8 = 34 - 21 * phi := by
    rw [show phi⁻¹ ^ 8 = phi⁻¹ ^ 6 * phi⁻¹ ^ 2 by ring, Spectral.phi_inv6, Spectral.phi_inv2]
    linear_combination 8 * phi_sq
  rw [show phi⁻¹ ^ 16 = (phi⁻¹ ^ 8) ^ 2 by ring, h8]
  linear_combination 441 * phi_sq

/-- Strict bounds on the exact expression in `D0.Spectral.delta_alpha_exact`. -/
theorem r5_delta_alpha_strict_bounds :
    -(phi⁻¹ ^ 16) < (-156109 / 5 + 289442 / 15 * phi) ∧
    (-156109 / 5 + 289442 / 15 * phi) < 0 := by
  rw [phi_inv16_exact]
  have hlo : 614107 < 274637 * Real.sqrt 5 := by
    apply lt_of_pow_lt_pow_left₀ 2 (by positivity)
    rw [mul_pow, sqrt_five_sq]
    norm_num
  have hhi : 144721 * Real.sqrt 5 < 323606 := by
    apply lt_of_pow_lt_pow_left₀ 2 (by positivity)
    rw [mul_pow, sqrt_five_sq]
    norm_num
  unfold phi
  constructor <;> linarith

/-- Conditional exclusion assuming that log φ is outside the specified field. -/
theorem r5_base_e_nogo (w : ℚ) (hw : w ≠ 0)
    (hTransc : ¬ inGoldenField (Real.log φ)) :
    ¬ inGoldenField ((w : ℝ) / (3 * Real.log φ)) := by
  intro ⟨a, b, hab⟩
  have hlog_pos : 0 < Real.log φ := Real.log_pos Real.one_lt_goldenRatio
  have hlog_ne : Real.log φ ≠ 0 := hlog_pos.ne'
  have hwR : (w : ℝ) ≠ 0 := by exact_mod_cast hw
  have hne : (a : ℝ) + (b : ℝ) * φ ≠ 0 := by
    rw [← hab]
    exact div_ne_zero hwR (mul_ne_zero (by norm_num) hlog_ne)
  have hnorm_ne : ((a ^ 2 + a * b - b ^ 2 : ℚ) : ℝ) ≠ 0 := by
    intro hz
    have hq : a ^ 2 + a * b - b ^ 2 = 0 := by exact_mod_cast hz
    by_cases hb : b = 0
    · subst hb
      have ha : a = 0 := by nlinarith
      subst ha
      simp at hne
    · have hbR : (b : ℝ) ≠ 0 := by exact_mod_cast hb
      have hprod : ((a : ℝ) + (b : ℝ) * φ) * ((a : ℝ) + (b : ℝ) * Real.goldenConj) =
          ((a ^ 2 + a * b - b ^ 2 : ℚ) : ℝ) := by
        have hsum : φ + Real.goldenConj = 1 := Real.goldenRatio_add_goldenConj
        have hmul : φ * Real.goldenConj = -1 := Real.goldenRatio_mul_goldenConj
        push_cast
        linear_combination (a : ℝ) * (b : ℝ) * hsum + (b : ℝ) ^ 2 * hmul
      rw [hz] at hprod
      have hconj : (a : ℝ) + (b : ℝ) * Real.goldenConj = 0 :=
        (mul_eq_zero.mp hprod).resolve_left hne
      apply Real.goldenConj_irrational
      refine ⟨-a / b, ?_⟩
      push_cast
      apply (div_eq_iff hbR).mpr
      linarith
  apply hTransc
  let N : ℚ := a ^ 2 + a * b - b ^ 2
  refine ⟨(w * (a + b)) / (3 * N), (-w * b) / (3 * N), ?_⟩
  have hN : (N : ℝ) ≠ 0 := hnorm_ne
  have hinv : ((a : ℝ) + (b : ℝ) * φ) * (((a : ℝ) + (b : ℝ)) - (b : ℝ) * φ) = (N : ℝ) := by
    have hsq : φ ^ 2 = φ + 1 := Real.goldenRatio_sq
    dsimp [N]
    push_cast
    linear_combination -(b : ℝ) ^ 2 * hsq
  have hlog_eq : Real.log φ = (w : ℝ) / (3 * ((a : ℝ) + (b : ℝ) * φ)) := by
    have h1 : (w : ℝ) = ((a : ℝ) + (b : ℝ) * φ) * (3 * Real.log φ) :=
      (div_eq_iff (mul_ne_zero (by norm_num) hlog_ne)).mp hab
    apply (eq_div_iff (mul_ne_zero (by norm_num) hne)).mpr
    linarith
  have hrhs : (((w * (a + b)) / (3 * N) : ℚ) : ℝ) + (((-w * b) / (3 * N) : ℚ) : ℝ) * φ =
      (w : ℝ) * (((a : ℝ) + (b : ℝ)) - (b : ℝ) * φ) / (3 * (N : ℝ)) := by
    push_cast
    ring
  rw [hlog_eq, hrhs,
    div_eq_div_iff (mul_ne_zero (by norm_num) hne) (mul_ne_zero (by norm_num) hN)]
  linear_combination (w : ℝ) * 3 * hinv.symm

/-- For a golden-field numerator the specified quotient misses the rational target
under the same log assumption. The quotient formula itself is an input. -/
theorem base_e_log_cesaro_nogo
    (hTransc : ¬ inGoldenField (Real.log φ)) (a b : ℚ) :
    ((a : ℝ) + b * φ) / (3 * Real.log φ) ≠ (12288 / 5 : ℝ) := by
  intro heq
  have hlog : 0 < Real.log φ := Real.log_pos Real.one_lt_goldenRatio
  have hmul := (div_eq_iff (by positivity : 3 * Real.log φ ≠ 0)).mp heq
  apply hTransc
  refine ⟨5 / 36864 * a, 5 / 36864 * b, ?_⟩
  push_cast
  linarith

/-- Selection underdetermination boundary: for any rational target `T` and any
Clifford–Fock dimension `d : ℕ`, there is a unique rational weight `w = T / 2^d`
satisfying `w * 2^d = T`. Hence matching `2457.6` alone does not select `(11, 6/5)`. -/
theorem r5_selection_underdetermination (T : ℚ) (d : ℕ) :
    ∃! w : ℚ, w * (2 : ℚ) ^ d = T := by
  have hpow : (2 : ℚ) ^ d ≠ 0 := pow_ne_zero d (by norm_num)
  refine ⟨T / (2 : ℚ) ^ d, div_mul_cancel₀ T hpow, ?_⟩
  intro w hw
  exact (eq_div_iff hpow).mpr hw

/-- Seven fixed alternatives miss the target. Allowing a positive rational weight
that depends on the dimension recovers it for every dimension. -/
theorem R5SelectionBoundary :
    ((6 / 5 : ℚ) * 2 ^ 9 ≠ 12288 / 5) ∧
    ((6 / 5 : ℚ) * 2 ^ 13 ≠ 12288 / 5) ∧
    ((6 / 5 : ℚ) * 2 ^ 10 ≠ 12288 / 5) ∧
    ((1 : ℚ) * 2 ^ 11 ≠ 12288 / 5) ∧
    ((5 / 4 : ℚ) * 2 ^ 11 ≠ 12288 / 5) ∧
    ((11 / 10 : ℚ) * 2 ^ 11 ≠ 12288 / 5) ∧
    ((12 / 11 : ℚ) * 2 ^ 11 ≠ 12288 / 5) ∧
    (∀ d : ℕ, ∃ w : ℚ, 0 < w ∧ w * (2 : ℚ) ^ d = 12288 / 5) := by
  norm_num
  intro d
  obtain ⟨w, hw, _⟩ := r5_selection_underdetermination (12288 / 5) d
  have hpos : 0 < w * (2 : ℚ) ^ d := by rw [hw]; norm_num
  exact ⟨w, pos_of_mul_pos_left hpos (by positivity), hw⟩

/-- **R5 Hodge–CAR First-Shell Factorization Audit**:
The Hodge–CAR Dirac kernel has dimension `16 = 2^4` (`ArchiveHodgeCARDiracKernel`) and the
spatial first shell has rank `96 = 6 * 16` (`ArchiveHodgeCARDiracShell`), giving the exact
ratio `96 / 16 = 6` and the factorization `(96 / 5) * 2^7 = (6 / 5) * 2^11 = 12288 / 5`.
Combined with `r5_selection_underdetermination`, this sharpens the R5 boundary: the numerator
`6` matches the Hodge–CAR shell/kernel ratio, while the discriminant denominator `5 = Δ(ℤ[φ])`
and the remaining `2^7` factor (`11 = 4 + 7`) are not forced by `(16, 96)` alone. -/
theorem r5_hodge_car_shell_factorization :
    ((96 : ℚ) / 16 = 6) ∧
    (((96 : ℚ) / 5) * (2 : ℚ) ^ 7 = ((6 : ℚ) / 5) * (2 : ℚ) ^ 11) ∧
    (((96 : ℚ) / 5) * (2 : ℚ) ^ 7 = 12288 / 5) := by
  norm_num

/-- Three golden-ratio identities giving the discriminant value five. -/
theorem golden_discriminant_and_ramification :
    (φ - Real.goldenConj) ^ 2 = 5 ∧
    (2 * φ - 1) ^ 2 = 5 ∧
    φ - Real.goldenConj = 2 * φ - 1 := by
  have hsum : φ + Real.goldenConj = 1 := Real.goldenRatio_add_goldenConj
  have hsq : φ ^ 2 = φ + 1 := Real.goldenRatio_sq
  have hdiff : φ - Real.goldenConj = 2 * φ - 1 := by linarith
  have h5 : (2 * φ - 1) ^ 2 = 5 := by
    calc (2 * φ - 1) ^ 2 = 4 * φ ^ 2 - 4 * φ + 1 := by ring
      _ = 4 * (φ + 1) - 4 * φ + 1 := by rw [hsq]
      _ = 5 := by ring
  exact ⟨by rw [hdiff]; exact h5, h5, hdiff⟩

/-- Arithmetic factorization of the prescribed target using the discriminant. -/
theorem r5_algebraic_discriminant_factorization :
    ((2 : ℕ) ^ 11 = 2 ^ 4 * 2 ^ 7) ∧
    ((2 : ℕ) ^ 4 = 16) ∧
    ((2 : ℕ) ^ 7 = 128) ∧
    ((((96 : ℝ) / 16) / (φ - Real.goldenConj) ^ 2) * ((2 : ℝ) ^ 4 * (2 : ℝ) ^ 7) =
      (12288 : ℝ) / 5) := by
  have hdisc : (φ - Real.goldenConj) ^ 2 = 5 := golden_discriminant_and_ramification.1
  refine ⟨by norm_num, by norm_num, by norm_num, ?_⟩
  rw [hdisc]
  norm_num

/-- **Sharpened R5 Selection Boundary (`V_7` & `1 / Δ(ℤ[φ])` Isolation)**:
Even after fixing the 4D Hodge–CAR kernel (`dim = 2^4 = 16`) and its first-shell ratio
`96 / 16 = 6`, for any candidate internal dimension `d_int : ℕ` (total dimension `4 + d_int`)
and any nonzero normalization factor `c : ℚ`, matching the target `T = 12288 / 5` forces
`c * 2^d_int = 128 / 5` — i.e., `d_int = 7` is uniquely pinned **if and only if** the
normalization equals the inverse discriminant `c = 1 / 5 = 1 / Δ(ℤ[φ])`. Conversely, for
every `d_int : ℕ` there exists a unique rational `c = 128 / (5 * 2^d_int)` matching `T`. -/
theorem r5_residual_selection_boundary :
    (∀ (d_int : ℕ) (c : ℚ),
      (6 * c) * ((2 : ℚ) ^ 4 * (2 : ℚ) ^ d_int) = 12288 / 5 ↔
      c * (2 : ℚ) ^ d_int = 128 / 5) ∧
    (∀ d_int : ℕ, ∃! c : ℚ,
      (6 * c) * ((2 : ℚ) ^ 4 * (2 : ℚ) ^ d_int) = 12288 / 5) ∧
    (∀ d_int : ℕ,
      ((6 * ((1 : ℚ) / 5)) * ((2 : ℚ) ^ 4 * (2 : ℚ) ^ d_int) = 12288 / 5 ↔ d_int = 7)) := by
  refine ⟨?_, ?_, ?_⟩
  · intro d_int c
    constructor <;> intro h <;> linarith
  · intro d_int
    have hpow : (2 : ℚ) ^ d_int ≠ 0 := pow_ne_zero d_int (by norm_num)
    refine ⟨(128 / 5) / (2 : ℚ) ^ d_int, ?_, ?_⟩
    · have hmul : ((128 / 5) / (2 : ℚ) ^ d_int) * (2 : ℚ) ^ d_int = 128 / 5 :=
        div_mul_cancel₀ _ hpow
      linarith
    · intro c hc
      have hmul : c * (2 : ℚ) ^ d_int = 128 / 5 := by linarith
      exact (eq_div_iff hpow).mpr hmul
  · intro d_int
    constructor
    · intro h
      have hpow : (2 : ℚ) ^ d_int = (2 : ℚ) ^ 7 := by linarith
      have hnat : (2 : ℕ) ^ d_int = (2 : ℕ) ^ 7 := by exact_mod_cast hpow
      exact Nat.pow_right_injective (by norm_num) hnat
    · intro hd
      subst hd
      norm_num

/-! ## Trace-Form Dual Lattice (Inverse Different `𝔇⁻¹ = (1 / √5) · ℤ[φ]`) & Exact Origin of `1/5` -/

/-- Field trace `Tr_{ℚ(φ)/ℚ}(a + b φ) = 2a + b`. -/
def goldenTrace (a b : ℚ) : ℚ := 2 * a + b

/-- Exact Galois-sum identity `Tr(a + b φ) = (a + b φ) + (a + b ψ)` in `ℝ`. -/
theorem goldenTrace_eq_add_conj (a b : ℚ) :
    ((goldenTrace a b : ℚ) : ℝ) =
      ((a : ℝ) + (b : ℝ) * φ) + ((a : ℝ) + (b : ℝ) * Real.goldenConj) := by
  unfold goldenTrace
  have hsum : φ + Real.goldenConj = 1 := Real.goldenRatio_add_goldenConj
  push_cast
  linear_combination -(b : ℝ) * hsum

/-- Exact trace-form Gram matrix determinant on the integral basis `(1, φ)` of `ℤ[φ]`:
`Tr(1·1) = 2`, `Tr(1·φ) = 1`, `Tr(φ·φ) = Tr(1 + φ) = 3`, with determinant `2 * 3 - 1 * 1 = 5 = Δ(ℤ[φ])`. -/
theorem golden_trace_gram_det :
    goldenTrace 1 0 = 2 ∧
    goldenTrace 0 1 = 1 ∧
    goldenTrace 1 1 = 3 ∧
    goldenTrace 1 0 * goldenTrace 1 1 - goldenTrace 0 1 * goldenTrace 0 1 = 5 := by
  unfold goldenTrace
  norm_num

/-- Three trace pairings and the products of the two dual elements with 2φ−1. The products are φ−1 and 1. -/
theorem golden_inverse_different_dual_basis :
    let e0 : ℝ := ((3 : ℝ) - φ) / 5
    let e1 : ℝ := (-(1 : ℝ) + 2 * φ) / 5
    goldenTrace (3 / 5) (-1 / 5) = 1 ∧
    goldenTrace (-1 / 5) (2 / 5) = 0 ∧
    goldenTrace (2 / 5) (1 / 5) = 1 ∧
    (2 * φ - 1) * e0 = φ - 1 ∧
    (2 * φ - 1) * e1 = 1 := by
  have hsq : φ ^ 2 = φ + 1 := Real.goldenRatio_sq
  unfold goldenTrace
  refine ⟨by norm_num, by norm_num, by norm_num, ?_, ?_⟩
  · dsimp only
    linear_combination -(2 : ℝ) / 5 * hsq
  · dsimp only
    linear_combination (4 : ℝ) / 5 * hsq

/-! ## Sharp Fiber-Scale Invariance & `V_7` Selection No-Go Theorem -/

/-- **Fiber-Scale Invariance of the R5 Clifford–Fock Target**:
Under the discrete scaling symmetry `(d_int, c) ↦ (d_int + m, c / 2^m)` (`m : ℕ`),
the product `(6 * c) * (2^4 * 2^d_int)` is identically invariant. -/
theorem r5_v7_fiber_scale_invariance (d_int m : ℕ) (c : ℚ) :
    (6 * (c / (2 : ℚ) ^ m)) * ((2 : ℚ) ^ 4 * (2 : ℚ) ^ (d_int + m)) =
    (6 * c) * ((2 : ℚ) ^ 4 * (2 : ℚ) ^ d_int) := by
  have hpow : (2 : ℚ) ^ m ≠ 0 := pow_ne_zero m (by norm_num)
  rw [pow_add]
  field_simp [hpow]

/-- A rescaling of the weight compensates for a change of dimension. -/
theorem r5_v7_selection_nogo (m : ℕ) :
    (6 * (((1 : ℚ) / 5) / (2 : ℚ) ^ m)) * ((2 : ℚ) ^ 4 * (2 : ℚ) ^ (7 + m)) = 12288 / 5 ∧
    (1 ≤ m → 7 + m ≠ 7) := by
  constructor
  · rw [r5_v7_fiber_scale_invariance]
    norm_num
  · intro hm
    omega

end D0.GRClosure
