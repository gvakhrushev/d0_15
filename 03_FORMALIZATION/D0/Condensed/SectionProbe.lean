import D0.Condensed.LightLiquidFunctor

/-!
# What a natural linear extension must do

The input is just an action on basis vectors at the point. Neither a series
formula nor boundedness of the operator is part of the extension data.
Two sections over the same convergent sequence test different things:
moving unit vectors test admissibility, and finite cuts determine uniqueness.
-/

noncomputable section

namespace D0.Condensed.SectionOperator

open CategoryTheory Filter Topology LightProfinite OnePoint LightLiquidSection

abbrev Coeff := ℕ → ℕ → ℝ
abbrev Family (p : ℝ) :=
  ∀ T : LightProfinite.{0}, LightLiquidSection p T → LightLiquidSection p T
abbrev pt : LightProfinite.{0} := LightProfinite.of Unit

/-- Bounds use all finite cuts, including the empty cut. -/
def Bound (p B : ℝ) (x : ℕ → ℝ) : Prop :=
  ∀ n : ℕ, ∑ j ∈ Finset.range n, |x j| ^ p ≤ B

def Columns (p C : ℝ) (A : Coeff) : Prop :=
  ∀ j, Bound p C (fun i => A i j)

def Rows (A : Coeff) : Prop :=
  ∀ i, Tendsto (A i) atTop (𝓝 0)

def Admissible (p : ℝ) (A : Coeff) : Prop :=
  (∃ C, 0 ≤ C ∧ Columns p C A) ∧ Rows A

variable {p B C : ℝ} {A : Coeff} {F G : Family p} {T : LightProfinite.{0}}

/-- The point of a section at which naturality will be tested. -/
def atPoint (x : LightLiquidSection p T) (t : T) : LightLiquidSection p pt :=
  pullback (CompHausLike.const pt t) x

def unitVec (j i : ℕ) : ℝ := if i = j then 1 else 0

lemma unitVec_bound (hp : 0 < p) (j : ℕ) : Bound p 1 (unitVec j) := by
  intro n
  have h (i : ℕ) : |unitVec j i| ^ p = if i = j then 1 else 0 := by
    by_cases hi : i = j <;> simp [unitVec, hi, Real.zero_rpow hp.ne']
  simp_rw [h]
  rw [Finset.sum_ite_eq']
  split <;> norm_num

def basis (hp : 0 < p) (j : ℕ) : LightLiquidSection p pt where
  toFun _ := unitVec j
  continuous_toFun := continuous_const
  exists_uniform_bound := ⟨1, zero_le_one, fun _ => unitVec_bound hp j⟩

/-- The naturality law is for *every* change of probe. Bounds belong
to sections as propositions, not to this family of functions. -/
structure IsExtension (hp : 0 < p) (h1 : p ≤ 1) (A : Coeff) (F : Family p) : Prop where
  map_add : ∀ (T) (x y : LightLiquidSection p T),
    F T (add hp h1 x y) = add hp h1 (F T x) (F T y)
  map_smul : ∀ (T) (r : ℝ) (x : LightLiquidSection p T),
    F T (smul r x) = smul r (F T x)
  natural : ∀ {S T : LightProfinite.{0}} (g : S ⟶ T) (x : LightLiquidSection p T),
    F S (pullback g x) = pullback g (F T x)
  on_basis : ∀ j i, (F pt (basis hp j)).toFun () i = A i j

variable {hp : 0 < p} {h1 : p ≤ 1}

/-- Endomorphism of the actual type-valued presheaf of #516. -/
def IsExtension.toNatTrans (h : IsExtension hp h1 A F) :
    lightLiquidPresheaf p ⟶ lightLiquidPresheaf p where
  app U := TypeCat.ofHom (F U.unop)
  naturality _ _ g := by
    ext x
    exact h.natural g.unop x

lemma IsExtension.eval (h : IsExtension hp h1 A F) (x : LightLiquidSection p T) (t : T)
    (i : ℕ) : (F T x).toFun t i = (F pt (atPoint x t)).toFun () i := by
  rw [atPoint, h.natural]
  rfl

lemma IsExtension.map_zero (h : IsExtension hp h1 A F) (T : LightProfinite.{0}) :
    F T (zero hp T) = zero hp T := by
  have hz (x : LightLiquidSection p T) : smul 0 x = zero hp T := by
    ext t i
    exact zero_mul _
  simpa only [hz] using h.map_smul T 0 (zero hp T)

/-- A single probe displaying every unit vector with a *common* bound one. -/
def escaping (hp : 0 < p) : LightLiquidSection p ℕ∪{∞} where
  toFun u := OnePoint.elim u (fun _ => 0) unitVec
  continuous_toFun := by
    apply (LightProfinite.continuous_iff_convergent _).mpr
    apply tendsto_pi_nhds.mpr
    intro i
    change Tendsto (fun j => unitVec j i) atTop (𝓝 0)
    apply tendsto_const_nhds.congr'
    filter_upwards [eventually_gt_atTop i] with j hj
    simp [unitVec, hj.ne]
  exists_uniform_bound := by
    refine ⟨1, zero_le_one, ?_⟩
    rintro (_ | j) n
    · change (∑ _j ∈ Finset.range n, |(0 : ℝ)| ^ p) ≤ 1
      simp [Real.zero_rpow hp.ne']
    · exact unitVec_bound hp j n

lemma IsExtension.escaping_finite (h : IsExtension hp h1 A F) (j i : ℕ) :
    (F ℕ∪{∞} (escaping hp)).toFun (OnePoint.some j) i = A i j := by
  rw [h.eval]
  exact h.on_basis j i

lemma IsExtension.escaping_limit (h : IsExtension hp h1 A F) (i : ℕ) :
    (F ℕ∪{∞} (escaping hp)).toFun ∞ i = 0 := by
  rw [h.eval]
  change (F pt (zero hp pt)).toFun () i = 0
  rw [h.map_zero]
  rfl

/-- Necessity needs only existence, independently of any formula for F. -/
theorem IsExtension.necessary (h : IsExtension hp h1 A F) : Admissible p A := by
  constructor
  · obtain ⟨C, hC, hcut⟩ := (F ℕ∪{∞} (escaping hp)).exists_uniform_bound
    refine ⟨C, hC, fun j n => ?_⟩
    simpa only [h.escaping_finite] using hcut (OnePoint.some j) n
  · intro i
    have hc := (continuous_apply i).comp (F ℕ∪{∞} (escaping hp)).continuous_toFun
    have ht := (LightProfinite.continuous_iff_convergent _).mp hc
    change Tendsto (fun j : ℕ => (F ℕ∪{∞} (escaping hp)).toFun (OnePoint.some j) i)
      atTop (𝓝 ((F ℕ∪{∞} (escaping hp)).toFun ∞ i)) at ht
    simpa only [h.escaping_finite, h.escaping_limit] using ht

/-- At finite parameter n retain the first n entries. At infinity use
the original vector. This probe does not require uniform decay in norm. -/
def cuts (hp : 0 < p) (x : LightLiquidSection p pt) : LightLiquidSection p ℕ∪{∞} where
  toFun u := OnePoint.elim u (x.toFun ()) fun n i => if i < n then x.toFun () i else 0
  continuous_toFun := by
    apply (LightProfinite.continuous_iff_convergent _).mpr
    apply tendsto_pi_nhds.mpr
    intro i
    change Tendsto (fun n : ℕ => if i < n then x.toFun () i else 0) atTop (𝓝 (x.toFun () i))
    apply tendsto_const_nhds.congr'
    filter_upwards [eventually_gt_atTop i] with n hn
    rw [if_pos hn]
  exists_uniform_bound := by
    obtain ⟨B, hB, hx⟩ := x.exists_uniform_bound
    refine ⟨B, hB, ?_⟩
    rintro (_ | n) m
    · exact hx () m
    · refine le_trans ?_ (hx () m)
      apply Finset.sum_le_sum
      intro i _
      apply Real.rpow_le_rpow (abs_nonneg _) _ hp.le
      change |if i < n then x.toFun () i else 0| ≤ |x.toFun () i|
      split <;> simp

/-- Read the n-th truncation as a vector at the point. -/
def cut (hp : 0 < p) (x : LightLiquidSection p pt) (n : ℕ) : LightLiquidSection p pt :=
  atPoint (cuts hp x) (OnePoint.some n)

lemma cut_zero (hp : 0 < p) (x : LightLiquidSection p pt) : cut hp x 0 = zero hp pt := by
  ext t i
  change (if i < 0 then x.toFun () i else 0) = 0
  exact if_neg (Nat.not_lt_zero i)

lemma cut_succ (hp : 0 < p) (h1 : p ≤ 1) (x : LightLiquidSection p pt) (n : ℕ) :
    cut hp x (n+1) = add hp h1 (cut hp x n) (smul (x.toFun () n) (basis hp n)) := by
  ext t i
  change (if i < n+1 then x.toFun () i else 0) =
    (if i < n then x.toFun () i else 0) + x.toFun () n * unitVec n i
  rcases lt_trichotomy i n with h | rfl | h
  · simp [unitVec, h.ne, h, Nat.lt_succ_of_lt h]
  · simp [unitVec]
  · simp [unitVec, h.ne', not_lt.mpr h.le, not_lt.mpr (Nat.succ_le_of_lt h)]

lemma IsExtension.cut_eval (h : IsExtension hp h1 A F) (x : LightLiquidSection p pt)
    (i n : ℕ) : (F pt (cut hp x n)).toFun () i =
      ∑ j ∈ Finset.range n, A i j * x.toFun () j := by
  induction n with
  | zero =>
    rw [cut_zero, h.map_zero, Finset.sum_range_zero]
    rfl
  | succ n ih =>
    rw [cut_succ hp h1, h.map_add, h.map_smul, Finset.sum_range_succ]
    change (F pt (cut hp x n)).toFun () i + x.toFun () n * (F pt (basis hp n)).toFun () i = _
    rw [ih, h.on_basis, mul_comm (x.toFun () n)]

/-- The image of every vector is forced by its finite cuts. -/
theorem IsExtension.tendsto (h : IsExtension hp h1 A F) (x : LightLiquidSection p T)
    (t : T) (i : ℕ) : Tendsto (fun n => ∑ j ∈ Finset.range n, A i j * x.toFun t j)
      atTop (𝓝 ((F T x).toFun t i)) := by
  let y := atPoint x t
  let z := cuts hp y
  have hc := (continuous_apply i).comp (F ℕ∪{∞} z).continuous_toFun
  have ht := (LightProfinite.continuous_iff_convergent _).mp hc
  change Tendsto (fun n : ℕ => (F ℕ∪{∞} z).toFun (OnePoint.some n) i)
    atTop (𝓝 ((F ℕ∪{∞} z).toFun ∞ i)) at ht
  have hInfinity : atPoint z ∞ = y := by
    ext u j
    cases u
    rfl
  rw [h.eval z ∞, hInfinity] at ht
  rw [h.eval x t]
  apply ht.congr'
  exact Eventually.of_forall fun n => (h.eval z (OnePoint.some n) i).trans (h.cut_eval y i n)

/-- Equality of the actual dependent families, not just of values on a dense subset. -/
theorem IsExtension.unique (h : IsExtension hp h1 A F) (g : IsExtension hp h1 A G) : F = G := by
  funext S x
  ext t i
  exact tendsto_nhds_unique (h.tendsto x t i) (g.tendsto x t i)

end D0.Condensed.SectionOperator
