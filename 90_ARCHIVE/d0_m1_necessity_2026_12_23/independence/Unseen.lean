import Rebind

/-! All public ranks are retained. The presentation of the occupied
letters is undone before the answer, with its setting outside the
receiver until after the verdict. This last condition matters. -/
namespace D0.Independent.Cut
open Guess Sweep
open scoped Classical BigOperators
noncomputable section

variable {I R : Type} [Fintype I] [Fintype R] [Nonempty R]

def prob (d x y z : Tail I) : ℝ :=
  ((if x = y then (1:ℝ) else 0) + (if x+aimed d z = y then 1 else 0))/2

theorem nonneg (d x y z : Tail I) : 0 ≤ prob d x y z := by
  unfold prob
  split <;> split <;> norm_num

def hidden (d : Tail I) : Law (Tail I) (Tail I) where
  p x y := 𝔼 z, prob d x y z
  pos x y := Finset.le_expect Finset.univ_nonempty (fun z _ => nonneg d x y z)
  unit x := by
    rw [← Finset.expect_sum_comm]
    have u (z) : ∑ y, prob d x y z = 1 := by
      unfold prob
      rw [← Finset.sum_div, Finset.sum_add_distrib]
      simp
    simp_rw [u,Fintype.expect_const]

theorem room {d : Tail I} (h : d ≠ 0) (x y : Tail I) :
    (1/2:ℝ) / Fintype.card (Tail I) ≤ (hidden d).p x y := by
  change _ ≤ 𝔼 z, prob d x y z
  rw [Finset.expect_eq_sum_div_card,Finset.card_univ]
  apply div_le_div_of_nonneg_right _ (by positivity)
  refine le_trans ?_ (Finset.single_le_sum (f := prob d x y)
    (fun z _ => nonneg d x y z) (Finset.mem_univ (x+y)))
  by_cases k : x = y
  · unfold prob
    rw [if_pos k]
    split <;> norm_num
  have r : x + aimed d (x+y) = y := by
    rw [aimed,if_neg h,if_neg (mt (zero_iff x y).mp k),← add_assoc,double,zero_add]
  rw [prob,if_neg k,if_pos r,zero_add]

theorem common {d : Tail I} (h : d ≠ 0) (x x' : Tail I) :
    1/2 ≤ overlap (hidden d) x x' := by
  have w := Finset.sum_le_sum (s := Finset.univ)
    (fun y _ => le_min (room h x y) (room h x' y))
  refine le_trans (le_of_eq ?_) w
  rw [Finset.sum_const,Finset.card_univ,nsmul_eq_mul]
  field_simp

theorem clear {x x' : Tail I} (u : x ≠ x') :
    overlap (hidden 0) x x' = 0 := by
  refine Finset.sum_eq_zero fun y _ => ?_
  change min (𝔼 z, prob 0 x y z) (𝔼 z, prob 0 x' y z) = 0
  by_cases k : x = y
  · subst y
    simp [prob,aimed,Ne.symm u]
  by_cases j : x' = y
  · simp [prob,aimed,k,j]
  simp [prob,aimed,k,j]

def ranked (d : R → Tail I) : Law (Tail I) (R × Tail I) where
  p x y := (hidden (d y.1)).p x y.2 / Fintype.card R
  pos x y := div_nonneg ((hidden _).pos _ _) (by positivity)
  unit x := by
    rw [Fintype.sum_prod_type]
    simp_rw [← Finset.sum_div,Law.unit]
    rw [Finset.sum_const,Finset.card_univ,nsmul_eq_mul]
    field_simp

theorem rank_law (d : R → Tail I) (x x' : Tail I) :
    overlap (ranked d) x x' = 𝔼 r, overlap (hidden (d r)) x x' := by
  simp only [overlap,ranked,Fintype.sum_prod_type,min_div_div_right (Nat.cast_nonneg _),
    ← Finset.sum_div,Finset.expect_eq_sum_div_card,Finset.card_univ]

theorem lower (d : R → Tail I) :
    (1 - (𝔼 r, if d r = 0 then (1:ℝ) else 0))/2 ≤ loss (ranked d) := by
  obtain ⟨x,x',w⟩ := best (ranked d)
  rw [← w,rank_law]
  have k (r) : (1-(if d r = 0 then (1:ℝ) else 0))/2 ≤ overlap (hidden (d r)) x x' := by
    split
    · simpa using (mass (hidden (d r)) x x').1
    rename_i h
    rw [sub_zero]
    exact common h x x'
  simpa only [← Finset.expect_div,Finset.expect_sub_distrib,Fintype.expect_const] using
    (Finset.expect_le_expect (s := Finset.univ) (fun i _ => k i))

theorem higher [Nonempty I] (d : R → Tail I) :
    loss (ranked d) ≤ 1 - (𝔼 r, if d r = 0 then (1:ℝ) else 0) := by
  apply le_trans (least (ranked d) 0 1)
  rw [rank_law]
  have k (r) : overlap (hidden (d r)) 0 1 ≤ 1-(if d r = 0 then (1:ℝ) else 0) := by
    split
    · rename_i h
      rw [h,clear zero_ne_one,sub_self]
    simpa using (mass (hidden (d r)) 0 1).2
  simpa only [Finset.expect_sub_distrib,Fintype.expect_const] using
    (Finset.expect_le_expect (s := Finset.univ) (fun i _ => k i))

end
end D0.Independent.Cut
