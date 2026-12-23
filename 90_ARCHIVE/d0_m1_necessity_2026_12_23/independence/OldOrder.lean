import RoleOrder

/-! Only the original order of positive pairs with a common unknown
polarity is queried. Neither the individual signs nor even a signed
answer are required. -/
namespace D0.Independent.Echo.Oriented
open D0.Foundation.EmpiricalTheoryFactorization

def twin (s : Device) : EmpiricalTheory where
  State := Bool × Bool × Bool
  Catalogue := Unit
  Test := Unit
  Outcome := Labels
  observe r _ _ := moved s r.1 (r.2.1,r.2.2,r.2.2)

def earlier (s : Device) := Frame.descends (twin s) (fun r => r.2.1)

theorem two_inputs (s : Device) : earlier s ↔ keeps s := by
  rw [earlier,Frame.sameClass,keeps,Frame.sameClass]
  constructor
  · intro e
    suffices h : keeps s from (Frame.sameClass (receipt s) _).mp h
    rw [criterion]
    intro eq
    have k : signature (twin s) (true,false,false) =
        signature (twin s) (false,true,s.1) := by
      funext _ _
      change moved s true (false,false,false) = moved s false (true,s.1,s.1)
      simp [moved,phase,eq]
    exact Bool.false_ne_true (e _ _ k)
  intro h x y eq
  have k := h (x.1,x.2.1,x.2.2,x.2.2) (y.1,y.2.1,y.2.2,y.2.2) eq
  simpa [verdict] using k

/-- Even a disjunction of comparisons with non-constant answers
depending on the old order must distinguish the two orders. -/
theorem informative (s : Device) {Y : Type} (g : Bool → Y) (diff : g false ≠ g true) :
    Frame.descends (twin s) (fun r => g r.2.1) ↔ keeps s := by
  rw [← two_inputs,earlier,Frame.sameClass,Frame.sameClass]
  have inj : Function.Injective g := by
    intro a b eq
    cases a <;> cases b <;> first | rfl | exact False.elim (diff eq) | exact False.elim (diff eq.symm)
  exact ⟨fun h i j k => inj (h i j k), fun h i j k => congrArg g (h i j k)⟩

/-- With a guaranteed positive input sign, changing both signs
jointly can transmit the command and still square to identity. -/
theorem known_source : (¬ keeps (true,true)) ∧ ∀ u i,
    let a := moved (true,true) u (i,false,false)
    (a.1 ^^ a.2.1) = i := by
  rw [criterion]
  decide +kernel

end D0.Independent.Echo.Oriented
