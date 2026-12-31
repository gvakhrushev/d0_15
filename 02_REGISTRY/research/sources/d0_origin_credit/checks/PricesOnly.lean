import Chosen
import Refund

/-!
Recover the actual charge in Book 03, including the boundary term,
from two finite offers of the unmodified meter. A causal statistic
with values six and seven and a pathwise discrepancy bound result.
-/
noncomputable section
namespace D0.Origin.MeterLaw
open D0.ScenePrice D0.Meter D0.Foundation.EndogenousActionQuantum
open D0.Foundation.VerifiabilityNecessity D0.Bias D0.Stationary D0.Far
open MeasureTheory Filter
open scoped Topology

def high (q : Tape) : ℕ := if later q 6 = later q 5 + 7 then 1 else 0

/-- The marginal price at the *same* state is already known before
the next move. The actual clock also pays the boundary difference. -/
theorem two_values (q : Tape) :
    later q 6 = later q 5 + 6 + high q ∧ high q ≤ 1 := by
  have b := restart_ticks q.balance q.zone q.depth 5
  change target q 5 + (if 5 = 0 then 5 else 6) ≤ target q 6 ∧
    target q 6 ≤ target q 5 + 7 at b
  rw [← settle,← settle,if_neg (by decide : ¬ 5 = 0)] at b
  unfold high
  split <;> omega

theorem range (q : Tape) (paid : solventAt q) : 31 ≤ later q 5 ∧ later q 5 ≤ 33 := by
  have a := future_cap q paid 5
  rw [(prices _).2.1] at a
  exact a

variable {Ω : Type} (s : Run device Ω) (x : Ω)

def billAt (i : ℕ) : ℝ :=
  (later (s.here i x) 6:ℝ) - (later (s.here (i+1) x) 5:ℝ)

def source (d n : ℕ) : ℝ := ∑ j ∈ Finset.range d, billAt s x (n+j)

def times (i n : ℕ) : ℕ := ∑ j ∈ Finset.range n, high (s.here (i+j) x)

def measured : Prop := ∀ i, s.spent i x + later (s.here (i+1) x) 5 = later (s.here i x) 6

variable {s x}

theorem bills (e : measured s x) (i : ℕ) :
    billAt s x i = (s.spent i x:ℝ) := by
  exact sub_eq_iff_eq_add.mpr (by exact_mod_cast (e i).symm)

theorem boundary (e : measured s x) (i n : ℕ) :
    s.priceAt x i n + (later (s.here (i+n) x) 5:ℝ) =
    (later (s.here i x) 5:ℝ) + 6*n + times s x i n := by
  induction n with
  | zero => simp [Run.priceAt,s.sum,times]
  | succ n ih =>
    have a := (e (i+n)).trans (two_values (s.here (i+n) x)).1
    have b : (s.spent (i+n) x:ℝ) + later (s.here (i+n+1) x) 5 =
        (later (s.here (i+n) x) 5:ℝ) + 6 + high (s.here (i+n) x) := by exact_mod_cast a
    rw [s.chain,D0.Bias.first,← add_assoc (a:=i) (b:=n) (c:=1)]
    simp only [times,Finset.sum_range_succ,Nat.cast_add,Nat.cast_one] at ih ⊢
    linarith only [b,ih]

/-- Exact before averaging. In particular the measured term occurs at n,
not necessarily at the instant at which the old order was issued. -/
theorem same_raw (e : measured s x) : source s x = raw s x 0 := by
  funext d n
  have at_n : source s x d n = s.priceAt x n d := by
    simp only [source,bills e,Run.priceAt,s.sum,Nat.cast_sum]
  rw [at_n,raw,← s.chain,add_comm d n,s.chain,zero_add]
  ring

variable [MeasurableSpace Ω] {μ : Measure Ω} {p r k : ℝ} {Y : Ω → Ω}

theorem frequency (h : Scale p r k) (v : Signal s Y μ) (clock : Work.Clock s k Y x)
    (e : measured s x) (i n : ℕ) (ready : solventAt (s.here i x)) :
    |(times s x i n:ℝ) - (k-6)*n| ≤ 38/11 := by
  have stop : solventAt (s.here (i+n) x) := by
    have a := solvent _ ready (s.observed i n x).1
    unfold finish at a
    rw [(s.observed i n x).2.1] at a
    exact a
  have limits (q : Tape) (good : solventAt q) :
      (31:ℝ) ≤ later q 5 ∧ (later q 5:ℝ) ≤ 33 := by exact_mod_cast range q good
  have a := boundary e i n
  rw [clock] at a
  have lo := limits _ ready
  have hi := limits _ stop
  have f := v.band h (Y^[i] x)
  have g := v.band h (Y^[i+n] x)
  have j := Work.reserve_cap h v (Y^[i] x)
  have l := Work.reserve_cap h v (Y^[i+n] x)
  exact abs_le.mpr (by constructor <;> linarith)

variable [IsProbabilityMeasure μ] {P : VerificationProtocol}

theorem recover (h : Scale p r k) (V : VerificationContract P)
    (v : Signal s Y μ) (probes : Probes s μ P r k Y) :
    ∀ᵐ a ∂μ, source s a = raw s a 0 ∧
      ∀ i n, 0 < i → |(times s a i n:ℝ) - (k-6)*n| ≤ 38/11 := by
  filter_upwards [observed_six h V v probes,v.all h V probes] with a e clock
  refine ⟨same_raw e,fun i n pos => frequency h v clock e i n ?_⟩
  obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le pos
  rw [Nat.add_comm 1 j]
  obtain ⟨m,_,_,ok,arrived⟩ := single s a j v.tests (Work.seven h v clock j)
  rw [arrived]
  exact post_solvent ok

#print axioms D0.Origin.MeterLaw.two_values
#print axioms D0.Origin.MeterLaw.range
#print axioms D0.Origin.MeterLaw.bills
#print axioms D0.Origin.MeterLaw.boundary
#print axioms D0.Origin.MeterLaw.same_raw
#print axioms D0.Origin.MeterLaw.frequency
#print axioms D0.Origin.MeterLaw.recover
end D0.Origin.MeterLaw
