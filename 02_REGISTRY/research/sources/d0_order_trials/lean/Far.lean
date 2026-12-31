import Mathlib.MeasureTheory.Integral.Bochner.Basic
import Mathlib.MeasureTheory.OuterMeasure.BorelCantelli
import Mathlib.Topology.Algebra.InfiniteSum.Real
import Mathlib.Tactic.Linarith

/-!
Exact equality after finitely many exceptional lengths. The law is only
used on measured bills. No independence, equilibrium selector, continuity
of the hidden state, invariant frequency of orders or drift estimates
for individual clocks are premises.
-/
noncomputable section
open MeasureTheory Filter
open scoped ENNReal
namespace D0.Far

variable {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]

structure Bills (μ : Measure Ω) (k C : ℝ) where
  paid : Ω → ℕ
  before : ℕ → Ω → ℕ
  after : ℕ → Ω → ℕ
  blank : ∀ x, before 0 x = 0
  step : ∀ n x, before (n+1) x ≤ paid x + after n x
  lower : ∀ n x, k*n-C ≤ (before n x : ℝ)
  paidInt : Integrable (fun x => (paid x : ℝ)) μ
  startInt : ∀ n, Integrable (fun x => (before n x : ℝ)) μ
  otherInt : ∀ n, Integrable (fun x => (after n x : ℝ)) μ
  pace : ∫ x, (paid x : ℝ) ∂μ ≤ k
  eqMean : ∀ n, (∫ x, (after n x : ℝ) ∂μ) = ∫ x, (before n x : ℝ) ∂μ

variable {k C : ℝ} (s : Bills μ k C)

def loss (n : ℕ) (x : Ω) : ℝ :=
  (s.paid x : ℝ) + s.after n x - s.before (n+1) x

def bad (n : ℕ) := {x | 1 ≤ loss s n x}

def average (n : ℕ) := ∫ x, (s.before n x : ℝ) ∂μ

omit [IsProbabilityMeasure μ] in
theorem at_one (n : ℕ) :
    μ.real (bad s n) ≤ k + average s n - average s (n+1) := by
  have pos : 0 ≤ᵐ[μ] loss s n := by
    apply ae_of_all
    intro x
    apply sub_nonneg.mpr
    exact_mod_cast s.step n x
  have cost : Integrable (fun x => (s.paid x:ℝ) + s.after n x) μ := s.paidInt.add (s.otherInt n)
  have m := mul_meas_ge_le_integral_of_nonneg pos (cost.sub (s.startInt (n+1))) 1
  rw [one_mul] at m
  apply le_trans m
  unfold loss average
  rw [integral_sub cost (s.startInt _),integral_add s.paidInt (s.otherInt _),s.eqMean n]
  linarith [s.pace]

omit [IsProbabilityMeasure μ] in
theorem until_time (L : ℕ) :
    ∑ n ∈ Finset.range L, μ.real (bad s n) ≤ k*L-average s L := by
  induction L with
  | zero => simp [average,s.blank]
  | succ L ih =>
    rw [Finset.sum_range_succ,Nat.cast_succ]
    linarith [at_one s L]

theorem budget (L : ℕ) : ∑ n ∈ Finset.range L, μ.real (bad s n) ≤ C := by
  have h := integral_mono (μ:=μ) (integrable_const (k*L-C)) (s.startInt L) (s.lower L)
  rw [integral_const,probReal_univ,one_smul] at h
  have u := until_time s L
  unfold average at u
  linarith

theorem eventual :
    ∀ᵐ x ∂μ, ∀ᶠ n in atTop, s.paid x + s.after n x = s.before (n+1) x := by
  have h : Summable (fun n => μ.real (bad s n)) := by
    exact summable_of_sum_range_le (fun _ => measureReal_nonneg) (budget s)
  have small : ∑' n, μ (bad s n) ≠ ∞ := by
    simpa only [measureReal_def, ENNReal.ofReal_toReal (measure_ne_top _ _)] using
      h.tsum_ofReal_ne_top
  filter_upwards [ae_eventually_notMem small] with x late
  filter_upwards [late] with n good
  have bound : (s.paid x : ℝ)+s.after n x < s.before (n+1) x + 1 := by
    change ¬ 1 ≤ (s.paid x : ℝ) + s.after n x - s.before (n+1) x at good
    linarith
  have tight : s.paid x+s.after n x < s.before (n+1) x + 1 := by exact_mod_cast bound
  exact le_antisymm (Nat.le_of_lt_succ tight) (s.step n x)

#print axioms at_one
#print axioms until_time
#print axioms budget
#print axioms eventual
end D0.Far
