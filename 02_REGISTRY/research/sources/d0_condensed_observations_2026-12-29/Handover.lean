import Mathlib.MeasureTheory.Measure.MeasureSpace
import Mathlib.Topology.Algebra.InfiniteSum.ENNReal
import Mathlib.Data.Real.Archimedean
import Mathlib.Tactic.Linarith
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Ring.Finset

/-!
First low-ratio cylinders for the handover argument. No independence,
stationarity, probabilities of particular paths or finite state assumed.
-/

namespace D0.Handover

open MeasureTheory Set
open scoped ENNReal Function

variable {Ω I : Type*} [MeasurableSpace Ω] [Countable I]

/-- A countable subfamily of cylinders with its natural depth. Distinct
overlapping cylinders must be ordered by extension. -/
def Nested (A : I → Set Ω) (depth : I → ℕ) : Prop :=
  ∀ i j, i ≠ j → Disjoint (A i) (A j) ∨
    (depth i < depth j ∧ A j ⊆ A i) ∨ (depth j < depth i ∧ A i ⊆ A j)

/-- Select first hits and compare the mass of the whole union. -/
theorem low_union (μ ν : Measure Ω) (c : ℝ≥0∞) (A : I → Set Ω)
    (depth : I → ℕ) (ha : Nested A depth)
    (hm : ∀ i, MeasurableSet (A i)) (h : ∀ i, μ (A i) ≤ c * ν (A i)) :
    μ (⋃ i, A i) ≤ c * ν (⋃ i, A i) := by
  classical
  let first : Set I := {i | ∀ j, depth j < depth i → ¬ A i ⊆ A j}
  let B : first → Set Ω := fun i => A i.val
  have dis : Pairwise (Disjoint on B) := by
    intro i j hij
    rcases ha i.val j.val (fun he => hij (Subtype.ext he)) with hd|hd|hd
    · exact hd
    · exact False.elim (j.property i.val hd.1 hd.2)
    · exact False.elim (i.property j.val hd.1 hd.2)
  have cover : (⋃ i, A i) = ⋃ i, B i := by
    ext x
    constructor
    · intro hx
      obtain ⟨i, hi⟩ := mem_iUnion.mp hx
      have ex : ∃ n, ∃ j, x ∈ A j ∧ depth j = n := ⟨depth i, i, hi, rfl⟩
      obtain ⟨k, hk, he⟩ := Nat.find_spec ex
      have hfirst : k ∈ first := by
        intro j hj hsub
        exact Nat.find_min ex (he ▸ hj : depth j < Nat.find ex) ⟨j, hsub hk, rfl⟩
      exact mem_iUnion.mpr ⟨⟨k,hfirst⟩, hk⟩
    · intro hx
      obtain ⟨i, hi⟩ := mem_iUnion.mp hx
      exact mem_iUnion.mpr ⟨i.val, hi⟩
  have meas (i : first) : MeasurableSet (B i) := hm i.val
  rw [cover, measure_iUnion dis meas, measure_iUnion dis meas, ← ENNReal.tsum_mul_left]
  exact ENNReal.tsum_le_tsum fun i => h i.val

/-- The mass outside all future low-price exits has to pay repeatedly.
Any bound on the mass that can do so controls the old event. -/
theorem persistent (μ ν : Measure Ω) (c : ℝ≥0∞) (E : Set Ω) (A : I → Set Ω)
    (depth : I → ℕ) (ha : Nested A depth) (hm : ∀ i, MeasurableSet (A i))
    (sub : ∀ i, A i ⊆ E) (h : ∀ i, μ (A i) ≤ c * ν (A i)) :
    μ E ≤ μ (E \ ⋃ i, A i) + c * ν E := by
  have he : E ⊆ (E \ ⋃ i, A i) ∪ (⋃ i, A i) := by
    intro x hx
    by_cases hm' : x ∈ ⋃ i, A i
    · exact Or.inr hm'
    · exact Or.inl ⟨hx, hm'⟩
  exact (measure_mono he).trans ((measure_union_le _ _).trans
    (add_le_add_right ((low_union μ ν c A depth ha hm h).trans
      (mul_le_mul_right (measure_mono (iUnion_subset sub)) c)) _))

/-- Even a very large *fixed* reserve cannot pay a strictly positive
per-handover excess for arbitrarily many handovers. -/
theorem no_fixed_reserve (b d e : ℝ)
    (h : ∀ n : ℕ, n * d ≤ b + n * e) : d ≤ e := by
  by_contra! hlt
  obtain ⟨n, hn⟩ := exists_nat_gt (b / (d-e))
  rw [div_lt_iff₀ (sub_pos.mpr hlt)] at hn
  nlinarith [h n]

/-- Every positive margin can be tested separately. -/
theorem remove_margin {a b : ℝ} (hb : 0 < b)
    (h : ∀ c : ℝ, 1 < c → a ≤ c * b) : a ≤ b := by
  by_contra! he
  let c := (a+b)/(2*b)
  have h2 : 0 < 2*b := by linarith
  have hc : 1 < c := (lt_div_iff₀ h2).mpr (by linarith)
  have hm : c * (2*b) = a+b := div_mul_cancel₀ _ h2.ne'
  nlinarith [h c hc]

/-- One stock of old descriptions. Restrict to a fixed old observation.
The tuples of reissued addresses may be arbitrarily correlated. Each
tuple admits its own residual code for reconstructing the old input.
All letters here are capacities, not preparation probabilities. -/
theorem one_stock {X J : Type*} [Fintype X] [Fintype J] [DecidableEq J]
    {Y : J → Type*} [∀ j, Fintype (Y j)]
    (old : X → ℝ) (q : ∀ j, Y j → ℝ)
    (rest : (∀ j, Y j) → X → ℝ) (factor : ℝ)
    (hq : ∀ j y, 0 ≤ q j y)
    (hk : ∀ y, ∑ x, rest y x ≤ 1)
    (funded : ∀ x, factor * old x ≤
      ∑ y : ∀ j, Y j, (∏ j, q j (y j)) * rest y x) :
    factor * (∑ x, old x) ≤ ∏ j, ∑ z, q j z := by
  rw [Finset.mul_sum, Fintype.prod_sum]
  refine (Finset.sum_le_sum (fun x _ => funded x)).trans ?_
  rw [Finset.sum_comm]
  apply Finset.sum_le_sum
  intro y _
  rw [← Finset.mul_sum]
  exact mul_le_of_le_one_right (Finset.prod_nonneg fun j _ => hq j (y j)) (hk y)

/-- Different initial knowledge on the two lines. The old descriptions
on one compatibility class have capacity v. The actual weight t of that
outcome can use no more credit than the realized saving on each old name.
u is the warm address weight and w the cold one. -/
theorem single_weight {X : Type*} [Fintype X] (a b : X → ℝ)
    (v u w t : ℝ) (hu : 0 ≤ u) (hw : 0 ≤ w)
    (mass : ∑ x, a x = v) (kraft : ∑ x, b x ≤ 1)
    (saved : ∀ x, t * a x ≤ (u * w) * b x) :
    t * v ≤ u * w := by
  rw [← mass, Finset.mul_sum]
  refine (Finset.sum_le_sum fun x _ => saved x).trans ?_
  rw [← Finset.mul_sum]
  exact mul_le_of_le_one_right (mul_nonneg hu hw) kraft

/-- An unscaled old comparison plus enough old capacity at each name
forces the new price and the exact extent of overlap with the old task. -/
theorem priced_refinement {K : Type*} [Fintype K] (v u w t : K → ℝ)
    (hu : ∀ k, 0 < u k) (hw : ∀ k, 0 < w k) (hv : ∀ k, w k ≤ v k)
    (paid : ∀ k, t k * v k ≤ u k * w k)
    (complete : ∑ k, u k = 1) (old_test : 1 ≤ ∑ k, t k) :
    t = u ∧ v = w := by
  have le (k : K) : t k ≤ u k := by
    apply le_of_mul_le_mul_right _ ((hw k).trans_le (hv k))
    exact (paid k).trans (mul_le_mul_of_nonneg_left (hv k) (hu k).le)
  have eq : t = u := by
    funext k
    by_contra h
    have small : (∑ j, t j) < ∑ j, u j :=
      Finset.sum_lt_sum (fun j _ => le j)
        ⟨k, Finset.mem_univ _, lt_of_le_of_ne (le k) h⟩
    exact (not_lt_of_ge (complete.le.trans old_test)) small
  subst t
  exact ⟨rfl, funext fun k =>
    le_antisymm (le_of_mul_le_mul_left (paid k) (hu k)) (hv k)⟩

/-- Two weak rankings at each block length suffice. Neither equality
of ratings on ties nor proportional sampling is assumed. The two
controls cost one physical tick less/more than n copies of the change. -/
theorem ordinal_charge (d price tick : ℝ)
    (earlier : ∀ n : ℕ, (n*d-1)*tick ≤ n*price)
    (later : ∀ n : ℕ, n*price ≤ (n*d+1)*tick) :
    price = d*tick := by
  apply le_antisymm
  · apply no_fixed_reserve tick
    intro n
    nlinarith [later n]
  · apply no_fixed_reserve tick
    intro n
    nlinarith [earlier n]

end D0.Handover
