import OneService
import FiniteTest

/-!
The old-reply tag and dictionary padding cost eight ticks altogether.
Both excess generation work and the rate of short answers consume
this one allowance. Every quantity refers to a single tested scale.
-/
noncomputable section
namespace D0.Origin.OneReader
open D0.ScenePrice D0.Bias D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Classical Topology

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {P : VerificationProtocol} {p r k : ℝ} {z : Zone} {d L : ℕ}
  {H : HistoryBook μ z} {D : ProspectiveDynamics} {x : Run D Ω} {Y : Ω → Ω}

def reduced (a : Stream d Ω) (z : Zone) (L : ℕ) :=
  {y | alarm z L (a.collect (steps L) y)}

variable {a : Stream d Ω}

omit [IsProbabilityMeasure μ] in
theorem measured (live : a.Published μ) (z : Zone) (L : ℕ) : MeasurableSet (reduced a z L) :=
  live.localSet (steps L) (fun _ => alarm z L)

omit [MeasurableSpace Ω] [IsProbabilityMeasure μ] in
theorem packet_cost (h : Scale p r k) (hd : 0 < d) (hi : 0 < L) (a : Stream d Ω) (z : Zone) (y : Ω) :
    posted a z L y + L * (reduced a z L).indicator (1 : Ω → ℝ) y ≤ k*(d*steps L:ℕ) + 79/10 := by
  have le := (D0.Bias.length h hd hi (a.loc y)).1
  have gap := (strict_gap h (a.loc y) _ (hi.trans_le (blocks hd hi))).1
  unfold posted fee
  by_cases cheap : alarm z L (a.collect (steps L) y)
  · rw [if_pos cheap,Set.indicator_of_mem (show y ∈ reduced a z L from cheap),
      Pi.one_apply,Nat.cast_add,Nat.cast_sub le,Nat.cast_ofNat]
    unfold ceiling
    push_cast at *
    linarith
  · rw [if_neg cheap,Set.indicator_of_notMem (show y ∉ reduced a z L from cheap)]
    unfold ceiling
    push_cast at *
    linarith

theorem receipt (h : Scale p r k) (hd : 0 < d) (hi : 0 < L) (z : Zone) (live : a.Published μ) :
    (∫ y, posted a z L y ∂μ) + L * μ.real (reduced a z L) ≤ k*(d*steps L:ℕ) + 79/10 := by
  let label := (reduced a z L).indicator (1 : Ω → ℝ)
  have set := measured live z L
  have ind : Integrable label μ := (integrable_const _).indicator set
  have total : (∫ y, label y ∂μ) = μ.real (reduced a z L) := integral_indicator_one set
  let B := k*(d*steps L:ℕ) + 79/10
  have price (y : Ω) : posted a z L y + L * label y ≤ B := packet_cost h hd hi a z y
  have f := integrable h hd hi live z
  have res := integral_mono (f.add (ind.const_mul L)) (integrable_const B) price
  rw [integral_add' f (ind.const_mul L),integral_const_mul,integral_const,probReal_univ,
    one_smul,total] at res
  exact res

theorem allowance (h : Scale p r k) (V : VerificationContract P)
    (v : Signal x Y μ) (time : (H.frame d).jump = Y^[d]) (hd : 0 < d) (hi : 0 < L)
    (yes : trial x H P d L) :
    Integrable (starting x) μ ∧ k ≤ (∫ y, starting x y ∂μ) ∧
    (d*steps L:ℕ) * ((∫ y, starting x y ∂μ) - k) +
      L * μ.real (reduced (H.frame d) z L) ≤ 79/10 := by
  obtain ⟨cost,lower,upper⟩ := Competition.single_test h V v time hd hi
    (admitted h hd hi yes) (integrable h hd hi (H.visible d) z)
  refine ⟨cost,lower,?_⟩
  linarith [receipt h hd hi z (H.visible d)]

#print axioms D0.Origin.OneReader.measured
#print axioms D0.Origin.OneReader.packet_cost
#print axioms D0.Origin.OneReader.receipt
#print axioms D0.Origin.OneReader.allowance
end D0.Origin.OneReader
