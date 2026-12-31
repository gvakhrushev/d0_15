import PathFreeze

/-!
Only the first marked pair, the two original handling ticks, and
the actual fixed expenses of that pair. Neither an extra delay dial
nor a change in the price of a letter is part of this menu.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open Filter
open scoped Classical Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω} {v : Ω}
  {p r k : ℝ} {N w d i j n K L M c b : ℕ} {P : VerificationProtocol}
  {t u : Dictionary d d} {z z' : Zone}

open Serial
variable {R : Type} {emit : R → List Bool} {A : Stream d ℕ} {work : Expenses ℕ}

variable {F : ∀ d : ℕ, D0.Bias.Stream d ℕ} {s : Zone} {g q : ℕ}

open D0.Meter
variable {y : ℕ → Vertex} {f g : ℕ → ℕ}
open D0.Foundation.M1ClassAdmissibility
variable {b₀ a₀ : Run device Unit} {H U : ℕ → ℕ}
variable {B : Stream 1 ℕ} {j₀ : Fin 502} {l₀ : Fin 457}

structure Board (N w : ℕ) (work : Expenses ℕ) : Prop where
  least : 7 ≤ N
  largest : N ≤ 31
  fits : Calendar.fitsAt N w 1
  charged : w+work.limit ≤ 48

theorem shortest_board : Board 7 0 (Expenses.flat ℕ 0) :=
  ⟨by decide,by decide,by change (3+0)*2 < 7; decide,by change 0+0 ≤ 48; decide⟩

theorem paid_board : Board 11 2 (Expenses.flat ℕ 5) :=
  ⟨by decide,by decide,by change (3+2)*2 < 11; decide,by change 2+5 ≤ 48; decide⟩

def fixedFee (work : Expenses ℕ) (N w i : ℕ) :=
  D0.Shared.joint .a N + w + work.total N 1 i 1

def onFile (x : Run D Ω) (v : Ω) (P : VerificationProtocol) (emit : R → List Bool)
    (B : Stream 1 ℕ) (work : Expenses ℕ) (N w i : ℕ) (j : Fin 502) (l : Fin 457) :=
  frozen work (B.send 1) (cuts x v) emit N w (bank j l) (bank j 0) P i 1

variable (board : Board N w work)
include board

theorem first_room (x : Run D Ω) (v : Ω) (i : ℕ) :
    Serial.available work (cuts x v) N w 1 i 0 =
      x.priceAt v i (N*2) - fixedFee work N w i := by
  have eq : Calendar.frame N (Calendar.width 1) 0 = 0 :=
    Nat.div_eq_of_lt (show (2*(0+1)-1:ℕ) < N by have := board.least; omega)
  have tag : Batch.saved (Calendar.keep N (Calendar.width 1)) 1 = 0 := by
    rw [Batch.saved,Finset.sum_range_one]; rfl
  rw [Serial.available,free,same_work,Nat.add_zero,eq,tag,fixedFee]
  push_cast
  ring

variable (V : VerificationContract P) (ready : supplies emit)
include V ready

theorem fixed_answer :
    onFile x v P emit B work N w i j₀ l₀ ↔
      x.priceAt v i (N*2) <
        ((fixedFee work N w i + sumAt (B.send 1) (bank j₀ l₀) (bank j₀ 0) i 1 : ℕ):ℝ) := by
  have pos := Nat.lt_of_lt_of_le (by decide : 0 < 7) board.least
  rw [onFile,saved_iff V ready pos (fun s => (complete_tree _ _ s).1)
    (fun s => (complete_tree _ _ s).1)]
  rw [Nat.cast_add]
  constructor
  · rintro ⟨j,le,low⟩
    rw [show j=0 by omega,first_room board] at low
    linarith
  intro yes
  refine ⟨0,by decide,?_⟩
  rw [first_room board]
  linarith

theorem fixed_collision :
    ¬ onFile x v P emit B work N w i j₀ l₀ ↔
      collision work (B.send 1) (cuts x v) emit N w (bank j₀ l₀) (bank j₀ 0) i 1 := by
  have pos := Nat.lt_of_lt_of_le (by decide : 0 < 7) board.least
  exact ⟨fun no => overlap ready pos (fun s => (complete_tree _ _ s).1)
    (fun s => (complete_tree _ _ s).1) (fun yes => no (stored V pos yes)),
    fun hit yes => no_overlap V yes hit⟩

#print axioms D0.Origin.Path.shortest_board
#print axioms D0.Origin.Path.paid_board
#print axioms D0.Origin.Path.first_room
#print axioms D0.Origin.Path.fixed_answer
#print axioms D0.Origin.Path.fixed_collision
end D0.Origin.Path
