import Permitted

/-! Read the original tables as reversible maps on all fillings.
Other registers may be recoded jointly with these maps. -/
namespace D0.Independent
open scoped BigOperators Classical
noncomputable section

namespace Order
variable {q : D0.GRFinish.Reading} (p : Order q) (i : Fin q.size)

theorem round (s m : Bool) : p.send i s (p.send i s m) = m := by
  cases m <;> cases e : p.send i s false <;> simp [p.opposite,e]

theorem changed (h : i ∈ p.blind) (s m : Bool) :
    p.send i s m ≠ p.send i (!s) m := by
  intro e
  have a := p.both i h s m
  have b := (congrArg (p.send i (!s)) (e.symm.trans a.symm))
  simp only [p.round] at b
  cases m <;> contradiction

theorem common (h : i ∉ p.blind) (s t m : Bool) :
    p.send i s m = p.send i t m := by
  rw [p.blind_iff,not_not] at h
  cases m <;> cases t <;> cases s <;> simp [p.opposite,h]

end Order

namespace Layout
variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x}
  (b : Layout v) (p : v.Plan)

def wordMap (r : b.Draw) (s w : b.Result) : b.Result :=
  b.served p r (fun u => (w u,s u))

def forward (r : b.Draw) (s : b.Result) : Equiv.Perm b.Result where
  toFun := b.wordMap p r s
  invFun := b.wordMap p r s
  left_inv w := by funext u; simp only [wordMap,served,Order.round]
  right_inv w := by funext u; simp only [wordMap,served,Order.round]

def test (Y : Type) : Batch (b.Result × Y) where
  R := b.Draw
  S := b.Result
  initial := fun _ => false
  prob _ := (Fintype.card b.Draw:ℝ)⁻¹
  pos _ := by positivity
  unit := by
    letI : Nonempty b.Draw := b.takes
    rw [Finset.sum_const,Finset.card_univ,nsmul_eq_mul,mul_inv_cancel₀]
    positivity
  run r s := Equiv.prodCongr (b.forward p r s) (Equiv.refl Y)
  clear r := b.free p r
  fixed r h s t w := by
    refine Prod.ext ?_ rfl
    funext u
    let i := b.slot u (r u)
    have ok : i.2 ∉ (p i.1).blind := fun k =>
      h u (Finset.mem_filter.mpr ⟨Finset.mem_univ _,k⟩)
    exact (p i.1).common i.2 ok (s u) (t u) (w.1 u)
  moves r h s w := by
    unfold free at h
    push Not at h
    obtain ⟨u,bad⟩ := h
    let i := b.slot u (r u)
    have d : i.2 ∈ (p i.1).blind := (Finset.mem_filter.mp bad).2
    refine ⟨fun a => !(s a),fun eq => ?_⟩
    exact (p i.1).changed i.2 d (s u) (w.1 u) (congrFun (congrArg Prod.fst eq) u)

theorem odds (Y : Type) : (b.test p Y).chance = b.available p := by
  rw [← b.proportion,Finset.expect_eq_sum_div_card,Finset.card_univ,
    div_eq_mul_inv,Finset.sum_mul]
  change (∑ r : b.Draw, if (b.test p Y).clear r then (b.test p Y).prob r else 0) = _
  refine Finset.sum_congr rfl fun r _ => ?_
  by_cases h : b.free p r <;> simp [test,h]

end Layout
end
end D0.Independent
