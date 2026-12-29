import D0.Condensed.SectionProbe
import Mathlib.Analysis.SpecialFunctions.Pow.Continuity

/-!
# Matrix criterion on coordinatewise continuous families

All estimates are first made on finite cuts. A vanishing row times
the uniform ℓ¹ bound controls the *output* tail for that row.
No uniform tail hypothesis on the input sections is used.
-/

noncomputable section

namespace D0.Condensed

open Filter Topology LightLiquidSection

namespace SectionOperator

variable {p B C : ℝ} {A : Coeff} {F : Family p} {T : LightProfinite.{0}}
variable {hp : 0 < p} {h1 : p ≤ 1}

/-- Finite p-subadditivity, also used for the extra cell of a measure. -/
theorem abs_sum_rpow_le (hp : 0 < p) (h1 : p ≤ 1) {ι : Type*}
    (s : Finset ι) (v : ι → ℝ) : |∑ i ∈ s, v i| ^ p ≤ ∑ i ∈ s, |v i| ^ p := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [Real.zero_rpow hp.ne']
  | @insert a s ha ih =>
    rw [Finset.sum_insert ha, Finset.sum_insert ha]
    exact (PLiquidSeq.abs_add_rpow_le hp h1 _ _).trans (add_le_add le_rfl ih)

theorem Bound.sum_abs_le {v : ℕ → ℝ} (hb : Bound p B v) (hp : 0 < p) (h1 : p ≤ 1)
    (n : ℕ) : ∑ j ∈ Finset.range n, |v j| ≤ B ^ p⁻¹ := by
  have h := abs_sum_rpow_le hp h1 (Finset.range n) (fun j => |v j|)
  have hn := Finset.sum_nonneg (s := Finset.range n) (fun j _ => abs_nonneg (v j))
  simp only [abs_of_nonneg hn, abs_abs] at h
  have hr := Real.rpow_le_rpow (Real.rpow_nonneg hn p) (h.trans (hb n)) (inv_pos.mpr hp).le
  rwa [Real.rpow_rpow_inv hn hp.ne'] at hr

theorem Bound.absolute {v : ℕ → ℝ} (hb : Bound p B v) (hp : 0 < p) (h1 : p ≤ 1) :
    Summable (fun j => |v j|) ∧ (∑' j, |v j|) ≤ B ^ p⁻¹ :=
  ⟨summable_of_sum_range_le (fun _ => abs_nonneg _) (hb.sum_abs_le hp h1),
    Real.tsum_le_of_sum_range_le (fun _ => abs_nonneg _) (hb.sum_abs_le hp h1)⟩

/-- Summability is established separately, so a divergent series cannot
be mistaken for the zero map by the default convention for `tsum`. -/
theorem row_hasSum {a v : ℕ → ℝ} (hp : 0 < p) (h1 : p ≤ 1)
    (ha : Tendsto a atTop (𝓝 0)) (hv : Bound p B v) :
    HasSum (fun j => a j * v j) (∑' j, a j * v j) := by
  obtain ⟨M, hM⟩ := ha.abs.bddAbove_range
  refine (Summable.of_norm_bounded ((hv.absolute hp h1).1.mul_left M) ?_).hasSum
  intro j
  rw [Real.norm_eq_abs, abs_mul]
  exact mul_le_mul_of_nonneg_right (hM (Set.mem_range_self j)) (abs_nonneg _)

/-- A tail bound that can be used with any modulus of row decay. -/
theorem row_error {a v : ℕ → ℝ} (hp : 0 < p) (h1 : p ≤ 1)
    (ha : Tendsto a atTop (𝓝 0)) (hv : Bound p B v) {n : ℕ} {d : ℝ}
    (hd : 0 ≤ d) (h : ∀ j ≥ n, |a j| ≤ d) :
    |(∑' j, a j * v j) - ∑ j ∈ Finset.range n, a j * v j| ≤ d * B ^ p⁻¹ := by
  have ht := (row_hasSum hp h1 ha hv).tendsto_sum_nat
  refine le_of_tendsto (ht.sub_const _).abs ?_
  filter_upwards [eventually_ge_atTop n] with m hm
  obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le hm
  rw [Finset.sum_range_add, add_sub_cancel_left]
  calc
    _ ≤ ∑ j ∈ Finset.range k, |a (n+j) * v (n+j)| := Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ j ∈ Finset.range k, d * |v (n+j)| := by
      apply Finset.sum_le_sum
      intro j _
      rw [abs_mul]
      exact mul_le_mul_of_nonneg_right (h _ (Nat.le_add_right _ _)) (abs_nonneg _)
    _ ≤ d * B ^ p⁻¹ := by
      rw [← Finset.mul_sum]
      apply mul_le_mul_of_nonneg_left _ hd
      have hsum := hv.sum_abs_le hp h1 (n+k)
      rw [Finset.sum_range_add] at hsum
      exact (le_add_of_nonneg_left (Finset.sum_nonneg fun j _ => abs_nonneg (v j))).trans hsum

/-- Convergence on a whole probe, one output coordinate at a time. -/
theorem row_uniform {a : ℕ → ℝ} (hp : 0 < p) (h1 : p ≤ 1)
    (ha : Tendsto a atTop (𝓝 0)) (x : LightLiquidSection p T) :
    TendstoUniformly (fun n t => ∑ j ∈ Finset.range n, a j * x.toFun t j)
      (fun t => ∑' j, a j * x.toFun t j) atTop := by
  obtain ⟨B, hB, hb⟩ := x.exists_uniform_bound
  apply Metric.tendstoUniformly_iff.mpr
  intro ε hε
  have hd : 0 < ε / (B ^ p⁻¹ + 1) := by positivity
  obtain ⟨n, hn⟩ := eventually_atTop.1 (Metric.tendsto_nhds.mp ha _ hd)
  filter_upwards [eventually_ge_atTop n] with m hm
  intro t
  rw [Real.dist_eq]
  refine (row_error hp h1 ha (hb t) hd.le (fun j hj => ?_)).trans_lt ?_
  · simpa only [Real.dist_eq, sub_zero] using (hn j (hm.trans hj)).le
  · have he := div_mul_cancel₀ ε (show B ^ p⁻¹ + 1 ≠ 0 by positivity)
    nlinarith

/-- Finite double-sum estimate before taking any limit. -/
theorem finite_bound {v : ℕ → ℝ} (hp : 0 < p) (h1 : p ≤ 1)
    (hc : 0 ≤ C) (hcol : Columns p C A) (hv : Bound p B v) (m n : ℕ) :
    ∑ i ∈ Finset.range m, |∑ j ∈ Finset.range n, A i j * v j| ^ p ≤ C * B := by
  calc
    _ ≤ ∑ i ∈ Finset.range m, ∑ j ∈ Finset.range n, |A i j * v j| ^ p :=
      Finset.sum_le_sum fun i _ => abs_sum_rpow_le hp h1 _ _
    _ = ∑ j ∈ Finset.range n, (∑ i ∈ Finset.range m, |A i j| ^ p) * |v j| ^ p := by
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl
      intro j _
      rw [Finset.sum_mul]
      apply Finset.sum_congr rfl
      intro i _
      rw [abs_mul, Real.mul_rpow (abs_nonneg _) (abs_nonneg _)]
    _ ≤ ∑ j ∈ Finset.range n, C * |v j| ^ p :=
      Finset.sum_le_sum fun j _ =>
        mul_le_mul_of_nonneg_right (hcol j m) (Real.rpow_nonneg (abs_nonneg _) _)
    _ ≤ C * B := by
      rw [← Finset.mul_sum]
      exact mul_le_mul_of_nonneg_left (hv n) hc

/-- Only a finite number of output limits is needed for each cut. -/
theorem limit_bound {v w : ℕ → ℝ} (hp : 0 < p) (h1 : p ≤ 1)
    (hc : 0 ≤ C) (hcol : Columns p C A) (hv : Bound p B v)
    (hw : ∀ i, Tendsto (fun n => ∑ j ∈ Finset.range n, A i j * v j) atTop (𝓝 (w i))) :
    Bound p (C * B) w := by
  intro m
  refine le_of_tendsto (tendsto_finsetSum (Finset.range m)
    (fun i _ => (hw i).abs.rpow_const (p := p) (.inr hp.le))) ?_
  exact Eventually.of_forall fun n => finite_bound hp h1 hc hcol hv m n

/-- Every admissible matrix acts on the original sections. The witnesses
of bounds enter proofs only. -/
def Admissible.lift (h : Admissible p A) (hp : 0 < p) (h1 : p ≤ 1) : Family p :=
  fun T x => {
    toFun := fun t i => ∑' j, A i j * x.toFun t j
    continuous_toFun := continuous_pi fun i => by
      apply (row_uniform hp h1 (h.2 i) x).continuous
      apply Eventually.frequently
      exact Eventually.of_forall fun n => continuous_finsetSum _ fun j _ =>
        continuous_const.mul ((continuous_apply j).comp x.continuous_toFun)
    exists_uniform_bound := by
      obtain ⟨C, hc, hcol⟩ := h.1
      obtain ⟨B, hb, hx⟩ := x.exists_uniform_bound
      exact ⟨C * B, mul_nonneg hc hb, fun t =>
        limit_bound hp h1 hc hcol (hx t) fun i =>
          (row_hasSum hp h1 (h.2 i) (hx t)).tendsto_sum_nat⟩
  }

theorem Admissible.hasSum (h : Admissible p A) (hp : 0 < p) (h1 : p ≤ 1)
    (x : LightLiquidSection p T) (t : T) (i : ℕ) :
    HasSum (fun j => A i j * x.toFun t j) ((h.lift hp h1 T x).toFun t i) := by
  obtain ⟨_, _, hb⟩ := x.exists_uniform_bound
  exact row_hasSum hp h1 (h.2 i) (hb t)

theorem Admissible.isExtension (h : Admissible p A) (hp : 0 < p) (h1 : p ≤ 1) :
    IsExtension hp h1 A (h.lift hp h1) where
  map_add T x y := by
    ext t i
    apply (h.hasSum hp h1 (add hp h1 x y) t i).unique
    simpa only [LightLiquidSection.add, mul_add] using
      (h.hasSum hp h1 x t i).add (h.hasSum hp h1 y t i)
  map_smul T r x := by
    ext t i
    apply (h.hasSum hp h1 (smul r x) t i).unique
    simpa only [LightLiquidSection.smul, mul_left_comm r] using
      (h.hasSum hp h1 x t i).mul_left r
  natural _ _ := by ext t i; rfl
  on_basis j i := by
    apply (h.hasSum hp h1 (basis hp j) () i).unique
    have hs := hasSum_single (f := fun k => A i k * unitVec j k) j
      (fun k hk => by simp [unitVec, hk])
    simpa only [basis, unitVec, if_true, mul_one] using hs

/-- For any extension, the unconditional series equals its output. -/
theorem IsExtension.hasSum (h : IsExtension hp h1 A F)
    (x : LightLiquidSection p T) (t : T) (i : ℕ) :
    HasSum (fun j => A i j * x.toFun t j) ((F T x).toFun t i) := by
  rw [h.unique (h.necessary.isExtension hp h1)]
  exact h.necessary.hasSum hp h1 x t i

theorem IsExtension.bound (h : IsExtension hp h1 A F)
    (hc : 0 ≤ C) (hcol : Columns p C A) (x : LightLiquidSection p T)
    (t : T) (hb : Bound p B (x.toFun t)) : Bound p (C * B) ((F T x).toFun t) :=
  limit_bound hp h1 hc hcol hb (h.tendsto x t)

/-- Stability for differences on the same family of probes. -/
theorem IsExtension.stability (h : IsExtension hp h1 A F) (hc : 0 ≤ C)
    (hcol : Columns p C A) (x y : LightLiquidSection p T) (t : T)
    (hb : Bound p B (fun j => x.toFun t j - y.toFun t j)) :
    Bound p (C * B) (fun i => (F T x).toFun t i - (F T y).toFun t i) := by
  refine limit_bound hp h1 hc hcol hb fun i => ?_
  simpa only [mul_sub, Finset.sum_sub_distrib] using (h.tendsto x t i).sub (h.tendsto y t i)

/-- No loss in the bound: testing unit vectors recovers the best coefficient. -/
theorem IsExtension.bound_iff (h : IsExtension hp h1 A F) (hc : 0 ≤ C) :
    Columns p C A ↔ ∀ (S : LightProfinite.{0}) (x : LightLiquidSection p S) (t : S) (B : ℝ),
      Bound p B (x.toFun t) → Bound p (C * B) ((F S x).toFun t) := by
  refine ⟨fun hcol _ x t _ hb => h.bound hc hcol x t hb, fun hh j => ?_⟩
  have hx := hh pt (basis hp j) () 1 (unitVec_bound hp j)
  intro n
  simpa only [h.on_basis, mul_one] using hx n

end SectionOperator

open SectionOperator

/-- Criterion (10) for all real matrices, with no finiteness assumption. -/
theorem sectionOperator_existsUnique_iff {p : ℝ} (hp : 0 < p) (h1 : p ≤ 1) (A : Coeff) :
    (∃! F : Family p, IsExtension hp h1 A F) ↔
      (∃ C : ℝ, 0 ≤ C ∧ ∀ j n, ∑ i ∈ Finset.range n, |A i j| ^ p ≤ C) ∧
      (∀ i, Tendsto (A i) atTop (𝓝 0)) := by
  change (∃! F : Family p, IsExtension hp h1 A F) ↔ Admissible p A
  exact ⟨fun ⟨_, h, _⟩ => h.necessary, fun h =>
    ⟨h.lift hp h1, h.isExtension hp h1, fun _ g => g.unique (h.isExtension hp h1)⟩⟩

namespace SectionOperator

/-- Both failure controls are *actual* column-finite matrices. -/
def collect : ColFinMat ℝ where
  entry i _ := unitVec 0 i
  col_finite j := by
    apply (Set.finite_singleton 0).subset
    intro i hi
    by_contra hn
    exact hi (if_neg hn)

def growing : ColFinMat ℝ where
  entry i j := if i = j then (j : ℝ) + 1 else 0
  col_finite j := by
    apply (Set.finite_singleton j).subset
    intro i hi
    by_contra hn
    exact hi (if_neg hn)

/-- Each column has bound one, but the zeroth output has a jump at infinity. -/
theorem collect_no_extension {p : ℝ} (hp : 0 < p) (h1 : p ≤ 1) :
    Columns p 1 collect.entry ∧ ¬ Rows collect.entry ∧
    ¬ ∃ F : Family p, IsExtension hp h1 collect.entry F := by
  have hn : ¬ Rows collect.entry := by
    intro hh
    have ht : Tendsto (fun _ : ℕ => (1 : ℝ)) atTop (𝓝 0) := hh 0
    exact one_ne_zero (tendsto_nhds_unique tendsto_const_nhds ht)
  exact ⟨fun _ => unitVec_bound hp 0, hn, fun ⟨_, h⟩ => hn h.necessary.2⟩

/-- The first j+1 coordinates of the j-th column already violate the
candidate bound. No infinite sum or asymptotic convention is involved. -/
theorem growing_bad_cut {p C : ℝ} (hp : 0 < p) (hc : 0 ≤ C) :
    ∃ j : ℕ, C < ∑ i ∈ Finset.range (j+1), |growing.entry i j| ^ p := by
  obtain ⟨j, hj⟩ := exists_nat_gt (C ^ p⁻¹)
  refine ⟨j, ?_⟩
  have hj' : C ^ p⁻¹ < |growing.entry j j| := by
    simp only [growing, if_true]
    exact lt_of_lt_of_le (by linarith : C ^ p⁻¹ < (j : ℝ) + 1) (le_abs_self _)
  have h := Real.rpow_lt_rpow (Real.rpow_nonneg hc _) hj' hp
  rw [Real.rpow_inv_rpow hc hp.ne'] at h
  exact h.trans_le (Finset.single_le_sum
    (fun i _ => Real.rpow_nonneg (abs_nonneg (growing.entry i j)) p)
    (Finset.mem_range.mpr (Nat.lt_succ_self j)))

/-- Each row vanishes eventually, yet there is no uniform column bound. -/
theorem growing_no_extension {p : ℝ} (hp : 0 < p) (h1 : p ≤ 1) :
    Rows growing.entry ∧ ¬ (∃ C, 0 ≤ C ∧ Columns p C growing.entry) ∧
    ¬ ∃ F : Family p, IsExtension hp h1 growing.entry F := by
  have hn : ¬ ∃ C, 0 ≤ C ∧ Columns p C growing.entry := by
    rintro ⟨C, hc, hcol⟩
    obtain ⟨j, hj⟩ := growing_bad_cut hp hc
    exact hj.not_ge (hcol j (j+1))
  refine ⟨fun i => ?_, hn, fun ⟨_, h⟩ => hn h.necessary.1⟩
  apply tendsto_const_nhds.congr'
  filter_upwards [eventually_gt_atTop i] with j hj
  simp [growing, hj.ne]

end SectionOperator

end D0.Condensed
