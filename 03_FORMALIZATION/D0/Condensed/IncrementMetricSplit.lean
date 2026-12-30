import D0.Condensed.IncrementMetricLimit
import Mathlib.Analysis.InnerProductSpace.PiL2

/-!
# The Euclidean error and the Lorentzian split

Pairing Gv with the sign-flipped vector ηv cancels the mixed time-space
terms of every symmetric G. Only the 3 by 3 spatial block can cost three
times the coordinate radius. All four rows contribute to the
unrestricted operator error.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric

open Matrix

abbrev Vec := Fin 4 → ℝ

def norm₂ (v : Vec) : ℝ := ‖(WithLp.toLp 2 v : EuclideanSpace ℝ (Fin 4))‖

theorem norm₂_sq (v : Vec) : norm₂ v ^ 2 = ∑ i, v i ^ 2 :=
  EuclideanSpace.real_norm_sq_eq _

theorem norm₂_nonneg (v : Vec) : 0 ≤ norm₂ v := norm_nonneg _

theorem norm₂_pos {v : Vec} (hv : v ≠ 0) : 0 < norm₂ v := by
  refine norm_pos_iff.mpr ?_
  intro he
  apply hv
  exact congrArg (fun w : EuclideanSpace ℝ (Fin 4) => WithLp.ofLp w) he

/-- Entrywise error in the agreed coordinates. -/
def Near (G : Mat) (r : ℝ) : Prop :=
  ∀ i j, |G i j - minkowski4 i j| ≤ r

/-- The signs on the specified complementary subspaces. Symmetry and
a negative determinant will also be supplied by the main theorem. -/
def Split (G : Mat) : Prop :=
  (∀ v : Vec, v ≠ 0 → (∀ i, i ≠ 0 → v i = 0) → v ⬝ᵥ (G *ᵥ v) < 0) ∧
  (∀ v : Vec, v ≠ 0 → v 0 = 0 → 0 < v ⬝ᵥ (G *ᵥ v))

variable {G : Mat} {r : ℝ}

lemma Near.nonneg (h : Near G r) : 0 ≤ r := (abs_nonneg _).trans (h 0 0)

/-- The actual Euclidean operator bound, evaluated on an arbitrary vector. -/
theorem Near.operator_bound (h : Near G r) (v : Vec) :
    norm₂ ((G - minkowski4) *ᵥ v) ≤ 4 * r * norm₂ v := by
  let A := G - minkowski4
  have hr := h.nonneg
  refine le_of_sq_le_sq ?_ (mul_nonneg (by positivity) (norm₂_nonneg _))
  rw [mul_pow, norm₂_sq, norm₂_sq]
  have row (i : Fin 4) : (A *ᵥ v) i ^ 2 ≤ (4*r^2) * ∑ j, v j ^ 2 := by
    refine (Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (A i) v).trans
      (mul_le_mul_of_nonneg_right ?_ (Finset.sum_nonneg fun _ _ => sq_nonneg _))
    calc
      ∑ j, A i j ^ 2 ≤ ∑ _ : Fin 4, r ^ 2 := Finset.sum_le_sum fun j _ => by
        simpa only [sq_abs] using pow_le_pow_left₀ (abs_nonneg (A i j)) (h i j) 2
      _ = 4*r^2 := by simp
  refine (Finset.sum_le_sum (s := Finset.univ) (fun i _ => row i)).trans_eq ?_
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
  push_cast
  ring

/-- Flip the time coordinate. -/
def flipTime (v : Vec) : Vec := fun i => if i = 0 then -v i else v i

theorem flipTime_sq (v : Vec) : ∑ i, flipTime v i ^ 2 = norm₂ v ^ 2 := by
  rw [norm₂_sq]
  exact Finset.sum_congr rfl fun i _ => by by_cases h : i = 0 <;> simp [flipTime, h]

/-- A split estimate allowing arbitrarily large mixed entries. -/
structure BlockBound (G : Mat) (r : ℝ) : Prop where
  nonneg : 0 ≤ r
  time : G 0 0 ≤ -1 + r
  diag : ∀ i : Fin 4, i ≠ 0 → 1 - r ≤ G i i
  mixed : ∀ i j : Fin 4, i ≠ 0 → j ≠ 0 → i ≠ j → |G i j| ≤ r

theorem Near.blocks (h : Near G r) : BlockBound G r where
  nonneg := h.nonneg
  time := by
    have ht := (abs_le.mp (h 0 0)).2
    norm_num [minkowski4, minkowskiDiag] at ht
    linarith
  diag i hi := by
    have ht := (abs_le.mp (h i i)).1
    have he : minkowski4 i i = 1 := by fin_cases i <;> first | rfl | contradiction
    rw [he] at ht
    linarith
  mixed i j _ _ hij := by
    simpa [minkowski4, hij] using h i j

private lemma pair_lower {a x y : ℝ} (hr : 0 ≤ r) (ha : |a| ≤ r) :
    -(r * (x ^ 2 + y ^ 2)) ≤ 2 * (a * x * y) := by
  have h1 : 2 * (|x| * |y|) ≤ x ^ 2 + y ^ 2 := by
    nlinarith [sq_nonneg (|x| - |y|), sq_abs x, sq_abs y]
  have h2 : |a * x * y| ≤ r * (|x| * |y|) := by
    rw [abs_mul, abs_mul, mul_assoc]
    exact mul_le_mul_of_nonneg_right ha (by positivity)
  linarith [mul_le_mul_of_nonneg_left h1 hr, neg_le_abs (a * x * y)]

/-- Mixed time-space entries cancel by symmetry. -/
theorem BlockBound.signed (h : BlockBound G r) (hs : G.IsSymm) (v : Vec) :
    (1 - 3*r) * norm₂ v ^ 2 ≤ flipTime v ⬝ᵥ (G *ᵥ v) := by
  have hr := h.nonneg
  have hd (i : Fin 4) (hi : i ≠ 0) :=
    mul_le_mul_of_nonneg_right (h.diag i hi) (sq_nonneg (v i))
  have hp (i j : Fin 4) (hi : i ≠ 0) (hj : j ≠ 0) (hij : i ≠ j) :=
    pair_lower (x := v i) (y := v j) hr (h.mixed i j hi hj hij)
  rw [norm₂_sq]
  simp only [mulVec, dotProduct, Fin.sum_univ_four, flipTime, if_true, if_false,
    show (1 : Fin 4) ≠ 0 by decide, show (2 : Fin 4) ≠ 0 by decide,
    show (3 : Fin 4) ≠ 0 by decide, hs.apply 0 1, hs.apply 0 2, hs.apply 0 3,
    hs.apply 1 2, hs.apply 1 3, hs.apply 2 3]
  linarith only [mul_le_mul_of_nonneg_right h.time (sq_nonneg (v 0)),
    mul_nonneg hr (sq_nonneg (v 0)), hd 1 (by decide), hd 2 (by decide), hd 3 (by decide),
    hp 1 2 (by decide) (by decide) (by decide), hp 1 3 (by decide) (by decide) (by decide),
    hp 2 3 (by decide) (by decide) (by decide)]

theorem BlockBound.split (h : BlockBound G r) (hs : G.IsSymm) (hr : 3*r < 1) :
    Split G := by
  have pos (v : Vec) (hv : v ≠ 0) : 0 < flipTime v ⬝ᵥ (G *ᵥ v) :=
    lt_of_lt_of_le (mul_pos (sub_pos.mpr hr) (sq_pos_of_pos (norm₂_pos hv))) (h.signed hs v)
  constructor
  · intro v hv ht
    have he : flipTime v = -v := by
      funext i
      by_cases hi : i = 0
      · simp [flipTime, hi]
      · simp [flipTime, hi, ht i hi]
    simpa only [he, neg_dotProduct, neg_pos] using pos v hv
  · intro v hv hx
    have he : flipTime v = v := by
      funext i
      by_cases hi : i = 0 <;> simp [flipTime, hi, hx]
    simpa only [he] using pos v hv

/-- Coercivity holds even when mixed time-space entries are unbounded. -/
theorem BlockBound.lower (h : BlockBound G r) (hs : G.IsSymm) (v : Vec) :
    (1 - 3*r) * norm₂ v ≤ norm₂ (G *ᵥ v) := by
  by_cases hv : v = 0
  · simp [hv, norm₂]
  have ht := Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (flipTime v) (G *ᵥ v)
  rw [flipTime_sq, ← norm₂_sq, ← mul_pow] at ht
  have hc : flipTime v ⬝ᵥ (G *ᵥ v) ≤ norm₂ v * norm₂ (G *ᵥ v) :=
    le_of_sq_le_sq ht (mul_nonneg (norm₂_nonneg _) (norm₂_nonneg _))
  apply le_of_mul_le_mul_right _ (norm₂_pos hv)
  rw [mul_assoc, ← pow_two, mul_comm (norm₂ (G *ᵥ v))]
  exact (h.signed hs v).trans hc

/-- The whole straight segment has the same entry budget. -/
theorem Near.segment (h : Near G r) {s : ℝ} (hs : 0 ≤ s) (hs1 : s ≤ 1) :
    Near (minkowski4 + s • (G - minkowski4)) r := by
  intro i j
  rw [add_apply, smul_apply, smul_eq_mul, sub_apply, add_sub_cancel_left,
    abs_mul, abs_of_nonneg hs]
  exact (mul_le_of_le_one_left (abs_nonneg _) hs1).trans (h i j)

theorem Near.segment_lower (h : Near G r) (hg : G.IsSymm)
    {s : ℝ} (hs : 0 ≤ s) (hs1 : s ≤ 1) (v : Vec) :
    (1 - 3*r) * norm₂ v ≤ norm₂ ((minkowski4 + s • (G - minkowski4)) *ᵥ v) :=
  (h.segment hs hs1).blocks.lower
    (minkowski4_isSymm.add ((hg.sub minkowski4_isSymm).smul s)) v

end D0.Condensed.IncrementMetric
