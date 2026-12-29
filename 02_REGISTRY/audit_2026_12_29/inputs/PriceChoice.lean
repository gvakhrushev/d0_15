import D0.Foundation.ProspectiveExecution
import Mathlib.InformationTheory.Hamming

/- Negative control for the inference from the verification interface to a chosen law.
   Identical start, goal, full observations and allowed operations.
   This does not purport to implement Book 03 or the reviewed clock. -/
namespace D0Audit.Price
open D0.Foundation.VerifiabilityNecessity
open D0.Foundation.EndogenousActionQuantum

abbrev S := Fin 5 → Bool
abbrev M := Fin 6

def machine : VerificationProtocol where
  State := S
  Record := S
  Line := Fin 3
  Catalogue := Bool
  record := id
  compare := fun _ _ a b => decide (a ≠ b)

theorem verified : VerificationContract machine where
  state_nontrivial := inferInstanceAs (Nontrivial S)
  line_nontrivial := inferInstanceAs (Nontrivial (Fin 3))
  catalogue_nonempty := ⟨false⟩
  correct := by intro _ _ _ _; rfl

def start : S := fun _ => false
def goal : S := fun i => decide (i.val < 4)

def mask (a : M) (i : Fin 5) : Bool :=
  if a.val < 4 then decide (i.val = a.val)
  else if a.val = 4 then decide (i.val < 2 ∨ i.val = 4)
  else decide (2 ≤ i.val)

def move (x : S) (a : M) : S := fun i => xor (x i) (mask a i)

theorem changes (x : S) (a : M) : x ≠ move x a := by
  have existsBit : ∀ m : M, ∃ i, mask m i = true := by decide
  obtain ⟨i,hi⟩ := existsBit a
  intro e
  have h := congrFun e i
  simp [move, hi] at h

theorem reversible (x : S) (a : M) : move (move x a) a = x := by
  funext i
  simp only [move]
  cases x i <;> cases mask a i <;> rfl

def byStep : ActionProtocol machine := canonicalActionProtocol machine

def byBit : ActionProtocol machine where
  action := fun x y => (hammingDist (x : S) (y : S) : ℝ)
  action_refl := by intro x; simp
  action_nontrivial := by
    intro x y h
    have hh : 1 ≤ hammingDist (x : S) (y : S) := hammingDist_pos.mpr h
    exact_mod_cast hh

def system (A : ActionProtocol machine) : ProspectiveDynamics where
  State := S
  Action := M
  step := move
  allowed := fun _ _ => True
  price := fun x m => A.action x (move x m)

def fast : List M := [4,5]
def direct : List M := [0,1,2,3]

theorem fast_goal (A : ActionProtocol machine) : (system A).run start fast = goal := by
  change move (move start 4) 5 = goal
  funext i
  fin_cases i <;> rfl

theorem direct_goal (A : ActionProtocol machine) : (system A).run start direct = goal := by
  change move (move (move (move start 0) 1) 2) 3 = goal
  funext i
  fin_cases i <;> rfl

theorem allowed (A : ActionProtocol machine) (x : S) (w : List M) :
    (system A).executable x w := by
  induction w generalizing x with
  | nil => trivial
  | cons a tail ih => exact ⟨trivial, ih (move x a)⟩

theorem amount (x : S) (w : List M) :
    (system byStep).totalPrice x w = (w.length : ℝ) := by
  induction w generalizing x with
  | nil => simp [ProspectiveDynamics.totalPrice]
  | cons a tail ih =>
    change byStep.action x (move x a) + (system byStep).totalPrice (move x a) tail = _
    rw [ih]
    have unit : byStep.action x (move x a) = 1 :=
      if_neg (changes x a)
    rw [unit]
    simp [add_comm]

def travel (x : S) : List M → ℕ
  | [] => 0
  | m::ms => hammingDist x (move x m) + travel (move x m) ms

theorem cost (x : S) (w : List M) :
    (system byBit).totalPrice x w = (travel x w : ℝ) := by
  induction w generalizing x with
  | nil => simp [ProspectiveDynamics.totalPrice, travel]
  | cons a tail ih =>
    change (hammingDist x (move x a) : ℝ) + (system byBit).totalPrice (move x a) tail = _
    rw [ih, travel, Nat.cast_add]

theorem lower (x : S) (w : List M) :
    hammingDist x ((system byBit).run x w : S) ≤ travel x w := by
  induction w generalizing x with
  | nil => simp [ProspectiveDynamics.run, travel]
  | cons a tail ih =>
    exact le_trans (hammingDist_triangle x (move x a) ((system byBit).run (move x a) tail : S))
      (Nat.add_le_add_left (ih (move x a)) _)

theorem min_steps (w : List M) (h : (system byStep).run start w = goal) :
    2 ≤ w.length := by
  cases w with
  | nil =>
    have d : start 0 ≠ goal 0 := by decide
    exact (d (congrFun (show start = goal from h) 0)).elim
  | cons a l =>
    cases l with
    | nil =>
      have d : ∀ m : M, ∃ i : Fin 5, move start m i ≠ goal i := by decide
      obtain ⟨i,hi⟩ := d a
      exact (hi (congrFun (show move start a = goal from h) i)).elim
    | cons => simp

def stepOptimum : ProspectiveExecution (system byStep) where
  initial := start
  goal := fun x => x = goal
  chosen := fast
  chosen_executable := allowed _ _ _
  chosen_goal := fast_goal _
  optimal := by
    intro w _ h
    change (system byStep).totalPrice start fast ≤ (system byStep).totalPrice start w
    rw [amount,amount]
    exact_mod_cast (show fast.length ≤ (w : List M).length from min_steps w h)

def bitOptimum : ProspectiveExecution (system byBit) where
  initial := start
  goal := fun x => x = goal
  chosen := direct
  chosen_executable := allowed _ _ _
  chosen_goal := direct_goal _
  optimal := by
    intro w _ h
    change (system byBit).totalPrice start direct ≤ (system byBit).totalPrice start w
    rw [cost,cost]
    have hh := lower start w
    rw [h] at hh
    have hg : travel start direct = hammingDist start goal := by decide
    rw [hg]
    exact_mod_cast hh

theorem reverse_ranking :
    (system byStep).totalPrice start fast < (system byStep).totalPrice start direct ∧
    (system byBit).totalPrice start direct < (system byBit).totalPrice start fast := by
  rw [amount, amount, cost, cost]
  have hd : travel start direct = 4 := by decide
  have hf : travel start fast = 6 := by decide
  rw [hd, hf]
  norm_num [fast, direct]

#print axioms verified
#print axioms stepOptimum
#print axioms bitOptimum
#print axioms reverse_ranking
end D0Audit.Price
