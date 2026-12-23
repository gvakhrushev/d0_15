import Collisions

/-!
Only completed runs. At an intermediate socket we write head and tail
relative to the same unbroken reference arm. No probability reading at
the socket, fresh input from the waiting subspace, or division by the
frequency of a selected success is used.
-/
namespace D0.Independent.Join
open D0GRExecution D0.Foundation.VerifiabilityNecessity
noncomputable section

structure Law (X : Type) [Fintype X] where
  a : ℝ
  b : ℝ
  μ : X → ℝ
  left : 0 < a
  right : 0 < b
  total : a+b=1
  support : ∀ x, 0 < μ x
  mass : ∑ x, μ x = 1

variable {X : Type} [Fintype X]
namespace Law
variable (L : Law X)

def source : Option X → ℝ
  | none => L.a
  | some x => L.b * L.μ x

def factor (f : X → ℝ) := L.a + L.b * ∑ x, L.μ x * f x

def seen (f : X → ℝ) : Option X → ℝ
  | none => L.a / L.factor f
  | some x => L.b * L.μ x * f x / L.factor f

/-- Verified old labels, now including A at the *ordinary* last receipt. -/
def returned (f : X → ℝ) := L.source = L.seen f

theorem compare (f : X → ℝ) (P : VerificationProtocol) (M : VerificationContract P)
    (read : Option X → P.State) (one : Function.Injective read)
    (l : P.Line) (c : P.Catalogue) :
    distance P read l c L.source (L.seen f) ≤ 0 ↔ L.returned f :=
  same_law P M read one l c _ _

theorem test (f : X → ℝ) : L.returned f ↔ ∀ x, f x = 1 := by
  constructor
  · intro h
    have e : L.a = L.a / L.factor f := congrFun h none
    have d : L.factor f ≠ 0 := by
      intro z
      rw [z,div_zero] at e
      exact L.left.ne' e
    have t : L.factor f = 1 :=
      mul_left_cancel₀ L.left.ne' (by rw [(eq_div_iff d).mp e,mul_one])
    intro x
    have s : L.b*L.μ x = L.b*L.μ x*f x / L.factor f := congrFun h (some x)
    rw [t,div_one] at s
    exact mul_left_cancel₀ (mul_pos L.right (L.support x)).ne'
      (by rw [mul_one]; exact s.symm)
  intro h
  have t : L.factor f = 1 := by simp [factor,h,L.mass,L.total]
  funext x
  cases x <;> simp [seen,source,h,t]

end Law

/-- Same conditional mass μ on the socket alphabet. The opposite
socket has already been indexed by the proposed matching of names. -/
structure Cut (L : Law X) where
  head : X → ℝ
  tail : X → ℝ
  pos : ∀ x, 0 < head x
  endpos : ∀ x, 0 < tail x
  direct : L.returned fun x => head x * tail x

namespace Cut
variable {L : Law X} (u v : Cut L)

theorem intact (x : X) : u.head x * u.tail x = 1 := (L.test _).mp u.direct x

def forwards (w : X → ℝ) :=
  L.returned fun x => u.head x * w x * v.tail x

theorem relation (w : X → ℝ) :
    u.forwards v w ↔ ∀ x, u.head x * w x = v.head x := by
  unfold forwards
  rw [L.test]
  refine forall_congr' fun x => ?_
  constructor
  · intro h
    exact mul_right_cancel₀ (v.endpos x).ne' (h.trans (v.intact x).symm)
  intro e
  rw [e,v.intact]

theorem product {w r : X → ℝ} (go : u.forwards v w) (back : v.forwards u r) (x : X) :
    w x * r x = 1 := by
  refine mul_left_cancel₀ (u.pos x).ne' ?_
  rw [← mul_assoc,(u.relation v w).mp go x,(v.relation u r).mp back x,mul_one]

theorem equal {w : X → ℝ} (go : u.forwards v w) (one : ∀ x, w x = 1) :
    u.head = v.head ∧ u.tail = v.tail := by
  have e : u.head = v.head := by
    funext x
    simpa only [one,mul_one] using (u.relation v w).mp go x
  refine ⟨e,?_⟩
  funext x
  apply mul_left_cancel₀ (u.pos x).ne'
  rw [u.intact,e,v.intact]

/-- Exact reciprocity only on the diagnostic cable, after normalizing
by the reference travelling through it. No premise that its gain is one. -/
theorem reciprocal {w : X → ℝ} (go : u.forwards v w) (back : v.forwards u w) :
    u.head = v.head ∧ u.tail = v.tail := by
  apply u.equal v go
  intro x
  have h := u.product v go back x
  have a := (u.relation v w).mp go x
  have z : 0 < w x := pos_of_mul_pos_right (a.symm ▸ v.pos x) (u.pos x).le
  nlinarith

end Cut
end
end D0.Independent.Join
