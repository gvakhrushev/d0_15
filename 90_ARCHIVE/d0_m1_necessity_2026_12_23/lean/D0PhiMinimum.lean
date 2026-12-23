import D0PhiFlow

/-! Minimal *signed* export over feasible working permutations.
Neither the gross distance nor the total number of moved names is
identified with this observable. -/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution D0GRExecution

noncomputable section

def difference (r : Reading) := max r.left.card r.right.card - min r.left.card r.right.card

def outsideNeeded (r : Reading) (B : Zone r) := difference r - (r.last ∩ B).card

theorem diff_abs (r : Reading) :
    (difference r : ℝ) = |(r.left.card : ℝ) - r.right.card| := by
  unfold difference
  rcases le_total r.left.card r.right.card with h|h
  · rw [max_eq_right h,min_eq_left h,Nat.cast_sub h,abs_of_nonpos,neg_sub]
    exact sub_nonpos.mpr (by exact_mod_cast h)
  · rw [max_eq_left h,min_eq_right h,Nat.cast_sub h,abs_of_nonneg]
    exact sub_nonneg.mpr (by exact_mod_cast h)

theorem diff_ok (r : Reading) : r.possible ↔ difference r ≤ r.last.card := by
  rw [access,Reading.bound,difference]
  omega

theorem minimum_lower (r : Reading) (B : Zone r) (near : localized r B) (w : Plan r)
    (ok : safe r w) : (outsideNeeded r B : ℝ) ≤ |flux r B w| := by
  have h := inside_bound r B w near ok
  have u := (abs_sub_abs_le_abs_sub ((r.left.card:ℝ)-r.right.card) (flux r B w)).trans h
  rw [← diff_abs] at u
  by_cases f : (r.last ∩ B).card ≤ difference r
  · rw [outsideNeeded,Nat.cast_sub f]
    linarith
  rw [outsideNeeded,Nat.sub_eq_zero_of_le (le_of_not_ge f),Nat.cast_zero]
  exact abs_nonneg _

/-- A bound on outward flow follows from agreement off B and A,
independently of the number of gross moves that actually took place. -/
theorem out_bound (r : Reading) (B A : Zone r) (near : localized r B)
    (w : Plan r)
    (same : ∀ i ∉ A, i ∉ B → (i ∈ r.left.image w.1 ↔ i ∈ r.right.image w.2.1)) :
    |flux r B w| ≤ A.card := by
  rw [flux,moved,moved,show r.left \ B = r.right \ B from near,sub_sub_sub_cancel_right]
  have e := kept_count_bound (r.left.image w.1 \ B) (r.right.image w.2.1 \ B) A (by
    intro i hi
    by_cases t : i ∈ B
    · simp [t]
    · simp only [Finset.mem_sdiff,same i hi t])
  rw [abs_le]
  constructor
  · have h : (((r.right.image w.2.1 \ B).card : ℝ)) ≤
        (r.left.image w.1 \ B).card + (A.card:ℝ) := by exact_mod_cast e.2
    linarith
  · have h : (((r.left.image w.1 \ B).card : ℝ)) ≤
        (r.right.image w.2.1 \ B).card + (A.card:ℝ) := by exact_mod_cast e.1
    linarith

/-- Reserve only the missing number of last positions outside B. The
same constructive two-exchange theorem works on the whole carrier. -/
theorem minimum_attained (r : Reading) (B : Zone r) (near : localized r B)
    (ok : r.possible) :
    ∃ w : Plan r, exchanges r w ∧ safe r w ∧ |flux r B w| = (outsideNeeded r B : ℝ) := by
  have all := (diff_ok r).mp ok
  have num := Finset.card_sdiff_add_card_inter r.last B
  have need : outsideNeeded r B ≤ (r.last \ B).card := by unfold outsideNeeded; omega
  obtain ⟨A,sub,card⟩ := Finset.exists_subset_card_eq need
  have dis : Disjoint (r.last ∩ B) A := by
    exact Finset.disjoint_left.mpr fun i hi a =>
      (Finset.mem_sdiff.mp (sub a)).2 (Finset.mem_inter.mp hi).2
  let r' : Reading := {r with last := (r.last ∩ B) ∪ A}
  have fits : r'.possible := by
    apply (diff_ok _).mpr
    change difference r ≤ ((r.last ∩ B) ∪ A).card
    rw [Finset.card_union_of_disjoint dis,card,outsideNeeded]
    omega
  obtain ⟨w,ex,s⟩ := exchange_plan _ fits
  have ready : safe r w := by
    intro i hi m
    apply s i _ m
    change i ∉ (r.last ∩ B) ∪ A
    intro h
    rcases Finset.mem_union.mp h with h|h
    · exact hi (Finset.mem_inter.mp h).1
    · exact hi (Finset.mem_sdiff.mp (sub h)).1
  refine ⟨w,ex,ready,le_antisymm ?_ (minimum_lower r B near w ready)⟩
  rw [← card]
  apply out_bound r B A near w
  intro i h b
  exact same_outside r' w s i (show i ∉ (r.last ∩ B) ∪ A by simp [h,b])

/-- Exact feasible set for a bound on the measured net displacement.
Zero is the weaker realization of the binary class check. -/
theorem allowance_iff (r : Reading) (B : Zone r) (near : localized r B) (d : ℕ) :
    (∃ w : Plan r, safe r w ∧ |flux r B w| ≤ (d:ℝ)) ↔
      difference r ≤ min r.last.card ((r.last ∩ B).card + d) := by
  constructor
  · rintro ⟨w,h,hc⟩
    have ok : r.possible := (early_iff_old _ _ _).mpr ⟨w.1,w.2.1,w.2.2,h⟩
    have z : outsideNeeded r B ≤ d := by exact_mod_cast (minimum_lower r B near w h).trans hc
    rw [outsideNeeded] at z
    exact le_min ((diff_ok r).mp ok) (by omega)
  · intro h
    obtain ⟨w,_,ok,e⟩ := minimum_attained r B near ((diff_ok r).mpr (le_min_iff.mp h).1)
    refine ⟨w,ok,?_⟩
    rw [e]
    have z : outsideNeeded r B ≤ d := by unfold outsideNeeded; omega
    exact_mod_cast z

end
end D0.PhiTest
