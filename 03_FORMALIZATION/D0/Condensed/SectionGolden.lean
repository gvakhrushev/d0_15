import D0.Condensed.SectionCriterion
import D0.Condensed.SolidPhi
import D0.Condensed.GoldenMarkovPartition

/-!
# From the original column-finite operators to real sections

The two existing ZPhi structures have distinct types. We translate the
integral coordinates and reuse SolidPhi's arithmetic. The input of the
extension test is always the actual entry of the original matrix.
-/

noncomputable section

namespace D0.Condensed

open Filter Topology SectionOperator LightLiquidSection

namespace ZPhi

/-- Reuse the earlier arithmetic presentation on exactly the same two integers. -/
def asPair (z : ZPhi) : SolidPhi.ZPhi := ⟨z.a, z.b⟩

/-- Real embedding for the ring used by `ColFinMat`. -/
def real : ZPhi →+* ℝ where
  toFun z := z.asPair.toReal
  map_zero' := SolidPhi.ZPhi.toReal_zero
  map_one' := SolidPhi.ZPhi.toReal_one
  map_add' z w := SolidPhi.ZPhi.toReal_add z.asPair w.asPair
  map_mul' z w := SolidPhi.ZPhi.toReal_mul z.asPair w.asPair

theorem real_apply (z : ZPhi) : real z = z.a + z.b * Real.goldenRatio := rfl

theorem real_injective : Function.Injective real := by
  intro z w he
  rw [real_apply, real_apply] at he
  have hb : z.b = w.b := by
    by_contra hn
    apply (Real.goldenRatio_irrational.intCast_mul (sub_ne_zero.mpr hn)).ne_int (w.a-z.a)
    push_cast
    linarith
  rw [hb] at he
  exact ZPhi.ext (by exact_mod_cast add_right_cancel he) hb

end ZPhi

namespace SectionOperator

/-- Matrix entries retain the output-first indexing of #516. -/
def coeff (M : ColFinMat ZPhi) : Coeff := fun i j => ZPhi.real (M.entry i j)

variable {p B C : ℝ} {F G : Family p} {T : LightProfinite.{0}}
variable {hp : 0 < p} {h1 : p ≤ 1}

/-- Bound any finite cut by a sum over a finite support superset. -/
lemma cut_le_support (hp : 0 < p) (v : ℕ → ℝ) (s : Finset ℕ) (hs : ∀ i ∉ s, v i = 0)
    (n : ℕ) : ∑ i ∈ Finset.range n, |v i| ^ p ≤ ∑ i ∈ s, |v i| ^ p := by
  let r := Finset.range n
  calc
    _ = ∑ i ∈ r ∩ s, |v i| ^ p := by
      symm
      apply Finset.sum_subset Finset.inter_subset_left
      intro i hi hn
      have ho : i ∉ s := fun h => hn (Finset.mem_inter.mpr ⟨hi, h⟩)
      simp [hs i ho, Real.zero_rpow hp.ne']
    _ ≤ _ := Finset.sum_le_sum_of_subset_of_nonneg Finset.inter_subset_right
      (fun _ _ _ => Real.rpow_nonneg (abs_nonneg _) _)

def finiteInput (hp : 0 < p) (T : LightProfinite.{0}) (v : ℕ →₀ ZPhi) :
    LightLiquidSection p T where
  toFun _ j := ZPhi.real (v j)
  continuous_toFun := continuous_const
  exists_uniform_bound := by
    refine ⟨∑ j ∈ v.support, |ZPhi.real (v j)| ^ p,
      Finset.sum_nonneg fun _ _ => Real.rpow_nonneg (abs_nonneg _) _, fun _ =>
        cut_le_support hp _ v.support ?_⟩
    intro j hj
    simp [Finsupp.notMem_support_iff.mp hj]

/-- The comparison with finite support is valid for every column-finite
matrix *having* such an extension. -/
theorem IsExtension.applyFinsupp {M : ColFinMat ZPhi}
    (h : IsExtension hp h1 (coeff M) F) (T : LightProfinite.{0}) (v : ℕ →₀ ZPhi) :
    F T (finiteInput hp T v) = finiteInput hp T (M.applyFinsupp v) := by
  ext t i
  change _ = ZPhi.real (M.applyFinsupp v i)
  rw [ColFinMat.applyFinsupp_apply, map_sum]
  simp_rw [map_mul]
  apply (h.hasSum (finiteInput hp T v) t i).unique
  apply hasSum_sum_of_ne_finset_zero (s := v.support)
  intro j hj
  simp [finiteInput, Finsupp.notMem_support_iff.mp hj]

/-- On a basis vector this is the existing module action, even for a
nontrivial coefficient in ℤ[φ]. -/
theorem IsExtension.single {M : ColFinMat ZPhi}
    (h : IsExtension hp h1 (coeff M) F) (T : LightProfinite.{0}) (t : T)
    (j : ℕ) (z : ZPhi) (i : ℕ) :
    (F T (finiteInput hp T (Finsupp.single j z))).toFun t i =
      coeff M i j * ZPhi.real z := by
  rw [h.applyFinsupp]
  change ZPhi.real ((M • (Finsupp.single j z)) i) = _
  rw [ColFinMat.smul_single_apply, map_mul]
  rfl

open ColFinMat (blockDiag2 goldenShiftSolidOp goldenShiftSolidOpInv)

def pair (k : ℕ) : Finset ℕ := {2*k, 2*k+1}

private lemma outside {i j : ℕ} (hi : i ∉ pair (j/2)) : i/2 ≠ j/2 := by
  simp only [pair, Finset.mem_insert, Finset.mem_singleton] at hi
  omega

lemma block_off (a b c d : ZPhi) {i j : ℕ} (h : i/2 ≠ j/2) :
    coeff (blockDiag2 a b c d) i j = 0 := by
  simp [coeff, blockDiag2, h]

lemma block_rows (a b c d : ZPhi) : Rows (coeff (blockDiag2 a b c d)) := by
  intro i
  apply tendsto_const_nhds.congr'
  filter_upwards [eventually_ge_atTop (i+2)] with j hj
  exact (block_off a b c d (i := i) (j := j) (by omega)).symm

lemma block_entries (a b c d : ZPhi) (k : ℕ) :
    let M := coeff (blockDiag2 a b c d)
    M (2*k) (2*k) = ZPhi.real a ∧ M (2*k) (2*k+1) = ZPhi.real b ∧
    M (2*k+1) (2*k) = ZPhi.real c ∧ M (2*k+1) (2*k+1) = ZPhi.real d := by
  have he : (2*k)/2 = k := by omega
  have ho : (2*k+1)/2 = k := by omega
  have h0 : (2*k)%2 = 0 := by omega
  have h1 : (2*k+1)%2 = 1 := by omega
  simp [coeff, blockDiag2, he, ho, h0, h1]

lemma pair_sum (k : ℕ) (f : ℕ → ℝ) :
    (∑ i ∈ pair k, f i) = f (2*k) + f (2*k+1) := by
  rw [pair, Finset.sum_insert (by simp), Finset.sum_singleton]

lemma block_columns (hp : 0 < p) (a b c d : ZPhi)
    (he : |ZPhi.real a| ^ p + |ZPhi.real c| ^ p ≤ C)
    (ho : |ZPhi.real b| ^ p + |ZPhi.real d| ^ p ≤ C) :
    Columns p C (coeff (blockDiag2 a b c d)) := by
  intro j n
  refine (cut_le_support hp _ (pair (j/2))
    (fun _ hi => block_off a b c d (outside hi)) n).trans ?_
  rw [pair_sum]
  obtain ⟨k, h⟩ : ∃ k, j = 2*k ∨ j = 2*k+1 := ⟨j/2, by omega⟩
  obtain ⟨ha, hb, hc, hd⟩ := block_entries a b c d k
  rcases h with rfl | rfl
  · rw [show 2*k/2 = k by omega, ha, hc]
    exact he
  · rw [show (2*k+1)/2 = k by omega, hb, hd]
    exact ho

def readPair (v : ℕ → ℝ) (k : ℕ) := (v (2*k), v (2*k+1))

lemma readPair_ext {v w : ℕ → ℝ} (h : ∀ k, readPair v k = readPair w k) : v = w := by
  funext i
  obtain ⟨k, rfl | rfl⟩ : ∃ k, i = 2*k ∨ i = 2*k+1 := ⟨i/2, by omega⟩
  · exact congrArg Prod.fst (h k)
  · exact congrArg Prod.snd (h k)

lemma IsExtension.block_read {a b c d : ZPhi}
    (h : IsExtension hp h1 (coeff (blockDiag2 a b c d)) F)
    (x : LightLiquidSection p T) (t : T) (k : ℕ) :
    readPair ((F T x).toFun t) k =
      (ZPhi.real a * x.toFun t (2*k) + ZPhi.real b * x.toFun t (2*k+1),
       ZPhi.real c * x.toFun t (2*k) + ZPhi.real d * x.toFun t (2*k+1)) := by
  let M := coeff (blockDiag2 a b c d)
  have hr (i : ℕ) (hi : i/2 = k) : (F T x).toFun t i =
      M i (2*k) * x.toFun t (2*k) + M i (2*k+1) * x.toFun t (2*k+1) := by
    rw [← pair_sum k (fun j => M i j * x.toFun t j)]
    apply (h.hasSum x t i).unique
    apply hasSum_sum_of_ne_finset_zero
    intro j hj
    have hn : i/2 ≠ j/2 := by
      simp only [pair, Finset.mem_insert, Finset.mem_singleton] at hj
      omega
    rw [block_off a b c d hn, zero_mul]
  obtain ⟨ha, hb, hc, hd⟩ := block_entries a b c d k
  unfold readPair
  rw [hr (2*k) (by omega), hr (2*k+1) (by omega)]
  unfold M
  rw [ha, hb, hc, hd]

/-- Both directions share one support argument, with the same constant two. -/
theorem golden_columns (hp : 0 < p) :
    Columns p 2 (coeff goldenShiftSolidOp) ∧ Columns p 2 (coeff goldenShiftSolidOpInv) := by
  constructor
  · apply block_columns hp 0 1 1 1 <;> norm_num [Real.zero_rpow hp.ne']
  · apply block_columns hp (-1) 1 1 0 <;> norm_num [Real.zero_rpow hp.ne']

theorem golden_admissible (hp : 0 < p) :
    Admissible p (coeff goldenShiftSolidOp) ∧ Admissible p (coeff goldenShiftSolidOpInv) :=
  ⟨⟨⟨2, by norm_num, (golden_columns hp).1⟩, block_rows 0 1 1 1⟩,
   ⟨⟨2, by norm_num, (golden_columns hp).2⟩, block_rows (-1) 1 1 0⟩⟩

/-- Use column 1 of G and column 0 of the inverse at cutoff 2. -/
theorem golden_sharp (p C : ℝ) :
    (Columns p C (coeff goldenShiftSolidOp) → 2 ≤ C) ∧
    (Columns p C (coeff goldenShiftSolidOpInv) → 2 ≤ C) := by
  constructor
  · intro hf
    have h := hf 1 2
    norm_num [Finset.sum_range_succ, coeff, goldenShiftSolidOp, blockDiag2] at h
    exact h
  · intro hg
    have h := hg 0 2
    norm_num [Finset.sum_range_succ, coeff, goldenShiftSolidOpInv, blockDiag2] at h
    exact h

theorem golden_existsUnique (hp : 0 < p) (h1 : p ≤ 1) :
    (∃! F : Family p, IsExtension hp h1 (coeff goldenShiftSolidOp) F) ∧
    (∃! G : Family p, IsExtension hp h1 (coeff goldenShiftSolidOpInv) G) :=
  ⟨(sectionOperator_existsUnique_iff hp h1 _).mpr (golden_admissible hp).1,
   (sectionOperator_existsUnique_iff hp h1 _).mpr (golden_admissible hp).2⟩

theorem IsExtension.golden_pair (h : IsExtension hp h1 (coeff goldenShiftSolidOp) F)
    (x : LightLiquidSection p T) (t : T) (k : ℕ) :
    readPair ((F T x).toFun t) k = catMap (readPair (x.toFun t) k) := by
  simpa [catMap, readPair] using
    (IsExtension.block_read (a := 0) (b := 1) (c := 1) (d := 1) h x t k)

theorem IsExtension.inverse_pair (h : IsExtension hp h1 (coeff goldenShiftSolidOpInv) G)
    (x : LightLiquidSection p T) (t : T) (k : ℕ) :
    readPair ((G T x).toFun t) k = catMapInv (readPair (x.toFun t) k) := by
  simpa [catMapInv, readPair, sub_eq_add_neg, add_comm] using
    (IsExtension.block_read (a := -1) (b := 1) (c := 1) (d := 0) h x t k)

/-- Both inverses on whole families. We use the proved two-dimensional
identities, without assuming that finite vectors are norm-dense in sections. -/
theorem golden_compositions (hf : IsExtension hp h1 (coeff goldenShiftSolidOp) F)
    (hg : IsExtension hp h1 (coeff goldenShiftSolidOpInv) G) (x : LightLiquidSection p T) :
    F T (G T x) = x ∧ G T (F T x) = x := by
  constructor
  · apply LightLiquidSection.ext
    intro t
    exact congrFun (readPair_ext fun k => by
      rw [hf.golden_pair, hg.inverse_pair, catMap_catMapInv])
  · apply LightLiquidSection.ext
    intro t
    exact congrFun (readPair_ext fun k => by
      rw [hg.inverse_pair, hf.golden_pair, catMapInv_catMap])

theorem golden_bounds (hf : IsExtension hp h1 (coeff goldenShiftSolidOp) F)
    (hg : IsExtension hp h1 (coeff goldenShiftSolidOpInv) G) (x : LightLiquidSection p T)
    (t : T) (hb : Bound p B (x.toFun t)) :
    Bound p (2*B) ((F T x).toFun t) ∧ Bound p (2*B) ((G T x).toFun t) :=
  ⟨hf.bound (by norm_num) (golden_columns hp).1 x t hb,
   hg.bound (by norm_num) (golden_columns hp).2 x t hb⟩

end SectionOperator
end D0.Condensed
