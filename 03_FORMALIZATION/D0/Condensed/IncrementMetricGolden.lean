import D0.Condensed.IncrementMetricLimit
import D0.Condensed.MeasureKernelGolden

/-!
# What is visible through the two golden actions at the same stage?

The labels are the isolated cells of the zero-mass measure. No physical
mode indexing is assumed. On odd cuts the accessible quotient of the two
residual cells is their difference, even for arbitrary nonlinear outputs.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric.Golden

open SectionOperator MeasureKernel LightLiquidSection Filter Topology

variable {p B : ℝ} {T : LightProfinite.{0}} (hp : 0 < p) (h1 : p ≤ 1)

def plus (μ : Kernel p T) (t : T) (n : ℕ) : ℝ :=
  (act hp h1 (forward hp h1) μ).val.star n t

def minus (μ : Kernel p T) (t : T) (n : ℕ) : ℝ :=
  (act hp h1 (backward hp h1) μ).val.star n t

theorem diff (μ : Kernel p T) (t : T) (n : ℕ) :
    plus hp h1 μ t n - minus hp h1 μ t n = μ.val.star n t := by
  have h (x : LightLiquidSection p T) (i : ℕ) :
      (forward hp h1 T x).toFun t i - (backward hp h1 T x).toFun t i = x.toFun t i := by
    let k := i / 2
    have hf := (forward_spec hp h1).golden_pair x t k
    have hg := (backward_spec hp h1).inverse_pair x t k
    simp only [readPair, catMap, catMapInv, Prod.mk.injEq] at hf hg
    rcases (show i = 2*k ∨ i = 2*k+1 by unfold k; omega) with he | he
    · rw [he, hf.1, hg.1]; ring
    · rw [he, hf.2, hg.2]; ring
  have he : μ.val.star n t = -∑ i ∈ Finset.range n, (unpack μ).toFun t i := by
    rw [← pack_star hp h1, pack_unpack]
  rw [plus, minus, act, act, pack_star, pack_star, he, neg_sub_neg, ← neg_sub,
    ← Finset.sum_sub_distrib]
  exact congrArg Neg.neg (Finset.sum_congr rfl fun i _ => h _ i)

/-- A decoder may use the complete old measure stage, including its star.
The output type and rule have no linearity or regularity restriction. -/
def Visible {Z : Type*} (n : ℕ) (f : ℝ → ℝ → Z) : Prop :=
  ∀ (S : LightProfinite.{0}) (μ ν : Kernel p S) (s : S), μ.val.stage s n = ν.val.stage s n →
    f (plus hp h1 μ s n) (minus hp h1 μ s n) =
      f (plus hp h1 ν s n) (minus hp h1 ν s n)

theorem visible_even {Z : Type*} {n : ℕ} (he : Even n) (f : ℝ → ℝ → Z) :
    Visible hp h1 n f := by
  intro S μ ν s h
  have hx (i : ℕ) (hi : i < n) : (unpack μ).toFun s i = (unpack ν).toFun s i := by
    have hc : μ.val.cell n s = ν.val.cell n s := congrArg Prod.fst h
    exact (μ.val.restore_cell s n ⟨i,hi⟩).trans ((congrFun hc _).trans
      (ν.val.restore_cell s n ⟨i,hi⟩).symm)
  have ha (F : Family p) (hF : RespectsCut F n) :
      (act hp h1 F μ).val.star n s = (act hp h1 F ν).val.star n s := by
    rw [act, act, pack_star, pack_star]
    exact congrArg Neg.neg (Finset.sum_congr rfl fun i hi =>
      hF S _ _ s hx i (Finset.mem_range.mp hi))
  rw [plus, minus, plus, minus, ha _ ((golden_cut_iff hp h1 n).1.mpr he),
    ha _ ((golden_cut_iff hp h1 n).2.mpr he)]

private def pair (k : ℕ) (a b : ℝ) : LightLiquidSection p pt :=
  add hp h1 (smul a (basis hp (2*k))) (smul b (basis hp (2*k+1)))

private lemma pair_stage (k : ℕ) (a b c : ℝ) :
    (pack hp h1 (pair hp h1 k a b)).val.stage () (2*k+1) =
    (pack hp h1 (pair hp h1 k a c)).val.stage () (2*k+1) := by
  have hx (i : ℕ) (hi : i < 2*k+1) :
      (pair hp h1 k a b).toFun () i = (pair hp h1 k a c).toFun () i := by
    simp [pair, add, smul, basis, unitVec, hi.ne]
  apply Prod.ext
  · exact funext fun i => hx i i.isLt
  · change (pack hp h1 _).val.star _ _ = (pack hp h1 _).val.star _ _
    rw [pack_star, pack_star]
    exact congrArg Neg.neg (Finset.sum_congr rfl fun i hi => hx i (Finset.mem_range.mp hi))

private lemma pair_value (k : ℕ) (a b : ℝ) :
    let μ := pack hp h1 (pair hp h1 k a b)
    plus hp h1 μ () (2*k+1) = -b ∧ minus hp h1 μ () (2*k+1) = a-b := by
  let x := pair hp h1 k a b
  have hx (i : ℕ) (hi : i < 2*k) : x.toFun () i = (zero hp pt).toFun () i := by
    have he : i ≠ 2*k+1 := by omega
    simp [x, pair, add, smul, basis, unitVec, zero, hi.ne, he]
  have cut (F : Family p) {M : Coeff} (hf : IsExtension hp h1 M F)
      (hF : RespectsCut F (2*k)) :
      (act hp h1 F (pack hp h1 x)).val.star (2*k+1) () = -(F pt x).toFun () (2*k) := by
    rw [act, unpack_pack, pack_star, Finset.sum_range_succ]
    have hz (i : ℕ) (hi : i ∈ Finset.range (2*k)) : (F pt x).toFun () i = 0 := by
      rw [hF pt _ _ () hx i (Finset.mem_range.mp hi), hf.map_zero]
      rfl
    rw [Finset.sum_eq_zero hz, zero_add]
  have he : Even (2*k) := ⟨k, two_mul k⟩
  have hf := congrArg Prod.fst ((forward_spec hp h1).golden_pair x () k)
  have hg := congrArg Prod.fst ((backward_spec hp h1).inverse_pair x () k)
  simp only [readPair, catMap, catMapInv] at hf hg
  intro μ
  unfold plus minus
  change (act hp h1 _ (pack hp h1 x)).val.star _ _ = _ ∧
    (act hp h1 _ (pack hp h1 x)).val.star _ _ = _
  rw [cut _ (forward_spec hp h1) ((golden_cut_iff hp h1 _).1.mpr he),
    cut _ (backward_spec hp h1) ((golden_cut_iff hp h1 _).2.mpr he), hf, hg]
  simp [x, pair, add, smul, basis, unitVec, neg_sub]

/-- Exact maximal quotient at *each* odd cut. No fixed budget is imposed
across different tests. Both members of any test have a common finite bound. -/
theorem odd_iff {Z : Type*} (k : ℕ) (f : ℝ → ℝ → Z) :
    Visible hp h1 (2*k+1) f ↔ ∃! g : ℝ → Z, ∀ r s, f r s = g (r-s) := by
  constructor
  · intro h
    refine ⟨fun v => f v 0, ?_, ?_⟩
    · intro r s
      have hh := h pt _ _ () (pair_stage hp h1 k (s-r) (-r) (s-r))
      rw [(pair_value hp h1 k (s-r) (-r)).1, (pair_value hp h1 k (s-r) (-r)).2,
        (pair_value hp h1 k (s-r) (s-r)).1, (pair_value hp h1 k (s-r) (s-r)).2,
        neg_neg, sub_self, neg_sub, show s-r- -r = s by ring] at hh
      exact hh
    · intro g hg
      funext r
      simpa only [sub_zero] using (hg r 0).symm
  · rintro ⟨g, hg, _⟩ S μ ν t h
    rw [hg, hg, diff, diff]
    exact congrArg g (congrArg Prod.snd h)

theorem metric_read (u : Data p B T) (t : T) (n : ℕ) (a b : Fin 4) :
    let μ := pack hp h1 (u.stream (sym4Index a b))
    u.stage n t a b = minkowski4 a b -
      (plus hp h1 μ t n - minus hp h1 μ t n) := by
  intro μ
  rw [diff]
  exact u.measure_read hp h1 n t a b

theorem metric_limit (u : Data p B T) (t : T) (a b : Fin 4) :
    let μ := pack hp h1 (u.stream (sym4Index a b))
    Tendsto (fun n => minkowski4 a b - (plus hp h1 μ t n - minus hp h1 μ t n))
      atTop (𝓝 (u.endpoint t a b)) := by
  dsimp only
  simp_rw [← metric_read hp h1 u t]
  exact u.tendsto_entry hp h1 t a b

end D0.Condensed.IncrementMetric.Golden
