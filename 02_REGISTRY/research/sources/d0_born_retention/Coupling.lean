import Joint

/-! A common part and a residual on each side give four adverse joint laws. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

variable {H : Type} {D : Device Addr H} {h g : H} {w u v : Dist} {θ : ℝ}

/-- Remove at most half the total probability from both laws.
The remaining masses can then mask the removed part on opposite sides. -/
theorem extract_part (D : Device Addr H) (h g : H) :
    ∃ w : Dist, (∀ i, 0 ≤ w i ∧ w i ≤ D.out h i ∧ w i ≤ D.out g i) ∧
      ∑ i, w i = min (shared D h g) (1/2) := by
  let m (i : Addr) := min (D.out h i) (D.out g i)
  have pos (i : Addr) : 0 ≤ m i := le_min (D.prob h i).1 (D.prob g i).1
  by_cases a : shared D h g ≤ 1/2
  · exact ⟨m,fun i => ⟨pos i,min_le_left _ _,min_le_right _ _⟩,(min_eq_left a).symm⟩
  have z : 0 < shared D h g := by linarith
  let c := (1/2) / shared D h g
  have cp : 0 ≤ c := by unfold c; positivity
  have cu : c ≤ 1 := (div_le_iff₀ z).mpr (by linarith)
  refine ⟨fun i => c * m i,fun i => ?_,?_⟩
  · have sub := mul_le_of_le_one_left (pos i) cu
    exact ⟨mul_nonneg cp (pos i),sub.trans (min_le_left _ _),sub.trans (min_le_right _ _)⟩
  rw [← mul_sum,min_eq_right (le_of_not_ge a)]
  exact div_mul_cancel₀ (1/2) z.ne'

structure Remainder (x w u : Dist) (θ : ℝ) : Prop where
  pos : ∀ i, 0 ≤ u i
  total : ∑ i, u i = 1
  assemble : ∀ i, w i + (1-θ)*u i = x i

theorem decompose (h : H) (small : θ ≤ 1/2) (total : ∑ i, w i = θ)
    (sub : ∀ i, w i ≤ D.out h i) : ∃ u, Remainder (D.out h) w u θ := by
  have z : 0 < 1-θ := by linarith
  refine ⟨fun i => (D.out h i - w i)/(1-θ),
    fun i => div_nonneg (sub_nonneg.mpr (sub i)) z.le,?_,?_⟩
  · rw [← sum_div,sum_sub_distrib,D.one,total,div_self z.ne']
  intro i
  rw [mul_div_cancel₀ _ z.ne']
  ring

def hide (w u v : Dist) (θ : ℝ) : Table :=
  fun i j => w i*v j + u i*w j + (1-2*θ)*u i*v j

theorem hide_marginals {a b : Dist} (small : θ ≤ 1/2) (pos : ∀ i, 0 ≤ w i)
    (total : ∑ i, w i = θ) (l : Remainder a w u θ) (r : Remainder b w v θ) :
    Matches a b (hide w u v θ) := by
  have c : 0 ≤ 1-2*θ := by linarith
  constructor
  · exact fun i j => add_nonneg
      (add_nonneg (mul_nonneg (pos i) (r.pos j)) (mul_nonneg (l.pos i) (pos j)))
      (mul_nonneg (mul_nonneg c (l.pos i)) (r.pos j))
  · intro i
    unfold hide
    rw [sum_add_distrib,sum_add_distrib,← mul_sum,← mul_sum,← mul_sum,r.total,total]
    linarith [l.assemble i]
  intro j
  unfold hide
  rw [sum_add_distrib,sum_add_distrib,← sum_mul,← sum_mul,← sum_mul,← mul_sum,total,l.total]
  linarith [r.assemble j]

theorem hidden_cost {a b : Dist} (small : θ ≤ 1/2) (total : ∑ i, w i = θ)
    (l : Remainder a w u θ) (r : Remainder b w v θ) (f : Test) :
    4*θ ≤ loss (hide w u u θ) f false + loss (hide w u v θ) f true +
      loss (hide w v u θ) f true + loss (hide w v v θ) f false := by
  have c : 0 ≤ 1-2*θ := by linarith
  have value : ∑ i, ∑ j, (w i * (u j + v j) + (u i + v i) * w j) = 4*θ := by
    simp_rw [sum_add_distrib,← mul_sum]
    rw [sum_add_distrib,l.total,r.total,total,← sum_mul,← sum_mul,sum_add_distrib,
      l.total,r.total,total]
    ring
  rw [← value]
  unfold loss
  simp only [← sum_add_distrib]
  refine sum_le_sum fun i _ => sum_le_sum fun j _ => ?_
  unfold hide
  cases f i j
  · simp only [Bool.false_eq_true,↓reduceIte]
    linarith [mul_nonneg (mul_nonneg c (l.pos i)) (r.pos j),
      mul_nonneg (mul_nonneg c (r.pos i)) (l.pos j)]
  simp only [Bool.true_eq_false,↓reduceIte]
  linarith [mul_nonneg (mul_nonneg c (l.pos i)) (l.pos j),
    mul_nonneg (mul_nonneg c (r.pos i)) (r.pos j)]

end D0Audit.Splitter.Board.Retention
