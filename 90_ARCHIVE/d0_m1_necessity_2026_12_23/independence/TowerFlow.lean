import ExchangeFlow

/-! Application to continued_detector at the old last column.
W and T are the two distinct inclusions. The only new obstruction
comes from the actual last swap on the new lists. -/
namespace D0.Independent.Paths.Release
open Matrix D0GRExecution
noncomputable section
variable {I X Y Z : Type} [Fintype I] [DecidableEq I] [Fintype X]
  [Fintype Y] [Fintype Z] [DecidableEq Y] [DecidableEq Z]
  (r : Release I X)

def insert (v : I → X → ℝ) : Matrix (I × X) I ℝ :=
  Matrix.of fun u i => if u.1 = i then v i u.2 else 0

def change := insert (fun i => r.entry i ∘ r.swap i) - insert r.entry

omit [Fintype X] in
theorem continues (m : I → ℝ) (pos : ∀ i, 0 < m i) :
    r.signal m = 0 ↔ r.change = 0 := by
  rw [r.one m pos,change,sub_eq_zero]
  constructor
  · exact fun e => congrArg insert (funext e)
  intro e i
  funext x
  simpa [insert] using congrArg (fun H : Matrix (I × X) I ℝ => H (i,x) i) e

theorem inherited (m : I → ℝ) (pos : ∀ i, 0 < m i) (found : r.signal m = 0)
    (u p q : Matrix Y Y ℝ) (U P Q : Matrix Z Z ℝ) (T W : Matrix Z Y ℝ)
    (A : Matrix Z (I × X) ℝ) (G : Matrix I Y ℝ)
    (column : U*T - W*u = A*r.change*G)
    (left : Uᴴ*U = 1) (right : u*uᴴ = 1)
    (sp : pᴴ=p) (sq : qᴴ=q) (sP : Pᴴ=P) (sQ : Qᴴ=Q)
    (seen : P*T=T*p) (old : Q*W=W*q)
    (before : Q*T=W*q) (after : T*q=W*q) :
    let D := Q*U*P
    let d := q*u*p
    Tᴴ * D = d*Tᴴ ∧ Tᴴ * (Dᴴ*D) = (dᴴ*d)*Tᴴ := by
  rw [(r.continues m pos).mp found,Matrix.mul_zero,Matrix.zero_mul,sub_eq_zero] at column
  exact continued_detector u p q U P Q T W column left right sp sq sP sQ seen old before after

end
end D0.Independent.Paths.Release
