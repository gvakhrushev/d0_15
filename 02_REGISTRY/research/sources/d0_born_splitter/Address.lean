import Board

/-! Exactly four physical edges. Reusing the forward write exchanges
the two upper addresses. No reverse XOR or separately addressed phase. -/
set_option autoImplicit false
noncomputable section
namespace D0Audit.Splitter.Board
open Op
variable {t p : ℝ}

def turn (back imag : Bool) (t p : ℝ) :=
  if imag then crossTurn (twice t (-p)) else twice t (if back then -p else p)

def central (side imag : Bool) :=
  if imag then [X,M,O side false,M,O side true] else base side

theorem negative_phase (side : Bool) (t p : ℝ) (z : Vector) :
    field (field (field (act (left side) (right side) (twice t p) (field z)))) =
    act (left side) (right side) (crossTurn (twice t (-p))) z := by
  cases side <;> apply vector_eq <;>
    simp +decide [field,act,put,crossTurn,J₂,left,right,twice,mix] <;>
    ring_nf <;> simp <;> ring

theorem central_eq (unit : t^2+p^2=1) (side imag : Bool) (z : Vector) :
    run t p (central side imag) z =
      act (left side) (right side) (turn false imag t p) z := by
  cases imag
  · exact base_eq unit side z
  change field (field (field (run t p (base side) (field z)))) = _
  rw [base_eq unit]
  exact negative_phase _ _ _ _

theorem flip_turn (t p : ℝ) (imag : Bool) (x y : ℂ) :
    turn false imag t p (y,x) = (turn true imag t p (x,y)).swap := by
  cases imag <;> apply Prod.ext <;>
    simp [turn,twice,crossTurn,J₂,mix] <;>
    ring_nf <;> simp

theorem flip_action (i j : Addr) (ne : i ≠ j) (imag : Bool) (z : Vector) :
    act j i (turn false imag t p) z = act i j (turn true imag t p) z := by
  funext k
  rw [act,flip_turn]
  by_cases h : k = i
  · simp [h,act,put,ne]
  by_cases l : k = j <;> simp [l,h,act,put,ne.symm]

def high (i : Addr) : Bool := decide (2 ≤ i)

def route (side flip imag : Bool) : List Op :=
  if flip then [W] ++ central side imag ++ [W] else central side imag

def target (side flip : Bool) : Addr := right (if flip then !side else side)

theorem routed (unit : t^2+p^2=1) (side flip imag : Bool) (z : Vector) :
    run t p (route side flip imag) z =
      act (left side) (target side flip) (turn false imag t p) z := by
  cases flip
  · exact central_eq unit side imag z
  simp only [route, if_true, append, central_eq unit]
  cases side <;> apply vector_eq <;>
    simp +decide [run,op,act,put,left,right,target,Equiv.swap_apply_def]

def direct (i j : Addr) (imag : Bool) :=
  route (decide (i = 1)) (decide (right (decide (i = 1)) ≠ j)) imag

theorem layout : ∀ i j : Addr, high i = false → high j = true →
    left (decide (i = 1)) = i ∧
    target (decide (i = 1)) (decide (right (decide (i = 1)) ≠ j)) = j := by decide

theorem direct_eq (unit : t^2+p^2=1) {i j : Addr} (lo : high i = false) (hi : high j = true)
    (imag : Bool) (z : Vector) :
    run t p (direct i j imag) z = act i j (turn false imag t p) z := by
  obtain ⟨a,b⟩ := layout _ _ lo hi
  rw [direct,routed unit,a,b]

def program (i j : Addr) (imag : Bool) :=
  if high i then direct j i imag else direct i j imag

theorem compile (unit : t^2+p^2=1) (i j : Addr) (ij : high i ≠ high j)
    (imag : Bool) (z : Vector) :
    run t p (program i j imag) z = act i j (turn (high i) imag t p) z := by
  by_cases h : high i = true
  · have lo : high j = false := by cases hj : high j <;> simp_all
    rw [program,if_pos h,direct_eq unit lo h,flip_action i j (fun x => ij (congrArg high x)),h]
  have lo : high i = false := by simpa using h
  have hi : high j = true := by cases hj : high j <;> simp_all
  rw [program,if_neg h,direct_eq unit lo hi,lo]

def mate : Addr → Addr := ![1,0,3,2]

theorem centre : ∀ k : Addr, mate k ≠ k ∧
    ∀ j : Addr, j ≠ k → mate k ≠ j → high (mate k) ≠ high j := by decide

end D0Audit.Splitter.Board
