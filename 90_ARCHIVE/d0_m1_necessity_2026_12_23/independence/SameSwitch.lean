import RoleOrder

/-! Same real monomial switch in all four places. The phases on the
two coincident arms and on all inactive commands are arbitrary signs. -/
namespace D0.Independent.Echo.Oriented
open D0GRExecution Frame Finset
noncomputable section
abbrev Pair := Bool × Bool
abbrev Other := Bool → Pair → Bool

def note (s : Device) (other : Other) (u : Bool) (x : Pair) :=
  if u && (x.1 != x.2) then phase s x.1 else other u x

def four (s : Device) (other : Other) (u v : Bool) (x : Pair) :=
  let y := pass_pair u x
  let z := pass_pair v y
  let t := pass_pair v z
  note s other u x ^^ note s other v y ^^ note s other v z ^^ note s other u t

def old (u v : Bool) (x : Pair) := (u != v) && (x.1 != x.2)

/-- On the classical word the first field cycle has moved a
retained letter precisely on the event with this phase. -/
theorem former : ∀ u v x, old u v x = ((pass_pair v (pass_pair u x)).1 != x.1) := by
  decide +kernel

theorem price (s : Device) (other : Other) (u v : Bool) (x : Pair) :
    four s other u v x = ((s.1 != s.2) && old u v x) := by
  obtain ⟨a,c⟩ := x
  cases u <;> cases v <;> cases a <;> cases c <;>
    simp [four,old,note,pass_pair,phase] <;> cases s.1 <;> cases s.2 <;> simp

theorem same_device (s : Device) (h : keeps s) (other : Other) (u v : Bool) (x : Pair) :
    four s other u v x = old u v x := by
  rw [price,show (s.1 != s.2) = true from bne_iff_ne.mpr ((criterion s).mp h)]
  simp

/-- The undo after V with *inverse* devices at v,u always cancels. -/
theorem undo (s : Device) (other : Other) (u v : Bool) (x : Pair) :
    let y := pass_pair u x
    let z := pass_pair v y
    let t := pass_pair v z
    (note s other u x ^^ note s other v y ^^ note s other v t ^^
      note s other u (pass_pair u t)) = false := by
  have idem (a : Bool) (b : Pair) : pass_pair a (pass_pair a b) = b := by
    cases a <;> rfl
  dsimp only
  rw [idem,idem]
  grind

variable {X : Type} [Fintype X] (g : Gate) (d : X → Bool) (w : X → ℝ)

def fail := 1 - common (beginAt g d w false false) (beginAt g d w true false)^2

theorem exact_loss (unit : ∑ x, w x^2 = 1) :
    fail g d w = 4*g.b^2*Instrument.mass d w*(1-g.b^2*Instrument.mass d w) := by
  have e : g.a*g.a = 1-g.b^2 := by nlinarith only [g.one]
  simp only [fail,beginAt,Bool.false_eq_true,↓reduceIte,inner_basis,difference d w unit,e]
  ring

theorem accepts (unit : ∑ x, w x^2 = 1) (live : ∀ x, w x ≠ 0) :
    fail g d w = 0 ↔ ∀ x, d x ≠ true := by
  have up : Instrument.mass d w ≤ 1 := calc
    _ ≤ ∑ x, w x^2 := sum_le_sum fun x _ => by
      split <;> first | exact le_rfl | exact sq_nonneg _
    _ = 1 := unit
  have pos := sq_pos_of_pos g.pos
  have bound := mul_le_of_le_one_right pos.le up
  have rest : 0 < 1-g.b^2*Instrument.mass d w := by nlinarith only [g.one,g.ordered,pos,bound]
  rw [exact_loss g d w unit, ← mass_zero d w live]
  simp [pos.ne',rest.ne']

end
end D0.Independent.Echo.Oriented
