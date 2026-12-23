import GRFinish

/-!
An occupied memory H at two exchanges of the same two letters.
All controls and moves are expressed in the coordinates of the first exchange.
A command at the intermediate turn is pulled back through the actual return.
No supposition about the value of the field or the work enters these definitions.
-/
namespace D0.Response
open D0GRExecution
variable {H : Type}

/-- The two signals and the absence of a signal can be distinguished
on the prepared input. They act reversibly, including on the borrowed bits. -/
structure Turn (H : Type) where
  act : Bool → H → H
  again : ∀ b, Function.Involutive (act b)
  visible : ∀ b h, act b h ≠ h
  distinct : ∀ h, act false h ≠ act true h

def Preserved {Y : Type} (C : Turn H) (d : H → Y) (b : Bool) :=
  ∀ h, d (C.act b h) = d h

/-- The physical exchange can switch the working holder before
the response is computed. No assumption of a fixed table across holders. -/
def pair (C : Turn H) (d : H → Bool) (out : Bool → Bool) (h : H)
    (w : Bool × Bool) : Bool × Bool :=
  let mid := pass_pair (d h) w
  pass_pair (d (C.act (out mid.1) h)) mid

/-- Vary the preparation to hit the requested holder *after* the first W.
This covers arbitrary dependence of the signal on that holder. -/
theorem pair_iff (C : Turn H) (d : H → Bool) (b : Bool → Bool) :
    (∀ h w, (pair C d b h w).1 = w.1) ↔ ∀ β, Preserved C d (b β) := by
  constructor
  · intro ok β h
    have q := ok h (pass_pair (d h) (β,!β))
    cases h₀ : d h <;> cases h₁ : d (C.act (b β) h) <;> cases β <;>
      simp_all [pair,pass_pair]
  · intro ok h w
    unfold pair
    dsimp only
    rw [ok _ h]
    cases d h <;> simp [pass_pair]

def Moves (C : Turn H) (d : H → Bool) := ∃ b h, d (C.act b h) ≠ d h

/-- If a work comparison changes a real signal, a correct old output
forces the exchange control to be invariant under both signals. -/
theorem two_signals (C : Turn H) (d : H → Bool) (p q : Bool)
    (diff : p ≠ q) (a : Preserved C d p) (b : Preserved C d q) : ¬ Moves C d := by
  rintro ⟨s,h,bad⟩
  apply bad
  have cases' : s = p ∨ s = q := by cases s <;> cases p <;> cases q <;> tauto
  rcases cases' with rfl|rfl
  · exact a h
  · exact b h

/-- Reachability ignores the labels assigned to the stored patterns. -/
def Edge (C : Turn H) (h k : H) := ∃ b, C.act b h = k
def Connected (C : Turn H) := ∀ h k, Relation.ReflTransGen (Edge C) h k
def Varies (d : H → Bool) := ∃ h k, d h ≠ d k

theorem connected_iff (C : Turn H) :
    Connected C ↔ ∀ d : H → Bool, Varies d → Moves C d := by
  classical
  constructor
  · rintro chain d ⟨h,k,diff⟩
    by_contra no
    apply diff
    have same : ∀ b w, d (C.act b w) = d w :=
      fun b w => Classical.byContradiction fun bad => no ⟨b,w,bad⟩
    have path := chain h k
    clear diff
    induction path with
    | refl => rfl
    | tail _ e ih =>
      obtain ⟨b,rfl⟩ := e
      exact ih.trans (same b _).symm
  · intro test h k
    by_contra miss
    let d := fun x => decide (Relation.ReflTransGen (Edge C) h x)
    have varied : Varies d := by
      refine ⟨h,k,?_⟩
      simp [d, miss, Relation.ReflTransGen.refl]
    obtain ⟨b,w,bad⟩ := test d varied
    have iff' : Relation.ReflTransGen (Edge C) h (C.act b w) ↔
        Relation.ReflTransGen (Edge C) h w :=
      ⟨fun path => path.tail ⟨b,C.again b w⟩,fun path => path.tail ⟨b,rfl⟩⟩
    exact bad (by simp only [d,iff'])

/-- Four distinct states in the fibre of any response that survives both commands.
No commutation, linear structure or choice of basis is needed. -/
def four (C : Turn H) (x : H) (p : Bool × Bool) :=
  if p.1 then C.act false (if p.2 then C.act true x else x)
  else if p.2 then C.act true x else x

theorem four_injective (C : Turn H) (x : H) : Function.Injective (four C x) := by
  have opposite : C.act false (C.act true x) ≠ x := by
    intro eq
    exact C.distinct x (by simpa [C.again false (C.act true x)] using
      (congrArg (C.act false) eq).symm)
  have split' : C.act false (C.act true x) ≠ C.act false x :=
    fun eq => C.visible true x ((C.again false).injective eq)
  rintro ⟨a,b⟩ ⟨c,d⟩
  cases a <;> cases b <;> cases c <;> cases d <;>
    simp [four,C.visible,Ne.symm (C.visible _ _),C.distinct,Ne.symm (C.distinct _),
      opposite,Ne.symm opposite,split',Ne.symm split']

theorem capacity {Y : Type} [Fintype H] [Fintype Y] (C : Turn H) (d : H → Y)
    (onto : Function.Surjective d) (kept : ∀ b, Preserved C d b) :
    4 * Fintype.card Y ≤ Fintype.card H := by
  choose w old using onto
  have fixed (y : Y) (i : Bool × Bool) : d (four C (w y) i) = y := by
    rcases i with ⟨i,j⟩
    have a := kept false
    have b := kept true
    unfold Preserved at a b
    cases i <;> cases j <;> simp [four,a,b,old]
  let encode := fun p : (Bool × Bool) × Y => four C (w p.2) p.1
  have inject : Function.Injective encode := by
    rintro ⟨i,x⟩ ⟨j,y⟩ eq
    have xy : x = y := (fixed x i).symm.trans ((congrArg d eq).trans (fixed y j))
    subst y
    rw [four_injective C (w x) (show four C (w x) i = four C (w x) j from eq)]
  simpa [Fintype.card_prod] using Fintype.card_le_of_injective encode inject

theorem eight [Fintype H] (C : Turn H) (d : H → Bool)
    (var : Varies d) (idle : ¬ Moves C d) : 8 ≤ Fintype.card H := by
  obtain ⟨x,y,v⟩ := var
  have onto : Function.Surjective d := by
    intro b
    by_cases h : d x = b
    · exact ⟨x,h⟩
    · exact ⟨y, by cases b <;> cases a : d x <;> cases c : d y <;> simp_all⟩
  have keep : ∀ b, Preserved C d b :=
    fun b h => Classical.byContradiction fun bad => idle ⟨b,h,bad⟩
  simpa using capacity C d onto keep

end D0.Response
