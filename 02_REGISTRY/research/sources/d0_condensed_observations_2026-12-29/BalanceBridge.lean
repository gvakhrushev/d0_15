import LocalBalance
import D0.Condensed.RecordPrograms
import D0.Condensed.SectionChannels
import Mathlib.Analysis.SpecificLimits.Normed

/-!
Consumer of the two pinned interfaces in LOCAL_BALANCE_RU.md.
Run replay_bridge.py. No import of an unmerged PR in D0.All is required.
-/

noncomputable section
namespace D0.BalanceBridge

open D0.Condensed.Records D0.CondensedAnchor

private theorem exact_prefix (u : List Bool) (s : History) :
    cut (weightExp u) s = u ↔ ∃ t, s = prepend u t := by
  constructor
  · intro h
    obtain ⟨t, ht⟩ := cut_prefix (weightExp u) s
    exact ⟨t, by rwa [h] at ht⟩
  · rintro ⟨t, rfl⟩
    induction u with
    | nil => exact cut_zero _
    | cons a u ih =>
      rw [weight_cons, prepend]
      obtain ⟨n, hn⟩ := Nat.exists_eq_succ_of_ne_zero
        (show cost a + weightExp u ≠ 0 by have := cost_bounds a; omega)
      rw [hn, cut_put, show n + 1 - cost a = weightExp u by omega, ih]

private theorem common_cost (u : List Bool) :
    weightExp (u ++ [false]) = weightExp u + 2 ∧
    weightExp (u ++ [true, true]) = weightExp u + 2 := by
  induction u with
  | nil => decide
  | cons a u ih =>
    simp [weight_cons, ih.1, ih.2, Nat.add_assoc]

/-- Both signed events from the very same stopped reader. -/
def score (u w : List Bool) : ℝ :=
  (if w = u ++ [false] then 1 else 0) - (if w = u ++ [true, true] then 1 else 0)

open Classical in
theorem score_read (u : List Bool) (s : History) :
    score u (read (weightExp u + 2) (record (weightExp u + 2) s)) =
    (if ∃ t, s = prepend (u ++ [false]) t then (1:ℝ) else 0) -
    (if ∃ t, s = prepend (u ++ [true, true]) t then (1:ℝ) else 0) := by
  have hB := exact_prefix (u ++ [false]) s
  have hAA := exact_prefix (u ++ [true, true]) s
  rw [(common_cost u).1] at hB
  rw [(common_cost u).2] at hAA
  simp only [score, read_record, hB, hAA]

theorem scores_of_profile (H : ℕ) (s t : History)
    (h : ∀ w, target.profile (pack (H,s)) w () = target.profile (pack (H,t)) w ())
    (u : List Bool) (le : weightExp u + 2 ≤ H) :
    score u (cut (weightExp u + 2) s) = score u (cut (weightExp u + 2) t) := by
  have he : cut H s = cut H t := by
    apply play_injective
    funext w
    rw [← source_play, ← source_play, ← transfer, ← transfer, h w]
  rw [coarsen le he]

/-- The paired expectation is calculated on the transferred answers. -/
theorem recorded_pair {X : Type*} (nodes : Finset (List Bool)) (xs : Finset X)
    (a : X → ℝ) (s : X → History) :
    let z := fun u x => score u (read (weightExp u + 2) (record (weightExp u + 2) (s x)))
    ∑ x ∈ xs, ∑ y ∈ xs, a x * a y * (∑ u ∈ nodes, z u x * z u y) =
    ∑ u ∈ nodes, (∑ x ∈ xs, a x * z u x) ^ 2 :=
  LocalBalance.paired_score nodes xs a _

open Filter Topology D0.Condensed.SectionOperator

/-- Input j is the weighted difference at A^j. The exponent of the
section space is one and is unrelated to the clock parameter p. -/
def inverseRow (p t : ℝ) : Coeff :=
  fun i j => if i = 0 then -p * (-p/t)^j else 0

theorem inverse_extension {p t : ℝ} (hp : 0 < p) (ht : 0 < t) :
    (∃ F : Family 1, IsExtension zero_lt_one le_rfl (inverseRow p t) F) ↔ p < t := by
  have test : Tendsto (fun j : ℕ => (-p/t)^j) atTop (𝓝 0) ↔ p < t := by
    rw [tendsto_pow_atTop_nhds_zero_iff_norm_lt_one, Real.norm_eq_abs, abs_div,
      abs_neg, abs_of_pos hp, abs_of_pos ht, div_lt_one ht]
  have hs : ∀ _ : ℕ, 0 < (1:ℕ) := fun _ => Nat.zero_lt_succ _
  constructor
  · rintro ⟨F,h⟩
    have hlim := (routed_rows_iff (s := fun _ => 0) (m := 1)
      (u := fun j => -p * (-p/t)^j) hs).mp h.necessary.2
    apply test.mp
    have hn : -p ≠ 0 := neg_ne_zero.mpr hp.ne'
    simpa only [Function.comp_def, ← mul_assoc, inv_mul_cancel₀ hn, one_mul, mul_zero]
      using hlim.const_mul (-p)⁻¹
  · intro h
    apply ExistsUnique.exists
    apply (routed_existsUnique_iff zero_lt_one le_rfl (s := fun _ => 0) (m := 1)
      (u := fun j => -p * (-p/t)^j) hs).mpr
    simpa using (test.mpr h).const_mul (-p)

end D0.BalanceBridge
