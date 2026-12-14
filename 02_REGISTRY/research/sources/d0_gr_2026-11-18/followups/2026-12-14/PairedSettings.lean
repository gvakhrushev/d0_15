import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
A single finite schedule for countably many probes (IX25–28).
The block signals are supplied by a finite experiment. Uniform control of
their tails and persistence of every individual address are explicit.
-/

namespace PairedSettings

open Filter Topology Finset

/-- IX16. Arbitrary separate prefix prices and the global normalizer drop out. -/
noncomputable def mixed (f : Bool → Bool → ℝ) : ℝ :=
  (f false true + f true false - f false false - f true true) / 2

theorem tree_balance (work entropy : Bool → Bool → ℝ)
    (early late : Bool → ℝ) (base rate : ℝ)
    (law : ∀ a b, work a b = base + rate * (early a + late b + entropy a b) +
      entropy a b) :
    mixed work = (1 + rate) * mixed entropy := by
  simp only [mixed, law]
  ring

/-- IX26. A signal with either sign cannot be used for this aggregation. -/
noncomputable def signal (w f : ℕ → ℕ → ℝ) (h : ℕ) : ℝ :=
  ∑ i ∈ range (h + 1), w h i * f h i

theorem joint_iff (w f : ℕ → ℕ → ℝ)
    (hw : ∀ h i, 0 ≤ w h i) (hf : ∀ h i, 0 ≤ f h i)
    (hw1 : ∀ h i, w h i ≤ 1)
    (persistent : ∀ i, ∃ c : ℝ, 0 < c ∧ ∀ᶠ h in atTop, c ≤ w h i)
    (tails : ∀ ε : ℝ, 0 < ε → ∃ k : ℕ, ∀ᶠ h in atTop,
      signal w f h ≤ (∑ i ∈ range k, w h i * f h i) + ε) :
    Tendsto (signal w f) atTop (𝓝 0) ↔
      ∀ i, Tendsto (fun h => f h i) atTop (𝓝 0) := by
  have hp : ∀ h i, 0 ≤ w h i * f h i := fun h i => mul_nonneg (hw h i) (hf h i)
  constructor
  · intro ht i
    obtain ⟨c, hc, hl⟩ := persistent i
    refine tendsto_order.2 ⟨fun b hb => Eventually.of_forall fun h =>
      lt_of_lt_of_le hb (hf h i), ?_⟩
    intro b hb
    filter_upwards [hl, eventually_ge_atTop i, ht.eventually (gt_mem_nhds (mul_pos hc hb))]
      with h hlow hi hsmall
    have sub : w h i * f h i ≤ signal w f h :=
      single_le_sum (fun j _ => hp h j) (mem_range.mpr (Nat.lt_succ_of_le hi))
    exact lt_of_mul_lt_mul_left
      ((mul_le_mul_of_nonneg_right hlow (hf h i)).trans_lt (sub.trans_lt hsmall))
      hc.le
  · intro ht
    refine tendsto_order.2 ⟨fun b hb => Eventually.of_forall fun h =>
      lt_of_lt_of_le hb (sum_nonneg fun i _ => hp h i), ?_⟩
    intro b hb
    obtain ⟨k, hk⟩ := tails (b / 2) (half_pos hb)
    have hs : Tendsto (fun h => ∑ i ∈ range k, f h i) atTop (𝓝 0) := by
      simpa using tendsto_finsetSum (range k) (fun i _ => ht i)
    filter_upwards [hk, hs.eventually (gt_mem_nhds (half_pos hb))] with h htail hsum
    have hle : (∑ i ∈ range k, w h i * f h i) ≤ ∑ i ∈ range k, f h i :=
      sum_le_sum fun i _ => mul_le_of_le_one_left (hf h i) (hw1 h i)
    change (∑ i ∈ range k, f h i) < b / 2 at hsum
    linarith

end PairedSettings
