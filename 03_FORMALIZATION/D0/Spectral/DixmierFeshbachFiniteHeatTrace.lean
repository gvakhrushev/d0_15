import Mathlib.Tactic
import Mathlib.Analysis.SpecialFunctions.ExpDeriv

/-! Finite heat trace and the infinite geometric comparison in Book 02.
The infinite tower here is illustrative. It supplies no D0 residue or normalization. -/

namespace D0.Spectral

open Filter Topology

abbrev FiniteSpectrum := List ℚ

variable {n : ℕ}

noncomputable def finiteHeatTrace (a : Fin n → ℂ) (s : ℂ) :=
  ∑ j, Complex.exp (-s * a j)

theorem finiteHeatTrace_entire (a : Fin n → ℂ) (z : ℂ) :
    AnalyticAt ℂ (finiteHeatTrace a) z := by
  unfold finiteHeatTrace
  fun_prop

theorem finiteHeatTrace_zero (a : Fin n → ℂ) :
    finiteHeatTrace a 0 = (n : ℂ) := by simp [finiteHeatTrace]

theorem finiteHeatTrace_no_pole (a : Fin n → ℂ) :
    Tendsto (fun s => s * finiteHeatTrace a s) (𝓝 0) (𝓝 0) := by
  simpa using (continuousAt_id (x := (0 : ℂ))).mul (finiteHeatTrace_entire a 0).continuousAt |>.tendsto

theorem geometric_heat_sum (s : ℝ) (hs : 0 < s) :
    HasSum (fun k : ℕ => Real.exp (-s * (k + 1))) ((Real.exp s - 1)⁻¹) := by
  have h := (hasSum_geometric_of_lt_one (Real.exp_pos (-s)).le
    (Real.exp_lt_one_iff.mpr (neg_lt_zero.mpr hs))).mul_left (Real.exp (-s))
  convert h using 1
  · ext k
    rw [mul_add, mul_one, add_comm, Real.exp_add, mul_comm (-s) (k : ℝ), Real.exp_nat_mul]
  · rw [Real.exp_neg, ← mul_inv, mul_sub, mul_one, mul_inv_cancel₀ (Real.exp_pos s).ne']

def infiniteTowerResidue : ℚ := 1

theorem geometric_heat_residue :
    Tendsto (fun s : ℝ => s * (Real.exp s - 1)⁻¹) (𝓝[>] 0) (𝓝 (infiniteTowerResidue : ℝ)) := by
  have h := (Real.hasDerivAt_exp 0).tendsto_slope_zero_right
  simpa [infiniteTowerResidue, smul_eq_mul, mul_comm] using h.inv₀ (Real.exp_pos 0).ne'

/-- Formal rational coefficients and a 30-level example. -/
def sampleSpectrum : FiniteSpectrum :=
  List.replicate 8 (1 : ℚ) ++ List.replicate 10 (2 : ℚ) ++ List.replicate 12 (3 : ℚ)

def heatTraceCoeff (spectrum : FiniteSpectrum) (k : ℕ) : ℚ :=
  (spectrum.map (fun l => (-l) ^ k)).sum / (Nat.factorial k : ℚ)

/-- This zero extension is a convention. The analytic result is finiteHeatTrace_no_pole. -/
def principalCoeff (spectrum : FiniteSpectrum) (j : ℤ) : ℚ :=
  if 0 ≤ j then heatTraceCoeff spectrum j.toNat else 0

def heatTraceAtZero (spectrum : FiniteSpectrum) : ℚ := heatTraceCoeff spectrum 0

theorem sampleSpectrum_card : sampleSpectrum.length = 30 := by
  decide

theorem heatTraceCoeff_zero_eq_card (spectrum : FiniteSpectrum) :
    heatTraceCoeff spectrum 0 = (spectrum.length : ℚ) := by
  unfold heatTraceCoeff
  rw [Nat.factorial_zero, Nat.cast_one, div_one]
  induction spectrum with
  | nil => simp
  | cons a as ih =>
      rw [List.map_cons, List.sum_cons, ih, pow_zero, List.length_cons]
      push_cast
      ring

theorem archive_heat_trace_const_eq_dim : heatTraceAtZero sampleSpectrum = 30 := by
  unfold heatTraceAtZero
  rw [heatTraceCoeff_zero_eq_card, sampleSpectrum_card]
  norm_num

theorem finite_trace_principal_coeff_zero : principalCoeff sampleSpectrum (-1) = 0 := by
  unfold principalCoeff
  rw [if_neg (by omega)]

theorem finite_trace_no_principal_part :
    ∀ j : ℤ, j < 0 → principalCoeff sampleSpectrum j = 0 := by
  intro j hj
  unfold principalCoeff
  rw [if_neg (by omega)]

def geomPartial (N : ℕ) (x : ℚ) : ℚ := (Finset.range N).sum (fun k => x ^ k)

theorem geom_partial_sum_at_one_eq_card (N : ℕ) : geomPartial N 1 = (N : ℚ) := by
  unfold geomPartial
  simp

theorem geom_partial_telescope_30 (x : ℚ) :
    (1 - x) * geomPartial 30 x = 1 - x ^ 30 := by
  unfold geomPartial
  exact mul_neg_geom_sum x 30

theorem finite_trace_residue_ne_infinite :
    principalCoeff sampleSpectrum (-1) ≠ infiniteTowerResidue := by
  rw [finite_trace_principal_coeff_zero]
  unfold infiniteTowerResidue
  norm_num

theorem heat_trace_at_zero_ne_mu2 : heatTraceAtZero sampleSpectrum ≠ 12288 / 5 := by
  rw [archive_heat_trace_const_eq_dim]
  norm_num

theorem dixmier_feshbach_finite_heattrace_no_pole :
    principalCoeff sampleSpectrum (-1) = 0
      ∧ heatTraceAtZero sampleSpectrum = 30
      ∧ heatTraceAtZero sampleSpectrum ≠ 12288 / 5
      ∧ geomPartial 30 1 = 30
      ∧ principalCoeff sampleSpectrum (-1) ≠ infiniteTowerResidue :=
  ⟨finite_trace_principal_coeff_zero, archive_heat_trace_const_eq_dim,
    heat_trace_at_zero_ne_mu2, geom_partial_sum_at_one_eq_card 30,
    finite_trace_residue_ne_infinite⟩

end D0.Spectral
