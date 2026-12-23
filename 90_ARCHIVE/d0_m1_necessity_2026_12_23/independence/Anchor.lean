import NamedLink

/-!
Raw reference power cannot be inferred from simultaneous crossings on
both branches. Replace the unbranched tail alone. The other old branch,
including its failures, is now the reference. Compare two adjacent cuts.
-/
namespace D0.Independent.Join
noncomputable section
variable {X : Type} [Fintype X]

def Law.anchor (L : Law X) : Law Unit where
  a := L.b
  b := L.a
  μ _ := 1
  left := L.right
  right := L.left
  total := by rw [add_comm,L.total]
  support _ := one_pos
  mass := by simp

structure Reference where
  future : ℝ
  pos : 0 < future

namespace Reference

/-- B is left intact. A takes the prefix of the target and the
suffix of the source. w is the splice power on A relative to B. -/
def switch (L : Law X) (u v : Reference) (w : ℝ) :=
    L.anchor.returned fun _ => u.future * w / v.future

theorem splice (L : Law X) (u v : Reference) (w : ℝ) :
    switch L u v w ↔ u.future * w = v.future := by
  simp [switch,Law.test,div_eq_iff v.pos.ne']

def socket (L : Law X) (u : Reference) : Cut L.anchor where
  head _ := u.future
  tail _ := u.future⁻¹
  pos _ := u.pos
  endpos _ := inv_pos.mpr u.pos
  direct := (L.anchor.test _).mpr fun _ => mul_inv_cancel₀ u.pos.ne'

theorem same (L : Law X) (u v : Reference) (w r : ℝ)
    (go : switch L u v w) (back : switch L v u r)
    (sign : 0 ≤ (w-1)*(r-1)) : u.future = v.future := by
  have a : (u.socket L).forwards (v.socket L) (fun _ => w) := by
    exact (Cut.relation _ _ _).mpr fun _ => (splice L u v w).mp go
  have b : (v.socket L).forwards (u.socket L) (fun _ => r) := by
    exact (Cut.relation _ _ _).mpr fun _ => (splice L v u r).mp back
  exact congrFun ((Cut.no_opposite _ _ a b).mp (fun _ => sign)) ()

def tested (L : Law X) (u v : Reference) :=
  ∃ w r, switch L u v w ∧ switch L v u r ∧ 0 ≤ (w-1)*(r-1)

theorem invariant {L : Law X} {u v : Reference} (h : tested L u v) :
    u.future = v.future := by
  obtain ⟨w,r,a,b,c⟩ := h
  exact same L u v w r a b c

def charge (u v : Reference) := u.future / v.future

theorem neighboring {L : Law X} {u v s t : Reference}
    (i : tested L u v) (j : tested L s t) : charge u s = charge v t := by
  rw [charge,charge,invariant i,invariant j]

end Reference
end
end D0.Independent.Join
