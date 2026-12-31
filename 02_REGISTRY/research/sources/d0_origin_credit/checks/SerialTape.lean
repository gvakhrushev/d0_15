import SerialPayment

/-!
Two separately decoded predicates. The observer may process both at once,
retain arbitrary state, and use different dictionaries on the two sides.
One time stamp per batch. No lengths, separators or source flags.
-/
noncomputable section
namespace D0.Origin.Serial
open D0.ScenePrice D0.Bias D0.Stationary D0.Far D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter
open scoped Classical

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω}
  {p r k : ℝ} {N w d j : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ} {P : VerificationProtocol}
  {z : Zone} {a : Shipping d d Ω} {t u : Dictionary d d}


/-- Additional work on each pair may vary. Only a uniform bound
on the average through every prefix is used in the forward proof. -/
structure Expenses (Ω : Type) where
  extra : ℕ → ℕ → Ω → ℕ → ℕ
  limit : ℕ
  bounded : ∀ N d v m, ∑ i ∈ Finset.range m, extra N d v i ≤ limit*m

def Expenses.total (work : Expenses Ω) (N d : ℕ) (v : Ω) (m : ℕ) :=
  ∑ i ∈ Finset.range m, work.extra N d v i

def Expenses.flat (Ω : Type) (b : ℕ) : Expenses Ω where
  extra := fun _ _ _ _ => b
  limit := b
  bounded := by intros; simp [mul_comm]

theorem flat_total (b N d m : ℕ) (v : Ω) :
    (Expenses.flat Ω b).total N d v m = b*m := by simp [Expenses.total,Expenses.flat,mul_comm]

structure Observer (a : Shipping d d Ω) where
  State : Type
  init : Ω → State
  step : (v : Ω) → (i : ℕ) → State →
    (Packet d (steps d) (a.loc (a.turn v i)) → Prop) →
    (Packet d (steps d) (a.loc (a.turn v i)) → Prop) → State
  check : ℕ → State → Option Bool

variable (q : Observer a)

def fresh (v : Ω) : ℕ → q.State
  | 0 => q.init v
  | i+1 => q.step v i (fresh v i) (fun b => a.issue (a.turn v i) = b)
      (fun b => a.issue (a.turn v i) = b)

def parsePair {A : Type} (mark : Bool) (l r : Ticket A) (bits : List Bool) := do
  let (f,tail) ← Batch.read mark l bits
  let (g,rest) ← Batch.read false r tail
  some (f,g,rest)

def run (work : Expenses Ω) (q : Observer a) (x : Run D Ω) (N w : ℕ) (t u : Dictionary d d)
    (v : Ω) (bits : List Bool) : ℕ → Option (q.State × List Bool)
  | 0 => some (q.init v,bits)
  | i+1 => do
      let (s,h) ← run work q x N w t u v bits i
      let (f,g,rest) ← parsePair (Calendar.keep N (Calendar.width d) i)
        (t (a.loc (a.turn v i))) (u (a.loc (a.turn v i))) h
      if paidUp x N w v (Calendar.frame N (Calendar.width d) i)
          (bits.length-rest.length+2*(i+1)+work.total N d v (i+1)) then some (q.step v i s f g,rest) else none

def clean (work : Expenses Ω) (q : Observer a) (x : Run D Ω) (N w : ℕ) (t u : Dictionary d d)
    (P : VerificationProtocol) (v : Ω) :=
  ∃ l r : P.State, l ≠ r ∧
    (∃ n : ℕ, ∀ line cat, q.check n (fresh q v (n+1)) =
      some (P.compare line cat (P.record l) (P.record l))) ∧
    ∀ bits, Blind.Written bits → ∀ n s rest b,
      run work q x N w t u v bits (n+1) = some (s,rest) →
      q.check n s = some b →
      ∀ line cat, P.compare line cat (P.record l) (P.record r) = b

theorem feeds {work : Expenses Ω} (v : Ω) (bits : ℕ → List Bool) (n : ℕ)
    (enough : ∀ i < n, paidUp x N w v (Calendar.frame N (Calendar.width d) i)
      ((tape bits (i+1)).length+2*(i+1)+work.total N d v (i+1)))
    (data : ∀ i < n, ∀ tail, parsePair (Calendar.keep N (Calendar.width d) i)
      (t (a.loc (a.turn v i))) (u (a.loc (a.turn v i))) (bits i ++ tail) =
      some ((fun b => a.issue (a.turn v i) = b),(fun b => a.issue (a.turn v i) = b),tail))
    (tail : List Bool) :
    run work q x N w t u v (tape bits n ++ tail) n = some (fresh q v n,tail) := by
  induction n generalizing tail with
  | zero => rfl
  | succ i ih =>
    have last := ih (fun k le => enough k (by omega)) (fun k le => data k (by omega)) (bits i ++ tail)
    rw [← List.append_assoc,← tape_step] at last
    rw [run,last]
    simp [data i (by omega),enough i (by omega),fresh]

#print axioms D0.Origin.Serial.flat_total
#print axioms D0.Origin.Serial.feeds
end D0.Origin.Serial
