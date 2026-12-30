import TwoStops
import Pulses

/-!
Use the arm and the retained bit as four coherent addresses 00,01,10,11.
Use the retained bit to select the known order of spin letters. Turns on
disjoint pairs arise by cancelling one turn and doubling the other.
-/
set_option autoImplicit false
noncomputable section
open Matrix
namespace D0Audit.Splitter.Board

abbrev Addr := Fin 4
abbrev Vector := Addr → ℂ

@[simp] theorem value_two {α : Type} (a b c d : α) : ![a,b,c,d] 2 = c := rfl
@[simp] theorem value_three {α : Type} (a b c d : α) : ![a,b,c,d] 3 = d := rfl

theorem vector_eq {x y : Vector} (a : x 0 = y 0) (b : x 1 = y 1)
    (c : x 2 = y 2) (d : x 3 = y 3) : x = y := by
  funext j
  fin_cases j <;> assumption

inductive Op
  | M  -- old parallel golden step
  | X  -- local i on the second arm
  | W  -- arm controls the retained bit
  | O (side tail : Bool)  -- two orders of the same spin letters
  deriving DecidableEq

open Op

def parallel (t p : ℝ) (z : Vector) : Vector :=
  ![t*z 0 - p*z 2, t*z 1 - p*z 3, p*z 0 + t*z 2, p*z 1 + t*z 3]

def field (z : Vector) : Vector := ![z 0,z 1,Complex.I*z 2,Complex.I*z 3]

def mark (side : Bool) (z : Vector) : Vector :=
  if side then ![-z 0,-z 1,z 2,-z 3] else ![-z 0,-z 1,-z 2,z 3]

def op (t p : ℝ) : Op → Vector → Vector
  | M => parallel t p
  | X => field
  | W => fun z => z ∘ Equiv.swap 2 3
  | O side tail => fun z => if tail then field (field (field (mark side z))) else mark side z

def run (t p : ℝ) : List Op → Vector → Vector
  | [], z => z
  | u :: w, z => run t p w (op t p u z)

variable {t p : ℝ}

theorem append (u w : List Op) (z : Vector) :
    run t p (u ++ w) z = run t p w (run t p u z) := by
  induction u generalizing z with
  | nil => rfl
  | cons _ _ ih => exact ih _

def flipBit (z : Vector) : Vector := ![z 1,z 0,z 3,z 2]

theorem symmetry (w : List Op) (old : ∀ s f, O s f ∉ w) (z : Vector) :
    run t p w (flipBit z) = flipBit (run t p w z) := by
  induction w generalizing z with
  | nil => rfl
  | cons u l ih =>
    have one : op t p u (flipBit z) = flipBit (op t p u z) := by
      cases u
      · rfl
      · rfl
      · funext i; fin_cases i <;> rfl
      · rename_i s f
        exact (old s f (by simp)).elim
    rw [run,one,ih (fun s f m => old s f (List.mem_cons_of_mem _ m)),← run]

/-- The original orientation of the record operation cannot isolate
even a doubled rotation of 00 with 10. -/
theorem obstruction (ht : 0 < t) (hp : 0 < p) (w : List Op) (old : ∀ s f, O s f ∉ w) :
    ¬ ∀ z, run t p w z = act 0 2 (twice t p) z := by
  intro wrong
  have issue := congrFun (symmetry (t:=t) (p:=p) w old ![1,0,0,0]) 3
  rw [wrong,wrong] at issue
  simp +decide [flipBit,act,put,twice,mix] at issue
  have nz : (2:ℂ)*p*t ≠ 0 := by exact_mod_cast (show (2:ℝ)*p*t ≠ 0 by positivity)
  exact nz (by linear_combination -issue)

def start : Vector := ![1,0,0,0]
def prepare : List Op := [M,W,M]

theorem anchors (sqT : t^2=p) :
    run t p prepare start = ![(p:ℂ),-(p:ℂ)^2,p*t,p*t] := by
  have s : (t:ℂ)^2 = p := by exact_mod_cast sqT
  apply vector_eq <;> simp +decide [prepare,run,op,parallel,start,Equiv.swap_apply_def] <;>
    first | ring1 | linear_combination s

def left (side : Bool) : Addr := if side then 1 else 0
def right (side : Bool) : Addr := if side then 3 else 2

def base (side : Bool) : List Op := [M,O side false,M,O side false]

theorem base_eq (unit : t^2+p^2=1) (side : Bool) (z : Vector) :
    run t p (base side) z = act (left side) (right side) (twice t p) z := by
  have e : (t:ℂ)^2+(p:ℂ)^2=1 := by exact_mod_cast unit
  cases side <;> apply vector_eq <;>
    simp +decide [base,run,op,mark,parallel,act,put,mix,twice,left,right] <;>
    first | ring1 | linear_combination z 0 * e | linear_combination z 1 * e |
      linear_combination z 2 * e | linear_combination z 3 * e

end D0Audit.Splitter.Board
