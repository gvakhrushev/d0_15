import Direct
import Six

/-!
Construct the counterexample on the unmodified meter. Paid totals are
cumulative. The phase and the period fix the charges before the orders.
A state stores no future vertex, future receipt or future oracle.
-/
noncomputable section
namespace D0.Origin.Pulse
open D0.ScenePrice D0.Meter D0.Stationary D0.Far D0.Spot
open D0.Foundation.EndogenousActionQuantum

variable {Ω : Type} {p r k : ℝ} {B : ℕ}

structure Plan (B : ℕ) (Ω : Type) where
  v : Ω → ℕ → Vertex
  edge : ∀ x i, (v x i).1 ≠ (v x (i+1)).1
  phase : Ω → ℝ
  nonneg : ∀ x, 0 ≤ phase x
  small : ∀ x, phase x < 1
  offset : Ω → ℕ
  early : ∀ x, offset x < B

variable (a : Plan B Ω)

def hits (x : Ω) (n : ℕ) := (a.offset x+n)/B

def total (k : ℝ) (u : ℕ) (x : Ω) (n : ℕ) :=
  ⌊a.phase x+k*n⌋₊ + u*hits a x n

theorem zero (k : ℝ) (u : ℕ) (x : Ω) : total a k u x 0 = 0 := by
  simp [total,hits,Nat.div_eq_of_lt (a.early x),Nat.floor_eq_zero.mpr (a.small x)]

theorem many (x : Ω) (n : ℕ) : hits a x (B*n) = n := by
  have pos : 0 < B := Nat.zero_le _ |>.trans_lt (a.early x)
  rw [hits,Nat.add_mul_div_left _ _ pos,Nat.div_eq_of_lt (a.early x),Nat.zero_add]

theorem grows (x : Ω) {i j : ℕ} (le : i ≤ j) : hits a x i ≤ hits a x j :=
  Nat.div_le_div_right (Nat.add_le_add_left le _)

theorem solvent (h : Scale p r k) (u : ℕ) (x : Ω) (j : ℕ) :
    Solvent (total a k u x) (fun i => (a.v x i).1) j := by
  intro i le
  rcases le.eq_or_lt with eq|lt
  · simp [eq]
  have pos : 0 < k := by linarith [(D0.Far.bounds h).1]
  have due := (strict_gap h (a.v x i).1 (j-i) (by omega)).1
  rw [Nat.cast_sub lt.le] at due
  have step := Nat.floor_le (show 0 ≤ a.phase x + k*i by
    have := a.nonneg x; positivity)
  have enough : ⌊a.phase x+k*i⌋₊ + price (a.v x i).1 (j-i) ≤ ⌊a.phase x+k*j⌋₊ := by
    apply Nat.le_floor
    push_cast
    linarith
  have more := Nat.mul_le_mul_left u (grows a x lt.le)
  dsimp only [total]
  omega

def state (k : ℝ) (u : ℕ) (x : Ω) (i : ℕ) :=
  D0.Stationary.tape (total a k u x) (a.v x) i

def move (k : ℝ) (u : ℕ) (x : Ω) (i : ℕ) : Move :=
  (a.v x (i+1),total a k u x (i+1)-total a k u x i)

theorem live_from {k : ℝ} (u : ℕ) (x : Ω) (i : ℕ)
    (funded : Solvent (total a k u x) (fun j => (a.v x j).1) (i+1)) :
    permitted (state a k u x i) (move a k u x i) := by
  rw [D0.Meter.equivalence]
  constructor
  · simpa only [state,D0.Stationary.tape,Tape.zone,min_self,move] using a.edge x i
  · intro t le
    change t ≤ i at le
    have gt := funded t (by omega)
    dsimp only at gt
    simp only [state,D0.Stationary.tape,Tape.zone,Tape.now,move,min_eq_left le,min_self]
    omega

theorem live (h : Scale p r k) (u : ℕ) (x : Ω) (i : ℕ) :
    permitted (state a k u x i) (move a k u x i) :=
  live_from a u x i (solvent a h u x (i+1))

theorem arrived_from {k : ℝ} (u : ℕ) (x : Ω) (i : ℕ)
    (funded : Solvent (total a k u x) (fun j => (a.v x j).1) (i+1)) :
    post (state a k u x i) (move a k u x i) = state a k u x (i+1) := by
  have monotone := funded i (Nat.le_succ i)
  simp only [post,state,move,D0.Stationary.tape,Tape.now,min_self,Tape.mk.injEq,true_and]
  constructor <;> funext t <;> by_cases ht : t ≤ i
  · simp [ht,min_eq_left (Nat.le_succ_of_le ht)]
  · simp [ht,min_eq_right (show i+1 ≤ t by omega),Nat.add_sub_of_le
      (show total a k u x i ≤ total a k u x (i+1) by omega)]
  · simp [ht,min_eq_left (Nat.le_succ_of_le ht)]
  · simp [ht,min_eq_right (show i+1 ≤ t by omega)]

theorem arrived (h : Scale p r k) (u : ℕ) (x : Ω) (i : ℕ) :
    post (state a k u x i) (move a k u x i) = state a k u x (i+1) :=
  arrived_from a u x i (solvent a h u x (i+1))

theorem integer (q : Tape) (w : List Move) : ∃ t : ℕ, device.totalPrice q w = t := by
  induction w generalizing q with
  | nil => exact ⟨0,by simp [ProspectiveDynamics.totalPrice]⟩
  | cons m w ih =>
    obtain ⟨t,eq⟩ := ih (post q m)
    refine ⟨m.2+t,?_⟩
    change (m.2:ℝ)+device.totalPrice (post q m) w = _
    rw [eq,Nat.cast_add]

def line (h : Scale p r k) (u : ℕ) : Run device Ω where
  goal q n t := q.depth+n ≤ t.depth
  here i x := state a k u x i
  step i x := [move a k u x i]
  live i x := ⟨live a h u x i,trivial⟩
  endAt i x := arrived a h u x i
  blank _ _ := le_rfl
  carry := by
    intro i x n t hit
    change i+1+n ≤ Tape.depth t at hit
    change i+(n+1) ≤ Tape.depth t
    omega
  clock _ _ w _ := integer _ w

theorem ledger (h : Scale p r k) (u : ℕ) (x : Ω) (n : ℕ) :
    (line a h u).priceAt x 0 n = total a k u x n := by
  let f := line a h u
  have eq := D0.Meter.ledger (f.here 0 x) (f.prefixAt 0 n x)
  rw [finish,(f.observed 0 n x).2.1,zero_add] at eq
  change ((state a k u x n).now:ℝ) = ((state a k u x 0).now:ℝ) + f.priceAt x 0 n at eq
  simpa only [state,Tape.now,D0.Stationary.tape,min_self,zero,Nat.cast_zero,zero_add] using eq.symm

#print axioms D0.Origin.Pulse.zero
#print axioms D0.Origin.Pulse.many
#print axioms D0.Origin.Pulse.grows
#print axioms D0.Origin.Pulse.solvent
#print axioms D0.Origin.Pulse.live_from
#print axioms D0.Origin.Pulse.live
#print axioms D0.Origin.Pulse.arrived_from
#print axioms D0.Origin.Pulse.arrived
#print axioms D0.Origin.Pulse.integer
#print axioms D0.Origin.Pulse.ledger
end D0.Origin.Pulse
