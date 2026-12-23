import Flow

/-! Compare the actual transition given the entire past with the
transition seen from the occupied input only. Missing combinations
are permitted. No independence hypothesis is used. -/
namespace D0.Independent.Paths
open Finset D0GRExecution
noncomputable section
open scoped Classical
variable {H V E B : Type} [Fintype H]

structure Step (H V E B : Type) where
  before : B → V
  source : E → V
  target : E → V
  past : H → B
  edge : H → E
  linked : ∀ w, before (past w) = source (edge w)

namespace Step
variable (s : Step H V E B) (p : Flow H)

def input := s.source ∘ s.edge
def output := s.target ∘ s.edge
def pair (w : H) := (s.past w,s.edge w)

def independent (v : B × E) :=
  if s.source v.2 = s.before v.1 then
    p.atName s.past v.1 * p.atName s.edge v.2 / p.atName s.input (s.before v.1)
  else 0

omit [Fintype H] in
theorem same_source (w : H) : s.input w = s.before (s.past w) :=
  (s.linked w).symm

theorem budget (b : B) (h : b ∈ names s.past) :
    ∑ e ∈ names s.edge, s.independent p (b,e) = p.atName s.past b := by
  obtain ⟨w,_,rfl⟩ := mem_image.mp h
  have z := p.seen s.input _ (s.same_source w ▸ used s.input w :
    s.before (s.past w) ∈ names s.input)
  simp only [independent]
  rw [← sum_filter,← sum_div,← mul_sum,Flow.coarse]
  exact mul_div_cancel_right₀ _ z.ne'

theorem sums : ∑ v ∈ names s.pair, s.independent p v ≤ 1 := by
  let r := (names s.past) ×ˢ (names s.edge)
  have sub : names s.pair ⊆ r := by
    intro v hv
    letI : DecidableEq (B × E) := fun _ _ => Classical.propDecidable _
    obtain ⟨w,_,rfl⟩ := mem_image.mp hv
    exact mem_product.mpr ⟨used s.past w,used s.edge w⟩
  have b : ∑ v ∈ r, s.independent p v = 1 := by
    rw [sum_product]
    exact (sum_congr rfl (s.budget p)).trans (p.weight _)
  rw [← b]
  apply sum_le_sum_of_subset_of_nonneg sub
  intro v hv _
  obtain ⟨i,j⟩ := mem_product.mp hv
  unfold independent
  split
  · apply div_nonneg (mul_pos (p.seen _ _ i) (p.seen _ _ j)).le
    exact sum_nonneg fun w _ => (p.live w).le
  exact le_rfl

def memory (w : H) := p.m s.past w * p.m s.edge w / p.m s.input w / p.m s.pair w

theorem live (w : H) : 0 < s.memory p w :=
  div_pos (div_pos (mul_pos (p.pos _ _) (p.pos _ _)) (p.pos _ _)) (p.pos _ _)

theorem spends : ∑ w, p.p w * s.memory p w ≤ 1 := by
  refine le_trans (le_of_eq ?_) ((p.all s.pair (s.independent p)).trans_le (s.sums p))
  refine sum_congr rfl fun w _ => ?_
  have i : s.independent p (s.pair w) =
      p.m s.past w * p.m s.edge w / p.m s.input w := by
    simp only [independent,pair,(s.linked w).symm,ite_true]
    rw [s.linked w]
    rfl
  rw [Flow.spread,i,memory,← mul_div_assoc]

theorem out (w : H) : p.m s.edge w ≤ p.m s.output w :=
  p.order _ _ w fun _ e => congrArg s.target e

theorem prior (w : H) : p.m s.edge w ≤ p.m s.input w :=
  p.order _ _ w fun _ e => congrArg s.source e

theorem unique (eq : ∀ w, p.m s.edge w = p.m s.output w)
    {v w : H} (h : s.output v = s.output w) : s.edge v = s.edge w :=
  p.recover _ _ w (fun _ e => congrArg s.target e) (eq w) v h

end Step
end
end D0.Independent.Paths
