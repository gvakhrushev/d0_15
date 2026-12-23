import Cofinal

/-! A full finite receiver including private records, the time and
any copies. Row overlap is measured AFTER including this information.
The optimal retained contrast requires only two inputs at each cut. -/
namespace D0.Independent.Cut
open scoped Classical BigOperators
open Guess
noncomputable section

variable {X Y Z : Type} [Fintype X] [Fintype Y] [Fintype Z]
  [Nonempty X] [Nonempty Y] [Nonempty Z]

def span (f : X → ℝ) :=
  (Finset.univ.image f).max' (Finset.univ_nonempty.image f) -
  (Finset.univ.image f).min' (Finset.univ_nonempty.image f)

theorem reaches (f : X → ℝ) : ∃ x y, span f = f x - f y := by
  obtain ⟨x,_,u⟩ := Finset.mem_image.mp (Finset.max'_mem _ (Finset.univ_nonempty.image f))
  obtain ⟨y,_,v⟩ := Finset.mem_image.mp (Finset.min'_mem _ (Finset.univ_nonempty.image f))
  exact ⟨x,y,by rw [u,v]; rfl⟩

theorem gap (f : X → ℝ) (x y : X) : f x - f y ≤ span f := by
  apply sub_le_sub
  · exact Finset.le_max' _ _ (Finset.mem_image_of_mem _ (Finset.mem_univ x))
  exact Finset.min'_le _ _ (Finset.mem_image_of_mem _ (Finset.mem_univ y))

theorem positive (f : X → ℝ) : 0 ≤ span f := by
  obtain ⟨x⟩ := ‹Nonempty X›
  simpa using gap f x x

variable (A : Law X Y)

def view (f : Y → ℝ) (x : X) := ∑ y, A.p x y * f y
def overlap (x x' : X) := ∑ y, min (A.p x y) (A.p x' y)

omit [Fintype X] [Nonempty X] [Nonempty Y] in
theorem mass (x x' : X) : 0 ≤ overlap A x x' ∧ overlap A x x' ≤ 1 := by
  refine ⟨Finset.sum_nonneg (fun y _ => le_min (A.pos x y) (A.pos x' y)),?_⟩
  exact (Finset.sum_le_sum fun _ _ => min_le_left _ _).trans_eq (A.unit x)

omit [Fintype X] [Nonempty X] in
theorem rows (x x' : X) (f : Y → ℝ) :
    view A f x - view A f x' ≤ (1-overlap A x x') * span f := by
  obtain ⟨a,b,s⟩ := reaches f
  have h (y : Y) : A.p x y*f y - A.p x' y*f y ≤
      A.p x y*f a - A.p x' y*f b - min (A.p x y) (A.p x' y)*span f := by
    have u := gap f y b
    have v := gap f a y
    rw [s] at u v ⊢
    rcases le_total (A.p x y) (A.p x' y) with l|l
    · rw [min_eq_left l]
      nlinarith only [mul_nonneg (sub_nonneg.mpr l) (show 0 ≤ f y-f b by linarith only [v])]
    rw [min_eq_right l]
    nlinarith only [mul_nonneg (sub_nonneg.mpr l) (show 0 ≤ f a-f y by linarith only [u])]
  have d := Finset.sum_le_sum (s := Finset.univ) (fun y _ => h y)
  simp only [Finset.sum_sub_distrib,← Finset.sum_mul,A.unit,one_mul] at d
  unfold view overlap
  rw [sub_mul,one_mul]
  rw [← s] at d
  exact d

def loss := (Finset.univ.image (fun i : X × X => overlap A i.1 i.2)).min'
  (Finset.univ_nonempty.image _)

omit [Nonempty Y] in
theorem least (x x' : X) : loss A ≤ overlap A x x' :=
  Finset.min'_le _ _ (Finset.mem_image_of_mem (fun i : X × X => overlap A i.1 i.2)
    (Finset.mem_univ (x,x')))

omit [Nonempty Y] in
theorem best : ∃ x x', overlap A x x' = loss A := by
  obtain ⟨⟨x,x'⟩,_,h⟩ := Finset.mem_image.mp (Finset.min'_mem _
    (Finset.univ_nonempty.image (fun i : X × X => overlap A i.1 i.2)))
  exact ⟨x,x',h⟩

omit [Nonempty Y] in
theorem limits : 0 ≤ loss A ∧ loss A ≤ 1 := by
  obtain ⟨x,x',h⟩ := best A
  exact h ▸ mass A x x'

theorem contract (f : Y → ℝ) : span (view A f) ≤ (1-loss A)*span f := by
  obtain ⟨x,x',w⟩ := reaches (view A f)
  rw [w]
  exact (rows A x x' f).trans (mul_le_mul_of_nonneg_right
    (sub_le_sub_left (least A x x') _) (positive f))

theorem ordinary (f : Y → ℝ) : span (view A f) ≤ span f :=
  (contract A f).trans (mul_le_of_le_one_left (positive f) (sub_le_self _ (limits A).1))

def choose (g : Y → Z) : Law Y Z where
  p y z := if g y = z then 1 else 0
  pos _ _ := by split <;> norm_num
  unit y := by simp

omit [Fintype Y] [Nonempty Y] [Nonempty Z] in
theorem evaluate (g : Y → Z) (f : Z → ℝ) : view (choose g) f = f ∘ g := by
  ext
  simp [view,choose,ite_mul]

theorem achieve (f : Z → ℝ) :
    ∃ g : Y → Z, span (view A (view (choose g) f)) = (1-loss A)*span f := by
  obtain ⟨x,x',v⟩ := best A
  obtain ⟨a,b,k⟩ := reaches f
  let g : Y → Z := fun y => if A.p x' y ≤ A.p x y then a else b
  have single (y : Y) : A.p x y*f (g y) - A.p x' y*f (g y) =
      A.p x y*f a - A.p x' y*f b - min (A.p x y) (A.p x' y)*span f := by
    rw [k]
    unfold g
    split
    · rename_i h
      rw [min_eq_right h]
      ring
    rename_i h
    rw [min_eq_left (le_of_not_ge h)]
    ring
  have q := Finset.sum_congr (s₁ := Finset.univ) rfl (fun y _ => single y)
  simp only [Finset.sum_sub_distrib,← Finset.sum_mul,A.unit,one_mul,← k] at q
  refine ⟨g,le_antisymm ((contract _ _).trans
    (mul_le_mul_of_nonneg_left (ordinary _ _) (sub_nonneg.mpr (limits _).2))) ?_⟩
  rw [evaluate]
  refine le_trans (le_of_eq ?_) (gap _ x x')
  unfold view
  rw [← v,overlap,sub_mul,one_mul]
  exact q.symm

end
end D0.Independent.Cut
