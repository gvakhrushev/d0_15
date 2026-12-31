import PathExcess
import PathSaving
import PathSpacing
import PathEcho

/-!
The rival may terminate. We prepend the actual past to its order and
use a spacing favourable to every initial cell. Sixty integer savings
then leave more excess than any later underspend can erase.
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


theorem saved (yes : cheaper x v i d) : 1 ≤ balance x v (i+d) i := by
  obtain ⟨a,ok,cheap⟩ := yes
  have low := (least ok).trans_lt cheap
  have one := Work.discrete (s:=x) (x:=v) (i:=i) (n:=d) (t:=0) (by simpa using low)
  norm_num at one
  rw [balance,Nat.add_sub_cancel_left]
  linarith

theorem prepend_paid (old : SingleBill.retest x) (a : ℕ) (fit : a ≤ i) (endAt : i+d=a+n)
    (fine : ∀ t : D0.Shared.Cell, 2*k*n+1/20 < (D0.Shared.fee t n:ℝ)+1)
    (yes : cheaper x v i d) : 2*k*n+1/20 ≤ x.priceAt v a n := by
  obtain ⟨t,lo⟩ := SingleBill.quoted old v a n
  have lower : (D0.Shared.fee t n:ℝ) ≤ x.quote a n v := by exact_mod_cast lo
  have paid := (saved yes).trans (decreasing x v (i+d) fit)
  rw [endAt,balance,Nat.add_sub_cancel_left] at paid
  linarith [fine t]

theorem cascade (old : SingleBill.retest x) (i : ℕ) (fit : d ≤ n)
    (fine : ∀ t : D0.Shared.Cell, 2*k*n+1/20 < (D0.Shared.fee t n:ℝ)+1)
    (yes : ∀ j < L, cheaper x v (i+n*(j+1)) d) :
    2*k*(n*L:ℕ)+(L:ℝ)/20 ≤ x.priceAt v (i+d) (n*L) := by
  induction L with
  | zero => simp [Run.priceAt,Run.sum]
  | succ L ih =>
    have charge := prepend_paid old (i+d+n*L) (by rw [Nat.mul_succ]; omega)
      (by rw [Nat.mul_succ]; omega) fine (yes L (by omega))
    have earlier := ih (fun j hj => yes j (by omega))
    rw [Nat.mul_succ,x.chain,Nat.cast_add]
    push_cast at earlier ⊢
    linarith

theorem sixty (old : SingleBill.retest x) (i : ℕ) (fit : d ≤ n)
    (fine : ∀ t : D0.Shared.Cell, 2*k*n+1/20 < (D0.Shared.fee t n:ℝ)+1)
    (yes : ∀ j < 60, cheaper x v (i+n*(j+1)) d) :
    2*k*(n*60:ℕ)+3 ≤ x.priceAt v (i+d) (n*60) := by
  simpa only [show ((60:ℕ):ℝ)/20 = 3 by norm_num] using cascade old i fit fine yes

#print axioms D0.Origin.Path.saved
#print axioms D0.Origin.Path.prepend_paid
#print axioms D0.Origin.Path.cascade
#print axioms D0.Origin.Path.sixty
end D0.Origin.Path
