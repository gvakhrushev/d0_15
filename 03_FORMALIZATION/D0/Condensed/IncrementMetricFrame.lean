import D0.Condensed.IncrementMetricPivot

/-!
# A concrete coframe from the entries of the reconstructed matrix

Three positive spatial pivots leave one negative time pivot. Every
division is by a strictly positive square root. The chosen triangular
representative varies continuously and has positive determinant.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric

open Matrix

def clockRow (A : Mat) : Vec := fun i => if i = 0 then Real.sqrt (-rem₃ A 0 0) else 0

def frame (A : Mat) : Mat :=
  Matrix.of ![clockRow A, row A 1, row (rem₁ A) 2, row (rem₂ A) 3]

variable {A : Mat} {r : ℝ}

theorem Pivots.vanish (h : Pivots A) (hs : A.IsSymm) :
    (∀ j, rem₁ A 1 j = 0) ∧
    (∀ j, rem₂ A 1 j = 0) ∧ (∀ j, rem₂ A 2 j = 0) ∧
    (∀ i : Fin 4, i ≠ 0 → ∀ j, rem₃ A i j = 0) := by
  have s₁ : (rem₁ A).IsSymm := reduce_symm hs _
  have s₂ : (rem₂ A).IsSymm := reduce_symm s₁ _
  have h₁ : ∀ j, rem₁ A 1 j = 0 := pivot_vanish h.one
  have h₂ : ∀ j, rem₂ A 1 j = 0 := reduce_keep s₁ h₁ 2
  have h₃ : ∀ j, rem₂ A 2 j = 0 := pivot_vanish h.two
  refine ⟨h₁, h₂, h₃, ?_⟩
  intro i hi
  fin_cases i
  · contradiction
  · exact reduce_keep s₂ h₂ 3
  · exact reduce_keep s₂ h₃ 3
  · exact pivot_vanish h.three

theorem Pivots.last (h : Pivots A) (hs : A.IsSymm) (i j : Fin 4) :
    rem₃ A i j = -(clockRow A i * clockRow A j) := by
  have hz := (h.vanish hs).2.2.2
  have s₃ : (rem₃ A).IsSymm := reduce_symm (reduce_symm (reduce_symm hs _) _) _
  by_cases hi : i = 0
  · by_cases hj : j = 0
    · rw [hi, hj, clockRow, if_pos rfl, ← pow_two, Real.sq_sqrt h.clock.le, neg_neg]
    · rw [s₃.apply j i, hz j hj, clockRow, clockRow, if_neg hj, mul_zero, neg_zero]
  · rw [hz i hi, clockRow, if_neg hi, zero_mul, neg_zero]

lemma frame_entry (A : Mat) (i j : Fin 4) :
    coframeMetric (frame A) i j = -(clockRow A i * clockRow A j) +
      row A 1 i * row A 1 j + row (rem₁ A) 2 i * row (rem₁ A) 2 j +
      row (rem₂ A) 3 i * row (rem₂ A) 3 j := by
  rw [coframeMetric, minkowski4, mul_apply, Fin.sum_univ_four]
  simp only [mul_diagonal, transpose_apply]
  change clockRow A i * -1 * clockRow A j + row A 1 i * 1 * row A 1 j +
    row (rem₁ A) 2 i * 1 * row (rem₁ A) 2 j +
    row (rem₂ A) 3 i * 1 * row (rem₂ A) 3 j = _
  ring

/-- Realization is a theorem about the concrete formula. -/
theorem Pivots.realize (h : Pivots A) (hs : A.IsSymm) : coframeMetric (frame A) = A := by
  ext i j
  rw [frame_entry, ← h.last hs]
  change A i j - row A 1 i * row A 1 j -
    row (rem₁ A) 2 i * row (rem₁ A) 2 j - row (rem₂ A) 3 i * row (rem₂ A) 3 j + _ + _ + _ = _
  ring

private lemma triangular_det (E : Mat) (ht : ∀ j, j ≠ 0 → E 0 j = 0)
    (h21 : E 2 1 = 0) (h31 : E 3 1 = 0) (h32 : E 3 2 = 0) :
    E.det = E 0 0 * (E 1 1 * E 2 2 * E 3 3) := by
  rw [det_succ_row_zero, Fin.sum_univ_four, ht 1 (by decide), ht 2 (by decide),
    ht 3 (by decide)]
  simp only [mul_zero, zero_mul, add_zero, Fin.val_zero, pow_zero, one_mul,
    Fin.zero_succAbove, det_fin_three, submatrix_apply]
  change E 0 0 * (E 1 1 * E 2 2 * E 3 3 - E 1 1 * E 2 3 * E 3 2 -
    E 1 2 * E 2 1 * E 3 3 + E 1 2 * E 2 3 * E 3 1 +
    E 1 3 * E 2 1 * E 3 2 - E 1 3 * E 2 2 * E 3 1) = _
  simp [h21, h31, h32]

theorem Pivots.frame_det (h : Pivots A) (hs : A.IsSymm) :
    (frame A).det = Real.sqrt (-rem₃ A 0 0) *
      (root A 1 * root (rem₁ A) 2 * root (rem₂ A) 3) := by
  obtain ⟨h₁, h₂, h₃, _⟩ := h.vanish hs
  have s₁ : (rem₁ A).IsSymm := reduce_symm hs _
  have s₂ : (rem₂ A).IsSymm := reduce_symm s₁ _
  have ht (j : Fin 4) (hj : j ≠ 0) : frame A 0 j = 0 :=
    if_neg hj
  have h21 : frame A 2 1 = 0 := by
    change rem₁ A 2 1 / _ = 0
    rw [s₁.apply 1 2, h₁, zero_div]
  have h31 : frame A 3 1 = 0 := by
    change rem₂ A 3 1 / _ = 0
    rw [s₂.apply 1 3, h₂, zero_div]
  have h32 : frame A 3 2 = 0 := by
    change rem₂ A 3 2 / _ = 0
    rw [s₂.apply 2 3, h₃, zero_div]
  rw [triangular_det _ ht h21 h31 h32, ← row_pivot h.one,
    ← row_pivot h.two, ← row_pivot h.three]
  rfl

theorem Pivots.frame_pos (h : Pivots A) (hs : A.IsSymm) : 0 < (frame A).det := by
  rw [h.frame_det hs]
  exact mul_pos (Real.sqrt_pos.mpr h.clock) (mul_pos (mul_pos
    (Real.sqrt_pos.mpr h.one) (Real.sqrt_pos.mpr h.two)) (Real.sqrt_pos.mpr h.three))

theorem Pivots.det_formula (h : Pivots A) (hs : A.IsSymm) :
    A.det = -((-rem₃ A 0 0) * (A 1 1 * rem₁ A 2 2 * rem₂ A 3 3)) := by
  have e := coframeMetric_det (frame A)
  rw [h.realize hs, h.frame_det hs, mul_pow, mul_pow, mul_pow, root, root, root,
    Real.sq_sqrt h.clock.le, Real.sq_sqrt h.one.le,
    Real.sq_sqrt h.two.le, Real.sq_sqrt h.three.le] at e
  exact e

theorem BlockBound.det_le (h : BlockBound A r) (hs : A.IsSymm) (hr : 3*r < 1) :
    A.det ≤ -((1-r)*(1-3*r)) := by
  have hp := h.pivots hr
  have ht : rem₃ A 0 0 ≤ A 0 0 := (reduce_diag_le (rem₂ A) 3 0).trans
    ((reduce_diag_le (rem₁ A) 2 0).trans (reduce_diag_le A 1 0))
  rw [hp.det_formula hs, neg_le_neg_iff]
  exact mul_le_mul (by linarith [h.time]) (h.product hr) (by linarith) hp.clock.le

/-- All pivots are computed in the same order at every parameter. -/
theorem continuous_frame {X : Type*} [TopologicalSpace X] {F : X → Mat}
    (hc : Continuous F) (hp : ∀ t, Pivots (F t)) : Continuous (fun t => frame (F t)) := by
  have c₁ : Continuous (fun t => rem₁ (F t)) := continuous_reduce hc (fun t => (hp t).one)
  have c₂ : Continuous (fun t => rem₂ (F t)) := continuous_reduce c₁ (fun t => (hp t).two)
  have c₃ : Continuous (fun t => rem₃ (F t)) := continuous_reduce c₂ (fun t => (hp t).three)
  apply continuous_matrix
  intro i j
  fin_cases i
  · change Continuous (fun t => clockRow (F t) j)
    by_cases hj : j = 0
    · simp only [clockRow, if_pos hj]
      exact (c₃.matrix_elem 0 0).neg.sqrt
    · simp only [clockRow, if_neg hj]
      exact continuous_const
  · exact (continuous_apply j).comp (continuous_row hc (fun t => (hp t).one))
  · exact (continuous_apply j).comp (continuous_row c₁ (fun t => (hp t).two))
  · exact (continuous_apply j).comp (continuous_row c₂ (fun t => (hp t).three))

end D0.Condensed.IncrementMetric
