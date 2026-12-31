import Bound

/-! A comparator that treats identical labels as equal on the common support pays the full overlap. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

open D0.Foundation.VerifiabilityNecessity
variable {H : Type} {D : Device Addr H} {h g : H} {ε : ℝ} {f : Test}

theorem diagonal_join (D : Device Addr H) (h g : H) :
    ∃ J, Matches (D.out h) (D.out g) J ∧
      ∀ i, min (D.out h i) (D.out g i) ≤ J i i := by
  let m (i : Addr) := min (D.out h i) (D.out g i)
  let u (i : Addr) := D.out h i - m i
  let v (i : Addr) := D.out g i - m i
  have hm (i : Addr) : 0 ≤ m i := le_min (D.prob h i).1 (D.prob g i).1
  have hu (i : Addr) : 0 ≤ u i := sub_nonneg.mpr (min_le_left _ _)
  have hv (i : Addr) : 0 ≤ v i := sub_nonneg.mpr (min_le_right _ _)
  let r := ∑ i, u i
  have tv : ∑ j, v j = r := by
    unfold r v u
    rw [sum_sub_distrib,sum_sub_distrib,D.one,D.one]
  have pos : 0 ≤ r := sum_nonneg fun i _ => hu i
  have times {a : ℝ} (lo : 0 ≤ a) (hi : a ≤ r) : a*r/r = a := by
    rcases pos.eq_or_lt with z | z
    · rw [show a = 0 by linarith,zero_mul,zero_div]
    exact mul_div_cancel_right₀ _ z.ne'
  let J : Table := fun i j => (if i = j then m i else 0) + u i * v j / r
  have nn (i j : Addr) := div_nonneg (mul_nonneg (hu i) (hv j)) pos
  refine ⟨J,⟨?_,?_,?_⟩,?_⟩
  · intro i j
    exact add_nonneg (by split; exact hm _; exact le_rfl) (nn i j)
  · intro i
    unfold J
    rw [sum_add_distrib,← sum_div,← mul_sum,tv,times (hu i)
      (single_le_sum (fun k _ => hu k) (mem_univ i))]
    simp [u]
  · intro j
    unfold J
    have hi : v j ≤ r := (single_le_sum (fun k _ => hv k) (mem_univ j)).trans_eq tv
    rw [sum_add_distrib,← sum_div,← sum_mul,show ∑ i, u i = r from rfl,mul_comm r,
      times (hv j) hi]
    simp [v]
  intro i
  unfold J
  rw [if_pos rfl]
  exact le_add_of_nonneg_right (nn i i)

theorem diagonal_cost (honest : ∀ i, 0 < D.out h i → 0 < D.out g i → f i i = false)
    (ok : Tested (D.out h) (D.out g) f true ε) : shared D h g ≤ ε := by
  obtain ⟨J,pair,diag⟩ := diagonal_join D h g
  apply le_trans _ (ok _ pair)
  refine sum_le_sum fun i _ => ?_
  let r (j : Addr) := if f i j = true then (0:ℝ) else J i j
  have nn (j : Addr) : 0 ≤ r j := by
    unfold r
    split
    · exact le_rfl
    exact pair.positive _ _
  by_cases p : 0 < min (D.out h i) (D.out g i)
  · obtain ⟨a,b⟩ := lt_min_iff.mp p
    apply le_trans _ (single_le_sum (fun j _ => nn j) (mem_univ i))
    simpa [r,honest i a b] using diag i
  exact (le_of_not_gt p).trans (sum_nonneg (fun j _ => nn j))

theorem on_image {P : VerificationProtocol} (V : VerificationContract P) (l : P.Line)
    (c : P.Catalogue) (read : Addr → P.Record)
    (realized : ∀ i, 0 < D.out h i → 0 < D.out g i → ∃ x, read i = P.record x)
    (ok : Tested (D.out h) (D.out g) (fun i j => P.compare l c (read i) (read j))
      true ε) : shared D h g ≤ ε := by
  refine diagonal_cost ?_ ok
  intro i a b
  obtain ⟨x,e⟩ := realized i a b
  simp [e,V.correct]

/-- On the overlap a correct diagonal suffices to use only comparison 01.
The negative gain branch becomes possible at 2/3, instead of 1/2. -/
theorem honest_event {t p : ℝ} (A : Bench D t p) {s : H} (init : D.amp s = start)
    (all : Singles A s) (honest : ∀ i, 0 < D.out h i → 0 < D.out g i → f i i = false)
    (ok : Tested (D.out h) (D.out g) f true ε) (small : ε < 2/3) (a : H) (E : Finset Addr) :
    |(∑ i ∈ E, D.out a i) - ∑ i ∈ E, ‖D.amp a i‖ ^ 2| ≤ ε := by
  exact overlap_event A init all (diagonal_cost honest ok) small a E

end D0Audit.Splitter.Board.Retention
