import WasteDebit

/-!
Start at any actual cut. Keep every earlier payment, and replace each
later step by its irreducible public charge. All future lists keep the
same admission, price and goal truth.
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
variable {S : Type} {σ : ℕ → S} {a l t₀ : ℕ}

def trim (fund : Funded y f) (d i : ℕ) :=
  if i < d then (account fund).spent i () else reduced fund i

variable (fund : Funded y f)
include fund

theorem chosen_amount (d i : ℕ) : compatible fund i (trim fund d i) := by
  unfold trim
  split
  · exact fun n => bill_update fund i n
  exact (enough fund i).2.2

theorem cut_bill (d : ℕ) : Funded y (cumulative (trim fund d)) :=
  on_one_tape fund (chosen_amount fund d)

theorem cut_menu (d : ℕ) :
    menu (account fund) (account (cut_bill fund d)) :=
  preserves_all fund (chosen_amount fund d)

theorem cut_paid (d i : ℕ) :
    (account (cut_bill fund d)).spent i () = trim fund d i := by
  apply Nat.add_left_cancel (n:=cumulative (trim fund d) i)
  rw [paid_nat (cut_bill fund d)]
  rfl

theorem keeps_past (d i : ℕ) (le : i ≤ d) :
    cumulative (trim fund d) i = f i := by
  induction i with
  | zero => exact fund.zero.symm
  | succ i ih =>
    rw [cumulative,ih (by omega),trim,if_pos (show i<d by omega)]
    exact paid_nat fund _

theorem never_higher (d i : ℕ) : trim fund d i ≤ (account fund).spent i () := by
  unfold trim
  split
  · exact le_rfl
  exact (enough fund i).2.1

def returned (fund : Funded y f) (d i : ℕ) := f i - cumulative (trim fund d) i

theorem whole_refund (d i : ℕ) :
    cumulative (trim fund d) i + returned fund d i = f i := by
  apply Nat.add_sub_of_le
  induction i with
  | zero => exact Nat.zero_le _
  | succ i ih =>
    rw [cumulative,← paid_nat fund i]
    exact add_le_add ih (never_higher fund d i)

theorem refund_step (d i : ℕ) :
    returned fund d (i+1) + trim fund d i =
      returned fund d i + (account fund).spent i () := by
  have hi := whole_refund fund d (i+1)
  rw [cumulative] at hi
  have lo := whole_refund fund d i
  have spent := paid_nat fund i
  omega

theorem refund_grows (d : ℕ) : Monotone (returned fund d) := by
  apply monotone_nat_of_le_succ
  intro i
  have up := never_higher fund d i
  have eq := refund_step fund d i
  omega

theorem exact_refund (d i n : ℕ) :
    (account fund).priceAt () i n = (account (cut_bill fund d)).priceAt () i n +
      ((returned fund d (i+n) - returned fund d i : ℕ):ℝ) := by
  rw [amount,amount,Nat.cast_sub (refund_grows fund d (Nat.le_add_right i n))]
  have eq (j : ℕ) : (cumulative (trim fund d) j:ℝ) + (returned fund d j:ℝ) = f j :=
    by exact_mod_cast whole_refund fund d j
  linarith [eq i,eq (i+n)]

#print axioms D0.Origin.Path.chosen_amount
#print axioms D0.Origin.Path.cut_bill
#print axioms D0.Origin.Path.cut_menu
#print axioms D0.Origin.Path.cut_paid
#print axioms D0.Origin.Path.keeps_past
#print axioms D0.Origin.Path.never_higher
#print axioms D0.Origin.Path.whole_refund
#print axioms D0.Origin.Path.refund_step
#print axioms D0.Origin.Path.refund_grows
#print axioms D0.Origin.Path.exact_refund
end D0.Origin.Path
