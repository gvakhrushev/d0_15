import PathPanel

/-!
The previously authorized charge of a window lies strictly inside
the resolution range of the finite menu. Even an arbitrarily costly
past cannot increase this remaining price without bound.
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

variable (h : Scale p r k) (fund : Funded y f)
include h fund

theorem quote_window (i n : ℕ) (pos : 0 < n) :
    2*k*n-19/10 < ((account fund).quote i n ():ℝ) ∧
      ((account fund).quote i n ():ℝ) < 2*k*n+19/10 := by
  constructor
  · obtain ⟨z,cap⟩ := SingleBill.quoted (retained fund) () i n
    linarith [margin h pos z,
      show (D0.Shared.fee z n:ℝ) ≤ (account fund).quote i n () by exact_mod_cast cap]
  rw [bill_at,future fund]
  obtain ⟨t,le,eq⟩ := D0.Shared.tight f (pairOf y) i n
  rw [eq,Nat.cast_add]
  have paid : (f t:ℝ)+D0.Shared.fee (pairOf y t) (i-t) ≤ f i := by
    exact_mod_cast fund.old i t le
  have early : 2*k*(i-t:ℕ) < (D0.Shared.fee (pairOf y t) (i-t):ℝ)+19/10 := by
    by_cases zero : i-t=0
    · simp [zero]
    exact margin h (Nat.pos_of_ne_zero zero) _
  have cap := D0.Shared.joint_rate h (show 0 < i-t+n by omega) (y t).1
  change (D0.Shared.fee (pairOf y t) (i-t+n):ℝ) < _ at cap
  rw [Nat.cast_add] at cap
  linarith

variable (board : Board N w work)
include board

theorem menu_range (i : ℕ) :
    fixedFee work N w i + 6 ≤ (account fund).quote i (N*2) () + 1 ∧
      (account fund).quote i (N*2) () + 1 ≤ fixedFee work N w i + 462 := by
  have pn : 0 < N := by have := board.least; omega
  have win := quote_window h fund i (N*2) (by omega)
  have init := D0.Shared.joint_rate h pn .a
  have old := margin h pn (.a,.a)
  change 2*k*N < (D0.Shared.joint .a N:ℝ)+19/10 at old
  have side : (w:ℝ)+work.total N 1 i 1 ≤ 48 := by
    have le : work.total N 1 i 1 ≤ work.limit := by
      simpa only [Nat.mul_one] using work.bounded N 1 i 1
    exact_mod_cast (Nat.add_le_add_left le w).trans board.charged
  have low : 7 ≤ (N:ℝ) := by exact_mod_cast board.least
  have high : (N:ℝ) ≤ 31 := by exact_mod_cast board.largest
  have lo := mul_le_mul_of_nonneg_right (D0.Far.bounds h).1.le (Nat.cast_nonneg N)
  have hi := mul_le_mul_of_nonneg_right (D0.Far.bounds h).2.le (Nat.cast_nonneg N)
  push_cast at win
  have paid : ((fixedFee work N w i:ℕ):ℝ) = D0.Shared.joint .a N + (w:ℝ) + work.total N 1 i 1 :=
    by simp [fixedFee]
  have first : (fixedFee work N w i:ℝ)+6 ≤ (account fund).quote i (N*2) ()+(1:ℝ) :=
    by linarith
  have second : ((account fund).quote i (N*2) ():ℝ)+1 ≤ fixedFee work N w i+(462:ℝ) :=
    by linarith [Nat.cast_nonneg (α:=ℝ) w,Nat.cast_nonneg (α:=ℝ) (work.total N 1 i 1)]
  exact ⟨by exact_mod_cast first,by exact_mod_cast second⟩

theorem critical_item (B : Stream 1 ℕ) (i : ℕ) :
    ∃ j l, fixedFee work N w i + sumAt (B.send 1) (bank j l) (bank j 0) i 1 =
      (account fund).quote i (N*2) () + 1 := by
  obtain ⟨j,all⟩ := exact_pair B i
  have room := menu_range h fund board i
  let l := (account fund).quote i (N*2) () + 1 - (fixedFee work N w i + 6)
  refine ⟨j,⟨l,by unfold l; omega⟩,?_⟩
  rw [all]
  dsimp only [l]
  omega

#print axioms D0.Origin.Path.quote_window
#print axioms D0.Origin.Path.menu_range
#print axioms D0.Origin.Path.critical_item
end D0.Origin.Path
