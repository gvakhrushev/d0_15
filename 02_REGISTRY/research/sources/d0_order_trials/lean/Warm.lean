import Calendar
import WindowGate

/-!
One earlier paid window replaces the future promise from rival
endpoints. The preparation and timing rights are explicit observations.
The same starts work for a whole preassigned finite family of tasks.
-/
noncomputable section
namespace D0.Calendar
open D0.Far D0.Spot D0.ScenePrice D0.Foundation.EndogenousActionQuantum

structure Windows (f : ℕ → ℕ) (v : ℝ) (T h k : ℕ) : Prop where
  start : 0 < h
  first : ∀ i ≤ k+T, f (h+i) = f h + high v i
  reset : ∀ j ≤ T, high v (k+j) = high v k + low v j

theorem choose {f : ℕ → ℕ} {u v : ℝ} (pos : 0 < v) (irr : Irrational v)
    (regular : Rounded v u f) (T N : ℕ) :
    ∃ h ≥ N, ∃ k ≥ N, Windows f v T h k := by
  obtain ⟨k,hk,r⟩ := reset pos T N
  obtain ⟨h,hh,c⟩ := calendar pos irr regular (k+T) (N+1)
  exact ⟨h,by omega,k,hk,by omega,c,r⟩

variable {D : ProspectiveDynamics} {s : D.State} {goal : D.State → Prop}
  {f pop : ℕ → ℕ} {v : ℝ} {T h k j : ℕ}

/-- The earlier bill and the intervening bill are paid before the
alternative is chosen. Only a replay of their concatenation with each
successful competitor is required at the requested stop. -/
structure Reading (D : ProspectiveDynamics) (s : D.State) (goal : D.State → Prop)
    (pop f : ℕ → ℕ) (v : ℝ) (h k j : ℕ) where
  chosen : List D.Action
  live : D.executable s chosen
  done : goal (D.run s chosen)
  early : ℝ
  middle : ℝ
  initial : early ≤ (f h:ℝ)
  bridge : Receipt (pop (h+k)) (early+middle)
  cutoff : middle ≤ (high v k:ℝ)
  cap : middle + D.totalPrice s chosen ≤ (high v (k+j):ℝ)
  rival : ∀ w, D.executable s w → goal (D.run s w) →
    Receipt (pop (h+(k+j))) (early+(middle+D.totalPrice s w))

/-- Minimal comparison, before the separate checks for the amounts.
In particular there is no assumption that the past itself has minimum
price or that all rival end states carry the same future services. -/
theorem lower {chosen : List D.Action} {early middle : ℝ} {base span pop : ℕ}
    (short : Nat.fib (base+span+2) < pop)
    (initial : early ≤ (base:ℝ))
    (cap : middle + D.totalPrice s chosen ≤ (span:ℝ))
    (replay : ∀ w, D.executable s w → goal (D.run s w) →
      Receipt pop (early+(middle+D.totalPrice s w)))
    (w : List D.Action) (ok : D.executable s w) (goal' : goal (D.run s w)) :
    D.totalPrice s chosen ≤ D.totalPrice s w := by
  have enough := excludes short (replay w ok goal')
  push_cast at enough
  linarith

variable (short : ∀ n, 0 < n → Nat.fib (f n+2) < pop n)
  (calendar : Windows f v T h k) (stop : j ≤ T)
  (x : Reading D s goal pop f v h k j)
include short calendar stop x

/-- No bridge measurement or isolated lower bound on the early bill
is used in deriving the minimum. This works for real-valued bills. -/
theorem compare (w : List D.Action) (ok : D.executable s w) (goal' : goal (D.run s w)) :
    D.totalPrice s x.chosen ≤ D.totalPrice s w := by
  have lacks := short (h+(k+j)) (by have := calendar.start; omega)
  rw [calendar.first _ (by omega)] at lacks
  exact lower lacks x.initial x.cap x.rival w ok goal'

theorem correct :
    x.early = (f h:ℝ) ∧ x.middle = (high v k:ℝ) ∧
    D.totalPrice s x.chosen = (low v j:ℝ) := by
  have h0 := calendar.start
  have atCut := excludes (short (h+k) (by omega)) x.bridge
  have atEnd := excludes (short (h+(k+j)) (by omega)) (x.rival x.chosen x.live x.done)
  have deadline := x.cap
  rw [calendar.first _ (by omega)] at atCut
  rw [calendar.first _ (by omega),calendar.reset j stop] at atEnd
  rw [calendar.reset j stop] at deadline
  push_cast at atCut atEnd deadline
  exact ⟨by linarith [x.initial,x.cutoff],by linarith [x.initial,x.cutoff],
    by linarith [x.initial,x.cutoff]⟩

def accepted : ProspectiveExecution D where
  initial := s
  goal := goal
  chosen := x.chosen
  chosen_executable := x.live
  chosen_goal := x.done
  optimal := compare short calendar stop x

#print axioms lower
#print axioms choose
#print axioms compare
#print axioms correct
#print axioms accepted
end D0.Calendar
