import Init

/-!
A single binary answer is required to be readable in both output sectors.
No label of the distinguished blank is fixed in advance. The two endpoint
overlaps of each bridge are p and p*p before registration. The graph may
use any connected set of pairs. The explicit scalar laws suffice over ℝ.
-/

namespace D0UnknownFact

inductive Cause (I E : Type) where
  | blank
  | mark (i : I)
  | bridge (e : E)

open Cause

variable {I E : Type} {L R : E → I}

/-- Undirected paths in the graph specified by its two endpoint maps. -/
inductive Path (L R : E → I) : I → I → Prop where
  | refl (i : I) : Path L R i i
  | forward {i : I} (e : E) : Path L R i (L e) → Path L R i (R e)
  | backward {i : I} (e : E) : Path L R i (R e) → Path L R i (L e)

def Nonconstant (f : Cause I E → Bool) : Prop := ∃ x y, f x ≠ f y

theorem mark_equal {f : Cause I E → Bool}
    (hl : ∀ e, f (mark (L e)) = f (bridge e))
    (hr : ∀ e, f (mark (R e)) = f (bridge e))
    {i j : I} (h : Path L R i j) : f (mark i) = f (mark j) := by
  induction h with
  | refl => rfl
  | forward e _ ih => exact ih.trans ((hl e).trans (hr e).symm)
  | backward e _ ih => exact ih.trans ((hr e).trans (hl e).symm)

theorem separates_blank {f : Cause I E → Bool} (hc : ∀ i j, Path L R i j)
    (hl : ∀ e, f (mark (L e)) = f (bridge e))
    (hr : ∀ e, f (mark (R e)) = f (bridge e))
    (hf : Nonconstant f) (i : I) : f blank ≠ f (mark i) := by
  intro h
  have hall : ∀ x, f blank = f x := by
    intro x
    cases x with
    | blank => rfl
    | mark j => exact h.trans (mark_equal hl hr (hc i j))
    | bridge e => exact h.trans ((mark_equal hl hr (hc i (L e))).trans (hl e))
  obtain ⟨x,y,hxy⟩ := hf
  exact hxy ((hall x).symm.trans (hall y))

variable {A : Type} [Zero A]

/-- G b is the Gram matrix in the unnormalized sector b. -/
def Sharp (G : Bool → Cause I E → Cause I E → A) (f : Cause I E → Bool) : Prop :=
  ∀ b x y, f x ≠ f y → G b x y = 0

variable {G : Bool → Cause I E → Cause I E → A} {f : Cause I E → Bool}

theorem overlap_forces_equal [Add A] (hzero : (0 : A) + 0 = 0) (hs : Sharp G f)
    {x y : Cause I E} (h : G false x y + G true x y ≠ 0) : f x = f y := by
  by_cases hxy : f x = f y
  · exact hxy
  · exact (h (by rw [hs false x y hxy, hs true x y hxy, hzero])).elim

variable [Add A] [Mul A] {p : A} {W : Bool → I → A} {t D : I → A}

/-- The reader only has to preserve some nonconstant fact. The edges
force that fact to distinguish the blank, exposing each derivative. -/
theorem derivative_zero (hc : ∀ i j, Path L R i j)
    (hzero : (0 : A) + 0 = 0)
    (cancel : ∀ x y : A, x ≠ 0 → x * y = 0 → y = 0)
    (hp : p ≠ 0)
    (hl : ∀ e, G false (mark (L e)) (bridge e) + G true (mark (L e)) (bridge e) = p)
    (hr : ∀ e, G false (mark (R e)) (bridge e) + G true (mark (R e)) (bridge e) = p * p)
    (hw : ∀ i, W true i * t i ≠ 0)
    (hd : ∀ i, G true blank (mark i) = W true i * t i * D i)
    (hf : Nonconstant f) (hs : Sharp G f) : ∀ i, D i = 0 := by
  have hp2 : p * p ≠ 0 := fun h => hp (cancel p p hp h)
  have left : ∀ e, f (mark (L e)) = f (bridge e) :=
    fun e => overlap_forces_equal hzero hs (by rw [hl e]; exact hp)
  have right : ∀ e, f (mark (R e)) = f (bridge e) :=
    fun e => overlap_forces_equal hzero hs (by rw [hr e]; exact hp2)
  intro i
  have h := hs true blank (mark i) (separates_blank hc left right hf i)
  exact cancel _ _ (hw i) ((hd i).symm.trans h)

def blank_test : Cause I E → Bool
  | blank => true
  | mark _ => false
  | bridge _ => false

/-- A sufficient Gram criterion. The bridge is evaluated by linearity
in its two arms and the two orientations of a zero overlap agree. -/
theorem blank_suffices [Nonempty I] (hzero : (0 : A) + 0 = 0)
    (hmul : ∀ a : A, a * 0 = 0)
    (hsym : ∀ b x, G b blank x = 0 → G b x blank = 0)
    (hd : ∀ b i, G b blank (mark i) = W b i * t i * D i)
    (hb : ∀ b e, G b blank (bridge e) =
      p * G b blank (mark (L e)) + p * p * G b blank (mark (R e)))
    (hz : ∀ i, D i = 0) :
    Nonconstant (blank_test : Cause I E → Bool) ∧ Sharp G blank_test := by
  have hmark : ∀ b i, G b blank (mark i) = 0 := by
    intro b i
    rw [hd, hz, hmul]
  have hedge : ∀ b e, G b blank (bridge e) = 0 := by
    intro b e
    rw [hb, hmark, hmark, hmul, hmul, hzero]
  constructor
  · obtain ⟨i⟩ := ‹Nonempty I›
    exact ⟨blank, mark i, by intro h; cases h⟩
  · intro b x y h
    cases x <;> cases y
    · exact (h rfl).elim
    · exact hmark b _
    · exact hedge b _
    · exact hsym b _ (hmark b _)
    · exact (h rfl).elim
    · exact (h rfl).elim
    · exact hsym b _ (hedge b _)
    · exact (h rfl).elim
    · exact (h rfl).elim

end D0UnknownFact
