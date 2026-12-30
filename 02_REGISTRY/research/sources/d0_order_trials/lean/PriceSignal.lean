import P10

/-!
Obtaining the pathwise upper clock bound from the same old test.
No integrability or upper bound on the individual clock readings.
-/
noncomputable section
namespace D0.Bias
open D0.Stationary D0.Far D0.ScenePrice D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

variable {D : ProspectiveDynamics} {Ω : Type} {p r k : ℝ}

def starting (s : Run D Ω) (y : Ω) : ℝ := s.spent 0 y

theorem first (s : Run D Ω) (y : Ω) (i : ℕ) :
    s.priceAt y i 1 = (s.spent i y:ℝ) := by
  simp [Run.priceAt,s.sum]

theorem paid_floor (s : Run D Ω) (h : Scale p r k) (tests : s.Replay)
    (y : Ω) (i n : ℕ) : k*n-2 ≤ s.priceAt y i n := by
  apply s.receipt_floor h tests i n y _ (s.observed i n y).1
  rw [(s.observed i n y).2.1]; exact (s.observed i n y).2.2

def carry (s : Run D Ω) (k : ℝ) (y : Ω) :=
  ⨆ n : ℕ, (k*n-s.priceAt y 0 n)

variable [MeasurableSpace Ω] {μ : Measure Ω} {Y : Ω → Ω} {s : Run D Ω}

structure Signal (s : Run D Ω) (Y : Ω → Ω) (μ : Measure Ω) : Prop where
  tests : s.Replay
  stable : MeasurePreserving Y μ μ
  obs : Measurable (starting s)
  sync : ∀ i y, (s.spent i y:ℝ) = starting s (Y^[i] y)

namespace Signal
variable (v : Signal s Y μ)
include v

theorem prices (y : Ω) (i n : ℕ) :
    s.priceAt y i n = ∑ j ∈ Finset.range n, starting s (Y^[i+j] y) := by
  unfold Run.priceAt
  rw [s.sum,Nat.cast_sum]
  exact Finset.sum_congr rfl (fun j _ => v.sync (i+j) y)

theorem later (y : Ω) (i n : ℕ) : s.priceAt (Y^[i] y) 0 n = s.priceAt y i n := by
  rw [v.prices, v.prices]
  simp only [zero_add]
  refine Finset.sum_congr rfl (fun j _ => ?_)
  rw [← Function.iterate_add_apply,Nat.add_comm j i]

theorem lower (h : Scale p r k) (y : Ω) (i : ℕ) :
    k*i - s.priceAt y 0 i ≤ carry s k y := by
  have b : BddAbove (Set.range fun n : ℕ => k*n-s.priceAt y 0 n) := by
    refine ⟨2,?_⟩
    rintro _ ⟨n,rfl⟩
    linarith [paid_floor s h v.tests y 0 n]
  exact le_ciSup b i

theorem band (h : Scale p r k) (y : Ω) :
    0 ≤ carry s k y ∧ carry s k y ≤ 2 := by
  constructor
  · simpa only [v.prices,Finset.range_zero,Finset.sum_empty,Nat.cast_zero,mul_zero,sub_zero]
      using v.lower h y 0
  · apply ciSup_le
    intro n; linarith [paid_floor s h v.tests y 0 n]

theorem subtraction (h : Scale p r k) (y : Ω) :
    k + carry s k (Y y) - carry s k y ≤ starting s y := by
  have b : carry s k (Y y) ≤ starting s y + carry s k y - k := by
    apply ciSup_le
    intro n
    have e := v.lower h y (1+n)
    rw [s.chain,Nat.zero_add,first,Nat.cast_add,Nat.cast_one,← v.later] at e
    rw [Function.iterate_one] at e
    unfold starting; linarith
  linarith

theorem probe : Measurable (carry s k) := by
  apply Measurable.iSup
  intro n
  apply Measurable.const_sub
  simp only [v.prices,zero_add]
  exact Finset.measurable_fun_sum _ (fun j _ => v.obs.comp (v.stable.iterate j).measurable)

variable [IsProbabilityMeasure μ]

theorem integral_carry (h : Scale p r k) : Integrable (carry s k) μ := by
  apply Integrable.of_bound v.probe.aestronglyMeasurable 2
  apply ae_of_all
  intro y
  rw [Real.norm_eq_abs,abs_of_nonneg (v.band h y).1]
  exact (v.band h y).2

#print axioms prices
#print axioms lower
#print axioms band
#print axioms subtraction
#print axioms integral_carry

end Signal
end D0.Bias
