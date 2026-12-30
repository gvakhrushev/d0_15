import Repack

/-!
A nonempty service on the original ProspectiveDynamics type.
An action goes to a named vertex and pays an arbitrary number of ticks.
At a stop the physical permission tested is existence of a paid decision
tree for every ordered replacement. The buffer stores the required past.
No number p, optimum, deadline, or preferred edge occurs in the permission.
-/
noncomputable section
namespace D0.Meter
open D0.ScenePrice
open D0.JointTest
open D0.Foundation.EndogenousActionQuantum

def width : Zone → ℕ
  | .a => 9 | .b => 11 | .c => 13

abbrev Vertex := (u : Zone) × Fin (width u)

structure Tape where
  depth : ℕ
  balance : ℕ → ℕ
  point : ℕ → Vertex

abbrev Move := Vertex × ℕ

def Tape.now (q : Tape) := q.balance q.depth
def Tape.zone (q : Tape) (t : ℕ) := (q.point t).1

def post (q : Tape) (m : Move) : Tape where
  depth := q.depth + 1
  balance := fun t => if t ≤ q.depth then q.balance t else q.now + m.2
  point := fun t => if t ≤ q.depth then q.point t else m.1

def permitted (q : Tape) (m : Move) : Prop :=
  q.zone q.depth ≠ m.1.1 ∧
  ∀ t ≤ q.depth,
    ∃ T : Ticket (Orders (q.depth+1-t) (q.zone t)),
      T.covers (fun x y => x = y) ∧ q.balance t + T.work ≤ q.now + m.2 + 2

def device : ProspectiveDynamics where
  State := Tape
  Action := Move
  step := post
  allowed := permitted
  price := fun _ a => a.2

theorem equivalence (q : Tape) (m : Move) :
    permitted q m ↔ q.zone q.depth ≠ m.1.1 ∧
      ∀ t ≤ q.depth, q.balance t + price (q.zone t) (q.depth+1-t) ≤ q.now + m.2 := by
  refine and_congr_right (fun _ => ?_)
  constructor
  · intro tested t ht
    obtain ⟨T,cover,cost⟩ := tested t ht
    have lower := actual_bill (s := q.zone t) (n := q.depth+1-t) (w := T.work)
      (by omega) ⟨T,le_rfl,cover⟩
    omega
  · intro budget t ht
    obtain ⟨T, cost, cover⟩ := enough (q.zone t) (q.depth+1-t)
    exact ⟨T,cover, by have := budget t ht; omega⟩

@[simp] theorem post_now (q : Tape) (m : Move) :
    (post q m).now = q.now + m.2 := by simp [Tape.now,post]

theorem post_solvent {q : Tape} {m : Move} (ok : permitted q m) :
    Solvent (post q m).balance (post q m).zone (post q m).depth := by
  intro t ht
  change _ ≤ (post q m).now
  by_cases h : t ≤ q.depth
  · have past := ((equivalence q m).mp ok).2 t h
    rw [post_now]
    simpa only [post, Tape.zone, if_pos h] using past
  · change t ≤ q.depth+1 at ht
    have e : t = (post q m).depth := (show t = q.depth+1 by omega)
    rw [e, Nat.sub_self, price_zero, add_zero]
    exact le_rfl

def finish (q : Tape) (l : List Move) : Tape := device.run q l

@[simp] theorem begin_here (q : Tape) : finish q [] = q := rfl
@[simp] theorem forward (q : Tape) (m : Move) (l : List Move) :
    finish q (m :: l) = finish (post q m) l := rfl

theorem solvent {q : Tape} (l : List Move)
    (start : Solvent q.balance q.zone q.depth) (ok : device.executable q l) :
    Solvent (finish q l).balance (finish q l).zone (finish q l).depth := by
  induction l generalizing q with
  | nil => exact start
  | cons m l ih => exact ih (post_solvent (q := q) (m := m) ok.1) ok.2

theorem old (q : Tape) (l : List Move) {t : ℕ} (ht : t ≤ q.depth) :
    (finish q l).balance t = q.balance t ∧ (finish q l).zone t = q.zone t := by
  induction l generalizing q with
  | nil => exact ⟨rfl,rfl⟩
  | cons m l ih =>
    have h := ih (post q m) (Nat.le_succ_of_le ht)
    rw [forward]
    simpa only [Tape.zone, post, if_pos ht] using h

theorem ledger (q : Tape) (l : List Move) :
    ((finish q l).now : ℝ) = (q.now : ℝ) + device.totalPrice q l := by
  induction l generalizing q with
  | nil => simp [ProspectiveDynamics.totalPrice]
  | cons m l ih =>
    rw [forward, ih, post_now, Nat.cast_add, add_assoc]
    rfl

theorem price_mono (s : Zone) {i j : ℕ} (h : i ≤ j) : price s i ≤ price s j := by
  by_cases hz : i = 0
  · simp [hz]
  · have aux := D0.ScenePrice.join (i := i) (j := j-i) s s (Nat.pos_of_ne_zero hz)
    rw [Nat.add_sub_of_le h] at aux
    omega

/-- If the task asks for at least n further moves, every competitor
must still answer questions posed across any paid cut. -/
theorem lower {q : Tape} {l : List Move} {n : ℕ}
    (start : Solvent q.balance q.zone q.depth) (ok : device.executable q l)
    (goal : q.depth+n ≤ (finish q l).depth) :
    (bill q.balance q.zone q.depth n : ℝ) ≤ device.totalPrice q l := by
  obtain ⟨t,ht,bind⟩ := witness q.balance q.zone q.depth n
  have h := solvent l start ok t (by omega)
  rw [(old q l ht).1,(old q l ht).2] at h
  have step := price_mono (q.zone t)
    (show q.depth-t+n ≤ (finish q l).depth-t by omega)
  have eq := (account q.balance q.zone q.depth n).trans bind
  change _ ≤ (finish q l).now at h
  have lower' : (q.now : ℝ) + bill q.balance q.zone q.depth n ≤ (finish q l).now := by
    change q.now + bill q.balance q.zone q.depth n = _ at eq
    exact_mod_cast (show q.now + bill q.balance q.zone q.depth n ≤ (finish q l).now by omega)
  rw [ledger] at lower'
  exact le_of_add_le_add_left lower'

#print axioms equivalence
#print axioms solvent
#print axioms ledger
#print axioms lower

end D0.Meter
