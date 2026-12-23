import CommonCode

/-! Total price of *one* common two-list check, repeated with every
wire setting. No assumption on the input dependence of j. -/
namespace D0.Independent.CommonCode
open D0.Independent.Fold
noncomputable section
open scoped Classical
variable {I : Type} [Fintype I] [DecidableEq I]

abbrev Fee (I : Type) := Word I → Word I → ℝ

def orbit (j : Fee I) (a b : Word I) :=
  ∑ g : wires I, j (g.val a) (g.val b)

theorem same (j : Fee I) {a b x y : Word I}
    (ne : a ≠ b) (nt : x ≠ y) (u : shape a = shape x) (v : shape b = shape y) :
    orbit j a b = orbit j x y := by
  obtain ⟨g,hg,rfl,rfl⟩ := transport ne nt u v
  symm
  exact Fintype.sum_equiv (Equiv.mulRight (⟨g,hg⟩ : wires I)) _ _ fun _ => rfl

def complete (I : Type) := fun _ : I => (none : Option Bool)

def representatives (s : I → Option Bool) (w : Word I × Word I) :=
  w.1 ≠ w.2 ∧ shape w.1 = s ∧ shape w.2 = s

def rate (j : Fee I) (s : I → Option Bool) :=
  if h : ∃ w, representatives s w then
    orbit j h.choose.1 h.choose.2 else 0

theorem all (j : Fee I) {a b : Word I} {s : I → Option Bool}
    (ne : a ≠ b) (u : shape a = s) (v : shape b = s) :
    orbit j a b = rate j s := by
  have h : ∃ w, representatives s w := ⟨(a,b),ne,u,v⟩
  rw [rate,dif_pos h]
  obtain ⟨e,c,d⟩ := h.choose_spec
  exact same j ne e (u.trans c.symm) (v.trans d.symm)

theorem good_rate [Nonempty I] (j : Fee I) :
    rate j (complete I) = orbit j (fun _ => (false,true)) (fun _ => (true,false)) := by
  obtain ⟨i⟩ := ‹Nonempty I›
  exact (all j (a := fun _ => (false,true)) (b := fun _ => (true,false))
    (s := complete I) (fun e => by simpa using congrFun e i) rfl rfl).symm

theorem low [Nonempty I] (j : Fee I) (lo : ℝ) (h : ∀ a b, a ≠ b → lo ≤ j a b) :
    Fintype.card (wires I) * lo ≤ rate j (complete I) := by
  rw [good_rate,orbit]
  obtain ⟨i⟩ := ‹Nonempty I›
  have s : (∑ _ : wires I, lo) ≤ ∑ g : wires I,
      j (g.val (fun _ => (false,true))) (g.val (fun _ => (true,false))) := by
    apply Finset.sum_le_sum
    intro g _
    exact h _ _ fun e => by simpa using congrFun (g.val.injective e) i
  simpa using s

/-- Same physical test, first from a completely open input. -/
def start (p : Equiv.Perm (Word I)) (j : Fee I) :=
  ∑ g : wires I, ∑ a, ∑ b, if g.val (p a) = g.val b then (0:ℝ) else j (g.val (p a)) (g.val b)

theorem whole (p q : Equiv.Perm (Word I)) (j : Fee I) : start p j = start q j := by
  apply Finset.sum_congr rfl
  intro g _
  refine Fintype.sum_equiv (p.trans q.symm) _ _ ?_
  intro a
  simp

/-- Next, change eligibility on a paid wire. The entry was active only
on (b,b), so its waiting target has label (g (p b),g b). -/
def interior (p : Equiv.Perm (Word I)) (j : Fee I) :=
  ∑ g : wires I, ∑ b, if g.val (p b) = g.val b then (0:ℝ) else j (g.val (p b)) (g.val b)

def boundary (j : Fee I) (a b : Word I) := if a = b then (0:ℝ) else orbit j a b

theorem price (p : Equiv.Perm (Word I)) (j : Fee I) :
    interior p j = ∑ b, boundary j (p b) b := by
  rw [interior,Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro b _
  by_cases e : p b = b
  · simp [boundary,e]
  simp [boundary,e,orbit]

theorem compare (j : Fee I) {a x b : Word I} (h : shape a = shape x) :
    boundary j a b + (if a = b then rate j (shape b) else 0) =
    boundary j x b + (if x = b then rate j (shape b) else 0) := by
  by_cases e : a = b
  · subst a
    by_cases d : x = b
    · rw [d]
    simp [boundary,d,all j d h.symm rfl]
  by_cases d : x = b
  · subst x
    simp [boundary,e,all j e h rfl]
  simp [boundary,d,e,same j e d h rfl]

end
end D0.Independent.CommonCode
