import D0.Condensed.IncrementMetricSplit

/-!
# Three spatial pivots

At a positive pivot k, subtract one symmetric rank-one term. The cost
r/(1-r) after a step is attained by a spatial block with all perturbations
equal to -r. Mixed entries with index zero are unrestricted.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric

open Matrix

def root (A : Mat) (k : Fin 4) := Real.sqrt (A k k)

def row (A : Mat) (k : Fin 4) : Vec := fun j => A k j / root A k

def reduce (A : Mat) (k : Fin 4) : Mat :=
  fun i j => A i j - row A k i * row A k j

/-- One-sided diagonal information is enough. -/
structure Band (A : Mat) (k : Fin 4) (r : ℝ) : Prop where
  nonneg : 0 ≤ r
  diagonal : ∀ i, k ≤ i → 1 - r ≤ A i i
  off : ∀ i j, k ≤ i → k ≤ j → i ≠ j → |A i j| ≤ r

variable {A : Mat} {k l : Fin 4} {r : ℝ}

theorem BlockBound.band (h : BlockBound A r) : Band A 1 r where
  nonneg := h.nonneg
  diagonal i hi := h.diag i (by omega)
  off i j hi hj := h.mixed i j (by omega) (by omega)

theorem Band.pos (h : Band A k r) (hr : r < 1) : 0 < A k k :=
  (sub_pos.mpr hr).trans_le (h.diagonal k le_rfl)

theorem row_pivot (ha : 0 < A k k) : row A k k = root A k := by
  have h : 0 < root A k := Real.sqrt_pos.mpr ha
  rw [row, div_eq_iff h.ne', ← pow_two, root, Real.sq_sqrt ha.le]

theorem reduce_symm (ha : A.IsSymm) (k : Fin 4) : (reduce A k).IsSymm := by
  ext i j
  change A j i - row A k j * row A k i = A i j - row A k i * row A k j
  rw [ha.apply i j, mul_comm]

theorem pivot_vanish (ha : 0 < A k k) (j : Fin 4) : reduce A k k j = 0 := by
  change A k j - row A k k * row A k j = 0
  have h : 0 < root A k := Real.sqrt_pos.mpr ha
  rw [row_pivot ha, row, mul_div_cancel₀ _ h.ne', sub_self]

theorem reduce_keep {i : Fin 4} (hs : A.IsSymm) (hi : ∀ j, A i j = 0)
    (k j : Fin 4) : reduce A k i j = 0 := by
  change A i j - (A k i / root A k) * row A k j = 0
  rw [hs.apply i k, hi, hi, zero_div, zero_mul, sub_zero]

theorem reduce_diag_le (A : Mat) (k i : Fin 4) : reduce A k i i ≤ A i i :=
  sub_le_self _ (mul_self_nonneg _)

def nextRadius (r : ℝ) := r / (1-r)

theorem Band.reduce_bound (h : Band A k r) (hr : r < 1) (hkl : k < l) :
    Band (reduce A k) l (nextRadius r) := by
  have hn := h.nonneg
  have hd := sub_pos.mpr hr
  have hp := h.pos hr
  have hs (i j : Fin 4) (hi : l ≤ i) (hj : l ≤ j) :
      |row A k i * row A k j| ≤ r ^ 2 / (1 - r) := by
    have hi' := hkl.trans_le hi
    have hj' := hkl.trans_le hj
    rw [row, row, div_mul_div_comm, ← pow_two, root, Real.sq_sqrt hp.le,
      abs_div, abs_mul, abs_of_pos hp, pow_two]
    exact div_le_div₀ (mul_self_nonneg _) (mul_le_mul (h.off k i le_rfl hi'.le hi'.ne)
      (h.off k j le_rfl hj'.le hj'.ne) (abs_nonneg _) hn)
      hd (h.diagonal k le_rfl)
  have he : nextRadius r = r + r^2 / (1-r) := by
    unfold nextRadius
    field_simp
    ring
  constructor
  · exact div_nonneg hn hd.le
  · intro i hi
    change 1 - nextRadius r ≤ A i i - row A k i * row A k i
    linarith only [he, h.diagonal i (hkl.le.trans hi), (abs_le.mp (hs i i hi hi)).2]
  · intro i j hi hj hij
    change |A i j - row A k i * row A k j| ≤ _
    rw [he]
    exact (abs_sub _ _).trans (add_le_add
      (h.off i j (hkl.le.trans hi) (hkl.le.trans hj) hij) (hs i j hi hj))

/-- A positive pivot is the only local requirement for continuity. -/
theorem continuous_row {X : Type*} [TopologicalSpace X] {F : X → Mat}
    (hc : Continuous F) (hp : ∀ x, 0 < F x k k) :
    Continuous (fun x => row (F x) k) := by
  exact continuous_pi fun j => (hc.matrix_elem k j).div
    (hc.matrix_elem k k).sqrt (fun x => (Real.sqrt_pos.mpr (hp x)).ne')

theorem continuous_reduce {X : Type*} [TopologicalSpace X] {F : X → Mat}
    (hc : Continuous F) (hp : ∀ x, 0 < F x k k) :
    Continuous (fun x => reduce (F x) k) := by
  have h := continuous_row hc hp
  exact continuous_matrix fun i j => (hc.matrix_elem i j).sub
    (((continuous_apply i).comp h).mul ((continuous_apply j).comp h))

/-- The three successive remainders, eliminating indices 1, 2 and 3. -/
def rem₁ (A : Mat) := reduce A 1
def rem₂ (A : Mat) := reduce (rem₁ A) 2
def rem₃ (A : Mat) := reduce (rem₂ A) 3

structure Pivots (A : Mat) : Prop where
  one : 0 < A 1 1
  two : 0 < rem₁ A 2 2
  three : 0 < rem₂ A 3 3
  clock : 0 < -rem₃ A 0 0

lemma next_lt (hr : 3*r < 1) : nextRadius r < 1 := by
  rw [nextRadius, div_lt_iff₀ (by linarith : 0 < 1-r)]
  linarith

lemma next_next_lt (hr : 3*r < 1) : nextRadius (nextRadius r) < 1 := by
  rw [nextRadius, div_lt_iff₀ (sub_pos.mpr (next_lt hr))]
  have h : nextRadius r < 1/2 := by
    rw [nextRadius, div_lt_iff₀ (by linarith : 0 < 1-r)]
    linarith
  linarith

theorem BlockBound.pivots (h : BlockBound A r) (hr : 3*r < 1) : Pivots A := by
  have h1 : r < 1 := by linarith
  have h2 : Band (rem₁ A) 2 (nextRadius r) := h.band.reduce_bound h1 (by decide)
  have h3 : Band (rem₂ A) 3 (nextRadius (nextRadius r)) := h2.reduce_bound (next_lt hr) (by decide)
  refine ⟨h.band.pos h1, h2.pos (next_lt hr), h3.pos (next_next_lt hr), ?_⟩
  have ht : rem₃ A 0 0 ≤ A 0 0 := (reduce_diag_le (rem₂ A) 3 0).trans
    ((reduce_diag_le (rem₁ A) 2 0).trans (reduce_diag_le A 1 0))
  linarith [h.time]

/-- Sharp lower bound for the product of the three spatial pivots. -/
theorem BlockBound.product (h : BlockBound A r) (hr : 3*r < 1) :
    1-3*r ≤ A 1 1 * rem₁ A 2 2 * rem₂ A 3 3 := by
  have h1 : r < 1 := by linarith
  have h2 : Band (rem₁ A) 2 (nextRadius r) := h.band.reduce_bound h1 (by decide)
  have h3 : Band (rem₂ A) 3 (nextRadius (nextRadius r)) := h2.reduce_bound (next_lt hr) (by decide)
  have he (a : ℝ) (ha : a < 1) : (1-a)*(1-nextRadius a) = 1-2*a := by
    unfold nextRadius
    have := sub_pos.mpr ha
    field_simp
    ring
  have he' : 1-3*r = (1-r)*(1-nextRadius r)*(1-nextRadius (nextRadius r)) := by
    rw [mul_assoc, he _ (next_lt hr), nextRadius]
    have := sub_pos.mpr h1
    field_simp
    ring
  rw [he']
  exact mul_le_mul (mul_le_mul (h.band.diagonal _ le_rfl) (h2.diagonal _ le_rfl)
    (sub_pos.mpr (next_lt hr)).le (h.band.pos h1).le) (h3.diagonal _ le_rfl)
    (sub_pos.mpr (next_next_lt hr)).le (mul_pos (h.band.pos h1) (h2.pos (next_lt hr))).le

end D0.Condensed.IncrementMetric
