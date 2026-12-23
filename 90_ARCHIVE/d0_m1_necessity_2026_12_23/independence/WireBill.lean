import Join

/-! Reverse use of a socket. Nonreciprocal unknown paid codes are
allowed. Apply the same two aggregate coding inequalities to the
*connecting moves only*, not to the hidden motion inside each arm. -/
namespace D0.Independent.Join
open D0GRExecution
noncomputable section
variable {X : Type} [Fintype X] {L : Law X}

structure Connection (L : Law X) where
  r : Bool → X → ℝ
  s : Bool → X → ℝ
  u : Bool → X → ℝ
  a : Bool → ℝ
  positive : ∀ t, 0 < a t
  gross : ∀ t x, 0 < r t x
  start : ∀ t x, L.μ x ≤ s t x
  finish : ∀ t x, L.μ x ≤ u t x

namespace Connection
variable (c : Connection L)

/-- Direct branch A may have any measured fee a in amplitude.
r is the B branch code mass in units of its *conditional* source. -/
def power (t : Bool) (x : X) := (c.r t x / c.a t)^2 / (c.s t x * c.u t x)

def limit := ∀ t, ∑ x, c.r t x ≤ c.a t

theorem double (h : ∀ t, ∑ x, c.r t x ≤ c.a t ^ 2)
    (passive : ∀ t, c.a t ≤ 1) : c.limit := by
  intro t
  exact (h t).trans (pow_le_of_le_one (c.positive t).le (passive t) (by decide))

theorem paid (u v : Cut L) (go : u.forwards v (c.power true))
    (back : v.forwards u (c.power false)) (budget : c.limit) :
    ∀ t x, c.r t x / c.a t = L.μ x ∧ c.s t x = L.μ x ∧ c.u t x = L.μ x := by
  apply passive_bill L.μ (fun t x => c.r t x / c.a t) c.s c.u c.power L.support L.mass
    (fun t x => div_pos (c.gross t x) (c.positive t)) _ c.start c.finish
    (fun _ _ => rfl) (fun _ => 1) (fun _ => one_pos)
  · intro x
    rw [Fintype.prod_bool,u.product v go back]
  · simp
  intro t
  rw [← Finset.sum_div,div_le_iff₀ (c.positive t),one_mul]
  exact budget t

theorem neutral (u v : Cut L) (go : u.forwards v (c.power true))
    (back : v.forwards u (c.power false)) (budget : c.limit) :
    u.head = v.head ∧ u.tail = v.tail := by
  refine u.equal v go fun x => ?_
  obtain ⟨r,s,t⟩ := c.paid u v go back budget true x
  rw [power,r,s,t,pow_two,div_self (mul_pos (L.support _) (L.support _)).ne']

end Connection

namespace Cut

/-- Even reciprocity can be replaced by an order comparison with A.
Once both origin tests pass this sign condition is also necessary. -/
theorem no_opposite (u v : Cut L) {w r : X → ℝ} (go : u.forwards v w)
    (back : v.forwards u r) :
    (∀ x, 0 ≤ (w x-1)*(r x-1)) ↔ u.head = v.head := by
  constructor
  · intro h
    refine (u.equal v go fun x => ?_).1
    have a := (u.relation v w).mp go x
    have z : 0 < w x := pos_of_mul_pos_right (a.symm ▸ v.pos x) (u.pos x).le
    have t := mul_nonneg z.le (h x)
    apply sub_eq_zero.mp
    apply sq_eq_zero_iff.mp
    apply le_antisymm _ (sq_nonneg _)
    have q := congrArg (fun y => w x*y) (u.product v go back x)
    dsimp at q
    linarith only [t,u.product v go back x,q]
  intro e x
  have h := (u.relation v w).mp go x
  rw [← e] at h
  have z : w x = 1 := mul_left_cancel₀ (u.pos x).ne' (h.trans (mul_one _).symm)
  simp [z]

end Cut
end
end D0.Independent.Join
