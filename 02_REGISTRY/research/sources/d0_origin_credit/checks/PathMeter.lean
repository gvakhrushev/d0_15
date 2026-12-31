import PathOptimal
import SharedMatch

/-!
Realize any solvent cumulative bill with the unchanged Meter.device
and the old choice of either side, at every cut. Only the past is
present in the initial state of a continuation.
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

open D0.Meter D0.Origin.SingleBill

variable {y : ℕ → Vertex} {f g : ℕ → ℕ}


def pairOf (y : ℕ → Vertex) (i : ℕ) : D0.Shared.Cell := ((y i).1,(y i).1)

structure Funded (y : ℕ → Vertex) (f : ℕ → ℕ) : Prop where
  edge : ∀ i, (y i).1 ≠ (y (i+1)).1
  zero : f 0 = 0
  old : ∀ j, D0.Shared.solvent f (pairOf y) j

def advance (y : ℕ → Vertex) (f : ℕ → ℕ) (i : ℕ) : Move :=
  (y (i+1),f (i+1)-f i)

variable (fund : Funded y f)
include fund

theorem allowed (i : ℕ) : permitted (D0.Stationary.tape f y i) (advance y f i) := by
  rw [D0.Meter.equivalence]
  refine ⟨?_,?_⟩
  · simpa only [D0.Stationary.tape,Tape.zone,min_self,advance] using fund.edge i
  intro t le
  change t ≤ i at le
  have pay := fund.old (i+1) t (by omega)
  have small := D0.Shared.separate_le (pairOf y t) (i+1-t)
  simp only [pairOf] at small
  simp only [pairOf,D0.Stationary.tape,Tape.zone,Tape.now,advance,min_eq_left le,min_self] at pay ⊢
  omega

theorem arrive (i : ℕ) :
    post (D0.Stationary.tape f y i) (advance y f i) = D0.Stationary.tape f y (i+1) := by
  have mono := fund.old (i+1) i (Nat.le_succ i)
  simp only [post,advance,D0.Stationary.tape,Tape.now,min_self,Tape.mk.injEq,true_and]
  constructor <;> funext t <;> by_cases ht : t ≤ i
  · simp [ht,min_eq_left (Nat.le_succ_of_le ht)]
  · simp [ht,min_eq_right (show i+1 ≤ t by omega),Nat.add_sub_of_le
      (show f i ≤ f (i+1) by omega)]
  · simp [ht,min_eq_left (Nat.le_succ_of_le ht)]
  · simp [ht,min_eq_right (show i+1 ≤ t by omega)]

def account (fund : Funded y f) : Run device Unit where
  goal := SingleBill.goal
  here i _ := D0.Stationary.tape f y i
  step i _ := [advance y f i]
  live i _ := ⟨allowed fund i,trivial⟩
  endAt i _ := arrive fund i
  blank i _ := by
    refine ⟨rfl,fun t le => SingleBill.available _ _ _ _ ?_⟩
    change t ≤ i at le
    simpa only [D0.Stationary.tape,Tape.zone,Tape.now,min_self,min_eq_left le,pairOf,D0.Shared.joint]
      using fund.old i t le
  carry i _ n t hit := by
    refine ⟨?_,hit.2⟩
    have a : t.depth = i+1+n := hit.1
    change t.depth = i+(n+1)
    omega
  clock _ _ w _ := Pulse.integer _ w

theorem retained : retest (account fund) := from_goal _ rfl

theorem amount (i n : ℕ) : (account fund).priceAt () i n = (f (i+n):ℝ)-f i := by
  let a := account fund
  have eq := D0.Meter.ledger (a.here i ()) (a.prefixAt i n ())
  rw [finish,(a.observed i n ()).2.1] at eq
  change ((D0.Stationary.tape f y (i+n)).now:ℝ) =
    ((D0.Stationary.tape f y i).now:ℝ) + a.priceAt () i n at eq
  simp only [Tape.now,D0.Stationary.tape,min_self] at eq
  exact eq_sub_of_add_eq' eq.symm

theorem preserved (next : Funded y g) (same : ∀ t ≤ i, f t = g t) :
    (account fund).here i () = (account next).here i () := by
  change D0.Stationary.tape f y i = D0.Stationary.tape g y i
  simp only [D0.Stationary.tape,Tape.mk.injEq,true_and,and_true]
  exact funext fun t => same _ (min_le_right _ _)

theorem switch (next : Funded y g) (same : ∀ t ≤ i, f t = g t) (n : ℕ) :
    makes (account fund) () i n ((g (i+n):ℝ)-g i) := by
  have ok := paid (account next) () i n
  rw [amount] at ok
  unfold makes
  rw [preserved fund next same]
  exact ok

#print axioms D0.Origin.Path.allowed
#print axioms D0.Origin.Path.arrive
#print axioms D0.Origin.Path.retained
#print axioms D0.Origin.Path.amount
#print axioms D0.Origin.Path.preserved
#print axioms D0.Origin.Path.switch
end D0.Origin.Path
