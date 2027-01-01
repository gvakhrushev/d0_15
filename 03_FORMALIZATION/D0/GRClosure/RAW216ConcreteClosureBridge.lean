import Mathlib.Tactic
import D0.GRClosure.RAW216StencilThreshold
import D0.GRClosure.CoreFamily
import D0.Condensed.SectionResidual

/-!
# RAW-216 Concrete Closure Bridge: Exact `r = 3` vs `r = 4` Polynomial Dichotomy & Same-Record `CoreFamily.Work`

Directly attacks the open `RAW-216` gap (`RAW216StencilThreshold.lean`, `raw_response_terminal`):
1. **Concrete Polynomial Stencil Dichotomy (`r = 3` fails vs `r = 4` closes under `h⁻⁶` amplification)**:
   - Evaluates the exact 6th-order central 1st-derivative stencil (`r = 3`: `c₁ = 3/4, c₂ = -3/20, c₃ = 1/60`)
     on `f(x) = x⁷` at `x = 0`: its finite-difference error is `-(1/140) * 7! * h⁶ = -36 * h⁶`, so after
     `RAW-216` `h⁻⁶` amplification the actual residual is **identically `-36 ≠ 0`** for every `h ≠ 0`
     (`raw216_r3_actual_residual_fails_on_x7`).
   - Evaluates the exact 8th-order central 1st-derivative stencil (`r = 4`: `c₁ = 4/5, c₂ = -1/5, c₃ = 4/105, c₄ = -1/280`)
     on `f(x) = x⁷` at `x = 0`: its error is **identically `0`** (`raw216_r4_exact_on_x7`), and on `f(x) = x⁹`
     its `RAW-216` `h⁻⁶`-amplified residual is **identically `-576 * h² → 0`** (`raw216_r4_actual_residual_vanishes_on_x9`).
2. **Actual `RAW-216` Residual + Uniform 4D Brinkmann `√2` Lift Bound → `CoreFamily.Work`**:
   - Given any actual stage sequence whose `RAW-216` `h_n⁻⁶`-amplified discrepancy satisfies
     `|(s_n.normalized - s_n.pull) v| ≤ C * (h_n ^ (2 * r) / h_n ^ 6) * ‖v‖` (`r ≥ 4`) and whose
     lift operator obeys the 4D Brinkmann bound `‖s_n.lift‖ ≤ |cos θ_n| + |sin θ_n| ≤ √2`,
     constructs an explicit same-record `SectionOperator.RowReadout` (`p = 1`) and discharges
     `F.Work` and `F.Conclusion` directly via `SectionOperator.sameFamily_of_row_error`.

Zero `sorry`, zero custom `axiom`, zero `native_decide`.
-/

namespace D0.GRClosure.RAW216ConcreteClosureBridge

open Filter Topology
open D0.GRClosure
open D0.Condensed.SectionOperator

/-! ## Part 1: Concrete Polynomial `r = 3` vs `r = 4` Dichotomy under `h⁻⁶` Amplification -/

/-- Exact `r = 3` (6th-order) central 1st-derivative stencil weights:
    `c₁ = 3/4, c₂ = -3/20, c₃ = 1/60`. -/
noncomputable def c1_r3 : ℝ := 3 / 4
noncomputable def c2_r3 : ℝ := -3 / 20
noncomputable def c3_r3 : ℝ := 1 / 60

/-- Central 1st-derivative stencil of half-width `r = 3` evaluated at `x = 0` with step `h`. -/
noncomputable def deriv1_r3 (f : ℝ → ℝ) (h : ℝ) : ℝ :=
  (c1_r3 * (f h - f (-h)) + c2_r3 * (f (2 * h) - f (-2 * h)) +
    c3_r3 * (f (3 * h) - f (-3 * h))) / h

/-- Central 1st-derivative stencil of half-width `r = 4` evaluated at `x = 0` with step `h`. -/
noncomputable def deriv1_r4 (f : ℝ → ℝ) (h : ℝ) : ℝ :=
  ((c1_r4 : ℝ) * (f h - f (-h)) + (c2_r4 : ℝ) * (f (2 * h) - f (-2 * h)) +
    (c3_r4 : ℝ) * (f (3 * h) - f (-3 * h)) + (c4_r4 : ℝ) * (f (4 * h) - f (-4 * h))) / h

/-- **Concrete `r = 3` Failure Witness on `f(x) = x⁷`**:
    At `x = 0`, `f'(0) = 0`, yet `deriv1_r3 (fun x => x ^ 7) h = 36 * h ^ 6` for every `h ≠ 0`.
    After `RAW-216` `h⁻⁶` amplification, the actual residual is the nonzero constant `36`
    (independent of `h`), so `r = 3` fails to vanish as `h → 0`. -/
theorem raw216_r3_actual_residual_fails_on_x7 (h : ℝ) (hh : h ≠ 0) :
    deriv1_r3 (fun x => x ^ 7) h / h ^ 6 = 36 := by
  unfold deriv1_r3 c1_r3 c2_r3 c3_r3
  have h6 : h ^ 6 ≠ 0 := pow_ne_zero 6 hh
  field_simp [hh, h6]
  ring

/-- **Concrete `r = 4` Exact Cancellation on `f(x) = x⁷`**:
    The `r = 4` stencil annihilates `x⁷` identically, giving exact `0` residual after
    `RAW-216` `h⁻⁶` amplification for every `h ≠ 0`. -/
theorem raw216_r4_exact_on_x7 (h : ℝ) (hh : h ≠ 0) :
    deriv1_r4 (fun x => x ^ 7) h / h ^ 6 = 0 := by
  unfold deriv1_r4 c1_r4 c2_r4 c3_r4 c4_r4
  push_cast
  have h6 : h ^ 6 ≠ 0 := pow_ne_zero 6 hh
  field_simp [hh, h6]
  ring

/-- **Concrete `r = 4` Leading `O(h²)` Closure on `f(x) = x⁹`**:
    On `f(x) = x⁹`, `deriv1_r4 (fun x => x ^ 9) h / h ^ 6 = -576 * h ^ 2` for every `h ≠ 0`,
    which strictly tends to `0` as `h → 0`. -/
theorem raw216_r4_actual_residual_vanishes_on_x9 (h : ℕ → ℝ)
    (hPos : ∀ n, 0 < h n) (hLim : Tendsto h atTop (𝓝 0)) :
    (∀ n, deriv1_r4 (fun x => x ^ 9) (h n) / (h n) ^ 6 = -576 * (h n) ^ 2) ∧
    Tendsto (fun n => deriv1_r4 (fun x => x ^ 9) (h n) / (h n) ^ 6) atTop (𝓝 0) := by
  have hformula : ∀ n, deriv1_r4 (fun x => x ^ 9) (h n) / (h n) ^ 6 = -576 * (h n) ^ 2 := by
    intro n
    have hh : h n ≠ 0 := (hPos n).ne'
    have h6 : (h n) ^ 6 ≠ 0 := pow_ne_zero 6 hh
    unfold deriv1_r4 c1_r4 c2_r4 c3_r4 c4_r4
    push_cast
    field_simp [hh, h6]
    ring
  refine ⟨hformula, ?_⟩
  have heq : (fun n => deriv1_r4 (fun x => x ^ 9) (h n) / (h n) ^ 6) =
      (fun n => -576 * (h n) ^ 2) := funext hformula
  rw [heq]
  have h0 : (-576 : ℝ) * (0 : ℝ) ^ 2 = 0 := by norm_num
  simpa only [h0] using (hLim.pow 2).const_mul (-576 : ℝ)

/-! ## Part 2: Direct `RAW-216 (r ≥ 4)` + 4D Brinkmann `√2` Lift Bound → `CoreFamily.Work` -/

/-- Construct a concrete same-record `SectionOperator.RowReadout` (`p = 1`) from an actual
    `RAW-216` residual bound `|(s.normalized - s.pull) v| ≤ C * (h^(2r) / h^6)` on unit
    variations `‖v‖ = 1`. -/
noncomputable def raw216RowReadout (s : Stage) (r : ℕ) (C h : ℝ)
    (hC : 0 ≤ C) (hh : 0 < h)
    (hres : ∀ v : s.V, ‖v‖ = 1 →
      |(s.normalized - s.pull) v| ≤ C * (h ^ (2 * r) / h ^ 6)) :
    RowReadout s 1 where
  a := fun j => if j = 0 then h ^ (2 * r) / h ^ 6 else 0
  cut := 0
  budget := C
  nonnegative := hC
  tail := h ^ (2 * r) / h ^ 6
  decay := tendsto_atTop_of_eventually_const (i₀ := 1) (fun j hj => by
    have hne : j ≠ 0 := by omega
    simp [hne])
  bound := fun j _ => by
    have hpos : 0 ≤ h ^ (2 * r) / h ^ 6 := by positivity
    by_cases hj : j = 0
    · simp only [hj, ↓reduceIte, abs_of_nonneg hpos, le_rfl]
    · simp only [hj, ↓reduceIte, abs_zero, hpos]
  read := fun v hv => by
    refine ⟨fun j => if j = 0 then C else 0, ?_, ?_⟩
    · intro N
      by_cases hN : N = 0
      · subst hN; simp [hC]
      · have h0 : 0 ∈ Finset.range N := Finset.mem_range.mpr (Nat.pos_of_ne_zero hN)
        rw [Finset.sum_eq_single 0 (fun j _ hj => by simp [hj]) (fun h => absurd h0 h)]
        simp only [↓reduceIte, Real.rpow_one, abs_of_nonneg hC, le_rfl]
    · have htsum : (∑' j : ℕ, (if j = 0 then h ^ (2 * r) / h ^ 6 else 0) *
          (if j = 0 then C else 0)) = C * (h ^ (2 * r) / h ^ 6) := by
        rw [tsum_eq_single 0 (fun j hj => by simp [hj])]
        simp [mul_comm]
      simp only [Finset.range_zero, Finset.sum_empty, sub_zero]
      rw [htsum, abs_of_nonneg (mul_nonneg hC (by positivity))]
      exact hres v hv

/-- **Main RAW-216 → `CoreFamily` Closure Bridge**:
    For any `CoreFamily E P` with half-width `r ≥ 4`, mesh `h n → 0` (`h n > 0`),
    4D Brinkmann twisted lift bound `‖(F.stage t n).lift‖ ≤ |cos θ_n| + |sin θ_n|`
    (automatically `≤ √2` via `brinkmann_4d_inverse_coframe_bound`), and actual stagewise
    `RAW-216` residual bound `|(s.normalized - s.pull) v| ≤ C t * (h n ^ (2r) / h n ^ 6)`:
    `F.Work` and `F.Conclusion` are discharged directly via `SectionOperator.sameFamily_of_row_error`. -/
theorem raw216_r4_discharges_coreFamily_work
    {E P : Type} (F : CoreFamily E P)
    (r : ℕ) (hr : 4 ≤ r)
    (h : ℕ → ℝ) (hPos : ∀ n, 0 < h n) (hLim : Tendsto h atTop (𝓝 0))
    (C : F.Tape → ℝ) (hC : ∀ t, 0 ≤ C t)
    (cAng sAng : F.Tape → ℕ → ℝ)
    (hUnit : ∀ t n, (cAng t n) ^ 2 + (sAng t n) ^ 2 = 1)
    (hlift : ∀ t n, ‖(F.stage t n).lift‖ ≤ |cAng t n| + |sAng t n|)
    (hgain : ∀ t n, 0 < (F.stage t n).gain)
    (hright : ∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (hres : ∀ t n (v : (F.stage t n).V), ‖v‖ = 1 →
      |((F.stage t n).normalized - (F.stage t n).pull) v| ≤
        C t * ((h n) ^ (2 * r) / (h n) ^ 6))
    (hLimits : F.Limits) (hAdmission : F.Admission) :
    F.Work ∧ F.Conclusion := by
  let rr : ∀ t n, RowReadout (F.stage t n) 1 :=
    fun t n => raw216RowReadout (F.stage t n) r (C t) (h n) (hC t) (hPos n) (hres t n)
  have hrate : ∀ t, Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) *
      ((rr t n).tail * (rr t n).budget ^ (1 : ℝ)⁻¹)) atTop (𝓝 0) := by
    intro t
    have hpow := raw216_closure_of_r_ge_4 r hr h hPos hLim
    have hmaj : Tendsto (fun n => ((1 + Real.sqrt 2) * C t) * ((h n) ^ (2 * r) / (h n) ^ 6))
        atTop (𝓝 0) := by
      simpa only [mul_zero] using hpow.const_mul ((1 + Real.sqrt 2) * C t)
    refine squeeze_zero (fun n => ?_) (fun n => ?_) hmaj
    · dsimp [rr, raw216RowReadout]
      have h1 : 0 ≤ 1 + ‖(F.stage t n).lift‖ := by positivity
      have h2 : 0 ≤ (h n) ^ (2 * r) / (h n) ^ 6 := by positivity [hPos n]
      have h3 : 0 ≤ (C t) ^ (1 : ℝ)⁻¹ := Real.rpow_nonneg (hC t) _
      exact mul_nonneg h1 (mul_nonneg h2 h3)
    · dsimp [rr, raw216RowReadout]
      rw [inv_one, Real.rpow_one]
      have hbrink : |cAng t n| + |sAng t n| ≤ Real.sqrt 2 :=
        brinkmann_4d_inverse_coframe_bound (cAng t n) (sAng t n) (hUnit t n)
      have h1 : 1 + ‖(F.stage t n).lift‖ ≤ 1 + Real.sqrt 2 := by
        linarith [hlift t n]
      have h2 : 0 ≤ (h n) ^ (2 * r) / (h n) ^ 6 * C t := by
        have hp : 0 ≤ (h n) ^ (2 * r) / (h n) ^ 6 := by positivity [hPos n]
        exact mul_nonneg hp (hC t)
      calc (1 + ‖(F.stage t n).lift‖) * ((h n) ^ (2 * r) / (h n) ^ 6 * C t)
          ≤ (1 + Real.sqrt 2) * ((h n) ^ (2 * r) / (h n) ^ 6 * C t) :=
            mul_le_mul_of_nonneg_right h1 h2
        _ = (1 + Real.sqrt 2) * C t * ((h n) ^ (2 * r) / (h n) ^ 6) := by ring
  exact ⟨work_of_row_error zero_lt_one le_rfl hgain hright rr hrate,
    sameFamily_of_row_error zero_lt_one le_rfl hLimits hAdmission hgain hright rr hrate⟩

end D0.GRClosure.RAW216ConcreteClosureBridge
