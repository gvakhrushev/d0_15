import Mathlib.MeasureTheory.Measure.MeasureSpace
import Mathlib.Topology.Algebra.InfiniteSum.ENNReal
import Mathlib.Data.Real.Archimedean
import Mathlib.Tactic.Linarith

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

end D0.Handover
