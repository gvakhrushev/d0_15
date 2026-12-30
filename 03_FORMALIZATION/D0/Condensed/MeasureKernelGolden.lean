import D0.Condensed.MeasureKernelEquiv

/-!
# The two D0 golden operators on zero-mass measures

The residual cell participates in the estimate. Bounding the isolated
cells and then adding a new tail would give a factor four. The original
mass relation gives the exact factor two for both operators.
-/

noncomputable section

namespace D0.Condensed.MeasureKernel

open CategoryTheory SectionOperator

variable {p B : ℝ} {S T : LightProfinite.{0}}

def act (hp : 0 < p) (h1 : p ≤ 1) (F : Family p) (μ : Kernel p T) : Kernel p T :=
  pack hp h1 (F T (unpack μ))

theorem act_natural {hp : 0 < p} {h1 : p ≤ 1} {A : Coeff} {F : Family p}
    (h : IsExtension hp h1 A F) (g : S ⟶ T) (μ : Kernel p T) :
    act hp h1 F (μ.pullback g) = (act hp h1 F μ).pullback g := by
  rw [act, unpack_pullback, h.natural, pack_pullback]
  rfl

theorem act_add {hp : 0 < p} {h1 : p ≤ 1} {A : Coeff} {F : Family p}
    (h : IsExtension hp h1 A F) (μ ν : Kernel p T) :
    act hp h1 F (Kernel.add hp h1 μ ν) =
      Kernel.add hp h1 (act hp h1 F μ) (act hp h1 F ν) := by
  rw [act, unpack_add, h.map_add, pack_add]
  rfl

theorem act_smul {hp : 0 < p} {h1 : p ≤ 1} {A : Coeff} {F : Family p}
    (h : IsExtension hp h1 A F) (c : ℝ) (μ : Kernel p T) :
    act hp h1 F (Kernel.smul c μ) = Kernel.smul c (act hp h1 F μ) := by
  rw [act, unpack_smul, h.map_smul, pack_smul]
  rfl

theorem golden_inverse (hp : 0 < p) (h1 : p ≤ 1) (μ : Kernel p T) :
    act hp h1 (forward hp h1) (act hp h1 (backward hp h1) μ) = μ ∧
    act hp h1 (backward hp h1) (act hp h1 (forward hp h1) μ) = μ := by
  obtain ⟨hf, hg⟩ := SectionOperator.golden_inverse hp h1 (unpack μ)
  simp only [act, unpack_pack, hf, hg, pack_unpack, and_self]

private def blockCost (p : ℝ) (x y : ℕ → ℝ) (n : ℕ) : ℝ :=
  ((∑ k ∈ Finset.range n, |x k| ^ p) + ∑ k ∈ Finset.range n, |y k| ^ p) +
    |(∑ k ∈ Finset.range n, x k) + ∑ k ∈ Finset.range n, y k| ^ p

private theorem sum_blocks (z : ℕ → ℝ) (n : ℕ) :
    ∑ i ∈ Finset.range (2*n), z i =
      (∑ k ∈ Finset.range n, z (2*k)) + ∑ k ∈ Finset.range n, z (2*k+1) := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Nat.mul_succ, Finset.sum_range_succ, Finset.sum_range_succ _ (2*n), ih,
      Finset.sum_range_succ _ n, Finset.sum_range_succ _ n]
    ring

private theorem cost_even (μ : Kernel p T) (t : T) (n : ℕ) :
    cost p (μ.val.stage t (2*n)) =
      blockCost p (fun k => (unpack μ).toFun t (2*k))
        (fun k => (unpack μ).toFun t (2*k+1)) n := by
  have hcell (i : Fin (2*n)) : μ.val.cell (2*n) t i = (unpack μ).toFun t i :=
    (μ.val.restore_cell t _ i).symm
  simp only [cost, Tower.stage, μ.star_eq, abs_neg, hcell]
  rw [Fin.sum_univ_eq_sum_range (fun j => |(unpack μ).toFun t j| ^ p),
    Fin.sum_univ_eq_sum_range ((unpack μ).toFun t), sum_blocks, sum_blocks]
  rfl

private theorem block_bound (hp : 0 < p) (h1 : p ≤ 1) (x y : ℕ → ℝ) (n : ℕ) :
    blockCost p y (fun k => x k + y k) n ≤ 2 * blockCost p x y n ∧
    blockCost p (fun k => y k - x k) x n ≤ 2 * blockCost p x y n := by
  let s := Finset.range n
  let X := ∑ k ∈ s, x k
  let Y := ∑ k ∈ s, y k
  let a := ∑ k ∈ s, |x k| ^ p
  let b := ∑ k ∈ s, |y k| ^ p
  have hx : |X| ^ p ≤ a := abs_sum_rpow_le hp h1 _ _
  have hy : |Y| ^ p ≤ b := abs_sum_rpow_le hp h1 _ _
  have hr : 0 ≤ |X + Y| ^ p := Real.rpow_nonneg (abs_nonneg _) _
  have hplus : ∑ k ∈ s, |x k + y k| ^ p ≤ a + b := by
    unfold a b
    rw [← Finset.sum_add_distrib]
    exact Finset.sum_le_sum fun k _ => PLiquidSeq.abs_add_rpow_le hp h1 _ _
  have hminus : ∑ k ∈ s, |y k - x k| ^ p ≤ b + a := by
    unfold a b
    rw [← Finset.sum_add_distrib]
    apply Finset.sum_le_sum
    intro k _
    simpa only [sub_eq_add_neg, abs_neg] using PLiquidSeq.abs_add_rpow_le hp h1 (y k) (-x k)
  constructor
  · have he : |Y + (X + Y)| ^ p ≤ a + (|X + Y| ^ p + |X + Y| ^ p) := by
      rw [show Y + (X + Y) = -X + ((X + Y) + (X + Y)) by ring]
      apply (PLiquidSeq.abs_add_rpow_le hp h1 _ _).trans
      rw [abs_neg]
      exact add_le_add hx (PLiquidSeq.abs_add_rpow_le hp h1 _ _)
    unfold blockCost
    rw [Finset.sum_add_distrib]
    change b + (∑ k ∈ s, |x k + y k| ^ p) + |Y + (X + Y)| ^ p ≤ 2 * (a + b + |X + Y| ^ p)
    linarith only [he, hplus]
  · unfold blockCost
    rw [Finset.sum_sub_distrib, sub_add_cancel]
    change (∑ k ∈ s, |y k - x k| ^ p) + a + |Y| ^ p ≤ 2 * (a + b + |X + Y| ^ p)
    linarith only [hy, hr, hminus]

private theorem output_cost (hp : 0 < p) (h1 : p ≤ 1) (μ : Kernel p T) (t : T) (n : ℕ) :
    let x := fun k => (unpack μ).toFun t (2*k)
    let y := fun k => (unpack μ).toFun t (2*k+1)
    cost p ((act hp h1 (forward hp h1) μ).val.stage t (2*n)) =
      blockCost p y (fun k => x k + y k) n ∧
    cost p ((act hp h1 (backward hp h1) μ).val.stage t (2*n)) =
      blockCost p (fun k => y k - x k) x n := by
  intro x y
  have hf := (forward_spec hp h1).golden_pair (unpack μ) t
  have hg := (backward_spec hp h1).inverse_pair (unpack μ) t
  have hf₁ (k) : (forward hp h1 T (unpack μ)).toFun t (2*k) = y k :=
    congrArg Prod.fst (hf k)
  have hf₂ (k) : (forward hp h1 T (unpack μ)).toFun t (2*k+1) = x k + y k :=
    congrArg Prod.snd (hf k)
  have hg₁ (k) : (backward hp h1 T (unpack μ)).toFun t (2*k) = y k - x k :=
    congrArg Prod.fst (hg k)
  have hg₂ (k) : (backward hp h1 T (unpack μ)).toFun t (2*k+1) = x k :=
    congrArg Prod.snd (hg k)
  simp only [cost_even, act, unpack_pack, hf₁, hf₂, hg₁, hg₂, and_self]

/-- Same input level suffices for a complete collection of blocks.
Both costs include the tail cell. -/
theorem golden_even (hp : 0 < p) (h1 : p ≤ 1) (μ : Kernel p T) (t : T) (n : ℕ) :
    cost p ((act hp h1 (forward hp h1) μ).val.stage t (2*n)) ≤
        2 * cost p (μ.val.stage t (2*n)) ∧
    cost p ((act hp h1 (backward hp h1) μ).val.stage t (2*n)) ≤
        2 * cost p (μ.val.stage t (2*n)) := by
  obtain ⟨hf, hg⟩ := output_cost hp h1 μ t n
  rw [hf, hg, cost_even]
  exact block_bound hp h1 _ _ n

theorem Tower.cost_mono (hp : 0 < p) (h1 : p ≤ 1) (μ : Tower p T) (t : T) :
    Monotone (fun n => cost p (μ.stage t n)) := by
  apply monotone_nat_of_le_succ
  intro n
  have h := cost_coarsen hp h1 (μ.stage t (n+1))
  rw [μ.compatible] at h
  exact h

/-- For an odd length coarsen the output of the next complete block.
This estimate does not assert readout from the odd input prefix. -/
theorem golden_bound (hp : 0 < p) (h1 : p ≤ 1) (μ : Kernel p T) (t : T)
    (hb : ∀ n, cost p (μ.val.stage t n) ≤ B) (m : ℕ) :
    cost p ((act hp h1 (forward hp h1) μ).val.stage t m) ≤ 2*B ∧
    cost p ((act hp h1 (backward hp h1) μ).val.stage t m) ≤ 2*B := by
  let n := (m+1)/2
  have hm : m ≤ 2*n := by unfold n; omega
  have h := mul_le_mul_of_nonneg_left (hb (2*n)) (by norm_num : (0 : ℝ) ≤ 2)
  obtain ⟨hf, hg⟩ := golden_even hp h1 μ t n
  exact ⟨(Tower.cost_mono hp h1 _ t hm).trans (hf.trans h),
    (Tower.cost_mono hp h1 _ t hm).trans (hg.trans h)⟩

/-- One input realizes the factor two in both directions.
Its first four isolated masses are (-1, 0, 0, 1). -/
def witness (hp : 0 < p) (h1 : p ≤ 1) : Kernel p pt :=
  pack hp h1 (LightLiquidSection.add hp h1 (basis hp 3)
    (LightLiquidSection.smul (-1) (basis hp 0)))

theorem golden_sharp (hp : 0 < p) (h1 : p ≤ 1) :
    let μ := witness hp h1
    (∀ n, cost p (μ.val.stage () n) ≤ 2) ∧
    cost p (μ.val.stage () 4) = 2 ∧
    cost p ((act hp h1 (forward hp h1) μ).val.stage () 4) = 4 ∧
    cost p ((act hp h1 (backward hp h1) μ).val.stage () 4) = 4 := by
  intro μ
  have hx (k : ℕ) : (unpack μ).toFun () (2*k) = if k = 0 then -1 else 0 := by
    change unitVec 3 (2*k) + -1 * unitVec 0 (2*k) = _
    by_cases h : k = 0
    · subst k
      norm_num [unitVec]
    · simp [unitVec, show 2*k ≠ 3 by omega, show 2*k ≠ 0 by omega, h]
  have hy (k : ℕ) : (unpack μ).toFun () (2*k+1) = if k = 1 then 1 else 0 := by
    change unitVec 3 (2*k+1) + -1 * unitVec 0 (2*k+1) = _
    by_cases h : k = 1
    · subst k
      norm_num [unitVec]
    · simp [unitVec, show 2*k+1 ≠ 3 by omega, h]
  have he (n : ℕ) (hn : 2 ≤ n) : cost p (μ.val.stage () (2*n)) = 2 := by
    rw [cost_even]
    simp only [blockCost, hx, hy]
    norm_num [apply_ite (fun a : ℝ => |a| ^ p), Real.zero_rpow hp.ne',
      show 0 < n by omega, show 1 < n by omega]
  refine ⟨fun m => ?_, he 2 le_rfl, ?_⟩
  · exact (Tower.cost_mono hp h1 μ.val () (show m ≤ 2*(m+2) by omega)).trans_eq
      (he (m+2) (by omega))
  · obtain ⟨hf, hg⟩ := output_cost hp h1 μ () 2
    rw [show (4 : ℕ) = 2*2 from rfl, hf, hg]
    simp only [blockCost, hx, hy]
    norm_num [Finset.sum_range_succ, Real.zero_rpow hp.ne']

end D0.Condensed.MeasureKernel
