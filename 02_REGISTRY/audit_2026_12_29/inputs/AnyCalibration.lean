import Mathlib.InformationTheory.Hamming
import Mathlib.Data.Fintype.Option
import Mathlib.Data.Fintype.Prod

/- Same fully visible states and reversible permitted moves. Both price scales
   are multiplied by four to avoid rounding. No physical clock or price rule is assumed. -/
namespace D0Audit.Calibration
abbrev Index (k : ℕ) := Option (Bool × Fin k)
abbrev State (k : ℕ) := Index k → Bool
abbrev Mask (k : ℕ) := Finset (Index k)
variable {k : ℕ}

def low (k d : ℕ) := min (4*d) (3*k+d)
theorem metricLaws (k a b c : ℕ) :
    (low k a = 0 ↔ a = 0) ∧
    (a < b → low k a < low k b) ∧
    (c ≤ a+b → low k c ≤ low k a + low k b) ∧
    (a ≤ k → low k a = 4*a) := by
  unfold low
  omega

def flip (x : State k) (s : Mask k) : State k := fun i => if i ∈ s then !(x i) else x i
theorem inverse (x : State k) (s : Mask k) : flip (flip x s) s = x := by
  funext i
  by_cases h : i ∈ s <;> simp [flip,h]

theorem delta (x : State k) (s : Mask k) : hammingDist x (flip x s) = s.card := by
  unfold hammingDist
  congr 1
  ext i
  by_cases h : i ∈ s <;> cases x i <;> simp [flip,h]

def run (x : State k) : List (Mask k) → State k
  | [] => x
  | s::t => run (flip x s) t

def start (k) : State k := fun _ => false
def goal (k) : State k := fun i => i.isSome
def half (k : ℕ) (b : Bool) : Mask k :=
  Finset.univ.image (fun i : Fin k => some (b,i))
def A (k) : List (Mask k) := [half k false, half k true]
def B (k) : List (Mask k) := [Finset.univ, {none}]

def ok (w : List (Mask k)) := ∀ s ∈ w, 1 ≤ s.card ∧ (s.card ≤ k ∨ s.card = 2*k+1)
def dist (w : List (Mask k)) := (w.map Finset.card).sum
def cheap (w : List (Mask k)) := (w.map (fun s => low k s.card)).sum

theorem paths (hk : 2 ≤ k) :
    ok (A k) ∧ ok (B k) ∧ run (start k) (A k) = goal k ∧ run (start k) (B k) = goal k ∧
    4*dist (A k) = 8*k ∧ cheap (A k) = 8*k ∧
    4*dist (B k) = 8*k+8 ∧ cheap (B k) = 5*k+5 := by
  have halfSize (b : Bool) : (half k b).card = k := by
    unfold half
    rw [Finset.card_image_of_injective]
    · simp
    · intro i j e
      simpa using e
  have full : (Finset.univ : Mask k).card = 2*k+1 := by simp [Index]
  refine ⟨?_,?_,?_,?_,?_,?_,?_,?_⟩
  · intro s hs
    simp only [A,List.mem_cons,List.not_mem_nil,or_false] at hs
    rcases hs with rfl|rfl <;> rw [halfSize] <;> omega
  · simp [ok,B,full]; omega
  · funext i
    match i with
    | none => simp [A,run,flip,start,goal,half]
    | some (b,j) => cases b <;> simp [A,run,flip,start,goal,half]
  · funext i
    cases i <;> simp [B,run,flip,start,goal]
  · simp [dist,A,halfSize]; omega
  · simp [cheap,A,halfSize,low]; omega
  · simp [dist,B,full]; omega
  · simp [cheap,B,full,low]; omega

theorem invariant (hk : 2 ≤ k) (w : List (Mask k)) (h : ok w) :
    w.length ≤ dist w ∧ 4*w.length ≤ cheap w ∧
    (cheap w = 4*dist w ∨
     (2*k+w.length ≤ dist w ∧ 5*k + 4*w.length ≤ cheap w + 3)) := by
  induction w with
  | nil => simp [dist,cheap]
  | cons s t ih =>
    have hs := h s (by simp)
    obtain ⟨h1,h2,h3⟩ := ih (fun x hx => h x (List.mem_cons_of_mem _ hx))
    have d : dist (s::t) = s.card + dist t := by simp [dist]
    have e : cheap (s::t) = low k s.card + cheap t := by simp [cheap]
    rw [d,e,List.length_cons]
    unfold low
    omega

theorem lower (x : State k) (w : List (Mask k)) : hammingDist x (run x w) ≤ dist w := by
  induction w generalizing x with
  | nil => simp [dist,run]
  | cons s t ih =>
    rw [run]
    exact (hammingDist_triangle x (flip x s) _).trans (by
      rw [delta, show dist (s::t) = s.card + dist t by simp [dist]]
      exact Nat.add_le_add_left (ih (flip x s)) _)

theorem separation (hk : 2 ≤ k) (w : List (Mask k)) (h : ok w)
    (goalReached : run (start k) w = goal k) :
    2 ≤ w.length ∧ 8*k ≤ 4*dist w ∧ 5*k+5 ≤ cheap w ∧
    (8*k < 4*dist w ∨ 5*k+5 < cheap w) := by
  have hd : hammingDist (start k) (goal k) = 2*k := by
    have hg : goal k = flip (start k) ({none}ᶜ : Mask k) := by
      funext i
      cases i <;> simp [goal,flip,start]
    rw [hg,delta,Finset.card_compl]
    simp [Index]
  have hw := lower (start k) w
  rw [goalReached,hd] at hw
  have hn : 2 ≤ w.length := by
    cases w with
    | nil => simp [dist] at hw; omega
    | cons s t =>
      cases t with
      | nil =>
        have hs := h s (by simp)
        change flip (start k) s = goal k at goalReached
        rw [← goalReached, delta] at hd
        omega
      | cons => simp
  have htotal := invariant hk w h
  omega

#print axioms paths
#print axioms separation
end D0Audit.Calibration
