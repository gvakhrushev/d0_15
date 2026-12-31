import PriceForcesLaw
import Sustained

/-!
Two sufficient ways to supply the same consumer. One uses the old
local trials. The other uses one common, previously fixed dictionary per
selected depth. The two kinds of physical access need not be combined.
-/
noncomputable section
namespace D0.Origin
open D0.ScenePrice D0.Bias D0.Bias.EdgeBill D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Topology

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω}
  {D E : ProspectiveDynamics} {x : Run D Ω} {y : Run E Ω} {z : Zone}
  {p r k : ℝ} {d : ℕ} {P : VerificationProtocol} {H : HistoryBook μ z} {Y Z : Ω → Ω}

def Trials (s : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol) :=
  LocalMoves.Sparse s H P ∨ OneReader.program s H P

namespace Trials

theorem probes (h : Scale p r k) (one : Instrument x H Y) (tests : Trials x H P) :
    Probes x μ P r k Y := tests.elim
  (LocalMoves.probes h one) (OneReader.probes h one)

variable [IsProbabilityMeasure μ]
  (h : Scale p r k) (V : VerificationContract P) (one : Instrument x H Y)
  (tests : Trials x H P) (u : Orders d z) (e : Orders 1 (arriving d z u))
  (active : 0 < μ.real ((H.frame d).atZone z))

include h V one tests

theorem fair : H.Fair :=
  tests.elim (LocalMoves.fair h V one) (OneReader.forced h V one)

theorem law (d : ℕ) (w : Orders d z) :
    μ.real ((H.frame d).named z w) = weight r d z w * μ.real ((H.frame d).atZone z) :=
  H.from_swaps h (fair h V one tests) _ _

include active

omit V one tests in
theorem by_fair (sym : H.Fair) :
    0 < H.value d u ∧ nextMass H u e = weight r 1 (arriving d z u) e := by
  have a := H.from_swaps h sym d u
  have b := H.from_swaps h sym (d+1) (D0.Bias.attach d z u e)
  have pos : 0 < H.value d u := (D0.Bias.measured h active a).1
  refine ⟨pos,(div_eq_iff pos.ne').mpr ?_⟩
  rw [a,b,H.same,← mul_assoc]
  congr 1
  unfold D0.Bias.weight
  rw [D0.Bias.complete,pow_succ,pow_one]
  have amp := (amp_pos h (arriving d z u)).ne'
  have posr : 0 < r := by linarith [h.left]
  have base := (amp_pos h z).ne'
  field_simp

theorem conditional :
    0 < H.value d u ∧ nextMass H u e = weight r 1 (arriving d z u) e :=
  by_fair h u e active (fair h V one tests)

omit active V tests [IsProbabilityMeasure μ] in
theorem by_clocks (two : Instrument y H Z) (left : ∀ᵐ a ∂μ, Work.Clock x k Y a)
    (right : ∀ᵐ a ∂μ, Work.Clock y k Z a) :
    ∀ᵐ a ∂μ, ∀ T : ℕ,
      Tendsto (fun N =>
        cost (raw x a 0) (raw y a 0) z (arriving 1 (arriving d z u) e) T (d+1) N -
        cost (raw x a 0) (raw y a 0) z (arriving d z u) T d N) atTop
      (𝓝 (2*stepPrice p r k (arriving d z u) e)) := by
  filter_upwards [left,right] with a i j
  intro T
  have l := Competition.actually_paid h one.signal i (d+1)
  have g := Competition.actually_paid h two.signal j (d+1)
  have old := full_move h z (arriving d z u) T
  have now := full_move h z (arriving 1 (arriving d z u) e) T
  have lim := (l.add g).add (now.sub old)
  have val : k+k+(2*potential p r z (arriving 1 (arriving d z u) e) -
       2*potential p r z (arriving d z u)) = 2*stepPrice p r k (arriving d z u) e := by
    unfold stepPrice potential
    ring
  rw [val] at lim
  apply lim.congr'
  refine Eventually.of_forall fun N => ?_
  have first := Competition.slide_one x a 0 d N
  have second := Competition.slide_one y a 0 d N
  rw [zero_add] at first second
  dsimp only [cost]
  rw [← first,← second]
  ring

omit active in
theorem gross (two : Instrument y H Z) (other : Probes y μ P r k Z) :
    ∀ᵐ a ∂μ, ∀ T : ℕ,
      Tendsto (fun N =>
        cost (raw x a 0) (raw y a 0) z (arriving 1 (arriving d z u) e) T (d+1) N -
        cost (raw x a 0) (raw y a 0) z (arriving d z u) T d N) atTop
      (𝓝 (2*stepPrice p r k (arriving d z u) e)) :=
  by_clocks h one u e two (one.signal.all h V (probes h one tests)) (two.signal.all h V other)

#print axioms D0.Origin.Trials.probes
#print axioms D0.Origin.Trials.fair
#print axioms D0.Origin.Trials.law
#print axioms D0.Origin.Trials.by_fair
#print axioms D0.Origin.Trials.conditional
#print axioms D0.Origin.Trials.by_clocks
#print axioms D0.Origin.Trials.gross
end D0.Origin.Trials
