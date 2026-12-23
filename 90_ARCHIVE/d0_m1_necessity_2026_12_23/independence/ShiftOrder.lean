import SingleCall

/-! A first role and the role produced from it. Which came first?
The later preparation is compared after the actual idle drift.
There is no assumption of linear hidden dynamics in the collision. -/
namespace D0.Independent.Echo.Single
open D0.Foundation.EmpiricalTheoryFactorization
noncomputable section

variable {X : Type} (S N : X → X) (z y : X)

/-- At consecutive positions present (z,Sz) or (y,Nz), where
Ny = Sz. A common command is applied to both. Examples include
opposite initial roles C,D and D,C, with hidden state attached. -/
def order : EmpiricalTheory where
  State := Bool × Bool
  Catalogue := Unit
  Test := Unit
  Outcome := X × X
  observe i _ _ :=
    let f := if i.2 then S else N
    if i.1 then (f y, f (N z)) else (f z, f (S z))

def reads := Frame.descends (order S N z y) (fun i => i.1)

theorem forced (transport : N y = S z) (retained : reads S N z y) : S (S z) ≠ N (N z) := by
  intro eq
  have same : signature (order S N z y) (false,true) = signature (order S N z y) (true,false) := by
    funext _ _
    change (S z,S (S z)) = (N y,N (N z))
    rw [eq,transport]
  exact Bool.false_ne_true ((Frame.sameClass (order S N z y) _).mp retained _ _ same)

/-- When idle preserves the preparation, order is readable exactly
when the two activations do not restore that preparation. -/
theorem stationary (inj : Function.Injective S) : reads S id z (S z) ↔ S (S z) ≠ z := by
  refine ⟨forced S id z (S z) rfl,?_⟩
  rw [reads,Frame.sameClass]
  intro neq i j h
  have separate : S z ≠ z := fun e => neq (by rw [e,e])
  have k := congrFun (congrFun h ()) ()
  obtain ⟨a,b⟩ := i
  obtain ⟨c,d⟩ := j
  cases a <;> cases b <;> cases c <;> cases d <;>
    simp [signature,order,neq,Ne.symm neq,separate,Ne.symm separate,inj.eq_iff] at k ⊢

end
end D0.Independent.Echo.Single
