import Criterion
import Model

/-! A nonempty bench on literal finite records from the blank. Unknown commands do nothing. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

open Real

def mac (w : List Letter) : List Op :=
  if w = prepare.flatMap expand then prepare else
  if w = word 0 2 false then program 0 2 false else
  if w = word 0 2 true  then program 0 2 true else
  if w = word 1 3 false then program 1 3 false else
  if w = word 1 3 true  then program 1 3 true else
  if w = word 0 3 false then program 0 3 false else
  if w = word 1 2 false then program 1 2 false else []

theorem decode_menu : ∀ (i j : Addr) (b : Bool), high i ≠ high j →
    (b = false ∨ bit i = bit j) → mac (word i j b) = program i j b := by decide

variable {t p : ℝ}

theorem op_unit (unit : t^2 + p^2 = 1) (a : Op) (z : Vector) :
    energy univ (op t p a z) = energy univ z := by
  cases a with
  | M =>
    have r := mix_unit unit (z 0) (z 2)
    have s := mix_unit unit (z 1) (z 3)
    simp only [mix] at r s
    simp [energy,Fin.sum_univ_four,op,parallel]
    linarith
  | W =>
    simp +decide [energy,Fin.sum_univ_four,op,Equiv.swap_apply_def]
    ring
  | X => simp [op,energy,Fin.sum_univ_four,field,sq]
  | O side tail =>
    cases side <;> cases tail <;> simp [op,energy,Fin.sum_univ_four,mark,field,sq]

theorem run_unit (unit : t^2 + p^2 = 1) (u : List Op) (z : Vector) :
    energy univ (run t p u z) = energy univ z := by
  induction u generalizing z with
  | nil => rfl
  | cons a u ih => exact (ih _).trans (op_unit unit a z)

def signal (t p : ℝ) (ws : Blocks) : Vector := run t p (ws.flatMap mac) start

theorem from_start (unit : t^2 + p^2 = 1) (ws : Blocks) :
    energy univ (signal t p ws) = 1 := by
  rw [signal,run_unit unit]
  simp [energy,start,Fin.sum_univ_four]

def board (unit : t^2 + p^2 = 1) : Device Addr Blocks where
  amp := signal t p
  out ws i := sq (signal t p ws i)
  unit := from_start unit
  prob ws i := ⟨sq_nonnegative _,(single_le_sum (f := fun a => sq (signal t p ws a))
    (fun _ _ => sq_nonnegative _) (mem_univ i)).trans_eq (from_start unit ws)⟩
  one := from_start unit

theorem apply_word (ws : Blocks) (u : List Op) (eq : mac (u.flatMap expand) = u) :
    slice (signal t p (ws ++ [u.flatMap expand])) =
      play t p (u.flatMap expand) (slice (signal t p ws)) := by
  simp [signal,List.flatMap_append,eq,Board.append,restricted_word]

def actualBench (ht : 0 < t) (hp : 0 < p) (root : p + p^2 = 1) (square : t^2 = p) :
    Bench (board (t := t) (p := p) (by rw [square,root])) t p where
  ht := ht
  hp := hp
  root := root
  square := square
  after ws w := ws ++ [w]
  programs ws i j edge b need := apply_word ws _ (decode_menu i j b edge need)
  preparation ws _ := apply_word ws prepare (by decide)

theorem literal (unit : t^2 + p^2 = 1) : FromBlank (board unit) t p :=
  fun ws => ⟨(ws.flatMap mac).flatMap expand,restricted_word _ _⟩

/-- The shared starting assumptions are consistent with a square law, the
two-reader construction for any selected pair and the original comparison. -/
theorem inhabited (P : D0.Foundation.VerifiabilityNecessity.VerificationProtocol)
    (code : Bool → P.State) :
    ∃ (t p : ℝ) (D : Device Addr Blocks) (A : Bench D t p),
      FromBlank D t p ∧ D.amp [] = start ∧ Pairs A [] ∧ CanKeep D P code ∧
      (∀ h i, D.out h i = ‖D.amp h i‖ ^ 2) := by
  let p := goldenRatio - 1
  let t := Real.sqrt p
  have hp : 0 < p := sub_pos.mpr one_lt_goldenRatio
  have root : p + p^2 = 1 := by unfold p; nlinarith [goldenRatio_sq]
  have square : t^2 = p := Real.sq_sqrt hp.le
  have norm : t^2+p^2 = 1 := by rw [square,root]
  let D := board norm
  let A := actualBench (Real.sqrt_pos.mpr hp) hp root square
  have init : D.amp [] = start := rfl
  have law (h : Blocks) (i : Addr) : D.out h i = ‖D.amp h i‖ ^ 2 := rfl
  exact ⟨t,p,D,A,literal norm,init,covered_pairs A [] law,
    A.square_allows_check init law P code,law⟩

end D0Audit.Splitter.Board.Retention
