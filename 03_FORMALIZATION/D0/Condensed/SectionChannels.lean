import D0.Condensed.SectionCriterion

/-!
# Finitely many weighted outputs

A column sends one weighted input to a chosen output. With finitely many
outputs, decay of the weights is both necessary and sufficient. This tests
the criterion on genuine infinite rows, including the two rows of #529.
-/

noncomputable section

namespace D0.Condensed.SectionOperator

open Filter Topology

variable {p C : ℝ} {m : ℕ} {s : ℕ → ℕ} {u : ℕ → ℝ}

/-- One nonzero entry per column at most. No restriction on row supports. -/
theorem routed_columns (hp : 0 < p) (hc : 0 ≤ C) :
    Columns p C (fun i j => if i = s j then u j else 0) ↔ ∀ j, |u j| ^ p ≤ C := by
  have cut (j n : ℕ) :
      ∑ i ∈ Finset.range n, |if i = s j then u j else 0| ^ p =
        if s j < n then |u j| ^ p else 0 := by
    have hh (i : ℕ) : |if i = s j then u j else 0| ^ p =
        if i = s j then |u j| ^ p else 0 := by
      split <;> simp [Real.zero_rpow hp.ne']
    simp_rw [hh]
    simp only [Finset.sum_ite_eq', Finset.mem_range]
  constructor
  · intro h j
    have hj := h j (s j + 1)
    rw [cut, if_pos (Nat.lt_succ_self _)] at hj
    exact hj
  · intro h j n
    rw [cut]
    split
    · exact h j
    · exact hc

/-- Summing the finitely many rows recovers every weight. With infinitely
many outputs the identity matrix would contradict this implication. -/
theorem routed_rows_iff (hs : ∀ j, s j < m) :
    Rows (fun i j => if i = s j then u j else 0) ↔ Tendsto u atTop (𝓝 0) := by
  constructor
  · intro h
    have hv : Tendsto (fun j => ∑ i ∈ Finset.range m, if i = s j then u j else 0)
        atTop (𝓝 (∑ _i ∈ Finset.range m, (0 : ℝ))) :=
      tendsto_finsetSum (f := fun i j => if i = s j then u j else 0)
        (a := fun _ => 0) _ (fun i _ => h i)
    have he (j : ℕ) : (∑ i ∈ Finset.range m, if i = s j then u j else 0) = u j := by
      rw [Finset.sum_ite_eq', if_pos (Finset.mem_range.mpr (hs j))]
    simpa only [he, Finset.sum_const_zero] using hv
  · intro h i
    apply Metric.tendsto_nhds.mpr
    intro ε hε
    filter_upwards [Metric.tendsto_nhds.mp h ε hε] with j hj
    by_cases he : i = s j
    · simpa only [if_pos he] using hj
    · simpa [he] using hε

/-- For a fixed finite set of possible outputs, no additional uniform
bound has to be postulated. It follows from the weight limit. -/
theorem routed_existsUnique_iff (hp : 0 < p) (h1 : p ≤ 1) (hs : ∀ j, s j < m) :
    (∃! F : Family p, IsExtension hp h1 (fun i j => if i = s j then u j else 0) F) ↔
      Tendsto u atTop (𝓝 0) := by
  rw [sectionOperator_existsUnique_iff]
  refine ⟨fun h => (routed_rows_iff hs).mp h.2, fun h => ⟨?_, (routed_rows_iff hs).mpr h⟩⟩
  obtain ⟨M, hM⟩ := h.abs.bddAbove_range
  have hM0 := (abs_nonneg (u 0)).trans (hM (Set.mem_range_self 0))
  have hc := Real.rpow_nonneg hM0 p
  refine ⟨M ^ p, hc, (routed_columns hp hc).mpr ?_⟩
  intro j
  exact Real.rpow_le_rpow (abs_nonneg _) (hM (Set.mem_range_self j)) hp.le

/-- The matrix used by CONTROL in #529 §4, extended by zero off the two
channels. No assumption on words, tolerances, or the decoder is used. -/
theorem parity_channels (hp : 0 < p) (h1 : p ≤ 1) :
    let A : Coeff := fun i j => if i = j % 2 then 8 / ((j : ℝ) + 1) else 0
    (∃! F : Family p, IsExtension hp h1 A F) ∧
    ∀ C : ℝ, 0 ≤ C → (Columns p C A ↔ 8 ^ p ≤ C) := by
  dsimp only
  constructor
  · refine (routed_existsUnique_iff hp h1 (m := 2) (s := fun j => j % 2)
      (u := fun j => 8 / ((j : ℝ) + 1)) (fun j => Nat.mod_lt _ (by decide))).mpr ?_
    have ht : Tendsto (fun j : ℕ => (j : ℝ) + 1) atTop atTop :=
      tendsto_atTop_mono (fun j => le_add_of_nonneg_right zero_le_one) tendsto_natCast_atTop_atTop
    exact ht.const_div_atTop 8
  · intro C hc
    rw [routed_columns (s := fun j => j % 2) (u := fun j => 8 / ((j : ℝ) + 1)) hp hc]
    refine ⟨fun h => ?_, fun h j => ?_⟩
    · simpa using h 0
    · apply le_trans _ h
      apply Real.rpow_le_rpow (abs_nonneg _) _ hp.le
      rw [abs_of_nonneg (by positivity)]
      exact div_le_self (by norm_num) (by simp)

end D0.Condensed.SectionOperator
