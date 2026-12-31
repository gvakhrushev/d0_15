import PathAlternatives

/-!
Read one exact early deadline in the existing verification game. A
nonnegative integer load is charged to the stale reader at one pair.
Each fixed setting is an ordinary bounded Expenses schedule. It gives
no new money to either side.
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


def loadAt (m b : ℕ) : Expenses ℕ where
  extra _ _ _ j := if j=m then b else 0
  limit := b
  bounded _ _ _ n := by
    refine le_trans (Finset.sum_le_sum (s:=Finset.range n) (fun j _ =>
      show (if j=m then b else 0) ≤ b by split <;> omega)) ?_
    simp [mul_comm]

theorem load_before (m b : ℕ) (early : j < m) :
    (loadAt m b).total N d i (j+1) = 0 := by
  unfold Expenses.total
  refine Finset.sum_eq_zero (fun l hl => if_neg ?_)
  have low := Finset.mem_range.mp hl
  omega

theorem load_now (m b : ℕ) : (loadAt m b).total N d i (m+1) = b := by
  simp [Expenses.total,loadAt]

/-- Fresh confirmation by pair m+1, with correctness for every old seed. -/
def byPair (x : Run D Ω) (v : Ω) (P : VerificationProtocol) (emit : R → List Bool)
    (A : Stream d ℕ) (t u : Dictionary d d) (N w i m b : ℕ) :=
  ∃ q : Observer (A.send d), byTime q (loadAt m b) (cuts x v) emit N w t u P i (m+1)

/-- The balance left for extra work after imitating m+1 fresh pairs,
before imposing the extra load. It may be negative for other calendars. -/
def leftOver (x : Run D Ω) (v : Ω) (A : Stream d ℕ) (t u : Dictionary d d)
    (N w i m : ℕ) :=
  let K := Calendar.width d
  let j := Calendar.frame N K m
  x.priceAt v i (N*(j+2)) - (D0.Shared.joint .a N:ℝ) - w*(j+1:ℕ)
    + (Batch.saved (Calendar.keep N K) (m+1):ℝ) - sumAt (A.send d) t u i (m+1)

theorem expense_diff (work : Expenses ℕ) (x : Run D Ω) (v : Ω)
    (A : Stream d ℕ) (t u : Dictionary d d) (N w i j : ℕ) :
    Serial.available work (cuts x v) N w d i j < (sumAt (A.send d) t u i (j+1):ℝ) ↔
      leftOver x v A t u N w i j < (work.total N d i (j+1):ℝ) := by
  unfold Serial.available free leftOver
  rw [same_work,Nat.add_zero]
  constructor <;> intro a <;> linarith

theorem can_read (V : VerificationContract P) (ready : supplies emit) (pos : 0 < N)
    (left : ∀ s, Knows (t s)) (right : ∀ s, Knows (u s)) (m : ℕ)
    (early : ∀ j < m, 0 ≤ leftOver x v A t u N w i j) (b : ℕ) :
    byPair x v P emit A t u N w i m b ↔ leftOver x v A t u N w i m < (b:ℝ) := by
  constructor
  · rintro ⟨q,yes⟩
    obtain ⟨j,lt,miss⟩ := before V ready pos left right yes
    rw [expense_diff] at miss
    rcases lt_or_eq_of_le (Nat.le_of_lt_succ lt) with before|rfl
    · rw [load_before m b before,Nat.cast_zero] at miss
      exact False.elim ((early _ before).not_gt miss)
    rwa [load_now] at miss
  intro under
  refine ⟨_,at_shortage V pos ⟨m,by omega,?_⟩⟩
  rwa [expense_diff,load_now]

#print axioms D0.Origin.Path.load_before
#print axioms D0.Origin.Path.load_now
#print axioms D0.Origin.Path.expense_diff
#print axioms D0.Origin.Path.can_read
end D0.Origin.Path
