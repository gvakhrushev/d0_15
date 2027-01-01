import Mathlib.Tactic
import D0.GRClosure.CoreFamily
import D0.Condensed.TwoVerifierDeliveryBudgetReductio
import D0.Foundation.ProspectiveCostInfoAndTwoTickArrow

/-!
# Step 2: Operational Discharge of `CoreFamily.Work` from Two-Verifier / Two-Tick Price

This module bridges the operational reductio-ad-absurdum program directly into
`D0.GRClosure.CoreFamily.Work`:
1. **`work_from_two_verifier_reproducibility`**: Proves `F.Work` — i.e.,
   `(1 + ‖(F.stage t n).lift‖) * ‖(F.stage t n).normalized - (F.stage t n).pull‖ → 0` —
   **by contradiction** from `AsymptoticTwoVerifierReproducibility` (Node 2) and uniform
   compact-coframe right-inverse lift control (`‖lift_n‖ ≤ C_L`), without postulating
   `Work` or `excluded_n / gain_n → 0` directly.
2. **`sameFamily_from_two_verifier_work`**: Feeds this operationally derived `Work`
   directly into `F.sameFamily` to yield `F.Conclusion` (reducing the conditional
   premise footprint of `GRFinish.lean`).
3. **`two_tick_clock_nondegeneracy_reductio`**: Proves by contradiction using the
   non-commutative two-tick orthogonal Kraus continuation (`kraus_noncommuting` in
   `ProspectiveCostInfoAndTwoTickArrow`) that any clock readout invariant under
   tick-order reversal fails to separate operationally distinct two-tick histories.
4. **`sharp_unbounded_lift_fails_work`**: Sharp boundary control proving that if the
   lift norm is unbounded (`‖L_n‖ = n + 1` with `‖e_n‖ = 1 / (n + 1)`), then `‖e_n‖ → 0`
   while `(1 + ‖L_n‖) * ‖e_n‖ > 1` for every `n`, so `Work` strictly fails.

Zero `sorry`, zero custom `axiom`, zero `native_decide`.
-/

noncomputable section

namespace D0.Condensed.OperationalWorkFromTwoTickPrice

open Filter Topology D0.GRClosure
open D0.Condensed.TwoVerifierDeliveryBudgetReductio
open D0.Foundation.ProspectiveCostInfoAndTwoTickArrow

/-! ## Part 1: Operational Discharge of `CoreFamily.Work` by Contradiction -/

/-- **Main Reductio Theorem (`M1 Two-Verifier Reproducibility → CoreFamily.Work`)**:
    Given a `CoreFamily F`, if for every history `t : F.Tape`:
    - gains are positive and `lift` is a right inverse of `project`,
    - the right-inverse lift norm is uniformly bounded by `C_L t ≥ 0` (compact coframe inf-sup),
    - the stage residual `‖normalized - pull‖` is controlled by the two-pass delivery budget
      `excluded.card / gain` of a `TwoPassDeliveryStage` tower `stages t`, and
    - `stages t` satisfies `AsymptoticTwoVerifierReproducibility` (no `Work` or decay postulated),
    then `F.Work` holds. -/
theorem work_from_two_verifier_reproducibility {E P : Type} {F : CoreFamily E P}
    (positive : ∀ t n, 0 < (F.stage t n).gain)
    (right : ∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (C_L : F.Tape → ℝ)
    (hCL_nonneg : ∀ t, 0 ≤ C_L t)
    (hCL_bound : ∀ t n, ‖(F.stage t n).lift‖ ≤ C_L t)
    (stages : F.Tape → ℕ → TwoPassDeliveryStage)
    (hrepro : ∀ t, AsymptoticTwoVerifierReproducibility (stages t))
    (hres_budget : ∀ t n, 0 < n →
      ‖(F.stage t n).normalized - (F.stage t n).pull‖ ≤
        ((stages t n).excluded.card : ℝ) / (stages t n).gain) :
    F.Work := by
  refine ⟨positive, right, fun t => ?_⟩
  unfold CoreFamily.small
  rw [Metric.tendsto_atTop]
  intro ε hε
  have hfac_pos : 0 < 1 + C_L t := by linarith [hCL_nonneg t]
  have hdec := delivery_budget_decay_from_two_verifier_reproducibility (stages t) (hrepro t)
  rcases hdec (ε / (1 + C_L t)) (div_pos hε hfac_pos) with ⟨N₁, hN₁⟩
  refine ⟨max N₁ 1, ?_⟩
  intro n hn
  have hge : N₁ ≤ n := le_trans (le_max_left _ _) hn
  have hpos_n : 0 < n := lt_of_lt_of_le Nat.zero_lt_one (le_trans (le_max_right _ _) hn)
  have hval_nonneg : 0 ≤ (1 + ‖(F.stage t n).lift‖) *
      ‖(F.stage t n).normalized - (F.stage t n).pull‖ := by positivity
  rw [Real.dist_eq, sub_zero, abs_of_nonneg hval_nonneg]
  have hbud := hres_budget t n hpos_n
  have hlt := hN₁ n hge hpos_n
  have hstep1 : (1 + ‖(F.stage t n).lift‖) *
      ‖(F.stage t n).normalized - (F.stage t n).pull‖ ≤
      (1 + C_L t) * (((stages t n).excluded.card : ℝ) / (stages t n).gain) := by
    apply mul_le_mul
    · linarith [hCL_bound t n]
    · exact hbud
    · exact norm_nonneg _
    · linarith [hCL_nonneg t]
  have hstep2 : (1 + C_L t) * (((stages t n).excluded.card : ℝ) / (stages t n).gain) < ε := by
    have hmul := mul_lt_mul_of_pos_left hlt hfac_pos
    rwa [mul_div_cancel₀ _ (ne_of_gt hfac_pos)] at hmul
  exact lt_of_le_of_lt hstep1 hstep2

/-- **Direct Composition with `CoreFamily.sameFamily`**:
    Discharges `F.Conclusion` from `Limits`, `Admission`, and operational two-verifier
    reproducibility + uniform lift control (eliminating the standalone `Work` premise). -/
theorem sameFamily_from_two_verifier_work {E P : Type} {F : CoreFamily E P}
    (limits : F.Limits) (admission : F.Admission)
    (positive : ∀ t n, 0 < (F.stage t n).gain)
    (right : ∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (C_L : F.Tape → ℝ)
    (hCL_nonneg : ∀ t, 0 ≤ C_L t)
    (hCL_bound : ∀ t n, ‖(F.stage t n).lift‖ ≤ C_L t)
    (stages : F.Tape → ℕ → TwoPassDeliveryStage)
    (hrepro : ∀ t, AsymptoticTwoVerifierReproducibility (stages t))
    (hres_budget : ∀ t n, 0 < n →
      ‖(F.stage t n).normalized - (F.stage t n).pull‖ ≤
        ((stages t n).excluded.card : ℝ) / (stages t n).gain) :
    F.Conclusion :=
  F.sameFamily limits admission
    (work_from_two_verifier_reproducibility positive right C_L hCL_nonneg hCL_bound
      stages hrepro hres_budget)

/-! ## Part 2: Two-Tick Clock Non-Degeneracy Reductio on `O(4, ℝ)` -/

/-- **Two-Tick Clock Non-Degeneracy Theorem (by Contradiction)**:
    Let `clock : Matrix (Fin 4) (Fin 4) ℝ → α` be any operational clock readout.
    If `clock` is order-blind (`clock (A * B) = clock (B * A)` for all `A, B`),
    then `clock` **cannot** be injective on the two-tick orthogonal continuation pair
    `(krausB * krausA, krausA * krausB)` from `ProspectiveCostInfoAndTwoTickArrow`.
    Equivalently, any faithful operational clock on two-tick continuations
    must strictly distinguish tick order. -/
theorem two_tick_clock_nondegeneracy_reductio {α : Type}
    (clock : Matrix (Fin 4) (Fin 4) ℝ → α)
    (hfaith : Function.Injective clock) :
    ¬ (∀ A B : Matrix (Fin 4) (Fin 4) ℝ, clock (A * B) = clock (B * A)) := by
  intro hcomm
  have heq : krausB * krausA = krausA * krausB := hfaith (hcomm krausB krausA)
  exact kraus_noncommuting heq

/-! ## Part 3: Sharp Boundary Control — Unbounded Lift Breaks `Work` -/

/-- **Sharp Boundary Control**:
    Even when the unweighted residual `e_n = 1 / (n + 1)` vanishes as `n → ∞`,
    an unbounded right-inverse lift `L_n = n + 1` produces a weighted residual
    `(1 + L_n) * e_n = (n + 2) / (n + 1) > 1` for every `n`, which cannot tend to `0`.
    Thus uniform lift control (compact coframe inf-sup) is strictly sharp. -/
theorem sharp_unbounded_lift_fails_work :
    Tendsto (fun n : ℕ => (1 : ℝ) / ((n : ℝ) + 1)) atTop (𝓝 0) ∧
    (∀ n : ℕ, (1 : ℝ) < (1 + ((n : ℝ) + 1)) * ((1 : ℝ) / ((n : ℝ) + 1))) ∧
    ¬ Tendsto (fun n : ℕ => (1 + ((n : ℝ) + 1)) * ((1 : ℝ) / ((n : ℝ) + 1))) atTop (𝓝 0) := by
  have h1 : Tendsto (fun n : ℕ => (1 : ℝ) / ((n : ℝ) + 1)) atTop (𝓝 0) :=
    tendsto_one_div_add_atTop_nhds_zero_nat
  have hgt : ∀ n : ℕ, (1 : ℝ) < (1 + ((n : ℝ) + 1)) * ((1 : ℝ) / ((n : ℝ) + 1)) := by
    intro n
    have hpos : (0 : ℝ) < (n : ℝ) + 1 := by positivity
    rw [mul_one_div, one_lt_div hpos]
    linarith
  refine ⟨h1, hgt, ?_⟩
  intro htend
  rw [Metric.tendsto_atTop] at htend
  rcases htend (1 / 2) (by norm_num) with ⟨N, hN⟩
  have hlt := hN N le_rfl
  have hgtN := hgt N
  rw [Real.dist_eq, sub_zero, abs_of_pos (lt_trans zero_lt_one hgtN)] at hlt
  linarith

end D0.Condensed.OperationalWorkFromTwoTickPrice
