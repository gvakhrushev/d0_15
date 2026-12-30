import Risk
import Continuation

/-! Actual finite continuations of a given prefix, not just density from a fresh start. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

variable {H : Type} {D : Device Addr H} {t p : ℝ} (A : Bench D t p)

def Step (k : Addr) (h g : H) : Prop := ∃ (i j : Addr) (b : Bool),
    high i ≠ high j ∧ needed i j b ∧ k ≠ i ∧ k ≠ j ∧ g = A.block h i j b

abbrev Follows (k : Addr) : H → H → Prop := ReflTransGen (Step A k)

theorem fixed {k : Addr} {h g : H} (seq : Follows A k h g) : D.amp g k = D.amp h k := by
  induction seq with
  | refl => rfl
  | tail _ last ih =>
    obtain ⟨i,j,b,edge,use,ki,kj,rfl⟩ := last
    exact (A.outside _ edge b use ki kj).trans ih

/- The next construction is an auxiliary device only for the density proof.
Its point mass starts at k. After the first touching command it stays at
the other endpoint, and cannot return. Unlisted words also lose the mark. -/
abbrev Blocks := List (List Letter)
def word (i j : Addr) (b : Bool) := (program i j b).flatMap expand

def across (k i j : Addr) : Addr := if k = i then j else if k = j then i else k

def landing (k : Addr) (w : List Letter) :=
  if w = word 0 2 false then across k 0 2 else
  if w = word 0 2 true  then across k 0 2 else
  if w = word 1 3 false then across k 1 3 else
  if w = word 1 3 true  then across k 1 3 else
  if w = word 0 3 false then across k 0 3 else
  if w = word 1 2 false then across k 1 2 else mate k

theorem mark_step (k : Addr) (h : H) (w : List Letter) (kept : landing k w = k) :
    Step A k h (A.after h w) := by
  have ok (i j : Addr) (b : Bool) (edge : high i ≠ high j)
      (use : needed i j b) (eq : w = word i j b) (same : across k i j = k) :
      Step A k h (A.after h w) := by
    have ne : i ≠ j := fun e => edge (congrArg high e)
    refine ⟨i,j,b,edge,use,?_,?_,by rw [eq]; rfl⟩
    · rintro rfl
      simp [across,ne.symm] at same
    · rintro rfl
      simp [across,ne,ne.symm] at same
  unfold landing at kept
  split_ifs at kept with a b c d e f
  · exact ok 0 2 false (by decide) (.inl rfl) a kept
  · exact ok 0 2 true (by decide) (.inr rfl) b kept
  · exact ok 1 3 false (by decide) (.inl rfl) c kept
  · exact ok 1 3 true (by decide) (.inr rfl) d kept
  · exact ok 0 3 false (by decide) (.inl rfl) e kept
  · exact ok 1 2 false (by decide) (.inl rfl) f kept
  exact ((centre k).1 kept).elim

def runFrom (h : H) (ws : Blocks) := ws.foldr (fun w g => A.after g w) h

def tag (k : Addr) : Blocks → Addr
  | [] => k
  | w :: ws => if tag k ws = k then landing k w else tag k ws

theorem certified (k : Addr) (h : H) (ws : Blocks) (keep : tag k ws = k) :
    Follows A k h (runFrom A h ws) := by
  induction ws with
  | nil => exact .refl
  | cons w ws ih =>
    rw [tag] at keep
    split at keep
    · rename_i old
      exact (ih old).tail (mark_step A k _ w keep)
    · contradiction

def marked (k : Addr) (h : H) : Device Addr Blocks where
  amp ws := D.amp (runFrom A h ws)
  out ws i := if i = tag k ws then 1 else 0
  unit _ := D.unit _
  prob ws i := by split <;> simp
  one _ := by simp

theorem menu : ∀ (i j k : Addr) (b : Bool), high i ≠ high j →
    (b = false ∨ bit i = bit j) → landing k (word i j b) = across k i j := by decide

def tracking (k : Addr) (h : H) : BoardControl (marked A k h) t p where
  ht := A.ht
  hp := A.hp
  root := A.root
  square := A.square
  after ws w := w :: ws
  programs ws i j edge b use := A.programs _ i j edge b use
  preparation ws init := A.preparation _ init
  isolated := by
    intro ws i j edge b use r ri rj
    change (if r = tag k (word i j b :: ws) then (1 : ℝ) else 0) =
      (if r = tag k ws then 1 else 0)
    rw [tag,menu i j k b edge use]
    by_cases prev : tag k ws = k
    · rw [if_pos prev,prev]
      by_cases ki : k = i
      · subst k
        simp [across,ri,rj]
      by_cases kj : k = j
      · subst k
        simp [across,ki,rj,ri]
      simp [across,ki,kj]
    rw [if_neg prev]

/-- The marker is discrete, so convergence of its mass to one forces
the chosen approximants eventually to be genuine finite continuations. -/
theorem steer (h : H) (k : Addr) (z : Vector) (same : z k = D.amp h k)
    (unit : energy univ z = 1) :
    ∃ u : ℕ → H, (∀ᶠ n in atTop, Follows A k h (u n)) ∧
      (∀ j, Tendsto (fun n => D.amp (u n) j) atTop (𝓝 (z j))) := by
  let M := marked A k h
  obtain ⟨q,⟨v,amp,out⟩,mark⟩ := (tracking A k h).hold (M.actual []) k z same unit
  refine ⟨fun n => runFrom A h (v n), ?_, amp⟩
  have lim := out k
  have one : q k = 1 := by rw [mark]; simp [M,marked,tag]
  rw [one] at lim
  filter_upwards [lim.eventually (lt_mem_nhds zero_lt_one)] with n pos
  apply certified
  change 0 < if k = tag k (v n) then (1 : ℝ) else 0 at pos
  split at pos
  · exact Eq.symm ‹_›
  exact (lt_irrefl _ pos).elim

end D0Audit.Splitter.Board.Retention
