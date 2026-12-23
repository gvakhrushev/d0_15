import Quiet

/-! One early test, with unspecified meaning and nonzero contrast on
some pair at a common prefix. All current outputs except one are visible.
Two completions with equal visible data must give the same statistic. -/
namespace D0.Independent
open Paths
noncomputable section
variable {X Y E : Type} [NormedAddCommGroup E] [NormedSpace ℝ E]

/-- The second coordinate of the pair may be out of reach. All other
data can be used jointly, with no size restriction. Only occupation of
the diagonal at these remaining data will be used. -/
structure First (X Y : Type) where
  visible : Bool → X → Bool × Y
  hidden : Bool → X → Bool
  actual : ∀ a x, (visible a x).1 = a ∨ hidden a x = a
  occupied : ∀ b y, ∃ a x, visible a x = (b,y) ∧ hidden a x = b

namespace First
variable (u : First X Y)

def fixes := ∀ a x, (u.visible a x).1 = a

def answers (e : Bool → X → E) :=
  ∃ (f : Bool × Y → ℝ) (g : E → ℝ),
    (∀ a x, f (u.visible a x) = g (e a x)) ∧ ∃ a x b y, f (u.visible a x) ≠ f (u.visible b y)

theorem duplicate (b : Bool) (y : Y) : ∃ x, u.visible b x = (b,y) := by
  obtain ⟨a,x,h,k⟩ := u.occupied b y
  have same : b = a := by simpa only [h,k,or_self] using u.actual a x
  subst a
  exact ⟨x,h⟩

omit [NormedAddCommGroup E] [NormedSpace ℝ E] in
theorem before {e : Bool → X → E} (live : u.answers e)
    (same : ∀ a, ∃ z, ∀ x, e a x = z) : u.fixes := by
  obtain ⟨f,g,w,a,x,b,y,h⟩ := live
  choose z t using same
  have seen (a x) : f (u.visible a x) = g (z a) := (w _ _).trans (congrArg _ (t _ _))
  rw [seen,seen] at h
  have unique : Function.Injective (fun k => g (z k)) := by
    intro i j k
    cases i <;> cases j <;> cases a <;> cases b <;> simp_all
  intro i j
  obtain ⟨v,s⟩ := u.duplicate (u.visible i j).1 (u.visible i j).2
  apply unique
  change g (z (u.visible i j).1) = g (z i)
  rw [← seen _ v,s]
  exact seen _ _

variable (r : Release Bool X) (m : Bool → ℝ) (pos : ∀ i, 0 < m i)
  (full : ∀ a x, 0 < r.entry a x)

def preserved (e : Bool → X → E) :=
  (∀ i x, ‖e i x‖ = 1) ∧ u.answers e ∧ r.active e m = 0

include pos full in
theorem forward {e : Bool → X → E} (h : u.preserved r m e) : r.change = 0 ∧ u.fixes := by
  obtain ⟨c,z⟩ := (r.quiet e m pos h.1 full).mp h.2.2
  exact ⟨c,u.before h.2.1 z⟩

include pos full in
theorem criterion [Nonempty X] (tag : Bool → E) (g : E → ℝ)
    (unit : ∀ a, ‖tag a‖ = 1) (split : g (tag false) ≠ g (tag true)) :
    (∃ e : Bool → X → E, u.preserved r m e) ↔ r.change = 0 ∧ u.fixes := by
  constructor
  · rintro ⟨e,h⟩
    exact u.forward _ _ pos full h
  rintro ⟨eq,k⟩
  let i : X := Classical.choice inferInstance
  refine ⟨fun a _ => tag a,fun a _ => unit a,?_,?_⟩
  · refine ⟨fun s => g (tag s.1),g,fun a x => ?_,false,i,true,i,?_⟩ <;> simp only [k _ _]
    exact split
  exact (r.quiet _ m pos (fun a _ => unit a) full).mpr ⟨eq,fun a => ⟨_,fun _ => rfl⟩⟩

end First
end
end D0.Independent
