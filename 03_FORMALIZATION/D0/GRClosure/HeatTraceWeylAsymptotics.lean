import D0.Bridge.Assumptions.HeatTraceWeyl
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.SpecialFunctions.Pow.Continuity
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Topology.Algebra.Order.LiminfLimsup
import Mathlib.Tactic

/-!
# Finite Fourier sums and a test for the order of limits

Research draft, Track 18. The fourth power and multiplicity 16 enter by
definition. For a fixed cutoff, the limit as time grows detects the
constant term. In the other direction the scaled trace goes to zero.
A small-time Weyl law needs control as the cutoff grows.
-/
namespace D0.GRClosure

open Real Filter Topology
open scoped BigOperators

/-- 1D torus heat trace truncated at Fourier mode `K`:
    `Z_{1D}(K, t) = 1 + 2 ∑_{k=1}^K exp(-4π² k² t)`. -/
noncomputable def heat1D (K : ℕ) (t : ℝ) : ℝ :=
  1 + 2 * ∑ k ∈ Finset.Icc 1 K, Real.exp (-(4 * Real.pi ^ 2 * (k : ℝ) ^ 2) * t)

/-- 4D torus heat trace obtained by exact product factorization `Z_{4D} = (Z_{1D})⁴`. -/
noncomputable def heat4D (K : ℕ) (t : ℝ) : ℝ :=
  (heat1D K t) ^ 4

/-- 16-state CAR/Dirac fiber heat trace `Z_{CAR} = 16 · Z_{4D}`. -/
noncomputable def heatCAR (K : ℕ) (t : ℝ) : ℝ :=
  16 * heat4D K t

/-- Remove zero frequency in each coordinate, including modes with some zero coordinates. -/
noncomputable def heatCARNoZero (K : ℕ) (t : ℝ) : ℝ :=
  16 * (2 * ∑ k ∈ Finset.Icc 1 K, Real.exp (-(4 * Real.pi ^ 2 * (k : ℝ) ^ 2) * t)) ^ 4

/-- Exact 4D torus heat-trace factorization identity. -/
theorem heat4D_eq_pow_four (K : ℕ) (t : ℝ) :
    heat4D K t = (heat1D K t) ^ 4 := rfl

/-- Exact 16-state CAR/Dirac multiplicity identity. -/
theorem heatCAR_eq_sixteen_mul (K : ℕ) (t : ℝ) :
    heatCAR K t = 16 * (heat1D K t) ^ 4 := rfl

/-- Nonnegativity of the nonzero-mode sum in `heat1D`. -/
lemma heat1D_nonzero_nonneg (K : ℕ) (t : ℝ) :
    0 ≤ ∑ k ∈ Finset.Icc 1 K, Real.exp (-(4 * Real.pi ^ 2 * (k : ℝ) ^ 2) * t) :=
  Finset.sum_nonneg (fun _ _ => le_of_lt (Real.exp_pos _))

/-- Zero-mode floor in 1D: `1 ≤ heat1D K t`. -/
theorem heat1D_ge_one (K : ℕ) (t : ℝ) : 1 ≤ heat1D K t := by
  unfold heat1D
  have h := heat1D_nonzero_nonneg K t
  linarith

/-- Strict positivity in 1D: `0 < heat1D K t`. -/
theorem heat1D_pos (K : ℕ) (t : ℝ) : 0 < heat1D K t :=
  lt_of_lt_of_le zero_lt_one (heat1D_ge_one K t)

/-- Exact 16-state zero-mode floor: `16 ≤ heatCAR K t`. -/
theorem heatCAR_ge_sixteen (K : ℕ) (t : ℝ) : 16 ≤ heatCAR K t := by
  unfold heatCAR heat4D
  have h1 : (1 : ℝ) ≤ (heat1D K t) ^ 4 := one_le_pow₀ (heat1D_ge_one K t)
  linarith

/-- Strict positivity of the 16-state CAR heat trace. -/
theorem heatCAR_pos (K : ℕ) (t : ℝ) : 0 < heatCAR K t :=
  lt_of_lt_of_le (by norm_num) (heatCAR_ge_sixteen K t)

/-- Strict monotonicity of the 1D heat trace for `K ≥ 1`: `t₁ < t₂ → heat1D K t₂ < heat1D K t₁`. -/
theorem heat1D_strictAnti {K : ℕ} (hK : 1 ≤ K) {t₁ t₂ : ℝ} (ht : t₁ < t₂) :
    heat1D K t₂ < heat1D K t₁ := by
  unfold heat1D
  have hsum :
      ∑ k ∈ Finset.Icc 1 K, Real.exp (-(4 * Real.pi ^ 2 * (k : ℝ) ^ 2) * t₂) <
      ∑ k ∈ Finset.Icc 1 K, Real.exp (-(4 * Real.pi ^ 2 * (k : ℝ) ^ 2) * t₁) := by
    apply Finset.sum_lt_sum_of_nonempty
    · exact ⟨1, Finset.mem_Icc.mpr ⟨le_rfl, hK⟩⟩
    · intro k hk
      have hk1 : (1 : ℝ) ≤ (k : ℝ) := by exact_mod_cast (Finset.mem_Icc.mp hk).1
      have hcoeff : 0 < 4 * Real.pi ^ 2 * (k : ℝ) ^ 2 := by positivity
      apply Real.exp_lt_exp.mpr
      nlinarith
  linarith

/-- Strict monotonicity of the 16-state 4D CAR heat trace for `K ≥ 1`. -/
theorem heatCAR_strictAnti {K : ℕ} (hK : 1 ≤ K) {t₁ t₂ : ℝ} (ht : t₁ < t₂) :
    heatCAR K t₂ < heatCAR K t₁ := by
  unfold heatCAR heat4D
  have h1d : heat1D K t₂ < heat1D K t₁ := heat1D_strictAnti hK ht
  have hpow : (heat1D K t₂) ^ 4 < (heat1D K t₁) ^ 4 :=
    pow_lt_pow_left₀ h1d (le_of_lt (heat1D_pos K t₂)) (by norm_num)
  linarith

/-- Helper: each nonzero Fourier mode `exp(-4π² k² t) → 0` as `t → ∞` for `k ≥ 1`. -/
private lemma heat_mode_tendsto_zero {k : ℕ} (hk : 1 ≤ k) :
    Tendsto (fun t : ℝ => Real.exp (-(4 * Real.pi ^ 2 * (k : ℝ) ^ 2) * t)) atTop (nhds 0) := by
  have hk1 : (1 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
  have hcoeff : 0 < 4 * Real.pi ^ 2 * (k : ℝ) ^ 2 := by positivity
  have hlin : Tendsto (fun t : ℝ => -(4 * Real.pi ^ 2 * (k : ℝ) ^ 2) * t) atTop atBot := by
    have hcomp : Tendsto (fun t : ℝ => -(4 * Real.pi ^ 2 * (k : ℝ) ^ 2 * t)) atTop atBot :=
      Filter.tendsto_neg_atTop_atBot.comp (tendsto_id.const_mul_atTop hcoeff)
    convert hcomp using 1
    ext t
    ring
  exact Real.tendsto_exp_atBot.comp hlin

/-- The nonzero-mode sum vanishes as `t → ∞`. -/
theorem heat1D_nonzero_tendsto_zero (K : ℕ) :
    Tendsto (fun t : ℝ => ∑ k ∈ Finset.Icc 1 K, Real.exp (-(4 * Real.pi ^ 2 * (k : ℝ) ^ 2) * t))
      atTop (nhds 0) := by
  have h := tendsto_finsetSum (Finset.Icc 1 K)
    (fun k hk => heat_mode_tendsto_zero (Finset.mem_Icc.mp hk).1)
  simpa using h

/-- Large-time 1D limit: `heat1D K t → 1` as `t → ∞`. -/
theorem heat1D_tendsto_one (K : ℕ) :
    Tendsto (heat1D K) atTop (nhds 1) := by
  unfold heat1D
  have h := (heat1D_nonzero_tendsto_zero K).const_mul 2
  have h2 := h.const_add 1
  simpa using h2

/-- Exact 16-state CAR/Dirac zero-mode persistence: `heatCAR K t → 16` as `t → ∞`. -/
theorem heatCAR_tendsto_sixteen (K : ℕ) :
    Tendsto (heatCAR K) atTop (nhds 16) := by
  unfold heatCAR heat4D
  have hpow : Tendsto (fun t : ℝ => (heat1D K t) ^ 4) atTop (nhds (1 ^ 4)) :=
    (heat1D_tendsto_one K).pow 4
  have h16 := hpow.const_mul 16
  simpa using h16

/-- Omitting zero in every factor leaves a product that decays to zero. -/
theorem heatCARNoZero_tendsto_zero (K : ℕ) :
    Tendsto (heatCARNoZero K) atTop (nhds 0) := by
  unfold heatCARNoZero
  have h1 := (heat1D_nonzero_tendsto_zero K).const_mul 2
  have h2 := (h1.pow 4).const_mul 16
  simpa using h2

/-- Equality of the two specified powers determines the exponent for positive `t ≠ 1`. -/
theorem weyl_dimension_unique_four {t : ℝ} (ht : 0 < t) (hne : t ≠ 1) (D : ℕ) :
    t ^ (-(D : ℝ) / 2) = t ^ (-2 : ℝ) ↔ D = 4 := by
  constructor
  · intro h
    have hlog := congr_arg Real.log h
    rw [Real.log_rpow ht, Real.log_rpow ht] at hlog
    have hlog_ne : Real.log t ≠ 0 := Real.log_ne_zero_of_pos_of_ne_one ht hne
    have hexp : -(D : ℝ) / 2 = -2 := mul_right_cancel₀ hlog_ne hlog
    have hDreal : (D : ℝ) = 4 := by linarith
    exact_mod_cast hDreal
  · intro hD
    subst hD
    norm_num

/-- Explicit Fourier-tail term domination for modes `k ≥ K + 1` at `t > 0`. -/
theorem heat1D_tail_term_le {K k : ℕ} (hk : K + 1 ≤ k) {t : ℝ} (ht : 0 < t) :
    Real.exp (-(4 * Real.pi ^ 2 * (k : ℝ) ^ 2) * t) ≤
      Real.exp (-(4 * Real.pi ^ 2 * ((K + 1 : ℕ) : ℝ) ^ 2) * t) := by
  apply Real.exp_le_exp.mpr
  have hk' : ((K + 1 : ℕ) : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
  have hsq : ((K + 1 : ℕ) : ℝ) ^ 2 ≤ (k : ℝ) ^ 2 :=
    pow_le_pow_left₀ (by positivity) hk' 2
  have hmul : 4 * Real.pi ^ 2 * ((K + 1 : ℕ) : ℝ) ^ 2 ≤ 4 * Real.pi ^ 2 * (k : ℝ) ^ 2 :=
    mul_le_mul_of_nonneg_left hsq (by positivity)
  nlinarith

/-- Explicit finite truncation tail bound between cutoffs `K` and `M`:
    `heat1D M t - heat1D K t ≤ 2 * (M - K) * exp(-4π² (K + 1)² t)`. -/
theorem heat1D_tail_sum_le {K M : ℕ} (hKM : K ≤ M) {t : ℝ} (ht : 0 < t) :
    heat1D M t - heat1D K t ≤
      2 * ((M - K : ℕ) : ℝ) * Real.exp (-(4 * Real.pi ^ 2 * ((K + 1 : ℕ) : ℝ) ^ 2) * t) := by
  unfold heat1D
  have hsplit : Finset.Icc 1 M = Finset.Icc 1 K ∪ Finset.Icc (K + 1) M := by
    ext k
    simp only [Finset.mem_Icc, Finset.mem_union]
    omega
  have hdisj : Disjoint (Finset.Icc 1 K) (Finset.Icc (K + 1) M) := by
    rw [Finset.disjoint_left]
    intro k hk1 hk2
    simp only [Finset.mem_Icc] at hk1 hk2
    omega
  rw [hsplit, Finset.sum_union hdisj]
  have hdiff :
      1 + 2 * (∑ k ∈ Finset.Icc 1 K, Real.exp (-(4 * Real.pi ^ 2 * (k : ℝ) ^ 2) * t) +
               ∑ k ∈ Finset.Icc (K + 1) M, Real.exp (-(4 * Real.pi ^ 2 * (k : ℝ) ^ 2) * t)) -
      (1 + 2 * ∑ k ∈ Finset.Icc 1 K, Real.exp (-(4 * Real.pi ^ 2 * (k : ℝ) ^ 2) * t)) =
      2 * ∑ k ∈ Finset.Icc (K + 1) M, Real.exp (-(4 * Real.pi ^ 2 * (k : ℝ) ^ 2) * t) := by
    ring
  rw [hdiff]
  have hsum_le :
      ∑ k ∈ Finset.Icc (K + 1) M, Real.exp (-(4 * Real.pi ^ 2 * (k : ℝ) ^ 2) * t) ≤
      ∑ _k ∈ Finset.Icc (K + 1) M,
        Real.exp (-(4 * Real.pi ^ 2 * ((K + 1 : ℕ) : ℝ) ^ 2) * t) :=
    Finset.sum_le_sum (fun k hk => heat1D_tail_term_le (Finset.mem_Icc.mp hk).1 ht)
  rw [Finset.sum_const, Nat.card_Icc, nsmul_eq_mul] at hsum_le
  have hcard : M + 1 - (K + 1) = M - K := by omega
  rw [hcard] at hsum_le
  linarith

/-- Removing only the all-zero vector subtracts exactly the multiplicity. -/
theorem heatCAR_sub_sixteen_tendsto_zero (K : ℕ) :
    Tendsto (fun t => heatCAR K t - 16) atTop (nhds 0) := by
  simpa using (heatCAR_tendsto_sixteen K).sub_const 16

/-- At any fixed finite cutoff the scaled trace goes to zero at small time. -/
theorem heatCAR_fixed_cutoff_small_time (K : ℕ) :
    Tendsto (fun t : ℝ => (4 * Real.pi * t) ^ 2 * heatCAR K t) (nhds 0) (nhds 0) := by
  have hc : Continuous (fun t : ℝ => (4 * Real.pi * t) ^ 2 * heatCAR K t) := by
    unfold heatCAR heat4D heat1D
    fun_prop
  simpa using hc.tendsto 0

/-- Example for three user-selected propositions. The first is a large-time
limit, the second compares powers and the third is arithmetic. Applying the
bridge to a physical spectrum or a Lorentzian metric requires those proofs. -/
def heatTraceWeyl_witness : D0.Bridge.HeatTraceWeylAssumptions where
  heatTraceConverges := ∀ K : ℕ, Tendsto (heatCAR K) atTop (nhds 16)
  fourDimensionalWeyl := ∀ (t : ℝ), 0 < t → t ≠ 1 → ∀ D : ℕ,
    t ^ (-(D : ℝ) / 2) = t ^ (-2 : ℝ) ↔ D = 4
  lorentzSignature := (3 : ℕ) + 1 = 4
  convergenceProof := heatCAR_tendsto_sixteen
  weylProof := fun _ ht hne D => weyl_dimension_unique_four ht hne D
  signatureProof := rfl

end D0.GRClosure
