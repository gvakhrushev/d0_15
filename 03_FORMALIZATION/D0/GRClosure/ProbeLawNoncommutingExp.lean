import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.SmoothSeries
import Mathlib.Analysis.Normed.Algebra.Exponential
import Mathlib.Analysis.SpecialFunctions.Exponential
import Mathlib.Analysis.SpecificLimits.Normed
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Tactic
import D0.GRClosure.ProbeLawExpPlaquetteBound

/-!
# Noncommuting Banach-Algebra Exponential Derivatives & Plaquette `C'''(t)` Closure

Proves that for **any** complete (possibly noncommuting) normed ring `𝒜`
(`[NormedRing 𝒜] [NormOneClass 𝒜] [NormedAlgebra ℝ 𝒜] [CompleteSpace 𝒜]`,
including `Matrix (Fin 4) (Fin 4) ℝ` with operator norm) and **any**
noncommuting elements `A, D : 𝒜` (`[A, D] ≠ 0` allowed), the actual
exponential curve `t ↦ NormedSpace.exp (A + t • D)` is `C³` on all of `ℝ`
and obeys the sharp noncommuting derivative bounds:

  `‖d^k/dt^k NormedSpace.exp (A + t • D)‖ ≤ Real.exp ‖A + t • D‖ * ‖D‖ ^ k`
  for `k ∈ {0, 1, 2, 3}`.

Proof architecture (zero Duhamel integrals, 100% elementary Banach-algebra
induction + termwise differentiation via `hasDerivAt_tsum_of_isPreconnected`):
1. Recursive derivatives `pow0, pow1, pow2, pow3` of `t ↦ (A + t • D) ^ n`
   using noncommuting `HasDerivAt.mul`.
2. Sharp falling-factorial norm bounds on `pow0..pow3` by induction on `n`.
3. Uniform shifted-factorial majorant `majorant k M d n` with exact sum
   `Real.exp M * d ^ k`.
4. `noncommutingExpFactor`: constructs an `ExpBoundFactor 𝒜` directly for
   `t ↦ NormedSpace.exp (s • (A + t • D))` (`|s| = 1`), closing the last
   noncommuting matrix-exponential witness gap in `ProbeLawExpPlaquetteBound`.
5. `noncommuting_exp_plaquette_third_deriv_bound`: proves the exact
   4-factor plaquette `C'''(t)` bound for actual exponentials
   `P(t) = ∏_{a=0}^3 NormedSpace.exp (s_a • (A_a + t • D_a))` with **zero**
   commutativity assumptions and **zero** `hc` assumption.

Status: Pending local `lake --dir=03_FORMALIZATION build D0.GRClosure.ProbeLawNoncommutingExp`
verification (`GR_closed=false`, `0/16` external acceptances).
-/

namespace D0.GRClosure.ProbeLawNoncommutingExp

open Set Filter Topology
open D0.GRClosure.ProbeLawExpPlaquetteBound

section PowerDerivatives

set_option linter.unusedSectionVars false

variable {𝒜 : Type*} [NormedRing 𝒜] [NormOneClass 𝒜] [NormedAlgebra ℝ 𝒜]

/-- Derivative of the affine path `t ↦ A + t • D` in any normed `ℝ`-algebra. -/
theorem hasDerivAt_affine (A D : 𝒜) (t : ℝ) :
    HasDerivAt (fun x : ℝ => A + x • D) D t := by
  simpa using ((hasDerivAt_id t).smul_const D).const_add A

/-- `0`-th derivative of `t ↦ (A + t • D) ^ n`. -/
def pow0 (A D : 𝒜) (n : ℕ) (t : ℝ) : 𝒜 :=
  (A + t • D) ^ n

/-- `1`-st derivative of `t ↦ (A + t • D) ^ n` (valid for noncommuting `A, D`). -/
def pow1 (A D : 𝒜) : ℕ → ℝ → 𝒜
  | 0, _ => 0
  | n + 1, t => D * pow0 A D n t + (A + t • D) * pow1 A D n t

/-- `2`-nd derivative of `t ↦ (A + t • D) ^ n` (valid for noncommuting `A, D`). -/
def pow2 (A D : 𝒜) : ℕ → ℝ → 𝒜
  | 0, _ => 0
  | n + 1, t => (2 : ℝ) • (D * pow1 A D n t) + (A + t • D) * pow2 A D n t

/-- `3`-rd derivative of `t ↦ (A + t • D) ^ n` (valid for noncommuting `A, D`). -/
def pow3 (A D : 𝒜) : ℕ → ℝ → 𝒜
  | 0, _ => 0
  | n + 1, t => (3 : ℝ) • (D * pow2 A D n t) + (A + t • D) * pow3 A D n t

@[simp] theorem pow1_zero (A D : 𝒜) (t : ℝ) : pow1 A D 0 t = 0 := rfl
@[simp] theorem pow2_zero (A D : 𝒜) (t : ℝ) : pow2 A D 0 t = 0 := rfl
@[simp] theorem pow2_one (A D : 𝒜) (t : ℝ) : pow2 A D 1 t = 0 := by simp [pow2, pow1]
@[simp] theorem pow3_zero (A D : 𝒜) (t : ℝ) : pow3 A D 0 t = 0 := rfl
@[simp] theorem pow3_one (A D : 𝒜) (t : ℝ) : pow3 A D 1 t = 0 := by simp [pow3, pow2]
@[simp] theorem pow3_two (A D : 𝒜) (t : ℝ) : pow3 A D 2 t = 0 := by simp [pow3, pow2, pow1]

theorem hasDerivAt_pow0 (A D : 𝒜) (n : ℕ) (t : ℝ) :
    HasDerivAt (pow0 A D n) (pow1 A D n t) t := by
  induction n with
  | zero =>
    have h0 : pow0 A D 0 = fun _ => (1 : 𝒜) := funext fun _ => by simp [pow0]
    rw [h0, pow1_zero]
    exact hasDerivAt_const t (1 : 𝒜)
  | succ n ih =>
    have hrew : pow0 A D (n + 1) = fun x => (A + x • D) * pow0 A D n x :=
      funext fun x => pow_succ' (A + x • D) n
    rw [hrew]
    simpa [pow1] using (hasDerivAt_affine A D t).mul ih

theorem hasDerivAt_pow1 (A D : 𝒜) (n : ℕ) (t : ℝ) :
    HasDerivAt (pow1 A D n) (pow2 A D n t) t := by
  induction n with
  | zero =>
    simpa [pow1, pow2] using hasDerivAt_const t (0 : 𝒜)
  | succ n ih =>
    have h1 : HasDerivAt (fun x => D * pow0 A D n x) (D * pow1 A D n t) t :=
      (hasDerivAt_pow0 A D n t).const_mul D
    have h2 : HasDerivAt (fun x => (A + x • D) * pow1 A D n x)
        (D * pow1 A D n t + (A + t • D) * pow2 A D n t) t :=
      (hasDerivAt_affine A D t).mul ih
    have hsum := h1.add h2
    convert hsum using 1
    simp only [pow2, two_smul]
    abel

theorem hasDerivAt_pow2 (A D : 𝒜) (n : ℕ) (t : ℝ) :
    HasDerivAt (pow2 A D n) (pow3 A D n t) t := by
  induction n with
  | zero =>
    simpa [pow2, pow3] using hasDerivAt_const t (0 : 𝒜)
  | succ n ih =>
    have h1 : HasDerivAt (fun x => (2 : ℝ) • (D * pow1 A D n x))
        ((2 : ℝ) • (D * pow2 A D n t)) t :=
      ((hasDerivAt_pow1 A D n t).const_mul D).const_smul (2 : ℝ)
    have h2 : HasDerivAt (fun x => (A + x • D) * pow2 A D n x)
        (D * pow2 A D n t + (A + t • D) * pow3 A D n t) t :=
      (hasDerivAt_affine A D t).mul ih
    have hsum := h1.add h2
    convert hsum using 1
    simp only [pow3]
    have h3 : (3 : ℝ) • (D * pow2 A D n t) =
        (2 : ℝ) • (D * pow2 A D n t) + D * pow2 A D n t := by
      have : (3 : ℝ) = (2 : ℝ) + 1 := by norm_num
      rw [this, add_smul, one_smul]
    rw [h3, add_assoc]

theorem norm_pow0_le (A D : 𝒜) (n : ℕ) (t : ℝ) :
    ‖pow0 A D n t‖ ≤ ‖A + t • D‖ ^ n := by
  induction n with
  | zero => simp [pow0]
  | succ n ih =>
    rw [pow0, pow_succ', pow_succ']
    exact le_trans (norm_mul_le _ _)
      (mul_le_mul_of_nonneg_left ih (norm_nonneg _))

theorem norm_pow1_le (A D : 𝒜) (n : ℕ) (t : ℝ) :
    ‖pow1 A D (n + 1) t‖ ≤ ((n + 1 : ℕ) : ℝ) * ‖A + t • D‖ ^ n * ‖D‖ := by
  induction n with
  | zero =>
    simp [pow1, pow0]
  | succ n ih =>
    change ‖D * pow0 A D (n + 1) t + (A + t • D) * pow1 A D (n + 1) t‖ ≤ _
    have h1 : ‖D * pow0 A D (n + 1) t‖ ≤ ‖D‖ * ‖A + t • D‖ ^ (n + 1) :=
      le_trans (norm_mul_le _ _)
        (mul_le_mul_of_nonneg_left (norm_pow0_le A D (n + 1) t) (norm_nonneg _))
    have h2 : ‖(A + t • D) * pow1 A D (n + 1) t‖ ≤
        ‖A + t • D‖ * (((n + 1 : ℕ) : ℝ) * ‖A + t • D‖ ^ n * ‖D‖) :=
      le_trans (norm_mul_le _ _) (mul_le_mul_of_nonneg_left ih (norm_nonneg _))
    have htri := norm_add_le (D * pow0 A D (n + 1) t) ((A + t • D) * pow1 A D (n + 1) t)
    push_cast at h2 ⊢
    rw [pow_succ'] at h1 ⊢
    linarith

theorem norm_pow2_le (A D : 𝒜) (n : ℕ) (t : ℝ) :
    ‖pow2 A D (n + 2) t‖ ≤
      ((n + 2 : ℕ) : ℝ) * ((n + 1 : ℕ) : ℝ) * ‖A + t • D‖ ^ n * ‖D‖ ^ 2 := by
  induction n with
  | zero =>
    have hrew : pow2 A D 2 t = (2 : ℝ) • (D * D) := by
      simp [pow2, pow1, pow0]
    rw [hrew, norm_smul, Real.norm_eq_abs, abs_of_pos (by norm_num : (0 : ℝ) < 2)]
    have hmul : ‖D * D‖ ≤ ‖D‖ * ‖D‖ := norm_mul_le D D
    push_cast
    nlinarith
  | succ n ih =>
    change ‖(2 : ℝ) • (D * pow1 A D (n + 2) t) + (A + t • D) * pow2 A D (n + 2) t‖ ≤ _
    have h1 : ‖(2 : ℝ) • (D * pow1 A D (n + 2) t)‖ ≤
        2 * (‖D‖ * (((n + 2 : ℕ) : ℝ) * ‖A + t • D‖ ^ (n + 1) * ‖D‖)) := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_pos (by norm_num : (0 : ℝ) < 2)]
      apply mul_le_mul_of_nonneg_left _ (by norm_num)
      exact le_trans (norm_mul_le _ _)
        (mul_le_mul_of_nonneg_left (norm_pow1_le A D (n + 1) t) (norm_nonneg _))
    have h2 : ‖(A + t • D) * pow2 A D (n + 2) t‖ ≤
        ‖A + t • D‖ * (((n + 2 : ℕ) : ℝ) * ((n + 1 : ℕ) : ℝ) * ‖A + t • D‖ ^ n * ‖D‖ ^ 2) :=
      le_trans (norm_mul_le _ _) (mul_le_mul_of_nonneg_left ih (norm_nonneg _))
    have htri := norm_add_le ((2 : ℝ) • (D * pow1 A D (n + 2) t))
      ((A + t • D) * pow2 A D (n + 2) t)
    push_cast at h1 h2 ⊢
    have hp : ‖A + t • D‖ ^ (n + 1) = ‖A + t • D‖ * ‖A + t • D‖ ^ n := pow_succ' _ n
    rw [hp] at h1 ⊢
    linarith

theorem norm_pow3_le (A D : 𝒜) (n : ℕ) (t : ℝ) :
    ‖pow3 A D (n + 3) t‖ ≤
      ((n + 3 : ℕ) : ℝ) * ((n + 2 : ℕ) : ℝ) * ((n + 1 : ℕ) : ℝ) *
        ‖A + t • D‖ ^ n * ‖D‖ ^ 3 := by
  induction n with
  | zero =>
    have hrew : pow3 A D 3 t = (3 : ℝ) • (D * pow2 A D 2 t) := by
      change (3 : ℝ) • (D * pow2 A D 2 t) + (A + t • D) * pow3 A D 2 t = _
      rw [pow3_two, mul_zero, add_zero]
    rw [hrew, norm_smul, Real.norm_eq_abs, abs_of_pos (by norm_num : (0 : ℝ) < 3)]
    have h2 := norm_pow2_le A D 0 t
    have hmul : ‖D * pow2 A D 2 t‖ ≤ ‖D‖ * ‖pow2 A D 2 t‖ := norm_mul_le _ _
    have h1 : ‖D‖ * ‖pow2 A D 2 t‖ ≤
        ‖D‖ * (((0 + 2 : ℕ) : ℝ) * ((0 + 1 : ℕ) : ℝ) * ‖A + t • D‖ ^ 0 * ‖D‖ ^ 2) :=
      mul_le_mul_of_nonneg_left h2 (norm_nonneg _)
    push_cast at h1 ⊢
    nlinarith
  | succ n ih =>
    change ‖(3 : ℝ) • (D * pow2 A D (n + 3) t) + (A + t • D) * pow3 A D (n + 3) t‖ ≤ _
    have h1 : ‖(3 : ℝ) • (D * pow2 A D (n + 3) t)‖ ≤
        3 * (‖D‖ * (((n + 3 : ℕ) : ℝ) * ((n + 2 : ℕ) : ℝ) * ‖A + t • D‖ ^ (n + 1) * ‖D‖ ^ 2)) := by
      rw [norm_smul, Real.norm_eq_abs, abs_of_pos (by norm_num : (0 : ℝ) < 3)]
      apply mul_le_mul_of_nonneg_left _ (by norm_num)
      exact le_trans (norm_mul_le _ _)
        (mul_le_mul_of_nonneg_left (norm_pow2_le A D (n + 1) t) (norm_nonneg _))
    have h2 : ‖(A + t • D) * pow3 A D (n + 3) t‖ ≤
        ‖A + t • D‖ * (((n + 3 : ℕ) : ℝ) * ((n + 2 : ℕ) : ℝ) * ((n + 1 : ℕ) : ℝ) *
          ‖A + t • D‖ ^ n * ‖D‖ ^ 3) :=
      le_trans (norm_mul_le _ _) (mul_le_mul_of_nonneg_left ih (norm_nonneg _))
    have htri := norm_add_le ((3 : ℝ) • (D * pow2 A D (n + 3) t))
      ((A + t • D) * pow3 A D (n + 3) t)
    push_cast at h1 h2 ⊢
    have hp : ‖A + t • D‖ ^ (n + 1) = ‖A + t • D‖ * ‖A + t • D‖ ^ n := pow_succ' _ n
    rw [hp] at h1 ⊢
    linarith

end PowerDerivatives

section Majorant

/-- Shifted exponential majorant for the `k`-th derivative series:
    `0` for `n < k`, and `M^(n - k) / (n - k)! * d^k` for `n ≥ k`. -/
noncomputable def majorant (k : ℕ) (M d : ℝ) (n : ℕ) : ℝ :=
  if n < k then 0 else M ^ (n - k) / ((n - k).factorial : ℝ) * d ^ k

theorem summable_majorant (k : ℕ) (M d : ℝ) : Summable (majorant k M d) := by
  rw [← summable_nat_add_iff k]
  have hrew : (fun n : ℕ => majorant k M d (n + k)) =
      fun n : ℕ => M ^ n / (n.factorial : ℝ) * d ^ k := by
    ext n
    simp [majorant]
  rw [hrew]
  exact (Real.summable_pow_div_factorial M).mul_right (d ^ k)

theorem real_exp_eq_tsum_pow_div_factorial (M : ℝ) :
    Real.exp M = ∑' n : ℕ, M ^ n / (n.factorial : ℝ) := by
  rw [Real.exp_eq_exp_ℝ, NormedSpace.exp_eq_tsum_div]

theorem tsum_majorant (k : ℕ) (M d : ℝ) :
    ∑' n : ℕ, majorant k M d n = Real.exp M * d ^ k := by
  have hsum := summable_majorant k M d
  rw [← hsum.sum_add_tsum_nat_add k]
  have hhead : ∑ i ∈ Finset.range k, majorant k M d i = 0 :=
    Finset.sum_eq_zero fun i hi => by
      simp [majorant, Finset.mem_range.mp hi]
  rw [hhead, zero_add]
  have hrew : (fun n : ℕ => majorant k M d (n + k)) =
      fun n : ℕ => M ^ n / (n.factorial : ℝ) * d ^ k := by
    ext n
    simp [majorant]
  rw [hrew, (Real.summable_pow_div_factorial M).tsum_mul_right,
      real_exp_eq_tsum_pow_div_factorial]

theorem majorant_mono {k : ℕ} {M₁ M₂ d : ℝ} (hM₁ : 0 ≤ M₁) (hM : M₁ ≤ M₂) (hd : 0 ≤ d)
    (n : ℕ) : majorant k M₁ d n ≤ majorant k M₂ d n := by
  unfold majorant
  split_ifs with h
  · exact le_rfl
  · apply mul_le_mul_of_nonneg_right _ (by positivity)
    apply div_le_div_of_nonneg_right (pow_le_pow_left₀ hM₁ hM _) (by positivity)

end Majorant

section ExpSeriesDerivatives

set_option linter.unusedSectionVars false

variable {𝒜 : Type*} [NormedRing 𝒜] [NormOneClass 𝒜] [NormedAlgebra ℝ 𝒜] [CompleteSpace 𝒜]

/-- `n`-th term of the `k`-th derivative series of `NormedSpace.exp (A + t • D)`. -/
noncomputable def term0 (A D : 𝒜) (n : ℕ) (t : ℝ) : 𝒜 := ((n.factorial : ℝ)⁻¹) • pow0 A D n t
noncomputable def term1 (A D : 𝒜) (n : ℕ) (t : ℝ) : 𝒜 := ((n.factorial : ℝ)⁻¹) • pow1 A D n t
noncomputable def term2 (A D : 𝒜) (n : ℕ) (t : ℝ) : 𝒜 := ((n.factorial : ℝ)⁻¹) • pow2 A D n t
noncomputable def term3 (A D : 𝒜) (n : ℕ) (t : ℝ) : 𝒜 := ((n.factorial : ℝ)⁻¹) • pow3 A D n t

omit [CompleteSpace 𝒜] in
theorem norm_term0_le (A D : 𝒜) (n : ℕ) (t : ℝ) :
    ‖term0 A D n t‖ ≤ majorant 0 ‖A + t • D‖ ‖D‖ n := by
  simp only [term0, majorant, Nat.not_lt_zero, ↓reduceIte, Nat.sub_zero, pow_zero, mul_one]
  rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity), inv_mul_eq_div]
  exact div_le_div_of_nonneg_right (norm_pow0_le A D n t) (by positivity)

omit [CompleteSpace 𝒜] in
theorem norm_term1_le (A D : 𝒜) (n : ℕ) (t : ℝ) :
    ‖term1 A D n t‖ ≤ majorant 1 ‖A + t • D‖ ‖D‖ n := by
  cases n with
  | zero => simp [term1, majorant]
  | succ m =>
    simp only [term1, majorant, show ¬(m + 1 < 1) by omega, ↓reduceIte,
      Nat.add_sub_cancel, pow_one]
    rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity)]
    have hfac : ((m + 1).factorial : ℝ) = ((m + 1 : ℕ) : ℝ) * (m.factorial : ℝ) := by
      rw [Nat.factorial_succ]; push_cast; ring
    have hm1 : ((m + 1 : ℕ) : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.succ_ne_zero m)
    have hmf : (m.factorial : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.factorial_ne_zero m)
    calc ((m + 1).factorial : ℝ)⁻¹ * ‖pow1 A D (m + 1) t‖
        ≤ ((m + 1).factorial : ℝ)⁻¹ * (((m + 1 : ℕ) : ℝ) * ‖A + t • D‖ ^ m * ‖D‖) :=
          mul_le_mul_of_nonneg_left (norm_pow1_le A D m t) (by positivity)
      _ = ‖A + t • D‖ ^ m / (m.factorial : ℝ) * ‖D‖ := by
          rw [hfac]; field_simp [hm1, hmf]

omit [CompleteSpace 𝒜] in
theorem norm_term2_le (A D : 𝒜) (n : ℕ) (t : ℝ) :
    ‖term2 A D n t‖ ≤ majorant 2 ‖A + t • D‖ ‖D‖ n := by
  rcases n with _ | _ | m
  · simp [term2, majorant]
  · simp [term2, majorant]
  · simp only [term2, majorant, show ¬(m + 2 < 2) by omega, ↓reduceIte]
    rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity)]
    have hfac : ((m + 2).factorial : ℝ) =
        ((m + 2 : ℕ) : ℝ) * ((m + 1 : ℕ) : ℝ) * (m.factorial : ℝ) := by
      rw [Nat.factorial_succ, Nat.factorial_succ]; push_cast; ring
    have hm2 : ((m + 2 : ℕ) : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
    have hm1 : ((m + 1 : ℕ) : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
    have hmf : (m.factorial : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.factorial_ne_zero m)
    calc ((m + 2).factorial : ℝ)⁻¹ * ‖pow2 A D (m + 2) t‖
        ≤ ((m + 2).factorial : ℝ)⁻¹ *
            (((m + 2 : ℕ) : ℝ) * ((m + 1 : ℕ) : ℝ) * ‖A + t • D‖ ^ m * ‖D‖ ^ 2) :=
          mul_le_mul_of_nonneg_left (norm_pow2_le A D m t) (by positivity)
      _ = ‖A + t • D‖ ^ m / (m.factorial : ℝ) * ‖D‖ ^ 2 := by
          rw [hfac]; field_simp [hm2, hm1, hmf]

omit [CompleteSpace 𝒜] in
theorem norm_term3_le (A D : 𝒜) (n : ℕ) (t : ℝ) :
    ‖term3 A D n t‖ ≤ majorant 3 ‖A + t • D‖ ‖D‖ n := by
  rcases n with _ | _ | _ | m
  · simp [term3, majorant]
  · simp [term3, majorant]
  · simp [term3, majorant]
  · simp only [term3, majorant, show ¬(m + 3 < 3) by omega, ↓reduceIte]
    rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity)]
    have hfac : ((m + 3).factorial : ℝ) =
        ((m + 3 : ℕ) : ℝ) * ((m + 2 : ℕ) : ℝ) * ((m + 1 : ℕ) : ℝ) * (m.factorial : ℝ) := by
      rw [Nat.factorial_succ, Nat.factorial_succ, Nat.factorial_succ]; push_cast; ring
    have hm3 : ((m + 3 : ℕ) : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
    have hm2 : ((m + 2 : ℕ) : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
    have hm1 : ((m + 1 : ℕ) : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
    have hmf : (m.factorial : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.factorial_ne_zero m)
    calc ((m + 3).factorial : ℝ)⁻¹ * ‖pow3 A D (m + 3) t‖
        ≤ ((m + 3).factorial : ℝ)⁻¹ *
            (((m + 3 : ℕ) : ℝ) * ((m + 2 : ℕ) : ℝ) * ((m + 1 : ℕ) : ℝ) *
              ‖A + t • D‖ ^ m * ‖D‖ ^ 3) :=
          mul_le_mul_of_nonneg_left (norm_pow3_le A D m t) (by positivity)
      _ = ‖A + t • D‖ ^ m / (m.factorial : ℝ) * ‖D‖ ^ 3 := by
          rw [hfac]; field_simp [hm3, hm2, hm1, hmf]

/-- `0`-th, `1`-st, `2`-nd, `3`-rd derivatives of `t ↦ NormedSpace.exp (A + t • D)`. -/
noncomputable def expDeriv0 (A D : 𝒜) (t : ℝ) : 𝒜 := ∑' n : ℕ, term0 A D n t
noncomputable def expDeriv1 (A D : 𝒜) (t : ℝ) : 𝒜 := ∑' n : ℕ, term1 A D n t
noncomputable def expDeriv2 (A D : 𝒜) (t : ℝ) : 𝒜 := ∑' n : ℕ, term2 A D n t
noncomputable def expDeriv3 (A D : 𝒜) (t : ℝ) : 𝒜 := ∑' n : ℕ, term3 A D n t

omit [NormOneClass 𝒜] [CompleteSpace 𝒜] in
theorem expDeriv0_eq_exp (A D : 𝒜) (t : ℝ) :
    expDeriv0 A D t = NormedSpace.exp (A + t • D) := by
  rw [NormedSpace.exp_eq_tsum ℝ]
  rfl

omit [NormOneClass 𝒜] [CompleteSpace 𝒜] in
private theorem norm_affine_le_on_Ioo (A D : 𝒜) {t y : ℝ} (hy : y ∈ Ioo (t - 1) (t + 1)) :
    ‖A + y • D‖ ≤ ‖A‖ + (|t| + 1) * ‖D‖ := by
  have hyabs : |y| ≤ |t| + 1 := by
    rw [abs_le]
    have h1 : -|t| ≤ t := neg_abs_le t
    have h2 : t ≤ |t| := le_abs_self t
    constructor <;> linarith [hy.1, hy.2]
  calc ‖A + y • D‖ ≤ ‖A‖ + ‖y • D‖ := norm_add_le _ _
    _ = ‖A‖ + |y| * ‖D‖ := by rw [norm_smul, Real.norm_eq_abs]
    _ ≤ ‖A‖ + (|t| + 1) * ‖D‖ := by
        linarith [mul_le_mul_of_nonneg_right hyabs (norm_nonneg D)]

theorem hasDerivAt_expDeriv0 (A D : 𝒜) (t : ℝ) :
    HasDerivAt (fun x : ℝ => NormedSpace.exp (A + x • D)) (expDeriv1 A D t) t := by
  have hrew : (fun x : ℝ => NormedSpace.exp (A + x • D)) = expDeriv0 A D :=
    funext fun x => (expDeriv0_eq_exp A D x).symm
  rw [hrew]
  set M : ℝ := ‖A‖ + (|t| + 1) * ‖D‖
  have htmem : t ∈ Ioo (t - 1) (t + 1) := ⟨by linarith, by linarith⟩
  refine hasDerivAt_tsum_of_isPreconnected (summable_majorant 1 M ‖D‖)
    isOpen_Ioo isPreconnected_Ioo
    (fun n y _ => (hasDerivAt_pow0 A D n y).const_smul ((n.factorial : ℝ)⁻¹))
    (fun n y hy => le_trans (norm_term1_le A D n y)
      (majorant_mono (norm_nonneg _) (norm_affine_le_on_Ioo A D hy) (norm_nonneg _) n))
    htmem
    ((summable_majorant 0 ‖A + t • D‖ ‖D‖).of_norm_bounded (norm_term0_le A D · t))
    htmem

theorem hasDerivAt_expDeriv1 (A D : 𝒜) (t : ℝ) :
    HasDerivAt (expDeriv1 A D) (expDeriv2 A D t) t := by
  set M : ℝ := ‖A‖ + (|t| + 1) * ‖D‖
  have htmem : t ∈ Ioo (t - 1) (t + 1) := ⟨by linarith, by linarith⟩
  refine hasDerivAt_tsum_of_isPreconnected (summable_majorant 2 M ‖D‖)
    isOpen_Ioo isPreconnected_Ioo
    (fun n y _ => (hasDerivAt_pow1 A D n y).const_smul ((n.factorial : ℝ)⁻¹))
    (fun n y hy => le_trans (norm_term2_le A D n y)
      (majorant_mono (norm_nonneg _) (norm_affine_le_on_Ioo A D hy) (norm_nonneg _) n))
    htmem
    ((summable_majorant 1 ‖A + t • D‖ ‖D‖).of_norm_bounded (norm_term1_le A D · t))
    htmem

theorem hasDerivAt_expDeriv2 (A D : 𝒜) (t : ℝ) :
    HasDerivAt (expDeriv2 A D) (expDeriv3 A D t) t := by
  set M : ℝ := ‖A‖ + (|t| + 1) * ‖D‖
  have htmem : t ∈ Ioo (t - 1) (t + 1) := ⟨by linarith, by linarith⟩
  refine hasDerivAt_tsum_of_isPreconnected (summable_majorant 3 M ‖D‖)
    isOpen_Ioo isPreconnected_Ioo
    (fun n y _ => (hasDerivAt_pow2 A D n y).const_smul ((n.factorial : ℝ)⁻¹))
    (fun n y hy => le_trans (norm_term3_le A D n y)
      (majorant_mono (norm_nonneg _) (norm_affine_le_on_Ioo A D hy) (norm_nonneg _) n))
    htmem
    ((summable_majorant 2 ‖A + t • D‖ ‖D‖).of_norm_bounded (norm_term2_le A D · t))
    htmem

private theorem hasSum_majorant (k : ℕ) (M d : ℝ) :
    HasSum (majorant k M d) (Real.exp M * d ^ k) := by
  rw [← tsum_majorant k M d]
  exact (summable_majorant k M d).hasSum

theorem norm_expDeriv0_le (A D : 𝒜) (t : ℝ) :
    ‖NormedSpace.exp (A + t • D)‖ ≤ Real.exp ‖A + t • D‖ := by
  rw [← expDeriv0_eq_exp]
  have h := tsum_of_norm_bounded (hasSum_majorant 0 ‖A + t • D‖ ‖D‖) (norm_term0_le A D · t)
  simpa [pow_zero, mul_one] using h

theorem norm_expDeriv1_le (A D : 𝒜) (t : ℝ) :
    ‖expDeriv1 A D t‖ ≤ Real.exp ‖A + t • D‖ * ‖D‖ := by
  have h := tsum_of_norm_bounded (hasSum_majorant 1 ‖A + t • D‖ ‖D‖) (norm_term1_le A D · t)
  simpa [pow_one] using h

theorem norm_expDeriv2_le (A D : 𝒜) (t : ℝ) :
    ‖expDeriv2 A D t‖ ≤ Real.exp ‖A + t • D‖ * ‖D‖ ^ 2 :=
  tsum_of_norm_bounded (hasSum_majorant 2 ‖A + t • D‖ ‖D‖) (norm_term2_le A D · t)

theorem norm_expDeriv3_le (A D : 𝒜) (t : ℝ) :
    ‖expDeriv3 A D t‖ ≤ Real.exp ‖A + t • D‖ * ‖D‖ ^ 3 :=
  tsum_of_norm_bounded (hasSum_majorant 3 ‖A + t • D‖ ‖D‖) (norm_term3_le A D · t)

/-- **Noncommuting Banach-Algebra Witness for `ExpBoundFactor`**:
    For ANY complete normed ring `𝒜` (e.g. `Matrix (Fin 4) (Fin 4) ℝ` with operator norm)
    and ANY noncommuting `A, D : 𝒜`, `t ↦ NormedSpace.exp (s • (A + t • D))` (`|s| = 1`)
    unconditionally satisfies `ExpBoundFactor 𝒜` whenever `‖A + t • D‖ ≤ α` on `[0, 1]`
    and `‖D‖ ≤ δ`. -/
noncomputable def noncommutingExpFactor (s : ℝ) (A D : 𝒜) (α δ : ℝ)
    (hs : |s| = 1) (hδ : 0 ≤ δ)
    (hA : ∀ t ∈ Icc (0 : ℝ) 1, ‖A + t • D‖ ≤ α)
    (hD : ‖D‖ ≤ δ) : ExpBoundFactor 𝒜 where
  f0 t := NormedSpace.exp ((s • A) + t • (s • D))
  f1 t := expDeriv1 (s • A) (s • D) t
  f2 t := expDeriv2 (s • A) (s • D) t
  f3 t := expDeriv3 (s • A) (s • D) t
  α := α
  δ := δ
  hδ := hδ
  h0 t := hasDerivAt_expDeriv0 (s • A) (s • D) t
  h1 t := hasDerivAt_expDeriv1 (s • A) (s • D) t
  h2 t := hasDerivAt_expDeriv2 (s • A) (s • D) t
  b0 t ht := by
    have hnorm : ‖(s • A) + t • (s • D)‖ ≤ α := by
      rw [smul_comm t s D, ← smul_add, norm_smul, Real.norm_eq_abs, hs, one_mul]
      exact hA t ht
    exact le_trans (norm_expDeriv0_le (s • A) (s • D) t) (Real.exp_le_exp.mpr hnorm)
  b1 t ht := by
    have hnorm : ‖(s • A) + t • (s • D)‖ ≤ α := by
      rw [smul_comm t s D, ← smul_add, norm_smul, Real.norm_eq_abs, hs, one_mul]
      exact hA t ht
    have hD' : ‖s • D‖ ≤ δ := by
      rw [norm_smul, Real.norm_eq_abs, hs, one_mul]; exact hD
    exact le_trans (norm_expDeriv1_le (s • A) (s • D) t)
      (mul_le_mul (Real.exp_le_exp.mpr hnorm) hD' (norm_nonneg _) (Real.exp_nonneg _))
  b2 t ht := by
    have hnorm : ‖(s • A) + t • (s • D)‖ ≤ α := by
      rw [smul_comm t s D, ← smul_add, norm_smul, Real.norm_eq_abs, hs, one_mul]
      exact hA t ht
    have hD' : ‖s • D‖ ≤ δ := by
      rw [norm_smul, Real.norm_eq_abs, hs, one_mul]; exact hD
    exact le_trans (norm_expDeriv2_le (s • A) (s • D) t)
      (mul_le_mul (Real.exp_le_exp.mpr hnorm)
        (pow_le_pow_left₀ (norm_nonneg _) hD' 2) (by positivity) (Real.exp_nonneg _))
  b3 t ht := by
    have hnorm : ‖(s • A) + t • (s • D)‖ ≤ α := by
      rw [smul_comm t s D, ← smul_add, norm_smul, Real.norm_eq_abs, hs, one_mul]
      exact hA t ht
    have hD' : ‖s • D‖ ≤ δ := by
      rw [norm_smul, Real.norm_eq_abs, hs, one_mul]; exact hD
    exact le_trans (norm_expDeriv3_le (s • A) (s • D) t)
      (mul_le_mul (Real.exp_le_exp.mpr hnorm)
        (pow_le_pow_left₀ (norm_nonneg _) hD' 3) (by positivity) (Real.exp_nonneg _))

/-- **End-to-End Noncommuting 4-Factor Matrix-Exponential Plaquette Bound**:
    For ANY 4 noncommuting link pairs `(A a, D a)` in ANY complete normed ring `𝒜`
    and signs `s a ∈ {-1, 1}`, the actual exponential plaquette
    `P(t) = exp(s₀(A₀ + t D₀)) * exp(s₁(A₁ + t D₁)) * exp(s₂(A₂ + t D₂)) * exp(s₃(A₃ + t D₃))`
    and its odd curvature `C(t) = (1/2) • (P(t) - Pinv(t))` unconditionally satisfy
    `‖C'''(t)‖ ≤ exp(α₀ + α₁ + α₂ + α₃) * (δ₀ + δ₁ + δ₂ + δ₃)³` on `t ∈ [0, 1]`. -/
theorem noncommuting_exp_plaquette_third_deriv_bound
    (s : Fin 4 → ℝ) (A D : Fin 4 → 𝒜) (α δ : Fin 4 → ℝ)
    (hs : ∀ a, |s a| = 1) (hδ : ∀ a, 0 ≤ δ a)
    (hA : ∀ a, ∀ t ∈ Icc (0 : ℝ) 1, ‖A a + t • D a‖ ≤ α a)
    (hD : ∀ a, ‖D a‖ ≤ δ a)
    {t : ℝ} (ht : t ∈ Icc (0 : ℝ) 1) :
    let E : Fin 4 → ExpBoundFactor 𝒜 := fun a =>
      noncommutingExpFactor (s a) (A a) (D a) (α a) (δ a) (hs a) (hδ a) (hA a) (hD a)
    let Einv : Fin 4 → ExpBoundFactor 𝒜 := fun a =>
      noncommutingExpFactor (-(s a)) (A a) (D a) (α a) (δ a)
        (by rw [abs_neg]; exact hs a) (hδ a) (hA a) (hD a)
    let P := mulExpFactor (mulExpFactor (E 0) (E 1)) (mulExpFactor (E 2) (E 3))
    let Pinv := mulExpFactor (mulExpFactor (Einv 3) (Einv 2)) (mulExpFactor (Einv 1) (Einv 0))
    ‖((1 / 2 : ℝ) • (P.f3 t - Pinv.f3 t))‖ ≤
      Real.exp (α 0 + α 1 + α 2 + α 3) * (δ 0 + δ 1 + δ 2 + δ 3) ^ 3 := by
  intro E Einv P Pinv
  have hα : P.α = Pinv.α := by simp [P, Pinv, mulExpFactor, E, Einv, noncommutingExpFactor]; ring
  have hδeq : P.δ = Pinv.δ := by simp [P, Pinv, mulExpFactor, E, Einv, noncommutingExpFactor]; ring
  have h := odd_plaquette_third_deriv_norm_le P Pinv hα hδeq ht
  simpa [P, mulExpFactor, E, noncommutingExpFactor, add_assoc] using h

end ExpSeriesDerivatives

end D0.GRClosure.ProbeLawNoncommutingExp
