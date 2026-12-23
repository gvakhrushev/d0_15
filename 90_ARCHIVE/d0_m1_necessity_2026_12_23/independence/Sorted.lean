import Probe

/-! Load the suffix detector into actual occupied ranks, including all
scratch and terminal places. Use only the permutation existence results in §7. -/
namespace D0.Independent
open D0GRExecution D0.GRFinish
noncomputable section

namespace Probe
variable {x : ℝ} (a : Probe x)

def tailRanks :=
  Finset.univ.filter fun i : Fin a.q.size => a.q.size ≤ i.val + Order.H a.q

theorem tail_card : a.tailRanks.card = Order.H a.q := by
  have le : Order.H a.q ≤ a.q.size := by
    have h := Finset.card_le_univ a.q.left
    have h' := Finset.card_le_univ a.q.right
    simp only [Fintype.card_fin] at *
    unfold Order.H
    omega
  refine (Finset.card_bij (fun (i : Fin a.q.size) _ => a.q.size-1-i.val)
    (t := Finset.range (Order.H a.q)) ?_ ?_ ?_).trans (Finset.card_range _)
  · intro i hi
    have hi' := (Finset.mem_filter.mp hi).2
    apply Finset.mem_range.mpr
    dsimp only
    omega
  · intro i _ j _ e
    apply Fin.ext
    dsimp only at e
    omega
  · intro j hj
    have h := Finset.mem_range.mp hj
    refine ⟨⟨a.q.size - 1 - j, by omega⟩, Finset.mem_filter.mpr
      ⟨Finset.mem_univ _,?_⟩,?_⟩ <;> dsimp <;> omega

def sorted (p : Order a.q) : Prop :=
  ∀ i m, p.send i false m = m ∧ p.send i true m = a.sent i.val m

theorem load : ∃ p : Order a.q, a.sorted p := by
  obtain ⟨u,hu⟩ := (blind_minimum a.q.left a.q.right).2
  dsimp only at hu
  let A := a.q.left.image u
  let B := a.q.right
  let D := (A \ B) ∪ (B \ A)
  have sep : Disjoint (A \ B) (B \ A) := by
    exact Finset.disjoint_left.mpr fun _ i j => (Finset.mem_sdiff.mp i).2
      (Finset.mem_sdiff.mp j).1
  have dh : D.card = a.tailRanks.card := by
    rw [a.tail_card, Finset.card_union_of_disjoint sep]
    exact hu
  obtain ⟨v,hv⟩ := (exact_same_ranks D a.tailRanks).2 dh
  let l := u.trans v
  have la : a.q.left.image l = A.image v := by
    unfold A
    rw [Finset.image_image]
    rfl
  have mem (i : Fin a.q.size) :
      a.q.size ≤ i.val + Order.H a.q ↔
        (i ∈ a.q.left.image l ∧ i ∉ a.q.right.image v) ∨
        (i ∈ a.q.right.image v ∧ i ∉ a.q.left.image l) := by
    have h : a.q.size ≤ i.val + Order.H a.q ↔ i ∈ a.tailRanks := by
      simp [tailRanks]
    rw [h,← hv,la,← v.apply_symm_apply i]
    simp only [D,Finset.mem_image,v.injective.eq_iff,exists_eq_right,
      Finset.mem_union,Finset.mem_sdiff,B]
  let flip : Equiv.Perm Bool := ⟨Bool.not,Bool.not,by decide,by decide⟩
  refine ⟨⟨l,v,fun i => if i ∈ a.q.left.image l then Equiv.refl _ else flip⟩,?_⟩
  intro i m
  by_cases h : i ∈ a.q.left.image l <;> by_cases k : i ∈ a.q.right.image v <;>
    simp [Order.send,delivered,sent,mem,h,k,flip,-Finset.mem_image]

def challenge (p : Order a.q) (i : Fin a.q.size) (m old fresh : Bool) :=
  let b := p.send i true m
  (pass_pair (true && marked (fun _ => false) b true m)
    (pass_pair (true && false) (old,fresh))).2

/-- The very two switches, on the prepared h₀=h₁=AB input, at a fixed
polarity m and fixed old letter. Only the choice of c varies. -/
theorem tested (p : Order a.q) (ok : a.sorted p)
    (i : Fin a.q.size) (addr : i.val = a.anchor) (m old : Bool) :
    a.challenge p i m old false ≠ a.challenge p i m old true ↔ |x| ≤ a.τ := by
  have eq (b : Bool) : a.challenge p i m old b = a.read a.anchor m old b := by
    unfold challenge read
    dsimp only
    rw [paired_switch, (ok i m).2,addr]
    rfl
  rw [eq,eq,a.distinguishes]

end Probe
end
end D0.Independent
