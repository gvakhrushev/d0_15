import Std

/-! Arithmetic of signed single-port rotations and the induced Boolean tags.
A letter (m,b) denotes mθ + bπ/2. Word existence is a separate hypothesis. -/
namespace D0RotationCompiler

abbrev Letter := Int × Fin 4

def inverse (a : Letter) : Letter := (-a.1, ⟨(4 - a.2.val) % 4, by omega⟩)

abbrev compatible (a : Letter) : Prop := (a.1 + (a.2.val : Int)) % 2 = 1

theorem inverse_compatible (a : Letter) (h : compatible a) :
    compatible (inverse a) := by
  unfold compatible at *
  simp only [inverse]
  omega

def total : List Letter → Letter
  | [] => (0, 0)
  | a :: w => (a.1 + (total w).1, a.2 + (total w).2)

theorem parity (w : List Letter) (h : ∀ a ∈ w, compatible a) :
    ((total w).1 + ((total w).2.val : Int)) % 2 = (w.length : Int) % 2 := by
  induction w with
  | nil => decide
  | cons a w ih =>
    have ha := h a (by simp)
    have hw := ih (fun b hb => h b (by simp [hb]))
    unfold compatible at ha
    simp only [total, Fin.val_add, List.length_cons]
    omega

theorem compiled_odd (w : List Letter) (h : ∀ a ∈ w, compatible a)
    (goal : total w = (1, 0) ∨ total w = (1, 2)) : w.length % 2 = 1 := by
  have hp := parity w h
  rcases goal with h0 | h2
  · rw [h0] at hp
    change 1 = (w.length : Int) % 2 at hp
    omega
  · rw [h2] at hp
    change 1 = (w.length : Int) % 2 at hp
    omega

abbrev Alternating (t : Bool → Bool) : Prop := ∀ x, t (!x) = !(t x)

/-- Direct propagation flips the tag. Cross propagation keeps the input tag. -/
def run : List Letter → (Bool → Bool) → Bool → Bool
  | [], t => t
  | _ :: w, t => run w (fun x => !(t x))

theorem preserves (w : List Letter) (t : Bool → Bool) (ht : Alternating t) :
    Alternating (run w t) := by
  induction w generalizing t with
  | nil => exact ht
  | cons a w ih =>
    apply ih
    intro x
    exact congrArg Bool.not (ht x)

theorem run_parity (w : List Letter) (t : Bool → Bool) (x : Bool) :
    run w t x = if w.length % 2 = 1 then !(t x) else t x := by
  induction w generalizing t with
  | nil => rfl
  | cons a w ih =>
    rw [run, ih, List.length_cons]
    split <;> split <;> first | omega | simp

theorem compiled_tag (w : List Letter) (h : ∀ a ∈ w, compatible a)
    (goal : total w = (1, 0) ∨ total w = (1, 2))
    (t : Bool → Bool) (ht : Alternating t) (x : Bool) :
    run w t x = !(t x) ∧ run w t x = t (!x) := by
  rw [run_parity, if_pos (compiled_odd w h goal), ht x]
  exact ⟨rfl, rfl⟩

def exactWord : List Letter :=
  List.replicate 5 (inverse (-9, 0)) ++ List.replicate 4 (inverse (11, 0))
def negativeWord : List Letter := [inverse (-3, 2), inverse (-3, 2), inverse (5, 2)]
def mixedWord : List Letter := [(-2, 1), (-2, 1), (5, 2)]

theorem exact_witness : total exactWord = (1, 0) ∧
    (∀ a ∈ exactWord, compatible a) ∧ exactWord.length = 9 := by decide
theorem negative_witness : total negativeWord = (1, 2) ∧
    (∀ a ∈ negativeWord, compatible a) ∧ negativeWord.length = 3 := by decide
theorem mixed_witness : total mixedWord = (1, 0) ∧
    (∀ a ∈ mixedWord, compatible a) ∧ mixedWord.length = 3 := by decide


end D0RotationCompiler
