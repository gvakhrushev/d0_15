import One

/-! Construct a single public comparison with worst error at most twice the common mass. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

open D0.Foundation.VerifiabilityNecessity
variable {H : Type} {D : Device Addr H} {h g : H} {ε : ℝ} {f : Test} {J : Table}

theorem paired_union {r : Addr → Bool} {a b c : Bool} (ok : Matches (D.out h) (D.out g) J)
    (sound : ∀ i j, r i = a → r j = b → f i j = c) :
    loss J f c ≤ miss D r h a + miss D r g b := by
  let x (i j : Addr) := if r i = a then 0 else J i j
  let y (i j : Addr) := if r j = b then 0 else J i j
  have l : miss D r h a = ∑ i, ∑ j, x i j := by
    unfold miss
    refine sum_congr rfl fun i _ => ?_
    by_cases e : r i = a <;> simp [x,e,ok.left]
  have t : miss D r g b = ∑ i, ∑ j, y i j := by
    rw [sum_comm]
    unfold miss
    refine sum_congr rfl fun j _ => ?_
    by_cases e : r j = b <;> simp [y,e,ok.right]
  rw [l,t,← sum_add_distrib]
  refine sum_le_sum fun i _ => ?_
  rw [← sum_add_distrib]
  refine sum_le_sum fun j _ => ?_
  have p := ok.positive i j
  by_cases hi : r i = a
  · by_cases hj : r j = b
    · simp [x,y,hi,hj,sound i j hi hj]
    simp only [x,y,hi,hj,↓reduceIte,zero_add]
    split <;> first | exact p | exact le_rfl
  have n : 0 ≤ y i j := by unfold y; split; exact le_rfl; exact p
  simp only [x,hi,↓reduceIte]
  split
  · exact add_nonneg p n
  exact le_add_of_nonneg_right n

theorem robust_implement {w : Bool → H} {r : Addr → Bool}
    (ok : ∀ a, miss D r (w a) a ≤ ε/2) (P : VerificationProtocol) (code : Bool → P.State) :
    Robust D P code ε := by
  refine ⟨w,fun i => P.record (code (r i)),fun l c a b J marg => ?_⟩
  apply le_trans (paired_union (r := r) (a := a) (b := b) marg ?_)
  · linarith [ok a,ok b]
  intro i j hi hj
  simp only [hi,hj]

theorem twice_overlap (D : Device Addr H) (h g : H) (P : VerificationProtocol)
    (code : Bool → P.State) : Robust D P code (2*shared D h g) := by
  obtain ⟨r,eq⟩ := (detect D h g).1
  refine robust_implement (w := fun b => if b then g else h) (r := r) ?_ P code
  intro x
  cases x <;> simp only [Bool.false_eq_true,↓reduceIte] <;>
    linarith [miss_nonneg D r h false,miss_nonneg D r g true]

end D0Audit.Splitter.Board.Retention
