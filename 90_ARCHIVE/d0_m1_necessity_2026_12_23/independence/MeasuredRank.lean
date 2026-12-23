import Contrast
import RankWeights

/-! The costs on the two versions are obtained before choosing
the orders. They come from actual command transitions, not from a
postulated metric on rank errors. -/
namespace D0.Independent.Echo.Single.Trial
open D0.GRFinish D0GRExecution Finset
noncomputable section
open scoped Classical
local instance priceView (H : Type) [NormedAddCommGroup H] [InnerProductSpace ℂ H] :
    InnerProductSpace ℝ H := InnerProductSpace.rclikeToReal ℂ H
variable {I : Type} {q : I → Reading} (b : Trial q)

abbrev Cell {I : Type} (q : I → Reading) := Σ j, Fin (q j).size × Bool

def place (x : b.X) : Cell q := ⟨(b.hit x).j,(b.hit x).rank,(b.hit x).version⟩

def amount (x : b.X) :=
  if (b.hit x).enabled && (b.hit x).issued then
    b.w x^2 * ‖b.out x true-b.out x false‖^2
  else 0

def weight (j : I) (i : Fin (q j).size) (s : Bool) :=
  ∑ x with b.place x = ⟨j,i,s⟩, b.amount x

theorem nn (x : b.X) : 0 ≤ b.amount x := by unfold amount; split <;> positivity

theorem weight_nonneg (j : I) (i : Fin (q j).size) (s : Bool) :
    0 ≤ b.weight j i s := sum_nonneg fun _ _ => b.nn _

theorem detectable (g : Gate) (j : I) (i : Fin (q j).size) (s : Bool) :
    0 < b.weight j i s ↔ ∃ x, b.place x = ⟨j,i,s⟩ ∧
      (b.hit x).enabled = true ∧ (b.hit x).issued = true ∧ b.distinct g x := by
  rw [lt_iff_le_and_ne,and_iff_right (b.weight_nonneg j i s),ne_comm]
  simp only [weight,ne_eq,sum_eq_zero_iff_of_nonneg (fun x _ => b.nn x),mem_filter,
    mem_univ,true_and,not_forall]
  apply exists_congr
  intro x
  rw [b.contrast]
  by_cases h : (b.hit x).enabled = true ∧ (b.hit x).issued = true
  · simp [amount,h.1,h.2,b.live,sub_eq_zero]
  simp [amount,h,← and_assoc]

variable (p : ∀ j, Order (q j))

def wrong (c : Cell q) := (p c.1).send c.2.1 c.2.2 false

theorem actual (normal : b.blank) (x : b.X) :
    b.w x^2 * ‖b.receipt-b.vector p x‖^2 =
      if wrong p (b.place x) then b.amount x else 0 := by
  have h := controls (b.hit x) p
  have e := (p (b.hit x).j).error_eq (b.hit x).rank (b.hit x).version (b.hit x).m
  have flag : first (b.hit x) ≠ last (b.hit x) p ↔
      (b.hit x).enabled = true ∧ (b.hit x).issued = true ∧ wrong p (b.place x) = true := by
    simp only [ne_eq,h,Classical.not_imp,e,wrong,place]
  rw [← normal x,base,vector,amount]
  by_cases yes : wrong p (b.place x) = true
  · simp only [yes,↓reduceIte,Bool.and_eq_true]
    by_cases on : (b.hit x).enabled = true ∧ (b.hit x).issued = true
    · rw [if_pos on]
      have d := flag.mpr ⟨on.1,on.2,yes⟩
      cases a : first (b.hit x) <;> cases k : last (b.hit x) p <;>
        first | rfl | (solve | rw [norm_sub_rev]) | simp [a,k] at d
    have equal := Classical.byContradiction (fun h => on ⟨(flag.mp h).1,(flag.mp h).2.1⟩)
    simp [equal,on]
  have equal := Classical.byContradiction (fun h => yes (flag.mp h).2.2)
  simp [equal,yes]

variable [Fintype I]

theorem partition (normal : b.blank) :
    change b.w b.receipt (b.vector p) = ∑ j, (p j).charge (b.weight j) := by
  unfold change
  simp only [b.actual p normal]
  rw [← sum_fiberwise _ b.place,Fintype.sum_sigma]
  apply sum_congr rfl
  intro j _
  rw [Fintype.sum_prod_type,Order.charge]
  apply sum_congr rfl
  intro i _
  have h (s : Bool) :
      (∑ x with b.place x = ⟨j,i,s⟩, if wrong p (b.place x) then b.amount x else 0) =
        (p j).sideCost (b.weight j) i s := by
    refine Eq.trans (b := ∑ x with b.place x = ⟨j,i,s⟩,
      if wrong p ⟨j,i,s⟩ then b.amount x else 0) (sum_congr rfl (fun x e => ?_)) ?_
    · rw [(mem_filter.mp e).2]
    unfold Order.sideCost wrong weight
    cases (p j).send i s false <;> simp
  rw [Fintype.sum_bool,h,h,add_comm]
  rfl

theorem between (g : Gate) (normal : b.blank) :
    let d := ∑ j, (p j).charge (b.weight j)
    g.a^2*g.b^2*d ≤ b.error g p ∧ b.error g p ≤ g.b^2*d := by
  dsimp only
  rw [← b.partition p normal,error]
  refine ⟨cost _ _ _ _ b.unit b.given (fun x => b.clean x _),?_⟩
  rw [exact_upper g b.w b.receipt (b.vector p) b.unit b.given (fun x => b.clean x _)]
  exact sub_le_self _ (by positivity)

end
end D0.Independent.Echo.Single.Trial
