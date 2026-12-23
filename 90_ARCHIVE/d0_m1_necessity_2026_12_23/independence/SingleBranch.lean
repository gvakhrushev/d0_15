import OrderCost

/-!
When the entire old reference A can be issued at its own original end,
only B is spliced. Its connector needs just the ordinary conditional code
inequality. Work with the *absolute* future on B, leaving the unknown
attenuation on the completed original history in the head.
-/
namespace D0.Independent.Join
open D0GRExecution
noncomputable section
variable {X : Type} [Fintype X] {L : Law X}

def unitRef : Reference := ⟨1,one_pos⟩

theorem unitTest (L : Law X) : unitRef.tested L unitRef := by
  exact ⟨1,1,(Reference.splice _ _ _ _).mpr (mul_one _),
    (Reference.splice _ _ _ _).mpr (mul_one _),by simp⟩

def Cut.finalA (u : Cut L) (H : Reference) : Cut L where
  head x := u.head x / H.future
  tail x := u.tail x * H.future
  pos x := div_pos (u.pos x) H.pos
  endpos x := mul_pos (u.endpos x) H.pos
  direct := (L.test _).mpr fun x => by
    rw [← mul_div_right_comm, ← mul_assoc, mul_div_cancel_right₀ _ H.pos.ne',u.intact]

variable {I : Type} [Fintype I] [DecidableEq I] {N : Law (PairName I)}

def Step.single (s : Step N) : Step N where
  enter := s.enter.finalA s.earlier
  leave := s.leave.finalA s.later
  earlier := unitRef
  later := unitRef

theorem Step.same_edge (s : Step N) (x y : PairName I) :
    s.single.raw x y = s.raw x y := by
  unfold raw base single Reference.charge Cut.finalA unitRef
  dsimp
  field_simp [s.earlier.pos.ne',s.later.pos.ne',(s.enter.pos x).ne']

/-- A whole purchased connector of d successive moves. The same
names are traced through each intermediate permutation. Even permanent
attenuation at reception can only reduce the observed power. -/
structure Cable (L : Law X) (g : Equiv.Perm X) where
  T : Type
  [finite : Fintype T]
  r : T → X → ℝ
  s : T → X → ℝ
  u : T → X → ℝ
  actual : X → ℝ
  paid : ∀ t x, 0 < r t x
  count : ∀ t, ∑ x, r t x ≤ 1
  start : ∀ t x, L.μ x ≤ s t x
  finish : ∀ t x, L.μ x ≤ u t x
  live : ∀ x, 0 < actual x
  noGain : ∀ x, actual x ≤ ∏ t, (r t x)^2/(s t x * u t x)
  mass : ∀ x, L.μ (g x) = L.μ x
attribute [instance] Cable.finite

namespace Cable
variable {g : Equiv.Perm X} (c : Cable L g)

/-- Power on a completed B-only crossing relative to the unchanged
whole A. The two cuts are already expressed as finalA. -/
def joined (u v : Cut L) := u.forwards (v.via g) c.actual

def average := ∑ x, L.μ x * Real.log (c.actual x)

theorem unit (h : 0 ≤ c.average) (x : X) : c.actual x = 1 := by
  have m := passive_bill L.μ c.r c.s c.u (fun t x => (c.r t x)^2/(c.s t x*c.u t x))
    L.support L.mass c.paid c.count c.start c.finish (fun _ _ => rfl)
    c.actual c.live c.noGain h
  have z (y : X) : c.actual y ≤ 1 := by
    apply (c.noGain y).trans_eq
    apply Finset.prod_eq_one
    intro t _
    obtain ⟨a,b,d⟩ := m t y
    rw [a,b,d,pow_two,div_self (mul_pos (L.support y) (L.support y)).ne']
  apply le_antisymm (z x)
  by_contra! e
  apply not_lt_of_ge h
  apply Finset.sum_neg' _ ⟨x,Finset.mem_univ _,
    mul_neg_of_pos_of_neg (L.support x) (Real.log_neg (c.live x) e)⟩
  exact fun y _ => mul_nonpos_of_nonneg_of_nonpos (L.support y).le
    (Real.log_nonpos (c.live y).le (z y))

theorem nonpositive : c.average ≤ 0 := by
  by_contra! h
  have e := c.unit h.le
  simp [average,e] at h

def level (u : Cut L) := ∑ x, L.μ x * Real.log (u.head x)

theorem balance {u v : Cut L} (a : c.joined u v) :
    level u + c.average = level v := by
  unfold level average
  rw [← Finset.sum_add_distrib]
  refine Fintype.sum_equiv g _ _ fun x => ?_
  have e : u.head x * c.actual x = v.head (g x) := (Cut.relation _ _ _).mp a x
  rw [← mul_add,← Real.log_mul (u.pos x).ne' (c.live x).ne',e,c.mass]

theorem dominated {u v : Cut L} (a : c.joined u v) : level v ≤ level u :=
  (c.balance a).symm.trans_le (add_le_of_nonpos_right c.nonpositive)

theorem close {u v : Cut L} (a : c.joined u v) (h : level u ≤ level v) :
    u.Link v g := by
  have f := c.balance a
  have e := c.unit (by linarith only [f,h])
  have k := (u.equal (v.via g) a e).1
  refine .order c.actual c.actual (fun _ => mul_self_nonneg _) a ?_
  apply (Cut.relation _ _ _).mpr
  intro x
  rw [e,mul_one,k]

theorem self {u : Cut L} (a : c.joined u u) : u.Link u g := c.close a le_rfl

theorem away {u v : Cut L} {g' : Equiv.Perm X} (b : Cable L g')
    (a : c.joined u v) (r : b.joined v u) : u.Link v g :=
  c.close a (b.dominated r)

end Cable
end
end D0.Independent.Join
