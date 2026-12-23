import Sorted

/-! Sparse physical challenges, full mathematical covectors. The sampled
set can miss either sign and all but one copy at every issue. Consistency
in the unscaled raw coordinate, including the 1/h on K, is essential. -/
namespace D0.Independent
open Filter Topology D0.GRFinish
noncomputable section

namespace Price
variable {s : Stage} (p : Price s)

theorem paid_bound (eps old : ℝ) (row : ∀ i, |p.x i| ≤ eps)
    (history : ‖p.history‖ ≤ s.gain * old) :
    ‖s.normalized‖ ≤ old + p.size * eps := by
  have hg := p.positive
  have hw : 0 < p.weight := div_pos p.volume p.copies
  rw [p.expand]
  apply (norm_add_le _ _).trans
  apply add_le_add
  · rw [norm_smul,Real.norm_eq_abs,abs_of_pos (inv_pos.mpr hg)]
    exact (inv_mul_le_iff₀ hg).mpr history
  · apply (norm_sum_le _ _).trans
    rw [size,Finset.sum_mul]
    refine Finset.sum_le_sum fun i _ => ?_
    rw [norm_smul, Real.norm_eq_abs,abs_mul,abs_neg,abs_of_pos hw, mul_right_comm]
    exact mul_le_mul_of_nonneg_left (row i) (mul_nonneg hw.le (norm_nonneg _))

end Price

variable {F : Family} {d : Record F} {t : F.Tape}

/-- Z is the disjoint union of 74 copies of the interior (links at their
midpoints). An open basis can be enumerated using rational subboxes.
The displayed estimate is (Ск67), derived from finite regularity checks. -/
structure Track (d : Record F) (t : F.Tape) where
  Z : Type
  [top : TopologicalSpace Z]
  box : ℕ → Set Z
  inside : ∀ U : Set Z, IsOpen U → U.Nonempty → ∃ k, (box k).Nonempty ∧ box k ⊆ U
  value : Z → ℝ
  smooth : Continuous value
  place : ∀ n, (d.stage t n).I → Z
  unit : ∀ n, (d.stage t n).I → ℝ
  positive : ∀ n i, 0 < unit n i
  bounded : ∀ n i, unit n i ≤ 1
  err : ℕ → ℝ
  tends : Tendsto err atTop (𝓝 0)
  consistent : ∀ n i, |(d.stage t n).x i - value (place n i) / unit n i| ≤ err n
  small : Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) *
    (d.old t n + (d.stage t n).size * err n)) atTop (𝓝 0)

attribute [instance] Track.top

namespace Track
variable (c : Track d t)

abbrev Choice (d : Record F) (t : F.Tape) := ∀ n, (d.stage t n).I

def covers (pick : Choice d t) (passed : ℕ → Prop) :=
  ∀ k, ∃ᶠ n in atTop, c.place n (pick n) ∈ c.box k ∧ passed n

theorem tested_value (n : ℕ) (i : (d.stage t n).I) :
    |c.value (c.place n i)| ≤ c.unit n i * |(d.stage t n).x i| + c.err n := by
  have pos := c.positive n i
  have eq := c.consistent n i
  have nonneg := (abs_nonneg _).trans eq
  have b := (mul_le_mul_of_nonneg_left eq pos.le).trans
    (mul_le_of_le_one_left nonneg (c.bounded n i))
  rw [← abs_of_pos pos,← abs_mul,abs_of_pos pos,mul_sub,mul_div_cancel₀ _ pos.ne'] at b
  rw [← abs_of_pos pos,← abs_mul]
  rw [← sub_le_iff_le_add']
  apply (abs_sub_abs_le_abs_sub _ _).trans
  rw [abs_sub_comm]
  exact b

theorem vanishes (budget : ℕ → ℝ) (vanish : Tendsto budget atTop (𝓝 0))
    (visits : ∀ k, ∃ᶠ n in atTop, ∃ i, c.place n i ∈ c.box k ∧
      c.unit n i * |(d.stage t n).x i| ≤ budget n) :
    ∀ z, c.value z = 0 := by
  intro z
  by_contra ne
  let r := |c.value z|/2
  have pos : 0 < r := half_pos (abs_pos.mpr ne)
  let U := {w | r < |c.value w|}
  have op : IsOpen U := isOpen_lt continuous_const c.smooth.abs
  have here : z ∈ U := half_lt_self (abs_pos.mpr ne)
  obtain ⟨k,_,sub⟩ := c.inside U op ⟨z,here⟩
  have sum : Tendsto (fun n => budget n + c.err n) atTop (𝓝 0) := by
    simpa using vanish.add c.tends
  obtain ⟨n,⟨i,atbox,ok⟩,late⟩ :=
    ((visits k).and_eventually (sum.eventually (gt_mem_nhds pos))).exists
  have bad : r < |c.value (c.place n i)| := sub atbox
  exact (not_lt_of_ge (le_trans (c.tested_value n i)
    ((add_le_add_left ok (c.err n)).trans late.le))) bad

theorem zero (pick : Choice d t) (passed : ℕ → Prop) (cover : c.covers pick passed)
    (budget : ℕ → ℝ) (vanish : Tendsto budget atTop (𝓝 0))
    (test : ∀ n, passed n →
      c.unit n (pick n) * |(d.stage t n).x (pick n)| ≤ budget n) :
    ∀ z, c.value z = 0 := by
  apply c.vanishes budget vanish
  intro k
  exact (cover k).mono fun n h => ⟨pick n, h.1, test n h.2⟩

theorem paid (z : ∀ w, c.value w = 0) : F.stationary t := by
  unfold Family.stationary Family.small
  refine squeeze_zero (fun _ => by positivity)
    (fun n => mul_le_mul_of_nonneg_left ?_ (by positivity)) c.small
  apply (d.stage t n).paid_bound _ _ _ (d.archive t n)
  intro i
  simpa [z] using c.consistent n i

/-- One actual order, one predetermined rank, one m, one old letter,
one probe and one side at each tested issue. A test need not exist at
every issue. A bad choice cannot be repaired by a second pass. -/
structure Run (c : Track d t) where
  pick : Choice d t
  a : ∀ n, Probe ((d.stage t n).x (pick n))
  order : ∀ n, Order (a n).q
  sorted : ∀ n, (a n).sorted (order n)
  i : ∀ n, Fin (a n).q.size
  addr : ∀ n, (i n).val = (a n).anchor
  m : ℕ → Bool
  old : ℕ → Bool
  resolution : Tendsto (fun n => c.unit n (pick n)*(a n).τ) atTop (𝓝 0)

namespace Run
variable {c : Track d t} (s : Run c)

def pass (n : ℕ) :=
  (s.a n).challenge (s.order n) (s.i n) (s.m n) (s.old n) false ≠
  (s.a n).challenge (s.order n) (s.i n) (s.m n) (s.old n) true

theorem bound (n : ℕ) : s.pass n ↔ |(d.stage t n).x (s.pick n)| ≤ (s.a n).τ :=
  (s.a n).tested (s.order n) (s.sorted n) _ (s.addr n) _ _

theorem stationary (h : c.covers s.pick s.pass) : F.stationary t := by
  apply c.paid
  apply c.zero s.pick s.pass h _ s.resolution
  intro n ok
  exact mul_le_mul_of_nonneg_left ((s.bound n).mp ok) (c.positive _ _).le

end Run
end Track

end
end D0.Independent
