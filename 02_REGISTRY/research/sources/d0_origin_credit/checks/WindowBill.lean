import EdgeBill

/-!
Open the two differences of the old receipt before taking any limit.
The ledger averages n=1,...,N. Thus the work window starts at d+1.
The *entire* previous-history address cancels, including rounding.
-/
noncomputable section
namespace D0.Origin.Competition
open D0.ScenePrice D0.Bias D0.Bias.EdgeBill D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D E : ProspectiveDynamics} {p r k : ℝ}

/-- Both observations use the same starting state, full old prefix
and cumulative paid work. No drift, word law or optimality is needed. -/
theorem slide_one (s : Run D Ω) (x : Ω) (i d N : ℕ) :
    mean (raw s x i (d+1)) N - mean (raw s x i d) N =
      s.priceAt x (i+d+1) N / (N:ℝ) := by
  unfold D0.Far.mean D0.Far.ledger
  rw [← sub_div,← Finset.sum_sub_distrib]
  congr 1
  have body (n : ℕ) :
      raw s x i (d+1) (n+1) - raw s x i d (n+1) = (s.spent (i+d+1+n) x:ℝ) := by
    unfold raw
    rw [← s.chain,← s.chain,show d+1+(n+1)=d+(n+1)+1 by omega,
      s.chain x i (d+(n+1)) 1, D0.Bias.first,show i+(d+(n+1))=i+d+1+n by omega]
    ring
  simp only [body,Run.priceAt,s.sum,Nat.cast_sum]

def offset (z u : Zone) (m : ℕ) := mean (diff (old u u m) (old z z (m+1)))

theorem same_address (s z u : Zone) (d m N : ℕ) :
    let T := d+1+m
    mean (moved s u T) N - mean (saved s u T (d+1)) N -
      (mean (moved s z T) N - mean (saved s z T d) N) = offset z u m N := by
  dsimp only
  unfold offset D0.Far.mean D0.Far.ledger
  simp only [← sub_div,← Finset.sum_sub_distrib]
  congr 1
  refine Finset.sum_congr rfl fun n _ => ?_
  simp only [moved,saved,diff,show d+1+m-(d+1)=m by omega, show d+1+m-d=m+1 by omega]
  ring

/-- The physical panel uses the old, unaltered accounts at one T. -/
def panel (s : Run D Ω) (t : Run E Ω) (x : Ω) (o z u : Zone) (d m N : ℕ) :=
  let T := d+1+m
  (cost (raw s x 0) (raw t x 0) o u T (d+1) N - mean (saved o u T (d+1)) N) -
  (cost (raw s x 0) (raw t x 0) o z T d N - mean (saved o z T d) N)

def bill (z u : Zone) (m N : ℕ) (a b : ℝ) := (a+b)/(N:ℝ) + offset z u m N

theorem account (s : Run D Ω) (t : Run E Ω) (x : Ω) (o z u : Zone) (d m N : ℕ) :
    panel s t x o z u d m N =
      bill z u m N (s.priceAt x (d+1) N) (t.priceAt x (d+1) N) := by
  have a := slide_one s x 0 d N
  have b := slide_one t x 0 d N
  rw [zero_add] at a b
  unfold panel cost bill
  rw [add_div,← a,← b,← same_address o z u d m N]
  ring

/-- Holding m fixed covers every start, label and depth at once. -/
theorem offset_limit (h : Scale p r k) (z u : Zone) (m : ℕ) :
    Tendsto (offset z u m) atTop (𝓝 (potential p r z u - k)) := by
  have e := difference (irrational h) (cents h u u m) (cents h z z (m+1))
  unfold offset
  rw [← normalized h z u]
  convert e using 2
  push_cast
  ring

#print axioms D0.Origin.Competition.slide_one
#print axioms D0.Origin.Competition.same_address
#print axioms D0.Origin.Competition.account
#print axioms D0.Origin.Competition.offset_limit
end D0.Origin.Competition
